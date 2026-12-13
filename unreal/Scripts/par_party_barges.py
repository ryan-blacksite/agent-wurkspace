"""372. par_party_barges (prefix pbgx_, folder City/Paradise/Barges).

Job (unreal/Jobs/SWARM.md, table row 372, word for word): "Floating bars and party barges
moored in the bay and marina: lit decks, lounge seating, a dance floor, string lights".

Section "Paradise hangouts (369-375, Dec 13)": add-only; every spot checked with
Scripts/city_clear.py before placing and claimed after; stand on the water's surface for
371-372; invented names, no people, no real brands, no browns on furniture; never build on
Ryan's tower or inside another job's footprint; skip and log instead; keep clear of
shipping lanes, the port piers and the marina berths. Every RULES.md pass holds (bug
pass, cleanup pass, photoreal bar, cross-check by another AI family).

What it builds (4 party barges, each checked and claimed whole, skipped + logged when
blocked): a steel pontoon barge hull floating in open bay water (deck 75 cm over the
water), a lit deck bar with back bar and bottles, lounge seating, a fire-pit lounge, a
glossy dance floor with a lit edge, shade pergolas, festoon string lights, planters with
leafy shrubs, a lit invented-name sign, mooring piles with lines and fenders, one tender
boat alongside, warm shadowless point lights. Two barges south-east of the marina in the
open channel west of the east pad, one further south, one just east of the marina fuel
dock: all west of x 24000 (the Neon pad slab), south of y 14000 (port_entry's island
search), north of y -9000 (the bay's south shore), east of the marina fingers/quay and
the bay_boat spots.

Where (world x, y, yaw deg): A "NEON TIDE" (22000, 2500, 10), B "VELVET CURRENT"
(20500, -3500, -12), C "GOLDEN WAKE" (22000, -7500, 8), D "HARBOUR LIGHT" (20500, 5500, 0).
Barge 30 x 12 m, piles and tender inside a checked box with 50 cm margin.

Clearance: allow_water=True (this job floats, like job 29). The water rectangles still
apply, so land is never clear; the four boxes above were picked in open water.

Builders (copied here, because those scripts run main() on import): Batch/Frame and
ism_actor from hang_marina.py; the pontoon deck/float look, rub strips and 2 cm
expansion-gap habit from city_marina.py. Everything instanced: one ISM actor per part
and material. Materials reused from the bay kit on main; new flat ones only in
/Game/City/Paradise/Barges. No browns anywhere. No engine-cube look: bar fronts get
reveals and LED lines, rails are posts plus two rails, counters have nosings, the dance
floor is a dark mirror panel with a glowing edge, signs are lit panels with text actors. Photoreal pass (pass_par_party_barges, Dec 13): same 4 barges, same spots; only the
 plainly-wrong bits moved (logged at run time): planters inboard (ends hung past the
 deck edge), side rails onto their posts, bar blade sign up to its pergola (hangers
 added), bow-sign LED onto the panel face, mooring lines onto deck bollards. Tender
 gains a rim, console with glass screen, bench, sunpad, outboard, cleat and bow
 lights; footrail gets brackets; boot stripe at the waterline; weave goes grey.

Run in the live editor (PC session only):  py "Scripts/par_party_barges.py"
Log: par_party_barges.txt next to this script. Never saves. Safe to re-run: destroys
every pbgx_* actor first, touches nothing else.
Units are cm, z is up. Water surface z -3750 (tower_city_bay.WZ).
"""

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

P = "pbgx_"
FOLDER = "City/Paradise/Barges"
ASSETS = "/Game/City/Paradise/Barges"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

WZ = -3750.0            # bay water surface
DECK = WZ + 75.0       # barge deck top, 75 cm over the water
MARGIN = 50.0          # cm clearance margin: barges butt nothing, so keep the real margin

L = []
STAT = {}
TEXT_Q = []            # (label, words, x, y, z, yaw, size, color)
LIGHT_Q = []           # (label, x, y, z, intensity, radius)


def log(msg):
    L.append(str(msg))
    print("[pbgx] " + str(msg))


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
        raise RuntimeError(f"mesh for {label} did not load")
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


NO_SHADOW = ("bulb", "wire", "led", "lens", "glow", "leaf", "vine", "lantern", "glass",
             "flame", "flower", "liquid", "mirror", "navlite")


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
                log(f"WARNING: degenerate box {key} at ({x:.0f},{y:.0f},{z:.0f}) "
                    f"{sx:.1f}x{sy:.1f}x{sz:.1f}, skipped")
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
        n = 0
        for (key, mesh, mname), (mat, ts) in self.q.items():
            label = key if names[key] == 1 else f"{key}_{mname}"
            ism_actor(label, mesh, mat, ts, shadow=not key.startswith(NO_SHADOW))
            n += len(ts)
        log(f"instanced {n} pieces in {len(self.q)} actors")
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

    def aabb(self, lx0, lx1, ly0, ly1):
        pts = [self.w(a, b) for a in (lx0, lx1) for b in (ly0, ly1)]
        return min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)


