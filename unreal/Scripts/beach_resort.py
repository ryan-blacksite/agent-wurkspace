"""beach_resort: beach clubs on the Lagoon Resort's sand edges and the sea shore beyond it.

SWARM.md job table, row 323, word for word:
"| 323 | `beach_resort` | Beach clubs (add-only) on the Lagoon Resort's sand edges and the sea shore
beyond it: sand beaches, beachside pools with swim-up bars, cabanas, gazebos, daybeds, fire pits,
boardwalk bars | `bchrx_` | `City/Beaches/Resort` | 198, 299 (PC order) | open |"

Ryan (Dec 13, beaches, word for word): "Get some nice beaches with all kinds of nice beach side
pools with bars in the pools and seating area's and gazebos and cabanas and that nice shit on the
beaches."

Beach rules (SWARM.md "Parking, beaches and channel mansions", jobs 318-323, word for word
where it binds this job): "Each job builds 3 to 6 beach clubs along its stretch of shore, never
on top of another job's beach (job 271 included; use `Clearance`). Every rule of the hangout
layer holds. A beach club is: a wide sand beach that slopes into the water at the shore (a sand
surface on the ground or over the seawall edge, wet sand darker at the waterline, never floating
over open water), beachside pools with swim-up bars and stools in the water, lounge seating
areas, gazebos, curtained cabanas, daybeds and umbrellas in rows, palms, fire pits, and a
boardwalk with bars. Pools follow the water rules of the apartment amenities (290-299)."
Hangout-layer rules (jobs 265-289) that hold here: additions only, destroy only your own prefix
first, find space with `city_clear.Clearance`, seating clusters, a bar with lit bottles, warm
light, shade, planting, a lit invented-name sign, no people, no real brands, no browns on
facades. Apartment-amenity water rules that hold here: open water (floor, walls, water, coping
- never a slab over the water), sand beaches sloping into the water, steps and ledges visible
under the surface, wet-edge darkening at the waterline.

What it builds (label prefix bchrx_, folder City/Beaches/Resort; engine shapes and existing
materials only, no new assets): up to 6 beach clubs, each on its own stone plinth with a paved
deck, each with a lit invented-name sign:
  - a sand beach basin: pale sand sloping down into open water (stepped berm, foam strips at
    the waterline, coping ring, entry steps, an underwater ledge);
  - a beachside pool with a swim-up bar: raised open-water pool, the counter standing in the
    water, stools in the water, a back-bar with lit bottles and a slatted canopy;
  - two curtained cabanas (one in a cove club) with daybeds, a gazebo pavilion (hale) with a
    daybed, daybeds and loungers with umbrellas facing the water, a fire-pit lounge (sofas,
    armchairs), a boardwalk bar (full clubs), palms, planter beds, tiki torches, festoon
    lights, bollards and path lamps, a lifeguard stand (every full club, and a cove
    club on the shore side).

Where (checked at run time, nothing guessed): the fourteen resort blocks of
district_plan.theme_blocks("resort") (outskirts_plan DISTRICTS_RING3 "resort": columns E-K,
rows S9-S10) - the Lagoon Resort's sand edges - and the dry rim bands beyond the district's
edge roads - the sea shore beyond it: a south band south of the S10 edge road and a west band
west of the K edge road. Every candidate spot is traced (dry trusted surface only, never
water/pool/roof/road), level-checked, passed through Clearance.is_clear and claimed after.
A club that fits nowhere is logged and skipped; the run ends cleanly with what fit.

Rules this script keeps:
- Additions only. Destroys only actors whose label starts with bchrx_, after materials load.
- Never moves, hides, deletes or re-materials anything it did not make. Hides nothing.
- Every piece passes Clearance.is_clear first; claimed after. Stays inside the resort
  blocks or the two rim bands, 500 cm+ clear of all streets.
- Engine shapes + existing materials only (all paths verified under unreal/Content/).
- No people, no real brands, invented names only. Lights are shadowless points (a few per
  club); the rest of the glow is emissive material. Repeated parts are instanced.

Run in the live editor (PC session only, after jobs 198 r3_resort and 299 amen_waterpark):
    py "Scripts/beach_resort.py"
Log: beach_resort.txt next to this script. Safe to re-run (destroys only bchrx_* first).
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

P = "bchrx_"
FOLDER = "City/Beaches/Resort"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
RB = "/Game/City/RealBuildings/"
PL = "/Game/City/Plazas/"
PB = "/Game/Bay/ParkDetail/"
SG = "/Game/City/Signage/"

# Existing materials only, first choice first. A key with no loadable path stops the run
# before anything is destroyed. Every first choice below was verified under
# unreal/Content/ on this branch.
MATS = {
    "stone_white": [SF + "MI_SF_PaleStone", PL + "M_PLZ_White"],
    "stone_light": [SF + "MI_SF_StoneLight", SF + "MI_SF_PaleStone"],
    "stone": [SF + "MI_SF_Stone", PL + "M_PLZ_Stone"],
    "plinth": [PL + "M_PLZ_Stone", SF + "MI_SF_Stone"],
    "plinth_cap": [RB + "M_RB_PathGranite", SF + "MI_SF_Paving"],
    "render": [RB + "M_RBT_Render", SF + "MI_SF_StoneLight"],
    "int_bar": [SF + "MI_SF_Panel_restaurant", SF + "MI_SF_IntCream"],
    "window_lit": [SF + "MI_SF_Panel_upper", "/Game/City/Shops/M_SHOP_WarmGlass"],
    "glass": [SF + "MI_SF_Glass"],
    "glass_teal": ["/Game/Bay/MI_Bay_GlassTeal", SF + "MI_SF_Glass"],
    "soffit_glow": ["/Game/Materials/Exterior/M_Ext_WarmDownlight", RB + "M_RB_DownlightDim"],
    "warm_glow": [SG + "M_SGN_GlowWarm", RB + "M_RB_Lantern"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "wire": [LX + "M_Lifex_Wire", SF + "MI_SF_BlackMetal"],
    "lantern": [RB + "M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "awning_cream": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "awning_teal": [LX + "M_Lifex_AwningTeal", SF + "MI_SF_AwningGreen"],
    "umbrella": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "cushion": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "teal": [LX + "M_Lifex_AwningTeal", SF + "MI_SF_AwningGreen"],
    "pavers": [LX + "M_Lifex_PaverField", RB + "M_RB_Pavers"],
    "pavers_light": [PB + "MI_ParkX_Pave", LX + "M_Lifex_PaverField"],
    "lawn": [PB + "MI_ParkX_Grass", "/Game/Bay/M_Bay_Lawn"],
    "leaf": [PB + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": [PB + "MI_ParkX_Leaf_lime", PB + "MI_ParkX_Leaf_plane"],
    "box_leaf": [PB + "MI_ParkX_Leaf_shrub_a", PB + "M_ParkX_HedgeCore"],
    "bark": [LX + "MI_Lifex_BarkDark", PB + "MI_ParkX_BarkDark"],
    "palm_bark": ["/Game/Materials/Exterior/M_Ext_PalmBark", LX + "MI_Lifex_BarkDark"],
    "frond": [LX + "M_Lifex_LeafA", LX + "M_Lifex_LeafB"],
    "uplight": [LX + "M_Lifex_UplightLens", SG + "M_SGN_GlowWarm"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Planter"],
    "soil": [LX + "M_Lifex_Soil", PL + "M_PLZ_Soil"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "table_top": [LX + "M_Lifex_TableTop", SF + "MI_SF_PaleStone"],
    "water": [PL + "M_PLZ_Water", "/Game/Bay/M_Bay_Water"],
    "pool_water": [PL + "M_PLZ_Water", "/Game/Bay/M_Bay_Water"],
    "pool_floor": [PL + "M_PLZ_White", SF + "MI_SF_PaleStone"],
    "sand": ["/Game/Bay/M_Bay_Sand", SF + "MI_SF_Sand"],
    "jet": [PL + "M_PLZ_Jet"],
}

# Invented names only (never a real business). Signs take them in order.
NAMES = ["KAI LANI SHORE CLUB", "CORAL STEP", "TIDEGLASS COVE", "MOONRISE STRAND",
         "THE DUNE BAR", "SUNDOWN REEF"]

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

RIM = 150.0            # a plinth runs this far past its footprint on every side (cm)
Z_STEP = 20.0          # a plinth top sits this far above the highest ground under it (cm)
PLINTH_BELOW = 100.0   # a plinth starts this far under the lowest ground, so nothing floats (cm)
INNER_HALF = 3000.0    # buildable square half-size: 90 m block less OP.EDGE_KEEP (1500) a side
GRID = 250.0           # ground-scan grid pitch (cm)
MAX_RANGE_BLOCK = 150.0  # max ground height range under a plinth inside the blocks (cm)
MAX_RANGE_RIM = 200.0    # max ground height range under a plinth on the rim bands (cm)
MARGIN = 120.0         # clearance margin round a plinth (cm)

FULL_W, FULL_D, FULL_H = 5200.0, 4000.0, 900.0   # full beach club footprint and height
COVE_W, COVE_D, COVE_H = 3400.0, 2600.0, 800.0   # compact cove club footprint and height

# The dry rim bands beyond the district's edge roads ("the sea shore beyond it"). Both keep
# 500 cm+ clear of every ring-3 street rect in outskirts_plan (south edge road y -121500..-118500,
# outer edge road x -139330..-136330, J-K avenue x -127330..-124330).
SOUTH_BAND = (-136000.0, -56000.0, -128000.0, -122000.0)  # south of S10, faces south (-y)
WEST_BAND = (-146000.0, -140000.0, -118000.0, -98000.0)    # west of K, faces west (-x)

# Ring-3 road rects a club never touches (streets live here; buildings keep 500 cm clear).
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
    a.set_actor_label(P + label)   # first: a failure below still leaves a bchrx_ actor to clean up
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
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM, or PIE aborts
    base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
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
             "flame", "foam")


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights.
    flush() makes one ISM actor per queue. A club builds into its own Batch, merged only if
    its spot checks out, so a failed club leaves nothing behind."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk not in MATS:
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
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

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
            ism_actor(f"{label}_{mk}_{mesh.rsplit('/', 1)[-1]}", mesh, M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


_USED_LABELS = set()


def uniq(label):
    """A label that is unique in the run (a re-run destroys all bchrx_ actors first, so per-run is enough)."""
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

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A cylinder centred at (lx, ly, zc); pitch 90 lays it along local x, roll 90 along local y."""
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def bar(self, label, mk, lx0, ly0, z0, lx1, ly1, z1, thick):
        """A straight square beam between two local points (for rails, legs, rungs)."""
        x0, y0 = self.world(lx0, ly0)
        x1, y1 = self.world(lx1, ly1)
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        hl = math.hypot(dx, dy)
        ln = math.hypot(hl, dz)
        if ln < 0.5 or thick < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = -math.degrees(math.atan2(dz, hl)) if hl > 0.01 else (90.0 if dz < 0 else -90.0)
        self.b.box(label, mk, (x0 + x1) / 2.0, (y0 + y1) / 2.0, self.oz + (z0 + z1) / 2.0,
                   ln, thick, thick, yaw, pitch)

    def cone(self, label, mk, lx, ly, z0, z1, r, pitch=0.0):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, pitch)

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
        """A frame at a local spot, turned yaw degrees more."""
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


