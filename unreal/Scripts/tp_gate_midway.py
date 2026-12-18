"""tp_gate_midway (SWARM.md job 1169, prefix tpgx_, folder City/Attractions/ThemePark/Gate).

SWARM.md row 1169, word for word:
    "Theme park (invented name) on the `theme_park` site, plots `gate` and `midway`: a grand gate with ticket
    arches, a main street of shops and hangout cafes you can walk into, paths to every other plot, plazas with
    seating and shade, a lake if the plots leave room, lamps and night lights."

What it builds and where: the entrance gate and main street of LUMEN VALLEY (invented name, no real brand) on the
theme-park site's `gate` and `midway` plots (the two southern plots, 150 x 300 m each: one 300 x 300 m rectangle).
It lays its own ground platform on the site rectangle (the site is new ground over open water; the theme-park
jobs lay their own slabs, see sys_attraction_sites.py), then:
- a grand entry gate on the main axis: two towers, a steel arch over the entrance, and eight ticket arches in a
  pier arcade under it, with the park name in lit letters on both faces and ticket booths on the entry plaza;
- a main street running the length of both plots, lined both sides with enterable shops and hangout cafes
  (open fronts, counters, shelves, seating, pendant lights, invented names) in four kinds: shop, cafe, sweets,
  toys;
- a formal midway plaza with a fountain, pergola-shaded seating, benches and tree bosquets;
- a lake in the midway plot's north half (stone rim, water, a pier and a pavilion over the water);
- garden promenades and connectors that lead to every boundary of the two plots (north to the `wooden` and
  `inverted` plots, east to the `launch` plot, and the park entrance on the west edge), so every other plot is
  reached from here;
- lamp posts along every walk with real (shadowless) point lights and emissive lamp glass, festoon string
  lights across the street, and lit shop signs: the night lights.
Nothing is removed, hidden, moved or edited: at the start only actors whose label starts with tpgx_ (this job's
own, from an earlier run) are destroyed, then everything is rebuilt. All actors are tpgx_ labelled and all new
materials are reused existing ones (no new assets, nothing saved).
The site rectangle is read from unreal/Scripts/attractions_sites.json (written by job 1162 at run time); when the
file is not there yet the first theme-park candidate of sys_attraction_sites.py is used and logged.

Run in the live editor (PC session only):
    py "Scripts/tp_gate_midway.py"
Log: tp_gate_midway.txt next to this script. Units are cm, z is up.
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

P = "tpgx_"
FOLDER = "City/Attractions/ThemePark/Gate"
SITES_JSON = os.path.join(HERE, "attractions_sites.json")
LOG_OUT = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

WATER_Z = -3750.0  # bay / ocean water surface (city_plan.WATER_Z)

# Fallback when attractions_sites.json is not there yet: sys_attraction_sites.THEME_CANDS[0], the first
# theme-park candidate (open ocean west of ring 3, z = water surface, new ground platform).
DEFAULT_SITE = {"x0": -230000.0, "x1": -170000.0, "y0": 20000.0, "y1": 80000.0, "z": WATER_Z,
                "new_ground": True, "note": "sys_attraction_sites.THEME_CANDS[0] fallback"}

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

PARK_NAME = "LUMEN VALLEY"

# Existing project materials only (every path is used by scripts already on main; no new assets are made).
MAT_PATHS = {
    "white": "/Game/City/Plazas/M_PLZ_White",
    "stone": "/Game/City/Plazas/M_PLZ_Stone",
    "stonedark": "/Game/City/Plazas/M_PLZ_StoneDark",
    "concrete": "/Game/City/Plazas/M_PLZ_Concrete",
    "pavers": "/Game/City/RealBuildings/M_RB_Pavers",
    "granite": "/Game/City/RealBuildings/M_RB_PathGranite",
    "steel": "/Game/City/Plazas/M_PLZ_Steel",
    "steelbright": "/Game/City/StreetLife/M_Lifex_BrushedSteel",
    "dark": "/Game/City/Plazas/M_PLZ_DarkMetal",
    "black": "/Game/City/Plazas/M_PLZ_Black",
    "glass": "/Game/City/Storefronts/M_SF_Glass",
    "warmglass": "/Game/City/Shops/M_SHOP_WarmGlass",
    "glowwarm": "/Game/City/Signage/M_SGN_GlowWarm",
    "glowwhite": "/Game/City/Signage/M_SGN_GlowWhite",
    "glowcool": "/Game/City/Signage/M_SGN_GlowCool",
    "bulb": "/Game/City/StreetLife/M_Lifex_BulbWarm",
    "lampglow": "/Game/City/StreetLife/M_Lifex_LampGlow",
    "leaf": "/Game/City/Plazas/M_PLZ_LeafA",
    "leaf2": "/Game/City/Plazas/M_PLZ_LeafB",
    "shrub": "/Game/City/Plazas/M_PLZ_Shrub",
    "trunk": "/Game/City/Plazas/M_PLZ_Trunk",
    "soil": "/Game/City/Plazas/M_PLZ_Soil",
    "water": "/Game/City/Plazas/M_PLZ_Water",
    "planter": "/Game/City/StreetLife/M_Lifex_PlanterStone",
    "shade": "/Game/City/StreetLife/M_Lifex_UmbCream",
    "navy": "/Game/City/StreetLife/M_Lifex_UmbNavy",
    "wire": "/Game/City/StreetLife/M_Lifex_Wire",
    "fabric": "/Game/City/Hangout/Downtown/M_Hrtx_FabricLight",
    "furnwhite": "/Game/City/Furniture/M_Furn_White",
    "furndark": "/Game/City/Furniture/M_Furn_DarkMetal",
    "furnglass": "/Game/City/Furniture/M_Furn_Glass",
}

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
MAT = {}
_sds = [None]
L = []
counts = {}


def log(msg):
    L.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    counts[key] = counts.get(key, 0) + n


def xform(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def ism_actor(label, sm, mat, transforms, shadow=True):
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)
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
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for m_ in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if m_ is None:
            continue
        try:
            base = m_.get_base_material()
        except Exception:  # noqa: BLE001
            continue
        if base is None:
            continue
        try:
            unreal.MaterialEditingLibrary.set_base_material_usage(
                base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as ex:  # noqa: BLE001
            log("  note: ISM usage not flagged on %s: %s" % (base.get_name(), ex))
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


class Batch:
    """Instances queued by (part, material key): one ISM actor per queue; signs and lights as their own actors."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _add(self, part, mk, mesh, t, shadow=True):
        if mk not in MAT:
            raise KeyError("material key %r is not loaded" % (mk,))
        e = self.q.setdefault((part, mk), [mesh, [], shadow])
        if e[0] != mesh or e[2] != shadow:
            raise ValueError("part %s/%s mixes meshes or shadow flags" % (part, mk))
        e[1].append(t)
        bump("instances")
        bump("instances_" + part)

    def box(self, part, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        if min(sx, sy, sz) < 0.5:
            return
        self._add(part, mk, CUBE,
                  xform(x, y, z, yaw=yaw, pitch=pitch, roll=roll, sx=sx / 100.0, sy=sy / 100.0, sz=sz / 100.0),
                  shadow)

    def bar(self, part, mk, p0, p1, w, h, ext=0.0, shadow=True):
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1e-6:
            return
        ux, uy, uz = dx / ln, dy / ln, dz / ln
        a = (p0[0] - ux * ext, p0[1] - uy * ext, p0[2] - uz * ext)
        b = (p1[0] + ux * ext, p1[1] + uy * ext, p1[2] + uz * ext)
        yaw = math.degrees(math.atan2(uy, ux))
        pitch = math.degrees(math.atan2(uz, math.hypot(ux, uy)))
        self.box(part, mk, (a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0, (a[2] + b[2]) / 2.0,
                 ln + 2.0 * ext, w, h, yaw=yaw, pitch=pitch, shadow=shadow)

    def mesh(self, part, mk, mesh, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None,
             shadow=True):
        sy = sx if sy is None else sy
        sz = sx if sz is None else sz
        if min(sx, sy, sz) <= 0.0:
            return
        self._add(part, mk, mesh, xform(x, y, z, yaw=yaw, pitch=pitch, roll=roll, sx=sx, sy=sy, sz=sz),
                  shadow)

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def flush(self):
        n = 0
        for (part, mk) in sorted(self.q):
            mesh, ts, shadow = self.q[(part, mk)]
            ism_actor("%s_%s" % (part, mk), mesh, MAT[mk], ts, shadow)
            n += len(ts)
        k = len(self.q)
        self.q = {}
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log("instanced %d pieces in %d actors; %d signs; %d lights" % (n, k, len(self.texts), len(self.lights)))
        self.texts, self.lights = [], []
        return n


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (its front is local +x)."""
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Signs")
    c = a.text_render
    try:
        c.set_editor_property("text", text)
    except Exception:  # noqa: BLE001
        c.set_text(text)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as ex:  # noqa: BLE001
        log("  text alignment not set for %s: %s" % (label, ex))
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small point light, no shadows (Map Check: no shadows a light does not need)."""
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Lights")
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    c.set_editor_property("cast_shadows", False)
    bump("lights")


class Park:
    """The two plots as one local frame: u east (0..30000), v north (0..30000), z up from the platform top."""

    def __init__(self, b, x0, y0, z, width, height):
        self.b = b
        self.x0 = x0
        self.y0 = y0
        self.z = z
        self.w = width
        self.h = height
        self._n = 0

    def box(self, part, mk, u0, u1, v0, v1, z0, z1, yaw=0.0, shadow=True):
        w, d = abs(u1 - u0), abs(v1 - v0)
        if w < 0.5 or d < 0.5 or abs(z1 - z0) < 0.5:
            return
        self.b.box(part, mk, self.x0 + (u0 + u1) / 2.0, self.y0 + (v0 + v1) / 2.0,
                   self.z + (z0 + z1) / 2.0, w, d, abs(z1 - z0), yaw=yaw, shadow=shadow)

    def seg(self, part, mk, p0, p1, w, h, ext=0.0, shadow=True):
        a = (self.x0 + p0[0], self.y0 + p0[1], self.z + p0[2])
        b = (self.x0 + p1[0], self.y0 + p1[1], self.z + p1[2])
        self.b.bar(part, mk, a, b, w, h, ext=ext, shadow=shadow)

    def cyl(self, part, mk, u, v, z0, z1, r, shadow=True):
        if z1 - z0 < 0.5 or r < 0.5:
            return
        self.b.mesh(part, mk, CYL, self.x0 + u, self.y0 + v, self.z + (z0 + z1) / 2.0,
                    sx=r / 50.0, sy=r / 50.0, sz=(z1 - z0) / 100.0, shadow=shadow)

    def disc(self, part, mk, u, v, z0, rx, ry, h=2.0, shadow=True):
        self.b.mesh(part, mk, CYL, self.x0 + u, self.y0 + v, self.z + z0 + h / 2.0,
                    sx=rx / 50.0, sy=ry / 50.0, sz=h / 100.0, shadow=shadow)

    def ball(self, part, mk, u, v, z, r, shadow=True):
        self.b.mesh(part, mk, SPHERE, self.x0 + u, self.y0 + v, self.z + z, sx=2.0 * r / 100.0,
                    sy=2.0 * r / 100.0, sz=2.0 * r / 100.0, shadow=shadow)

    def text(self, label, text, u, v, z, yaw, size, rgb=(255, 244, 225)):
        self.b.text(label, text, self.x0 + u, self.y0 + v, self.z + z, yaw, size, rgb)

    def light(self, label, u, v, z, intensity, radius, rgb):
        self._n += 1
        self.b.light("%s_%04d" % (label, self._n), self.x0 + u, self.y0 + v, self.z + z,
                     intensity, radius, rgb)


# ------------------------------------------------------------------ clearance helpers
def spot(park, clear, what, u0, u1, v0, v1, z0, z1, margin=50.0):
    """is_clear for a box in park-local coordinates, kept inside the two plots."""
    if min(u0, u1) < -1.0 or max(u0, u1) > park.w + 1.0 or min(v0, v1) < -1.0 or max(v0, v1) > park.h + 1.0:
        log("skip %s: outside the gate/midway plots" % what)
        return False
    x0, x1 = park.x0 + min(u0, u1), park.x0 + max(u0, u1)
    y0, y1 = park.y0 + min(v0, v1), park.y0 + max(v0, v1)
    return clear.is_clear(x0, x1, y0, y1, park.z + min(z0, z1), park.z + max(z0, z1), margin=margin, what=what)


def reserve(park, clear, what, u0, u1, v0, v1, z0, z1, margin=50.0):
    """Check a spot and, when clear, claim it so later pieces stay off it."""
    if not spot(park, clear, what, u0, u1, v0, v1, z0, z1, margin=margin):
        return False
    clear.claim(park.x0 + min(u0, u1), park.x0 + max(u0, u1), park.y0 + min(v0, v1), park.y0 + max(v0, v1),
                park.z + min(z0, z1), park.z + max(z0, z1))
    return True


# ------------------------------------------------------------------ site
def load_site():
    try:
        with open(SITES_JSON, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        tp = (data.get("sites") or {}).get("theme_park")
        if tp and "x0" in tp:
            log("site: theme_park (%.0f..%.0f, %.0f..%.0f) z %s from %s"
                % (tp["x0"], tp["x1"], tp["y0"], tp["y1"], tp.get("z"), os.path.basename(SITES_JSON)))
            return tp
        log("site: theme_park missing from %s; using the fallback candidate" % os.path.basename(SITES_JSON))
    except FileNotFoundError:
        log("site: %s not written yet; using the fallback candidate" % os.path.basename(SITES_JSON))
    except Exception:  # noqa: BLE001
        log("site: could not read %s:\n%s" % (SITES_JSON, traceback.format_exc()[-800:]))
    return dict(DEFAULT_SITE)


def theme_plots(site):
    """gate and midway plots: from the json when it has them, else the same split sys_attraction_sites makes."""
    plots = site.get("plots") or {}
    if "gate" in plots and "midway" in plots:
        return plots["gate"], plots["midway"]
    x0, x1, y0, y1 = site["x0"], site["x1"], site["y0"], site["y1"]
    w = (x1 - x0) / 4.0
    ym = (y0 + y1) / 2.0
    return ({"x0": x0, "x1": x0 + w, "y0": y0, "y1": ym, "z": site.get("z")},
            {"x0": x0 + w, "x1": x0 + 2.0 * w, "y0": y0, "y1": ym, "z": site.get("z")})


# ------------------------------------------------------------------ materials / cleanup
def load_materials():
    missing = []
    for key, path in MAT_PATHS.items():
        try:
            exists = unreal.EditorAssetLibrary.does_asset_exist(path)
        except Exception:  # noqa: BLE001
            exists = False
        if not exists:
            missing.append("%s (%s)" % (key, path))
            continue
        MAT[key] = unreal.load_asset(path)
    if missing:
        raise RuntimeError("missing materials: " + ", ".join(missing))
    for mesh in (CUBE, CYL, SPHERE):
        if unreal.load_asset(mesh) is None:
            raise RuntimeError("missing engine mesh: %s" % mesh)
    log("materials checked: %d" % len(MAT))


def destroy_own():
    n = 0
    for a in list(ea.get_all_level_actors()):
        try:
            if a.get_actor_label().startswith(P):
                ea.destroy_actor(a)
                n += 1
        except Exception:  # noqa: BLE001
            continue
    log("destroyed %d old %s actors (only %s actors are ever destroyed; nothing hidden)" % (n, P, P))


# ------------------------------------------------------------------ small builders
def path(park, u0, u1, v0, v1, mk="concrete", z0=0.0):
    park.box("path_paving", mk, u0, u1, v0, v1, z0, z0 + 2.0)


def planter(park, u, v, r=70, h=45, bush="shrub"):
    park.cyl("planter_wall", "planter", u, v, 0, h, r)
    park.disc("planter_soil", "soil", u, v, h, r - 12, r - 12, 2)
    park.ball("planter_bush", bush, u, v, h + 42, 55)


def tree(park, clear, u, v, s=1.0, leaf="leaf", in_planter=False):
    what = "tree at %.0f,%.0f" % (u, v)
    if not spot(park, clear, what, u - 280 * s, u + 280 * s, v - 280 * s, v + 280 * s, 0, 720 * s):
        return False
    base = 47.0 if in_planter else 3.0
    if in_planter:
        planter(park, u, v, r=80, h=45)
    park.cyl("tree_trunk", "trunk", u, v, base, base + 250 * s, 15 * s)
    park.ball("tree_canopy", leaf, u, v, base + 340 * s, 240 * s)
    park.ball("tree_canopy", leaf, u + 120 * s, v + 70 * s, base + 290 * s, 160 * s)
    park.ball("tree_canopy", leaf, u - 110 * s, v - 80 * s, base + 310 * s, 150 * s)
    bump("trees")
    return True


def lamp(park, clear, u, v, h=520.0, lit=True):
    if not spot(park, clear, "lamp at %.0f,%.0f" % (u, v), u - 90, u + 90, v - 90, v + 90, 0, h + 30):
        return False
    park.cyl("lamp_base", "dark", u, v, 0, 26, 22)
    park.cyl("lamp_post", "dark", u, v, 26, h - 60, 9)
    park.cyl("lamp_collar", "steelbright", u, v, h - 120, h - 108, 14)
    park.box("lamp_cage", "dark", u - 18, u + 18, v - 18, v + 18, h - 60, h)
    park.box("lamp_glass", "lampglow", u - 13, u + 13, v - 13, v + 13, h - 58, h - 6, shadow=False)
    park.box("lamp_cap", "dark", u - 24, u + 24, v - 24, v + 24, h, h + 8)
    park.ball("lamp_finial", "steelbright", u, v, h + 16, 8)
    if lit:
        park.light("lamp_light", u, v, h - 20, 160, 1900, (255, 205, 150))
    bump("lamps")
    return True


def bench(park, u, v, along="u", back=1):
    """A bench 180 long, seat 50 high; back=-1/+1 is the side the backrest is on (local v for along='u')."""
    if along == "u":
        park.box("bench_seat", "steel", u - 90, u + 90, v - 22, v + 22, 44, 50)
        park.box("bench_back", "steel", u - 90, u + 90, v + back * 18, v + back * 26, 50, 95)
        park.box("bench_leg", "dark", u - 80, u - 70, v - 20, v + 20, 0, 44)
        park.box("bench_leg", "dark", u + 70, u + 80, v - 20, v + 20, 0, 44)
    else:
        park.box("bench_seat", "steel", u - 22, u + 22, v - 90, v + 90, 44, 50)
        park.box("bench_back", "steel", u + back * 18, u + back * 26, v - 90, v + 90, 50, 95)
        park.box("bench_leg", "dark", u - 20, u + 20, v - 80, v - 70, 0, 44)
        park.box("bench_leg", "dark", u - 20, u + 20, v + 70, v + 80, 0, 44)
    bump("benches")


def chair(park, u, v, along="u", back=1, mk="furndark"):
    if along == "u":
        park.box("chair_seat", mk, u - 22, u + 22, v - 22, v + 22, 42, 48)
        park.box("chair_back", mk, u - 22, u + 22, v + back * 20, v + back * 26, 48, 90)
        park.cyl("chair_ped", "dark", u, v, 0, 42, 6)
        park.cyl("chair_foot", "dark", u, v, 0, 4, 22)
    else:
        park.box("chair_seat", mk, u - 22, u + 22, v - 22, v + 22, 42, 48)
        park.box("chair_back", mk, u + back * 20, u + back * 26, v - 22, v + 22, 48, 90)
        park.cyl("chair_ped", "dark", u, v, 0, 42, 6)
        park.cyl("chair_foot", "dark", u, v, 0, 4, 22)


def cafe_table(park, u, v, h=72.0, r=45.0, mk="white"):
    park.cyl("cafe_top", mk, u, v, h, h + 6, r)
    park.cyl("cafe_stem", "dark", u, v, 0, h, 5)
    park.cyl("cafe_foot", "dark", u, v, 0, 4, 26)


def table_set(park, u, v, along="u"):
    cafe_table(park, u, v)
    if along == "u":
        chair(park, u - 75, v, "v", back=-1)
        chair(park, u + 75, v, "v", back=1)
    else:
        chair(park, u, v - 75, "u", back=-1)
        chair(park, u, v + 75, "u", back=1)


def sofa(park, u, v, length=260.0, along="u", back=1):
    if along == "u":
        park.box("sofa_seat", "fabric", u - length / 2, u + length / 2, v - 45, v + 45, 36, 50)
        park.box("sofa_back", "fabric", u - length / 2, u + length / 2, v + back * 35, v + back * 55, 50, 92)
        park.box("sofa_arm", "furndark", u - length / 2 - 12, u - length / 2, v - 50, v + 55, 30, 62)
        park.box("sofa_arm", "furndark", u + length / 2, u + length / 2 + 12, v - 50, v + 55, 30, 62)
    else:
        park.box("sofa_seat", "fabric", u - 45, u + 45, v - length / 2, v + length / 2, 36, 50)
        park.box("sofa_back", "fabric", u + back * 35, u + back * 55, v - length / 2, v + length / 2, 50, 92)
        park.box("sofa_arm", "furndark", u - 50, u + 55, v - length / 2 - 12, v - length / 2, 30, 62)
        park.box("sofa_arm", "furndark", u - 50, u + 55, v + length / 2, v + length / 2 + 12, 30, 62)


def pergola(park, clear, u, v, w, d, tag, shade=True):
    if not reserve(park, clear, tag, u - w / 2, u + w / 2, v - d / 2, v + d / 2, 0, 400):
        return False
    for (pu, pv) in ((u - w / 2 + 20, v - d / 2 + 20), (u + w / 2 - 20, v - d / 2 + 20),
                     (u - w / 2 + 20, v + d / 2 - 20), (u + w / 2 - 20, v + d / 2 - 20),
                     (u, v - d / 2 + 20), (u, v + d / 2 - 20)):
        park.box("pergola_post", "white", pu - 12, pu + 12, pv - 12, pv + 12, 0, 330)
    park.box("pergola_beam", "dark", u - w / 2, u + w / 2, v - d / 2 + 8, v - d / 2 + 32, 330, 350)
    park.box("pergola_beam", "dark", u - w / 2, u + w / 2, v + d / 2 - 32, v + d / 2 - 8, 330, 350)
    park.box("pergola_beam", "dark", u - w / 2, u - w / 2 + 24, v - d / 2, v + d / 2, 330, 350)
    park.box("pergola_beam", "dark", u + w / 2 - 24, u + w / 2, v - d / 2, v + d / 2, 330, 350)
    n = max(3, int(w / 55))
    for i in range(n):
        su = u - w / 2 + 40 + i * (w - 80) / max(1, n - 1)
        park.box("pergola_slat", "white", su - 6, su + 6, v - d / 2, v + d / 2, 350, 362)
    if shade:
        park.box("pergola_shade", "shade", u - w / 2 + 40, u + w / 2 - 40, v - d / 2 + 40, v + d / 2 - 40,
                 362, 364)
    bench(park, u - w / 4, v, "u", back=1)
    bench(park, u + w / 4, v, "u", back=1)
    planter(park, u - w / 2 - 90, v + d / 2, r=60)
    planter(park, u + w / 2 + 90, v + d / 2, r=60)
    return True


def festoon(park, u0, v0, u1, v1, z=500.0, sag=110.0, n=9):
    pts = []
    for i in range(n + 1):
        t = i / float(n)
        pts.append((u0 + (u1 - u0) * t, v0 + (v1 - v0) * t, z - sag * math.sin(math.pi * t)))
    for i in range(n):
        park.seg("festoon_wire", "wire", pts[i], pts[i + 1], 2.0, 2.0, ext=1.0)
    for i in range(1, n):
        park.ball("festoon_bulb", "bulb", pts[i][0], pts[i][1], pts[i][2] - 8, 8, shadow=False)
    bump("festoons")


def ring(park, part, mk, u, v, rx, ry, z0, z1, thick, n=32, shadow=True):
    pts = [(u + rx * math.cos(2.0 * math.pi * i / n), v + ry * math.sin(2.0 * math.pi * i / n))
           for i in range(n + 1)]
    for i in range(n):
        p0 = (pts[i][0], pts[i][1], (z0 + z1) / 2.0)
        p1 = (pts[i + 1][0], pts[i + 1][1], (z0 + z1) / 2.0)
        park.seg(part, mk, p0, p1, thick, z1 - z0, ext=0.0, shadow=shadow)


def arch_rib(park, part, mk, u, v0, v1, z_spring, z_apex, segs=14, w=34.0, h=52.0, ext=6.0, shadow=True):
    """A half-ellipse arch in the v-z plane at u, from (v0, z_spring) over the apex to (v1, z_spring)."""
    pts = []
    for i in range(segs + 1):
        th = math.pi * i / segs
        vv = (v0 + v1) / 2.0 - (v1 - v0) / 2.0 * math.cos(th)
        zz = z_spring + (z_apex - z_spring) * math.sin(th)
        pts.append((u, vv, zz))
    for i in range(segs):
        park.seg(part, mk, pts[i], pts[i + 1], w, h, ext=ext, shadow=shadow)
    return pts


def fountain(park, clear, u, v, r, tag, glow="glowwhite", light_rgb=(170, 210, 255)):
    if not reserve(park, clear, tag + " fountain", u - r - 120, u + r + 120, v - r - 120, v + r + 120, 0, 320):
        return False
    ring(park, "fountain_rim", "stone", u, v, r, r, 0, 55, 45)
    park.disc("fountain_water", "water", u, v, 40, r - 30, r - 30, 3)
    park.cyl("fountain_pedestal", "stonedark", u, v, 55, 120, 110)
    park.cyl("fountain_bowl", "stone", u, v, 120, 132, 320)
    park.disc("fountain_bowlwater", "water", u, v, 132, 290, 290, 2)
    park.cyl("fountain_jet", glow, u, v, 134, 260, 12, shadow=False)
    park.ball("fountain_globe", glow, u, v, 275, 35, shadow=False)
    park.light(tag + "_light", u, v, 300, 150, 1500, light_rgb)
    bump("fountains")
    return True


# ------------------------------------------------------------------ the grand gate
def gate_tower(park, u, v, tag):
    """One entry tower: plinth, shaft with lit glass slots, band, upper stage, stepped roof and a finial."""
    park.box("tower_plinth", "stonedark", u - 450, u + 450, v - 650, v + 650, 0, 100)
    park.box("tower_plinth_cap", "steelbright", u - 460, u + 460, v - 660, v + 660, 100, 112)
    park.box("tower_shaft", "white", u - 400, u + 400, v - 600, v + 600, 112, 1900)
    for sgn in (-1.0, 1.0):
        vu = v + sgn * 600.0
        for k in (-1, 0, 1):
            cu = u + k * 210.0
            park.box("tower_glass", "glass", cu - 55, cu + 55, vu - 8, vu + 8, 380, 1620, shadow=False)
            park.box("tower_glow", "glowwarm", cu - 38, cu + 38, vu - sgn * 12, vu - sgn * 8, 420, 1580,
                     shadow=False)
        pu = u + sgn * 400.0
        for k in (-1, 1):
            cv = v + k * 300.0
            park.box("tower_glass", "glass", pu - 8, pu + 8, cv - 45, cv + 45, 500, 1500, shadow=False)
            park.box("tower_glow", "glowwarm", pu - sgn * 12, pu - sgn * 8, cv - 30, cv + 30, 540, 1460,
                     shadow=False)
    park.box("tower_band", "stone", u - 420, u + 420, v - 620, v + 620, 1900, 1990)
    park.box("tower_band_glow", "glowwarm", u - 424, u + 424, v - 624, v + 624, 1950, 1962, shadow=False)
    park.box("tower_upper", "white", u - 330, u + 330, v - 530, v + 530, 1990, 2380)
    park.box("tower_upper_glass", "glass", u - 334, u - 330, v - 300, v + 300, 2140, 2300, shadow=False)
    park.box("tower_cornice", "dark", u - 360, u + 360, v - 560, v + 560, 2380, 2440)
    for i in range(5):
        f = 1.0 - i * 0.18
        park.box("tower_roof", "stonedark", u - 300 * f, u + 300 * f, v - 500 * f, v + 500 * f,
                 2440 + i * 62, 2440 + (i + 1) * 62)
    park.cyl("tower_finial", "glowwhite", u, v, 2750, 2900, 16, shadow=False)
    park.ball("tower_finial_globe", "glowwhite", u, v, 2915, 26, shadow=False)
    park.light(tag + "_tower_light", u, v, 2050, 180, 1600, (255, 214, 170))


def gate(park, clear):
    gu = 10000.0
    if not reserve(park, clear, "grand gate", 9500, 10500, 11800, 18200, 0, 3000):
        return False
    for vc, tag in ((12500.0, "w"), (17500.0, "e")):
        gate_tower(park, gu, vc, tag)
    va, vb = 13100.0, 16900.0
    n_lanes = 8
    pier = 100.0
    lane = (vb - va - (n_lanes - 1) * pier) / n_lanes
    for k in range(n_lanes + 1):
        vv = va + k * (lane + pier)
        park.box("ticket_pier", "stonedark", gu - 280, gu + 280, vv - pier / 2, vv + pier / 2, 0, 450)
        park.box("ticket_pier_cap", "steelbright", gu - 300, gu + 300, vv - pier / 2 - 10, vv + pier / 2 + 10,
                 450, 462)
    for k in range(n_lanes):
        vl = va + k * (lane + pier) + pier / 2
        vr = vl + lane
        arch_rib(park, "ticket_arch", "steel", gu, vl, vr, 450, 640, segs=8, w=60, h=26, ext=4)
        arch_rib(park, "ticket_arch_glow", "glowwarm", gu, vl + 30, vr - 30, 440, 610, segs=8, w=14, h=8,
                 ext=2, shadow=False)
        park.box("ticket_floor", "granite", gu - 280, gu + 280, vl, vr, 2, 5)
    park.box("gate_lintel", "white", gu - 300, gu + 300, va, vb, 640, 900)
    park.box("gate_lintel_glow", "glowwarm", gu - 304, gu + 304, va, vb, 700, 712, shadow=False)
    park.box("gate_lintel_trim", "dark", gu - 320, gu + 320, va, vb, 880, 900)
    for sgn in (-1.0, 1.0):
        arch_rib(park, "gate_arch", "steel", gu + sgn * 150, va, vb, 900, 2350, segs=18, w=38, h=58, ext=8)
        arch_rib(park, "gate_arch_light", "glowwarm", gu + sgn * 150, va + 40, vb - 40, 890, 2310, segs=18,
                 w=8, h=8, ext=2, shadow=False)
        for k in range(1, 9):
            th = math.pi * k / 9.0
            vv = (va + vb) / 2.0 - (vb - va) / 2.0 * math.cos(th)
            zz = 900 + (2350 - 900) * math.sin(th)
            park.seg("gate_arch_spacer", "dark", (gu + sgn * 150, vv, zz), (gu - sgn * 150, vv, zz), 8, 8,
                     ext=8)
    park.box("gate_sign_board", "black", gu - 45, gu + 45, 13800, 16200, 2040, 2290)
    park.box("gate_sign_glow", "glowwarm", gu - 49, gu + 49, 13900, 16100, 2090, 2102, shadow=False)
    park.box("gate_sign_glow", "glowwarm", gu - 49, gu + 49, 13900, 16100, 2230, 2242, shadow=False)
    park.text("gate_name_w", PARK_NAME, gu - 60, 15000, 2160, 180, 250)
    park.text("gate_name_e", PARK_NAME, gu + 60, 15000, 2160, 0, 250)
    park.text("gate_sub_w", "THEME PARK", gu - 310, 15000, 780, 180, 70, (255, 214, 170))
    park.text("gate_sub_e", "THEME PARK", gu + 310, 15000, 780, 0, 70, (255, 214, 170))
    park.light("gate_arch_light", gu, 15000, 1900, 220, 2200, (255, 210, 160))
    return True


def ticket_booths(park, clear):
    if not reserve(park, clear, "ticket booths", 2000, 8800, 9050, 9400, 0, 380):
        return
    for cu in (2600.0, 4600.0, 6600.0, 8600.0):
        park.box("booth_base", "stonedark", cu - 200, cu + 200, 9050, 9400, 2, 40)
        park.box("booth_body", "white", cu - 200, cu + 200, 9050, 9400, 40, 320)
        park.box("booth_glass", "glass", cu - 170, cu + 170, 9392, 9400, 130, 280, shadow=False)
        park.box("booth_window_glow", "glowwarm", cu - 150, cu + 150, 9388, 9392, 150, 260, shadow=False)
        park.box("booth_roof", "dark", cu - 230, cu + 230, 9020, 9430, 320, 350)
        park.box("booth_roof_glow", "glowwarm", cu - 210, cu + 210, 9430, 9440, 330, 342, shadow=False)
    park.text("tickets_sign", "TICKETS", 5400, 9100, 470, 90, 90)


# ------------------------------------------------------------------ shops and cafes
def build_shop(park, clear, u0, vf, face, name, kind):
    w, d = 1900.0, 1600.0
    vp0 = vf - d if face > 0 else vf
    vp1 = vf if face > 0 else vf + d
    if not reserve(park, clear, "shop %s" % name, u0 - 20, u0 + w + 20, min(vp0, vp1) - 140,
                   max(vp0, vp1) + 20, 0, 520):
        return False

    def B(part, mk, fu0, fu1, fv0, fv1, z0, z1, shadow=True):
        va, vb = vf - face * fv0, vf - face * fv1
        park.box(part, mk, u0 + min(fu0, fu1), u0 + max(fu0, fu1), min(va, vb), max(va, vb), z0, z1,
                 shadow=shadow)

    B("shop_floor", "granite", 0, w, 0, d, 0, 2)
    B("shop_wall", "white", 0, 25, 0, d, 2, 420)
    B("shop_wall", "white", w - 25, w, 0, d, 2, 420)
    B("shop_wall", "white", 0, w, d - 25, d, 2, 420)
    B("shop_pier", "dark", 0, 70, 0, 70, 2, 420)
    B("shop_pier", "dark", w - 70, w, 0, 70, 2, 420)
    B("shop_lintel", "dark", 0, w, 0, 70, 380, 420)
    B("shop_roof", "stone", -25, w + 25, -40, d + 25, 420, 450)
    B("shop_parapet", "stonedark", -25, w + 25, -40, -20, 450, 480)
    B("shop_parapet", "stonedark", -25, w + 25, d + 5, d + 25, 450, 480)
    B("shop_parapet", "stonedark", -25, -5, -40, d + 25, 450, 480)
    B("shop_parapet", "stonedark", w + 5, w + 25, -40, d + 25, 450, 480)
    B("shop_sign_band", "black", 90, w - 90, -8, 0, 320, 380)
    B("shop_sign_glow", "glowwarm", 110, w - 110, -10, -8, 330, 338, shadow=False)
    B("shop_awning", "shade", 120, w - 120, -120, 0, 300, 304)
    B("shop_awning_edge", "navy", 120, w - 120, -120, -110, 296, 306)
    for fu in (130.0, w - 130.0):
        B("shop_awning_rod", "dark", fu - 4, fu + 4, -110, 0, 304, 380)
    B("shop_threshold", "steel", 70, w - 70, -20, 0, 2, 4)
    park.text("shop_name_" + name.split()[0].lower(), name, u0 + w / 2.0, vf + face * 22.0, 350,
              90 if face > 0 else 270, 38)
    planter(park, u0 + 120, vf + face * 110, r=50, h=40)
    planter(park, u0 + w - 120, vf + face * 110, r=50, h=40)
    for k in range(3):
        fu = w * (0.25 + 0.25 * k)
        B("shop_pendant_wire", "dark", fu - 1, fu + 1, 700, 702, 330, 420)
        B("shop_pendant", "bulb", fu - 22, fu + 22, 680, 724, 300, 330, shadow=False)
    B("shop_backlight", "glowwarm", 60, w - 60, d - 32, d - 27, 300, 312, shadow=False)

    if kind == "shop":
        B("shop_counter", "stonedark", w * 0.3, w * 0.7, d - 380, d - 280, 2, 108)
        B("shop_counter_top", "steelbright", w * 0.28, w * 0.72, d - 390, d - 270, 108, 114)
        B("shop_counter_glow", "glowwarm", w * 0.3, w * 0.7, d - 284, d - 280, 60, 100, shadow=False)
        for k in range(4):
            z0 = 130 + k * 48
            B("shop_shelf", "furndark", w * 0.25, w * 0.75, d - 110, d - 80, z0, z0 + 6)
            for j in range(6):
                fu = w * 0.27 + j * (w * 0.46 / 5.0)
                mk = ("glowwarm", "glowcool", "glowwhite", "leaf")[(j + k) % 4]
                B("shop_goods", mk, fu - 14, fu + 14, d - 105, d - 85, z0 + 6, z0 + 28, shadow=False)
        for sgn in (-1.0, 1.0):
            fu = w / 2.0 + sgn * (w / 2.0 - 90.0)
            for k in range(3):
                z0 = 150 + k * 55
                B("shop_shelf", "furndark", fu - 18, fu + 18, 400, d - 420, z0, z0 + 6)
                B("shop_goods", "glowcool", fu - 14, fu + 14, 430, d - 450, z0 + 6, z0 + 30, shadow=False)
        for (tu, tv) in ((w * 0.32, 620.0), (w * 0.68, 620.0)):
            B("shop_table", "white", tu - 70, tu + 70, tv - 45, tv + 45, 70, 78)
            B("shop_table_leg", "dark", tu - 5, tu + 5, tv - 5, tv + 5, 2, 70)
            for j in range(3):
                B("shop_goods", ("glowwarm", "glowcool", "leaf2")[j], tu - 50 + j * 36, tu - 30 + j * 36,
                  tv - 30, tv + 30, 78, 104, shadow=False)
        for fu in (w * 0.22, w * 0.78):
            B("shop_fitting", "glass", fu - 60, fu + 60, d - 300, d - 290, 2, 260, shadow=False)
            B("shop_fitting_frame", "dark", fu - 64, fu + 64, d - 304, d - 286, 260, 270)
    elif kind == "cafe":
        B("cafe_bar", "stonedark", w - 480, w - 280, 300, d - 300, 2, 104)
        B("cafe_bar_top", "steelbright", w - 490, w - 270, 290, d - 290, 104, 110)
        B("cafe_bar_glow", "glowwarm", w - 480, w - 282, 300, d - 300, 50, 96, shadow=False)
        B("cafe_machine", "steelbright", w - 450, w - 320, d - 560, d - 460, 110, 180)
        B("cafe_machine_head", "dark", w - 445, w - 325, d - 550, d - 470, 180, 210)
        B("cafe_case", "furnglass", w - 460, w - 300, 420, 760, 110, 160, shadow=False)
        B("cafe_case_goods", "glowwarm", w - 445, w - 315, 440, 740, 112, 135, shadow=False)
        B("cafe_menu", "black", w / 2 - 260, w / 2 + 260, d - 32, d - 26, 230, 330)
        B("cafe_menu_glow", "glowwhite", w / 2 - 240, w / 2 + 240, d - 34, d - 32, 250, 310, shadow=False)
        for tv in (420.0, 760.0, 1100.0):
            table_set(park, u0 + w / 2.0, vf - face * tv)
        sofa(park, u0 + 220, vf - face * 700, length=460, along="v", back=1)
        for fu in (w * 0.25, w * 0.55, w * 0.8):
            B("cafe_stool", "furndark", fu - 18, fu + 18, 330, 366, 2, 66)
            B("cafe_stool_top", "steel", fu - 20, fu + 20, 330, 366, 66, 72)
    elif kind == "sweets":
        B("sweet_counter", "stonedark", w * 0.2, w * 0.8, d - 360, d - 260, 2, 104)
        B("sweet_counter_top", "steelbright", w * 0.18, w * 0.82, d - 370, d - 250, 104, 110)
        B("sweet_case", "furnglass", w * 0.24, w * 0.76, d - 350, d - 270, 110, 170, shadow=False)
        for j in range(7):
            fu = w * 0.27 + j * (w * 0.46 / 6.0)
            mk = ("glowwarm", "glowcool", "glowwhite")[j % 3]
            B("sweet_goods", mk, fu - 18, fu + 18, d - 340, d - 280, 112, 150, shadow=False)
        for k in range(4):
            z0 = 140 + k * 52
            B("sweet_shelf", "furndark", w * 0.15, w * 0.85, d - 110, d - 80, z0, z0 + 6)
            for j in range(8):
                fu = w * 0.18 + j * (w * 0.64 / 7.0)
                B("sweet_jar", ("glowwarm", "glowcool")[(j + k) % 2], fu - 10, fu + 10, d - 105, d - 85,
                  z0 + 6, z0 + 26, shadow=False)
        for (tu, tv) in ((w * 0.3, 520.0), (w * 0.7, 520.0)):
            cafe_table(park, u0 + tu, vf - face * tv, h=68, r=40, mk="white")
            chair(park, u0 + tu - 70, vf - face * tv, "v", back=-1)
            chair(park, u0 + tu + 70, vf - face * tv, "v", back=1)
    else:  # toys
        for j in range(3):
            fu = 200 + j * 300
            B("toy_cabinet", "black", fu - 55, fu + 55, d - 240, d - 160, 2, 220)
            B("toy_screen", "glowcool", fu - 42, fu + 42, d - 244, d - 238, 120, 200, shadow=False)
            B("toy_marquee", "glowwarm", fu - 50, fu + 50, d - 246, d - 240, 205, 218, shadow=False)
            B("toy_panel", "steelbright", fu - 35, fu + 35, d - 200, d - 170, 100, 116)
        for sgn in (-1.0, 1.0):
            fu = w / 2.0 + sgn * (w / 2.0 - 90.0)
            for k in range(3):
                z0 = 160 + k * 58
                B("toy_shelf", "furndark", fu - 20, fu + 20, 400, d - 420, z0, z0 + 6)
                for j in range(5):
                    fv = 460 + j * 160
                    mk = ("glowwarm", "glowcool", "leaf", "glowwhite")[j % 4]
                    B("toy_box", mk, fu - 16, fu + 16, fv - 45, fv + 45, z0 + 6, z0 + 34, shadow=False)
        B("toy_playtable", "white", w * 0.35, w * 0.65, 480, 700, 66, 74)
        B("toy_playtable_leg", "dark", w * 0.35, w * 0.65, 585, 595, 2, 66)
    return True


def shops(park, clear):
    south = {0: ("shop", "ORBIT OUTFITTERS"), 1: ("cafe", "LUMEN CAFE"), 2: ("sweets", "COMET CANDY"),
             3: ("shop", "STARDUST BOOKS"), 4: ("toys", "NOVA TOYS"), 5: None, 6: ("cafe", "METEOR MUGS")}
    north = {0: ("cafe", "COSMO COFFEE"), 1: ("shop", "SOLAR SKATES"), 2: ("toys", "AURORA ARCADE"),
             3: ("sweets", "PLANET POP"), 4: ("shop", "NEBULA NOOK"), 5: None, 6: ("shop", "GALAXY GIFTS")}
    n = 0
    for i, spec in sorted(south.items()):
        if not spec:
            continue
        if build_shop(park, clear, SLOT0 + i * PITCH, SF0, 1.0, spec[1], spec[0]):
            n += 1
    for i, spec in sorted(north.items()):
        if not spec:
            continue
        if build_shop(park, clear, SLOT0 + i * PITCH, SF1, -1.0, spec[1], spec[0]):
            n += 1
    log("shops built %d of %d" % (n, sum(1 for s in list(south.values()) + list(north.values()) if s)))


# ------------------------------------------------------------------ street, plaza, lake, gardens
def street(park):
    path(park, 10000, 29900, SF0, 14400, mk="pavers")
    path(park, 10000, 29900, 14400, 15600, mk="granite")
    path(park, 10000, 29900, 15600, SF1, mk="pavers")
    path(park, 100, 9600, 9000, 21000, mk="concrete")     # entry plaza
    path(park, 0, 29900, 700, 1500, mk="concrete")        # south promenade
    path(park, 0, 29100, 29000, 29800, mk="concrete")     # north promenade
    path(park, 800, 1600, 1500, 9000)                     # connector: entry plaza to the south promenade
    path(park, 7600, 8400, 1500, 13800)                   # connector: south promenade to the main street
    path(park, 29100, 29900, 1500, 29000)                 # east edge walk
    path(park, 6600, 7400, 21000, 29000)                  # gate north exit
    path(park, 23400, 25300, 11000, 13800)                # midway plaza to the main street
    path(park, 23400, 24200, 16800, 18800)                # main street to the lake
    path(park, 18000, 29100, 18800, 19600)                # lake promenade
    path(park, 18000, 29000, 1500, 11000, mk="stone")     # midway plaza
    # quay rim round the outer edges (open to the other plots on the north); corners butt, never overlap
    park.box("quay_rim", "stone", 0, 100, 100, 9000, 0, 20)
    park.box("quay_rim", "stone", 0, 100, 21000, 30000, 0, 20)
    park.box("quay_rim", "stone", 100, 29900, 0, 100, 0, 20)
    park.box("quay_rim", "stone", 29900, 30000, 100, 13200, 0, 20)
    park.box("quay_rim", "stone", 29900, 30000, 16800, 29900, 0, 20)


def midway_plaza(park, clear):
    fountain(park, clear, 23500, 6250, 1200, "midway")
    pergola(park, clear, 19200, 2700, 800, 600, "plaza pergola sw")
    pergola(park, clear, 27800, 2700, 800, 600, "plaza pergola se")
    pergola(park, clear, 19200, 9800, 800, 600, "plaza pergola nw")
    pergola(park, clear, 27800, 9800, 800, 600, "plaza pergola ne")
    for k in range(8):
        ang = 2.0 * math.pi * k / 8.0
        bu = 23500 + 2600 * math.cos(ang)
        bv = 6250 + 2400 * math.sin(ang)
        if abs(bv - 6250) < 2100:
            bench(park, bu, bv, "v" if abs(math.sin(ang)) > 0.5 else "u",
                  back=1 if math.sin(ang) > 0 else -1)
    for (tu, tv, mk) in ((20600, 3700, "leaf"), (26400, 3700, "leaf2"), (20600, 9000, "leaf2"),
                         (26400, 9000, "leaf"), (23500, 10200, "leaf")):
        tree(park, clear, tu, tv, 1.1, mk, in_planter=True)
    lamp(park, clear, 22000, 3200)
    lamp(park, clear, 25000, 3200, lit=False)
    lamp(park, clear, 22000, 9500, lit=False)
    lamp(park, clear, 25000, 9500)


def lake(park, clear):
    u0, u1, v0, v1 = 20000.0, 28000.0, 20500.0, 27500.0
    if not spot(park, clear, "lake", u0 - 100, u1 + 100, v0 - 100, v1 + 100, 0, 600):
        return False
    park.box("lake_floor", "stonedark", u0, u1, v0, v1, 0, 6)
    park.box("lake_water", "water", u0 + 40, u1 - 40, v0 + 40, v1 - 40, 26, 30, shadow=False)
    pu0, pu1 = 23150.0, 23850.0
    park.box("lake_rim", "stone", u0, u1, v0, v0 + 60, 0, 50)
    park.box("lake_rim", "stone", u0, pu0, v1 - 60, v1, 0, 50)
    park.box("lake_rim", "stone", pu1, u1, v1 - 60, v1, 0, 50)
    park.box("lake_rim", "stone", u0, u0 + 60, v0, v1, 0, 50)
    park.box("lake_rim", "stone", u1 - 60, u1, v0, v1, 0, 50)
    park.box("lake_rim_cap", "steelbright", u0 - 10, u1 + 10, v0 - 10, v0 + 70, 50, 58)
    park.box("lake_rim_cap", "steelbright", u0 - 10, pu0, v1 - 70, v1 + 10, 50, 58)
    park.box("lake_rim_cap", "steelbright", pu1, u1 + 10, v1 - 70, v1 + 10, 50, 58)
    park.box("lake_rim_cap", "steelbright", u0 - 10, u0 + 70, v0, v1, 50, 58)
    park.box("lake_rim_cap", "steelbright", u1 - 70, u1 + 10, v0, v1, 50, 58)
    # pier over the water and a pavilion at its end (deck 2 cm above the rim cap)
    park.box("pier_deck", "granite", pu0, pu1, v0, v1, 60, 68)
    for k in range(5):
        pv = v0 + 500 + k * 1600
        park.box("pier_post", "dark", pu0 + 40, pu0 + 90, pv - 25, pv + 25, 6, 60)
        park.box("pier_post", "dark", pu1 - 90, pu1 - 40, pv - 25, pv + 25, 6, 60)
    for (ru0, ru1) in ((pu0, pu0 + 10), (pu1 - 10, pu1)):
        park.box("pier_rail", "dark", ru0, ru1, v0 + 60, v1 - 60, 68, 120)
        for k in range(16):
            rv = v0 + 200 + k * 450
            park.box("pier_rail_post", "dark", ru0, ru1, rv - 5, rv + 5, 68, 132)
    park.box("pier_rail", "dark", pu0, pu1, v1 - 70, v1 - 60, 68, 120)
    for k in range(3):  # steps up the south bank to the pier
        park.box("pier_step", "stone", pu0, pu1, v0 - 10 - (3 - k) * 55, v0 - 10 - (2 - k) * 55,
                 0, 18 + k * 17)
    pav_u, pav_v = 23500.0, 23400.0
    park.box("pavilion_deck", "granite", pu0, pu1, pav_v - 350, pav_v + 350, 60, 68)
    for (cu, cv) in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
        park.box("pavilion_col", "white", pav_u + cu * 300 - 16, pav_u + cu * 300 + 16,
                 pav_v + cv * 300 - 16, pav_v + cv * 300 + 16, 68, 368)
    park.box("pavilion_rail", "dark", pu0, pu1, pav_v - 350, pav_v - 340, 68, 128)
    park.box("pavilion_rail", "dark", pu0, pu1, pav_v + 340, pav_v + 350, 68, 128)
    park.box("pavilion_ring", "dark", pav_u - 330, pav_u + 330, pav_v - 330, pav_v + 330, 368, 388)
    park.box("pavilion_roof", "stonedark", pav_u - 420, pav_u + 420, pav_v - 420, pav_v + 420, 388, 418)
    park.box("pavilion_roof2", "stonedark", pav_u - 280, pav_u + 280, pav_v - 280, pav_v + 280, 418, 448)
    park.cyl("pavilion_finial", "glowwarm", pav_u, pav_v, 448, 528, 14, shadow=False)
    # gardens round the lake
    for (tu, mk) in ((19500, "leaf"), (21000, "leaf2"), (22500, "leaf"), (25500, "leaf2"),
                     (27000, "leaf"), (28300, "leaf2")):
        tree(park, clear, tu, 18300, 1.0, mk)
    for k in range(5):
        tree(park, clear, 18400, 21000 + k * 1500, 0.9, "leaf2")
    for k in range(5):
        tree(park, clear, 28800, 21000 + k * 1500, 0.9, "leaf")
    for k in range(5):
        tree(park, clear, 21000 + k * 1800, 28200, 1.0, "leaf")
    for k in range(4):
        lamp(park, clear, 23000 + k * 1400, 19900, lit=(k % 2 == 0))
    clear.claim(park.x0 + u0 - 100, park.x0 + u1 + 100, park.y0 + v0 - 100, park.y0 + v1 + 100,
                park.z, park.z + 600)
    return True


def gardens(park, clear):
    pergola(park, clear, 4500, 6500, 900, 700, "south garden pergola")
    pergola(park, clear, 3500, 24500, 900, 700, "north garden pergola")
    for (tu, tv, s, mk) in ((2400, 3500, 1.0, "leaf"), (6200, 3000, 0.9, "leaf2"), (9800, 4200, 1.1, "leaf"),
                           (12500, 7000, 0.9, "leaf2"), (3000, 10500, 1.0, "leaf"),
                           (12000, 11500, 0.8, "leaf2"),
                           (2200, 19500, 1.0, "leaf2"), (4800, 18800, 0.9, "leaf"),
                           (10500, 19500, 1.1, "leaf"), (13200, 22000, 0.9, "leaf2"),
                           (2500, 27000, 1.0, "leaf"), (11000, 27200, 1.0, "leaf2"),
                           (14200, 26500, 0.8, "leaf")):
        tree(park, clear, tu, tv, s, mk)
    for (bu, bv) in ((3000, 4800), (7000, 4800), (11000, 4800), (3000, 8800), (11000, 8800),
                     (3000, 22500), (9800, 22500), (3000, 27200), (9800, 27200)):
        bench(park, bu, bv, "u", back=1)
    for k in range(5):
        lamp(park, clear, 3000 + k * 5000, 1100, lit=(k % 2 == 0))
        lamp(park, clear, 3000 + k * 5000, 29400, lit=(k % 2 == 0))
    for k in range(3):
        lamp(park, clear, 2950, 1800 + k * 1000, lit=False)
    planter(park, 14000, 23000, r=90, h=50)
    planter(park, 14000, 7000, r=90, h=50)


def east_gate(park, clear):
    eu = 28700.0
    if not reserve(park, clear, "east gate", eu - 300, eu + 300, 12700, 17300, 0, 1900):
        return
    for vc in (13000.0, 17000.0):
        park.box("eg_tower_base", "stonedark", eu - 260, eu + 260, vc - 340, vc + 340, 0, 80)
        park.box("eg_tower", "white", eu - 240, eu + 240, vc - 300, vc + 300, 80, 1100)
        park.box("eg_tower_glow", "glowwarm", eu - 244, eu + 244, vc - 310, vc + 310, 1010, 1022,
                 shadow=False)
        park.box("eg_tower_cap", "dark", eu - 270, eu + 270, vc - 330, vc + 330, 1100, 1160)
        park.cyl("eg_tower_finial", "glowwhite", eu, vc, 1160, 1280, 12, shadow=False)
    arch_rib(park, "eg_arch", "steel", eu, 13300, 16700, 500, 1350, segs=14, w=32, h=44, ext=6)
    arch_rib(park, "eg_arch_glow", "glowwarm", eu, 13350, 16650, 490, 1310, segs=14, w=8, h=8, ext=2,
             shadow=False)
    for k in range(1, 7):
        th = math.pi * k / 7.0
        vv = 15000 - 1700 * math.cos(th)
        zz = 500 + 850 * math.sin(th)
        park.seg("eg_arch_spacer", "dark", (eu, vv, zz), (eu, vv, zz - 60), 6, 6)
    park.text("eg_sign", "COASTERS", eu - 30, 15000, 880, 180, 110)
    park.text("eg_sign_e", "COASTERS", eu + 30, 15000, 880, 0, 110)
    park.light("eg_light", eu, 15000, 1100, 120, 1400, (255, 210, 160))


def street_life(park, clear):
    for i in range(10):
        u = 12000 + i * 1800
        lamp(park, clear, u, 14100, lit=(i % 2 == 0))
        lamp(park, clear, u + 900, 15900, lit=(i % 2 == 1))
    for i in range(5):
        u = 13000 + i * 3600
        tree(park, clear, u, 14600, 0.85, "leaf", in_planter=True)
        tree(park, clear, u + 1800, 15400, 0.85, "leaf2", in_planter=True)
    for i in range(6):
        u = 12400 + i * 3000
        bench(park, u, 14000, "u", back=1)
        bench(park, u + 1500, 16000, "u", back=-1)
    for i in range(6):
        u = 12000 + i * 3000
        festoon(park, u, 14150, u, 15850, z=500, sag=110, n=9)


# ------------------------------------------------------------------ run
SLOT0 = 11400.0
PITCH = 2400.0
SF0, SF1 = 13800.0, 16200.0


def run():
    log("tp_gate_midway run: LUMEN VALLEY gate and main street, prefix %s, folder %s" % (P, FOLDER))
    load_materials()
    destroy_own()
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)

    site = load_site()
    gate_plot, midway_plot = theme_plots(site)
    x0 = min(gate_plot["x0"], midway_plot["x0"])
    y0 = min(gate_plot["y0"], midway_plot["y0"])
    width = max(gate_plot["x1"], midway_plot["x1"]) - x0
    height = max(gate_plot["y1"], midway_plot["y1"]) - y0
    z = gate_plot.get("z")
    if z is None:
        z = midway_plot.get("z")
    if z is None:
        z = site.get("z")
    if z is None:
        z = WATER_Z
        log("site has no z; using the water surface %.0f" % WATER_Z)
    log("plots: gate+midway (%.0f..%.0f, %.0f..%.0f), %.0f x %.0f m, platform datum z %.0f"
        % (x0, x0 + width, y0, y0 + height, width / 100.0, height / 100.0, z))
    if width < 30000.0 or height < 30000.0:
        log("WARNING: the plots are smaller than the 300 x 300 m design; pieces that do not fit are skipped")

    b = Batch()
    park = Park(b, x0, y0, z, width, height)

    # ground platform: the site is new ground over open water, so this job lays its own slab at the site datum
    # (attractions_sites.json z, the same datum every theme-park job uses; ground under it is water).
    probe = clear.ground(x0 + width / 2.0, y0 + height / 2.0)
    log("ground trace under the site centre: %s (the platform datum comes from the site plan)" % probe)
    for (u0, u1) in ((0.0, 15000.0), (15000.0, 30000.0)):
        # checked 100 cm inside the edges (the neighbouring plots' own slabs meet us at the boundary; that is
        # not a blocker), then laid full size
        if spot(park, clear, "platform slab %.0f..%.0f" % (u0, u1), u0 + 100, u1 - 100, 100, height - 100,
                -450, 0):
            park.box("platform_slab", "concrete", u0, u1, 0, height, -450, 0)
    # claimed 100 cm inside the plot edges and below everything built: the two plots stay free to build.
    clear.claim(x0 + 100, x0 + width - 100, y0 + 100, y0 + height - 100, z - 450, z - 40)

    street(park)
    ticket_booths(park, clear)
    gate(park, clear)
    east_gate(park, clear)
    shops(park, clear)
    midway_plaza(park, clear)
    lake(park, clear)
    gardens(park, clear)
    street_life(park, clear)

    n = b.flush()
    log("instances: %d; counts: %s" % (n, dict(sorted(counts.items()))))
    log("add-only: destroyed only old %s actors; nothing hidden, moved or edited; no save" % P)


try:
    run()
except Exception:
    log("FATAL:\n" + traceback.format_exc())
    raise
finally:
    with open(LOG_OUT, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
