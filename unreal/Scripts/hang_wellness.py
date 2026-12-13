"""hang_wellness: Wellness Quarter hangouts, ring 2 north (job 281 of the office swarm).

SWARM.md job table, row 281, word for word:
"Hangout layer (add-only): Wellness Quarter: juice bars, a thermal pool lounge, rooftop tea terraces, a spa cafe
garden"
Label prefix hwlx_, folder City/Hangout/Wellness, needs 118 (r2_wellness) and 250 (cl_well_empty) in the PC run order.

Ryan (Dec 13), the utopia rule at the top of SWARM.md, word for word:
"We need to remember this needs to be utopia. Tons of places to hang out like clubs, bars, pubs, lounges rooftop views
(like Athens!). Dubai + Vegas + Miami + bougie Chicago + Rodeo drive + Hawaii paradise ... all loaded with places to
hang out and enjoy the ambiance of that place while talking to others. This is a virtual world!" Then: "That doesn't
mean change a lot ... just add that stuff in everywhere."

Where: the Wellness Quarter is ring 2 north, blocks A-D x rows N6-N7 (outskirts_plan.DISTRICTS_RING2["wellness"]),
x -52330..-7330, y 61500..82500, the same 90 m blocks and 30 m streets as downtown. Job 118 (r2_wellness, prefix
wlnx_) filled the eight blocks with thermal baths, two spa hotels, a yoga pavilion, garden cafe rows, a wellness
court, a park and a parking deck. This job adds hangout places in the clear ground round them and tea terraces on
roofs. Nothing is torn out, moved or hidden.

What it builds (all meshes generated at run time, instanced, one actor per part; the plinth under each terrace is the
district scripts' stone mass). One venue per block, the kind matched to what job 118 built there (its use plan, the
same deterministic OP.seed order), up to 8 on the ground:
- juice bars: a juice counter with a finned front, a stone top and stools, a back bar with three shelves of
  fruit-coloured bottles and a warm shelf strip, a cold-press machine on its stand, crates of fruit, a lounge pair,
  planter boxes with shrubs, festoon lights and a lit name sign.
- a thermal pool lounge (on the thermal-baths block): a raised soaking pool with stone coping, pale stone inner
  faces and a ladder, loungers and side tables, a curtained cabana, two steaming stone vents, a drinks counter with
  stools, palms in boxes, festoon lights and a lit name sign.
- tea terraces: a tea counter with kettles and canisters, low tea tables with teapots and cups, cushions and a low
  bench, garden lanterns, planter hedges, a pergola with a lit sign and festoon lights (a compact one on a roof, with
  a glass rail on every edge).
- spa cafe gardens: a cafe counter and back bar, garden dining tables with chairs and umbrellas, a pergola lounge
  pair, planter beds with flowers, a low fountain, festoon lights and a lit name sign.
- the tea house (1): a slender tea tower - a lit ground-floor tea hall behind glass, three glazed floors, a roof
  slab and parapet - with a rooftop tea terrace 15 m up (glass rail, pergola, tea tables, counter, lanterns).

Roofs (Athens-style views) are found with a downward trace the way city_rooftops.py does, past HLOD stand-ins and
hidden actors. The rule: a flat free roof at least 12 m x 12 m, at least 15 m above the street, 4 m from rooftop
plant (rtopx_), cranes, helipads and hatches, a glass rail round the edge, never on Ryan's tower (the clearance
check's protected area). Where 12 x 12 m is not free the largest size that passes is used and logged. The host
building's own parapet and crown band are its roof edge, not plant: they are kept the usual 50 cm away the way
hang_rooftops.py keeps to the host tower's own pieces. Every roof candidate is logged with what stopped it.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with hwlx_, and nothing else. Its
  "Removes" is nothing and it hides nothing.
- Every venue footprint (plus its plinth rim and full height) is checked with city_clear.Clearance before anything
  is placed, and claimed after. A spot with no ground, only water, too steep a slope or something in the way is
  skipped and logged.
- Every terrace sits on a stone plinth from under the lowest ground of its footprint, so nothing floats or sinks.
- Venues stay inside the district's blocks, 3 m inside the block line, so the sidewalks, kerbs, crossings and the
  street stay clear.
- Repeated parts are instanced (one InstancedStaticMeshComponent actor per part, mesh and material).
- Invented names only, no real brands, no people, no browns.
- Lit and warm at night is part of the look: lit signs, lantern glow, festoon bulbs, warm point lights without
  shadows.

Run in the live editor (PC session only, after jobs 118 and 250):
    py "Scripts/hang_wellness.py"
Log: hang_wellness.txt next to this script.

Photoreal pass (job 440, Dec 13): same venues in the same places. Moves and fixes, all logged at run time too:
- the compact roof-terrace sign turned to face its text (it stood edge-on, the lettering buried in the panel);
- fruit sits down in its crate instead of floating over the rim;
- the tea-house entry letters sit on the glass instead of floating 18 cm off it;
- the rooftop sign hangs on its pergola beam instead of floating;
- the thermal lounge's umbrellas shade loungers instead of standing alone (poles clear of the pool, vent and poles);
- the spa garden's umbrellas stand beside their tables (poles clear of the table bases);
- umbrella canopies get a liner so they read from below.
"""
import math
import os
import random
import re
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import city_plan as CP  # noqa: E402
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

P = "hwlx_"
FOLDER = "City/Hangout/Wellness"
ASSETS = "/Game/City/Hangout/Wellness"
THEME = "wellness"

AREA_KEEP = 300.0        # a venue stays this far inside the block line (sidewalk + a walking lane are outside)
RIM = 150.0              # a plinth runs this far past its footprint on every side (cm)
Z_STEP = 20.0            # a plinth top sits this far above the highest ground under it (cm)
PLINTH_BELOW = 100.0     # a plinth starts this far under the lowest ground, so nothing floats (cm)
SLOPE = OP.SLOPE_BUILD   # more ground variation than this under a footprint: skip the spot
GRID_STEP = 600.0       # venue spot search lattice (6 m)
MARGIN = 100.0          # clearance margin round a venue (1 m)
MAX_LIGHTS = 40         # shadowless point lights, budget for the whole job
MAX_PLACES = 12         # hangout rule: 6 to 12 places per district

STEP = 600.0            # roof scan lattice (6 m)
ROOF_MIN = 1500.0       # a roof must be at least this far above the street (15 m, hangout rule)
FLAT_TOL = 60.0         # neighbours / support samples count as the same roof within this (cm)
FLAT_R = 320.0          # neighbour sampling radius for the flat test
FLAT_NEED = 6           # of the 8 neighbours
ROOF_MARGIN = 50.0      # the usual 50 cm clearance from the host parapet / crown band
PLANT_MARGIN = 400.0    # keep 4 m from rooftop plant, cranes, helipads and hatches
PLANT_WORDS = re.compile(r"rtopx_|crane|helipad|hatch|hvac|cooling|antenna|mast|duct|water_tank", re.I)
ROOF_EDGE = re.compile(r"parapet|crown|frieze", re.I)

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()

LOG = []
COUNT = {}
SKIPPED = []
M = {}           # material key -> loaded existing material (load_materials)
LIGHTS = [0]

# ------------------------------------------------------------------ materials (existing only, first choice first)
SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
MATS = {
    "stone": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "stone_mid": ["/Game/City/Plazas/M_PLZ_Stone", SF + "MI_SF_StoneLight"],
    "dark_stone": ["/Game/City/Plazas/M_PLZ_StoneDark", "/Game/City/Rooftops/M_Roof_Concrete"],
    "white": ["/Game/City/Plazas/M_PLZ_White", SF + "MI_SF_PaleStone"],
    "black_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold", LX + "M_Lifex_BrushedSteel"],
    "glass": [SF + "MI_SF_Glass", "/Game/City/Rooftops/M_Roof_Glass"],
    "roof_glass": ["/Game/City/Rooftops/M_Roof_Glass", SF + "MI_SF_Glass"],
    "water": ["/Game/City/Plazas/M_PLZ_Water", "/Game/Bay/M_Bay_Water"],
    "jet": ["/Game/City/Plazas/M_PLZ_Jet", "/Game/City/Plazas/M_PLZ_Water"],
    "glow": [LX + "M_Lifex_BulbWarm", "/Game/City/Signage/M_SGN_GlowWarm"],
    "counter_glow": [LX + "M_Lifex_CounterGlow", LX + "M_Lifex_BulbWarm"],
    "shelf_glow": [LX + "M_Lifex_ShelfGlow", LX + "M_Lifex_BulbWarm"],
    "lantern": ["/Game/City/RealBuildings/M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "fabric_cream": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "fabric_sage": [LX + "M_Lifex_UmbSage", SF + "MI_SF_PlasterSage"],
    "fabric_white": [SF + "MI_SF_PaintCream", LX + "M_Lifex_UmbCream"],
    "table_top": [LX + "M_Lifex_TableTop", SF + "MI_SF_PaleStone"],
    "planter": [LX + "M_Lifex_PlanterStone", "/Game/City/Plazas/M_PLZ_Stone"],
    "soil": [LX + "M_Lifex_Soil", "/Game/City/Plazas/M_PLZ_Soil"],
    "leaf": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "hedge": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_shrub_a", "/Game/City/Plazas/M_PLZ_Shrub"],
    "lawn": ["/Game/Bay/ParkDetail/MI_ParkX_Grass", "/Game/City/RealBuildings/M_RBT_Lawn"],
    "bark": ["/Game/Bay/ParkDetail/MI_ParkX_BarkDark", LX + "M_Lifex_Bark"],
    "flower": [LX + "M_Lifex_FlowerWhite", LX + "M_Lifex_FlowerGold"],
    "fruit_amber": [LX + "M_Lifex_FruitOrange", LX + "M_Lifex_FruitYellow"],
    "fruit_green": [LX + "M_Lifex_FruitGreen", LX + "M_Lifex_FruitYellow"],
    "fruit_pale": [LX + "M_Lifex_FruitYellow", LX + "M_Lifex_FruitGreen"],
    "fruit_red": [LX + "M_Lifex_FruitRed", LX + "M_Lifex_FruitOrange"],
    "pavers": [LX + "M_Lifex_PaverField", "/Game/City/RealBuildings/M_RB_PathGranite"],
    "paver_border": [LX + "M_Lifex_PaverBorder", "/Game/City/Plazas/M_PLZ_StoneDark"],
    "awning": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
}

PALM = "/Game/Exterior/Props/SM_ext_palm"      # on main: unreal/Content/Exterior/Props/SM_ext_palm.uasset
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"    # on main: unreal/Content/Exterior/Props/SM_ext_shrub.uasset

NO_SHADOW_MATS = ("glass", "roof_glass", "water", "jet", "glow", "counter_glow", "shelf_glow", "lantern")

# Invented names only, never a real business.
NAMES = {
    "juice_bar": ["Citrus & Calm", "The Press Room", "Golden Pulp", "Verdant Squeeze", "Sunwell Juice"],
    "thermal_lounge": ["The Still Pool", "Thermae Lounge", "Steam & Stone", "The Warm Rooms"],
    "spa_cafe": ["Fern & Found", "The Garden Table", "Moss Kitchen", "Petal & Plate"],
    "tea_terrace": ["Moon Gate Tea", "The High Garden", "Cloud Leaf", "Jade Terrace"],
    "tea_house": ["The Leaf Tower", "Tea Meridian"],
}
_NAME_POOLS = {}
_NAMES_USED = set()


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only, first choice first. A key with nothing loadable stops the run before anything is
    destroyed (RULES checklist item 8)."""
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


def take_name(kind):
    """The next unused invented name of a kind (deterministic: the lists keep their order)."""
    pool = _NAME_POOLS.setdefault(kind, list(NAMES[kind]))
    while pool:
        n = pool.pop(0)
        if n not in _NAMES_USED:
            _NAMES_USED.add(n)
            return n
    return f"{NAMES[kind][0]} {len(_NAMES_USED) + 1}"


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()
CUBE = "/Engine/BasicShapes/Cube"


def ism_actor(label, sm, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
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
    if mat is not None:
        base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
        if base is not None and base.get_path_name() not in _flagged:   # Map Check: ISM use flagged on the base material
            _flagged.add(base.get_path_name())
            try:
                mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
            except Exception as e:  # noqa: BLE001
                log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """Queues instances by (part, mesh, material), plus the text signs and lights that go with them.
    flush() makes one ISM actor per queue. A venue builds into its own Batch, merged only if it succeeds."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def mesh(self, key, sm, mk, x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, no_shadow=False):
        self.q.setdefault((key, sm, mk, no_shadow), []).append(xform(x, y, z, yaw, sx, sy, sz))

    def cube(self, key, mk, x, y, z0, z1, sx, sy, yaw=0.0):
        """An axis-aligned stone mass (plinth, cap): the district scripts' engine cube, sized in cm."""
        self.mesh(key, CUBE, mk, x, y, (z0 + z1) / 2.0, yaw, sx / 100.0, sy / 100.0, (z1 - z0) / 100.0)

    def text(self, label, s, x, y, z, yaw, size):
        self.texts.append((label, s, x, y, z, yaw, size))

    def light(self, label, x, y, z, cd, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, cd, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights

    def flush(self):
        n = 0
        for (key, sm, mk, no_shadow), ts in sorted(self.q.items(), key=lambda kv: kv[0][0]):
            name = sm.rsplit("/", 1)[-1] if isinstance(sm, str) else sm.get_name()
            ism_actor(f"{key}_{mk}_{name}", sm, M[mk] if mk is not None else None, ts, not no_shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, s, x, y, z, yaw, size):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (the facade's outward normal)."""
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", s)
    except Exception:  # noqa: BLE001
        c.set_text(s)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color", unreal.Color(r=255, g=214, b=160, a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log(f"  text alignment not set for {label}: {e}")
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, cd, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if LIGHTS[0] >= MAX_LIGHTS:
        log(f"  light budget used up: {label} skipped")
        return
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(cd))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Lights")
    LIGHTS[0] += 1
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


# ================================================================== raw mesh machinery
# The raw-mesh machinery of hang_rooftops.py / city_rooftops.py / street_life.py, copied here (nothing is imported
# across jobs): every furniture and architecture piece is a real mesh built once from raw triangles, chamfered
# boxes, lathes and bars, each carrying one material; a piece is a few meshes placed with one transform.
# Local frame: base at z 0, centred on x 0, y 0; seating local forward is +x (the sitter faces +x).
FLIP = True      # triangle winding of the generated meshes (as street_life.py / city_rooftops.py)


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _norm(a):
    ln = math.sqrt(_dot(a, a)) or 1.0
    return (a[0] / ln, a[1] / ln, a[2] / ln)


def _rot(yaw=0.0, pitch=0.0, roll=0.0):
    """3x3 rotation (roll about x, then pitch about y, then yaw about z), degrees."""
    cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    cr, sr = math.cos(math.radians(roll)), math.sin(math.radians(roll))
    rz = ((cy, -sy, 0.0), (sy, cy, 0.0), (0.0, 0.0, 1.0))
    ry = ((cp, 0.0, sp), (0.0, 1.0, 0.0), (-sp, 0.0, cp))
    rx = ((1.0, 0.0, 0.0), (0.0, cr, -sr), (0.0, sr, cr))

    def mul(a, b):
        return tuple(tuple(sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)) for i in range(3))
    return mul(rz, mul(ry, rx))


