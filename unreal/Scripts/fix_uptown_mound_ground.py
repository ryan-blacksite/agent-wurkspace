"""fix_uptown_mound_ground (SWARM.md job 1134): dress the Uptown mound as a hill park.

Ryan's request, word for word (SWARM.md row 1134):
    "Uptown (high). Where: the same mound, x -56000..-28000, y 22000..50000.
     Wrong: the whole hill is bare brown dirt in the middle of the city, with
     cars parked on the dirt and loose paving slabs. Do: dress it as a hill
     park without changing the landscape: grass terraces held by low stone
     walls, stair paths from each surrounding street to the top, gravel drives
     under the parked cars, shrubs, palms and trees, and one hilltop lounge
     terrace with a bar and city view near (-38000, 36000). Done: from
     (-68000, 36000, 10000) looking +x the mound reads green and terraced with
     paths, and no bare dirt band wider than 5 m remains. Add-only, own prefix
     (RULES.md): never delete, move, hide or edit another job's actors or
     materials; check each spot with `city_clear` and stand pieces on
     `clear.ground()`."

What it builds (label prefix fumgx_, folder City/Fix/Uptown/MoundGround; own
flat materials only, created in /Game/City/Fix/Uptown/MoundGround; engine
Cube/Cylinder/Sphere shapes only; additions only, destroys only its own
fumgx_* actors first), everywhere inside x -56000..-28000, y 22000..50000 and
stood on traced ground:

1. Draped grass ground cover on a 5 m grid over the whole mound rect: every
   cell gets a thick grass slab whose top sits over the highest traced ground
   corner of that cell, so no bare dirt band wider than a cell (5 m) remains.
   Cells on the park's path grid get pale stone paving instead, and cells
   touched by a parked-car box (found by scanning the clearance boxes for
   vehicle actors) get gravel, so the cars stand on gravel drives.
2. Grass terraces held by low stone walls: wherever neighbouring grass cells
   step down by more than 42 cm, a stone retaining-wall run with a pale
   coping cap is built along the shared cell edge (buried 130 cm into the
   lower terrace), following the contour steps of the mound itself.
3. Stair paths from each surrounding street to the top: stone-paved axial
   paths along y = 35750 (west street to east street) and x = -37750 (south
   street to north street), with individual stone treads and low side edging
   following the traced ground, plus secondary cross paths. The axial paths
   meet the hilltop lounge terrace.
4. Planting on the grass terraces, clear-checked and stood on the terrace
   tops: leafy trees (leaning trunks, limbs, ellipsoid crowns), palms
   (curved segmented trunks, drooping frond ellipsoids) and shrubs, plus a
   few stone boulders on the steepest cells. Spots blocked by buildings or
   other tall actors are skipped and logged.
5. One hilltop lounge terrace near (-38000, 36000) (first clear candidate of
   five nearby offsets): a stone-founded deck with a bar under a pergola
   (counter, stools, lit back shelves with bottles), lounge sofas, a dining
   set, a fire pit, planter shrubs and palms, festoon poles, a lit
   "MOUND LOUNGE" sign facing west, glass view rail to the east (the city
   view), stone parapets with entrance gaps where the four stair paths
   arrive, and warm point lights with no shadows.

Ground-cover cells are the one deliberate exception to a plain is_clear():
a thin slab laid over traced ground passes under vehicles and vegetation
standing on the mound (the finished state: cars end up on gravel, trees on
grass), following the cl_dt_axis_end.py precedent; any other tall obstacle
(buildings, walls, lamps) still blocks the cell and it is skipped/logged.

Run in the live editor (PC session only):
    py "Scripts/fix_uptown_mound_ground.py"
Log: fix_uptown_mound_ground.txt next to this script. Safe to re-run.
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

P = "fumgx_"
FOLDER = "City/Fix/Uptown/MoundGround"
ASSETS = "/Game/City/Fix/Uptown/MoundGround"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

# ------------------------------------------------------------------ the mound
X0, X1 = -56000.0, -28000.0
Y0, Y1 = 22000.0, 50000.0
CELL = 500.0                      # 5 m cover grid: nothing wider stays bare
NX = int(round((X1 - X0) / CELL))  # 56
NY = int(round((Y1 - Y0) / CELL))  # 56

AY = 35750.0                      # E-W axial stair path axis (row of cell centres)
AX = -37750.0                     # N-S axial stair path axis (column of cell centres)
CROSS_Y = (28750.0, 43250.0, 32250.0, 39250.0)   # E-W cross paths
CROSS_X = (-53250.0, -49250.0, -33250.0, -29250.0)  # N-S cross paths

LOUNGE_X, LOUNGE_Y = -38000.0, 36000.0
LOUNGE_HW, LOUNGE_HD = 1200.0, 900.0

WALL_DROP = 42.0                  # terrace step over this gets a stone wall
VEHICLE_PREFIXES = ("trafx_", "vehx_", "carx_", "busx_", "bay_cars", "cl216x_")
VEHICLE_WORDS = ("car", "veh", "traf", "bus", "taxi")

L = []
rng = random.Random(1134)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()


def log(msg):
    L.append(str(msg))


# ------------------------------------------------------------------ materials
def make_mat(name, rgb, rough=0.8, metal=0.0, emit=None):
    """One of this job's own flat materials, in its own folder; rebuilt on re-run."""
    path = "%s/%s" % (ASSETS, name)
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError("could not create material %s" % path)
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        log("  note: %s used_with_instanced_static_meshes not set (%s)" % (name, e))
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


