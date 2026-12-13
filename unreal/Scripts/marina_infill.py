"""marina_infill: job 85 of the office swarm. Low waterfront buildings on the Marina pad blocks job 46 left empty.

SWARM.md table row (85), word for word:
    "The Marina pad: fill blocks job 46 left empty (low condos, a yacht club, a chandlery)"
Wave 2 layer-1 rules (jobs 80-86), word for word in short:
    "District buildings (80-86): fill what the district jobs left empty. Find empty blocks at run time: a block
    where `city_clear.Clearance` finds no building is empty; never guess. Build on `district_plan.theme_blocks(...)`
    with that district's theme and the same rules as 35-39 (`EDGE_KEEP`, plinths, skip steep lots)."
SWARM.md, "The Marina (45-47, 29)", word for word:
    "job 46 builds waterfront condo towers and mid-rises (balconies, glass, white) instead of office towers".
"The Marina: yachts, waterfront condos, Sunday afternoon."
Ryan (Dec 12): "the city should look better at night" (lit windows, warm light, uplights throughout).

What it builds (label prefix mrix_, folder Bay/North/Infill, new assets only in /Game/Bay/North/Infill):
On every block in bayx_north_blocks.json (read at run time, never copied) whose interior holds no building
(a Clearance probe finds nothing above the lot: job 46 never built there, or its run skipped it), one low
composition in the Marina look (whites, pale render, glass, brushed steel, navy canvas; no browns):
- the first empty block: a yacht club on the west half and a chandlery on the east half round a shared
  palm courtyard. The club: a two-storey clubhouse (limestone piers, glass clubroom with a bar, pendant globes
  and seating groups, set-back silver-glass upper floor with white fins, roof terrace with a pergola, planters
  and outdoor tables, a 12 m signal mast with a yard and a burgee, a canopy over the door and the club name in
  lit letters). The chandlery: a single-storey marine store (render walls, glass front with black mullions, navy
  awning with a white valance and a warm strip under it, lit fascia name), a fitted interior (counter, shelf rows,
  rolled sails, rope coils) and a fenced side yard with a mast rack, crates and planters.
- every further empty block: low condos: a four-storey walk-up (silver curtain-wall glass, white floor plates,
  full-width balconies with frameless glass rails and frosted privacy screens on the water face, white fins on the
  other faces, a glazed lobby with a canopy and the house name, a stair/lift core, a roof terrace with a pergola
  and planters) on a paved forecourt with palms and shrubs.
Real proportions: 3.15 m residential floors, 1.07 m balustrades, 1.8-2.6 m balconies. Lit and warm at night: lit
shop and club glass, warm strips under canopies, awnings and balcony soffits, pendant globes, floodlit mast yard.
Every repeated part is an instance of one actor per part; the glass bodies are one actor each, because job 12's
curtain wall maps from the actor's own frame and scale.

Where: inside each block of bayx_north_blocks.json, 4 m in from the block line (EDGE_KEEP). Nothing on the
streets, the plaza, the harbour walk or the water: the pad is dry slab, every piece stands on the traced lot top.

Rules kept:
- Additions only: it destroys only its own mrix_* actors at the start, hides nothing, and touches nothing else.
- Every footprint is checked with one city_clear.Clearance (own prefix mrix_, allow_water=True as jobs 45-47 do
  for the pad) before it is built and claimed after. The occupancy probe is a Clearance box over the block
  interior: a block holding any of job 46's buildings reads as occupied and is skipped with a log line.
- Ground-following: each half/full footprint is traced 3 x 3; a half with no ground, wet ground or a spread over
  6 cm is skipped and logged. Everything stands on the measured lot top, paving 2 cm proud of it, walls on the
  paving: no two tops share a level over the same ground.
- Needs job 45's bayx_north_blocks.json next to this script; stops with an error if the file is missing or holds
  no blocks. A run with no empty blocks builds nothing and says so (that is the correct answer, not an error).

No save step: whoever reviews the result saves it.
Run in the live editor (the PC session only, as RULES.md says), after jobs 45 and 46:
    py "Scripts/marina_infill.py"
Log: marina_infill.txt next to this script.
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
P = "mrix_"
FOLDER = "Bay/North/Infill"
ASSETS = "/Game/Bay/North/Infill"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
BLOCKS_JSON = os.path.join(HERE, "bayx_north_blocks.json")

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
PALM = "/Game/Exterior/Props/SM_ext_palm"          # ~9.5 m palm, pivot at the base
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"        # ~1 m strap-leaf shrub, pivot at the soil

# existing materials and meshes only (all checked in unreal/Content/ on main)
EXISTING = {
    "white": "/Game/Materials/CEO/M_Break_White",
    "render": "/Game/City/RealBuildings/M_RBT_Render",
    "limestone": "/Game/City/RealBuildings/M_RBT_Limestone",
    "darkstone": "/Game/City/RealBuildings/M_RB_DarkStone",
    "black": "/Game/Materials/Eli/M_Eli_MatteBlack",
    "steel": "/Game/City/StreetLife/M_Lifex_BrushedSteel",
    "lightmetal": "/Game/City/RealBuildings/M_RB_LightMetal",
    "marble": "/Game/Materials/Exterior/M_Ext_BlackMarble",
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
    "awning": "/Game/City/StreetLife/M_Lifex_UmbNavy",
    "pavers": "/Game/City/Grid/MI_Grid_Pavers",
    "granite": "/Game/City/Grid/MI_Grid_Granite",
    "lobbyglass": "/Game/City/RealBuildings/M_RB_LobbyGlass",
}
SKY_SILVER = "/Game/Bay/SkylineDetail/MI_Sky_Silver_Flat"   # job 12's curtain wall (flat faces)

# ------------------------------------------------------------------ sizes (cm)
INSET = 400.0           # block line to the building glass (job text: at least 3 m; 4 m like job 46)
GAP = 600.0             # courtyard between the club and the chandlery on a shared block
GROUND_SPREAD = 6.0     # max spread of the traced lot top over a footprint (cm)
FH = 315.0              # residential floor to floor
H1 = 420.0              # club ground floor / condo lobby
H2 = 360.0              # club upper floor
CH_H = 450.0            # chandlery single storey
CONDO_FLOORS = 4
RAIL_H = 107.0          # balustrade height
PAVE = 2.0              # forecourt paving top above the traced lot

CLUB_NAME = "HALYARD YACHT CLUB"
CHANDLERY_NAME = "TOPMARK CHANDLERY"
CONDO_NAMES = ["SPINDRIFT HOUSE", "GULLWING COURT", "LEEWARD HOUSE", "FOAMLINE RESIDENCES"]
SIGN_COLOR = (255, 238, 212)

EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
MEL = unreal.MaterialEditingLibrary
TOOLS = unreal.AssetToolsHelpers.get_asset_tools()
L = []
STATS = {}
MADE = {"skins": 0, "texts": 0, "lights": 0}


def log(msg):
    L.append(str(msg))
    print("MRIX", msg)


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
    """Instances queued by (part key, mesh); each pair becomes one ISM actor, labelled mrix_<key>."""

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


# ------------------------------------------------------------------ single actors: glass bodies, names, lights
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


def point_light(label, x, y, z, cd, radius, color=(255, 178, 110)):
    """A warm shadowless point light (no shadows: Map Check stays clean, cost stays low)."""
    lamp = EAS.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = lamp.point_light_component
    for k, v in (("intensity", cd), ("attenuation_radius", radius), ("cast_shadows", False),
                 ("light_color", unreal.Color(r=color[0], g=color[1], b=color[2], a=255))):
        c.set_editor_property(k, v)
    lamp.set_actor_label(P + label)
    lamp.set_folder_path(FOLDER + "/Lights")
    MADE["lights"] += 1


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
    """Two-sided translucent glass, Fresnel-weighted opacity (lo face-on, hi at grazing angles)."""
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
    res = {"FloorH": FH, "PanelW": 135.0, "SpandH": 0.0, "LitWindows": 0.75, "LitDens": 0.22, "BlindFrac": 0.18}
    m["skin"] = make_skin("MI_Mrix_Skin_Condo", SKY_SILVER, res)
    m["skin_club"] = make_skin("MI_Mrix_Skin_Club", SKY_SILVER,
                               {"FloorH": H2, "PanelW": 180.0, "SpandH": 0.0,
                                "LitWindows": 0.9, "LitDens": 0.45, "BlindFrac": 0.0})
    m["railglass"] = make_glass("M_Mrix_RailGlass", (0.52, 0.64, 0.64), 0.12, 0.78)
    m["shopglass"] = make_glass("M_Mrix_ShopGlass", (0.20, 0.25, 0.26), 0.08, 0.80)
    m["glowball"] = make_flat("M_Mrix_PendantGlow", (1.0, 0.86, 0.66), 0.4, 0.0, glow=14.0)
    log("materials: %d existing loaded; made 2 curtain-wall children, 2 glasses, pendant glow in %s"
        % (len(EXISTING), ASSETS))
    return m


# ------------------------------------------------------------------ faces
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
    but leaves their collision on, so a plain trace would stand a building on an invisible roof."""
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
    """The lot top under the rectangle r: 3 x 3 traces from 30 m above job 45's lot top; None (and why) when the
    ground is missing, wet, uneven, or something visible stands on the lot."""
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


