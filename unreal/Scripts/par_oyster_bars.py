"""753. par_oyster_bars (label prefix poysx_, folder City/Paradise/OysterBars).

Job (unreal/Jobs/SWARM.md, table row 753, word for word): "Oyster bars on the piers:
open-air raw bars with stools, ice displays, a deck over the water | poysx_ |
City/Paradise/OysterBars | | open"

Governing section (SWARM.md "Passes on 662-711 and paradise layer 6 (717-758, Dec 13)"):
739-758 are add-only hangouts with the same rules as 697-716: your own prefix and folder,
`city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log
where that finds nothing, invented names, no people, no real brands, no browns on
furniture, never Ryan's tower, clear of every earlier job's pieces. Anything in the bay
stays clear of every boat lane. Every RULES.md pass holds (bug pass, cleanup pass,
photoreal bar, cross-check by another AI family). No final pass.

Ryan's utopia rule (Dec 13), word for word: "We need to remember this needs to be utopia.
Tons of places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!).
Dubai + Vegas + Miami + bougie Chicago + Rodeo drive + Hawaii paradise ... all loaded with
places to hang out and enjoy the ambiance of that place while talking to others. This is a
virtual world!"

What it builds and where (runtime-checked, nothing guessed in advance): two open-air
oyster bars, one at the head of each existing bay pier from tower_city_bay.py (pier1:
deck x 6500..10700 at y 1700; pier2: deck x 6500..9900 at y -4300; deck top -3700).
Each bar is its own new deck on steel piles just past the pier tip, joined to the pier
by a short gangway that butts the open tip (the tip has side rails only, no end rail,
so nothing existing is touched). Each deck carries: an open-air raw bar counter with
stools, a separate crushed-ice display table with oyster shells, lemon wedges,
seaweed and ramekins, a low back cabinet with shelves, bottles and a menu board, a
canvas shade sail over the bar corner only (the rest stays open-air), round bistro
tables with chairs, planters, lantern posts with festoon strands, a lit name sign
facing the gangway, railings with glass panels, a life ring, cleats and fenders, and
warm shadowless point lights.
  A "PEARL & TIDE" past pier1's tip (preferred deck centre x 12270, y 1700): 22 x 12 m.
  B "BRINE & BOARD" past pier2's tip (preferred deck centre x 11300, y -4300): 18 x 11 m.
Each pier tries its preferred centre then fallback centres stepping east along the
pier axis; the first fully clear one wins and is claimed, the rest are logged and
skipped. If no candidate is clear, that bar is not built (the log says so).

Where (never guessed, always checked): every sample point of the deck+gangway footprint
must be open bay water (tower_city_bay WATER_A: x >= 6500, y >= -9000), outside the
River Walk keep-out (`rw_keepout.py`), outside the ship-channel wedge (city_ocean.py:
heading 40 deg, half width 12 deg, falloff 10 deg, conservative refuse radius 360 m),
with no ground above the water, clear of the marina berths, the port search water and
the six boats moored at the two piers (belt and braces on top of Clearance). Two boxes
are checked and claimed per site (`Clearance.is_clear(..., allow_water=True)`): the deck
with the usual margin, and the narrow gangway corridor with a 5 cm margin so the pier's
own side rails and piles stay clear of the check. The bay water does not block but every
real obstacle (boardwalk/ferris piers, island clubs, barges, rails, boats) does. Deck
top -3699 (1 cm proud of the pier deck, never coplanar).

Materials: reuse the bay kit on main; new flat ones only in /Game/City/Paradise/OysterBars.
Every reused mesh/material path below was checked under unreal/Content/ on this branch
before the old build is touched, so a missing asset aborts with the previous build still
standing. No browns anywhere: weathered grey planks, white, stainless steel, dark
granite, sea-glass greens, sail canvas, warm lamps. Everything is instanced: one ISM
actor per part and material. No engine-cube look: planked floors with butt joints,
layered counters with nosings and reveals, cupped oyster shells in rows, cage lanterns,
glass rails seated in shoes.

Safety: the ONLY actors ever destroyed are poysx_* from a previous run of this script;
nothing else is moved, hidden, re-materialled or deleted, and nothing is hidden.

Run in the live editor (PC session only):  py "Scripts/par_oyster_bars.py"
Log: par_oyster_bars.txt next to this script. Never saves. Safe to re-run.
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

P = "poysx_"
FOLDER = "City/Paradise/OysterBars"
ASSETS = "/Game/City/Paradise/OysterBars"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"   # the emissive copy of the engine text material (job 18)

# Real kit meshes for chairs, stools, pendants and planting (each checked at run time;
# missing ones leave the box-built fallback). Fronts face +x at yaw 0, pivot at the floor.
F9 = "/Game/FurnitureHQ/bsl_floor9/"
CEO = "/Game/FurnitureHQ/kt_furn_ceo/"
KIT_PATHS = {
    "stool": F9 + "SM_f9_stool_back",
    "chair": F9 + "SM_f9_side_chair",
    "pendant": F9 + "SM_f9_pendant",
    "bottle_wine": CEO + "kt_furn_ceo_bottle_wine",
    "bottle_gin": CEO + "kt_furn_ceo_bottle_gin",
    "bottle_champagne": CEO + "kt_furn_ceo_bottle_champagne",
    "glass_wine": CEO + "kt_furn_ceo_glass_wine",
    "glass_rocks": CEO + "kt_furn_ceo_glass_rocks",
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",
}
KIT = {}

WZ = -3750.0            # bay water surface (tower_city_bay.WZ)
PIER_TOP = -3700.0      # existing pier deck top (tower_city_bay.DECK)
DECK = PIER_TOP + 1.0   # this job's deck top: 1 cm proud, never coplanar
PILE_BOT = -4100.0      # pile feet (tower_city_bay piles run to -4100)
MARGIN = 50.0

# tower_city_bay.py WATER_A (the real water plane east of the west deck).
WATER_A = (6500.0, 400000.0, -9000.0, 400000.0)

# city_ocean.py channel: heading, half width, falloff, and the conservative refuse radius
# par_boardwalk.py uses for "inside the widened wedge".
SHIP_HEADING, SHIP_HALF, SHIP_FALLOFF = 40.0, 12.0, 10.0
SHIP_REFUSE_R = 36000.0

# the two existing bay piers (tower_city_bay.py): deck rects and tip positions.
PIER1 = {"deck": (6500.0, 10700.0, 1500.0, 1900.0), "tip": 10700.0, "y": 1700.0}
PIER2 = {"deck": (6500.0, 9900.0, -4500.0, -4100.0), "tip": 9900.0, "y": -4300.0}

L = []
STAT = {}
TEXT_Q = []            # (label, words, x, y, z, yaw, size, color)
LIGHT_Q = []           # (label, x, y, z, intensity, radius)


def log(msg):
    L.append(str(msg))
    print("[poysx] " + str(msg))


def count(key, n=1):
    STAT[key] = STAT.get(key, n) + n if key in STAT else n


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
    if isinstance(mat, (tuple, list)):          # one material per slot (a real kit mesh); None keeps its own
        for i, m in enumerate(mat):
            if m is not None:
                comp.set_material(i, m)
    elif mat is not None:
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


NO_SHADOW = ("bulb", "wire", "led", "lens", "glass", "glow", "flame", "flower", "liquid")


class Batch:
    """Queues instances by (part, mesh, material); one ISM actor per queue at flush."""

    def __init__(self):
        self.q = {}
        self.warned = 0

    def _add(self, key, mesh, mat, t):
        if isinstance(mat, (tuple, list)):
            mname = "+".join(m.get_name() if m is not None else "~" for m in mat)
        else:
            mname = mat.get_name() if mat is not None else "-"
        self.q.setdefault((key, mesh, mname), (mat, []))[1].append(t)

    def mesh(self, key, sm, mat, x, y, z, yaw=0.0, s=1.0):
        self._add(key, sm, mat, xform(x, y, z, yaw, 0.0, s, s, s))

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
        used = set()
        n = 0
        for (key, mesh, mname), (mat, ts) in self.q.items():
            safe = re.sub(r"[^A-Za-z0-9_]", "_", mname)
            label = key if names[key] == 1 else f"{key}_{safe}"
            base, k = label, 2
            while label in used:
                label = f"{base}_{k}"
                k += 1
            used.add(label)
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

    def rod(self, key, mat, a, c, w, h=None):
        """A straight bar of square section w (x h) from local point a to c (each (lx, ly, lz))."""
        h = w if h is None else h
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
        self.box(key, mat, (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
                 ln, w, h, yaw, pitch)

    def text(self, label, words, lx, ly, lz, normal_deg, size, color):
        x, y = self.w(lx, ly)
        TEXT_Q.append((label, words, x, y, self.oz + lz, self.yaw + normal_deg, size, color))

    def mesh(self, key, sm, mat, lx, ly, lz, yaw=0.0, s=1.0):
        x, y = self.w(lx, ly)
        self.b.mesh(key, sm, mat, x, y, self.oz + lz, self.yaw + yaw, s)


def slot_mats(sm, slots):
    """Material per slot of a kit mesh, by slot name (a slot with no match keeps its own material)."""
    out = []
    for m in sm.static_materials:
        n = str(m.material_slot_name).lower()
        out.append(next((v for k, v in slots.items() if k in n), None))
    return tuple(out)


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
                log(f"  text alignment not set for {label}: {e}")
            try:
                c.set_editor_property("cast_shadow", False)
            except Exception:  # noqa: BLE001
                pass
            if unreal.EditorAssetLibrary.does_asset_exist(TEXT_MAT):
                try:
                    c.set_editor_property("text_material", unreal.load_asset(TEXT_MAT))
                except Exception as e:  # noqa: BLE001
                    log(f"  text material not set for {label}: {e}")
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
    "deck": (None, "M_Poysx_Deck", (0.58, 0.59, 0.60), 0.70, 0.0, 0.0),
    "deck_alt": (None, "M_Poysx_DeckAlt", (0.52, 0.53, 0.54), 0.70, 0.0, 0.0),
    "deck_dark": (None, "M_Poysx_DeckEdge", (0.10, 0.10, 0.11), 0.50, 0.60, 0.0),
    "steel": ("/Game/Bay/M_Bay_Steel", "M_Poysx_Steel", (0.35, 0.36, 0.37), 0.30, 0.85, 0.0),
    "white": ("/Game/Bay/M_Bay_BoatWhite", "M_Poysx_White", (0.86, 0.87, 0.88), 0.35, 0.0, 0.0),
    "glass": ("/Game/Bay/M_Bay_BoatGlass", "M_Poysx_Glass", (0.03, 0.05, 0.07), 0.05, 0.30, 0.0),
    "stone": ("/Game/Bay/MI_Bay_StoneWhite", "M_Poysx_Stone", (0.80, 0.80, 0.78), 0.35, 0.0, 0.0),
    "black": ("/Game/Materials/Exterior/M_Ext_Black", "M_Poysx_Black", (0.02, 0.02, 0.02), 0.40, 0.20, 0.0),
    "hull": ("/Game/Bay/M_Bay_ShipHull", "M_Poysx_Hull", (0.05, 0.06, 0.07), 0.40, 0.40, 0.0),
    "marble": (None, "M_Poysx_Marble", (0.88, 0.88, 0.86), 0.12, 0.0, 0.0),
    "granite": (None, "M_Poysx_Granite", (0.06, 0.06, 0.065), 0.22, 0.10, 0.0),
    "canvas": (None, "M_Poysx_Canvas", (0.84, 0.83, 0.78), 0.85, 0.0, 0.0),
    "cushion": (None, "M_Poysx_Cushion", (0.30, 0.42, 0.44), 0.90, 0.0, 0.0),
    "ice": (None, "M_Poysx_Ice", (0.82, 0.90, 0.94), 0.35, 0.0, 0.25),
    "shell": (None, "M_Poysx_Shell", (0.62, 0.60, 0.56), 0.45, 0.05, 0.0),
    "shell_in": (None, "M_Poysx_ShellIn", (0.90, 0.86, 0.76), 0.50, 0.0, 0.0),
    "lemon": (None, "M_Poysx_Lemon", (0.95, 0.82, 0.25), 0.55, 0.0, 0.0),
    "weed": (None, "M_Poysx_Seaweed", (0.10, 0.22, 0.12), 0.70, 0.0, 0.0),
    "lifered": (None, "M_Poysx_LifeRed", (0.70, 0.10, 0.08), 0.50, 0.0, 0.0),
    "leaf": (None, "M_Poysx_Leaf", (0.035, 0.07, 0.03), 0.60, 0.0, 0.0),
    "soil": (None, "M_Poysx_Soil", (0.030, 0.030, 0.030), 0.95, 0.0, 0.0),
    "bulb": (None, "M_Poysx_Bulb", (1.0, 0.76, 0.46), 0.40, 0.0, 10.0),
    "led": (None, "M_Poysx_LED", (1.0, 0.62, 0.30), 0.50, 0.0, 8.0),
    "sign": (None, "M_Poysx_Sign", (0.03, 0.10, 0.11), 0.35, 0.20, 0.10),
    "bottle": (None, "M_Poysx_Bottle", (0.05, 0.12, 0.09), 0.12, 0.0, 0.0),
    "sauce": (None, "M_Poysx_Sauce", (0.45, 0.08, 0.05), 0.30, 0.0, 0.0),
}


def make_mat(name, rgb, rough, metal, emit):
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        if not unreal.EditorAssetLibrary.does_directory_exist(ASSETS):
            unreal.EditorAssetLibrary.make_directory(ASSETS)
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


def load_kit():
    for key, path in KIT_PATHS.items():
        sm = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
        if sm is None:
            log(f"  note: {path} missing: {key} stays box-built")
        else:
            KIT[key] = sm
    log(f"real meshes: {len(KIT)} of {len(KIT_PATHS)} kit meshes loaded")


# ------------------------------------------------------------------ furniture
def bistro_chair(f, M, lx, ly, face):
    if "chair" in KIT:
        # SM_f9_side_chair: faces +x at yaw 0, pivot at the floor
        f.mesh("chair", KIT["chair"],
               slot_mats(KIT["chair"], {"grey": M["cushion"], "shell": M["cushion"],
                                        "black": M["black"], "fabric": M["cushion"], "leather": M["cushion"]}),
               lx, ly, 0.0, yaw=face)
        count("kit_chair")
        return
    g = f.sub(lx, ly, face)
    for sx in (-18.0, 18.0):
        for sy in (-19.0, 19.0):
            g.box("chair_leg", M["steel"], sx, sy, 22.0, 2.2, 2.2, 44.0)
    g.slab("chair_seat", M["cushion"], -21.0, 21.0, -21.0, 21.0, 44.0, 47.5)
    for sy in (-19.0, 19.0):
        g.rod("chair_back_frame", M["steel"], (-19.0, sy, 46.0), (-24.0, sy, 86.0), 2.2)
    g.box("chair_back", M["cushion"], -22.5, 0.0, 74.0, 2.0, 38.0, 20.0, pitch=7.0)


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


def bar_stool(f, M, lx, ly, face=0.0):
    """Stool facing local +x (toward the bar): the SM_f9_stool_back kit stool when it exists
    (its backrest sits on the -x side at yaw 0, pivot at the floor), else a pedestal stool."""
    if "stool" in KIT:
        f.mesh("stool", KIT["stool"],
               slot_mats(KIT["stool"], {"black": M["black"], "grey": M["cushion"], "leather": M["cushion"]}),
               lx, ly, 0.0, yaw=face)
        count("kit_stool")
        return
    g = f.sub(lx, ly, face)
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
    """A hollow steel planter with stone coping on all four sides, soil 8 cm below the rim,
    and a row of real SM_ext_shrub shrubs on the soil. Built along local +y; along="x"
    turns the sub-frame -90 so the length runs along the parent's x."""
    hw = length / 2.0
    g = f.sub(lx, ly, -90.0 if along == "x" else 0.0)
    for sx in (-18.0, 18.0):
        g.box("planter_wall", M["steel"], sx, 0.0, 28.0, 4.0, length, 56.0)
        g.box("planter_coping", M["stone"], sx, 0.0, 58.0, 7.0, length, 4.0)
    for sy in (-(hw - 2.0), hw - 2.0):
        g.box("planter_wall", M["steel"], 0.0, sy, 28.0, 32.0, 4.0, 56.0)
        g.box("planter_coping", M["stone"], 0.0, sy, 58.0, 29.0, 7.0, 4.0)
    g.slab("planter_soil", M["soil"], -16.0, 16.0, -hw + 4.0, hw + 4.0, 42.0, 48.0)
    seed = sum(ord(c) for c in tag)
    for i, fr in enumerate((-0.38, -0.19, 0.0, 0.19, 0.38)):
        dy = fr * length
        if "shrub" in KIT:
            g.mesh("shrub", KIT["shrub"], None, 0.0, dy, 48.0, yaw=float((seed * 37 + i * 83) % 360), s=0.42)
            count("kit_shrub")
        else:
            g.ell("leaf_shrub", M["leaf"], 0.0, dy, 66.0, 19.0, 19.0, 21.0, yaw=float((seed * 37 + i * 83) % 360))
    count("planters")


