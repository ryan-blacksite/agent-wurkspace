"""876. par_sunset_catamarans (prefix pscmx_, folder City/Paradise/CatamaranDocks).

Job (unreal/Jobs/SWARM.md table row 876, word for word): "Sunset catamaran docks: a dock
with moored party catamarans, a ticket kiosk and a waiting lounge | pscmx_ |
City/Paradise/CatamaranDocks | | open".

Governing section (SWARM.md, "Passes on 790-834 and paradise layer 9 (838-880, Dec 13)":
861-880 are add-only hangouts for every family, with the same rules as 739-758): own
prefix and folder, city_clear.Clearance before every piece, stand on clear.ground(x, y)
(on the water's surface for a floating job), skip and log where that finds nothing,
invented names, no people, no real brands, no browns on furniture, never Ryan's tower,
clear of every earlier job's pieces. Anything in the bay stays clear of every boat lane.
Every RULES.md pass holds. No final pass.

What it builds (ONE floating catamaran dock, checked whole and skipped + logged when no
clear spot is found): a floating pontoon pier in open bay water south of the marina with
a ticket kiosk, a covered waiting lounge, a lit name pylon, and three moored party
catamarans (twin lofted hulls, trampoline foredeck, mast with furled sail, canopy bar
with lit bottles, bench seating, festoon lights, nav lights). Deck top 45 cm over the
water (city_marina's floating level), steel mooring piles, rails with boarding gaps,
cleats, fenders, bollard lights, palm and shrub planters, a life-ring cabinet and warm
shadowless point lights (5 total).

Where: searched at run time over a fixed candidate list in open water south of the
marina core and west of the island clubs (each candidate must pass the River Walk
keep-out at its corners and centre, miss the port search water, the far-shore slabs,
the marina core, the island-club and party-barge exclusion rectangles, trace to open
water at nine points with the water planes ignored, and pass
city_clear.Clearance(own_prefix="pscmx_", allow_water=True) over its whole site box;
the first clear candidate wins and is claimed whole).

Safety: the ONLY actors ever destroyed are pscmx_* from an earlier run of this script.
Nothing existing is moved, hidden, re-materialled or deleted; nothing is hidden by this
job (its section lists no hide-not-delete actors). Every piece stands on the floating
deck or floats on the water. Materials are reused from the bay, boats-detail and
street-life kits on main (every path checked under unreal/Content/ on this branch and
re-checked at run time before anything is destroyed); new flat materials only in
/Game/City/Paradise/CatamaranDocks. No browns anywhere (ropes and soils are neutral
greys, cushions white/charcoal/navy, canvas navy). No people, no real brands. Signs are
lit panels with TextRender actors just in front of the panel face, facing out.

Builders reused under the pscmx_ prefix (copied, as the other paradise scripts do,
because those scripts run main() on import): Batch/Frame/ism_actor, the festoon
strands, the bar and its bottles, the bistro chairs and tables, the palm and shrub
planters from hang_marina.py (job 270) and par_boat_bars.py (job 649); the floating
pontoon deck/float/rub-strake look and 2 cm expansion gaps from city_marina.py
(job 29); the lofted-hull taxi boat with its console, benches, rails and nav lights
from par_water_taxis.py (job 394, including its photoreal-pass pitch fix); the
whole-site search, seabed trace and spot checks from par_water_taxis.py.

Run in the live editor (PC session only):  py "Scripts/par_sunset_catamarans.py"
Log: par_sunset_catamarans.txt next to this script. Never saves. Safe to re-run:
destroys every pscmx_* actor first, then rebuilds.
Units are cm, z is up. Water surface z -3750 (tower_city_bay.WZ), floating dock deck
top -3705. Frame: +lx east, +ly north, yaw 0.
Model: Muse Spark 1.3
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
import rw_keepout as RWK  # noqa: E402 -- import-safe, defines rw_keepout() only

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "pscmx_"
FOLDER = "City/Paradise/CatamaranDocks"
ASSETS = "/Game/City/Paradise/CatamaranDocks"
DOCK_NAME = "GOLDEN HOUR CATAMARANS"
BOAT_NAMES = ("SUNSET CHASER", "GOLDEN WAKE", "EMBER TIDE")
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

WZ = -3750.0                  # bay water surface (tower_city_bay.WZ)
DECK = WZ + 45.0              # floating pontoon deck top (city_marina)
MARGIN = 50.0                 # whole-site clearance margin, cm

# Candidate dock centres (world x, y), tried in order: open water south of the marina
# core, west of the island clubs, clear of the taxi stops and the beaches.
CANDIDATES = (
    (11000.0, -2000.0), (12500.0, -3000.0), (14000.0, -2000.0), (10500.0, -4000.0),
    (15500.0, -3500.0), (12000.0, -5000.0), (16500.0, -1500.0), (13500.0, -5000.0),
    (10000.0, -1000.0), (15000.0, -500.0),
)
# Whole-site box in dock-frame coordinates: piles at (+-1700, +-700), the three cats
# hang off the south face to ly -1300, the mastheads reach ~1050 over the deck.
SITE_LX0, SITE_LX1, SITE_LY0, SITE_LY1 = -1900.0, 1900.0, -1600.0, 800.0
SITE_Z0, SITE_Z1 = WZ - 250.0, DECK + 1100.0
PORT_EXCL = (9000.0, 25000.0, 11000.0, 33000.0)       # port_entry island search (job 61)
FAR_E = (22900.0, 41100.0, -11100.0, 13100.0)         # far-shore east slab + apron + margin
FAR_N = (-5100.0, 10100.0, 22900.0, 41100.0)          # far-shore north slab + apron + margin
MARINA_CORE = (6500.0, 17600.0, 5600.0, 12100.0)      # city_marina (job 29) footprint area
# Neighbouring water pieces (expanded past the built piece each protects).
ISLANDS = (                                            # par_island_clubs (job 371) preferred centres
    (15000.0, -5500.0, 1500.0), (20000.0, -1500.0, 1500.0), (21500.0, 3500.0, 1500.0),
)
BARGES = ((20500.0, 5500.0, 1200.0),)                 # par_party_barges (job 372) barge D
TAXIS = (                                              # par_water_taxis (job 394) bay stops
    (8600.0, 4600.0, 1600.0), (8200.0, -7600.0, 1600.0), (7800.0, 16000.0, 1600.0),
)

L = []
STAT = {}
TEXT_Q = []                 # (label, words, x, y, z, yaw, size, color)
LIGHT_Q = []                # (label, x, y, z, intensity, radius)
WORLD = None
WATER_IGNORE = []           # the bay's water planes: seabed traces look through them
EMISSIVE = set()            # materials with an emissive term: their pieces cast no shadow
NO_SHADOW_MATS = set()      # translucent glass/bottle shells: no shadows either


def log(msg):
    L.append(str(msg))
    print("[pscmx] " + str(msg))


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
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent)."""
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None and _m.get_base_material() is not None:
            mel.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.set_editor_property("cast_shadow", bool(shadow))
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("bulb", "wire", "led", "lens", "glow", "glass", "flame", "flower", "liquid",
             "nav", "bottle", "mirror")