def block_is_empty(clear, name, block, lot):
    """True when job 46 (or anyone else) built nothing inside the block: a Clearance box over the interior finds no
    obstacle above the lot. The probe starts 50 cm over the lot so paving and pads never count."""
    r = grow(block, -INSET)
    why = clear.blocked_by(r[0], r[1], r[2], r[3], lot + 50.0, lot + 4000.0, margin=50.0)
    if why is None:
        return True
    log("%s: occupied, not empty (probe met %s)" % (name, why))
    return False


# ------------------------------------------------------------------ shared bits
def shrubs(B, face, s0, s1, out, z, step=105.0, key="plant_shrub"):
    n = max(1, int((s1 - s0) / step))
    for i in range(n + 1):
        s = s0 + (s1 - s0) * i / max(1, n)
        x, y = face.pt(s, out + (12.0 if i % 2 else -12.0))
        B.mesh(key, SHRUB, x, y, z, (i * 67.0) % 360.0, 0.62 + 0.12 * ((i * 7) % 3))
        stat("shrubs")


def balustrade(B, M, r, z):
    """A frameless glass balustrade with a steel cap round the rectangle r at deck level z."""
    for fname in ("S", "N"):
        f = Face(fname, r)
        B.rbox("rail_glass", M["railglass"], f.rect(f.a0 - 21.0, f.a1 + 21.0, 19.0, 21.0), z, z + RAIL_H, shadow=False)
        B.rbox("rail_cap", M["steel"], f.rect(f.a0 - 22.5, f.a1 + 22.5, 17.5, 22.5), z + RAIL_H, z + RAIL_H + 4.0)
    for fname in ("E", "W"):
        f = Face(fname, r)
        B.rbox("rail_glass", M["railglass"], f.rect(f.a0 - 19.0, f.a1 + 19.0, 19.0, 21.0), z, z + RAIL_H, shadow=False)
        B.rbox("rail_cap", M["steel"], f.rect(f.a0 - 17.5, f.a1 + 17.5, 17.5, 22.5), z + RAIL_H, z + RAIL_H + 4.0)


def forecourt(B, M, block, built, gz, palms):
    """Granite pavers between the block line and the building glass, palms in planters at the corners."""
    bx = (block[0] + 5.0, block[1] - 5.0, block[2] + 5.0, block[3] - 5.0)   # 5 cm in from the block line
    z0, z1 = gz, gz + PAVE
    B.box("court_pavers", M["pavers"], bx[0], bx[1], bx[2], built[2], z0, z1)   # S strip
    B.box("court_pavers", M["pavers"], bx[0], bx[1], built[3], bx[3], z0, z1)   # N strip
    B.box("court_pavers", M["pavers"], bx[0], built[0], built[2], built[3], z0, z1)   # W strip
    B.box("court_pavers", M["pavers"], built[1], bx[1], built[2], built[3], z0, z1)   # E strip
    for i, (px, py) in enumerate(palms):
        soil = planter(B, M, "court_planter", (px - 65.0, px + 65.0, py - 65.0, py + 65.0), z1, 72.0)
        B.mesh("plant_palm", PALM, px, py, soil, (px * 0.37 + i * 53.0) % 360.0, 0.55)
        stat("palms")