def bottle_row(f, M, z, pts, phase):
    """Bottles standing on a shelf at height z: the CEO kit bottles when they exist (pivot at
    the base), else a coloured lower body, shoulder and neck (nothing sealed inside)."""
    keys = ("bottle_wine", "bottle_gin", "bottle_champagne")
    for i, (lx, ly) in enumerate(pts):
        bk = keys[(i + phase) % 3]
        if bk in KIT:
            f.mesh("bottle", KIT[bk], None, lx, ly, z, yaw=float((i * 37 + phase * 91) % 360), s=0.85)
            count("kit_bottle")
        else:
            body = M["sauce"] if (i + phase) % 2 else M["bottle"]
            f.cyl("bottle_body", body, lx, ly, z, z + 16.0, 4.0)
            f.cyl("bottle_shoulder", M["bottle"], lx, ly, z + 16.0, z + 21.0, 2.6)
            f.cyl("bottle_neck", M["bottle"], lx, ly, z + 21.0, z + 29.0, 1.6)
            count("bottle")


def strand(b, M, f, a, c, top=250.0):
    ax, ay = f.w(*a)
    bx, by = f.w(*c)
    span = math.hypot(bx - ax, by - ay)
    sag = min(0.045 * span, 34.0)
    n = 12
    pts = []
    for j in range(n + 1):
        t = j / float(n)
        pts.append((ax + (bx - ax) * t, ay + (by - ay) * t, f.oz + top - sag * 4.0 * t * (1.0 - t)))
    for j in range(n):
        world_rod(b, "wire", M["black"], pts[j], pts[j + 1], 0.7)
        if 0 < j < n:
            x, y, z = pts[j]
            b.ell("bulb", M["bulb"], x, y, z - 5.0, 3.0, 3.0, 4.2)
            b.cyl("bulb_socket", M["black"], x, y, z - 2.0, z + 0.6, 1.2)
            count("string_bulbs")


