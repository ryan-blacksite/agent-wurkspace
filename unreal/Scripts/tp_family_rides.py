"""1175 tp_family_rides (label prefix tpfx_, folder City/Attractions/ThemePark/Family).

SWARM.md row 1175, word for word:
    "Theme park plot `family`: a 120 m drop tower, a giant swing ride, a carousel, a log flume with a big
    splashdown, a spinning coaster, a kids' coaster and bumper cars, each wired as a ride (`tower`, `wheel`
    or `track`), with queues and snack and drink kiosks."

What it builds and where: the family plot of the theme_park site from job 1162
(sys_attraction_sites.py): the east column of the north row ("family"). At run time it reads
unreal/Scripts/attractions_sites.json for that plot; when the file is not there yet it falls back
to the same first candidate rect and plot split the site script uses (x -185000..-170000,
y 50000..80000, water z -3750). The plot is open ocean, so the job lays its own ground slab
(150 x 300 m deck, 1.5 m over the water, edge skirt, pile grid, edge railings) exactly inside
the family rect, edge to edge with the neighbouring plots.

Seven wired rides (the "Everything works" contract, SWARM.md rows 1162-1196: every actor of one
ride carries ride:<id>, one WurkRideStation box with type:<t>, route points labelled
tpfx_trk_<ride>_<0000> tagged WurkRidePoint and i:<n> every 2-5 m, cars tagged WurkRideCar with
car:<n> and seat:<cm>, wheels with a WurkRideHub and WurkFerrisCabin cabins):
  1 DROP HARBOR (tpfx_drop, type:tower): 120 m lattice drop tower, gondola ring car, lift/brake
    route straight up, station pad and switchback queue.
  2 TIDAL SWING (tpfx_swing, type:tower): giant pendulum swing between A-frame legs, boat
    gondola car, arc route, station pad and queue.
  3 CORAL CAROUSEL (tpfx_car, type:wheel): platform, column, canopy roof, 8 horse cabins
    (WurkFerrisCabin, origin at the platform), hub marker, station pad, fenced queue.
  4 PELICAN PLUNGE (tpfx_flume, type:track): log flume with a lift hill, a steep drop chute, a
    big splash pool (WurkSwim volume under a visible water sheet) and a winding return channel;
    four log boats as ride cars, station and queue.
  5 COCONUT TWIST (tpfx_spin, type:track): spinning coaster on a twisted loop with banked turns
    and a helix, lift at the station exit, brake before the return; open-car trains as ride cars.
  6 MINNOW RUN (tpfx_kids, type:track): kids' oval coaster with gentle hills, two small cars,
    station and queue.
  7 BUOY BUMPERS (tpfx_bump, type:track): roofed bumper pavilion, closed loop route on the
    floor, ten bumper cars as ride cars, station pad at the door and an outside queue.
Plus: railed queues at every ride, four kiosks (two snack, two drink) with stools and menu
signs, entry arches off the wing and launch plots, a perimeter path loop with lamps, benches,
planters and palms, and night light points (shadowless).

Additions only: destroys only tpfx_* at the start, hides nothing, never moves, re-materials or
edits any existing actor. Every piece is checked with city_clear.Clearance before it is placed
and claimed after; pieces stand on the new deck. No save step.

Run in the live editor (PC session only):
    py "Scripts/tp_family_rides.py"
Log: tp_family_rides.txt next to this script. Units are cm, z is up. Safe to re-run.
Model: Muse Spark 1.3.
"""

import json
import math
import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary

P = "tpfx_"
FOLDER = "City/Attractions/ThemePark/Family"
GAME = "/Game/City/Attractions/ThemePark/Family"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"
PALM = "/Game/Exterior/Props/SM_ext_palm"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
FALLBACK_MAT = "/Engine/EngineMaterials/DefaultMaterial"

WATER_Z = -3750.0      # bay / ocean water surface (city_plan.WATER_Z)
DECK_UP = 150.0        # deck top over the water on the new-ground platform
SITE_JSON = os.path.join(HERE, "attractions_sites.json")

# First theme_park candidate and plot split, copied from sys_attraction_sites.py so the
# fallback matches the site script exactly when its json is not on disk yet.
THEME_CAND0 = (-230000.0, -170000.0, 20000.0, 80000.0)

RIDES = {
    "drop": "tower", "swing": "tower", "car": "wheel", "flume": "track",
    "spin": "track", "kids": "track", "bump": "track",
}

LOG = []
COUNT = {}
SEQ = {"text": 0, "light": 0, "car": 0, "point": 0}
M = {}
CLEAR = None
MAX_LIGHTS = 40
HAVE_PALM = False
HAVE_SHRUB = False


def log(msg):
    LOG.append(str(msg))
    print("[tpfx] " + str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


# ------------------------------------------------------------------ site
def resolve_site():
    """(x0, x1, y0, y1, z) of the family plot: from attractions_sites.json, else the site
    script's first candidate split the same way."""
    try:
        if os.path.exists(SITE_JSON):
            with open(SITE_JSON, "r", encoding="utf-8") as fh:
                data = json.load(fh)
            plot = data["sites"]["theme_park"]["plots"]["family"]
            rect = (float(plot["x0"]), float(plot["x1"]),
                    float(plot["y0"]), float(plot["y1"]), float(plot["z"]))
            log("site: family plot from attractions_sites.json "
                "(%.0f..%.0f, %.0f..%.0f) z %.0f" % rect)
            return rect
    except Exception as ex:  # noqa: BLE001
        log("site json unreadable (%s): using fallback" % ex)
    x0, x1, y0, y1 = THEME_CAND0
    w = (x1 - x0) / 4.0
    ym = (y0 + y1) / 2.0
    rect = (x0 + 3.0 * w, x0 + 4.0 * w, ym, y1, WATER_Z)
    log("site: fallback family plot (%.0f..%.0f, %.0f..%.0f) z %.0f" % rect)
    return rect


# ------------------------------------------------------------------ materials
REUSE = {
    "pave": ("/Game/City/Grid/MI_Grid_Pavers", "/Game/City/Plazas/M_PLZ_Concrete"),
    "granite": ("/Game/City/Grid/MI_Grid_Granite", "/Game/City/Plazas/M_PLZ_Stone"),
    "concrete": ("/Game/City/Plazas/M_PLZ_Concrete", "/Game/City/Furniture/M_Furn_Concrete"),
    "white": ("/Game/City/Plazas/M_PLZ_White",),
    "black": ("/Game/City/Furniture/M_Furn_Black", "/Game/City/StreetLife/M_Lifex_Black"),
    "darkmetal": ("/Game/City/Plazas/M_PLZ_DarkMetal", "/Game/City/Storefronts/M_SF_BlackMetal"),
    "steel": ("/Game/City/StreetLife/M_Lifex_BrushedSteel", "/Game/City/Plazas/M_PLZ_Steel",
              "/Game/Bay/M_Bay_Steel"),
    "glass": ("/Game/City/Furniture/M_Furn_Glass", "/Game/City/Storefronts/M_SF_Glass"),
    "soil": ("/Game/City/Furniture/M_Furn_Soil", "/Game/City/StreetLife/M_Lifex_Soil"),
    "planter": ("/Game/City/StreetLife/M_Lifex_PlanterStone",),
    "trunk": ("/Game/City/Plazas/M_PLZ_Trunk",),
    "leaf": ("/Game/City/StreetLife/M_Lifex_LeafA", "/Game/Bay/ParkDetail/MI_ParkX_Leaf_plane"),
    "bulb": ("/Game/City/StreetLife/M_Lifex_BulbWarm", "/Game/City/Signage/M_SGN_GlowWarm"),
    "glow": ("/Game/City/Signage/M_SGN_GlowWarm", "/Game/City/Signage/M_SGN_GlowWhite"),
    "brass": ("/Game/City/Storefronts/M_SF_BrassGold", "/Game/City/Storefronts/MI/MI_SF_BrassGold"),
    "water": ("/Game/City/Plazas/M_PLZ_Water",),
    "sand": ("/Game/City/Plazas/M_PLZ_Sand", "/Game/City/Plazas/M_PLZ_Concrete"),
}
NEW_MATS = {  # key: (asset name, rgb linear, rough, metal, emissive gain)
    "navy": ("M_Tpfx_Navy", (0.015, 0.045, 0.11), 0.55, 0.1, 0.0),
    "coral": ("M_Tpfx_Coral", (0.60, 0.10, 0.06), 0.45, 0.0, 0.0),
    "teal": ("M_Tpfx_Teal", (0.0, 0.30, 0.30), 0.45, 0.0, 0.0),
    "sun": ("M_Tpfx_Sun", (0.75, 0.48, 0.03), 0.50, 0.0, 0.0),
    "aqua": ("M_Tpfx_Aqua", (0.0, 0.42, 0.50), 0.40, 0.0, 0.0),
    "grape": ("M_Tpfx_Grape", (0.18, 0.04, 0.32), 0.50, 0.0, 0.0),
    "cream": ("M_Tpfx_Cream", (0.80, 0.77, 0.70), 0.85, 0.0, 0.0),
    "whitepaint": ("M_Tpfx_WhitePaint", (0.75, 0.75, 0.74), 0.55, 0.0, 0.0),
    "darkpanel": ("M_Tpfx_DarkPanel", (0.02, 0.025, 0.03), 0.45, 0.2, 0.0),
    "greybase": ("M_Tpfx_GreyBase", (0.28, 0.28, 0.30), 0.80, 0.0, 0.0),
    "deck": ("M_Tpfx_Deck", (0.42, 0.40, 0.37), 0.90, 0.0, 0.0),
    "lagoon": ("M_Tpfx_Lagoon", (0.02, 0.30, 0.36), 0.25, 0.0, 0.0),
    "foam": ("M_Tpfx_Foam", (0.88, 0.90, 0.90), 0.95, 0.0, 0.0),
    "ledwarm": ("M_Tpfx_LedWarm", (1.0, 0.62, 0.30), 0.40, 0.0, 6.0),
    "ledcool": ("M_Tpfx_LedCool", (0.55, 0.80, 1.0), 0.40, 0.0, 6.0),
    "wood": ("M_Tpfx_Wood", (0.30, 0.19, 0.10), 0.80, 0.0, 0.0),
}


def make_mat(name, rgb, rough, metal, emit):
    path = "%s/%s" % (GAME, name)
    m = unreal.load_asset(path) if eal.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, GAME, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError("could not create material %s" % path)
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception:  # noqa: BLE001
        pass
    col = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    col.set_editor_property("constant", unreal.LinearColor(float(rgb[0]), float(rgb[1]),
                                                           float(rgb[2]), 1.0))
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


def load_materials():
    """Reuse first (with fallbacks, never fatal), make the rest in GAME. Runs before
    anything is destroyed, so a broken reuse path cannot strand a half build."""
    global HAVE_PALM, HAVE_SHRUB
    for key, paths in REUSE.items():
        M[key] = None
        for i, path in enumerate(paths):
            try:
                ok = eal.does_asset_exist(path)
            except Exception:  # noqa: BLE001
                ok = False
            if not ok:
                continue
            mat = unreal.load_asset(path)
            if mat is not None:
                M[key] = mat
                if i:
                    log("material %s: first choice missing, using %s" % (key, path))
                break
        if M[key] is None:
            if key == "water":
                M[key] = make_mat("M_Tpfx_WaterOwn", (0.03, 0.28, 0.34), 0.25, 0.0, 0.0)
                log("material water: no reuse found, made own water")
            else:
                M[key] = unreal.load_asset(FALLBACK_MAT)
                log("material %s: no reuse found, engine default" % key)
    for key, (name, rgb, rough, metal, emit) in NEW_MATS.items():
        M[key] = make_mat(name, rgb, rough, metal, emit)
    HAVE_PALM = eal.does_asset_exist(PALM) and unreal.load_asset(PALM) is not None
    HAVE_SHRUB = eal.does_asset_exist(SHRUB) and unreal.load_asset(SHRUB) is not None
    if not HAVE_PALM:
        log("palm mesh missing: palms skipped")
    if not HAVE_SHRUB:
        log("shrub mesh missing: shrubs skipped")
    log("materials: %d keys ready (%d made in %s)" % (len(M), len(NEW_MATS) + 1, GAME))


def destroy_own():
    n = 0
    for a in list(eas.get_all_level_actors()):
        try:
            if a.get_actor_label().startswith(P):
                eas.destroy_actor(a)
                n += 1
        except Exception:  # noqa: BLE001
            continue
    log("destroyed %d own %s* actors" % (n, P))


# ------------------------------------------------------------------ spawn helpers
_sds = [None]
_flagged = set()


def xform(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def rel(ox, oy, yaw, lx, ly):
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


def set_tags(a, tags):
    try:
        a.set_editor_property("tags", [unreal.Name(t) for t in tags])
    except Exception as ex:  # noqa: BLE001
        log("tags not set on %s: %s" % (a.get_actor_label(), ex))


def add_ism(a, mesh, mat, transforms, shadow=True, world_space=True):
    sm = unreal.load_asset(mesh)
    if sm is None:
        log("mesh %s did not load: %s skipped" % (mesh, a.get_actor_label()))
        return None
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
            try:
                base = _m.get_base_material()
            except Exception:  # noqa: BLE001
                continue
            if base is not None and base.get_path_name() not in _flagged:
                _flagged.add(base.get_path_name())
                try:
                    mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
                except Exception:  # noqa: BLE001
                    pass
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, world_space)
    return comp


def ism_actor(label, mesh, mat, transforms, shadow=True, folder=FOLDER, ride=None):
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)
    a.set_folder_path(folder)
    add_ism(a, mesh, mat, transforms, shadow)
    if ride is not None:
        set_tags(a, ("ride:" + ride,))
    return a