class Batch:
    """Queues instances by (part, mesh, material); one ISM actor per queue at flush."""

    def __init__(self):
        self.q = {}
        self.warned = 0

    def _add(self, key, mesh, mat, t):
        mname = mat.get_name() if mat is not None else "-"
        self.q.setdefault((key, mesh, mname), (mesh, mat, []))[2].append(t)

    def box(self, key, mat, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if sx < 0.5 or sy < 0.5 or sz < 0.5:
            if self.warned < 20:
                log(f"WARNING: degenerate box {key} at ({x:.0f},{y:.0f},{z:.0f}) {sx:.1f}x{sy:.1f}x{sz:.1f}")
            self.warned += 1
            return
        self._add(key, CUBE, mat, xform(x, y, z, yaw, pitch, sx / 100.0, sy / 100.0, sz / 100.0, roll))

    def cyl(self, key, mat, x, y, z, h, r, yaw=0.0, pitch=0.0, roll=0.0):
        if h < 0.5 or r < 0.5:
            return
        self._add(key, CYL, mat, xform(x, y, z, yaw, pitch, r / 50.0, r / 50.0, h / 100.0, roll))

    def ell(self, key, mat, x, y, z, rx, ry, rz, yaw=0.0):
        if rx < 0.5 or ry < 0.5 or rz < 0.5:
            return
        self._add(key, SPHERE, mat, xform(x, y, z, yaw, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, key, mesh, mat, t):
        self._add(key, mesh, mat, t)

    def flush(self):
        names = {}
        n = 0
        for (key, _mesh, mname), (mesh, mat, ts) in self.q.items():
            names[key] = names.get(key, 0) + 1
            label = key if names[key] == 1 else f"{key}_{mname}"
            shadow = not (key.startswith(NO_SHADOW) or mat in EMISSIVE or mat in NO_SHADOW_MATS)
            ism_actor(label, mesh, mat, ts, shadow=shadow)
            n += len(ts)
        log(f"instanced {n} pieces in {len(self.q)} actors")
        count("instances", n)
        count("ism_actors", len(self.q))
        self.q = {}
        return n


class Frame:
    """A local frame: +x forward, +y to its left, z from oz; yaw is the heading."""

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
        self.b.cyl(key, mat, x, y, self.oz + (z0 + z1) / 2.0, abs(z1 - z0), r, self.yaw)

    def ell(self, key, mat, lx, ly, lz, rx, ry, rz, yaw=0.0):
        x, y = self.w(lx, ly)
        self.b.ell(key, mat, x, y, self.oz + lz, rx, ry, rz, self.yaw + yaw)

    def mesh(self, key, mesh, mat, lx, ly, lz, yaw=0.0, s=1.0, sy=None, sz=None, pitch=0.0):
        x, y = self.w(lx, ly)
        self.b.mesh(key, mesh, mat, xform(x, y, self.oz + lz, self.yaw + yaw, pitch, s, sy, sz))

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

    def tube(self, key, mat, a, b, r):
        """A round tube from local point a to b (each (lx, ly, lz)): rails and ropes read
        as real tube instead of square bars (par_water_taxis' pitch convention)."""
        dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 0.5 or r < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(math.hypot(dx, dy), dz))
        x, y = self.w((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0)
        self.b.cyl(key, mat, x, y, self.oz + (a[2] + b[2]) / 2.0, ln, r, self.yaw + yaw, pitch)

    def text(self, label, words, lx, ly, lz, normal_deg, size, color):
        x, y = self.w(lx, ly)
        TEXT_Q.append((label, words, x, y, self.oz + lz, self.yaw + normal_deg, size, color))

    def aabb(self, lx0, lx1, ly0, ly1):
        pts = [self.w(a, b) for a in (lx0, lx1) for b in (ly0, ly1)]
        return min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)


WHITE_TEXT = unreal.Color(r=244, g=246, b=250, a=255)
AMBER_TEXT = unreal.Color(r=255, g=190, b=110, a=255)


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
    "deck": ("/Game/Bay/MI_Bay_PaveLight", "M_Pscmx_Deck", (0.60, 0.61, 0.62), 0.60, 0.0, 0.0),
    "deck_alt": (None, "M_Pscmx_DeckAlt", (0.51, 0.52, 0.53), 0.65, 0.0, 0.0),
    "float_dark": (None, "M_Pscmx_FloatDark", (0.13, 0.14, 0.15), 0.65, 0.0, 0.0),
    "steel": ("/Game/Bay/M_Bay_Steel", "M_Pscmx_Steel", (0.50, 0.51, 0.52), 0.35, 0.9, 0.0),
    "stainless": ("/Game/Bay/BoatsDetail/M_Boatd_Stainless", "M_Pscmx_Stainless", (0.62, 0.63, 0.65), 0.25, 1.0, 0.0),
    "darkmetal": (None, "M_Pscmx_BlackMetal", (0.02, 0.02, 0.022), 0.40, 0.85, 0.0),
    "granite": ("/Game/City/Grid/MI_Grid_Granite", "M_Pscmx_BlackStone", (0.16, 0.16, 0.17), 0.35, 0.0, 0.0),
    "stone": (None, "M_Pscmx_PaleStone", (0.62, 0.61, 0.58), 0.62, 0.0, 0.0),
    "white": ("/Game/Bay/M_Bay_BoatWhite", "M_Pscmx_White", (0.84, 0.85, 0.86), 0.35, 0.0, 0.0),
    "navy": (None, "M_Pscmx_Navy", (0.03, 0.05, 0.12), 0.25, 0.0, 0.0),
    "composite": (None, "M_Pscmx_Composite", (0.36, 0.37, 0.38), 0.60, 0.0, 0.0),
    "glass_dark": ("/Game/Bay/MI_Bay_DarkGlass", "M_Pscmx_DarkGlass", (0.03, 0.05, 0.07), 0.08, 0.35, 0.0),
    "bulb": ("/Game/City/StreetLife/M_Lifex_BulbWarm", "M_Pscmx_Bulb", (1.0, 0.78, 0.5), 0.4, 0.0, 12.0),
    "led": (None, "M_Pscmx_WarmStrip", (1.0, 0.60, 0.28), 0.5, 0.0, 10.0),
    "lens": ("/Game/City/StreetLife/M_Lifex_UplightLens", "M_Pscmx_WarmDisc", (1.0, 0.85, 0.65), 0.5, 0.0, 14.0),
    "flame": (None, "M_Pscmx_Flame", (0.8, 0.4, 0.08), 0.15, 0.0, 3.0),
    "wire": ("/Game/City/StreetLife/M_Lifex_Wire", "M_Pscmx_Wire", (0.02, 0.02, 0.02), 0.5, 0.0, 0.0),
    "black": ("/Game/City/StreetLife/M_Lifex_Black", "M_Pscmx_Black", (0.012, 0.012, 0.013), 0.40, 0.0, 0.0),
    "planter": ("/Game/City/StreetLife/M_Lifex_PlanterStone", "M_Pscmx_PlanterStone", (0.55, 0.55, 0.53), 0.70, 0.0, 0.0),
    "soil": ("/Game/City/StreetLife/M_Lifex_Soil", "M_Pscmx_Soil", (0.025, 0.022, 0.02), 0.95, 0.0, 0.0),
    "leaf": ("/Game/City/StreetLife/M_Lifex_Leaf", "M_Pscmx_Leaf", (0.045, 0.08, 0.03), 0.6, 0.0, 0.0),
    "leaf2": ("/Game/City/StreetLife/MI_Lifex_Leaf_shrub_a", "M_Pscmx_Leaf2", (0.04, 0.09, 0.03), 0.6, 0.0, 0.0),
    "canvas_navy": ("/Game/City/StreetLife/M_Lifex_UmbNavy", "M_Pscmx_CanvasNavy", (0.03, 0.05, 0.10), 0.85, 0.0, 0.0),
    "canvas_cream": ("/Game/City/StreetLife/M_Lifex_UmbCream", "M_Pscmx_CanvasCream", (0.60, 0.57, 0.5), 0.85, 0.0, 0.0),
    "marble": (None, "M_Pscmx_MarbleWhite", (0.86, 0.86, 0.84), 0.14, 0.0, 0.0),
    "cushion_white": (None, "M_Pscmx_CushionWhite", (0.74, 0.73, 0.70), 0.90, 0.0, 0.0),
    "cushion_char": (None, "M_Pscmx_CushionCharcoal", (0.07, 0.072, 0.078), 0.85, 0.0, 0.0),
    "cushion_navy": (None, "M_Pscmx_CushionNavy", (0.05, 0.08, 0.14), 0.90, 0.0, 0.0),
    "rubber": (None, "M_Pscmx_Rubber", (0.020, 0.020, 0.022), 0.80, 0.0, 0.0),
    "rope": (None, "M_Pscmx_Rope", (0.58, 0.58, 0.56), 0.95, 0.0, 0.0),
    "liquid_amber": (None, "M_Pscmx_LiquidAmber", (0.85, 0.45, 0.10), 0.20, 0.0, 1.2),
    "liquid_green": (None, "M_Pscmx_LiquidGreen", (0.10, 0.35, 0.16), 0.20, 0.0, 1.2),
    "navred": (None, "M_Pscmx_NavRed", (0.90, 0.05, 0.03), 0.30, 0.0, 6.0),
    "navgreen": (None, "M_Pscmx_NavGreen", (0.05, 0.80, 0.20), 0.30, 0.0, 6.0),
    "gel_white": ("/Game/Bay/BoatsDetail/M_Boatd_GelWhite", "M_Pscmx_GelWhite", (0.86, 0.87, 0.87), 0.30, 0.0, 0.0),
    "gel_navy": ("/Game/Bay/BoatsDetail/M_Boatd_GelNavy", "M_Pscmx_GelNavy", (0.02, 0.05, 0.13), 0.25, 0.0, 0.0),
    "antifoul": ("/Game/Bay/BoatsDetail/M_Boatd_Antifoul", "M_Pscmx_Antifoul", (0.012, 0.016, 0.03), 0.6, 0.0, 0.0),
    "boat_glass": ("/Game/Bay/BoatsDetail/M_Boatd_Glass", "M_Pscmx_BoatGlass", (0.02, 0.035, 0.06), 0.05, 0.3, 0.0),
    "sign_panel": (None, "M_Pscmx_SignPanel", (0.03, 0.04, 0.06), 0.35, 0.2, 0.15),
}