# ------------------------------------------------------------------ deck kit
def deck_floor(f, M, lx0, lx1, ly0, ly1):
    """Substructure, planks and edge fascia, all topped at z 0 of the frame. Planks are ~20 cm
    boards in ~3 m butt-jointed lengths with staggered joints and two close grey tones; the
    row pitch is the span divided evenly so the last board ends flush at ly1."""
    f.slab("deck_slab", M["steel"], lx0 + 6.0, lx1 - 6.0, ly0 + 6.0, ly1 - 6.0, -20.0, -4.0)
    span_y = ly1 - ly0
    n = max(1, int(math.ceil(span_y / 21.5)))
    pitch = span_y / n
    w = pitch - 1.5
    made = 0
    for i in range(n):
        ly = ly0 + (i + 0.5) * pitch
        start = lx0 - (i % 3) * 110.0
        j = 0
        while start < lx1:
            s0, s1 = max(start, lx0), min(start + 300.0, lx1)
            if s1 - s0 >= 40.0:
                mat = M["deck_alt"] if (i + j) % 3 == 0 else M["deck"]
                f.box("deck_plank", mat, (s0 + s1) / 2.0, ly, -2.0, s1 - s0, w, 4.0)
                made += 1
            start += 302.0
            j += 1
    count("deck_planks", made)
    f.box("deck_fascia", M["deck_dark"], (lx0 + lx1) / 2.0, ly1 + 2.0, -12.0, lx1 - lx0 + 8.0, 4.0, 20.0)
    f.box("deck_fascia", M["deck_dark"], (lx0 + lx1) / 2.0, ly0 - 2.0, -12.0, lx1 - lx0 + 8.0, 4.0, 20.0)
    f.box("deck_fascia", M["deck_dark"], lx1 + 2.0, (ly0 + ly1) / 2.0, -12.0, 4.0, ly1 - ly0, 20.0)
    f.box("deck_fascia", M["deck_dark"], lx0 - 2.0, (ly0 + ly1) / 2.0, -12.0, 4.0, ly1 - ly0, 20.0)


