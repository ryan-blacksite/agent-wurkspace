"""bayx_north_towers: job 46 of the office swarm, the Marina pad in the bay: waterfront condo towers and mid-rises on
the blocks job 45 laid.

SWARM.md job 46, word for word:
    "As job 43, on `bayx_north_blocks.json`."
SWARM.md job 43, the job this one copies, word for word (its Neon theme is replaced by the Marina theme below):
    "On the blocks in `bayx_east_blocks.json`, minus the globe block (job 69) and the canal (job 71), with the uses in
    `district_plan.THEMES["neon"]`: sculpted towers that curve and taper like sails (white panels and glass, 15-45
    storeys, ...). Real floor-to-floor heights (3.6-4 m, 3.1 m residential). Exteriors only, plus lit lobbies. Keep
    3 m inside each block line."
SWARM.md, "Themes for 35, 37, 38 and 39, the Neon District, and the Marina", word for word:
    "The Marina (45-47, 29): job 46 builds waterfront condo towers and mid-rises (balconies, glass, white) instead of
    office towers; job 47 adds yacht berths and a harbour walk with cafes along its water edge, matched to job 29's
    marina."
"The Marina: yachts, waterfront condos, Sunday afternoon. The north pad (45-47) and the harbour walk (29)."
Ryan (Dec 12): "this is the kind of shit that I want don't fall short of it." / "the city should look better at night".

What it builds (label prefix bxnt_, folder Bay/North/Towers, new assets only in /Game/Bay/North/Towers):
On every block in bayx_north_blocks.json (read at run time, never copied), one waterfront condo composition:
- A stepped podium: a 6 m ground floor of lit shops and two lit residents' lobbies behind limestone piers (shop glass
  with black mullions and transoms, a lit ceiling, a counter and display plinths in every shop, an invented name on
  the fascia), a revolving door and a white 3 m canopy with a light line at each lobby. Above it a 4.2 m
  residents' club level set back 2.5 m behind planted troughs, with white fins on a silver curtain wall. Its roof is
  the amenity deck: pale pavers, a raised pool with white coping, loungers, umbrellas, palms in stone planters and a
  frameless glass balustrade round the edge.
- On the water end, a slender condo tower (38 or 46 storeys of 3.15 m, about 130-155 m): a rounded-rectangle glass body
  (job 12's curtain wall, coated toward mirror glass, with lit windows at night), a wraparound balcony on every floor
  with a white slab edge, a frameless glass balustrade with a steel cap, frosted privacy screens between the flats and a
  warm light strip in every balcony soffit, so the tower reads as stacked glowing bands at night. The second tower's
  balconies swell and recede floor by floor, so its outline ripples like a sail. A white roof plate, a roof terrace with
  a glass parapet, a white plant room with louvres, a cleaning gantry, an aviation light, and a lit white crown ring on
  four blades.
- On the other end, a white-and-glass mid-rise (9 or 11 storeys): white floor plates, recessed white fins, a full
  width balcony with glass rails and privacy screens on its water face, the top two floors stepped back as terraces,
  and a roof terrace with a pergola and planters.
- A paved forecourt with planters and palms at the lobby doors, 4 m between the block line and the shop glass.
Real proportions: 3.15 m residential floors, 6 m shop floor, 1.07 m balustrades, 1.8-2.6 m balconies. Whites, greys,
glass and brushed metal; no browns. Every repeated part is an instance of one actor per part; the glass bodies are one
actor each, because job 12's curtain wall maps from the actor's own frame and scale.

Where: inside each block of bayx_north_blocks.json, 4 m in from the block line (the job text asks for 3 m). The tower
goes on the block's end nearer the water (the end nearer the pad's far edge from the downtown tie), shifted toward
the pad edge the block faces; the mid-rise on the other end.

Rules kept:
- Additions only: it destroys only its own bxnt_* actors at the start, and touches nothing else.
- Every footprint is checked with one city_clear.Clearance (own prefix bxnt_) before it is built and claimed after.
  The pad stands in the bay, so the Clearance is built with allow_water=True, as job 45's is: the bay water rectangle
  in city_clear is a plan-area guard for open water, this pad is a dry seawall slab, and every piece here also has to
  stand on the traced lot top, so nothing can land on open water.
- Ground-following: each block's ground is traced 3 x 3 over the podium; a block with no ground, ground below the
  water or a spread over 6 cm is skipped and logged. Everything stands on the measured lot top.
- Needs job 45 in the level and its bayx_north_blocks.json next to this script; stops with an error if the file is
  missing or holds no blocks.

No save step: whoever reviews the result saves it.
Run in the live editor (the PC session only, as RULES.md says), after job 45:
    py "Scripts/bayx_north_towers.py"
Log: bayx_north_towers.txt next to this script.
"""
import json
import math
import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402

# ------------------------------------------------------------------ names and paths
P = "bxnt_"
FOLDER = "Bay/North/Towers"
ASSETS = "/Game/Bay/North/Towers"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
BLOCKS_JSON = os.path.join(HERE, "bayx_north_blocks.json")

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
PALM = "/Game/Exterior/Props/SM_ext_palm"          # ~9.5 m palm, pivot at the base (tower_exterior_props.py)
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"        # ~1 m strap-leaf shrub, pivot at the soil

# existing materials only (all on main); the few new ones are made in ASSETS (see make_materials)
EXISTING = {
    "white": "/Game/Materials/CEO/M_Break_White",
    "limestone": "/Game/City/RealBuildings/M_RBT_Limestone",
    "black": "/Game/Materials/Eli/M_Eli_MatteBlack",
    "steel": "/Game/City/StreetLife/M_Lifex_BrushedSteel",
    "lightmetal": "/Game/City/RealBuildings/M_RB_LightMetal",
    "marble": "/Game/Materials/Exterior/M_Ext_BlackMarble",
    "floor": "/Game/Materials/M_Floor_Stone",
    "ceiling": "/Game/Materials/Exterior/M_Ext_WarmDownlight",
    "warm": "/Game/Materials/Exterior/M_Ext_WarmStrip",
    "frosted": "/Game/Materials/M_Glass_Frosted",
    "deck": "/Game/Materials/Tower/M_Roof_Pavers",
    "membrane": "/Game/Materials/Tower/M_Roof_Membrane",
    "grille": "/Game/Materials/Tower/M_Roof_Grille",
    "roofmetal": "/Game/Materials/Tower/M_Roof_Metal",
    "aviation": "/Game/Materials/Tower/M_Roof_AviationRed",
    "planter": "/Game/City/StreetLife/M_Lifex_PlanterStone",
    "soil": "/Game/City/StreetLife/M_Lifex_Soil",
    "umbrella": "/Game/City/StreetLife/M_Lifex_UmbCream",
    "pavers": "/Game/City/Grid/MI_Grid_Pavers",
    "lobbyglass": "/Game/City/RealBuildings/M_RB_LobbyGlass",
}
SKY_FLAT = "/Game/Bay/SkylineDetail/MI_Sky_BlueGrey_Flat"     # job 12's curtain wall (flat faces)
SKY_ROUND = "/Game/Bay/SkylineDetail/MI_Sky_BlueGrey_Round"   # ... and round faces (cylinders)
SKY_SILVER = "/Game/Bay/SkylineDetail/MI_Sky_Silver_Flat"     # lighter coated glass: mid-rises and the club level

# ------------------------------------------------------------------ sizes (cm)
FH = 315.0            # residential floor to floor (3.15 m)
H1 = 600.0            # ground floor: shops and lobbies
H2 = 420.0            # podium level 2: residents' club and gym
PLATE_T = 120.0       # ground floor roof plate: the limestone fascia over the shops
INSET = 400.0         # block line to the ground-floor glass (job text: at least 3 m)
STEP2 = 250.0         # level 2 set back behind the ground floor on every side
SHOP_D = 650.0        # shop depth behind the glass
CORNER = 90.0         # corner column of the ground floor
BAY = 780.0           # target shop bay width
LOBBY_W = 1000.0      # lobby bay width
GROUND_SPREAD = 6.0   # max spread of the traced lot top over a podium (cm)

T_HW, T_HD, T_R = 1100.0, 1000.0, 420.0    # tower glass body: half width (x), half depth (y), corner radius
T_B0, T_WAVE = 180.0, 80.0                 # balcony depth, and the second tower's ripple (+-)
T_SLAB = 26.0                              # balcony slab thickness
RAIL_H = 107.0                             # balustrade height (1.07 m)
T_MARGIN = 150.0                           # tower balconies to the club level's edge
M_W, M_D = 1800.0, 2600.0                  # mid-rise glass body (x by y)
M_BAL = 200.0                              # mid-rise water-face balcony depth
M_PLATE = 40.0                             # mid-rise floor plate projection on the other faces
M_STEP = 450.0                             # each of the top two floors steps back this far
M_MARGIN = 210.0

