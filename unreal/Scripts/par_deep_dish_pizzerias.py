"""par_deep_dish_pizzerias: Deep dish pizzerias, corner spots with red booths (job 1104).

SWARM.md job row 1104, word for word:
"| 1104 | `par_deep_dish_pizzerias` | Deep dish pizzerias: corner pizzerias with red booths, sidewalk tables and beer taps | `pddpx_` | `City/Paradise/DeepDish` |  | open |"

What it builds (label prefix pddpx_, folder City/Paradise/DeepDish, own materials in
/Game/City/Paradise/DeepDish, nothing hidden, nothing removed except its own prefix):
- Up to three corner pizzerias on downtown grid blocks (columns B and C, rows N1/S1/N2/S2,
  column A skipped so nothing lands on the Paseo podium or the promenade lots), each near
  the block's north-east corner so the glass corner faces the cross street.
- Each pizzeria: a stone site pad; a brick corner building (brick back and side walls, glass
  front wrapping round the north-east corner, roof slab with parapet, lit sign band carrying
  the shop's invented name); inside: red vinyl booths along both side walls with tables,
  pendant lights, a back bar with four beer taps, bottle shelves and a glowing pizza oven;
  outside on the terrace: sidewalk tables with chairs, parasols, planters, string lights on
  poles and a chalkboard sign. Repeated parts are instanced (one ISM actor per part);
  point lights cast no shadows. No people, no real brands.

Run in the live editor (PC session only):
    py "Scripts/par_deep_dish_pizzerias.py"
Log: par_deep_dish_pizzerias.txt next to this script. Safe to re-run: it destroys every
pddpx_ actor first.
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

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "pddpx_"
FOLDER = "City/Paradise/DeepDish"
ASSETS = "/Game/City/Paradise/DeepDish"

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

GLASS_EXISTING = "/Game/City/Storefronts/MI/MI_SF_Glass"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

MAX_SITES = 3
MAX_LIGHTS = 24
SEED = 110433
FLAT_TOL = 150.0

NAMES = ["The Brass Crust", "Crust & Ember", "Second City Slice",
         "The Buttery Layer", "Windy Corner Pie", "Sauce-On-Top Social",
         "The Caramelized Crust", "Deep Dish Delancey"]

# (block key, east edge x1, north edge y1); columns B/C only, rows N1/S1/N2/S2
BLOCKS = [
    ("B-N1", CP.COLS["B"][1], CP.ROWS["N1"][1]),
    ("B-S1", CP.COLS["B"][1], CP.ROWS["S1"][1]),
    ("C-N1", CP.COLS["C"][1], CP.ROWS["N1"][1]),
    ("C-S1", CP.COLS["C"][1], CP.ROWS["S1"][1]),
    ("B-N2", CP.COLS["B"][1], CP.ROWS["N2"][1]),
    ("B-S2", CP.COLS["B"][1], CP.ROWS["S2"][1]),
    ("C-N2", CP.COLS["C"][1], CP.ROWS["N2"][1]),
    ("C-S2", CP.COLS["C"][1], CP.ROWS["S2"][1]),
]

L = []
placed = {}
LIGHTS = [0]


def log(msg):
    L.append(str(msg))
    print(str(msg))


def count(key, n=1):
    placed[key] = placed.get(key, 0) + n


def local(x, y, yaw, lx, ly):
    r = math.radians(yaw)
    return x + math.cos(r) * lx - math.sin(r) * ly, y + math.sin(r) * lx + math.cos(r) * ly


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


# ------------------------------------------------------------------ materials
def make_mat(name, rgb, rough=0.5, metal=0.0, emit=None):
    path = "%s/%s" % (ASSETS, name)
    m = unreal.load_asset(path) if eal.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError("could not create material %s" % path)
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        log("  note: %s: used_with_instanced_static_meshes not set (%s)" % (name, e))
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
        e.set_editor_property("constant", unreal.LinearColor(rgb[0] * emit, rgb[1] * emit,
                                                             rgb[2] * emit, 1.0))
        mel.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


MAT = {}


def build_materials():
    specs = {
        "brick": ("M_Pddpx_Brick", (0.45, 0.13, 0.08), 0.85, 0.0, None),
        "cream": ("M_Pddpx_Cream", (0.78, 0.74, 0.66), 0.80, 0.0, None),
        "stone": ("M_Pddpx_Stone", (0.55, 0.54, 0.52), 0.70, 0.0, None),
        "wood_dark": ("M_Pddpx_WoodDark", (0.16, 0.09, 0.05), 0.60, 0.0, None),
        "wood_floor": ("M_Pddpx_WoodFloor", (0.30, 0.18, 0.10), 0.55, 0.0, None),
        "vinyl_red": ("M_Pddpx_VinylRed", (0.55, 0.06, 0.05), 0.45, 0.0, None),
        "table_white": ("M_Pddpx_TableWhite", (0.82, 0.80, 0.75), 0.35, 0.0, None),
        "black_metal": ("M_Pddpx_BlackMetal", (0.03, 0.03, 0.035), 0.40, 0.85, None),
        "steel": ("M_Pddpx_Steel", (0.56, 0.56, 0.57), 0.30, 1.0, None),
        "brass": ("M_Pddpx_Brass", (0.55, 0.42, 0.20), 0.35, 1.0, None),
        "leaf": ("M_Pddpx_Leaf", (0.06, 0.20, 0.05), 0.90, 0.0, None),
        "chalk": ("M_Pddpx_Chalk", (0.05, 0.055, 0.06), 0.90, 0.0, None),
        "bulb": ("M_Pddpx_BulbWarm", (1.0, 0.62, 0.28), 0.40, 0.0, 3.0),
        "oven_glow": ("M_Pddpx_OvenGlow", (1.0, 0.38, 0.05), 0.50, 0.0, 4.0),
        "bottle_amber": ("M_Pddpx_BottleAmber", (0.42, 0.20, 0.04), 0.15, 0.0, 0.4),
        "bottle_green": ("M_Pddpx_BottleGreen", (0.05, 0.20, 0.08), 0.15, 0.0, 0.4),
        "glass_own": ("M_Pddpx_Glass", (0.10, 0.14, 0.16), 0.08, 0.2, 0.35),
    }
    for key, (name, rgb, rough, metal, emit) in specs.items():
        MAT[key] = make_mat(name, rgb, rough, metal, emit)
    if eal.does_asset_exist(GLASS_EXISTING):
        MAT["glass"] = unreal.load_asset(GLASS_EXISTING)
        log("glass: existing %s" % GLASS_EXISTING)
    else:
        MAT["glass"] = MAT["glass_own"]
        log("glass: own tinted glass (storefront glass not found)")
    if eal.does_asset_exist(TEXT_MAT):
        MAT["text"] = unreal.load_asset(TEXT_MAT)
        log("text: existing %s" % TEXT_MAT)
    else:
        MAT["text"] = None
        log("text: M_SF_Text not found, signs fall back to glow bands")
    log("materials: %d own assets in %s" % (len(specs), ASSETS))


# ------------------------------------------------------------------ spawning
_sds = [None]
NO_SHADOW_MATS = ("glass", "glass_own", "bulb", "oven_glow", "bottle_amber", "bottle_green")


def ism_actor(label, sm, mat_list, transforms, no_shadow=False):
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
    if no_shadow:
        try:
            comp.set_editor_property("cast_shadow", False)
        except Exception as e:  # noqa: BLE001
            log("  note: %s: cast_shadow not set (%s)" % (label, e))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for _m in comp.get_materials():
        if _m is not None:
            try:
                unreal.MaterialEditingLibrary.set_base_material_usage(
                    _m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
            except Exception:  # noqa: BLE001
                pass
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """One InstancedStaticMeshComponent actor per (part, mesh): transforms queued, flushed at the end."""

    def __init__(self):
        self.q = {}

    def mesh(self, key, sm, mat, x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, no_shadow=False):
        ent = self.q.setdefault((key, sm, no_shadow), (mat, []))
        ent[1].append(xform(x, y, z, yaw, sx, sy, sz))

    def box(self, key, mat, cx, cy, z0, z1, x0, x1, y0, y1, yaw=0.0, no_shadow=False):
        """An axis box in the site frame (lx, ly), yaw applied to its centre."""
        mx, my = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        wx, wy = local(cx, cy, yaw, mx, my)
        sx, sy, sz = (x1 - x0) / 100.0, (y1 - y0) / 100.0, (z1 - z0) / 100.0
        if sx <= 0 or sy <= 0 or sz <= 0:
            return
        self.mesh(key, CUBE, mat, wx, wy, (z0 + z1) / 2.0, yaw + (0.0 if (x1 - x0) >= (y1 - y0) else 90.0),
                  sx, sy, sz, no_shadow)

    def flush(self):
        n = 0
        for (key, sm, no_shadow), (mat, ts) in self.q.items():
            ism_actor(key, sm, [mat], ts, no_shadow)
            n += len(ts)
        k = len(self.q)
        self.q = {}
        log("instanced %d pieces in %d actors" % (n, k))
        return n


def add_text(label, text, x, y, z, yaw, size, rgb, mat_key="text"):
    """A floating sign line. Falls back to nothing when the text material is missing."""
    if MAT.get("text") is None:
        return None
    try:
        a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                      unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    except Exception as e:  # noqa: BLE001
        log("  note: text %s not spawned (%s)" % (label, e))
        return None
    try:
        comp = a.get_component_by_class(unreal.TextRenderComponent)
        comp.set_editor_property("text", str(text))
        comp.set_editor_property("world_size", float(size))
        comp.set_editor_property("text_render_color",
                                 unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
        comp.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        comp.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
        comp.set_editor_property("text_material", MAT["text"])
        comp.set_editor_property("cast_shadow", False)
    except Exception as e:  # noqa: BLE001
        log("  note: text %s properties not set (%s)" % (label, e))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    count("sign_text")
    return a


def add_light(label, x, y, z, rgb, intensity=1500.0, radius=1400.0):
    """A shadowless warm point light. Capped across the whole job."""
    if LIGHTS[0] >= MAX_LIGHTS:
        return None
    try:
        a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    except Exception as e:  # noqa: BLE001
        log("  note: light %s not spawned (%s)" % (label, e))
        return None
    try:
        comp = a.get_component_by_class(unreal.PointLightComponent)
        comp.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
        comp.set_editor_property("intensity", float(intensity))
        comp.set_editor_property("attenuation_radius", float(radius))
        comp.set_editor_property("light_color",
                                 unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
        comp.set_editor_property("cast_shadows", False)
    except Exception as e:  # noqa: BLE001
        log("  note: light %s properties not set (%s)" % (label, e))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    LIGHTS[0] += 1
    count("light")
    return a


# ------------------------------------------------------------------ sites
def in_keepout(x0, x1, y0, y1):
    if RWK is None:
        return False
    try:
        if hasattr(RWK, "inside"):
            return bool(RWK.inside((x0 + x1) / 2.0, (y0 + y1) / 2.0))
        if hasattr(RWK, "RECTS"):
            for r in RWK.RECTS:
                if x0 < r[1] and r[0] < x1 and y0 < r[3] and r[2] < y1:
                    return True
    except Exception as e:  # noqa: BLE001
        log("  note: keepout check skipped (%s)" % e)
    return False


def find_sites(clear):
    """Corner spots near block NE corners: flat traced ground, clear of everything else."""
    sites = []
    for key, x1, y1 in BLOCKS:
        cx, cy = x1 - 2400.0, y1 - 1100.0
        x0, xa, y0, ya = cx - 1200.0, cx + 2200.0, cy - 900.0, cy + 900.0
        pts = [(cx, cy), (x0 + 100, y0 + 100), (xa - 100, y0 + 100),
               (x0 + 100, ya - 100), (xa - 100, ya - 100), (cx, y0 + 100), (cx, ya - 100)]
        gs = [clear.ground(px, py) for px, py in pts]
        if any(g is None for g in gs):
            log("skip %s: no ground under part of the spot" % key)
            continue
        if max(gs) - min(gs) > FLAT_TOL:
            log("skip %s: ground varies %.0f cm" % (key, max(gs) - min(gs)))
            continue
        gz = sum(gs) / len(gs)
        if not clear.is_clear(x0, xa, y0, ya, gz, gz + 900.0, what="pizzeria site %s" % key):
            continue
        if in_keepout(x0, xa, y0, ya):
            log("skip %s: inside the River Walk keep-out" % key)
            continue
        if not clear.claim(x0, xa, y0, ya, gz, gz + 900.0):
            log("skip %s: claim failed" % key)
            continue
        sites.append({"key": key, "cx": cx, "cy": cy, "gz": gz})
        log("site %s at (%.0f, %.0f, %.0f)" % (key, cx, cy, gz))
        if len(sites) >= MAX_SITES:
            break
    return sites


# ------------------------------------------------------------------ builders
def build_pizzeria(b, cx, cy, gz, yaw, name, idx):
    tag = "s%d" % idx

    def box(key, mat, z0, z1, x0, x1, y0, y1, ns=False):
        b.box(key, mat, cx, cy, z0, z1, x0, x1, y0, y1, yaw, ns)
        count(key)

    def cyl(key, mat, lx, ly, z_base, dia, h, ns=False):
        wx, wy = local(cx, cy, yaw, lx, ly)
        b.mesh(key, CYL, mat, wx, wy, z_base + h / 2.0, yaw,
               dia / 100.0, dia / 100.0, h / 100.0, ns)
        count(key)

    def sph(key, mat, lx, ly, zc, dia, ns=False, sy=None, sz=None):
        wx, wy = local(cx, cy, yaw, lx, ly)
        b.mesh(key, SPHERE, mat, wx, wy, zc, yaw, dia / 100.0,
               (dia if sy is None else sy) / 100.0, (dia if sz is None else sz) / 100.0, ns)
        count(key)

    FZ = gz + 12.0    # interior floor top
    WZ = FZ + 460.0   # wall top / roof underside
    TZ = gz + 8.0     # terrace slab top

    # ---- site pad and terrace slab
    box("pad", MAT["stone"], gz - 400.0, gz, -1200.0, 2200.0, -900.0, 900.0)
    box("terrace", MAT["cream"], gz, TZ, 1030.0, 1980.0, -650.0, 650.0)
    box("floor", MAT["wood_floor"], gz, FZ, -1040.0, 1020.0, -700.0, 700.0)
    # stone plinth ring under the brick walls (proud 6 cm, never coplanar)
    box("plinth", MAT["stone"], gz, gz + 60.0, -1046.0, 1006.0, -706.0, -694.0)
    box("plinth", MAT["stone"], gz, gz + 60.0, -1046.0, 1006.0, 694.0, 706.0)
    box("plinth", MAT["stone"], gz, gz + 60.0, -1046.0, -994.0, -706.0, 706.0)

    # ---- brick shell (back + south + part of north); front and NE corner are glass
    box("wall_brick", MAT["brick"], FZ, WZ, -1040.0, -1000.0, -700.0, 700.0)
    box("wall_brick", MAT["brick"], FZ, WZ, -1040.0, 1000.0, -700.0, -660.0)
    box("wall_brick", MAT["brick"], FZ, WZ, -1040.0, 400.0, 660.0, 700.0)
    # corner pier where brick meets the north glass run
    box("pier", MAT["brick"], FZ, WZ, 360.0, 400.0, 640.0, 700.0)
    # glass front + glass wrap on the north face (the corner look)
    box("glazing", MAT["glass"], FZ, FZ + 390.0, 992.0, 1008.0, -660.0, 336.0, ns=True)
    box("glazing", MAT["glass"], FZ, FZ + 390.0, 992.0, 1008.0, 464.0, 660.0, ns=True)
    box("glazing", MAT["glass"], FZ, FZ + 390.0, 400.0, 1000.0, 662.0, 678.0, ns=True)
    # mullions, slightly proud of the glass so nothing is coplanar
    for i in range(9):
        ly = -660.0 + i * 165.0
        box("mullion", MAT["black_metal"], FZ, FZ + 390.0, 988.0, 1012.0, ly - 5.0, ly + 5.0)
    for i in range(5):
        lx = 400.0 + i * 150.0
        box("mullion", MAT["black_metal"], FZ, FZ + 390.0, lx - 5.0, lx + 5.0, 658.0, 682.0)
    # header band over the glass + red sign band with the name
    box("header", MAT["black_metal"], FZ + 390.0, WZ, 970.0, 1030.0, -680.0, 700.0)
    box("header_n", MAT["black_metal"], FZ + 390.0, WZ, 400.0, 970.0, 660.0, 700.0)
    box("signband", MAT["brick"], FZ + 350.0, FZ + 450.0, 1032.0, 1072.0, -600.0, 600.0)
    # door bay on the front: frame, glass door, push bar, step
    box("doorframe", MAT["black_metal"], FZ, FZ + 250.0, 984.0, 1016.0, 336.0, 348.0)
    box("doorframe", MAT["black_metal"], FZ, FZ + 250.0, 984.0, 1016.0, 452.0, 464.0)
    box("doorframe", MAT["black_metal"], FZ + 238.0, FZ + 250.0, 984.0, 1016.0, 348.0, 452.0)
    box("door", MAT["glass"], FZ, FZ + 238.0, 993.0, 1007.0, 348.0, 452.0, ns=True)
    box("pushbar", MAT["steel"], FZ + 96.0, FZ + 104.0, 1012.0, 1020.0, 360.0, 440.0)
    box("step", MAT["stone"], gz, FZ + 2.0, 1020.0, 1080.0, 330.0, 470.0)

    # ---- roof slab, parapet, vent
    box("roof", MAT["cream"], WZ, WZ + 40.0, -1100.0, 1060.0, -760.0, 760.0)
    box("parapet", MAT["brick"], WZ + 40.0, WZ + 130.0, -1100.0, 1060.0, -760.0, -730.0)
    box("parapet", MAT["brick"], WZ + 40.0, WZ + 130.0, -1100.0, 1060.0, 730.0, 760.0)
    box("parapet", MAT["brick"], WZ + 40.0, WZ + 130.0, -1100.0, -1070.0, -760.0, 760.0)
    box("parapet", MAT["brick"], WZ + 40.0, WZ + 130.0, 1030.0, 1060.0, -760.0, 760.0)
    box("cornice", MAT["black_metal"], WZ - 24.0, WZ, -1070.0, 1050.0, -735.0, -705.0)
    box("cornice", MAT["black_metal"], WZ - 24.0, WZ, -1070.0, 1050.0, 705.0, 735.0)
    box("vent", MAT["black_metal"], WZ + 40.0, WZ + 160.0, -700.0, -620.0, -100.0, 100.0)
    box("ventcap", MAT["steel"], WZ + 160.0, WZ + 176.0, -720.0, -600.0, -120.0, 120.0)

    # ---- red booths along both side walls: backrest + seat + table + facing bench
    for side in (-1.0, 1.0):
        for k in range(4):
            lx = -600.0 + k * 400.0
            wall_y = side * 660.0
            seat_y = wall_y - side * 27.5
            back_y = wall_y - side * 9.0
            tbl_y = wall_y - side * 120.0
            opp_y = wall_y - side * 212.5
            opp_back = wall_y - side * 240.0
            box("booth_back", MAT["vinyl_red"], FZ, FZ + 115.0, lx - 100.0, lx + 100.0,
                min(back_y - side * 9.0, back_y + side * 9.0), max(back_y - side * 9.0, back_y + side * 9.0))
            box("booth_seat", MAT["vinyl_red"], FZ, FZ + 48.0, lx - 100.0, lx + 100.0,
                min(seat_y - 27.5, seat_y + 27.5), max(seat_y - 27.5, seat_y + 27.5))
            box("booth_table", MAT["table_white"], FZ + 72.0, FZ + 78.0, lx - 65.0, lx + 65.0,
                tbl_y - 40.0, tbl_y + 40.0)
            box("booth_leg", MAT["black_metal"], FZ, FZ + 72.0, lx - 6.0, lx + 6.0,
                tbl_y - 6.0, tbl_y + 6.0)
            box("booth_back", MAT["vinyl_red"], FZ, FZ + 115.0, lx - 100.0, lx + 100.0,
                min(opp_back - side * 9.0, opp_back + side * 9.0),
                max(opp_back - side * 9.0, opp_back + side * 9.0))
            box("booth_seat", MAT["vinyl_red"], FZ, FZ + 48.0, lx - 100.0, lx + 100.0,
                min(opp_y - 27.5, opp_y + 27.5), max(opp_y - 27.5, opp_y + 27.5))
            # pendant over the table: cord, shade, warm bulb
            cyl("pendant_cord", MAT["black_metal"], lx, tbl_y, FZ + 260.0, 3.0, WZ - FZ - 260.0, ns=True)
            cyl("pendant_shade", MAT["black_metal"], lx, tbl_y, FZ + 242.0, 50.0, 18.0, ns=True)
            sph("pendant_bulb", MAT["bulb"], lx, tbl_y, FZ + 236.0, 14.0, ns=True)

    # ---- back bar with beer taps, stools, bottle shelves, pizza oven
    box("bar_front", MAT["wood_dark"], FZ, FZ + 110.0, -885.0, -815.0, -300.0, 300.0)
    box("bar_top", MAT["stone"], FZ + 110.0, FZ + 118.0, -895.0, -805.0, -310.0, 310.0)
    for ly in (-180.0, -60.0, 60.0, 180.0):
        cyl("tap_body", MAT["steel"], -850.0, ly, FZ + 118.0, 6.0, 30.0, ns=True)
        box("tap_handle", MAT["wood_dark"], FZ + 148.0, FZ + 170.0, -853.0, -847.0, ly - 3.0, ly + 3.0)
        cyl("tap_spout", MAT["steel"], -838.0, ly, FZ + 130.0, 4.0, 14.0, ns=True)
        cyl("stool_seat", MAT["vinyl_red"], -730.0, ly, FZ + 65.0, 45.0, 10.0)
        cyl("stool_post", MAT["black_metal"], -730.0, ly, FZ, 8.0, 65.0)
    for sz in (FZ + 150.0, FZ + 215.0):
        box("shelf", MAT["wood_dark"], sz, sz + 8.0, -990.0, -960.0, -300.0, 300.0)
        for j in range(28):
            ly = -290.0 + j * 21.5
            mkey = "bottle_amber" if j % 2 == 0 else "bottle_green"
            cyl(mkey, MAT[mkey], -975.0, ly, sz + 8.0, 8.0, 26.0, ns=True)
    # pizza oven in the north-west corner with a glowing mouth
    box("oven", MAT["black_metal"], FZ, FZ + 200.0, -980.0, -760.0, 400.0, 640.0)
    box("oven_mouth", MAT["oven_glow"], FZ + 40.0, FZ + 120.0, -764.0, -756.0, 460.0, 580.0, ns=True)
    box("oven_shelf", MAT["stone"], FZ + 28.0, FZ + 40.0, -790.0, -740.0, 450.0, 590.0)
    cyl("oven_flue", MAT["black_metal"], -870.0, 520.0, FZ + 200.0, 40.0, WZ + 60.0 - FZ - 200.0)
    # candle glow dots on the booth tables
    for side in (-1.0, 1.0):
        for k in range(4):
            sph("candle", MAT["bulb"], -600.0 + k * 400.0, side * 540.0, FZ + 82.0, 7.0, ns=True)

    wx, wy = local(cx, cy, yaw, 0.0, 0.0)
    add_light("room_%s" % tag, wx, wy, FZ + 380.0, (255, 190, 120), 2200.0, 1800.0)
    wx2, wy2 = local(cx, cy, yaw, -850.0, 0.0)
    add_light("bar_%s" % tag, wx2, wy2, FZ + 330.0, (255, 170, 100), 1500.0, 1200.0)

    # ---- sidewalk terrace: tables, chairs, parasols, planters, string lights
    table_pts = [(1250.0, -400.0), (1250.0, 400.0), (1700.0, -400.0), (1700.0, 400.0)]
    for ti, (lx, ly) in enumerate(table_pts):
        cyl("t_tabletop", MAT["table_white"], lx, ly, TZ + 70.0, 90.0, 6.0)
        cyl("t_post", MAT["black_metal"], lx, ly, TZ, 10.0, 70.0)
        cyl("t_base", MAT["black_metal"], lx, ly, TZ, 50.0, 6.0)
        for ci in range(3):
            ang = math.radians(90.0 * ci + 30.0 * ti)
            slx, sly = lx + 85.0 * math.cos(ang), ly + 85.0 * math.sin(ang)
            box("t_chairseat", MAT["wood_dark"], TZ + 42.0, TZ + 48.0,
                slx - 22.0, slx + 22.0, sly - 22.0, sly + 22.0)
            bx0, bx1 = (slx + 16.0, slx + 22.0) if math.cos(ang) > 0 else (slx - 22.0, slx - 16.0)
            by0, by1 = (sly + 16.0, sly + 22.0) if math.sin(ang) > 0 else (sly - 22.0, sly - 16.0)
            box("t_chairback", MAT["wood_dark"], TZ + 48.0, TZ + 100.0, bx0, bx1, by0, by1)
            cyl("t_chairpost", MAT["black_metal"], slx, sly, TZ, 7.0, 42.0)
    # parasols over two diagonal tables, red and cream
    for lx, ly, mkey in ((1250.0, -400.0, "vinyl_red"), (1700.0, 400.0, "table_white")):
        cyl("u_pole", MAT["black_metal"], lx, ly, TZ, 6.0, 260.0)
        wx3, wy3 = local(cx, cy, yaw, lx, ly)
        b.mesh("u_canopy", SPHERE, MAT[mkey], wx3, wy3, TZ + 250.0, yaw, 3.2, 3.2, 0.7)
        count("u_canopy")
    # planters along the terrace east edge
    for ly in (-600.0, -200.0, 200.0, 600.0):
        box("planter", MAT["stone"], TZ, TZ + 50.0, 1855.0, 1945.0, ly - 45.0, ly + 45.0)
        sph("shrub", MAT["leaf"], 1900.0, ly, TZ + 105.0, 110.0)
    # string-light poles and three catenary spans with warm bulbs
    poles = [(1080.0, -620.0), (1080.0, 620.0), (1930.0, -620.0), (1930.0, 620.0)]
    for lx, ly in poles:
        cyl("s_pole", MAT["black_metal"], lx, ly, TZ, 8.0, 320.0)
    spans = [(poles[0], poles[2]), (poles[1], poles[3]), (poles[2], poles[3])]
    for (ax, ay), (bx_, by_) in spans:
        for s in range(9):
            t = s / 8.0
            lx = ax + (bx_ - ax) * t
            ly = ay + (by_ - ay) * t
            lz = TZ + 310.0 - 45.0 * math.sin(math.pi * t)
            sph("s_bulb", MAT["bulb"], lx, ly, lz, 7.0, ns=True)
    wx4, wy4 = local(cx, cy, yaw, 1500.0, 0.0)
    add_light("terrace_%s" % tag, wx4, wy4, TZ + 300.0, (255, 200, 130), 1800.0, 1600.0)
    # chalkboard sign by the street
    box("sign_leg", MAT["black_metal"], gz, TZ + 90.0, 2040.0, 2048.0, -790.0, -782.0)
    box("sign_leg", MAT["black_metal"], gz, TZ + 90.0, 2092.0, 2100.0, -790.0, -782.0)
    box("sign_board", MAT["chalk"], TZ + 20.0, TZ + 100.0, 2040.0, 2100.0, -792.0, -780.0)

    # ---- floating name on the sign band, chalk line on the board
    wx5, wy5 = local(cx, cy, yaw, 1082.0, 0.0)
    add_text("sign_%s" % tag, name, wx5, wy5, FZ + 400.0, yaw, 70.0, (255, 240, 220))
    wx6, wy6 = local(cx, cy, yaw, 2106.0, -786.0)
    add_text("chalk_%s" % tag, "HOT DEEP DISH", wx6, wy6, TZ + 62.0, yaw, 22.0, (255, 250, 240))
    log("built '%s' (%s)" % (name, tag))


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log("removed %d old %s* actors (only pddpx_ actors are ever destroyed)" % (len(gone), P))

    clear = CC.Clearance(own_prefix=P, log=log)
    sites = find_sites(clear)
    if not sites:
        log("no clear corner spot on a B/C block takes a pizzeria: nothing built")
        log("skipped %d spots that were not clear" % clear.skipped)
        return

    build_materials()
    rng = random.Random(SEED)
    names = NAMES[:]
    rng.shuffle(names)
    b = Batch()
    for i, spot in enumerate(sites):
        build_pizzeria(b, spot["cx"], spot["cy"], spot["gz"], 0.0, names[i % len(names)], i)
        log("venue %d: '%s' on block %s at (%.0f, %.0f, %.0f)" % (
            i + 1, names[i % len(names)], spot["key"], spot["cx"], spot["cy"], spot["gz"]))

    b.flush()
    log("placed counts: " + (", ".join("%s %d" % kv for kv in sorted(placed.items())) or "nothing"))
    log("venues built: %d (corner pizzerias with red booths, sidewalk tables, beer taps)" % len(sites))
    log("lights: %d of %d max; skipped %d spots that were not clear" % (LIGHTS[0], MAX_LIGHTS, clear.skipped))


try:
    run()
except Exception as e:  # noqa: BLE001
    log("FAILED: %s\n%s" % (e, traceback.format_exc()[-1800:]))
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