def _apply(m, p):
    return (m[0][0] * p[0] + m[0][1] * p[1] + m[0][2] * p[2],
            m[1][0] * p[0] + m[1][1] * p[1] + m[1][2] * p[2],
            m[2][0] * p[0] + m[2][1] * p[1] + m[2][2] * p[2])


class MD:
    """Raw mesh data. Each triangle keeps how it should face: ("away", point) for convex parts, ("out" / "in", axis
    point) for the walls of round parts round a vertical axis, ("dir", vector) for flat faces. oriented() turns every
    triangle to match, so the builders below need not care about winding."""

    def __init__(self):
        self.v, self.uv, self.t = [], [], []

    def _vert(self, p, uv=(0.0, 0.0)):
        self.v.append(tuple(float(c) for c in p))
        self.uv.append(uv)
        return len(self.v) - 1

    def quad(self, ps, face):
        i = [self._vert(p, u) for p, u in zip(ps, ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)))]
        self.t += [(i[0], i[1], i[2], face), (i[0], i[2], i[3], face)]

    def add(self, other, off=(0.0, 0.0, 0.0), yaw=0.0, pitch=0.0, roll=0.0):
        """Copy another MD in, rotated (degrees) and moved."""
        m = _rot(yaw, pitch, roll)
        base = len(self.v)
        for p, u in zip(other.v, other.uv):
            q = _apply(m, p)
            self._vert((q[0] + off[0], q[1] + off[1], q[2] + off[2]), u)
        for a, b, c, (mode, ref) in other.t:
            if mode == "dir":
                ref2 = _apply(m, ref)
            else:
                q = _apply(m, ref)
                ref2 = (q[0] + off[0], q[1] + off[1], q[2] + off[2])
            if mode in ("out", "in") and (abs(pitch) > 1e-6 or abs(roll) > 1e-6):
                mode = "away" if mode == "out" else mode    # only yaw keeps an axis vertical; tipped round parts are
            self.t.append((a + base, b + base, c + base, (mode, ref2)))    # closed and convex enough for "away"
        return self

    # -- convex parts
    def box(self, x0, x1, y0, y1, z0, z1, e=1.0):
        """A box with every edge chamfered by e (hard edges: each face, strip and corner has its own vertices)."""
        sx, sy, sz = x1 - x0, y1 - y0, z1 - z0
        e = max(0.0, min(e, sx / 2.2, sy / 2.2, sz / 2.2))
        a, b, c = sx / 2.0, sy / 2.0, sz / 2.0
        A, B, C = a - e, b - e, c - e
        o = ((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0)
        face = ("away", o)

        def Pp(x, y, z):
            return (o[0] + x, o[1] + y, o[2] + z)
        for s in (-1.0, 1.0):
            self.quad([Pp(s * a, -B, -C), Pp(s * a, B, -C), Pp(s * a, B, C), Pp(s * a, -B, C)], face)
            self.quad([Pp(-A, s * b, -C), Pp(A, s * b, -C), Pp(A, s * b, C), Pp(-A, s * b, C)], face)
            self.quad([Pp(-A, -B, s * c), Pp(A, -B, s * c), Pp(A, B, s * c), Pp(-A, B, s * c)], face)
        if e <= 0.0:
            return self
        for s1 in (-1.0, 1.0):
            for s2 in (-1.0, 1.0):
                self.quad([Pp(s1 * a, s2 * B, -C), Pp(s1 * A, s2 * b, -C),
                           Pp(s1 * A, s2 * b, C), Pp(s1 * a, s2 * B, C)], face)
                self.quad([Pp(s1 * a, -B, s2 * C), Pp(s1 * A, -B, s2 * c),
                           Pp(s1 * A, B, s2 * c), Pp(s1 * a, B, s2 * C)], face)
                self.quad([Pp(-A, s1 * b, s2 * C), Pp(-A, s1 * B, s2 * c),
                           Pp(A, s1 * B, s2 * c), Pp(A, s1 * b, s2 * C)], face)
        for s1 in (-1.0, 1.0):
            for s2 in (-1.0, 1.0):
                for s3 in (-1.0, 1.0):
                    i = [self._vert(Pp(s1 * a, s2 * B, s3 * C)), self._vert(Pp(s1 * A, s2 * b, s3 * C)),
                         self._vert(Pp(s1 * A, s2 * B, s3 * c))]
                    self.t.append((i[0], i[1], i[2], face))
        return self

    def bar(self, p0, p1, w, h=None, up=(0.0, 0.0, 1.0)):
        """A straight bar of w x h section from p0 to p1 (a strut, a rail, a rung, a cable)."""
        h = w if h is None else h
        d = _norm(_sub(p1, p0))
        s = _cross(d, up)
        if _dot(s, s) < 1e-6:
            s = _cross(d, (1.0, 0.0, 0.0))
        s = _norm(s)
        t = _cross(s, d)
        return self.prism(p0, p1, (s[0] * w / 2, s[1] * w / 2, s[2] * w / 2),
                          (t[0] * h / 2, t[1] * h / 2, t[2] * h / 2))

    def prism(self, p0, p1, sv, tv):
        """A four-sided prism along p0 -> p1 whose section has half-axes sv and tv (tilted blades use this)."""
        mid = ((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0)
        face = ("away", mid)

        def corner(p, i, j):
            return (p[0] + i * sv[0] + j * tv[0], p[1] + i * sv[1] + j * tv[1], p[2] + i * sv[2] + j * tv[2])
        ring = ((-1, -1), (1, -1), (1, 1), (-1, 1))
        for k in range(4):
            i0, j0 = ring[k]
            i1, j1 = ring[(k + 1) % 4]
            self.quad([corner(p0, i0, j0), corner(p0, i1, j1), corner(p1, i1, j1), corner(p1, i0, j0)], face)
        self.quad([corner(p0, i, j) for i, j in ring], face)
        self.quad([corner(p1, i, j) for i, j in ring], face)
        return self

    # -- round parts round a vertical axis at (cx, cy)
    def lathe(self, cx, cy, prof, n=24, top=True, bottom=False, inner=False):
        """A smooth round wall through prof [(z, r)] bottom to top; top/bottom caps on request. inner: the wall faces
        the axis (the inside of a stack or a shroud)."""
        rows = []
        for (z, r) in prof:
            rows.append([self._vert((cx + r * math.cos(2 * math.pi * j / n), cy + r * math.sin(2 * math.pi * j / n), z),
                                    (j / float(n), z / 100.0)) for j in range(n + 1)])
        face = ("in" if inner else "out", (cx, cy, 0.0))
        for i in range(len(rows) - 1):
            for j in range(n):
                a, b, c, d = rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]
                self.t += [(a, b, c, face), (a, c, d, face)]
        for cap, (z, r), up in ((top, prof[-1], 1.0), (bottom, prof[0], -1.0)):
            if cap and r > 0.01:
                self.disc(cx, cy, z, r, n, up)
        return self

    def cyl(self, cx, cy, z0, z1, r, n=24, top=True, bottom=False):
        return self.lathe(cx, cy, [(z0, r), (z1, r)], n, top, bottom)

    def disc(self, cx, cy, z, r, n=24, up=1.0):
        c = self._vert((cx, cy, z))
        rim = [self._vert((cx + r * math.cos(2 * math.pi * j / n), cy + r * math.sin(2 * math.pi * j / n), z))
               for j in range(n)]
        for j in range(n):
            self.t.append((c, rim[j], rim[(j + 1) % n], ("dir", (0.0, 0.0, up))))
        return self

    def tube(self, cx, cy, z0, z1, ro, ri, n=24):
        """A hollow round wall (a stool footring, a fire-pit rim): outside, inside, top and bottom rims."""
        self.lathe(cx, cy, [(z0, ro), (z1, ro)], n, top=False)
        self.lathe(cx, cy, [(z0, ri), (z1, ri)], n, top=False, inner=True)
        for j in range(n):
            a0, a1 = 2 * math.pi * j / n, 2 * math.pi * (j + 1) / n
            c0, s0, c1, s1 = math.cos(a0), math.sin(a0), math.cos(a1), math.sin(a1)
            self.quad([(cx + ri * c0, cy + ri * s0, z1), (cx + ro * c0, cy + ro * s0, z1),
                       (cx + ro * c1, cy + ro * s1, z1), (cx + ri * c1, cy + ri * s1, z1)], ("dir", (0.0, 0.0, 1.0)))
            self.quad([(cx + ri * c0, cy + ri * s0, z0), (cx + ro * c0, cy + ro * s0, z0),
                       (cx + ro * c1, cy + ro * s1, z0), (cx + ri * c1, cy + ri * s1, z0)], ("dir", (0.0, 0.0, -1.0)))
        return self


def oriented(md):
    """Every triangle of md as (a, b, c) with cross(b - a, c - a) pointing the way its facing rule says."""
    out = []
    for a, b, c, (mode, ref) in md.t:
        pa, pb, pc = md.v[a], md.v[b], md.v[c]
        n = _cross(_sub(pb, pa), _sub(pc, pa))
        cen = ((pa[0] + pb[0] + pc[0]) / 3.0, (pa[1] + pb[1] + pc[1]) / 3.0, (pa[2] + pb[2] + pc[2]) / 3.0)
        if mode == "dir":
            want = ref
        elif mode in ("out", "in"):
            want = (cen[0] - ref[0], cen[1] - ref[1], 0.0)
            if mode == "in":
                want = (-want[0], -want[1], 0.0)
        else:
            want = _sub(cen, ref)
        out.append((a, b, c) if _dot(n, want) >= 0.0 else (a, c, b))
    return out


MESH_TRIS = {}
MESHES = {}
BOXES = {}
BOUNDS = {}      # part key -> (x0, x1, y0, y1, z0, z1) of its mesh, for the footprint guard


def mesh_asset(name, md):
    """A static mesh asset ASSETS/name from an MD (city_rooftops.mesh_asset, with MD's facing rule)."""
    path = f"{ASSETS}/{name}"
    sm = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if sm is None:
        sm = tools.create_asset(name, ASSETS, unreal.StaticMesh, None)
    if sm is None:
        raise RuntimeError(f"could not create mesh {path}")
    d = unreal.StaticMesh.create_static_mesh_description(sm)
    d.reserve_new_vertices(len(md.v))
    d.reserve_new_vertex_instances(len(md.v))
    d.reserve_new_triangles(len(md.t))
    vi = []
    for (x, y, z), (u, v) in zip(md.v, md.uv):
        vid = d.create_vertex()
        d.set_vertex_position(vid, unreal.Vector(x, y, z))
        ins = d.create_vertex_instance(vid)
        d.set_vertex_instance_uv(ins, unreal.Vector2D(u, v), 0)
        vi.append(ins)
    pg = d.create_polygon_group()
    d.set_polygon_group_material_slot_name(pg, "m")
    for a, b, c in oriented(md):
        d.create_triangle(pg, [vi[a], vi[c], vi[b]] if FLIP else [vi[a], vi[b], vi[c]])
    sm.build_from_static_mesh_descriptions([d], False, False)
    for _ in range(max(1, sm.get_num_sections(0)) - len(sm.static_materials)):
        sm.add_material(unreal.load_asset("/Engine/EngineMaterials/DefaultMaterial"))
    MESH_TRIS[name] = len(md.t)
    return sm


def part_bounds(md):
    xs = [p[0] for p in md.v]
    ys = [p[1] for p in md.v]
    zs = [p[2] for p in md.v]
    return (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))