def make_mat(name, rgb, rough, metal, emit, opacity=None):
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        log(f"  note: {name}: used_with_instanced_static_meshes not set ({e})")
    try:
        m.set_editor_property("two_sided", True)
    except Exception:  # noqa: BLE001
        pass
    if opacity is not None:
        m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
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
    if opacity is not None:
        o = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 450)
        o.set_editor_property("r", float(opacity))
        mel.connect_material_property(o, "", MP.MP_OPACITY)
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
        if emit:
            EMISSIVE.add(mat)
        M[key] = mat
    # translucent shells the flat spec cannot express: kiosk glass and bottle bodies.
    M["kiosk_glass"] = make_mat("M_Pscmx_KioskGlass", (0.35, 0.45, 0.48), 0.05, 0.0, 0.0, opacity=0.22)
    M["bottle_amber"] = make_mat("M_Pscmx_BottleAmber", (0.80, 0.42, 0.10), 0.15, 0.0, 0.25, opacity=0.38)
    M["bottle_green"] = make_mat("M_Pscmx_BottleGreen", (0.08, 0.32, 0.14), 0.15, 0.0, 0.20, opacity=0.38)
    NO_SHADOW_MATS.update([M["kiosk_glass"], M["bottle_amber"], M["bottle_green"]])
    made += 3
    log(f"materials: {reused} reused from the bay, boats-detail and street-life kits, {made} made in {ASSETS}")
    return M


MESH_PATHS = {
    "hull_bottom": "/Game/Bay/BoatsDetail/SM_Boatd_HullBottom",
    "hull_stripe": "/Game/Bay/BoatsDetail/SM_Boatd_HullStripe",
    "hull_top": "/Game/Bay/BoatsDetail/SM_Boatd_HullTopsides",
    "hull_deck": "/Game/Bay/BoatsDetail/SM_Boatd_HullDeck",
    "palm": "/Game/Exterior/Props/SM_ext_palm",
    "round_planter": "/Game/City/StreetLife/SM_Lifex_RoundPlanter",
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",
}


def load_meshes():
    G = {}
    for key, path in MESH_PATHS.items():
        if not unreal.EditorAssetLibrary.does_asset_exist(path):
            raise RuntimeError(f"mesh missing on main: {path} (needed by par_sunset_catamarans)")
        sm = unreal.load_asset(path)
        if sm is None:
            raise RuntimeError(f"mesh did not load: {path} (needed by par_sunset_catamarans)")
        G[key] = sm
    log(f"meshes: {len(G)} loaded from the bay boats, exterior and street-life kits")
    return G


# ------------------------------------------------------------------ site checks (par_water_taxis)
def rects_overlap(a, b):
    return a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]


def trace_floor(x, y):
    """Seabed z at x, y traced down from just above the water with the water planes ignored."""
    r = unreal.SystemLibrary.line_trace_single(
        WORLD, unreal.Vector(x, y, WZ + 60.0), unreal.Vector(x, y, -20000.0),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, WATER_IGNORE, unreal.DrawDebugTrace.NONE, True)
    h = CC.hit_of(r)
    if h is None:
        return None
    t = h.to_tuple()
    if not t[0]:
        return None
    return t[5].z


def open_water(x0, x1, y0, y1, margin=200.0):
    """True when the whole footprint is over the bay's water and no traced ground rises
    above the waterline inside it (par_water_taxis' check, reused)."""
    inside = any(x0 >= r[0] + margin and x1 <= r[1] - margin and y0 >= r[2] + margin and y1 <= r[3] - margin
                 for r in CC.WATER)
    if not inside:
        return False, "footprint reaches past the bay's water edge"
    for dx in (x0, (x0 + x1) / 2.0, x1):
        for dy in (y0, (y0 + y1) / 2.0, y1):
            z = trace_floor(dx, dy)
            if z is not None and z > WZ - 10.0:
                return False, f"dry ground at ({dx:.0f},{dy:.0f}) z {z:.0f}"
    return True, "open water"


def spot_ok(nx, ny, x0, x1, y0, y1):
    """River Walk keep-out, port search water, far-shore slabs, the marina core and the
    island / barge / taxi exclusion circles."""
    for dx in (x0, nx, x1):
        for dy in (y0, ny, y1):
            if RWK.rw_keepout(dx, dy):
                return False, f"inside the River Walk keep-out at ({dx:.0f},{dy:.0f})"
    box = (x0, x1, y0, y1)
    if rects_overlap(box, PORT_EXCL):
        return False, "inside the port search water (job 61)"
    if rects_overlap(box, FAR_E) or rects_overlap(box, FAR_N):
        return False, "inside the far-shore slab water"
    if rects_overlap(box, MARINA_CORE):
        return False, "inside the marina core (job 29)"
    for cx, cy, r in ISLANDS:
        if not (x1 < cx - r or x0 > cx + r or y1 < cy - r or y0 > cy + r):
            return False, f"inside an island-club exclusion (job 371) near ({cx:.0f},{cy:.0f})"
    for cx, cy, r in BARGES:
        if not (x1 < cx - r or x0 > cx + r or y1 < cy - r or y0 > cy + r):
            return False, f"inside a party-barge exclusion (job 372) near ({cx:.0f},{cy:.0f})"
    for cx, cy, r in TAXIS:
        if not (x1 < cx - r or x0 > cx + r or y1 < cy - r or y0 > cy + r):
            return False, f"inside a water-taxi stop exclusion (job 394) near ({cx:.0f},{cy:.0f})"
    return True, "clear of the keep-out, the port, the far shore, the marina and the neighbours"


# ------------------------------------------------------------------ furniture (hang_marina / par_boat_bars, under pscmx_)
def bistro_chair(f, M, lx, ly, face):
    """A black aluminium bistro chair with a woven seat and back; it faces `face`."""
    g = f.sub(lx, ly, face)
    for sx in (-18.0, 18.0):
        for sy in (-19.0, 19.0):
            g.box("chair_frame", M["darkmetal"], sx, sy, 22.0, 2.2, 2.2, 44.0)
    for sy in (-19.0, 19.0):
        g.rod("chair_frame", M["darkmetal"], (-18.0, sy, 15.0), (18.0, sy, 15.0), 1.6)
    for sx in (-18.0, 18.0):
        g.rod("chair_frame", M["darkmetal"], (sx, -19.0, 15.0), (sx, 19.0, 15.0), 1.6)
    g.slab("chair_seat", M["cushion_char"], -21.0, 21.0, -21.0, 21.0, 44.0, 47.5)
    for sy in (-19.0, 19.0):
        g.rod("chair_frame", M["darkmetal"], (-19.0, sy, 46.0), (-24.0, sy, 86.0), 2.2)
    g.box("chair_back", M["cushion_char"], -22.5, 0.0, 74.0, 2.0, 38.0, 20.0, pitch=7.0)
    g.box("chair_frame", M["darkmetal"], -24.0, 0.0, 86.0, 2.6, 41.0, 2.6)


def table_round(f, M, lx, ly, r=32.0):
    g = f.sub(lx, ly)
    g.cyl("table_top", M["marble"], 0.0, 0.0, 72.0, 75.0, r)
    g.cyl("table_nosing", M["marble"], 0.0, 0.0, 73.8, 74.4, r + 0.8)
    g.cyl("table_apron", M["darkmetal"], 0.0, 0.0, 64.0, 69.0, r * 0.52)
    g.cyl("table_frame", M["darkmetal"], 0.0, 0.0, 69.0, 72.0, r * 0.6)
    g.cyl("table_frame", M["darkmetal"], 0.0, 0.0, 2.0, 69.0, 3.2)
    g.box("table_foot", M["darkmetal"], 0.0, 0.0, 1.2, 56.0, 6.0, 2.4)
    g.box("table_foot", M["darkmetal"], 0.0, 0.0, 1.2, 6.0, 56.0, 2.4)