def world_rod(b, key, mat, p, q, w):
    Frame(b, 0.0, 0.0, 0.0).rod(key, mat, p, q, w)


WHITE_TEXT = unreal.Color(r=244, g=246, b=250, a=255)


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
                log(f"  text alignment not set for {label}: {e}")
            a.set_actor_label(P + label)
            a.set_folder_path(FOLDER + "/Text")
            n += 1
        except Exception as e:  # noqa: BLE001
            log(f"text {label} not made: {e}")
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
            log(f"light {label} not made: {e}")
    count("lights", n)


# ------------------------------------------------------------------ materials
# key: (existing asset or None, fallback name, rgb, roughness, metallic, emissive)
MAT_SPEC = {
    "deck": ("/Game/Bay/MI_Bay_PaveLight", "M_Pbgx_DeckPave", (0.60, 0.61, 0.62), 0.60, 0.0, 0.0),
    "hull": ("/Game/Bay/M_Bay_Steel", "M_Pbgx_HullSteel", (0.16, 0.17, 0.18), 0.45, 0.85, 0.0),
    "white": ("/Game/Bay/M_Bay_BoatWhite", "M_Pbgx_White", (0.84, 0.85, 0.86), 0.35, 0.0, 0.0),
    "dark": (None, "M_Pbgx_Dark", (0.10, 0.11, 0.12), 0.45, 0.85, 0.0),
    "black": (None, "M_Pbgx_Black", (0.012, 0.012, 0.013), 0.40, 0.0, 0.0),
    "glass": ("/Game/Bay/M_Bay_BoatGlass", "M_Pbgx_Glass", (0.02, 0.035, 0.06), 0.05, 0.30, 0.0),
    "granite": (None, "M_Pbgx_Granite", (0.025, 0.024, 0.026), 0.18, 0.0, 0.0),
    "marble": (None, "M_Pbgx_MarbleWhite", (0.86, 0.86, 0.84), 0.14, 0.0, 0.0),
    "dance": (None, "M_Pbgx_DanceFloor", (0.03, 0.03, 0.05), 0.08, 0.10, 0.0),
    "mirror_edge": (None, "M_Pbgx_DanceEdge", (0.2, 0.7, 0.9), 0.4, 0.0, 6.0),
    "bulb": (None, "M_Pbgx_Bulb", (1.0, 0.78, 0.5), 0.4, 0.0, 12.0),
    "wire": (None, "M_Pbgx_Wire", (0.02, 0.02, 0.02), 0.5, 0.0, 0.0),
    "led": (None, "M_Pbgx_WarmStrip", (1.0, 0.6, 0.28), 0.5, 0.0, 10.0),
    "flame": (None, "M_Pbgx_Flame", (0.8, 0.4, 0.08), 0.15, 0.0, 3.0),
    "coal": (None, "M_Pbgx_Coal", (0.05, 0.04, 0.04), 0.9, 0.0, 0.4),
    "bottle": (None, "M_Pbgx_Bottle", (0.06, 0.14, 0.10), 0.12, 0.0, 0.0),
    "liquid_amber": (None, "M_Pbgx_LiquidAmber", (0.85, 0.45, 0.10), 0.20, 0.0, 1.2),
    "liquid_green": (None, "M_Pbgx_LiquidGreen", (0.10, 0.35, 0.16), 0.20, 0.0, 0.8),
    "leaf": (None, "M_Pbgx_Leaf", (0.045, 0.08, 0.03), 0.6, 0.0, 0.0),
    "soil": (None, "M_Pbgx_Soil", (0.025, 0.022, 0.02), 0.95, 0.0, 0.0),
    "weave": (None, "M_Pbgx_Weave", (0.60, 0.60, 0.59), 0.85, 0.0, 0.0),
    "cushion": (None, "M_Pbgx_Cushion", (0.74, 0.73, 0.70), 0.90, 0.0, 0.0),
    "canvas": (None, "M_Pbgx_CanvasNavy", (0.03, 0.05, 0.10), 0.85, 0.0, 0.0),
    "fender": (None, "M_Pbgx_Fender", (0.78, 0.79, 0.80), 0.45, 0.0, 0.0),
    "rope": (None, "M_Pbgx_Rope", (0.72, 0.72, 0.69), 0.90, 0.0, 0.0),
    "sign": (None, "M_Pbgx_SignPanel", (0.03, 0.04, 0.06), 0.35, 0.2, 0.15),
    "nav_red": (None, "M_Pbgx_NavRed", (0.90, 0.05, 0.03), 0.4, 0.0, 6.0),
    "nav_grn": (None, "M_Pbgx_NavGreen", (0.03, 0.80, 0.10), 0.4, 0.0, 6.0),
}