def register_part(key, md, mk):
    """A part's mesh (built once) and its bounds, under its part key."""
    if key not in MESHES:
        MESHES[key] = mesh_asset("SM_Hwlx_" + "".join(w.capitalize() for w in key.split("_")), md)
        BOUNDS[key] = part_bounds(md)
    return (key, MESHES[key], mk)


BOX_SIZES = {}


def box_mesh(key, sx, sy, sz, e=1.0):
    """A chamfered box mesh sx x sy x sz standing on z 0, cached by key and size."""
    ck = f"{key}_{int(sx)}x{int(sy)}x{int(sz)}"
    if ck not in BOXES:
        BOXES[ck] = mesh_asset("SM_Hwlx_" + "".join(w.capitalize() for w in ck.split("_")),
                              MD().box(-sx / 2.0, sx / 2.0, -sy / 2.0, sy / 2.0, 0.0, sz, e))
        BOUNDS[ck] = (-sx / 2.0, sx / 2.0, -sy / 2.0, sy / 2.0, 0.0, sz)
    return BOXES[ck]


# ================================================================== furniture and architecture meshes
# All local: base z 0, centred, seating faces +x.
PARTS = {}


def tilted_box(sx, sy, sz):
    """A box centred on the origin (pitched by the caller via MD.add, for back cushions)."""
    return MD().box(-sx / 2, sx / 2, -sy / 2, sy / 2, -sz / 2, sz / 2, min(2.0, sx / 4.0))


def m_sofa():
    frame = MD()
    frame.box(-42, 40, -105, 105, 14, 36, 2.0)                       # base
    frame.box(-42, -28, -105, 105, 36, 80, 2.0)                       # back frame
    for sy in (-1.0, 1.0):
        frame.box(-42, 42, (95 if sy > 0 else -105), (105 if sy > 0 else -95), 36, 64, 1.5)   # arms
    steel = MD()
    for sx in (-34.0, 32.0):
        for sy in (-92.0, 92.0):
            steel.box(sx - 3, sx + 3, sy - 3, sy + 3, 0, 14, 0.6)
    fabric = MD()
    for sy in (-51.5, 51.5):                                          # two seat cushions
        fabric.box(-28, 38, sy - 48, sy + 48, 36, 51, 3.0)
        fabric.add(tilted_box(14, 92, 42), (-23, sy, 60), pitch=-12.0)   # back cushions, leaning back
    return [("sofa_frame", frame, "black_metal"), ("sofa_steel", steel, "steel"), ("sofa_fabric", fabric, "fabric_cream")]


def m_lounge_chair():
    frame = MD()
    frame.box(-45, 45, -42, 42, 16, 34, 2.0)                          # seat frame
    for sy in (-42, 42):
        frame.box(-32, 30, sy - 3, sy + 3, 34, 58, 1.2)               # arms
    frame.add(MD().box(-4, 4, -42, 42, -33, 33, 1.5), (-36, 0, 62), pitch=-38.0)  # back shell, tilted
    steel = MD()
    for sx in (-36.0, 36.0):
        for sy in (-34.0, 34.0):
            steel.box(sx - 3, sx + 3, sy - 3, sy + 3, 0, 16, 0.6)
    fabric = MD()
    fabric.box(-18, 44, -38, 38, 34, 48, 3.0)                         # seat cushion
    fabric.add(tilted_box(11, 76, 56), (-27, 0, 63), pitch=-38.0)   # back cushion
    return [("chair_frame", frame, "black_metal"), ("chair_steel", steel, "steel"), ("chair_fabric", fabric, "fabric_sage")]


def m_coffee_table():
    top = MD().box(-62, 62, -31, 31, 40, 46, 1.5)
    legs = MD()
    legs.box(-54, 54, -24, 24, 12, 16, 0.6)                           # lower shelf
    for sx in (-50.0, 50.0):
        for sy in (-20.0, 20.0):
            legs.box(sx - 2.5, sx + 2.5, sy - 2.5, sy + 2.5, 0, 40, 0.4)
    return [("ctable_top", top, "table_top"), ("ctable_frame", legs, "black_metal")]


def m_side_table():
    top = MD().cyl(0.0, 0.0, 52, 57, 30, 24)
    stem = MD().cyl(0.0, 0.0, 6, 52, 4, 16).cyl(0.0, 0.0, 0, 6, 19, 24)
    return [("stable_top", top, "table_top"), ("stable_stem", stem, "black_metal")]


def m_dining_table():
    top = MD().cyl(0.0, 0.0, 72, 78, 58, 32)
    ped = MD().lathe(0.0, 0.0, [(0.0, 27.0), (5.0, 27.0), (8.0, 12.0), (62.0, 9.0), (70.0, 14.0)], 24, top=True)
    return [("dtable_top", top, "white"), ("dtable_ped", ped, "black_metal")]


def m_dining_chair():
    fabric = MD()
    fabric.box(-22, 22, -22, 22, 44, 50, 2.5)                         # seat
    fabric.add(tilted_box(8, 42, 50), (-25, 0, 72), pitch=-10.0)  # backrest
    steel = MD()
    for sx in (-18.0, 18.0):
        for sy in (-18.0, 18.0):
            steel.box(sx - 2, sx + 2, sy - 2, sy + 2, 0, 44, 0.4)
    return [("dchair_fabric", fabric, "fabric_cream"), ("dchair_steel", steel, "steel")]


def m_stool():
    metal = MD()
    metal.cyl(0.0, 0.0, 7, 76, 4.5, 16)                              # stem, base to seat underside
    metal.cyl(0.0, 0.0, 0, 7, 24, 24)                                 # base disc
    metal.tube(0.0, 0.0, 27, 31, 18, 15.5, 24)                        # footring
    for a in (0.0, 90.0, 180.0, 270.0):                               # spokes tying the ring to the stem
        r = math.radians(a)
        metal.bar((0.0, 0.0, 29.0), (16 * math.cos(r), 16 * math.sin(r), 29.0), 3.0)
    seat = MD().cyl(0.0, 0.0, 76, 84, 21, 24)
    back = MD()
    back.add(tilted_box(6, 40, 24), (-20, 0, 95), pitch=-8.0)         # low backrest on the -x side
    back.bar((-19.0, -14.0, 84.0), (-21.0, -12.0, 92.0), 3.0)         # its two supports from the seat edge
    back.bar((-19.0, 14.0, 84.0), (-21.0, 12.0, 92.0), 3.0)
    return [("stool_metal", metal, "black_metal"), ("stool_seat", seat, "fabric_sage"), ("stool_back", back, "black_metal")]


def m_bar_counter(ln):
    body = MD()
    body.box(-35, 35, -ln / 2, ln / 2, 8, 104, 2.0)                   # dark-metal body
    body.box(-30, 30, -ln / 2 + 6, ln / 2 - 6, 0, 8, 0.8)             # kick recess
    fins = MD()
    y = -ln / 2 + 24
    while y <= ln / 2 - 24:                                           # vertical fins proud of the front (+x)
        fins.box(35, 40, y - 3, y + 3, 10, 100, 0.6)
        y += 18.0
    fins.box(38, 44, -ln / 2 + 10, ln / 2 - 10, 22, 27, 0.8)           # footrail
    top = MD().box(-46, 46, -ln / 2 - 6, ln / 2 + 6, 104, 111, 1.5)   # stone top, overhang both faces
    return [(f"bar_body{int(ln)}", body, "black_metal"), (f"bar_fins{int(ln)}", fins, "steel"),
            (f"bar_top{int(ln)}", top, "table_top")]


def m_back_bar(ln):
    frame = MD()
    for sy in (-1.0, 1.0):                                            # end panels
        frame.box(-20, 20, sy * (ln / 2 - 5) - 5, sy * (ln / 2 - 5) + 5, 0, 212, 1.5)
    frame.box(-20, -16, -ln / 2, ln / 2, 0, 212, 0.8)                 # back panel
    frame.box(-20, 20, -ln / 2, ln / 2, 206, 214, 1.2)                # top
    shelves = MD()
    for z in (58, 108, 158):                                          # three bottle shelves
        shelves.box(-16, 17, -ln / 2 + 6, ln / 2 - 6, z, z + 4, 0.6)
    strip = MD().box(14, 17, -ln / 2 + 10, ln / 2 - 10, 196, 199, 0.5)   # warm strip under the top
    return [(f"back_frame{int(ln)}", frame, "black_metal"), (f"back_shelf{int(ln)}", shelves, "dark_stone"),
            (f"back_strip{int(ln)}", strip, "shelf_glow")]


def m_bottle():
    prof = [(0.0, 4.2), (20.0, 4.2), (24.0, 3.4), (29.0, 1.5), (32.0, 1.3)]
    return [("bottle", MD().lathe(0.0, 0.0, prof, 12, top=True), None)]   # colour set per batch


def m_fruit():
    return [("fruit", MD().lathe(0.0, 0.0, [(0.0, 1.0), (3.0, 7.0), (9.0, 11.0), (15.0, 11.0), (21.0, 7.0),
                                           (24.0, 1.0)], 12, top=True), None)]


def m_pergola(span_y, span_x):
    posts = MD()
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            posts.box(sx * span_x / 2 - 7, sx * span_x / 2 + 7, sy * span_y / 2 - 7, sy * span_y / 2 + 7, 0, 282, 1.2)
    beams = MD()
    for sy in (-1.0, 1.0):                                            # front/back beams along x (full width)
        beams.box(-span_x / 2 - 10, span_x / 2 + 10, sy * span_y / 2 - 8, sy * span_y / 2 + 8, 272, 290, 1.2)
    for sx in (-1.0, 1.0):                                            # side beams along y, butted between the front/back
        beams.box(sx * span_x / 2 - 8, sx * span_x / 2 + 8, -span_y / 2 + 8, span_y / 2 - 8, 272, 290, 1.2)
    slats = MD()
    x = -span_x / 2 - 6
    while x <= span_x / 2 + 6:                                        # slats across x, gaps between
        slats.box(x, x + 9, -span_y / 2 - 14, span_y / 2 + 14, 290, 298, 0.8)
        x += 34.0
    return [(f"perg_post{int(span_x)}x{int(span_y)}", posts, "black_metal"),
            (f"perg_beam{int(span_x)}x{int(span_y)}", beams, "black_metal"),
            (f"perg_slat{int(span_x)}x{int(span_y)}", slats, "dark_stone")]


def m_umbrella(canopy_mat):
    base = MD().cyl(0.0, 0.0, 0, 10, 27, 24)
    pole = MD().cyl(0.0, 0.0, 8, 240, 3.2, 12)
    canopy = MD().lathe(0.0, 0.0, [(230.0, 176.0), (242.0, 122.0), (252.0, 62.0), (260.0, 10.0)], 12,
                        top=True, bottom=True)   # bottom cap: the liner, so the canopy reads from below
    canopy.cyl(0.0, 0.0, 258, 270, 2.2, 8)
    return [("umb_base", base, "dark_stone"), ("umb_pole", pole, "steel"), ("umb_canopy", canopy, canopy_mat)]


def m_planter_long(ln=240):
    stone = MD().box(-ln / 2, ln / 2, -27, 27, 0, 52, 2.0)
    cope = MD()
    cope.box(-ln / 2 - 3, ln / 2 + 3, -33, -27, 52, 58, 0.8)
    cope.box(-ln / 2 - 3, ln / 2 + 3, 27, 33, 52, 58, 0.8)
    cope.box(-ln / 2 - 3, -ln / 2 + 3, -27, 27, 52, 58, 0.8)
    cope.box(ln / 2 - 3, ln / 2 + 3, -27, 27, 52, 58, 0.8)
    soil = MD().box(-ln / 2 + 4, ln / 2 - 4, -23, 23, 48, 54, 0.5)
    return [(f"planter_stone{int(ln)}", stone, "planter"), (f"planter_cope{int(ln)}", cope, "stone"),
            (f"planter_soil{int(ln)}", soil, "soil")]


def m_planter_box(s=95):
    stone = MD().box(-s / 2, s / 2, -s / 2, s / 2, 0, 52, 2.0)
    cope = MD()
    cope.box(-s / 2 - 3, s / 2 + 3, -s / 2 - 3, -s / 2 + 3, 52, 58, 0.8)
    cope.box(-s / 2 - 3, s / 2 + 3, s / 2 - 3, s / 2 + 3, 52, 58, 0.8)
    cope.box(-s / 2 - 3, -s / 2 + 3, -s / 2 + 3, s / 2 - 3, 52, 58, 0.8)
    cope.box(s / 2 - 3, s / 2 + 3, -s / 2 + 3, s / 2 - 3, 52, 58, 0.8)
    soil = MD().box(-s / 2 + 5, s / 2 - 5, -s / 2 + 5, s / 2 - 5, 48, 54, 0.5)
    return [(f"pbox_stone{int(s)}", stone, "planter"), (f"pbox_cope{int(s)}", cope, "stone"),
            (f"pbox_soil{int(s)}", soil, "soil")]


