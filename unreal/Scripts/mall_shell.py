"""1179 mall_shell (prefix mlsx_, folder City/Attractions/Mall/Shell).

SWARM.md row 1179, word for word:
    "Mega mall (invented name) on the `mall` site: five floors, about 300 x 200 m, a full-height
    glass atrium with skylights, galleries on every floor, WurkEscalator escalators and WurkElevator
    glass lifts between all five floors, stairs, WurkDoor entrances on every side, a car park wrapped
    in shopfronts with a valet drop-off, and a roof terrace bar. Every floor walkable end to end."

What it builds and where: the MERIDIAN GALERIA shell on the `mall` site from job 1162
(sys_attraction_sites.py: bay platform candidates, first one clear wins; this script never imports
that module because it runs on import). The mall is 300 x 200 m, five floors at a 600 cm storey, on
its own new-ground platform over open water (platform top 150 cm above the water surface), with:
- a full-height glass atrium (240 x 60 m) with a glazed skylight roof, galleries on floors 2-5
  overlooking it, and end bridges on every upper floor so each floor walks end to end;
- two escalator banks (west and east, zigzag runs between every pair of floors: 8 WurkEscalator
  bodies with WurkEscalatorPoint i:0/i:1 ends), two glass lift shafts with a car and stop:1..5
  points plus call buttons on every floor (WurkElevator / WurkElevatorCar / WurkElevatorStop /
  WurkElevatorButton, lift:mlsx_lift_a/b), and two switchback stair towers running L1 to roof;
- eight sliding WurkDoor entrances (two on every side) with canopies and signs;
- a two-level car park south of the mall wrapped in shopfront shells with lit fascia names and a
  valet drop-off canopy on the drive between mall and car park;
- a roof terrace bar (SKY BAR) on the east roof with pergola, stools, tables, planters and lights;
- a bounded causeway west toward the shore roads (up to 3 km while clear) ending in a roundabout
  and a water-taxi pier.
Shop interiors are job 1180's (mall_shops); this job is the shell only. Own materials only, created
in /Game/City/Attractions/Mall/Shell. Safe to re-run: it deletes every mlsx_ actor first.

Run in the live editor (PC session only):
    py "Scripts/mall_shell.py"
Log: mall_shell.txt next to this script. Units are cm, z is up.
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
import importlib  # noqa: E402
importlib.reload(CC)

P = "mlsx_"
FOLDER = "City/Attractions/Mall/Shell"
ASSETS = "/Game/City/Attractions/Mall/Shell"
SITES_JSON = os.path.join(HERE, "attractions_sites.json")
LOG_OUT = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

WATER_Z = -3750.0
PT = WATER_Z + 250.0            # platform top (-3500): new ground 250 cm over the water
STOREY = 600.0
F1 = PT + 30.0                  # L1 walking top (30 cm finish on the platform)
NFLOOR = 5
HX, HY = 15000.0, 10000.0       # mall footprint half extents (300 x 200 m)
AX, AY = 12000.0, 3000.0        # atrium void half extents (240 x 60 m)
SLAB_T = 60.0
ROOF = F1 + STOREY * (NFLOOR - 1) + STOREY   # roof slab top (-470)
PAR_H = 140.0                   # parapet height over the roof slab

MALL_NAME = "MERIDIAN GALERIA"
BAR_NAME = "SKY BAR"
VALET_NAME = "VALET"

# Bay platform candidates, copied from sys_attraction_sites.py (that module runs on import,
# so it is never imported; the rects are data). First watery, clear one wins.
MALL_CANDS = [
    (52000.0, 84000.0, 13000.0, 35000.0),
    (52000.0, 84000.0, -70000.0, -48000.0),
    (52000.0, 84000.0, 36000.0, 58000.0),
]
SITE_NEED = (32000.0, 22000.0)
INSET = 800.0                   # platform stays this far inside the site rect: the 1162 corner
                                # piles stand on the exact rect corners and are not ours to move
CPARK_SOUTH = 8000.0            # platform extends this far south of the site for the car park
CAUSEWAY_MAX = 3000.0
CAUSEWAY_SEG = 500.0

MAX_LIGHTS = 44

LOG = []
COUNT = {}
SEQ = {"text": 0, "light": 0}
M = {}
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
MP = unreal.MaterialProperty


def log(msg):
    LOG.append(str(msg))
    print("[mlsx] " + str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def F(n):
    """Walking top of floor n (1-based)."""
    return F1 + STOREY * (n - 1)


# ------------------------------------------------------------------ materials
def ld(path):
    try:
        if not eal.does_asset_exist(path):
            return None
    except Exception:  # noqa: BLE001
        pass
    try:
        return unreal.load_asset(path)
    except Exception:  # noqa: BLE001
        return None


def flat(name, rgb, rough, metal=0.0, glow=0.0):
    m = ld(ASSETS + "/" + name) or tools.create_asset(name, ASSETS, unreal.Material,
                                                     unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -500, 0)
    c.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(c, "", MP.MP_BASE_COLOR)
    if glow:
        g = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -250, 200)
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -500, 250)
        k.set_editor_property("r", glow)
        mel.connect_material_expressions(c, "", g, "A")
        mel.connect_material_expressions(k, "", g, "B")
        mel.connect_material_property(g, "", MP.MP_EMISSIVE_COLOR)
    for val, prop, y in ((rough, MP.MP_ROUGHNESS, 400), (metal, MP.MP_METALLIC, 500)):
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -250, y)
        k.set_editor_property("r", val)
        mel.connect_material_property(k, "", prop)
    mel.recompile_material(m)
    return m


def glass_mat(name, tint, lo, hi):
    """Two-sided translucent glass (own recipe in the style of city_enterable's inner glass)."""
    m = ld(ASSETS + "/" + name) or tools.create_asset(name, ASSETS, unreal.Material,
                                                     unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property("two_sided", True)
    for prop, val in (("translucency_lighting_mode",
                       unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING),
                      ("screen_space_reflections", False),
                      ("allow_front_layer_translucency", False)):
        try:
            m.set_editor_property(prop, val)
        except Exception as e:  # noqa: BLE001
            log(f"glass property {prop} not set: {e}")
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -700, 0)
    c.set_editor_property("constant", unreal.LinearColor(tint[0], tint[1], tint[2], 1.0))
    mel.connect_material_property(c, "", MP.MP_BASE_COLOR)
    fr = mel.create_material_expression(m, unreal.MaterialExpressionFresnel, -700, 300)
    fr.set_editor_property("exponent", 3.0)
    clo = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -700, 450)
    clo.set_editor_property("r", lo)
    chi = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -700, 520)
    chi.set_editor_property("r", hi)
    lerp = mel.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, -450, 400)
    mel.connect_material_expressions(clo, "", lerp, "A")
    mel.connect_material_expressions(chi, "", lerp, "B")
    mel.connect_material_expressions(fr, "", lerp, "Alpha")
    mel.connect_material_property(lerp, "", MP.MP_OPACITY)
    for val, prop, y in ((0.06, MP.MP_ROUGHNESS, 200), (0.0, MP.MP_METALLIC, 300),
                         (0.5, MP.MP_SPECULAR, 100)):
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -450, y)
        k.set_editor_property("r", val)
        mel.connect_material_property(k, "", prop)
    mel.recompile_material(m)
    return m