def deck_piles(f, M, lx0, lx1, ly0, ly1, step=450.0):
    z1 = -20.0
    n = 0
    x = lx0 + 40.0
    while x <= lx1 - 30.0:
        for y in (ly0 + 40.0, ly1 - 40.0):
            f.cyl("stilt_pile", M["steel"], x, y, PILE_BOT - f.oz, z1, 18.0)
            f.cyl("stilt_cap", M["black"], x, y, z1 - 14.0, z1 - 6.0, 22.0)
            n += 1
        x += step
    y = ly0 + step
    while y < ly1 - 60.0:
        for x in (lx0 + 40.0, lx1 - 40.0):
            f.cyl("stilt_pile", M["steel"], x, y, PILE_BOT - f.oz, z1, 18.0)
            f.cyl("stilt_cap", M["black"], x, y, z1 - 14.0, z1 - 6.0, 22.0)
            n += 1
        y += step
    for y in (ly0 + 40.0, ly1 - 40.0):
        f.box("ring_beam", M["steel"], (lx0 + lx1) / 2.0, y, -28.0, lx1 - lx0 - 70.0, 10.0, 12.0)
    for x in (lx0 + 40.0, lx1 - 40.0):
        f.box("ring_beam", M["steel"], x, (ly0 + ly1) / 2.0, -28.0, 10.0, ly1 - ly0 - 100.0, 12.0)
    count("stilt_piles", n)


def rail_run(f, M, a, b, skip_start=False, skip_end=False):
    """One railing run: posts, a handrail, a bottom shoe on the deck, and glass panels butting
    the posts and seated in the shoe under the handrail."""
    ax, ay = a
    bx, by = b
    ln = math.hypot(bx - ax, by - ay)
    if ln < 40.0:
        return
    ang = math.degrees(math.atan2(by - ay, bx - ax))
    n = max(1, int(round(ln / 170.0)))
    for i in range(n + 1):
        if i == 0 and skip_start:
            continue
        if i == n and skip_end:
            continue
        t = i / float(n)
        f.box("rail_post", M["steel"], ax + (bx - ax) * t, ay + (by - ay) * t, 51.75, 5.0, 5.0, 103.5, yaw=ang)
    f.box("rail_top", M["steel"], (ax + bx) / 2.0, (ay + by) / 2.0, 106.0, ln - 6.5, 6.5, 5.0, yaw=ang)
    f.box("rail_shoe", M["steel"], (ax + bx) / 2.0, (ay + by) / 2.0, 5.0, ln - 6.5, 6.0, 10.0, yaw=ang)
    for i in range(n):
        t = (i + 0.5) / n
        f.box("glass_rail", M["glass"], ax + (bx - ax) * t, ay + (by - ay) * t, 56.75,
              ln / n - 5.0, 1.2, 93.5, yaw=ang)


def deck_rails(f, M, lx0, lx1, ly0, ly1, gaps=()):
    """Railings just inside the deck edge, with openings given as ((edge, lo, hi), ...)."""
    inset = 4.0
    edges = {
        "n": ((lx0 + inset, ly1 - inset), (lx1 - inset, ly1 - inset)),
        "s": ((lx0 + inset, ly0 + inset), (lx1 - inset, ly0 + inset)),
        "e": ((lx1 - inset, ly0 + inset), (lx1 - inset, ly1 - inset)),
        "w": ((lx0 + inset, ly0 + inset), (lx0 + inset, ly1 - inset)),
    }
    for edge, (a, b) in edges.items():
        cuts = sorted((lo, hi) for (e, lo, hi) in gaps if e == edge)
        if edge in ("n", "s"):
            span = (a[0], b[0])
            y = a[1]
            segs, cur = [], span[0]
            for lo, hi in cuts:
                if lo > cur:
                    segs.append((cur, lo))
                cur = max(cur, hi)
            if cur < span[1]:
                segs.append((cur, span[1]))
            for k, (s0, s1) in enumerate(segs):
                rail_run(f, M, (s0, y), (s1, y),
                         skip_end=(edge == "s" and k == len(segs) - 1))
        else:
            span = (a[1], b[1])
            x = a[0]
            segs, cur = [], span[0]
            for lo, hi in cuts:
                if lo > cur:
                    segs.append((cur, lo))
                cur = max(cur, hi)
            if cur < span[1]:
                segs.append((cur, span[1]))
            for k, (s0, s1) in enumerate(segs):
                rail_run(f, M, (x, s0), (x, s1),
                         skip_start=(edge == "w" and k == 0),
                         skip_end=(edge in ("e", "w") and k == len(segs) - 1))