def m_lounger():
    frame = MD()
    frame.box(-92, 92, -32, 32, 22, 30, 1.2)                          # white frame deck
    for sx in (-78.0, 78.0):
        for sy in (-26.0, 26.0):
            frame.box(sx - 4, sx + 4, sy - 4, sy + 4, 0, 22, 0.6)
    fabric = MD()
    fabric.box(-90, 90, -29, 29, 30, 39, 2.5)                         # mattress
    fabric.add(tilted_box(58, 54, 9), (-66, 0, 54), pitch=-32.0)  # raised head section
    fabric.box(-88, -62, -17, 17, 39, 47, 2.5)                        # pillow, flat at the head end
    return [("lounge_frame", frame, "white"), ("lounge_fabric", fabric, "fabric_white")]


def m_cabana():
    posts = MD()
    for sx in (-112.0, 112.0):
        for sy in (-86.0, 86.0):
            posts.box(sx - 4, sx + 4, sy - 4, sy + 4, 0, 232, 0.8)
    roof = MD().box(-128, 128, -102, 102, 232, 240, 3.0)
    curtains = MD()
    curtains.box(-114, -110, -86, 86, 24, 230, 0.5)                   # back curtain (-x)
    curtains.box(-114, 40, 82, 86, 24, 230, 0.5)                      # side curtain (+y, partial)
    bed = MD()
    bed.box(-98, 98, -72, 72, 18, 30, 1.5)                            # daybed base
    matt = MD().box(-94, 94, -68, 68, 30, 43, 3.0)
    matt.box(-92, -58, -30, -4, 43, 52, 2.5)                          # pillows at the head (-x)
    matt.box(-92, -58, 4, 30, 43, 52, 2.5)
    return [("cab_post", posts, "black_metal"), ("cab_roof", roof, "fabric_white"),
            ("cab_curtain", curtains, "fabric_white"), ("cab_bed", bed, "white"), ("cab_matt", matt, "fabric_cream")]


def m_bench(ln=200):
    top = MD().box(-20, 20, -ln / 2, ln / 2, 42, 49, 1.5)
    legs = MD()
    for sy in (-1.0, 1.0):
        legs.box(-16, 16, sy * (ln / 2 - 22) - 7, sy * (ln / 2 - 22) + 7, 0, 42, 1.0)
    return [(f"bench_top{int(ln)}", top, "stone"), (f"bench_leg{int(ln)}", legs, "black_metal")]


def m_sign_panel(ln):
    return [(f"sign{int(ln)}", MD().box(-3, 3, -ln / 2, ln / 2, -32, 64, 0.8), "dark_stone")]


def m_festoon_pole():
    return [("fpole", MD().cyl(0.0, 0.0, 0, 6, 16, 16).cyl(0.0, 0.0, 6, 312, 3.6, 12).cyl(0.0, 0.0, 306, 318, 6, 12),
             "black_metal")]


def m_bulb():
    bulb = MD().lathe(0.0, 0.0, [(0.0, 1.2), (3.0, 4.4), (7.0, 4.8), (11.0, 2.6), (13.0, 1.2)], 10, top=False)
    return [("bulb", bulb, "glow")]


def m_deck(w, d):
    """Pavers (110 cm module, 2 cm joints, 5 cm thick) and a dark border strip, for a w x d terrace."""
    pave = MD()
    nx = max(1, int(round(w / 110.0)))
    ny = max(1, int(round(d / 110.0)))
    pw, pd = w / nx, d / ny
    for i in range(nx):
        for j in range(ny):
            x0, y0 = -w / 2 + i * pw, -d / 2 + j * pd
            pave.box(x0 + 1, x0 + pw - 1, y0 + 1, y0 + pd - 1, 0, 5, 0.4)
    border = MD()
    bw = 22.0
    border.box(-w / 2, w / 2, -d / 2, -d / 2 + bw, 0, 6, 0.5)
    border.box(-w / 2, w / 2, d / 2 - bw, d / 2, 0, 6, 0.5)
    border.box(-w / 2, -w / 2 + bw, -d / 2 + bw, d / 2 - bw, 0, 6, 0.5)
    border.box(w / 2 - bw, w / 2, -d / 2 + bw, d / 2 - bw, 0, 6, 0.5)
    return [(f"deck_pave{int(w)}x{int(d)}", pave, "pavers"), (f"deck_bord{int(w)}x{int(d)}", border, "paver_border")]


def m_rail(w, d):
    """Glass rail round a w x d deck, inset 12 cm from the deck edge: posts, glass panes, shoe and top rail.
    Built from z 0 (placed on the paver tops). Corner posts are placed once."""
    inset = 12.0
    hw, hd = w / 2 - inset, d / 2 - inset
    corners = [(-hw, -hd), (hw, -hd), (hw, hd), (-hw, hd)]
    sides = []
    for k in range(4):
        p0, p1 = corners[k], corners[(k + 1) % 4]
        ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        n = max(2, int(round(ln / 145.0)) + 1)
        pts = [(p0[0] + (p1[0] - p0[0]) * i / (n - 1), p0[1] + (p1[1] - p0[1]) * i / (n - 1)) for i in range(n - 1)]
        sides.append((p0, p1, pts))
    posts, shoe, top_rail = MD(), MD(), MD()
    glass = MD()
    placed_posts = set()
    for p0, p1, pts in sides:
        allpts = pts + [p1]
        for (x, y) in allpts:
            key = (round(x), round(y))
            if key not in placed_posts:
                posts.box(x - 3, x + 3, y - 3, y + 3, 0, 112, 0.6)
                placed_posts.add(key)
        for a, b in zip(allpts[:-1], allpts[1:]):
            # shoe + top rail + glass between consecutive posts (butt edge to edge, 1 cm gaps at the posts)
            horiz = abs(b[0] - a[0]) > abs(b[1] - a[1])
            if horiz:
                x0, x1 = min(a[0], b[0]) + 4, max(a[0], b[0]) - 4
                shoe.box(x0, x1, a[1] - 4, a[1] + 4, 0, 13, 0.5)
                top_rail.box(x0, x1, a[1] - 4.5, a[1] + 4.5, 106, 113, 0.8)
                glass.box(x0, x1, a[1] - 0.7, a[1] + 0.7, 13, 106, 0.3)
            else:
                y0, y1 = min(a[1], b[1]) + 4, max(a[1], b[1]) - 4
                shoe.box(a[0] - 4, a[0] + 4, y0, y1, 0, 13, 0.5)
                top_rail.box(a[0] - 4.5, a[0] + 4.5, y0, y1, 106, 113, 0.8)
                glass.box(a[0] - 0.7, a[0] + 0.7, y0, y1, 13, 106, 0.3)
    for (qx, qy) in corners:                                          # corner caps butt the rail segments edge to edge
        top_rail.box(qx - 4, qx + 4, qy - 4, qy + 4, 106, 113, 0.8)
    return [(f"rail_post{int(w)}x{int(d)}", posts, "black_metal"), (f"rail_glass{int(w)}x{int(d)}", glass, "glass"),
            (f"rail_shoe{int(w)}x{int(d)}", shoe, "black_metal"), (f"rail_top{int(w)}x{int(d)}", top_rail, "steel")]


def m_pool(w=1300, d=620):
    """Raised pool: perimeter walls in pale stone, pale inner faces, wide coping strips round an open centre,
    water slab below the coping (the water shows; nothing is buried in a solid deck)."""
    t = 26.0
    k = f"{int(w)}x{int(d)}"
    walls = MD()
    walls.box(-w / 2, w / 2, -d / 2, -d / 2 + t, 0, 42, 1.5)
    walls.box(-w / 2, w / 2, d / 2 - t, d / 2, 0, 42, 1.5)
    walls.box(-w / 2, -w / 2 + t, -d / 2 + t, d / 2 - t, 0, 42, 1.5)
    walls.box(w / 2 - t, w / 2, -d / 2 + t, d / 2 - t, 0, 42, 1.5)
    inner = MD()
    it = 3.0
    inner.box(-w / 2 + t, w / 2 - t, -d / 2 + t, -d / 2 + t + it, 0, 42, 0.3)
    inner.box(-w / 2 + t, w / 2 - t, d / 2 - t - it, d / 2 - t, 0, 42, 0.3)
    inner.box(-w / 2 + t, -w / 2 + t + it, -d / 2 + t, d / 2 - t, 0, 42, 0.3)
    inner.box(w / 2 - t - it, w / 2 - t, -d / 2 + t, d / 2 - t, 0, 42, 0.3)
    coping = MD()
    cw = 40.0
    coping.box(-w / 2 - 6, w / 2 + 6, -d / 2 - 6, -d / 2 - 6 + cw, 42, 49, 1.2)
    coping.box(-w / 2 - 6, w / 2 + 6, d / 2 + 6 - cw, d / 2 + 6, 42, 49, 1.2)
    coping.box(-w / 2 - 6, -w / 2 - 6 + cw, -d / 2 + cw, d / 2 - cw, 42, 49, 1.2)
    coping.box(w / 2 + 6 - cw, w / 2 + 6, -d / 2 + cw, d / 2 - cw, 42, 49, 1.2)
    water = MD().box(-w / 2 + t + it, w / 2 - t - it, -d / 2 + t + it, d / 2 - t - it, 4, 34, 0.5)
    floor = MD().box(-w / 2 + t + it, w / 2 - t - it, -d / 2 + t + it, d / 2 - t - it, 0, 4, 0.3)
    ladder = MD()
    for sx in (-1.0, 1.0):                                            # grab rails at the east end, over the coping
        ladder.bar((w / 2 - t - 14, sx * 24, 30.0), (w / 2 - t - 14, sx * 24, 78.0), 3.2)
        ladder.bar((w / 2 - t - 14, sx * 24, 78.0), (w / 2 - 4, sx * 24, 78.0), 3.2)
        ladder.bar((w / 2 - 4, sx * 24, 78.0), (w / 2 - 4, sx * 24, 44.0), 3.2)
    for z in (38.0, 56.0):
        ladder.bar((w / 2 - t - 14, -24, z), (w / 2 - t - 14, 24, z), 2.6)
    return [(f"pool_wall{k}", walls, "stone_mid"), (f"pool_inner{k}", inner, "stone"),
            (f"pool_cope{k}", coping, "stone"), (f"pool_water{k}", water, "water"),
            (f"pool_floor{k}", floor, "stone"), (f"pool_ladder{k}", ladder, "steel")]


def m_tea_table():
    """A low round tea table with a teapot and two cups and saucers on it."""
    top = MD().lathe(0.0, 0.0, [(28.0, 42.0), (32.0, 42.0), (36.0, 40.0)], 20, top=True)
    ped = MD().cyl(0.0, 0.0, 4, 28, 5, 12).cyl(0.0, 0.0, 0, 4, 20, 16)
    pot = MD().lathe(0.0, 0.0, [(36.0, 12.0), (39.0, 15.0), (47.0, 16.0), (53.0, 13.0), (56.0, 8.0), (58.0, 5.0),
                               (59.0, 2.5)], 16, top=True)
    pot.bar((13.0, 0.0, 46.0), (20.0, 0.0, 52.0), 2.0)                # spout
    pot.bar((-13.0, 0.0, 50.0), (-19.0, 0.0, 44.0), 2.0)              # handle
    cups = MD()
    for (ox, oy) in ((24.0, 14.0), (-20.0, 18.0)):
        cups.cyl(ox, oy, 36.5, 37.5, 7.5, 12)                         # saucer
        cups.lathe(ox, oy, [(37.5, 3.0), (42.5, 4.5), (44.0, 3.6)], 12, top=False)   # cup
    return [("teatable_top", top, "stone"), ("teatable_ped", ped, "black_metal"),
            ("teapot", pot, "white"), ("teacup", cups, "white")]


def m_cushion():
    c = MD().box(-30, 30, -30, 30, 0, 13, 4.0)
    c.bar((0.0, -14.0, 13.0), (0.0, 14.0, 13.0), 1.0)
    return [("cushion", c, "fabric_sage")]


def m_lantern():
    base = MD().cyl(0.0, 0.0, 0, 4, 18, 16)
    post = MD().cyl(0.0, 0.0, 4, 96, 3.5, 12)
    glow = MD().cyl(0.0, 0.0, 100, 128, 10, 12)
    frame = MD()
    for (sx, sy) in ((1.0, 1.0), (1.0, -1.0), (-1.0, 1.0), (-1.0, -1.0)):
        frame.box(sx * 13 - 1.2, sx * 13 + 1.2, sy * 13 - 1.2, sy * 13 + 1.2, 96, 132, 0.4)
    frame.box(-14, 14, -14, 14, 132, 136, 0.6)                        # cap
    frame.box(-14, 14, -14, 14, 92, 96, 0.6)                          # collar
    return [("lantern_base", base, "black_metal"), ("lantern_post", post, "black_metal"),
            ("lantern_glow", glow, "lantern"), ("lantern_frame", frame, "black_metal")]