def load_materials():
    """All materials are our own, created in our folder: nothing to miss on main."""
    M["floor"] = flat("M_MLSX_Floor", (0.82, 0.80, 0.74), 0.45)
    M["white"] = flat("M_MLSX_White", (0.92, 0.93, 0.94), 0.6)
    M["dark"] = flat("M_MLSX_Dark", (0.05, 0.055, 0.06), 0.5, 0.3)
    M["steel"] = flat("M_MLSX_Steel", (0.45, 0.47, 0.50), 0.35, 0.85)
    M["teal"] = flat("M_MLSX_Teal", (0.02, 0.23, 0.26), 0.5)
    M["asphalt"] = flat("M_MLSX_Asphalt", (0.16, 0.16, 0.17), 0.9)
    M["line"] = flat("M_MLSX_Line", (0.9, 0.9, 0.88), 0.7)
    M["green"] = flat("M_MLSX_Green", (0.16, 0.35, 0.18), 0.8)
    M["trunk"] = flat("M_MLSX_Trunk", (0.30, 0.24, 0.18), 0.85)
    M["sign"] = flat("M_MLSX_Sign", (0.03, 0.05, 0.06), 0.4)
    M["glow"] = flat("M_MLSX_Glow", (1.0, 0.88, 0.70), 0.4, 0.0, 3.0)
    M["glass"] = glass_mat("M_MLSX_Glass", (0.55, 0.68, 0.72), 0.30, 0.55)
    M["skyglass"] = glass_mat("M_MLSX_SkyGlass", (0.60, 0.75, 0.85), 0.35, 0.60)
    log(f"materials: {len(M)} own materials in {ASSETS}")


# ------------------------------------------------------------------ spawning
def xform(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def add_ism(a, mesh, mat, transforms, shadow=True, world_space=True, movable=False):
    sm = unreal.load_asset(mesh)
    if sm is None:
        log(f"mesh {mesh} did not load: {a.get_actor_label()} skipped")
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
    mob = unreal.ComponentMobility.MOVABLE if movable else unreal.ComponentMobility.STATIC
    a.root_component.set_mobility(mob)
    comp.set_mobility(mob)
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
    comp.add_instances(list(transforms), False, world_space)
    return comp


def ism_actor(label, mesh, mat, transforms, shadow=True, folder=FOLDER):
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)
    a.set_folder_path(folder)
    add_ism(a, mesh, mat, transforms, shadow)
    return a


def set_tags(a, tags):
    try:
        a.set_editor_property("tags", [unreal.Name(t) for t in tags])
    except Exception as e:  # noqa: BLE001
        log(f"  note: tags {tags} not set on {a.get_actor_label()}: {e}")


def solid(label, mat, x, y, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0, tags=None,
          collision=True, movable=False, shadow=True, folder=FOLDER + "/Movers"):
    """One dedicated single-mesh actor (mover bodies, doors, cars, buttons): never batched, so
    the WurkitMovers plugin can make it movable without touching shared ISM actors."""
    a = eas.spawn_actor_from_object(unreal.load_asset(CUBE), unreal.Vector(x, y, zc),
                                    unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw))
    a.set_actor_label(P + label)
    a.set_folder_path(folder)
    a.set_actor_scale3d(unreal.Vector(sx / 100.0, sy / 100.0, sz / 100.0))
    c = a.static_mesh_component
    c.set_material(0, mat)
    c.set_mobility(unreal.ComponentMobility.MOVABLE if movable
                   else unreal.ComponentMobility.STATIC)
    if not collision:
        c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    c.set_editor_property("cast_shadow", bool(shadow))
    if tags:
        set_tags(a, tags)
    bump("dedicated actors")
    return a


def point(label, x, y, z, tags, folder=FOLDER + "/Movers"):
    """A bare tagged actor (escalator ends, lift stops): location and tags only."""
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(x, y, z))
    a.set_actor_label(P + label)
    a.set_folder_path(folder)
    set_tags(a, tags)
    bump("mover points")
    return a


NO_SHADOW = ("glow", "glass", "skyglass")