def lounge_chair(f, M, lx, ly, face, cushion):
    """A low outdoor lounge chair, feet on the frame's deck: frame, arms, deep cushions."""
    g = f.sub(lx, ly, face)
    for sx in (-33.0, 33.0):
        for sy in (-32.0, 32.0):
            g.box("lounge_frame", M["darkmetal"], sx, sy, 11.0, 5.0, 5.0, 22.0)
    g.slab("lounge_frame", M["darkmetal"], -36.0, 36.0, -35.0, 35.0, 18.0, 22.0)
    for s in (-1.0, 1.0):
        g.slab("lounge_frame", M["darkmetal"], -36.0, 36.0, s * 31.5, s * 38.0, 50.0, 56.0)
        for sx in (-33.0, 33.0):
            g.box("lounge_frame", M["darkmetal"], sx, s * 34.75, 36.0, 5.0, 5.0, 28.0)
    for s in (-1.0, 1.0):
        g.slab("lounge_frame", M["darkmetal"], -38.0, -34.0, s * 28.0, s * 34.0, 22.0, 72.0)
    g.slab("lounge_frame", M["darkmetal"], -38.0, -34.0, -28.0, 28.0, 22.0, 34.0)
    g.slab("lounge_cushion", M[cushion], -33.0, 34.0, -34.0, 34.0, 22.0, 38.0)
    g.box("lounge_cushion", M[cushion], -28.0, 0.0, 54.0, 12.0, 66.0, 34.0)


def side_table(f, M, lx, ly):
    g = f.sub(lx, ly)
    g.cyl("table_top", M["marble"], 0.0, 0.0, 44.0, 47.0, 26.0)
    g.cyl("table_nosing", M["marble"], 0.0, 0.0, 45.8, 46.4, 26.6)
    g.cyl("table_frame", M["darkmetal"], 0.0, 0.0, 2.0, 44.0, 2.8)
    g.cyl("table_frame", M["darkmetal"], 0.0, 0.0, 0.0, 2.0, 20.0)


def bar_stool(f, M, lx, ly):
    g = f.sub(lx, ly)
    g.cyl("stool_base", M["darkmetal"], 0.0, 0.0, 0.0, 2.5, 19.0)
    g.cyl("stool_stem", M["stainless"], 0.0, 0.0, 2.5, 62.0, 2.6)
    for k in range(12):                                     # a real foot ring: segments on spokes
        a = math.radians(k * 30.0)
        g.box("stool_footring", M["stainless"], 15.0 * math.cos(a), 15.0 * math.sin(a), 21.2, 7.8, 2.0, 2.2,
              yaw=k * 30.0 + 90.0)
    g.cyl("stool_seat", M["cushion_char"], 0.0, 0.0, 62.0, 67.0, 21.0)
    g.cyl("stool_seatrim", M["darkmetal"], 0.0, 0.0, 60.0, 62.4, 21.5)


def lantern(f, M, lx, ly, z):
    """A small hurricane lantern on a table: translucent glass, black base and cap, warm flame."""
    g = f.sub(lx, ly)
    g.cyl("lantern_base", M["black"], 0.0, 0.0, z, z + 1.5, 6.5)
    g.cyl("glass_lantern", M["kiosk_glass"], 0.0, 0.0, z + 1.5, z + 17.0, 5.5)
    g.cyl("flame_candle", M["flame"], 0.0, 0.0, z + 2.0, z + 8.0, 2.0)
    g.cyl("lantern_cap", M["black"], 0.0, 0.0, z + 17.0, z + 18.5, 5.0)


def bottle_row_y(f, M, lx, z, lys, phase):
    """Lit bottles along ly at a fixed lx (catamaran bar shelf)."""
    for i, ly in enumerate(lys):
        liq = "liquid_amber" if (i + phase) % 3 else "liquid_green"
        body = M["bottle_amber"] if liq.endswith("amber") else M["bottle_green"]
        f.cyl("bottle_body", body, lx, ly, z, z + 21.0, 4.4)
        f.cyl("liquid_fill", M[liq], lx, ly, z + 1.0, z + 15.0, 3.7)
        f.cyl("bottle_neck", body, lx, ly, z + 21.0, z + 29.0, 1.7)


def rail_run(f, M, a, b, skip_first=False, skip_last=False):
    """Posts every ~170 cm along a straight local run plus top and mid tubes.
    skip flags drop an end post a neighbouring run already placed (deck corners)."""
    ln = math.hypot(b[0] - a[0], b[1] - a[1])
    n = max(1, int(round(ln / 170.0)))
    for i in range(n + 1):
        if (i == 0 and skip_first) or (i == n and skip_last):
            continue
        t = i / float(n)
        lx, ly = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        f.box("rail_post", M["steel"], lx, ly, 52.0, 4.0, 4.0, 104.0)
        f.cyl("rail_base", M["steel"], lx, ly, 0.0, 2.0, 7.0)
    for hz, r in ((98.0, 1.6), (56.0, 1.3)):
        f.tube("rail", M["steel"], (a[0], a[1], hz), (b[0], b[1], hz), r)
    count("rail_runs")


def cleat_x(f, M, lx, ly):
    """A deck-edge mooring cleat, bar along lx: base plate, two horns, top bar."""
    f.slab("cleat_base", M["stainless"], lx - 13.0, lx + 13.0, ly - 6.0, ly + 6.0, 0.0, 2.4)
    for sx in (-8.0, 8.0):
        f.box("cleat_horn", M["stainless"], lx + sx, ly, 5.4, 6.0, 10.0, 6.0)
    f.box("cleat_bar", M["stainless"], lx, ly, 9.9, 22.0, 4.0, 3.0)
    count("cleats")


def bollard_light(f, M, lx, ly):
    """A 75 cm deck bollard light: dark body, warm band under its cap."""
    f.cyl("bollard_body", M["darkmetal"], lx, ly, 0.0, 62.0, 9.0)
    f.cyl("lens_band", M["lens"], lx, ly, 62.0, 70.0, 8.5)
    f.cyl("bollard_cap", M["darkmetal"], lx, ly, 70.0, 76.0, 10.5)


def festoon_post(f, M, lx, ly):
    f.cyl("festoon_base", M["darkmetal"], lx, ly, 0.0, 2.5, 12.0)
    f.cyl("festoon_post", M["black"], lx, ly, 2.5, 258.0, 2.3)
    f.ell("festoon_cap", M["black"], lx, ly, 260.0, 3.2, 3.2, 3.2)


def strand3(f, M, a, b):
    """One sagging festoon strand between two frame-local 3D points, bulbs along it."""
    span = math.sqrt(sum((b[i] - a[i]) ** 2 for i in range(3)))
    sag = min(0.045 * span, 55.0)
    n = max(8, int(span // 170))
    pts = []
    for j in range(n + 1):
        t = j / float(n)
        pts.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t,
                    a[2] + (b[2] - a[2]) * t - sag * 4.0 * t * (1.0 - t)))
    for j in range(n):
        f.tube("wire", M["wire"], pts[j], pts[j + 1], 0.6)
        if 0 < j < n:
            x, y, z = pts[j]
            f.ell("bulb", M["bulb"], x, y, z - 5.0, 3.0, 3.0, 4.2)
            f.cyl("bulb_socket", M["black"], x, y, z - 2.0, z + 0.6, 1.2)
            count("string_bulbs")
    count("string_strands")


def planter_lx(f, M, G, cx, cy, length):
    """A hollow stone planter 60 cm wide running along lx, with shrubs and flowers."""
    hw = length / 2.0
    f.box("planter_wall", M["planter"], cx, cy - 18.0, 28.0, length, 4.0, 56.0)
    f.box("planter_wall", M["planter"], cx, cy + 18.0, 28.0, length, 4.0, 56.0)
    f.box("planter_wall", M["planter"], cx - hw + 2.0, cy, 28.0, 4.0, 40.0, 56.0)
    f.box("planter_wall", M["planter"], cx + hw - 2.0, cy, 28.0, 4.0, 40.0, 56.0)
    f.slab("planter_soil", M["soil"], cx - hw + 4.0, cx + hw - 4.0, cy - 16.0, cy + 16.0, 42.0, 48.0)
    f.box("planter_coping", M["granite"], cx, cy - 18.0, 58.0, length + 4.0, 7.0, 4.0)
    f.box("planter_coping", M["granite"], cx, cy + 18.0, 58.0, length + 4.0, 7.0, 4.0)
    f.mesh("leaf_shrub", G["shrub"], M["leaf2"], cx - hw / 3.0, cy, 52.0, yaw=35.0, s=0.46, sz=0.34)
    f.mesh("leaf_shrub", G["shrub"], M["leaf2"], cx, cy, 52.0, yaw=155.0, s=0.46, sz=0.34)
    f.mesh("leaf_shrub", G["shrub"], M["leaf2"], cx + hw / 3.0, cy, 52.0, yaw=275.0, s=0.46, sz=0.34)
    count("planters")