def m_steam_vent():
    rim = MD().tube(0.0, 0.0, 0, 26, 70, 52, 28)
    water = MD().cyl(0.0, 0.0, 2, 20, 50, 24)
    glow = MD().tube(0.0, 0.0, 24, 27, 50, 45, 24)
    steam = MD()
    for (ox, oy, h, r) in ((0.0, 0.0, 150.0, 24.0), (12.0, 8.0, 110.0, 16.0), (-10.0, -9.0, 125.0, 14.0)):
        steam.lathe(ox, oy, [(24.0, r), (h * 0.45, r * 0.8), (h * 0.8, r * 0.45), (h, r * 0.12)], 14, top=False)
    return [("vent_rim", rim, "stone_mid"), ("vent_water", water, "water"),
            ("vent_steam", steam, "jet"), ("vent_glow", glow, "glow")]


def m_juice_press():
    body = MD()
    body.box(-30, 30, 4, 22, 0, 80, 1.5)                              # back mass
    body.box(-30, -16, -22, 22, 0, 80, 1.5)                           # west cheek
    body.box(16, 30, -22, 22, 0, 80, 1.5)                             # east cheek
    top = MD().box(-34, 34, -26, 26, 80, 88, 1.5)
    hopper = MD().lathe(0.0, 0.0, [(88.0, 6.0), (96.0, 20.0), (104.0, 26.0)], 16, top=False)
    glass = MD().box(-14, 14, -18, -16, 26, 74, 1.0)
    juice = MD().box(-12, 12, -16, -14, 28, 60, 0.5)
    spout = MD().bar((30.0, 0.0, 36.0), (44.0, 0.0, 32.0), 4.0)
    lever = MD().bar((-10.0, 0.0, 88.0), (-10.0, 0.0, 118.0), 3.0)
    return [("press_body", body, "steel"), ("press_top", top, "steel"), ("press_hopper", hopper, "steel"),
            ("press_glass", glass, "glass"), ("press_juice", juice, "fruit_amber"), ("press_spout", spout, "steel"),
            ("press_lever", lever, "black_metal")]


def m_fruit_crate():
    frame = MD()
    for sx in (-1.0, 1.0):
        frame.box(sx * 34 - 2, sx * 34 + 2, -26, 26, 0, 12, 0.5)
    for sy in (-1.0, 1.0):
        frame.box(-34, 34, sy * 26 - 2, sy * 26 + 2, 0, 12, 0.5)
    frame.box(-34, 34, -26, 26, 0, 3, 0.5)
    return [("crate", frame, "stone_mid")]


def m_tea_counter(ln=300):
    body = MD().box(-28, 28, -ln / 2, ln / 2, 0, 92, 1.5)
    top = MD().box(-34, 34, -ln / 2 - 4, ln / 2 + 4, 92, 98, 1.0)
    shelf = MD().box(-18, -12, -ln / 2, ln / 2, 120, 124, 0.5)
    risers = MD()
    for sy in (-1.0, 1.0):
        risers.box(-18, -12, sy * (ln / 2 - 4) - 2, sy * (ln / 2 - 4) + 2, 98, 120, 0.5)
    glow = MD().box(28.2, 31.0, -ln / 2 + 10, ln / 2 - 10, 50, 90, 0.4)
    return [(f"tc_body{int(ln)}", body, "stone"), (f"tc_top{int(ln)}", top, "table_top"),
            (f"tc_shelf{int(ln)}", shelf, "dark_stone"), (f"tc_riser{int(ln)}", risers, "black_metal"),
            (f"tc_glow{int(ln)}", glow, "counter_glow")]


def m_kettle():
    body = MD().lathe(0.0, 0.0, [(0.0, 12.0), (4.0, 14.0), (16.0, 15.0), (22.0, 11.0), (24.0, 7.0), (26.0, 3.0)], 16,
                      top=True)
    spout = MD().bar((12.0, 0.0, 12.0), (20.0, 0.0, 22.0), 2.2)
    handle = MD().bar((-10.0, 0.0, 24.0), (-4.0, 0.0, 34.0), 2.0)
    return [("kettle_body", body, "steel"), ("kettle_spout", spout, "steel"), ("kettle_handle", handle, "black_metal")]


def m_fountain_low():
    outer = MD().lathe(0.0, 0.0, [(0.0, 180.0), (34.0, 180.0), (40.0, 172.0)], 28, top=False)
    inner = MD().lathe(0.0, 0.0, [(0.0, 138.0), (32.0, 138.0)], 28, top=False, inner=True)
    rim = MD().tube(0.0, 0.0, 34, 40, 180, 172, 28)
    water = MD().disc(0.0, 0.0, 26, 136, 28)
    col = MD().cyl(0.0, 0.0, 20, 88, 16, 20)
    bowl = MD().lathe(0.0, 0.0, [(88.0, 20.0), (94.0, 62.0), (100.0, 66.0), (102.0, 18.0)], 20, top=False)
    bowl_w = MD().disc(0.0, 0.0, 99.0, 52.0, 20)
    jet = MD().lathe(0.0, 0.0, [(100.0, 7.0), (130.0, 4.0), (152.0, 1.0)], 10, top=False)
    return [("fountain_outer", outer, "stone_mid"), ("fountain_inner", inner, "stone"),
            ("fountain_rim", rim, "stone"), ("fountain_water", water, "water"),
            ("fountain_col", col, "stone"), ("fountain_bowl", bowl, "stone"),
            ("fountain_bowl_water", bowl_w, "water"), ("fountain_jet", jet, "jet")]


# ------------------------------------------------------------------ pieces
PIECES = {
    "sofa": m_sofa, "lounge_chair": m_lounge_chair, "coffee_table": m_coffee_table,
    "side_table": m_side_table, "dining_table": m_dining_table, "dining_chair": m_dining_chair,
    "stool": m_stool, "planter_long": m_planter_long, "planter_box": m_planter_box, "lounger": m_lounger,
    "cabana": m_cabana, "bench": m_bench, "festoon_pole": m_festoon_pole, "bulb": m_bulb,
    "umbrella": lambda: m_umbrella("fabric_cream"), "umbrella_sage": lambda: m_umbrella("fabric_sage"),
    "bottle": m_bottle, "fruit": m_fruit, "tea_table": m_tea_table, "cushion": m_cushion,
    "lantern": m_lantern, "steam_vent": m_steam_vent, "juice_press": m_juice_press,
    "fruit_crate": m_fruit_crate, "kettle": m_kettle, "fountain_low": m_fountain_low,
}
for _ln in (400, 600):
    PIECES[f"bar{_ln}"] = (lambda ln: (lambda: m_bar_counter(ln)))(_ln)
    PIECES[f"backbar{_ln}"] = (lambda ln: (lambda: m_back_bar(ln)))(_ln)
for _ln in (300, 400, 600):
    PIECES[f"tea_counter{_ln}"] = (lambda ln: (lambda: m_tea_counter(ln)))(_ln)
for _ln in (420, 600):
    PIECES[f"sign{_ln}"] = (lambda ln: (lambda: m_sign_panel(ln)))(_ln)
for (_sy, _sx) in ((360.0, 900.0), (520.0, 700.0)):
    PIECES[f"pergola{int(_sx)}x{int(_sy)}"] = (lambda sy, sx: (lambda: m_pergola(sy, sx)))(_sy, _sx)
for (_pw, _pd) in ((1000.0, 520.0),):
    PIECES[f"pool{int(_pw)}x{int(_pd)}"] = (lambda w, d: (lambda: m_pool(w, d)))(_pw, _pd)


def _piece(name, parts):
    """Register a piece's parts (mesh + material key), each under its own part key."""
    if name not in PARTS:
        PARTS[name] = [register_part(k, md, mk) for k, md, mk in parts]
    return name


def build_pieces():
    for name, fn in PIECES.items():
        _piece(name, fn())
    log(f"meshes: {len(MESH_TRIS)} parts ({sum(MESH_TRIS.values())} triangles)")


def deck_piece(w, d):
    key = f"deck{int(w)}x{int(d)}"
    if key not in PARTS:
        _piece(key, m_deck(w, d))
    return key


def rail_piece(w, d):
    key = f"rail{int(w)}x{int(d)}"
    if key not in PARTS:
        _piece(key, m_rail(w, d))
    return key


# ------------------------------------------------------------------ the footprint guard
FOOT = {}        # piece -> (x0, x1, y0, y1) at the ground, filled from the part bounds


def piece_foot(piece):
    """Ground footprint of a piece: the bbox of the parts that start at the ground (posts, legs, base).
    None when the piece is all overhead (a pergola's beams, a sign panel)."""
    if piece in FOOT:
        return FOOT[piece]
    x0 = y0 = 1e9
    x1 = y1 = -1e9
    any_ = False
    for key, _sm, _mk in PARTS[piece]:
        bb = BOUNDS[key]
        if bb[4] > 30.0:            # part starts above the ground: overhead (canopy, beams, top, backrest)
            continue
        any_ = True
        x0, x1, y0, y1 = min(x0, bb[0]), max(x1, bb[1]), min(y0, bb[2]), max(y1, bb[3])
    FOOT[piece] = (x0, x1, y0, y1) if any_ else None
    return FOOT[piece]


def _rect_at(r, ox, oy, yaw, lx, ly):
    """A local rect (x0, x1, y0, y1) moved to (lx, ly) and turned yaw, as an axis-aligned world rect."""
    corners = [rel(lx, ly, yaw, x, y) for x in (r[0], r[1]) for y in (r[2], r[3])]
    xs = [c[0] for c in corners]
    ys = [c[1] for c in corners]
    return (ox + min(xs), ox + max(xs), oy + min(ys), oy + max(ys))


def rects_overlap(a, b, tol=0.5):
    return a[0] < b[1] - tol and b[0] < a[1] - tol and a[2] < b[3] - tol and b[2] < a[3] - tol