CONFIGS = [   # per block, in name order (cycled if job 45 makes more)
    {"tower_floors": 38, "wave": False, "mid_floors": 9, "tower": "THE HALYARD", "mid": "SAILCLOTH HOUSE"},
    {"tower_floors": 46, "wave": True, "mid_floors": 11, "tower": "CORAL REACH", "mid": "TIDEMARK"},
    {"tower_floors": 42, "wave": True, "mid_floors": 10, "tower": "LANTERN QUAY", "mid": "SEAGRASS HOUSE"},
]
# One invented name per shop, none repeated on the pad (56 names; the list cycles only past 56 shops). The food and
# drink names (job 47's CAFE_WORDS) sit at the same places in every run of 14 as before, so job 47's cafes stay at
# the same shop fronts.
SHOP_NAMES = [
    "SALT & LINEN", "BRINE OYSTER BAR", "HARBOUR GELATO", "KEEL & COMPASS", "MOORING MARKET", "SEAGLASS GALLERY",
    "GULL & ANCHOR", "DRIFT FLORIST", "TIDEPOOL SWIM", "BOWLINE CYCLES", "PIER NINE WINE", "SUNDAY BAKERY",
    "SPINNAKER OPTICS", "OYSTERSHELL HOME", "SAILMAKER LINENS", "LOW TIDE COFFEE", "MERIDIAN BISTRO",
    "TERN & TIDE STUDIO", "ATOLL SWIMWEAR", "HELMSMAN WATCHES", "COVE CERAMICS", "LANTERN ROCK BOOKS",
    "PORTSIDE PHARMACY", "MARLIN TAILORS", "TRAMONTANA TRATTORIA", "SEA SPRAY CAFE", "CAPE PRIMROSE FLOWERS",
    "SEAWARD SPORT", "ANCHORAGE INTERIORS", "HALYARD RAW BAR", "SCIROCCO GELATO", "SALTMARSH SPA",
    "BEACON PRINT ROOM", "QUAYSIDE JEWELLERS", "NAUTILUS KIDS", "GALLEY HOMEWARE", "WINDWARD YOGA",
    "SOUNDING LINE RECORDS", "SLACK WATER WINE", "FERRYMAN BAKERY", "TRIDENT TECH", "CORAL & COTTON",
    "MOONRAKER EYEWEAR", "NORTH LIGHT COFFEE", "JIB & JETTY KITCHEN", "LEEWARD SHOES", "BRIGHTWATER BEAUTY",
    "ROPEWALK HARDWARE", "CABIN STATIONERY", "SEAFOAM PILATES", "OUTRIGGER SURF", "MARINER TIMEPIECES",
    "OSPREY BISTRO", "WHITECAP CAFE", "PEARL & PIER", "SUNDECK RESORTWEAR"
]
SIGN_COLOR = (255, 238, 212)

EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
MEL = unreal.MaterialEditingLibrary
TOOLS = unreal.AssetToolsHelpers.get_asset_tools()
L = []
STATS = {}
MADE = {"skins": 0, "texts": 0}


def log(msg):
    L.append(str(msg))
    print("BXNT", msg)


def stat(k, n=1):
    STATS[k] = STATS.get(k, 0) + n


# ------------------------------------------------------------------ small helpers
def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def grow(r, d):
    """Rectangle (x0, x1, y0, y1) grown by d on every side (shrunk when d < 0)."""
    return (r[0] - d, r[1] + d, r[2] - d, r[3] + d)


def planter(B, M, key, r, z, h, rim=6.0):
    """A stone planter on z: a solid base, a 6 cm rim standing 6 cm proud of the soil, soil 3 cm under the rim top.
    Returns the soil top (where the plants stand). No two tops are level."""
    B.rbox(key, M["planter"], r, z, z + h - 6.0)
    x0, x1, y0, y1 = r
    zr0, zr1 = z + h - 6.0, z + h
    B.box(key + "_rim", M["planter"], x0, x1, y0, y0 + rim, zr0, zr1)
    B.box(key + "_rim", M["planter"], x0, x1, y1 - rim, y1, zr0, zr1)
    B.box(key + "_rim", M["planter"], x0, x0 + rim, y0 + rim, y1 - rim, zr0, zr1)
    B.box(key + "_rim", M["planter"], x1 - rim, x1, y0 + rim, y1 - rim, zr0, zr1)
    B.box(key + "_soil", M["soil"], x0 + rim, x1 - rim, y0 + rim, y1 - rim, zr0, z + h - 3.0)
    return z + h - 3.0


# ------------------------------------------------------------------ instancing
_sds = [None]


def ism_actor(label, sm, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh + material. mat None keeps the mesh's own materials."""
    a = EAS.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,
                                                            new_class=unreal.InstancedStaticMeshComponent,
                                                            blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(unreal.load_asset(sm) if isinstance(sm, str) else sm)
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts the attach
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            MEL.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """Instances queued by (part key, mesh); each pair becomes one ISM actor, labelled bxnt_<key>."""

    def __init__(self):
        self.q = {}

    def add(self, key, mesh, mat, t, shadow=True):
        self.q.setdefault((key, mesh), (mat, [], shadow))[1].append(t)

    def box(self, key, mat, x0, x1, y0, y1, z0, z1, shadow=True):
        x0, x1 = sorted((x0, x1))
        y0, y1 = sorted((y0, y1))
        z0, z1 = sorted((z0, z1))
        if x1 - x0 < 0.05 or y1 - y0 < 0.05 or z1 - z0 < 0.05:
            return
        self.add(key, CUBE, mat, xform((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, 0.0,
                                      (x1 - x0) / 100.0, (y1 - y0) / 100.0, (z1 - z0) / 100.0), shadow)

    def rbox(self, key, mat, r, z0, z1, shadow=True):
        self.box(key, mat, r[0], r[1], r[2], r[3], z0, z1, shadow)

    def ybox(self, key, mat, cx, cy, z0, z1, length, thick, yaw, shadow=True):
        """A box `length` long along yaw and `thick` across, centred on (cx, cy)."""
        if length < 0.05 or thick < 0.05 or z1 - z0 < 0.05:
            return
        self.add(key, CUBE, mat, xform(cx, cy, (z0 + z1) / 2, yaw, length / 100.0, thick / 100.0, (z1 - z0) / 100.0),
                 shadow)

    def seg(self, key, mat, ax, ay, bx, by, z0, z1, thick, ext=0.0, shadow=True):
        """A box along the segment a-b (extended by ext at each end), `thick` across."""
        dx, dy = bx - ax, by - ay
        ln = math.hypot(dx, dy)
        if ln < 0.05:
            return
        self.ybox(key, mat, (ax + bx) / 2, (ay + by) / 2, z0, z1, ln + 2 * ext, thick,
                  math.degrees(math.atan2(dy, dx)), shadow)

    def cyl(self, key, mat, x, y, z0, z1, r, shadow=True):
        z0, z1 = sorted((z0, z1))
        if z1 - z0 < 0.05 or r < 0.05:
            return
        self.add(key, CYL, mat, xform(x, y, (z0 + z1) / 2, 0.0, r / 50.0, r / 50.0, (z1 - z0) / 100.0), shadow)

    def sphere(self, key, mat, x, y, z, r, shadow=True):
        self.add(key, SPHERE, mat, xform(x, y, z, 0.0, r / 50.0), shadow)

    def mesh(self, key, mesh, x, y, z, yaw, s, shadow=True):
        self.add(key, mesh, None, xform(x, y, z, yaw, s), shadow)

    def flush(self):
        n = 0
        for (key, mesh), (mat, ts, shadow) in self.q.items():
            ism_actor(key, mesh, mat, ts, shadow)
            n += len(ts)
        log("instanced %d pieces in %d actors" % (n, len(self.q)))
        self.q = {}
        return n


# ------------------------------------------------------------------ single actors: glass bodies and names
def skin_box(label, mat, r, z0, z1):
    """One glass body box as its own actor: job 12's curtain wall maps from the actor's frame and scale."""
    a = EAS.spawn_actor_from_object(unreal.load_asset(CUBE), unreal.Vector((r[0] + r[1]) / 2, (r[2] + r[3]) / 2,
                                                                          (z0 + z1) / 2), unreal.Rotator(0.0, 0.0, 0.0))
    a.set_actor_scale3d(unreal.Vector((r[1] - r[0]) / 100.0, (r[3] - r[2]) / 100.0, (z1 - z0) / 100.0))
    a.static_mesh_component.set_material(0, mat)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Glass")
    MADE["skins"] += 1
    return a


def skin_cyl(label, mat, x, y, rad, z0, z1):
    a = EAS.spawn_actor_from_object(unreal.load_asset(CYL), unreal.Vector(x, y, (z0 + z1) / 2),
                                    unreal.Rotator(0.0, 0.0, 0.0))
    a.set_actor_scale3d(unreal.Vector(rad / 50.0, rad / 50.0, (z1 - z0) / 100.0))
    a.static_mesh_component.set_material(0, mat)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Glass")
    MADE["skins"] += 1
    return a


def text(label, words, x, y, z, yaw, size):
    """An invented name on a fascia or canopy; yaw is the outward normal of the face it is on."""
    a = EAS.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z), unreal.Rotator(0.0, 0.0, yaw))
    c = a.text_render
    for prop, val in (("text", words), ("world_size", float(size)),
                      ("text_render_color", unreal.Color(r=SIGN_COLOR[0], g=SIGN_COLOR[1], b=SIGN_COLOR[2], a=255)),
                      ("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER),
                      ("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)):
        try:
            c.set_editor_property(prop, val)
        except Exception as e:  # noqa: BLE001
            if prop == "text":
                c.set_text(words)
            else:
                log("text %s: %s not set (%s)" % (label, prop, e))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Names")
    MADE["texts"] += 1
    return a


# ------------------------------------------------------------------ materials
def _asset(name, cls, factory):
    path = "%s/%s" % (ASSETS, name)
    m = unreal.load_asset(path)
    if m is None:
        m = TOOLS.create_asset(name, ASSETS, cls, factory)
    if m is None:
        raise RuntimeError("could not create %s" % path)
    return m


def make_flat(name, rgb, rough, metal=0.0, glow=0.0):
    m = _asset(name, unreal.Material, unreal.MaterialFactoryNew())
    MEL.delete_all_material_expressions(m)
    c = MEL.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -500, 0)
    c.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    MEL.connect_material_property(c, "", unreal.MaterialProperty.MP_BASE_COLOR)
    if glow:
        e = MEL.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -500, 200)
        e.set_editor_property("constant", unreal.LinearColor(rgb[0] * glow, rgb[1] * glow, rgb[2] * glow, 1.0))
        MEL.connect_material_property(e, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    for val, prop, y in ((rough, unreal.MaterialProperty.MP_ROUGHNESS, 400),
                         (metal, unreal.MaterialProperty.MP_METALLIC, 500)):
        k = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, -250, y)
        k.set_editor_property("r", float(val))
        MEL.connect_material_property(k, "", prop)
    MEL.recompile_material(m)
    return m


def make_glass(name, rgb, lo, hi, rough=0.03, spec=0.9):
    """Two-sided translucent glass, Fresnel-weighted opacity (lo face-on, hi at grazing angles); the house's lobby glass
    recipe (building_kit._glass) with a lighter tint."""
    m = _asset(name, unreal.Material, unreal.MaterialFactoryNew())
    MEL.delete_all_material_expressions(m)
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property("two_sided", True)
    for prop, val in (("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING),
                      ("screen_space_reflections", False), ("allow_front_layer_translucency", False)):
        try:
            m.set_editor_property(prop, val)
        except Exception as e:  # noqa: BLE001
            log("%s: property %s not set (%s)" % (name, prop, e))
    c = MEL.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -700, 0)
    c.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    MEL.connect_material_property(c, "", unreal.MaterialProperty.MP_BASE_COLOR)
    fr = MEL.create_material_expression(m, unreal.MaterialExpressionFresnel, -700, 300)
    fr.set_editor_property("exponent", 3.0)
    a = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, -700, 450)
    a.set_editor_property("r", float(lo))
    b = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, -700, 520)
    b.set_editor_property("r", float(hi))
    lerp = MEL.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, -450, 400)
    MEL.connect_material_expressions(a, "", lerp, "A")
    MEL.connect_material_expressions(b, "", lerp, "B")
    MEL.connect_material_expressions(fr, "", lerp, "Alpha")
    MEL.connect_material_property(lerp, "", unreal.MaterialProperty.MP_OPACITY)
    for val, prop, y in ((rough, unreal.MaterialProperty.MP_ROUGHNESS, 200),
                         (0.0, unreal.MaterialProperty.MP_METALLIC, 300),
                         (spec, unreal.MaterialProperty.MP_SPECULAR, 100)):
        k = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, -450, y)
        k.set_editor_property("r", float(val))
        MEL.connect_material_property(k, "", prop)
    MEL.recompile_material(m)
    return m