def palm_planter(f, M, G, lx, ly, yaw):
    """A palm in the real round planter (street_life's lathe-turned mesh) with an uplight."""
    rs = 55.0 / 61.0
    f.mesh("round_planter", G["round_planter"], M["planter"], lx, ly, 0.0, s=rs)
    f.cyl("palm_soil", M["soil"], lx, ly, 45.0 * rs, 47.0, 49.0)
    f.mesh("palm", G["palm"], None, lx, ly, 46.0, yaw=yaw, s=0.68)
    f.cyl("uplight_body", M["black"], lx - 72.0, ly, 0.0, 2.0, 8.0)
    f.cyl("lens_uplight", M["lens"], lx - 72.0, ly, 2.0, 3.0, 5.5)
    count("palm_planters")


def life_cabinet(f, M, cx, cy):
    """A life-ring station against the west rail, facing east: hollow white cabinet on a
    post, glass front, red cross inside, pull handle on two mounts."""
    f.box("life_post", M["darkmetal"], cx, cy, 30.0, 14.0, 14.0, 60.0)
    f.box("life_back", M["white"], cx - 14.0, cy, 115.0, 8.0, 70.0, 110.0)
    f.box("life_top", M["white"], cx, cy, 167.0, 36.0, 70.0, 6.0)
    f.box("life_bottom", M["white"], cx, cy, 63.0, 36.0, 70.0, 6.0)
    for sy in (-32.0, 32.0):
        f.box("life_side", M["white"], cx, cy + sy, 115.0, 36.0, 6.0, 98.0)
    f.box("glass_life", M["kiosk_glass"], cx + 17.25, cy, 115.0, 1.5, 58.0, 86.0)
    f.box("life_cross", M["navred"], cx - 9.0, cy, 115.0, 2.0, 16.0, 62.0)
    f.box("life_cross", M["navred"], cx - 9.0, cy, 115.0, 2.0, 48.0, 16.0)
    f.cyl("life_handle", M["stainless"], cx + 21.0, cy + 25.0, 100.0, 130.0, 1.5)
    for hz in (105.0, 125.0):
        f.box("life_handle_mount", M["stainless"], cx + 20.0, cy + 25.0, hz, 4.0, 2.0, 3.0)


# ------------------------------------------------------------------ the floating dock
# Dock-frame layout (lx along the pier, ly across; deck top is f.oz = DECK):
# main deck 3000 x 900 with an open boarding edge on the south face; three party
# cats moor side-to along that edge at lx -1150, 0 and +1150.
CAT_LX = (-1150.0, 0.0, 1150.0)
CAT_LY = -1080.0


def build_dock(f, M, G):
    """Main deck, floats, rub strakes, LED edges, piles, rails, cleats, steps, lights."""
    segs = ((-1500.0, -502.0, 0), (-500.0, 498.0, 1), (500.0, 1500.0, 0))   # 2 cm expansion gaps
    for x0, x1, alt in segs:
        f.slab("deck", M["deck_alt"] if alt else M["deck"], x0, x1, -450.0, 450.0, -15.0, 0.0)
        f.slab("deck_float", M["float_dark"], x0 + 40.0, x1 - 40.0, -390.0, 390.0, -165.0, -15.0)
    for sy in (-1.0, 1.0):                                 # rub strake + lit edge line
        f.slab("rub_strake", M["rubber"], -1500.0, 1500.0, sy * 450.0, sy * 458.0, -55.0, -35.0)
        f.slab("led_edge", M["led"], -1500.0, 1500.0, sy * 450.0, sy * 454.0, -6.0, -3.0)
    for px, py in ((-1700.0, -700.0), (-1700.0, 700.0), (1700.0, -700.0), (1700.0, 700.0),
                   (-1800.0, -700.0), (1800.0, -700.0)):
        f.cyl("pile", M["darkmetal"], px, py, -230.0, 115.0, 16.0)
        f.cyl("pile_wet", M["rubber"], px, py, -60.0, 15.0, 16.8)
        f.cyl("pile_collar", M["darkmetal"], px, py, 103.0, 109.0, 18.5)
        f.cyl("pile_cap", M["darkmetal"], px, py, 109.0, 115.0, 19.0)
        f.ell("pile_cap_top", M["darkmetal"], px, py, 115.0, 19.0, 19.0, 4.0)
        count("piles")
    for bx, by in ((-1420.0, -300.0), (1420.0, -300.0), (-1420.0, 300.0), (1420.0, 300.0)):
        cleat_x(f, M, bx, by)                              # corner cleats for the pile lines
    for (px, py), (bx, by) in (((-1700.0, -700.0), (-1420.0, -300.0)),
                               ((1700.0, -700.0), (1420.0, -300.0)),
                               ((-1700.0, 700.0), (-1420.0, 300.0)),
                               ((1700.0, 700.0), (1420.0, 300.0)),
                               ((-1800.0, -700.0), (-1420.0, -300.0)),
                               ((1800.0, -700.0), (1420.0, -300.0))):
        f.tube("rope", M["rope"], (px, py, 106.0), (bx, by, 12.0), 1.3)
        count("mooring_lines")
    # railings: full north edge, full east/west edges, and short stubs at the south
    # corners only -- the south face stays open as the boarding edge for the cats.
    rail_run(f, M, (-1494.0, 444.0), (1494.0, 444.0))
    rail_run(f, M, (1494.0, -444.0), (1494.0, 444.0), skip_first=True, skip_last=True)
    rail_run(f, M, (-1494.0, -444.0), (-1494.0, 444.0), skip_first=True, skip_last=True)
    rail_run(f, M, (-1494.0, -444.0), (-1350.0, -444.0))
    rail_run(f, M, (1350.0, -444.0), (1494.0, -444.0))
    for tcx in CAT_LX:                                     # deck cleats for the cat mooring lines
        cleat_x(f, M, tcx - 330.0, -425.0)
        cleat_x(f, M, tcx + 330.0, -425.0)
        # boarding step and grab post at each berth (the cat's deck stands ~45 cm up)
        f.box("board_step", M["composite"], tcx, -460.0, 11.0, 140.0, 50.0, 22.0)
        f.box("board_nosing", M["darkmetal"], tcx, -438.0, 22.5, 140.0, 4.0, 2.0)
        f.cyl("board_grab", M["stainless"], tcx + 90.0, -440.0, 0.0, 95.0, 1.8)
    for lx, ly in ((-1350.0, 380.0), (1350.0, 380.0), (-1350.0, -380.0), (1350.0, -380.0)):
        bollard_light(f, M, lx, ly)
    life_cabinet(f, M, -1452.0, 250.0)
    planter_lx(f, M, G, 600.0, 380.0, 420.0)
    palm_planter(f, M, G, -1420.0, 330.0, 25.0)
    palm_planter(f, M, G, 1420.0, 330.0, 205.0)
    count("deck")


