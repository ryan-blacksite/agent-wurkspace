"""1057. par_rum_bar_docks (prefix prbdx_, folder City/Paradise/RumDocks).

Job (unreal/Jobs/SWARM.md table row 1057, word for word): "Rum bar docks: dockside rum
bars with barrels, rope lights and boat moorings".

Governing rules (SWARM.md "Two rules, then build" + RULES.md city build-out rules): this
is an add-only hangout. Own prefix and folder, one city_clear.Clearance at the start,
is_clear before every piece, stand on clear.ground(x, y), skip and log where that finds
nothing, invented names, no people, no real brands, no browns on furniture, never Ryan's
tower, clear of every earlier job's pieces, and anything in the bay stays clear of every
boat lane. The only actors destroyed are prbdx_* from an earlier run. No save, no shell
calls. No final pass.

What it builds (up to three floating rum-bar docks, each checked whole and skipped +
logged when no clear water spot is found): a floating pontoon dock (dark floats below
the waterline, grey composite deck in three slabs with 2 cm expansion gaps, black rub
strake, white boot-top stripe, warm LED lines under the deck rim) with a mooring finger
along one side. On the deck:
- a rum bar at the stern: granite back cabinet with a marble top, a glass mirror, two
  lit bottle shelves full of rum bottles (dark glass, amber and green liquid), a marble
  counter on the serving face with steel reveals, a warm LED line and a foot rail, five
  stools, a white slatted pergola with pendant bulbs, and a lit bar sign;
- two barrel tables (near-black rum barrels with brushed-steel hoops and marble tops)
  with stools facing them, plus rum barrels standing along the bow edge and behind the
  stools;
- rope lights: perimeter posts wrapped in rope with a warm festoon strand strung from
  post to post (bulb, socket and wire), sagging rope lines between the posts and rope
  coils, crates and lanterns on the deck;
- boat moorings: four mooring piles outside the deck corners and one at each finger
  corner (traced water down to wet bands and steel caps), deck bollards roped to the
  piles, finger cleats, fenders and two moored rowboats (painted hull, gunwale trim,
  benches, oars) tied bow and stern to the finger cleats;
- planters with shrubs at the bow, a lit name sign facing arriving boats, and one warm
  shadowless point light per dock. Instanced: one ISM actor per part and material.

Where: open bay water round the Marina and the north basin (the bay rectangles
tower_city_bay lays out: A x >= 6500, y >= -9000; B x -2500..6500, y >= 6500), at four
candidate sites searched at run time with a nudge grid: (11000, 2500) and (17000, 500)
south of the marina boardwalk, (2800, 13000) in the north basin, (14000, -6000) in the
open bay. Each candidate must have bay water under every footprint sample (the traced
ground reads the water surface, never anything solid above it), stay out of the River
Walk keep-out (rw_keepout), the ship-channel wedge (city_ocean's heading 40 deg), the
marina core (job 29) and the port search water (job 61), and pass Clearance over its
whole box (allow_water=True waives the coarse bay-water rectangle, never a real piece)
plus an inset near-miss at the usual 50 cm margin. First clear candidate wins each
dock and is claimed whole; if none is clear the dock is skipped and logged.

Materials: flat gloss paints made in /Game/City/Paradise/RumDocks (deck greys, dark
steel, white, marble, granite, bulb, LED, wire, rope, oxblood barrel staves and steel
hoops, bottle glass, amber rum, canvas navy, cushion, glass, sign, leaf, soil, fender,
glassware, flame, hull paints); a few standard bay/street-life materials are reused when
they exist on main, with a made-in-folder fallback when one is missing (checked at run
time before anything is destroyed). No browns anywhere (barrels are oxblood, ropes warm
grey, deck grey). No people, no real brands.

Builders copied here because the source scripts run main() on import: Batch/Frame,
ism_actor, strand, make_mat and the bottle/stool/lantern recipes from par_boat_bars.py
(job 649), adapted to a floating dock; the whole-site search, water trace and
claim-whole pattern from par_floating_cinema_barges.py (job 951) and
par_harbor_food_piers.py (job 832).

Run in the live editor (PC session only):
    py "Scripts/par_rum_bar_docks.py"
Log: par_rum_bar_docks.txt next to this script. Never saves. Safe to re-run: destroys
every prbdx_* actor first, touches nothing else.
Units are cm, z is up. Water surface WZ -3750 (tower_city_bay.WZ), floating deck top
WZ + 70.
Model: SubQ Savant 1.4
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
try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "prbdx_"
FOLDER = "City/Paradise/RumDocks"
ASSETS = "/Game/City/Paradise/RumDocks"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

WZ = -3750.0                 # bay water surface (tower_city_bay.WZ)
DECK_OFF = 70.0              # floating deck top over the water
DECK = WZ + DECK_OFF
MARGIN = 50.0                # cm clearance margin (the city_clear default)
MAX_DOCKS = 3
HX, HW = 650.0, 360.0        # main deck half length / half width
FY0, FY1 = HW + 2.0, HW + 242.0   # mooring finger across
FX0, FX1 = 40.0, 740.0       # mooring finger along
FIELD = (-740.0, 840.0, -440.0, 780.0)   # whole-dock local box (deck, finger, piles, boats)
FIELD_Z0 = WZ - 220.0
FIELD_Z1 = DECK + 420.0

# The bay as tower_city_bay.py lays it out.
WATER_RECTS = ((6500.0, 60000.0, -9000.0, 60000.0),
               (-2500.0, 6500.0, 6500.0, 60000.0))
MARINA_EXCL = (6500.0, 17600.0, 5600.0, 12100.0)   # city_marina (job 29)
PORT_EXCL = (9000.0, 25000.0, 11000.0, 33000.0)    # port_entry island search (job 61)
HC, HW_LANE, HF, R0 = 40.0, 12.0, 10.0, 40000.0    # city_ocean ship channel

# Candidate sites (cx, cy, yaw, tag, dock name, hull paint for the moored boats).
SITES = (
    (11000.0, 2500.0, 0.0, "halfmoon", "HALF MOON RUM", "hull_navy"),
    (17000.0, 500.0, 0.0, "bowline", "BARREL & BOWLINE", "hull_teal"),
    (2800.0, 13000.0, 90.0, "spiced", "SPICED TIDE", "hull_ox"),
    (14000.0, -6000.0, 0.0, "moored", "MOORED MERMAID", "hull_black"),
)
BOAT_NAMES = ("SALT JACK", "LOW TIDE")

L = []
STAT = {}
TEXT_Q = []            # (label, words, x, y, z, yaw, size, color)
LIGHT_Q = []           # (label, x, y, z, intensity, radius)


def log(msg):
    L.append(str(msg))
    print("[prbdx] " + str(msg))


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
    for m in comp.get_materials():
        if m is not None:
            mel.set_base_material_usage(m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    if not shadow:
        comp.set_editor_property("cast_shadow", False)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("bulb", "wire", "led", "lens", "glow", "leaf", "vine", "lantern", "glass",
             "flame", "flower", "liquid", "mirror", "navlite", "glassware", "rope", "label")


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

    def cone(self, key, mat, x, y, zc, r, h, yaw=0.0, pitch=0.0, roll=0.0):
        if h < 0.5 or r < 0.5:
            return
        self._add(key, CONE, mat, xform(x, y, zc, yaw, pitch, r / 50.0, r / 50.0, h / 100.0, roll))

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
    """A local frame: +lx forward, +ly to its left, z up from oz."""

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

    def cone(self, key, mat, lx, ly, zc, r, h):
        x, y = self.w(lx, ly)
        self.b.cone(key, mat, x, y, self.oz + zc, r, h, yaw=self.yaw)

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


def world_rod(b, key, mat, p, q, w, h=None):
    Frame(b, 0.0, 0.0, 0.0).rod(key, mat, p, q, w, h)


def world_aabb(cx, cy, yaw, lx0, lx1, ly0, ly1):
    f = Frame(None, cx, cy, 0.0, yaw)
    pts = [f.w(a, b) for a in (lx0, lx1) for b in (ly0, ly1)]
    return (min(p[0] for p in pts), max(p[0] for p in pts),
            min(p[1] for p in pts), max(p[1] for p in pts))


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
    "deck": ("/Game/Bay/MI_Bay_PaveLight", "M_Prbdx_Deck", (0.58, 0.59, 0.60), 0.62, 0.0, 0.0),
    "deck_b": (None, "M_Prbdx_DeckAlt", (0.47, 0.48, 0.49), 0.66, 0.0, 0.0),
    "white": ("/Game/Bay/M_Bay_BoatWhite", "M_Prbdx_White", (0.85, 0.86, 0.87), 0.35, 0.0, 0.0),
    "steel": ("/Game/City/StreetLife/M_Lifex_BrushedSteel", "M_Prbdx_Steel", (0.62, 0.63, 0.64), 0.35, 0.9, 0.0),
    "black": ("/Game/City/StreetLife/M_Lifex_Black", "M_Prbdx_Black", (0.012, 0.012, 0.013), 0.40, 0.0, 0.0),
    "bulb": ("/Game/City/StreetLife/M_Lifex_BulbWarm", "M_Prbdx_Bulb", (1.0, 0.78, 0.5), 0.4, 0.0, 12.0),
    "granite": ("/Game/City/Grid/MI_Grid_Granite", "M_Prbdx_Granite", (0.15, 0.15, 0.16), 0.35, 0.0, 0.0),
    "dark": (None, "M_Prbdx_DarkSteel", (0.09, 0.10, 0.11), 0.45, 0.85, 0.0),
    "marble": (None, "M_Prbdx_Marble", (0.87, 0.87, 0.85), 0.14, 0.0, 0.0),
    "wire": (None, "M_Prbdx_Wire", (0.02, 0.02, 0.02), 0.5, 0.0, 0.0),
    "led": (None, "M_Prbdx_Led", (1.0, 0.62, 0.30), 0.5, 0.0, 10.0),
    "rope": (None, "M_Prbdx_Rope", (0.78, 0.76, 0.70), 0.9, 0.0, 0.0),
    "barrel": (None, "M_Prbdx_Barrel", (0.10, 0.035, 0.03), 0.5, 0.1, 0.0),
    "hoop": (None, "M_Prbdx_BarrelHoop", (0.35, 0.36, 0.38), 0.35, 0.9, 0.0),
    "bottle": (None, "M_Prbdx_Bottle", (0.06, 0.14, 0.10), 0.12, 0.0, 0.0),
    "amber": (None, "M_Prbdx_RumAmber", (0.85, 0.45, 0.10), 0.2, 0.0, 1.2),
    "green": (None, "M_Prbdx_RumGreen", (0.10, 0.35, 0.16), 0.2, 0.0, 0.8),
    "label": (None, "M_Prbdx_Label", (0.88, 0.85, 0.76), 0.5, 0.0, 0.0),
    "cushion": (None, "M_Prbdx_Cushion", (0.72, 0.71, 0.68), 0.9, 0.0, 0.0),
    "canvas": (None, "M_Prbdx_Canvas", (0.03, 0.05, 0.10), 0.85, 0.0, 0.0),
    "glass": (None, "M_Prbdx_Glass", (0.02, 0.035, 0.06), 0.05, 0.30, 0.0),
    "sign": (None, "M_Prbdx_Sign", (0.03, 0.04, 0.06), 0.35, 0.2, 0.15),
    "leaf": (None, "M_Prbdx_Leaf", (0.045, 0.08, 0.03), 0.6, 0.0, 0.0),
    "soil": (None, "M_Prbdx_Soil", (0.025, 0.022, 0.02), 0.95, 0.0, 0.0),
    "fender": (None, "M_Prbdx_Fender", (0.05, 0.05, 0.055), 0.80, 0.0, 0.0),
    "glassware": (None, "M_Prbdx_Glassware", (0.55, 0.65, 0.68), 0.08, 0.0, 0.0),
    "flame": (None, "M_Prbdx_Flame", (0.8, 0.4, 0.08), 0.15, 0.0, 3.0),
    "hull_navy": (None, "M_Prbdx_HullNavy", (0.015, 0.040, 0.140), 0.18, 0.0, 0.0),
    "hull_teal": (None, "M_Prbdx_HullTeal", (0.008, 0.150, 0.160), 0.18, 0.0, 0.0),
    "hull_ox": (None, "M_Prbdx_HullOx", (0.300, 0.020, 0.030), 0.18, 0.0, 0.0),
    "hull_black": (None, "M_Prbdx_HullBlack", (0.014, 0.014, 0.016), 0.20, 0.0, 0.0),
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
    log(f"materials: {reused} reused, {made} made in {ASSETS}")
    return M


# ------------------------------------------------------------------ small builders
def bottle_row(f, M, lx, z, lys, phase):
    for i, ly in enumerate(lys):
        liq = "amber" if (i + phase) % 3 else "green"
        f.cyl("bottle_body", M["bottle"], lx, ly, z, z + 21.0, 4.4)
        f.cyl("liquid_fill", M[liq], lx, ly, z + 1.0, z + 15.0, 3.7)
        f.cyl("bottle_neck", M["bottle"], lx, ly, z + 21.0, z + 29.0, 1.7)


def bar_stool(f, M, lx, ly):
    g = f.sub(lx, ly)
    g.cyl("stool_base", M["dark"], 0.0, 0.0, 0.0, 2.5, 19.0)
    g.cyl("stool_stem", M["steel"], 0.0, 0.0, 2.5, 62.0, 2.6)
    g.cyl("stool_seat", M["cushion"], 0.0, 0.0, 62.0, 67.0, 21.0)


def lantern(f, M, lx, ly, z):
    g = f.sub(lx, ly)
    g.cyl("lantern_base", M["black"], 0.0, 0.0, z, z + 1.5, 6.5)
    g.cyl("lantern_glass", M["glass"], 0.0, 0.0, z + 1.5, z + 17.0, 5.5)
    g.cyl("lantern_flame", M["flame"], 0.0, 0.0, z + 2.0, z + 8.0, 2.0)
    g.cyl("lantern_cap", M["black"], 0.0, 0.0, z + 17.0, z + 18.5, 5.0)


def barrel(f, M, lx, ly, z, h=86.0, r=30.0):
    f.cyl("barrel_stave", M["barrel"], lx, ly, z, z + h, r)
    f.cyl("barrel_belly", M["barrel"], lx, ly, z + h * 0.3, z + h * 0.7, r + 2.0)
    for hz in (z + 8.0, z + h * 0.5, z + h - 8.0):
        f.cyl("barrel_hoop", M["hoop"], lx, ly, hz - 2.0, hz + 2.0, r + 2.6)
    f.cyl("barrel_lid", M["hoop"], lx, ly, z + h, z + h + 2.0, r - 1.5)
    f.cyl("barrel_label", M["label"], lx, ly, z + h * 0.36, z + h * 0.62, r + 2.4)
    count("barrels")


def barrel_table(f, M, lx, ly):
    barrel(f, M, lx, ly, 0.0, h=96.0, r=32.0)
    f.cyl("table_top", M["marble"], lx, ly, 98.5, 102.5, 46.0)
    bar_stool(f, M, lx - 62.0, ly)
    bar_stool(f, M, lx + 62.0, ly)
    count("barrel_tables")


def planter(f, M, lx, ly, r=26.0):
    f.cyl("planter_wall", M["dark"], lx, ly, 0.0, 40.0, r)
    f.cyl("planter_soil", M["soil"], lx, ly, 38.0, 42.0, r - 3.0)
    f.ell("leaf_shrub", M["leaf"], lx, ly, 62.0, 20.0, 18.0, 24.0)
    f.ell("leaf_shrub", M["leaf"], lx + 8.0, ly + 4.0, 74.0, 12.0, 11.0, 15.0, yaw=40.0)
    count("planters")


def crate(f, M, lx, ly):
    f.box("crate_body", M["dark"], lx, ly, 22.0, 46.0, 46.0, 44.0)
    f.box("crate_band", M["hoop"], lx, ly, 10.0, 48.0, 48.0, 3.0)
    f.box("crate_band", M["hoop"], lx, ly, 34.0, 48.0, 48.0, 3.0)
    count("crates")


def rope_coil(f, M, lx, ly):
    for i, z in enumerate((0.0, 4.5, 9.0)):
        f.cyl("rope_coil", M["rope"], lx, ly, z, z + 3.5, 16.0 - i * 1.5)
    count("rope_coils")


def bench(f, M, lx, ly):
    g = f.sub(lx, ly)
    for sx in (-28.0, 28.0):
        g.box("bench_leg", M["dark"], sx, 0.0, 20.0, 4.0, 40.0, 40.0)
    g.slab("bench_seat", M["cushion"], -36.0, 36.0, -21.0, 21.0, 40.0, 45.0)
    g.slab("bench_frame", M["hoop"], -38.0, 38.0, -23.0, 23.0, 36.0, 40.0)
    count("benches")


def strand(b, M, f, a, b_, top=250.0):
    """A warm festoon strand sagging between two local points at height top over the deck."""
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


def rope_sag(b, M, p, q, sag, w=2.2, n=8):
    pts = []
    for j in range(n + 1):
        t = j / float(n)
        pts.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t,
                    p[2] + (q[2] - p[2]) * t - sag * 4.0 * t * (1.0 - t)))
    for j in range(n):
        world_rod(b, "rope_line", M["rope"], pts[j], pts[j + 1], w)
    count("rope_runs")


def rowboat(b, M, cx, cy, yaw, hull_key):
    """A small moored rowboat floating at the waterline (oz = WZ)."""
    f = Frame(b, cx, cy, WZ, yaw)
    hx, hy = 150.0, 55.0
    f.slab("boat_floor", M[hull_key], -hx + 10.0, hx - 10.0, -hy + 10.0, hy - 10.0, -14.0, -6.0)
    f.slab("boat_hull", M[hull_key], -hx, hx, -hy, -hy + 8.0, -8.0, 24.0)
    f.slab("boat_hull", M[hull_key], -hx, hx, hy - 8.0, hy, -8.0, 24.0)
    f.slab("boat_hull", M[hull_key], -hx, -hx + 8.0, -hy, hy, -8.0, 24.0)
    for s in (-1.0, 1.0):
        f.box("boat_hull", M[hull_key], hx + 35.0, s * hy / 2.0, 8.0, 89.0, 8.0, 32.0, yaw=-s * 38.0)
        f.rod("boat_trim", M["hoop"], (-hx, s * hy, 24.0), (hx, s * hy, 24.0), 3.0)
        f.rod("boat_oar", M["hoop"], (-30.0, s * 20.0, 26.0), (120.0, s * 70.0, 26.0), 2.4)
    f.slab("boat_sole", M["deck_b"], -hx + 14.0, hx - 14.0, -hy + 12.0, hy - 12.0, -6.0, -3.5)
    f.slab("boat_bench", M["cushion"], -60.0, -20.0, -hy + 10.0, hy - 10.0, 18.0, 22.0)
    f.slab("boat_bench", M["cushion"], 40.0, 80.0, -hy + 10.0, hy - 10.0, 18.0, 22.0)
    count("rowboats")


# ------------------------------------------------------------------ one rum dock
def build_dock(b, M, tag, name, hull_key, cx, cy, yaw):
    f = Frame(b, cx, cy, DECK, yaw)
    wl = -DECK_OFF

    # ---- floats, rub strake, boot stripe, deck slabs with 2 cm expansion gaps
    for fx in (-420.0, 0.0, 420.0):
        f.slab("float", M["fender"], fx - 150.0, fx + 150.0, -HW + 50.0, HW - 50.0, wl - 46.0, -14.0)
    for sy in (-1.0, 1.0):
        f.slab("hull_strake", M["black"], -HX - 4.0, HX + 4.0, sy * HW, sy * (HW + 5.0), -38.0, -18.0)
        f.box("hull_boot", M["white"], 0.0, sy * (HW + 0.5), wl - 2.0, 2.0 * HX, 2.0, 12.0)
        f.box("deck_edge", M["led"], 0.0, sy * (HW + 2.2), -6.0, 2.0 * HX, 1.6, 1.6)
    for sx in (-1.0, 1.0):
        f.slab("hull_strake", M["black"], sx * HX, sx * (HX + 5.0), -HW, HW, -38.0, -18.0)
        f.box("deck_edge", M["led"], sx * (HX + 2.2), 0.0, -6.0, 1.6, 2.0 * HW, 1.6)
    third = 2.0 * HX / 3.0
    for i in range(3):
        x0 = -HX + i * third + (1.0 if i else 0.0)
        x1 = -HX + (i + 1) * third - (0.0 if i == 2 else 1.0)
        f.slab("deck_main" if i % 2 else "deck_alt", M["deck"] if i % 2 else M["deck_b"],
               x0, x1, -HW, HW, -14.0, 0.0)

    # ---- mooring finger
    f.slab("finger_float", M["fender"], FX0 + 20.0, FX1 - 20.0, FY0 + 30.0, FY1 - 30.0, wl - 46.0, -14.0)
    f.slab("finger_deck", M["deck_b"], FX0, FX1, FY0, FY1, -14.0, 0.0)
    for fx_ in (FX0, FX1):
        f.slab("finger_strake", M["black"], fx_ - 2.5, fx_ + 2.5, FY0, FY1, -38.0, -18.0)
    f.slab("finger_strake", M["black"], FX0, FX1, FY1 - 5.0, FY1, -38.0, -18.0)
    f.box("finger_edge", M["led"], (FX0 + FX1) / 2.0, FY1 + 1.0, -6.0, FX1 - FX0, 1.6, 1.6)

    # ---- mooring piles round the corners with wet bands, caps and ropes to bollards
    piles = [(-HX - 30.0, -HW - 30.0), (-HX - 30.0, HW + 30.0),
             (HX + 30.0, -HW - 30.0), (FX0 - 30.0, FY1 + 30.0), (FX1 + 30.0, FY1 + 30.0)]
    for (px, py) in piles:
        wx, wy = f.w(px, py)
        b.cyl("moor_pile", M["dark"], wx, wy, WZ - 200.0, DECK + 70.0, 13.0)
        b.cyl("moor_wetband", M["black"], wx, wy, WZ - 10.0, WZ + 8.0, 13.5)
        b.cyl("moor_cap", M["steel"], wx, wy, DECK + 70.0, DECK + 78.0, 16.0)
        bx_, by_ = px * 0.86, py * 0.86
        exw, eyw = f.w(bx_, by_)
        b.cyl("moor_bollard", M["steel"], exw, eyw, DECK, DECK + 26.0, 7.0)
        b.cyl("moor_bollard_cap", M["dark"], exw, eyw, DECK + 26.0, DECK + 30.0, 8.5)
        rope_sag(b, M, (wx, wy, DECK + 66.0), (exw, eyw, DECK + 28.0), 8.0, 3.0)
        count("mooring_piles")

    # ---- finger cleats and the two moored rowboats tied bow and stern
    for bx_ in (120.0, 480.0):
        cxp, cyp = f.w(bx_, FY1 - 12.0)
        b.cyl("moor_cleat", M["steel"], cxp, cyp, DECK, DECK + 8.0, 5.0)
        b.box("moor_cleat_bar", M["steel"], cxp, cyp, DECK + 9.5, 26.0, 5.0, 4.0, yaw=yaw)
    for i, bx_ in enumerate((220.0, 560.0)):
        bcx, bcy = f.w(bx_, FY1 + 62.0)
        rowboat(b, M, bcx, bcy, yaw, hull_key)
        p_bow = f.w(bx_ + 140.0, FY1 + 62.0)
        p_stern = f.w(bx_ - 140.0, FY1 + 62.0)
        for (ppx, ppy, bx2) in ((p_bow[0], p_bow[1], bx_ + 120.0), (p_stern[0], p_stern[1], bx_ - 120.0)):
            cxp, cyp = f.w(bx2, FY1 - 12.0)
            world_rod(b, "moor_line", M["rope"], (ppx, ppy, WZ + 26.0), (cxp, cyp, DECK + 6.0), 2.2)
            count("mooring_lines")
        f.box("boat_nameplate", M["label"], bx_, FY1 + 4.0, 5.0, 60.0, 4.0, 10.0)

    # ---- the rum bar at the stern
    bb = HW - 80.0
    ct_w = HW - 65.0
    f.box("bar_backcab", M["granite"], -HX + 34.0, 0.0, 53.0, 68.0, 2.0 * bb, 106.0)
    f.box("bar_backtop", M["marble"], -HX + 34.0, 0.0, 107.5, 84.0, 2.0 * bb + 20.0, 3.0)
    f.box("bar_mirror", M["glass"], -HX + 58.0, 0.0, 174.0, 2.0, 2.0 * bb - 20.0, 124.0)
    for sy in (-1.0, 1.0):
        f.box("bar_shelfpost", M["dark"], -HX + 88.0, sy * (bb - 6.0), 150.0, 5.0, 5.0, 92.0)
    bottle_lys = [float(v) for v in range(int(-bb + 18.0), int(bb - 17.0), 24)]
    for z in (141.0, 183.0):
        f.slab("bar_shelf", M["granite"], -HX + 60.0, -HX + 92.0, -(bb - 4.0), bb - 4.0, z - 3.0, z)
        bottle_row(f, M, -HX + 76.0, z, bottle_lys, 1 if z < 150.0 else 2)
    ct_cx = -HX + 178.0
    f.box("bar_counter", M["granite"], ct_cx, 0.0, 53.0, 62.0, 2.0 * ct_w, 106.0)
    f.box("bar_counter_top", M["marble"], ct_cx, 0.0, 108.0, 78.0, 2.0 * ct_w + 24.0, 4.0)
    for ly in range(int(-ct_w + 14.0), int(ct_w - 13.0), 30):
        f.box("bar_reveal", M["dark"], ct_cx + 32.0, float(ly), 53.0, 1.6, 3.0, 96.0)
    f.box("bar_led", M["led"], ct_cx + 31.3, 0.0, 100.0, 1.6, 2.0 * ct_w, 1.8)
    f.rod("bar_footrail", M["steel"], (ct_cx + 54.0, -ct_w + 12.0, 30.0),
          (ct_cx + 54.0, ct_w - 12.0, 30.0), 3.0)
    for ly in (-ct_w / 2.0, 0.0, ct_w / 2.0):
        f.box("bar_footbracket", M["dark"], ct_cx + 43.0, ly, 30.0, 24.0, 2.0, 2.0)
    stool_step = min(65.0, (2.0 * HW - 200.0) / 4.0)
    for i in range(5):
        bar_stool(f, M, -HX + 268.0, (i - 2) * stool_step)
    for i in range(5):
        f.cyl("glassware", M["glassware"], ct_cx + 8.0, (i - 2) * 50.0, 112.0, 121.0, 3.0)
    f.cyl("ice_bucket", M["steel"], ct_cx - 14.0, -(ct_w - 34.0), 112.0, 128.0, 11.0)
    f.cyl("ice_bucket_rim", M["steel"], ct_cx - 14.0, -(ct_w - 34.0), 126.0, 129.0, 12.0)
    for sy in (-1.0, 1.0):
        f.box("bar_crate", M["dark"], -HX + 95.0, sy * (bb + 34.0), 15.0, 44.0, 46.0, 30.0)
        f.box("bar_crate_top", M["black"], -HX + 95.0, sy * (bb + 34.0), 31.0, 38.0, 40.0, 2.0)
    # pergola over the bar
    for px in (-HX + 18.0, -HX + 300.0):
        for py in (-(HW - 42.0), HW - 42.0):
            f.box("bar_post", M["white"], px, py, 141.0, 7.0, 7.0, 282.0)
    for py in (-(HW - 42.0), HW - 42.0):
        f.box("bar_beam", M["white"], -HX + 159.0, py, 280.0, 292.0, 7.0, 8.0)
    lx = -HX + 30.0
    while lx <= -HX + 292.0:
        f.box("bar_slat", M["white"], lx, 0.0, 286.5, 12.0, 2.0 * HW - 70.0, 6.0)
        lx += 34.0
    f.box("bar_beam_led", M["led"], -HX + 300.0, 0.0, 275.0, 1.6, 2.0 * HW - 110.0, 2.0)
    for ly in (-70.0, 70.0):
        f.rod("bar_pendant_wire", M["black"], (ct_cx, ly, 282.0), (ct_cx, ly, 236.0), 1.2)
        f.ell("bulb_pendant", M["bulb"], ct_cx, ly, 228.0, 7.0, 7.0, 8.0)
    # lit bar sign under the pergola, facing the stools
    f.box("bar_sign", M["sign"], -HX + 160.0, 0.0, 250.0, 4.0, 220.0, 40.0)
    f.box("bar_sign_led", M["led"], -HX + 162.3, 0.0, 233.0, 1.0, 200.0, 1.6)
    f.text(f"{tag}_bar", name, -HX + 163.5, 0.0, 250.0, 0.0, 12.0, WHITE_TEXT)
    count("bars")

    # ---- barrel tables and a row of rum barrels
    barrel_table(f, M, -180.0, -170.0)
    barrel_table(f, M, -180.0, 170.0)
    for i in range(3):
        barrel(f, M, 150.0 + i * 80.0, -HW + 130.0, 0.0, h=80.0, r=27.0)

    # ---- bow lounge: two benches facing each other across a low barrel
    bench(f, M, HX - 260.0, -120.0)
    bench(f, M, HX - 260.0, 120.0)
    f.cyl("lounge_barrel", M["barrel"], HX - 260.0, 0.0, 0.0, 46.0, 22.0)
    f.cyl("lounge_barrel_top", M["marble"], HX - 260.0, 0.0, 46.0, 49.0, 30.0)
    f.cyl("lounge_barrel_hoop", M["hoop"], HX - 260.0, 0.0, 12.0, 16.0, 23.0)
    f.cyl("lounge_barrel_hoop", M["hoop"], HX - 260.0, 0.0, 30.0, 34.0, 23.0)
    lantern(f, M, HX - 260.0, 0.0, 49.0)

    # ---- planters at the bow corners
    planter(f, M, HX - 90.0, -HW + 70.0)
    planter(f, M, HX - 90.0, HW - 70.0)

    # ---- crates and rope coils
    crate(f, M, -300.0, -HW + 70.0)
    crate(f, M, -250.0, -HW + 70.0)
    rope_coil(f, M, -360.0, HW - 70.0)
    rope_coil(f, M, 60.0, -HW + 70.0)

    # ---- rope-light posts, rope wraps, sagging rope rails and festoon strands
    posts = [(-560.0, -HW + 45.0), (-150.0, -HW + 45.0), (350.0, -HW + 45.0),
             (560.0, -HW + 45.0), (560.0, HW - 45.0), (350.0, HW - 45.0),
             (-150.0, HW - 45.0), (-560.0, HW - 45.0),
             (FX0 + 80.0, FY1 - 45.0), (FX1 - 80.0, FY1 - 45.0)]
    for (px, py) in posts:
        f.cyl("festoon_base", M["dark"], px, py, 0.0, 2.5, 12.0)
        f.cyl("festoon_post", M["black"], px, py, 2.5, 250.0, 2.3)
        f.cyl("rope_wrap", M["rope"], px, py, 40.0, 236.0, 3.6)
        for hz in (60.0, 100.0, 140.0, 180.0, 215.0):
            f.cyl("rope_ring", M["rope"], px, py, hz - 1.5, hz + 1.5, 4.0)
        f.ell("festoon_cap", M["black"], px, py, 251.0, 3.2, 3.2, 3.2)
        count("rope_posts")
    runs = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (8, 9)]
    for (i, j) in runs:
        strand(b, M, f, posts[i], posts[j])
        p0, p1 = posts[i], posts[j]
        rope_sag(b, M, (f.w(*p0)[0], f.w(*p0)[1], DECK + 110.0),
                (f.w(*p1)[0], f.w(*p1)[1], DECK + 110.0), 14.0, 2.0)
    count("string_strands", len(runs))

    # ---- bow name sign facing arriving boats
    for sy in (-1.0, 1.0):
        f.box("sign_post", M["dark"], HX - 40.0, sy * 140.0, 75.0, 5.0, 5.0, 150.0)
    f.box("sign_panel", M["sign"], HX - 40.0, 0.0, 147.0, 4.0, 260.0, 58.0)
    f.box("sign_led", M["led"], HX - 37.5, 0.0, 120.0, 1.0, 240.0, 1.6)
    f.text(f"{tag}_bow", name, HX - 36.0, 0.0, 147.0, 0.0, 15.0, WHITE_TEXT)
    count("signs", 1)

    # ---- one warm shadowless light over the bar
    wx, wy = f.w(-HX + 180.0, 0.0)
    LIGHT_Q.append((f"bar_{tag}", wx, wy, DECK + 235.0, 500.0, 1500.0))
    count("docks")


# ------------------------------------------------------------------ site checks
def on_water(x, y):
    return any(r[0] <= x <= r[1] and r[2] <= y <= r[3] for r in WATER_RECTS)


def in_rect(x, y, r):
    return r[0] <= x <= r[1] and r[2] <= y <= r[3]


def in_shipping_lane(x, y):
    if math.hypot(x, y) < R0:
        return False
    d = abs((math.degrees(math.atan2(y, x)) - HC + 180.0) % 360.0 - 180.0)
    return d <= HW_LANE + HF


def footprint_points(cx, cy, yaw):
    f = Frame(None, cx, cy, DECK, yaw)
    pts = []
    for lx in (-700.0, -350.0, 0.0, 350.0, 700.0, 820.0):
        for ly in (-400.0, 0.0, 400.0, 700.0):
            x, y = f.w(lx, ly)
            pts.append((x, y))
    return pts


def check_candidate(clear, cx, cy, yaw, what):
    """None when the whole dock fits here, else a short reason."""
    pts = footprint_points(cx, cy, yaw)
    for (x, y) in pts:
        if not on_water(x, y):
            return f"dry land at ({x:.0f},{y:.0f})"
        if in_rect(x, y, MARINA_EXCL):
            return f"inside the marina keep-out at ({x:.0f},{y:.0f})"
        if in_rect(x, y, PORT_EXCL):
            return f"inside the port search water at ({x:.0f},{y:.0f})"
        if in_shipping_lane(x, y):
            return f"inside the ship channel at ({x:.0f},{y:.0f})"
        if RWK is not None and RWK.rw_keepout(x, y):
            return f"inside the River Walk keep-out at ({x:.0f},{y:.0f})"
    for (x, y) in pts:
        z = clear.ground(x, y, WZ + 400.0)
        if z is None:
            return f"no water traced at ({x:.0f},{y:.0f})"
        if z > WZ + 20.0:
            return f"not open water at ({x:.0f},{y:.0f}): traced {z:.0f}"
    x0, x1, y0, y1 = world_aabb(cx, cy, yaw, FIELD[0], FIELD[1], FIELD[2], FIELD[3])
    if not clear.is_clear(x0, x1, y0, y1, FIELD_Z0, FIELD_Z1, margin=0.0, what=what + " field"):
        return "field box blocked (see skip line above)"
    inset = (
        (FIELD[0] + 60.0, FIELD[1] - 60.0, FIELD[2] + 60.0, FIELD[3] - 60.0, FIELD_Z0, FIELD_Z1, "dock inset"),
        (-HX - 20.0, HX + 20.0, -HW - 20.0, HW + 20.0, DECK, DECK + 320.0, "pavilion"),
        (FX0 - 20.0, FX1 + 20.0, FY0 - 20.0, FY1 + 150.0, DECK, DECK + 280.0, "finger and boats"),
    )
    for (lx0, lx1, ly0, ly1, z0, z1, tagc) in inset:
        bx0, bx1, by0, by1 = world_aabb(cx, cy, yaw, lx0, lx1, ly0, ly1)
        if not clear.is_clear(bx0, bx1, by0, by1, z0, z1, margin=MARGIN, what=what + " " + tagc):
            return f"{tagc} blocked (see skip line above)"
    return None


def try_dock(clear, M, B, tag, name, hull_key, cx, cy, yaw):
    what = f"rum dock {name} at ({cx:.0f},{cy:.0f})"
    why = check_candidate(clear, cx, cy, yaw, what)
    if why:
        log(f"skip {what}: {why}")
        return False
    local = Batch()
    n_text, n_light = len(TEXT_Q), len(LIGHT_Q)
    stat_snap = dict(STAT)
    try:
        build_dock(local, M, tag, name, hull_key, cx, cy, yaw)
    except Exception:  # noqa: BLE001
        del TEXT_Q[n_text:]
        del LIGHT_Q[n_light:]
        STAT.clear()
        STAT.update(stat_snap)
        log(f"skip {what}: build failed, nothing queued:\n{traceback.format_exc()}")
        return False
    for key, (mat, ts) in local.q.items():
        B.q.setdefault(key, (mat, []))[1].extend(ts)
    x0, x1, y0, y1 = world_aabb(cx, cy, yaw, FIELD[0], FIELD[1], FIELD[2], FIELD[3])
    clear.claim(x0, x1, y0, y1, FIELD_Z0, FIELD_Z1)
    log(f"{name}: built at ({cx:.0f},{cy:.0f}) yaw {yaw:.0f}, deck top {DECK:.0f}, "
        f"finger and 2 moored rowboats")
    return True


def nudge_grid(limit, step):
    out = [(0.0, 0.0)]
    d = step
    while d <= limit + 0.001:
        out += [(d, 0.0), (-d, 0.0), (0.0, d), (0.0, -d)]
        d += step
    return out


def search_sites(clear, M, B):
    made = 0
    for (sx, sy, syaw, tag, name, hull_key) in SITES:
        if made >= MAX_DOCKS:
            break
        done = False
        for (dx, dy) in nudge_grid(600.0, 200.0):
            if try_dock(clear, M, B, tag, name, hull_key, sx + dx, sy + dy, syaw):
                made += 1
                done = True
                break
        if not done:
            log(f"{name}: SKIPPED whole dock (no clear water spot near ({sx:.0f},{sy:.0f}))")
    return made


# ------------------------------------------------------------------ run
def clear_old():
    mine = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in mine:
        ea.destroy_actor(a)
    return len(mine)


def main():
    M = build_materials()
    n_old = clear_old()
    log(f"destroyed {n_old} {P}* actors (earlier run); nothing else touched")
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    B = Batch()
    made = search_sites(clear, M, B)
    B.flush()
    spawn_texts()
    spawn_lights()
    log(f"made {made} of {len(SITES)} planned rum docks (max {MAX_DOCKS}); "
        f"clearance skipped {clear.skipped} spot(s)")
    for k in sorted(STAT):
        log(f"stat {k}: {STAT[k]}")


try:
    _base = os.path.splitext(__file__)[0]
except NameError:
    _base = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),
                         "Scripts", "par_rum_bar_docks")

try:
    main()
except Exception:  # noqa: BLE001
    L.append("ERROR:\n" + traceback.format_exc())
    print("[prbdx] ERROR\n" + traceback.format_exc())
    raise
finally:
    with open(_base + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
