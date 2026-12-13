"""city_signage: storefront and street-level signage on the built city (job 31 of the office swarm).

SWARM.md job 31, word for word:
"Storefront and street-level signage on what's already built: blade signs, lit lettering over shop doors, awnings,
window displays just inside the glass, address numbers, building name plaques, wayfinding totems. **Where:** attached
to the ground floor fronts of the existing city buildings (towers, midrise, hq_kit and bldg_types buildings,
storefront podium), never over a doorway or window an entrance needs, never above 8 m, and only fixed in front of a
face (offset at least 0.5 cm, never cut into it). Nothing on Ryan's tower."

Photoreal pass (Bridget, Dec 12): street name signs, wayfinding, transit and parking signs on job 34's outskirts streets,
on real poles and brackets with reflective faces and clean type, and the street names kept the same as job 32's
downtown signs and the districts' own names. No cubes, no people, no real brands, no browns.

What it does (prefix sgnx_, folder City/Signage, materials and generated meshes in /Game/City/Signage):
- Additions only. Destroys only its own sgnx_ actors at the start. Removes: nothing. Never saves the level.
- Every sign blank is a generated mesh (rounded-corner aluminium blank with an inset reflective face, an arrow blade
  or a disc), every pole and bracket a cylinder or a dome: nothing is built from cubes.
- Street signs (job 34's streets only; downtown's junctions carry job 32's signal-arm name plates):
  - Street name signs: one per junction, on a corner of the sidewalk 80 cm behind the kerb return, on a 6 cm
    galvanised pole with a cast cross-piece: two double-sided green reflective blades with a white border, the
    avenue's name on the blade that runs along it, the cross street's on the other. Names: the four downtown avenues
    and six downtown cross streets keep job 32's names where job 34 carries them out; the boulevard job 68 dresses
    keeps its name (HALCYON BOULEVARD); the new streets get new invented names (STREET_NAMES).
  - Wayfinding: a black fingerpost with up to four arrow blades at every junction where two districts meet (or a
    district meets downtown), pointing along the streets to the districts round it, downtown and the nearest tram
    station, with the walking distance in metres.
  - Transit: a tram stop sign (a roundel and a flag plate with the station's name) at the foot of each tram station
    stair that lands on a job 34 sidewalk.
  - Parking: one kerbside parking sign (white reflective plate, green border and type) on every block-long link of a
    street without a tram median (the stretches from a street's end to its first junction included), on alternate
    sides, between the lamps and trees, facing the oncoming cars.
  - Every pole stands only where a downward trace finds job 34's own sidewalk concrete or corner pad under it and all
    round it (so never in a dropped-kerb ramp, on a crossing, on a kerb or on the road), nothing is over it up to 6 m
    (no canopy, deck or marquee), the walk between it and the block line is job 34's bare sidewalk (no entrance steps,
    carpet or terrace from a district in front of a shopfront), and city_clear says its whole volume is clear of
    lamps, trees, tram columns and stairs and every district piece. A spot that fails is skipped and logged.
- Storefront signs (downtown blocks, as before): walks every block face (the Paseo frontage included: it is job 18's
  storefront podium; growth blocks are job 30's and are skipped) and traces the facade at 3.0 m and 5.2 m with two
  parallel lines. Where both hits are the same flat vertical wall, it records a signage run. On each run it fixes a
  rounded name plate 1.6 cm in front of the traced wall with a lit name, a double-sided light box blade sign hung from
  a round arm, a fabric awning with a valance on runs 10 m or longer (kept off any doorway band), and one address
  plaque per block near a corner. Every piece sits between 2.5 m and 5.0 m, under the 8 m limit, and never over the
  doorway band of a known entrance.
- Window displays just inside the glass are left out on purpose (the interiors are jobs 18/22/23); the log says so.
- Nothing is attached to Ryan's tower: every block face here is west of the Paseo, and every spot is checked against
  the protected rectangle anyway.
- Instanced: one actor per sign part and mesh across the whole city, plus the TextRender names. No browns.

Run in the live editor (PC session only, after jobs 18-23, 34, 60 and the districts have built):
    py "Scripts/city_signage.py"
Log: city_signage.txt next to this script.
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
import city_plan as CP  # noqa: E402
import city_clear as CC  # noqa: E402
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "sgnx_"
FOLDER = "City/Signage"
ASSETS = "/Game/City/Signage"
MESHD = ASSETS + "/Meshes"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
FLIP = True                      # triangle winding of generated meshes, same convention as city_grid.py

STATION = 600.0                  # scan every 6 m along a face
A_EDGE = 1200.0                  # keep this far off each face corner
Z_LOW = CP.G + 300.0             # first confirmation line (ground-floor front)
Z_HIGH = CP.G + 520.0            # second confirmation line
DEPTH_MIN, DEPTH_MAX = -50.0, 4500.0
OFFSET = 1.6                     # sign plate this far in front of the traced face
TEXT_CAP = 110                   # storefront texts

FACING_YAW = {"E": 0.0, "N": 90.0, "W": 180.0, "S": 270.0}
TOWER = CC.PROTECTED.get("tower_and_plaza")

SHOP_NAMES = ["LUMEN", "NOVA", "ORCHID", "VESPER", "HALO", "MERIDIAN", "ATLAS", "SOLACE", "JUNIPER",
              "COBALT", "AURUM", "VANTA", "EMBER", "LARK", "ORIEL", "VELA", "PRISM", "ALTA", "KITE",
              "FERN", "TIDE", "NORTH", "MUSE", "PALM", "SABLE", "CIRRUS", "ONYX", "QUILL"]

# ------------------------------------------------------------------ the street network (job 34's streets)
ROAD_P = "oroadx_"               # out_roads.py's prefix
WALK_LABELS = (ROAD_P + "walk_x", ROAD_P + "walk_y", ROAD_P + "corner_pad")   # job 34's sidewalk concrete
KERB_TO_BLOCK = CP.SIDEWALK      # 500: kerb face to block line
REVEAL = 15.0                    # job 34's sidewalk top above its asphalt
DOWNTOWN = (min(c[0] for c in CP.COLS.values()) - CP.STREET, max(c[1] for c in CP.COLS.values()),
            min(r[0] for r in CP.ROWS.values()) - CP.STREET, max(r[1] for r in CP.ROWS.values()) + CP.STREET)
PASEO_EAST = (OP.PASEO_NORTH[0] + OP.PASEO_NORTH[1]) / 2.0 + 975.0 + CP.SIDEWALK   # out_roads: the Paseo north's east walk
PASEO_HC = 975.0                 # out_roads: the Paseo north's kerb faces are 975 off its centre line, like downtown's
TRAM_ROADS = {("x", 60000.0), ("x", -72000.0), ("y", -89830.0), ("y", -4330.0)}   # out_roads: medians for the tram

# Street names. Downtown's are job 32's (city_crossings.AVENUE_NAMES / CROSS_NAMES, in city_plan's AVENUES and
# CROSS_STREETS order); job 34 carries those streets out, so their outskirts stretches keep the same names. Job 68
# (uptown_blvd.BLVD_NAME) names the cross street between rows N3 and N4. The rest are new, invented names.
AVENUE_NAMES = ["AL NOOR AVENUE", "MARINA AVENUE", "ORCHID AVENUE", "WEST GATE AVENUE"]
CROSS_NAMES = ["NORTH GATE ROAD", "GARDEN ROAD", "CENTRAL AXIS", "HARBOUR ROAD", "SOUTH GATE ROAD", "SUNSET ROAD"]
STREET_NAMES = {
    ("y", -65830.0): "GALLERY AVENUE",      # between columns E and F, through the Arts District
    ("y", -77830.0): "ATELIER AVENUE",      # between F and G
    ("y", -89830.0): "WEST RIDGE ROAD",     # the new outer edge road (tram)
    ("y", -4330.0): "PASEO",                # the Paseo carried north
    ("x", 36000.0): "HALCYON BOULEVARD",    # job 68's boulevard, between N3 and N4 (Uptown)
    ("x", 48000.0): "BELVEDERE ROAD",       # between N4 and N5
    ("x", 60000.0): "NORTH RIDGE ROAD",     # the new north edge road (tram)
    ("x", -48000.0): "STRIP BOULEVARD",     # the Strip's boulevard (district_plan: y -49500..-46500)
    ("x", -60000.0): "ARENA WAY",           # along the arena's south side (job 64)
    ("x", -72000.0): "SOUTH RIDGE ROAD",    # the new south edge road (tram)
}
DISTRICT_OF = {"north": "uptown", "south": "strip", "west": "arts", "northwest": "northwest",
               "southwest": "neighborhoods"}
DISTRICT_OF.update({k: k for k in OP.DISTRICTS_RING2})      # ring 2's keys are already district_plan keys
PLACE_NAMES = {"uptown": "UPTOWN", "strip": "THE STRIP", "arts": "ARTS DISTRICT", "northwest": "NORTHWEST",
               "neighborhoods": "NEIGHBORHOODS", "business": "DOWNTOWN",
               "oldtown": "OLD TOWN", "sports": "SPORTS QUARTER", "gardens": "GARDEN DISTRICT",
               "techpark": "TECH PARK", "hillside": "HILLSIDE", "wellness": "WELLNESS QUARTER"}

# Sign dimensions (cm)
POLE_R = 3.0                     # 6 cm galvanised sign pole
SN_TOP = 290.0                   # street name pole top above the sidewalk
CORNER_IN = 297.0                # corner pole: this far in from the block corner on both axes (80 cm behind the kerb)
BLADE_H, BLADE_T, BORDER = 22.0, 0.8, 1.2
NAME_SIZE = 11.0
FP_R, FP_TOP = 4.5, 330.0        # fingerpost
ARROW_H, ARROW_T, ARROW_TIP = 16.0, 2.4, 10.0
TRAM_R, TRAM_TOP = 4.5, 305.0
PK_TOP = 250.0                   # parking sign pole
PK_IN = 55.0                     # parking pole centre behind the kerb face (clear of the 25 cm kerb top)
TRAM_S = -2900.0                 # tram stop sign along the station frame (stair foot at tram_line.STAIR_S0 = -2600)
TRAM_IN = 55.0                   # tram stop pole behind the kerb face
CLEAR_OVER = 600.0               # nothing over a pole up to this height

L = []
placed = {}
TEXTS = []
TEXT_Q = []
MESHES = {}


def log(msg):
    L.append(str(msg))
    print(str(msg))


def bump(k, n=1):
    placed[k] = placed.get(k, 0) + n


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]


def ism_actor(label, sm, mat_list, transforms):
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
    for i, m_ in enumerate(mat_list):
        if m_ is not None:
            comp.set_material(i, m_)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts the attach
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            unreal.MaterialEditingLibrary.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """Instances queued by (part key, mesh); flush() spawns one ISM actor for each."""

    def __init__(self):
        self.q = {}

    def add(self, key, mesh, mat, t):
        # keyed on the material too: one key may carry several (the four glow colours, the two awning fabrics)
        self.q.setdefault((key, mesh, mat.get_name()), (mat, []))[1].append(t)

    def mesh(self, key, mesh, mat, x, y, z, yaw=0.0, pitch=0.0):
        """A generated mesh (sizes baked in, centred on its bounds) at x, y, z."""
        self.add(key, mesh, mat, xform(x, y, z, yaw, pitch=pitch))

    def cyl(self, key, mat, x, y, z0, z1, r):
        """An upright round part from z0 to z1."""
        if z1 - z0 > 0.05:
            self.add(key, CYL, mat, xform(x, y, (z0 + z1) / 2.0, 0.0, r / 50.0, r / 50.0, (z1 - z0) / 100.0))

    def rod(self, key, mat, x, y, z, yaw, length, r):
        """A level round part centred on x, y, z, its axis along yaw."""
        self.add(key, CYL, mat, xform(x, y, z, yaw, r / 50.0, r / 50.0, length / 100.0, pitch=-90.0))

    def dome(self, key, mat, x, y, z, r, h):
        self.add(key, SPHERE, mat, xform(x, y, z, 0.0, r / 50.0, r / 50.0, h / 50.0))

    def flush(self):
        n = 0
        names, seen = {}, {}
        for (key, mesh, _m) in self.q:
            names[key] = names.get(key, 0) + 1
        for (key, mesh, _m), (mat, ts) in sorted(self.q.items()):
            seen[key] = seen.get(key, 0) + 1
            ism_actor(key if names[key] == 1 else f"{key}_{seen[key]:02d}", mesh, [mat], ts)
            n += len(ts)
        k = len(self.q)
        self.q = {}
        log(f"instanced {n} pieces in {k} actors")
        return n


# ------------------------------------------------------------------ generated meshes
def _rrect(w, h, r, n=6):
    """Rounded rectangle w x h centred, corner radius r, counter-clockwise in (a, b)."""
    r = max(0.05, min(r, w / 2.0 - 0.05, h / 2.0 - 0.05))
    pts = []
    for ca, cb, a0 in ((w / 2 - r, h / 2 - r, 0.0), (-(w / 2 - r), h / 2 - r, 90.0),
                       (-(w / 2 - r), -(h / 2 - r), 180.0), (w / 2 - r, -(h / 2 - r), 270.0)):
        for i in range(n + 1):
            t = math.radians(a0 + 90.0 * i / n)
            pts.append((ca + r * math.cos(t), cb + r * math.sin(t)))
    return pts


def _arrow(w, h, r, tip, n=5):
    """An arrow blade w long and h tall pointing +a: a point at +a, rounded corners at the tail. Convex."""
    r = min(r, h / 2.0 - 0.05)
    pts = [(w / 2.0, 0.0), (w / 2.0 - tip, h / 2.0)]
    for ca, cb, a0 in ((-(w / 2 - r), h / 2 - r, 90.0), (-(w / 2 - r), -(h / 2 - r), 180.0)):
        for i in range(n + 1):
            t = math.radians(a0 + 90.0 * i / n)
            pts.append((ca + r * math.cos(t), cb + r * math.sin(t)))
    pts.append((w / 2.0 - tip, -h / 2.0))
    return pts


def _disc(d, n=48):
    return [(d / 2.0 * math.cos(2 * math.pi * i / n), d / 2.0 * math.sin(2 * math.pi * i / n)) for i in range(n)]


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _mm(v):
    return int(round(v * 10.0))


def prism(kind, polys, t, axis="x"):
    """A mesh from convex outlines extruded t thick, centred on its bounds, and its asset path.

    axis 'x': outlines in local (y, z), extruded along x (a sign blank: faces at +-x). axis 'y': outlines in (x, z),
    extruded along y (a profile, e.g. an awning). The name carries the bounds in mm (x, y, z) so a re-run with other
    sizes makes a new mesh rather than reshaping one in use."""
    pts3 = []
    for poly in polys:
        for a, b in poly:
            pts3.append((0.0, a, b) if axis == "x" else (a, 0.0, b))
    lo = [min(p[k] for p in pts3) for k in range(3)]
    hi = [max(p[k] for p in pts3) for k in range(3)]
    if axis == "x":
        lo[0], hi[0] = -t / 2.0, t / 2.0
    else:
        lo[1], hi[1] = -t / 2.0, t / 2.0
    c = [(lo[k] + hi[k]) / 2.0 for k in range(3)]
    size = [hi[k] - lo[k] for k in range(3)]
    name = f"SM_SGN_{kind}_{_mm(size[0])}x{_mm(size[1])}x{_mm(size[2])}"
    if name in MESHES:
        return MESHES[name]
    V, UV, T = [], [], []
    ax = 0 if axis == "x" else 1

    def vert(p, uv):
        V.append((p[0] - c[0], p[1] - c[1], p[2] - c[2]))
        UV.append(uv)
        return len(V) - 1

    def tri(i, j, k, want):
        n = _cross(_sub(V[j], V[i]), _sub(V[k], V[i]))
        if n[0] * n[0] + n[1] * n[1] + n[2] * n[2] < 1e-10:
            return
        if n[0] * want[0] + n[1] * want[1] + n[2] * want[2] < 0:
            j, k = k, j
        T.append((i, j, k))

    def at(a, b, e):
        return (e, a, b) if axis == "x" else (a, e, b)

    for poly in polys:
        m = len(poly)
        ca = sum(p[0] for p in poly) / m
        cb = sum(p[1] for p in poly) / m
        for sgn in (1.0, -1.0):
            e = sgn * t / 2.0
            want = (sgn, 0.0, 0.0) if axis == "x" else (0.0, sgn, 0.0)
            uv = lambda a, b: ((a - lo[1 - ax]) / max(size[1 - ax], 0.01), (hi[2] - b) / max(size[2], 0.01))  # noqa: E731
            c0 = vert(at(ca, cb, e), uv(ca, cb))
            ring = [vert(at(a, b, e), uv(a, b)) for a, b in poly]
            for i in range(m):
                tri(c0, ring[i], ring[(i + 1) % m], want)
        # the edge band: its own vertices (a hard edge to both faces), shared round the outline (smooth corners)
        top = [vert(at(a, b, t / 2.0), (i / m, 0.0)) for i, (a, b) in enumerate(poly)]
        bot = [vert(at(a, b, -t / 2.0), (i / m, 1.0)) for i, (a, b) in enumerate(poly)]
        for i in range(m):
            j = (i + 1) % m
            ma, mb = (poly[i][0] + poly[j][0]) / 2.0 - ca, (poly[i][1] + poly[j][1]) / 2.0 - cb
            want = at(ma, mb, 0.0)
            tri(top[i], top[j], bot[j], want)
            tri(top[i], bot[j], bot[i], want)
    MESHES[name] = build_mesh(name, V, UV, T)
    return MESHES[name]


def build_mesh(name, verts, uvs, tris):
    """A static mesh asset in /Game/City/Signage/Meshes (one material slot)."""
    path = f"{MESHD}/{name}"
    sm = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if sm is None:
        sm = tools.create_asset(name, MESHD, unreal.StaticMesh, None)
    if sm is None:
        raise RuntimeError(f"could not create mesh {path}")
    d = unreal.StaticMesh.create_static_mesh_description(sm)
    d.reserve_new_vertices(len(verts))
    d.reserve_new_vertex_instances(len(verts))
    d.reserve_new_triangles(len(tris))
    vi = []
    for (x, y, z), (u, v) in zip(verts, uvs):
        vid = d.create_vertex()
        d.set_vertex_position(vid, unreal.Vector(x, y, z))
        ins = d.create_vertex_instance(vid)
        d.set_vertex_instance_uv(ins, unreal.Vector2D(u, v), 0)
        vi.append(ins)
    pg = d.create_polygon_group()
    d.set_polygon_group_material_slot_name(pg, "m")
    for a, b, c in tris:
        d.create_triangle(pg, [vi[a], vi[c], vi[b]] if FLIP else [vi[a], vi[b], vi[c]])
    sm.build_from_static_mesh_descriptions([d], False, False)
    # one material slot (stand-in; the ISM components carry the real material as an override), or Map Check warns
    # "More overridden materials" on every actor using the mesh
    for _ in range(max(sm.get_num_sections(0), 1) - len(sm.static_materials)):
        sm.add_material(unreal.load_asset("/Engine/EngineMaterials/DefaultMaterial"))
    return path


def blank(kind, w, h, r, t):
    return prism(kind, [_rrect(w, h, r)], t)


# ------------------------------------------------------------------ materials
def make_mat(name, rgb, rough=0.5, metal=0.0, emit=None):
    path = f"{ASSETS}/{name}"
    # check first: load_asset on a missing path logs "Failed to find object" on every first run
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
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


def build_materials():
    return {
        # storefront
        "panel": make_mat("M_SGN_Panel", (0.045, 0.047, 0.050), 0.42, 0.65),
        "panel_white": make_mat("M_SGN_PanelWhite", (0.80, 0.80, 0.78), 0.55, 0.0),
        "metal": make_mat("M_SGN_Metal", (0.56, 0.57, 0.59), 0.30, 1.0),
        "black": make_mat("M_SGN_Black", (0.012, 0.012, 0.014), 0.50, 0.30),
        "warm": make_mat("M_SGN_GlowWarm", (1.00, 0.90, 0.72), 0.40, 0.0, emit=1.7),
        "cool": make_mat("M_SGN_GlowCool", (0.80, 0.92, 1.00), 0.40, 0.0, emit=1.5),
        "green": make_mat("M_SGN_GlowGreen", (0.60, 0.96, 0.70), 0.40, 0.0, emit=1.3),
        "white": make_mat("M_SGN_GlowWhite", (1.00, 1.00, 0.98), 0.40, 0.0, emit=1.5),
        "awning": make_mat("M_SGN_AwningLight", (0.76, 0.77, 0.77), 0.72, 0.0),
        "awning2": make_mat("M_SGN_AwningDark", (0.13, 0.14, 0.15), 0.60, 0.20),
        # street signs
        "galv": make_mat("M_SGN_Galvanised", (0.50, 0.52, 0.54), 0.42, 1.0),
        "alu": make_mat("M_SGN_AluBack", (0.62, 0.63, 0.65), 0.38, 1.0),
        "coat": make_mat("M_SGN_PowderBlack", (0.018, 0.019, 0.021), 0.45, 0.25),
        "refl_green": make_mat("M_SGN_ReflGreen", (0.020, 0.20, 0.11), 0.34, 0.0, emit=0.18),   # job 32's plate green
        "refl_white": make_mat("M_SGN_ReflWhite", (0.82, 0.83, 0.82), 0.34, 0.0, emit=0.08),
        "charcoal": make_mat("M_SGN_Charcoal", (0.030, 0.032, 0.035), 0.40, 0.20),
    }


BLADES = ("warm", "cool", "green", "white")
WHITE_TYPE = (238, 240, 236)
GREEN_TYPE = (6, 84, 46)


# ------------------------------------------------------------------ text
def text_actor(label, text, x, y, z, yaw, size, color):
    TEXT_Q.append((label, text, x, y, z, yaw, size, color))


def both_faces(label, text, x, y, z, nyaw, off, size, rgb):
    """The same text on both faces of a double-sided sign whose faces are off cm either side of x, y."""
    for k in (1.0, -1.0):
        yaw = nyaw if k > 0 else (nyaw + 180.0) % 360.0
        nx, ny = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        text_actor(label, text, x + nx * off, y + ny * off, z, yaw, size, unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))


def spawn_text(req, i):
    label, text, x, y, z, yaw, size, color = req
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    for prop, val in (("text", text), ("world_size", float(size)),
                      ("text_render_color", color),
                      ("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER),
                      ("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)):
        try:
            c.set_editor_property(prop, val)
        except Exception:  # noqa: BLE001
            try:
                c.set_text(text)
            except Exception:  # noqa: BLE001
                pass
    a.set_actor_label(f"{P}{label}_{i:04d}")
    a.set_folder_path(FOLDER + "/Text")
    TEXTS.append(a)


def flush_texts():
    for i, req in enumerate(TEXT_Q):
        spawn_text(req, i)
    log(f"spawned {len(TEXTS)} text actors")


# ------------------------------------------------------------------ storefront: faces / trace
class Face:
    def __init__(self, block, side):
        self.block, self.side = block, side
        self.x0, self.x1, self.y0, self.y1 = CP.block(block)
        self.L = (self.y1 - self.y0) if side in ("E", "W") else (self.x1 - self.x0)
        self.yaw = FACING_YAW[side]
        self.tx, self.ty = (0.0, 1.0) if side in ("E", "W") else (1.0, 0.0)

    def base(self, a):
        """The block-line point at along a, and the outward normal."""
        if self.side == "E":
            return (self.x1, self.y0 + a), (1.0, 0.0)
        if self.side == "W":
            return (self.x0, self.y0 + a), (-1.0, 0.0)
        if self.side == "N":
            return (self.x0 + a, self.y1), (0.0, 1.0)
        return (self.x0 + a, self.y0), (0.0, -1.0)

    def in_tower(self):
        if TOWER is None:
            return False
        for a in (0.0, self.L / 2.0, self.L):
            (x, y), _ = self.base(a)
            if TOWER[0] <= x <= TOWER[1] and TOWER[2] <= y <= TOWER[3]:
                return True
        return False


def world_of(clear):
    return getattr(clear, "world", None)


def trace_facade(clear, face, a, z):
    (bx, by), (nx, ny) = face.base(a)
    start = unreal.Vector(bx + nx * 150.0, by + ny * 150.0, z)
    end = unreal.Vector(bx - nx * 4500.0, by - ny * 4500.0, z)
    r = unreal.SystemLibrary.line_trace_single(world_of(clear), start, end,
                                               unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [],
                                               unreal.DrawDebugTrace.NONE, True)
    h = CC.hit_of(r)
    if h is None:
        return None
    t = h.to_tuple()
    if not t[0]:
        return None
    loc, n = t[5], t[7]
    if not hasattr(n, "x"):
        return None
    dot = n.x * nx + n.y * ny
    if dot < 0.0:
        n = unreal.Vector(-n.x, -n.y, -n.z)
        dot = -dot
    if dot < 0.97 or abs(n.z) > 0.20:
        return None
    depth = (bx - loc.x) * nx + (by - loc.y) * ny
    if depth < DEPTH_MIN or depth > DEPTH_MAX:
        return None
    return (a, loc.x, loc.y, nx, ny, depth)


def scan_face(clear, face):
    runs, cur, prev = [], [], None
    a = A_EDGE
    while a <= face.L - A_EDGE + 0.1:
        lo = trace_facade(clear, face, a, Z_LOW)
        hi = trace_facade(clear, face, a, Z_HIGH) if lo is not None else None
        ok = False
        if lo is not None and hi is not None:
            lateral = abs((hi[1] - lo[1]) * face.tx + (hi[2] - lo[2]) * face.ty)
            depth_gap = abs(hi[5] - lo[5])
            if lateral < 80.0 and depth_gap < 60.0:
                ok = True
        if ok:
            st = lo
            if cur and prev is not None and (a - prev > STATION + 200.0 or abs(st[5] - cur[0][5]) > 40.0):
                runs.append(cur)
                cur = []
            cur.append(st)
            prev = a
        elif cur:
            runs.append(cur)
            cur = []
            prev = None
        a += STATION
    if cur:
        runs.append(cur)
    return [r for r in runs if len(r) >= 2]


# ------------------------------------------------------------------ storefront: layout helpers
def run_span(run):
    return run[0][0], run[-1][0]


def wall_pos(face, run, a, out):
    """World point on the run's facade at along a, out cm in front of the outermost traced face.

    Uses the shallowest (most outward) hit in the run, so a plate is never cut into a slightly stepped wall."""
    mid = run[len(run) // 2]
    dmin = min(s[5] for s in run)
    wx = mid[1] + face.tx * (a - mid[0]) + mid[3] * (mid[5] - dmin + out)
    wy = mid[2] + face.ty * (a - mid[0]) + mid[4] * (mid[5] - dmin + out)
    return wx, wy


CLEAR = [None]      # the run's city_clear.Clearance, set in run()


def fits(face, run, a_c, along, d1, z0, z1, what):
    """True (and claimed) if the whole piece group's volume in front of the wall is free.

    The two facade traces only sample two heights every STATION, so this checks the actual group bounds against
    everything already in the level (and this run's own earlier pieces) before anything is queued. The check starts
    5 cm off the traced face so the mounting wall itself never counts; a fixture sticking out further than that does."""
    x0, y0 = wall_pos(face, run, a_c - along / 2.0, 5.0)
    x1, y1 = wall_pos(face, run, a_c + along / 2.0, max(d1, 30.0))
    clear = CLEAR[0]
    why = clear.blocked_by(x0, x1, y0, y1, z0, z1, margin=0.0)
    if why is not None:
        clear.skipped += 1
        log(f"skip {what} on {face.block} {face.side} at {a_c:.0f}: blocked by {why}")
        return False
    clear.claim(x0, x1, y0, y1, z0, z1)
    return True


def wall_mesh(b, face, run, key, mesh, mat, a_c, z_c, out, yaw_add=0.0):
    """A generated mesh centred out cm in front of the wall at along a_c (its local +x along the wall's normal)."""
    cx, cy = wall_pos(face, run, a_c, out)
    b.mesh(key, mesh, mat, cx, cy, z_c, (face.yaw + yaw_add) % 360.0)


def door_bands(block, face):
    z = CP.ZONE.get(block)
    bands = []
    if block in CP.REAL_BUILDINGS:
        rb = CP.REAL_BUILDINGS[block]
        f = rb.get("facing") or facing_toward(block)
        if f == face.side:
            bands.append((face.L / 2.0, 700.0))
        return bands
    if z == "paseo":
        if face.side in ("N", "S"):
            bands.append((face.L / 2.0, 700.0))
    elif z == "landmark":
        if face.side == "S":
            bands.append((face.L / 2.0, 900.0))
    elif z == "enterable":
        if (block == "B-N1" and face.side == "S") or (block == "B-S1" and face.side == "N"):
            bands.append((face.L / 2.0, 800.0))
    return bands


def facing_toward(block, target=(-4430.0, 0.0)):
    x0, x1, y0, y1 = CP.block(block)
    dx, dy = target[0] - (x0 + x1) / 2.0, target[1] - (y0 + y1) / 2.0
    if abs(dx) >= abs(dy):
        return "E" if dx > 0 else "W"
    return "N" if dy > 0 else "S"


def q20(w):
    return 20.0 * round(w / 20.0)


# ------------------------------------------------------------------ storefront pieces
def blade(b, face, run, M, idx, keep_off=None):
    """A double-sided light box hung from a round arm: a dark rounded frame, glowing faces, a wall rosette.

    It hangs at the run's middle station, or, when keep_off (along, width) names the run's name plate, at the
    station nearest the middle that clears the plate by 40 cm (the two share a height band)."""
    stations = sorted((s[0] for s in run), key=lambda a: abs(a - run[len(run) // 2][0]))
    if keep_off is not None:
        pa, pw = keep_off
        stations = [a for a in stations if abs(a - pa) >= pw / 2.0 + 11.0 + 40.0]
        if not stations:
            return
    a_c = stations[0]
    mat = M[BLADES[idx % len(BLADES)]]
    out = OFFSET + 20.0 + 46.0                         # light box centre off the wall (20 cm clear, 92 cm long)
    if not fits(face, run, a_c, 22.0, OFFSET + 20.0 + 96.0, CP.G + 329.0, CP.G + 408.0, "blade sign"):
        return
    zc = CP.G + 362.0
    wall_mesh(b, face, run, "blade_frame", blank("Box", 92.0, 66.0, 6.0, 8.0), M["panel"], a_c, zc, out, 90.0)
    wall_mesh(b, face, run, "blade_glow", blank("Glow", 84.0, 58.0, 4.0, 9.0), mat, a_c, zc, out, 90.0)
    # the arm: a round bar from a wall rosette out past the box, two drop rods to the box's top corners
    za = zc + 33.0 + 6.0
    wall_mesh(b, face, run, "blade_rosette", prism("Disc", [_disc(14.0, 32)], 1.5), M["metal"], a_c, za, 1.25)
    reach = OFFSET + 20.0 + 96.0                       # arm from 1 cm off the wall (inside the rosette) past the box
    ax, ay = wall_pos(face, run, a_c, (1.0 + reach) / 2.0)
    b.rod("blade_arm", M["metal"], ax, ay, za, face.yaw, reach - 1.0, 1.8)
    for d in (OFFSET + 20.0 + 8.0, OFFSET + 20.0 + 84.0):
        rx, ry = wall_pos(face, run, a_c, d)
        b.cyl("blade_rod", M["metal"], rx, ry, zc + 32.0, za, 0.7)
    bump("blade")


AW_D, AW_DROP, AW_T, AW_VAL = 110.0, 26.0, 3.0, 22.0    # awning depth, fall, fabric thickness, valance depth


def awning_mesh(w):
    """A fabric awning w wide: a canopy falling AW_DROP from the wall over AW_D, and a valance at the front."""
    canopy = [(0.0, 0.0), (0.0, -AW_T), (AW_D, -AW_DROP - AW_T), (AW_D, -AW_DROP)]
    valance = [(AW_D - 1.2, -AW_DROP + 0.5), (AW_D - 1.2, -AW_DROP - AW_VAL), (AW_D, -AW_DROP - AW_VAL),
               (AW_D, -AW_DROP + 0.5)]
    return prism("Awning", [canopy, valance], w, axis="y")


def awning(b, face, run, M, rng, bands):
    a0, a1 = run_span(run)
    a_c = (a0 + a1) / 2.0
    w = q20(min(600.0, max(260.0, (a1 - a0) * 0.7)))
    if any(a_c - w / 2.0 < c + half and c - half < a_c + w / 2.0 for (c, half) in bands):
        return
    z_top = CP.G + 306.0
    if not fits(face, run, a_c, w, OFFSET + AW_D + 2.0, z_top - AW_DROP - AW_VAL - 2.0, z_top, "awning"):
        return
    am = M["awning"] if rng.random() < 0.55 else M["awning2"]
    zc = z_top - (AW_DROP + AW_VAL) / 2.0
    wall_mesh(b, face, run, "awning", awning_mesh(w), am, a_c, zc, OFFSET + AW_D / 2.0)
    # a slim black wall batten along the top, the awning's fixing rail
    bx_, by_ = wall_pos(face, run, a_c, 0.5 + 1.6)
    yaw_t = (face.yaw + 90.0) % 360.0
    b.rod("awning_rail", M["black"], bx_, by_, z_top - 1.5, yaw_t, w, 1.6)
    bump("awning")


def label(b, face, run, M, block, text_budget):
    """The lit name plate over the run's middle. Returns its (along, width), or None when it was not placed."""
    if text_budget[0] >= TEXT_CAP:
        return None
    a0, a1 = run_span(run)
    a_c = (a0 + a1) / 2.0
    w = q20(min(520.0, max(220.0, (a1 - a0) * 0.55)))
    is_real = block in CP.REAL_BUILDINGS
    rb = CP.REAL_BUILDINGS.get(block)
    if is_real and rb is not None and (rb.get("facing") or facing_toward(block)) == face.side:
        name = rb["name"]
        zc, zh, size = CP.G + 470.0, 60.0, 30.0
    else:
        h = (sum(ord(c) for c in block) + int(face.yaw) + int(a_c)) % len(SHOP_NAMES)
        name = SHOP_NAMES[h]
        zc, zh, size = CP.G + 360.0, 50.0, 24.0
    if not fits(face, run, a_c, w, OFFSET + 30.0, zc - zh / 2.0, zc + zh / 2.0, "name plate"):
        return None
    wall_mesh(b, face, run, "sign_plate", blank("Plate", w, zh, 2.0, 4.0), M["panel"], a_c, zc, OFFSET + 2.0)
    wx, wy = wall_pos(face, run, a_c, OFFSET + 4.6)
    col = unreal.Color(r=255, g=242, b=220, a=255)
    text_actor(f"name_{name.replace(' ', '_')}", name, wx, wy, zc, face.yaw, size, col)
    text_budget[0] += 1
    bump("name_plate")
    return a_c, w


def address(b, face, run, M, block, text_budget):
    if text_budget[0] >= TEXT_CAP:
        return
    a0, a1 = run_span(run)
    u = a0 + 55.0 if a0 < face.L / 2.0 else a1 - 55.0
    if not fits(face, run, u, 74.0, OFFSET + 30.0, CP.G + 269.0, CP.G + 295.0, "address plaque"):
        return
    wall_mesh(b, face, run, "addr_plate", blank("Plaque", 74.0, 26.0, 3.0, 3.0), M["panel_white"], u, CP.G + 282.0,
              OFFSET + 1.5)
    wx, wy = wall_pos(face, run, u, OFFSET + 3.6)
    c = ord(block[0]) - ord("A") + 1
    r = list(CP.ROWS).index(block.split("-")[1]) + 1
    number = f"{100 * c + 10 * r}"
    text_actor(f"addr_{number}", number, wx, wy, CP.G + 282.0, face.yaw, 13.0,
               unreal.Color(r=22, g=22, b=25, a=255))
    text_budget[0] += 1
    bump("address")


def storefronts(clear, M, b):
    text_budget = [0]
    addressed = set()
    runs_total = 0
    for block in CP.blocks():
        if CP.ZONE.get(block) == "growth":
            log(f"skip {block}: growth block, nothing built on it yet")
            continue
        for side in ("E", "W", "N", "S"):
            face = Face(block, side)
            if face.in_tower():
                log(f"skip {block} {side}: inside Ryan's protected tower area")
                continue
            runs = scan_face(clear, face)
            if not runs:
                continue
            runs_total += len(runs)
            bands = door_bands(block, face)
            rng = random.Random((sum(ord(c) for c in block) * 31 + int(face.yaw)) & 0x7fffffff)
            runs.sort(key=lambda r: r[-1][0] - r[0][0], reverse=True)
            plate = label(b, face, runs[0], M, block, text_budget)
            for i, r in enumerate(runs):
                if len(r) >= 3 and (i % 2 == 0 or r[-1][0] - r[0][0] > 5 * STATION):
                    blade(b, face, r, M, i, keep_off=plate if i == 0 else None)
                if r[-1][0] - r[0][0] >= 1000.0:
                    awning(b, face, r, M, rng, bands)
            if block not in addressed:
                address(b, face, min(runs, key=lambda r: min(r[0][0], face.L - r[-1][0])),
                        M, block, text_budget)
                addressed.add(block)
    log(f"storefront signage runs: {runs_total}")


# ------------------------------------------------------------------ streets: where the signs may stand
def street_name(ax, c):
    if ax == "y":
        for i, a in enumerate(CP.AVENUES):
            if abs((a[0] + a[1]) / 2.0 - c) < 1.0:
                return AVENUE_NAMES[i]
    else:
        for i, s in enumerate(CP.CROSS_STREETS):
            if abs((s[2] + s[3]) / 2.0 - c) < 1.0:
                return CROSS_NAMES[i]
    return STREET_NAMES.get((ax, float(round(c))))


def make_streets():
    """job 34's streets as out_roads.make_streets lays them: ax 'y' runs along y, c its centre line, a0..a1 along,
    hc the kerb face off the centre line, hb the block line."""
    out = []
    for x0, x1, y0, y1 in OP.NEW_AVENUES:
        out.append(dict(ax="y", c=(x0 + x1) / 2.0, hc=(x1 - x0) / 2.0 - CP.SIDEWALK, a0=y0, a1=y1))
    for x0, x1, y0, y1 in OP.NEW_CROSS_STREETS:
        if y0 >= OP.PASEO_NORTH[2] - 1.0 and abs(x1 - (-7330.0)) < 1.0:
            x1 = PASEO_EAST                            # on to the Paseo north: a T junction with it
        out.append(dict(ax="x", c=(y0 + y1) / 2.0, hc=(y1 - y0) / 2.0 - CP.SIDEWALK, a0=x0, a1=x1))
    out.append(dict(ax="y", c=(OP.PASEO_NORTH[0] + OP.PASEO_NORTH[1]) / 2.0, hc=PASEO_HC,
                    a0=OP.PASEO_NORTH[2], a1=OP.PASEO_NORTH[3]))
    for st in out:
        st["hb"] = st["hc"] + CP.SIDEWALK
        st["name"] = street_name(st["ax"], st["c"])
        st["median"] = (st["ax"], st["c"]) in TRAM_ROADS
    return out


def make_junctions(streets):
    out = []
    for a in (s for s in streets if s["ax"] == "y"):
        for c in (s for s in streets if s["ax"] == "x"):
            if c["a0"] - 1 <= a["c"] <= c["a1"] + 1 and a["a0"] - 1 <= c["c"] <= a["a1"] + 1:
                if DOWNTOWN[0] <= a["c"] <= DOWNTOWN[1] and DOWNTOWN[2] <= c["c"] <= DOWNTOWN[3]:
                    continue                           # downtown: job 32's signal poles carry the names
                out.append(dict(av=a, cr=c, x=a["c"], y=c["c"], bx=a["hb"], by=c["hb"]))
    return out


def block_of(x, y):
    for c, (x0, x1) in OP.ALL_COLS.items():
        if x0 <= x <= x1:
            for r, (y0, y1) in OP.ALL_ROWS.items():
                if y0 <= y <= y1:
                    return f"{c}-{r}"
    return None


def district_at(x, y):
    """'business' downtown, a district_plan theme key in the outskirts, None off the grid."""
    b = block_of(x, y)
    if b is None:
        return None
    c, r = b.split("-")
    if c in CP.COLS and r in CP.ROWS:
        return "business"
    for k, d in OP.DISTRICTS.items():
        if c in d["cols"] and r in d["rows"]:
            return DISTRICT_OF.get(k, k)     # ring 3 keys are district_plan keys too
    return None


class Ground:
    """What a pole would stand on: a downward trace that steps through anything over the sidewalk (tram decks, tree
    crowns, canopies) to job 34's own concrete, and remembers what it passed through."""

    def __init__(self, clear):
        self.clear = clear
        self.world = world_of(clear)

    def hits(self, x, y, z_top=60000.0, n=16):
        out = []
        z = z_top
        for _ in range(n):
            r = unreal.SystemLibrary.line_trace_single(self.world, unreal.Vector(x, y, z), unreal.Vector(x, y, -20000.0),
                                                       unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [],
                                                       unreal.DrawDebugTrace.NONE, True)
            h = CC.hit_of(r)
            if h is None:
                break
            t = h.to_tuple()
            if not t[0]:
                break
            hz = t[5].z
            a = t[9] if len(t) > 9 else None
            lab = a.get_actor_label() if a is not None else ""
            out.append((hz, lab))
            if lab in WALK_LABELS:
                break
            z = hz - 2.0
        return out

    def walk(self, x, y):
        """(z, reason): z of job 34's sidewalk at x, y with nothing over it up to CLEAR_OVER, else (None, why)."""
        hs = self.hits(x, y)
        if not hs or hs[-1][1] not in WALK_LABELS:
            return None, ("on " + (hs[-1][1] or "?") if hs else "no ground")
        g = hs[-1][0]
        for hz, lab in hs[:-1]:
            if hz < g + CLEAR_OVER:
                return None, f"under {lab or '?'}"
        return g, None


def spot_ok(gr, x, y, what, around=25.0, back=None):
    """Sidewalk z for a pole at x, y, or None (logged). The pole's own spot and a ring round it must be job 34's
    sidewalk at one height; with back = (bx, by), the walk from the pole to that point on the block line too, so a
    pole never stands in front of a district's entrance steps, carpet or terrace."""
    g, why = gr.walk(x, y)
    if g is None:
        log(f"skip {what} at ({x:.0f},{y:.0f}): {why}")
        return None
    pts = [(x + around * math.cos(k * math.pi / 4.0), y + around * math.sin(k * math.pi / 4.0)) for k in range(8)]
    if back is not None:
        dx, dy = back[0] - x, back[1] - y
        d = math.hypot(dx, dy)
        n = int((d - 40.0) // 60.0)                    # stop 40 cm short of the block line (the base course)
        pts += [(x + dx * (i * 60.0) / d, y + dy * (i * 60.0) / d) for i in range(1, n + 1)]
    for px, py in pts:
        z, why = gr.walk(px, py)
        if z is None or abs(z - g) > 12.0:
            log(f"skip {what} at ({x:.0f},{y:.0f}): {why or 'sidewalk steps'} at ({px:.0f},{py:.0f})")
            return None
    return g


def volume_ok(clear, boxes, what):
    for bx in boxes:
        if not clear.is_clear(*bx[:6], margin=bx[6], what=what):
            return False
    for bx in boxes:
        clear.claim(*bx[:6])
    return True


# ------------------------------------------------------------------ streets: the signs
def blade_w(name, size=NAME_SIZE):
    return min(160.0, max(80.0, 10.0 * math.ceil((0.62 * size * len(name) + 20.0) / 10.0)))


def name_blade(B, M, x, y, zc, yaw, name):
    """A double-sided street name blade centred on x, y, zc, faces along yaw: a white reflective blank (the border)
    with a green reflective face inset on both sides, and the name in white on each face."""
    w = blade_w(name)
    B.mesh("sn_blade", blank("Blade", w, BLADE_H, 3.0, BLADE_T), M["refl_white"], x, y, zc, yaw)
    B.mesh("sn_face", blank("BladeFace", w - 2 * BORDER, BLADE_H - 2 * BORDER, 3.0 - BORDER, BLADE_T + 0.5),
           M["refl_green"], x, y, zc, yaw)
    both_faces("sn_text", name, x, y, zc, yaw, BLADE_T / 2.0 + 0.25 + 0.35, NAME_SIZE, WHITE_TYPE)


def name_sign(B, M, x, y, g, av_name, cr_name):
    """A galvanised pole with a cast cross-piece on top holding two blades at right angles."""
    top = g + SN_TOP
    B.cyl("sn_pole", M["galv"], x, y, g - 3.0, top, POLE_R)
    B.cyl("sn_sleeve", M["galv"], x, y, g - 1.0, g + 8.0, POLE_R + 1.6)             # anchor sleeve in the walk
    B.cyl("sn_cast", M["galv"], x, y, top - 7.0, top + 7.0, POLE_R + 1.2)          # cross-piece seat: the blade sits 1 cm in it
    z1 = top + 5.0 + 1.0 + BLADE_H / 2.0                                            # lower blade: the avenue's
    name_blade(B, M, x, y, z1, 0.0, av_name)
    z2 = z1 + BLADE_H + 6.0                                                         # upper blade: the cross street's
    name_blade(B, M, x, y, z2, 90.0, cr_name)
    B.cyl("sn_cast", M["galv"], x, y, z1 + BLADE_H / 2.0 - 1.0, z2 - BLADE_H / 2.0 + 1.0, POLE_R + 0.8)
    # fix_city_signage (job 127): the old 2 cm sn_spine ran the full height through both blades and the
    # lettering (faces sit 0.65 cm off the axis, text 1.0 cm off it, both inside the 2 cm radius), so it is
    # gone. The three sn_cast collars already bridge pole/blades/gap with 1 cm slot seats at each blade edge,
    # and no metal now passes through any blade face or lettering.
    B.cyl("sn_cast", M["galv"], x, y, z2 + BLADE_H / 2.0 - 1.0, z2 + BLADE_H / 2.0 + 4.0, POLE_R + 0.8)
    B.dome("sn_cap", M["galv"], x, y, z2 + BLADE_H / 2.0 + 4.0, POLE_R + 0.8, 5.0)
    return z2 + BLADE_H / 2.0 + 7.0


def corner_spot(j, qx, qy):
    """Pole spot on the corner q (unit signs from the junction centre), and the block corner behind it."""
    cx, cy = j["x"] + qx * j["bx"], j["y"] + qy * j["by"]
    return (cx - qx * CORNER_IN, cy - qy * CORNER_IN), (cx, cy)


CORNERS = ((1, 1), (-1, -1), (-1, 1), (1, -1))


def street_names(clear, gr, B, M, junctions):
    for j in junctions:
        av, cr = j["av"]["name"], j["cr"]["name"]
        if not av or not cr:
            log(f"skip junction ({j['x']:.0f},{j['y']:.0f}): no name for one of its streets")
            continue
        wa, wc = blade_w(av), blade_w(cr)
        for qx, qy in CORNERS:
            (x, y), back = corner_spot(j, qx, qy)
            what = f"street name sign {av} / {cr}"
            g = spot_ok(gr, x, y, what, back=back)
            if g is None:
                continue
            top = g + SN_TOP + 6.0 + 2 * BLADE_H + 6.0 + 12.0
            boxes = [(x - 15, x + 15, y - 15, y + 15, g + 2.0, g + SN_TOP, 25.0),
                     (x - wc / 2.0, x + wc / 2.0, y - wa / 2.0, y + wa / 2.0, g + SN_TOP, top, 10.0)]
            if not volume_ok(clear, boxes, what):
                continue
            name_sign(B, M, x, y, g, av, cr)
            j["sign_corner"] = (qx, qy)
            bump("street_name_sign")
            break
        else:
            log(f"no street name sign at ({j['x']:.0f},{j['y']:.0f}) {av} / {cr}: no corner was free")


# ---- wayfinding
def stations():
    """Tram stations with their frame: (name, centre, t = unit along the loop's travel)."""
    out = []
    loop = DP.TRAM_LOOP
    for nm, (sx, sy) in DP.TRAM_STATIONS.items():
        for i in range(len(loop)):
            (x0, y0), (x1, y1) = loop[i], loop[(i + 1) % len(loop)]
            ln = math.hypot(x1 - x0, y1 - y0)
            tx, ty = (x1 - x0) / ln, (y1 - y0) / ln
            along = (sx - x0) * tx + (sy - y0) * ty
            off = abs(-(sx - x0) * ty + (sy - y0) * tx)
            if off < 1.0 and -1.0 <= along <= ln + 1.0:
                out.append((nm, (sx, sy), (tx, ty)))
                break
    return out


def targets_for(j, stns):
    """Up to four (label, direction yaw, metres) for a gateway junction's fingerpost."""
    x, y = j["x"], j["y"]
    round_ = set()
    for qx, qy in CORNERS:
        d = district_at(x + qx * (j["bx"] + 2000.0), y + qy * (j["by"] + 2000.0))
        if d is not None:
            round_.add(d)
    if len(round_) < 2:
        return []
    want = sorted(round_, key=lambda k: math.hypot(DP.DISTRICTS[k]["centre"][0] - x, DP.DISTRICTS[k]["centre"][1] - y))
    if "business" not in want:
        want.append("business")
    out = []
    for k in want:
        cx, cy = DP.DISTRICTS[k]["centre"]
        out.append((PLACE_NAMES[k], cx, cy))
    near = min(stns, key=lambda s: abs(s[1][0] - x) + abs(s[1][1] - y)) if stns else None
    if near is not None:
        out.insert(min(2, len(out)), ("TRAM  " + near[0].upper(), near[1][0], near[1][1]))
    res = []
    for lab, cx, cy in out[:4]:
        dx, dy = cx - x, cy - y
        if abs(dx) < 500.0 and abs(dy) < 500.0:
            continue
        yaw = (0.0 if dx > 0 else 180.0) if abs(dx) >= abs(dy) else (90.0 if dy > 0 else 270.0)
        metres = max(50, int(round((abs(dx) + abs(dy)) / 100.0 / 50.0)) * 50)
        res.append((lab, yaw, metres))
    return res


def arrow_len(text, size):
    return min(120.0, max(70.0, 10.0 * math.ceil((0.62 * size * len(text) + 14.0 + ARROW_TIP) / 10.0)))


def fingerpost(B, M, x, y, g, items):
    top = g + FP_TOP
    B.cyl("fp_pole", M["coat"], x, y, g - 3.0, top, FP_R)
    B.cyl("fp_base", M["coat"], x, y, g - 1.0, g + 14.0, FP_R + 3.0)                # base shroud
    B.cyl("fp_collar", M["coat"], x, y, top - 4.0, top + 1.0, FP_R + 1.0)
    B.dome("fp_finial", M["coat"], x, y, top + 5.0, FP_R + 1.5, FP_R + 1.5)
    for i, (text, yaw, size, ln) in enumerate(items):
        zc = top - 30.0 - i * (ARROW_H + 8.0)
        dx, dy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        c = FP_R - 0.5 + ln / 2.0                                                    # 0.5 cm into the pole
        B.mesh("fp_arrow", prism("Arrow", [_arrow(ln, ARROW_H, 2.5, ARROW_TIP)], ARROW_T), M["coat"],
               x + dx * c, y + dy * c, zc, (yaw - 90.0) % 360.0)
        for dz in (-ARROW_H / 2.0 - 1.5, ARROW_H / 2.0 + 1.5):                      # collars clamp the blade's root
            B.cyl("fp_clamp", M["coat"], x, y, zc + dz - 1.2, zc + dz + 1.2, FP_R + 1.2)
        tc = FP_R + (ln - ARROW_TIP) / 2.0
        both_faces("fp_text", text, x + dx * tc, y + dy * tc, zc, (yaw - 90.0) % 360.0, ARROW_T / 2.0 + 0.35, size,
                   WHITE_TYPE)


def wayfinding(clear, gr, B, M, junctions, stns):
    for j in junctions:
        tg = targets_for(j, stns)
        if not tg:
            continue
        items = []
        for lab, yaw, metres in tg:
            text = f"{lab}   {metres} m"
            size = 7.5
            ln = arrow_len(text, size)
            if 0.62 * size * len(text) + 14.0 + ARROW_TIP > ln:
                size = (ln - 14.0 - ARROW_TIP) / (0.62 * len(text))
            items.append((text, yaw, size, ln))
        reach = FP_R + max(it[3] for it in items)
        for qx, qy in CORNERS:
            if j.get("sign_corner") == (qx, qy):
                continue
            (x, y), back = corner_spot(j, qx, qy)
            what = f"fingerpost at junction ({j['x']:.0f},{j['y']:.0f})"
            g = spot_ok(gr, x, y, what, back=back)
            if g is None:
                continue
            lo_z = g + FP_TOP - 30.0 - (len(items) - 1) * (ARROW_H + 8.0) - ARROW_H
            boxes = [(x - 20, x + 20, y - 20, y + 20, g + 2.0, lo_z, 25.0),
                     (x - reach, x + reach, y - reach, y + reach, lo_z, g + FP_TOP + 12.0, 10.0)]
            if not volume_ok(clear, boxes, what):
                continue
            fingerpost(B, M, x, y, g, items)
            bump("fingerpost")
            bump("fingerpost_arrows", len(items))
            break
        else:
            log(f"no fingerpost at junction ({j['x']:.0f},{j['y']:.0f}): no corner was free")


# ---- transit
def tram_sign(B, M, x, y, g, t, n, name):
    """A tram stop sign: a black pole, a roundel on top and a flag plate with the station's name, both double-sided and
    facing along the walk (t); the flag reaches over the walk toward the block line (n)."""
    tyaw = math.degrees(math.atan2(t[1], t[0]))
    B.cyl("tram_pole", M["coat"], x, y, g - 3.0, g + TRAM_TOP, TRAM_R)
    B.cyl("tram_base", M["coat"], x, y, g - 1.0, g + 14.0, TRAM_R + 3.0)
    zr = g + TRAM_TOP + 28.0                                                         # roundel centre (50 cm across)
    B.cyl("tram_sleeve", M["coat"], x, y, g + TRAM_TOP - 6.0, zr - 22.0, TRAM_R - 0.8)
    B.mesh("tram_roundel", prism("Disc", [_disc(50.0)], 2.0), M["refl_white"], x, y, zr, tyaw)
    B.mesh("tram_roundel_in", prism("Disc", [_disc(43.0)], 2.5), M["charcoal"], x, y, zr, tyaw)
    both_faces("tram_t", "T", x, y, zr, tyaw, 1.25 + 0.35, 30.0, WHITE_TYPE)
    zp = g + 262.0
    c = TRAM_R - 0.5 + 36.0
    px, py = x + n[0] * c, y + n[1] * c
    B.mesh("tram_plate", blank("TramPlate", 72.0, 30.0, 3.0, 1.0), M["refl_white"], px, py, zp, tyaw)
    B.mesh("tram_plate_face", blank("TramFace", 72.0 - 2 * BORDER, 30.0 - 2 * BORDER, 3.0 - BORDER, 1.5),
           M["charcoal"], px, py, zp, tyaw)
    for dz in (-12.0, 12.0):
        B.cyl("tram_clamp", M["coat"], x, y, zp + dz - 1.2, zp + dz + 1.2, TRAM_R + 1.0)
    label_ = name.upper()
    both_faces("tram_name", label_, px, py, zp + 4.5, tyaw, 0.75 + 0.35, min(9.5, 60.0 / (0.62 * len(label_))),
               WHITE_TYPE)
    both_faces("tram_sub", "TRAM STATION", px, py, zp - 7.0, tyaw, 0.75 + 0.35, 4.6, WHITE_TYPE)


def transit(clear, gr, B, M, streets, stns):
    for nm, (sx, sy), (tx, ty) in stns:
        ax = "x" if abs(tx) > 0.5 else "y"
        st = next((s for s in streets if s["ax"] == ax and abs(s["c"] - (sy if ax == "x" else sx)) < 50.0
                   and s["a0"] - 1 <= (sx if ax == "x" else sy) <= s["a1"] + 1), None)
        if st is None:
            log(f"tram stop sign: {nm} is not on a job 34 street (downtown or the Paseo south): left to its own job")
            continue
        lx, ly = -ty, tx                                                             # the station frame's left (u)
        for side in (-1.0, 1.0):
            u = side * (st["hc"] + TRAM_IN)
            x, y = sx + tx * TRAM_S + lx * u, sy + ty * TRAM_S + ly * u
            n = (lx * side, ly * side)                                               # toward the block line
            back = (x + n[0] * (st["hb"] - abs(u)), y + n[1] * (st["hb"] - abs(u)))
            what = f"tram stop sign {nm} side {side:+.0f}"
            g = spot_ok(gr, x, y, what, back=back)
            if g is None:
                continue
            ex = x + n[0] * (TRAM_R + 72.0)
            ey = y + n[1] * (TRAM_R + 72.0)
            boxes = [(min(x, ex) - 30.0, max(x, ex) + 30.0, min(y, ey) - 30.0, max(y, ey) + 30.0,
                      g + 2.0, g + TRAM_TOP + 56.0, 15.0)]
            if not volume_ok(clear, boxes, what):
                continue
            tram_sign(B, M, x, y, g, (tx, ty), n, nm)
            bump("tram_stop_sign")


# ---- parking
def links(streets, junctions):
    """Block-long stretches of each street, as out_roads.make_links lays them: between two junction boxes, and from
    the street's end to its first box and from its last box to its other end (where the outskirts streets meet
    downtown). Only stretches over 60 m: (street, s0, s1)."""
    out = []
    for st in streets:
        boxes = []
        for j in junctions:
            if j["av"] is st:
                boxes.append((j["y"] - j["by"], j["y"] + j["by"]))
            elif j["cr"] is st:
                boxes.append((j["x"] - j["bx"], j["x"] + j["bx"]))
        boxes.sort()
        cur = st["a0"]
        for lo, hi in boxes + [(st["a1"], st["a1"])]:
            if lo - cur > 6000.0:
                out.append((st, cur, lo))
            cur = max(cur, hi)
    return out


def parking_sign(B, M, x, y, g, fyaw):
    """A regulatory parking plate on a galvanised pole, facing fyaw: aluminium back, green reflective border, white
    reflective face, P and the hours in green; two band clamps."""
    top = g + PK_TOP
    B.cyl("pk_pole", M["galv"], x, y, g - 3.0, top, POLE_R)
    B.cyl("pk_sleeve", M["galv"], x, y, g - 1.0, g + 8.0, POLE_R + 1.6)
    B.dome("pk_cap", M["galv"], x, y, top, POLE_R + 0.6, 3.0)
    fx, fy = math.cos(math.radians(fyaw)), math.sin(math.radians(fyaw))
    zc = g + 215.0
    d = POLE_R + 0.5 + 0.3                                                           # plate back 0.5 cm off the pole
    B.mesh("pk_back", blank("ParkBack", 30.0, 45.0, 2.5, 0.6), M["alu"], x + fx * d, y + fy * d, zc, fyaw)
    d2 = d + 0.3
    B.mesh("pk_border", blank("ParkBorder", 29.4, 44.4, 2.2, 0.5), M["refl_green"], x + fx * d2, y + fy * d2, zc, fyaw)
    d3 = d2 + 0.25
    B.mesh("pk_face", blank("ParkFace", 27.0, 42.0, 1.5, 0.5), M["refl_white"], x + fx * d3, y + fy * d3, zc, fyaw)
    for dz in (-15.0, 15.0):
        B.cyl("pk_clamp", M["galv"], x, y, zc + dz - 1.2, zc + dz + 1.2, POLE_R + 0.6)
    tf = d3 + 0.25 + 0.35
    col = unreal.Color(r=GREEN_TYPE[0], g=GREEN_TYPE[1], b=GREEN_TYPE[2], a=255)
    text_actor("pk_p", "P", x + fx * tf, y + fy * tf, zc + 11.0, fyaw, 16.0, col)
    text_actor("pk_hours", "2 HOUR<br>PARKING<br>8AM - 6PM<br>MON - SAT", x + fx * tf, y + fy * tf, zc - 8.0, fyaw,
               4.2, col)


def parking(clear, gr, B, M, streets, junctions):
    for i, (st, s0, s1) in enumerate(links(streets, junctions)):
        if st["median"]:
            continue                                                                 # tram roads: no kerbside parking
        mid = (s0 + s1) / 2.0
        done = False
        for sg in ((1.0, -1.0) if i % 2 == 0 else (-1.0, 1.0)):
            if done:
                break
            v = sg * (st["hc"] + PK_IN)
            # cars keep right (street_traffic: +y is right of +x): on this kerb they drive along +s for a cross street
            # at +v, and along +s for an avenue at -v; the plate faces the cars coming toward it
            heading = 1.0 if (st["ax"] == "x") == (sg > 0) else -1.0
            fyaw = (180.0 if heading > 0 else 0.0) if st["ax"] == "x" else (270.0 if heading > 0 else 90.0)
            for ds in (625.0, -625.0, 1875.0, -1875.0, 3125.0, -3125.0):
                s = mid + ds
                x, y = (s, st["c"] + v) if st["ax"] == "x" else (st["c"] + v, s)
                bk = sg * st["hb"]
                back = (s, st["c"] + bk) if st["ax"] == "x" else (st["c"] + bk, s)
                what = f"parking sign on {st['name']} at {s:.0f}"
                g = spot_ok(gr, x, y, what, back=back)
                if g is None:
                    continue
                boxes = [(x - 25.0, x + 25.0, y - 25.0, y + 25.0, g + 2.0, g + PK_TOP + 4.0, 20.0)]
                if not volume_ok(clear, boxes, what):
                    continue
                parking_sign(B, M, x, y, g, fyaw)
                bump("parking_sign")
                done = True
                break


def street_signs(clear, M, B):
    gr = Ground(clear)
    streets = make_streets()
    junctions = make_junctions(streets)
    stns = stations()
    log(f"job 34 streets: {len(streets)}, junctions outside downtown: {len(junctions)}, tram stations: {len(stns)}")
    street_names(clear, gr, B, M, junctions)
    wayfinding(clear, gr, B, M, junctions, stns)
    transit(clear, gr, B, M, streets, stns)
    parking(clear, gr, B, M, streets, junctions)


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors")

    clear = CC.Clearance(own_prefix=P, log=log)
    CLEAR[0] = clear
    M = build_materials()
    b = Batch()
    street_signs(clear, M, b)
    storefronts(clear, M, b)
    b.flush()
    flush_texts()
    log(f"generated meshes: {len(MESHES)}")
    log("left out on purpose: window displays (the interiors are jobs 18/22/23)")
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(placed.items())) or "nothing"))
    log(f"skipped {clear.skipped} spots that were not clear")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-1800:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