def entrance_canopy(B, M, face, c0, c1, gz, name, label):
    """A white canopy on two full-height steel posts over the door, a light line under its front edge, the name above it."""
    top = gz + H1
    B.rbox("entry_canopy", M["white"], face.rect(c0 - 60.0, c1 + 60.0, 0.5, 240.0), top + 20.0, top + 44.0)
    B.rbox("entry_glow", M["warm"], face.rect(c0 - 52.0, c1 + 52.0, 196.0, 208.0), top + 18.5, top + 20.0, shadow=False)
    mid = (c0 + c1) / 2.0
    for s in (c0 - 20.0, c1 + 20.0):
        x, y = face.pt(s, 220.0)
        B.cyl("entry_rod", M["steel"], x, y, gz + PAVE, top + 22.0, 2.0)
    tx, ty = face.pt(mid, 240.6)
    text(label + "_name", name, tx, ty, top + 32.0, face.yaw, 20.0)


# ------------------------------------------------------------------ the yacht club (west half of a shared block)
def build_club(B, M, rc, gz, ws, tag):
    """Two-storey yacht club: glass clubroom on limestone piers, set-back upper floor, roof terrace, signal mast."""
    fz = gz + PAVE
    top1 = fz + H1
    top2 = top1 + H2
    r2 = grow(rc, -250.0)                       # upper floor set back behind a planted trough
    # stone plinth under the whole clubhouse: walls start on its top, paving butts against its sides
    B.rbox("club_plinth", M["darkstone"], rc, gz, fz)
    # white roof ring over the ground floor round the set-back upper floor; troughs stand on it
    B.box("club_roofring", M["white"], r2[0], r2[1], rc[2], r2[2], top1 - 25.0, top1)
    B.box("club_roofring", M["white"], r2[0], r2[1], r2[3], rc[3], top1 - 25.0, top1)
    B.box("club_roofring", M["white"], rc[0], r2[0], r2[2], r2[3], top1 - 25.0, top1)
    B.box("club_roofring", M["white"], r2[1], rc[1], r2[2], r2[3], top1 - 25.0, top1)
    # limestone corner piers and the back-of-house core; glass between the piers on all four faces
    core = grow(rc, -650.0)
    B.rbox("club_core", M["white"], core, fz, top1)
    for cx in (rc[0], rc[1]):
        for cy in (rc[2], rc[3]):
            sx = -1.0 if cx == rc[0] else 1.0
            sy = -1.0 if cy == rc[2] else 1.0
            B.box("club_pier", M["limestone"], cx - sx * 90.0, cx + sx * 30.0, cy - sy * 90.0, cy + sy * 30.0,
                  fz, top1)
    for fname in ("S", "E", "N", "W"):
        face = Face(fname, rc)
        n = max(1, int(round((face.a1 - face.a0 - 120.0) / 550.0)))
        bounds = [face.a0 + 60.0 + (face.a1 - face.a0 - 120.0) * i / n for i in range(n + 1)]
        runs = [(bounds[i] + 30.0, bounds[i + 1] - 30.0) for i in range(n)]
        if fname == "E":                            # the door leaves a gap in the glass, never an overlap
            mid_e = (face.a0 + face.a1) / 2.0
            cut = []
            for s0, s1 in runs:
                if s1 <= mid_e - 130.0 or s0 >= mid_e + 130.0:
                    cut.append((s0, s1))
                else:
                    if s0 < mid_e - 130.0:
                        cut.append((s0, mid_e - 130.0))
                    if s1 > mid_e + 130.0:
                        cut.append((mid_e + 130.0, s1))
            runs = cut
        for s0, s1 in runs:
            if s1 - s0 < 40.0:
                continue
            B.rbox("club_riser", M["limestone"], face.rect(s0, s1, -10.0, 5.0), fz, fz + 12.0)
            B.rbox("club_glass", M["shopglass"], face.rect(s0, s1, -2.0, 0.0), fz + 12.0, top1 - 25.0, shadow=False)
        for s in bounds[1:-1]:
            if fname == "E" and abs(s - mid_e) < 136.0:
                continue                                    # no mullion across the door leaves
            B.rbox("club_mullion", M["black"], face.rect(s - 3.0, s + 3.0, 0.0, 6.0), fz + 12.0, top1)
        B.rbox("club_transom", M["black"], face.rect(face.a0 + 60.0, face.a1 - 60.0, 0.5, 5.5), fz + 330.0, fz + 338.0)
    # fascia with the club name on the water face, entrance canopy on the courtyard (east) face
    wf = Face("N" if ws > 0 else "S", rc)
    tx, ty = wf.pt((wf.a0 + wf.a1) / 2.0, 8.6)
    B.rbox("club_fascia", M["limestone"], wf.rect(wf.a0 + 60.0, wf.a1 - 60.0, -14.0, 8.0), top1 - 70.0, top1 - 25.0)
    text(tag + "_fascia", CLUB_NAME, tx, ty, top1 - 35.0, wf.yaw, 44.0)
    ef = Face("E", rc)
    mid = (ef.a0 + ef.a1) / 2.0
    B.rbox("club_door_glass", M["shopglass"], ef.rect(mid - 130.0, mid + 130.0, -2.0, 0.0), fz + 12.0, top1 - 25.0,
           shadow=False)
    entrance_canopy(B, M, ef, mid - 130.0, mid + 130.0, gz, CLUB_NAME, tag)
    # clubroom fit-out: a lit ceiling tucked under the roof ring, a bar with a light line and back shelf
    B.rbox("club_ceiling", M["ceiling"], grow(rc, -10.0), top1 - 27.0, top1 - 25.0, shadow=False)
    bx = (core[0] + core[1]) / 2.0
    B.box("club_bar", M["marble"], bx - 220.0, bx + 220.0, core[2] + 60.0, core[2] + 140.0, fz, fz + 110.0)
    B.box("club_bar_glow", M["warm"], bx - 218.0, bx + 218.0, core[2] + 140.0, core[2] + 141.5, fz + 14.0, fz + 18.0,
          shadow=False)
    B.box("club_backshelf", M["darkstone"], bx - 220.0, bx + 220.0, core[2] + 12.0, core[2] + 52.0, fz + 140.0,
          fz + 260.0)
    for i in range(5):
        t = 2.0 * math.pi * i / 5.0 + 0.4
        px, py = bx + 260.0 * math.cos(t), (core[2] + core[3]) / 2.0 + 150.0 * math.sin(t)
        B.cyl("club_pendant_wire", M["black"], px, py, top1 - 114.0, top1 - 27.0, 0.4, shadow=False)
        B.sphere("club_pendant", M["glowball"], px, py, top1 - 130.0, 16.0, shadow=False)
    for i, sy in enumerate((-1.0, 1.0)):
        for j, sx in enumerate((-1.0, 1.0)):
            px = bx + sx * 420.0
            py = (core[2] + core[3]) / 2.0 + sy * 260.0 + j * 40.0
            B.box("club_sofa", M["white"], px - 110.0, px + 110.0, py - 40.0, py + 40.0, fz, fz + 55.0)
            B.box("club_sofa_back", M["white"], px - 110.0, px + 110.0, py + sy * 40.0 - 12.0, py + sy * 40.0 + 12.0,
                  fz + 55.0, fz + 110.0)
            B.box("club_table", M["steel"], px - 70.0, px + 70.0, py - sy * 130.0 - 25.0, py - sy * 130.0 + 25.0,
                  fz + 42.0, fz + 46.0)
            stat("seating_groups")
    point_light(tag + "_room", bx, (core[2] + core[3]) / 2.0, top1 - 60.0, 2500.0, 2600.0)
    # upper floor: silver glass, white fins, white roof plate; its roof is the terrace
    skin_box(tag + "_upper", M["skin_club"], r2, top1 - 1.0, top2 - 44.0)
    for fname in ("S", "E", "N", "W"):
        f = Face(fname, r2)
        n = max(2, int(round((f.a1 - f.a0) / 600.0)))
        for i in range(1, n):
            s = f.a0 + (f.a1 - f.a0) * i / n
            B.rbox("club_fin", M["white"], f.rect(s - 11.0, s + 11.0, 0.0, 30.0), top1, top2 - 45.0)
    B.rbox("club_plate", M["white"], grow(r2, 40.0), top2 - 45.0, top2)
    B.rbox("club_deck", M["deck"], grow(r2, -15.0), top2, top2 + 2.5)
    balustrade(B, M, r2, top2 + 2.5)
    # planted trough on the ground-floor roof in front of the upper floor
    zt = top1
    for fname in ("S", "N"):
        f = Face(fname, rc)
        soil = planter(B, M, "club_trough", f.rect(f.a0 + 20.0, f.a1 - 20.0, -140.0, -20.0), zt, 58.0)
        shrubs(B, f, f.a0 + 80.0, f.a1 - 80.0, -80.0, soil)
    # terrace: pergola, tables with umbrellas, planters
    cx, cy = (r2[0] + r2[1]) / 2.0, (r2[2] + r2[3]) / 2.0
    pe = (cx - 350.0, cx + 350.0, cy - 150.0, cy + 150.0)
    for px in (pe[0], pe[1]):
        for py in (pe[2], pe[3]):
            B.box("club_pergola_post", M["white"], px - 8.0, px + 8.0, py - 8.0, py + 8.0, top2 + 2.5, top2 + 272.5)
    B.box("club_pergola_beam", M["white"], pe[0] - 10.0, pe[1] + 10.0, pe[2] - 10.0, pe[2] + 10.0, top2 + 272.5,
          top2 + 292.5)
    B.box("club_pergola_beam", M["white"], pe[0] - 10.0, pe[1] + 10.0, pe[3] - 10.0, pe[3] + 10.0, top2 + 272.5,
          top2 + 292.5)
    for i in range(9):
        sx = pe[0] + (pe[1] - pe[0]) * i / 8.0
        B.box("club_pergola_slat", M["white"], sx - 3.0, sx + 3.0, pe[2] - 20.0, pe[3] + 20.0, top2 + 292.5,
              top2 + 307.5)
    for i, sy in enumerate((-1.0, 1.0)):
        ux, uy = cx - 550.0, cy + sy * 320.0
        B.cyl("club_table_base", M["steel"], ux, uy, top2 + 2.5, top2 + 8.5, 22.0)
        B.cyl("club_table_pole", M["steel"], ux, uy, top2 + 8.5, top2 + 247.5, 2.5)
        B.cyl("club_table_top", M["white"], ux, uy, top2 + 72.0, top2 + 76.0, 70.0)
        B.cyl("club_table_umb", M["umbrella"], ux, uy, top2 + 237.5, top2 + 245.5, 100.0)
        for dx in (-90.0, 90.0):
            B.box("club_chair", M["white"], ux + dx - 25.0, ux + dx + 25.0, uy - 90.0, uy - 40.0, top2 + 2.5,
                  top2 + 47.5)
    point_light(tag + "_terrace", cx, cy, top2 + 322.0, 1500.0, 2400.0)
    # signal mast at the water corner: white pole from the roof ring, yard arm, burgee, aviation-capped truck
    mx = rc[0] + 200.0 if ws < 0 else rc[1] - 200.0
    my = rc[2] + 200.0 if ws < 0 else rc[3] - 200.0
    B.cyl("club_mast_collar", M["white"], mx, my, top1, top1 + 40.0, 16.0)
    B.cyl("club_mast", M["white"], mx, my, top1, top2 + 1200.0, 9.0)
    B.box("club_mast_yard", M["white"], mx - 160.0, mx + 160.0, my - 6.0, my + 6.0, top2 + 974.0, top2 + 986.0)
    B.box("club_burgee", M["white"], mx + 12.0, mx + 212.0, my - 2.0, my + 2.0, top2 + 1090.0, top2 + 1140.0)
    B.sphere("club_truck", M["aviation"], mx, my, top2 + 1206.0, 9.0, shadow=False)
    stat("clubhouses")
    return top2 + 1215.0