MAT_SPECS = {
    "grass": ("M_Fumgx_Grass", (0.075, 0.30, 0.065), 0.95, 0.0, None),
    "grass_light": ("M_Fumgx_GrassLight", (0.135, 0.38, 0.085), 0.95, 0.0, None),
    "grass_deep": ("M_Fumgx_GrassDeep", (0.045, 0.215, 0.045), 0.95, 0.0, None),
    "stone_wall": ("M_Fumgx_StoneWall", (0.42, 0.405, 0.37), 0.85, 0.0, None),
    "coping": ("M_Fumgx_Coping", (0.62, 0.60, 0.55), 0.70, 0.0, None),
    "gravel": ("M_Fumgx_Gravel", (0.52, 0.47, 0.39), 1.0, 0.0, None),
    "path": ("M_Fumgx_PathStone", (0.60, 0.58, 0.52), 0.75, 0.0, None),
    "step": ("M_Fumgx_StepStone", (0.50, 0.485, 0.44), 0.75, 0.0, None),
    "deck": ("M_Fumgx_DeckStone", (0.68, 0.66, 0.60), 0.60, 0.0, None),
    "deck_dark": ("M_Fumgx_DeckDark", (0.19, 0.19, 0.20), 0.45, 0.2, None),
    "bark": ("M_Fumgx_Bark", (0.24, 0.175, 0.115), 0.95, 0.0, None),
    "leaf_a": ("M_Fumgx_LeafA", (0.055, 0.26, 0.055), 0.90, 0.0, None),
    "leaf_b": ("M_Fumgx_LeafB", (0.10, 0.34, 0.075), 0.90, 0.0, None),
    "frond": ("M_Fumgx_Frond", (0.16, 0.42, 0.11), 0.90, 0.0, None),
    "soil": ("M_Fumgx_Soil", (0.13, 0.085, 0.05), 1.0, 0.0, None),
    "black_metal": ("M_Fumgx_BlackMetal", (0.030, 0.030, 0.035), 0.40, 0.85, None),
    "steel": ("M_Fumgx_Steel", (0.56, 0.56, 0.57), 0.32, 1.0, None),
    "cream": ("M_Fumgx_Cream", (0.78, 0.74, 0.64), 0.85, 0.0, None),
    "slate": ("M_Fumgx_Slate", (0.10, 0.14, 0.22), 0.85, 0.0, None),
    "brass": ("M_Fumgx_Brass", (0.52, 0.40, 0.18), 0.35, 1.0, None),
    "glow": ("M_Fumgx_GlowWarm", (1.0, 0.62, 0.28), 0.40, 0.0, 3.0),
    "glass": ("M_Fumgx_GlassPale", (0.42, 0.60, 0.63), 0.12, 0.10, None),
}
M = {}


def build_materials():
    for key, (name, rgb, rough, metal, emit) in MAT_SPECS.items():
        M[key] = make_mat(name, rgb, rough, metal, emit)
    log("materials: %d own materials in %s" % (len(M), ASSETS))