# ------------------------------------------------------------------ ticket kiosk (east end)
def build_kiosk(f, M):
    """A glazed ticket kiosk with a counter, a lit route board, a bench, a deep-overhang
    roof with a lit cove and a TICKETS blade on its west face."""
    f.slab("kiosk_plinth", M["stone"], 980.0, 1360.0, -330.0, 330.0, 0.0, 12.0)
    f.slab("kiosk_floor", M["composite"], 1000.0, 1340.0, -310.0, 310.0, 12.0, 13.0)
    # corner posts, sill and header bands
    for px, py in ((1000.0, -310.0), (1000.0, 310.0), (1340.0, -310.0), (1340.0, 310.0)):
        f.box("kiosk_post", M["darkmetal"], px, py, 166.0, 14.0, 14.0, 308.0)
    for sy in (-310.0, 310.0):
        f.box("kiosk_sill", M["darkmetal"], 1170.0, sy, 21.0, 344.0, 8.0, 18.0)
        f.box("kiosk_header", M["darkmetal"], 1170.0, sy, 311.0, 344.0, 8.0, 18.0)
    f.box("kiosk_header", M["darkmetal"], 1340.0, 0.0, 311.0, 8.0, 628.0, 18.0)
    f.box("kiosk_header", M["darkmetal"], 1000.0, 0.0, 311.0, 8.0, 628.0, 18.0)
    # glazing: full south/north/east faces, serving hatch on the west face
    for sy in (-310.0, 310.0):
        f.box("kiosk_post", M["darkmetal"], 1170.0, sy, 166.0, 14.0, 14.0, 308.0)
    for x0, x1 in ((1007.0, 1163.0), (1177.0, 1333.0)):
        for sy in (-310.0, 310.0):
            f.box("glass_kiosk", M["kiosk_glass"], (x0 + x1) / 2.0, sy, 166.0, x1 - x0, 2.0, 272.0)
    f.box("glass_kiosk", M["kiosk_glass"], 1340.0, 0.0, 166.0, 2.0, 608.0, 272.0)
    f.box("glass_kiosk", M["kiosk_glass"], 1000.0, -221.0, 166.0, 2.0, 172.0, 272.0)
    f.box("glass_kiosk", M["kiosk_glass"], 1000.0, 221.0, 166.0, 2.0, 172.0, 272.0)
    # serving counter through the west hatch with a marble top and a foot rail
    f.box("kiosk_counter", M["granite"], 990.0, 0.0, 53.0, 60.0, 250.0, 90.0)
    f.box("kiosk_counter_top", M["marble"], 990.0, 0.0, 100.0, 76.0, 266.0, 4.0)
    f.box("kiosk_led", M["led"], 959.2, 0.0, 92.0, 1.6, 250.0, 1.8)
    f.rod("kiosk_footrail", M["stainless"], (954.0, -110.0, 30.0), (954.0, 110.0, 30.0), 3.0)
    for ly in (-90.0, 90.0):
        f.box("kiosk_footbracket", M["darkmetal"], 957.0, ly, 30.0, 8.0, 2.0, 2.0)
    # route board inside on the east glass, readable through it at dusk
    f.box("kiosk_board", M["sign_panel"], 1332.0, 0.0, 200.0, 2.0, 300.0, 120.0)
    f.box("kiosk_board_led", M["led"], 1330.0, 0.0, 138.0, 1.0, 290.0, 1.6)
    f.text("kiosk_board", "SUNSET SAILS  5 6 7 8 PM", 1329.0, 0.0, 200.0, -90.0, 13.0, AMBER_TEXT)
    # roof slab with overhang, dark fascia, lit cove underneath, bench on the west face
    f.slab("kiosk_roof", M["white"], 920.0, 1420.0, -400.0, 400.0, 352.0, 376.0)
    f.slab("kiosk_fascia", M["darkmetal"], 920.0, 1420.0, -408.0, -400.0, 356.0, 372.0)
    f.slab("kiosk_fascia", M["darkmetal"], 920.0, 1420.0, 400.0, 408.0, 356.0, 372.0)
    f.slab("kiosk_fascia", M["darkmetal"], 1420.0, 1428.0, -400.0, 400.0, 356.0, 372.0)
    f.slab("kiosk_fascia", M["darkmetal"], 912.0, 920.0, -400.0, 400.0, 356.0, 372.0)
    f.box("led_cove", M["led"], 1170.0, -396.0, 350.0, 480.0, 4.0, 4.0)
    f.box("led_cove", M["led"], 1170.0, 396.0, 350.0, 480.0, 4.0, 4.0)
    # TICKETS blade on two arms, facing the arriving queue (west)
    for sy in (-60.0, 60.0):
        f.box("kiosk_blade_arm", M["darkmetal"], 955.0, sy, 290.0, 90.0, 4.0, 4.0)
    f.box("kiosk_blade", M["sign_panel"], 905.0, 0.0, 290.0, 6.0, 220.0, 56.0)
    f.box("kiosk_blade_led", M["led"], 905.0, 0.0, 260.0, 6.5, 210.0, 1.6)
    f.text("kiosk_tickets_w", "TICKETS", 901.0, 0.0, 290.0, -90.0, 16.0, WHITE_TEXT)
    f.text("kiosk_tickets_e", "TICKETS", 909.0, 0.0, 290.0, 90.0, 16.0, WHITE_TEXT)
    # queue bench and a lantern by the hatch
    g = f.sub(880.0, -120.0, 180.0)
    g.box("bench_base", M["darkmetal"], 0.0, 0.0, 19.0, 44.0, 180.0, 38.0)
    g.box("bench_cushion", M["cushion_navy"], 0.0, 0.0, 42.0, 46.0, 184.0, 8.0)
    lantern(f, M, 880.0, 60.0, 75.0)
    wx, wy = f.w(1170.0, 0.0)
    LIGHT_Q.append(("kiosk", wx, wy, DECK + 245.0, 450.0, 1500.0))
    count("kiosk")


# ------------------------------------------------------------------ waiting lounge (mid-deck north side)
def build_lounge(f, M):
    """A covered waiting canopy on six posts with facing benches, a low table, festoon
    strands, a planter and a lounge sign on the canopy beam."""
    for px in (-450.0, -150.0, 150.0):
        for py in (60.0, 360.0):
            f.box("lounge_post", M["stainless"], px, py, 140.0, 7.0, 7.0, 280.0)
            f.cyl("lounge_collar", M["darkmetal"], px, py, 0.0, 3.0, 9.0, )
    f.slab("lounge_roof", M["white"], -510.0, 210.0, 0.0, 420.0, 280.0, 292.0)
    f.box("lounge_fascia", M["navy"], -150.0, 6.0, 286.0, 720.0, 4.0, 14.0)
    f.box("lounge_fascia", M["navy"], -150.0, 414.0, 286.0, 720.0, 4.0, 14.0)
    f.box("lounge_fascia_w", M["navy"], -504.0, 210.0, 286.0, 4.0, 420.0, 14.0)
    f.box("lounge_fascia_e", M["navy"], 204.0, 210.0, 286.0, 4.0, 420.0, 14.0)
    f.box("lounge_led", M["led"], -150.0, 210.0, 278.0, 660.0, 1.6, 2.0)
    f.text("lounge_sign", "WAITING LOUNGE", -150.0, 3.0, 286.0, -90.0, 15.0, WHITE_TEXT)
    # two facing benches and a low table between them
    for py, face in ((120.0, 90.0), (300.0, -90.0)):
        g = f.sub(-150.0, py, face)
        g.box("bench_base", M["darkmetal"], 0.0, 0.0, 19.0, 160.0, 44.0, 38.0)
        g.box("bench_cushion", M["cushion_white"], 0.0, 0.0, 42.0, 164.0, 46.0, 8.0)
    g = f.sub(-150.0, 210.0)
    g.cyl("lounge_table_top", M["marble"], 0.0, 0.0, 30.0, 33.0, 45.0)
    g.cyl("lounge_table_base", M["darkmetal"], 0.0, 0.0, 0.0, 30.0, 8.0)
    lantern(f, M, -150.0, 210.0, 33.0)
    # festoon strands from the canopy corners to two posts on the south rail
    festoon_post(f, M, -1350.0, -380.0)
    festoon_post(f, M, 450.0, -380.0)
    strand3(f, M, (-450.0, 60.0, 278.0), (-1350.0, -380.0, 258.0))
    strand3(f, M, (150.0, 60.0, 278.0), (450.0, -380.0, 258.0))
    strand3(f, M, (-450.0, 60.0, 278.0), (150.0, 60.0, 278.0))
    wx, wy = f.w(-150.0, 210.0)
    LIGHT_Q.append(("lounge", wx, wy, DECK + 245.0, 450.0, 1500.0))
    count("lounge")


