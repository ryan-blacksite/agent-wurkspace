"""uptown_blvd: Uptown's palm boulevard down to the Marina (job 68 of the office swarm).

SWARM.md job 68, word for word:
"**Picture to match:** blacksite-comms `references/city/uptown.png`. Falling short of it gets the hand-in sent back.
Ryan (Dec 12): Uptown is "where all of the rich, bougie, expensive people live ... close to the marina ... a Rodeo Drive
Sunset Boulevard type feel. Eateries out on the streets ... red fucking carpet into some of the hotels or the apartments."
Pick the street from `outskirts_plan` that runs from Uptown's blocks east to the bay edge facing the Marina pad (log
which), and make it the boulevard: a double row of tall palms with uplit trunks, a planted median, warm lanterns on
black posts, cobble-look crossings, topiary in carved stone planters, sidewalk cafe seating with cream umbrellas, and at
the water end a fountain plaza looking out over the yachts. Dress the sidewalks and median only; job 34 owns the asphalt
and kerbs and job 35 the buildings. Every spot checked with `city_clear.py`."

SWARM.md's table row: "Uptown's palm boulevard down to the Marina: cafes, topiary, lanterns, a waterfront plaza"
(prefix upbx_, folder City/Uptown/Boulevard, needs 29, 34, 35).

Which street (picked at run time and logged, never hard-coded): Uptown is district_plan.theme_blocks("uptown") (A-N3 ..
D-N5). Of outskirts_plan.NEW_CROSS_STREETS, the candidates run the whole width of those blocks to Uptown's east edge and
lie between its rows; the boulevard is the candidate whose y span overlaps the Marina pad (bay_slab_n, read from
bayx_north_blocks.json when job 45 has written it, else SWARM.md's x -4000..9000, y 24000..40000), nearest
district_plan.DISTRICTS["marina"]["centre"]. On the current plan that is the cross street y 34500..37500 (centre
36000) between N3 and N4; its east end (x -7330) faces the pad across the Paseo. The boulevard is its four runs inside
Uptown, between the avenues at x -52330 .. -7330.

What it builds (label prefix upbx_, folder City/Uptown/Boulevard, new assets only in /Game/City/Uptown/Boulevard):
- Additions only. At the start it destroys only its own upbx_ actors. It never moves, hides or deletes anything else.
  Removes: nothing.
- Only on job 34's sidewalks and on top of its carriageway's centre line (the median), plus the free strip between
  the boulevard's east end and the Paseo's west sidewalk (the plaza). A stretch where job 34's sidewalk or asphalt
  isn't there (found by tracing down and reading what the trace stands on: out_roads labels its pieces oroadx_<key>,
  so a sidewalk is oroadx_walk_x, oroadx_walk_y, oroadx_corner_pad or oroadx_fillet_pad, the carriageway any
  oroadx_asph_ label, and a junction slab oroadx_asph_junction) is skipped and logged. Job 34's asphalt, kerbs,
  lamps and trees and job 35's buildings are never touched: every piece is checked against them with city_clear and
  goes round them.
- Palms: a row of tall palms (SM_ext_palm, 13-15 m) on each sidewalk, about 10 m apart in the furniture strip by the
  kerb, each in a stone-framed grate with an in-grade uplight and a narrow spot washing its trunk. Between the palms,
  black classical lantern posts with warm glass lanterns, and low clipped box hedges in stone-edged beds.
- Cafe terraces on the back strip of each sidewalk (about 1.15 m, leaving 1.7 m clear to walk): white marble bistro
  tables, cream and black chairs, square cream umbrellas through the end tables, a cream canvas windscreen with the
  cafe's invented name, a carved stone planter with topiary at each end and, where the air above is clear, string
  lights (warm bulbs every 40 cm on four slim black corner posts, hanging to about 2.85 m, above the umbrellas).
  The buildings stand 15 m inside the block line (job 35's EDGE_KEEP), so no terrace sits in front of a door.
- A raised planted median on the carriageway's centre line, 3 m wide with granite edging and rounded ends, stopping
  short of the crossings and stop bars: a clipped box hedge, cone and ball topiary, white and lavender flowers, uplights.
- Cobble-look crossings: a granite setts band with white stone stripes laid over job 34's zebra at each junction leg
  it built, edged in granite.
- The plaza at the water end: pale limestone paving with granite bands, granite steps (16 cm risers at most) up from
  the boulevard's sidewalk ends where the deck stands higher, a tiered white marble fountain (basin, two bowls with a
  raised lip and water filling them, sheets falling off their lips, a centre jet, lit from below) inside a granite
  compass ring, carved planters with spiral
  topiary, candelabra lanterns, stone benches and a stone balustrade along the east edge looking out over the Paseo to
  the Marina pad and the bay, two coin viewers at its opening, black bollards closing the carriageway end, name stones
  ("HALCYON PLAZA") and boulevard signs ("HALCYON BOULEVARD"). All names are invented.
- Every piece follows the ground: sidewalk pieces sit on the sidewalk's traced top at their own spot, median pieces on
  the asphalt's, and the plaza deck runs from below its lowest ground sample up to the boulevard's sidewalk height.
  Every spot is checked with city_clear.Clearance (blocked spots are skipped and logged) and claimed once placed.
- Repeated parts are instanced (one ISM actor per part and material). Lights: one spot per palm, every second median
  cone and four in the fountain, all without shadows.

Run in the live editor (PC session only, after jobs 34 and 35):
    py "Scripts/uptown_blvd.py"
Log: uptown_blvd.txt next to this script.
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
import city_clear as CC  # noqa: E402
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

# ------------------------------------------------------------------ names and paths
P = "upbx_"
FOLDER = "City/Uptown/Boulevard"
ASSETS = "/Game/City/Uptown/Boulevard"
GRID = "/Game/City/Grid"
PLZ = "/Game/City/Plazas"
FURN = "/Game/City/Furniture"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
PALM = "/Game/Exterior/Props/SM_ext_palm"        # ~9.5 m royal palm, pivot at the base (tower_exterior_props.py)
PAD_JSON = os.path.join(HERE, "bayx_north_blocks.json")
PAD_N = (-4000.0, 9000.0, 24000.0, 40000.0)      # bay_slab_n (SWARM.md's Outside cleanup note) if job 45's json isn't here

# ------------------------------------------------------------------ job 34's street section (out_roads.py)
ROADS = "oroadx_"                 # job 34's label prefix: what a trace has to stand on
# out_roads labels each piece P + its key (ism_actor), so these are the labels a downward trace can stand on:
WALK_LABELS = tuple(ROADS + k for k in ("walk_x", "walk_y", "corner_pad", "fillet_pad"))   # sidewalk tops
ASPH_LABEL = ROADS + "asph_"      # carriageway: asph_cross, asph_avenue, asph_paseo, asph_ramp_*, asph_junction
JUNCTION_LABEL = ROADS + "asph_junction"   # the level slab where two streets cross (a tram road's carriageway
#                                            carries it too; the boulevard and its avenues aren't tram roads)
STREET_LABELS = WALK_LABELS + (ASPH_LABEL,)
SURF_TOL = 25.0                   # how far a slab's box may top out over a piece's foot: 250 cm of slab at 10 %
HALF_ROAD = 1000.0                # carriageway half width
KERB_W = 25.0
WALK_W = 500.0                    # sidewalk width, kerb included (the street box is 2 x (HALF_ROAD + WALK_W))
D_WALK0 = HALF_ROAD + KERB_W      # 1025: sidewalk from here ...
D_WALK1 = HALF_ROAD + WALK_W      # 1500: ... to the block line (pavers to 1470, base course to 1500)
D_PROBE = 1275.0                  # where the sidewalk is read (its middle, clear of job 34's lamp and tree line at 1085)
ZEBRA_IN = 450.0                  # job 34's zebra centre from a built junction's edge
ZEBRA_BARS = [-880.0 + i * 220.0 for i in range(9)]   # our stone stripes; job 34's 17 painted bars (v -825..825,
#                                                       band 250..650 from the block line) lie under the setts

# ------------------------------------------------------------------ the boulevard's own section
D_TREE = 1150.0                   # palm / lantern / hedge line: the furniture strip by the kerb
D_TER0, D_TER1 = 1385.0, D_WALK1  # cafe terraces: the back strip (1.7 m clear to walk between 1215 and 1385)
PALM_GAP = 1000.0                 # palms about 10 m apart
PALM_S = (1.38, 1.60)             # SM_ext_palm scale: 13-15 m
PALM_H0, PALM_R0 = 950.0, 230.0   # the mesh's height and crown radius at scale 1 (for the clearance box)
TER_TABLES = 4
TER_PITCH = 160.0
TER_LEN = 70.0 + 20.0 + TER_TABLES * TER_PITCH + 20.0 + 70.0      # planter, gap, tables, gap, planter: 820
TER_GAP = 1400.0                  # at least 14 m between two terraces on one side
TER_MAX = 2                       # per side per run
MED_W = 300.0                     # median width
MED_CHUNK = 500.0
MED_FROM_JUNCTION = 1300.0        # clear of the zebra (450) and the stop bar (800) with room to spare
MED_FROM_END = 900.0              # at the plaza end (no junction)
SIDE_FROM_JUNCTION = 650.0
SIDE_FROM_END = 300.0
PLAZA_HALF = (3500.0, 3000.0, 2500.0, 2000.0, 1500.0)   # plaza half lengths tried along y, longest first
PLAZA_VAR = 120.0                 # max ground variation under the plaza deck
PLAZA_AIR = 600.0                 # the plaza volume checked clear above the deck

CAFES = ["MAISON ALBARE", "CAFE LUNE BLANCHE", "TERRASSE IVOIRE", "BISTRO CALANQUE", "LE PETIT PALMIER",
         "CAFE SABLE DORE", "SALON VERVEINE", "BRASSERIE HALCYON", "CAFE DES ORANGERS", "LA TERRASSE OPALE",
         "MAISON CELESTE", "CAFE MIRABELLE", "BISTRO LAVANDE", "SALON PERLE", "CAFE RIVAGE", "LE JARDIN BLANC"]
PLAZA_NAME = "HALCYON PLAZA"
BLVD_NAME = "HALCYON BOULEVARD"

L = []
TEXT_Q = []


def log(msg):
    L.append(str(msg))
    print(str(msg))


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


# ------------------------------------------------------------------ instancing
_sds = [None]
_mesh_cache = {}


def _mesh(m):
    if not isinstance(m, str):
        return m
    if m not in _mesh_cache:
        _mesh_cache[m] = unreal.load_asset(m)
    return _mesh_cache[m]


def ism_actor(label, mesh, mat, transforms, shadow=True):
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
    comp.set_static_mesh(_mesh(mesh))
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts the attach
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            mel.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """Instances queued by (part key, mesh, material): one actor per entry, labelled upbx_<key> (a second material
    under the same key gets _2, _3 ...)."""

    def __init__(self):
        self.q = {}

    def add(self, key, mesh, mat, t, shadow=True):
        mp = mesh if isinstance(mesh, str) else mesh.get_path_name()
        k = (key, mp, mat.get_path_name() if mat is not None else "")
        e = self.q.get(k)
        if e is None:
            e = self.q[k] = [mesh, mat, [], shadow]
        e[2].append(t)

    def box(self, key, mat, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, shadow=True):
        if sx < 0.1 or sy < 0.1 or sz < 0.1:
            return                                   # never a zero-size piece
        self.add(key, CUBE, mat, xform(x, y, z, yaw, sx / 100.0, sy / 100.0, sz / 100.0, pitch), shadow)

    def rect(self, key, mat, x0, x1, y0, y1, z0, z1, shadow=True):
        self.box(key, mat, (x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0, abs(x1 - x0), abs(y1 - y0),
                 abs(z1 - z0), 0.0, 0.0, shadow)

    def cyl(self, key, mat, x, y, z0, z1, r, shadow=True):
        h = abs(z1 - z0)
        if h < 0.1 or r < 0.1:
            return
        self.add(key, CYL, mat, xform(x, y, (z0 + z1) / 2.0, 0.0, r / 50.0, r / 50.0, h / 100.0), shadow)

    def ell(self, key, mat, x, y, z, rx, ry, rz, yaw=0.0):
        self.add(key, SPHERE, mat, xform(x, y, z, yaw, rx / 50.0, ry / 50.0, rz / 50.0))

    def seg(self, key, mesh, mat, p0, p1, r):
        """A z-up, 100 cm tall, 50 cm radius mesh stretched from p0 (its bottom) to p1 (its top)."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1e-3:
            return
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self.add(key, mesh, mat, xform((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0,
                                       yaw, r / 50.0, r / 50.0, ln / 100.0, pitch))

    def merge(self, other):
        """Take over another batch's queue (a run or the plaza that finished without an error)."""
        for k, e in other.q.items():
            mine = self.q.get(k)
            if mine is None:
                self.q[k] = [e[0], e[1], list(e[2]), e[3]]
            else:
                mine[2].extend(e[2])
        other.q = {}

    def flush(self):
        seen = {}
        n = 0
        for k in sorted(self.q):
            mesh, mat, ts, shadow = self.q[k]
            i = seen.get(k[0], 0) + 1
            seen[k[0]] = i
            ism_actor(k[0] if i == 1 else f"{k[0]}_{i}", mesh, mat, ts, shadow)
            n += len(ts)
        log(f"instanced {n} pieces in {len(self.q)} actors")
        self.q = {}
        return n




# ------------------------------------------------------------------ materials
def make_mat(name, rgb, rough=0.5, metal=0.0, emit=None):
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path)
    if m is None:
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        log(f"  note: {name}: used_with_instanced_static_meshes not set ({e})")
    col = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    col.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(col, "", MP.MP_BASE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 150)
    r.set_editor_property("r", float(rough))
    mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    mt = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 250)
    mt.set_editor_property("r", float(metal))
    mel.connect_material_property(mt, "", MP.MP_METALLIC)
    if emit:
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 350)
        e.set_editor_property("constant", unreal.LinearColor(rgb[0] * emit, rgb[1] * emit, rgb[2] * emit, 1.0))
        mel.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def glass_mat(name, rgb, lo, hi):
    """See-through glazing (city_shops' recipe): two-sided translucent, clearer face-on, more opaque at grazing angles."""
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path) or tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property("two_sided", True)
    for prop, val in (("used_with_instanced_static_meshes", True),
                      ("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING),
                      ("screen_space_reflections", False), ("allow_front_layer_translucency", False)):
        try:
            m.set_editor_property(prop, val)
        except Exception as e:  # noqa: BLE001
            log(f"  note: {name}: {prop} not set ({e})")
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -700, 0)
    c.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(c, "", MP.MP_BASE_COLOR)
    fr = mel.create_material_expression(m, unreal.MaterialExpressionFresnel, -700, 300)
    fr.set_editor_property("exponent", 3.0)
    a = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -700, 450)
    a.set_editor_property("r", float(lo))
    b = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -700, 520)
    b.set_editor_property("r", float(hi))
    lerp = mel.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, -450, 400)
    mel.connect_material_expressions(a, "", lerp, "A")
    mel.connect_material_expressions(b, "", lerp, "B")
    mel.connect_material_expressions(fr, "", lerp, "Alpha")
    mel.connect_material_property(lerp, "", MP.MP_OPACITY)
    for val, prop, y in ((0.02, MP.MP_ROUGHNESS, 200), (0.30, MP.MP_METALLIC, 300), (1.0, MP.MP_SPECULAR, 100)):
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -450, y)
        k.set_editor_property("r", val)
        mel.connect_material_property(k, "", prop)
    mel.recompile_material(m)
    return m