# ------------------------------------------------------------------ ground, plinth, deck
def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def platform(b, cx, cy, yaw, w, d, mn, mx):
    """The club's own stone plinth (solid, from under the lowest ground) with a paved deck on
    top. Returns the deck-top z to build on. Everything stands on the deck, never inside it."""
    b.box("plinth", "plinth", cx, cy, (mn - PLINTH_BELOW + mx + Z_STEP) / 2.0, w + 2 * RIM, d + 2 * RIM,
          mx + Z_STEP - (mn - PLINTH_BELOW), yaw)
    b.box("plinth_cap", "plinth_cap", cx, cy, mx + Z_STEP + 2.0, w + 2 * RIM + 8.0, d + 2 * RIM + 8.0, 6.0, yaw)
    b.box("deck", "pavers_light", cx, cy, mx + Z_STEP + 7.0, w, d, 8.0, yaw)
    bump("plinth decks")
    return mx + Z_STEP + 11.0


def steps_down(b, clear, f, w, mn, deck_z, side_lx, width, what):
    """Steps from the plinth edge down to the ground in front, when the deck stands more than
    25 cm above it. Treads 34 cm, risers up to 17 cm."""
    sgn = 1.0 if side_lx > 0 else -1.0
    edge = sgn * (w / 2.0 + RIM)
    x, y = f.world(edge + sgn * 120.0, 0.0)
    gz = clear.ground(x, y)
    if gz is None:
        return 0
    drop = deck_z - gz
    if drop < 25.0:
        return 0
    n = min(24, int(math.ceil(drop / 17.0)))
    if drop / n > 17.5:
        return 0
    rise = drop / n
    run = 34.0 * (n - 1)
    if run < 34.0:
        return 0
    x0, x1, y0, y1 = rect_bounds(*f.world(edge + sgn * (run / 2.0 + 2.0), 0.0), width + 40.0, run - 4.0, f.yaw)
    if not clear.is_clear(x0, x1, y0, y1, gz - 30.0, deck_z, margin=0.0, what=what):
        return 0
    for k in range(n - 1):                    # tread k stands (k + 1) risers below the deck; the last one is the ground
        lx = edge + sgn * (34.0 * k + 17.0)
        f.box("step", "plinth_cap", lx, 0.0, gz - deck_z - 30.0, -rise * (k + 1), width, 34.0)
    for sy in (-1.0, 1.0):                    # cheek walls
        f.box("step_cheek", "plinth", edge + sgn * run / 2.0, sy * (width / 2.0 + 20.0),
              gz - deck_z - 30.0, 8.0, run, 40.0)
    clear.claim(x0, x1, y0, y1, gz - 30.0, deck_z)
    bump("step flights")
    return n


# ------------------------------------------------------------------ planting and furniture (all on a Frame, deck top is z 0)
def palm(f, rng, lx, ly, z0, h, uplight=True, light=False):
    """A tall palm: a slim ringed trunk with a slight lean, a full crown of drooping fronds, an uplight at its foot."""
    lean = rng.uniform(-4.0, 4.0)
    la = rng.uniform(0.0, 360.0)
    segs = 7
    sh = (h - 60.0) / segs
    x, y = lx, ly
    for k in range(segs):
        r = 21.0 - k * 1.3
        dx, dy = rel(0.0, 0.0, la, math.sin(math.radians(lean)) * sh, 0.0)
        f.cyl("palm_trunk", "palm_bark", x + dx / 2.0, y + dy / 2.0, z0 + k * sh - 2.0, z0 + (k + 1) * sh, r)
        f.cyl("palm_ring", "palm_bark", x + dx, y + dy, z0 + (k + 1) * sh - 6.0, z0 + (k + 1) * sh, r + 2.5)
        x, y = x + dx, y + dy
    top = z0 + h - 60.0
    f.ell("palm_head", "palm_bark", x, y, top + 20.0, 34.0, 34.0, 55.0)
    n = 14
    for k in range(n):                        # each frond arches: a wide inner half, a narrower drooping outer half
        a = k * 360.0 / n + rng.uniform(-8.0, 8.0)
        ln = rng.uniform(320.0, 400.0)
        p = rng.uniform(-5.0, 30.0) if k % 3 == 0 else -rng.uniform(5.0, 30.0)
        p2 = p - rng.uniform(25.0, 40.0)
        l1, l2 = ln * 0.52, ln * 0.52
        rl = rng.uniform(-12.0, 12.0)
        cx, cy = rel(x, y, a, math.cos(math.radians(p)) * l1 / 2.0, 0.0)
        f.boxc("palm_frond", "frond", cx, cy, top + 40.0 + math.sin(math.radians(p)) * l1 / 2.0, l1, 64.0, 4.0,
               yaw=a, pitch=p, roll=rl)
        ex = math.cos(math.radians(p)) * l1
        ez = top + 40.0 + math.sin(math.radians(p)) * l1
        cx, cy = rel(x, y, a, ex + math.cos(math.radians(p2)) * l2 / 2.0, 0.0)
        f.boxc("palm_frond", "frond", cx, cy, ez + math.sin(math.radians(p2)) * l2 / 2.0, l2, 40.0, 4.0,
               yaw=a, pitch=p2, roll=rl)
    if uplight:
        f.cyl("palm_uplight", "uplight", lx, ly, -1.0, 4.0, 18.0)
        if light:
            f.light("palm_light", lx, ly, 120.0, 900.0, 900.0, (255, 214, 170))
    bump("palms")