# ------------------------------------------------------------------ the chandlery (east half of a shared block)
def build_chandlery(B, M, rc, gz, tag):
    """Single-storey marine store with a glass front, navy awning, fitted interior and a fenced mast yard."""
    fz = gz + PAVE
    top = fz + CH_H
    body = (rc[0] + 700.0, rc[1] - 700.0, rc[2] + 1600.0, rc[3] - 500.0)   # the store, north of the yard
    yard = (rc[0], rc[1], rc[2], rc[2] + 1300.0)                             # the mast yard, full width, south strip
    # stone plinth under the whole half: store walls and yard setts start on its top
    B.rbox("chan_plinth", M["darkstone"], rc, gz, fz)
    # render walls as pieces round the west shopfront opening (never one solid cube: the glass
    # runs and the door live on the west face, and a solid would bury them and the fit-out inside):
    # north, south and east perimeter walls, 30 cm thick, butted edge to edge; the west face is only
    # the glass runs, mullions, riser and door below, open between them. Parapet cap above.
    WT = 30.0
    B.rbox("chan_walls", M["render"], (body[0], body[1], body[3] - WT, body[3]), fz, top - 40.0)
    B.rbox("chan_walls", M["render"], (body[0], body[1], body[2], body[2] + WT), fz, top - 40.0)
    B.rbox("chan_walls", M["render"], (body[1] - WT, body[1], body[2] + WT, body[3] - WT), fz, top - 40.0)
    B.rbox("chan_base", M["darkstone"], grow(body, 4.0), fz, fz + 60.0)
    for fname in ("N", "E", "S"):
        f = Face(fname, body)
        n = max(2, int(round((f.a1 - f.a0) / 300.0)))
        for i in range(n + 1):
            s = f.a0 + (f.a1 - f.a0) * i / n
            B.rbox("chan_pilaster", M["white"], f.rect(s - 15.0, s + 15.0, 0.0, 12.0), fz + 60.0, top - 40.0)
    B.rbox("chan_cap", M["white"], grow(body, 12.0), top - 40.0, top - 28.0)
    wf = Face("W", body)
    mid = (wf.a0 + wf.a1) / 2.0
    for a, b in ((wf.a0 + 30.0, mid - 90.0), (mid + 90.0, wf.a1 - 30.0)):
        if b - a < 40.0:
            continue
        B.rbox("chan_glass", M["shopglass"], wf.rect(a, b, -2.0, 0.0), fz + 12.0, top - 40.0, shadow=False)
        n = max(1, int(round((b - a) / 150.0)))
        for i in range(1, n):
            s = a + (b - a) * i / n
            B.rbox("chan_mullion", M["black"], wf.rect(s - 3.0, s + 3.0, 0.0, 6.0), fz + 12.0, top - 40.0)
        B.rbox("chan_riser", M["limestone"], wf.rect(a, b, -10.0, 5.0), fz, fz + 12.0)
    B.rbox("chan_transom", M["black"], wf.rect(wf.a0 + 30.0, wf.a1 - 30.0, 0.5, 5.5), fz + 320.0, fz + 328.0)
    B.rbox("chan_door", M["shopglass"], wf.rect(mid - 90.0, mid + 90.0, -3.2, -1.2), fz + 12.0, top - 40.0,
           shadow=False)
    B.rbox("chan_handle", M["steel"], wf.rect(mid + 60.0, mid + 63.0, 6.0, 10.0), fz + 90.0, fz + 210.0)
    # navy awning with a white valance and a warm strip under its front edge
    B.rbox("chan_awning", M["awning"], wf.rect(wf.a0 + 10.0, wf.a1 - 10.0, 2.0, 210.0), top - 70.0, top - 58.0)
    B.rbox("chan_valance", M["white"], wf.rect(wf.a0 + 10.0, wf.a1 - 10.0, 204.0, 226.0), top - 108.0, top - 70.0)
    B.rbox("chan_awning_glow", M["warm"], wf.rect(wf.a0 + 20.0, wf.a1 - 20.0, 176.0, 188.0), top - 72.0, top - 70.0,
           shadow=False)
    for s in (wf.a0 + 40.0, wf.a1 - 40.0):
        x, y = wf.pt(s, 200.0)
        B.cyl("chan_awning_rod", M["steel"], x, y, fz, top - 60.0, 2.0)
    # lit fascia name above the awning, 0.6 cm proud of the fascia face
    nx, ny = wf.pt(mid, 6.6)
    B.rbox("chan_fascia", M["darkstone"], wf.rect(wf.a0 + 10.0, wf.a1 - 10.0, -14.0, 6.0), top - 28.0, top + 44.0)
    text(tag + "_fascia", CHANDLERY_NAME, nx, ny, top + 2.0, wf.yaw, 30.0)
    # interior: lit ceiling, counter, shelf rows, rolled sails, rope coils
    B.rbox("chan_ceiling", M["ceiling"], grow(body, -10.0), top - 43.0, top - 41.0, shadow=False)
    B.box("chan_counter", M["white"], body[0] + 200.0, body[0] + 500.0, body[2] + 120.0, body[2] + 520.0, fz,
          fz + 105.0)
    B.box("chan_counter_glow", M["warm"], body[0] + 202.0, body[0] + 498.0, body[2] + 120.0, body[2] + 121.5,
          fz + 14.0, fz + 18.0, shadow=False)
    for i in range(3):
        sy = body[2] + 700.0 + i * 420.0
        if sy + 130.0 > body[3] - 200.0:
            break
        B.box("chan_shelf", M["lightmetal"], body[0] + 700.0, body[1] - 200.0, sy - 25.0, sy + 25.0, fz, fz + 210.0)
        B.box("chan_shelf_top", M["lightmetal"], body[0] + 700.0, body[1] - 200.0, sy - 25.0, sy + 25.0, fz + 210.0,
              fz + 214.0)
        for j in range(4):
            sx = body[0] + 820.0 + j * 280.0
            if sx > body[1] - 400.0:
                break
            B.cyl("chan_sailroll", M["umbrella"], sx, sy, fz + 220.0, fz + 248.0, 14.0)
            stat("sail_rolls")
    for i in range(3):
        B.cyl("chan_rope", M["planter"], body[1] - 320.0 - i * 90.0, body[3] - 320.0, fz, fz + 26.0, 34.0)
    point_light(tag + "_room", (body[0] + body[1]) / 2.0, (body[2] + body[3]) / 2.0, top - 80.0, 1800.0, 2200.0)
    # mast yard: granite setts, a U-shaped post-and-rail fence open toward the store, a mast rack with three
    # spars lying across two X-frames, crates along the east side, a planter line along the west side
    B.rbox("chan_setts", M["granite"], yard, fz, fz + 1.5)
    for fname in ("S", "E", "W"):
        yf = Face(fname, yard)
        for s in [yf.a0 + i * 150.0 for i in range(int((yf.a1 - yf.a0) / 150.0) + 1)]:
            x, y = yf.pt(s, 0.0)
            B.box("chan_fence_post", M["steel"], x - 4.0, x + 4.0, y - 4.0, y + 4.0, fz + 1.5, fz + 111.5)
        for h in (106.0, 62.0):
            B.seg("chan_fence_rail", M["steel"], yf.pt(yf.a0, 0.0)[0], yf.pt(yf.a0, 0.0)[1],
                  yf.pt(yf.a1, 0.0)[0], yf.pt(yf.a1, 0.0)[1], fz + h, fz + h + 4.0, 4.0)
    mx, my = (yard[0] + yard[1]) / 2.0, (yard[2] + yard[3]) / 2.0
    for dx in (-260.0, 260.0):
        B.box("chan_rack_leg_a", M["steel"], mx + dx - 4.0, mx + dx + 4.0, my - 70.0, my + 70.0, fz + 1.5, fz + 131.5)
        B.box("chan_rack_leg_b", M["steel"], mx + dx - 70.0, mx + dx + 70.0, my - 4.0, my + 4.0, fz + 1.5, fz + 131.5)
    # three spars lying horizontally across the two X-frames, 12 cm thick, ends clear of the fence
    for k in range(3):
        B.ybox("chan_mast", M["white"], mx, my - 40.0 + k * 40.0, fz + 126.0, fz + 138.0,
               yard[1] - yard[0] - 600.0, 12.0, 0.0)
        stat("spars")
    for i in range(3):
        B.box("chan_crate", M["white"] if i % 2 else M["darkstone"], yard[1] - 420.0 - i * 170.0, yard[1] - 280.0 - i * 170.0,
              yard[2] + 220.0, yard[2] + 360.0, fz + 1.5, fz + 111.5)
        stat("crates")
    ysoil = planter(B, M, "chan_planter", (yard[0] + 60.0, yard[0] + 200.0, yard[2] + 60.0, yard[3] - 60.0), fz + 1.5,
                    60.0)
    for j in range(4):
        py = yard[2] + 200.0 + j * ((yard[3] - yard[2] - 400.0) / 3.0)
        B.mesh("plant_shrub", SHRUB, yard[0] + 130.0, py, ysoil, 60.0 * j, 0.6)
        stat("shrubs")
    # a floodlight pole in the yard's north-west corner so the spars read at night
    fx, fy = yard[0] + 260.0, yard[3] - 260.0
    B.cyl("chan_flood_pole", M["steel"], fx, fy, fz + 1.5, fz + 601.5, 6.0)
    B.box("chan_flood_head", M["steel"], fx - 30.0, fx + 30.0, fy - 14.0, fy + 14.0, fz + 601.5, fz + 625.5)
    B.box("chan_flood_lens", M["warm"], fx - 26.0, fx + 26.0, fy - 14.5, fy + 14.5, fz + 599.5, fz + 601.5,
          shadow=False)
    point_light(tag + "_yard", fx, fy, fz + 590.0, 1200.0, 2000.0)
    stat("chandleries")
    return top + 84.0