def surface_mic(name, kind, tile, tint, rough_lo, rough_hi, macro, nstr, fallback):
    """A world-aligned instance of city_grid's M_Grid_Surface (micro texture x macro variation, so nothing visibly
    repeats on a big wall), with its own tile, tint and roughness. Falls back to a flat material if the grid assets
    aren't in the project."""
    parent = unreal.load_asset(f"{GRID}/M_Grid_Surface")
    tex = {"Micro": unreal.load_asset(f"{GRID}/T_Grid_{kind}"), "Normal": unreal.load_asset(f"{GRID}/T_Grid_{kind}_N"),
           "Macro": unreal.load_asset(f"{GRID}/T_Grid_Macro")}
    if parent is None or any(v is None for v in tex.values()):
        log(f"  {name}: city_grid surface assets missing; flat fallback")
        return make_mat("M_Upbx_" + name[len("MI_Upbx_"):], *fallback)
    mi = unreal.load_asset(f"{ASSETS}/{name}") or tools.create_asset(name, ASSETS, unreal.MaterialInstanceConstant,
                                                                    unreal.MaterialInstanceConstantFactoryNew())
    mi.set_editor_property("parent", parent)
    for k, v in {"TileU": tile, "TileV": tile, "RoughLo": rough_lo, "RoughHi": rough_hi, "MacroStrength": macro,
                 "NormalStrength": nstr}.items():
        mel.set_material_instance_scalar_parameter_value(mi, k, float(v))
    mel.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(tint[0], tint[1], tint[2], 1.0))
    for k, v in tex.items():
        mel.set_material_instance_texture_parameter_value(mi, k, v)
    mel.update_material_instance(mi)
    return mi


def reuse(path, fallback_name, rgb, rough, metal=0.0):
    m = unreal.load_asset(path)
    if m is None:
        log(f"  {path} not found; flat fallback {fallback_name}")
        return make_mat(fallback_name, rgb, rough, metal)
    return m


def text(label, s, x, y, z, yaw, size, rgb=(244, 236, 220)):
    TEXT_Q.append((label, s, x, y, z, yaw, size, rgb))