# ------------------------------------------------------------------ name pylon (west end)
def build_pylon(f, M):
    """A lit name pylon at the west end: two posts, a panel with the dock name and a
    line board, an LED line under the panel, uplights at its feet."""
    for sy in (-90.0, 90.0):
        f.box("pylon_post", M["darkmetal"], -1380.0, sy, 90.0, 10.0, 10.0, 180.0)
    f.box("pylon_panel", M["sign_panel"], -1380.0, 0.0, 200.0, 8.0, 420.0, 110.0)
    f.box("pylon_led", M["led"], -1380.0, 0.0, 143.0, 8.5, 410.0, 1.6)
    f.box("pylon_base", M["granite"], -1380.0, 0.0, 8.0, 60.0, 460.0, 16.0)
    f.text("pylon_name_w", DOCK_NAME, -1385.0, 0.0, 200.0, -90.0, 17.0, WHITE_TEXT)
    f.text("pylon_name_e", DOCK_NAME, -1375.0, 0.0, 200.0, 90.0, 17.0, WHITE_TEXT)
    for sy in (-150.0, 150.0):
        f.cyl("uplight_body", M["black"], -1380.0, sy, 0.0, 2.0, 8.0)
        f.cyl("lens_uplight", M["lens"], -1380.0, sy, 2.0, 3.0, 5.5)
    count("pylon")


# ------------------------------------------------------------------ party catamarans
CAT_L = 1050.0               # overall length
CAT_HULL_B = 130.0           # each hull's beam
CAT_HULL_OFF = 210.0         # each hull's centre off the boat centreline
CAT_BEAM = 560.0             # overall beam incl. the side decks


def hull_height(length):
    return min(260.0, max(90.0, 0.11 * length)) * 0.85


def to_world(x, y, yaw, lx, ly):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    return x + c * lx - s * ly, y + s * lx + c * ly


def build_catamaran(b, M, G, tag, name, bx, by, yaw):
    """One moored party catamaran: twin lofted hulls, a trampoline foredeck, a centre
    cockpit with a canopy bar, bench seating, a mast with a furled sail, bow rails,
    fenders, nav lights and a stern flag. Faces +lx (bow east, like the dock)."""
    Lcat, Hh = CAT_L, hull_height(CAT_L)
    z_keel = WZ - Hh * 20.0 / 100.0
    zd = z_keel + Hh                       # hull deck line at the level stern
    # twin lofted hulls (the bay kit's monohull meshes, narrowed: a cat hull is a
    # narrow monohull shape). Explicit 0.0 pitch keeps each hull level (the
    # pass_par_water_taxis fix: this script's xform takes pitch before scale).
    for side in (-1.0, 1.0):
        hx, hy = to_world(bx, by, yaw, -Lcat / 2.0, side * CAT_HULL_OFF)
        ht = xform(hx, hy, z_keel, yaw, 0.0, Lcat / 100.0, CAT_HULL_B / 33.0, Hh / 100.0)
        b.mesh("cat_hull_bottom", G["hull_bottom"], M["antifoul"], ht)
        b.mesh("cat_hull_stripe", G["hull_stripe"], M["gel_navy"], ht)
        b.mesh("cat_hull_top", G["hull_top"], M["gel_white"], ht)
        b.mesh("cat_hull_deck", G["hull_deck"], M["composite"], ht)

    g = Frame(b, bx, by, 0.0, yaw)         # boat local: lx from the stern, ly across, z absolute
    lx_at = lambda t: -Lcat / 2.0 + t * Lcat

    # cross beams and the main bridgedeck platform amidships
    for t in (0.30, 0.62):
        g.box("cat_beam", M["darkmetal"], lx_at(t), 0.0, zd + 18.0, 36.0, 2.0 * CAT_HULL_OFF + 120.0, 30.0)
    g.slab("cat_deck", M["composite"], lx_at(0.24), lx_at(0.68), -270.0, 270.0, zd, zd + 8.0)
    g.slab("cat_deck_nosing", M["darkmetal"], lx_at(0.24), lx_at(0.68), -276.0, -270.0, zd, zd + 9.0)
    g.slab("cat_deck_nosing", M["darkmetal"], lx_at(0.24), lx_at(0.68), 270.0, 276.0, zd, zd + 9.0)
    # trampoline foredeck: dark mesh panel in a stainless frame between the bows
    g.slab("cat_tramp", M["black"], lx_at(0.70), lx_at(0.96), -190.0, 190.0, zd + 2.0, zd + 5.0)
    for sy in (-190.0, 190.0):
        g.box("cat_tramp_rail", M["stainless"], lx_at(0.83), sy, zd + 8.0, 330.0, 5.0, 5.0)
    g.box("cat_tramp_rail", M["stainless"], lx_at(0.97), 0.0, zd + 8.0, 5.0, 385.0, 5.0)
    # bow rails on both hulls: stanchions plus top and mid tubes, closing at each bow
    for side in (-1.0, 1.0):
        feet = [(lx_at(t), side * (CAT_HULL_OFF + 40.0), zd + 6.0) for t in (0.70, 0.78, 0.86, 0.94)]
        for lx, ly, z in feet:
            g.cyl("cat_rail_post", M["stainless"], lx, ly, z - 1.0, z + 62.0, 1.4)
        feet.append((lx_at(1.0), side * CAT_HULL_OFF, zd + 10.0))
        for (lx0, ly0, z0), (lx1, ly1, z1) in zip(feet, feet[1:]):
            for h in (62.0, 32.0):
                g.tube("cat_rail", M["stainless"], (lx0, ly0, z0 + h), (lx1, ly1, z1 + h), 1.1)
    # stern rails across both transoms
    for side in (-1.0, 1.0):
        g.box("cat_sternrail", M["stainless"], lx_at(0.02), side * (CAT_HULL_OFF + 40.0), zd + 68.0, 4.0, 120.0, 4.0)
        for ly in (side * (CAT_HULL_OFF - 20.0), side * (CAT_HULL_OFF + 100.0)):
            g.cyl("cat_rail_post", M["stainless"], lx_at(0.02), ly, zd + 6.0, zd + 70.0, 1.4)
    # canopy bar amidships: four posts, a navy canvas roof, a lit underside strip
    zr = zd + 210.0
    for t in (0.30, 0.60):
        for sy in (-230.0, 230.0):
            g.box("cat_canopy_post", M["stainless"], lx_at(t), sy, (zd + zr) / 2.0, 5.0, 5.0, zr - zd)
    g.slab("cat_canopy", M["canvas_navy"], lx_at(0.27), lx_at(0.63), -250.0, 250.0, zr, zr + 8.0)
    g.box("cat_canopy_led", M["led"], lx_at(0.45), 0.0, zr - 1.5, 400.0, 1.6, 2.0)
    for k in range(6):                                     # rim bulbs under the canopy edge
        a = math.radians(k * 60.0)
        g.ell("bulb", M["bulb"], lx_at(0.45) + 190.0 * math.cos(a), 235.0 * math.sin(a),
              zr - 4.0, 3.0, 3.0, 4.2)
    # bar counter on the aft face of the cockpit with bottles, glasses and stools
    g.box("cat_bar", M["granite"], lx_at(0.24), 0.0, zd + 55.0, 56.0, 380.0, 96.0)
    g.box("cat_bar_top", M["marble"], lx_at(0.24), 0.0, zd + 104.0, 70.0, 396.0, 4.0)
    g.box("cat_bar_led", M["led"], lx_at(0.275), 0.0, zd + 96.0, 1.6, 380.0, 1.8)
    bottle_lys = [float(v) for v in range(-160, 161, 40)]
    g.slab("cat_bar_shelf", M["granite"], lx_at(0.20), lx_at(0.24), -190.0, 190.0, zd + 130.0, zd + 133.0)
    bottle_row_y(g, M, lx_at(0.22), zd + 133.0, bottle_lys, 1)
    for i in range(4):
        bar_stool(g, M, lx_at(0.155), -150.0 + i * 100.0)
    for i in range(3):
        g.cyl("cat_glassware", M["boat_glass"], lx_at(0.24) + 10.0, -80.0 + i * 80.0, zd + 106.0, zd + 114.0, 3.0)
    # lounge benches facing the bows on both sides of the cockpit
    for side in (-1.0, 1.0):
        gg = g.sub(lx_at(0.52), side * 150.0, 0.0 if side > 0 else 180.0)
        gg.box("cat_bench_base", M["darkmetal"], 0.0, 0.0, zd + 19.0, 120.0, 60.0, 38.0)
        gg.box("cat_bench_cushion", M["cushion_navy"], 0.0, 0.0, zd + 42.0, 124.0, 64.0, 8.0)
    # mast with a furled cream sail on its boom, sheets to the aft beam
    mx = lx_at(0.64)
    g.cyl("cat_mast", M["stainless"], mx, 0.0, zd, zd + 880.0, 5.5)
    g.cyl("cat_masthead", M["darkmetal"], mx, 0.0, zd + 880.0, zd + 892.0, 8.0)
    g.ell("bulb_masthead", M["bulb"], mx, 0.0, zd + 896.0, 4.0, 4.0, 5.0)
    g.box("cat_boom", M["darkmetal"], mx - 170.0, 0.0, zd + 250.0, 360.0, 7.0, 9.0)
    g.cyl("cat_sail_furled", M["canvas_cream"], mx - 170.0, 0.0, zd + 238.0, zd + 250.0, 13.0)
    for i in range(5):
        g.box("cat_sail_tie", M["rope"], mx - 320.0 + i * 80.0, 0.0, zd + 244.0, 4.0, 30.0, 4.0)
    g.tube("cat_sheet", M["rope"], (mx - 340.0, 0.0, zd + 246.0), (lx_at(0.30), 60.0, zd + 40.0), 1.2)
    g.tube("cat_sheet", M["rope"], (mx - 340.0, 0.0, zd + 246.0), (lx_at(0.30), -60.0, zd + 40.0), 1.2)
    # cleats, fenders on the dock side (+ly, toward the pier), nav lights, stern flag
    for t in (0.30, 0.62):
        for side in (-1.0, 1.0):
            g.box("cat_cleat", M["stainless"], lx_at(t), side * (CAT_HULL_OFF + 40.0), zd + 3.0, 26.0, 5.0, 5.0)
            g.box("cat_cleat_base", M["stainless"], lx_at(t), side * (CAT_HULL_OFF + 40.0), zd + 1.0, 8.0, 8.0, 3.0)
    for t in (0.35, 0.50, 0.65):
        g.cyl("cat_fender", M["white"], lx_at(t), CAT_HULL_OFF + 115.0, zd - 40.0, zd + 4.0, 11.0)
        g.cyl("cat_fender_line", M["darkmetal"], lx_at(t), CAT_HULL_OFF + 115.0, zd + 4.0, zd + 12.0, 1.2)
    g.box("nav_port", M["navred"], lx_at(0.60), CAT_HULL_OFF + 40.0, zd + 4.0, 6.0, 5.0, 4.0)
    g.box("nav_starboard", M["navgreen"], lx_at(0.60), -(CAT_HULL_OFF + 40.0), zd + 4.0, 6.0, 5.0, 4.0)
    g.cyl("flag_pole", M["stainless"], lx_at(0.03), 0.0, zd, zd + 110.0, 1.4)
    g.box("flag", M["navy"], lx_at(0.03) - 14.0, 0.0, zd + 96.0, 24.0, 1.0, 16.0)
    # stern name board facing aft, readable from the dock queue
    g.box("cat_nameboard", M["sign_panel"], lx_at(0.0) - 4.0, 0.0, zd + 60.0, 3.0, 300.0, 44.0)
    g.text(f"{tag}_stern", name, lx_at(0.0) - 6.5, 0.0, zd + 60.0, 180.0, 13.0, WHITE_TEXT)
    wx, wy = g.w(lx_at(0.45), 0.0)
    LIGHT_Q.append((f"deck_{tag}", wx, wy, zd + 245.0, 400.0, 1400.0))
    count("catamarans")