# ------------------------------------------------------------------ low condos (a whole empty block)
def build_condo(B, M, block, gz, ws, name, tag):
    """Four-storey walk-up: silver curtain-wall glass, white plates, water-face balconies, lobby, roof terrace."""
    fz = gz + PAVE
    rc = grow(block, -INSET - 200.0)            # 6 m forecourt to the block line on every side
    top = fz + H1 + CONDO_FLOORS * FH
    skin_box(tag + "_body", M["skin"], rc, fz - 1.0, top - 15.0)
    # stone plinth under the body: walls start on its top, paving butts against its sides
    B.rbox("condo_plinth", M["darkstone"], grow(rc, 40.0), gz, fz)
    # white floor plates with a 40 cm projection: one slab at every H1 + k*FH (the lobby
    # ceiling at H1, then the top of each of the four residential floors, so 735 cm is covered);
    # full-width balconies on the water face from the first upper floor up
    pl = grow(rc, 40.0)
    B.rbox("condo_plate", M["white"], pl, fz + H1 - 30.0, fz + H1)
    for k in range(1, CONDO_FLOORS + 1):
        zf = fz + H1 + (k - 1) * FH
        wface = "N" if ws > 0 else "S"
        B.rbox("condo_plate", M["white"], pl, zf + FH - 30.0, zf + FH)
        wf = Face(wface, rc)
        sgn = 1.0 if ws > 0 else -1.0
        yo = wf.F + sgn * 200.0                       # balcony outer edge, 2 m out from the glass
        yi = wf.F + sgn * 40.0                        # balcony inner edge, at the plate edge (never overlapping it)
        B.box("condo_balcony", M["white"], min(wf.a0 - 40.0, wf.a1 + 40.0), max(wf.a0 - 40.0, wf.a1 + 40.0),
              min(yi, yo), max(yi, yo), zf + FH - 30.0, zf + FH)
        yrail = yo - sgn * 6.0                         # rail 6 cm inside the slab edge
        B.seg("condo_rail", M["railglass"], wf.a0 - 34.0, yrail, wf.a1 + 34.0, yrail, zf + FH, zf + FH + RAIL_H, 1.6,
              shadow=False)
        B.seg("condo_cap", M["steel"], wf.a0 - 35.5, yrail, wf.a1 + 35.5, yrail, zf + FH + RAIL_H,
              zf + FH + RAIL_H + 4.0, 5.0)
        # a warm line in the balcony soffit, so the tower reads as stacked glowing bands at night
        B.seg("condo_soffit_glow", M["warm"], wf.a0 - 30.0, yo - sgn * 14.0, wf.a1 + 30.0, yo - sgn * 14.0,
              zf + FH - 31.5, zf + FH - 30.0, 10.0, shadow=False)
        n = max(2, int(round((wf.a1 - wf.a0) / 600.0)))
        for i in range(1, n):
            sx = wf.a0 + (wf.a1 - wf.a0) * i / n
            B.box("condo_screen", M["frosted"], sx - 1.0, sx + 1.0, min(yi, yo) + 8.0, max(yi, yo) - 8.0, zf + FH,
                  zf + FH + 240.0, False)
        stat("balconies")
    # white fins on the three faces without balconies, tucked under the plates
    for fname in ("S", "E", "N", "W"):
        if fname == ("N" if ws > 0 else "S"):
            continue
        f = Face(fname, rc)
        n = max(2, int(round((f.a1 - f.a0) / 300.0)))
        for i in range(1, n):
            s = f.a0 + (f.a1 - f.a0) * i / n
            B.rbox("condo_fin", M["white"], f.rect(s - 11.0, s + 11.0, 0.0, 35.0), fz + H1, top - 15.0)
    # lobby on the street face: proud glass (2 cm off the skin, never coplanar), canopy with the house name
    lobby_face = "S" if (block[2] + block[3]) / 2.0 <= (24000.0 + 40000.0) / 2.0 else "N"
    lf = Face(lobby_face, rc)
    mid = (lf.a0 + lf.a1) / 2.0
    B.rbox("condo_lobby_glass", M["lobbyglass"], lf.rect(mid - 500.0, mid + 500.0, 2.0, 4.0), fz, fz + H1 - 30.0,
           shadow=False)
    B.rbox("condo_lobby_back", M["marble"], lf.rect(mid - 500.0, mid + 500.0, -650.0, -646.0), fz, fz + H1 - 30.0)
    B.rbox("condo_lobby_desk", M["white"], lf.rect(mid - 150.0, mid + 150.0, -560.0, -480.0), fz, fz + 110.0)
    B.rbox("condo_lobby_glow", M["warm"], lf.rect(mid - 148.0, mid + 148.0, -480.0, -478.5), fz + 16.0, fz + 20.0,
           shadow=False)
    B.rbox("condo_lobby_ceiling", M["ceiling"], lf.rect(mid - 500.0, mid + 500.0, -650.0, -40.0), fz + H1 - 33.0,
           fz + H1 - 31.0, shadow=False)
    entrance_canopy(B, M, Face(lobby_face, grow(rc, 40.0)), mid - 500.0, mid + 500.0, gz, name, tag)
    point_light(tag + "_lobby", *lf.pt(mid, -300.0), fz + H1 - 60.0, 1500.0, 1800.0)
    # stair/lift core at the back: white box, louvre strips, membrane cap 60 cm proud of the roof
    bf = Face("N" if lobby_face == "S" else "S", rc)
    core = bf.rect((bf.a0 + bf.a1) / 2.0 - 450.0, (bf.a0 + bf.a1) / 2.0 + 450.0, -1250.0, -650.0)
    B.rbox("condo_core", M["white"], core, fz, top + 60.0)
    for fname in ("S", "E", "N", "W"):
        f = Face(fname, core)
        B.rbox("condo_louvre", M["grille"], f.rect(f.a0 + 60.0, f.a1 - 60.0, 0.0, 4.0), top - 260.0, top - 60.0)
    B.rbox("condo_core_cap", M["membrane"], grow(core, -8.0), top + 60.0, top + 62.0)
    # roof terrace: pavers, pergola, planters, glass balustrade
    B.rbox("condo_roofdeck", M["deck"], grow(rc, 30.0), top, top + 2.5)
    balustrade(B, M, rc, top + 2.5)
    cx, cy = (rc[0] + rc[1]) / 2.0, (rc[2] + rc[3]) / 2.0
    pe = (cx - 400.0, cx + 400.0, cy - 150.0, cy + 150.0)
    for px in (pe[0], pe[1]):
        for py in (pe[2], pe[3]):
            B.box("condo_pergola_post", M["white"], px - 8.0, px + 8.0, py - 8.0, py + 8.0, top + 2.5, top + 272.5)
    B.box("condo_pergola_beam", M["white"], pe[0] - 10.0, pe[1] + 10.0, pe[2] - 10.0, pe[2] + 10.0, top + 272.5,
          top + 292.5)
    B.box("condo_pergola_beam", M["white"], pe[0] - 10.0, pe[1] + 10.0, pe[3] - 10.0, pe[3] + 10.0, top + 272.5,
          top + 292.5)
    for i in range(11):
        sx = pe[0] + (pe[1] - pe[0]) * i / 10.0
        B.box("condo_pergola_slat", M["white"], sx - 3.0, sx + 3.0, pe[2] - 20.0, pe[3] + 20.0, top + 292.5,
              top + 307.5)
    for px in (rc[0] + 500.0, rc[1] - 500.0):
        soil = planter(B, M, "condo_planter", (px - 75.0, px + 75.0, cy - 75.0, cy + 75.0), top + 2.5, 78.0)
        B.mesh("plant_palm", PALM, px, cy, soil, (px * 0.37) % 360.0, 0.55)
        stat("palms")
    point_light(tag + "_roof", cx, cy, top + 320.0, 1200.0, 2000.0)
    # forecourt with palms at the corners
    palms = [(block[0] + INSET + 65.0, block[2] + INSET + 65.0),
             (block[1] - INSET - 65.0, block[2] + INSET + 65.0),
             (block[0] + INSET + 65.0, block[3] - INSET - 65.0),
             (block[1] - INSET - 65.0, block[3] - INSET - 65.0)]
    forecourt(B, M, block, grow(rc, 40.0), gz, palms)
    stat("condos")
    return top + 310.0