def make_mat(name, rgb, rough, metal, emit):
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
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
                log(f"  material {key}: {path} missing, making {name}")
            mat = make_mat(name, rgb, rough, metal, emit)
            made += 1
        else:
            reused += 1
        M[key] = mat
    log(f"materials: {reused} reused from the bay kit, {made} made in {ASSETS}")
    return M


# ------------------------------------------------------------------ furniture
def bistro_chair(f, M, lx, ly, face):
    g = f.sub(lx, ly, face)
    for sx in (-18.0, 18.0):
        for sy in (-19.0, 19.0):
            g.box("chair_frame", M["dark"], sx, sy, 22.0, 2.2, 2.2, 44.0)
    for sy in (-19.0, 19.0):
        g.rod("chair_frame", M["dark"], (-18.0, sy, 15.0), (18.0, sy, 15.0), 1.6)
    for sx in (-18.0, 18.0):
        g.rod("chair_frame", M["dark"], (sx, -19.0, 15.0), (sx, 19.0, 15.0), 1.6)
    g.slab("chair_seat", M["weave"], -21.0, 21.0, -21.0, 21.0, 44.0, 47.5)
    for sy in (-19.0, 19.0):
        g.rod("chair_frame", M["dark"], (-19.0, sy, 46.0), (-24.0, sy, 86.0), 2.2)
    g.box("chair_back", M["weave"], -22.5, 0.0, 74.0, 2.0, 38.0, 20.0, pitch=0.0)
    g.box("chair_frame", M["dark"], -24.0, 0.0, 86.0, 2.6, 41.0, 2.6)


def table_round(f, M, lx, ly, r=32.0):
    g = f.sub(lx, ly)
    g.cyl("table_top", M["marble"], 0.0, 0.0, 72.0, 75.0, r)
    g.cyl("table_nosing", M["marble"], 0.0, 0.0, 73.8, 74.8, r + 0.8)
    g.cyl("table_frame", M["dark"], 0.0, 0.0, 2.0, 72.0, 3.2)
    g.box("table_foot", M["dark"], 0.0, 0.0, 1.2, 56.0, 6.0, 2.4)
    g.box("table_foot", M["dark"], 0.0, 0.0, 1.2, 6.0, 56.0, 2.4)


def lounge_chair(f, M, lx, ly, face):
    g = f.sub(lx, ly, face)
    for _sx in (-33.0, 33.0):
        for _sy in (-32.0, 32.0):
            g.box("lounge_frame", M["dark"], _sx, _sy, 12.0, 5.0, 5.0, 20.0)
    g.slab("lounge_frame", M["dark"], -36.0, 36.0, -35.0, 35.0, 18.0, 22.0)
    for _s in (-1.0, 1.0):
        g.slab("lounge_frame", M["dark"], -36.0, 36.0, _s * 31.5, _s * 38.0, 50.0, 56.0)
        for _sx in (-33.0, 33.0):
            g.box("lounge_frame", M["dark"], _sx, _s * 34.75, 36.0, 5.0, 5.0, 28.0)
        g.slab("lounge_frame", M["dark"], -38.0, -34.0, _s * 28.0, _s * 34.0, 22.0, 72.0)
    g.slab("lounge_frame", M["dark"], -38.0, -34.0, -28.0, 28.0, 22.0, 34.0)
    g.slab("lounge_cushion", M["cushion"], -33.0, 34.0, -34.0, 34.0, 22.0, 38.0)
    g.box("lounge_cushion", M["cushion"], -27.0, 0.0, 54.0, 12.0, 66.0, 34.0, pitch=0.0)


def side_table(f, M, lx, ly):
    g = f.sub(lx, ly)
    g.cyl("table_top", M["marble"], 0.0, 0.0, 44.0, 47.0, 26.0)
    g.cyl("table_frame", M["dark"], 0.0, 0.0, 2.0, 44.0, 2.8)


def bar_stool(f, M, lx, ly):
    g = f.sub(lx, ly)
    g.cyl("stool_base", M["dark"], 0.0, 0.0, 0.0, 2.5, 19.0)
    g.cyl("stool_stem", M["hull"], 0.0, 0.0, 2.5, 62.0, 2.6)
    g.cyl("stool_seat", M["cushion"], 0.0, 0.0, 62.0, 67.0, 21.0)