def make_skin(name, parent_path, scalars):
    """A child of one of job 12's curtain-wall instances with residential floor heights, forced one-sided."""
    parent = unreal.load_asset(parent_path)
    if parent is None:
        raise RuntimeError("missing curtain wall %s (job 12, should be on main)" % parent_path)
    mi = _asset(name, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mi.set_editor_property("parent", parent)
    for k, v in scalars.items():
        MEL.set_material_instance_scalar_parameter_value(mi, k, float(v))
    try:
        o = mi.get_editor_property("base_property_overrides")
        o.set_editor_property("override_two_sided", True)
        o.set_editor_property("two_sided", False)
        mi.set_editor_property("base_property_overrides", o)
    except Exception as e:  # noqa: BLE001
        log("%s: one-sided override not set (%s)" % (name, e))
    MEL.update_material_instance(mi)
    return mi


def make_materials():
    m, missing = {}, []
    for key, path in EXISTING.items():
        a = unreal.load_asset(path)
        if a is None:
            missing.append(path)
        m[key] = a
    for path in (PALM, SHRUB):
        if unreal.load_asset(path) is None:
            missing.append(path)
    if missing:
        raise RuntimeError("missing assets (should be on main): " + ", ".join(missing))
    # residential glass: floor-to-ceiling, no spandrel, transom on every 3.15 m floor, lit flats at night
    res = {"FloorH": FH, "PanelW": 150.0, "SpandH": 0.0, "LitWindows": 0.75, "LitDens": 0.22, "BlindFrac": 0.18}
    # the condo towers: job 12's blue-grey glass pushed toward a mirror coating (between its BlueGrey and Silver
    # styles: more metal, a higher Fresnel floor, a stronger and less blue sky reflection), so in daylight the towers
    # read as mirror glass that carries the sky and the bay, as the Marina's waterfront towers should
    mirror = dict(res, GlassMetal=0.70, Refl=0.36, SkyGain=1.30, SkySat=0.50)
    m["skin"] = make_skin("MI_Bxnt_Skin_Tower", SKY_FLAT, mirror)
    m["skin_round"] = make_skin("MI_Bxnt_Skin_TowerRound", SKY_ROUND, mirror)
    m["skin_mid"] = make_skin("MI_Bxnt_Skin_Mid", SKY_SILVER, dict(res, PanelW=135.0))
    m["skin_club"] = make_skin("MI_Bxnt_Skin_Club", SKY_SILVER, {"FloorH": H2, "PanelW": 180.0, "SpandH": 0.0,
                                                               "LitWindows": 0.9, "LitDens": 0.45, "BlindFrac": 0.0})
    m["railglass"] = make_glass("M_Bxnt_RailGlass", (0.52, 0.64, 0.64), 0.12, 0.78)     # low-iron balustrade glass
    m["shopglass"] = make_glass("M_Bxnt_ShopGlass", (0.20, 0.25, 0.26), 0.08, 0.80)     # clear shopfront glass
    m["pool"] = make_flat("M_Bxnt_PoolWater", (0.03, 0.30, 0.38), 0.04, 0.0, glow=0.35)  # lit pool at night
    m["glowball"] = make_flat("M_Bxnt_PendantGlow", (1.0, 0.86, 0.66), 0.4, 0.0, glow=14.0)
    log("materials: %d existing loaded; made 4 curtain-wall children, 2 glasses, pool water, pendant glow in %s"
        % (len(EXISTING), ASSETS))
    return m


# ------------------------------------------------------------------ rounded rectangles (tower plan)
def rr_slab(B, key, mat, cx, cy, hw, hd, r, z0, z1, shadow=True):
    """A rounded-rectangle slab: three butted boxes and four corner discs. The discs are 0.6 cm thinner top and bottom,
    so no two tops are level where they overlap a box (they would flicker)."""
    r = max(1.0, min(r, hw - 1.0, hd - 1.0))
    B.box(key, mat, cx - hw, cx + hw, cy - (hd - r), cy + (hd - r), z0, z1, shadow)
    B.box(key, mat, cx - (hw - r), cx + (hw - r), cy + hd - r, cy + hd, z0, z1, shadow)
    B.box(key, mat, cx - (hw - r), cx + (hw - r), cy - hd, cy - hd + r, z0, z1, shadow)
    if z1 - z0 > 1.5:
        for sx in (-1.0, 1.0):
            for sy in (-1.0, 1.0):
                B.cyl(key + "_disc", mat, cx + sx * (hw - r), cy + sy * (hd - r), z0 + 0.6, z1 - 0.6, r, shadow)


def rr_path(cx, cy, hw, hd, r, segs=7):
    """The outline of a rounded rectangle as segments ((ax, ay), (bx, by), j), anticlockwise from the east side;
    j is the chord's number on its corner (0..segs-1), or -1 on a straight run."""
    r = max(1.0, min(r, hw - 1.0, hd - 1.0))
    out = []
    corners = [(1, 1, 0.0), (-1, 1, 90.0), (-1, -1, 180.0), (1, -1, 270.0)]   # (sx, sy, start angle) NE, NW, SW, SE
    straights = [((cx + hw, cy - (hd - r)), (cx + hw, cy + (hd - r))),       # east
                 ((cx + (hw - r), cy + hd), (cx - (hw - r), cy + hd)),       # north
                 ((cx - hw, cy + (hd - r)), (cx - hw, cy - (hd - r))),       # west
                 ((cx - (hw - r), cy - hd), (cx + (hw - r), cy - hd))]       # south
    for (a, b), (sx, sy, a0) in zip(straights, corners):
        out.append((a, b, -1))
        ox, oy = cx + sx * (hw - r), cy + sy * (hd - r)
        for i in range(segs):
            t0 = math.radians(a0 + 90.0 * i / segs)
            t1 = math.radians(a0 + 90.0 * (i + 1) / segs)
            out.append(((ox + r * math.cos(t0), oy + r * math.sin(t0)), (ox + r * math.cos(t1), oy + r * math.sin(t1)),
                        i))
    return out


def rr_band(B, key, mat, path, z0, z1, thick, ext=1.0, shadow=True):
    """A thin band (glass panel, cap, ring) along a rr_path. With an odd chord count the chords next to the straight
    runs and every second one between are 0.6 cm lower on top and higher at the bottom, so the small wedge where two
    pieces overlap never has two level faces."""
    for a, b, j in path:
        d = 0.6 if (j >= 0 and j % 2 == 0) else 0.0
        B.seg(key, mat, a[0], a[1], b[0], b[1], z0 + d, z1 - d, thick, ext if j >= 0 else 0.0, shadow)


# ------------------------------------------------------------------ the blocks
def read_blocks():
    if not os.path.exists(BLOCKS_JSON):
        raise RuntimeError("bayx_north_blocks.json not found next to this script: job 45 (bayx_north_streets) must "
                           "run first and write it")
    with open(BLOCKS_JSON, "r", encoding="utf-8") as f:
        data = json.load(f)
    blocks = sorted(data.get("blocks") or [], key=lambda b: str(b.get("name")))
    if not blocks:
        raise RuntimeError("bayx_north_blocks.json holds no blocks")
    pad = data.get("pad") or {}
    log("blocks json: %d blocks %s; pad %s" % (len(blocks), [b.get("name") for b in blocks],
                                               {k: pad.get(k) for k in ("x0", "x1", "y0", "y1", "top")}))
    return blocks, pad


CC_WATER_Z = -3750.0     # bay water surface (city_plan.WATER_Z)
_IGNORE = []


def hidden_actors():
    """Our own actors, and every actor whose meshes are all hidden: job 45 hides the old pad towers (bay_b1023-1040)
    but leaves their collision on, so a plain trace would stand a podium on an invisible roof."""
    out = []
    for a in EAS.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            out.append(a)
            continue
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if comps and not any(c.is_visible() for c in comps):
            out.append(a)
    return out


def trace_ground(x, y, z_from, z_to):
    """Top of the visible ground at x, y between z_from and z_to: a downward trace that skips our own actors, hidden
    actors, HLOD and landscape proxies. None on no hit."""
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    ignore = list(_IGNORE)
    for _ in range(12):
        r = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, z_from), unreal.Vector(x, y, z_to),
                                                   unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore,
                                                   unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return None
        t = h.to_tuple()
        if not t[0]:
            return None
        a = t[9] if len(t) > 9 else None
        if a is not None and ("HLOD" in a.get_actor_label() or a.get_class().get_name().startswith("Landscape")):
            ignore.append(a)
            continue
        return t[5].z
    return None


