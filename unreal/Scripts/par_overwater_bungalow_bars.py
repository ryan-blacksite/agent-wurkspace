"""1044. par_overwater_bungalow_bars (label prefix pobbx_, folder City/Paradise/OverwaterBars).

Job (unreal/Jobs/SWARM.md, table row 1044, word for word): "Overwater bungalow bars: bars on
stilts over turquoise water with glass floors and hammock nets | pobbx_ | City/Paradise/OverwaterBars
| | open".

Ryan's utopia rule (Dec 13), word for word: "We need to remember this needs to be utopia.
Tons of places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!).
Dubai + Vegas + Miami + bougie Chicago + Rodeo drive + Hawaii paradise ... all loaded with
places to hang out and enjoy the ambiance of that place while talking to others. This is a
virtual world!"

What it builds and where (runtime-checked, nothing guessed in advance): two over-water
bungalow bars on steel stilts, each a full bar terrace over open bay water.
  A "REEF & RUM" (preferred centre x 29000, y 14000, yaw -28): the big bar, 24 x 14 m,
    west of the far-shore peninsula and south of the port-entry search box. Planked deck,
    glass floor panels with steel rims, glass-and-steel railings, a roofed bar hut (counter
    with stools, back bar with lit shelves and bottles, pendants), four bistro tables with
    chairs, two lounge chairs with a side table, two hammock nets on posts, lantern posts
    and festoon strands, planter boxes, a lit name sign, and a stair of five steps down to
    a floating boat landing with guide piles, cleats and a ladder.
  B "GLASS TIDE" (preferred centre x 5200, y 18000, yaw 10): the quiet-cove bar, 16 x 10 m,
    in the north-west bay water. Planked deck, glass floor panels, railings, a smaller bar
    kiosk with counter, stools, back bar and bottles, two tables, one hammock net, lantern
    posts, planters, a lit name sign, and a stair down to a small landing float.

Where: both sites are in open bay water (tower_city_bay.py WATER_A: x >= 6500, y >= -9000;
WATER_B: -2500 <= x <= 6500, y >= 6500), clear of the marina, the moored boats, the three
par_island_clubs islands, the four par_party_barges, the port_entry search box, the far-shore
peninsulas, the par_overwater_dining decks and the ship channel wedge (city_ocean.py:
heading 40 deg, half width 12 deg, falloff 10 deg, ramp from 40000 cm). Each bar tries its
preferred centre and then a list of offsets; the first fully clear one wins and is claimed,
the rest are logged and skipped. If no candidate is clear, that bar is not built.

Method: Clearance(own_prefix="pobbx_", allow_water=True) so the bay water does not block
but every real obstacle does; each bar's whole footprint (deck, rails, hut, float, stairs)
is one axis-aligned box checked with is_clear() before anything is queued, and claimed
after. The site is also checked against the River Walk keep-out and the ship-channel wedge
and a set of hard exclusion rectangles for the neighbouring jobs. Water surface z -3750
(tower_city_bay.WZ); the main deck top is 140 cm over it, the landing float 30 cm.

Materials: reuse the bay kit on main where it exists; new flat ones only in
/Game/City/Paradise/OverwaterBars. Every reused mesh/material path below was checked
under unreal/Content/ on main before the old build was touched, so a missing asset aborts
before anything is destroyed. No browns anywhere: whites, light and mid greys, dark steel,
dark tinted glass, pale aqua glass, warm lamps. Everything is instanced: one ISM actor per
part and material. No engine-cube look: planked floors, layered rails, counter nosings,
reveals and LED lines, roof ribs and pendants in the bar.

Safety: the ONLY actors ever destroyed are pobbx_* from a previous run of this script;
nothing else is moved, hidden, re-materialled or deleted, and nothing is hidden.

Run in the live editor (PC session only):  py "Scripts/par_overwater_bungalow_bars.py"
Log: par_overwater_bungalow_bars.txt next to this script. Never saves. Safe to re-run.
Units are cm, z is up.
"""

import math
import os
import re
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import rw_keepout as RWK  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "pobbx_"
FOLDER = "City/Paradise/OverwaterBars"
ASSETS = "/Game/City/Paradise/OverwaterBars"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"   # the emissive copy of the engine text material (job 18)

WZ = -3750.0              # bay water surface (tower_city_bay.WZ)
DECK = WZ + 140.0         # main deck top: 1.4 m over the water
FLOAT_TOP = WZ + 30.0     # boat-landing float deck: 30 cm of freeboard
MARGIN = 50.0

# tower_city_bay.py WATER_A / WATER_B (the real water planes; city_clear's rectangles are coarser).
WATER_A = (6500.0, 400000.0, -9000.0, 400000.0)
WATER_B = (-2500.0, 6500.0, 6500.0, 400000.0)

# city_ocean.py: channel heading HC, half width HW, falloff HF, ramp R0.
SHIP_HEADING, SHIP_HALF, SHIP_FALLOFF, SHIP_RAMP = 40.0, 12.0, 10.0, 40000.0
SHIP_REFUSE_R = 36000.0   # par_boardwalk's conservative radius for "inside the widened wedge"

L = []
STAT = {}
TEXT_Q = []              # (label, words, x, y, z, yaw, size, color)
LIGHT_Q = []             # (label, x, y, z, intensity, radius)


def log(msg):
    L.append(str(msg))
    print("[pobbx] " + str(msg))


def count(key, n=1):
    STAT[key] = STAT.get(key, 0) + n


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw=0.0, pitch=0.0, sx=1.0, sy=None, sz=None, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]


def ism_actor(label, sm, mat, transforms, shadow=True):
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    if sm is None:
        raise RuntimeError("mesh for %s did not load" % label)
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
    if mat is not None:
        comp.set_material(0, mat)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for _m in comp.get_materials():
        if _m is not None:
            mel.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    if not shadow:
        comp.set_editor_property("cast_shadow", False)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("bulb", "wire", "led", "lens", "glow", "leaf", "lantern", "glass",
             "flame", "flower", "liquid", "mirror")