def lantern(f, M, lx, ly, z):
    g = f.sub(lx, ly)
    g.cyl("lantern_base", M["black"], 0.0, 0.0, z, z + 1.5, 6.5)
    g.cyl("lantern_glass", M["glass"], 0.0, 0.0, z + 1.5, z + 17.0, 5.5)
    g.cyl("lantern_flame", M["flame"], 0.0, 0.0, z + 2.0, z + 8.0, 2.0)
    g.cyl("lantern_cap", M["black"], 0.0, 0.0, z + 17.0, z + 18.5, 5.0)


def umbrella(f, M, lx, ly):
    g = f.sub(lx, ly, 22.5)
    g.cyl("umbrella_pole", M["hull"], 0.0, 0.0, 2.0, 250.0, 2.4)
    g.cyl("umbrella_base", M["granite"], 0.0, 0.0, 0.0, 6.0, 24.0)
    slope = 15.0
    r, h = 118.0, 228.0
    apo = r * math.cos(math.radians(22.5))
    for k in range(8):
        a = k * 45.0
        mid = apo / 2.0
        zc = h + 4.0 + (apo - mid) * math.tan(math.radians(slope))
        x, y = mid * math.cos(math.radians(a)), mid * math.sin(math.radians(a))
        width = 2.0 * r * math.sin(math.radians(22.5)) + 1.0
        g.box("umbrella_canopy", M["canvas"], x, y, zc, apo / math.cos(math.radians(slope)), width, 1.8,
              yaw=a, pitch=-slope)
        ra = a + 22.5
        rx, ry = r * math.cos(math.radians(ra)), r * math.sin(math.radians(ra))
        g.rod("umbrella_rib", M["hull"], (0.0, 0.0, h + 16.0), (rx * 0.97, ry * 0.97, h + 3.0), 1.2)
        g.ell("bulb", M["bulb"], rx * 0.62, ry * 0.62, h + 2.0, 2.6, 2.6, 3.4)
    g.cyl("umbrella_finial", M["hull"], 0.0, 0.0, h + 4.0, h + 14.0, 7.0)


def fire_pit(f, M, lx, ly):
    g = f.sub(lx, ly)
    g.cyl("fire_bowl", M["dark"], 0.0, 0.0, 4.0, 30.0, 47.0)
    g.cyl("fire_rim", M["granite"], 0.0, 0.0, 28.0, 33.0, 50.0)
    g.cyl("fire_base", M["dark"], 0.0, 0.0, 0.0, 5.0, 30.0)
    g.ell("fire_coals", M["coal"], 0.0, 0.0, 31.0, 34.0, 34.0, 5.0)
    g.ell("flame_coals", M["flame"], 0.0, 0.0, 33.0, 20.0, 20.0, 4.0)
    for a in (20.0, 80.0, 140.0):
        dx, dy = 30.0 * math.cos(math.radians(a)), 30.0 * math.sin(math.radians(a))
        g.rod("fire_log", M["coal"], (-dx, -dy, 36.0), (dx, dy, 36.0), 6.0)


def planter_box(f, M, lx, ly, length, tag):
    """A hollow steel-and-stone planter with shrubs (checked by the caller)."""
    hw = length / 2.0
    f.box("planter_wall", M["dark"], lx - 18.0, ly, 28.0, 4.0, length, 56.0)
    f.box("planter_wall", M["dark"], lx + 18.0, ly, 28.0, 4.0, length, 56.0)
    f.box("planter_wall", M["dark"], lx, ly - hw + 2.0, 28.0, 40.0, 4.0, 56.0)
    f.box("planter_wall", M["dark"], lx, ly + hw - 2.0, 28.0, 40.0, 4.0, 56.0)
    f.slab("planter_soil", M["soil"], lx - 16.0, lx + 16.0, ly - hw + 4.0, ly + hw - 4.0, 42.0, 48.0)
    f.box("planter_coping", M["granite"], lx - 18.0, ly, 58.0, 7.0, length + 4.0, 4.0)
    f.box("planter_coping", M["granite"], lx + 18.0, ly, 58.0, 7.0, length + 4.0, 4.0)
    for i, dy in enumerate((-hw / 3.0, 0.0, hw / 3.0)):
        f.ell("leaf_shrub", M["leaf"], lx, ly + dy, 72.0, 22.0, 22.0, 26.0, yaw=(i * 120.0) % 360.0)
    for i, dy in enumerate((-hw + 45.0, hw - 45.0)):
        f.ell("bulb_shrub", M["bulb"] if i % 2 else M["leaf"], lx + 8.0, ly + dy, 60.0, 3.0, 3.0, 3.0)
    count("planters")