def measure_ground(r, json_z):
    """The lot top under the podium rectangle r: 3 x 3 traces from 30 m above job 45's lot top; None (and why) when
    the ground is missing, wet, uneven, or something visible stands on the lot."""
    ref = float(json_z) if json_z is not None else -3723.5
    zs = []
    for i in range(3):
        for j in range(3):
            x = r[0] + (r[1] - r[0]) * (0.1 + 0.4 * i)
            y = r[2] + (r[3] - r[2]) * (0.1 + 0.4 * j)
            zs.append(trace_ground(x, y, ref + 3000.0, ref - 600.0))
    if any(z is None for z in zs):
        return None, "no ground under %d of 9 traces" % sum(1 for z in zs if z is None)
    lo, hi = min(zs), max(zs)
    if lo < CC_WATER_Z + 5.0:
        return None, "ground at z %.1f is at the water" % lo
    if hi - lo > GROUND_SPREAD:
        return None, "ground spread %.1f cm (z %.1f..%.1f), more than %.0f: something stands on the lot" % (
            hi - lo, lo, hi, GROUND_SPREAD)
    if abs(hi - ref) > 20.0:
        log("  note: traced lot top z %.1f differs from the json's %.1f by %.1f cm; building on the trace"
            % (hi, ref, hi - ref))
    return hi, "lot top z %.1f (9 traces, spread %.1f cm)" % (hi, hi - lo)


# ------------------------------------------------------------------ the podium
class Face:
    """One side of an axis-aligned rectangle. `along` runs a0..a1 on the face, `out` is the distance outward from the
    face line F. name in E, N, W, S."""

    def __init__(self, name, r):
        self.name = name
        if name == "E":
            self.ax, self.n, self.F, self.a0, self.a1, self.yaw = "y", (1, 0), r[1], r[2], r[3], 0.0
        elif name == "W":
            self.ax, self.n, self.F, self.a0, self.a1, self.yaw = "y", (-1, 0), r[0], r[2], r[3], 180.0
        elif name == "N":
            self.ax, self.n, self.F, self.a0, self.a1, self.yaw = "x", (0, 1), r[3], r[0], r[1], 90.0
        else:
            self.ax, self.n, self.F, self.a0, self.a1, self.yaw = "x", (0, -1), r[2], r[0], r[1], 270.0

    def pt(self, a, o):
        if self.ax == "x":
            return a, self.F + o * self.n[1]
        return self.F + o * self.n[0], a

    def rect(self, s0, s1, o0, o1):
        (xa, ya), (xb, yb) = self.pt(s0, o0), self.pt(s1, o1)
        return (min(xa, xb), max(xa, xb), min(ya, yb), max(ya, yb))


def face_segments(face, lobby):
    """Bays of one ground-floor face as (kind, s0, s1), and the lobby actually placed (or None). kind is shop, lobby
    or corner (the end of an E or W face that belongs to the corner shop of the N or S face round the corner)."""
    a0, a1 = face.a0 + CORNER, face.a1 - CORNER
    ends = []
    if face.ax == "y":                       # E / W: the corner shops of N and S wrap round onto this face
        ends = [("corner", a0, face.a0 + SHOP_D), ("corner", face.a1 - SHOP_D, a1)]
        a0, a1 = face.a0 + SHOP_D, face.a1 - SHOP_D
    spans = [(a0, a1)]
    placed = None
    if lobby:
        l0, l1 = max(lobby[0], a0 + 300.0), min(lobby[1], a1 - 300.0)
        if l1 - l0 >= 600.0:
            spans = [(a0, l0), (l1, a1)]
            placed = (l0, l1)
    segs = []
    for s0, s1 in spans:
        if s1 - s0 < 250.0:                  # a sliver next to a lobby joins the lobby's pier instead of being a shop
            continue
        n = max(1, int(round((s1 - s0) / BAY)))
        for i in range(n):
            segs.append(("shop", s0 + (s1 - s0) * i / n, s0 + (s1 - s0) * (i + 1) / n))
    if placed:
        segs.append(("lobby", placed[0], placed[1]))
    segs += ends
    return sorted(segs, key=lambda q: q[1]), placed