class Frame:
    """A local frame on a terrace: lx forward, ly left, z up from the terrace top. put() places a piece and
    checks its ground footprint against everything already placed (no two pieces in the same space)."""

    def __init__(self, b, ox, oy, oz, yaw=0.0, bounds=None, rail=False):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw
        self.bounds = bounds
        self.rail = rail          # the terrace edge stands over 1 m of plinth: glass rail on every edge
        self.used = []

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)

    def put(self, piece, lx, ly, z=0.0, yaw=0.0, s=1.0, solid=True, what=""):
        x, y = self.world(lx, ly)
        if solid:
            foot = piece_foot(piece)
            if foot is not None:
                r = _rect_at(foot, x, y, self.yaw + yaw, 0.0, 0.0)
                for u in self.used:
                    if rects_overlap(r, u):
                        raise RuntimeError(f"{piece} at ({lx:.0f},{ly:.0f}) [{r[0]:.0f},{r[1]:.0f},{r[2]:.0f},{r[3]:.0f}] overlaps [{u[0]:.0f},{u[1]:.0f},{u[2]:.0f},{u[3]:.0f}] {what}")
                if self.bounds is not None:
                    bx, by = self.bounds
                    wx, wy = self.world(0.0, 0.0)
                    half_x = abs(math.cos(math.radians(self.yaw))) * bx / 2.0 + \
                        abs(math.sin(math.radians(self.yaw))) * by / 2.0
                    half_y = abs(math.sin(math.radians(self.yaw))) * bx / 2.0 + \
                        abs(math.cos(math.radians(self.yaw))) * by / 2.0
                    if r[0] < wx - half_x - 1 or r[1] > wx + half_x + 1 or r[2] < wy - half_y - 1 \
                            or r[3] > wy + half_y + 1:
                        raise RuntimeError(f"{piece} at ({lx:.0f},{ly:.0f}) runs off the terrace {what}")
                self.used.append(r)
        place(self.b, piece, x, y, self.oz + z, self.yaw + yaw, s)

    def text(self, label, s, lx, ly, z, yaw=0.0, size=48.0):
        x, y = self.world(lx, ly)
        self.b.text(f"{label}_{len(self.b.texts)}", s, x, y, self.oz + z, self.yaw + yaw, size)

    def light(self, label, lx, ly, z, cd, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(f"{label}_{LIGHTS[0] + len(self.b.lights)}", x, y, self.oz + z, cd, radius, rgb)

    def cube(self, key, mk, lx, ly, z0, z1, sx, sy, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.cube(key, mk, x, y, self.oz + z0, self.oz + z1, sx, sy, self.yaw + yaw)

    def boxm(self, key, mk, lx, ly, z0, z1, sx, sy, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.mesh(key, box_mesh(key, sx, sy, z1 - z0), mk, x, y, self.oz + z0, self.yaw + yaw)


def place(b, piece, x, y, z, yaw=0.0, s=1.0):
    for key, sm, mk in PARTS[piece]:
        b.mesh(key, sm, mk, x, y, z, yaw, s, no_shadow=(mk in NO_SHADOW_MATS))
    bump(piece)


# ------------------------------------------------------------------ planting, lights, signs, wires
_palm = [None]
_shrub = [None]


def place_palm(f, lx, ly, z, s=1.0):
    if _palm[0] is None:
        _palm[0] = unreal.load_asset(PALM)
    if _palm[0] is None:
        log(f"  {PALM} not found: no palm at ({lx:.0f},{ly:.0f})")
        return
    x, y = f.world(lx, ly)
    f.b.mesh("palm", _palm[0], None, x, y, z, random.Random(int(x * 5 + y * 11) & 0x7FFFFFFF).uniform(0, 360), s)
    bump("palms")


def place_shrub(f, lx, ly, z, s=0.6):
    if _shrub[0] is None:
        _shrub[0] = unreal.load_asset(SHRUB)
    if _shrub[0] is None:
        log(f"  {SHRUB} not found: no shrub at ({lx:.0f},{ly:.0f})")
        return
    x, y = f.world(lx, ly)
    f.b.mesh("shrub", _shrub[0], None, x, y, z, random.Random(int(x * 3 + y * 7 + z) & 0x7FFFFFFF).uniform(0, 360), s)
    bump("shrubs")


def hedge_planter(f, lx, ly, z, n=3):
    """A planter box with clipped shrubs on its soil."""
    f.put("planter_box", lx, ly, z)
    for k in range(n):
        off = (k - (n - 1) / 2.0) * 22.0
        place_shrub(f, lx + off, ly, z + 54.0, 0.55)


def bottle_row(b, cx, cy, z, yaw, ln, shelf_z, rng, mats=("fruit_amber", "fruit_green", "fruit_pale")):
    """A row of lit bottles on one back-bar shelf. The shelf runs along local y; front faces local +x."""
    n = max(4, int(ln // 55))
    for i in range(n):
        ly = -ln / 2 + 40 + (ln - 80) * (i + 0.5) / n + rng.uniform(-6, 6)
        wx, wy = rel(cx, cy, yaw, 2, ly)
        b.mesh("bottle", PARTS["bottle"][0][1], mats[rng.randrange(len(mats))], wx, wy, z + shelf_z + 4, yaw,
               rng.uniform(0.9, 1.1), no_shadow=True)
    bump("bottles", n)


def festoon_wires(f, pts, key, sag=45.0):
    """Catenary wires between festoon pole tops with warm bulbs along them (the wire is a bar mesh, built in the
    venue frame so a turned venue turns its wires too)."""
    ox, oy = f.world(0.0, 0.0)

    def W(p):
        x, y = f.world(p[0], p[1])
        return (x - ox, y - oy, p[2])
    wires = MD()
    for (p0, p1) in zip(pts[:-1], pts[1:]):
        steps = max(4, int(math.hypot(p1[0] - p0[0], p1[1] - p0[1]) / 60.0))
        prev = p0
        for i in range(1, steps + 1):
            t = i / float(steps)
            p = (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t,
                 p0[2] + (p1[2] - p0[2]) * t - sag * 4.0 * t * (1.0 - t))
            wires.bar(W(prev), W(p), 1.1)
            if i < steps:
                wx, wy = f.world(p[0], p[1])
                f.b.mesh("bulb", PARTS["bulb"][0][1], "glow", wx, wy, f.oz + p[2] - 13, 0.0, 1.0,
                         no_shadow=True)
                bump("bulbs")
            prev = p
    if wires.t:
        name = "SM_Hwlx_Wire_" + "".join(w.capitalize() for w in key.split("_"))
        if name not in MESHES:
            MESHES[name] = mesh_asset(name, wires)
        f.b.mesh("wire_" + key, MESHES[name], "black_metal", ox, oy, f.oz, 0.0, no_shadow=True)
        bump("wire runs")


def festoon(f, lx, ly, z, w, d, yaw=0.0, key="f"):
    """Four festoon poles at the corners of a w x d area, wires round it and across, warm bulbs."""
    sf = f.sub(lx, ly, yaw, z)
    corners = ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))
    for (px, py) in corners:
        sf.put("festoon_pole", px, py, 0.0, solid=False)
    tops = [(px, py, 312.0) for (px, py) in corners]
    festoon_wires(sf, tops + [tops[0]], key)
    sf.light(f"festoon_light_{int(lx)}_{int(ly)}", 0.0, 0.0, 300.0, 700.0, 1100.0)


def terrace_shell(f, w, d, rail=False):
    """The paved terrace floor, and a glass rail on every edge when the terrace sits over 1 m up."""
    f.put(deck_piece(w, d), 0.0, 0.0, z=-5.0, solid=False)
    if rail or f.rail:
        f.put(rail_piece(w, d), 0.0, 0.0, z=0.0, solid=False)


# ================================================================== the places
# Every builder works in a Frame whose origin is the terrace top, +x forward, +y left, inside a w x d terrace.
def build_juice_bar(f, rng, name):
    """A juice bar: a finned counter with stools, a back bar with fruit bottles, a cold press on its stand,
    fruit crates, a lounge pair, planting, festoon lights and a lit sign."""
    w, d = 1200.0, 900.0
    terrace_shell(f, w, d)
    # back bar and counter along the back edge, guests on the -y side
    f.put("backbar600", 0.0, 360.0, 0.0, yaw=-90.0)
    f.put("bar600", 0.0, 215.0, 0.0, yaw=-90.0)
    for k in range(4):
        f.put("stool", -198.0 + k * 132.0, 92.0, 0.0, yaw=90.0)
    for sz in (62.0, 112.0, 162.0):
        bottle_row(f.b, *f.world(0.0, 360.0), f.oz, -90.0, 600.0, sz, rng)
    # cold press on its stone stand, fruit crates beside it
    f.boxm("press_stand", "stone", 430.0, 250.0, 0.0, 58.0, 120.0, 90.0)
    f.put("juice_press", 430.0, 250.0, 58.0)
    f.put("fruit_crate", 430.0, 120.0, 0.0)
    for k in range(5):
        f.b.mesh("fruit", PARTS["fruit"][0][1], ("fruit_amber", "fruit_green", "fruit_pale")[k % 3],
                 *f.world(400.0 + (k % 3) * 22.0, 110.0 + (k // 3) * 20.0), 6.0, 0.0, 1.0)   # down in the crate, not floating over it
    # lounge pair at the front-west corner, facing each other over a coffee table
    f.put("sofa", -400.0, -230.0, 0.0)
    f.put("coffee_table", -250.0, -230.0, 0.0)
    f.put("lounge_chair", -110.0, -230.0, 0.0, yaw=180.0)
    # planting along the open edges (the entrance gap is at the front-east)
    for lx in (-520.0, -260.0, 260.0, 420.0):
        hedge_planter(f, lx, -400.0, 0.0, 2)
    hedge_planter(f, 540.0, 120.0, 0.0, 2)
    # pergola over the bar with the sign on its front beam
    f.put("pergola900x360", 0.0, 260.0, 0.0, yaw=0.0, solid=False)
    f.put("sign420", 0.0, 66.0, 250.0, yaw=-90.0, solid=False)
    f.text("juice_sign", name.upper(), 0.0, 60.0, 264.0, yaw=-90.0, size=40.0)
    festoon(f, 0.0, 0.0, 0.0, 1080.0, 780.0, key="juice")
    f.light("bar_light", 0.0, 200.0, 230.0, 80.0, 800.0)
    f.light("lounge_light", -260.0, -230.0, 160.0, 45.0, 700.0)


def build_thermal_lounge(f, rng, name):
    """A thermal pool lounge: a raised soaking pool with coping and a ladder, loungers, a cabana, two steaming
    vents, a drinks counter with stools, palms, planting, festoon lights and a lit sign."""
    w, d = 1500.0, 1100.0
    terrace_shell(f, w, d)
    f.put("pool1000x520", -200.0, 0.0, 0.0)
    for k in range(3):
        f.put("lounger", -650.0 + k * 300.0, -440.0, 0.0, yaw=90.0)
        if k < 2:
            f.put("side_table", -500.0 + k * 300.0, -440.0, 0.0)
    f.put("cabana", 540.0, -260.0, 0.0, yaw=180.0)
    f.put("umbrella", -250.0, 320.0, 0.0, solid=False)   # moved: at the foot of its lounger, shading it
    f.put("lounger", -250.0, 430.0, 0.0, yaw=-90.0)
    f.put("umbrella_sage", -140.0, 470.0, 0.0, solid=False)   # moved: clear of the steam vent, shading its lounger
    f.put("lounger", -140.0, 360.0, 0.0, yaw=-90.0)
    f.put("steam_vent", -640.0, 350.0, 0.0)
    f.put("steam_vent", 200.0, 400.0, 0.0)
    # drinks counter along the east edge, stools facing it
    f.put("backbar400", 640.0, 100.0, 0.0, yaw=180.0)
    f.put("bar400", 490.0, 100.0, 0.0, yaw=180.0)
    for k in range(2):
        f.put("stool", 360.0, 40.0 + k * 130.0, 0.0)
    for sz in (62.0, 112.0, 162.0):
        bottle_row(f.b, *f.world(640.0, 100.0), f.oz, 180.0, 400.0, sz, rng, mats=("fruit_pale", "fruit_green"))
    f.put("planter_box", 0.0, 480.0, 0.0)
    place_palm(f, 0.0, 480.0, 54.0, 0.55)
    f.put("planter_box", -420.0, 480.0, 0.0)
    place_palm(f, -420.0, 480.0, 54.0, 0.55)
    hedge_planter(f, 450.0, 480.0, 0.0, 2)
    f.put("sign420", 640.0, 100.0, 248.0, solid=False)
    f.text("thermal_sign", name.upper(), 634.0, 100.0, 262.0, yaw=180.0, size=38.0)
    festoon(f, 0.0, 0.0, 0.0, 1100.0, 760.0, key="thermal")
    f.light("pool_glow", -200.0, 0.0, 200.0, 90.0, 900.0, (255, 214, 170))
    f.light("bar_glow", 500.0, 100.0, 220.0, 70.0, 750.0)
    f.light("cabana_glow", 540.0, -260.0, 200.0, 45.0, 650.0)


def build_spa_cafe(f, rng, name):
    """A spa cafe garden: a cafe counter and back bar, garden dining tables with chairs and umbrellas, a pergola
    lounge pair, flower beds, a low fountain, festoon lights and a lit sign."""
    w, d = 1400.0, 1100.0
    terrace_shell(f, w, d)
    # counter along the east edge
    f.put("backbar600", 640.0, 0.0, 0.0, yaw=180.0)
    f.put("bar600", 490.0, 0.0, 0.0, yaw=180.0)
    for k in range(4):
        f.put("stool", 370.0, -200.0 + k * 132.0, 0.0)
    for sz in (62.0, 112.0, 162.0):
        bottle_row(f.b, *f.world(640.0, 0.0), f.oz, 180.0, 600.0, sz, rng)
    # garden dining
    for (tx, ty) in ((-380.0, 300.0), (60.0, 300.0), (60.0, -320.0)):
        f.put("dining_table", tx, ty, 0.0)
        for a in (40.0, 140.0, 220.0, 320.0):
            chx, chy = rel(tx, ty, 0.0, 108 * math.cos(math.radians(a)), 108 * math.sin(math.radians(a)))
            f.put("dining_chair", chx, chy, 0.0, yaw=a + 180.0)
    f.put("umbrella", 250.0, 300.0, 0.0, solid=False)   # moved: beside its table (the pole stood through the table base)
    f.put("umbrella_sage", -190.0, 300.0, 0.0, solid=False)   # moved: same
    # pergola lounge pair at the front-west
    f.put("pergola700x520", -330.0, -180.0, 0.0, solid=False)
    f.put("lounge_chair", -480.0, -400.0, 0.0)
    f.put("lounge_chair", -280.0, -400.0, 0.0, yaw=180.0)
    f.put("side_table", -380.0, -320.0, 0.0)
    # fountain on the west aisle, flower beds along the front edge
    f.put("fountain_low", -350.0, -100.0, 0.0)
    for lx in (-450.0, -100.0, 250.0):
        f.put("planter_long", lx, -500.0, 0.0)
        place_shrub(f, lx - 60.0, -500.0, 54.0, 0.55)
        place_shrub(f, lx + 60.0, -500.0, 54.0, 0.55)
    f.put("sign600", 640.0, 0.0, 248.0, solid=False)
    f.text("cafe_sign", name.upper(), 634.0, 0.0, 262.0, yaw=180.0, size=38.0)
    festoon(f, 0.0, 0.0, 0.0, 1280.0, 980.0, key="cafe")
    f.light("cafe_glow", 480.0, 0.0, 220.0, 80.0, 800.0)
    f.light("garden_glow", -200.0, 200.0, 180.0, 55.0, 900.0)
    f.light("fountain_glow", -350.0, -100.0, 120.0, 45.0, 600.0, (255, 220, 180))


def build_tea_terrace(f, rng, name, w=1100.0, d=1100.0, rail=False):
    """A tea terrace: a tea counter with kettles, low tea tables with teapots and cups, cushions, a low bench,
    lanterns, planter hedges, a pergola with a lit sign, festoon lights. Compact from 900 for a roof."""
    terrace_shell(f, w, d, rail=rail)
    compact = w < 1000.0
    f.put("tea_counter300", 0.0, d / 2 - 140.0, 0.0, yaw=-90.0)
    for k in range(2 if compact else 3):
        f.put("stool", -130.0 + k * 130.0, d / 2 - 280.0, 0.0, yaw=90.0)
    for k in range(3):
        f.put("kettle", -90.0 + k * 90.0, d / 2 - 140.0, 98.0, solid=False)
    tables = ((-130.0, -60.0),) if compact else ((-280.0, 40.0), (200.0, -80.0))
    for (tx, ty) in tables:
        f.put("tea_table", tx, ty, 0.0)
        for a in (0.0, 120.0, 240.0):
            cx, cy = rel(tx, ty, 0.0, 105.0 * math.cos(math.radians(a)), 105.0 * math.sin(math.radians(a)))
            f.put("cushion", cx, cy, 0.0, yaw=a + 180.0)
    f.put("bench", 0.0, -d / 2 + 150.0, 0.0, yaw=180.0)
    for (lx, ly) in ((-w / 2 + 120.0, -d / 2 + 120.0), (w / 2 - 120.0, -d / 2 + 120.0),
                     (-w / 2 + 120.0, d / 2 - 120.0), (w / 2 - 120.0, d / 2 - 120.0)):
        f.put("lantern", lx, ly, 0.0)
    hedge_planter(f, -w / 2 + 80.0, 0.0, 0.0, 2)
    hedge_planter(f, w / 2 - 80.0, 0.0, 0.0, 2)
    if compact:
        for px in (-210.0, 210.0):
            f.put("festoon_pole", px, 300.0, 0.0, solid=False)
        f.put("sign420", 0.0, 300.0, 250.0, yaw=-90.0, solid=False)   # turned: the panel spans between its two posts, facing its text
        f.text("tea_sign", name.upper(), 0.0, 294.0, 264.0, yaw=-90.0, size=38.0)
    else:
        f.put("pergola700x520", 0.0, 120.0, 0.0, solid=False)
        f.put("sign420", 0.0, -154.0, 250.0, yaw=-90.0, solid=False)
        f.text("tea_sign", name.upper(), 0.0, -160.0, 264.0, yaw=-90.0, size=38.0)
    festoon(f, 0.0, 0.0, 0.0, w - 120.0, d - 120.0, key=f"tea{int(w)}")
    f.light("tea_glow", 0.0, d / 2 - 260.0, 220.0, 70.0, 800.0, (255, 218, 175))
    f.light("terrace_glow", 0.0, -60.0, 160.0, 45.0, 700.0)


TEA_HOUSE_W = 900.0


def build_tea_house(f, rng, name):
    """A slender tea tower: a lit ground-floor tea hall behind glass, three glazed floors, a roof slab and a
    parapet, and a rooftop tea terrace 15 m up with a glass rail, a pergola, tea tables, a counter and lanterns."""
    W = TEA_HOUSE_W
    f.put(deck_piece(W, W), 0.0, 0.0, z=-5.0, solid=False)
    f.boxm("th_floor", "stone", 0.0, 0.0, 0.0, 24.0, W, W)
    for (sx, sy) in ((1.0, 1.0), (1.0, -1.0), (-1.0, 1.0), (-1.0, -1.0)):
        f.boxm("th_pier", "white", sx * (W / 2 - 22.0), sy * (W / 2 - 22.0), 24.0, 480.0, 44.0, 44.0)
    for (face_yaw, fx, fy) in ((0.0, W / 2, 0.0), (180.0, -W / 2, 0.0), (90.0, 0.0, W / 2), (-90.0, 0.0, -W / 2)):
        g = f.sub(fx, fy, face_yaw)
        g.boxm("th_glass", "glass", 0.0, 0.0, 24.0, 480.0, 2.0, W - 120.0)
        g.boxm("th_mull", "black_metal", 6.0, 0.0, 24.0, 480.0, 6.0, 4.0)
        g.boxm("th_transom", "black_metal", 5.0, 0.0, 440.0, 448.0, 10.0, W - 120.0)
        g.boxm("th_room", "lantern", -14.0, 0.0, 40.0, 420.0, 6.0, W - 260.0)
    # the tea bar inside, seen through the glass
    f.put("backbar400", 0.0, 300.0, 24.0, yaw=-90.0)
    f.put("bar400", 0.0, 160.0, 24.0, yaw=-90.0)
    for k in range(2):
        f.put("stool", -70.0 + k * 140.0, 40.0, 24.0, yaw=90.0)
    # three glazed upper floors, one white slab band each
    z = 480.0
    for _k in range(3):
        f.boxm("th_band", "white", 0.0, 0.0, z, z + 24.0, W, W)
        for (sx, sy) in ((1.0, 1.0), (1.0, -1.0), (-1.0, 1.0), (-1.0, -1.0)):
            f.boxm("th_col", "white", sx * (W / 2 - 16.0), sy * (W / 2 - 16.0), z + 24.0, z + 340.0, 32.0, 32.0)
        for (face_yaw, fx, fy) in ((0.0, W / 2, 0.0), (180.0, -W / 2, 0.0), (90.0, 0.0, W / 2), (-90.0, 0.0, -W / 2)):
            g = f.sub(fx, fy, face_yaw)
            g.boxm("th_up_glass", "glass", 0.0, 0.0, z + 24.0, z + 340.0, 2.0, W - 80.0)
            g.boxm("th_up_mull", "black_metal", 6.0, 0.0, z + 24.0, z + 340.0, 6.0, 4.0)
            g.boxm("th_up_lit", "lantern", -10.0, 0.0, z + 60.0, z + 300.0, 4.0, W - 200.0)
        z += 340.0
    f.boxm("th_roof", "stone", 0.0, 0.0, z, z + 30.0, W + 60.0, W + 60.0)
    for (face_yaw, fx, fy) in ((0.0, W / 2, 0.0), (180.0, -W / 2, 0.0), (90.0, 0.0, W / 2), (-90.0, 0.0, -W / 2)):
        g = f.sub(fx, fy, face_yaw)
        g.boxm("th_parapet", "white", 0.0, 0.0, z + 30.0, z + 90.0, 16.0, W + 40.0)
        g.boxm("th_parapet_glow", "glow", 9.0, 0.0, z + 60.0, z + 66.0, 2.0, W - 20.0)
    # the rooftop tea terrace
    r = f.sub(0.0, 0.0, 0.0, z=z + 30.0)
    r.put(rail_piece(W - 50.0, W - 50.0), 0.0, 0.0, 0.0, solid=False)
    r.put("pergola700x520", 0.0, 40.0, 0.0, solid=False)
    r.put("tea_table", -230.0, -220.0, 0.0)
    r.put("tea_table", 180.0, -250.0, 0.0)
    for a in (0.0, 120.0, 240.0):
        cx, cy = rel(-230.0, -220.0, 0.0, 105.0 * math.cos(math.radians(a)), 105.0 * math.sin(math.radians(a)))
        r.put("cushion", cx, cy, 0.0, yaw=a + 180.0)
    r.put("tea_counter400", 0.0, W / 2 - 140.0, 0.0, yaw=-90.0)
    for k in range(2):
        r.put("kettle", -45.0 + k * 90.0, W / 2 - 140.0, 98.0, solid=False)
    for (lx, ly) in ((-380.0, 0.0), (380.0, 0.0), (0.0, -380.0)):
        r.put("lantern", lx, ly, 0.0)
    r.put("sign600", 0.0, -222.0, 250.0, yaw=-90.0, solid=False)   # hung on the pergola's south beam, not floating
    r.text("teahouse_sign", name.upper(), 0.0, -228.0, 264.0, yaw=-90.0, size=34.0)
    festoon(r, 0.0, 0.0, 0.0, W - 140.0, W - 140.0, key="teahouse")
    r.light("roof_tea_glow", 0.0, 0.0, 200.0, 60.0, 700.0, (255, 218, 175))
    f.text("teahouse_entry", name.upper(), 0.0, -454.0, 440.0, yaw=-90.0, size=34.0)   # on the glass, not floating off it
    f.put("planter_box", W / 2 - 120.0, -W / 2 + 120.0, 0.0)
    place_palm(f, W / 2 - 120.0, -W / 2 + 120.0, 54.0, 0.5)
    f.light("lobby_glow", 0.0, 0.0, 300.0, 70.0, 600.0)


BUILDERS = {"juice_bar": build_juice_bar, "thermal_lounge": build_thermal_lounge, "spa_cafe": build_spa_cafe,
            "tea_terrace": build_tea_terrace, "tea_house": build_tea_house}
SIZES = {"juice_bar": (1200.0, 900.0), "thermal_lounge": (1500.0, 1100.0), "spa_cafe": (1400.0, 1100.0),
         "tea_terrace": (1100.0, 1100.0), "tea_house": (900.0, 900.0)}
HEIGHTS = {"juice_bar": 620.0, "thermal_lounge": 620.0, "spa_cafe": 620.0, "tea_terrace": 620.0, "tea_house": 2050.0}
# what each block's use prefers, first choice first
USE_PLAN = {
    "thermal_baths": ["thermal_lounge", "tea_terrace"],
    "spa_hotel": ["juice_bar", "tea_terrace"],
    "garden_cafe_row": ["spa_cafe", "juice_bar"],
    "wellness_court": ["tea_terrace", "juice_bar"],
    "yoga_pavilion": ["juice_bar", "spa_cafe"],
    "park": ["spa_cafe", "tea_terrace"],
    "parking": ["juice_bar", "spa_cafe"],
}


# ================================================================== sites
def sample_ground(clear, cx, cy, w, d, yaw=0.0, n=5):
    """(lowest, highest) ground over an n x n grid across a w x d rectangle, or None if any sample has no ground."""
    zs = []
    for i in range(n):
        for j in range(n):
            x, y = rel(cx, cy, yaw, (i / (n - 1.0) - 0.5) * w, (j / (n - 1.0) - 0.5) * d)
            z = clear.ground(x, y)
            if z is None:
                return None
            zs.append(z)
    return min(zs), max(zs)


def find_site(clear, spots, w, d, h, yaw, what, slope=SLOPE):
    """The first of spots (x, y) where a w x d footprint (turned yaw) and its plinth rim stand on ground that
    varies by no more than slope and nothing is in the way up to h above the base. None (logged) if none."""
    reasons = {}
    for cx, cy in spots:
        x0, x1, y0, y1 = rect_bounds(cx, cy, w + 2 * RIM, d + 2 * RIM, yaw)
        zc = clear.ground(cx, cy)
        if zc is None:
            why = "no ground"
        else:
            # cheap rejection first (1 ground probe): a window that is never tighter than the real one below,
            # since the ground under a footprint varies by at most slope
            why = clear.blocked_by(x0, x1, y0, y1, zc - slope - PLINTH_BELOW, zc + h, margin=MARGIN)
            if why is not None:
                why = f"blocked by {why}"
            else:
                gs = sample_ground(clear, cx, cy, w + 2 * RIM, d + 2 * RIM, yaw)
                if gs is None:
                    why = "no ground under the footprint"
                elif gs[1] - gs[0] > slope:
                    why = f"ground varies more than {slope:.0f} cm"
                else:
                    mn, mx = gs
                    base = mx + Z_STEP
                    why = clear.blocked_by(x0, x1, y0, y1, mn - PLINTH_BELOW, base + h, margin=MARGIN)
                    if why is None:
                        return {"cx": cx, "cy": cy, "mn": mn, "mx": mx, "base": base, "w": w, "d": d, "h": h,
                                "yaw": yaw}
                    why = f"blocked by {why}"
        reasons[why] = reasons.get(why, 0) + 1
    detail = "; ".join(f"{k} ({v} spots)" for k, v in sorted(reasons.items())) or "no spot"
    log(f"skip {what}: {detail}")
    return None


def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def claim_site(clear, s, margin=0.0):
    x0, x1, y0, y1 = rect_bounds(s["cx"], s["cy"], s["w"] + 2 * (RIM + margin), s["d"] + 2 * (RIM + margin), s["yaw"])
    clear.claim(x0, x1, y0, y1, s["mn"] - PLINTH_BELOW, s["base"] + s["h"])


def add_plinth(b, s):
    """The stone plinth under a terrace, into the venue's own batch: from under the lowest ground up to the
    base, with a 6 cm proud cap (so nothing floats on a slope)."""
    x0, x1, y0, y1 = rect_bounds(s["cx"], s["cy"], s["w"] + 2 * RIM, s["d"] + 2 * RIM, s["yaw"])
    b.cube("plinth", "stone_mid", s["cx"], s["cy"], s["mn"] - PLINTH_BELOW, s["base"] - 6.0, x1 - x0 - 20.0,
           y1 - y0 - 20.0)
    b.cube("plinth_cap", "stone", s["cx"], s["cy"], s["base"] - 6.0, s["base"] + 0.5, x1 - x0 + 8.0, y1 - y0 + 8.0)
    bump("plinths")


def block_spots(block, w, d):
    """Candidate (x, y) centres for a w x d venue inside a block, 3 m inside the block line, on a 3 m lattice,
    nearest the block centre first."""
    x0, x1, y0, y1 = OP.block(block)
    x0, x1, y0, y1 = x0 + AREA_KEEP, x1 - AREA_KEEP, y0 + AREA_KEEP, y1 - AREA_KEEP
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    spots = []
    x = x0 + w / 2
    while x <= x1 - w / 2 + 1:
        y = y0 + d / 2
        while y <= y1 - d / 2 + 1:
            spots.append((math.hypot(x - cx, y - cy), x, y))
            y += GRID_STEP
        x += GRID_STEP
    spots.sort()
    return [(x, y) for _r, x, y in spots]


# ================================================================== roofs
_IGN = []


def hidden_actors():
    """Actors the roof traces look through: every actor whose meshes are all hidden (jobs hide old buildings and
    keep their collision on). Our own are all destroyed before the scan."""
    out = []
    for a in ea.get_all_level_actors():
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if comps and not any(c.is_visible() for c in comps):
            out.append(a)
    return out


def roof_at(clear, x, y):
    """(top z, label of the actor hit) under (x, y): the same downward complex trace as Clearance.ground(), past
    World Partition HLOD stand-ins and hidden actors; this job's own pieces are all destroyed at the start."""
    ignore = list(_IGN)
    for _ in range(8):
        r = unreal.SystemLibrary.line_trace_single(clear.world, unreal.Vector(x, y, 60000.0),
                                                   unreal.Vector(x, y, -20000.0),
                                                   unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                                                   True, ignore, unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return None, ""
        t = h.to_tuple()
        if not t[0]:
            return None, ""
        actor = t[9] if len(t) > 9 and isinstance(t[9], unreal.Actor) else next(
            (v for v in t if isinstance(v, unreal.Actor)), None)
        if actor is not None and ("HLOD" in actor.get_actor_label() or "HLOD" in actor.get_class().get_name()):
            ignore.append(actor)
            continue
        return t[5].z, (actor.get_actor_label() if actor is not None else "")
    return None, ""


def host_family(label):
    return label.split("_")[0] + "_"


def scan_roofs(clear):
    """Flat roofs over the Wellness Quarter's blocks, clustered by (host family, height). A point counts when it
    is at least ROOF_MIN above the ground round the block and flat around it (6 of 8 neighbours on the same roof)."""
    groups = {}
    for block in DP.theme_blocks(THEME):
        bx0, bx1, by0, by1 = OP.block(block)
        x = bx0 + STEP / 2
        while x < bx1:
            y = by0 + STEP / 2
            while y < by1:
                z, who = roof_at(clear, x, y)
                if z is not None and who:
                    good = 0
                    for k in range(8):
                        a = math.radians(k * 45.0)
                        zn, wn = roof_at(clear, x + FLAT_R * math.cos(a), y + FLAT_R * math.sin(a))
                        if zn is not None and abs(zn - z) <= FLAT_TOL and host_family(wn) == host_family(who):
                            good += 1
                    if good >= FLAT_NEED:
                        groups.setdefault((host_family(who), int(round(z / 100.0))), []).append((x, y, z, who))
                y += STEP
            x += STEP
    clusters = []
    for (family, _zb), pts in sorted(groups.items()):
        left = sorted(pts)
        while left:
            comp = [left.pop()]
            changed = True
            while changed:                     # flood fill: one roof plane is one cluster
                changed = False
                rest = []
                for p in left:
                    if any(math.hypot(p[0] - q[0], p[1] - q[1]) <= 1500.0 for q in comp):
                        comp.append(p)
                        changed = True
                    else:
                        rest.append(p)
                left = rest
            xs = [p[0] for p in comp]
            ys = [p[1] for p in comp]
            zs = sorted(p[2] for p in comp)
            labels = sorted({p[3] for p in comp})
            clusters.append({"family": family, "label": labels[0], "z": zs[len(zs) // 2],
                             "bbox": (min(xs) - STEP, max(xs) + STEP, min(ys) - STEP, max(ys) + STEP),
                             "npts": len(comp)})
    out = clusters
    out.sort(key=lambda c: (-c["z"], c["label"]))
    log(f"roof clusters: {len(out)} flat roof planes over the Wellness Quarter")
    for c in out:
        bb = c["bbox"]
        log(f"  roof {c['label']} z {c['z']:.0f}, {(bb[1] - bb[0]) / 100:.0f} x {(bb[3] - bb[2]) / 100:.0f} m traced, "
            f"{c['npts']} flat points")
    return out


def host_edge(who, cluster):
    """The host building's own parapet / crown band / frieze: its roof edge, not rooftop plant."""
    return who.startswith(cluster["family"]) and bool(ROOF_EDGE.search(who))


def roof_clearance_ok(clear, cluster, cx, cy, z, w, d):
    """Clearance at roof level: the host's parapet/crown is kept 1 m away, everything else 1 m; rooftop plant,
    cranes, helipads and hatches 4 m. The protected areas and bay water always block."""
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2
    q = (x0, x1, y0, y1, z + 1, z + 400)
    for name, r in CC.PROTECTED.items():
        if q[0] < r[1] and r[0] < q[1] and q[2] < r[3] and r[2] < q[3]:
            return False, f"protected: {name}"
    for r in CC.WATER:
        if q[0] < r[1] and r[0] < q[1] and q[2] < r[3] and r[2] < q[3]:
            return False, "protected: bay water"
    try:
        near = clear._hits(q, ROOF_MARGIN)          # noqa: SLF001 - hang_rooftops does the same for its host
        far = clear._hits(q, PLANT_MARGIN)          # noqa: SLF001
    except Exception as e:  # noqa: BLE001
        return False, f"clearance unavailable ({e})"
    for i in near:
        box, who = clear.boxes[i]
        if box is None or host_edge(who, cluster):
            continue
        return False, who
    for i in far:
        box, who = clear.boxes[i]
        if box is None or host_edge(who, cluster):
            continue
        if PLANT_WORDS.search(who):
            return False, f"rooftop plant: {who}"
    return True, ""


def roof_support_ok(clear, cluster, cx, cy, z, w, d):
    """Dense trace grid over the venue: every sample must land on the host family's roof at the one height."""
    pts = []
    x = cx - w / 2 + 75
    while x <= cx + w / 2 - 74:
        y = cy - d / 2 + 75
        while y <= cy + d / 2 - 74:
            pts.append((x, y))
            y += 150.0
        x += 150.0
    for (gx, gy) in pts:
        zn, who = roof_at(clear, gx, gy)
        if zn is None or abs(zn - z) > FLAT_TOL or host_family(who) != cluster["family"]:
            return False, (gx, gy, zn, who)
    return True, None


def roof_venue(clear, cluster, sizes):
    """The first validated (cx, cy, w, d) tea terrace on a roof cluster, or None."""
    bb = cluster["bbox"]
    for (w, d) in sizes:
        cands = []
        gx = bb[0] + w / 2
        while gx <= bb[1] - w / 2 + 1:
            gy = bb[2] + d / 2
            while gy <= bb[3] - d / 2 + 1:
                cands.append((math.hypot(gx - (bb[0] + bb[1]) / 2, gy - (bb[2] + bb[3]) / 2), gx, gy))
                gy += 100.0
            gx += 100.0
        cands.sort()
        for _dist, gx, gy in cands[:40]:
            ok, why = roof_clearance_ok(clear, cluster, gx, gy, cluster["z"], w, d)
            if not ok:
                continue
            ok, _bad = roof_support_ok(clear, cluster, gx, gy, cluster["z"], w, d)
            if not ok:
                continue
            return gx, gy, w, d
    return None


# ================================================================== run
def assign_uses(blocks):
    """One use per block, the same deterministic order r2_wellness uses (OP.seed), so the plan matches the build."""
    order = sorted(blocks, key=OP.seed)
    uses = ["thermal_baths", "spa_hotel", "garden_cafe_row", "wellness_court",
            "spa_hotel", "yoga_pavilion", "park", "parking"]
    if len(order) != len(uses):
        return {}
    return dict(zip(order, uses))


def build_venue(clear, batch, kind, s, name):
    """Build one venue on a site; returns True when it was built and claimed."""
    local = Batch()
    f = Frame(local, s["cx"], s["cy"], s["base"] + 5.5, s["yaw"], bounds=(s["w"], s["d"]),
              rail=(s["base"] + 5.5 - s["mn"]) > 100.0)
    rng = random.Random(OP.seed(f"{kind}-{s['cx']:.0f}-{s['cy']:.0f}"))
    try:
        BUILDERS[kind](f, rng, name)
    except Exception as e:  # noqa: BLE001
        log(f"FAILED {kind} at ({s['cx']:.0f},{s['cy']:.0f}), nothing kept: {e}\n{traceback.format_exc()[-1200:]}")
        SKIPPED.append(f"{kind} ({s['cx']:.0f},{s['cy']:.0f}) error")
        return False
    add_plinth(local, s)
    claim_site(clear, s, 20.0)
    batch.merge(local)
    bump("places")
    log(f"place {COUNT['places']}: '{name}' ({kind}) {s['w'] / 100:.0f} x {s['d'] / 100:.0f} m at "
        f"({s['cx']:.0f},{s['cy']:.0f},{s['base']:.0f}), {s['base'] - s['mn']:.0f} cm over the lowest ground")
    return True


def district_ground_venues(clear, batch):
    blocks = DP.theme_blocks(THEME)
    uses = assign_uses(blocks)
    log("block uses (as r2_wellness): " + ", ".join(f"{b}={uses.get(b, '?')}" for b in blocks))
    for block in blocks:
        use = uses.get(block)
        for kind in USE_PLAN.get(use, ["juice_bar"]):
            w, d = SIZES[kind]
            spot = None
            for yaw in (0.0, 90.0):
                spot = find_site(clear, block_spots(block, w if yaw == 0 else d, d if yaw == 0 else w), w, d,
                                 HEIGHTS[kind], yaw, f"{kind} {block}")
                if spot:
                    break
            if spot is None:
                continue
            if build_venue(clear, batch, kind, spot, take_name(kind)):
                break


def district_tea_house(clear, batch):
    """One tea house in a block with room: its own rooftop tea terrace 15 m up."""
    for block in ("C-N7", "B-N7", "D-N6", "A-N6", "B-N6", "C-N6", "D-N7", "A-N7"):
        w, d = SIZES["tea_house"]
        for yaw in (0.0, 90.0):
            spot = find_site(clear, block_spots(block, w, d), w, d, HEIGHTS["tea_house"], yaw, f"tea house {block}")
            if spot is None:
                continue
            if build_venue(clear, batch, "tea_house", spot, take_name("tea_house")):
                return


def district_roof_venues(clear, batch, n_max=2):
    """Tea terraces on existing flat roofs: 12 x 12 m first, then the largest that fits, each logged."""
    if COUNT.get("places", 0) >= MAX_PLACES:
        return
    _IGN[:] = hidden_actors() + [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    log(f"roof traces look through {len(_IGN)} hidden actors (and HLOD stand-ins)")
    clusters = scan_roofs(clear)
    n = 0
    for c in clusters:
        if n >= n_max or COUNT.get("places", 0) >= MAX_PLACES:
            break
        # 15 m up: measured from the ground beside the roof, never from the sky
        bb = c["bbox"]
        gz = []
        for (gx, gy) in ((bb[0] - 400, (bb[2] + bb[3]) / 2), (bb[1] + 400, (bb[2] + bb[3]) / 2),
                        ((bb[0] + bb[1]) / 2, bb[2] - 400), ((bb[0] + bb[1]) / 2, bb[3] + 400)):
            g = clear.ground(gx, gy, z_top=c["z"] - 100.0)
            if g is not None:
                gz.append(g)
        street = min(gz) if gz else CP.G
        if c["z"] - street < ROOF_MIN:
            log(f"  roof {c['label']} z {c['z']:.0f} only {c['z'] - street:.0f} cm over the ground: skipped")
            continue
        found = roof_venue(clear, c, [(1100.0, 1100.0), (1000.0, 1000.0), (900.0, 900.0)])
        if found is None:
            log(f"  no validated tea-terrace spot on roof {c['label']} at z {c['z']:.0f}: skipped")
            continue
        gx, gy, w, d = found
        if w < 1200.0:
            log(f"  note: no 12 x 12 m free roof in the quarter; the largest validated terrace is "
                f"{w / 100:.0f} x {d / 100:.0f} m on {c['label']}")
        name = take_name("tea_terrace")
        local = Batch()
        f = Frame(local, gx, gy, c["z"] + 5.0, 0.0, bounds=(w, d), rail=True)
        try:
            build_tea_terrace(f, random.Random(OP.seed(f"roof-{gx:.0f}-{gy:.0f}")), name, w=w, d=d, rail=True)
        except Exception as e:  # noqa: BLE001
            log(f"FAILED roof tea terrace on {c['label']}: {e}\n{traceback.format_exc()[-1200:]}")
            continue
        clear.claim(gx - w / 2, gx + w / 2, gy - d / 2, gy + d / 2, c["z"] + 1, c["z"] + HEIGHTS["tea_terrace"])
        batch.merge(local)
        bump("places")
        n += 1
        log(f"place {COUNT['places']}: '{name}' (roof tea terrace) {w / 100:.0f} x {d / 100:.0f} m on "
            f"{c['label']} at ({gx:.0f},{gy:.0f},{c['z']:.0f}), {(c['z'] - street) / 100:.0f} m over the ground")


def run():
    load_materials()            # before anything is destroyed: a missing material stops the run with the old build intact
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    build_pieces()
    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    district_ground_venues(clear, batch)
    district_tea_house(clear, batch)
    district_roof_venues(clear, batch)
    batch.flush()
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())) or "nothing"))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    log(f"places built: {COUNT.get('places', 0)} (target 6 to 12)")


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