def bottle_row(f, M, ly, z, xs, phase):
    for i, lx in enumerate(xs):
        liq = "liquid_amber" if (i + phase) % 3 else "liquid_green"
        f.cyl("bottle_body", M["bottle"], lx, ly, z, z + 21.0, 4.4)
        f.cyl("liquid_fill", M[liq], lx, ly, z + 1.0, z + 15.0, 3.7)
        f.cyl("bottle_neck", M["bottle"], lx, ly, z + 21.0, z + 29.0, 1.7)


def strand(b, M, f, a, b_, top=258.0):
    ax, ay = f.w(*a)
    bx, by = f.w(*b_)
    span = math.hypot(bx - ax, by - ay)
    sag = min(0.045 * span, 34.0)
    n = 12
    pts = []
    for j in range(n + 1):
        t = j / float(n)
        pts.append((ax + (bx - ax) * t, ay + (by - ay) * t, f.oz + top - sag * 4.0 * t * (1.0 - t)))
    for j in range(n):
        world_rod(b, "wire", M["wire"], pts[j], pts[j + 1], 0.6)
        if 0 < j < n:
            x, y, z = pts[j]
            b.ell("bulb", M["bulb"], x, y, z - 5.0, 3.0, 3.0, 4.2)
            b.cyl("bulb_socket", M["black"], x, y, z - 2.0, z + 0.6, 1.2)
            count("string_bulbs")


# ------------------------------------------------------------------ the barge
# Barge frame: lx along the barge (-1500 stern .. +1500 bow), ly across (-600 .. +600).
BLEN, BWID = 3000.0, 1200.0
PILES = [(-1650.0, -750.0), (-1650.0, 750.0), (1650.0, -750.0), (1650.0, 750.0)]