# ------------------------------------------------------------------ instancing
def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z),
                            unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, sm_path, mat, transforms, shadow=True):
    """One actor carrying every instance of one engine mesh and one own material."""
    sm = unreal.load_asset(sm_path)
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for _m in comp.get_materials():
        if _m is not None:
            base = _m.get_base_material()
            if base is not None and base.get_path_name() not in _flagged:
                _flagged.add(base.get_path_name())
                try:
                    mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
                except Exception as e:  # noqa: BLE001
                    log("  note: ISM usage not flagged on %s (%s)" % (base.get_name(), e))
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """Queues instances by (part, mesh, material); flush() makes one ISM actor per queue."""

    def __init__(self):
        self.q = {}
        self.counts = {}

    def _put(self, label, mesh, matkey, t, shadow):
        self.q.setdefault((label, mesh, matkey, bool(shadow)), []).append(t)

    def box(self, label, matkey, x, y, zc, sx, sy, sz, yaw=0.0, pitch=0.0, shadow=True):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, matkey,
                  xform(x, y, zc, yaw, sx / 100.0, sy / 100.0, sz / 100.0, pitch=pitch), shadow)

    def ell(self, label, matkey, x, y, zc, rx, ry, rz, yaw=0.0, pitch=0.0, shadow=True):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, matkey,
                  xform(x, y, zc, yaw, rx / 50.0, ry / 50.0, rz / 50.0, pitch=pitch), shadow)

    def cyl(self, label, matkey, x, y, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        if min(length, r) < 0.3:
            return
        self._put(label, CYL, matkey,
                  xform(x, y, zc, yaw, r / 50.0, r / 50.0, length / 100.0, pitch=pitch, roll=roll), shadow)

    def seg(self, label, matkey, p0, p1, r, shadow=True):
        """A z-up cylinder stretched from p0 to p1 (trunks, limbs, wires)."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1.0:
            return
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self._put(label, CYL, matkey,
                  xform((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2,
                        yaw, r / 50.0, r / 50.0, ln / 100.0, pitch=pitch), shadow)

    def flush(self):
        n = 0
        for (label, mesh, matkey, shadow), ts in sorted(self.q.items()):
            ism_actor("%s_%s_%s" % (label, matkey, mesh.rsplit("/", 1)[-1]), mesh, M[matkey], ts, shadow)
            self.counts[label] = self.counts.get(label, 0) + len(ts)
            n += len(ts)
        k = len(self.q)
        self.q = {}
        log("instanced %d pieces in %d actors" % (n, k))
        return k, n


bt = Batch()


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign; skipped (logged) when the city's text material is absent."""
    mat_path = "/Game/City/Storefronts/M_SF_Text"
    if not unreal.EditorAssetLibrary.does_asset_exist(mat_path):
        log("sign text skipped: %s not present" % mat_path)
        return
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
        c.set_editor_property("text_material", unreal.load_asset(mat_path))
    except Exception as e:  # noqa: BLE001
        log("  note: sign material not set for %s (%s)" % (label, e))
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Signs")


def light_now(label, x, y, z, intensity, radius):
    """A small warm point light, no shadows (Map Check)."""
    a = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=255, g=205, b=150, a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Lights")


# ------------------------------------------------------------------ helpers
def is_vehicle_label(label):
    low = label.lower()
    if label.startswith(VEHICLE_PREFIXES):
        return True
    return any(w in low for w in VEHICLE_WORDS)


def cell_centre(ix, iy):
    return X0 + (ix + 0.5) * CELL, Y0 + (iy + 0.5) * CELL


def on_path_axis(cx, cy):
    if abs(cx - AX) < 1.0 or abs(cy - AY) < 1.0:
        return True
    if any(abs(cy - v) < 1.0 for v in CROSS_Y):
        return True
    return any(abs(cx - v) < 1.0 for v in CROSS_X)


# ------------------------------------------------------------------ small builders (Batch only)
def build_shrub_at(x, y, base, key="shrub"):
    bt.ell("soil", "soil", x, y, base - 6.0, rng.uniform(85.0, 125.0),
           rng.uniform(85.0, 125.0), 28.0, rng.uniform(0, 180), shadow=False)
    for _ in range(rng.randint(3, 4)):
        mat = rng.choice(("leaf_a", "leaf_b", "leaf_b"))
        bt.ell(key, mat, x + rng.uniform(-65.0, 65.0), y + rng.uniform(-65.0, 65.0),
               base + rng.uniform(55.0, 135.0), rng.uniform(65.0, 115.0),
               rng.uniform(65.0, 115.0), rng.uniform(50.0, 85.0), rng.uniform(0, 180))


def build_tree_at(x, y, base):
    h = rng.uniform(380.0, 540.0)
    lean_a = math.radians(rng.uniform(0.0, 360.0))
    lean = rng.uniform(0.0, 35.0)
    tx = x + math.cos(lean_a) * lean
    ty = y + math.sin(lean_a) * lean
    bt.seg("trunk", "bark", (x, y, base - 25.0), (tx, ty, base + h), rng.uniform(24.0, 33.0))
    tops = [(tx, ty, base + h + 30.0)]
    for _ in range(rng.randint(3, 4)):
        a = math.radians(rng.uniform(0.0, 360.0))
        lh = base + h * rng.uniform(0.5, 0.8)
        ll = rng.uniform(120.0, 185.0)
        ex, ey = tx + math.cos(a) * ll, ty + math.sin(a) * ll
        ez = lh + rng.uniform(50.0, 120.0)
        bt.seg("limb", "bark", (tx, ty, lh), (ex, ey, ez), rng.uniform(9.0, 13.0))
        tops.append((ex, ey, ez))
    for (cx, cy, cz) in tops:
        for _ in range(2):
            mat = rng.choice(("leaf_a", "leaf_b"))
            r = rng.uniform(115.0, 175.0)
            bt.ell("canopy", mat, cx + rng.uniform(-45.0, 45.0), cy + rng.uniform(-45.0, 45.0),
                   cz + rng.uniform(-20.0, 70.0), r, r * rng.uniform(0.8, 1.0),
                   r * rng.uniform(0.65, 0.9), rng.uniform(0, 180))
    bt.ell("soil", "soil", x, y, base - 6.0, 130.0, 130.0, 26.0, rng.uniform(0, 180), shadow=False)


def build_palm_at(x, y, base):
    """Curved segmented trunk with a crown of drooping frond ellipsoids."""
    h = rng.uniform(520.0, 700.0)
    a = math.radians(rng.uniform(0.0, 360.0))
    bend = rng.uniform(40.0, 110.0)
    p0 = (x, y, base - 20.0)
    p1 = (x + math.cos(a) * bend * 0.3, y + math.sin(a) * bend * 0.3, base + h * 0.45)
    p2 = (x + math.cos(a) * bend, y + math.sin(a) * bend, base + h)
    bt.seg("palm_trunk", "bark", p0, p1, rng.uniform(20.0, 26.0))
    bt.seg("palm_trunk", "bark", p1, p2, rng.uniform(15.0, 20.0))
    cx, cy, cz = p2
    n = 9
    for i in range(n):
        ang = math.radians(i * 360.0 / n + rng.uniform(-12.0, 12.0))
        fx = cx + math.cos(ang) * rng.uniform(150.0, 190.0)
        fy = cy + math.sin(ang) * rng.uniform(150.0, 190.0)
        bt.ell("frond", rng.choice(("frond", "leaf_b")), fx, fy, cz + rng.uniform(-30.0, 45.0),
               rng.uniform(165.0, 210.0), rng.uniform(24.0, 34.0), rng.uniform(13.0, 20.0),
               yaw=math.degrees(ang), pitch=-32.0)
    bt.ell("palm_nuts", "soil", cx, cy, cz - 18.0, 34.0, 34.0, 30.0, shadow=False)


# ------------------------------------------------------------------ lounge furniture
def pergola(cx, cy, dz, w, d, tag):
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            bt.box(tag + "_post", "black_metal", cx + sx * w / 2.0, cy + sy * d / 2.0,
                   dz + 140.0, 14.0, 14.0, 280.0)
    bt.box(tag + "_beam", "black_metal", cx, cy + d / 2.0, dz + 288.0, w + 20.0, 12.0, 16.0)
    bt.box(tag + "_beam", "black_metal", cx, cy - d / 2.0, dz + 288.0, w + 20.0, 12.0, 16.0)
    bt.box(tag + "_beam", "black_metal", cx - w / 2.0, cy, dz + 288.0, 12.0, d, 16.0)
    bt.box(tag + "_beam", "black_metal", cx + w / 2.0, cy, dz + 288.0, 12.0, d, 16.0)
    x = cx - w / 2.0
    while x <= cx + w / 2.0:
        bt.box(tag + "_slat", "black_metal", x + 4.5, cy, dz + 300.0, 9.0, d + 20.0, 8.0)
        x += 42.0
    bt.box(tag + "_strip", "glow", cx, cy + d / 2.0, dz + 276.0, w - 60.0, 6.0, 7.0, shadow=False)


def sofa(cx, cy, dz, facing):
    """Two-seat sofa; facing 'E'/'W'/'N'/'S' is the way a sitter looks."""
    if facing in ("E", "W"):
        s = 1.0 if facing == "E" else -1.0
        bt.box("sofa_frame", "black_metal", cx, cy, dz + 19.0, 80.0, 210.0, 38.0)
        bt.box("sofa_back", "black_metal", cx - s * 37.0, cy, dz + 62.0, 14.0, 210.0, 48.0)
        bt.box("sofa_seat", "cream", cx + s * 2.0, cy, dz + 46.0, 70.0, 196.0, 16.0)
        for sy in (-1.0, 1.0):
            bt.box("sofa_arm", "black_metal", cx, cy + sy * 101.0, dz + 50.0, 80.0, 12.0, 24.0)
    else:
        s = 1.0 if facing == "N" else -1.0
        bt.box("sofa_frame", "black_metal", cx, cy, dz + 19.0, 210.0, 80.0, 38.0)
        bt.box("sofa_back", "black_metal", cx, cy - s * 37.0, dz + 62.0, 210.0, 14.0, 48.0)
        bt.box("sofa_seat", "cream", cx, cy + s * 2.0, dz + 46.0, 196.0, 70.0, 16.0)
        for sx in (-1.0, 1.0):
            bt.box("sofa_arm", "black_metal", cx + sx * 101.0, cy, dz + 50.0, 12.0, 80.0, 24.0)


def dining_set(cx, cy, dz):
    bt.cyl("dining_top", "deck", cx, cy, dz + 73.0, 6.0, 65.0)
    bt.cyl("dining_ped", "black_metal", cx, cy, dz + 35.0, 70.0, 7.0)
    bt.cyl("dining_foot", "black_metal", cx, cy, dz + 3.0, 6.0, 30.0)
    for (ox, oy, vert) in ((115.0, 0.0, False), (-115.0, 0.0, False), (0.0, 115.0, True), (0.0, -115.0, True)):
        if vert:
            bt.box("chair_seat", "cream", cx + ox, cy + oy, dz + 46.0, 46.0, 46.0, 8.0)
            bt.box("chair_back", "black_metal", cx + ox, cy + oy + (21.0 if oy > 0 else -21.0),
                   dz + 70.0, 46.0, 6.0, 48.0)
        else:
            bt.box("chair_seat", "cream", cx + ox, cy + oy, dz + 46.0, 46.0, 46.0, 8.0)
            bt.box("chair_back", "black_metal", cx + ox + (21.0 if ox > 0 else -21.0), cy + oy,
                   dz + 70.0, 6.0, 46.0, 48.0)


def planter(cx, cy, dz, big=True):
    r = 95.0 if big else 68.0
    bt.cyl("planter_pot", "stone_wall", cx, cy, dz + 27.0, 55.0, r)
    bt.cyl("planter_soil", "soil", cx, cy, dz + 53.0, 6.0, r - 9.0, shadow=False)
    bt.ell("planter_shrub", "leaf_b", cx, cy, dz + 105.0, r * 0.85, r * 0.85, 52.0)
    return dz + 56.0


# ------------------------------------------------------------------ main
def main():
    build_materials()

    gone = 0
    for a in list(eas.get_all_level_actors()):
        try:
            if a.get_actor_label().startswith(P):
                eas.destroy_actor(a)
                gone += 1
        except Exception:  # noqa: BLE001
            continue
    log("removed %d old %s* actors" % (gone, P))

    clear = CC.Clearance(own_prefix=P, log=log)

    def ground_at(x, y):
        try:
            return clear.ground(x, y)
        except Exception:  # noqa: BLE001
            return None

    # --- ground grid (57 x 57 traced points) --------------------------------
    gpts = {}
    for ix in range(NX + 1):
        for iy in range(NY + 1):
            gpts[(ix, iy)] = ground_at(X0 + ix * CELL, Y0 + iy * CELL)
    hits = sum(1 for z in gpts.values() if z is not None)
    log("ground samples: %d of %d hit" % (hits, len(gpts)))
    if hits == 0:
        log("no ground under the mound rect; nothing built")
        return

    def ground_bilinear(x, y):
        fx = min(max((x - X0) / CELL, 0.0), NX - 0.001)
        fy = min(max((y - Y0) / CELL, 0.0), NY - 0.001)
        ix, iy = int(math.floor(fx)), int(math.floor(fy))
        tx, ty = fx - ix, fy - iy
        vals = []
        for (dx, dy, w) in ((0, 0, (1 - tx) * (1 - ty)), (1, 0, tx * (1 - ty)),
                            (0, 1, (1 - tx) * ty), (1, 1, tx * ty)):
            z = gpts.get((ix + dx, iy + dy))
            if z is not None:
                vals.append((z, w))
        if not vals:
            # nearest known point
            best = None
            for (gx, gy), z in gpts.items():
                if z is None:
                    continue
                d = (gx - fx) ** 2 + (gy - fy) ** 2
                if best is None or d < best[0]:
                    best = (d, z)
            return None if best is None else best[1]
        tw = sum(w for _, w in vals)
        return sum(z * w for z, w in vals) / tw

    # --- vehicle boxes on the mound (gravel under the parked cars) ----------
    veh_mask = [[False] * NX for _ in range(NY)]
    nveh = 0
    try:
        boxes = [(b, lab) for (b, lab) in clear.boxes if b is not None]
    except Exception:  # noqa: BLE001
        boxes = []
    for (b, lab) in boxes:
        if not is_vehicle_label(lab):
            continue
        if b[1] - b[0] > 1600.0 or b[3] - b[2] > 1600.0:
            continue
        if b[1] < X0 or b[0] > X1 or b[3] < Y0 or b[2] > Y1:
            continue
        nveh += 1
        ix0 = int(math.floor((b[0] - 150.0 - X0) / CELL))
        ix1 = int(math.floor((b[1] + 150.0 - X0) / CELL))
        iy0 = int(math.floor((b[2] - 150.0 - Y0) / CELL))
        iy1 = int(math.floor((b[3] + 150.0 - Y0) / CELL))
        for ix in range(max(0, ix0), min(NX - 1, ix1) + 1):
            for iy in range(max(0, iy0), min(NY - 1, iy1) + 1):
                veh_mask[iy][ix] = True
    log("vehicle boxes overlapping the mound: %d; gravel cells touched: %d"
        % (nveh, sum(1 for row in veh_mask for v in row if v)))

    def soft_ok(x0, x1, y0, y1, z0, z1):
        """For thin ground-cover slabs: clear unless a tall non-vehicle,
        non-vegetation actor stands there (vehicles/vegetation end up on the
        new surface; buildings and walls still block). Returns (ok, label)."""
        try:
            hits_idx = list(clear._hits((min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1),
                                         min(z0, z1), max(z0, z1)), 0.0))
        except Exception:  # noqa: BLE001
            return False, "clearance query failed"
        for i in hits_idx:
            if clear.boxes[i][0] is None:
                continue
            lab = clear.boxes[i][1]
            if lab.startswith(P):
                continue
            if is_vehicle_label(lab) or CC.is_vegetation(lab):
                continue
            return False, lab
        return True, ""

    # --- hilltop lounge site: first clear of five near (-38000, 36000) -------
    lounge = None
    for (ox, oy) in ((0.0, 0.0), (-900.0, 0.0), (900.0, 0.0), (0.0, -900.0), (0.0, 900.0)):
        cx, cy = LOUNGE_X + ox, LOUNGE_Y + oy
        zs = []
        miss = 0
        for fx in (-1.0, -0.5, 0.0, 0.5, 1.0):
            for fy in (-1.0, 0.0, 1.0):
                z = ground_at(cx + fx * LOUNGE_HW, cy + fy * LOUNGE_HD)
                if z is None:
                    miss += 1
                else:
                    zs.append(z)
        if miss or not zs:
            log("lounge candidate (%.0f, %.0f): %d/15 samples no ground, skipped" % (cx, cy, miss))
            continue
        zlo = min(zs) - 260.0
        deck_z = max(zs) + 170.0
        if not clear.is_clear(cx - LOUNGE_HW - 60.0, cx + LOUNGE_HW + 60.0,
                              cy - LOUNGE_HD - 60.0, cy + LOUNGE_HD + 60.0,
                              zlo, deck_z + 430.0, what="lounge terrace"):
            continue
        lounge = (cx, cy, zlo, deck_z)
        log("lounge site chosen (%.0f, %.0f), ground %.0f..%.0f, deck top %.0f"
            % (cx, cy, min(zs), max(zs), deck_z))
        break
    if lounge is None:
        log("WARNING: no clear lounge site near (-38000, 36000); terrace skipped, mound still dressed")

    # --- cover grid: type and terrace top per cell --------------------------
    cell_top = {}
    cell_type = {}
    for iy in range(NY):
        for ix in range(NX):
            cx, cy = cell_centre(ix, iy)
            corners = [gpts[(ix, iy)], gpts[(ix + 1, iy)], gpts[(ix, iy + 1)], gpts[(ix + 1, iy + 1)]]
            known = [z for z in corners if z is not None]
            if not known:
                cell_type[(ix, iy)] = "none"
                continue
            cell_top[(ix, iy)] = max(known) + 12.0
            if lounge and abs(cx - lounge[0]) <= LOUNGE_HW and abs(cy - lounge[1]) <= LOUNGE_HD:
                cell_type[(ix, iy)] = "lounge"
            elif veh_mask[iy][ix]:
                cell_type[(ix, iy)] = "gravel"
            elif on_path_axis(cx, cy):
                cell_type[(ix, iy)] = "path"
            else:
                cell_type[(ix, iy)] = "grass"

    counts = {"grass": 0, "path": 0, "gravel": 0, "lounge_cells": 0, "none_cells": 0, "cover_skip": 0}
    skip_examples = []
    for iy in range(NY):
        for ix in range(NX):
            t = cell_type[(ix, iy)]
            if t in ("none", "lounge"):
                counts["none_cells" if t == "none" else "lounge_cells"] += 1
                continue
            cx, cy = cell_centre(ix, iy)
            top = cell_top[(ix, iy)]
            if t == "path":
                top += 6.0
                mat, key = "path", "path"
            elif t == "gravel":
                top += 4.0
                mat, key = "gravel", "gravel"
            else:
                h = (ix * 73856093 ^ iy * 19349663) % 100
                mat = "grass_light" if h < 16 else ("grass_deep" if h < 32 else "grass")
                key = "grass"
            ok, why = soft_ok(cx - CELL / 2, cx + CELL / 2, cy - CELL / 2, cy + CELL / 2,
                              top - 190.0, top)
            if not ok:
                counts["cover_skip"] += 1
                if len(skip_examples) < 12:
                    skip_examples.append("%s cell (%d,%d) blocked by %s" % (t, ix, iy, why))
                continue
            bt.box(key, mat, cx, cy, top - 95.0, CELL + 12.0, CELL + 12.0, 190.0, shadow=False)
            counts[t] += 1
    log("cover: %s" % counts)
    for s in skip_examples:
        log("  skip " + s)

    # --- stone terrace walls on grass-cell steps ----------------------------
    walls = wall_skip = 0
    for iy in range(NY):
        for ix in range(NX):
            if cell_type.get((ix, iy)) != "grass":
                continue
            top = cell_top[(ix, iy)]
            cx, cy = cell_centre(ix, iy)
            # east edge (wall runs along y at the shared edge x)
            if ix + 1 < NX and cell_type.get((ix + 1, iy)) == "grass":
                other = cell_top[(ix + 1, iy)]
                if abs(other - top) > WALL_DROP:
                    hi, lo = max(top, other), min(top, other)
                    ex = X0 + (ix + 1) * CELL
                    if clear.is_clear(ex - 45.0, ex + 45.0, cy - CELL / 2, cy + CELL / 2,
                                      lo - 130.0, hi + 45.0, margin=0.0):
                        bt.box("wall", "stone_wall", ex, cy, (lo - 130.0 + hi + 22.0) / 2.0,
                               48.0, CELL + 4.0, (hi + 22.0) - (lo - 130.0))
                        bt.box("coping", "coping", ex, cy, hi + 31.0, 72.0, CELL + 4.0, 18.0)
                        clear.claim(ex - 45.0, ex + 45.0, cy - CELL / 2, cy + CELL / 2,
                                    lo - 130.0, hi + 45.0)
                        walls += 1
                    else:
                        wall_skip += 1
            # north edge (wall runs along x at the shared edge y)
            if iy + 1 < NY and cell_type.get((ix, iy + 1)) == "grass":
                other = cell_top[(ix, iy + 1)]
                if abs(other - top) > WALL_DROP:
                    hi, lo = max(top, other), min(top, other)
                    ey = Y0 + (iy + 1) * CELL
                    if clear.is_clear(cx - CELL / 2, cx + CELL / 2, ey - 45.0, ey + 45.0,
                                      lo - 130.0, hi + 45.0, margin=0.0):
                        bt.box("wall", "stone_wall", cx, ey, (lo - 130.0 + hi + 22.0) / 2.0,
                               CELL + 4.0, 48.0, (hi + 22.0) - (lo - 130.0))
                        bt.box("coping", "coping", cx, ey, hi + 31.0, CELL + 4.0, 72.0, 18.0)
                        clear.claim(cx - CELL / 2, cx + CELL / 2, ey - 45.0, ey + 45.0,
                                    lo - 130.0, hi + 45.0)
                        walls += 1
                    else:
                        wall_skip += 1
    log("terrace walls: %d runs built, %d skipped (blocked)" % (walls, wall_skip))

    # --- stair treads on the four axial paths -------------------------------
    # gravel/lounge cells are left to their own paving; treads follow ground.
    def tread_level(x, y, half_along, half_across, along_x):
        pts = []
        for da in (-half_along, 0.0, half_along):
            for dc in (-half_across, 0.0, half_across):
                px, py = (x + da, y + dc) if along_x else (x + dc, y + da)
                z = ground_bilinear(px, py)
                if z is not None:
                    pts.append(z)
        if not pts:
            return None
        return max(pts) + 26.0

    def in_lounge(x, y, pad=0.0):
        return bool(lounge) and abs(x - lounge[0]) <= LOUNGE_HW + pad and abs(y - lounge[1]) <= LOUNGE_HD + pad

    def gravel_at(x, y):
        ix = int(math.floor((x - X0) / CELL))
        iy = int(math.floor((y - Y0) / CELL))
        if 0 <= ix < NX and 0 <= iy < NY:
            return veh_mask[iy][ix]
        return False

    treads = tread_skip = 0

    def stair_run(along_x, fixed, a0, a1):
        nonlocal treads, tread_skip
        step = 280.0
        s = a0 + step / 2.0
        while s < a1:
            x, y = (s, fixed) if along_x else (fixed, s)
            if in_lounge(x, y, pad=150.0) or gravel_at(x, y):
                s += step
                continue
            lvl = tread_level(x, y, 150.0, 260.0, along_x)
            if lvl is None:
                tread_skip += 1
                s += step
                continue
            ok, _why = soft_ok(x - (170.0 if along_x else 280.0), x + (170.0 if along_x else 280.0),
                               y - (280.0 if along_x else 170.0), y + (280.0 if along_x else 170.0),
                               lvl - 90.0, lvl + 2.0)
            if not ok:
                tread_skip += 1
                s += step
                continue
            if along_x:
                bt.box("step", "step", x, y, lvl - 25.0, 320.0, 520.0, 50.0, shadow=False)
                for sd in (-1.0, 1.0):
                    bt.box("stair_edge", "coping", x, y + sd * 285.0, lvl - 6.0, 320.0, 36.0, 96.0)
            else:
                bt.box("step", "step", x, y, lvl - 25.0, 520.0, 320.0, 50.0, shadow=False)
                for sd in (-1.0, 1.0):
                    bt.box("stair_edge", "coping", x + sd * 285.0, y, lvl - 6.0, 36.0, 320.0, 96.0)
            treads += 1
            s += step

    stair_run(True, AY, X0 + 200.0, X1 - 200.0)
    stair_run(False, AX, Y0 + 200.0, Y1 - 200.0)
    log("stair treads: %d built, %d skipped (lounge/gravel/blocked/no ground)" % (treads, tread_skip))

    # --- hilltop lounge terrace ---------------------------------------------
    lounge_built = 0
    if lounge:
        LX, LY, zlo, DZ = lounge

        def parapet_x(y_edge, xa, xb, tag):
            ln = xb - xa
            if ln < 20.0:
                return
            bt.box(tag, "stone_wall", (xa + xb) / 2.0, y_edge, DZ + 27.0, ln, 26.0, 55.0)
            bt.box(tag + "_cap", "coping", (xa + xb) / 2.0, y_edge, DZ + 62.0, ln, 40.0, 14.0)

        def parapet_y(x_edge, ya, yb, tag):
            ln = yb - ya
            if ln < 20.0:
                return
            bt.box(tag, "stone_wall", x_edge, (ya + yb) / 2.0, DZ + 27.0, 26.0, ln, 55.0)
            bt.box(tag + "_cap", "coping", x_edge, (ya + yb) / 2.0, DZ + 62.0, 40.0, ln, 14.0)

        def glass_y(x_edge, ya, yb, tag):
            ln = yb - ya
            if ln < 20.0:
                return
            bt.box(tag, "glass", x_edge, (ya + yb) / 2.0, DZ + 56.0, 6.0, ln, 88.0, shadow=False)
            bt.box(tag + "_rail", "steel", x_edge, (ya + yb) / 2.0, DZ + 106.0, 10.0, ln, 12.0)
            n = max(2, int(round(ln / 300.0)) + 1)
            for i in range(n):
                py = ya + ln * i / (n - 1)
                bt.box(tag + "_post", "steel", x_edge, py, DZ + 54.0, 8.0, 8.0, 108.0)

        # foundations and deck
        bt.box("lounge_found", "stone_wall", LX + LOUNGE_HW - 60.0, LY, (zlo + DZ - 6.0) / 2.0,
               120.0, 2 * LOUNGE_HD + 120.0, (DZ - 6.0) - zlo)
        bt.box("lounge_found", "stone_wall", LX - LOUNGE_HW + 60.0, LY, (zlo + DZ - 6.0) / 2.0,
               120.0, 2 * LOUNGE_HD + 120.0, (DZ - 6.0) - zlo)
        bt.box("lounge_found", "stone_wall", LX, LY + LOUNGE_HD - 60.0, (zlo + DZ - 6.0) / 2.0,
               2 * LOUNGE_HW + 120.0, 120.0, (DZ - 6.0) - zlo)
        bt.box("lounge_found", "stone_wall", LX, LY - LOUNGE_HD + 60.0, (zlo + DZ - 6.0) / 2.0,
               2 * LOUNGE_HW + 120.0, 120.0, (DZ - 6.0) - zlo)
        bt.box("lounge_deck", "deck", LX, LY, DZ - 20.0, 2 * LOUNGE_HW, 2 * LOUNGE_HD, 40.0)
        for sd in (-1.0, 1.0):
            bt.box("deck_border", "deck_dark", LX, LY + sd * (LOUNGE_HD - 20.0), DZ + 5.0,
                   2 * LOUNGE_HW, 40.0, 10.0, shadow=False)
            bt.box("deck_border", "deck_dark", LX + sd * (LOUNGE_HW - 20.0), LY, DZ + 5.0,
                   40.0, 2 * LOUNGE_HD - 80.0, 10.0, shadow=False)

        gap_e = AY - LY  # axial path offsets from the deck centre
        gap_n = AX - LX
        # west stone parapet (seen from the hero camera), east glass view rail
        parapet_y(LX - LOUNGE_HW + 13.0, LY - LOUNGE_HD + 13.0, LY + gap_e - 280.0, "par_w_s")
        parapet_y(LX - LOUNGE_HW + 13.0, LY + gap_e + 280.0, LY + LOUNGE_HD - 13.0, "par_w_n")
        glass_y(LX + LOUNGE_HW - 13.0, LY - LOUNGE_HD + 13.0, LY + gap_e - 280.0, "rail_e_s")
        glass_y(LX + LOUNGE_HW - 13.0, LY + gap_e + 280.0, LY + LOUNGE_HD - 13.0, "rail_e_n")
        # north / south parapets with gaps for the N-S stair
        parapet_x(LY + LOUNGE_HD - 13.0, LX - LOUNGE_HW + 13.0, LX + gap_n - 280.0, "par_n_w")
        parapet_x(LY + LOUNGE_HD - 13.0, LX + gap_n + 280.0, LX + LOUNGE_HW - 13.0, "par_n_e")
        parapet_x(LY - LOUNGE_HD + 13.0, LX - LOUNGE_HW + 13.0, LX + gap_n - 280.0, "par_s_w")
        parapet_x(LY - LOUNGE_HD + 13.0, LX + gap_n + 280.0, LX + LOUNGE_HW - 13.0, "par_s_e")
        # entrance piers with glow caps at the four gaps
        for (px, py) in ((LX - LOUNGE_HW + 13.0, LY + gap_e - 310.0), (LX - LOUNGE_HW + 13.0, LY + gap_e + 310.0),
                         (LX + LOUNGE_HW - 13.0, LY + gap_e - 310.0), (LX + LOUNGE_HW - 13.0, LY + gap_e + 310.0),
                         (LX + gap_n - 310.0, LY + LOUNGE_HD - 13.0), (LX + gap_n + 310.0, LY + LOUNGE_HD - 13.0),
                         (LX + gap_n - 310.0, LY - LOUNGE_HD + 13.0), (LX + gap_n + 310.0, LY - LOUNGE_HD + 13.0)):
            bt.box("gate_pier", "stone_wall", px, py, DZ + 95.0, 70.0, 70.0, 190.0)
            bt.box("gate_cap", "glow", px, py, DZ + 195.0, 76.0, 76.0, 12.0, shadow=False)

        # bar under a pergola at the west end
        bx, by = LX - 700.0, LY
        pergola(bx, by, DZ, 560.0, 640.0, "bar_pergola")
        bt.box("bar_counter", "black_metal", bx + 130.0, by, DZ + 52.0, 90.0, 460.0, 105.0)
        bt.box("bar_top", "deck", bx + 130.0, by, DZ + 108.0, 106.0, 476.0, 8.0)
        bt.box("bar_strip", "glow", bx + 178.0, by, DZ + 24.0, 4.0, 400.0, 6.0, shadow=False)
        for sy in (-195.0, -65.0, 65.0, 195.0):
            bt.cyl("bar_stool_seat", "cream", bx + 240.0, by + sy, DZ + 76.0, 8.0, 24.0)
            bt.cyl("bar_stool_post", "black_metal", bx + 240.0, by + sy, DZ + 36.0, 72.0, 4.0)
            bt.cyl("bar_stool_foot", "black_metal", bx + 240.0, by + sy, DZ + 3.0, 6.0, 20.0)
        # back bar shelves west of the counter
        bt.box("backbar_back", "deck_dark", bx - 210.0, by, DZ + 115.0, 8.0, 440.0, 230.0)
        for hz in (DZ + 70.0, DZ + 120.0, DZ + 170.0):
            bt.box("backbar_shelf", "deck", bx - 192.0, by, hz + 2.0, 40.0, 380.0, 5.0)
            for j in range(7):
                bmat = ("glow", "brass", "glass")[j % 3]
                bt.cyl("bottle", bmat, bx - 192.0, by - 150.0 + j * 50.0, hz + 18.0, 27.0, 5.0, shadow=False)
        bt.box("backbar_glow", "glow", bx - 188.0, by, DZ + 222.0, 6.0, 380.0, 6.0, shadow=False)

        # lounge sofas facing the east view, coffee table between them
        sofa(LX + 60.0, LY + 200.0, DZ, "E")
        sofa(LX + 60.0, LY - 200.0, DZ, "E")
        bt.box("coffee_top", "deck", LX + 230.0, LY, DZ + 41.0, 110.0, 200.0, 6.0)
        for sx in (-1.0, 1.0):
            for sy in (-1.0, 1.0):
                bt.box("coffee_leg", "black_metal", LX + 230.0 + sx * 45.0, LY + sy * 85.0,
                       DZ + 19.0, 5.0, 5.0, 38.0)

        # dining set south-east, fire pit north-east
        dining_set(LX + 520.0, LY - 430.0, DZ)
        bt.cyl("fire_pit", "stone_wall", LX + 620.0, LY + 380.0, DZ + 24.0, 48.0, 68.0)
        bt.cyl("fire_embers", "glow", LX + 620.0, LY + 380.0, DZ + 50.0, 20.0, 52.0, shadow=False)
        for (ox, oy) in ((0.0, 210.0), (0.0, -210.0), (210.0, 0.0), (-210.0, 0.0)):
            bt.box("fire_stool", "cream", LX + 620.0 + ox, LY + 380.0 + oy, DZ + 22.0,
                   90.0 if ox else 46.0, 46.0 if ox else 90.0, 44.0)
        # brass telescope at the east rail
        bt.cyl("scope_post", "black_metal", LX + 1020.0, LY - 60.0, DZ + 62.0, 125.0, 4.0)
        bt.seg("scope_tube", "brass", (LX + 995.0, LY - 60.0, DZ + 118.0),
               (LX + 1045.0, LY - 60.0, DZ + 165.0), 9.0)

        # planters, two deck palms, festoon poles
        for (px, py, big) in ((LX - 980.0, LY + 650.0, True), (LX - 980.0, LY - 650.0, True),
                              (LX + 840.0, LY + 650.0, False), (LX + 840.0, LY - 650.0, False)):
            top = planter(px, py, DZ, big)
            build_shrub_at(px + 30.0, py - 20.0, top - 56.0, key="planter_shrub")
        for (px, py) in ((LX - 820.0, LY + 700.0), (LX + 820.0, LY - 700.0)):
            top = planter(px, py, DZ, big=True)
            build_palm_at(px, py, top - 56.0)
        for (px, py) in ((LX - 1000.0, LY - 700.0), (LX - 1000.0, LY + 700.0),
                         (LX + 1000.0, LY + 700.0), (LX + 1000.0, LY - 700.0)):
            bt.cyl("festoon_pole", "black_metal", px, py, DZ + 150.0, 300.0, 4.5)
            bt.box("festoon_cap", "glow", px, py, DZ + 305.0, 10.0, 10.0, 9.0, shadow=False)

        # sign wall facing west (the hero camera side) with lit lettering
        bt.box("sign_wall", "stone_wall", LX - 1050.0, LY - 560.0, DZ + 120.0, 26.0, 540.0, 240.0)
        text_now("lounge_sign", "MOUND LOUNGE", LX - 1078.0, LY - 560.0, DZ + 130.0, 180.0, 52.0, (255, 214, 160))
        light_now("lounge_bar_light", bx, by, DZ + 330.0, 1800.0, 2600.0)
        light_now("lounge_lounge_light", LX + 150.0, LY, DZ + 300.0, 1500.0, 2400.0)
        light_now("lounge_fire_light", LX + 620.0, LY + 380.0, DZ + 170.0, 700.0, 1400.0)

        clear.claim(LX - LOUNGE_HW - 60.0, LX + LOUNGE_HW + 60.0,
                    LY - LOUNGE_HD - 60.0, LY + LOUNGE_HD + 60.0, zlo, DZ + 430.0)
        lounge_built = 1
        log("hilltop lounge terrace built at (%.0f, %.0f), deck top %.0f" % (LX, LY, DZ))

    # --- planting on the grass terraces -------------------------------------
    def neighbour_step(ix, iy):
        top = cell_top.get((ix, iy))
        if top is None:
            return 9999.0
        worst = 0.0
        for (dx, dy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            o = cell_top.get((ix + dx, iy + dy))
            if o is not None:
                worst = max(worst, abs(o - top))
        return worst

    grass_cells = [(ix, iy) for iy in range(NY) for ix in range(NX)
                   if cell_type.get((ix, iy)) == "grass" and (ix, iy) in cell_top]
    rng.shuffle(grass_cells)
    trees = palms = shrubs = rocks = plant_skip = 0
    for (ix, iy) in grass_cells:
        if trees >= 110 and palms >= 45 and shrubs >= 340:
            break
        cx, cy = cell_centre(ix, iy)
        px = cx + rng.uniform(-110.0, 110.0)
        py = cy + rng.uniform(-110.0, 110.0)
        base = cell_top[(ix, iy)]
        step = neighbour_step(ix, iy)
        roll = rng.random()
        if trees < 110 and roll < 0.16:
            if step > 170.0:
                plant_skip += 1
                continue
            if clear.is_clear(px - 330.0, px + 330.0, py - 330.0, py + 330.0,
                              base - 25.0, base + 1050.0, margin=50.0):
                build_tree_at(px, py, base)
                clear.claim(px - 330.0, px + 330.0, py - 330.0, py + 330.0, base - 25.0, base + 1050.0)
                trees += 1
            else:
                plant_skip += 1
        elif palms < 45 and roll < 0.24:
            if step > 170.0:
                plant_skip += 1
                continue
            if clear.is_clear(px - 300.0, px + 300.0, py - 300.0, py + 300.0,
                              base - 20.0, base + 1000.0, margin=50.0):
                build_palm_at(px, py, base)
                clear.claim(px - 300.0, px + 300.0, py - 300.0, py + 300.0, base - 20.0, base + 1000.0)
                palms += 1
            else:
                plant_skip += 1
        elif shrubs < 340 and roll < 0.62:
            if step > 280.0:
                plant_skip += 1
                continue
            if clear.is_clear(px - 150.0, px + 150.0, py - 150.0, py + 150.0,
                              base - 20.0, base + 270.0, margin=40.0):
                build_shrub_at(px, py, base)
                clear.claim(px - 150.0, px + 150.0, py - 150.0, py + 150.0, base - 20.0, base + 270.0)
                shrubs += 1
            else:
                plant_skip += 1
        elif rocks < 40 and step > 120.0:
            if clear.is_clear(px - 140.0, px + 140.0, py - 140.0, py + 140.0,
                              base - 40.0, base + 170.0, margin=30.0):
                bt.ell("boulder", "stone_wall", px, py, base + 18.0,
                       rng.uniform(90.0, 160.0), rng.uniform(80.0, 140.0), rng.uniform(55.0, 95.0),
                       rng.uniform(0, 180))
                clear.claim(px - 140.0, px + 140.0, py - 140.0, py + 140.0, base - 40.0, base + 170.0)
                rocks += 1
            else:
                plant_skip += 1
    log("planting: %d trees, %d palms, %d shrubs, %d boulders, %d skipped (blocked/steep)"
        % (trees, palms, shrubs, rocks, plant_skip))

    bt.flush()
    log("done: cover %s; walls %d; treads %d; lounge %d; planting t/p/s/r %d/%d/%d/%d"
        % (counts, walls, treads, lounge_built, trees, palms, shrubs, rocks))


try:
    main()
except Exception:
    L.append("ERROR:\n" + traceback.format_exc())
finally:
    try:
        with open(LOG_PATH, "w") as f:
            f.write("\n".join(L) + "\n")
    except Exception:
        pass