def name_sign(f, M, lx, ly, face, words, tag, w=360.0):
    """Lit name sign facing local +x: posts behind, a steel backing plate showing as a rim
    round the dark panel, an LED strip under the lettering."""
    g = f.sub(lx, ly, yaw=face)
    g.box("sign_post", M["steel"], -3.0, -w / 2.0 + 18.0, 62.0, 8.0, 8.0, 124.0)
    g.box("sign_post", M["steel"], -3.0, w / 2.0 - 18.0, 62.0, 8.0, 8.0, 124.0)
    g.box("sign_trim", M["steel"], -0.5, 0.0, 148.0, 3.0, w + 6.0, 60.0)
    g.box("sign_panel", M["sign"], 2.0, 0.0, 148.0, 4.0, w, 56.0)
    g.box("sign_led", M["led"], 4.5, 0.0, 122.0, 1.0, w - 30.0, 1.6)
    g.text(f"{tag}_sign", words, 5.5, 0.0, 150.0, 0.0, 18.0, WARM_TEXT)
    g.box("sign_foot", M["stone"], 0.0, 0.0, 2.0, 34.0, w - 20.0, 4.0)
    count("name_signs")


def life_ring(f, M, lx, ly):
    """A life ring hung vertical on the rail: eight arc boxes alternating white and red
    round a circle in the local x-z plane, on two hangers from the rail top."""
    g = f.sub(lx, ly)
    for i in range(8):
        a = math.radians(i * 45.0)
        mat = M["lifered"] if i % 2 else M["white"]
        g.box("life_ring", mat, 30.0 * math.cos(a), 0.0, 140.0 + 30.0 * math.sin(a),
              16.0, 8.0, 16.0, pitch=math.degrees(math.atan2(math.cos(a), -math.sin(a))))
    for sx in (-18.0, 18.0):
        g.box("life_ring_hanger", M["steel"], sx, 0.0, 122.0, 3.0, 3.0, 28.0)
    count("life_rings")


# ------------------------------------------------------------------ the raw bar
def raw_bar(f, M, tag, bx=420.0):
    """Open-air raw bar: stone counter with marble top facing west (customers on -x), stools,
    ice rail on the counter, low back cabinet with shelves and bottles, menu board, and a
    canvas shade sail over the bar corner only."""
    # counter: front, top, nosing, reveal, foot rail, LED (customer side is west)
    f.box("bar_front", M["granite"], bx, 0.0, 59.5, 90.0, 720.0, 99.0)
    f.box("bar_top", M["marble"], bx, 0.0, 112.0, 120.0, 780.0, 6.0)
    f.box("bar_nosing", M["marble"], bx - 56.0, 0.0, 107.0, 8.0, 790.0, 4.0)
    for ly in range(-330, 331, 45):
        f.box("bar_reveal", M["steel"], bx - 46.0, float(ly), 58.0, 2.0, 3.0, 96.0)
    f.box("bar_footrail", M["steel"], bx - 47.0, 0.0, 26.0, 3.0, 700.0, 3.0)
    for ly in range(-300, 301, 150):
        f.box("bar_footrail_bracket", M["steel"], bx - 48.0, float(ly), 26.0, 7.0, 3.0, 3.0)
    f.box("bar_led", M["led"], bx - 45.7, 0.0, 104.0, 1.4, 700.0, 1.8)
    # ice rail sunk in the counter top: stainless tray, crushed ice, shells nestled in rows
    f.box("ice_tray", M["steel"], bx, 0.0, 113.0, 60.0, 660.0, 5.0)
    f.slab("ice_bed", M["ice"], bx - 28.0, bx + 28.0, -320.0, 320.0, 116.0, 120.0)
    for i, ly in enumerate(float(v) for v in range(-300, 301, 50)):
        for j, dx in enumerate((-14.0, 0.0, 14.0)):
            shell_cup(f, M, bx + dx, ly + (25.0 if (i + j) % 2 else 0.0), 121.0, yaw=float((i * 53 + j * 97) % 180))
    count("ice_rails")
    # stools at the front with a glass on the counter at each
    for i, ly in enumerate(float(v) for v in range(-300, 301, 120)):
        bar_stool(f, M, bx - 95.0, ly, face=0.0)
        glass_on(f, M, bx - 30.0, ly, 115.0, "wine" if i % 2 else "rocks", yaw=float(i * 53))
    # back cabinet: low body, top, shelf posts, two glass shelves, bottles, mirror
    f.box("back_bar", M["granite"], bx + 330.0, 0.0, 48.0, 110.0, 700.0, 84.0)
    f.box("back_top", M["marble"], bx + 330.0, 0.0, 93.0, 130.0, 720.0, 6.0)
    for ly in (-350.0, 350.0):
        f.box("back_shelf_post", M["steel"], bx + 330.0, ly, 132.5, 5.0, 5.0, 75.0)
    for z in (120.0, 150.0):
        f.slab("back_shelf", M["glass"], bx + 316.0, bx + 344.0, -350.0, 350.0, z, z + 3.0)
    f.box("mirror_back", M["glass"], bx + 345.0, 0.0, 130.0, 2.0, 660.0, 70.0)
    ys = [float(v) for v in range(-320, 321, 40)]
    bottle_row(f, M, 123.0, [(bx + 330.0, y) for y in ys], 1)
    bottle_row(f, M, 153.0, [(bx + 330.0, y) for y in ys], 2)
    # menu board on posts above the back cabinet
    for ly in (-300.0, 300.0):
        f.box("menu_post", M["steel"], bx + 330.0, ly, 195.0, 6.0, 6.0, 120.0)
    f.box("menu_board", M["sign"], bx + 330.0, 0.0, 270.0, 3.0, 560.0, 90.0)
    f.text(f"{tag}_menu", "OYSTERS  /  CLAMS  /  SHRIMP  /  CRAB", bx + 328.0, 0.0, 270.0, 180.0, 9.0, WHITE_TEXT)
    # shade sail over the bar corner only: four posts, flat canvas, edge trim
    for sx, sy in ((bx - 160.0, -430.0), (bx + 330.0, -430.0), (bx - 160.0, 430.0), (bx + 330.0, 430.0)):
        f.box("sail_post", M["steel"], sx, sy, 153.0, 9.0, 9.0, 306.0)
        f.box("sail_foot", M["steel"], sx, sy, 3.0, 26.0, 26.0, 6.0)
    f.box("sail_canopy", M["canvas"], bx + 130.0, 0.0, 306.0, 600.0, 880.0, 4.0)
    f.box("sail_trim", M["steel"], bx + 130.0, -440.0, 300.0, 600.0, 4.0, 6.0)
    f.box("sail_trim", M["steel"], bx + 130.0, 440.0, 300.0, 600.0, 4.0, 6.0)
    # pendant over the counter: kit pendant (pivot at the ceiling) or cord, shade and bulb
    for ly in (-230.0, 0.0, 230.0):
        if "pendant" in KIT:
            f.mesh("pendant", KIT["pendant"], None, bx, ly, 300.0)
            count("kit_pendant")
        else:
            f.rod("pendant_wire", M["black"], (bx, ly, 300.0), (bx, ly, 245.0), 1.2)
            f.ell("pendant_shade", M["steel"], bx, ly, 240.0, 13.0, 13.0, 5.0)
            f.ell("bulb_pendant", M["bulb"], bx, ly, 232.0, 5.0, 5.0, 4.0)
    LIGHT_Q.append((f"bar_{tag}",) + f.w(bx, 0.0) + (DECK + 250.0, 700.0, 1200.0))
    count("raw_bars")