def storefront(B, M, face, g0, g1, gz, door):
    """Glass, mullions, transom and riser from g0 to g1 (the faces of the piers or corner columns either side)."""
    if g1 - g0 < 40.0:
        return
    top = gz + H1 - PLATE_T
    B.rbox("pod_riser", M["limestone"], face.rect(g0, g1, -10.0, 5.0), gz, gz + 12.0)
    B.rbox("pod_glass", M["shopglass"], face.rect(g0, g1, -2.0, 0.0), gz + 12.0, top, shadow=False)
    n = max(1, int(round((g1 - g0) / 150.0)))
    for i in range(1, n):
        s = g0 + (g1 - g0) * i / n
        B.rbox("pod_mullion", M["black"], face.rect(s - 3.0, s + 3.0, 0.0, 6.0), gz + 12.0, top)
    B.rbox("pod_transom", M["black"], face.rect(g0, g1, 0.5, 5.5), gz + 420.0, gz + 428.0)     # faces off the mullions
    if door and n >= 2:                           # a pull handle on the door leaf beside the middle mullion
        dc = g0 + (g1 - g0) * (n // 2) / n
        B.rbox("pod_handle", M["steel"], face.rect(dc + 20.0, dc + 23.0, 6.0, 10.0), gz + 90.0, gz + 210.0)


def shop_interior(B, M, face, s0, s1, gz, kind):
    """The lit room behind a bay: floor, lit ceiling panel and the fit-out. s0..s1 is the room's extent along."""
    top = gz + H1 - PLATE_T
    B.rbox("pod_shopfloor", M["floor"], face.rect(s0, s1, -SHOP_D, -2.0), gz, gz + 10.0)
    B.rbox("pod_ceiling", M["ceiling"], face.rect(s0 + 30.0, s1 - 30.0, -SHOP_D + 30.0, -40.0), top - 3.0, top - 1.0,
           shadow=False)
    mid = (s0 + s1) / 2.0
    if kind == "shop":
        B.rbox("pod_counter", M["white"], face.rect(mid - 90.0, mid + 90.0, -SHOP_D + 40.0, -SHOP_D + 100.0),
               gz + 10.0, gz + 105.0)
        B.rbox("pod_counter_glow", M["warm"], face.rect(mid - 88.0, mid + 88.0, -SHOP_D + 100.0, -SHOP_D + 101.5),
               gz + 14.0, gz + 18.0, shadow=False)
        for d in (-0.25, 0.25):
            px = mid + d * (s1 - s0)
            B.rbox("pod_plinth", M["limestone"], face.rect(px - 60.0, px + 60.0, -330.0, -270.0), gz + 10.0, gz + 90.0)
    else:   # lobby: black marble feature wall, a white reception desk with a light line, a cluster of lit pendants
        B.rbox("lobby_wall", M["marble"], face.rect(s0 + 40.0, s1 - 40.0, -SHOP_D, -SHOP_D + 4.0), gz + 10.0, top - 5.0)
        B.rbox("lobby_desk", M["white"], face.rect(mid - 150.0, mid + 150.0, -SHOP_D + 180.0, -SHOP_D + 260.0),
               gz + 10.0, gz + 110.0)
        B.rbox("lobby_desk_glow", M["warm"], face.rect(mid - 146.0, mid + 146.0, -SHOP_D + 260.0, -SHOP_D + 261.5),
               gz + 16.0, gz + 20.0, shadow=False)
        for i in range(7):
            t = 2.0 * math.pi * i / 7.0
            x, y = face.pt(mid + 110.0 * math.cos(t), -SHOP_D / 2.0 + 90.0 * math.sin(t))
            zb = gz + 380.0 + 25.0 * (i % 3)
            B.box("lobby_pendant_wire", M["black"], x - 0.4, x + 0.4, y - 0.4, y + 0.4, zb + 16.0, top - 3.0, shadow=False)
            B.sphere("lobby_pendant", M["glowball"], x, y, zb, 16.0, shadow=False)


def lobby_front(B, M, face, l0, l1, gz, name, label):
    """Revolving door, double-height glass and a white canopy with a light line and the building's name.
    l0..l1 are the pier centres either side."""
    top = gz + H1 - PLATE_T
    mid = (l0 + l1) / 2.0
    g0, g1 = l0 + 30.0, l1 - 30.0
    dr = 115.0                                    # revolving door drum radius
    for a, b in ((g0, mid - dr - 3.0), (mid + dr + 3.0, g1)):     # riser and glass either side of the door
        B.rbox("pod_riser", M["limestone"], face.rect(a, b, -10.0, 5.0), gz, gz + 12.0)
    # the glass ends in the middle of the door's frame posts, never flush with a post face
    for a, b in ((g0, mid - dr - 6.0), (mid + dr + 6.0, g1)):
        B.rbox("pod_glass", M["shopglass"], face.rect(a, b, -2.0, 0.0), gz + 12.0, top, shadow=False)
    B.rbox("pod_glass", M["shopglass"], face.rect(mid - dr - 6.0, mid + dr + 6.0, -2.0, 0.0), gz + 275.0, top,
           shadow=False)
    n = max(2, int(round((g1 - g0) / 200.0)))
    for i in range(1, n):
        s = g0 + (g1 - g0) * i / n
        if abs(s - mid) > dr + 12.0:
            B.rbox("lobby_fin", M["steel"], face.rect(s - 2.5, s + 2.5, 0.0, 18.0), gz + 12.0, top)
    for s in (mid - dr - 6.0, mid + dr + 6.0):    # the door's own frame posts
        B.rbox("lobby_fin", M["steel"], face.rect(s - 3.0, s + 3.0, -6.0, 18.0), gz + 12.0, top)
    B.rbox("lobby_doorhead", M["steel"], face.rect(mid - dr - 3.0, mid + dr + 3.0, -4.0, 4.0), gz + 262.0, gz + 275.0)
    x, y = face.pt(mid, 0.0)                     # the revolving door: glass drum, steel crown, four glass wings
    B.cyl("lobby_drum", M["shopglass"], x, y, gz + 12.0, gz + 250.0, dr, shadow=False)
    B.cyl("lobby_drum_crown", M["steel"], x, y, gz + 250.0, gz + 262.0, dr + 5.0)
    B.cyl("lobby_drum_floor", M["steel"], x, y, gz + 2.0, gz + 11.5, dr + 3.0)    # on the pavers outside, the floor in
    for yaw in (45.0, 135.0):
        B.ybox("lobby_drum_wing", M["shopglass"], x, y, gz + 14.0, gz + 245.0, 2 * dr - 10.0, 2.0, face.yaw + yaw,
               shadow=False)
    B.cyl("lobby_drum_post", M["steel"], x, y, gz + 11.5, gz + 249.5, 4.0)
    # canopy: a white plate cantilevered 3 m over the forecourt (it stops 1 m short of the block line), a light line
    # under its front edge
    B.rbox("lobby_canopy", M["white"], face.rect(l0 - 100.0, l1 + 100.0, 0.5, 300.0), gz + 440.0, gz + 470.0)
    B.rbox("lobby_canopy_glow", M["warm"], face.rect(l0 - 90.0, l1 + 90.0, 250.0, 265.0), gz + 438.5, gz + 440.0,
           shadow=False)
    tx, ty = face.pt(mid, 300.6)
    text(label + "_canopy", name, tx, ty, gz + 455.0, face.yaw, 20.0)
    tx, ty = face.pt(mid, 30.6)
    text(label + "_fascia", name, tx, ty, top + PLATE_T / 2.0, face.yaw, 46.0)


def build_podium(B, M, r1, gz, name, lobbies, shop_i):
    """The ground floor (shops and lobbies) inside r1, its roof plate, and the planted setback on top of it.
    lobbies: face name -> ((l0, l1) wanted, building name, label). Returns (shop_i, {face: (l0, l1) placed})."""
    top = gz + H1 - PLATE_T
    core = grow(r1, -SHOP_D)
    B.rbox("pod_core", M["white"], core, gz, top)          # back of house; its faces are the shops' back walls
    for cx in (r1[0], r1[1]):                              # corner columns: one square per corner, shared by two faces
        for cy in (r1[2], r1[3]):
            sx = -1.0 if cx == r1[0] else 1.0
            sy = -1.0 if cy == r1[2] else 1.0
            B.box("pod_pier", M["limestone"], cx - sx * CORNER, cx + sx * 30.0, cy - sy * CORNER, cy + sy * 30.0,
                  gz, top)
    shops = 0
    placed = {}
    for fname in ("S", "E", "N", "W"):
        face = Face(fname, r1)
        lob = lobbies.get(fname)
        segs, got = face_segments(face, lob[0] if lob else None)
        if got:
            placed[fname] = got
        elif lob:
            log("%s: no room for the %s lobby on the %s face" % (name, lob[1], fname))
        ends = (face.a0 + CORNER, face.a1 - CORNER)
        bounds = sorted({q for _, s0, s1 in segs for q in (s0, s1)} - set(ends))
        for s in bounds:                                   # a pier and a party wall at every bay boundary
            B.rbox("pod_pier", M["limestone"], face.rect(s - 30.0, s + 30.0, -40.0, 30.0), gz, top)
            lo, hi = (face.a0 + SHOP_D, face.a1 - SHOP_D) if face.ax == "y" else (face.a0, face.a1)
            if lo - 1.0 <= s <= hi + 1.0:
                B.rbox("pod_partywall", M["white"], face.rect(s - 6.0, s + 6.0, -SHOP_D, -40.0), gz + 10.0, top)
        for kind, s0, s1 in segs:
            if kind == "lobby":
                lobby_front(B, M, face, s0, s1, gz, lob[1], lob[2])
                shop_interior(B, M, face, s0, s1, gz, "lobby")
                continue
            g0 = s0 if abs(s0 - ends[0]) < 1.0 else s0 + 30.0     # glass runs to the corner column, or to a pier
            g1 = s1 if abs(s1 - ends[1]) < 1.0 else s1 - 30.0
            storefront(B, M, face, g0, g1, gz, door=(kind == "shop"))
            if kind == "corner":
                continue
            # the N and S rooms run to the inside of the E and W glass, so the corner shops wrap round the corner
            r0 = face.a0 + 2.0 if (face.ax == "x" and abs(s0 - ends[0]) < 1.0) else s0
            r1_ = face.a1 - 2.0 if (face.ax == "x" and abs(s1 - ends[1]) < 1.0) else s1
            shop_interior(B, M, face, r0, r1_, gz, "shop")
            if s1 - s0 >= 500.0:
                nm = SHOP_NAMES[shop_i % len(SHOP_NAMES)]
                shop_i += 1
                shops += 1
                tx, ty = face.pt((s0 + s1) / 2.0, 30.6)
                # 34 cm capitals, smaller for a long name in a narrow bay (the engine font's capitals run about
                # 0.66 of the size wide), so no name runs past its shop's glass
                size = max(22.0, min(34.0, (g1 - g0 - 60.0) / (0.66 * len(nm))))
                text("%s_shop%02d" % (name, shops), nm, tx, ty, top + PLATE_T / 2.0, face.yaw, size)
                B.rbox("pod_shopfront_glow", M["warm"], face.rect(g0 + 10.0, g1 - 10.0, 8.0, 16.0), top - 1.5, top,
                       shadow=False)
    # the roof plate over the shops: limestone, 30 cm proud of the glass (the fascia the names sit on)
    B.rbox("pod_plate", M["limestone"], grow(r1, 30.0), top, gz + H1)
    # planted troughs along the ground floor roof, in front of the set-back club level
    zt = gz + H1
    for fname in ("S", "N"):            # N and S troughs run the full length; E and W ones butt against them
        f = Face(fname, r1)
        soil = planter(B, M, "pod_trough", f.rect(f.a0 + 20.0, f.a1 - 20.0, -140.0, -20.0), zt, 58.0)
        shrubs(B, f, f.a0 + 80.0, f.a1 - 80.0, -80.0, soil)
    for fname in ("E", "W"):
        f = Face(fname, r1)
        soil = planter(B, M, "pod_trough", f.rect(f.a0 + 140.0, f.a1 - 140.0, -140.0, -20.0), zt, 58.0)
        shrubs(B, f, f.a0 + 200.0, f.a1 - 200.0, -80.0, soil)
    stat("shops", shops)
    return shop_i, placed


def shrubs(B, face, s0, s1, out, z, step=105.0):
    n = max(1, int((s1 - s0) / step))
    for i in range(n + 1):
        s = s0 + (s1 - s0) * i / max(1, n)
        x, y = face.pt(s, out + (12.0 if i % 2 else -12.0))
        B.mesh("plant_shrub", SHRUB, x, y, z, (i * 67.0) % 360.0, 0.62 + 0.12 * ((i * 7) % 3))
        stat("shrubs")


def build_club_level(B, M, r2, gz, zp, label):
    """Level 2 (residents' club), set back behind the troughs: silver glass, white fins, a white roof plate; its roof
    is the amenity deck with a glass balustrade."""
    skin_box(label + "_club", M["skin_club"], r2, gz + H1 - 1.0, zp - 44.0)
    for fname in ("S", "E", "N", "W"):
        f = Face(fname, r2)
        n = max(2, int(round((f.a1 - f.a0) / 600.0)))
        for i in range(1, n):
            s = f.a0 + (f.a1 - f.a0) * i / n
            B.rbox("club_fin", M["white"], f.rect(s - 11.0, s + 11.0, 0.0, 30.0), gz + H1, zp - 45.0)
    B.rbox("club_plate", M["white"], grow(r2, 40.0), zp - 45.0, zp)
    B.rbox("deck_pavers", M["deck"], grow(r2, -15.0), zp, zp + 2.5)
    # frameless glass balustrade with a steel cap round the deck edge, on the plate's overhang
    for fname in ("S", "N"):
        f = Face(fname, r2)
        B.rbox("deck_rail", M["railglass"], f.rect(f.a0 - 21.0, f.a1 + 21.0, 19.0, 21.0), zp, zp + RAIL_H, shadow=False)
        B.rbox("deck_cap", M["steel"], f.rect(f.a0 - 22.5, f.a1 + 22.5, 17.5, 22.5), zp + RAIL_H, zp + RAIL_H + 4.0)
    for fname in ("E", "W"):
        f = Face(fname, r2)
        B.rbox("deck_rail", M["railglass"], f.rect(f.a0 - 19.0, f.a1 + 19.0, 19.0, 21.0), zp, zp + RAIL_H, shadow=False)
        B.rbox("deck_cap", M["steel"], f.rect(f.a0 - 17.5, f.a1 + 17.5, 17.5, 22.5), zp + RAIL_H, zp + RAIL_H + 4.0)


def build_forecourt(B, M, block, r1, gz, lobbies):
    """Granite pavers between the block line and the glass, palms and planters either side of each lobby canopy."""
    bx = (block[0] + 5.0, block[1] - 5.0, block[2] + 5.0, block[3] - 5.0)   # 5 cm in from the block line
    z0, z1 = gz, gz + 2.0
    B.box("court_pavers", M["pavers"], bx[0], bx[1], bx[2], r1[2], z0, z1)                 # S strip
    B.box("court_pavers", M["pavers"], bx[0], bx[1], r1[3], bx[3], z0, z1)                 # N strip
    B.box("court_pavers", M["pavers"], bx[0], r1[0], r1[2], r1[3], z0, z1)                 # W strip
    B.box("court_pavers", M["pavers"], r1[1], bx[1], r1[2], r1[3], z0, z1)                 # E strip
    for fname, (l0, l1) in lobbies.items():
        f = Face(fname, r1)
        for s in (l0 - 330.0, l1 + 330.0):           # 2.3 m clear of the canopy's ends, so no frond reaches it
            x, y = f.pt(s, 220.0)                    # fronds stay over the forecourt
            soil = planter(B, M, "court_planter", (x - 65.0, x + 65.0, y - 65.0, y + 65.0), z1, 72.0)
            B.mesh("plant_palm", PALM, x, y, soil, (s * 0.37) % 360.0, 0.55)
            stat("palms")
            for k in range(4):
                t = math.radians(45.0 + 90.0 * k)
                B.mesh("plant_shrub", SHRUB, x + 36.0 * math.cos(t), y + 36.0 * math.sin(t), soil, 90.0 * k, 0.5)


# ------------------------------------------------------------------ the amenity deck
def build_deck(B, M, gap, r2, zp):
    """Raised pool, loungers, umbrellas and palms in the gap (x0, x1) between the mid-rise and the tower. Everything
    stays at least 0.9 m inside the gap, and the palms stand on its centre line, so no frond reaches a building."""
    gx0, gx1 = gap
    z = zp + 2.5
    cx = (gx0 + gx1) / 2.0
    cy = (r2[2] + r2[3]) / 2.0
    half = (gx1 - gx0) / 2.0
    c = 40.0                                         # white coping
    pw = min(450.0, 2.0 * (half - 90.0 - 190.0 - 40.0 - c))
    pl = min(1100.0, r2[3] - r2[2] - 1900.0)
    if pw >= 250.0 and pl >= 500.0:
        pool = (cx - pw / 2, cx + pw / 2, cy - pl / 2, cy + pl / 2)
        B.box("deck_coping", M["white"], pool[0] - c, pool[1] + c, pool[3], pool[3] + c, z, z + 42.0)
        B.box("deck_coping", M["white"], pool[0] - c, pool[1] + c, pool[2] - c, pool[2], z, z + 42.0)
        B.box("deck_coping", M["white"], pool[0] - c, pool[0], pool[2], pool[3], z, z + 42.0)
        B.box("deck_coping", M["white"], pool[1], pool[1] + c, pool[2], pool[3], z, z + 42.0)
        B.rbox("deck_pool", M["pool"], pool, z, z + 34.0)
        stat("pools")
        # loungers side by side along both long sides, foot to the pool, backrest raised at the outer end
        for side in (-1.0, 1.0):
            lx = cx + side * (pw / 2 + c + 40.0 + 95.0)
            n = max(1, int((pl - 40.0) / 110.0))
            for i in range(n):
                ly = cy - pl / 2 + 20.0 + (pl - 40.0) * (i + 0.5) / n
                B.box("deck_lounger", M["white"], lx - 95.0, lx + 95.0, ly - 34.0, ly + 34.0, z + 10.0, z + 30.0)
                for dx in (-78.0, 78.0):
                    B.box("deck_lounger_leg", M["steel"], lx + dx - 2.0, lx + dx + 2.0, ly - 32.0, ly + 32.0, z, z + 10.0)
                hx = lx + side * 35.0                        # the hinge; the back rises 40 degrees toward the outer end
                bx = hx + side * 31.0 * math.cos(math.radians(40.0))
                B.add("deck_lounger_back", CUBE, M["white"],
                      unreal.Transform(unreal.Vector(bx, ly, z + 30.0 + 31.0 * math.sin(math.radians(40.0)) + 3.0),
                                       unreal.Rotator(roll=0.0, pitch=40.0, yaw=0.0 if side > 0 else 180.0),
                                       unreal.Vector(0.62, 0.66, 0.06)))
                stat("loungers")
            for i in range(1, n, 2):                        # an umbrella between every second pair of loungers
                uy = cy - pl / 2 + 20.0 + (pl - 40.0) * i / n
                ux = lx + side * 60.0
                B.cyl("deck_umbrella_base", M["steel"], ux, uy, z, z + 6.0, 22.0)
                B.cyl("deck_umbrella_pole", M["steel"], ux, uy, z + 6.0, z + 245.0, 2.5)
                B.cyl("deck_umbrella", M["umbrella"], ux, uy, z + 235.0, z + 243.0, 100.0)
                B.cyl("deck_umbrella_top", M["umbrella"], ux, uy, z + 243.0, z + 262.0, 40.0)
        # a palm in a stone planter at each end of the pool, on the gap's centre line
        for sy in (-1.0, 1.0):
            py = cy + sy * (pl / 2 + c + 190.0)
            soil = planter(B, M, "deck_planter", (cx - 75.0, cx + 75.0, py - 75.0, py + 75.0), z, 78.0)
            B.mesh("plant_palm", PALM, cx, py, soil, 50.0 + 140.0 * (sy > 0), 0.55)
            stat("palms")
    # low planters of shrubs in the four corners of the gap, against the deck's glass edge
    for px in (gx0 + 100.0, gx1 - 100.0):
        for sy in (-1.0, 1.0):
            py = (r2[3] - 90.0) if sy > 0 else (r2[2] + 90.0)
            soil = planter(B, M, "deck_planter", (px - 70.0, px + 70.0, py - 40.0, py + 40.0), z, 55.0)
            for k in (-1, 0, 1):
                B.mesh("plant_shrub", SHRUB, px + 42.0 * k, py, soil, 60.0 * (k + 1), 0.55)


# ------------------------------------------------------------------ the tower
def build_tower(B, M, cx, cy, zp, floors, wave, name, label):
    hw, hd, r = T_HW, T_HD, T_R
    zt = zp + floors * FH
    # glass body: two boxes and four round corners, each its own actor (the curtain wall maps from the actor)
    skin_box(label + "_twr_a", M["skin"], (cx - hw, cx + hw, cy - (hd - r), cy + (hd - r)), zp - 2.0, zt - 12.0)
    skin_box(label + "_twr_b", M["skin"], (cx - (hw - r), cx + (hw - r), cy - hd, cy + hd), zp - 2.0, zt - 13.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            skin_cyl("%s_twr_c%d%d" % (label, sx > 0, sy > 0), M["skin_round"], cx + sx * (hw - r), cy + sy * (hd - r),
                     r, zp - 1.0, zt - 12.5)     # the glass stops inside the 60 cm roof slab
    for k in range(1, floors + 1):
        zf = zp + k * FH
        roof = k == floors
        b = T_B0 + (T_WAVE * math.sin(2.0 * math.pi * k / 10.0) if wave else 0.0)
        if roof:
            b = T_B0 + 20.0
        bhw, bhd, br = hw + b, hd + b, r + b
        thick = 60.0 if roof else T_SLAB
        rr_slab(B, "twr_slab", M["white"], cx, cy, bhw, bhd, br, zf - thick, zf)
        # warm light line in the soffit, 30 cm out from the glass, on the four straight runs
        zs0, zs1 = zf - thick - 1.5, zf - thick
        B.box("twr_soffit_glow", M["warm"], cx - (hw - r), cx + (hw - r), cy + hd + 24.0, cy + hd + 36.0, zs0, zs1, False)
        B.box("twr_soffit_glow", M["warm"], cx - (hw - r), cx + (hw - r), cy - hd - 36.0, cy - hd - 24.0, zs0, zs1, False)
        B.box("twr_soffit_glow", M["warm"], cx + hw + 24.0, cx + hw + 36.0, cy - (hd - r), cy + (hd - r), zs0, zs1, False)
        B.box("twr_soffit_glow", M["warm"], cx - hw - 36.0, cx - hw - 24.0, cy - (hd - r), cy + (hd - r), zs0, zs1, False)
        # frameless glass balustrade 4 cm in from the slab edge, steel cap on top
        path = rr_path(cx, cy, bhw - 5.0, bhd - 5.0, br - 5.0)
        rr_band(B, "twr_rail", M["railglass"], path, zf, zf + RAIL_H, 1.6, ext=0.8, shadow=False)
        rr_band(B, "twr_cap", M["steel"], path, zf + RAIL_H, zf + RAIL_H + 4.0, 5.0, ext=1.5)
        if roof:
            continue
        # frosted privacy screens between the flats: two on each long face, one on each short face
        for px in (cx - hw * 0.34, cx + hw * 0.34):
            for sy in (-1.0, 1.0):
                y0, y1 = sorted((cy + sy * hd, cy + sy * (bhd - 8.0)))
                B.box("twr_screen", M["frosted"], px - 1.0, px + 1.0, y0, y1, zf, zf + 240.0, False)
        for sx in (-1.0, 1.0):
            x0, x1 = sorted((cx + sx * hw, cx + sx * (bhw - 8.0)))
            B.box("twr_screen", M["frosted"], x0, x1, cy - 1.0, cy + 1.0, zf, zf + 240.0, False)
        stat("balconies")
    # roof: pavers terrace, plant room with louvres, gantry, aviation light, lit white crown ring on four blades
    zr = zt + 0.0
    rr_slab(B, "twr_roofdeck", M["deck"], cx, cy, hw + T_B0 - 20.0, hd + T_B0 - 20.0, r + T_B0 - 20.0, zr, zr + 2.5)
    pr = (cx - hw * 0.45, cx + hw * 0.45, cy - hd * 0.5, cy + hd * 0.5)
    zpr = zr + 2.5
    B.rbox("twr_plantroom", M["white"], pr, zpr, zpr + 460.0)
    for fname in ("S", "E", "N", "W"):
        f = Face(fname, pr)
        B.rbox("twr_louvre", M["grille"], f.rect(f.a0 + 40.0, f.a1 - 40.0, 0.0, 4.0), zpr + 230.0, zpr + 420.0)
    B.rbox("twr_plantroof", M["membrane"], grow(pr, -10.0), zpr + 460.0, zpr + 462.0)
    gx = pr[0] + 120.0                                     # window-cleaning gantry on the plant room roof
    B.cyl("twr_gantry_mast", M["steel"], gx, cy, zpr + 462.0, zpr + 740.0, 16.0)   # ends inside the arm
    B.box("twr_gantry_arm", M["steel"], gx - 40.0, gx + hw * 0.9, cy - 18.0, cy + 18.0, zpr + 720.0, zpr + 760.0)
    B.cyl("twr_aviation", M["aviation"], pr[1] - 40.0, pr[3] - 40.0, zpr + 462.0, zpr + 520.0, 9.0, False)
    zring0 = zr + 760.0
    ro = T_B0 - 40.0                                  # ring centre line, 40 cm inside the roof's balustrade line
    rhw, rhd, rr_ = hw + ro, hd + ro, r + ro
    ring = rr_path(cx, cy, rhw, rhd, rr_)
    rr_band(B, "twr_crown", M["white"], ring, zring0, zring0 + 70.0, 70.0, ext=2.0)
    for (a, b, j) in ring:
        if j < 0:
            mx, my = (a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0
            B.seg("twr_crown_glow", M["warm"], a[0], a[1], b[0], b[1], zring0 - 1.5, zring0, 20.0, shadow=False)
            # a blade at the middle of each straight run, standing on the roof slab through the terrace pavers
            B.seg("twr_crown_blade", M["white"], mx - (b[0] - a[0]) * 0.06, my - (b[1] - a[1]) * 0.06,
                  mx + (b[0] - a[0]) * 0.06, my + (b[1] - a[1]) * 0.06, zr, zring0, 50.0)
    # the building's name on the crown ring, on the two long faces
    for sy in (-1.0, 1.0):
        text("%s_crown%d" % (label, sy > 0), name, cx, cy + sy * (rhd + 35.6), zring0 + 35.0, 90.0 if sy > 0 else 270.0,
             56.0)
    return zring0 + 70.0


# ------------------------------------------------------------------ the mid-rise
def build_midrise(B, M, mr, zp, floors, tower_east, ws, label):
    """mr = (x0, x1, y0, y1) glass body. The top two floors step back from the deck side; ws is the water side (+1 N,
    -1 S): that face carries full-width balconies, the other three carry white fins."""
    def rect_of(k):
        x0, x1, y0, y1 = mr
        cut = M_STEP * (1 if k >= floors - 2 else 0) + M_STEP * (1 if k >= floors - 1 else 0)
        return (x0, x1 - cut, y0, y1) if tower_east else (x0 + cut, x1, y0, y1)

    def plate_of(rct, k):
        x0, x1, y0, y1 = rct
        e = 60.0 if k == floors else M_PLATE
        wn = M_BAL if (k < floors) else e
        return (x0 - e, x1 + e, y0 - (wn if ws < 0 else e), y1 + (wn if ws > 0 else e))

    # glass bodies: one actor per run of floors with the same plan (the curtain wall counts floors from each bottom)
    k = 0
    run = 0
    while k < floors:
        k1 = k
        while k1 + 1 < floors and rect_of(k1 + 1) == rect_of(k):
            k1 += 1
        rct = rect_of(k)
        z0 = zp - 2.0 if k == 0 else zp + k * FH - 15.0
        skin_box("%s_mid%d" % (label, run), M["skin_mid"], rct, z0, zp + (k1 + 1) * FH - 15.0)
        # recessed white fins on the three faces without balconies, tucked under the floor plates (35 vs 40 cm)
        fz0, fz1 = zp + k * FH, zp + (k1 + 1) * FH - 15.0
        for fname in ("S", "E", "N", "W"):
            if (fname == "N" and ws > 0) or (fname == "S" and ws < 0):
                continue
            f = Face(fname, rct)
            n = max(2, int(round((f.a1 - f.a0) / 300.0)))
            for i in range(1, n):
                s = f.a0 + (f.a1 - f.a0) * i / n
                B.rbox("mid_fin", M["white"], f.rect(s - 11.0, s + 11.0, 0.0, 35.0), fz0, fz1)
        run += 1
        k = k1 + 1
    # floor plates (white), balconies, terraces and rails, floor 1 to the roof
    for k in range(1, floors + 1):
        zf = zp + k * FH
        below = rect_of(k - 1)
        above = rect_of(k) if k < floors else None
        pl = plate_of(below, k)
        B.rbox("mid_plate", M["white"], pl, zf - 30.0, zf)
        rails = []
        wy = pl[3] if ws > 0 else pl[2]                   # water-side plate edge
        gy = below[3] if ws > 0 else below[2]             # water-side glass line
        if above is None:                                 # roof: parapet glass all round
            rails += [((pl[0] + 6, pl[2] + 6), (pl[1] - 6, pl[2] + 6)), ((pl[1] - 6, pl[2] + 6), (pl[1] - 6, pl[3] - 6)),
                      ((pl[1] - 6, pl[3] - 6), (pl[0] + 6, pl[3] - 6)), ((pl[0] + 6, pl[3] - 6), (pl[0] + 6, pl[2] + 6))]
        else:
            # balcony rail along the water edge, and returns at both ends back to the glass
            rails.append(((pl[0] + 6, wy - ws * 6), (pl[1] - 6, wy - ws * 6)))
            for ex in (pl[0] + 6, pl[1] - 6):
                rails.append(((ex, wy - ws * 6), (ex, gy + ws * 2)))
            if above != below:                            # a step: the terrace on the deck side gets pavers and rails
                tx0, tx1 = (above[1], pl[1] - 12.0) if tower_east else (pl[0] + 12.0, above[0])
                B.box("mid_terrace", M["deck"], tx0, tx1, below[2], below[3], zf, zf + 2.5)
                ex = pl[1] - 6 if tower_east else pl[0] + 6
                far = pl[2] + 6 if ws > 0 else pl[3] - 6
                rails.append(((ex, gy + ws * 2), (ex, far)))
                rails.append(((tx0, far), (tx1, far)))
                stat("mid_terraces")
                for t in (0.25, 0.75):
                    px = tx0 + (tx1 - tx0) * t
                    py = (below[2] + below[3]) / 2.0
                    soil = planter(B, M, "mid_planter", (px - 45.0, px + 45.0, py - 110.0, py + 110.0), zf + 2.5, 60.0)
                    for j in range(3):
                        B.mesh("plant_shrub", SHRUB, px, py - 70.0 + 70.0 * j, soil, 40.0 * j, 0.6)
            # frosted privacy screens across the balcony between the flats
            n = max(2, int(round((below[1] - below[0]) / 600.0)))
            for i in range(1, n):
                sx = below[0] + (below[1] - below[0]) * i / n
                y0, y1 = sorted((gy, wy - ws * 10))
                B.box("mid_screen", M["frosted"], sx - 1.0, sx + 1.0, y0, y1, zf, zf + 240.0, False)
            stat("mid_balconies")
        for a, b in rails:
            B.seg("mid_rail", M["railglass"], a[0], a[1], b[0], b[1], zf, zf + RAIL_H, 1.6, shadow=False)
            # caps running north-south are 1 cm slimmer, 0.5 cm lower and 0.5 cm shorter, so where two caps meet at a
            # corner the slim one sits wholly inside the other and they never share a face
            k = 0.5 if abs(b[0] - a[0]) < abs(b[1] - a[1]) else 0.0
            B.seg("mid_cap", M["steel"], a[0], a[1], b[0], b[1], zf + RAIL_H, zf + RAIL_H + 4.0 - k, 5.0 - 2.0 * k,
                  ext=2.5 - k)
    # roof terrace: pavers, a white steel pergola, planters, a small plant room with louvres
    zr = zp + floors * FH
    top = rect_of(floors - 1)
    B.rbox("mid_roofdeck", M["deck"], grow(top, -10.0), zr, zr + 2.5)
    z = zr + 2.5
    pe = (top[0] + 150.0, top[0] + (top[1] - top[0]) * 0.55, top[2] + 200.0, top[3] - 200.0)
    for px in (pe[0], pe[1]):
        for py in (pe[2], pe[3]):
            B.box("mid_pergola_post", M["white"], px - 8.0, px + 8.0, py - 8.0, py + 8.0, z, z + 270.0)
    B.box("mid_pergola_beam", M["white"], pe[0] - 10.0, pe[1] + 10.0, pe[2] - 10.0, pe[2] + 10.0, z + 270.0, z + 290.0)
    B.box("mid_pergola_beam", M["white"], pe[0] - 10.0, pe[1] + 10.0, pe[3] - 10.0, pe[3] + 10.0, z + 270.0, z + 290.0)
    n = max(3, int((pe[1] - pe[0]) / 45.0))
    for i in range(n + 1):
        sx = pe[0] + (pe[1] - pe[0]) * i / n
        B.box("mid_pergola_slat", M["white"], sx - 3.0, sx + 3.0, pe[2] - 20.0, pe[3] + 20.0, z + 290.0, z + 305.0)
    pr = (top[0] + (top[1] - top[0]) * 0.66, top[1] - 150.0, top[2] + 300.0, top[3] - 300.0)
    if pr[1] - pr[0] > 200.0 and pr[3] - pr[2] > 200.0:
        B.rbox("mid_plantroom", M["white"], pr, z, z + 300.0)
        for fname in ("S", "E", "N", "W"):
            f = Face(fname, pr)
            B.rbox("mid_louvre", M["grille"], f.rect(f.a0 + 30.0, f.a1 - 30.0, 0.0, 4.0), z + 120.0, z + 270.0)
        B.rbox("mid_plantroof", M["membrane"], grow(pr, -8.0), z + 300.0, z + 302.0)
    return zr + 305.0


# ------------------------------------------------------------------ one block
def build_block(B, clear, M, blk, pad, idx, shop_i):
    name = str(blk.get("name", "B%d" % idx))
    cfg = CONFIGS[idx % len(CONFIGS)]
    block = (float(blk["x0"]), float(blk["x1"]), float(blk["y0"]), float(blk["y1"]))
    bw, bd = block[1] - block[0], block[3] - block[2]
    r1 = grow(block, -INSET)
    r2 = grow(r1, -STEP2)
    if r2[1] - r2[0] < 3000.0 or r2[3] - r2[2] < 2600.0:
        log("%s: skipped, block %.0f x %.0f m is too small for a podium with a tower" % (name, bw / 100, bd / 100))
        return shop_i
    # which end is the water end: the end nearer the pad edge away from the downtown tie (the pad's west edge)
    px0, px1 = float(pad.get("x0", block[0])), float(pad.get("x1", block[1]))
    py0, py1 = float(pad.get("y0", block[2])), float(pad.get("y1", block[3]))
    tower_east = (px1 - block[1]) <= (block[0] - px0)
    ws = 1.0 if (block[2] + block[3]) / 2.0 > (py0 + py1) / 2.0 else -1.0
    gz, why = measure_ground(r1, blk.get("z"))
    if gz is None:
        log("%s: skipped, %s" % (name, why))
        return shop_i
    log("%s: block %.0f..%.0f x %.0f..%.0f (%.0f x %.0f m), %s; tower on the %s end, water side %s"
        % (name, block[0], block[1], block[2], block[3], bw / 100, bd / 100, why, "east" if tower_east else "west",
           "north" if ws > 0 else "south"))
    zp = gz + H1 + H2

    # plan: tower at the water end of the club level, shifted toward the water side; mid-rise at the other end
    out_hw = T_HW + T_B0 + T_WAVE
    out_hd = T_HD + T_B0 + T_WAVE
    tcx = r2[1] - T_MARGIN - out_hw if tower_east else r2[0] + T_MARGIN + out_hw
    shift = max(0.0, (r2[3] - r2[2]) / 2.0 - T_MARGIN - out_hd)
    tcy = (r2[2] + r2[3]) / 2.0 + ws * shift
    if (r2[3] - r2[2]) / 2.0 - T_MARGIN < out_hd:
        log("%s: skipped, the club level is %.0f m deep; the tower needs %.0f m" % (
            name, (r2[3] - r2[2]) / 100, (2 * (out_hd + T_MARGIN)) / 100))
        return shop_i
    mdep = min(M_D, (r2[3] - r2[2]) - 2 * M_MARGIN - M_BAL)
    tower_w_edge = tcx - out_hw if tower_east else tcx + out_hw
    mw = M_W
    if tower_east:
        mx0 = r2[0] + M_MARGIN
        gap = tower_w_edge - (mx0 + mw + M_PLATE)
        if gap < 900.0:
            mw = max(1400.0, mw - (900.0 - gap))
        mr = (mx0, mx0 + mw, 0.0, 0.0)
        gap_x = (mr[1] + M_PLATE, tower_w_edge)
    else:
        mx1 = r2[1] - M_MARGIN
        gap = (mx1 - mw - M_PLATE) - tower_w_edge
        if gap < 900.0:
            mw = max(1400.0, mw - (900.0 - gap))
        mr = (mx1 - mw, mx1, 0.0, 0.0)
        gap_x = (tower_w_edge, mr[0] - M_PLATE)
    mcy = (r2[2] + r2[3]) / 2.0 - ws * M_BAL / 2.0
    mr = (mr[0], mr[1], mcy - mdep / 2.0, mcy + mdep / 2.0)
    build_mid = gap_x[1] - gap_x[0] >= 600.0 and mdep >= 1600.0
    if not build_mid:
        log("%s: no room for the mid-rise beside the tower (gap %.0f cm, depth %.0f cm); podium and tower only"
            % (name, gap_x[1] - gap_x[0], mdep))

    # the whole composition must be clear before anything is placed
    t_top = zp + cfg["tower_floors"] * FH + 900.0
    m_top = zp + cfg["mid_floors"] * FH + 400.0
    podium_box = grow(r1, 380.0)                         # the forecourt: canopies, planters and palms
    if not clear.is_clear(podium_box[0], podium_box[1], podium_box[2], podium_box[3], gz + 3.0, zp + 700.0,
                          what="%s podium" % name):
        log("%s: skipped, the podium footprint is not clear" % name)
        return shop_i
    t_box = (tcx - out_hw - 30.0, tcx + out_hw + 30.0, tcy - out_hd - 30.0, tcy + out_hd + 30.0)
    tower_ok = clear.is_clear(t_box[0], t_box[1], t_box[2], t_box[3], zp, t_top, what="%s tower" % name)
    m_box = (mr[0] - M_PLATE - 60, mr[1] + M_PLATE + 60, mr[2] - M_BAL - 60, mr[3] + M_BAL + 60)
    mid_ok = build_mid and clear.is_clear(m_box[0], m_box[1], m_box[2], m_box[3], zp, m_top, what="%s mid-rise" % name)

    lobbies = {}
    tface, mface = ("E", "W") if tower_east else ("W", "E")
    if tower_ok:
        lobbies[tface] = ((tcy - LOBBY_W / 2.0, tcy + LOBBY_W / 2.0), cfg["tower"], "%s_twrlobby" % name)
    if mid_ok:
        lobbies[mface] = ((mcy - LOBBY_W / 2.0, mcy + LOBBY_W / 2.0), cfg["mid"], "%s_midlobby" % name)
    shop_i, placed = build_podium(B, M, r1, gz, name, lobbies, shop_i)
    build_club_level(B, M, r2, gz, zp, name)
    build_forecourt(B, M, block, r1, gz, placed)
    clear.claim(podium_box[0], podium_box[1], podium_box[2], podium_box[3], gz, zp + 700.0)
    stat("podiums")
    if tower_ok:
        top = build_tower(B, M, tcx, tcy, zp, cfg["tower_floors"], cfg["wave"], cfg["tower"], name)
        clear.claim(t_box[0], t_box[1], t_box[2], t_box[3], zp, top)
        stat("towers")
        log("%s: tower %s, %d floors, centre %.0f,%.0f, %.0f m to the crown%s" % (
            name, cfg["tower"], cfg["tower_floors"], tcx, tcy, (top - gz) / 100, ", rippling balconies" if cfg["wave"] else ""))
    else:
        log("%s: tower skipped (not clear)" % name)
    if mid_ok:
        top = build_midrise(B, M, mr, zp, cfg["mid_floors"], tower_east, ws, name)
        clear.claim(m_box[0], m_box[1], m_box[2], m_box[3], zp, top)
        stat("midrises")
        log("%s: mid-rise %s, %d floors, %.0f x %.0f m, %.0f m high" % (
            name, cfg["mid"], cfg["mid_floors"], (mr[1] - mr[0]) / 100, (mr[3] - mr[2]) / 100, (top - gz) / 100))
    elif build_mid:
        log("%s: mid-rise skipped (not clear)" % name)
    build_deck(B, M, gap_x, r2, zp)
    return shop_i


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    gone = [a for a in EAS.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        EAS.destroy_actor(a)
    log("destroyed %d old %s* actors (only my own)" % (len(gone), P))
    blocks, pad = read_blocks()
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    _IGNORE[:] = hidden_actors()
    log("ground traces skip %d actors (own and hidden)" % len(_IGNORE))
    M = make_materials()
    B = Batch()
    shop_i = 0
    for i, blk in enumerate(blocks):
        try:
            shop_i = build_block(B, clear, M, blk, pad, i, shop_i)
        except Exception as e:  # noqa: BLE001
            log("FAILED on block %s: %s\n%s" % (blk.get("name"), e, traceback.format_exc()[-1500:]))
    B.flush()
    log("built: %s; %d glass-body actors, %d name actors"
        % (", ".join("%s %d" % kv for kv in sorted(STATS.items())) or "nothing", MADE["skins"], MADE["texts"]))
    log("skipped %d spots that were not clear" % clear.skipped)


try:
    run()
except Exception as e:  # noqa: BLE001
    log("FAILED: %s\n%s" % (e, traceback.format_exc()[-1800:]))
try:
    with open(LOG_PATH, "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