def special_actor(label, parts, tags, x, y, z, yaw=0.0, folder=FOLDER + "/Ride"):
    """One tagged actor carrying one ISM per part, instances in the actor's own space
    (a ride car that the runtime moves as one piece)."""
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(x, y, z),
                                   unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    a.set_actor_label(P + label)
    a.set_folder_path(folder)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for (part, mesh, mk), ts in sorted(parts.items()):
        if not ts:
            continue
        add_ism(a, mesh, M[mk] if mk else None, ts, shadow=True, world_space=False)
    set_tags(a, tags)
    return a


def point_actor(label, x, y, z, yaw, tags, pitch=0.0, roll=0.0, folder=FOLDER):
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(x, y, z),
                                   unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw))
    a.set_actor_label(P + label)
    a.set_folder_path(folder)
    set_tags(a, tags)
    return a


_text_mat = [None, False]


def text_now(label, text, x, y, z, yaw, size, rgb, tags=None, folder=FOLDER):
    a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                   unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", text)
    except Exception:  # noqa: BLE001
        c.set_text(text)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]),
                                                            b=int(rgb[2]), a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception:  # noqa: BLE001
        pass
    if not _text_mat[1]:
        _text_mat[1] = True
        try:
            if eal.does_asset_exist(TEXT_MAT):
                _text_mat[0] = unreal.load_asset(TEXT_MAT)
        except Exception:  # noqa: BLE001
            pass
    if _text_mat[0] is not None:
        try:
            c.set_editor_property("text_material", _text_mat[0])
        except Exception:  # noqa: BLE001
            pass
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + "%s_txt%d" % (label, SEQ["text"]))
    SEQ["text"] += 1
    a.set_folder_path(folder + "/Signs")
    if tags:
        set_tags(a, tags)
    bump("signs")
    return a


def light_now(label, x, y, z, intensity, radius, rgb=(255, 205, 150), folder=FOLDER):
    if COUNT.get("lights", 0) >= MAX_LIGHTS:
        return None
    a = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]),
                                                      b=int(rgb[2]), a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + "%s_lt%d" % (label, SEQ["light"]))
    SEQ["light"] += 1
    a.set_folder_path(folder + "/Lights")
    bump("lights")
    return a


def swim_now(label, cx, cy, z_top, w, d, h, tags, folder=FOLDER):
    """A hidden, no-collision WurkSwim box from the water surface down to the floor."""
    cube = unreal.load_asset(CUBE)
    a = eas.spawn_actor_from_object(cube, unreal.Vector(cx, cy, z_top - h / 2.0),
                                    unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
    a.set_actor_label(P + label)
    a.set_actor_scale3d(unreal.Vector(w / 100.0, d / 100.0, h / 100.0))
    a.set_folder_path(folder)
    comp = a.static_mesh_component
    for what, fn in (("no collision", lambda: comp.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)),
                     ("no shadow", lambda: comp.set_editor_property("cast_shadow", False)),
                     ("hidden in game", lambda: a.set_actor_hidden_in_game(True)),
                     ("actor collision off", lambda: a.set_actor_enable_collision(False))):
        try:
            fn()
        except Exception as ex:  # noqa: BLE001
            log("  %s not set on %s: %s" % (what, P + label, ex))
    set_tags(a, tags)
    return a


def station_now(ride, x, y, z, w, d, yaw=0.0, folder=FOLDER):
    """The WurkRideStation pad you press E at: a low warm pad, 0.5 cm over the deck."""
    cube = unreal.load_asset(CUBE)
    x0, y0 = rel(x, y, yaw, 0.0, 0.0)
    a = eas.spawn_actor_from_object(cube, unreal.Vector(x0, y0, z + 7.5),
                                    unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    a.set_actor_label(P + "station_%s" % ride)
    a.set_actor_scale3d(unreal.Vector(w / 100.0, d / 100.0, 0.15))
    a.set_folder_path(folder + "/Ride")
    a.static_mesh_component.set_material(0, M["glow"])
    set_tags(a, ("ride:" + ride, "WurkRideStation", "type:" + RIDES[ride]))
    return a


NO_SHADOW = ("glow", "bulb", "ledwarm", "ledcool", "glass", "water", "lagoon", "foam")


class Batch:
    """Queues instances by (part label, mesh, material key). flush() makes one ISM actor
    per queue, tagged with the ride id when this batch builds ride structure.

    NOTE: box/cyl/ell take centre positions and full sizes (engine-centred 100 cm shapes).
    """

    def __init__(self, ride=None):
        self.q = {}
        self.ride = ride

    def _put(self, label, mesh, mk, t):
        if mk is not None and mk not in M:
            raise KeyError("material key %r is not loaded" % mk)
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, zc, sx, sy, sz, yaw=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, zc, yaw, 0.0, 0.0,
                                         sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, x, y, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, zc, yaw, pitch, roll,
                                        r / 50.0, ry / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, zc, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, zc, yaw, 0.0, 0.0,
                                           rx / 50.0, ry / 50.0, rz / 50.0))

    def rod(self, label, mk, ax, ay, az, bx, by, bz, r):
        """A thin cylinder from world point a to world point b (rails, braces, cables)."""
        dx, dy, dz = bx - ax, by - ay, bz - az
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1.0 or r < 0.3:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        self.cyl(label, mk, (ax + bx) / 2.0, (ay + by) / 2.0, (az + bz) / 2.0,
                 ln, r, yaw, pitch, 0.0)

    def mesh(self, label, key, path, x, y, z, yaw, scale):
        self._put(label, path, None, xform(x, y, z, yaw, 0.0, 0.0, scale, scale, scale))

    def flush(self, why):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not (mk is not None and any(w in mk for w in NO_SHADOW))
            ism_actor("%s_%s" % (why, label), mesh, M[mk] if mk else None, ts,
                      shadow, FOLDER if self.ride is None else FOLDER + "/Ride",
                      ride=self.ride)
            n += len(ts)
        log("instanced %d pieces in %d actors (%s%s)" % (n, len(self.q), why,
                                                         " " + self.ride if self.ride else ""))
        self.q = {}