def build_barge(b, M, clear, tag, name, cx, cy, yaw):
    """One party barge: hull, deck, rails, bar, lounges, dance floor, lights, sign, piles, tender."""
    f = Frame(b, cx, cy, DECK, yaw)
    x0, x1, y0, y1 = f.aabb(-1850.0, 1850.0, -1150.0, 1150.0)
    what = f"barge {name} at ({cx:.0f},{cy:.0f})"
    if not clear.is_clear(x0, x1, y0, y1, WZ - 200.0, DECK + 700.0, margin=MARGIN, what=what):
        return False

    # hull: dark steel pontoon box with a rub strake, deck slab on top; floats below the waterline
    f.slab("hull", M["hull"], -1500.0, 1500.0, -600.0, 600.0, WZ - 150.0, DECK - 15.0)
    f.slab("hull_strake", M["black"], -1508.0, 1508.0, -608.0, -600.0, DECK - 60.0, DECK - 40.0)
    f.slab("hull_strake", M["black"], -1508.0, 1508.0, 600.0, 608.0, DECK - 60.0, DECK - 40.0)
    f.slab("deck", M["deck"], -1500.0, 1500.0, -600.0, 600.0, DECK - 15.0, DECK)
    f.slab("deck_edge", M["led"], -1500.0, 1500.0, -604.0, -600.0, DECK - 4.0, DECK - 1.0)
    f.slab("deck_edge", M["led"], -1500.0, 1500.0, 600.0, 604.0, DECK - 4.0, DECK - 1.0)
    # lit portholes along both hull sides (warm dots at the waterline at night)
    for px in range(-1200, 1201, 300):
        for sy in (-601.0, 601.0):
            f.box("porthole_rim", M["dark"], px, sy, -60.0, 18.0, 2.0, 18.0)
            f.box("porthole", M["bulb"], px, sy * 1.002, -60.0, 13.0, 2.0, 13.0)
    # pale boot stripe just over the waterline so the hull reads finished, not raw steel
    for sy in (-600.0, 600.0):
        f.box("hull_boot", M["white"], 0.0, sy + math.copysign(0.5, sy),
              DECK - 85.0, 3000.0, 2.0, 10.0)

    # rails: posts every ~200 cm plus two rails round all four sides, gate gaps at the tender side
    for px in range(-1500, 1501, 200):
        for py in (-594.0, 594.0):
            if 500.0 < px < 1300.0 and py > 0:
                continue  # tender boarding gap on the +y side
            f.box("rail_post", M["hull"], px, py, 52.0, 5.0, 5.0, 105.0)
    for hz in (95.0, 55.0):
        f.box("rail", M["hull"], 0.0, -594.0, DECK + hz, 3000.0, 5.0, 4.0)
        f.box("rail", M["hull"], -510.0, 594.0, DECK + hz, 1980.0, 5.0, 4.0)
        f.box("rail", M["hull"], 1410.0, 594.0, DECK + hz, 180.0, 5.0, 4.0)
        f.box("rail", M["hull"], -1500.0, 0.0, DECK + hz, 5.0, 1200.0, 4.0)
        f.box("rail", M["hull"], 1500.0, 0.0, DECK + hz, 5.0, 1200.0, 4.0)

    # dance floor amidships: dark mirror panel just proud of the deck with a glowing edge
    f.slab("dance_floor", M["dance"], -300.0, 300.0, -300.0, 300.0, DECK + 0.5, DECK + 2.5)
    for (ax0, ax1, ay0, ay1) in ((-306.0, 306.0, -306.0, -300.0), (-306.0, 306.0, 300.0, 306.0),
                                 (-306.0, -300.0, -300.0, 300.0), (300.0, 306.0, -300.0, 300.0)):
        f.slab("mirror_edge", M["mirror_edge"], ax0, ax1, ay0, ay1, DECK + 0.5, DECK + 2.5)

    # bar at the stern end: granite counter with marble top, reveals, foot rail, LED line,
    # back bar with two lit shelves and bottles, five stools, slatted pergola, pendants
    cb = -1290.0
    bb = cb + 215.0
    f.box("bar_counter", M["granite"], 0.0, cb + 27.0, 54.0, 420.0, 55.0, 108.0)
    f.box("bar_counter_top", M["marble"], 0.0, cb + 27.0, 110.0, 450.0, 71.0, 4.0)
    for lx in range(-195, 196, 30):
        f.box("bar_reveal", M["hull"], lx, cb - 1.0, 54.0, 3.0, 1.6, 96.0)
    f.box("bar_footrail", M["hull"], 0.0, cb - 17.0, 27.0, 400.0, 3.0, 3.0)
    for lx in (-150.0, -75.0, 0.0, 75.0, 150.0):
        f.box("bar_footbracket", M["dark"], lx, cb - 17.0, 13.5, 2.0, 2.0, 27.0)
    f.box("bar_led", M["led"], 0.0, cb - 1.3, 104.0, 420.0, 1.6, 1.8)
    f.box("bar_backcab", M["granite"], 0.0, bb + 25.0, 52.0, 420.0, 50.0, 104.0)
    f.box("bar_backtop", M["marble"], 0.0, bb + 25.0, 105.75, 440.0, 60.0, 3.5)
    for sx in (-205.0, 205.0):
        f.box("bar_shelfpost", M["dark"], sx, bb + 38.0, 160.0, 5.0, 5.0, 112.0)
    for z in (140.0, 182.0):
        f.slab("bar_shelf", M["granite"], -208.0, 208.0, bb + 26.0, bb + 50.0, z, z + 3.0)
    f.box("glass_mirror", M["glass"], 0.0, bb + 52.0, 162.0, 416.0, 1.4, 118.0)
    xs = [float(v) for v in range(-190, 191, 24)]
    bottle_row(f, M, bb + 38.0, 143.0, xs, 1)
    bottle_row(f, M, bb + 38.0, 185.0, xs, 2)
    for lx in (-160.0, -80.0, 0.0, 80.0, 160.0):
        bar_stool(f, M, lx, cb - 42.0)
    for px in (-208.0, 208.0):
        for py in (cb - 28.0, bb + 66.0):
            f.box("bar_post", M["white"], px, py, 142.0, 8.0, 8.0, 284.0)
    ly = cb - 40.0
    while ly <= bb + 74.0:
        f.box("bar_slat", M["white"], 0.0, ly, 278.0, 452.0, 12.0, 6.0)
        ly += 28.0
    f.box("bar_beam_led", M["led"], 0.0, cb - 40.0, 274.0, 410.0, 1.6, 2.0)
    for lx in (-130.0, 0.0, 130.0):
        f.rod("bar_pendant_wire", M["black"], (lx, cb + 27.0, 276.0), (lx, cb + 27.0, 222.0), 1.2)
        f.ell("bulb_pendant", M["bulb"], lx, cb + 27.0, 214.0, 7.0, 7.0, 8.0)

    # lounge pairs + umbrella tables fore and aft of the dance floor; fire pit at the bow
    table_round(f, M, 700.0, -280.0)
    bistro_chair(f, M, 758.0, -280.0, 180.0)
    bistro_chair(f, M, 642.0, -280.0, 0.0)
    lantern(f, M, 710.0, -272.0, 75.0)
    umbrella(f, M, 700.0, -280.0)
    lounge_chair(f, M, 728.0, 280.0, 0.0)
    lounge_chair(f, M, 728.0, 176.0, 0.0)
    side_table(f, M, 724.0, 228.0)
    lantern(f, M, 724.0, 228.0, 47.0)
    lounge_chair(f, M, -700.0, 300.0, 180.0)
    lounge_chair(f, M, -700.0, 196.0, 180.0)
    side_table(f, M, -704.0, 248.0)
    fire_pit(f, M, 1180.0, -250.0)
    lounge_chair(f, M, 1278.0, -250.0, 180.0)
    lounge_chair(f, M, 1082.0, -250.0, 0.0)
    lounge_chair(f, M, 1180.0, -152.0, -90.0)
    lounge_chair(f, M, 1180.0, -348.0, 90.0)

    # planters along both rails (sized to stay on the deck: half-length 110 + 2 cm
    # coping, so ly +-470 spans 358..582, inside the 600 cm deck edge)
    planter_box(f, M, -350.0, -470.0, 220.0, f"{tag} port")
    planter_box(f, M, -350.0, 470.0, 220.0, f"{tag} starboard")
    planter_box(f, M, 350.0, -470.0, 220.0, f"{tag} port2")

    # festoon posts at the four corners and strands across + along the barge
    for px, py in ((-1450.0, -540.0), (-1450.0, 540.0), (1450.0, -540.0), (1450.0, 540.0),
                   (0.0, -540.0), (0.0, 540.0)):
        f.cyl("festoon_base", M["dark"], px, py, 0.0, 2.5, 12.0)
        f.cyl("festoon_post", M["black"], px, py, 2.5, 260.0, 2.3)
        f.ell("festoon_cap", M["black"], px, py, 261.0, 3.2, 3.2, 3.2)
    strand(b, M, f, (-1450.0, -540.0), (-1450.0, 540.0))
    strand(b, M, f, (1450.0, -540.0), (1450.0, 540.0))
    strand(b, M, f, (-1450.0, -540.0), (1450.0, -540.0))
    strand(b, M, f, (-1450.0, 540.0), (1450.0, 540.0))
    count("string_strands", 4)

    # lit name sign on posts at the bow, facing forward; blade sign on the bar pergola facing aft
    for sy in (-240.0, 240.0):
        f.box("sign_post", M["dark"], 1420.0, sy, 66.0, 5.0, 5.0, 132.0)
    f.box("sign_panel", M["sign"], 1420.0, 0.0, 160.0, 4.0, 560.0, 56.0)
    f.box("sign_led", M["led"], 1422.5, 0.0, 131.5, 1.0, 540.0, 1.6)
    f.text(f"{tag}_bow", name, 1423.0, 0.0, 160.0, 0.0, 17.0, WHITE_TEXT)
    f.box("sign_panel", M["sign"], 0.0, cb - 34.0, 247.0, 416.0, 4.0, 56.0)
    for lx in (-150.0, 150.0):
        f.box("sign_hanger", M["dark"], lx, cb - 34.0, 270.5, 2.0, 2.0, 9.0)
    f.text(f"{tag}_bar", name, 0.0, cb - 36.9, 247.0, -90.0, 17.0, WHITE_TEXT)
    count("signs", 2)

    # mooring: four steel piles outside the corners, fenders on both sides, rope lines
    # to deck bollards (landing at 0.89/0.76 stays on the deck; the old 0.92/0.82
    # landed past the deck edge over the water)
    for px, py in PILES:
        wx, wy = f.w(px, py)
        b.cyl("moor_pile", M["hull"], wx, wy, WZ - 200.0, DECK + 80.0, 18.0)
        b.cyl("moor_cap", M["dark"], wx, wy, DECK + 80.0, DECK + 88.0, 21.0)
        ex, ey = f.w(px * 0.89, py * 0.76)
        b.cyl("moor_bollard", M["hull"], ex, ey, DECK, DECK + 26.0, 7.0)
        b.cyl("moor_bollard_cap", M["dark"], ex, ey, DECK + 26.0, DECK + 30.0, 8.5)
        world_rod(b, "rope", M["rope"], (wx, wy, DECK + 70.0), (ex, ey, DECK + 28.0), 4.0)
    for py in (-608.0, 608.0):
        for px in (-900.0, 0.0, 900.0):
            f.box("fender", M["fender"], px, py, DECK - 60.0, 60.0, 18.0, 50.0)

    # tender alongside the +y boarding gap: simple day boat, bow +x, reached by a plank
    tx, ty = f.w(900.0, 950.0)
    b.box("tender_hull", M["white"], tx, ty, WZ + 10.0, 800.0, 260.0, 120.0, yaw=yaw)
    b.box("tender_stripe", M["dark"], tx, ty, WZ + 55.0, 802.0, 262.0, 18.0, yaw=yaw)
    b.box("tender_deck", M["marble"], tx, ty, WZ + 70.0, 760.0, 220.0, 6.0, yaw=yaw)
    # tender fit-out on a deck-top frame (t.oz = deck top): gunwale rim, console with
    # a slanted lit-glass screen, aft bench + bow sunpad in pale cushions, an outboard
    # motor on the stern, a bow cleat, red/green bow lights. Same footprint as before.
    t = f.sub(900.0, 950.0, 0.0, (WZ + 73.0) - DECK)
    t.box("tender_rim", M["white"], 0.0, 124.0, 8.0, 800.0, 12.0, 24.0)
    t.box("tender_rim", M["white"], 0.0, -124.0, 8.0, 800.0, 12.0, 24.0)
    t.box("tender_rim", M["white"], 394.0, 0.0, 8.0, 12.0, 236.0, 24.0)
    t.box("tender_rim", M["white"], -394.0, 0.0, 8.0, 12.0, 236.0, 24.0)
    t.box("tender_console", M["white"], -40.0, 0.0, 37.5, 70.0, 60.0, 75.0)
    t.box("tender_console_top", M["dark"], -40.0, 0.0, 76.5, 66.0, 56.0, 3.0)
    t.box("glass_screen", M["glass"], -8.0, 0.0, 95.0, 3.0, 56.0, 34.0, pitch=-18.0)
    t.box("tender_bench", M["white"], -260.0, 0.0, 20.0, 120.0, 200.0, 40.0)
    t.box("tender_benchpad", M["cushion"], -260.0, 0.0, 46.0, 110.0, 190.0, 12.0)
    t.box("tender_sunpad", M["cushion"], 280.0, 0.0, 5.0, 150.0, 180.0, 10.0)
    t.box("tender_bracket", M["dark"], -402.5, 0.0, -30.0, 15.0, 24.0, 80.0)
    t.box("tender_motor", M["dark"], -425.0, 0.0, -30.0, 40.0, 30.0, 100.0)
    t.box("tender_cowl", M["white"], -425.0, 0.0, 25.0, 34.0, 26.0, 10.0)
    t.box("tender_cleat", M["hull"], 368.0, 0.0, 6.0, 20.0, 6.0, 6.0)
    t.box("navlite_red", M["nav_red"], 380.0, 122.0, 22.0, 6.0, 6.0, 8.0)
    t.box("navlite_grn", M["nav_grn"], 380.0, -122.0, 22.0, 6.0, 6.0, 8.0)
    f.rod("gang_plank", M["deck"], (900.0, 600.0, 2.0), (900.0, 830.0, -4.0), 80.0, 8.0)
    for px in (856.0, 944.0):
        for py in (610.0, 820.0):
            f.box("gang_post", M["hull"], px, py, 40.0, 4.0, 4.0, 80.0)
        f.box("gang_rail", M["hull"], px, 715.0, 78.0, 3.0, 220.0, 3.0)

    wx, wy = f.w(0.0, 0.0)
    LIGHT_Q.append((f"deck_{tag}", wx, wy, DECK + 255.0, 900.0, 1600.0))
    wx2, wy2 = f.w(1180.0, -250.0)
    LIGHT_Q.append((f"fire_{tag}", wx2, wy2, DECK + 120.0, 500.0, 800.0))

    clear.claim(x0, x1, y0, y1, WZ - 200.0, DECK + 700.0)
    count("barges")
    log(f"{name}: built at ({cx:.0f},{cy:.0f}) yaw {yaw}, deck top {DECK:.0f}")
    return True