# ------------------------------------------------------------------ one dock site
def try_site(clear, M, G, out_batch, cx, cy):
    """Check one candidate centre whole, then queue the dock and its three cats into a
    scratch batch and merge it on success. True when built (queued + claimed)."""
    yaw = 0.0
    probe = Frame(out_batch, cx, cy, DECK, yaw)   # w()/aabb() only; queues nothing
    x0, x1, y0, y1 = probe.aabb(SITE_LX0, SITE_LX1, SITE_LY0, SITE_LY1)
    what = f"catamaran dock at ({cx:.0f},{cy:.0f})"
    if not clear.is_clear(x0, x1, y0, y1, SITE_Z0, SITE_Z1, margin=MARGIN, what=what):
        return False
    ok, why = spot_ok(cx, cy, x0, x1, y0, y1)
    if not ok:
        log(f"skip {what}: {why}")
        clear.rollback()
        return False
    ok, why = open_water(x0, x1, y0, y1)
    if not ok:
        log(f"skip {what}: {why}")
        clear.rollback()
        return False
    # every cat floats with its keels wet: all four hull corners (plus the fender
    # line at 325 cm off the centreline) must read open water.
    for tcx in CAT_LX:
        for lx, ly in ((tcx - CAT_L / 2.0, CAT_LY - 340.0), (tcx - CAT_L / 2.0, CAT_LY + 340.0),
                       (tcx + CAT_L / 2.0, CAT_LY - 340.0), (tcx + CAT_L / 2.0, CAT_LY + 340.0)):
            px, py = probe.w(lx, ly)
            z = trace_floor(px, py)
            if z is not None and z > WZ - 10.0:
                log(f"skip {what}: cat berth {tcx:.0f} not open water at ({px:.0f},{py:.0f}) z {z:.0f}")
                clear.rollback()
                return False
    # build into a scratch batch; merge only on success so a failure leaves no fragments
    local = Batch()
    n_text, n_light = len(TEXT_Q), len(LIGHT_Q)
    stat_snap = dict(STAT)
    try:
        f = Frame(local, cx, cy, DECK, yaw)
        build_dock(f, M, G)
        build_kiosk(f, M)
        build_lounge(f, M)
        build_pylon(f, M)
        for i, tcx in enumerate(CAT_LX):
            tag = f"cat{i + 1}"
            bx, by = probe.w(tcx, CAT_LY)
            build_catamaran(local, M, G, tag, BOAT_NAMES[i], bx, by, yaw)
            # mooring lines from the cat's dock-side cleats to the deck cleats
            for sx in (-330.0, 330.0):
                wx0, wy0 = probe.w(tcx + sx * 0.5, CAT_LY + 280.0)
                wx1, wy1 = probe.w(tcx + sx, -425.0)
                Frame(local, 0.0, 0.0, 0.0).tube(
                    "rope", M["rope"], (wx0, wy0, WZ + 90.0), (wx1, wy1, DECK + 12.0), 1.6)
                count("mooring_lines")
    except Exception:  # noqa: BLE001
        del TEXT_Q[n_text:]
        del LIGHT_Q[n_light:]
        STAT.clear()
        STAT.update(stat_snap)
        log(f"skip {what}: build failed, nothing queued:\n{traceback.format_exc()}")
        clear.rollback()
        return False
    for key, (mat, ts) in local.q.items():
        out_batch.q.setdefault(key, (mat, []))[1].extend(ts)
    clear.claim(x0, x1, y0, y1, SITE_Z0, SITE_Z1)
    log(f"{DOCK_NAME} dock built at ({cx:.0f},{cy:.0f}): pier, kiosk, lounge, pylon and "
        f"{len(CAT_LX)} party catamarans ({', '.join(BOAT_NAMES)})")
    return True


# ------------------------------------------------------------------ run
def clear_old():
    mine = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in mine:
        ea.destroy_actor(a)
    return len(mine)


def main():
    global WORLD, WATER_IGNORE
    WORLD = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    WATER_IGNORE = [a for a in ea.get_all_level_actors() if "water" in a.get_actor_label().lower()]
    log(f"water surfaces ignored by the seabed traces: {len(WATER_IGNORE)}")
    M = build_materials()
    G = load_meshes()
    n_old = clear_old()
    log(f"destroyed {n_old} {P}* actors (earlier run); nothing else touched")
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    B = Batch()
    made = False
    for cx, cy in CANDIDATES:
        if try_site(clear, M, G, B, cx, cy):
            made = True
            break
    if not made:
        log("SKIPPED whole job (no clear open-water site for the catamaran dock)")
    B.flush()
    spawn_texts()
    spawn_lights()
    log(f"made {'1 dock with 3 catamarans' if made else 'nothing'}; "
        f"clearance skipped {clear.skipped} spot(s)")
    for k in sorted(STAT):
        log(f"stat {k}: {STAT[k]}")


try:
    _base = os.path.splitext(__file__)[0]
except NameError:
    _base = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),
                         "Scripts", "par_sunset_catamarans")

try:
    main()
except Exception:  # noqa: BLE001
    L.append("ERROR:\n" + traceback.format_exc())
    print("[pscmx] ERROR\n" + traceback.format_exc())
    raise
finally:
    with open(_base + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
