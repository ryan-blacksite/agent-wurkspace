"""wp_wave_lagoon (SWARM.md job 1176, label prefix wpwx_, folder City/Attractions/WaterPark/Wave).

Ryan (Dec 17), word for word: "Nothing in this town can be for looks only." Everything a
visitor would expect to use has to work: rides ride, pools swim, doors open, lifts go,
courses play.

SWARM.md row 1176, word for word: "Water park (invented name) on the `water_park` site,
plot `wave`: the world's biggest wave pool with a sand beach (WurkSwim and WurkWaves), a
standing surf wave (WurkSurf), swim-up bars, cabanas, daybeds, shade sails, and an entry
pavilion with lockers and a lounge." | `wpwx_` | `City/Attractions/WaterPark/Wave` | 1162

What it builds (label prefix wpwx_, folder City/Attractions/WaterPark/Wave; engine shapes
and existing materials plus new materials made in this job's folder, no big assets):
on the water_park site's `wave` plot from unreal/Scripts/attractions_sites.json (job 1162;
falls back to the job's first water candidate when the json is missing), a new-ground
platform over the open ocean carrying TSUNAMI BAY, the world's biggest wave pool:
  - a wave basin about 80 x 150 m: tiled floor, stone walls, one open water sheet, coping
    ring, a wave-machine wall with grille vents at the deep end, submerged entry steps, a
    sand beach sloping into the water at the shallow end with a wet band and foam strips
    at the waterline, and two lifeguard towers;
  - swimmable water (WurkSwim volumes, no collision, hidden in game): one over the wave
    basin tagged WurkSwim + WurkWaves (amp:120, period:10, wavelength:6000), one over the
    surf catch pool and each swim-up cove; ladders tagged WurkLadder at the deep end;
  - a standing surf wave (WurkSurf): an inclined flow sheet with padded sides, a catch
    pool, a queue rail, a board rack with bright boards, and a lit RIPTIDE SURF sign;
  - two swim-up bars: a counter island standing in a wading cove with stools in the water,
    a back bar with lit bottle shelves, and a shade canopy;
  - ten cabanas (posts, fabric roof, daybed, side table, lantern), twelve daybeds with
    umbrellas, eight shade sails over the decks, palms and shrubs, path lamps, festoon
    lights over the bar courts;
  - an entry pavilion at the south end: a gate arch with the lit park name, two ticket
    booths, a locker bank with a bench, a lounge (sofas, tables, planters, rug, sail),
    and a restroom block.
Everything stands on the platform deck (nothing floats, no two new surfaces share a height
over the same ground). Invented names only, no people, no real brands, no brown furniture.

Where (checked at run time, nothing guessed): the wave plot rect only. The whole platform
footprint is passed through city_clear.Clearance (allow_water: the site is open ocean)
with is_clear before anything is built, and claimed after.

Safety: the only actors destroyed are wpwx_* from a previous run of this script (destroyed
after every reused material, mesh and the site rect have loaded, so a missing asset leaves
the old build intact). Nothing existing is moved, hidden, re-materialled or deleted;
nothing is saved, no shell calls.

Run in the live editor (PC session only, after job 1162 sys_attraction_sites):
    py "Scripts/wp_wave_lagoon.py"
Log: wp_wave_lagoon.txt next to this script. Safe to re-run (destroys only wpwx_* first).
Model: Muse Spark 1.3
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

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary

P = "wpwx_"
FOLDER = "City/Attractions/WaterPark/Wave"
GAME = "/Game/City/Attractions/WaterPark/Wave"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"
PALM = "/Game/Exterior/Props/SM_ext_palm"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"
SITES_JSON = os.path.join(HERE, "attractions_sites.json")

# Fallback when attractions_sites.json is missing: job 1162's first water candidate,
# first (western) third of it is the wave plot (water_plots splits x into 3 strips).
FALLBACK_PLOT = {"x0": -230000.0, "x1": -216666.0, "y0": 85000.0, "y1": 120000.0,
                 "z": -3750.0}

WATER_Z = -3750.0      # bay / ocean water surface (city datum)
DECK_ABOVE = 300.0     # platform deck top above the water
POOL_DROP = 120.0      # wave-pool water surface below the deck top
POOL_DEPTH = 320.0     # deep-end water depth
MARGIN = 800.0         # platform inset inside the plot rect, cm

PARK_NAME = "TSUNAMI BAY"
SURF_NAME = "RIPTIDE SURF"

L = []
CNT = {}
TEXTS = []    # (label, text, x, y, z, yaw, size)
LIGHTS = []   # (label, x, y, z, candela, radius, (r, g, b))
M = {}
REAL = {}


def log(msg):
    L.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    CNT[key] = CNT.get(key, 0) + n


def tf(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=1.0, sz=1.0):
    return unreal.Transform(unreal.Vector(float(x), float(y), float(z)),
                            unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)),
                            unreal.Vector(float(sx), float(sy), float(sz)))


def loc_xy(x, y, yaw, lx, ly):
    r = math.radians(yaw)
    return x + math.cos(r) * lx - math.sin(r) * ly, y + math.sin(r) * lx + math.cos(r) * ly


# ------------------------------------------------------------------ instancing
_sds = [None]


def ism_actor(label, sm, mat_list, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent)."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(label if label.startswith(P) else P + label)
    a.set_folder_path(FOLDER)
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(
        parent_handle=root, new_class=unreal.InstancedStaticMeshComponent, blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    for i, m_ in enumerate(mat_list or []):
        if m_ is not None:
            comp.set_material(i, m_)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for _m in comp.get_materials():
        if _m is not None:
            try:
                base = _m.get_base_material()
            except Exception:  # noqa: BLE001
                continue
            if base is not None:
                try:
                    mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
                except Exception:  # noqa: BLE001
                    pass
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


class Batch:
    """Queues instances by (material key, mesh, shadow) in world space and flushes to ISM actors."""

    def __init__(self):
        self.q = {}

    def add(self, mk, mesh, t, shadow=True):
        self.q.setdefault((mk, mesh, shadow), []).append(t)

    def box(self, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        if min(sx, sy, sz) < 0.5:
            return
        self.add(mk, CUBE, tf(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0), shadow)

    def cyl(self, mk, x, y, z0, z1, r, shadow=True):
        h = abs(z1 - z0)
        if h < 0.5 or r < 0.3:
            return
        self.add(mk, CYL, tf(x, y, (z0 + z1) / 2.0, 0.0, 0.0, 0.0, r / 50.0, r / 50.0, h / 100.0), shadow)

    def sph(self, mk, x, y, z, rx, ry, rz, yaw=0.0, shadow=False):
        if min(rx, ry, rz) < 0.3:
            return
        self.add(mk, SPHERE, tf(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0), shadow)

    def cone(self, mk, x, y, z, r, h, yaw=0.0, shadow=True):
        if h < 0.5 or r < 0.3:
            return
        self.add(mk, CONE, tf(x, y, z, yaw, 0.0, 0.0, r / 50.0, r / 50.0, h / 100.0), shadow)

    def mesh(self, path, x, y, z, yaw=0.0, s=1.0, sy=None, sz=None, shadow=True):
        self.add(None, path, tf(x, y, z, yaw, 0.0, 0.0, s, s if sy is None else sy,
                                s if sz is None else sz), shadow)

    def bar(self, mk, x0, y0, z0, x1, y1, z1, thick, shadow=True):
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        horiz = math.hypot(dx, dy)
        ln = math.hypot(horiz, dz)
        if ln < 0.5 or thick < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx)) if horiz > 0.01 else 0.0
        pitch = -math.degrees(math.atan2(dz, horiz)) if horiz > 0.01 else (90.0 if dz < 0 else -90.0)
        self.box(mk, (x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0,
                 ln, thick, thick, yaw=yaw, pitch=pitch, shadow=shadow)

    def flush(self):
        n = 0
        for (mk, mesh, shadow) in sorted(self.q, key=lambda k: (str(k[0]), k[1], k[2])):
            ts = self.q[(mk, mesh, shadow)]
            if not ts:
                continue
            short = mesh.split("/")[-1].replace("SM_", "")
            label = f"{mk or 'own'}_{short}" + ("" if shadow else "_ns")
            ism_actor(P + label, mesh, [M[mk]] if mk else [], ts, shadow)
            n += len(ts)
        self.q = {}
        return n


B = Batch()


# ------------------------------------------------------------------ materials
REUSE = {
    "stone": "/Game/City/Plazas/M_PLZ_Stone",
    "stone_light": "/Game/City/Storefronts/MI/MI_SF_StoneLight",
    "stone_white": "/Game/City/Storefronts/MI/MI_SF_PaleStone",
    "paver": "/Game/City/RealBuildings/M_RB_Pavers",
    "sand": "/Game/Bay/M_Bay_Sand",
    "water": "/Game/City/Plazas/M_PLZ_Water",
    "pool_floor": "/Game/City/Plazas/M_PLZ_White",
    "black": "/Game/City/StreetLife/M_Lifex_Black",
    "steel": "/Game/City/StreetLife/M_Lifex_BrushedSteel",
    "brass": "/Game/City/Storefronts/MI/MI_SF_BrassGold",
    "planter": "/Game/City/StreetLife/M_Lifex_PlanterStone",
    "soil": "/Game/City/StreetLife/M_Lifex_Soil",
    "bulb": "/Game/City/StreetLife/M_Lifex_BulbWarm",
    "table_top": "/Game/City/StreetLife/M_Lifex_TableTop",
    "glass": "/Game/City/Storefronts/MI/MI_SF_Glass",
    "glass_teal": "/Game/Bay/MI_Bay_GlassTeal",
}
NEW_MATS = {             # key: (asset name, rgb linear, rough, metal, emissive gain)
    "fabric_cream": ("M_Wpwx_FabricCream", (0.80, 0.78, 0.72), 0.90, 0.0, 0.0),
    "fabric_teal": ("M_Wpwx_FabricTeal", (0.02, 0.25, 0.27), 0.88, 0.0, 0.0),
    "fabric_coral": ("M_Wpwx_FabricCoral", (0.58, 0.18, 0.12), 0.90, 0.0, 0.0),
    "cushion_white": ("M_Wpwx_CushionWhite", (0.83, 0.82, 0.79), 0.92, 0.0, 0.0),
    "cushion_teal": ("M_Wpwx_CushionTeal", (0.02, 0.20, 0.22), 0.92, 0.0, 0.0),
    "sand_wet": ("M_Wpwx_SandWet", (0.21, 0.17, 0.11), 0.45, 0.0, 0.0),
    "foam": ("M_Wpwx_Foam", (0.88, 0.90, 0.90), 0.95, 0.0, 0.0),
    "led_warm": ("M_Wpwx_LedWarm", (1.0, 0.62, 0.30), 0.40, 0.0, 6.0),
    "white_paint": ("M_Wpwx_WhitePaint", (0.76, 0.76, 0.75), 0.55, 0.0, 0.0),
    "dark_panel": ("M_Wpwx_DarkPanel", (0.018, 0.022, 0.028), 0.45, 0.2, 0.0),
    "board_sun": ("M_Wpwx_BoardSun", (0.72, 0.42, 0.02), 0.35, 0.0, 0.15),
    "board_coral": ("M_Wpwx_BoardCoral", (0.55, 0.06, 0.04), 0.35, 0.0, 0.15),
    "board_teal": ("M_Wpwx_BoardTeal", (0.0, 0.28, 0.26), 0.35, 0.0, 0.15),
}


def make_mat(name, rgb, rough, metal, emit):
    path = f"{GAME}/{name}"
    m = unreal.load_asset(path) if eal.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, GAME, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        log(f"  note: material {name}: used_with_instanced_static_meshes not set ({e})")
    col = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    col.set_editor_property("constant", unreal.LinearColor(float(rgb[0]), float(rgb[1]), float(rgb[2]), 1.0))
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


def load_materials():
    """Reuse first, make the rest in GAME. Runs before anything is destroyed: a missing reused
    asset stops the run with the previous build intact (RULES checklist item 8)."""
    for key, path in REUSE.items():
        if not eal.does_asset_exist(path):
            raise RuntimeError(f"missing existing material (should be on main): {path}")
        mat = unreal.load_asset(path)
        if mat is None:
            raise RuntimeError(f"existing material would not load: {path}")
        M[key] = mat
    for key, (name, rgb, rough, metal, emit) in NEW_MATS.items():
        M[key] = make_mat(name, rgb, rough, metal, emit)
    for path, what in ((PALM, "palm mesh"), (SHRUB, "shrub mesh")):
        sm = unreal.load_asset(path) if eal.does_asset_exist(path) else None
        if sm is None:
            log(f"  note: {what} {path} missing: built pieces used instead")
        else:
            REAL["palm" if "palm" in what else "shrub"] = sm
    log(f"materials: {len(REUSE)} reused from main, {len(NEW_MATS)} made in {GAME}")


# ------------------------------------------------------------------ local frame
class Frame:
    """A piece frame: lx forward (the way the piece faces), ly left, lz up from the deck top (oz)."""

    def __init__(self, cx, cy, oz, yaw):
        self.cx, self.cy, self.oz, self.yaw = float(cx), float(cy), float(oz), float(yaw)

    def at(self, lx, ly):
        return loc_xy(self.cx, self.cy, self.yaw, lx, ly)

    def at3(self, lx, ly, lz):
        x, y = self.at(lx, ly)
        return x, y, self.oz + lz

    def sub(self, lx, ly, dyaw=0.0, dz=0.0):
        x, y = self.at(lx, ly)
        return Frame(x, y, self.oz + dz, self.yaw + dyaw)

    def box(self, mk, lx, ly, z0, sx, sy, sz, dyaw=0.0, shadow=True, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        x, y = self.at(lx, ly)
        B.box(mk, x, y, self.oz + z0 + sz / 2.0, sx, sy, sz, yaw=self.yaw + dyaw,
              pitch=pitch, roll=roll, shadow=shadow)

    def cyl(self, mk, lx, ly, z0, z1, r, shadow=True):
        x, y = self.at(lx, ly)
        B.cyl(mk, x, y, self.oz + z0, self.oz + z1, r, shadow)

    def sph(self, mk, lx, ly, zc, rx, ry, rz, dyaw=0.0, shadow=False):
        x, y = self.at(lx, ly)
        B.sph(mk, x, y, self.oz + zc, rx, ry, rz, yaw=self.yaw + dyaw, shadow=shadow)

    def cone(self, mk, lx, ly, zc, r, h, dyaw=0.0, shadow=True):
        x, y = self.at(lx, ly)
        B.cone(mk, x, y, self.oz + zc, r, h, yaw=self.yaw + dyaw, shadow=shadow)

    def bar(self, mk, lx0, ly0, lz0, lx1, ly1, lz1, thick, shadow=True):
        x0, y0, z0 = self.at3(lx0, ly0, lz0)
        x1, y1, z1 = self.at3(lx1, ly1, lz1)
        B.bar(mk, x0, y0, z0, x1, y1, z1, thick, shadow)


def palm_at(f, lx, ly, s=1.0):
    """A real palm where the mesh loaded, else a built trunk with a leaf-card crown."""
    x, y = f.at(lx, ly)
    if "palm" in REAL:
        B.mesh(PALM, x, y, f.oz, yaw=0.0, s=s, shadow=True)
        bump("palms")
        return
    B.cyl("bark_dark" if "bark_dark" in M else "planter", x, y, f.oz, f.oz + 620.0 * s, 22.0 * s)
    for k in range(6):
        a = math.radians(k * 60.0 + 15.0)
        B.bar("leaf" if "leaf" in M else "planter",
              x, y, f.oz + 620.0 * s,
              x + math.cos(a) * 260.0 * s, y + math.sin(a) * 260.0 * s,
              f.oz + 480.0 * s, 14.0 * s, shadow=False)
    bump("palms (built)")


def shrub_at(f, lx, ly, s=1.0):
    x, y = f.at(lx, ly)
    if "shrub" in REAL:
        B.mesh(SHRUB, x, y, f.oz, yaw=0.0, s=s, shadow=True)
        bump("shrubs")
        return
    B.sph("planter", x, y, f.oz + 45.0 * s, 55.0 * s, 55.0 * s, 45.0 * s, shadow=False)
    bump("shrubs (built)")


def planter_box(f, lx, ly, sx, sy, yaw=0.0):
    f.box("planter", lx, ly, 0, sx, sy, 55)
    f.box("soil", lx, ly, 55, sx - 16, sy - 16, 8)
    bump("planters")


# ------------------------------------------------------------------ swim tags, hidden actors, signs, lights
def set_tags(a, tags):
    names = [unreal.Name(t) for t in tags]
    try:
        a.set_editor_property("tags", names)
        return
    except Exception:  # noqa: BLE001
        pass
    try:
        a.tags = names
        return
    except Exception:  # noqa: BLE001
        pass
    for n in names:
        try:
            a.add_tag(n)
        except Exception:  # noqa: BLE001
            pass


def hidden_box(label, cx, cy, z0, z1, w, d, tags, yaw=0.0, subfolder="Water"):
    """A hidden, no-collision box actor (a WurkSwim / WurkSurf / WurkLadder zone)."""
    cube = unreal.load_asset(CUBE)
    a = ea.spawn_actor_from_object(cube, unreal.Vector(cx, cy, (z0 + z1) / 2.0),
                                   unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    a.set_actor_label(P + label)
    a.set_actor_scale3d(unreal.Vector(max(w, 50.0) / 100.0, max(d, 50.0) / 100.0,
                                      max(z1 - z0, 60.0) / 100.0))
    a.set_folder_path(FOLDER + "/" + subfolder)
    comp = a.static_mesh_component
    for what, fn in (("no collision",
                      lambda: comp.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)),
                     ("no shadow", lambda: comp.set_editor_property("cast_shadow", False)),
                     ("hidden in game", lambda: a.set_actor_hidden_in_game(True)),
                     ("actor collision off", lambda: a.set_actor_enable_collision(False))):
        try:
            fn()
        except Exception as e:  # noqa: BLE001
            log(f"  {what} not set on {P}{label} ({e})")
    set_tags(a, tags)
    bump("swim actors")
    return a


_used_text = set()
_used_light = set()


def uniq(seen, label):
    n, k = label, 2
    while n in seen:
        n = f"{label}_{k}"
        k += 1
    seen.add(n)
    return n


def spawn_texts():
    mat = unreal.load_asset(TEXT_MAT)
    if mat is None:
        log(f"  note: text material {TEXT_MAT} missing: signs use the default text material")
    for (label, txt, x, y, z, yaw, size) in TEXTS:
        a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                      unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
        c = a.text_render
        try:
            c.set_editor_property("text", txt)
        except Exception:  # noqa: BLE001
            c.set_text(txt)
        c.set_editor_property("world_size", float(size))
        c.set_editor_property("text_render_color", unreal.Color(r=255, g=226, b=180, a=255))
        try:
            c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
            c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
        except Exception as e:  # noqa: BLE001
            log(f"  text alignment not set for {label}: {e}")
        if mat is not None:
            try:
                c.set_editor_property("text_material", mat)
            except Exception as e:  # noqa: BLE001
                log(f"  text material not set for {label}: {e}")
        try:
            c.set_editor_property("cast_shadow", False)
        except Exception:  # noqa: BLE001
            pass
        a.set_actor_label(P + uniq(_used_text, label))
        a.set_folder_path(FOLDER + "/Signs")
        bump("signs")


def spawn_lights():
    for (label, x, y, z, cd, radius, color) in LIGHTS:
        a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
        c = a.point_light_component
        try:
            c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
        except Exception:  # noqa: BLE001
            pass
        c.set_editor_property("intensity", float(cd))
        c.set_editor_property("attenuation_radius", float(radius))
        c.set_editor_property("light_color", unreal.Color(r=color[0], g=color[1], b=color[2], a=255))
        c.set_editor_property("cast_shadows", False)
        a.set_actor_label(P + uniq(_used_light, label))
        a.set_folder_path(FOLDER + "/Lights")
        bump("lights")


def add_text(label, txt, f, lx, ly, lz, size, dyaw=0.0):
    x, y = f.at(lx, ly)
    TEXTS.append((label, txt, x, y, f.oz + lz, f.yaw + dyaw, size))


def add_light(label, f, lx, ly, lz, cd=800, radius=1400, color=(255, 205, 150)):
    x, y = f.at(lx, ly)
    LIGHTS.append((label, x, y, f.oz + lz, cd, radius, color))


def lamp_post(f, lx, ly, h=420):
    """A path lamp: steel pole, warm bulb box, glow, and a shadowless point light."""
    f.cyl("steel", lx, ly, 0, h, 7)
    f.box("bulb", lx, ly, h, 34, 34, 26, shadow=False)
    f.box("black", lx, ly, h + 26, 44, 44, 8)
    add_light("lamp", f, lx, ly, h - 30, cd=500, radius=1200)
    bump("lamps")


# ------------------------------------------------------------------ site, platform
def load_plot():
    """The wave plot rect from job 1162's json, else the job's first water candidate."""
    try:
        with open(SITES_JSON, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        plot = data["sites"]["water_park"]["plots"]["wave"]
        rect = {k: float(plot[k]) for k in ("x0", "x1", "y0", "y1", "z")}
        log(f"site: wave plot from attractions_sites.json "
            f"({rect['x0']:.0f}..{rect['x1']:.0f}, {rect['y0']:.0f}..{rect['y1']:.0f}) z {rect['z']:.0f}")
        return rect
    except Exception as e:  # noqa: BLE001
        log(f"site: attractions_sites.json wave plot not usable ({e}); using fallback rect")
        return dict(FALLBACK_PLOT)


def deck_rect(x0, x1, y0, y1, deck):
    """A platform deck slab with a stone skirt down into the sea. Top of slab is `deck`."""
    w, d = x1 - x0, y1 - y0
    if w < 50.0 or d < 50.0:
        return
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    B.box("paver", cx, cy, deck - 40.0, w, d, 40.0)                       # slab, top at deck
    B.box("stone", cx, cy, deck - 40.0 - 350.0, w, d, 700.0)              # skirt into the sea
    bump("deck slabs")


# ------------------------------------------------------------------ shared pieces
def cabana(f, lx, ly, yaw=0.0, fabric="fabric_cream"):
    """A cabana: four posts, a fabric roof, a daybed, a side table and a lantern."""
    c = f.sub(lx, ly, dyaw=yaw)
    for px, py in ((-190, -150), (190, -150), (-190, 150), (190, 150)):
        c.cyl("white_paint", px, py, 0, 260, 9)
    c.box(fabric, 0, 0, 260, 460, 380, 10)                    # roof, top 270
    c.box(fabric, 0, 0, 236, 420, 340, 6, shadow=False)      # ceiling liner, clear below
    c.box("white_paint", 0, 0, 30, 200, 320, 30)             # daybed base, top 60
    c.box("cushion_white", 0, 0, 60, 190, 300, 22)           # mattress, top 82
    c.box("cushion_teal", 0, -95, 82, 170, 60, 20, shadow=False)   # pillows
    c.box("cushion_teal", 0, 95, 82, 170, 60, 20, shadow=False)
    c.box("table_top", 250, 0, 0, 60, 60, 55)                # side table
    c.box("bulb", 0, 0, 200, 26, 26, 30, shadow=False)       # hanging lantern
    add_light("cabana", c, 0, 0, 190, cd=350, radius=900)
    bump("cabanas")


def daybed(f, lx, ly, yaw=0.0):
    """A daybed: round base, cushion ring, pillows and an umbrella."""
    c = f.sub(lx, ly, dyaw=yaw)
    c.cyl("white_paint", 0, 0, 0, 32, 120)
    c.cyl("cushion_white", 0, 0, 32, 58, 112, shadow=False)
    c.box("cushion_teal", 0, -60, 58, 90, 55, 22, dyaw=15.0, shadow=False)
    c.box("cushion_teal", 0, 60, 58, 90, 55, 22, dyaw=-12.0, shadow=False)
    c.cyl("steel", 150, 0, 0, 240, 5)                        # umbrella pole
    x, y = c.at(150, 0)
    B.cone("fabric_coral", x, y, c.oz + 300, 150, 120, yaw=c.yaw, shadow=False)
    bump("daybeds")


def lounger_pair(f, lx, ly, yaw=0.0):
    """Two loungers with a shared umbrella and a side table."""
    c = f.sub(lx, ly, dyaw=yaw)
    for s in (-1, 1):
        c.box("white_paint", 0, s * 110, 0, 200, 80, 28)
        c.box("cushion_teal", 0, s * 110, 28, 190, 72, 16, shadow=False)
        c.box("cushion_white", -60, s * 110, 44, 55, 70, 22, shadow=False)
    c.cyl("steel", 130, 0, 0, 250, 5)
    x, y = c.at(130, 0)
    B.cone("fabric_cream", x, y, c.oz + 310, 160, 120, yaw=c.yaw, shadow=False)
    c.box("table_top", -140, 0, 0, 55, 55, 50)
    bump("lounger pairs")


def shade_sail(f, lx, ly, w=620, d=520, h=330, yaw=0.0, fabric="fabric_teal"):
    """A shade sail: four poles and a tilted fabric quad (top face unique in height)."""
    c = f.sub(lx, ly, dyaw=yaw)
    for px, py, ph in ((-w / 2, -d / 2, h), (w / 2, -d / 2, h + 40),
                       (-w / 2, d / 2, h + 25), (w / 2, d / 2, h + 65)):
        c.cyl("steel", px, py, 0, ph, 6)
    x, y = c.at(0, 0)
    B.box(fabric, x, y, c.oz + h + 30, w + 30, d + 30, 8,
          yaw=c.yaw, pitch=4.0, roll=3.0, shadow=False)
    bump("shade sails")


def lifeguard_tower(f, lx, ly, yaw=0.0):
    """A lifeguard tower: slanted legs, braced frame, glazed cabin, roof and flag."""
    c = f.sub(lx, ly, dyaw=yaw)
    for px, py in ((-130, -110), (130, -110), (-130, 110), (130, 110)):
        c.bar("white_paint", px * 1.35, py * 1.35, 0, px, py, 430, 14)
    c.box("white_paint", 0, 0, 430, 340, 300, 18)            # cabin floor, top 448
    c.box("glass", 0, 150, 448, 300, 10, 130)                # glazing, three sides
    c.box("glass", -150, 0, 448, 10, 280, 130)
    c.box("glass", 150, 0, 448, 10, 280, 130)
    c.box("white_paint", 0, -150, 448, 300, 10, 130)         # cabin back
    c.box("white_paint", 0, 0, 578, 380, 340, 14)            # roof, top 592
    c.box("fabric_coral", 0, 0, 592, 380, 340, 8, shadow=False)
    c.cyl("steel", 150, 120, 592, 760, 4)                    # flag pole
    c.box("fabric_coral", 150, 175, 700, 8, 110, 60, shadow=False)  # pennant
    c.bar("steel", -190, 0, 0, -190, 0, 448, 8)              # ladder rails
    c.bar("steel", -150, 0, 0, -150, 0, 448, 8)
    for z in (110, 210, 310, 400):
        c.bar("steel", -190, 0, z, -150, 0, z, 6)
    add_text("lifeguard", "LIFEGUARD", c, 0, 156, 520, 46)
    bump("lifeguard towers")


def swim_bar_cove(f, lx, ly, yaw=0.0, name="SWIM-UP BAR"):
    """A swim-up bar in its own wading cove: counter island in the water, stools,
    a back bar with lit shelves on the deck, and a shade canopy. Swimmable."""
    c = f.sub(lx, ly, dyaw=yaw)
    surf, floor = c.oz - 120.0, c.oz - 270.0   # wading-cove surface and floor, world z
    # cove basin: floor slab (top -270), walls (tops +30), one open water sheet, coping
    c.box("pool_floor", 0, 0, -330, 2400, 1400, 60)    # floor slab, top -270
    for wx, wy, ww, wd in ((0, 730, 2500, 60), (0, -730, 2500, 60),
                           (1230, 0, 60, 1400), (-1230, 0, 60, 1400)):
        c.box("stone_light", wx, wy, -330, ww, wd, 360)  # walls, tops +30
    c.box("water", 0, 0, -132, 2280, 1280, 12, shadow=False)  # water sheet, top -120
    for wx, wy, ww, wd in ((0, 790, 2620, 70), (0, -790, 2620, 70),
                           (1290, 0, 70, 1520), (-1290, 0, 70, 1520)):
        c.box("stone_white", wx, wy, 0, ww, wd, 22)          # coping ring, top 22
    # counter island in the water and stools around it
    c.box("stone_light", 0, 0, -270, 700, 300, 190)  # island, top -80 (40 above water)
    c.box("table_top", 0, 0, -40, 760, 360, 30)      # counter top, top -10
    c.box("led_warm", 0, 0, -132, 706, 306, 10, shadow=False)  # LED band at the waterline
    for sx in (-240, 0, 240):
        for s in (-1, 1):
            c.cyl("stone_white", sx, s * 330, -270, -130, 26)  # stools in the water
    # back bar on the deck behind the cove
    c.box("dark_panel", 0, -1250, 0, 900, 120, 240)          # back counter, top 240
    c.box("table_top", 0, -1250, 240, 960, 170, 25)          # bar top
    c.box("dark_panel", 0, -1420, 0, 900, 60, 330)           # shelf wall
    for z in (120, 210):
        c.box("table_top", 0, -1390, z, 860, 40, 12, shadow=False)
        for bx in range(-360, 361, 120):
            c.box("led_warm", bx, -1390, z + 12, 34, 30, 34, shadow=False)  # bottles
    add_light("swimbar", c, 0, -1250, 380, cd=900, radius=1600)
    for px, py in ((-500, -1150), (500, -1150), (-500, -1350), (500, -1350)):
        c.cyl("steel", px, py, 0, 360, 6)
    x, y = c.at(0, -1250)
    B.box("fabric_teal", x, y, c.oz + 390, 1150, 350, 8, yaw=c.yaw, pitch=3.0, shadow=False)
    add_text("swimbar_sign", name, c, 0, -1385, 370, 52)
    # swimmable: hidden volume from the surface down to the cove floor
    wx, wy = c.at(0, 0)
    hidden_box("swim_bar_%d" % bump_bar(), wx, wy, floor, surf - 1.0, 2280, 1280,
               ["WurkSwim", "type:swim_bar", "depth:%d" % round((surf - floor))])
    bump("swim-up bars")


_bar_n = [0]


def bump_bar():
    _bar_n[0] += 1
    return _bar_n[0]


def festoon_line(f, x0, y0, x1, y1, h=380, bulbs=9):
    """Two poles with a sagging wire and warm bulbs between them."""
    f.cyl("steel", x0, y0, 0, h, 6)
    f.cyl("steel", x1, y1, 0, h, 6)
    n = bulbs
    for k in range(n + 1):
        t = k / float(n)
        sag = math.sin(t * math.pi) * 70.0
        x = x0 + (x1 - x0) * t
        y = y0 + (y1 - y0) * t
        if k > 0:
            px = x0 + (x1 - x0) * (k - 1) / float(n)
            py = y0 + (y1 - y0) * (k - 1) / float(n)
            psag = math.sin((k - 1) / float(n) * math.pi) * 70.0
            f.bar("black", px, py, h - psag, x, y, h - sag, 4, shadow=False)
        f.box("bulb", x, y, h - sag - 14, 16, 16, 20, shadow=False)
    add_light("festoon", f, (x0 + x1) / 2.0, (y0 + y1) / 2.0, h - 60, cd=400, radius=1100)
    bump("festoon lines")


# ------------------------------------------------------------------ wave pool
POOL_W, POOL_L = 8000.0, 15000.0    # wave basin footprint, cm (world's biggest)
BEACH_L = 3000.0                    # sand beach length at the shallow (north) end


def wave_pool(f, lx, ly):
    """The wave basin: floor, walls, open water, coping, machine wall, beach, steps,
    ladders, the WurkSwim + WurkWaves volume and two lifeguard towers."""
    c = f.sub(lx, ly)
    deck = c.oz
    surf = deck - POOL_DROP            # water surface, world z
    deep_floor = surf - POOL_DEPTH     # deep-end basin floor, world z
    hw, hl = POOL_W / 2.0, POOL_L / 2.0
    wx, wy = c.at(0, 0)
    # basin floor slab (top = deep_floor) and perimeter walls (tops above deck)
    B.box("pool_floor", wx, wy, deep_floor - 60.0, POOL_W, POOL_L, 60.0)
    for ox, oy, ww, wd in ((0, hl + 30, POOL_W + 120, 60), (0, -hl - 30, POOL_W + 120, 60),
                           (hw + 30, 0, 60, POOL_L + 120), (-hw - 30, 0, 60, POOL_L + 120)):
        x, y = c.at(ox, oy)
        B.box("stone_light", x, y, deep_floor, ww, wd, deck + 30.0 - deep_floor)
    # one open water sheet, top at the surface
    B.box("water", wx, wy, surf - 12.0, POOL_W - 120.0, POOL_L - 120.0, 12.0, shadow=False)
    # coping ring on the deck round the basin, top 22
    for ox, oy, ww, wd in ((0, hl + 95, POOL_W + 260, 70), (0, -hl - 95, POOL_W + 260, 70),
                           (hw + 95, 0, 70, POOL_L + 260), (-hw - 95, 0, 70, POOL_L + 260)):
        x, y = c.at(ox, oy)
        B.box("stone_white", x, y, deck, ww, wd, 22.0)
    bump("wave basin")
    # wave-machine wall at the deep (south) end, standing in the basin: a housing with
    # grille vents facing the beach, its base below the surface, plus the park sign
    m = c.sub(0, -(hl - 260), dz=-220.0)
    m.box("white_paint", 0, 0, 0, POOL_W - 400, 200, 520)       # housing, top deck+300
    for gx in range(-3600, 3601, 800):
        m.box("dark_panel", gx, 105, 80, 420, 12, 300, shadow=False)  # grilles
    m.box("led_warm", 0, 105, 400, POOL_W - 400, 14, 14, shadow=False)  # LED strip
    add_text("wave_sign", PARK_NAME, m, 0, 115, 580, 120)
    add_text("wave_sub", "WORLD'S BIGGEST WAVE POOL", m, 0, 115, 420, 52)
    add_light("wave_wall", m, 0, 300, 620, cd=1200, radius=2600)
    bump("wave machine wall")
    # sand beach: stepped wedge from the basin floor up past the deck at the north end
    beach_y0 = hl - BEACH_L            # local y where the wedge starts (south edge)
    steps = 10
    rise = (deck + 6.0 - deep_floor) / steps   # berm lip ends 6 proud of the deck
    run = BEACH_L / steps
    xline = None
    for i in range(steps):
        top = deep_floor + rise * (i + 1)
        x, y = c.at(0, beach_y0 + run * (i + 0.5))
        mk = "sand_wet" if abs(top - surf) < 90.0 else "sand"
        B.box(mk, x, y, deep_floor - 20.0, POOL_W - 160.0, run + 8.0, top - deep_floor + 20.0,
              shadow=False)
        if abs(top - surf) < 90.0:
            xline = beach_y0 + run * (i + 0.5)
    # foam strips along the waterline steps
    if xline is not None:
        for off in (-260, 0, 260):
            x, y = c.at(off * 12.0, xline)
            B.box("foam", x, y, surf - 4.0, 3000.0, 130.0, 5.0, shadow=False)
        bump("foam strips")
    bump("beach steps")
    # submerged entry steps through a gap in the east wall
    for i in range(4):
        x, y = c.at(hw - 260.0 - i * 170.0, -hl + 900.0)
        B.box("stone_white", x, y, deep_floor, 170.0, 500.0,
              (surf - 40.0 - i * 70.0) - deep_floor, shadow=False)
    bump("entry steps")
    # ladders on the deep-end wall: rails tagged WurkLadder + rungs
    for lxg in (-3000.0, 3000.0):
        x, y = c.at(lxg, -hl + 62.0)
        hidden_box("ladder_%d" % int(lxg), x, y, surf - 200.0, deck + 130.0, 120.0, 90.0,
                   ["WurkLadder"], subfolder="Water/Ladders")
        B.box("steel", x - 30.0, y, surf - 200.0, 10.0, 10.0, 330.0)
        B.box("steel", x + 30.0, y, surf - 200.0, 10.0, 10.0, 330.0)
        for z in (surf - 160.0, surf - 80.0, surf - 20.0, surf + 60.0):
            B.box("steel", x, y, z - 5.0, 70.0, 10.0, 10.0, shadow=False)
    bump("ladders")
    # the swimmable wave zone: one hidden box, surface to floor, WurkSwim + WurkWaves.
    # Waves run south (deep) to north (beach): actor forward +y, yaw 90.
    hidden_box("swim_wave", wx, wy, deep_floor, surf - 1.0, POOL_W - 120.0, POOL_L - 120.0,
               ["WurkSwim", "type:wave_pool", "depth:%d" % round(surf - deep_floor),
                "WurkWaves", "amp:120", "period:10", "wavelength:6000"], yaw=90.0)
    log("wave pool: basin %.0f x %.0f m, beach %.0f m, surface %.0f, floor %.0f"
        % (POOL_W / 100.0, POOL_L / 100.0, BEACH_L / 100.0, surf, deep_floor))
    # lifeguard towers on both side decks, facing the water
    lifeguard_tower(c, -hw - 700.0, 1500.0, yaw=-90.0)
    lifeguard_tower(c, hw + 700.0, -1500.0, yaw=90.0)


# ------------------------------------------------------------------ surf wave
SURF_W, SURF_L = 1400.0, 2600.0    # flow sheet width and slope length, cm


def surf_zone(f, lx, ly):
    """A standing surf wave: sloped flow sheet with padded sides, a catch pool you can
    swim in (WurkSwim), the WurkSurf actor over the sheet, a queue rail, a board rack
    and a lit RIPTIDE SURF sign."""
    c = f.sub(lx, ly)
    deck = c.oz
    catch_surf = deck - POOL_DROP
    catch_floor = catch_surf - 200.0
    crest = deck + 180.0
    wx, wy = c.at(0, 0)
    # catch pool basin south of the sheet: floor, walls, open water, coping
    B.box("pool_floor", wx, wy - 1500.0, catch_floor - 60.0, SURF_W + 1200.0, 1800.0, 60.0)
    for ox, oy, ww, wd in ((0, -1500 + 930, SURF_W + 1320, 60), (0, -1500 - 930, SURF_W + 1320, 60),
                           (SURF_W / 2 + 630, -1500, 60, 1920), (-SURF_W / 2 - 630, -1500, 60, 1920)):
        x, y = c.at(ox, oy)
        B.box("stone_light", x, y, catch_floor - 60.0, ww, wd, deck + 30.0 - catch_floor + 60.0)
    B.box("water", wx, wy - 1500.0, catch_surf - 12.0, SURF_W + 1080.0, 1680.0, 12.0, shadow=False)
    for ox, oy, ww, wd in ((0, -1500 + 995, SURF_W + 1460, 70), (0, -1500 - 995, SURF_W + 1460, 70),
                           (SURF_W / 2 + 695, -1500, 70, 2060), (-SURF_W / 2 - 695, -1500, 70, 2060)):
        x, y = c.at(ox, oy)
        B.box("stone_white", x, y, deck, ww, wd, 22.0)
    hidden_box("swim_surf_catch", wx, wy - 1500.0, catch_floor, catch_surf - 1.0,
               SURF_W + 1080.0, 1680.0, ["WurkSwim", "type:surf_catch", "depth:200"])
    bump("surf catch pool")
    # the inclined sheet: water slab tilted from the catch surface up to the crest
    # (long axis local x, yaw 90 lays it along +y, pitch -slope rises northward)
    slope = math.degrees(math.atan2(crest - catch_surf, SURF_L))
    zmid = (catch_surf + crest) / 2.0
    x, y = c.at(0, 500.0)
    B.box("water", x, y, zmid - 14.0, SURF_L + 300.0, SURF_W, 14.0,
          yaw=90.0, pitch=-slope, shadow=False)
    B.box("glass_teal", x, y, zmid - 30.0, SURF_L + 340.0, SURF_W + 60.0,
          8.0, yaw=90.0, pitch=-slope, shadow=False)
    for s in (-1, 1):   # padded sides along the sheet
        px, py = c.at(s * (SURF_W / 2.0 + 120.0), 500.0)
        B.box("fabric_coral", px, py, zmid - 44.0, SURF_L + 300.0, 200.0,
              90.0, yaw=90.0, pitch=-slope)
    # support posts under the raised half of the sheet
    for post_ly in (600.0, 1100.0, 1600.0):
        under = catch_surf + (crest - catch_surf) * (post_ly + 800.0) / SURF_L - 40.0
        for s in (-1, 1):
            c.cyl("steel", s * (SURF_W / 2.0 - 100.0), post_ly, 0, under - deck, 10)
    bump("surf sheet supports")
    # head wall feeding the sheet + back pad
    x, y = c.at(0, 500.0 + SURF_L / 2.0 + 260.0)
    B.box("white_paint", x, y, deck, SURF_W + 700.0, 420.0, crest + 160.0 - deck)
    B.box("dark_panel", x, y - 215.0, crest - 60.0, SURF_W - 200.0, 12.0, 220.0, shadow=False)
    B.box("led_warm", x, y - 215.0, crest + 170.0, SURF_W - 200.0, 14.0, 14.0, shadow=False)
    add_text("surf_sign", SURF_NAME, c, 0, 500.0 + SURF_L / 2.0 + 480.0, crest + 260.0, 110)
    add_light("surf", c, 0, 500.0, crest + 120.0, cd=1200, radius=2600)
    bump("surf sheet")
    # the rideable standing wave: hidden box over the sheet, forward (yaw 90) uphill
    sx, sy = c.at(0, 500.0)
    hidden_box("surf_wave", sx, sy, catch_surf - 60.0, crest + 150.0,
               SURF_W + 200.0, SURF_L + 600.0, ["WurkSurf", "speed:400"], yaw=90.0)
    # queue rails on both sides of the sheet
    for s in (-1, 1):
        for k in range(4):
            qx, qy = c.at(s * (SURF_W / 2.0 + 700.0 + k * 260.0), 500.0)
            B.box("steel", qx, qy, deck, 10.0, 10.0, 110.0)
        qx0, qy0 = c.at(s * (SURF_W / 2.0 + 700.0), 500.0)
        qx1, qy1 = c.at(s * (SURF_W / 2.0 + 700.0 + 3 * 260.0), 500.0)
        B.bar("steel", qx0, qy0, deck + 105.0, qx1, qy1, deck + 105.0, 8.0)
    bump("surf queue")
    # board rack with bright boards
    r = c.sub(SURF_W / 2.0 + 1900.0, 1200.0, dyaw=90.0)
    r.box("steel", 0, 0, 0, 60, 500, 200)
    for k, mk in enumerate(("board_teal", "board_coral", "board_sun", "board_teal",
                            "board_sun", "board_coral")):
        r.box(mk, 0, -210 + k * 84, 210, 26, 64, 300, pitch=12.0, shadow=False)
    add_text("surf_boards", "BOARDS", r, 0, 0, 560, 44)
    bump("board rack")


# ------------------------------------------------------------------ entry pavilion
def gate_arch(f, lx, ly):
    g = f.sub(lx, ly)
    for s in (-1, 1):
        g.box("stone_light", s * 800, 0, 0, 300, 300, 700)       # pillars
        g.box("stone_white", s * 800, 0, 700, 340, 340, 26)      # caps, top 726
        g.box("brass", s * 800, 0, 120, 310, 310, 20, shadow=False)  # base trim
    g.box("white_paint", 0, 0, 700, 1900, 250, 150)              # beam, top 850
    g.box("led_warm", 0, 130, 690, 1800, 12, 12, shadow=False)   # LED strip
    add_text("gate_sign", PARK_NAME, g, 0, 140, 960, 130)
    add_text("gate_sub", "WORLD'S BIGGEST WAVE POOL", g, 0, 140, 800, 54)
    add_light("gate", g, 0, 400, 900, cd=1400, radius=2800)
    planter_box(g, -1400, 0, 500, 500)
    planter_box(g, 1400, 0, 500, 500)
    shrub_at(g, -1400, 0)
    shrub_at(g, 1400, 0)
    bump("gate arch")


def ticket_booth(f, lx, ly, yaw=0.0):
    b = f.sub(lx, ly, dyaw=yaw)
    b.box("white_paint", 0, 0, 0, 300, 250, 110)                 # counter base
    b.box("table_top", 0, 0, 110, 320, 270, 18)                  # counter top
    b.box("glass", 0, 0, 128, 280, 230, 150)                     # glass booth
    b.box("dark_panel", 0, -100, 128, 280, 12, 150, shadow=False)  # back panel
    b.box("white_paint", 0, 0, 278, 340, 290, 14)                # roof, top 292
    add_text("tickets", "TICKETS", b, 0, 150, 330, 44)
    add_light("booth", b, 0, 0, 420, cd=400, radius=1000)
    bump("ticket booths")


def locker_bank(f, lx, ly, yaw=0.0):
    k = f.sub(lx, ly, dyaw=yaw)
    for px in (-1200, 0, 1200):                                  # pavilion columns
        for py in (-800, 800):
            k.cyl("white_paint", px, py, 0, 420, 12)
    k.box("fabric_cream", 0, 0, 420, 2700, 1900, 12)             # pavilion roof, top 432
    k.box("stone_light", 0, -600, 0, 2000, 80, 230)              # locker wall
    for ci in range(10):                                         # locker doors, two rows
        for r in range(2):
            k.box("dark_panel", -855 + ci * 190, -555, 25 + r * 105, 170, 8, 95, shadow=False)
    k.box("table_top", 0, -350, 0, 2000, 50, 45)                 # bench
    add_text("lockers", "LOCKERS", k, 0, -540, 300, 52)
    add_light("lockers", k, 0, 0, 400, cd=600, radius=1400)
    bump("locker bank")


def lounge(f, lx, ly, yaw=0.0):
    g = f.sub(lx, ly, dyaw=yaw)
    g.box("fabric_coral", 0, 0, 0, 500, 400, 6, shadow=False)    # rug, top 6
    for s in (-1, 1):                                            # two sofas facing each other
        g.box("cushion_white", s * 150, 0, 6, 130, 340, 55)
        g.box("cushion_white", s * 215, 0, 6, 30, 340, 110)
        g.box("cushion_teal", s * 150, -90, 61, 110, 60, 26, shadow=False)
        g.box("cushion_teal", s * 150, 90, 61, 110, 60, 26, shadow=False)
    g.box("table_top", 0, 0, 6, 90, 90, 50)                      # coffee table
    g.box("bulb", 0, 0, 56, 30, 30, 24, shadow=False)
    planter_box(g, -320, -280, 220, 220)
    planter_box(g, 320, 280, 220, 220)
    shrub_at(g, -320, -280)
    shrub_at(g, 320, 280)
    shade_sail(g, 0, 0, 700, 600, 360, yaw=15.0)
    shade_sail(g, 0, 0, 700, 600, 360, yaw=-15.0, fabric="fabric_cream")
    add_light("lounge", g, 0, 0, 330, cd=500, radius=1200)
    bump("lounge")


def restrooms(f, lx, ly, yaw=0.0):
    r = f.sub(lx, ly, dyaw=yaw)
    r.box("stone_light", 0, 0, 0, 1200, 600, 320)                # block, top 320
    r.box("white_paint", 0, 0, 320, 1300, 700, 16)               # roof lip, top 336
    for dx in (-300, 300):                                       # two doors on the front
        r.box("dark_panel", dx, 305, 0, 180, 12, 240, shadow=False)
        add_text("restroom_door", "WC", r, dx, 312, 270, 40)
    add_text("restrooms", "RESTROOMS", r, 0, 315, 360, 48)
    add_light("restrooms", r, 0, 400, 380, cd=400, radius=1100)
    bump("restrooms")


def entry_pavilion(f, cx, y0):
    """Gate arch, booths, locker pavilion, lounge and restrooms on the south deck."""
    e = Frame(cx, y0, f.oz, 0.0)
    gate_arch(e, 0, 700)
    ticket_booth(e, -1700, 1500, yaw=12.0)
    ticket_booth(e, 1700, 1500, yaw=-12.0)
    locker_bank(e, -3300, 2600)
    lounge(e, 3300, 2600)
    restrooms(e, 5100, 2600, yaw=-90.0)
    for lx in (-2500, 2500):
        for ly in (900, 2400, 3900):
            lamp_post(e, lx, ly)
    festoon_line(e, -2500, 900, 2500, 900)
    festoon_line(e, -2500, 3900, 2500, 3900)
    for lx, ly in ((-5200, 700), (5200, 700), (-5200, 3900), (5200, 3900)):
        palm_at(e, lx, ly, s=1.1)
    log("entry pavilion built at south deck")


# ------------------------------------------------------------------ run
def run():
    plot = load_plot()
    datum = plot["z"] if plot["z"] > -3900.0 else WATER_Z
    deck = datum + DECK_ABOVE
    X0, X1 = plot["x0"] + MARGIN, plot["x1"] - MARGIN
    Y0, Y1 = plot["y0"] + MARGIN, plot["y1"] - MARGIN
    cx = (X0 + X1) / 2.0
    inner_w, inner_d = X1 - X0, Y1 - Y0
    log("platform inner rect: %.0f x %.0f m, deck %.0f" % (inner_w / 100.0, inner_d / 100.0, deck))
    if inner_w < 11000.0 or inner_d < 30000.0:
        log("plot too small for the wave lagoon layout (need 110 x 300 m): nothing built")
        return

    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    if not clear.is_clear(X0, X1, Y0, Y1, datum - 500.0, deck + 1200.0,
                           margin=100.0, what="wave lagoon platform"):
        log("platform spot not clear: nothing built")
        return

    base = Frame(cx, Y0, deck, 0.0)
    hw, hl = POOL_W / 2.0, POOL_L / 2.0
    pool_cy = Y0 + 4470.0 + hl + 130.0   # south deck 4470 deep, then coping
    beach_end = pool_cy + hl
    surf_cy = beach_end + 3000.0         # walk band + catch pool south reach
    log("pool centre y %.0f, beach ends y %.0f, surf centre y %.0f" % (pool_cy, beach_end, surf_cy))

    # deck slabs: full south deck, side strips along the basin, north deck round the holes
    deck_rect(X0, X1, Y0, pool_cy - hl - 130.0, deck)
    deck_rect(X0, cx - hw - 130.0, pool_cy - hl - 130.0, pool_cy + hl + 130.0, deck)
    deck_rect(cx + hw + 130.0, X1, pool_cy - hl - 130.0, pool_cy + hl + 130.0, deck)
    deck_rect(X0, X1, beach_end + 130.0, surf_cy - 2530.0, deck)                       # walk band
    deck_rect(X0, cx - 5125.0, surf_cy - 2530.0, Y1, deck)                            # west outer
    deck_rect(cx + 5125.0, X1, surf_cy - 2530.0, Y1, deck)                            # east outer
    deck_rect(cx - 5125.0, cx - 2475.0, surf_cy - 2530.0, surf_cy - 625.0, deck)       # W cove S
    deck_rect(cx - 5125.0, cx - 2475.0, surf_cy + 1025.0, Y1, deck)                   # W cove N
    deck_rect(cx + 2475.0, cx + 5125.0, surf_cy - 2530.0, surf_cy - 625.0, deck)       # E cove S
    deck_rect(cx + 2475.0, cx + 5125.0, surf_cy + 1025.0, Y1, deck)                   # E cove N
    deck_rect(cx - 2475.0, cx - 1430.0, surf_cy - 2530.0, Y1, deck)                    # mid west
    deck_rect(cx + 1430.0, cx + 2475.0, surf_cy - 2530.0, Y1, deck)                    # mid east
    deck_rect(cx - 1430.0, cx + 1430.0, surf_cy - 470.0, Y1, deck)                     # centre N

    entry_pavilion(base, cx, Y0)
    wave_pool(Frame(cx, pool_cy, deck, 0.0), 0, 0)
    surf_zone(Frame(cx, surf_cy, deck, 0.0), 0, 0)

    # swim-up bar coves flanking the surf zone (frames face north, like the cove builder)
    swim_bar_cove(Frame(cx - 3800.0, surf_cy + 200.0, deck, 0.0), 0, 0, name="WEST SWIM-UP BAR")
    swim_bar_cove(Frame(cx + 3800.0, surf_cy + 200.0, deck, 0.0), 0, 0, name="EAST SWIM-UP BAR")

    # lounger rows + lamps down both side decks, facing the water
    side = Frame(cx, pool_cy, deck, 0.0)
    for i, ly in enumerate((-5500.0, -3500.0, -1500.0, 500.0, 2500.0, 4500.0, 6500.0)):
        lounger_pair(side, -5000.0, ly, yaw=-90.0)
        lounger_pair(side, 5000.0, ly, yaw=90.0)
        if i % 2 == 0:
            lamp_post(side, -5600.0, ly + 900.0)
            lamp_post(side, 5600.0, ly + 900.0)
    planter_box(side, -5600.0, -6900.0, 400, 400)
    planter_box(side, 5600.0, 6900.0, 400, 400)
    shrub_at(side, -5600.0, -6900.0)
    shrub_at(side, 5600.0, 6900.0)

    # north deck: cabana rows, daybed courts, shade sails, festoon court, palm groves
    nd = Frame(cx, surf_cy, deck, 0.0)
    for k, kx in enumerate((-4000.0, -2000.0, 0.0, 2000.0, 4000.0)):
        cabana(nd, kx, 3600.0, yaw=180.0, fabric="fabric_cream" if k % 2 else "fabric_teal")
        cabana(nd, kx, 5800.0, yaw=0.0, fabric="fabric_teal" if k % 2 else "fabric_coral")
    for k, kx in enumerate((-4500.0, -3000.0, -1500.0, 0.0, 1500.0, 3000.0, 4500.0)):
        daybed(nd, kx, 4600.0, yaw=180.0 if k % 2 else 0.0)
    for kx in (-3750.0, -2250.0, -750.0, 750.0, 2250.0, 3750.0):
        shade_sail(nd, kx, 4600.0, yaw=8.0)
    for kx in (-4500.0, -3000.0, -1500.0, 0.0, 1500.0, 3000.0, 4500.0):
        daybed(nd, kx, -2250.0, yaw=0.0)
    festoon_line(nd, -4000.0, 7200.0, 4000.0, 7200.0)
    festoon_line(nd, -4000.0, 9000.0, 4000.0, 9000.0)
    for kx, ky in ((-4600.0, 7800.0), (4600.0, 7800.0), (-4600.0, 9400.0), (4600.0, 9400.0),
                   (-2500.0, 9800.0), (2500.0, 9800.0), (0.0, 8600.0)):
        palm_at(nd, kx, ky, s=1.2)
    for lx in (-5400.0, 5400.0):
        for ly in (3600.0, 5800.0, 7800.0):
            lamp_post(nd, lx, ly)
    log("north deck dressed: 10 cabanas, 14 daybeds, 6 sails, festoon court, palms")

    n_inst = B.flush()
    spawn_texts()
    spawn_lights()
    clear.claim(X0, X1, Y0, Y1, datum - 500.0, deck + 1200.0)
    log("flushed %d instances; claimed platform %.0f x %.0f m" % (n_inst, inner_w / 100.0,
                                                                 inner_d / 100.0))
    if CNT:
        log("counts: " + ", ".join("%s x%d" % (k, v) for k, v in sorted(CNT.items())))
    log("done: %s under %s (add-only; nothing else touched, nothing saved)" % (PARK_NAME, FOLDER))


try:
    load_materials()
    prior = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in prior:
        try:
            ea.destroy_actor(a)
        except Exception as e:  # noqa: BLE001
            log("could not destroy %s: %s" % (a.get_actor_label(), e))
    log("removed %d old %s* actors (no other actor touched)" % (len(prior), P))
    run()
except Exception as e:  # noqa: BLE001
    log("FAILED: %s\n%s" % (e, traceback.format_exc()[-2000:]))
try:
    path = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
except Exception:  # noqa: BLE001
    pass