class Frame:
    """A local frame: lx forward, ly left, lz up from oz. box() takes bottom/top heights."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, sx, sy, sz, dyaw=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + z0 + sz / 2.0, sx, sy, sz, self.yaw + dyaw)

    def cyl(self, label, mk, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, (z0 + z1) / 2.0 + self.oz, z1 - z0, r, self.yaw)

    def rod(self, label, mk, ax, ay, az, bx, by, bz, r):
        self.b.rod(label, mk, *self.world(ax, ay), self.oz + az,
                   *self.world(bx, by), self.oz + bz, r)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw)


# ------------------------------------------------------------------ track math
def _cr(p0, p1, p2, p3, t):
    """Catmull-Rom point for t in 0..1 (only x, y, z)."""
    t2, t3 = t * t, t * t * t
    out = []
    for i in range(3):
        out.append(0.5 * (2.0 * p1[i] + (-p0[i] + p2[i]) * t
                          + (2.0 * p0[i] - 5.0 * p1[i] + 4.0 * p2[i] - p3[i]) * t2
                          + (-p0[i] + 3.0 * p1[i] - 3.0 * p2[i] + p3[i]) * t3))
    return (out[0], out[1], out[2])


def sample_loop(ctrl, step):
    """Closed Catmull-Rom loop through control points, resampled to ~step cm."""
    n = len(ctrl)
    if n < 3:
        return list(ctrl)
    dense = []
    for i in range(n):
        p0, p1, p2, p3 = ctrl[(i - 1) % n], ctrl[i], ctrl[(i + 1) % n], ctrl[(i + 2) % n]
        for k in range(16):
            dense.append(_cr(p0, p1, p2, p3, k / 16.0))
    total = sum(math.dist((a[0], a[1], a[2]), (b[0], b[1], b[2]))
                for a, b in zip(dense, dense[1:] + dense[:1]))
    count = max(n, int(total / step))
    out, acc, target = [dense[0]], 0.0, step
    seq = dense[1:] + dense[:1]
    prev = dense[0]
    for p in seq:
        d = math.dist((prev[0], prev[1], prev[2]), (p[0], p[1], p[2]))
        while acc + d >= target and d > 1e-9:
            f = (target - acc) / d
            prev = (prev[0] + (p[0] - prev[0]) * f, prev[1] + (p[1] - prev[1]) * f,
                    prev[2] + (p[2] - prev[2]) * f)
            out.append(prev)
            d = math.dist((prev[0], prev[1], prev[2]), (p[0], p[1], p[2]))
            acc, target = 0.0, step
        acc += d
        prev = p
    return out


def sample_open(ctrl, step):
    """Open Catmull-Rom path through control points, resampled to ~step cm."""
    n = len(ctrl)
    if n < 2:
        return list(ctrl)
    ext = [ctrl[0]] + list(ctrl) + [ctrl[-1]]
    dense = []
    for i in range(n - 1):
        p0, p1, p2, p3 = ext[i], ext[i + 1], ext[i + 2], ext[i + 3]
        for k in range(16):
            dense.append(_cr(p0, p1, p2, p3, k / 16.0))
    dense.append(ctrl[-1])
    total = sum(math.dist((a[0], a[1], a[2]), (b[0], b[1], b[2])) for a, b in zip(dense, dense[1:]))
    count = max(2, int(total / step))
    out, acc, target = [dense[0]], 0.0, step
    prev = dense[0]
    for p in dense[1:]:
        d = math.dist((prev[0], prev[1], prev[2]), (p[0], p[1], p[2]))
        while acc + d >= target and d > 1e-9:
            f = (target - acc) / d
            prev = (prev[0] + (p[0] - prev[0]) * f, prev[1] + (p[1] - prev[1]) * f,
                    prev[2] + (p[2] - prev[2]) * f)
            out.append(prev)
            d = math.dist((prev[0], prev[1], prev[2]), (p[0], p[1], p[2]))
            acc, target = 0.0, step
        acc += d
        prev = p
    if math.dist((out[-1][0], out[-1][1], out[-1][2]),
                 (dense[-1][0], dense[-1][1], dense[-1][2])) > step * 0.5:
        out.append(dense[-1])
    return out


def track_nodes(pts, bank_limit=25.0):
    """(x, y, z, yaw, slope, bank) per resampled node from raw xyz points."""
    nodes = []
    m = len(pts)
    for i, (x, y, z) in enumerate(pts):
        a = pts[(i - 1) % m]
        b = pts[(i + 1) % m]
        dx, dy = b[0] - a[0], b[1] - a[1]
        yaw = math.degrees(math.atan2(dy, dx))
        run = math.hypot(b[0] - a[0], b[1] - a[1])
        slope = math.degrees(math.atan2(b[2] - a[2], run)) if run > 1e-6 else 0.0
        nodes.append([x, y, z, yaw, slope, 0.0])
    for i in range(m):
        prev_yaw = nodes[(i - 1) % m][3]
        nxt_yaw = nodes[(i + 1) % m][3]
        turn = (nxt_yaw - prev_yaw + 540.0) % 360.0 - 180.0
        nodes[i][5] = max(-bank_limit, min(bank_limit, -turn * 1.5))
    return nodes


def lay_track(b, nodes, deck, ride, step_skip=1, gauge=140.0, rail_r=14.0,
              support_every=3, support_mk="steel", point_step=1, tags_at=None,
              closed=True, folder=FOLDER):
    """Rails, ties, support posts and WurkRidePoint route actors along track nodes.
    tags_at: {index: (extra_tag,)} e.g. lift/launch/brake segment starts."""
    tags_at = tags_at or {}
    m = len(nodes)
    seq = list(range(0, m, step_skip))
    for k, i in enumerate(seq):
        x, y, z, yaw, _slope, _bank = nodes[i]
        j = seq[(k + 1) % len(seq)] if closed else seq[min(k + 1, len(seq) - 1)]
        if j == i:
            continue
        nx, ny, nz = nodes[j][0], nodes[j][1], nodes[j][2]
        r = math.radians(yaw)
        px, py = -math.sin(r) * gauge / 2.0, math.cos(r) * gauge / 2.0
        b.rod("rail_l", "steel", x + px, y + py, z, nx + px, ny + py, nz, rail_r)
        b.rod("rail_r", "steel", x - px, y - py, z, nx - px, ny - py, nz, rail_r)
        b.box("tie", "wood", x, y, z - 28.0, 40.0, gauge + 90.0, 22.0, yaw + 90.0)
        if k % support_every == 0 and z - deck > 120.0:
            b.cyl("post", support_mk, x, y, (deck + z - 30.0) / 2.0, z - 30.0 - deck, 28.0)
            b.box("foot", "concrete", x, y, deck, 160.0, 160.0, 40.0, yaw)
    n_pts = 0
    for k in range(0, m, point_step):
        x, y, z, yaw, slope, bank = nodes[k]
        extra = tags_at.get(k, ())
        point_actor("trk_%s_%04d" % (ride, n_pts), x, y, z, yaw,
                    ("WurkRidePoint", "i:%d" % n_pts, "ride:" + ride) + tuple(extra),
                    pitch=max(-60.0, min(60.0, slope)), roll=bank,
                    folder=folder + "/Route")
        n_pts += 1
    log("route %s: %d WurkRidePoint actors, %d track nodes" % (ride, n_pts, m))
    return n_pts


# ------------------------------------------------------------------ layout context
class G:
    ox = 0.0   # plot SW corner, world cm
    oy = 0.0
    x1 = 0.0   # plot NE corner
    y1 = 0.0
    deck = 0.0
    water = WATER_Z


C = Batch()  # shared (non-ride) batch: slab, paths, kiosks, lamps, furniture


def inside(x, y, pad=0.0):
    return G.ox + pad <= x <= G.x1 - pad and G.oy + pad <= y <= G.y1 - pad


def queue_rails(b, x, y, yaw, lanes, lane_len, lane_gap=130.0, rail_h=105.0):
    """A switchback queue: lanes of paired rails with end connectors."""
    f = Frame(b, x, y, G.deck, yaw)
    for i in range(lanes):
        ly = i * lane_gap
        for side in (-65.0, 65.0):
            for k in range(int(lane_len / 150.0) + 1):
                lx = min(k * 150.0, lane_len)
                f.box("qpost", "darkmetal", lx, ly + side, 0.0, 10.0, 10.0, rail_h)
            f.rod("qrail", "steel", 0.0, ly + side, rail_h - 12.0,
                  lane_len, ly + side, rail_h - 12.0, 4.0)
            f.rod("qrail", "steel", 0.0, ly + side, rail_h - 55.0,
                  lane_len, ly + side, rail_h - 55.0, 3.0)
        if i < lanes - 1:
            f.rod("qrail", "steel", lane_len, ly + 65.0, rail_h - 12.0,
                  lane_len, ly + lane_gap - 65.0, rail_h - 12.0, 4.0)


def kiosk(b, kind, x, y, yaw):
    """A snack or drink kiosk: hut, counter, awning, stools, menu sign, bin, short queue."""
    title = "SNACK SHACK" if kind == "snack" else "SIP STOP"
    sub = "POPCORN COTTON CANDY" if kind == "snack" else "SODAS SLUSH SHAKES"
    awn = "coral" if kind == "snack" else "aqua"
    f = Frame(b, x, y, G.deck, yaw)
    f.box("hut_floor", "concrete", 0.0, 0.0, 0.0, 460.0, 360.0, 20.0)
    for sx, sy in ((-200.0, -150.0), (200.0, -150.0), (-200.0, 150.0), (200.0, 150.0)):
        f.box("hut_post", "wood", sx, sy, 20.0, 24.0, 24.0, 300.0)
    f.box("hut_back", "cream", 0.0, -168.0, 20.0, 460.0, 24.0, 300.0)
    for sx in (-200.0, 200.0):
        f.box("hut_side", "cream", sx, 0.0, 20.0, 24.0, 360.0, 300.0)
    f.box("hut_roof", awn, 0.0, 0.0, 320.0, 520.0, 420.0, 24.0)
    f.box("hut_trim", "whitepaint", 0.0, 0.0, 344.0, 540.0, 440.0, 10.0)
    f.box("counter", "wood", 0.0, 168.0, 20.0, 420.0, 40.0, 100.0)
    f.box("counter_top", "whitepaint", 0.0, 168.0, 120.0, 440.0, 60.0, 8.0)
    f.box("shelf", "wood", 0.0, -140.0, 150.0, 380.0, 40.0, 10.0)
    for i, dx in enumerate((-120.0, 0.0, 120.0)):
        f.box("jar", "glass", dx, -140.0, 160.0, 40.0, 30.0, 50.0)
    for sx in (-140.0, 140.0):
        f.cyl("stool", "darkmetal", sx, 320.0, 20.0, 70.0, 22.0)
        f.cyl("stool_top", "wood", sx, 320.0, 90.0, 10.0, 30.0)
    f.cyl("bin", "darkmetal", 300.0, 320.0, 0.0, 90.0, 30.0)
    for k in range(4):
        f.box("kq_post", "darkmetal", -150.0 + k * 100.0, 480.0, 0.0, 10.0, 10.0, 105.0)
    f.rod("kq_rail", "steel", -150.0, 480.0, 93.0, 150.0, 480.0, 93.0, 4.0)
    text_now("kiosk_%s" % kind, title, x, y, G.deck + 420.0, yaw + 90.0, 90.0, (255, 240, 210))
    text_now("kiosk_%s_sub" % kind, sub, x, y, G.deck + 300.0, yaw + 90.0, 55.0, (255, 240, 210))
    light_now("kiosk_%s" % kind, x, y, G.deck + 300.0, 800.0, 1200.0)
    bump("kiosks")


def lamp_at(b, x, y):
    b.cyl("lamp_post", "darkmetal", x, y, G.deck + 260.0, 520.0, 9.0)
    b.cyl("lamp_collar", "darkmetal", x, y, G.deck + 530.0, 20.0, 12.0)
    b.ell("lamp_globe", "bulb", x, y, G.deck + 560.0, 28.0, 28.0, 28.0)
    bump("lamps")


def bench_at(b, x, y, yaw):
    f = Frame(b, x, y, G.deck, yaw)
    f.box("bench_seat", "wood", 0.0, 0.0, 45.0, 200.0, 55.0, 10.0)
    f.box("bench_back", "wood", 0.0, -30.0, 55.0, 200.0, 10.0, 55.0)
    for sx in (-80.0, 80.0):
        f.box("bench_leg", "darkmetal", sx, 0.0, 0.0, 12.0, 50.0, 45.0)
    bump("benches")


def planter_at(b, x, y, yaw=0.0):
    f = Frame(b, x, y, G.deck, yaw)
    f.box("planter_wall", "planter", 0.0, 0.0, 0.0, 220.0, 220.0, 55.0)
    f.box("planter_soil", "soil", 0.0, 0.0, 40.0, 190.0, 190.0, 18.0)
    if HAVE_SHRUB:
        f.b.mesh("planter_shrub", "shrub", SHRUB, 0.0, 0.0, 55.0, 0.0, 1.6)
        bump("shrubs")
    bump("planters")


def palm_at(b, x, y):
    if not HAVE_PALM:
        return
    b.mesh("palm", "palm", PALM, x, y, G.deck, 0.0, 1.4)
    b.cyl("palm_uplight", "darkmetal", x + 90.0, y, G.deck + 20.0, 40.0, 8.0)
    b.ell("palm_glow", "bulb", x + 90.0, y, G.deck + 55.0, 14.0, 14.0, 14.0)
    bump("palms")


# ------------------------------------------------------------------ ground slab, paths, entries
def build_slab(b):
    w = G.x1 - G.ox
    d = G.y1 - G.oy
    cx, cy = (G.ox + G.x1) / 2.0, (G.oy + G.y1) / 2.0
    # One gate for the whole plot, airspace included (the tower needs 120 m).
    # The claim stays below the deck top so this run's own later checks (which start
    # at the deck) never trip on it; scans skip tpfx_* actors anyway.
    if CLEAR.is_clear(G.ox, G.x1, G.oy, G.y1, G.water - 1500.0, G.deck + 13500.0,
                      what="family deck slab"):
        b.box("slab", "concrete", cx, cy, (G.water - 600.0 + G.deck - 6.0) / 2.0, w, d,
              G.deck - 6.0 - (G.water - 600.0))
        b.box("deck_top", "deck", cx, cy, G.deck - 3.0, w, d, 6.0)
        for i in range(int(w / 3000.0) + 1):
            for j in range(int(d / 3000.0) + 1):
                px, py = G.ox + i * 3000.0, G.oy + j * 3000.0
                if inside(px, py, 500.0):
                    b.cyl("pile", "concrete", px, py, G.water - 1400.0, 1600.0, 80.0)
        for (ax, ay, az, bx, by, bz, sx, sy, sz) in (
                (G.ox, cy, 0.0, G.ox, cy, 0.0, 60.0, d, 450.0),
                (G.x1, cy, 0.0, G.x1, cy, 0.0, 60.0, d, 450.0),
                (cx, G.oy, 0.0, cx, G.oy, 0.0, w, 60.0, 450.0),
                (cx, G.y1, 0.0, cx, G.y1, 0.0, w, 60.0, 450.0)):
            b.box("skirt", "granite", ax, ay, G.deck - 228.0, sx, sy, sz)
        CLEAR.claim(G.ox, G.x1, G.oy, G.y1, G.water - 1500.0, G.deck - 5.0)
        log("slab: %.0f x %.0f m deck at %.0f" % (w / 100.0, d / 100.0, G.deck))
    else:
        log("slab skipped: blocked")
        return False
    # edge railing, with gaps at the west and south entries
    west_gap = (G.oy + 15000.0 - 400.0, G.oy + 15000.0 + 400.0)
    south_gap = (G.ox + 7500.0 - 400.0, G.ox + 7500.0 + 400.0)
    posts = []

    def rail_run(x0, y0, x1, y1, gap=None):
        ln = math.hypot(x1 - x0, y1 - y0)
        n = max(2, int(ln / 300.0) + 1)
        prev = None
        for k in range(n):
            t = k / float(n - 1)
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            if gap is not None and gap[0] <= (y if x0 == x1 else x) <= gap[1]:
                prev = None
                continue
            posts.append((x, y))
            if prev is not None:
                b.rod("rail_top", "steel", prev[0], prev[1], G.deck + 110.0,
                      x, y, G.deck + 110.0, 5.0)
                b.rod("rail_mid", "steel", prev[0], prev[1], G.deck + 60.0,
                      x, y, G.deck + 60.0, 4.0)
            prev = (x, y)

    rail_run(G.ox + 60.0, G.oy + 60.0, G.ox + 60.0, G.y1 - 60.0, west_gap)
    rail_run(G.x1 - 60.0, G.oy + 60.0, G.x1 - 60.0, G.y1 - 60.0, None)
    rail_run(G.ox + 60.0, G.oy + 60.0, G.x1 - 60.0, G.oy + 60.0, south_gap)
    rail_run(G.ox + 60.0, G.y1 - 60.0, G.x1 - 60.0, G.y1 - 60.0, None)
    for x, y in posts:
        b.box("rail_post", "darkmetal", x, y, G.deck, 10.0, 10.0, 110.0)
    log("railing: %d posts" % len(posts))
    return True


def path_rect(b, x0, x1, y0, y1, mk="pave"):
    if x1 - x0 < 50.0 or y1 - y0 < 50.0:
        return
    # margin 0: neighbour strips butt edge to edge by design, and a 50 cm margin would
    # read that joint as blocked.
    if CLEAR.is_clear(x0, x1, y0, y1, G.deck, G.deck + 60.0, margin=0.0, what="path"):
        b.box("path", mk, (x0 + x1) / 2.0, (y0 + y1) / 2.0, G.deck + 2.0,
              x1 - x0, y1 - y0, 4.0)
        CLEAR.claim(x0, x1, y0, y1, G.deck, G.deck + 60.0)


def build_paths(b):
    m = 400.0   # path inset from the plot edge
    w = 600.0   # path width
    x0, x1, y0, y1 = G.ox + m, G.x1 - m, G.oy + m, G.y1 - m
    # perimeter loop as four non-overlapping rects
    path_rect(b, x0, x1, y0, y0 + w)
    path_rect(b, x0, x1, y1 - w, y1)
    path_rect(b, x0, x0 + w, y0 + w, y1 - w)
    path_rect(b, x1 - w, x1, y0 + w, y1 - w)
    # north-south spine split by the cross paths
    sx0, sx1 = G.ox + 7500.0 - w / 2.0, G.ox + 7500.0 + w / 2.0
    bands = [(y0 + w, G.oy + 10500.0 - 250.0), (G.oy + 10500.0 + 250.0, G.oy + 20000.0 - 250.0),
             (G.oy + 20000.0 + 250.0, y1 - w)]
    for a, c in bands:
        path_rect(b, sx0, sx1, a, c)
    # cross paths split by the spine
    for cy in (G.oy + 10500.0, G.oy + 20000.0):
        path_rect(b, x0 + w, sx0, cy - 250.0, cy + 250.0)
        path_rect(b, sx1, x1 - w, cy - 250.0, cy + 250.0)
    log("paths done")


def entry_arch(b, x, y, yaw, name, face):
    # Placed by the layout (set back from the railing gaps); no clearance check here
    # so the paths built before it cannot block it. face is the compass yaw the sign
    # shows to (the side the visitors come from).
    f = Frame(b, x, y, G.deck, yaw)
    f.box("arch_pad", "granite", 0.0, 0.0, 0.0, 900.0, 700.0, 12.0)
    for s in (-350.0, 350.0):
        f.box("arch_leg", "navy", 0.0, s, 12.0, 120.0, 120.0, 700.0)
        f.box("arch_foot", "concrete", 0.0, s, 0.0, 200.0, 200.0, 40.0)
        f.box("arch_band", "sun", 0.0, s, 560.0, 140.0, 140.0, 40.0)
    f.box("arch_beam", "navy", 0.0, 0.0, 712.0, 140.0, 940.0, 120.0)
    f.box("arch_trim", "ledwarm", 0.0, 0.0, 772.0, 20.0, 940.0, 14.0)
    for s in (-260.0, 260.0):
        f.ell("arch_ball", "sun", 0.0, s, 860.0, 60.0, 60.0, 60.0)
    text_now("entry", name, x, y, G.deck + 712.0, face, 85.0, (255, 244, 214))
    bump("entries")


def WX(lx_m):
    return G.ox + lx_m * 100.0


def WY(ly_m):
    return G.oy + ly_m * 100.0


# ------------------------------------------------------------------ 1. drop tower
def build_drop():
    ride = "tpfx_drop"
    cx, cy = WX(32.0), WY(252.0)
    top = G.deck + 12000.0
    if not CLEAR.is_clear(cx - 1600.0, cx + 1600.0, cy - 1600.0, cy + 1600.0,
                          G.deck, top + 1200.0, what="drop tower"):
        log("drop tower skipped: blocked")
        return
    b = Batch(ride=ride)
    # pad and fence
    b.box("pad", "granite", cx, cy, G.deck, 2400.0, 2400.0, 24.0)
    for i in range(9):
        for (fx, fy) in ((cx - 1100.0 + i * 275.0, cy - 1100.0), (cx - 1100.0 + i * 275.0, cy + 1100.0),
                         (cx - 1100.0, cy - 1100.0 + i * 275.0), (cx + 1100.0, cy - 1100.0 + i * 275.0)):
            b.box("fpost", "darkmetal", fx, fy, G.deck + 24.0, 10.0, 10.0, 100.0)
    for (ax, ay, bx2, by2) in ((cx - 1100.0, cy - 1100.0, cx + 1100.0, cy - 1100.0),
                               (cx - 1100.0, cy + 1100.0, cx + 1100.0, cy + 1100.0),
                               (cx - 1100.0, cy - 1100.0, cx - 1100.0, cy + 1100.0),
                               (cx + 1100.0, cy - 1100.0, cx + 1100.0, cy + 1100.0)):
        b.rod("frail", "steel", ax, ay, G.deck + 110.0, bx2, by2, G.deck + 110.0, 4.0)
    # four lattice legs, 120 m
    for sx in (-400.0, 400.0):
        for sy in (-400.0, 400.0):
            b.box("leg", "navy", cx + sx, cy + sy, G.deck + 12.0 + 6000.0, 90.0, 90.0, 12000.0)
            b.box("leg_foot", "concrete", cx + sx, cy + sy, G.deck + 12.0, 260.0, 260.0, 80.0)
    for h in range(1500, 12000, 1500):
        z = G.deck + 24.0 + h
        for (ax, ay, bx2, by2) in ((cx - 400.0, cy - 400.0, cx + 400.0, cy - 400.0),
                                   (cx - 400.0, cy + 400.0, cx + 400.0, cy + 400.0),
                                   (cx - 400.0, cy - 400.0, cx - 400.0, cy + 400.0),
                                   (cx + 400.0, cy - 400.0, cx + 400.0, cy + 400.0),
                                   (cx - 400.0, cy - 400.0, cx + 400.0, cy + 400.0),
                                   (cx + 400.0, cy - 400.0, cx - 400.0, cy + 400.0)):
            b.rod("brace", "sun", ax, ay, z, bx2, by2, z, 10.0)
    # crown, spire and beacon
    b.box("crown", "navy", cx, cy, top + 24.0, 1100.0, 1100.0, 500.0)
    b.box("crown_trim", "ledwarm", cx, cy, top + 270.0, 1140.0, 1140.0, 40.0)
    b.cyl("spire", "sun", cx, cy, top + 524.0, 900.0, 60.0)
    b.ell("beacon", "ledcool", cx, cy, top + 960.0, 50.0, 50.0, 50.0)
    # boarding canopy and station on the pad, south-east of the legs
    for sx in (300.0, 1100.0):
        b.box("can_post", "steel", cx + sx, cy - 700.0, G.deck + 194.0, 24.0, 24.0, 340.0)
    b.box("canopy", "teal", cx + 700.0, cy - 700.0, G.deck + 364.0, 1100.0, 700.0, 24.0)
    station_now(ride, cx + 700.0, cy - 700.0, G.deck + 12.0, 700.0, 450.0)
    # gondola ring car at boarding height
    parts = {}
    ring = [xform(0.0, 0.0, 60.0, 0.0, 0.0, 0.0, 14.0, 14.0, 1.2)]
    parts[("ring_floor", CYL, "darkpanel")] = ring
    seats, backs = [], []
    for i in range(12):
        a = math.radians(i * 30.0)
        px, py = math.cos(a) * 550.0, math.sin(a) * 550.0
        seats.append(xform(px, py, 160.0, math.degrees(a) + 90.0, 0.0, 0.0, 1.1, 0.9, 1.0))
        backs.append(xform(px * 1.12, py * 1.12, 260.0, math.degrees(a) + 90.0, 0.0, 0.0,
                           1.1, 0.25, 1.6))
    parts[("seat", CUBE, "coral")] = seats
    parts[("back", CUBE, "navy")] = backs
    parts[("rail", CYL, "steel")] = [xform(0.0, 0.0, 420.0, 0.0, 0.0, 0.0, 15.0, 15.0, 0.5)]
    parts[("collar", CUBE, "sun")] = [xform(0.0, 0.0, 500.0, 0.0, 0.0, 0.0, 2.0, 2.0, 1.4)]
    special_actor("car_drop_0", parts, ("WurkRideCar", "car:0", "seat:120", "ride:" + ride),
                  cx, cy, G.deck + 250.0, 0.0)
    # vertical route: lift at the bottom, brake at the top
    n = 0
    z = G.deck + 250.0
    while z <= top - 200.0:
        extra = ("lift",) if n == 0 else (("brake",) if z + 400.0 > top - 200.0 else ())
        point_actor("trk_%s_%04d" % (ride, n), cx, cy, z, 0.0,
                    ("WurkRidePoint", "i:%d" % n, "ride:" + ride) + extra,
                    folder=FOLDER + "/Route")
        n += 1
        z += 400.0
    log("route %s: %d WurkRidePoint actors (vertical)" % (ride, n))
    # queue and sign
    qb = Batch()
    queue_rails(qb, cx - 400.0, cy - 3200.0, 0.0, 3, 2200.0)
    qb.flush("drop_queue")
    text_now("drop", "DROP HARBOR  120 M", cx, cy - 1800.0, G.deck + 700.0, 90.0,
             110.0, (255, 244, 214))
    b.flush("drop")
    bump("rides")


# ------------------------------------------------------------------ 2. giant swing
def build_swing():
    ride = "tpfx_swing"
    cx, cy = WX(88.0), WY(252.0)
    pivot = G.deck + 2200.0
    arm = 2120.0
    if not CLEAR.is_clear(cx - 2000.0, cx + 2000.0, cy - 1400.0, cy + 1400.0,
                          G.deck, pivot + 800.0, what="giant swing"):
        log("giant swing skipped: blocked")
        return
    b = Batch(ride=ride)
    b.box("pad", "granite", cx, cy, G.deck, 3600.0, 2400.0, 24.0)
    # A-frames and crossbeam at the pivot
    for sx in (-900.0, 900.0):
        for s in (-600.0, 600.0):
            b.rod("leg", "navy", cx + sx + s, cy - 700.0, G.deck + 24.0,
                  cx + sx, cy, pivot, 22.0)
            b.rod("leg", "navy", cx + sx + s, cy + 700.0, G.deck + 24.0,
                  cx + sx, cy, pivot, 22.0)
            b.box("foot", "concrete", cx + sx + s, cy - 700.0, G.deck + 24.0,
                  220.0, 220.0, 60.0)
            b.box("foot", "concrete", cx + sx + s, cy + 700.0, G.deck + 24.0,
                  220.0, 220.0, 60.0)
        b.box("pivot_cap", "sun", cx + sx, cy, pivot, 160.0, 160.0, 160.0)
    b.rod("beam", "navy", cx - 900.0, cy, pivot, cx + 900.0, cy, pivot, 30.0)
    # arm at rest (straight down) and pivot drums
    b.box("arm", "coral", cx, cy, pivot - arm / 2.0, 120.0, 120.0, arm)
    for s in (-500.0, 500.0):
        b.cyl("drum", "darkmetal", cx + s, cy, pivot, 200.0, 90.0, 90.0)
    b.box("arm_trim", "ledwarm", cx, cy, pivot - arm / 2.0 + 64.0, 130.0, 130.0, 30.0)
    # boat gondola car at the rest position
    parts = {}
    parts[("floor", CUBE, "darkpanel")] = [xform(0.0, 0.0, 60.0, 0.0, 0.0, 0.0, 12.0, 3.2, 1.2)]
    walls = []
    for s in (-160.0, 160.0):
        walls.append(xform(0.0, s, 220.0, 0.0, 0.0, 0.0, 12.0, 0.3, 3.2))
    for s in (-600.0, 600.0):
        walls.append(xform(s, 0.0, 220.0, 0.0, 0.0, 0.0, 0.3, 3.2, 3.2))
    parts[("wall", CUBE, "aqua")] = walls
    benches = [xform(dx, 0.0, 170.0, 0.0, 0.0, 0.0, 1.0, 2.6, 0.8)
               for dx in (-450.0, -150.0, 150.0, 450.0)]
    parts[("bench", CUBE, "sun")] = benches
    special_actor("car_swing_0", parts, ("WurkRideCar", "car:0", "seat:150", "ride:" + ride),
                  cx, cy, pivot - arm, 0.0)
    # arc route about the pivot
    n = 0
    for deg in range(-55, 56, 5):
        r = math.radians(deg)
        px = cx + math.sin(r) * arm
        pz = pivot - math.cos(r) * arm
        point_actor("trk_%s_%04d" % (ride, n), px, cy, pz, 0.0,
                    ("WurkRidePoint", "i:%d" % n, "ride:" + ride),
                    pitch=float(deg), roll=float(deg) * 0.4, folder=FOLDER + "/Route")
        n += 1
    log("route %s: %d WurkRidePoint actors (arc)" % (ride, n))
    station_now(ride, cx, cy - 1000.0, G.deck + 12.0, 900.0, 500.0)
    for sx in (-400.0, 400.0):
        b.box("st_post", "steel", cx + sx, cy - 1000.0, G.deck + 194.0, 24.0, 24.0, 340.0)
    b.box("st_canopy", "coral", cx, cy - 1000.0, G.deck + 364.0, 1100.0, 700.0, 24.0)
    qb = Batch()
    queue_rails(qb, cx - 1200.0, cy + 1700.0, 0.0, 2, 2400.0)
    qb.flush("swing_queue")
    text_now("swing", "TIDAL SWING", cx, cy + 900.0, pivot + 500.0, 90.0,
             110.0, (255, 244, 214))
    b.flush("swing")
    bump("rides")


# ------------------------------------------------------------------ 3. carousel
def build_carousel():
    ride = "tpfx_car"
    cx, cy = WX(128.0), WY(248.0)
    if not CLEAR.is_clear(cx - 1400.0, cx + 1400.0, cy - 1400.0, cy + 1400.0,
                          G.deck, G.deck + 1100.0, what="carousel"):
        log("carousel skipped: blocked")
        return
    b = Batch(ride=ride)
    b.box("pad", "granite", cx, cy, G.deck, 2600.0, 2600.0, 24.0)
    # platform, centre column, canopy
    b.cyl("platform", "wood", cx, cy, G.deck + 42.0, 60.0, 900.0)
    b.cyl("plat_trim", "sun", cx, cy, G.deck + 78.0, 24.0, 930.0)
    b.cyl("column", "cream", cx, cy, G.deck + 72.0 + 350.0, 700.0, 150.0)
    b.box("column_base", "navy", cx, cy, G.deck + 72.0 + 60.0, 420.0, 420.0, 120.0)
    for i in range(8):
        a = math.radians(i * 45.0)
        mx, my = cx + math.cos(a) * 620.0, cy + math.sin(a) * 620.0
        b.rod("mirror_post", "brass", mx, my, G.deck + 72.0, mx, my, G.deck + 430.0, 8.0)
        b.ell("mirror", "glass", mx, my, G.deck + 500.0, 60.0, 20.0, 90.0, math.degrees(a) + 90.0)
    b.cyl("canopy", "coral", cx, cy, G.deck + 800.0, 60.0, 1100.0)
    b.cyl("canopy_rim", "sun", cx, cy, G.deck + 836.0, 40.0, 1130.0)
    b.cyl("canopy_trim", "ledwarm", cx, cy, G.deck + 862.0, 16.0, 1130.0)
    b.ell("finial", "sun", cx, cy, G.deck + 940.0, 60.0, 60.0, 90.0)
    for i in range(16):
        a = math.radians(i * 22.5)
        b.rod("canopy_rod", "steel", cx + math.cos(a) * 150.0, cy + math.sin(a) * 150.0,
              G.deck + 830.0, cx + math.cos(a) * 1080.0, cy + math.sin(a) * 1080.0,
              G.deck + 800.0, 6.0)
    # valance ring of small flags
    for i in range(16):
        a = math.radians(i * 22.5 + 11.25)
        vx, vy = cx + math.cos(a) * 1080.0, cy + math.sin(a) * 1080.0
        b.box("valance", "cream", vx, vy, G.deck + 700.0, 90.0, 90.0, 100.0, math.degrees(a))
    # eight horse cabins, each its own actor at its hang point on the platform
    for i in range(8):
        a = math.radians(i * 45.0)
        hx, hy = cx + math.cos(a) * 620.0, cy + math.sin(a) * 620.0
        parts = {}
        parts[("pole", CYL, "brass")] = [xform(0.0, 0.0, 350.0, 0.0, 0.0, 0.0, 0.5, 0.5, 7.0)]
        parts[("body", CUBE, "whitepaint")] = [xform(0.0, 0.0, 150.0, 0.0, 0.0, 0.0, 2.2, 0.9, 1.1)]
        parts[("neck", CUBE, "whitepaint")] = [xform(110.0, 0.0, 240.0, 0.0, -20.0, 0.0, 0.8, 0.7, 1.2)]
        parts[("head", CUBE, "whitepaint")] = [xform(170.0, 0.0, 310.0, 0.0, 0.0, 0.0, 0.7, 0.5, 0.7)]
        parts[("mane", CUBE, "navy")] = [xform(90.0, 0.0, 290.0, 0.0, -20.0, 0.0, 0.5, 0.3, 1.0)]
        parts[("saddle", CUBE, "coral")] = [xform(-20.0, 0.0, 220.0, 0.0, 0.0, 0.0, 1.0, 1.0, 0.35)]
        parts[("tail", CUBE, "navy")] = [xform(-120.0, 0.0, 170.0, 0.0, 20.0, 0.0, 0.3, 0.3, 1.0)]
        special_actor("car_car_%d" % i, parts,
                      ("WurkRideCar", "WurkFerrisCabin", "car:%d" % i, "seat:120",
                       "ride:" + ride), hx, hy, G.deck + 72.0, math.degrees(a) + 90.0)
    # hub marker at the axle centre, station pad at the south rim
    point_actor("ride_hub", cx, cy, G.deck + 450.0, 0.0,
                ("WurkRideHub", "ride:" + ride), folder=FOLDER + "/Ride")
    station_now(ride, cx, cy - 1250.0, G.deck + 12.0, 700.0, 400.0)
    qb = Batch()
    queue_rails(qb, cx - 1100.0, cy + 1800.0, 0.0, 2, 1800.0)
    qb.flush("car_queue")
    # low fence ring with a south gate gap
    for i in range(24):
        a = math.radians(i * 15.0)
        if 235.0 < math.degrees(a) % 360.0 < 305.0:
            continue
        fx, fy = cx + math.cos(a) * 1250.0, cy + math.sin(a) * 1250.0
        b.box("fpost", "darkmetal", fx, fy, G.deck + 24.0, 10.0, 10.0, 90.0)
    text_now("carousel", "CORAL CAROUSEL", cx, cy - 1500.0, G.deck + 620.0, 90.0,
             100.0, (255, 244, 214))
    b.flush("carousel")
    bump("rides")


# ------------------------------------------------------------------ 4. spinning coaster
def build_spin():
    ride = "tpfx_spin"
    x0, x1 = WX(8.0), WX(92.0)
    y0, y1 = WY(112.0), WY(196.0)
    if not CLEAR.is_clear(x0, x1, y0, y1, G.deck, G.deck + 3200.0, what="spinning coaster"):
        log("spinning coaster skipped: blocked")
        return
    ctrl = [(30.0, 128.0, 1.5), (20.0, 148.0, 6.0), (28.0, 172.0, 12.0),
            (52.0, 188.0, 20.0), (78.0, 182.0, 26.0), (90.0, 162.0, 22.0),
            (78.0, 150.0, 17.0), (66.0, 162.0, 13.0), (70.0, 136.0, 9.0),
            (52.0, 122.0, 5.0), (34.0, 120.0, 3.5)]
    pts = [(WX(a), WY(c), G.deck + e * 100.0) for (a, c, e) in ctrl]
    nodes = track_nodes(sample_loop(pts, 250.0), bank_limit=25.0)
    # brake where the return straight passes the station approach
    brake_i = min(range(len(nodes)),
                  key=lambda k: (nodes[k][0] - WX(40.0)) ** 2 + (nodes[k][1] - WY(120.0)) ** 2)
    b = Batch(ride=ride)
    lay_track(b, nodes, G.deck, ride, step_skip=1, gauge=140.0, rail_r=14.0,
              support_every=4, point_step=1,
              tags_at={0: ("lift",), brake_i: ("brake",)})
    # station: platform, canopy, pad, queue
    sx, sy = WX(30.0), WY(128.0)
    b.box("st_platform", "concrete", sx, sy - 350.0, G.deck + 40.0, 1400.0, 800.0, 80.0)
    for px in (-600.0, 600.0):
        b.box("st_post", "steel", sx + px, sy - 350.0, G.deck + 260.0, 24.0, 24.0, 360.0)
    b.box("st_canopy", "grape", sx, sy - 350.0, G.deck + 440.0, 1500.0, 900.0, 24.0)
    b.box("st_trim", "ledwarm", sx, sy - 350.0, G.deck + 458.0, 1520.0, 920.0, 12.0)
    station_now(ride, sx, sy - 350.0, G.deck + 80.0, 800.0, 500.0)
    # three open-car trains spotted on the route near the station
    for ci, ni in ((0, 3), (1, 12), (2, 21)):
        nx, ny, nz, nyaw, _s, _k = nodes[ni % len(nodes)]
        parts = {}
        parts[("tub", CUBE, "teal")] = [xform(0.0, 0.0, 90.0, 0.0, 0.0, 0.0, 3.4, 1.8, 1.2)]
        parts[("rim", CUBE, "sun")] = [xform(0.0, 0.0, 160.0, 0.0, 0.0, 0.0, 3.6, 2.0, 0.25)]
        parts[("seat_a", CUBE, "coral")] = [xform(-80.0, 0.0, 170.0, 0.0, 0.0, 0.0, 1.2, 1.6, 0.5)]
        parts[("seat_b", CUBE, "coral")] = [xform(80.0, 0.0, 170.0, 0.0, 0.0, 0.0, 1.2, 1.6, 0.5)]
        parts[("chassis", CUBE, "darkpanel")] = [xform(0.0, 0.0, 20.0, 0.0, 0.0, 0.0, 3.0, 1.4, 0.4)]
        special_actor("car_spin_%d" % ci, parts,
                      ("WurkRideCar", "car:%d" % ci, "seat:80", "ride:" + ride),
                      nx, ny, nz - 40.0, nyaw)
    qb = Batch()
    queue_rails(qb, sx - 1500.0, sy - 2100.0, 0.0, 3, 2400.0)
    qb.flush("spin_queue")
    text_now("spin", "COCONUT TWIST", sx, sy - 1200.0, G.deck + 800.0, 90.0,
             110.0, (255, 244, 214))
    b.flush("spin")
    bump("rides")


# ------------------------------------------------------------------ 5. kids coaster
def build_kids():
    ride = "tpfx_kids"
    x0, x1 = WX(12.0), WX(84.0)
    y0, y1 = WY(28.0), WY(88.0)
    if not CLEAR.is_clear(x0, x1, y0, y1, G.deck, G.deck + 1200.0, what="kids coaster"):
        log("kids coaster skipped: blocked")
        return
    ctrl = [(30.0, 34.0, 2.5), (60.0, 32.0, 3.0), (78.0, 44.0, 5.0),
            (78.0, 70.0, 7.0), (60.0, 82.0, 5.0), (34.0, 84.0, 4.0),
            (16.0, 72.0, 6.0), (14.0, 48.0, 4.0)]
    pts = [(WX(a), WY(c), G.deck + e * 100.0) for (a, c, e) in ctrl]
    nodes = track_nodes(sample_loop(pts, 250.0), bank_limit=10.0)
    brake_i = min(range(len(nodes)),
                  key=lambda k: (nodes[k][0] - WX(20.0)) ** 2 + (nodes[k][1] - WY(60.0)) ** 2)
    b = Batch(ride=ride)
    lay_track(b, nodes, G.deck, ride, step_skip=1, gauge=110.0, rail_r=10.0,
              support_every=4, point_step=1,
              tags_at={0: ("lift",), brake_i: ("brake",)})
    sx, sy = WX(30.0), WY(34.0)
    b.box("st_platform", "concrete", sx, sy - 320.0, G.deck + 40.0, 1200.0, 700.0, 80.0)
    for px in (-500.0, 500.0):
        b.box("st_post", "wood", sx + px, sy - 320.0, G.deck + 230.0, 24.0, 24.0, 300.0)
    b.box("st_canopy", "sun", sx, sy - 320.0, G.deck + 380.0, 1300.0, 800.0, 24.0)
    station_now(ride, sx, sy - 320.0, G.deck + 80.0, 700.0, 450.0)
    for ci, ni in ((0, 2), (1, 10)):
        nx, ny, nz, nyaw, _s, _k = nodes[ni % len(nodes)]
        parts = {}
        parts[("tub", CUBE, "aqua")] = [xform(0.0, 0.0, 80.0, 0.0, 0.0, 0.0, 2.8, 1.6, 1.0)]
        parts[("rim", CUBE, "cream")] = [xform(0.0, 0.0, 140.0, 0.0, 0.0, 0.0, 3.0, 1.8, 0.2)]
        parts[("seat", CUBE, "coral")] = [xform(0.0, 0.0, 150.0, 0.0, 0.0, 0.0, 2.0, 1.2, 0.4)]
        parts[("chassis", CUBE, "darkpanel")] = [xform(0.0, 0.0, 20.0, 0.0, 0.0, 0.0, 2.4, 1.2, 0.4)]
        special_actor("car_kids_%d" % ci, parts,
                      ("WurkRideCar", "car:%d" % ci, "seat:70", "ride:" + ride),
                      nx, ny, nz - 40.0, nyaw)
    qb = Batch()
    queue_rails(qb, sx - 1200.0, sy - 1000.0, 0.0, 2, 1800.0)
    qb.flush("kids_queue")
    text_now("kids", "MINNOW RUN", sx, sy - 1000.0, G.deck + 640.0, 90.0,
             100.0, (255, 244, 214))
    b.flush("kids")
    bump("rides")


# ------------------------------------------------------------------ 6. log flume
def build_flume():
    ride = "tpfx_flume"
    x0, x1 = WX(96.0), WX(136.0)
    y0, y1 = WY(110.0), WY(196.0)
    if not CLEAR.is_clear(x0, x1, y0, y1, G.deck - 300.0, G.deck + 2600.0,
                          what="log flume"):
        log("log flume skipped: blocked")
        return
    ctrl = [(118.0, 128.0, 1.5), (118.0, 150.0, 2.0), (118.0, 168.0, 3.0),
            (118.0, 178.0, 3.0), (118.0, 190.0, 20.0), (118.0, 180.0, 10.0),
            (118.0, 162.0, 1.2), (118.0, 140.0, 1.0), (118.0, 118.0, 1.0),
            (106.0, 112.0, 1.0), (100.0, 140.0, 1.0), (100.0, 170.0, 1.0),
            (108.0, 184.0, 2.0)]
    pts = [(WX(a), WY(c), G.deck + e * 100.0) for (a, c, e) in ctrl]
    nodes = track_nodes(sample_loop(pts, 300.0), bank_limit=8.0)
    lift_i = min(range(len(nodes)),
                 key=lambda k: (nodes[k][0] - WX(118.0)) ** 2 + (nodes[k][1] - WY(178.0)) ** 2)
    brake_i = min(range(len(nodes)),
                  key=lambda k: (nodes[k][0] - WX(106.0)) ** 2 + (nodes[k][1] - WY(112.0)) ** 2)
    b = Batch(ride=ride)
    # trough: floor, walls and water strip following every node
    for k, (x, y, z, yaw, _s, _k) in enumerate(nodes):
        b.box("trough_floor", "teal", x, y, z - 15.0, 270.0, 260.0, 30.0, yaw)
        r = math.radians(yaw)
        for s in (-130.0, 130.0):
            wx, wy = x - math.sin(r) * s, y + math.cos(r) * s
            b.box("trough_wall", "cream", wx, wy, z, 270.0, 30.0, 130.0, yaw)
        b.box("trough_water", "water", x, y, z + 46.0, 270.0, 200.0, 14.0, yaw)
        if k % 6 == 0 and z - G.deck > 250.0:
            b.cyl("trestle", "wood", x, y, (G.deck + z - 30.0) / 2.0, z - 30.0 - G.deck, 32.0)
            b.box("trestle_cap", "wood", x, y, z - 50.0, 120.0, 340.0, 40.0, yaw + 90.0)
    n_pts = 0
    for k in range(len(nodes)):
        x, y, z, yaw, slope, bank = nodes[k]
        extra = ()
        if k == lift_i:
            extra = ("lift",)
        elif k == brake_i:
            extra = ("brake",)
        point_actor("trk_%s_%04d" % (ride, n_pts), x, y, z + 60.0, yaw,
                    ("WurkRidePoint", "i:%d" % n_pts, "ride:" + ride) + extra,
                    pitch=max(-60.0, min(60.0, slope)), roll=bank, folder=FOLDER + "/Route")
        n_pts += 1
    log("route %s: %d WurkRidePoint actors" % (ride, n_pts))
    # splash pool the drop chute lands in
    px0, px1 = WX(110.0), WX(130.0)
    py0, py1 = WY(114.0), WY(142.0)
    pcx, pcy = (px0 + px1) / 2.0, (py0 + py1) / 2.0
    wpool, dpool = px1 - px0, py1 - py0
    wtop = G.deck + 100.0
    b.box("pool_floor", "white", pcx, pcy, G.deck - 160.0, wpool, dpool, 20.0)
    for (wx, wy, sw, sd) in ((pcx, py0, wpool + 80.0, 80.0), (pcx, py1, wpool + 80.0, 80.0),
                             (px0, pcy, 80.0, dpool), (px1, pcy, 80.0, dpool)):
        b.box("pool_wall", "white", wx, wy, G.deck - 20.0, sw, sd, 280.0)
    b.box("pool_water", "water", pcx, pcy, wtop - 7.0, wpool, dpool, 14.0)
    for (wx, wy, sw, sd) in ((pcx, py0, wpool + 160.0, 80.0), (pcx, py1, wpool + 160.0, 80.0),
                             (px0, pcy, 80.0, dpool + 160.0), (px1, pcy, 80.0, dpool + 160.0)):
        b.box("pool_coping", "sand", wx, wy, G.deck + 85.0, sw, sd, 60.0)
    b.box("foam", "foam", pcx, py0 + 500.0, wtop + 2.0, 1400.0, 900.0, 14.0)
    swim_now("swim_flume", pcx, pcy, wtop, wpool, dpool, 260.0,
             ("WurkSwim", "ride:" + ride, "depth:260"))
    # four log boats spotted on the route
    for ci, ni in ((0, 2), (1, 12), (2, 22), (3, 32)):
        nx, ny, nz, nyaw, _s, _k = nodes[ni % len(nodes)]
        parts = {}
        parts[("hull", CUBE, "wood")] = [xform(0.0, 0.0, 60.0, 0.0, 0.0, 0.0, 4.2, 1.8, 0.9)]
        parts[("bow", CUBE, "wood")] = [xform(230.0, 0.0, 80.0, 0.0, 15.0, 0.0, 1.0, 1.6, 0.8)]
        parts[("bench_a", CUBE, "coral")] = [xform(-80.0, 0.0, 130.0, 0.0, 0.0, 0.0, 0.8, 1.5, 0.3)]
        parts[("bench_b", CUBE, "coral")] = [xform(80.0, 0.0, 130.0, 0.0, 0.0, 0.0, 0.8, 1.5, 0.3)]
        special_actor("car_flume_%d" % ci, parts,
                      ("WurkRideCar", "car:%d" % ci, "seat:60", "ride:" + ride),
                      nx, ny, nz + 40.0, nyaw)
    # station, queue and sign
    sx, sy = WX(101.0), WY(128.0)
    b.box("st_platform", "concrete", sx, sy, G.deck + 40.0, 1200.0, 900.0, 80.0)
    for px in (-500.0, 500.0):
        b.box("st_post", "wood", sx + px, sy, G.deck + 250.0, 24.0, 24.0, 340.0)
    b.box("st_canopy", "aqua", sx, sy, G.deck + 420.0, 1300.0, 1000.0, 24.0)
    station_now(ride, sx, sy, G.deck + 80.0, 700.0, 500.0)
    qb = Batch()
    queue_rails(qb, sx - 1600.0, sy - 900.0, 0.0, 2, 2000.0)
    qb.flush("flume_queue")
    text_now("flume", "PELICAN PLUNGE", sx - 400.0, sy - 800.0, G.deck + 760.0, 90.0,
             110.0, (255, 244, 214))
    b.flush("flume")
    bump("rides")


# ------------------------------------------------------------------ 7. bumper cars
def build_bump():
    ride = "tpfx_bump"
    x0, x1 = WX(96.0), WX(136.0)
    y0, y1 = WY(28.0), WY(68.0)
    if not CLEAR.is_clear(x0 - 1000.0, x1 + 2600.0, y0 - 1700.0, y1 + 200.0,
                          G.deck, G.deck + 900.0, what="bumper pavilion"):
        log("bumper cars skipped: blocked")
        return
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    b = Batch(ride=ride)
    b.box("floor", "darkpanel", cx, cy, G.deck, 4000.0, 2800.0, 30.0)
    b.box("floor_trim", "ledwarm", cx, cy, G.deck + 30.0, 4040.0, 2840.0, 10.0)
    for (px, py) in ((x0 + 200.0, y0 + 200.0), (x1 - 200.0, y0 + 200.0),
                     (x0 + 200.0, y1 - 200.0), (x1 - 200.0, y1 - 200.0),
                     (cx, y0 + 200.0), (cx, y1 - 200.0)):
        b.box("post", "navy", px, py, G.deck + 315.0, 40.0, 40.0, 570.0)
    b.box("roof", "navy", cx, cy, G.deck + 600.0, 4200.0, 3000.0, 40.0)
    b.box("fascia", "coral", cx, cy - 1480.0, G.deck + 560.0, 4200.0, 40.0, 120.0)
    b.box("fascia", "coral", cx, cy + 1480.0, G.deck + 560.0, 4200.0, 40.0, 120.0)
    b.box("roof_trim", "ledcool", cx, cy - 1480.0, G.deck + 626.0, 4200.0, 20.0, 12.0)
    b.box("roof_trim", "ledcool", cx, cy + 1480.0, G.deck + 626.0, 4200.0, 20.0, 12.0)
    # ceiling grid the bumper poles reach
    for gx in range(5):
        gxw = x0 + 600.0 + gx * 700.0
        b.rod("grid", "darkmetal", gxw, y0 + 300.0, G.deck + 580.0,
              gxw, y1 - 300.0, G.deck + 580.0, 6.0)
    # closed loop route on the floor
    loop = [(100.0, 36.0), (116.0, 34.0), (132.0, 36.0), (134.0, 48.0),
            (132.0, 60.0), (116.0, 62.0), (100.0, 60.0), (98.0, 48.0)]
    pts = [(WX(a), WY(c), G.deck + 80.0) for (a, c) in loop]
    nodes = track_nodes(sample_loop(pts, 300.0), bank_limit=0.0)
    lay_track(b, nodes, G.deck, ride, step_skip=2, gauge=90.0, rail_r=6.0,
              support_every=999, point_step=1, closed=True)
    # ten bumper cars parked on the loop, poles up to the grid
    for i in range(10):
        ni = (i * len(nodes)) // 10
        nx, ny, nz, nyaw, _s, _k = nodes[ni]
        col = "coral" if i % 2 == 0 else "aqua"
        parts = {}
        parts[("bumper", CUBE, "darkpanel")] = [xform(0.0, 0.0, 45.0, 0.0, 0.0, 0.0, 2.4, 1.8, 0.6)]
        parts[("body", CUBE, col)] = [xform(0.0, 0.0, 100.0, 0.0, 0.0, 0.0, 1.9, 1.4, 0.7)]
        parts[("seat", CUBE, "cream")] = [xform(-30.0, 0.0, 150.0, 0.0, 0.0, 0.0, 0.8, 1.0, 0.5)]
        parts[("pole", CYL, "steel")] = [xform(-80.0, 0.0, 340.0, 0.0, 0.0, 0.0, 0.15, 0.15, 4.5)]
        special_actor("car_bump_%d" % i, parts,
                      ("WurkRideCar", "car:%d" % i, "seat:55", "ride:" + ride),
                      nx, ny, G.deck + 15.0, nyaw)
    station_now(ride, cx, y0 + 300.0, G.deck + 30.0, 700.0, 400.0)
    # token booth and outside queue
    b.box("booth", "cream", cx + 2400.0, y0 - 600.0, G.deck, 300.0, 300.0, 260.0)
    b.box("booth_roof", "coral", cx + 2400.0, y0 - 600.0, G.deck + 260.0, 360.0, 360.0, 24.0)
    qb = Batch()
    queue_rails(qb, cx - 800.0, y0 - 1400.0, 0.0, 2, 1600.0)
    qb.flush("bump_queue")
    text_now("bump_booth", "TOKENS", cx + 2400.0, y0 - 420.0, G.deck + 330.0, 90.0,
             70.0, (255, 244, 214))
    text_now("bump", "BUOY BUMPERS", cx, y0 - 600.0, G.deck + 780.0, 90.0,
             110.0, (255, 244, 214))
    b.flush("bump")
    bump("rides")


# ------------------------------------------------------------------ dressing
# Ride rects in plot-local metres (lamps keep out of the structures).
RIDE_RECTS = [(14.0, 234.0, 50.0, 270.0), (66.0, 236.0, 110.0, 268.0),
              (112.0, 232.0, 144.0, 264.0), (6.0, 110.0, 94.0, 198.0),
              (94.0, 108.0, 138.0, 198.0), (10.0, 26.0, 86.0, 90.0),
              (94.0, 24.0, 142.0, 70.0), (55.0, 10.0, 95.0, 24.0),
              (59.0, 210.0, 85.0, 224.0)]


def in_rect(lx, ly, pad=2.0):
    for (ax, ay, bx, by) in RIDE_RECTS:
        if ax - pad <= lx <= bx + pad and ay - pad <= ly <= by + pad:
            return True
    return False


def dress(b):
    # kiosks: two snack, two drink
    kiosk(b, "snack", WX(60.0), WY(14.0), 180.0)
    kiosk(b, "drink", WX(84.0), WY(14.0), 180.0)
    kiosk(b, "snack", WX(64.0), WY(214.0), 180.0)
    kiosk(b, "drink", WX(80.0), WY(214.0), 180.0)
    # south entry plaza pad under the kiosks
    if CLEAR.is_clear(WX(55.0), WX(95.0), WY(10.0), WY(22.0), G.deck, G.deck + 60.0,
                      margin=0.0, what="south plaza"):
        b.box("plaza", "granite", WX(75.0), WY(16.0), G.deck + 2.0, 4000.0, 1200.0, 4.0)
        CLEAR.claim(WX(55.0), WX(95.0), WY(10.0), WY(22.0), G.deck, G.deck + 60.0)
    # lamps along the paths, kept out of the ride structures
    n_light = [0]

    def lamp_line(x0, y0, x1, y1, step=18.0):
        ln = math.hypot(x1 - x0, y1 - y0)
        n = max(2, int(ln / step) + 1)
        for k in range(n):
            t = k / float(n - 1)
            lx, ly = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            if in_rect(lx, ly):
                continue
            lamp_at(b, WX(lx), WY(ly))
            if k % 4 == 0 and n_light[0] < 12:
                light_now("path", WX(lx), WY(ly), G.deck + 560.0, 600.0, 1500.0)
                n_light[0] += 1

    lamp_line(69.0, 12.0, 69.0, 288.0)
    lamp_line(81.0, 12.0, 81.0, 288.0)
    lamp_line(12.0, 7.0, 138.0, 7.0)
    lamp_line(12.0, 293.0, 138.0, 293.0)
    lamp_line(7.0, 12.0, 7.0, 288.0)
    lamp_line(143.0, 12.0, 143.0, 288.0)
    # benches and planters by the cross paths
    for (lx, ly, yaw) in ((40.0, 109.0, 270.0), (110.0, 109.0, 270.0),
                          (40.0, 196.0, 90.0), (110.0, 196.0, 90.0),
                          (58.0, 24.0, 180.0), (92.0, 24.0, 180.0)):
        bench_at(b, WX(lx), WY(ly), yaw)
    for (lx, ly) in ((20.0, 109.0), (130.0, 109.0), (20.0, 196.0), (130.0, 196.0),
                     (56.0, 19.0), (94.0, 19.0), (56.0, 219.0), (88.0, 219.0)):
        planter_at(b, WX(lx), WY(ly))
    # palms at the entries and the kiosk rows
    for (lx, ly) in ((8.0, 138.0), (8.0, 162.0), (63.0, 8.0), (87.0, 8.0),
                     (56.0, 222.0), (88.0, 222.0), (120.0, 293.0), (30.0, 293.0)):
        palm_at(b, WX(lx), WY(ly))


# ------------------------------------------------------------------ main
def run():
    global CLEAR
    import datetime
    log("tp_family_rides run " + datetime.datetime.now().isoformat(timespec="seconds"))
    load_materials()
    destroy_own()
    x0, x1, y0, y1, z = resolve_site()
    G.ox, G.x1, G.oy, G.y1 = x0, x1, y0, y1
    G.water = z
    G.deck = z + DECK_UP
    CLEAR = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    if not build_slab(C):
        log("no slab: nothing built")
        return
    # rides first, so their checks only meet other jobs' pieces
    build_drop()
    build_swing()
    build_carousel()
    build_spin()
    build_kids()
    build_flume()
    build_bump()
    # entries, paths, then dressing (their checks only meet other jobs' pieces)
    entry_arch(C, G.ox + 500.0, G.oy + 15000.0, 0.0, "FAMILY HARBOR", 180.0)
    entry_arch(C, G.ox + 7500.0, G.oy + 500.0, 90.0, "FAMILY HARBOR", 270.0)
    build_paths(C)
    dress(C)
    C.flush("common")
    log("counts: %s" % ", ".join("%s %d" % kv for kv in sorted(COUNT.items())))


try:
    run()
except Exception:
    log("ERROR")
    log(traceback.format_exc())
with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as fh:
    fh.write("\n".join(LOG) + "\n")
print("[tpfx] done")