class Batch:
    """Queues instances by (part, mesh, material); one ISM actor per queue at flush."""

    def __init__(self):
        self.q = {}
        self.warned = 0

    def _add(self, key, mesh, mat, t):
        mname = mat.get_name() if mat is not None else "-"
        self.q.setdefault((key, mesh, mname), (mat, []))[1].append(t)

    def box(self, key, mat, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if sx < 0.5 or sy < 0.5 or sz < 0.5:
            if self.warned < 20:
                log("WARNING: degenerate box %s at (%.0f,%.0f,%.0f) %.1fx%.1fx%.1f, skipped"
                    % (key, x, y, z, sx, sy, sz))
            self.warned += 1
            return
        self._add(key, CUBE, mat, xform(x, y, z, yaw, pitch, sx / 100.0, sy / 100.0, sz / 100.0, roll))

    def cyl(self, key, mat, x, y, z0, z1, r, yaw=0.0, pitch=0.0, roll=0.0):
        h = abs(z1 - z0)
        if h < 0.5 or r < 0.5:
            return
        self._add(key, CYL, mat, xform(x, y, (z0 + z1) / 2.0, yaw, pitch, r / 50.0, r / 50.0, h / 100.0, roll))

    def ell(self, key, mat, x, y, z, rx, ry, rz, yaw=0.0):
        if rx < 0.5 or ry < 0.5 or rz < 0.5:
            return
        self._add(key, SPHERE, mat, xform(x, y, z, yaw, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def flush(self):
        names = {}
        for (key, _mesh, _mname) in self.q:
            names[key] = names.get(key, 0) + 1
        used = set()
        n = 0
        for (key, mesh, mname), (mat, ts) in self.q.items():
            safe = re.sub(r"[^A-Za-z0-9_]", "_", mname)
            label = key if names[key] == 1 else "%s_%s" % (key, safe)
            base, k = label, 2
            while label in used:
                label = "%s_%d" % (base, k)
                k += 1
            used.add(label)
            ism_actor(label, mesh, mat, ts, shadow=not key.startswith(NO_SHADOW))
            n += len(ts)
        log("instanced %d pieces in %d actors" % (n, len(self.q)))
        count("instances", n)
        count("ism_actors", len(self.q))
        self.q = {}
        return n


class Frame:
    """A local frame: +x forward, +y to its left, z up from oz; yaw is the heading."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw
        r = math.radians(yaw)
        self.c, self.s = math.cos(r), math.sin(r)

    def w(self, lx, ly):
        return self.ox + self.c * lx - self.s * ly, self.oy + self.s * lx + self.c * ly

    def sub(self, lx, ly, yaw=0.0, dz=0.0):
        x, y = self.w(lx, ly)
        return Frame(self.b, x, y, self.oz + dz, self.yaw + yaw)

    def box(self, key, mat, lx, ly, lz, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.w(lx, ly)
        self.b.box(key, mat, x, y, self.oz + lz, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def slab(self, key, mat, lx0, lx1, ly0, ly1, z0, z1):
        self.box(key, mat, (lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0, (z0 + z1) / 2.0,
                 abs(lx1 - lx0), abs(ly1 - ly0), abs(z1 - z0))

    def cyl(self, key, mat, lx, ly, z0, z1, r):
        x, y = self.w(lx, ly)
        self.b.cyl(key, mat, x, y, self.oz + z0, self.oz + z1, r)

    def ell(self, key, mat, lx, ly, lz, rx, ry, rz, yaw=0.0):
        x, y = self.w(lx, ly)
        self.b.ell(key, mat, x, y, self.oz + lz, rx, ry, rz, self.yaw + yaw)

    def rod(self, key, mat, a, b, w, h=None):
        """A straight bar of square section w (x h) from local point a to b (each (lx, ly, lz))."""
        h = w if h is None else h
        dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
        self.box(key, mat, (a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0, (a[2] + b[2]) / 2.0,
                 ln, w, h, yaw, pitch)

    def text(self, label, words, lx, ly, lz, normal_deg, size, color):
        x, y = self.w(lx, ly)
        TEXT_Q.append((label, words, x, y, self.oz + lz, self.yaw + normal_deg, size, color))


def world_rod(b, key, mat, p, q, w):
    Frame(b, 0.0, 0.0, 0.0).rod(key, mat, p, q, w)


WHITE_TEXT = unreal.Color(r=244, g=246, b=250, a=255)
WARM_TEXT = unreal.Color(r=255, g=238, b=210, a=255)


def spawn_texts():
    n = 0
    for label, words, x, y, z, yaw, size, color in TEXT_Q:
        try:
            a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                          unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
            c = a.text_render
            try:
                c.set_editor_property("text", words)
            except Exception:  # noqa: BLE001
                c.set_text(words)
            c.set_editor_property("world_size", float(size))
            c.set_editor_property("text_render_color", color)
            try:
                c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
                c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
            except Exception as e:  # noqa: BLE001
                log("  text alignment not set for %s: %s" % (label, e))
            try:
                c.set_editor_property("cast_shadow", False)
            except Exception:  # noqa: BLE001
                pass
            if unreal.EditorAssetLibrary.does_asset_exist(TEXT_MAT):
                try:
                    c.set_editor_property("text_material", unreal.load_asset(TEXT_MAT))
                except Exception as e:  # noqa: BLE001
                    log("  text material not set for %s: %s" % (label, e))
            a.set_actor_label(P + label)
            a.set_folder_path(FOLDER + "/Text")
            n += 1
        except Exception as e:  # noqa: BLE001
            log("text %s not made: %s" % (label, e))
    count("texts", n)


def spawn_lights():
    n = 0
    for label, x, y, z, inten, rad in LIGHT_Q:
        try:
            a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
            c = a.point_light_component
            c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
            c.set_editor_property("intensity", float(inten))
            c.set_editor_property("attenuation_radius", float(rad))
            c.set_editor_property("use_temperature", True)
            c.set_editor_property("temperature", 2700.0)
            c.set_editor_property("cast_shadows", False)
            a.set_actor_label(P + label)
            a.set_folder_path(FOLDER + "/Lights")
            n += 1
        except Exception as e:  # noqa: BLE001
            log("light %s not made: %s" % (label, e))
    count("lights", n)


# ------------------------------------------------------------------ materials
# key: (existing asset or None, fallback name, rgb, roughness, metallic, emissive)
MAT_SPEC = {
    "deck": (None, "M_Pobbx_Deck", (0.60, 0.61, 0.62), 0.65, 0.0, 0.0),
    "deck_alt": (None, "M_Pobbx_DeckAlt", (0.53, 0.54, 0.55), 0.65, 0.0, 0.0),
    "deck_dark": (None, "M_Pobbx_DeckEdge", (0.10, 0.10, 0.11), 0.50, 0.60, 0.0),
    "steel": ("/Game/Bay/M_Bay_Steel", "M_Pobbx_Steel", (0.35, 0.36, 0.37), 0.30, 0.85, 0.0),
    "white": ("/Game/Bay/M_Bay_BoatWhite", "M_Pobbx_White", (0.86, 0.87, 0.88), 0.35, 0.0, 0.0),
    "glass": ("/Game/Bay/M_Bay_BoatGlass", "M_Pobbx_Glass", (0.03, 0.05, 0.07), 0.05, 0.30, 0.0),
    "glass_floor": (None, "M_Pobbx_GlassFloor", (0.55, 0.78, 0.80), 0.08, 0.10, 0.0),
    "stone": ("/Game/Bay/MI_Bay_StoneWhite", "M_Pobbx_Stone", (0.80, 0.80, 0.78), 0.35, 0.0, 0.0),
    "black": ("/Game/Materials/Exterior/M_Ext_Black", "M_Pobbx_Black", (0.02, 0.02, 0.02), 0.40, 0.20, 0.0),
    "marble": (None, "M_Pobbx_Marble", (0.88, 0.88, 0.86), 0.12, 0.0, 0.0),
    "cushion": (None, "M_Pobbx_Cushion", (0.78, 0.77, 0.73), 0.90, 0.0, 0.0),
    "canvas": (None, "M_Pobbx_Canvas", (0.84, 0.85, 0.86), 0.85, 0.0, 0.0),
    "leaf": (None, "M_Pobbx_Leaf", (0.035, 0.07, 0.03), 0.60, 0.0, 0.0),
    "soil": (None, "M_Pobbx_Soil", (0.030, 0.030, 0.030), 0.95, 0.0, 0.0),
    "bulb": (None, "M_Pobbx_Bulb", (1.0, 0.76, 0.46), 0.40, 0.0, 10.0),
    "led": (None, "M_Pobbx_LED", (1.0, 0.62, 0.30), 0.50, 0.0, 8.0),
    "rope": (None, "M_Pobbx_Rope", (0.72, 0.71, 0.68), 0.90, 0.0, 0.0),
    "sign": (None, "M_Pobbx_Sign", (0.03, 0.04, 0.06), 0.35, 0.20, 0.10),
    "bottle": (None, "M_Pobbx_Bottle", (0.05, 0.12, 0.09), 0.12, 0.0, 0.0),
    "liquid": (None, "M_Pobbx_Liquid", (0.55, 0.32, 0.08), 0.20, 0.0, 0.0),
}


def make_mat(name, rgb, rough, metal, emit):
    path = "%s/%s" % (ASSETS, name)
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        if not unreal.EditorAssetLibrary.does_directory_exist(ASSETS):
            unreal.EditorAssetLibrary.make_directory(ASSETS)
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError("could not create material %s" % path)
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception:  # noqa: BLE001
        pass
    try:
        m.set_editor_property("two_sided", True)
    except Exception:  # noqa: BLE001
        pass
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
    M = {}
    reused = made = 0
    for key, (path, name, rgb, rough, metal, emit) in MAT_SPEC.items():
        mat = None
        if path and unreal.EditorAssetLibrary.does_asset_exist(path):
            mat = unreal.load_asset(path)
        if mat is None:
            if path:
                log("  material %s: %s missing, making %s" % (key, path, name))
            mat = make_mat(name, rgb, rough, metal, emit)
            made += 1
        else:
            reused += 1
        M[key] = mat
    log("materials: %d reused from the bay kit, %d made in %s" % (reused, made, ASSETS))
    return M


# ------------------------------------------------------------------ furniture
def bistro_chair(f, M, lx, ly, face):
    g = f.sub(lx, ly, face)
    for sx in (-18.0, 18.0):
        for sy in (-19.0, 19.0):
            g.box("chair_leg", M["steel"], sx, sy, 22.0, 2.2, 2.2, 44.0)
    for sy in (-19.0, 19.0):
        g.rod("chair_frame", M["steel"], (-18.0, sy, 15.0), (18.0, sy, 15.0), 1.6)
    for sx in (-18.0, 18.0):
        g.rod("chair_frame", M["steel"], (sx, -19.0, 15.0), (sx, 19.0, 15.0), 1.6)
    g.slab("chair_seat", M["cushion"], -21.0, 21.0, -21.0, 21.0, 44.0, 47.5)
    for sy in (-19.0, 19.0):
        g.rod("chair_back_frame", M["steel"], (-19.0, sy, 46.0), (-24.0, sy, 86.0), 2.2)
    g.box("chair_back", M["cushion"], -22.5, 0.0, 74.0, 2.0, 38.0, 20.0, pitch=7.0)
    g.box("chair_back_cap", M["steel"], -23.5, 0.0, 84.5, 2.6, 41.0, 2.6, pitch=7.0)


def table_round(f, M, lx, ly, r=38.0):
    g = f.sub(lx, ly)
    g.cyl("table_top", M["marble"], 0.0, 0.0, 72.0, 75.0, r)
    g.cyl("table_nosing", M["marble"], 0.0, 0.0, 73.6, 74.6, r + 0.8)
    g.cyl("table_stem", M["steel"], 0.0, 0.0, 2.0, 72.0, 3.4)
    g.box("table_foot", M["steel"], 0.0, 0.0, 1.2, r * 1.5, 6.0, 2.4)
    g.box("table_foot", M["steel"], 0.0, 0.0, 1.1, 6.0, r * 1.5, 2.2)
    for px, py in ((4.0, 0.0), (-4.0, 0.0), (0.0, 4.0), (0.0, -4.0)):
        g.box("table_candle_post", M["steel"], px, py, 82.75, 1.0, 1.0, 12.5)
    g.ell("candle_flame", M["bulb"], 0.0, 0.0, 82.0, 2.0, 2.0, 3.5)
    g.cyl("table_candle_rim", M["steel"], 0.0, 0.0, 89.0, 90.5, 5.0)
    g.cyl("table_candle_base", M["steel"], 0.0, 0.0, 75.0, 76.5, 5.5)


def table_set(f, M, lx, ly, seats=2, r=38.0):
    table_round(f, M, lx, ly, r)
    if seats >= 2:
        f.cyl("table_plate", M["marble"], lx + r * 0.55, ly, 75.0, 76.5, 9.0)
        f.cyl("table_plate", M["marble"], lx - r * 0.55, ly, 75.0, 76.5, 9.0)
        bistro_chair(f, M, lx + r + 33.0, ly, 180.0)
        bistro_chair(f, M, lx - r - 33.0, ly, 0.0)
    if seats >= 4:
        f.cyl("table_plate", M["marble"], lx, ly + r * 0.55, 75.0, 76.5, 9.0)
        f.cyl("table_plate", M["marble"], lx, ly - r * 0.55, 75.0, 76.5, 9.0)
        bistro_chair(f, M, lx, ly + r + 33.0, -90.0)
        bistro_chair(f, M, lx, ly - r - 33.0, 90.0)
    count("tables")


def lounge_chair(f, M, lx, ly, face):
    g = f.sub(lx, ly, face)
    for sx in (-33.0, 33.0):
        for sy in (-31.0, 31.0):
            g.box("lounge_leg", M["steel"], sx, sy, 9.0, 5.0, 5.0, 18.0)
    g.slab("lounge_frame", M["steel"], -36.0, 36.0, -34.0, 34.0, 18.0, 22.0)
    g.slab("lounge_cushion", M["cushion"], -33.0, 34.0, -32.0, 32.0, 22.0, 38.0)
    for s in (-1.0, 1.0):
        g.box("lounge_arm_pad", M["cushion"], -1.0, s * 33.0, 55.0, 74.0, 12.0, 6.0)
        g.box("lounge_arm_post", M["steel"], 28.0, s * 33.0, 37.0, 5.0, 5.0, 30.0)
        g.box("lounge_arm_post", M["steel"], -30.0, s * 33.0, 37.0, 5.0, 5.0, 30.0)
    g.box("lounge_back", M["cushion"], -27.0, 0.0, 56.0, 14.0, 64.0, 44.0, pitch=12.0)
    g.box("lounge_backframe", M["steel"], -33.0, 0.0, 56.0, 2.4, 68.0, 46.0, pitch=12.0)


def side_table(f, M, lx, ly):
    g = f.sub(lx, ly)
    g.cyl("side_table_top", M["marble"], 0.0, 0.0, 44.0, 47.0, 26.0)
    g.cyl("side_table_apron", M["steel"], 0.0, 0.0, 39.0, 44.0, 20.0)
    g.cyl("side_table_stem", M["steel"], 0.0, 0.0, 2.0, 39.0, 2.8)
    g.cyl("side_table_foot", M["steel"], 0.0, 0.0, 0.0, 2.0, 16.0)


def bar_stool(f, M, lx, ly):
    g = f.sub(lx, ly)
    g.cyl("stool_base", M["steel"], 0.0, 0.0, 0.0, 2.5, 19.0)
    g.cyl("stool_stem", M["steel"], 0.0, 0.0, 2.5, 68.0, 2.6)
    g.cyl("stool_ring", M["steel"], 0.0, 0.0, 27.0, 29.5, 16.0)
    g.cyl("stool_seat", M["cushion"], 0.0, 0.0, 68.0, 73.5, 21.0)


def lantern(f, M, lx, ly, z, scale=1.0):
    g = f.sub(lx, ly)
    s = scale
    g.cyl("lantern_base", M["black"], 0.0, 0.0, z, z + 1.5 * s, 6.5 * s)
    g.cyl("lantern_glass", M["bulb"], 0.0, 0.0, z + 1.5 * s, z + 17.0 * s, 5.5 * s)
    for rx, ry in ((5.5, 0.0), (-5.5, 0.0), (0.0, 5.5), (0.0, -5.5)):
        g.box("lantern_rib", M["black"], rx * s, ry * s, z + 9.25 * s, 1.1 * s, 1.1 * s, 15.5 * s)
    g.cyl("lantern_cap", M["black"], 0.0, 0.0, z + 17.0 * s, z + 18.5 * s, 5.0 * s)


def lantern_post(f, M, lx, ly, h=230.0):
    g = f.sub(lx, ly)
    g.cyl("lamp_base", M["black"], 0.0, 0.0, 0.0, 2.5, 12.0)
    g.cyl("lamp_post", M["black"], 0.0, 0.0, 2.5, h, 2.6)
    g.cyl("lamp_collar", M["steel"], 0.0, 0.0, h - 6.0, h - 2.0, 4.0)
    lantern(f, M, lx, ly, h, scale=1.25)
    count("lantern_posts")


def planter_box(f, M, lx, ly, length, tag, along="y"):
    hw = length / 2.0
    g = f.sub(lx, ly, -90.0 if along == "x" else 0.0)
    for sx in (-18.0, 18.0):
        g.box("planter_wall", M["steel"], sx, 0.0, 28.0, 4.0, length, 56.0)
        g.box("planter_coping", M["stone"], sx, 0.0, 58.0, 7.0, length, 4.0)
    for sy in (-(hw - 2.0), hw - 2.0):
        g.box("planter_wall", M["steel"], 0.0, sy, 28.0, 32.0, 4.0, 56.0)
        g.box("planter_coping", M["stone"], 0.0, sy, 58.0, 29.0, 7.0, 4.0)
    g.slab("planter_soil", M["soil"], -16.0, 16.0, -hw + 4.0, hw - 4.0, 42.0, 48.0)
    seed = sum(ord(c) for c in tag)
    for i, fr in enumerate((-0.38, -0.19, 0.0, 0.19, 0.38)):
        dy = fr * length
        g.ell("leaf_shrub", M["leaf"], 0.0, dy, 66.0, 19.0, 19.0, 21.0,
              yaw=float((seed * 37 + i * 83) % 360))
    count("planters")


def bottle_row(f, M, z, pts, phase):
    for i, (lx, ly) in enumerate(pts):
        h = 22.0 + float((phase * 7 + i * 13) % 9)
        f.box("bottle_body", M["bottle"], lx, ly, z + h / 2.0, 7.0, 7.0, h)
        f.box("bottle_neck", M["bottle"], lx, ly, z + h + 4.0, 2.6, 2.6, 8.0)
        f.box("bottle_liquid", M["liquid"], lx, ly, z + h * 0.35, 5.0, 5.0, h * 0.5)


def strand(b, M, f, a, c, top=250.0, sag=60.0):
    """A festoon wire sagging between two local points a and c (each (lx, ly)), with warm bulbs."""
    n = 8
    pts = []
    for i in range(n + 1):
        t = i / float(n)
        lx = a[0] + (c[0] - a[0]) * t
        ly = a[1] + (c[1] - a[1]) * t
        lz = top - sag * 4.0 * t * (1.0 - t)
        pts.append((lx, ly, lz))
    for i in range(n):
        f.rod("festoon_wire", M["black"], pts[i], pts[i + 1], 1.2)
    for i in range(1, n):
        f.ell("festoon_bulb", M["bulb"], pts[i][0], pts[i][1], pts[i][2] - 4.0, 2.6, 2.6, 3.4)
    count("festoons")


# ------------------------------------------------------------------ structure
def deck_floor(f, M, lx0, lx1, ly0, ly1):
    """Butt-jointed ~3 m plank boards in two close grey tones, flush at both edges."""
    x = lx0
    i = 0
    while x < lx1 - 0.5:
        xe = min(x + 300.0, lx1)
        mat = M["deck"] if i % 2 == 0 else M["deck_alt"]
        f.slab("deck_board", mat, x, xe, ly0, ly1, -12.0, 0.0)
        i += 1
        x = xe
    f.slab("deck_edge", M["deck_dark"], lx0, lx1, ly0, ly0 + 8.0, -14.0, -2.0)
    f.slab("deck_edge", M["deck_dark"], lx0, lx1, ly1 - 8.0, ly1, -14.0, -2.0)
    f.slab("deck_edge", M["deck_dark"], lx0, lx0 + 8.0, ly0, ly1, -14.0, -2.0)
    f.slab("deck_edge", M["deck_dark"], lx1 - 8.0, lx1, ly0, ly1, -14.0, -2.0)
    # bearer beams under the boards, 0.5 cm below them (never coplanar).
    y = ly0 + 150.0
    while y < ly1:
        f.slab("deck_bearer", M["deck_dark"], lx0, lx1, y - 9.0, y + 9.0, -26.0, -12.5)
        y += 300.0


def glass_floor_panel(f, M, cx, cy, w, d, tag):
    """A glass floor panel: steel rim frame with the pale aqua glass set inside it, the glass
    top 0.6 cm above the deck boards so the two surfaces never flicker."""
    g = f.sub(cx, cy)
    g.slab("glass_rim", M["steel"], -w / 2.0, w / 2.0, -d / 2.0, -d / 2.0 + 8.0, -8.0, 2.0)
    g.slab("glass_rim", M["steel"], -w / 2.0, w / 2.0, d / 2.0 - 8.0, d / 2.0, -8.0, 2.0)
    g.slab("glass_rim", M["steel"], -w / 2.0, -w / 2.0 + 8.0, -d / 2.0, d / 2.0, -8.0, 2.0)
    g.slab("glass_rim", M["steel"], w / 2.0 - 8.0, w / 2.0, -d / 2.0, d / 2.0, -8.0, 2.0)
    g.slab("glass_floor", M["glass_floor"], -w / 2.0 + 8.0, w / 2.0 - 8.0,
           -d / 2.0 + 8.0, d / 2.0 - 8.0, -5.4, 0.6)
    count("glass_panels")


def deck_piles(f, M, lx0, lx1, ly0, ly1, step=400.0):
    """Steel stilts from 3 m under the water up to the deck bearers."""
    nx = max(2, int(round((lx1 - lx0) / step)) + 1)
    ny = max(2, int(round((ly1 - ly0) / step)) + 1)
    for i in range(nx):
        lx = lx0 + (lx1 - lx0) * (i / float(nx - 1))
        for j in range(ny):
            ly = ly0 + (ly1 - ly0) * (j / float(ny - 1))
            f.cyl("stilt", M["steel"], lx, ly, (WZ - 300.0) - f.oz, -26.0, 18.0)
            f.cyl("stilt_collar", M["deck_dark"], lx, ly, -34.0, -26.0, 22.0)
    count("stilts", nx * ny)


def rail_run(f, M, a, b, skip_start=False, skip_end=False):
    """One railing run from local point a to b (each (lx, ly)): posts, top and mid rails,
    glass infill panels butting their shoes (never coplanar with the deck)."""
    ax, ay = a
    bx, by = b
    ln = math.hypot(bx - ax, by - ay)
    if ln < 50.0:
        return
    n = max(2, int(ln / 150.0) + 1)
    pts = [(ax + (bx - ax) * i / (n - 1), ay + (by - ay) * i / (n - 1)) for i in range(n)]
    lo = 1 if skip_start else 0
    hi = n - 1 if skip_end else n
    for i in range(lo, hi):
        px, py = pts[i]
        f.box("rail_post", M["steel"], px, py, 55.0, 6.0, 6.0, 110.0)
        f.box("rail_shoe", M["steel"], px, py, 3.0, 10.0, 10.0, 6.0)
    ux, uy = (bx - ax) / ln, (by - ay) / ln
    f.rod("rail_top", M["steel"], (ax, ay, 108.0), (bx, by, 108.0), 7.0)
    f.rod("rail_mid", M["steel"], (ax, ay, 60.0), (bx, by, 60.0), 4.0)
    segs = n - 1
    for i in range(segs):
        if (i == 0 and skip_start) or (i == segs - 1 and skip_end):
            continue
        mx = ax + (bx - ax) * (i + 0.5) / segs
        my = ay + (by - ay) * (i + 0.5) / segs
        seg = ln / segs - 14.0
        yaw = math.degrees(math.atan2(uy, ux))
        x, y = f.w(mx, my)
        f.b.box("rail_glass", M["glass"], x, y, f.oz + 56.0, 1.2, seg, 92.0, yaw + 90.0)
    count("rail_runs")


def hammock_net(f, M, cx, cy, face, tag):
    """A hammock net on four posts: rope lattice 45 cm over the deck with side ropes to the posts."""
    g = f.sub(cx, cy, face)
    # four posts (local x along the net's length, 240 cm; width 150 cm)
    for px in (-120.0, 120.0):
        for py in (-75.0, 75.0):
            g.cyl("net_post", M["steel"], px, py, 0.0, 130.0, 4.0)
            g.cyl("net_post_cap", M["black"], px, py, 130.0, 134.0, 5.0)
    # perimeter ropes at net height
    g.rod("net_edge", M["rope"], (-120.0, -75.0, 45.0), (120.0, -75.0, 45.0), 2.4)
    g.rod("net_edge", M["rope"], (-120.0, 75.0, 45.0), (120.0, 75.0, 45.0), 2.4)
    g.rod("net_edge", M["rope"], (-120.0, -75.0, 45.0), (-120.0, 75.0, 45.0), 2.4)
    g.rod("net_edge", M["rope"], (120.0, -75.0, 45.0), (120.0, 75.0, 45.0), 2.4)
    # lattice: long and cross cords every 20 cm
    x = -120.0
    while x <= 120.5:
        g.rod("net_cord", M["rope"], (x, -75.0, 45.0), (x, 75.0, 45.0), 1.2)
        x += 20.0
    y = -75.0
    while y <= 75.5:
        g.rod("net_cord", M["rope"], (-120.0, y, 45.0), (120.0, y, 45.0), 1.2)
        y += 20.0
    # side ropes from net corners up to the post tops
    for px, py in ((-120.0, -75.0), (120.0, -75.0), (-120.0, 75.0), (120.0, 75.0)):
        sx = 130.0 if px < 0 else -130.0
        g.rod("net_rope", M["rope"], (px, py, 45.0), (px + sx * 0.08, py, 128.0), 1.6)
    count("hammock_nets")


def bar_hut(f, M, cx, cy, w, d, tag, phase):
    """A roofed bar hut: four corner posts, canvas roof with ribs, counter with stools,
    back bar with lit shelves and bottles, pendants, LED strip and fridge fronts."""
    g = f.sub(cx, cy)
    hw, hd = w / 2.0, d / 2.0
    for px in (-hw + 10.0, hw - 10.0):
        for py in (-hd + 10.0, hd - 10.0):
            g.box("hut_post", M["steel"], px, py, 150.0, 10.0, 10.0, 300.0)
            g.box("hut_foot", M["steel"], px, py, 3.0, 18.0, 18.0, 6.0)
    # roof: canvas slab with a 0.5 cm reveal over dark ribs, edge trim below the canvas
    g.slab("hut_roof", M["canvas"], -hw - 40.0, hw + 40.0, -hd - 40.0, hd + 40.0, 300.0, 308.0)
    g.slab("hut_roof_trim", M["deck_dark"], -hw - 42.0, hw + 42.0, -hd - 42.0, hd + 42.0, 294.0, 299.5)
    for i in range(-2, 3):
        g.box("hut_rib", M["steel"], i * hw / 2.2, 0.0, 296.0, 6.0, 2.0 * (hd + 38.0), 4.0)
    g.box("hut_led", M["led"], 0.0, hd + 38.0, 292.0, 2.0 * (hw + 38.0), 2.0, 2.0)
    # counter on the south face with nosing on the front (south) edge and a footrail
    g.slab("bar_counter", M["marble"], -hw + 20.0, hw - 20.0, -hd + 10.0, -hd + 70.0, 100.0, 106.0)
    g.box("bar_nosing", M["marble"], 0.0, -hd + 72.0, 103.0, 2.0 * (hw - 20.0), 4.0, 3.0)
    g.slab("bar_front", M["deck_dark"], -hw + 20.0, hw - 20.0, -hd + 12.0, -hd + 22.0, 8.0, 100.0)
    g.rod("bar_footrail", M["steel"], (-hw + 30.0, -hd + 78.0, 25.0), (hw - 30.0, -hd + 78.0, 25.0), 3.0)
    for i in range(2):
        g.box("bar_fridge", M["steel"], -hw + 60.0 + i * 90.0, -hd + 45.0, 50.0, 60.0, 2.0, 84.0)
    # back bar on the north face: counter, lit shelves, mirror, bottles
    g.slab("bar_back", M["marble"], -hw + 20.0, hw - 20.0, hd - 60.0, hd - 10.0, 96.0, 102.0)
    g.box("bar_mirror", M["glass"], 0.0, hd - 14.0, 190.0, 2.0 * (hw - 40.0), 2.0, 120.0)
    for z in (140.0, 180.0, 220.0):
        g.slab("bar_shelf", M["steel"], -hw + 30.0, hw - 30.0, hd - 24.0, hd - 14.0, z, z + 3.0)
        pts = [(-hw + 50.0 + k * 45.0, hd - 19.0) for k in range(int((2.0 * (hw - 50.0)) / 45.0))]
        bottle_row(g, M, z + 3.0, pts, phase + int(z))
    g.box("bar_led", M["led"], 0.0, hd - 16.0, 132.0, 2.0 * (hw - 40.0), 2.0, 2.0)
    # stools along the counter
    n_stool = max(2, int((2.0 * (hw - 40.0)) / 90.0))
    for i in range(n_stool):
        sx = -((n_stool - 1) * 90.0) / 2.0 + i * 90.0
        bar_stool(f, M, cx + sx, cy - hd - 60.0)
    # pendants over the counter
    for i in range(max(2, n_stool - 1)):
        sx = -((max(2, n_stool - 1) - 1) * 110.0) / 2.0 + i * 110.0
        g.cyl("pendant_wire", M["black"], sx, -hd + 40.0, 250.0, 300.0, 0.8)
        g.cyl("pendant_shade", M["black"], sx, -hd + 40.0, 232.0, 250.0, 9.0)
        g.ell("pendant_bulb", M["bulb"], sx, -hd + 40.0, 230.0, 3.0, 3.0, 4.0)
    count("bar_huts")


def stair_down(f, M, lx_c, ly_edge, sgn, width=700.0, steps=5):
    """A stair of steps boxes descending south (sgn=-1) or north (sgn=+1) from the deck edge."""
    total = DECK - FLOAT_TOP  # 110 cm
    for i in range(steps):
        t = (i + 1) / float(steps)
        lz = -total * t
        ly = ly_edge + sgn * (60.0 + i * 55.0)
        f.box("stair_step", M["deck"], lx_c, ly, lz - 8.0, width, 58.0, 8.0)
    # stringers: sloped side boards under the steps
    top = (lx_c - width / 2.0, ly_edge, -4.0)
    bot = (lx_c - width / 2.0, ly_edge + sgn * (60.0 + (steps - 1) * 55.0 + 29.0), -total)
    f.rod("stair_stringer", M["deck_dark"], top, bot, 10.0)
    top2 = (lx_c + width / 2.0, ly_edge, -4.0)
    bot2 = (lx_c + width / 2.0, ly_edge + sgn * (60.0 + (steps - 1) * 55.0 + 29.0), -total)
    f.rod("stair_stringer", M["deck_dark"], top2, bot2, 10.0)
    count("stairs")


def landing_float(f, M, lx_c, ly0, ly1, width=900.0):
    """A floating boat landing: pontoon, guide piles, cleats and a ladder on its outer face."""
    g = f.sub(lx_c, (ly0 + ly1) / 2.0)
    h = ly1 - ly0
    top = FLOAT_TOP - f.oz  # local height of the float deck
    g.slab("float_pontoon", M["white"], -width / 2.0, width / 2.0, -h / 2.0, h / 2.0, top - 40.0, top)
    g.slab("float_deck", M["deck"], -width / 2.0 + 10.0, width / 2.0 - 10.0,
           -h / 2.0 + 10.0, h / 2.0 - 10.0, top, top + 0.6)
    for px in (-width / 2.0 + 40.0, width / 2.0 - 40.0):
        for py in (-h / 2.0 + 30.0, h / 2.0 - 30.0):
            g.cyl("float_pile", M["steel"], px, py, (WZ - 300.0) - f.oz, top + 90.0, 12.0)
            g.box("float_cleat", M["black"], px, py, top + 3.0, 22.0, 8.0, 6.0)
    # ladder on the outer (far) face: two rails proud of the float with open rungs
    ly = -h / 2.0 - 6.0
    for px in (-30.0, 30.0):
        g.box("float_ladder_rail", M["steel"], px, ly, top - 70.0, 5.0, 5.0, 150.0)
    for i in range(4):
        g.box("float_ladder_rung", M["steel"], 0.0, ly, top - 120.0 + i * 34.0, 60.0, 3.0, 3.0)
    count("floats")


def name_sign(f, M, lx, ly, face, words, tag, w=360.0):
    """A lit name sign on two posts: dark backing plate showing as a rim round the letters."""
    g = f.sub(lx, ly, face)
    for sx in (-w / 2.0 + 20.0, w / 2.0 - 20.0):
        g.box("sign_post", M["steel"], sx, 0.0, 60.0, 8.0, 8.0, 120.0)
    g.box("sign_back", M["sign"], 0.0, 0.0, 150.0, w, 6.0, 64.0)
    g.box("sign_trim", M["steel"], 0.0, -1.0, 150.0, w + 10.0, 2.0, 74.0)
    g.box("sign_light_bar", M["led"], 0.0, 6.0, 118.0, w - 40.0, 2.0, 2.0)
    f.text("sign_%s" % tag, words, lx, ly, 150.0, face + 90.0, 44, WARM_TEXT)
    count("signs")


def build_bar(b, M, x, y, yaw, big, tag, words):
    """One bungalow bar centred at (x, y) with heading yaw. big selects the 24 m or 16 m plan."""
    f = Frame(b, x, y, DECK, yaw)
    if big:
        lx0, lx1, ly0, ly1 = -1200.0, 1200.0, -700.0, 700.0
    else:
        lx0, lx1, ly0, ly1 = -800.0, 800.0, -500.0, 500.0
    deck_piles(f, M, lx0, lx1, ly0, ly1)
    deck_floor(f, M, lx0, lx1, ly0, ly1)
    # glass floor panels down the middle of the deck
    if big:
        glass_floor_panel(f, M, -450.0, 0.0, 420.0, 500.0, tag + "_g1")
        glass_floor_panel(f, M, 450.0, 0.0, 420.0, 500.0, tag + "_g2")
        # railings with the south edge open at the stair
        rail_run(f, M, (lx0, ly1), (lx1, ly1))
        rail_run(f, M, (lx0, ly0), (-360.0, ly0))
        rail_run(f, M, (360.0, ly0), (lx1, ly0))
        rail_run(f, M, (lx0, ly0), (lx0, ly1))
        rail_run(f, M, (lx1, ly0), (lx1, ly1))
        # bar hut on the north side, tables south of it, lounge pair east
        bar_hut(f, M, 0.0, 320.0, 800.0, 400.0, tag, 3)
        table_set(f, M, -750.0, -250.0, seats=4)
        table_set(f, M, -150.0, -300.0, seats=2)
        table_set(f, M, 700.0, -280.0, seats=2)
        table_set(f, M, 150.0, -280.0, seats=2)
        lounge_chair(f, M, 950.0, 250.0, -90.0)
        lounge_chair(f, M, 950.0, -50.0, -90.0)
        side_table(f, M, 950.0, 100.0)
        hammock_net(f, M, -950.0, 250.0, 0.0, tag + "_n1")
        hammock_net(f, M, -950.0, -300.0, 0.0, tag + "_n2")
        lantern_post(f, M, lx0 + 60.0, ly1 - 60.0)
        lantern_post(f, M, lx1 - 60.0, ly1 - 60.0)
        lantern_post(f, M, lx0 + 60.0, ly0 + 60.0)
        lantern_post(f, M, lx1 - 60.0, ly0 + 60.0)
        strand(b, M, f, (lx0 + 60.0, ly1 - 60.0), (lx1 - 60.0, ly1 - 60.0))
        strand(b, M, f, (lx0 + 60.0, ly0 + 60.0), (lx1 - 60.0, ly0 + 60.0))
        planter_box(f, M, -500.0, ly1 - 120.0, 220.0, tag + "_p1", along="x")
        planter_box(f, M, 500.0, ly1 - 120.0, 220.0, tag + "_p2", along="x")
        name_sign(f, M, 0.0, ly1 + 4.0, 0.0, words, tag, w=420.0)
        stair_down(f, M, 0.0, ly0, -1.0)
        landing_float(f, M, 0.0, ly0 - 1250.0, ly0 - 650.0)
        LIGHT_Q.append((tag + "_bar", x, y, DECK + 260.0, 900.0, 1600.0))
        LIGHT_Q.append((tag + "_deck", x, y, DECK + 200.0, 500.0, 2200.0))
    else:
        glass_floor_panel(f, M, 0.0, -50.0, 360.0, 420.0, tag + "_g1")
        rail_run(f, M, (lx0, ly1), (lx1, ly1))
        rail_run(f, M, (lx0, ly0), (-300.0, ly0))
        rail_run(f, M, (300.0, ly0), (lx1, ly0))
        rail_run(f, M, (lx0, ly0), (lx0, ly1))
        rail_run(f, M, (lx1, ly0), (lx1, ly1))
        bar_hut(f, M, 0.0, 220.0, 500.0, 300.0, tag, 7)
        table_set(f, M, -450.0, -200.0, seats=2)
        table_set(f, M, 450.0, -200.0, seats=2)
        hammock_net(f, M, 0.0, -250.0, 90.0, tag + "_n1")
        lantern_post(f, M, lx0 + 60.0, ly1 - 60.0)
        lantern_post(f, M, lx1 - 60.0, ly1 - 60.0)
        strand(b, M, f, (lx0 + 60.0, ly1 - 60.0), (lx1 - 60.0, ly1 - 60.0))
        planter_box(f, M, 0.0, ly1 - 110.0, 200.0, tag + "_p1", along="x")
        name_sign(f, M, 0.0, ly1 + 4.0, 0.0, words, tag, w=360.0)
        stair_down(f, M, 0.0, ly0, -1.0)
        landing_float(f, M, 0.0, ly0 - 1150.0, ly0 - 650.0)
        LIGHT_Q.append((tag + "_bar", x, y, DECK + 250.0, 700.0, 1400.0))
        LIGHT_Q.append((tag + "_deck", x, y, DECK + 190.0, 400.0, 1800.0))
    count("bars")


# ------------------------------------------------------------------ site selection
EXCL = (
    ("city_marina", 6400.0, 17500.0, 5500.0, 11900.0),
    ("par_island_clubs", 13000.0, 23000.0, -7000.0, 5200.0),
    ("par_party_barges", 19000.0, 23500.0, -8500.0, 6500.0),
    ("bay boats / west piers", 6500.0, 12000.0, -6000.0, 3000.0),
    ("boat 13000,3500", 11500.0, 14500.0, 2000.0, 5000.0),
    ("boat 16500,-2500", 15000.0, 18000.0, -4000.0, -1000.0),
    ("boat 19000,11000", 17500.0, 20500.0, 9500.0, 12500.0),
    ("port_entry search", 12000.0, 22000.0, 14000.0, 30000.0),
    ("far-shore peninsula E", 24000.0, 40000.0, -10000.0, 12000.0),
    ("far-shore peninsula N", -4000.0, 9000.0, 24000.0, 40000.0),
    ("par_boardwalk pier", 6400.0, 14000.0, 800.0, 5000.0),
    ("pwdx deck A (SALT & STILT)", 23200.0, 27800.0, 20100.0, 24900.0),
    ("pwdx deck B (COVE & CURRENT)", 1100.0, 3900.0, 7700.0, 11300.0),
)


def aabb_world(x, y, yaw, lx0, lx1, ly0, ly1):
    r = math.radians(yaw)
    c, s = math.cos(r), math.sin(r)
    pts = [(x + c * lx - s * ly, y + s * lx + c * ly) for lx in (lx0, lx1) for ly in (ly0, ly1)]
    return (min(p[0] for p in pts), max(p[0] for p in pts),
            min(p[1] for p in pts), max(p[1] for p in pts))


def rect_pts(x, y, yaw, lx0, lx1, ly0, ly1):
    """Perimeter + centre sample points of the real (rotated) footprint, not its AABB."""
    r = math.radians(yaw)
    c, s = math.cos(r), math.sin(r)
    out = []
    for lx in (lx0, (lx0 + lx1) / 2.0, lx1):
        for ly in (ly0, (ly0 + ly1) / 2.0, ly1):
            out.append((x + c * lx - s * ly, y + s * lx + c * ly))
    return out


def rects_overlap(a, b, pad=0.0):
    return (a[0] - pad < b[1] and b[0] - pad < a[1] and a[2] - pad < b[3] and b[2] - pad < a[3])


def over_water(x, y):
    for r in (WATER_A, WATER_B):
        if r[0] <= x <= r[1] and r[2] <= y <= r[3]:
            return True
    return False


def in_ship_lane(x, y):
    r = math.hypot(x, y)
    if r < SHIP_REFUSE_R:
        return False
    d = abs(math.degrees(math.atan2(y, x)) - SHIP_HEADING)
    d = min(d, 360.0 - d)
    return d <= SHIP_HALF + SHIP_FALLOFF + 10.0


def site_ok(clear, what, x, y, yaw, lx0, lx1, ly0, ly1):
    rect = aabb_world(x, y, yaw, lx0, lx1, ly0, ly1)
    for (px, py) in rect_pts(x, y, yaw, lx0, lx1, ly0, ly1):
        if not over_water(px, py):
            log("skip %s at (%.0f,%.0f) yaw %.0f: not over bay water at (%.0f,%.0f)"
                % (what, x, y, yaw, px, py))
            return False
        why = RWK.rw_keepout_why(px, py)
        if why:
            log("skip %s at (%.0f,%.0f) yaw %.0f: River Walk keep-out (%s) at (%.0f,%.0f)"
                % (what, x, y, yaw, "+".join(why), px, py))
            return False
        if in_ship_lane(px, py):
            log("skip %s at (%.0f,%.0f) yaw %.0f: ship channel at (%.0f,%.0f)"
                % (what, x, y, yaw, px, py))
            return False
        gz = clear.ground(px, py, WZ + 400.0)
        if gz is not None and gz > WZ + 60.0:
            log("skip %s at (%.0f,%.0f) yaw %.0f: ground %.0f stands above the water at (%.0f,%.0f)"
                % (what, x, y, yaw, gz, px, py))
            return False
    for name, ex0, ex1, ey0, ey1 in EXCL:
        if rects_overlap(rect, (ex0, ex1, ey0, ey1)):
            log("skip %s at (%.0f,%.0f) yaw %.0f: touches %s" % (what, x, y, yaw, name))
            return False
    if not clear.is_clear(rect[0], rect[1], rect[2], rect[3], WZ - 1200.0, DECK + 600.0,
                          margin=MARGIN, what="%s at (%.0f,%.0f) yaw %.0f" % (what, x, y, yaw)):
        return False
    clear.claim(rect[0], rect[1], rect[2], rect[3], WZ - 1200.0, DECK + 600.0)
    return True


A_CANDS = (
    (29000.0, 14000.0, -28.0),
    (27000.0, 16000.0, -28.0),
    (31000.0, 16000.0, -20.0),
    (26000.0, 17000.0, -30.0),
)
B_CANDS = (
    (5200.0, 18000.0, 10.0),
    (3500.0, 20000.0, 10.0),
    (5800.0, 22000.0, 0.0),
    (1500.0, 16000.0, 20.0),
)


def clean_old():
    mine = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in mine:
        ea.destroy_actor(a)
    return len(mine)


def main():
    # materials load first: if anything fails to load or make, the run aborts
    # with the previous run's bars still standing
    M = build_materials()
    n_old = clean_old()
    log("destroyed %d %s* actors (earlier run); nothing else touched" % (n_old, P))
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    b = Batch()
    built = []

    for (x, y, yaw) in A_CANDS:
        if site_ok(clear, "bar A (REEF & RUM)", x, y, yaw, -1300.0, 1300.0, -2000.0, 900.0):
            gz = clear.ground(x, y, WZ + 400.0)
            log("bar A site (%.0f,%.0f) yaw %.0f: ground trace %s (water surface %.0f)" % (x, y, yaw, gz, WZ))
            build_bar(b, M, x, y, yaw, True, "reef_rum", "REEF & RUM")
            built.append("A")
            break
    if "A" not in built:
        log("bar A not built: no candidate site was clear")
    for (x, y, yaw) in B_CANDS:
        if site_ok(clear, "bar B (GLASS TIDE)", x, y, yaw, -900.0, 900.0, -1700.0, 700.0):
            gz = clear.ground(x, y, WZ + 400.0)
            log("bar B site (%.0f,%.0f) yaw %.0f: ground trace %s (water surface %.0f)" % (x, y, yaw, gz, WZ))
            build_bar(b, M, x, y, yaw, False, "glass_tide", "GLASS TIDE")
            built.append("B")
            break
    if "B" not in built:
        log("bar B not built: no candidate site was clear")

    b.flush()
    spawn_texts()
    spawn_lights()
    log("built %d of 2 bungalow bars: %s; skipped %d" % (len(built), ", ".join(built) or "none", 2 - len(built)))
    for k in sorted(STAT):
        log("stat %s: %s" % (k, STAT[k]))
    log("nothing hidden, nothing moved, nothing removed except the previous run's pobbx_* actors")


try:
    _base = os.path.splitext(__file__)[0]
except NameError:
    _base = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),
                         "Scripts", "par_overwater_bungalow_bars")

try:
    main()
except Exception:  # noqa: BLE001
    L.append("ERROR:\n" + traceback.format_exc())
    print("[pobbx] ERROR\n" + traceback.format_exc())
    raise
finally:
    with open(_base + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")