def planter_bed(f, rng, lx, ly, z0, length, width, flowers="flower_white"):
    """A long low stone planter with clipped shrubs and a flower edge."""
    f.box("bed_wall", "planter", lx, ly, z0 - 2.0, z0 + 45.0, length, width)
    f.box("bed_soil", "soil", lx, ly, z0 + 40.0, z0 + 44.0, length - 16.0, width - 16.0)
    n = max(2, int(length / 70.0))
    for i in range(n):
        x = lx - length / 2.0 + 35.0 + (length - 70.0) * i / max(1, n - 1)
        f.ell("bed_shrub", "box_leaf", x, ly + rng.uniform(-8.0, 8.0), z0 + 72.0, 38.0, width * 0.36, 34.0)
        if i % 2 == 0:
            f.ell("bed_flower", flowers, x + 18.0, ly - width * 0.32, z0 + 50.0, 14.0, 12.0, 8.0)
    bump("planter beds")


def lamp_post(f, lx, ly, z0, h=420.0, light=False):
    """A slim modern path light: a dark pole on a base plate, a lit head with a glowing underside."""
    f.cyl("lamp_base", "black", lx, ly, z0 - 2.0, z0 + 14.0, 16.0)
    f.cyl("lamp_pole", "black", lx, ly, z0 + 12.0, z0 + h - 40.0, 5.5)
    f.box("lamp_arm", "black", lx + 18.0, ly, z0 + h - 44.0, z0 + h - 36.0, 46.0, 10.0)
    f.box("lamp_head", "dark_metal", lx + 36.0, ly, z0 + h - 46.0, z0 + h - 34.0, 34.0, 16.0)
    f.box("lamp_glow", "soffit_glow", lx + 36.0, ly, z0 + h - 47.4, z0 + h - 46.0, 30.0, 12.0)
    if light:
        f.light("path_light", lx, ly, z0 + h - 60.0, 420.0, 700.0, (255, 210, 160))
    bump("lamps")


def bollard(f, lx, ly, z0):
    """A black path bollard with a glowing head band."""
    f.cyl("bollard", "black", lx, ly, z0 - 1.0, z0 + 70.0, 9.0)
    f.cyl("bollard_glow", "bulb_warm", lx, ly, z0 + 70.0, z0 + 84.0, 9.0)
    f.cyl("bollard_cap", "black", lx, ly, z0 + 84.0, z0 + 90.0, 10.0)
    bump("bollards")


def umbrella(f, lx, ly, z0, mk="umbrella"):
    """A market umbrella: a steel pole and four sloping fabric panels with a finial."""
    f.cyl("umb_pole", "steel", lx, ly, z0, z0 + 250.0, 2.5)
    for k in range(4):
        a = k * 90.0
        cx, cy = rel(lx, ly, a, 62.0, 0.0)
        f.boxc("umb_panel", mk, cx, cy, z0 + 232.0, 130.0, 100.0, 2.0, yaw=a, pitch=-16.0)
    f.cyl("umb_finial", "steel", lx, ly, z0 + 248.0, z0 + 262.0, 4.0)
    bump("umbrellas")


def lounger(f, lx, ly, z0, yaw):
    """A poolside lounger: a low reclined chaise with a cushioned pad and a dark frame. Faces local +x."""
    lf = f.sub(lx, ly, yaw, z0)
    lf.box("lounger_pad", "cushion", 0.0, 0.0, 38.0, 46.0, 170.0, 60.0)
    lf.boxc("lounger_back", "cushion", -95.0, 0.0, 68.0, 70.0, 60.0, 8.0, pitch=28.0)
    for sx, sy in ((-70.0, -26.0), (70.0, -26.0), (-70.0, 26.0), (70.0, 26.0)):
        lf.box("lounger_leg", "dark_metal", sx, sy, 0.0, 38.0, 5.0, 5.0)
    bump("loungers")


def daybed(f, lx, ly, z0, yaw):
    """A beach daybed: a low platform with a thick cushion pad, a bolster pillow and a folded towel."""
    df = f.sub(lx, ly, yaw, z0)
    df.box("daybed_base", "stone_white", 0.0, 0.0, 0.0, 30.0, 200.0, 220.0)
    df.box("daybed_pad", "cushion", 0.0, 0.0, 30.0, 52.0, 192.0, 212.0)
    df.box("daybed_bolster", "teal", -80.0, 0.0, 52.0, 76.0, 24.0, 180.0)
    df.box("daybed_towel", "cushion", 40.0, -40.0, 52.0, 56.0, 60.0, 90.0)
    bump("daybeds")


def cabana(f, rng, lx, ly, z0, yaw):
    """A poolside cabana, 3 x 3 m: four stone posts, a fabric roof with a valance, tied-back
    curtains, a cushioned day bed and a soft lantern glow under the roof."""
    cf = f.sub(lx, ly, yaw, z0)
    mk = rng.choice(("awning_cream", "cushion"))
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            cf.box("cabana_post", "stone_white", sx * 140.0, sy * 140.0, 0.0, 262.0, 10.0, 10.0)
    cf.box("cabana_roof", mk, 0.0, 0.0, 260.0, 270.0, 300.0, 300.0)
    for sx in (-1.0, 1.0):
        cf.box("cabana_valance", mk, sx * 150.0, 0.0, 238.0, 262.0, 2.0, 300.0)
        cf.box("cabana_valance", mk, 0.0, sx * 150.0, 238.0, 262.0, 296.0, 2.0)
    cf.box("cabana_curtain", "cushion", -146.0, 0.0, 6.0, 236.0, 2.0, 270.0)     # drawn at the back
    for sy in (-1.0, 1.0):                                                        # tied back at the front
        cf.box("cabana_curtain", "cushion", 146.0, sy * 120.0, 6.0, 236.0, 6.0, 30.0)
    cf.box("daybed", "stone_white", -10.0, 0.0, 0.0, 34.0, 200.0, 220.0)
    cf.box("daybed_cushion", "cushion", -10.0, 0.0, 34.0, 50.0, 192.0, 212.0)
    for k in range(3):
        cf.box("cushion", mk, -95.0, -70.0 + k * 70.0, 50.0, 90.0, 16.0, 50.0, pitch=-10.0)
    cf.box("cabana_glow", "soffit_glow", 0.0, 0.0, 258.0, 259.5, 260.0, 260.0)
    bump("cabanas")