def flush_texts():
    n = 0
    for label, s, x, y, z, yaw, size, rgb in TEXT_Q:
        a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                      unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
        c = a.text_render
        for prop, val in (("text", s), ("world_size", float(size)),
                          ("text_render_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255)),
                          ("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER),
                          ("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)):
            try:
                c.set_editor_property(prop, val)
            except Exception:  # noqa: BLE001
                if prop == "text":
                    try:
                        c.set_text(s)
                    except Exception:  # noqa: BLE001
                        pass
        a.set_actor_label(P + label)
        a.set_folder_path(FOLDER + "/Text")
        n += 1
    log(f"spawned {n} text actors")


LIGHT_Q = []


def spot_up(label, x, y, z, cd, radius, cone=16.0, color=(255, 196, 130)):
    """An upward spot (street_life's spot_up recipe), queued and spawned at the end of the run."""
    LIGHT_Q.append((label, x, y, z, cd, radius, cone, color))


def flush_lights():
    n = 0
    for label, x, y, z, cd, radius, cone, color in LIGHT_Q:
        a = ea.spawn_actor_from_class(unreal.SpotLight, unreal.Vector(x, y, z),
                                      unreal.Rotator(roll=0.0, pitch=90.0, yaw=0.0))
        c = a.spot_light_component
        for prop, val in (("intensity", float(cd)), ("attenuation_radius", float(radius)),
                          ("outer_cone_angle", float(cone)), ("inner_cone_angle", float(cone) * 0.5),
                          ("light_color", unreal.Color(r=color[0], g=color[1], b=color[2], a=255)),
                          ("cast_shadows", False)):
            try:
                c.set_editor_property(prop, val)
            except Exception as e:  # noqa: BLE001
                log(f"  note: {label}: {prop} not set ({e})")
        a.set_actor_label(P + label)
        a.set_folder_path(FOLDER + "/Lights")
        n += 1
    log(f"spawned {n} spot lights")


# ------------------------------------------------------------------ materials
def build_materials():
    M = {
        # stone: the RealBuildings limestone for planters, balustrade and plinths; marble for the fountain and tables
        "lime": reuse("/Game/City/RealBuildings/M_RBT_Limestone", "M_Upbx_Limestone", (0.80, 0.77, 0.70), 0.6),
        "lime_shadow": make_mat("M_Upbx_LimestoneCarved", (0.62, 0.59, 0.53), 0.7),
        "marble": reuse(f"{PLZ}/M_PLZ_White", "M_Upbx_Marble", (0.86, 0.85, 0.82), 0.25),
        "granite_dark": reuse(f"{GRID}/MI_Grid_BaseCourse", "M_Upbx_GraniteDark", (0.10, 0.10, 0.11), 0.4),
        "kerb": reuse(f"{GRID}/MI_Grid_Granite", "M_Upbx_Kerb", (0.55, 0.55, 0.56), 0.5),
        "pavers": surface_mic("MI_Upbx_PlazaPavers", "Pavers", 120.0, (1.58, 1.53, 1.42), 0.55, 0.75, 0.06, 0.40,
                              ((0.78, 0.75, 0.69), 0.65)),
        "setts": surface_mic("MI_Upbx_Setts", "Pavers", 36.0, (0.62, 0.62, 0.64), 0.62, 0.85, 0.12, 0.70,
                             ((0.30, 0.30, 0.31), 0.8)),
        "stripe": reuse(f"{PLZ}/M_PLZ_Stone", "M_Upbx_StripeStone", (0.84, 0.83, 0.80), 0.45),
        "soil": reuse(f"{GRID}/MI_Grid_Soil", "M_Upbx_Soil", (0.03, 0.03, 0.032), 0.95),
        "box": reuse(f"{GRID}/MI_Grid_Shrub", "M_Upbx_Boxwood", (0.04, 0.11, 0.04), 0.75),
        "stem": make_mat("M_Upbx_Stem", (0.07, 0.06, 0.05), 0.9),
        "flower_w": make_mat("M_Upbx_FlowerWhite", (0.82, 0.82, 0.79), 0.7),
        "flower_l": make_mat("M_Upbx_FlowerLavender", (0.36, 0.28, 0.55), 0.7),
        "leaf": make_mat("M_Upbx_Leaf", (0.035, 0.08, 0.03), 0.75),
        # metal, fabric, glass and light
        "black": reuse(f"{FURN}/M_Furn_Black", "M_Upbx_Black", (0.012, 0.012, 0.014), 0.4),
        "brass": make_mat("M_Upbx_Brass", (0.62, 0.48, 0.26), 0.32, 1.0),
        "canvas": make_mat("M_Upbx_CanvasCream", (0.80, 0.74, 0.62), 0.85),
        "enamel": make_mat("M_Upbx_EnamelWhite", (0.86, 0.86, 0.84), 0.3),
        "glass": glass_mat("M_Upbx_LanternGlass", (0.95, 0.90, 0.80), 0.10, 0.55),
        "glow": make_mat("M_Upbx_LanternGlow", (1.00, 0.74, 0.42), 0.5, 0.0, emit=9.0),
        "lens": make_mat("M_Upbx_Lens", (1.00, 0.86, 0.66), 0.4, 0.0, emit=7.0),
        "water": reuse(f"{PLZ}/M_PLZ_Water", "M_Upbx_Water", (0.05, 0.12, 0.13), 0.05),
        "jet": reuse(f"{PLZ}/M_PLZ_Jet", "M_Upbx_Jet", (0.80, 0.88, 0.92), 0.1),
        "pool": make_mat("M_Upbx_PoolFloor", (0.10, 0.16, 0.18), 0.5),
        "bark": reuse("/Game/Materials/Exterior/M_Ext_PalmBark", "M_Upbx_PalmBark", (0.36, 0.33, 0.28), 0.9),
    }
    return M


# ------------------------------------------------------------------ which street, and its runs
def uptown_bounds():
    rects = [OP.block(b) for b in DP.theme_blocks("uptown")]
    return (min(r[0] for r in rects), max(r[1] for r in rects), min(r[2] for r in rects), max(r[3] for r in rects))


def marina_pad():
    try:
        with open(PAD_JSON, "r", encoding="utf-8") as f:
            p = json.load(f)["pad"]
        return (float(p["x0"]), float(p["x1"]), float(p["y0"]), float(p["y1"])), "bayx_north_blocks.json"
    except Exception:  # noqa: BLE001
        return PAD_N, "SWARM.md's bay_slab_n (bayx_north_blocks.json not here yet)"


def pick_street():
    ux0, ux1, uy0, uy1 = uptown_bounds()
    pad, src = marina_pad()
    my = DP.DISTRICTS["marina"]["centre"][1]
    cands = [c for c in OP.NEW_CROSS_STREETS
             if c[0] <= ux0 + 1.0 and c[1] >= ux1 - 1.0 and uy0 < (c[2] + c[3]) / 2.0 < uy1]
    log(f"Uptown blocks span x {ux0:.0f}..{ux1:.0f}, y {uy0:.0f}..{uy1:.0f}; the Marina pad is "
        f"x {pad[0]:.0f}..{pad[1]:.0f}, y {pad[2]:.0f}..{pad[3]:.0f} ({src})")
    log("cross streets through Uptown to its east edge: " +
        (", ".join(f"y {c[2]:.0f}..{c[3]:.0f}" for c in cands) or "none"))
    if not cands:
        return None
    facing = [c for c in cands if c[2] < pad[3] and c[3] > pad[2]]
    pool = facing or cands
    c = min(pool, key=lambda s: abs((s[2] + s[3]) / 2.0 - my))
    log(f"boulevard: outskirts_plan.NEW_CROSS_STREETS y {c[2]:.0f}..{c[3]:.0f} (centre {(c[2] + c[3]) / 2.0:.0f}), "
        f"x {c[0]:.0f}..{c[1]:.0f}: " +
        ("the one whose east end faces the Marina pad across the Paseo" if facing else
         "none faces the pad, so the one nearest the Marina's centre") +
        f"; dressed inside Uptown, x {ux0:.0f}..{ux1:.0f}")
    return c, (ux0, ux1)


def runs_of(street, span):
    """The street's runs inside Uptown, split at the avenues that cross it: [(s0, s1), ...] west to east."""
    vc = (street[2] + street[3]) / 2.0
    cuts = sorted((a[0], a[1]) for a in OP.NEW_AVENUES if a[2] <= vc <= a[3] and a[1] > span[0] and a[0] < span[1])
    out = []
    s = span[0]
    for a0, a1 in cuts:
        if a0 > s + 1.0:
            out.append((s, a0))
        s = max(s, a1)
    if span[1] > s + 1.0:
        out.append((s, min(span[1], street[1])))
    return out


# ------------------------------------------------------------------ ground and clearance
class Site:
    """Reads job 34's street (the actor a downward trace stands on) and wraps city_clear for this run."""

    def __init__(self, C, vc):
        self.C = C
        self.vc = vc
        self._g = {}
        self._w = {}
        self._a = {}
        self._ign = None
        self.world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()

    def ground(self, x, y):
        k = (int(round(x / 5.0)), int(round(y / 5.0)))
        if k not in self._g:
            self._g[k] = self.C.ground(k[0] * 5.0, k[1] * 5.0)
        return self._g[k]

    def under(self, x, y, top):
        """The label of the actor whose top face is the surface at x, y (top z), or None.

        Read from the hit of a short downward trace through that surface (20 cm above to 20 cm below), never from
        city_clear's obstacle index: city_clear counts every box under SURFACE_H (40 cm) as ground and leaves it out
        of the index, so job 34's 20 cm carriageway and 15 cm sidewalk slabs are never in it. Our own upbx_ actors,
        HLOD stand-ins and landscape proxies are traced through, as city_clear's ground() does."""
        if self._ign is None:
            self._ign = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
        ignore = list(self._ign)
        for _ in range(6):
            r = unreal.SystemLibrary.line_trace_single(self.world, unreal.Vector(x, y, top + 20.0),
                                                       unreal.Vector(x, y, top - 20.0),
                                                       unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore,
                                                       unreal.DrawDebugTrace.NONE, True)
            h = CC.hit_of(r)
            if h is None:
                return None
            t = h.to_tuple()
            if not t[0]:
                return None
            a = t[9] if len(t) > 9 else None
            if a is None:
                return None
            lab = a.get_actor_label()
            if "HLOD" in lab or a.get_class().get_name().startswith("Landscape"):
                ignore.append(a)
                continue
            return lab
        return None

    def walk(self, x, sg):
        """Top of job 34's sidewalk on side sg (-1 south, +1 north) at x, or None where it isn't there."""
        k = (int(round(x / 25.0)), sg)
        if k not in self._w:
            xx, y = k[0] * 25.0, self.vc + sg * D_PROBE
            g = self.ground(xx, y)
            lab = self.under(xx, y, g) if g is not None else None
            self._w[k] = g if (lab or "").startswith(WALK_LABELS) else None
        return self._w[k]

    def asph(self, x, v=300.0):
        """(top, label) of job 34's carriageway or junction slab at x, v off the centre line, or (None, why)."""
        k = (int(round(x / 25.0)), int(round(v / 25.0)))
        if k not in self._a:
            xx, y = k[0] * 25.0, self.vc + k[1] * 25.0
            g = self.ground(xx, y)
            lab = self.under(xx, y, g) if g is not None else None
            ok = (lab or "").startswith(ASPH_LABEL)
            self._a[k] = (g, lab) if ok else (None, lab or ("no ground" if g is None else "bare ground"))
        return self._a[k]

    def free(self, x0, x1, y0, y1, z0, z1, on_street=True):
        return self.why(x0, x1, y0, y1, z0, z1, on_street) is None

    def why(self, x0, x1, y0, y1, z0, z1, on_street=True):
        """What city_clear finds in the box (margin 0), or None.

        on_street: the box is for a piece standing on job 34's traced sidewalk or carriageway top, z0 just above it.
        Then job 34's own sidewalk and carriageway slabs whose box tops out within SURF_TOL of z0 aren't obstacles:
        city_clear indexes every instance box 40 cm or taller, and on a grade a slab with fill under it is one, its
        box topping out at the slab's high end, above the foot of a piece standing lower down the same slab."""
        why = self.C.blocked_by(x0, x1, y0, y1, z0, z1, margin=0.0)
        if why is None or not on_street or not str(why).startswith(STREET_LABELS):
            return why
        q = (min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1))
        for i in self.C._hits(q, 0.0):
            b, who = self.C.boxes[i]
            if str(who).startswith(STREET_LABELS) and b[5] <= q[4] + SURF_TOL:
                continue
            return who
        return None

    def claim(self, x0, x1, y0, y1, z0, z1):
        self.C.claim(x0, x1, y0, y1, z0, z1)


def yr(vc, sg, d0, d1):
    a, b = vc + sg * d0, vc + sg * d1
    return (min(a, b), max(a, b))


# ------------------------------------------------------------------ parts
def palm(B, M, sm, rng, x, y, wt, sg, idx):
    s = rng.uniform(*PALM_S)
    B.rect("palm_frame", M["lime"], x - 68.0, x + 68.0, y - 68.0, y + 68.0, wt - 1.0, wt + 1.2, shadow=False)
    B.cyl("palm_grate", M["black"], x, y, wt, wt + 1.8, 56.0, shadow=False)
    if sm is not None:
        B.add("palm", sm, None, xform(x, y, wt + 1.0, rng.uniform(0.0, 360.0), s))
    else:                                   # stand-in: a slightly leaning ringed trunk and a crown of drooping fronds
        h = PALM_H0 * s
        lean = rng.uniform(-2.5, 2.5)
        B.seg("palm_trunk", CYL, M["bark"], (x, y, wt), (x + lean * 8.0, y, wt + h), 17.0 * s)
        for j in range(11):
            a = j * (360.0 / 11.0) + rng.uniform(-8.0, 8.0)
            L = 330.0 * s
            cx = x + lean * 8.0 + math.cos(math.radians(a)) * L * 0.45
            cy = y + math.sin(math.radians(a)) * L * 0.45
            B.box("palm_frond", M["leaf"], cx, cy, wt + h - 40.0, L, 34.0, 3.0, a, -22.0)
        B.ell("palm_crown", M["leaf"], x + lean * 8.0, y, wt + h, 45.0 * s, 45.0 * s, 35.0 * s)
    # in-grade uplight on the walkway side of the trunk, and the narrow spot that washes the trunk
    ly = y + sg * 46.0
    B.cyl("grade_uplight_rim", M["black"], x, ly, wt + 0.5, wt + 2.2, 7.5, shadow=False)
    B.cyl("grade_uplight_lens", M["lens"], x, ly, wt + 2.2, wt + 2.4, 5.5, shadow=False)
    spot_up(f"palm_{idx}", x, ly, wt + 8.0, 200.0, 1500.0, cone=16.0)
    return s


def lantern_head(B, M, x, y, z):
    """A four-sided black lantern with warm glass, sitting on z."""
    B.cyl("lantern_seat", M["black"], x, y, z, z + 6.0, 9.0)
    B.rect("lantern_floor", M["black"], x - 15.0, x + 15.0, y - 15.0, y + 15.0, z + 6.0, z + 9.0)
    B.rect("lantern_glass", M["glass"], x - 13.5, x + 13.5, y - 13.5, y + 13.5, z + 9.0, z + 49.0, shadow=False)
    B.rect("lantern_core", M["glow"], x - 6.0, x + 6.0, y - 6.0, y + 6.0, z + 14.0, z + 42.0, shadow=False)
    for dx in (-14.0, 14.0):
        for dy in (-14.0, 14.0):
            B.cyl("lantern_frame", M["black"], x + dx, y + dy, z + 6.0, z + 52.0, 1.4)
    B.rect("lantern_cap", M["black"], x - 18.0, x + 18.0, y - 18.0, y + 18.0, z + 49.0, z + 54.0)
    B.ell("lantern_roof", M["black"], x, y, z + 58.0, 17.0, 17.0, 11.0)
    B.ell("lantern_finial", M["black"], x, y, z + 71.0, 3.5, 3.5, 5.0)


def lantern_post(B, M, x, y, wt):
    """A black classical lantern post, 4.1 m: square plinth, fluted shaft with collars, lantern on top."""
    B.rect("lantern_plinth", M["black"], x - 17.0, x + 17.0, y - 17.0, y + 17.0, wt, wt + 32.0)
    B.ell("lantern_base", M["black"], x, y, wt + 38.0, 14.0, 14.0, 10.0)
    B.cyl("lantern_shaft", M["black"], x, y, wt + 32.0, wt + 330.0, 6.5)
    for zc in (wt + 80.0, wt + 300.0):
        B.cyl("lantern_collar", M["black"], x, y, zc, zc + 7.0, 9.5)
    B.ell("lantern_neck", M["black"], x, y, wt + 334.0, 9.0, 9.0, 6.0)
    lantern_head(B, M, x, y, wt + 336.0)


def candelabra(B, M, x, y, wt, along_y):
    """A three-lantern plaza lamppost, 4.6 m."""
    B.rect("lantern_plinth", M["black"], x - 22.0, x + 22.0, y - 22.0, y + 22.0, wt, wt + 40.0)
    B.cyl("candelabra_shaft", M["black"], x, y, wt + 40.0, wt + 385.0, 9.0)
    for zc in (wt + 95.0, wt + 360.0):
        B.cyl("lantern_collar", M["black"], x, y, zc, zc + 8.0, 12.5)
    ax, ay = (0.0, 1.0) if along_y else (1.0, 0.0)
    B.box("candelabra_arm", M["black"], x, y, wt + 380.0, 150.0 * ax + 6.0 * ay, 150.0 * ay + 6.0 * ax, 6.0)
    for k in (-1.0, 1.0):
        lantern_head(B, M, x + k * 72.0 * ax, y + k * 72.0 * ay, wt + 383.0)
    lantern_head(B, M, x, y, wt + 392.0)


def hedge_bed(B, M, x, y, wt, length):
    B.rect("bed_edge", M["lime"], x - length / 2.0 - 8.0, x + length / 2.0 + 8.0, y - 38.0, y + 38.0, wt - 2.0, wt + 10.0)
    B.rect("bed_soil", M["soil"], x - length / 2.0, x + length / 2.0, y - 30.0, y + 30.0, wt + 10.0, wt + 11.0,
           shadow=False)
    B.rect("bed_hedge", M["box"], x - length / 2.0 + 4.0, x + length / 2.0 - 4.0, y - 23.0, y + 23.0, wt + 11.0,
           wt + 56.0)
    B.rect("bed_hedge_top", M["box"], x - length / 2.0 + 8.0, x + length / 2.0 - 8.0, y - 19.0, y + 19.0,
           wt + 56.0, wt + 60.0)


def topiary(B, M, x, y, z0, kind, s=1.0):
    if kind == "ball":
        B.cyl("topiary_stem", M["stem"], x, y, z0, z0 + 18.0 * s, 2.5)
        B.ell("topiary", M["box"], x, y, z0 + 50.0 * s, 32.0 * s, 32.0 * s, 32.0 * s)
    elif kind == "spiral":
        B.cyl("topiary_stem", M["stem"], x, y, z0, z0 + 132.0 * s, 2.0)
        n = 28
        for i in range(n):
            t = i / (n - 1.0)
            a = t * 3.5 * 2.0 * math.pi
            rh = 21.0 * (1.0 - 0.7 * t) * s
            r = 15.0 * (1.0 - 0.6 * t) * s
            B.ell("topiary", M["box"], x + rh * math.cos(a), y + rh * math.sin(a), z0 + (12.0 + t * 118.0) * s,
                  r, r, r * 0.9)
        B.ell("topiary", M["box"], x, y, z0 + 134.0 * s, 6.0 * s, 6.0 * s, 6.0 * s)
    elif kind == "cone":
        for r, zc in ((31.0, 26.0), (25.0, 56.0), (18.0, 84.0), (11.0, 106.0), (5.0, 120.0)):
            B.ell("topiary", M["box"], x, y, z0 + zc * s, r * s, r * s, r * s * 1.05)
    else:                                   # "double": two balls on a clear stem
        B.cyl("topiary_stem", M["stem"], x, y, z0, z0 + 98.0 * s, 2.5)
        B.ell("topiary", M["box"], x, y, z0 + 30.0 * s, 27.0 * s, 27.0 * s, 25.0 * s)
        B.ell("topiary", M["box"], x, y, z0 + 98.0 * s, 19.0 * s, 19.0 * s, 18.0 * s)


def carved_planter(B, M, x, y, wt, kind, s=1.0):
    """A carved limestone planter (plinth, body with raised panels on all four faces, cornice) with topiary."""
    B.rect("planter_plinth", M["lime"], x - 38.0 * s, x + 38.0 * s, y - 38.0 * s, y + 38.0 * s, wt, wt + 8.0 * s)
    B.rect("planter_body", M["lime"], x - 32.0 * s, x + 32.0 * s, y - 32.0 * s, y + 32.0 * s, wt + 8.0 * s,
           wt + 58.0 * s)
    for ux, uy in ((1.0, 0.0), (-1.0, 0.0), (0.0, 1.0), (0.0, -1.0)):
        px, py = x + ux * 32.6 * s, y + uy * 32.6 * s
        B.box("planter_panel", M["lime_shadow"], px, py, wt + 33.0 * s, (1.2 if ux else 44.0) * s,
              (1.2 if uy else 44.0) * s, 32.0 * s)
        B.box("planter_panel_face", M["lime"], px + ux * 0.8 * s, py + uy * 0.8 * s, wt + 33.0 * s,
              (1.2 if ux else 36.0) * s, (1.2 if uy else 36.0) * s, 24.0 * s)
    B.rect("planter_cornice", M["lime"], x - 37.0 * s, x + 37.0 * s, y - 37.0 * s, y + 37.0 * s, wt + 58.0 * s,
           wt + 65.0 * s)
    B.rect("planter_lip", M["lime"], x - 39.0 * s, x + 39.0 * s, y - 39.0 * s, y + 39.0 * s, wt + 65.0 * s,
           wt + 68.0 * s)
    B.rect("planter_soil", M["soil"], x - 31.0 * s, x + 31.0 * s, y - 31.0 * s, y + 31.0 * s, wt + 66.0 * s,
           wt + 68.6 * s, shadow=False)
    topiary(B, M, x, y, wt + 68.0 * s, kind, s)


def bistro_chair(B, M, x, y, wt, f):
    """A cream and black bistro chair facing +x (f 1) or -x (f -1)."""
    for dx in (-17.0, 17.0):
        for dy in (-17.0, 17.0):
            top = wt + (88.0 if dx * f < 0 else 45.0)
            B.cyl("chair_leg", M["black"], x + dx, y + dy, wt, top, 1.3, shadow=False)
    B.rect("chair_seat", M["canvas"], x - 21.0, x + 21.0, y - 21.0, y + 21.0, wt + 44.0, wt + 49.0)
    B.box("chair_back", M["canvas"], x - f * 18.0, y, wt + 72.0, 3.0, 38.0, 30.0)
    B.box("chair_rail", M["black"], x - f * 18.0, y, wt + 88.0, 3.0, 40.0, 2.5, shadow=False)


def bistro_table(B, M, x, y, wt):
    B.cyl("table_foot", M["black"], x, y, wt, wt + 2.0, 21.0, shadow=False)
    B.cyl("table_column", M["black"], x, y, wt + 2.0, wt + 72.0, 3.0, shadow=False)
    B.cyl("table_top", M["marble"], x, y, wt + 72.0, wt + 75.0, 30.0)


def umbrella(B, M, x, y, wt):
    """A square cream market umbrella, 2.3 m, its apex 2.55 m up, its pole through a table (the weighted base under
    the table's foot)."""
    apex = wt + 255.0
    B.rect("umbrella_base", M["black"], x - 22.0, x + 22.0, y - 22.0, y + 22.0, wt, wt + 8.0)
    B.cyl("umbrella_base_cap", M["black"], x, y, wt + 8.0, wt + 11.0, 9.0, shadow=False)
    B.cyl("umbrella_pole", M["black"], x, y, wt + 8.0, apex + 4.0, 2.4, shadow=False)
    t = math.tan(math.radians(14.0))
    for k in range(4):
        a = math.radians(90.0 * k)
        cx, cy = x + math.cos(a) * 57.5, y + math.sin(a) * 57.5
        B.box("umbrella_canopy", M["canvas"], cx, cy, apex - 57.5 * t, 115.0 / math.cos(math.radians(14.0)), 230.0,
              2.5, 90.0 * k, -14.0)
        vx, vy = x + math.cos(a) * 115.0, y + math.sin(a) * 115.0
        B.box("umbrella_valance", M["canvas"], vx, vy, apex - 115.0 * t - 8.0, 1.2, 230.0, 14.0, 90.0 * k, 0.0)
    B.ell("umbrella_finial", M["black"], x, y, apex + 6.0, 4.0, 4.0, 5.0)


def stone_bench(B, M, x, y, g, along_y):
    sx, sy = (50.0, 180.0) if along_y else (180.0, 50.0)
    for k in (-1.0, 1.0):
        px, py = (x, y + k * 62.0) if along_y else (x + k * 62.0, y)
        B.box("bench_support", M["lime"], px, py, g + 20.0, (40.0 if along_y else 14.0), (14.0 if along_y else 40.0),
              40.0)
    B.box("bench_seat", M["lime"], x, y, g + 45.0, sx, sy, 10.0)


def bollard(B, M, x, y, g):
    B.cyl("bollard", M["black"], x, y, g, g + 80.0, 11.0)
    B.cyl("bollard_collar", M["brass"], x, y, g + 62.0, g + 66.0, 12.2, shadow=False)
    B.ell("bollard_cap", M["black"], x, y, g + 80.0, 11.0, 11.0, 6.0)


def street_sign(B, M, x, y, g, yaw_face):
    """A black post with a white enamel name plate, named on both faces."""
    B.cyl("sign_post", M["black"], x, y, g, g + 285.0, 4.5)
    B.ell("sign_finial", M["black"], x, y, g + 289.0, 5.5, 5.5, 7.0)
    along_x = abs(math.sin(math.radians(yaw_face))) > 0.5      # a plate facing north/south runs along x
    B.box("sign_plate", M["enamel"], x, y, g + 248.0, 120.0 if along_x else 3.0, 3.0 if along_x else 120.0, 24.0)
    B.box("sign_border", M["black"], x, y, g + 248.0, 124.0 if along_x else 2.4, 2.4 if along_x else 124.0, 28.0,
          shadow=False)
    for k in (1.0, -1.0):
        yaw = yaw_face if k > 0 else (yaw_face + 180.0) % 360.0
        nx, ny = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        text("sign", BLVD_NAME, x + nx * 2.2, y + ny * 2.2, g + 248.0, yaw, 11.0, rgb=(22, 22, 26))


# ------------------------------------------------------------------ the sidewalks
def dress_side(S, B, M, sm, rng, run, sg, names, stats):
    """Palms, lanterns, hedge beds and cafe terraces on one sidewalk of one run."""
    vc = S.vc
    lo, hi = run["lo"], run["hi"]
    yt = vc + sg * D_TREE
    # palms: greedy from the west, about PALM_GAP apart, wherever trunk and crown are clear
    palms = []
    smax = PALM_S[1]
    R = PALM_R0 * smax
    H = PALM_H0 * smax
    t = lo + 70.0
    no_walk = 0
    while t <= hi - 70.0:
        if palms and t - palms[-1] < PALM_GAP:
            t += 50.0
            continue
        wt = S.walk(t, sg)
        if wt is None:
            no_walk += 1
            t += 50.0
            continue
        if S.free(t - 70.0, t + 70.0, yt - 70.0, yt + 70.0, wt + 2.0, wt + 0.62 * H) and \
                S.free(t - R, t + R, yt - R, yt + R, wt + 0.62 * H, wt + H + 60.0):
            stats["palm_n"] += 1
            palm(B, M, sm, rng, t, yt, wt, sg, stats["palm_n"])
            S.claim(t - 70.0, t + 70.0, yt - 70.0, yt + 70.0, wt + 2.0, wt + 0.62 * H)
            S.claim(t - R, t + R, yt - R, yt + R, wt + 0.62 * H, wt + H + 60.0)
            palms.append(t)
            t += PALM_GAP
        else:
            t += 50.0
    if no_walk:
        log(f"  {run['name']} {'north' if sg > 0 else 'south'} side: no job 34 sidewalk at {no_walk} points tried for palms")
    # between the palms: lanterns and hedge beds, alternating; long gaps (job 34's lamp or tree) get two or three
    spots = []
    for a, b in zip(palms, palms[1:]):
        gap = b - a
        n = 1 if gap < 1700.0 else (2 if gap < 2600.0 else 3)
        spots += [(a + gap * (i + 1) / (n + 1), gap / (n + 1)) for i in range(n)]
    k = 0
    for m, room in spots:
        kind = "lantern" if k % 2 == 0 else "bed"
        done = False
        for off in (0.0, 120.0, -120.0, 240.0, -240.0):
            x = m + off
            wt = S.walk(x, sg)
            if wt is None:
                continue
            if kind == "lantern":
                if S.free(x - 25.0, x + 25.0, yt - 25.0, yt + 25.0, wt + 2.0, wt + 420.0):
                    lantern_post(B, M, x, yt, wt)
                    S.claim(x - 25.0, x + 25.0, yt - 25.0, yt + 25.0, wt + 2.0, wt + 420.0)
                    stats["lanterns"] += 1
                    done = True
            else:
                ln = min(2.0 * room - 2.0 * 68.0 - 2.0 * abs(off) - 60.0, 300.0)
                if ln >= 120.0 and S.free(x - ln / 2.0 - 8.0, x + ln / 2.0 + 8.0, yt - 38.0, yt + 38.0, wt + 2.0,
                                          wt + 62.0):
                    hedge_bed(B, M, x, yt, wt, ln)
                    S.claim(x - ln / 2.0 - 8.0, x + ln / 2.0 + 8.0, yt - 38.0, yt + 38.0, wt + 2.0, wt + 62.0)
                    stats["hedge_beds"] += 1
                    done = True
            if done:
                break
        if done:
            k += 1
        else:
            stats["furniture_skipped"] += 1
    # cafe terraces on the back strip
    ty0, ty1 = yr(vc, sg, D_TER0, D_TER1)
    uy0, uy1 = yr(vc, sg, 1330.0, 1580.0)          # the umbrellas' canopies
    ymid = vc + sg * 1455.0
    face = 90.0 if sg < 0 else 270.0                # the windscreen text faces the street
    made = 0
    last_end = -1e9
    t = lo + (1300.0 if sg > 0 else 0.0)
    while t + TER_LEN <= hi and made < TER_MAX:
        x0, x1 = t, t + TER_LEN
        if x0 < last_end + TER_GAP:
            t += 100.0
            continue
        w0, w1, wm = S.walk(x0, sg), S.walk(x1, sg), S.walk((x0 + x1) / 2.0, sg)
        if None in (w0, w1, wm) or max(w0, w1, wm) - min(w0, w1, wm) > 12.0:
            t += 100.0
            continue
        wt = max(w0, w1, wm)
        if not (S.free(x0, x1, ty0, ty1, wt + 2.0, wt + 200.0) and S.free(x0 + 50.0, x1 - 50.0, uy0, uy1, wt + 200.0,
                                                                          wt + 275.0)):
            t += 100.0
            continue
        name = names.pop(0) if names else "CAFE"
        lights = S.free(x0, x1, ty0, ty1, wt + 200.0, wt + 345.0)     # string lights only under open air
        terrace(S, B, M, rng, x0, x1, sg, ymid, face, name, wt, stats, lights)
        S.claim(x0, x1, ty0, ty1, wt + 2.0, wt + 200.0)
        S.claim(x0 + 50.0, x1 - 50.0, uy0, uy1, wt + 200.0, wt + 275.0)
        if lights:
            S.claim(x0, x1, ty0, ty1, wt + 275.0, wt + 345.0)
        else:
            log(f"  {run['name']} {'north' if sg > 0 else 'south'} side: terrace {name}: no room overhead for string "
                f"lights ({S.why(x0, x1, ty0, ty1, wt + 200.0, wt + 345.0)})")
        log(f"  {run['name']} {'north' if sg > 0 else 'south'} side: terrace {name} at x {x0:.0f}..{x1:.0f}")
        made += 1
        last_end = x1
        t = x1 + TER_GAP
    stats["terraces"] += made
    return palms


def festoon(B, M, p0, p1, sag, stats):
    """One run of string lights from p0 to p1 (x, y, z), hanging sag cm at its middle: a thin black cable in short
    straight pieces along the curve, a warm bulb in a black holder every ~40 cm."""
    n = 12
    pts = []
    for i in range(n + 1):
        t = i / float(n)
        pts.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t,
                    p0[2] + (p1[2] - p0[2]) * t - 4.0 * sag * t * (1.0 - t)))
    for a, b in zip(pts, pts[1:]):
        B.seg("festoon_cable", CYL, M["black"], a, b, 0.45)
    ln = math.dist(p0[:2], p1[:2])
    nb = max(2, int(ln / 40.0))
    for i in range(1, nb):
        t = i / float(nb)
        x = p0[0] + (p1[0] - p0[0]) * t
        y = p0[1] + (p1[1] - p0[1]) * t
        z = p0[2] + (p1[2] - p0[2]) * t - 4.0 * sag * t * (1.0 - t)
        B.cyl("festoon_holder", M["black"], x, y, z - 4.0, z, 1.1, shadow=False)
        B.ell("festoon_bulb", M["glow"], x, y, z - 7.5, 2.6, 2.6, 3.4)
        stats["festoon_bulbs"] += 1


def festoon_post(B, M, x, y, wt):
    """A slim black steel post for string lights, 3.35 m: base plate, square shaft, ball finial, a hook ring."""
    B.rect("festoon_post_plate", M["black"], x - 11.0, x + 11.0, y - 11.0, y + 11.0, wt, wt + 1.5, shadow=False)
    B.rect("festoon_post", M["black"], x - 3.5, x + 3.5, y - 3.5, y + 3.5, wt + 1.5, wt + 330.0)
    B.cyl("festoon_post_ring", M["black"], x, y, wt + 318.0, wt + 321.0, 5.0, shadow=False)
    B.ell("festoon_post_finial", M["black"], x, y, wt + 334.0, 5.0, 5.0, 5.0)


def terrace_lights(B, M, x0, x1, yf, yb, w, stats):
    """String lights over a terrace: four posts at its corners, a run along the front and the back and two
    crossing over the middle, hanging to about 2.85 m (the umbrellas' finials stop at 2.66 m)."""
    xa, xb = x0 + 12.0, x1 - 12.0
    zs = {}
    for px in (xa, xb):
        for py in (yf, yb):
            wt = w(px)
            festoon_post(B, M, px, py, wt)
            zs[(px, py)] = wt + 319.0
    sag = 34.0
    for a, b in (((xa, yf), (xb, yf)), ((xa, yb), (xb, yb)), ((xa, yf), (xb, yb)), ((xa, yb), (xb, yf))):
        festoon(B, M, (a[0], a[1], zs[a]), (b[0], b[1], zs[b]), sag, stats)
    stats["festoon_terraces"] += 1


def terrace(S, B, M, rng, x0, x1, sg, ymid, face, name, wt0, stats, lights=False):
    vc = S.vc

    def w(x):
        v = S.walk(x, sg)
        return v if v is not None and abs(v - wt0) <= 15.0 else wt0
    kinds = ("spiral", "ball", "double", "cone")
    for i, px in enumerate((x0 + 35.0, x1 - 35.0)):
        carved_planter(B, M, px, ymid, w(px), kinds[(stats["terraces"] * 2 + i) % 4], 0.9)
        stats["planters"] += 1
    # tables, two chairs each (facing along the terrace), an umbrella over every pair of tables
    tx = [x0 + 70.0 + 20.0 + TER_PITCH / 2.0 + i * TER_PITCH for i in range(TER_TABLES)]
    for x in tx:
        bistro_table(B, M, x, ymid, w(x))
        for f in (1.0, -1.0):
            cx = x - f * 52.0
            bistro_chair(B, M, cx, ymid + rng.uniform(-4.0, 4.0), w(cx), f)
        stats["tables"] += 1
    for ux in (tx[0], tx[-1]):                      # through the end tables: a base between tables hit the chairs
        umbrella(B, M, ux, ymid, w(ux))
        stats["umbrellas"] += 1
    # cream canvas windscreen on the street edge, open in the middle, the cafe's name on the left panel
    ye = vc + sg * (D_TER0 + 1.0)
    xa, xb = x0 + 80.0, x1 - 80.0
    xm = (xa + xb) / 2.0
    for p0, p1 in ((xa, xm - 35.0), (xm + 35.0, xb)):
        wt = max(w(p0), w(p1))
        for px in (p0, p1):
            B.cyl("screen_post", M["black"], px, ye, wt, wt + 96.0, 1.6, shadow=False)
        B.box("screen_panel", M["canvas"], (p0 + p1) / 2.0, ye, wt + 57.0, p1 - p0, 1.5, 70.0)
        B.box("screen_rail", M["black"], (p0 + p1) / 2.0, ye, wt + 94.0, p1 - p0, 3.0, 3.0, shadow=False)
    wt = w((xa + xm) / 2.0)
    nx = math.sin(math.radians(face))
    text("cafe_name", name, (xa + xm - 35.0) / 2.0, ye + nx * 1.2, wt + 60.0, face, 13.0, rgb=(40, 38, 34))
    if lights:
        terrace_lights(B, M, x0, x1, vc + sg * (D_TER0 + 12.0), vc + sg * (D_WALK1 - 12.0), w, stats)


# ------------------------------------------------------------------ the median
def median(S, B, M, rng, run, stats):
    vc = S.vc
    a0, a1 = run["m0"], run["m1"]
    if a1 - a0 < 2.0 * MED_W:
        return
    n = max(1, int(round((a1 - a0) / MED_CHUNK)))
    step = (a1 - a0) / n
    chunks = []
    for i in range(n):
        a, b = a0 + i * step, a0 + (i + 1) * step
        top, lab = S.asph((a + b) / 2.0, 300.0)
        if top is None:
            log(f"  {run['name']} median at {(a + b) / 2.0:.0f}: no job 34 carriageway ({lab})")
            chunks.append(None)
            continue
        why = S.why(a, b, vc - MED_W / 2.0, vc + MED_W / 2.0, top + 2.0, top + 160.0)
        if why:
            log(f"  {run['name']} median at {(a + b) / 2.0:.0f}: blocked by {why}")
            chunks.append(None)
            continue
        chunks.append((a, b, top))
    # consecutive clear chunks make one median island, rounded at both ends
    islands, cur = [], []
    for c in chunks + [None]:
        if c is None:
            if cur:
                islands.append(cur)
            cur = []
        else:
            cur.append(c)
    hw = MED_W / 2.0
    for isl in islands:
        s0, s1 = isl[0][0], isl[-1][1]
        if s1 - s0 < 2.0 * MED_W:
            continue
        for a, b, top in isl:
            ra, rb = max(a, s0 + hw) - 1.0, min(b, s1 - hw) + 1.0
            if rb > ra:
                B.rect("median_kerb", M["kerb"], ra, rb, vc - hw, vc + hw, top - 2.0, top + 15.0)
                B.rect("median_soil", M["soil"], ra, rb, vc - hw + 14.0, vc + hw - 14.0, top + 15.0, top + 16.0,
                       shadow=False)
            S.claim(a, b, vc - hw, vc + hw, top - 2.0, top + 160.0)
        for (xe, top) in ((s0 + hw, isl[0][2]), (s1 - hw, isl[-1][2])):
            B.cyl("median_nose", M["kerb"], xe, vc, top - 2.0, top + 15.3, hw)        # a hair above the kerb run it
            B.cyl("median_nose_soil", M["soil"], xe, vc, top + 15.3, top + 16.3, hw - 14.0, shadow=False)  # overlaps
        # planting: topiary every 6 m (cone, ball alternating), clipped hedge between, flowers along both edges
        feats = []
        x = s0 + hw + 120.0
        while x <= s1 - hw - 120.0:
            feats.append(x)
            x += 600.0

        def top_at(xx):
            for a, b, tp in isl:
                if a - 1.0 <= xx <= b + 1.0:
                    return tp
            return isl[-1][2]
        for i, fx in enumerate(feats):
            tp = top_at(fx) + 16.0
            kind = "cone" if i % 2 == 0 else "ball"
            topiary(B, M, fx, vc, tp, kind, 1.15 if kind == "cone" else 1.0)
            stats["median_topiary"] += 1
            B.cyl("grade_uplight_rim", M["black"], fx + 55.0, vc, tp - 0.5, tp + 1.2, 6.5, shadow=False)
            B.cyl("grade_uplight_lens", M["lens"], fx + 55.0, vc, tp + 1.2, tp + 1.4, 4.8, shadow=False)
            if kind == "cone" and (i // 2) % 2 == 0:
                stats["median_lights"] += 1
                spot_up(f"median_{stats['median_lights']}", fx + 55.0, vc, tp + 6.0, 120.0, 600.0, cone=24.0)
        edges = [s0 + hw] + [v for f in feats for v in (f - 70.0, f + 70.0)] + [s1 - hw]
        for ha, hb in zip(edges[::2], edges[1::2]):
            if hb - ha < 40.0:
                continue
            tp = top_at((ha + hb) / 2.0) + 16.0
            B.rect("median_hedge", M["box"], ha, hb, vc - 50.0, vc + 50.0, tp, tp + 46.0)
            B.rect("median_hedge_top", M["box"], ha + 4.0, hb - 4.0, vc - 45.0, vc + 45.0, tp + 46.0, tp + 50.0)
        xf = s0 + hw + 20.0
        while xf <= s1 - hw - 20.0:
            tp = top_at(xf) + 16.0
            for k in (-1.0, 1.0):
                mat = M["flower_w"] if (int(xf / 25.0) + (k > 0)) % 3 else M["flower_l"]
                B.ell("median_flowers", mat, xf + rng.uniform(-5.0, 5.0), vc + k * (93.0 + rng.uniform(-8.0, 8.0)),
                      tp + 9.0, 13.0, 13.0, 10.0)
                B.ell("median_leaves", M["leaf"], xf + 12.0, vc + k * 112.0, tp + 6.0, 12.0, 12.0, 7.0)
            xf += 25.0
        stats["median_m"] += (s1 - s0) / 100.0
        log(f"  {run['name']} median: x {s0:.0f}..{s1:.0f}")


# ------------------------------------------------------------------ cobble-look crossings
def crossing(S, B, M, xc, run, stats):
    vc = S.vc
    tops = []
    for v in (-750.0, -250.0, 250.0, 750.0):
        top, lab = S.asph(xc, v)
        if top is None:
            log(f"  {run['name']} crossing at {xc:.0f}: no job 34 carriageway at {v:+.0f} ({lab}); skipped")
            return
        tops.append(top)
    if max(tops) - min(tops) > 25.0:
        log(f"  {run['name']} crossing at {xc:.0f}: carriageway varies {max(tops) - min(tops):.0f} cm; skipped")
        return
    why = S.why(xc - 215.0, xc + 215.0, vc - HALF_ROAD, vc + HALF_ROAD, max(tops) + 2.0, max(tops) + 60.0)
    if why:
        log(f"  {run['name']} crossing at {xc:.0f}: blocked by {why}")
        return
    for i, v in enumerate((-750.0, -250.0, 250.0, 750.0)):
        tp = tops[i]
        B.rect("crossing_setts", M["setts"], xc - 195.0, xc + 195.0, vc + v - 251.0, vc + v + 251.0, tp - 1.0,
               tp + 1.2 + 0.1 * (i % 2), shadow=False)                  # neighbours overlap 2 cm: tops differ
        for k in (-1.0, 1.0):
            B.rect("crossing_edge", M["kerb"], xc + k * 205.0 - 10.0, xc + k * 205.0 + 10.0, vc + v - 251.0,
                   vc + v + 251.0, tp - 1.0, tp + 1.4, shadow=False)
    for b in ZEBRA_BARS:
        tp = tops[min(3, max(0, int((b + 1000.0) // 500.0)))]
        B.rect("crossing_stripe", M["stripe"], xc - 150.0, xc + 150.0, vc + b - 30.0, vc + b + 30.0, tp - 1.0,
               tp + 1.6, shadow=False)
    stats["crossings"] += 1


# ------------------------------------------------------------------ the plaza
def plaza(S, B, M, rng, street, walk_end, stats):
    """The fountain plaza between the boulevard's east end and the Paseo's west sidewalk."""
    vc = S.vc
    px0 = street[1] + 30.0                                    # job 34's last slab overruns its end by 20 cm
    px1 = OP.PASEO_NORTH[0] - KERB_W - WALK_W - 25.0          # 25 cm short of the Paseo's west sidewalk
    if px1 - px0 < 1000.0:
        log(f"plaza: only {px1 - px0:.0f} cm between the boulevard's end and the Paseo; skipped")
        return
    pick = None
    for hl in PLAZA_HALF:
        y0, y1 = vc - hl, vc + hl
        gs = []
        for i in range(int((px1 - px0) / 250.0) + 1):
            for j in range(int((y1 - y0) / 250.0) + 1):
                gs.append(S.ground(min(px1, px0 + i * 250.0), min(y1, y0 + j * 250.0)))
        if any(g is None for g in gs):
            log(f"plaza {2 * hl / 100.0:.0f} m long: no ground at some samples")
            continue
        gmin, gmax = min(gs), max(gs)
        if gmax - gmin > PLAZA_VAR:
            log(f"plaza {2 * hl / 100.0:.0f} m long: ground varies {gmax - gmin:.0f} cm")
            continue
        top = gmax + 2.0
        if walk_end is not None and gmax - 2.0 <= walk_end and walk_end - gmin <= 150.0:
            # level with the boulevard's sidewalks, 0.5 cm proud of them and of anything job 34 laid under the deck
            # (its sidewalks run on under it at that same height): no two faces at one height
            top = max(walk_end, gmax) + 0.5
        why = S.why(px0, px1, y0, y1, gmin + 5.0, top + PLAZA_AIR, on_street=False)
        if why:
            log(f"plaza {2 * hl / 100.0:.0f} m long: blocked by {why}")
            continue
        if walk_end is not None and abs(top - walk_end) > 60.0:
            log(f"plaza {2 * hl / 100.0:.0f} m long: its ground is {top - walk_end:+.0f} cm from the boulevard's "
                "sidewalk end, too big a step to meet it")
            continue
        pick = (y0, y1, gmin, top)
        break
    if pick is None:
        log("plaza: no spot fits (reasons above); skipped")
        return
    y0, y1, gmin, top = pick
    log(f"plaza: x {px0:.0f}..{px1:.0f}, y {y0:.0f}..{y1:.0f}, deck top {top:.1f} (ground {gmin:.0f}..), "
        + (f"level with the boulevard's sidewalk ({walk_end:.1f})" if walk_end is not None and abs(top - walk_end) < 3.0
           else f"boulevard sidewalk {'not found' if walk_end is None else f'at {walk_end:.1f}'}"))
    S.claim(px0, px1, y0, y1, gmin + 5.0, top + PLAZA_AIR)
    # where the deck stands above the boulevard's sidewalk ends, granite steps down to them across the boulevard's
    # width at the deck's west edge, but only when every tread stands clear of the ground under it (a tread the ground
    # covers would leave the bank showing anyway): else no steps, logged. Beyond the steps (or everywhere without them)
    # a granite course faces the deck's west edge.
    step = (top - walk_end) if walk_end is not None else 0.0
    nst = int(math.ceil(step / 16.0)) if step > 3.0 else 0
    ys0, ys1 = max(y0 + 40.0, vc - D_WALK1), min(y1 - 40.0, vc + D_WALK1)
    treads = [(px0 + i * 35.0, px0 + (i + 1) * 35.0, walk_end + step * (i + 1) / nst) for i in range(nst - 1)]
    for ta, tb, tz in treads:
        worst = None
        for tx in (ta + 2.0, (ta + tb) / 2.0, tb - 2.0):
            ty = ys0
            while ty <= ys1 + 1.0:
                g = S.ground(tx, min(ty, ys1))
                if g is not None and (worst is None or g > worst[0]):
                    worst = (g, tx, min(ty, ys1))
                ty += 100.0
        if worst is not None and worst[0] > tz - 1.0:
            log(f"plaza: no steps: the ground at ({worst[1]:.0f}, {worst[2]:.0f}) is at {worst[0]:.1f}, over the "
                f"{tz:.1f} tread a {nst}-step flight from the sidewalk ({walk_end:.1f}) needs there; the deck's edge "
                "meets the ground with a granite course instead")
            nst = 0
            treads = []
            break
    pd0 = px0 + max(0, nst - 1) * 35.0                        # the deck proper starts behind the treads
    for ta, tb, tz in treads:
        B.rect("plaza_step", M["kerb"], ta, tb + 1.0, ys0, ys1, gmin - 15.0, tz)
        B.rect("plaza_step_nosing", M["granite_dark"], ta - 0.5, ta + 5.0, ys0, ys1, tz - 3.0, tz + 0.4, shadow=False)
    if nst:
        B.rect("plaza_step_nosing", M["granite_dark"], pd0 - 0.5, pd0 + 5.0, ys0, ys1, top - 3.0, top + 0.4,
               shadow=False)
        for yc in (ys0, ys1) if nst > 1 else ():               # cheek walls closing the flight's ends
            B.rect("plaza_step_cheek", M["kerb"], px0 - 0.5, pd0 + 0.5, yc - 12.0, yc + 12.0, gmin - 15.0, top + 0.6)
        log(f"plaza: {nst} step{'s' if nst > 1 else ''} of {step / nst:.1f} cm up from the boulevard's sidewalk, "
            f"y {ys0:.0f}..{ys1:.0f} (every tread clear of the ground under it)")
    stats["plaza_steps"] = nst
    # deck and paving pattern (beside the steps the deck runs out to the west edge)
    B.rect("plaza_deck", M["pavers"], pd0, px1, y0, y1, gmin - 15.0, top)
    for b0, b1 in ((y0, ys0 - 12.0), (ys1 + 12.0, y1)) if nst > 1 else ():
        B.rect("plaza_deck", M["pavers"], px0, pd0 + 1.0, b0, b1, gmin - 15.0, top - 0.3)
    for b0, b1 in ((y0, ys0 - 12.0), (ys1 + 12.0, y1)) if nst else ((y0, y1),):
        B.rect("plaza_edge", M["kerb"], px0 - 2.0, px0 + 3.0, b0, b1, gmin - 15.0, top + 0.6)
    w0 = pd0 + (5.0 if nst else 3.0)                          # clear of the top step's nosing or the edge course
    for (a0, a1, b0, b1) in ((pd0, px1, y0, y0 + 40.0), (pd0, px1, y1 - 40.0, y1),     # butted at the corners
                             (w0, pd0 + 40.0, y0 + 40.0, y1 - 40.0), (px1 - 40.0, px1, y0 + 40.0, y1 - 40.0)):
        B.rect("plaza_band", M["granite_dark"], a0, a1, b0, b1, top - 0.5, top + 0.6, shadow=False)
    fx, fy = (px0 + px1) / 2.0, vc
    yb = y0 + 600.0
    while yb < y1 - 300.0:
        if abs(yb - fy) > 600.0:
            B.rect("plaza_band", M["granite_dark"], pd0 + 40.0, px1 - 40.0, yb - 10.0, yb + 10.0, top - 0.5, top + 0.6,
                   shadow=False)
        yb += 600.0
    B.cyl("plaza_ring", M["granite_dark"], fx, fy, top - 0.5, top + 0.7, 590.0, shadow=False)
    B.cyl("plaza_ring_inlay", M["lime"], fx, fy, top - 0.5, top + 0.9, 565.0, shadow=False)
    for k in range(8):
        a = 45.0 * k
        r = 480.0
        B.box("plaza_compass", M["granite_dark"], fx + r * math.cos(math.radians(a)),
              fy + r * math.sin(math.radians(a)), top + 0.95, 150.0 if k % 2 == 0 else 100.0, 14.0, 0.5, a,
              shadow=False)
    fountain(B, M, fx, fy, top, stats)
    # carved planters with spiral topiary on the diagonals, candelabras at the corners
    for k in range(4):
        a = math.radians(45.0 + 90.0 * k)
        carved_planter(B, M, fx + 500.0 * math.cos(a), fy + 500.0 * math.sin(a), top, "spiral", 1.15)
        stats["planters"] += 1
    for cx in (pd0 + 190.0, px1 - 190.0):
        for cy in (y0 + 240.0, y1 - 240.0):
            candelabra(B, M, cx, cy, top, True)
            stats["lanterns"] += 3
    for cy in (fy - 1150.0, fy + 1150.0):
        lantern_post(B, M, pd0 + 190.0, cy, top)
        stats["lanterns"] += 1
    # stone benches facing the water along the east side, and round the fountain
    for dy in (1100.0, 2300.0):
        for k in (-1.0, 1.0):
            by = fy + k * dy
            if y0 + 200.0 < by - 90.0 and by + 90.0 < y1 - 200.0:
                stone_bench(B, M, px1 - 230.0, by, top, True)
                stats["benches"] += 1
    # balustrade along the east edge, open on the axis, coin viewers at the opening
    balustrade(B, M, px1 - 22.0, y0 + 60.0, fy - 350.0, top)
    balustrade(B, M, px1 - 22.0, fy + 350.0, y1 - 60.0, top)
    for k in (-1.0, 1.0):
        viewer(B, M, px1 - 95.0, fy + k * 470.0, top)
    # bollards closing the carriageway end; boulevard signs and name stones by the sidewalk ends
    by = vc - 900.0
    while by <= vc + 900.0 + 1.0:
        bollard(B, M, pd0 + 35.0, by, top)
        by += 150.0
        stats["bollards"] += 1
    for k in (-1.0, 1.0):
        sy = fy + k * 1950.0
        if y0 + 100.0 < sy - 130.0 and sy + 130.0 < y1 - 100.0:
            B.rect("name_stone", M["lime"], pd0 + 150.0, pd0 + 195.0, sy - 125.0, sy + 125.0, top, top + 62.0)
            B.rect("name_stone_cap", M["lime"], pd0 + 146.0, pd0 + 199.0, sy - 129.0, sy + 129.0, top + 62.0,
                   top + 68.0)
            text("plaza_name", PLAZA_NAME, pd0 + 149.0, sy, top + 34.0, 180.0, 15.0, rgb=(176, 138, 82))
        street_sign(B, M, pd0 + 95.0, fy + k * 1700.0, top, 90.0)
    stats["plaza"] = 1


def fountain(B, M, fx, fy, top, stats):
    """A tiered white marble fountain: a 7.6 m basin, two bowls pouring into it, a centre jet, lit from below."""
    n = 28
    for i in range(n):
        a = 360.0 * i / n
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        seg = 2.0 * math.pi * 380.0 / n * 1.06
        dz = 0.4 if i % 2 else 0.0                  # neighbours overlap: never two tops in one plane
        B.box("fountain_wall", M["marble"], fx + 365.0 * ca, fy + 365.0 * sa, top + (45.0 + dz) / 2.0, 30.0, seg,
              45.0 + dz, a)
        B.box("fountain_coping", M["marble"], fx + 372.0 * ca, fy + 372.0 * sa, top + 48.5 + dz, 46.0, seg * 1.02,
              7.0, a)
    B.cyl("fountain_floor", M["pool"], fx, fy, top, top + 4.0, 352.0, shadow=False)
    B.cyl("fountain_water", M["water"], fx, fy, top + 34.0, top + 35.5, 351.0, shadow=False)
    for i in range(12):
        a = math.radians(30.0 * i)
        B.cyl("fountain_lens", M["lens"], fx + 300.0 * math.cos(a), fy + 300.0 * math.sin(a), top + 4.0, top + 5.0,
              6.0, shadow=False)
    # pedestal and lower bowl
    B.rect("fountain_plinth", M["marble"], fx - 60.0, fx + 60.0, fy - 60.0, fy + 60.0, top + 4.0, top + 30.0)
    B.ell("fountain_foot", M["marble"], fx, fy, top + 38.0, 46.0, 46.0, 18.0)
    B.cyl("fountain_column", M["marble"], fx, fy, top + 30.0, top + 125.0, 24.0)
    B.ell("fountain_knop", M["marble"], fx, fy, top + 85.0, 33.0, 33.0, 12.0)
    w1 = tazza(B, M, fx, fy, top + 124.0, 172.0, 22.0, 6.0, 24)
    for i in range(20):                             # the sheet falling off the lip into the basin
        a = 2.0 * math.pi * i / 20.0
        z0, z1 = top + 36.0, w1 + 4.0
        B.box("fountain_fall", M["jet"], fx + 178.0 * math.cos(a), fy + 178.0 * math.sin(a), (z0 + z1) / 2.0, 1.2,
              9.0, z1 - z0, math.degrees(a), shadow=False)
    # upper column, bowl and finial with the centre jet
    B.cyl("fountain_column", M["marble"], fx, fy, top + 140.0, top + 212.0, 14.0)
    B.ell("fountain_knop", M["marble"], fx, fy, top + 176.0, 21.0, 21.0, 9.0)
    w2 = tazza(B, M, fx, fy, top + 210.0, 86.0, 12.0, 5.0, 16)
    for i in range(12):                             # falling into the lower bowl's water
        a = 2.0 * math.pi * i / 12.0
        z0, z1 = w1 + 0.5, w2 + 3.0
        B.box("fountain_fall", M["jet"], fx + 91.0 * math.cos(a), fy + 91.0 * math.sin(a), (z0 + z1) / 2.0, 1.2,
              7.0, z1 - z0, math.degrees(a), shadow=False)
    B.ell("fountain_finial", M["marble"], fx, fy, top + 238.0, 15.0, 15.0, 22.0)
    B.cyl("fountain_jet", M["jet"], fx, fy, top + 255.0, top + 335.0, 2.6, shadow=False)
    B.ell("fountain_spray", M["jet"], fx, fy, top + 338.0, 14.0, 14.0, 9.0, 0.0)
    for k in range(4):
        a = math.radians(45.0 + 90.0 * k)
        spot_up(f"fountain_{k + 1}", fx + 255.0 * math.cos(a), fy + 255.0 * math.sin(a), top + 8.0, 220.0, 800.0,
                cone=28.0, color=(255, 214, 170))
    stats["fountain"] = 1


def tazza(B, M, fx, fy, e, r, depth, lip, n):
    """A fountain bowl, its widest point at height e: a marble underside (the lower half of a flattened sphere), the
    water filling the bowl to just under the rim (it also hides the sphere's upper half), and a raised marble lip
    round the water. Returns the water's top."""
    B.ell("fountain_bowl", M["marble"], fx, fy, e, r - 2.0, r - 2.0, depth)
    w = e + depth + 0.5
    B.cyl("fountain_bowl_water", M["water"], fx, fy, e, w, r - 3.0, shadow=False)
    for i in range(n):
        a = 360.0 * i / n
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        dz = 0.3 if i % 2 else 0.0
        z0, z1 = e - 3.0, w + 5.0 + dz
        B.box("fountain_bowl_lip", M["marble"], fx + (r - 3.0 + lip / 2.0) * ca, fy + (r - 3.0 + lip / 2.0) * sa,
              (z0 + z1) / 2.0, lip, 2.0 * math.pi * r / n * 1.08, z1 - z0, a)
    return w


def balustrade(B, M, x, ya, yb, top):
    """A limestone balustrade along y from ya to yb at x: plinth, urn balusters, top rail, a pillar every 3 m."""
    if yb - ya < 100.0:
        return
    B.rect("balustrade_plinth", M["lime"], x - 17.0, x + 17.0, ya, yb, top, top + 20.0)
    B.rect("balustrade_rail", M["lime"], x - 18.0, x + 18.0, ya, yb, top + 86.0, top + 100.0)
    npil = max(1, int(round((yb - ya) / 300.0)))
    pil = [ya + (yb - ya) * i / npil for i in range(npil + 1)]
    for py in pil:
        B.rect("balustrade_pillar", M["lime"], x - 19.5, x + 19.5, py - 19.5, py + 19.5, top, top + 108.0)
        B.rect("balustrade_cap", M["lime"], x - 23.0, x + 23.0, py - 23.0, py + 23.0, top + 108.0, top + 115.0)
    for p0, p1 in zip(pil, pil[1:]):
        nb = max(1, int((p1 - p0 - 36.0) / 28.0))
        for i in range(nb):
            by = p0 + 18.0 + (p1 - p0 - 36.0) * (i + 0.5) / nb
            B.cyl("baluster", M["lime"], x, by, top + 20.0, top + 86.0, 4.5)
            B.ell("baluster_urn", M["lime"], x, by, top + 42.0, 8.0, 8.0, 14.0)
            B.ell("baluster_neck", M["lime"], x, by, top + 76.0, 6.0, 6.0, 5.0)


def viewer(B, M, x, y, g):
    """A coin viewer on a post, looking east over the water."""
    B.cyl("viewer_post", M["black"], x, y, g, g + 108.0, 5.5)
    B.cyl("viewer_foot", M["black"], x, y, g, g + 6.0, 16.0)
    B.box("viewer_head", M["brass"], x, y, g + 120.0, 28.0, 22.0, 18.0)
    for k in (-1.0, 1.0):
        B.seg("viewer_eyepiece", CYL, M["black"], (x - 12.0, y + k * 6.0, g + 124.0), (x - 22.0, y + k * 6.0, g + 124.0),
              3.0)
        B.seg("viewer_lens", CYL, M["black"], (x + 12.0, y + k * 6.0, g + 122.0), (x + 22.0, y + k * 6.0, g + 122.0),
              4.5)


# ------------------------------------------------------------------ run
def run():
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors")
    got = pick_street()
    if got is None:
        log("no cross street runs from Uptown's blocks to its east edge; nothing built")
        return
    street, span = got
    vc = (street[2] + street[3]) / 2.0
    C = CC.Clearance(own_prefix=P, log=log)
    S = Site(C, vc)
    M = build_materials()
    sm = unreal.load_asset(PALM)
    log(f"palm mesh: {'SM_ext_palm' if sm is not None else 'stand-in (SM_ext_palm not in the project)'}")
    rng = random.Random(6868)
    names = list(CAFES)
    stats = {k: 0 for k in ("palm_n", "lanterns", "hedge_beds", "terraces", "tables", "umbrellas", "planters",
                            "median_topiary", "median_lights", "median_m", "crossings", "benches", "bollards",
                            "furniture_skipped", "plaza", "fountain", "festoon_terraces", "festoon_bulbs")}
    B = Batch()
    avenues = [a for a in OP.NEW_AVENUES if a[2] <= vc <= a[3]]
    runs = runs_of(street, span)
    log("runs: " + ", ".join(f"x {a:.0f}..{b:.0f}" for a, b in runs))
    for s0, s1 in runs:
        name = f"run x {s0:.0f}..{s1:.0f}"
        # job 34 builds a junction slab where an avenue crosses; the zebra and stop bar are on legs leaving one
        jw = next((a for a in avenues if abs(a[1] - s0) < 1.0), None)
        je = next((a for a in avenues if abs(a[0] - s1) < 1.0), None)
        jw_ok = jw is not None and (S.asph((jw[0] + jw[1]) / 2.0)[1] or "").startswith(JUNCTION_LABEL)
        je_ok = je is not None and (S.asph((je[0] + je[1]) / 2.0)[1] or "").startswith(JUNCTION_LABEL)
        mid_top, mid_lab = S.asph((s0 + s1) / 2.0)
        if mid_top is None:
            log(f"{name}: job 34's carriageway isn't here ({mid_lab}); run skipped")
            continue
        log(f"{name}: west junction {'built' if jw_ok else 'not found'}, east junction "
            f"{'built' if je_ok else ('none (the plaza end)' if je is None else 'not found')}")
        r = {"name": name, "s0": s0, "s1": s1,
             "lo": s0 + (SIDE_FROM_JUNCTION if jw is not None else SIDE_FROM_END),
             "hi": s1 - (SIDE_FROM_JUNCTION if je is not None else SIDE_FROM_END),
             "m0": s0 + (MED_FROM_JUNCTION if jw is not None else MED_FROM_END),
             "m1": s1 - (MED_FROM_JUNCTION if je is not None else MED_FROM_END)}
        sub = Batch()
        nt, nl = len(TEXT_Q), len(LIGHT_Q)
        try:
            if jw_ok:
                crossing(S, sub, M, s0 + ZEBRA_IN, r, stats)
            if je_ok:
                crossing(S, sub, M, s1 - ZEBRA_IN, r, stats)
            median(S, sub, M, rng, r, stats)
            for sg in (-1, 1):
                dress_side(S, sub, M, sm, rng, r, sg, names, stats)
            if (s0, s1) == runs[0]:                    # boulevard signs where it starts, at the west end
                for sg in (-1, 1):
                    x = r["lo"] - 200.0
                    wt = S.walk(x, sg)
                    yy = vc + sg * D_TREE
                    if wt is not None and S.free(x - 65.0, x + 65.0, yy - 15.0, yy + 15.0, wt + 2.0, wt + 300.0):
                        street_sign(sub, M, x, yy, wt, 90.0)
                        S.claim(x - 65.0, x + 65.0, yy - 15.0, yy + 15.0, wt + 2.0, wt + 300.0)
            B.merge(sub)
        except Exception as e:  # noqa: BLE001
            del TEXT_Q[nt:]
            del LIGHT_Q[nl:]
            log(f"FAILED {name}: {e}\n{traceback.format_exc()[-1500:]}")
    # the plaza at the water end, level with the boulevard's sidewalks where they reach it
    ends = [w for w in (S.walk(street[1] - 100.0, -1), S.walk(street[1] - 100.0, 1)) if w is not None]
    sub = Batch()
    nt, nl = len(TEXT_Q), len(LIGHT_Q)
    try:
        plaza(S, sub, M, rng, street, max(ends) if ends else None, stats)
        B.merge(sub)
    except Exception as e:  # noqa: BLE001
        del TEXT_Q[nt:]
        del LIGHT_Q[nl:]
        log(f"FAILED plaza: {e}\n{traceback.format_exc()[-1500:]}")
    B.flush()
    flush_texts()
    flush_lights()
    stats["palms"] = stats.pop("palm_n")
    stats["median_m"] = round(stats["median_m"], 1)
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(stats.items())))
    log(f"skipped {C.skipped} spots that were not clear (the rest were tried quietly and moved along)")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-1800:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