class Batch:
    """Queues instances by (part label, mesh, material key). flush() makes one ISM actor
    per queue. Box/cyl/ell take centre positions and full sizes (engine-centred shapes)."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is not None and mk not in M:
            raise KeyError(f"material key {mk!r} is not in M")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, zc, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, x, y, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, zc, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, zc, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not (mk and any(w in mk for w in NO_SHADOW))
            ism_actor(f"{label}_{mk or 'mesh'}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      M[mk] if mk else None, ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; "
            f"{len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (0 faces +x)."""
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
    except Exception as e:  # noqa: BLE001
        log(f"  text alignment not set for {label}: {e}")
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + f"{label}_{SEQ['text']}")
    SEQ["text"] += 1
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if COUNT.get("lights", 0) >= MAX_LIGHTS:
        return
    a = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + f"{label}_{SEQ['light']}")
    SEQ["light"] += 1
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """Local frame: lx east / ly north of (ox, oy) at yaw, z up from oz.
    box() takes bottom/top heights above the frame; boxc() a centre height."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0,
                   self.yaw + yaw, pitch, roll)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw, pitch, roll)


# ------------------------------------------------------------------ site pick
def site_from_json():
    """The mall rect from attractions_sites.json when the PC has run job 1162, else None."""
    try:
        if not os.path.exists(SITES_JSON):
            return None
        with open(SITES_JSON, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        s = (data.get("sites") or {}).get("mall")
        if not s or any(k not in s for k in ("x0", "x1", "y0", "y1")):
            return None
        if (s["x1"] - s["x0"]) < SITE_NEED[0] or (s["y1"] - s["y0"]) < SITE_NEED[1]:
            log(f"json mall rect too small ({s['x1'] - s['x0']:.0f}x{s['y1'] - s['y0']:.0f}), ignoring it")
            return None
        log(f"json mall rect: ({s['x0']:.0f}..{s['x1']:.0f}, {s['y0']:.0f}..{s['y1']:.0f})")
        return (float(s["x0"]), float(s["x1"]), float(s["y0"]), float(s["y1"]))
    except Exception as e:  # noqa: BLE001
        log(f"attractions_sites.json unreadable ({e}), using candidates")
        return None


def watery(clear, x0, x1, y0, y1):
    """True when the rect is open water: no dry ground traced at its sample points."""
    pts = [(x0, y0), (x1, y0), (x0, y1), (x1, y1), ((x0 + x1) / 2.0, (y0 + y1) / 2.0)]
    wet = 0
    for (qx, qy) in pts:
        try:
            z = clear.ground(qx, qy)
        except Exception:  # noqa: BLE001
            z = None
        if z is None or abs(z - WATER_Z) < 120.0:
            wet += 1
        else:
            log(f"  ground at ({qx:.0f}, {qy:.0f}) is {z:.0f}, not water")
    return wet >= 4


def pick_site(clear):
    """First mall rect that is open water and clear of built pieces. Returns
    (x0, x1, y0, y1, how) or None; every rejection is logged."""
    cands = []
    js = site_from_json()
    if js is not None:
        cands.append((js, "attractions_sites.json"))
    for i, r in enumerate(MALL_CANDS):
        cands.append((r, f"candidate {i} (sys_attraction_sites.py rects)"))
    for (x0, x1, y0, y1), how in cands:
        if (x1 - x0) < SITE_NEED[0] or (y1 - y0) < SITE_NEED[1]:
            log(f"skip mall {how}: under 320x220 m")
            continue
        if not watery(clear, x0, x1, y0, y1):
            log(f"skip mall {how} ({x0:.0f}..{x1:.0f}, {y0:.0f}..{y1:.0f}): not open water")
            continue
        px0, px1 = x0 + INSET, x1 - INSET
        py0, py1 = y0 - CPARK_SOUTH - 500.0, y1 - INSET
        why = clear.blocked_by(px0, px1, py0, py1, PT - 600.0, ROOF + 2500.0)
        if why:
            log(f"skip mall {how} ({x0:.0f}..{x1:.0f}, {y0:.0f}..{y1:.0f}): blocked by {why}")
            continue
        cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        # the stair towers stand outside the inset box (to +-15900): check those strips too
        tw = [(cx - 15900.0, cx - 15000.0), (cx + 15000.0, cx + 15900.0)]
        tw_why = None
        for (tx0, tx1) in tw:
            tw_why = clear.blocked_by(tx0, tx1, cy - 700.0, cy + 500.0, PT - 600.0, ROOF + 2500.0)
            if tw_why:
                break
        if tw_why:
            log(f"skip mall {how}: stair tower strip blocked by {tw_why}")
            continue
        if not clear.claim(px0, px1, py0, py1, PT - 600.0, ROOF + 2500.0):
            log(f"skip mall {how}: claim failed")
            continue
        for (tx0, tx1) in tw:
            clear.claim(tx0, tx1, cy - 700.0, cy + 500.0, PT - 600.0, ROOF + 2500.0)
        log(f"SITE mall {how}: ({x0:.0f}..{x1:.0f}, {y0:.0f}..{y1:.0f}), new ground platform over water")
        return (x0, x1, y0, y1)
    return None


# ------------------------------------------------------------------ platform
def build_platform(b, cx, cy):
    """The new-ground platform: thick slab over the water, skirt walls down into it, pale
    coping round the edge. The 1162 corner piles stand on the exact site corners, so the
    platform stays INSET inside the site rect."""
    f = Frame(b, cx, cy, 0.0, 0.0)
    w = 32000.0 - 2.0 * 100.0   # inset 100: carries the stair towers (to +-15900)
    d = 22000.0 + 8400.0          # site y0-8500 (car park) .. site y1-100 (canopy rim)
    yc = -4300.0                  # platform centre shifts south for the car park
    f.box("plat_a", "white", -w / 4.0, yc, PT - 450.0, PT, w / 2.0, d)
    f.box("plat_b", "white", w / 4.0, yc, PT - 450.0, PT, w / 2.0, d)
    x0, x1 = -w / 2.0, w / 2.0
    y0, y1 = yc - d / 2.0, yc + d / 2.0
    f.box("skirt_n", "dark", 0.0, y1, PT - 700.0, PT, w, 60.0)
    f.box("skirt_s", "dark", 0.0, y0, PT - 700.0, PT, w, 60.0)
    f.box("skirt_e", "dark", x1, yc, PT - 700.0, PT, 60.0, d)
    f.box("skirt_w", "dark", x0, yc, PT - 700.0, PT, 60.0, d)
    f.box("cope_n", "floor", 0.0, y1, PT, PT + 14.0, w, 120.0)
    f.box("cope_s", "floor", 0.0, y0, PT, PT + 14.0, w, 120.0)
    f.box("cope_e", "floor", x1, yc, PT, PT + 14.0, 120.0, d)
    f.box("cope_w", "floor", x0, yc, PT, PT + 14.0, 120.0, d)
    bump("platform slabs", 2)
    log(f"platform: {w:.0f}x{d:.0f} m slab, top {PT:.0f}, skirts into the water")
    return (x0, x1, y0, y1)


# ------------------------------------------------------------------ shell
# Lift shafts (glass, open toward the gallery): A north at (-8000, +3300), B south at (+8000,
# -3300). Slab holes 600 x 500 round each shaft; the strips stay walkable end to end.
LIFTS = {"mlsx_lift_a": (-8000.0, 3300.0, 1.0), "mlsx_lift_b": (8000.0, -3300.0, -1.0)}

# Door openings: two per side, 800 wide. (face, centre-along-face)
DOORS = [("n", -5000.0), ("n", 5000.0), ("s", -5000.0), ("s", 5000.0),
         ("e", -4000.0), ("e", 4000.0), ("w", -4000.0), ("w", 4000.0)]


def opening_at(face, c):
    """True when an along-face coordinate on the ground-floor curtain wall is inside a door."""
    return any(f == face and abs(c - cc) < 430.0 for (f, cc) in DOORS)


def build_floors(b, cx, cy):
    """L1 finish plus the four upper slabs (atrium void, shaft holes, end bridges) and columns."""
    f = Frame(b, cx, cy, 0.0, 0.0)
    f.box("l1_floor", "floor", 0.0, 0.0, PT, F1, 2.0 * HX, 2.0 * HY)
    for n in range(2, NFLOOR + 1):
        fn = F(n)
        z0 = fn - SLAB_T
        # north strip: full depth past the shafts, segmented across the shaft hole row
        f.box("slab_n1", "floor", 0.0, 6750.0, z0, fn, 2.0 * HX, 6500.0)
        for (sx0, sx1) in ((-HX, -8300.0), (-7700.0, 7700.0), (8300.0, HX)):
            f.box("slab_n2", "floor", (sx0 + sx1) / 2.0, 3250.0, z0, fn, sx1 - sx0, 500.0)
        # south strip mirrors it
        f.box("slab_s1", "floor", 0.0, -6750.0, z0, fn, 2.0 * HX, 6500.0)
        for (sx0, sx1) in ((-HX, -8300.0), (-7700.0, 7700.0), (8300.0, HX)):
            f.box("slab_s2", "floor", (sx0 + sx1) / 2.0, -3250.0, z0, fn, sx1 - sx0, 500.0)
        # end bridges across the atrium: every floor walks end to end
        f.box("slab_brid_w", "floor", -13500.0, 0.0, z0, fn, 3000.0, 2.0 * AY)
        f.box("slab_brid_e", "floor", 13500.0, 0.0, z0, fn, 3000.0, 2.0 * AY)
        bump("floor slabs", 10)
    # columns: atrium edges and outer walls, every 2000, each storey L1..roof
    # (kept 400 clear of the lift shafts at (+-8000, +-3300))
    for gx in range(-14000, 14001, 2000):
        for gy in (3300.0, -3300.0, 9600.0, -9600.0):
            if any(abs(gx - sx) < 400.0 and abs(gy - sy) < 400.0 for (sx, sy, _s) in LIFTS.values()):
                continue
            for n in range(1, NFLOOR + 1):
                base = F(n)
                top = (F(n + 1) if n < NFLOOR else ROOF) - SLAB_T
                f.box("column", "white", gx, gy, base, top, 80.0, 80.0)
    bump("columns", 15 * 4 * NFLOOR)
    log(f"floors: L1 finish plus slabs/bridges on floors 2-5, {15 * 4 * NFLOOR} columns")


def build_curtain(b, cx, cy):
    """Exterior curtain wall: glass bands, mullions, transoms and spandrel trim on all four
    faces, every floor; ground-floor door openings with side lights and headers."""
    f = Frame(b, cx, cy, 0.0, 0.0)
    for n in range(1, NFLOOR + 1):
        fn = F(n)
        z0, z1 = fn, fn + STOREY - SLAB_T
        # north / south faces (glass runs along x)
        for (face, gy) in (("n", HY), ("s", -HY)):
            segs, cur = [], -HX
            if n == 1:
                cuts = sorted(cc for (fc, cc) in DOORS if fc == face)
                for cc in cuts:
                    segs.append((cur, cc - 400.0))
                    cur = cc + 400.0
            segs.append((cur, HX))
            for (a0, a1) in segs:
                if a1 - a0 < 50.0:
                    continue
                f.box("glass_wall", "glass", (a0 + a1) / 2.0, gy, z0, z1, a1 - a0, 20.0)
            if n == 1:  # headers over the door openings
                for cc in cuts:
                    f.box("glass_wall", "glass", cc, gy, fn + 320.0, z1, 800.0, 20.0)
            gx = -HX
            while gx <= HX:
                if not (n == 1 and opening_at(face, gx)):
                    f.box("mullion", "dark", gx, gy, z0, z1, 30.0, 30.0)
                gx += 200.0
            f.box("transom", "dark", 0.0, gy, z1 - 24.0, z1, 2.0 * HX, 36.0)
            f.box("spandrel", "dark", 0.0, gy, fn - SLAB_T, fn, 2.0 * HX, 28.0)
        # east / west faces (glass runs along y). Every floor also gets the stair-tower
        # doorway (400 wide at y -375, 300 tall with a glass header); the towers land on the
        # end bridges, so each floor walks end to end through them.
        for (face, gx) in (("e", HX), ("w", -HX)):
            segs, cur = [], -HY
            cuts = [(-375.0, 150.0)]   # the stair-tower doorway, every floor (matches the landing)
            if n == 1:
                cuts += [(cc, 400.0) for (fc, cc) in DOORS if fc == face]
            for (cc, half) in sorted(cuts):
                segs.append((cur, cc - half))
                cur = cc + half
            segs.append((cur, HY))
            for (a0, a1) in segs:
                if a1 - a0 < 50.0:
                    continue
                f.box("glass_wall", "glass", gx, (a0 + a1) / 2.0, z0, z1, 20.0, a1 - a0)
            for (cc, half) in cuts:
                f.box("glass_wall", "glass", gx, cc, fn + 300.0, z1, 20.0, half * 2.0)
            gy = -HY
            while gy <= HY:
                if abs(gy + 375.0) < 180.0:
                    gy += 200.0
                    continue
                if not (n == 1 and opening_at(face, gy)):
                    f.box("mullion", "dark", gx, gy, z0, z1, 30.0, 30.0)
                gy += 200.0
            f.box("transom", "dark", gx, 0.0, z1 - 24.0, z1, 36.0, 2.0 * HY)
            f.box("spandrel", "dark", gx, 0.0, fn - SLAB_T, fn, 28.0, 2.0 * HY)
        bump("curtain walls", 1)
    log("curtain wall: glass bands, mullions every 200, transoms and spandrel trim, five floors")


def build_entrances(b, cx, cy):
    """The eight sliding WurkDoor entrances: threshold, side lights, canopy, sign; each leaf
    is its own actor tagged WurkDoor so the movers plugin slides it open on approach."""
    f = Frame(b, cx, cy, 0.0, 0.0)
    for i, (face, cc) in enumerate(DOORS):
        along_n = face in ("n", "s")
        if face == "n":
            px, py, yaw, out = cc, HY, 90.0, 1.0
        elif face == "s":
            px, py, yaw, out = cc, -HY, 270.0, -1.0
        elif face == "e":
            px, py, yaw, out = HX, cc, 0.0, 1.0
        else:
            px, py, yaw, out = -HX, cc, 180.0, -1.0
        # threshold, side lights and header frame (static; the leaves move)
        if along_n:
            f.box("door_thresh", "steel", px, py + out * 40.0, F1, F1 + 6.0, 1000.0, 200.0)
            f.box("door_side_w", "glass", px - 470.0, py, F1, F1 + 320.0, 140.0, 20.0)
            f.box("door_side_e", "glass", px + 470.0, py, F1, F1 + 320.0, 140.0, 20.0)
            f.box("door_head", "dark", px, py, F1 + 320.0, F1 + 380.0, 1080.0, 40.0)
            f.box("canopy", "teal", px, py + out * 450.0, F1 + 380.0, F1 + 440.0, 2400.0, 900.0)
            for sx in (-1100.0, 1100.0):
                f.box("canopy_post", "dark", px + sx, py + out * 800.0, PT, F1 + 380.0, 16.0, 16.0)
            wx, wy = cx + px, cy + py + out * 850.0
        else:
            f.box("door_thresh", "steel", px + out * 40.0, py, F1, F1 + 6.0, 200.0, 1000.0)
            f.box("door_side_w", "glass", px, py - 470.0, F1, F1 + 320.0, 20.0, 140.0)
            f.box("door_side_e", "glass", px, py + 470.0, F1, F1 + 320.0, 20.0, 140.0)
            f.box("door_head", "dark", px, py, F1 + 320.0, F1 + 380.0, 40.0, 1080.0)
            f.box("canopy", "teal", px + out * 450.0, py, F1 + 380.0, F1 + 440.0, 900.0, 2400.0)
            for sy in (-1100.0, 1100.0):
                f.box("canopy_post", "dark", px + out * 850.0, py + sy, PT, F1 + 380.0, 16.0, 16.0)
            wx, wy = cx + px + out * 800.0, cy + py
        b.text("door_sign", MALL_NAME, wx, wy, F1 + 500.0, yaw, 90.0, (255, 255, 255))
        # the two sliding leaves (dedicated actors): closed they meet at the centre
        lx0, ly0 = cx + px, cy + py
        if along_n:
            solid(f"door_{i}a", M["glass"], lx0 - 200.0, ly0, F1 + 160.0, 400.0, 12.0, 300.0,
                  tags=["WurkDoor", "door:slide-"], shadow=False)
            solid(f"door_{i}b", M["glass"], lx0 + 200.0, ly0, F1 + 160.0, 400.0, 12.0, 300.0,
                  tags=["WurkDoor", "door:slide"], shadow=False)
        else:
            solid(f"door_{i}a", M["glass"], lx0, ly0 - 200.0, F1 + 160.0, 12.0, 400.0, 300.0,
                  tags=["WurkDoor", "door:slide-"], shadow=False)
            solid(f"door_{i}b", M["glass"], lx0, ly0 + 200.0, F1 + 160.0, 12.0, 400.0, 300.0,
                  tags=["WurkDoor", "door:slide"], shadow=False)
        bump("entrances")
    log(f"entrances: {len(DOORS)} sliding WurkDoor pairs with canopies and signs, two per side")


def build_atrium(b, cx, cy):
    """The full-height glass atrium: side walls, gallery rails on floors 2-5, the skylight
    roof, planting and seating on the atrium floor, and the hanging mall name."""
    f = Frame(b, cx, cy, 0.0, 0.0)
    # side glass walls, L1 to roof
    for gy in (AY, -AY):
        f.box("atrium_glass", "glass", 0.0, gy, F1, ROOF, 2.0 * AX, 20.0)
        gx = -AX
        while gx <= AX:
            f.box("atrium_mull", "dark", gx, gy, F1, ROOF, 30.0, 30.0)
            gx += 400.0
        f.box("atrium_trans", "dark", 0.0, gy, ROOF - 60.0, ROOF, 2.0 * AX, 36.0)
    bump("atrium walls", 2)
    # gallery rails on every upper floor: glass balustrade plus handrail, both sides,
    # and across the atrium side of each end bridge
    for n in range(2, NFLOOR + 1):
        fn = F(n)
        for gy in (AY, -AY):
            for (a0, a1) in ((-AX, -8300.0), (-7700.0, 7700.0), (8300.0, AX)):
                am = (a0 + a1) / 2.0
                f.box("gal_rail", "glass", am, gy, fn, fn + 110.0, a1 - a0, 12.0)
                f.box("gal_hand", "steel", am, gy, fn + 110.0, fn + 122.0, a1 - a0, 16.0)
                f.box("gal_cove", "glow", am, gy + (60.0 if gy > 0 else -60.0), fn + 8.0,
                      fn + 16.0, a1 - a0, 10.0)
        for gx in (AX, -AX):
            f.box("gal_rail", "glass", gx, 0.0, fn, fn + 110.0, 12.0, 2.0 * AY)
            f.box("gal_hand", "steel", gx, 0.0, fn + 110.0, fn + 122.0, 16.0, 2.0 * AY)
        bump("gallery rails", 1)
    # skylight: curb, glass sheet, glazing bars and a ridge beam over the void
    f.box("sky_curb_n", "white", 0.0, AY, ROOF, ROOF + 120.0, 2.0 * AX + 400.0, 60.0)
    f.box("sky_curb_s", "white", 0.0, -AY, ROOF, ROOF + 120.0, 2.0 * AX + 400.0, 60.0)
    f.box("sky_curb_w", "white", -AX, 0.0, ROOF, ROOF + 120.0, 60.0, 2.0 * AY)
    f.box("sky_curb_e", "white", AX, 0.0, ROOF, ROOF + 120.0, 60.0, 2.0 * AY)
    f.box("skylight", "skyglass", 0.0, 0.0, ROOF + 120.0, ROOF + 140.0, 2.0 * AX, 2.0 * AY)
    gx = -AX
    while gx <= AX:
        f.box("sky_bar", "dark", gx, 0.0, ROOF + 140.0, ROOF + 160.0, 24.0, 2.0 * AY)
        gx += 1000.0
    f.box("sky_ridge", "dark", 0.0, 0.0, ROOF + 140.0, ROOF + 170.0, 2.0 * AX, 40.0)
    bump("skylight")
    # atrium floor life: planter beds with small trees, benches, directory pylons
    for px in (-9000.0, -4500.0, 0.0, 4500.0, 9000.0):
        f.box("atr_pbed", "white", px, 0.0, F1, F1 + 60.0, 700.0, 300.0)
        f.box("atr_psoil", "trunk", px, 0.0, F1 + 60.0, F1 + 75.0, 640.0, 240.0)
        f.cyl("atr_ptrunk", "trunk", px, 0.0, F1 + 75.0, F1 + 375.0, 14.0)
        for (ox, oy, r) in ((-120.0, 0.0, 150.0), (120.0, 60.0, 120.0), (0.0, -80.0, 130.0)):
            f.ell("atr_pleaf", "green", px + ox, oy, F1 + 480.0, r, r, r * 0.8)
        bump("atrium planters")
    for px in (-6750.0, 6750.0, -2250.0, 2250.0):
        f.box("atr_bench", "steel", px, 900.0, F1, F1 + 45.0, 300.0, 80.0)
        for sx in (-120.0, 120.0):
            f.box("atr_bleg", "dark", px + sx, 900.0, F1, F1 + 45.0, 12.0, 70.0)
        bump("atrium benches")
    # hanging mall name over the atrium floor, readable both ways, plus gallery lights
    b.text("atrium_sign", MALL_NAME, cx, cy, F(3) + 200.0, 90.0, 120.0, (255, 255, 255))
    b.text("atrium_sign", MALL_NAME, cx, cy, F(3) + 200.0, 270.0, 120.0, (255, 255, 255))
    b.light("atrium_l1", cx - 6000.0, cy, F1 + 450.0, 60.0, 2500.0)
    b.light("atrium_l1", cx + 6000.0, cy, F1 + 450.0, 60.0, 2500.0)
    for n in range(2, NFLOOR + 1):
        b.light("gal_light", cx - 8000.0, cy + 6000.0, F(n) + 420.0, 40.0, 1800.0)
        b.light("gal_light", cx + 8000.0, cy - 6000.0, F(n) + 420.0, 40.0, 1800.0)
    log("atrium: full-height glass sides, gallery rails on floors 2-5, skylight, planting, signs")


def build_roof(b, cx, cy):
    """Roof slabs (same strips as the floors), parapet with coping, and lift overruns."""
    f = Frame(b, cx, cy, 0.0, 0.0)
    f.box("slab_n1", "white", 0.0, 6750.0, ROOF - SLAB_T, ROOF, 2.0 * HX, 6500.0)
    for (sx0, sx1) in ((-HX, -8300.0), (-7700.0, 7700.0), (8300.0, HX)):
        f.box("slab_n2", "white", (sx0 + sx1) / 2.0, 3250.0, ROOF - SLAB_T, ROOF, sx1 - sx0, 500.0)
    f.box("slab_s1", "white", 0.0, -6750.0, ROOF - SLAB_T, ROOF, 2.0 * HX, 6500.0)
    for (sx0, sx1) in ((-HX, -8300.0), (-7700.0, 7700.0), (8300.0, HX)):
        f.box("slab_s2", "white", (sx0 + sx1) / 2.0, -3250.0, ROOF - SLAB_T, ROOF, sx1 - sx0, 500.0)
    f.box("slab_brid_w", "white", -13500.0, 0.0, ROOF - SLAB_T, ROOF, 3000.0, 2.0 * AY)
    f.box("slab_brid_e", "white", 13500.0, 0.0, ROOF - SLAB_T, ROOF, 3000.0, 2.0 * AY)
    for (lx, ly, sx, sy) in ((0.0, HY - 20.0, 2.0 * HX, 40.0), (0.0, -HY + 20.0, 2.0 * HX, 40.0)):
        f.box("parapet", "white", lx, ly, ROOF, ROOF + PAR_H, sx, sy)
        f.box("par_cope", "steel", lx, ly, ROOF + PAR_H, ROOF + PAR_H + 12.0, sx, sy)
    for gx in (HX - 20.0, -HX + 20.0):   # roof gates where the stair towers land (y -525..-225)
        for (a0, a1) in ((-HY, -525.0), (-225.0, HY)):
            f.box("parapet", "white", gx, (a0 + a1) / 2.0, ROOF, ROOF + PAR_H, 40.0, a1 - a0)
            f.box("par_cope", "steel", gx, (a0 + a1) / 2.0, ROOF + PAR_H, ROOF + PAR_H + 12.0,
                  40.0, a1 - a0)
    for (lid, (sx, sy, _side)) in LIFTS.items():
        f.box("lift_overrun", "white", sx, sy, ROOF, ROOF + 300.0, 700.0, 650.0)
        f.box("lift_vent", "dark", sx, sy, ROOF + 300.0, ROOF + 360.0, 200.0, 200.0)
    bump("roof", 1)
    log("roof: slabs, parapet with coping, lift overrun housings")


ESC_RUN = 1100.0
ESC_ANG = math.degrees(math.atan2(STOREY, ESC_RUN))   # 28.6: pitch is negative (nose up +x)
ESC_LEN = math.hypot(ESC_RUN, STOREY)


def build_escalators(b, cx, cy):
    """Two zigzag banks (west and east galleries) with a run between every pair of floors:
    each body is a dedicated actor tagged WurkEscalator with its two WurkEscalatorPoint ends."""
    f = Frame(b, cx, cy, 0.0, 0.0)
    # one zigzag bank per side (west on the north gallery, east on the south gallery)
    banks = [(cx - 10500.0, cy + 6500.0, "w"), (cx + 10500.0, cy - 6500.0, "e")]
    for (bx, by, side) in banks:
        for n in range(1, NFLOOR):
            fwd = n % 2 == 1
            if side == "w":
                xb = bx if fwd else bx + ESC_RUN
                dr = 1.0 if fwd else -1.0
            else:
                xb = bx if fwd else bx - ESC_RUN
                dr = -1.0 if fwd else 1.0
            xt = xb + dr * ESC_RUN
            eid = f"mlsx_esc_{side}{n}"
            yaw = 0.0 if dr > 0 else 180.0
            mx, my = (xb + xt) / 2.0, by
            mz = F(n) + STOREY / 2.0
            # landing plates flush with each floor (the next run starts where this one
            # lands, so only the top run needs its own top plate: no duplicates)
            f.box("esc_land", "steel", xb, by, F(n) - 6.0, F(n), 300.0, 170.0)
            if n == NFLOOR - 1:
                f.box("esc_land", "steel", xt, by, F(n + 1) - 6.0, F(n + 1), 300.0, 170.0)
            # visual truss: side stringers, step band and glass balustrades (static, untagged)
            for sy in (-62.0, 62.0):
                f.box("esc_string", "dark", mx, my + sy, mz - 30.0, mz + 10.0, ESC_LEN, 14.0,
                      yaw=yaw, pitch=-ESC_ANG)
                f.box("esc_bal", "glass", mx, my + sy, mz + 60.0, mz + 170.0, ESC_LEN, 10.0,
                      yaw=yaw, pitch=-ESC_ANG)
            f.box("esc_steps", "dark", mx, my, mz + 12.0, mz + 28.0, ESC_LEN, 100.0,
                  yaw=yaw, pitch=-ESC_ANG)
            # the ride body the plugin carries pawns along (dedicated, tagged)
            solid(f"esc_{side}{n}", M["dark"], mx, my, mz, ESC_LEN, 120.0, 40.0,
                  yaw=yaw, pitch=-ESC_ANG,
                  tags=["WurkEscalator", f"esc:{eid}", "speed:50"])
            # its two end points: i:0 the boarding end, i:1 the leaving end
            point(f"escp_{side}{n}_0", xb, by, F(n) + 5.0, ["WurkEscalatorPoint", f"esc:{eid}", "i:0"])
            point(f"escp_{side}{n}_1", xt, by, F(n + 1) + 5.0,
                  ["WurkEscalatorPoint", f"esc:{eid}", "i:1"])
            bump("escalator runs")
    log("escalators: west and east banks, runs L1-L2 to L4-L5 (8 tagged WurkEscalator with ends)")


def build_lifts(b, cx, cy):
    """The two glass lifts: a glass back wall each (the one tagged WurkElevator actor), glass
    side walls, an open car platform per lift (WurkElevatorCar), stop:1..5 points and a call
    button on every floor."""
    f = Frame(b, cx, cy, 0.0, 0.0)
    for (lid, (sx, sy, side)) in LIFTS.items():
        wx, wy = cx + sx, cy + sy
        # shaft: tagged glass back wall (atrium side), static glass sides, header and pit
        solid(f"shaft_{lid[-1]}", M["glass"], wx, wy - side * 190.0, (F1 + ROOF) / 2.0,
              380.0, 12.0, ROOF - F1, tags=["WurkElevator", f"lift:{lid}", "speed:150"],
              shadow=False)
        f.box("shaft_side", "glass", sx - 190.0, sy, F1, ROOF, 12.0, 392.0)
        f.box("shaft_side", "glass", sx + 190.0, sy, F1, ROOF, 12.0, 392.0)
        f.box("shaft_head", "dark", sx, sy, ROOF, ROOF + 60.0, 400.0, 400.0)
        f.box("shaft_pit", "dark", sx, sy, F1 - 120.0, F1, 400.0, 400.0)
        # the car: an open glass-floor platform (dedicated, movable, tagged)
        solid(f"car_{lid[-1]}", M["glass"], wx, wy, F1 - 12.0, 240.0, 240.0, 24.0,
              tags=["WurkElevatorCar", f"lift:{lid}"], movable=True, shadow=False)
        for n in range(1, NFLOOR + 1):
            fn = F(n)
            point(f"stop_{lid[-1]}{n}", wx, wy, fn,
                  ["WurkElevatorStop", f"lift:{lid}", f"stop:{n}"])
            f.box("landing", "steel", sx, sy + side * 330.0, fn - 6.0, fn, 380.0, 280.0)
            solid(f"btn_{lid[-1]}{n}", M["steel"], wx + 211.0, wy + side * 300.0, fn + 140.0,
                  30.0, 12.0, 44.0, tags=["WurkElevatorButton", f"lift:{lid}", f"stop:{n}"])
        bump("glass lifts")
    log("lifts: 2 glass shafts with cars, stop:1..5 points and call buttons on all five floors")


def build_stairs(b, cx, cy):
    """Two open-air switchback stair towers flush on the end faces (x +-15000), rising L1 to
    the roof. Each storey is two half-flights (15 steps, riser 20, tread 35) in the same plan
    band, stacked: the floor landings meet the end-bridge doorways cut in build_curtain, and
    the top landing meets the roof through a parapet gate. One sliding WurkDoor leaf per
    doorway; solid side cheeks instead of inclined rails, so nothing needs a slope."""
    f = Frame(b, cx, cy, 0.0, 0.0)
    NST_H, RISER, TREAD = 15, 300.0 / 15.0, 35.0
    HALF_RUN = NST_H * TREAD   # 525
    for (sgn, tag) in ((-1.0, "w"), (1.0, "e")):
        xc = sgn * 15400.0     # tower centre: 800 wide, inner face flush on the end wall
        f.box("stair_found", "white", xc, -112.5, PT, F1, 800.0, 1125.0)
        for n in range(1, NFLOOR + 1):
            base = F(n)
            # half-flight A: y -525..0 rising base..base+300, at local x -137
            for k in range(NST_H):
                f.box("stair_step", "floor", xc - 137.0, -HALF_RUN + (k + 0.5) * TREAD,
                      base, base + (k + 1) * RISER, 250.0, TREAD)
            # landing 1 (y 0..300) at base+300
            f.box("stair_land", "floor", xc, 150.0, base + 300.0 - SLAB_T, base + 300.0, 800.0, 300.0)
            # half-flight B: y 300..-225 rising base+300..base+600, at local x +137
            for k in range(NST_H):
                f.box("stair_step", "floor", xc + 137.0, 300.0 - (k + 0.5) * TREAD,
                      base + 300.0, base + 300.0 + (k + 1) * RISER, 250.0, TREAD)
            # floor landing (y -225..-525) at the next floor: meets the bridge doorway
            top = F(n + 1) if n < NFLOOR else ROOF
            f.box("stair_land", "floor", xc, -375.0, top - SLAB_T, top, 800.0, 300.0)
            if n == 1:  # entry pad at L1: the L1 doorway opens onto flight A's foot
                f.box("stair_land", "floor", xc, -375.0, F1 - SLAB_T, F1, 800.0, 300.0)
            # solid cheeks flanking both half-flights (full-rise boxes, no slopes)
            for lx in (-274.0, 0.0, 274.0):
                f.box("stair_cheek", "white", xc + lx, -262.0, base, base + 400.0, 24.0, 562.0)
                f.box("stair_cheek", "white", xc + lx, 38.0, base + 300.0, base + 700.0, 24.0, 562.0)
            # guard rails round the two landings (outer edge and end edge; the mall side is open)
            for ly in (150.0, -375.0):
                lz = (base + 300.0) if ly > 0 else top
                edge = ly + 150.0 if ly > 0 else ly - 150.0
                f.box("stair_grail", "steel", xc + sgn * 394.0, ly, lz, lz + 100.0, 12.0, 300.0)
                f.box("stair_grail", "steel", xc, edge, lz, lz + 100.0, 800.0, 12.0)
            # the doorway leaf (single sliding WurkDoor) in the end-wall opening
            solid(f"stairdoor_{tag}{n}", M["glass"], sgn * HX, -375.0, base + 150.0,
                  12.0, 300.0, 300.0, tags=["WurkDoor", "door:slide"], shadow=False)
            bump("stair rises")
        # corner posts full height, a cap slab, and the roof-gate leaf through the parapet
        for (ox, oy) in ((-394.0, -519.0), (394.0, -519.0), (-394.0, 294.0), (394.0, 294.0)):
            f.box("stair_post", "dark", xc + ox, oy, F1, ROOF + 400.0, 24.0, 24.0)
        f.box("stair_cap", "white", xc, -112.0, ROOF + 400.0, ROOF + 440.0, 820.0, 880.0)
        solid(f"stairdoor_{tag}r", M["glass"], sgn * HX, -375.0, ROOF + 160.0,
              12.0, 300.0, 300.0, tags=["WurkDoor", "door:slide"], shadow=False)
        bump("stair towers")
    log("stairs: west/east switchback towers L1 to roof, WurkDoor leaf on every landing doorway")


SHOP_NAMES = ["VELOCE CYCLES", "KAFE NORD", "ATLAS BOOKS", "LUMEN OPTICS", "TERRA FLORA",
              "ORBIT TOYS", "MIEL PATISSERIE", "CANVAS & CO", "PULSE FITNESS", "AZURE SPA"]


def build_carpark(b, cx, cy):
    """The two-level car park south of the mall: ground bays and an upper deck with a ramp,
    wrapped in shopfront shells with lit invented names, and the valet drop-off on the drive."""
    f = Frame(b, cx, cy, 0.0, 0.0)
    # drive between mall and car park (asphalt with lane lines) and the valet canopy
    f.box("drive", "asphalt", 0.0, -10750.0, PT, PT + 8.0, 28000.0, 1500.0)
    for lx in range(-13500, 13501, 1500):
        f.box("drive_line", "line", lx, -10750.0, PT + 8.0, PT + 10.0, 700.0, 14.0)
    f.box("valet_roof", "teal", 0.0, -10750.0, F1 + 380.0, F1 + 440.0, 4000.0, 1500.0)
    for (ox, oy) in ((-1900.0, -10100.0), (1900.0, -10100.0), (-1900.0, -11400.0), (1900.0, -11400.0)):
        f.box("valet_post", "dark", ox, oy, PT, F1 + 380.0, 20.0, 20.0)
    f.box("valet_desk", "dark", -1200.0, -10750.0, PT, F1 + 110.0, 300.0, 120.0)
    f.box("valet_glow", "glow", -1200.0, -10750.0, F1 + 110.0, F1 + 118.0, 300.0, 120.0)
    b.text("valet_sign", VALET_NAME, cx, cy - 10020.0, F1 + 560.0, 270.0, 110.0, (255, 255, 255))
    b.text("valet_sign", VALET_NAME, cx, cy - 11480.0, F1 + 560.0, 90.0, 110.0, (255, 255, 255))
    b.light("valet_light", cx - 1200.0, cy - 10750.0, F1 + 360.0, 50.0, 1500.0)
    bump("valet drop-off", 1)
    # ground bays: lines, wheel stops, columns (kept clear of the wrap shops and ramp)
    for lx in range(-14000, 14001, 2800):
        for by in (-12500.0, -13500.0, -14500.0, -15500.0):
            f.box("bay_line", "line", lx, by, PT, PT + 4.0, 12.0, 900.0)
    for lx in range(-14000, 14001, 2800):
        for by in (-13000.0, -15000.0):
            f.box("wheel_stop", "line", lx, by, PT, PT + 25.0, 180.0, 20.0)
    for lx in range(-14000, 14001, 4000):
        for by in (-12000.0, -14000.0, -16000.0):
            if 8000.0 < lx < 13000.0 and -12700.0 < by < -11800.0:
                continue
            f.box("park_col", "white", lx, by, PT, PT + 330.0, 60.0, 60.0)
    # upper deck: the ramp rises through a slot (x 8000..13000, y -12600..-11900), so the
    # east deck is two boxes flanking it; the ramp top lands flush with the deck
    f.box("deck", "asphalt", -3000.0, -14500.0, PT + 330.0, PT + 390.0, 22000.0, 6000.0)
    f.box("deck", "asphalt", 11000.0, -11700.0, PT + 330.0, PT + 390.0, 6000.0, 400.0)
    f.box("deck", "asphalt", 11000.0, -15050.0, PT + 330.0, PT + 390.0, 6000.0, 4900.0)
    f.box("deck", "asphalt", 13500.0, -12250.0, PT + 330.0, PT + 390.0, 1000.0, 700.0)
    for lx in range(-14000, 14001, 2800):
        for by in (-12500.0, -14500.0, -16500.0):
            if 8000.0 < lx < 13000.0 and -12700.0 < by < -11800.0:
                continue
            f.box("bay_line", "line", lx, by, PT + 390.0, PT + 394.0, 12.0, 900.0)
    for (lx, ly, sx, sy) in ((0.0, -11530.0, 28000.0, 40.0), (0.0, -17470.0, 28000.0, 40.0),
                             (-13980.0, -14500.0, 40.0, 6000.0)):
        f.box("deck_rail", "steel", lx, ly, PT + 390.0, PT + 500.0, sx, sy)
    f.box("deck_rail", "steel", 13980.0, -14500.0, PT + 390.0, PT + 500.0, 40.0, 6000.0)
    f.box("ramp", "asphalt", 10500.0, -12250.0, PT, PT + 390.0, 5000.0, 700.0,
          yaw=0.0, pitch=-4.46)
    for ry in (-11920.0, -12580.0):
        f.box("ramp_rail", "steel", 10500.0, ry, PT + 295.0, PT + 395.0, 5000.0, 20.0,
              yaw=0.0, pitch=-4.46)
    # deck stair north of the deck (straight flight off the drive, ground to deck)
    for k in range(20):
        f.box("deck_step", "floor", -13600.0, -10900.0 - (k + 0.5) * 30.0, PT,
              PT + (k + 1) * 19.5, 300.0, 30.0)
    b.light("deck_light", cx - 7000.0, cy - 14500.0, PT + 700.0, 45.0, 2000.0)
    b.light("deck_light", cx + 7000.0, cy - 14500.0, PT + 700.0, 45.0, 2000.0)
    # shopfront wrap on the south, east and west faces (shells with fascia names; job 1180
    # fits the mall shops, these wrap units stay shells under this prefix)
    for i, name in enumerate(SHOP_NAMES):
        ux = -12600.0 + i * 2800.0
        f.box("wrap_pad", "floor", ux, -17100.0, PT, PT + 6.0, 2800.0, 800.0)
        f.box("wrap_glass", "glass", ux, -17120.0, PT, PT + 260.0, 2400.0, 16.0)
        f.box("wrap_side_w", "white", ux - 1390.0, -17100.0, PT, PT + 300.0, 20.0, 800.0)
        f.box("wrap_side_e", "white", ux + 1390.0, -17100.0, PT, PT + 300.0, 20.0, 800.0)
        f.box("wrap_fascia", "sign", ux, -17460.0, PT + 250.0, PT + 330.0, 2800.0, 80.0)
        f.box("wrap_glow", "glow", ux, -17420.0, PT + 246.0, PT + 254.0, 2600.0, 10.0)
        b.text("wrap_name", name, cx + ux, cy - 17400.0, PT + 290.0, 270.0, 42.0, (255, 240, 210))
        bump("wrap shops")
    for (wx, wy, yaw, w) in ((-14000.0, -14500.0, 180.0, 6000.0), (14000.0, -14500.0, 0.0, 6000.0)):
        f.box("wrap_glass", "glass", wx, wy, PT, PT + 260.0, 16.0, w - 400.0)
        f.box("wrap_fascia", "sign", wx, wy, PT + 250.0, PT + 330.0, 80.0, w)
        b.text("wrap_name", "GALERIA PARKING", cx + wx, cy + wy, PT + 290.0, yaw, 42.0, (255, 240, 210))
    log("car park: ground bays, upper deck with ramp, shopfront wrap, valet drop-off")


def build_terrace(b, cx, cy):
    """The roof terrace bar on the south roof strip (clear of the atrium skylight): deck, bar
    with back bar, pergola, stools and tables, planters, festoon lights and the SKY BAR sign."""
    f = Frame(b, cx, cy, 0.0, 0.0)
    x0, x1, y0, y1 = -10000.0, 10000.0, 3900.0, 8500.0
    f.box("terr_deck", "floor", 0.0, 6200.0, ROOF + 1.0, ROOF + 21.0, x1 - x0, y1 - y0)
    # bar counter and back bar along the south edge
    f.box("bar_counter", "dark", 0.0, 7900.0, ROOF + 21.0, ROOF + 131.0, 900.0, 160.0)
    f.box("bar_top", "steel", 0.0, 7900.0, ROOF + 131.0, ROOF + 141.0, 960.0, 220.0)
    f.box("bar_back", "dark", 0.0, 8380.0, ROOF + 21.0, ROOF + 281.0, 900.0, 120.0)
    for sx in (-300.0, 0.0, 300.0):
        f.box("bar_shelf", "steel", sx, 8310.0, ROOF + 141.0, ROOF + 151.0, 260.0, 60.0)
        f.box("bar_glow", "glow", sx, 8310.0, ROOF + 151.0, ROOF + 159.0, 260.0, 60.0)
    f.box("bar_canopy", "teal", 0.0, 7900.0, ROOF + 341.0, ROOF + 371.0, 2400.0, 1400.0)
    for (ox, oy) in ((-1100.0, -650.0), (1100.0, -650.0), (-1100.0, 650.0), (1100.0, 650.0)):
        f.box("bar_post", "dark", ox, 7900.0 + oy, ROOF, ROOF + 341.0, 18.0, 18.0)
    for sx in range(-400, 401, 100):
        f.cyl("stool", "dark", sx, 7660.0, ROOF + 21.0, ROOF + 81.0, 22.0)
        bump("bar stools")
    # pergola over the seating field (beams on posts, slats spanning them)
    for px in range(-9000, 9001, 1500):
        for py in (4500.0, 7300.0):
            f.box("perg_post", "dark", px, py, ROOF + 21.0, ROOF + 321.0, 18.0, 18.0)
    for py in (4500.0, 7300.0):
        f.box("perg_beam", "trunk", 0.0, py, ROOF + 321.0, ROOF + 341.0, 18600.0, 24.0)
    for px in range(-9000, 9001, 400):
        f.box("perg_slat", "trunk", px, 5900.0, ROOF + 321.0, ROOF + 341.0, 24.0, 3400.0)
    # tables with stools, and planters round the deck edge
    for (tx, ty) in ((-6000.0, 5900.0), (-2000.0, 5900.0), (2000.0, 5900.0), (6000.0, 5900.0),
                     (-4000.0, 4800.0), (4000.0, 7000.0)):
        f.cyl("table_top", "steel", tx, ty, ROOF + 91.0, ROOF + 101.0, 70.0)
        f.cyl("table_leg", "dark", tx, ty, ROOF + 21.0, ROOF + 91.0, 6.0)
        for (ox, oy) in ((-110.0, 0.0), (110.0, 0.0), (0.0, -110.0), (0.0, 110.0)):
            f.cyl("tstool", "dark", tx + ox, ty + oy, ROOF + 21.0, ROOF + 71.0, 20.0)
        bump("terrace tables")
    for (px, py) in ((-9600.0, 4300.0), (-4800.0, 4300.0), (0.0, 4300.0), (4800.0, 4300.0),
                     (9600.0, 4300.0), (-9600.0, 8100.0), (9600.0, 8100.0)):
        f.box("terr_pbed", "white", px, py, ROOF + 21.0, ROOF + 81.0, 400.0, 200.0)
        f.ell("terr_leaf", "green", px, py, ROOF + 180.0, 110.0, 90.0, 100.0)
        bump("terrace planters")
    # festoon poles with bulb strings over the seating field
    for px in range(-9000, 9001, 3000):
        for py in (4500.0, 7300.0):
            f.cyl("fest_post", "dark", px, py, ROOF + 21.0, ROOF + 351.0, 4.0)
    for py in (4500.0, 7300.0):
        for ax in range(-9000, 9000, 3000):
            for k in range(1, 6):
                sx = ax + 3000.0 * k / 6.0
                f.ell("fest_bulb", "glow", sx, py, ROOF + 321.0, 7.0, 7.0, 9.0)
    b.text("terr_sign", BAR_NAME + " - MERIDIAN", cx, cy + 4300.0, ROOF + 420.0,
           270.0, 90.0, (255, 240, 210))
    b.light("terr_light", cx - 4500.0, cy + 5900.0, ROOF + 300.0, 55.0, 2500.0)
    b.light("terr_light", cx + 4500.0, cy + 5900.0, ROOF + 300.0, 55.0, 2500.0)
    log("roof terrace: SKY BAR with pergola, seating, planters and festoon lights")


def build_causeway(b, clear, cx, cy, px0):
    """The link west toward the shore roads: deck segments with rails and lamps while clear
    (bounded at 3 km), ending in a roundabout and a water-taxi pier. Each segment is
    clearance-checked and claimed before anything is added for it."""
    f = Frame(b, 0.0, 0.0, 0.0, 0.0)
    segs = 0
    x = px0
    while segs * CAUSEWAY_SEG < CAUSEWAY_MAX:
        x0, x1 = x - CAUSEWAY_SEG, x
        why = clear.blocked_by(x0, x1, cy - 700.0, cy + 700.0, PT - 700.0, PT + 800.0)
        if why:
            log(f"causeway: segment {segs} blocked by {why}; ending it here")
            break
        if not clear.claim(x0, x1, cy - 700.0, cy + 700.0, PT - 700.0, PT + 800.0):
            log(f"causeway: segment {segs} claim failed; ending it here")
            break
        mx = (x0 + x1) / 2.0
        f.box("csw_deck", "white", mx, cy, PT - 46.0, PT + 14.0, CAUSEWAY_SEG, 1200.0)
        for i in range(5):
            px = x0 + 100.0 + i * 100.0
            f.cyl("csw_pile", "dark", px, cy - 450.0, PT - 600.0, PT - 46.0, 40.0)
            f.cyl("csw_pile", "dark", px, cy + 450.0, PT - 600.0, PT - 46.0, 40.0)
        f.box("csw_rail_n", "steel", mx, cy + 590.0, PT + 14.0, PT + 114.0, CAUSEWAY_SEG, 16.0)
        f.box("csw_rail_s", "steel", mx, cy - 590.0, PT + 14.0, PT + 114.0, CAUSEWAY_SEG, 16.0)
        f.cyl("csw_lamp", "dark", mx, cy - 500.0, PT + 14.0, PT + 414.0, 6.0)
        f.ell("csw_bulb", "glow", mx, cy - 500.0, PT + 424.0, 12.0, 12.0, 16.0)
        segs += 1
        x = x0
        bump("causeway segments")
    if segs == 0:
        log("causeway: no segment clear; the mall keeps its pier landing only")
        return
    # roundabout at the far end, a gateway sign facing the road, and a pier south
    ex = x + 250.0
    f.cyl("csw_round", "white", ex, cy, PT - 46.0, PT + 14.0, 1400.0, ry=1400.0)
    b.text("csw_sign", MALL_NAME + "  >", ex - 200.0, cy + 900.0, PT + 500.0, 180.0, 110.0,
           (255, 255, 255))
    for sx in (-1000.0, 1000.0):
        f.cyl("csw_sigpost", "dark", ex - 200.0 + sx, cy + 900.0, PT + 14.0, PT + 480.0, 8.0)
    f.box("pier_deck", "trunk", ex, cy - 1600.0, PT - 30.0, PT + 14.0, 600.0, 2000.0)
    for (ox, oy) in ((-250.0, -800.0), (250.0, -800.0), (-250.0, -2400.0), (250.0, -2400.0)):
        f.cyl("pier_pile", "dark", ex + ox, cy + oy, PT - 600.0, PT - 30.0, 35.0)
    for (ox, oy) in ((-260.0, -1000.0), (260.0, -1000.0), (-260.0, -2200.0), (260.0, -2200.0)):
        f.cyl("pier_post", "dark", ex + ox, cy + oy, PT + 14.0, PT + 314.0, 8.0)
    f.box("pier_roof", "teal", ex, cy - 1600.0, PT + 314.0, PT + 344.0, 640.0, 1600.0)
    b.text("pier_sign", "WATER TAXI", ex, cy - 1600.0, PT + 420.0, 90.0, 70.0, (255, 240, 210))
    b.light("pier_light", ex, cy - 1600.0, PT + 300.0, 40.0, 1200.0)
    log(f"causeway: {segs} segments ({segs * CAUSEWAY_SEG / 100.0:.0f} m) west, roundabout, water-taxi pier")


# ------------------------------------------------------------------ run
def run():
    load_materials()            # own materials first: nothing external to miss
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)   # the site is open water
    site = pick_site(clear)
    if site is None:
        log("ERROR: no open-water 320x220 m mall site passed the checks; nothing was built")
        return
    (x0, x1, y0, y1) = site
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0

    b = Batch()
    build_platform(b, cx, cy)
    build_floors(b, cx, cy)
    build_curtain(b, cx, cy)
    build_entrances(b, cx, cy)
    build_atrium(b, cx, cy)
    build_roof(b, cx, cy)
    build_escalators(b, cx, cy)
    build_lifts(b, cx, cy)
    build_stairs(b, cx, cy)
    build_carpark(b, cx, cy)
    build_terrace(b, cx, cy)
    build_causeway(b, clear, cx, cy, cx - 15900.0)
    b.flush()
    log(f"done: {MALL_NAME} shell at ({cx:.0f}, {cy:.0f}), {COUNT}")
    log(f"spots not clear: {clear.skipped}")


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
print("[mlsx] done")