def shell_cup(f, M, lx, ly, z, yaw=0.0):
    """One oyster on the ice: a cupped lower shell with a pearl inside, nothing sealed."""
    g = f.sub(lx, ly, yaw)
    g.ell("oyster_shell", M["shell"], 0.0, 0.0, z, 6.5, 4.5, 2.2)
    g.ell("oyster_meat", M["shell_in"], 0.5, 0.0, z + 1.6, 4.0, 2.8, 1.4)


def ice_table(f, M, lx, ly):
    """A separate crushed-ice display table: stainless tray on a stone base, ice bed, two rows
    of oysters, lemon wedges, seaweed tufts and sauce ramekins."""
    g = f.sub(lx, ly)
    g.slab("ice_base", M["stone"], -70.0, 70.0, -50.0, 50.0, 0.0, 78.0)
    g.box("ice_tray", M["steel"], 0.0, 0.0, 80.0, 150.0, 110.0, 8.0)
    g.slab("ice_display", M["ice"], -72.0, 72.0, -52.0, 52.0, 84.0, 90.0)
    for i, dx in enumerate(float(v) for v in range(-60, 61, 20)):
        shell_cup(f, M, lx + dx, ly - 22.0, 91.0, yaw=float((i * 61) % 180))
        shell_cup(f, M, lx + dx, ly + 22.0, 91.0, yaw=float((i * 61 + 90) % 180))
    for i, dx in enumerate((-48.0, 0.0, 48.0)):
        g.ell("lemon_wedge", M["lemon"], dx, -40.0, 93.0, 6.0, 4.0, 3.0, yaw=float(i * 40))
        g.ell("lemon_wedge", M["lemon"], dx + 12.0, 40.0, 93.0, 6.0, 4.0, 3.0, yaw=float(i * 40 + 70))
    for dx, dy in ((-60.0, 0.0), (60.0, -8.0), (24.0, 6.0)):
        g.ell("seaweed", M["weed"], dx, dy, 92.0, 9.0, 5.0, 2.5)
    for dx in (-36.0, 36.0):
        g.cyl("ramekin", M["white"], dx, 0.0, 90.0, 95.0, 7.0)
        g.cyl("ramekin_sauce", M["sauce"], dx, 0.0, 94.0, 95.5, 5.5)
    count("ice_tables")


def glass_on(f, M, lx, ly, z, kind="wine", yaw=0.0):
    """A CEO kit glass standing on a top at height z (only where the mesh exists)."""
    key = "glass_" + kind
    if key in KIT:
        f.mesh("glass", KIT[key], None, lx, ly, z, yaw=yaw)
        count("kit_glass")