# ------------------------------------------------------------------ one block
def build_shared_block(B, clear, M, block, gz, ws, name):
    """The first empty block: the yacht club west, the chandlery east, a palm courtyard between them."""
    r1 = grow(block, -INSET)
    midx = (r1[0] + r1[1]) / 2.0
    club = (r1[0], midx - GAP / 2.0, r1[2], r1[3])
    chan = (midx + GAP / 2.0, r1[1], r1[2], r1[3])
    if club[1] - club[0] < 2000.0 or chan[1] - chan[0] < 1400.0:
        log("%s: skipped, halves %.0f x %.0f m are too small for the club and the chandlery"
            % (name, (club[1] - club[0]) / 100, (r1[3] - r1[2]) / 100))
        return False
    boxes = [(club, gz + PAVE, gz + PAVE + H1 + H2 + 1300.0, "club"),
             (chan, gz + PAVE, gz + PAVE + CH_H + 1100.0, "chandlery")]
    for r, z0, z1, what in boxes:
        if not clear.is_clear(r[0], r[1], r[2], r[3], z0, z1, what="%s %s" % (name, what)):
            log("%s: skipped, the %s footprint is not clear" % (name, what))
            return False
    # courtyard pavers, palms, and two stone benches between the halves
    court = (club[1], chan[0], r1[2], r1[3])
    B.rbox("court_pavers", M["pavers"], grow(court, -5.0), gz, gz + PAVE)
    for i, py in enumerate((r1[2] + 800.0, (r1[2] + r1[3]) / 2.0, r1[3] - 800.0)):
        soil = planter(B, M, "court_planter", (midx - 65.0, midx + 65.0, py - 65.0, py + 65.0), gz + PAVE, 72.0)
        B.mesh("plant_palm", PALM, midx, py, soil, (i * 121.0) % 360.0, 0.55)
        stat("palms")
        for k in range(4):
            t = math.radians(45.0 + 90.0 * k)
            B.mesh("plant_shrub", SHRUB, midx + 36.0 * math.cos(t), py + 36.0 * math.sin(t), soil, 90.0 * k, 0.5)
            stat("shrubs")
    for sy in (-1.0, 1.0):
        bench_y = (r1[2] + r1[3]) / 2.0 + sy * 700.0
        B.box("court_bench", M["white"], midx - 110.0, midx + 110.0, bench_y - 22.0, bench_y + 22.0,
              gz + PAVE + 45.0, gz + PAVE + 53.0)
        for dx in (-80.0, 80.0):
            B.box("court_bench_foot", M["darkstone"], midx + dx - 12.0, midx + dx + 12.0, bench_y - 18.0,
                  bench_y + 18.0, gz + PAVE, gz + PAVE + 45.0)
        stat("benches")
    t1 = build_club(B, M, club, gz, ws, name + "_club")
    clear.claim(club[0], club[1], club[2], club[3], gz, t1)
    t2 = build_chandlery(B, M, chan, gz, name + "_chan")
    clear.claim(chan[0], chan[1], chan[2], chan[3], gz, t2)
    clear.claim(court[0], court[1], court[2], court[3], gz, gz + PAVE + 800.0)
    log("%s: yacht club west, chandlery east, palm courtyard between (%.0f m wide)" % (name, GAP / 100))
    return True