def bistro_set(f, rng, lx, ly, z0, chairs=2):
    """A round cafe table with bistro chairs facing it."""
    f.cyl("cafe_top", "table_top", lx, ly, z0 + 72.0, z0 + 75.0, 36.0)
    f.cyl("cafe_stem", "black", lx, ly, z0, z0 + 72.0, 3.0)
    f.cyl("cafe_foot", "black", lx, ly, z0 - 1.0, z0 + 2.0, 24.0)
    for k in range(chairs):
        a = k * 360.0 / chairs + rng.uniform(-10.0, 10.0)
        cf = f.sub(*rel(lx, ly, a, 62.0, 0.0), yaw=a + 180.0, z=z0)   # each chair faces the table
        cf.box("chair_seat", "black", 0.0, 0.0, 44.0, 48.0, 42.0, 42.0)
        cf.box("chair_back", "black", -20.0, 0.0, 48.0, 88.0, 3.0, 40.0)
        for dx, dy in ((-18.0, -18.0), (-18.0, 18.0), (18.0, -18.0), (18.0, 18.0)):
            cf.box("chair_leg", "black", dx, dy, 0.0, 44.0, 2.5, 2.5)
    bump("cafe tables")


def sofa(f, lx, ly, z0, yaw):
    """An outdoor lounge sofa, 2.2 m: base, back, two arms, seat cushions and contrast pillows. Faces local +x."""
    sf = f.sub(lx, ly, yaw, z0)
    sf.box("sofa_base", "dark_metal", 0.0, 0.0, 18.0, 40.0, 220.0, 90.0)
    sf.box("sofa_seat", "cushion", 0.0, 0.0, 40.0, 56.0, 210.0, 84.0)
    sf.box("sofa_back", "cushion", -48.0, 0.0, 40.0, 100.0, 20.0, 90.0)
    for sy in (-1.0, 1.0):
        sf.box("sofa_arm", "cushion", 0.0, sy * 100.0, 40.0, 72.0, 16.0, 90.0)
    sf.box("sofa_pillow", "teal", -38.0, -55.0, 56.0, 92.0, 14.0, 40.0, pitch=-8.0)
    sf.box("sofa_pillow", "teal", -38.0, 55.0, 56.0, 92.0, 14.0, 40.0, pitch=-8.0)
    bump("sofas")


def armchair(f, lx, ly, z0, yaw):
    """An outdoor lounge armchair matching the sofa. Faces local +x."""
    af = f.sub(lx, ly, yaw, z0)
    af.box("arm_base", "dark_metal", 0.0, 0.0, 18.0, 40.0, 90.0, 90.0)
    af.box("arm_seat", "cushion", 0.0, 0.0, 40.0, 56.0, 84.0, 84.0)
    af.box("arm_back", "cushion", -36.0, 0.0, 40.0, 100.0, 16.0, 88.0)
    for sy in (-1.0, 1.0):
        af.box("arm_side", "cushion", 0.0, sy * 38.0, 40.0, 72.0, 12.0, 88.0)
    bump("armchairs")


def coffee_table(f, lx, ly, z0):
    """A low stone coffee table with a lantern glowing on it."""
    f.box("table_base", "stone", lx, ly, z0, z0 + 34.0, 110.0, 60.0)
    f.box("table_top", "stone_white", lx, ly, z0 + 34.0, z0 + 40.0, 120.0, 70.0)
    f.cyl("table_lantern", "lantern", lx, ly, z0 + 40.0, z0 + 62.0, 9.0)
    bump("coffee tables")


def fire_pit(f, lx, ly, z0, light=True):
    """A stone-ringed fire pit: ten stones round a black bowl with coals, logs and flames."""
    for k in range(10):
        a = math.radians(k * 36.0)
        f.box("fire_stone", "stone", lx + 85.0 * math.cos(a), ly + 85.0 * math.sin(a), z0, z0 + 30.0,
              26.0, 44.0, yaw=math.degrees(a) + 90.0)
    f.cyl("fire_bowl", "black", lx, ly, z0, z0 + 36.0, 52.0)
    f.cyl("fire_bowl", "black", lx, ly, z0 + 36.0, z0 + 42.0, 56.0)
    f.cyl("fire_coal", "black", lx, ly, z0 + 42.0, z0 + 48.0, 44.0)
    for dy, zz in ((0.0, 48.0), (60.0, 53.0), (120.0, 58.0)):
        f.box("fire_log", "bark", lx, ly, z0 + zz, z0 + zz + 10.0, 90.0, 12.0, yaw=dy)
    f.cone("fire_flame", "bulb_amber", lx, ly, z0 + 80.0, z0 + 138.0, 17.0)
    f.cone("fire_flame", "bulb_warm", lx + 6.0, ly - 4.0, z0 + 79.0, z0 + 119.0, 10.0)
    if light:
        f.light("fire_light", lx, ly, z0 + 150.0, 500.0, 800.0, (255, 170, 90))
    bump("fire pits")


def tiki_torch(f, lx, ly, z0):
    """A dark torch pole with a lit cup and a flame (no light actor: emissive only)."""
    f.cyl("tiki_pole", "bark", lx, ly, z0, z0 + 185.0, 3.5)
    f.cyl("tiki_cup", "black", lx, ly, z0 + 185.0, z0 + 200.0, 9.0)
    f.cone("tiki_flame", "bulb_amber", lx, ly, z0 + 215.0, z0 + 245.0, 8.0)
    f.cone("tiki_flame", "bulb_warm", lx + 3.0, ly - 2.0, z0 + 211.0, z0 + 233.0, 5.0)
    bump("tiki torches")