# ------------------------------------------------------------------ the oyster deck
def build_oyster_deck(b, M, cx, cy, yaw, HL, HW, name, tag):
    """One oyster-bar deck: gangway west to the pier tip, planked deck, raw bar, ice table,
    bistro tables, planters, lanterns and strands, sign, rails, life ring, lights."""
    f = Frame(b, cx, cy, DECK, yaw)
    lx0, lx1, ly0, ly1 = -HL, HL, -HW, HW
    deck_floor(f, M, lx0, lx1, ly0, ly1)
    deck_piles(f, M, lx0, lx1, ly0, ly1)
    # gangway from the pier tip (30 cm overlap onto the pier deck, clear of its side
    # rails) to the deck's west edge; the pier axis runs along world +x, all sites yaw 0
    tip = PIER_TIP[tag]
    lx_tip = (tip - 30.0 - cx) * math.cos(math.radians(yaw))
    gangway(f, M, lx_tip, -HL)
    deck_rails(f, M, lx0, lx1, ly0, ly1, gaps=(("w", -150.0, 150.0),))
    # raw bar on the east half, stools facing it
    raw_bar(f, M, tag, bx=HL - 680.0 if HL > 900.0 else HL - 560.0)
    # ice display table mid-deck, clear of the walkway down the middle
    ice_table(f, M, -HL + 560.0, 0.0)
    # bistro tables on the west half, clear of the gangway landing and the sign corner
    table_set(f, M, -HL + 270.0, -(HW - 270.0), seats=2)
    table_set(f, M, -HL + 270.0, HW - 270.0, seats=2)
    if HL >= 1000.0:
        table_set(f, M, -140.0, 300.0, seats=4)
    # planters along the south edge (clear of the sail posts) and the east corners
    for lx in (-HL + 300.0, 0.0, HL - 300.0):
        planter_box(f, M, lx, -HW + 80.0, 240.0, f"{tag} south {lx:.0f}")
    planter_box(f, M, HL - 120.0, HW - 200.0, 200.0, f"{tag} east n")
    planter_box(f, M, HL - 120.0, -HW + 200.0, 200.0, f"{tag} east s")
    # lantern posts at the corners and festoon strands across
    for lx, ly in ((-HL + 80.0, -HW + 80.0), (HL - 80.0, -HW + 80.0),
                   (-HL + 80.0, HW - 80.0), (HL - 80.0, HW - 80.0)):
        lantern_post(f, M, lx, ly)
    strand(b, M, f, (-HL + 80.0, -HW + 80.0), (HL - 80.0, -HW + 80.0), top=230.0)
    strand(b, M, f, (-HL + 80.0, HW - 80.0), (HL - 80.0, HW - 80.0), top=230.0)
    strand(b, M, f, (-HL + 80.0, 0.0), (HL - 80.0, 0.0), top=245.0)
    # name sign in the south-west corner by the gangway, facing the guests (-x)
    name_sign(f, M, -HL + 150.0, -HW + 170.0, 180.0, name, tag, w=300.0)
    # life ring on the south rail, cleats and fenders on the east edge
    life_ring(f, M, 0.0, -HW + 4.0)
    for ly in (-HW + 120.0, HW - 120.0):
        f.box("cleat", M["steel"], HL - 30.0, ly, 2.5, 26.0, 6.0, 5.0)
    f.box("fender", M["hull"], HL + 6.0, 0.0, -60.0, 4.0, 300.0, 24.0)
    # warm lights: over the bar and over the tables
    px, py = f.w(HL - 680.0, 0.0)
    LIGHT_Q.append((f"dining_{tag}", px, py, DECK + 320.0, 900.0, 1700.0))
    px, py = f.w(-HL + 300.0, 0.0)
    LIGHT_Q.append((f"deck_{tag}", px, py, DECK + 300.0, 600.0, 1300.0))


def gangway(f, M, lx_tip, lx_edge):
    """The gangway plate from the pier tip overlap (lx_tip) to the deck's west edge
    (lx_edge), 300 wide on ly 0, with piles and low rails both sides."""
    x0, x1 = min(lx_tip, lx_edge), max(lx_tip, lx_edge)
    mid, ln = (x0 + x1) / 2.0, x1 - x0
    f.box("gangway_plate", M["deck"], mid, 0.0, -2.0, ln, 300.0, 5.0)
    f.box("gangway_nosing", M["deck_dark"], mid, -152.0, -4.0, ln, 4.0, 9.0)
    f.box("gangway_nosing", M["deck_dark"], mid, 152.0, -4.0, ln, 4.0, 9.0)
    # pile pairs every ~4.5 m so long fallback gangways don't span open water
    gx = x0 + 40.0
    while gx <= x1 - 30.0:
        for gy in (-130.0, 130.0):
            f.cyl("gangway_pile", M["steel"], gx, gy, PILE_BOT - f.oz, -5.0, 14.0)
        gx += 450.0
    for gy in (-146.0, 146.0):
        f.box("gangway_rail_top", M["steel"], mid, gy, 102.0, ln, 5.0, 5.0)
        f.box("gangway_rail_mid", M["steel"], mid, gy, 55.0, ln, 4.0, 4.0)
        n = max(1, int(ln / 170.0))
        for i in range(n + 1):
            f.box("gangway_rail_post", M["steel"], x0 + ln * i / n, gy, 51.0, 5.0, 5.0, 102.0)
    count("gangways")


PIER_TIP = {}  # tag -> pier tip x (world), set in main before building


# ------------------------------------------------------------------ site selection
def rects_overlap(a, b, pad=0.0):
    return not (a[1] + pad < b[0] or b[1] + pad < a[0] or a[3] + pad < b[2] or b[3] + pad < a[2])


# hard exclusion rectangles for the neighbouring jobs (belt and braces on top of Clearance):
# the marina berths, the port search water, and the six boats moored at the two piers
# (footprints from tower_city_bay.boats with a 400 cm margin).
EXCL = (
    ("city_marina", 6400.0, 17500.0, 5500.0, 11900.0),
    ("port_entry search", 12000.0, 22000.0, 14000.0, 30000.0),
    ("boat 7000,2000", 5950.0, 8050.0, 1425.0, 2575.0),
    ("boat 7900,1400", 7050.0, 8750.0, 880.0, 1920.0),
    ("boat 8800,2000", 7850.0, 9750.0, 1450.0, 2550.0),
    ("boat 7300,-4500", 6150.0, 8450.0, -5100.0, -3900.0),
    ("boat 8400,-3800", 7600.0, 9200.0, -4310.0, -3290.0),
    ("boat 9300,-4700", 8400.0, 10200.0, -5235.0, -4165.0),
)


def rect_pts(x, y, yaw, lx0, lx1, ly0, ly1):
    """Perimeter + centre sample points of the real (rotated) footprint, not its AABB."""
    r = math.radians(yaw)
    c, s = math.cos(r), math.sin(r)
    out = []
    for lx in (lx0, (lx0 + lx1) / 2.0, lx1):
        for ly in (ly0, (ly0 + ly1) / 2.0, ly1):
            out.append((x + c * lx - s * ly, y + s * lx + c * ly))
    return out


def over_water(x, y):
    r = WATER_A
    return r[0] <= x <= r[1] and r[2] <= y <= r[3]


def in_ship_lane(x, y):
    r = math.hypot(x, y)
    if r < SHIP_REFUSE_R:
        return False
    d = abs(math.degrees(math.atan2(y, x)) - SHIP_HEADING)
    d = min(d, 360.0 - d)
    return d <= SHIP_HALF + SHIP_FALLOFF + 10.0


