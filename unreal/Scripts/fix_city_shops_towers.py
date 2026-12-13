"""fix_city_shops_towers: corrected city_shops with no shops on B-N1 or B-S1 (job 340 of the office swarm).

SWARM.md job 340, word for word:
"`city_shops.py` puts cafes on B-N1's south face and B-S1's north face (see the `block == "B-N1"` check near line 568),
which is exactly where `city_enterable.py`'s two walk-in towers and their entrances stand, so city_enterable skips both
towers. Make city_shops build nothing on B-N1 or B-S1 (log it), and keep every other shop as it is. City_enterable's
towers are the plan for those two lots."

This file is city_shops.py from main with only that fix: it builds nothing at all on B-N1 or B-S1 (each skip is logged)
and keeps every other shop exactly as city_shops builds it (per-face random seeds are unchanged, so positions, sizes
and cafe/shop choices elsewhere are the same; only the invented-name counter shifts, since the two skipped blocks no
longer take names). Bridget: on merge, move this file over city_shops.py and delete the fix_ copy (the fix-job pattern,
e.g. fix_r3_market #436), or run it as-is -- prefix, folder, assets and log name aside, it does the same build. The
enterable towers claim an 80 m wide strip on B-N1's south face and B-S1's north face (city_enterable's tower and
forecourt), so a 15 m doorway band alone was never enough: the whole-block skip is the fix.

The original job 26 request, word for word:
"Single-storey glass retail pavilions and cafes, 8-20 m long, lit warm inside, with awnings and outdoor seating behind
a planter line. **Where:** the mid-stretch of each block's street faces (not the corners: job 25), set back to the
block line, on every grid street except the Paseo (jobs 18-19 own the Paseo). Leave every building entrance clear
(keep 6 m either side of a doorway)."

What it does (prefix cafx_, folder City/Shops, materials and meshes in /Game/City/Shops):
- Additions only. Destroys only its own cafx_ actors at the start. Removes: nothing. Hides: nothing. Never saves.
- Walks every block and every face except the Paseo frontage of column A (jobs 18-19); growth blocks are job 30's and
  are skipped, B-N1 and B-S1 are skipped whole (job 340, above), and so is the retail arcade block (a ring of shops
  already). On each face it tries the mid-stretch (0.5, 0.3 then 0.7 of the frontage) and places up to two pavilions
  9-19 m long, set back to the block line.
- The corners are job 25's. It reads the plaza squares job 25 placed (the plzx_ kerb and paving instances) and keeps
  every shop 2 m clear of them. If no plaza is in the level yet, it keeps 36 m off every corner (the largest square
  job 25 can make), so a later plaza run still finds its corners free.
- Nothing goes past the block line: the sidewalks, kerbs and kerb returns (city_grid, jobs 32 and 34) stay untouched.
- It keeps a 14 m band clear in front of every known entrance (the real buildings' entrance side, the paseo towers'
  north and south faces, the landmark's south face). B-N1 and B-S1 are skipped whole instead (job 340, above).
- The pavilion (Dec 12 photoreal pass), every solid piece a chamfered box so its edges catch the light:
  - A pale stone plinth one step up from a paved terrace.
  - Stone-clad end walls (panels with real joints) and a deep dark-metal fascia that frame a recessed shopfront.
    The glass sits about 21 cm back in mullions, with a transom, a dark granite kick plate, a head channel and a glass
    door with a steel pull handle.
  - Lit interiors that read through the glass: a polished stone floor, a white ceiling with downlights, and either a
    cafe (counter with a lit edge, the floor 9 kit's espresso machine and pastry case, can pendants, menu boards on a
    charcoal tile wall, a window bar with the kit's stools) or a shop (lit shelving with goods, display plinths, a
    cash desk).
  - Its invented name in dimensional lit letters standing off the fascia (no real brand anywhere).
  - A folding-arm awning: cassette, a fabric canopy with thickness, a front bar, a valance and the arms.
  - On the terrace: hollow concrete planters along the block line with shrubs and white flowering clumps (the street
    tree kit's leaf clusters), cafe tables with the kit's moulded-shell chairs, round kit planters at the shop doors.
- Every shop's whole envelope (terrace, awning and roof) is checked with city_clear.Clearance before it is built and
  claimed after, so no piece of it stands outside what was checked. Every height is a downward trace.
- Instanced: one actor per part and mesh across the whole city. No browns: pale stone, white, greys, graphite and
  polished metal, glass, warm light and greens.
- Reuses assets on main: the floor 9 props (FurnitureHQ/bsl_floor9), street_life.py's paver, planter concrete, table
  top, round planter and leaf clusters. A missing one is logged and that piece is skipped (or gets a plain material).

Run in the live editor (PC session only):
    py "Scripts/fix_city_shops_towers.py"     (after the move over city_shops.py: py "Scripts/city_shops.py")
Log: fix_city_shops_towers.txt next to this script (city_shops.txt once moved over).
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

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "cafx_"
FOLDER = "City/Shops"
NO_SHOP_BLOCKS = ("B-N1", "B-S1")   # job 340: city_enterable's walk-in towers and forecourts own these whole lots
ASSETS = "/Game/City/Shops"
MESHES = ASSETS + "/Meshes"
CYL = "/Engine/BasicShapes/Cylinder"
LIFE = "/Game/City/StreetLife"                  # street_life.py's kit (on main)
F9 = "/Game/FurnitureHQ/bsl_floor9"             # the floor 9 props (on main)

D0 = 330.0                       # shopfront line (outer face of the end walls), this far in from the block line
DEPTHS = (450.0, 520.0)          # pavilion depth from the shopfront line to the back face
LENGTHS = (1900.0, 1700.0, 1500.0, 1300.0, 1100.0, 900.0)
SLOTS = (0.50, 0.30, 0.70)       # where on a face to try, as a fraction of its length (mid-stretch first)
PER_FACE = 2
DOOR_KEEP = 700.0                # 7 m either side of a doorway (14 m band)
PLAZA_GAP = 200.0                # keep 2 m off job 25's plaza squares
CORNER_KEEP = 3600.0             # with no plaza in the level: keep off the largest square job 25 can make
CLEAR_H = 400.0                  # envelope height above the terrace (fascia top 382)
WALL = 30.0                      # end wall thickness (dark core, 2.5 cm stone cladding over it)
ROOF_Z = 300.0                   # top of the walls and glazing head; fascia 300..382, roof 300..372

CAFE_NAMES = ["MIRAVEL COFFEE", "CORVA", "OSTEN BAKERY", "PALE HOUR", "WREN AND SALT", "KELDA CAFE",
              "TWELVE STONES", "BRISA", "FIG AND FENNEL", "DUNE COFFEE", "CINDER AND OAT", "TALL GRASS", "ANSEL CAFE",
              "ROWAN BAKERY"]
SHOP_NAMES = ["VELLORA", "HALDEN", "TESSEL", "AURIVE", "MONOLITH BOOKS", "SEVEN WELLS", "ORRIN", "OSSIA",
              "LINNEA FLOWERS", "QUARRY", "TALLOW AND WICK", "NORDA", "SILT", "LOOM AND LINE", "GRANARY"]

L = []
placed = {}


def log(msg):
    L.append(str(msg))
    print(str(msg))


def count(key, n=1):
    placed[key] = placed.get(key, 0) + n


def xform(x, y, z, yaw=0.0, pitch=0.0, sx=1.0, sy=None, sz=None, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_meshes = {}


def load_mesh(path):
    """The static mesh asset at path, loaded once. Raises when it is missing, so the run stops before it builds."""
    if path not in _meshes:
        sm = unreal.load_asset(path)
        if sm is None:
            raise RuntimeError(f"could not load mesh {path}")
        _meshes[path] = sm
    return _meshes[path]


def ism_actor(label, sm, mat_list, transforms, shadow=True):
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)             # labelled first: a failure below still leaves a cafx_ actor to clean up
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
    for i, m_ in enumerate(mat_list):
        if m_ is not None:
            comp.set_material(i, m_)
    comp.set_editor_property("cast_shadow", bool(shadow))
    # root must match the static ISM, or PIE aborts the attach
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            unreal.MaterialEditingLibrary.set_base_material_usage(
                _m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


# ------------------------------------------------------------------ chamfered box meshes
FLIP = True                      # triangle winding of generated meshes (street_life.py's convention)
CBOX = {}                        # key -> (mesh, (sx, sy, sz, e))


def chamfer_box_data(sx, sy, sz, e):
    """A box sx x sy x sz centred on the origin with every edge chamfered by e (street_life.py's recipe): 6 faces,
    12 edge strips and 8 corner triangles, each with its own vertices so the edges stay hard and catch the light."""
    a, b, c = sx / 2.0, sy / 2.0, sz / 2.0
    A, B, C = a - e, b - e, c - e
    verts, uvs, tris = [], [], []

    def quad(ps):
        i = len(verts)
        verts.extend(ps)
        uvs.extend([(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)])
        tris.extend([(i, i + 1, i + 2), (i, i + 2, i + 3)])

    for s in (-1.0, 1.0):
        quad([(s * a, -B, -C), (s * a, B, -C), (s * a, B, C), (s * a, -B, C)])
        quad([(-A, s * b, -C), (A, s * b, -C), (A, s * b, C), (-A, s * b, C)])
        quad([(-A, -B, s * c), (A, -B, s * c), (A, B, s * c), (-A, B, s * c)])
    for s1 in (-1.0, 1.0):
        for s2 in (-1.0, 1.0):
            quad([(s1 * a, s2 * B, -C), (s1 * A, s2 * b, -C), (s1 * A, s2 * b, C), (s1 * a, s2 * B, C)])
            quad([(s1 * a, -B, s2 * C), (s1 * A, -B, s2 * c), (s1 * A, B, s2 * c), (s1 * a, B, s2 * C)])
            quad([(-A, s1 * b, s2 * C), (-A, s1 * B, s2 * c), (A, s1 * B, s2 * c), (A, s1 * b, s2 * C)])
    for s1 in (-1.0, 1.0):
        for s2 in (-1.0, 1.0):
            for s3 in (-1.0, 1.0):
                i = len(verts)
                verts.extend([(s1 * a, s2 * B, s3 * C), (s1 * A, s2 * b, s3 * C), (s1 * A, s2 * B, s3 * c)])
                uvs.extend([(0.0, 0.0), (1.0, 0.0), (0.0, 1.0)])
                tris.append((i, i + 1, i + 2))
    return verts, uvs, tris


def build_mesh(name, verts, uvs, tris):
    """A static mesh asset MESHES/name from raw triangles (street_life.py's build_mesh), every triangle turned to face
    away from the box centre."""
    path = f"{MESHES}/{name}"
    sm = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if sm is None:
        sm = tools.create_asset(name, MESHES, unreal.StaticMesh, None)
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
        pa, pb, pc = verts[a], verts[b], verts[c]
        u = (pb[0] - pa[0], pb[1] - pa[1], pb[2] - pa[2])
        v = (pc[0] - pa[0], pc[1] - pa[1], pc[2] - pa[2])
        nrm = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
        cen = ((pa[0] + pb[0] + pc[0]) / 3.0, (pa[1] + pb[1] + pc[1]) / 3.0, (pa[2] + pb[2] + pc[2]) / 3.0)
        if nrm[0] * cen[0] + nrm[1] * cen[1] + nrm[2] * cen[2] < 0.0:
            b, c = c, b
        d.create_triangle(pg, [vi[a], vi[c], vi[b]] if FLIP else [vi[a], vi[b], vi[c]])
    sm.build_from_static_mesh_descriptions([d], False, False)
    if len(sm.static_materials) < 1:         # one slot, or Map Check warns 'More overridden materials'
        sm.add_material(unreal.load_asset("/Engine/EngineMaterials/DefaultMaterial"))
    return sm


def cbox_mesh(sx, sy, sz, e):
    """(key, mesh) of a chamfered box at its real size, built once per size (sizes to 0.1 mm)."""
    e = min(e, 0.3 * min(sx, sy, sz))
    key = "cb_%d_%d_%d_%d" % tuple(int(round(v * 100.0)) for v in (sx, sy, sz, e))
    if key not in CBOX:
        verts, uvs, tris = chamfer_box_data(sx, sy, sz, e)
        CBOX[key] = (build_mesh("SM_CAF_" + key, verts, uvs, tris), (sx, sy, sz, e))
    return key, CBOX[key][0]


class Batch:
    """Instances queued by part key and mesh: one ISM actor per (part, mesh) at flush."""

    def __init__(self):
        self.q = {}

    def _add(self, key, mkey, mesh, mats, t, shadow=True):
        e = self.q.setdefault((key, mkey), [mesh, mats, [], shadow])
        if e[1] != mats:
            raise ValueError(f"part {key} mixes materials")
        e[2].append(t)

    def box(self, key, mat, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0, e=1.0, shadow=True):
        """A chamfered box centred on (x, y, z), sx along its own x (yaw, then pitch, then roll)."""
        if sx < 0.05 or sy < 0.05 or sz < 0.05:
            return
        mk, mesh = cbox_mesh(sx, sy, sz, e)
        self._add(key, mk, mesh, [mat], xform(x, y, z, yaw, pitch, 1.0, 1.0, 1.0, roll), shadow)

    def cyl(self, key, mat, x, y, z0, z1, r, shadow=True):
        h = abs(z1 - z0)
        if h < 0.01:
            return
        t = xform(x, y, (z0 + z1) / 2.0, 0.0, 0.0, r / 50.0, r / 50.0, h / 100.0)
        self._add(key, "cyl", load_mesh(CYL), [mat], t, shadow)

    def raw(self, key, mkey, mesh, mats, t, shadow=True):
        self._add(key, mkey, mesh, mats, t, shadow)

    def flush(self):
        n = 0
        seen = {}
        for (key, mkey) in sorted(self.q):
            mesh, mats, ts, shadow = self.q[(key, mkey)]
            seen[key] = seen.get(key, 0) + 1                # one actor per mesh: shelf, shelf_2, shelf_3 ...
            ism_actor(key if seen[key] == 1 else f"{key}_{seen[key]}", mesh, mats, ts, shadow)
            n += len(ts)
        k = len(self.q)
        self.q = {}
        log(f"instanced {n} pieces in {k} actors ({len(CBOX)} chamfered box meshes)")
        return n


# ------------------------------------------------------------------ materials
def make_mat(name, rgb, rough=0.5, metal=0.0, emit=None):
    """Makes (or rebuilds) /Game/City/Shops/<name>; emit is an emissive multiplier."""
    path = f"{ASSETS}/{name}"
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


def glass_mat(name):
    """See-through shop glazing (the city_enterable lobby_glass recipe, a little clearer): two-sided translucent,
    clearer face-on and more opaque at grazing angles, so the warm lit interior reads from the street."""
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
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
    c.set_editor_property("constant", unreal.LinearColor(0.045, 0.06, 0.065, 1.0))
    mel.connect_material_property(c, "", MP.MP_BASE_COLOR)
    fr = mel.create_material_expression(m, unreal.MaterialExpressionFresnel, -700, 300)
    fr.set_editor_property("exponent", 3.0)
    lo = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -700, 450)
    lo.set_editor_property("r", 0.18)                                  # opacity face-on
    hi = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -700, 520)
    hi.set_editor_property("r", 0.85)                                  # opacity at grazing angles
    lerp = mel.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, -450, 400)
    mel.connect_material_expressions(lo, "", lerp, "A")
    mel.connect_material_expressions(hi, "", lerp, "B")
    mel.connect_material_expressions(fr, "", lerp, "Alpha")
    mel.connect_material_property(lerp, "", MP.MP_OPACITY)
    for val, prop, y in ((0.02, MP.MP_ROUGHNESS, 200), (0.30, MP.MP_METALLIC, 300), (1.0, MP.MP_SPECULAR, 100)):
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -450, y)
        k.set_editor_property("r", val)
        mel.connect_material_property(k, "", prop)
    mel.recompile_material(m)
    return m


def reuse(path, fallback, what):
    """An asset already on main, or the fallback (made now) when it is missing."""
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        a = unreal.load_asset(path)
        if a is not None:
            return a
    log(f"  note: {path} is missing: {what} uses a plain material")
    return fallback()


def build_materials():
    M = {
        "stone": make_mat("M_CAF_Stone", (0.74, 0.74, 0.72), 0.60),              # pale honed stone cladding
        "granite": make_mat("M_CAF_Granite", (0.10, 0.10, 0.11), 0.35),          # dark kick plates
        "core": make_mat("M_CAF_Core", (0.10, 0.10, 0.105), 0.90),               # wall cores, seen in the joints
        "plaster": make_mat("M_CAF_Plaster", (0.86, 0.86, 0.85), 0.85),
        "floor": make_mat("M_CAF_FloorStone", (0.78, 0.78, 0.77), 0.18),         # polished interior floor
        "roof": make_mat("M_CAF_Roof", (0.16, 0.16, 0.17), 0.90),
        "metal": make_mat("M_CAF_Graphite", (0.050, 0.052, 0.056), 0.35, 0.90),  # fascia, mullions, cassette
        "alu": make_mat("M_CAF_Aluminium", (0.60, 0.61, 0.62), 0.30, 1.0),
        "steel": make_mat("M_CAF_Steel", (0.70, 0.71, 0.72), 0.10, 1.0),         # polished handles, chrome
        "black": make_mat("M_CAF_Black", (0.015, 0.015, 0.017), 0.50, 0.30),
        "white": make_mat("M_CAF_White", (0.88, 0.88, 0.87), 0.50),
        "tile": make_mat("M_CAF_TileCharcoal", (0.060, 0.060, 0.065), 0.25),
        "shell": make_mat("M_CAF_Shell", (0.64, 0.65, 0.66), 0.45),              # moulded chair shells
        "fabric_l": make_mat("M_CAF_FabricLight", (0.66, 0.67, 0.67), 0.85),
        "fabric_d": make_mat("M_CAF_FabricDark", (0.070, 0.072, 0.078), 0.85),
        "soil": make_mat("M_CAF_Soil", (0.028, 0.028, 0.029), 0.95),
        "goods_g": make_mat("M_CAF_GoodsGrey", (0.36, 0.37, 0.38), 0.55),
        "goods_s": make_mat("M_CAF_GoodsSage", (0.20, 0.27, 0.22), 0.60),
        "glass": glass_mat("M_CAF_Glass"),
        "glow": make_mat("M_CAF_Downlight", (1.00, 0.90, 0.72), 0.40, 0.0, emit=3.0),
        "strip": make_mat("M_CAF_LedStrip", (1.00, 0.86, 0.66), 0.40, 0.0, emit=4.0),
        "letter": make_mat("M_CAF_Letter", (0.95, 0.94, 0.90), 0.40, 0.0, emit=2.2),
        "menu": make_mat("M_CAF_MenuText", (0.92, 0.92, 0.88), 0.50, 0.0, emit=1.2),
    }
    M["field"] = reuse(f"{LIFE}/M_Lifex_PaverField", lambda: M["stone"], "the terrace paving")
    M["concrete"] = reuse(f"{LIFE}/M_Lifex_PlanterConcrete",
                          lambda: make_mat("M_CAF_Concrete", (0.56, 0.56, 0.56), 0.85), "the planters")
    M["tabletop"] = reuse(f"{LIFE}/M_Lifex_TableTop", lambda: M["black"], "the table tops")
    return M


# kit meshes: path, and which of our materials goes in each slot (by the slot name's start)
KIT = {
    "chair": (f"{F9}/SM_f9_side_chair", {"grey": "shell", "black": "black"}),
    "stool": (f"{F9}/SM_f9_stool_back", {"black": "black"}),
    "espresso": (f"{F9}/SM_f9_espresso", {"steel": "alu", "black": "black", "chrome": "steel"}),
    "pastry": (f"{F9}/SM_f9_pastry_case", {"grey": "alu", "steel": "steel", "glass": "glass", "black": "black",
                                           "white": "white"}),
    "pendant": (f"{F9}/SM_f9_cylinder", {"black": "black", "glow": "glow"}),
    "round_planter": (f"{LIFE}/SM_Lifex_RoundPlanter", {"": "concrete"}),
}
LEAVES = {"leafA": f"{LIFE}/SM_Lifex_LeafA", "leafB": f"{LIFE}/SM_Lifex_LeafB",
          "shrub_a": f"{LIFE}/MI_Lifex_Leaf_shrub_a", "shrub_c": f"{LIFE}/MI_Lifex_Leaf_shrub_c",
          "bloomw": f"{LIFE}/MI_Lifex_Leaf_bloomw"}


def load_kit(M):
    """{name: (mesh, [material per slot])} for the kit meshes on main; a missing one is left out (and logged)."""
    kit = {}
    for k, (path, slots) in KIT.items():
        sm = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
        if sm is None:
            log(f"  note: {path} is missing: no {k} this run")
            continue
        mats = []
        for sm_mat in sm.static_materials:
            n = str(sm_mat.material_slot_name).lower()
            key = next((slots[s] for s in slots if s and n.startswith(s)), slots.get(""))
            if key is None:
                log(f"  note: {path}: slot {n} keeps its own material")
            mats.append(M[key] if key else sm_mat.material_interface)
        kit[k] = (sm, mats)
    leaves = {}
    for k, p in LEAVES.items():
        a = unreal.load_asset(p) if unreal.EditorAssetLibrary.does_asset_exist(p) else None
        if a is None:
            log(f"  note: {p} is missing: no shrubs this run")
            leaves = None
            break
        leaves[k] = a
    kit["leaves"] = leaves
    return kit


# ------------------------------------------------------------------ lettering
# A geometric sans in strokes on a 4 x 6 grid, corners cut at 45 degrees; each stroke is a lit chamfered bar.
GLYPHS = {
    "A": [[(0, 0), (2, 6), (4, 0)], [(0.8, 2.4), (3.2, 2.4)]],
    "B": [[(0, 0), (0, 6), (3.2, 6), (3.8, 5.4), (3.8, 3.6), (3.2, 3), (0, 3)], [(3.2, 3), (4, 2.4), (4, 0.6), (3.4, 0),
                                                                              (0, 0)]],
    "C": [[(4, 6), (0.6, 6), (0, 5.4), (0, 0.6), (0.6, 0), (4, 0)]],
    "D": [[(0, 0), (0, 6), (3, 6), (4, 5), (4, 1), (3, 0), (0, 0)]],
    "E": [[(4, 6), (0, 6), (0, 0), (4, 0)], [(0, 3), (3, 3)]],
    "F": [[(4, 6), (0, 6), (0, 0)], [(0, 3), (3, 3)]],
    "G": [[(4, 5.4), (3.4, 6), (0.6, 6), (0, 5.4), (0, 0.6), (0.6, 0), (3.4, 0), (4, 0.6), (4, 2.6), (2.2, 2.6)]],
    "H": [[(0, 0), (0, 6)], [(4, 0), (4, 6)], [(0, 3), (4, 3)]],
    "I": [[(2, 0), (2, 6)], [(1, 6), (3, 6)], [(1, 0), (3, 0)]],
    "J": [[(4, 6), (4, 0.6), (3.4, 0), (0.6, 0), (0, 0.6), (0, 1.6)]],
    "K": [[(0, 0), (0, 6)], [(4, 6), (0, 2.4)], [(1.35, 3.6), (4, 0)]],
    "L": [[(0, 6), (0, 0), (4, 0)]],
    "M": [[(0, 0), (0, 6), (2, 3), (4, 6), (4, 0)]],
    "N": [[(0, 0), (0, 6), (4, 0), (4, 6)]],
    "O": [[(0.6, 0), (0, 0.6), (0, 5.4), (0.6, 6), (3.4, 6), (4, 5.4), (4, 0.6), (3.4, 0), (0.6, 0)]],
    "P": [[(0, 0), (0, 6), (3.4, 6), (4, 5.4), (4, 3.6), (3.4, 3), (0, 3)]],
    "Q": [[(0.6, 0), (0, 0.6), (0, 5.4), (0.6, 6), (3.4, 6), (4, 5.4), (4, 0.6), (3.4, 0), (0.6, 0)],
          [(2.6, 1.6), (4, 0)]],
    "R": [[(0, 0), (0, 6), (3.4, 6), (4, 5.4), (4, 3.6), (3.4, 3), (0, 3)], [(2, 3), (4, 0)]],
    "S": [[(4, 5.4), (3.4, 6), (0.6, 6), (0, 5.4), (0, 3.6), (0.6, 3), (3.4, 3), (4, 2.4), (4, 0.6), (3.4, 0),
           (0.6, 0), (0, 0.6)]],
    "T": [[(0, 6), (4, 6)], [(2, 6), (2, 0)]],
    "U": [[(0, 6), (0, 0.6), (0.6, 0), (3.4, 0), (4, 0.6), (4, 6)]],
    "V": [[(0, 6), (2, 0), (4, 6)]],
    "W": [[(0, 6), (1, 0), (2, 4), (3, 0), (4, 6)]],
    "X": [[(0, 0), (4, 6)], [(0, 6), (4, 0)]],
    "Y": [[(0, 6), (2, 3), (4, 6)], [(2, 3), (2, 0)]],
    "Z": [[(0, 6), (4, 6), (0, 0), (4, 0)]],
}
ADV, SPACE = 5.6, 3.4            # letter advance and word space, grid units
LETTER_HS = (26.0, 22.0, 18.0)   # letter heights tried, cm


def text_width(name, unit):
    w = 0.0
    for ch in name:
        w += SPACE if ch == " " else ADV
    return (w - (ADV - 4.0)) * unit


def lettering(b, M, name, cx, cy, cz, yaw_out, unit, back):
    """Lit letters centred on (cx, cy, cz), standing off a wall whose outer normal is yaw_out, their backs `back` cm
    in front of it. Read left to right by someone facing the wall. Every stroke of a letter stands a little further
    out than the one before, so no two strokes share a face plane where they cross, and each stroke runs 0.35 cm short
    of the far side of the stroke it meets, so its end never lies in that stroke's side face."""
    yr = math.radians(yaw_out - 90.0)                 # the reader's right
    yo = math.radians(yaw_out)
    rx, ry = math.cos(yr), math.sin(yr)
    ox, oy = math.cos(yo), math.sin(yo)
    w = 0.55 * unit                                   # stroke width
    dep = 3.0                                         # letter depth
    u0 = -text_width(name, unit) / 2.0
    n = 0
    for ch in name:
        if ch == " ":
            u0 += SPACE * unit
            continue
        k = 0
        for line in GLYPHS.get(ch, []):
            for (x0, y0), (x1, y1) in zip(line[:-1], line[1:]):
                du, dv = (x1 - x0) * unit, (y1 - y0) * unit
                ln = math.hypot(du, dv)
                mu, mv = u0 + (x0 + x1) / 2.0 * unit, ((y0 + y1) / 2.0 - 3.0) * unit
                out = back + 0.3 * k + dep / 2.0
                x = cx + rx * mu + ox * out
                y = cy + ry * mu + oy * out
                b.box("letter", M["letter"], x, y, cz + mv, ln + w - 0.7, dep, w, yaw_out - 90.0,
                      math.degrees(math.atan2(dv, du)), e=0.4, shadow=False)
                k += 1
                n += 1
        u0 += ADV * unit
    return n


# ------------------------------------------------------------------ faces
class Face:
    """A block face: a runs along it from its low corner, d runs inward from the block line."""
    YAW_A = {"E": 90.0, "W": 90.0, "N": 0.0, "S": 0.0}
    YAW_OUT = {"E": 0.0, "W": 180.0, "N": 90.0, "S": -90.0}

    def __init__(self, block, side):
        self.block, self.side = block, side
        self.x0, self.x1, self.y0, self.y1 = CP.block(block)
        self.L = (self.y1 - self.y0) if side in ("E", "W") else (self.x1 - self.x0)
        self.yaw_a, self.yaw_out = self.YAW_A[side], self.YAW_OUT[side]

    def pt(self, a, d):
        if self.side == "E":
            return (self.x1 - d, self.y0 + a)
        if self.side == "W":
            return (self.x0 + d, self.y0 + a)
        if self.side == "N":
            return (self.x0 + a, self.y1 - d)
        return (self.x0 + a, self.y0 + d)

    def rect(self, a0, a1, d0, d1):
        p0, p1 = self.pt(a0, d0), self.pt(a1, d1)
        return (min(p0[0], p1[0]), max(p0[0], p1[0]), min(p0[1], p1[1]), max(p0[1], p1[1]))


def facing_toward(block, target=(-4430.0, 0.0)):
    x0, x1, y0, y1 = CP.block(block)
    dx, dy = target[0] - (x0 + x1) / 2.0, target[1] - (y0 + y1) / 2.0
    if abs(dx) >= abs(dy):
        return "E" if dx > 0 else "W"
    return "N" if dy > 0 else "S"


def door_bands(block, face):
    """(along_centre, half_keep) of every doorway on this face we must leave clear. None means skip the face."""
    z = CP.ZONE.get(block)
    bands = []
    if block in CP.REAL_BUILDINGS:
        rb = CP.REAL_BUILDINGS[block]
        if rb["kind"] == "retail":
            return None                      # a ring of walk-in shops already: no pavilion in front of it
        f = rb.get("facing") or facing_toward(block)
        if f == face.side:
            bands.append((face.L / 2.0, DOOR_KEEP))
        return bands
    if z == "paseo":
        if face.side in ("N", "S"):
            bands.append((face.L / 2.0, DOOR_KEEP))
    elif z == "landmark":
        if face.side == "S":
            bands.append((face.L / 2.0, DOOR_KEEP + 200.0))
    # No "enterable" band any more: B-N1 and B-S1 never reach here, run() skips them whole (job 340).
    return bands


def plaza_squares(actors):
    """Plan rectangles of job 25's plaza paving and kerbs (plzx_pave_* instances) already in the level."""
    rects = []
    for a in actors:
        lab = a.get_actor_label()
        if not (lab.startswith("plzx_pave_field") or lab.startswith("plzx_pave_kerb")):
            continue
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            for i in range(c.get_instance_count()):
                t = c.get_instance_transform(i, True)
                hx, hy = abs(t.scale3d.x) * 50.0, abs(t.scale3d.y) * 50.0     # world-aligned engine cubes
                rects.append((t.translation.x - hx, t.translation.x + hx, t.translation.y - hy, t.translation.y + hy))
    return rects


# ------------------------------------------------------------------ plants
def clump(b, kit, rng, lk, x, y, z, s, sz):
    """A leaf-card clump (about 100 cm * s across) of the street-tree kit: low shrubs and flowering accents."""
    lv = kit["leaves"]
    ab = "leafA" if rng.random() < 0.5 else "leafB"
    b.raw(f"leaf_{lk}_{ab[-1]}", ab, lv[ab], [lv[lk]],
          xform(x, y, z, rng.uniform(0, 360), rng.uniform(-14, 14), s, s * rng.uniform(0.9, 1.1), sz,
                roll=rng.uniform(-14, 14)), shadow=False)
    count("shrubs")


def kit_put(b, kit, k, x, y, z, yaw, part=None):
    if k not in kit:
        return False
    sm, mats = kit[k]
    b.raw(part or k, k, sm, mats, xform(x, y, z, yaw))
    count(k)
    return True


# ------------------------------------------------------------------ the pavilion
def shop(face, ac, ln, clear, b, M, kit, rng, cafe, name):
    a0, a1 = ac - ln / 2.0, ac + ln / 2.0
    depth = DEPTHS[0] if rng.random() < 0.5 else DEPTHS[1]
    D1 = D0 + depth
    gx, gy = face.pt(ac, D1 * 0.55)
    g = clear.ground(gx, gy)
    if g is None or g > CP.G + 500.0:
        return None
    # the terrace meets the sidewalk: stand on the higher of the lot and the sidewalk (lowest of three traces on the
    # sidewalk, so a bench or planter there doesn't raise it)
    sides = [clear.ground(*face.pt(u, -120.0)) for u in (a0, ac, a1)]
    sides = [v for v in sides if v is not None and abs(v - g) < 60.0]
    base = max([g] + ([min(sides)] if sides else []))
    low = min([g] + sides) - 6.0                      # footings go this deep
    r = face.rect(a0 - 30.0, a1 + 30.0, 0.0, D1 + 20.0)
    if not clear.is_clear(r[0], r[1], r[2], r[3], base + 5.0, base + CLEAR_H, margin=45.0,
                          what=f"shop {face.block} {face.side} at {ac:.0f}"):
        return None
    clear.claim(r[0], r[1], r[2], r[3], low - 50.0, base + CLEAR_H)

    def box(key, mat, u0, u1, d0, d1, z0, z1, e=1.0, shadow=True):
        """A chamfered box between a u0..u1, d d0..d1 and z0..z1 (cm above base)."""
        x, y = face.pt((u0 + u1) / 2.0, (d0 + d1) / 2.0)
        b.box(key, mat, x, y, base + (z0 + z1) / 2.0, abs(u1 - u0), abs(d1 - d0), abs(z1 - z0), face.yaw_a,
              e=e, shadow=shadow)

    def cyl(key, mat, u, d, z0, z1, rr, shadow=True):
        x, y = face.pt(u, d)
        b.cyl(key, mat, x, y, base + z0, base + z1, rr, shadow)

    def put(k, u, d, z, yaw, part=None):
        x, y = face.pt(u, d)
        return kit_put(b, kit, k, x, y, base + z, yaw, part)

    out = face.yaw_out                                # +X of a kit prop faces the street at this yaw
    A0, A1 = a0 + WALL, a1 - WALL                     # glazing between the end walls
    lowz = low - base

    # ---- terrace and plinth
    box("terrace", M["field"], a0 - 20.0, a1 + 20.0, 10.0, D0 - 36.0, lowz + 3.0, 4.0, e=0.5, shadow=False)
    box("plinth", M["stone"], a0 - 20.0, a1 + 20.0, D0 - 36.0, D1 + 15.0, lowz, 16.0, e=1.0)

    # ---- end walls: a dark core, pale stone panels with 1 cm joints on the street face and the outer side
    for s, ae in ((-1.0, a0), (1.0, a1)):
        ci0, ci1 = sorted((ae - s * 2.0, ae - s * WALL))
        box("wall_core", M["core"], ci0, ci1, D0 + 2.0, D1 - 0.5, 16.5, ROOF_Z - 0.5)
        rows = ((16.0, 110.5), (111.5, 205.5), (206.5, ROOF_Z))
        for z0, z1 in rows:
            box("clad_front", M["stone"], min(ae, ae - s * (WALL - 1.0)), max(ae, ae - s * (WALL - 1.0)), D0, D0 + 2.5,
                z0, z1,
                e=0.6)
            n = max(1, int(math.ceil((D1 - D0 - 2.5) / 120.0)))
            pw = (D1 - D0 - 2.5 - (n - 1)) / n
            for k in range(n):
                d0 = D0 + 2.5 + k * (pw + 1.0)
                box("clad_side", M["stone"], min(ae, ae - s * 2.5), max(ae, ae - s * 2.5), d0, d0 + pw, z0, z1,
                    e=0.6)
        fi0, fi1 = sorted((ae - s * (WALL - 0.5), ae - s * (WALL + 2.0)))   # white interior finish
        box("int_wall", M["plaster"], fi0, fi1, D0 + 30.0, D1 - 27.0, 18.0, 288.0, e=0.3)
    # ---- back wall, roof, fascia, ceiling
    box("back_core", M["core"], A0, A1, D1 - 25.0, D1, 16.0, ROOF_Z)
    box("back_tile" if cafe else "back_plaster", M["tile"] if cafe else M["plaster"], A0 + 0.5, A1 - 0.5, D1 - 27.0,
        D1 - 24.5,
        18.0, 288.0, e=0.3)
    box("roof", M["roof"], a0, a1, D0 + 32.0, D1, ROOF_Z, 372.0)
    box("fascia", M["metal"], a0 - 8.0, a1 + 8.0, D0 - 10.0, D0 + 32.0, ROOF_Z, 382.0, e=1.5)
    box("ceiling", M["plaster"], A0, A1, D0 + 30.0, D1 - 25.0, 288.0, ROOF_Z, e=0.3)
    box("floor", M["floor"], A0, A1, D0 + 30.0, D1 - 25.0, 16.0, 18.0, e=0.3)

    # ---- the recessed shopfront: kick plate, head channel, mullions, transoms, glass, the door
    box("kick", M["granite"], A0, A1, D0 + 12.0, D0 + 30.0, 16.0, 34.0, e=0.6)
    box("head", M["metal"], A0, A1, D0 + 12.0, D0 + 30.0, 286.0, ROOF_Z, e=0.6)
    nb = max(3, int(round((A1 - A0) / 150.0)))
    bw = (A1 - A0) / nb
    door = nb // 2 if cafe else 1
    edges = [A0 + bw * i for i in range(nb + 1)]
    for i, u in enumerate(edges):
        u0, u1 = (u, u + 6.0) if i == 0 else ((u - 6.0, u) if i == nb else (u - 3.0, u + 3.0))
        box("mullion", M["metal"], u0, u1, D0 + 12.0, D0 + 30.0, 34.0, 286.0, e=0.5)
    for i in range(nb):
        g0 = edges[i] + (6.0 if i == 0 else 3.0)
        g1 = edges[i + 1] - (6.0 if i == nb - 1 else 3.0)
        box("transom", M["metal"], g0, g1, D0 + 14.0, D0 + 28.0, 236.0, 242.0, e=0.5)
        box("glass", M["glass"], g0 - 1.0, g1 + 1.0, D0 + 20.4, D0 + 21.6, 242.0, 286.5, e=0.2, shadow=False)
        if i != door:
            box("glass", M["glass"], g0 - 1.0, g1 + 1.0, D0 + 20.4, D0 + 21.6, 33.5, 236.0, e=0.2, shadow=False)
            continue
        u0, u1 = g0 + 1.5, g1 - 1.5                    # the door leaf, 1.5 cm clear of the mullions
        box("door_rail", M["metal"], u0, u1, D0 + 19.0, D0 + 23.0, 35.0, 45.0, e=0.5)
        box("door_rail", M["metal"], u0, u1, D0 + 19.0, D0 + 23.0, 228.0, 235.0, e=0.5)
        box("glass", M["glass"], u0 + 0.5, u1 - 0.5, D0 + 20.4, D0 + 21.6, 45.0, 228.0, e=0.2, shadow=False)
        hu = u1 - 14.0                                 # the pull handle, outside, on standoffs
        cyl("handle", M["steel"], hu, D0 + 12.0, 85.0, 205.0, 1.6)
        for zz in (95.0, 195.0):
            box("handle_stub", M["steel"], hu - 1.0, hu + 1.0, D0 + 12.0, D0 + 20.4, zz - 1.0, zz + 1.0, e=0.3)
        box("threshold", M["steel"], u0, u1, D0, D0 + 12.0, 16.0, 16.6, e=0.2)
    a_door = (edges[door] + edges[door + 1]) / 2.0

    # ---- inside: downlights; cafe or shop fit-out
    di0, di1 = D0 + 30.0, D1 - 27.0                   # interior, glass line to back finish
    for dd in (di0 + (di1 - di0) * 0.3, di0 + (di1 - di0) * 0.7):
        nl = max(2, int((A1 - A0) / 120.0))
        for k in range(nl):
            cyl("downlight", M["glow"], A0 + (A1 - A0) * (k + 0.5) / nl, dd, 287.5, 288.0, 7.0, shadow=False)
    if cafe:
        cafe_inside(box, put, M, A0, A1, di0, di1, a_door, out)
    else:
        shop_inside(box, rng, M, A0, A1, di0, di1, a_door)

    # ---- the name in lit letters on the fascia (centred over the shopfront, clear of the awning cassette)
    for hl in LETTER_HS:
        unit = hl / 6.0
        if text_width(name, unit) <= (a1 - a0) - 120.0:
            x, y = face.pt(ac, D0 - 10.0)
            lettering(b, M, name, x, y, base + 344.0, out, unit, 1.0)
            count("signs")
            break
    else:
        log(f"  {name}: too long for a {ln / 100:.0f} m fascia, no letters")

    # ---- the awning (every cafe, half the shops)
    if cafe or rng.random() < 0.5:
        light = rng.random() < 0.5
        awning(box, b, face, M, base, a0 + 8.0, a1 - 8.0, a0, a1, M["fabric_l"] if light else M["fabric_d"],
               "light" if light else "dark")

    # ---- the terrace: planters along the block line with a way in at the door, then tables or door planters
    planters(box, b, face, M, kit, rng, base, a0 - 10.0, a1 + 10.0, a_door)
    if cafe:
        tables(cyl, put, M, kit, a0, a1, a_door, face.yaw_a)
    else:
        for s in (-1.0, 1.0):
            u = a_door + s * 150.0
            if put("round_planter", u, 200.0, 4.0, 0.0) and kit.get("leaves"):
                x, y = face.pt(u, 200.0)
                for _ in range(3):
                    clump(b, kit, rng, "shrub_a", x + rng.uniform(-18, 18), y + rng.uniform(-18, 18),
                          base + 4.0 + 58.0, 0.5, 0.42)
                clump(b, kit, rng, "bloomw", x, y, base + 4.0 + 70.0, 0.32, 0.26)
    count("cafes" if cafe else "shops")
    return (a0, a1)


def cafe_inside(box, put, M, A0, A1, di0, di1, a_door, out):
    """A counter along the back with the espresso machine and pastry case, can pendants, menu boards on the tile
    wall, and a window bar with stools facing the street."""
    lc = min(420.0, 0.5 * (A1 - A0))
    ca0 = A0 + 40.0
    ca1 = ca0 + lc
    dc0, dc1 = di1 - 150.0, di1 - 90.0               # 60 cm counter, a 90 cm barista aisle behind it
    box("counter", M["granite"], ca0, ca1, dc0, dc1, 18.0, 102.0, e=0.6)
    box("counter_top", M["white"], ca0 - 4.0, ca1 + 4.0, dc0 - 4.0, dc1, 102.0, 106.0, e=0.6)
    box("counter_led", M["strip"], ca0 + 4.0, ca1 - 4.0, dc0 - 0.8, dc0 + 0.5, 96.0, 98.0, e=0.2, shadow=False)
    # the machine's group heads (+X) face the barista; its body back sits on the customer edge, the portafilter
    # handles reach over the barista's edge
    put("espresso", ca0 + lc * 0.35, dc1 - 32.0, 106.0, out + 180.0)
    put("pastry", ca1 + 60.0, (dc0 + dc1) / 2.0, 18.0, out)
    for f in (0.2, 0.5, 0.8):
        put("pendant", ca0 + lc * f, dc0 + 10.0, 288.0, 0.0)
    for k in range(3):                                # menu boards with lines of lit text
        mu = ca0 + lc * (k + 0.5) / 3.0
        box("menu_board", M["black"], mu - 45.0, mu + 45.0, di1 - 3.0, di1 - 0.5, 190.0, 250.0, e=0.4)
        for j in range(5):
            w = (0.4, 0.55, 0.7)[(k + j) % 3] * 80.0
            box("menu_text", M["menu"], mu - 38.0, mu - 38.0 + w, di1 - 3.4, di1 - 3.0, 236.0 - j * 10.0,
                238.5 - j * 10.0, e=0.1, shadow=False)
    # window bar: two white stone ledges either side of the door, on slim black brackets, kit stools behind
    for s0, s1 in ((A0 + 20.0, a_door - 90.0), (a_door + 90.0, A1 - 20.0)):
        if s1 - s0 < 90.0:
            continue
        box("ledge", M["white"], s0, s1, di0 + 2.0, di0 + 34.0, 104.0, 108.0, e=0.6)
        nbk = max(2, int((s1 - s0) / 150.0) + 1)
        for k in range(nbk):
            u = s0 + 10.0 + (s1 - s0 - 20.0) * k / (nbk - 1)
            box("ledge_bracket", M["black"], u - 1.5, u + 1.5, di0 + 4.0, di0 + 30.0, 18.0, 104.0, e=0.3)
        ns = int((s1 - s0) / 70.0)
        for k in range(ns):
            put("stool", s0 + 35.0 + k * 70.0, di0 + 64.0, 18.0, out)       # facing the glass


def shop_inside(box, rng, M, A0, A1, di0, di1, a_door):
    """Lit white shelving on the back wall with goods, display plinths and a cash desk."""
    goods = (("goods_white", M["white"]), ("goods_grey", M["goods_g"]), ("goods_black", M["black"]),
             ("goods_sage", M["goods_s"]))
    s0, s1 = A0 + 30.0, A1 - 30.0
    nbay = max(2, int((s1 - s0) / 110.0))
    bwid = (s1 - s0) / nbay
    for i in range(nbay + 1):
        u = s0 + i * bwid
        box("shelf_fin", M["white"], u - 1.25, u + 1.25, di1 - 35.0, di1, 18.0, 250.0, e=0.3)
    for i in range(nbay):
        u0, u1 = s0 + i * bwid + 1.25, s0 + (i + 1) * bwid - 1.25
        for zs in (60.0, 110.0, 160.0, 210.0):
            box("shelf", M["white"], u0, u1, di1 - 35.0, di1, zs - 2.0, zs, e=0.3)
            box("shelf_led", M["strip"], u0 + 2.0, u1 - 2.0, di1 - 34.0, di1 - 31.0, zs - 2.6, zs - 2.0, e=0.1,
                shadow=False)
            u = u0 + rng.uniform(4.0, 12.0)
            while True:
                w = rng.choice((14.0, 18.0, 24.0))
                if u + w > u1 - 4.0:
                    break
                h = rng.choice((16.0, 22.0, 30.0))
                box(*rng.choice(goods), u, u + w, di1 - 28.0, di1 - 6.0, zs, zs + h, e=0.5)
                u += w + rng.choice((4.0, 7.0, 11.0))
    # display plinths in the middle of the floor, off the door path, with a few objects on top
    dm = (di0 + di1 - 35.0) / 2.0
    for (u, wd, hh) in ((A0 + (A1 - A0) * 0.30, 120.0, 80.0), (A0 + (A1 - A0) * 0.70, 70.0, 95.0)):
        if abs(u - a_door) < wd / 2.0 + 70.0:
            u += (wd / 2.0 + 90.0) * (1.0 if u >= a_door else -1.0)
        if u - wd / 2.0 < A0 + 20.0 or u + wd / 2.0 > A1 - 20.0:
            continue
        box("plinth_display", M["white"], u - wd / 2.0, u + wd / 2.0, dm - 35.0, dm + 35.0, 18.0, 18.0 + hh, e=1.5)
        for k in range(2 if wd < 100.0 else 3):
            ou = u - wd / 2.0 + wd * (k + 0.5) / (2 if wd < 100.0 else 3)
            h = rng.choice((12.0, 20.0, 28.0))
            box(*rng.choice(goods), ou - 7.0, ou + 7.0, dm - 9.0, dm + 9.0, 18.0 + hh, 18.0 + hh + h, e=0.5)
    # cash desk at the far end from the door
    cu = A1 - 100.0 if a_door < (A0 + A1) / 2.0 else A0 + 100.0
    box("cash_desk", M["white"], cu - 60.0, cu + 60.0, di0 + 150.0, di0 + 205.0, 18.0, 98.0, e=1.0)
    box("cash_top", M["black"], cu - 62.0, cu + 62.0, di0 + 148.0, di0 + 207.0, 98.0, 102.0, e=0.6)


def awning(box, b, face, M, base, u0, u1, a0, a1, fabric, tone):
    """A folding-arm awning across the shopfront (u0..u1, over the end walls): cassette under the fascia, a fabric
    canopy (2 cm) pitched 14 degrees, an aluminium front bar with a 22 cm valance, and two arms from the end walls."""
    box("aw_cassette", M["metal"], u0, u1, D0 - 32.0, D0 - 10.5, 300.5, 322.0, e=0.8)
    th, lp = math.radians(14.0), 220.0
    hd, hz = D0 - 30.0, 303.0                         # hinge, at the cassette's front bottom
    ed, ez = hd - lp * math.cos(th), hz - lp * math.sin(th)
    x, y = face.pt((u0 + u1) / 2.0, (hd + ed) / 2.0)
    b.box("aw_canopy_" + tone, fabric, x, y, base + (hz + ez) / 2.0 - 2.0, lp, u1 - u0 - 1.0, 2.0, face.yaw_out, -14.0,
          e=0.4)                                      # 0.5 cm in from the cassette and bar ends
    box("aw_bar", M["alu"], u0, u1, ed - 4.0, ed + 4.0, ez - 11.0, ez - 1.0, e=0.8)
    box("aw_valance_" + tone, fabric, u0 + 1.0, u1 - 1.0, ed - 4.6, ed - 3.6, ez - 33.0, ez - 10.5, e=0.3)
    for ua in (a0 + 15.0, a1 - 15.0):                 # arms from the end walls' street faces to the bar ends
        p0 = (D0 + 0.5, 262.0)                         # 2 cm into the stone cladding
        p1 = (ed + 2.0, ez - 6.0)                      # into the front bar
        dd, dz = p1[0] - p0[0], p1[1] - p0[1]
        ln = math.hypot(dd, dz)
        x, y = face.pt(ua, (p0[0] + p1[0]) / 2.0)
        b.box("aw_arm", M["alu"], x, y, base + (p0[1] + p1[1]) / 2.0, ln, 3.0, 3.0, face.yaw_out,
              math.degrees(math.atan2(dz, abs(dd))), e=0.5)
    count("awnings")


def planters(box, b, face, M, kit, rng, base, u0, u1, a_door):
    """Hollow concrete planters (8 cm walls, 54 cm tall) along the block line, 12 cm apart, with a 1.7 m way in at the
    door; soil 12 cm under the rim, low shrubs and a few white flowering clumps."""
    runs = [(u0, a_door - 85.0), (a_door + 85.0, u1)]
    for s0, s1 in runs:
        span = s1 - s0
        if span < 100.0:
            continue
        n = max(1, int(math.ceil((span + 12.0) / 252.0)))
        pw = (span - 12.0 * (n - 1)) / n
        for k in range(n):
            p0 = s0 + k * (pw + 12.0)
            p1 = p0 + pw
            d0, d1, wt = 15.0, 75.0, 8.0
            box("planter", M["concrete"], p0, p1, d0, d0 + wt, 3.5, 58.0, e=1.0)
            box("planter", M["concrete"], p0, p1, d1 - wt, d1, 3.5, 58.0, e=1.0)
            box("planter", M["concrete"], p0, p0 + wt, d0 + wt, d1 - wt, 3.5, 58.0, e=1.0)
            box("planter", M["concrete"], p1 - wt, p1, d0 + wt, d1 - wt, 3.5, 58.0, e=1.0)
            box("planter_soil", M["soil"], p0 + wt - 0.5, p1 - wt + 0.5, d0 + wt - 0.5, d1 - wt + 0.5, 6.0, 46.0,
                e=0.2, shadow=False)
            count("planters")
            if not kit.get("leaves"):
                continue
            ns = max(2, int(pw / 46.0))
            for j in range(ns):
                x, y = face.pt(p0 + pw * (j + 0.5) / ns + rng.uniform(-5, 5), (d0 + d1) / 2.0 + rng.uniform(-3, 3))
                s = rng.uniform(0.36, 0.44)
                clump(b, kit, rng, "shrub_a" if rng.random() < 0.75 else "shrub_c", x, y,
                      base + 46.0 + rng.uniform(10.0, 15.0), s, s * rng.uniform(0.7, 0.85))
            for _ in range(max(1, ns // 3)):
                x, y = face.pt(rng.uniform(p0 + 20.0, p1 - 20.0), (d0 + d1) / 2.0)
                s = rng.uniform(0.28, 0.34)
                clump(b, kit, rng, "bloomw", x, y, base + 46.0 + rng.uniform(22.0, 27.0), s, s * 0.8)


def tables(cyl, put, M, kit, a0, a1, a_door, yaw_a):
    """Round cafe tables on the terrace between the planters and the plinth, each with two of the kit's moulded-shell
    chairs facing it, kept off the way in."""
    dt = 185.0
    u = a0 + 90.0
    while u <= a1 - 90.0:
        if abs(u - a_door) < 85.0 + 90.0:
            u += 30.0
            continue
        cyl("table_base", M["black"], u, dt, 4.0, 6.0, 22.0)
        cyl("table_column", M["black"], u, dt, 6.0, 72.0, 3.0)
        cyl("table_top", M["tabletop"], u, dt, 72.0, 75.0, 36.0)
        if "chair" in kit:
            put("chair", u - 58.0, dt, 4.0, yaw_a)          # +X faces the table
            put("chair", u + 58.0, dt, 4.0, yaw_a + 180.0)
        count("tables")
        u += 185.0


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    load_mesh(CYL)                                    # before anything is destroyed: a missing engine mesh stops here
    actors = list(ea.get_all_level_actors())
    gone = [a for a in actors if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors")
    squares = plaza_squares([a for a in actors if a not in gone])
    log(f"job 25 plaza paving in the level: {len(squares)} pieces"
        + ("" if squares else f" (none yet: keeping {CORNER_KEEP / 100:.0f} m off every corner)"))

    clear = CC.Clearance(own_prefix=P, log=log)
    M = build_materials()
    kit = load_kit(M)
    b = Batch()
    names = {"cafe": 0, "shop": 0}

    log(f"job 340: building nothing on {' and '.join(NO_SHOP_BLOCKS)} (city_enterable's walk-in towers own those lots)")
    for block in CP.blocks():
        if block in NO_SHOP_BLOCKS:
            log(f"skip {block}: no shops on an enterable-tower lot (job 340)")
            continue
        if CP.ZONE.get(block) == "growth":
            log(f"skip {block}: growth block, job 30")
            continue
        for side in ("E", "W", "N", "S"):
            if block.startswith("A-") and side == "E":
                log(f"skip {block} E: the Paseo frontage is jobs 18-19")
                continue
            face = Face(block, side)
            bands = door_bands(block, face)
            if bands is None:
                log(f"skip {block} {side}: a retail arcade already, no pavilion in front")
                continue
            rng = random.Random(CP.seed(block) + sum(ord(c) for c in side))
            made = []
            for frac in SLOTS:
                if len(made) >= PER_FACE:
                    break
                ac = face.L * frac
                for ln in LENGTHS:
                    a0, a1 = ac - ln / 2.0, ac + ln / 2.0
                    if a0 < 300.0 or a1 > face.L - 300.0:
                        continue
                    if not squares and (a0 < CORNER_KEEP or a1 > face.L - CORNER_KEEP):
                        continue
                    if any(a0 < e1 + 500.0 and e0 < a1 + 500.0 for (e0, e1) in made):
                        continue
                    if any(a0 < c + half and c - half < a1 for (c, half) in bands):
                        continue
                    r = face.rect(a0 - 30.0, a1 + 30.0, 0.0, D0 + DEPTHS[-1] + 20.0)
                    hit = next((q for q in squares if r[0] < q[1] + PLAZA_GAP and q[0] - PLAZA_GAP < r[1]
                                and r[2] < q[3] + PLAZA_GAP and q[2] - PLAZA_GAP < r[3]), None)
                    if hit is not None:
                        continue
                    cafe = rng.random() < 0.55
                    pool = CAFE_NAMES if cafe else SHOP_NAMES
                    key = "cafe" if cafe else "shop"
                    name = pool[names[key] % len(pool)]       # walk the pool: no repeat until it is used up
                    got = shop(face, ac, ln, clear, b, M, kit, rng, cafe, name)
                    if got is not None:
                        names[key] += 1
                        made.append(got)
                        log(f"{key} {block} {side}: {name}, {ln / 100:.0f} m at {ac / 100:.1f} m")
                        break

    b.flush()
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