def festoon(b, x0, y0, z0, x1, y1, z1, sag=70.0, step=260.0):
    """A sagging wire with warm bulbs between two world points (hangs above head height)."""
    ln = math.hypot(x1 - x0, y1 - y0)
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        hl = math.hypot(dx, dy)
        if hl < 0.5:
            continue
        b.box("festoon_wire", "wire", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, dz), 1.0, 1.0, math.degrees(math.atan2(dy, dx)),
              -math.degrees(math.atan2(dz, hl)))
    for i, p in enumerate(pts[1:-1]):
        b.cyl("festoon_holder", "black", p[0], p[1], p[2] - 2.75, 4.5, 1.5)
        b.ell("festoon_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 9.0, 4.0, 4.0, 5.5)
    bump("festoon spans")


def festoon_poles(f, corners, pole_h=320.0, sag=70.0):
    """Four corner poles with festoon wires round all four sides (corners are (lx, ly) tuples)."""
    tops = []
    for lx, ly in corners:
        f.cyl("festoon_pole", "dark_metal", lx, ly, 0.0, pole_h, 5.0)
        f.boxc("festoon_cap", "bulb_warm", lx, ly, pole_h + 4.0, 10.0, 10.0, 8.0)
        x, y = f.world(lx, ly)
        tops.append((x, y, f.oz + pole_h - 10.0))
    for a, c in zip(tops, tops[1:] + tops[:1]):
        festoon(f.b, a[0], a[1], a[2], c[0], c[1], c[2], sag=sag)
    bump("festoon poles", 4)


def bar_counter(f, lx, length):
    """A bar counter along ly at lx, front facing +lx: recessed plinth, fluted front, stone
    top, LED strip under the lip and a brass foot rail. Stools are the caller's."""
    f.box("bar_plinth", "black", lx - 6.0, 0.0, 0.0, 10.0, 60.0, length - 10.0)
    f.box("bar_front", "int_bar", lx, 0.0, 10.0, 102.0, 74.0, length)
    f.box("bar_top", "stone_white", lx, 0.0, 102.0, 109.0, 104.0, length + 28.0)
    ly = -length / 2.0 + 20.0
    while ly <= length / 2.0 - 20.0:
        f.box("bar_flute", "black", lx + 40.0, ly, 16.0, 92.0, 6.0, 9.0)
        ly += 22.0
    f.box("bar_led", "soffit_glow", lx + 44.0, 0.0, 94.0, 98.0, 4.0, length - 16.0)
    f.box("bar_rail", "brass", lx + 58.0, 0.0, 26.0, 31.0, 5.0, length - 40.0)
    for by in (-length / 2.0 + 60.0, 0.0, length / 2.0 - 60.0):
        f.box("bar_bracket", "brass", lx + 48.0, by, 26.0, 50.0, 24.0, 5.0)
    bump("bar counters")


def stool(f, lx, ly, seat_z=68.0, base_z=0.0):
    """A bar stool: foot disc, stem and a round cushioned seat (base_z/seat_z for stools in water)."""
    f.cyl("stool_base", "steel", lx, ly, base_z, base_z + 4.0, 13.0 if base_z else 16.0)
    f.cyl("stool_stem", "steel", lx, ly, base_z + 4.0, seat_z, 4.0)
    f.cyl("stool_seat", "cushion", lx, ly, seat_z, seat_z + 8.0, 22.0)
    bump("stools")


def back_bar(f, lx, length):
    """A back-bar behind a counter: cabinet, top, back panel, two bottle shelves with lit
    bottles, an LED strip and a brass top trim. The bartender aisle is in front of it (+lx)."""
    f.box("back_cabinet", "int_bar", lx, 0.0, 0.0, 96.0, 58.0, length)
    f.box("back_top", "stone_white", lx, 0.0, 96.0, 103.0, 78.0, length + 16.0)
    f.box("back_panel", "int_bar", lx - 33.0, 0.0, 0.0, 232.0, 8.0, length)
    f.box("back_trim", "brass", lx - 33.0, 0.0, 232.0, 238.0, 10.0, length)
    f.box("back_led", "soffit_glow", lx + 2.0, 0.0, 186.0, 190.0, 3.0, length - 90.0)
    bottle_mks = ("glass_teal", "bulb_amber", "glass")
    for zi, shelf_z in enumerate((135.0, 190.0)):
        f.box("back_shelf", "steel", lx - 16.0, 0.0, shelf_z, shelf_z + 3.0, 34.0, length - 70.0)
        ly = -length / 2.0 + 55.0
        k = zi
        while ly <= length / 2.0 - 55.0:
            f.cyl("back_bottle", bottle_mks[k % 3], lx - 14.0, ly, shelf_z + 3.0, shelf_z + 26.0, 3.4)
            bump("bottles")
            ly += 55.0
            k += 1
    ly = -length / 2.0 + 60.0
    k = 0
    while ly <= length / 2.0 - 60.0:                    # a third row standing on the cabinet top
        f.cyl("back_bottle", bottle_mks[k % 3], lx + 12.0, ly, 103.0, 126.0, 3.4)
        bump("bottles")
        ly += 60.0
        k += 1


def sign_panel(f, name, lx, ly, zc, yaw=0.0, size=30.0):
    """A lit name sign on two posts, blade across the entry, text on both faces just in front
    of the blade (never inside it)."""
    plen = min(760.0, max(330.0, len(name) * size * 0.72 + 90.0))
    for sgn in (-1.0, 1.0):
        f.box("sign_post", "black", lx - 6.0, ly + sgn * (plen / 2.0 - 20.0), 0.0, zc + 100.0, 10.0, 10.0)
    f.box("sign_blade", "int_bar", lx, ly, zc - 42.0, zc + 42.0, 8.0, plen)
    f.box("sign_led", "soffit_glow", lx + 5.0, ly, zc - 46.0, zc - 42.0, 2.0, plen - 24.0)
    tag = "sign_" + name[:12].replace(" ", "_").lower()
    f.text(tag, name, lx + 8.0, ly, zc, size, (255, 226, 180), yaw=yaw)
    f.text(tag + "_b", name, lx - 13.0, ly, zc, size, (255, 226, 180), yaw=yaw + 180.0)


# ------------------------------------------------------------------ water basins (all raised: everything at or above the deck)
def swim_pool(f, lx, ly, w, d):
    """A raised swim-up pool: pale floor, stone walls, open water with its top below the
    coping, a coping ring and entry steps over the south wall. All above the deck, always visible."""
    f.box("pool_floor", "pool_floor", lx, ly, 0.0, 8.0, w, d)
    f.box("pool_wall", "stone", lx - w / 2.0 + 10.0, ly, 0.0, 62.0, 20.0, d)
    f.box("pool_wall", "stone", lx + w / 2.0 - 10.0, ly, 0.0, 62.0, 20.0, d)
    f.box("pool_wall", "stone", lx, ly - d / 2.0 + 10.0, 0.0, 62.0, w - 40.0, 20.0)
    f.box("pool_wall", "stone", lx, ly + d / 2.0 - 10.0, 0.0, 62.0, w - 40.0, 20.0)
    f.box("pool_water", "pool_water", lx, ly, 8.0, 54.0, w - 40.0, d - 40.0)
    f.box("pool_coping_w", "stone_white", lx - w / 2.0 - 10.0, ly, 62.0, 69.0, 60.0, d + 80.0)
    f.box("pool_coping_e", "stone_white", lx + w / 2.0 - 10.0, ly, 62.0, 69.0, 60.0, d + 80.0)
    f.box("pool_coping_n", "stone_white", lx, ly - d / 2.0 - 10.0, 62.0, 69.0, w - 40.0, 60.0)
    f.box("pool_coping_s", "stone_white", lx, ly + d / 2.0 - 10.0, 62.0, 69.0, w - 40.0, 60.0)
    for k in range(max(2, int(w / 300.0))):            # underwater lights along both long walls
        ux = lx - w / 2.0 + 150.0 + k * 300.0
        f.cyl("pool_light", "warm_glow", ux, ly - d / 2.0 + 8.0, 6.0, 7.4, 8.0)
        f.cyl("pool_light", "warm_glow", ux, ly + d / 2.0 - 8.0, 6.0, 7.4, 8.0)
    f.box("pool_ledge", "pool_floor", lx, ly, 8.0, 26.0, w - 60.0, 60.0)   # a ledge to see under the surface
    f.box("pool_step", "stone_white", lx + w / 4.0, ly + d / 2.0 + 55.0, 0.0, 35.0, 200.0, 60.0)
    f.box("pool_step", "stone_white", lx + w / 4.0, ly + d / 2.0 + 25.0, 0.0, 60.0, 200.0, 60.0)
    bump("pools")


def swim_up_bar(f, lx, ly, w, d):
    """A beachside pool with the bar in the water: the counter stands in the open water,
    stools in the water at its front, back-bar and slatted canopy on the deck behind."""
    swim_pool(f, lx, ly, w, d)
    clen = min(620.0, d - 80.0)
    cx = lx - w / 2.0 + 260.0
    f.box("swim_counter", "int_bar", cx, ly, 8.0, 98.0, 80.0, clen)
    f.box("swim_top", "stone_white", cx, ly, 98.0, 105.0, 124.0, min(664.0, d - 36.0))
    sy = ly - clen / 2.0 + 40.0
    while sy <= ly + clen / 2.0 - 40.0:
        stool(f, cx + 130.0, sy, seat_z=70.0, base_z=8.0)
        sy += 130.0
    bx = lx - w / 2.0 - 260.0
    back_bar(f, bx, min(640.0, d - 60.0))
    for px in (bx - 90.0, bx + 220.0):                            # canopy posts over the back-bar
        for py in (ly - 370.0, ly + 370.0):
            f.cyl("canopy_post", "stone_white", px, py, 0.0, 294.0, 6.0)
        f.box("canopy_beam", "stone_white", px, ly, 292.0, 304.0, 14.0, 780.0)
    for k in range(9):                                            # canopy slats on the beams
        f.box("canopy_slat", "stone_white", bx + 65.0, ly - 360.0 + k * 90.0, 305.0, 311.0, 340.0, 16.0)
    p0x, p0y = f.world(bx + 220.0, ly - 370.0)
    p1x, p1y = f.world(bx + 220.0, ly + 370.0)
    festoon(f.b, p0x, p0y, f.oz + 284.0, p1x, p1y, f.oz + 284.0, sag=55.0)
    f.light("bar_light", bx + 60.0, ly, 320.0, 600.0, 1100.0, (255, 214, 170))
    bump("swim-up bars")


def beach_basin(f, rng, lx, ly, w, d):
    """A sand beach sloping into open water, all raised on the deck: a pale basin floor,
    stone walls on three sides, open water at the north end, a stepped sand berm running
    down into it from the south, foam strips at the waterline, a coping ring and entry
    steps over the north wall."""
    f.box("beach_floor", "pool_floor", lx, ly, 0.0, 8.0, w, d)
    f.box("beach_wall", "stone", lx - w / 2.0 + 10.0, ly, 0.0, 78.0, 20.0, d)
    f.box("beach_wall", "stone", lx + w / 2.0 - 10.0, ly, 0.0, 78.0, 20.0, d)
    f.box("beach_wall", "stone", lx, ly - d / 2.0 + 10.0, 0.0, 78.0, w - 40.0, 20.0)
    f.box("beach_wall", "stone", lx, ly + d / 2.0 - 10.0, 0.0, 78.0, w - 40.0, 20.0)
    # sand berm: one smooth pitched slab from the dry south crest (top +72) down under
    # the water (top +16), so the beach reads as a slope, not steps; the waterline crosses
    # it mid-slope and the lower half reads through the shallows as wet sand.
    run = 3 * d / 4.0
    slope = math.degrees(math.atan2(56.0, run))
    f.boxc("beach_sand", "sand", lx, ly + d / 8.0, 29.0, w - 60.0, math.hypot(run, 56.0) + 24.0, 30.0,
           roll=slope)
    dy_line = 3.0 * d / 14.0                  # slab-top rise of 16 (44 -> 60) at the slab slope
    ywl = ly + d / 8.0 + dy_line              # where the slab top meets the water top (+60)
    wy0 = ly - d / 2.0 + 20.0
    wy1 = ywl + 60.0                          # past the waterline, buried in the berm
    f.box("beach_water", "pool_water", lx, (wy0 + wy1) / 2.0, 8.0, 60.0, w - 40.0, wy1 - wy0)
    for k in (-1.0, 0.0, 1.0):                                        # foam strips at the waterline
        f.box("beach_foam", "pool_floor", lx + k * w / 4.0 + rng.uniform(-40.0, 40.0), ywl,
              59.0, 62.0, 700.0, 30.0)
    for ex in (-w / 2.0 + 260.0, w / 2.0 - 260.0):                   # entry steps over the north wall
        f.box("beach_step", "stone_white", lx + ex, ly - d / 2.0 - 95.0, 0.0, 40.0, 200.0, 60.0)
        f.box("beach_step", "stone_white", lx + ex, ly - d / 2.0 - 45.0, 0.0, 76.0, 200.0, 60.0)
    f.box("beach_ledge", "pool_floor", lx, ly - d / 4.0, 8.0, 24.0, w - 60.0, 60.0)
    f.box("beach_coping_w", "stone_white", lx - w / 2.0 - 10.0, ly, 78.0, 85.0, 60.0, d + 80.0)
    f.box("beach_coping_e", "stone_white", lx + w / 2.0 - 10.0, ly, 78.0, 85.0, 60.0, d + 80.0)
    f.box("beach_coping_n", "stone_white", lx, ly - d / 2.0 - 10.0, 78.0, 85.0, w - 40.0, 60.0)
    f.box("beach_coping_s", "stone_white", lx, ly + d / 2.0 - 10.0, 78.0, 85.0, w - 40.0, 60.0)
    bump("beach basins")


def gazebo(f, lx, ly, z0, yaw):
    """A gazebo pavilion (hale), 4 x 4 m: six stone posts, a canopy roof with a valance,
    hanging lanterns and a daybed inside."""
    gf = f.sub(lx, ly, yaw, z0)
    for sx in (-1.0, 1.0):
        for sy in (-190.0, 0.0, 190.0):
            gf.box("gazebo_post", "stone_white", sx * 190.0, sy, 0.0, 282.0, 12.0, 12.0)
    gf.box("gazebo_roof", "awning_cream", 0.0, 0.0, 280.0, 292.0, 420.0, 420.0)
    gf.box("gazebo_valance_n", "awning_cream", 0.0, -208.0, 252.0, 278.0, 416.0, 2.0)
    gf.box("gazebo_valance_s", "awning_cream", 0.0, 208.0, 252.0, 278.0, 416.0, 2.0)
    gf.box("gazebo_valance_w", "awning_cream", -208.0, 0.0, 252.0, 278.0, 2.0, 416.0)
    gf.box("gazebo_valance_e", "awning_cream", 208.0, 0.0, 252.0, 278.0, 2.0, 416.0)
    for sx, sy in ((-140.0, -140.0), (140.0, -140.0), (-140.0, 140.0), (140.0, 140.0)):
        gf.cyl("gazebo_chain", "dark_metal", sx, sy, 268.0, 280.0, 1.5)
        gf.cyl("gazebo_lantern", "lantern", sx, sy, 240.0, 268.0, 10.0)
    daybed(gf, 0.0, 0.0, 0.0, 90.0)
    bump("gazebos")


def boardwalk_bar(f, rng, lx, ly, length, width, yaw=0.0):
    """A boardwalk spur: pale deck planks with post-and-rail sides, ending in a bar kiosk
    with a counter, stools, bottles and a lit blade sign. Walks local +x."""
    bf = f.sub(lx, ly, yaw, 0.0)
    n = max(3, int(length / 32.0))
    pw = length / n
    for i in range(n):
        bf.box("walk_plank", "pavers_light", -length / 2.0 + pw * (i + 0.5), 0.0, 0.0, 8.0, pw + 1.5, width)
    for sy in (-1.0, 1.0):
        for px in range(0, int(length) + 1, 300):
            bf.box("walk_post", "dark_metal", -length / 2.0 + px, sy * (width / 2.0 - 8.0), 8.0, 100.0, 8.0, 8.0)
        bf.bar("walk_rail", "dark_metal", -length / 2.0, sy * (width / 2.0 - 8.0), 100.0,
               length / 2.0, sy * (width / 2.0 - 8.0), 100.0, 8.0)
        bf.bar("walk_mid", "steel", -length / 2.0, sy * (width / 2.0 - 8.0), 60.0,
               length / 2.0, sy * (width / 2.0 - 8.0), 60.0, 5.0)
    kx = length / 2.0 - 260.0
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            bf.box("kiosk_post", "stone_white", kx + sx * 150.0, sy * 130.0, 0.0, 302.0, 12.0, 12.0)
    bf.box("kiosk_roof", "awning_teal", kx, 0.0, 300.0, 312.0, 360.0, 320.0)
    bf.box("kiosk_valance", "awning_teal", kx, 150.0, 272.0, 298.0, 356.0, 2.0)
    bf.box("kiosk_valance", "awning_teal", kx, -150.0, 272.0, 298.0, 356.0, 2.0)
    bf.box("kiosk_counter", "int_bar", kx + 60.0, 0.0, 8.0, 70.0, 90.0, 260.0)
    bf.box("kiosk_top", "stone_white", kx + 60.0, 0.0, 78.0, 85.0, 134.0, 304.0)
    for sy in (-80.0, 0.0, 80.0):
        stool(bf, kx + 170.0, sy)
    for i, sy in enumerate((-90.0, -30.0, 30.0, 90.0)):
        bf.cyl("kiosk_bottle", ("glass_teal", "bulb_amber", "glass")[i % 3], kx + 60.0, sy, 85.0, 108.0, 3.4)
        bump("bottles")
    bf.box("kiosk_led", "soffit_glow", kx + 108.0, 0.0, 70.0, 74.0, 4.0, 280.0)
    sign_panel(bf, "SHORE BAR", kx - 190.0, 0.0, 110.0, yaw=0.0, size=26.0)
    bf.light("kiosk_light", kx, 0.0, 330.0, 500.0, 900.0, (255, 214, 170))
    bump("boardwalk bars")


def lifeguard(f, lx, ly, z0, yaw):
    """A tall lifeguard chair facing local +x: splayed legs, ladder rungs, seat, back, canopy."""
    gf = f.sub(lx, ly, yaw, z0)
    for u, v in ((-70.0, -60.0), (70.0, -60.0), (-70.0, 60.0), (70.0, 60.0)):
        gf.bar("guard_leg", "stone_white", u * 1.35, v * 1.35, 0.0, u, v, 265.0, 9.0)
    for z in (70.0, 130.0, 190.0):
        gf.bar("guard_rung", "stone_white", 0.0, -81.0, z, 0.0, 81.0, z, 4.0)
    gf.box("guard_seat", "stone_white", 0.0, 0.0, 265.0, 275.0, 170.0, 150.0)
    gf.box("guard_pad", "teal", 0.0, 0.0, 275.0, 287.0, 150.0, 130.0)
    gf.box("guard_back", "stone_white", -80.0, 0.0, 287.0, 357.0, 10.0, 150.0)
    for u in (-85.0, 85.0):
        for v in (-75.0, 75.0):
            gf.cyl("guard_pole", "stone_white", u, v, 360.0, 430.0, 4.0)
    gf.box("guard_canopy", "awning_teal", 0.0, 0.0, 430.0, 436.0, 260.0, 240.0)
    gf.text("guard", "GUARD", 0.0, 0.0, 400.0, 22.0, (255, 226, 180))
    bump("lifeguard stands")


def deck_inlay(f, w, d):
    """A darker paver border inset from the deck edge: breaks up the big stone slab."""
    f.box("deck_inlay", "pavers", 0.0, d / 2.0 - 330.0, 0.0, 1.5, w - 600.0, 60.0)
    f.box("deck_inlay", "pavers", 0.0, -(d / 2.0 - 330.0), 0.0, 1.5, w - 600.0, 60.0)
    f.box("deck_inlay", "pavers", w / 2.0 - 330.0, 0.0, 0.0, 1.5, 60.0, d - 720.0)
    f.box("deck_inlay", "pavers", -(w / 2.0 - 330.0), 0.0, 0.0, 1.5, 60.0, d - 720.0)
    bump("deck inlays")


def deck_rail(f, w, d, gap_south=None):
    """A glass guard rail round the deck edge (hangout rule: glass rails on drops over 1 m):
    dark posts, a glass panel and a steel top rail, with a gap on the front side for the
    steps (and optionally a gap on the south side where a boardwalk already rails the edge)."""
    def side(x0, y0, x1, y1):
        ln = math.hypot(x1 - x0, y1 - y0)
        n = max(2, int(ln / 150.0) + 1)
        for i in range(n):
            t = i / (n - 1.0)
            f.box("rail_post", "dark_metal", x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, 0.0, 110.0, 6.0, 6.0)
        mx, my = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
        f.box("rail_glass", "glass_teal", mx, my, 20.0, 100.0, ln - 8.0, 1.5, yaw=yaw)
        f.box("rail_top", "steel", mx, my, 106.0, 114.0, ln, 8.0, yaw=yaw)
    side(-w / 2.0, -d / 2.0, -w / 2.0, d / 2.0)
    side(-w / 2.0, d / 2.0, w / 2.0, d / 2.0)
    if gap_south is None:
        side(-w / 2.0, -d / 2.0, w / 2.0, -d / 2.0)
    else:
        side(-w / 2.0, -d / 2.0, gap_south[0], -d / 2.0)
        side(gap_south[1], -d / 2.0, w / 2.0, -d / 2.0)
    side(w / 2.0, -d / 2.0, w / 2.0, -500.0)
    side(w / 2.0, 500.0, w / 2.0, d / 2.0)
    bump("deck rails")


# ------------------------------------------------------------------ the clubs (deck top is local z 0, front is +lx)
def build_club(f, rng, name, shore, drop):
    """A full beach club, 52 x 40 m: sand beach basin, swim-up bar pool, cabanas, gazebo,
    daybeds and loungers facing the water, fire-pit lounge, boardwalk bar, palms and lights."""
    deck_inlay(f, FULL_W, FULL_D)
    if drop > 100.0:
        deck_rail(f, FULL_W, FULL_D, gap_south=(-1500.0, 500.0))
    sign_panel(f, name, -2100.0, -1580.0, 250.0, yaw=0.0, size=30.0)
    beach_basin(f, rng, 500.0, -700.0, 3000.0, 2000.0)
    lifeguard(f, -1350.0, -700.0, 0.0, 0.0)
    swim_up_bar(f, -300.0, 1050.0, 1500.0, 900.0)
    cabana(f, rng, 2250.0, 200.0, 0.0, -90.0)
    cabana(f, rng, 2250.0, -1100.0, 0.0, -90.0)
    gazebo(f, -1900.0, 1050.0, 0.0, 0.0)
    daybed(f, 2300.0, -500.0, 0.0, 180.0)
    lounger(f, 2300.0, -200.0, 0.0, 180.0)
    umbrella(f, 2450.0, -200.0, 0.0, "awning_teal" if shore else "umbrella")
    fx, fy = -1900.0, -1100.0
    f.box("lounge_rug", "pavers", fx, fy, 0.5, 3.5, 700.0, 700.0)
    fire_pit(f, fx, fy, 4.0)
    sofa(f, fx - 260.0, fy, 4.0, 0.0)
    sofa(f, fx + 260.0, fy, 4.0, 180.0)
    armchair(f, fx, fy - 260.0, 4.0, 90.0)
    armchair(f, fx, fy + 260.0, 4.0, -90.0)
    coffee_table(f, fx - 130.0, fy - 130.0, 4.0)
    festoon_poles(f, [(fx - 420.0, fy - 420.0), (fx + 420.0, fy - 420.0),
                      (fx + 420.0, fy + 420.0), (fx - 420.0, fy + 420.0)])
    boardwalk_bar(f, rng, -500.0, -1850.0, 2000.0, 260.0, yaw=0.0)
    for i, (lx, ly) in enumerate(((-2250.0, 1650.0), (2250.0, 1650.0),
                                  (-2250.0, -1650.0), (2250.0, -1650.0))):
        palm(f, rng, lx, ly, 0.0, rng.uniform(700.0, 900.0), uplight=True, light=(i == 0))
    planter_bed(f, rng, -1200.0, 1750.0, 0.0, 900.0, 130.0)
    planter_bed(f, rng, 1200.0, 1750.0, 0.0, 900.0, 130.0)
    lamp_post(f, 0.0, 1750.0, 0.0, light=True)
    for bx in (-1600.0, -800.0, 0.0, 800.0, 1600.0):
        bollard(f, bx, -1800.0, 0.0)
    for i in (-1.0, 1.0):                                     # tiki torches flanking the sign
        tiki_torch(f, -2100.0 + i * 320.0, -1580.0, 0.0)
    f.light("club_light", 500.0, -700.0, 320.0, 600.0, 1800.0, (190, 225, 255))
    f.light("deck_light", -300.0, 1050.0, 340.0, 450.0, 1500.0)
    bump("full clubs")


def build_cove(f, rng, name, shore, drop):
    """A compact cove club, 34 x 26 m: a smaller sand beach basin, a swim-up counter pool,
    one cabana, a gazebo, daybeds, a fire pit and a lit sign."""
    deck_inlay(f, COVE_W, COVE_D)
    if drop > 100.0:
        deck_rail(f, COVE_W, COVE_D)
    sign_panel(f, name, -1600.0, 300.0, 240.0, yaw=0.0, size=28.0)
    beach_basin(f, rng, 300.0, -450.0, 2000.0, 1400.0)
    if shore:
        lifeguard(f, -850.0, -450.0, 0.0, 0.0)
    swim_up_bar(f, -350.0, 750.0, 1100.0, 700.0)
    cabana(f, rng, 1250.0, 350.0, 0.0, -90.0)
    gazebo(f, 900.0, 750.0, 0.0, 0.0)
    daybed(f, -1350.0, 100.0, 0.0, 0.0)
    lounger(f, 1500.0, -450.0, 0.0, 180.0)
    umbrella(f, 1550.0, -750.0, 0.0, "umbrella")
    fx, fy = -1350.0, -850.0
    f.box("lounge_rug", "pavers", fx, fy, 0.5, 3.5, 640.0, 640.0)
    fire_pit(f, fx, fy, 4.0)
    sofa(f, fx - 240.0, fy, 4.0, 0.0)
    armchair(f, fx, fy - 240.0, 4.0, 90.0)
    armchair(f, fx, fy + 240.0, 4.0, -90.0)
    festoon_poles(f, [(fx - 330.0, fy - 330.0), (fx + 330.0, fy - 330.0),
                      (fx + 330.0, fy + 330.0), (fx - 330.0, fy + 330.0)])
    for i, (lx, ly) in enumerate(((-1400.0, 1000.0), (1500.0, 300.0), (1400.0, -1000.0))):
        palm(f, rng, lx, ly, 0.0, rng.uniform(650.0, 850.0), uplight=True, light=(i == 0))
    planter_bed(f, rng, 500.0, 1180.0, 0.0, 800.0, 130.0)
    lamp_post(f, -1250.0, 1120.0, 0.0, light=True)
    for bx in (-900.0, 0.0, 900.0):
        bollard(f, bx, -1250.0, 0.0)
    tiki_torch(f, -1900.0, 300.0, 0.0)
    tiki_torch(f, -1300.0, 300.0, 0.0)
    bistro_set(f, rng, 1300.0, 950.0, 0.0)
    f.light("cove_light", 300.0, -450.0, 300.0, 500.0, 1500.0, (190, 225, 255))
    f.light("cove_deck", -350.0, 750.0, 320.0, 400.0, 1200.0)
    bump("cove clubs")


# ------------------------------------------------------------------ ground scan and spot search
GROUND_WORDS = ("deck", "paving", "pave", "sand", "lawn", "court", "plinth", "pad", "lot", "ground",
                "landscape", "terrain", "walk", "plaza", "floor", "slab", "boardwalk", "stone",
                "marble", "inlay")
BLOCK_WORDS = ("water", "pool", "lagoon", "roof", "podium", "glass", "umb", "cabana", "canopy", "pergola",
               "wall", "rail", "sign", "house", "gar_slab", "rt_deck", "htl_", "villa_body",
               "villa_core", "bc_house", "sofa", "chair", "lounger", "daybed", "table", "bench",
               "fire", "fountain", "lamp", "stool", "dj_", "curtain", "cushion", "pillow", "towel",
               "palm", "frond", "tree", "leaf", "shrub", "hedge", "bush", "flower", "topiary",
               "bar_counter", "bar_top", "bar_back", "counter", "road", "street", "avenue", "asphalt",
               "kerb", "curb", "lane", "junction", "crossing", "tram", "car_", "veh_")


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
    """True when a traced hit names a surface a club may stand on (never water, a roof, a road or furniture)."""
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
    for idx, name in enumerate(NAMES):
        rng = random.Random(1000 + idx)
        rim_first = idx >= 3
        tally = {}
        done = None
        for w, d, h, builder, kind in ((FULL_W, FULL_D, FULL_H, build_club, "full"),
                                       (COVE_W, COVE_D, COVE_H, build_cove, "cove")):
            spot = None
            if rim_first:
                bands = [(SOUTH_BAND, -90.0), (WEST_BAND, 180.0)] if idx % 2 == 0 else [
                    (WEST_BAND, 180.0), (SOUTH_BAND, -90.0)]
                for band, yaw in bands:
                    spot, t2 = find_rim_spot(clear, band, yaw, w, d, h, MAX_RANGE_RIM, name)
                    for k, v in t2.items():
                        tally[k] = tally.get(k, 0) + v
                    if spot is not None:
                        break
                if spot is None:
                    spot, t2 = find_block_spot(clear, block_order, w, d, h, MAX_RANGE_BLOCK, name)
                    for k, v in t2.items():
                        tally[k] = tally.get(k, 0) + v
            else:
                spot, t2 = find_block_spot(clear, block_order, w, d, h, MAX_RANGE_BLOCK, name)
                for k, v in t2.items():
                    tally[k] = tally.get(k, 0) + v
                if spot is None:
                    for band, yaw in ((SOUTH_BAND, -90.0), (WEST_BAND, 180.0)):
                        spot, t2 = find_rim_spot(clear, band, yaw, w, d, h, MAX_RANGE_RIM, name)
                        for k, v in t2.items():
                            tally[k] = tally.get(k, 0) + v
                        if spot is not None:
                            break
            if spot is None:
                continue
            club = Batch()
            snap = club.snapshot()
            try:
                deck = platform(club, spot["cx"], spot["cy"], spot["yaw"], w, d, spot["mn"], spot["mx"])
                f = Frame(club, spot["cx"], spot["cy"], deck, spot["yaw"])
                builder(f, rng, name, "rim band" in spot["where"], deck - spot["mn"])
                steps_down(club, clear, f, w, spot["mn"], deck, w / 2.0, 900.0, f"{name} steps")
            except Exception:
                club.rollback(snap)
                log(f"builder failed for {name} ({kind}), trying next size\n{traceback.format_exc()}")
                continue
            master.merge(club)
            x0, x1, y0, y1 = spot["aabb"]
            clear.claim(x0, x1, y0, y1, spot["mn"] - PLINTH_BELOW - 20.0, spot["mx"] + Z_STEP + h)
            built.append((name, kind, spot))
            log(f"built {name} ({kind}, {w / 100:.0f}x{d / 100:.0f} m) at "
                f"({spot['cx']:.0f}, {spot['cy']:.0f}) yaw {spot['yaw']:.0f}, {spot['where']}, "
                f"ground {spot['mn']:.0f}..{spot['mx']:.0f}")
            done = spot
            break
        if done is None:
            detail = "; ".join(f"{k} ({v})" for k, v in sorted(tally.items())) or "no spot"
            log(f"skip {name}: {detail}")
            SKIPPED.append(name)
            for k, v in tally.items():
                tally_all[k] = tally_all.get(k, 0) + v
            continue
        if len(built) >= 6:
            break
    master.flush()
    log(f"beach clubs built: {len(built)} ({', '.join(n for n, _, _ in built) or 'none'})")
    log(f"skipped: {len(SKIPPED)} ({', '.join(SKIPPED) or 'none'})")
    if tally_all:
        log("skip reasons: " + "; ".join(f"{k} ({v})" for k, v in sorted(tally_all.items())))
    for key in ("full clubs", "cove clubs", "beach basins", "swim-up bars", "cabanas", "gazebos",
                "daybeds", "loungers", "umbrellas", "sofas", "armchairs", "fire pits",
                "tiki torches", "boardwalk bars", "lifeguard stands", "palms",
                "planter beds", "lamps", "bollards", "cafe tables", "stools",
                "bar counters", "bottles", "festoon spans", "festoon poles", "signs", "lights",
                "plinth decks", "deck inlays", "deck rails", "step flights", "pools"):
        if COUNT.get(key):
            log(f"  {key}: {COUNT[key]}")


LOG_PATH = os.path.splitext(__file__)[0] + ".txt"
try:
    run()
except Exception:
    LOG.append("FATAL\n" + traceback.format_exc())
    print("FATAL\n" + traceback.format_exc())
with open(LOG_PATH, "w") as fh:
    fh.write("\n".join(LOG) + "\n")
print(f"wrote {LOG_PATH}")