def build_block(B, clear, M, blk, pad, idx, empty_i):
    name = str(blk.get("name", "B%d" % idx))
    block = (float(blk["x0"]), float(blk["x1"]), float(blk["y0"]), float(blk["y1"]))
    bw, bd = block[1] - block[0], block[3] - block[2]
    gz, why = measure_ground(grow(block, -INSET), blk.get("z"))
    if gz is None:
        log("%s: skipped, %s" % (name, why))
        return empty_i, False
    if not block_is_empty(clear, name, block, gz):
        return empty_i, False
    py0, py1 = float(pad.get("y0", block[2])), float(pad.get("y1", block[3]))
    ws = 1.0 if (block[2] + block[3]) / 2.0 > (py0 + py1) / 2.0 else -1.0
    log("%s: empty %.0f x %.0f m block, %s; water side %s"
        % (name, bw / 100, bd / 100, why, "north" if ws > 0 else "south"))
    if empty_i == 0:
        ok = build_shared_block(B, clear, M, block, gz, ws, name)
    else:
        cname = CONDO_NAMES[(empty_i - 1) % len(CONDO_NAMES)]
        r = grow(block, -INSET - 200.0)
        # the water-face balconies reach 200 cm out from the body: the check covers them too
        cr = (r[0] - 60.0, r[1] + 60.0, r[2] - (220.0 if ws < 0 else 60.0), r[3] + (220.0 if ws > 0 else 60.0))
        top = gz + PAVE + H1 + CONDO_FLOORS * FH + 400.0
        if not clear.is_clear(cr[0], cr[1], cr[2], cr[3], gz + PAVE, top,
                              what="%s condos %s" % (name, cname)):
            log("%s: skipped, the condo footprint is not clear" % name)
            return empty_i, False
        top = build_condo(B, M, block, gz, ws, cname, "%s_c%d" % (name, empty_i))
        clear.claim(cr[0], cr[1], cr[2], cr[3], gz, top)
        log("%s: low condos %s, %d floors, %.0f m high" % (name, cname, CONDO_FLOORS, (top - gz) / 100))
        ok = True
    return empty_i + 1, ok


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
    empty_i, built = 0, 0
    for i, blk in enumerate(blocks):
        try:
            empty_i, ok = build_block(B, clear, M, blk, pad, i, empty_i)
            built += 1 if ok else 0
        except Exception as e:  # noqa: BLE001
            log("FAILED on block %s: %s\n%s" % (blk.get("name"), e, traceback.format_exc()[-1500:]))
    B.flush()
    if built == 0:
        log("no empty blocks: job 46 built on every block; nothing to infill")
    log("built: %s; %d glass-body actors, %d name actors, %d lights"
        % (", ".join("%s %d" % kv for kv in sorted(STATS.items())) or "nothing", MADE["skins"], MADE["texts"],
           MADE["lights"]))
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