def site_ok(clear, what, tip, cx, cy, yaw, HL, HW):
    # Two claimed boxes: the deck, and the gangway corridor from the pier tip overlap
    # (tip-30) to 60 cm inside the deck's west edge. The corridor is narrow (ly +-160)
    # and checked with a 5 cm margin so the pier's own side rails (ly +-195) and piles
    # (ly +-190) stay clear of the check; the thin pier deck itself never blocks.
    r = math.radians(yaw)
    c, s = math.cos(r), math.sin(r)
    dx, dy = tip - 30.0 - cx, 0.0
    lx_tip = dx * c + dy * s
    pts = rect_pts(cx, cy, yaw, min(lx_tip, -HL - 60.0), HL + 60.0, -HW - 60.0, HW + 60.0)
    x0 = min(p[0] for p in pts) - MARGIN
    x1 = max(p[0] for p in pts) + MARGIN
    y0 = min(p[1] for p in pts) - MARGIN
    y1 = max(p[1] for p in pts) + MARGIN
    rect = (x0, x1, y0, y1)
    for (px, py) in pts:
        if not over_water(px, py):
            log(f"skip {what} at ({cx:.0f},{cy:.0f}): not over bay water at ({px:.0f},{py:.0f})")
            return False
        why = RWK.rw_keepout_why(px, py)
        if why:
            log(f"skip {what} at ({cx:.0f},{cy:.0f}): River Walk keep-out "
                f"({'+'.join(why)}) at ({px:.0f},{py:.0f})")
            return False
        if in_ship_lane(px, py):
            log(f"skip {what} at ({cx:.0f},{cy:.0f}): ship channel at ({px:.0f},{py:.0f})")
            return False
        gz = clear.ground(px, py, WZ + 400.0)
        if gz is not None and gz > WZ + 60.0:
            log(f"skip {what} at ({cx:.0f},{cy:.0f}): ground {gz:.0f} stands above the water "
                f"at ({px:.0f},{py:.0f})")
            return False
    for name, ex0, ex1, ey0, ey1 in EXCL:
        if rects_overlap(rect, (ex0, ex1, ey0, ey1)):
            log(f"skip {what} at ({cx:.0f},{cy:.0f}): touches {name}")
            return False
    deck = rect_pts(cx, cy, yaw, -HL - 60.0, HL + 60.0, -HW - 60.0, HW + 60.0)
    d = (min(p[0] for p in deck) - MARGIN, max(p[0] for p in deck) + MARGIN,
         min(p[1] for p in deck) - MARGIN, max(p[1] for p in deck) + MARGIN)
    gang = rect_pts(cx, cy, yaw, min(lx_tip, -HL + 60.0), -HL + 60.0, -160.0, 160.0)
    g = (min(p[0] for p in gang), max(p[0] for p in gang),
         min(p[1] for p in gang), max(p[1] for p in gang))
    if not clear.is_clear(d[0], d[1], d[2], d[3], PILE_BOT, DECK + 700.0,
                           margin=MARGIN, what=f"{what} at ({cx:.0f},{cy:.0f}) yaw {yaw:.0f}"):
        return False
    if not clear.is_clear(g[0], g[1], g[2], g[3], PILE_BOT, DECK + 200.0,
                           margin=5.0, what=f"{what} gangway at ({cx:.0f},{cy:.0f}) yaw {yaw:.0f}"):
        return False
    clear.claim(d[0], d[1], d[2], d[3], PILE_BOT, DECK + 700.0)
    clear.claim(g[0], g[1], g[2], g[3], PILE_BOT, DECK + 200.0)
    return True


# deck centres to try per pier (x, y, yaw): preferred past the tip, then fallbacks
# stepping east along the pier axis (all share the pier's y so the gangway lands on it)
A_CANDS = (
    (12270.0, 1700.0, 0.0),
    (13600.0, 1700.0, 0.0),
    (14900.0, 1700.0, 0.0),
    (16200.0, 1700.0, 0.0),
)
B_CANDS = (
    (11300.0, -4300.0, 0.0),
    (12400.0, -4300.0, 0.0),
    (13500.0, -4300.0, 0.0),
    (14600.0, -4300.0, 0.0),
)


def clean_old():
    mine = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in mine:
        ea.destroy_actor(a)
    return len(mine)


def main():
    # materials and kit meshes load first: if anything fails to load or make, the run aborts
    # with the previous run's decks still standing
    M = build_materials()
    load_kit()
    n_old = clean_old()
    log(f"destroyed {n_old} {P}* actors (earlier run); nothing else touched")
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    b = Batch()
    built = []

    PIER_TIP["a"] = PIER1["tip"]
    for (cx, cy, yaw) in A_CANDS:
        if site_ok(clear, "oyster bar A (PEARL & TIDE)", PIER1["tip"], cx, cy, yaw, 1100.0, 600.0):
            gz = clear.ground(cx, cy, WZ + 400.0)
            log(f"deck A site ({cx:.0f},{cy:.0f}) yaw {yaw:.0f}: ground trace {gz} (water surface {WZ:.0f})")
            build_oyster_deck(b, M, cx, cy, yaw, 1100.0, 600.0, "PEARL & TIDE", "a")
            built.append("A")
            break
    if "A" not in built:
        log("oyster bar A not built: no candidate site was clear")
    PIER_TIP["b"] = PIER2["tip"]
    for (cx, cy, yaw) in B_CANDS:
        if site_ok(clear, "oyster bar B (BRINE & BOARD)", PIER2["tip"], cx, cy, yaw, 900.0, 550.0):
            gz = clear.ground(cx, cy, WZ + 400.0)
            log(f"deck B site ({cx:.0f},{cy:.0f}) yaw {yaw:.0f}: ground trace {gz} (water surface {WZ:.0f})")
            build_oyster_deck(b, M, cx, cy, yaw, 900.0, 550.0, "BRINE & BOARD", "b")
            built.append("B")
            break
    if "B" not in built:
        log("oyster bar B not built: no candidate site was clear")

    b.flush()
    spawn_texts()
    spawn_lights()
    log(f"built {len(built)} of 2 oyster bars: {', '.join(built) or 'none'}; skipped {2 - len(built)}")
    for k in sorted(STAT):
        log(f"stat {k}: {STAT[k]}")
    log("nothing hidden, nothing moved, nothing removed except the previous run's poysx_* actors")


try:
    _base = os.path.splitext(__file__)[0]
except NameError:
    _base = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),
                         "Scripts", "par_oyster_bars")

try:
    main()
except Exception:  # noqa: BLE001
    L.append("ERROR:\n" + traceback.format_exc())
    print("[poysx] ERROR\n" + traceback.format_exc())
    raise
finally:
    with open(_base + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