BARGES = (
    ("tide", "NEON TIDE", 22000.0, 2500.0, 10.0),
    ("current", "VELVET CURRENT", 20500.0, -3500.0, -12.0),
    ("wake", "GOLDEN WAKE", 22000.0, -7500.0, 8.0),
    ("harbour", "HARBOUR LIGHT", 20500.0, 5500.0, 0.0),
)


def clear_old():
    mine = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in mine:
        ea.destroy_actor(a)
    return len(mine)


def main():
    n_old = clear_old()
    log(f"destroyed {n_old} {P}* actors (earlier run)")
    M = build_materials()
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    b = Batch()
    made = 0
    for tag, name, cx, cy, yaw in BARGES:
        if build_barge(b, M, clear, tag, name, cx, cy, yaw):
            made += 1
    b.flush()
    spawn_texts()
    spawn_lights()
    log(f"made {made} of {len(BARGES)} party barges; skipped {len(BARGES) - made} blocked spots")
    for k in sorted(STAT):
        log(f"stat {k}: {STAT[k]}")


try:
    _base = os.path.splitext(__file__)[0]
except NameError:
    _base = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),
                         "Scripts", "par_party_barges")

try:
    main()
except Exception:  # noqa: BLE001
    L.append("ERROR:\n" + traceback.format_exc())
    print("[pbgx] ERROR\n" + traceback.format_exc())
    raise
finally:
    with open(_base + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
