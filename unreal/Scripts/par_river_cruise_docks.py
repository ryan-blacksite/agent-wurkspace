"""900. par_river_cruise_docks (prefix prcdx_, folder City/Paradise/RiverCruiseDocks).

Job (unreal/Jobs/SWARM.md table row 900, word for word): "River cruise docks on the
River Walk: small glass river boats moored at a dock with a ticket kiosk and benches".

Governing section (SWARM.md, "Passes on 835-876 and paradise layer 10 (881-917, Dec
13)": 898-917 are add-only hangouts for every family, with the same rules as
739-758): own prefix and folder, city_clear.Clearance before every piece, stand on
clear.ground(x, y), skip and log where that finds nothing, invented names, no people,
no real brands, no browns on furniture, never Ryan's tower, clear of every earlier
job's pieces. Anything in the bay stays clear of every boat lane. Every RULES.md pass
holds. No final pass.

What it builds (ONE river cruise dock on the River Walk loop, checked whole and
skipped + logged when no clear site is found): a floating pontoon pier hugging the
outer bank (centreline offset +640..+880, so the tour-boat lanes at +-400 stay open),
a near-level brow gangway up to the river-level walkway, two moored small glass
river boats (white hulls, full glasshouses with mullions, bench rows, helm, lit
roofs, nav lights, invented names), a glazed ticket kiosk ("TICKETS - RIVER
CRUISES", counter hatch, route board, blade sign, queue bench), two benches facing
the water with side tables and lanterns, hollow stone planters with shrubs, palms
in real round planters, a lit name pylon, festoon strands over the waiting area
and warm shadowless point lights (4 total). Deck top 90 cm over the lower-river
water (the jazz-barge floating level); walkway furniture stands on the walkway
at RW_WALK_Z.

Where: the River Walk loop outer bank (district_plan), swept round centre thetas
137, 317.5 and 48.5 (each +-7.5 deg in 2.5 deg steps); each candidate must keep
13.5 m of arc
from a bridge, 11.5 m from an outer stair and 24 m from the falls, trace walkway
ground at RW_WALK_Z under every walkway piece, trace open water under the pontoon
and every hull, stay inside RW_SITE, and pass city_clear.Clearance(own_prefix="prcdx_",
allow_water=True) over its whole site box (big River Walk boxes over 250 cm across
are tested by trace instead, the way rw_life.py does; everything else blocks). The
first clear candidate wins and is claimed whole.

Safety: the ONLY actors ever destroyed are prcdx_* from an earlier run. Nothing
existing is moved, hidden, re-materialled or deleted; nothing is hidden by this job
(its section lists no hide-not-delete actors). Every piece stands on the walkway, the
floating deck or the water. Materials are reused from the bay, boats-detail,
street-life, storefront and riverwalk-banks kits on main (every path checked under
unreal/Content/ on this branch and re-checked at run time before anything is
destroyed); new flat materials only in /Game/City/Paradise/RiverCruiseDocks. No
browns anywhere (ropes and soils are neutral greys, cushions white/charcoal/navy,
canvas navy). No people, no real brands. Signs are lit panels with TextRender actors
just in front of the panel face, facing out.

Builders reused under the prcdx_ prefix (copied, as the other paradise scripts do,
because those scripts run main() on import): Batch/Frame, ism_actor, the bench,
lantern, festoon strand, hollow planter and palm planter builders from
par_sunset_catamarans.py (job 876) and hang_marina.py (job 270); the floating
pontoon deck/float/rub-strake look and 2 cm expansion gaps from city_marina.py (job
29); the rounded-hull plan, rub rail, bench rows, helm, canopy LED edge and nav
lights from rw_life.py (job 58); ring maths and keep-out distances from
par_jazz_barges.py (job 793); the whole-site search pattern from
par_water_taxis.py (job 394).

Run in the live editor (PC session only):  py "Scripts/par_river_cruise_docks.py"
Log: par_river_cruise_docks.txt next to this script. Never saves. Safe to re-run:
destroys every prcdx_* actor first, then rebuilds.
Units are cm, z is up. Water surface WZ = RW_WATER_Z (-4360, district_plan);
walkway WALK = RW_WALK_Z (-4260). Frame: +lx along the walkway tangent, +ly toward
the channel (inward), yaw = outward-normal yaw + 90.
Model: Muse Spark 1.3 Contributor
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
import district_plan as DP  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "prcdx_"
FOLDER = "City/Paradise/RiverCruiseDocks"
ASSETS = "/Game/City/Paradise/RiverCruiseDocks"
DOCK_NAME = "RIVER CRUISE DOCKS"
BOAT_NAMES = ("RIVER PEARL", "GLASSWING")
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

WZ = DP.RW_WATER_Z          # lower river surface, -4360
WALK = DP.RW_WALK_Z         # river walkways, -4260
FLOOR_Z = DP.RW_FLOOR_Z     # channel bed, -4560
DECK = WZ + 90.0            # floating pontoon deck top (the jazz-barge level)
MARGIN = 50.0               # whole-site clearance margin, cm
SMALL = 250.0               # River Walk boxes larger than this are tested by trace
RW_OTHERS = ("rwr_", "rwb_", "rwl_", "rwi_", "rws_")

# Candidate dock centre thetas (outer bank). A 34 m three-boat dock fits nowhere
# between the stair/bridge keepouts, so this is a compact two-boat dock (25 m
# site, about +-8 deg): 137 sits mid-plot between the 115 and 160 stairs (the
# tour barge at 128 runs the inner bank, clear of an outer dock); 317.5 sits
# between the 300 and 335 stairs (barge 318 is inner-bank too); 48.5 threads
# between the outer-bank tour barge at 38 and the 65 stair. Each base is swept
# +-7.5 deg in 2.5 deg steps: the walkway may already hold rw_life furniture,
# so the first fully clear centre wins.
CANDIDATES = (137.0, 317.5, 48.5)
SWEEP = (0.0, 2.5, -2.5, 5.0, -5.0, 7.5, -7.5)
BOAT_DLX = 960.0            # boat centre spacing along the walkway
BOAT_HL, BOAT_HB = 400.0, 120.0   # boat half length / half beam (8.0 x 2.4 m)
PONTOON_HL = 1000.0         # pontoon half length (covers 2 boats + end margins)

L = []
STAT = {}
TEXT_Q = []                 # (label, words, x, y, z, yaw, size, color)
LIGHT_Q = []                # (label, x, y, z, intensity, radius)
WORLD = None
WATER_IGNORE = []           # the water surfaces: open-water traces look through them
EMISSIVE = set()            # materials with an emissive term: their pieces cast no shadow
NO_SHADOW_MATS = set()      # translucent glass shells: no shadows either


def log(msg):
    L.append(str(msg))
    print("[prcdx] " + str(msg))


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


NO_SHADOW = ("bulb", "wire", "led", "lens", "glass", "flame", "nav", "bottle", "mirror",
             "glow", "leaf", "flower", "liquid")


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
    """A local frame: +lx along the walkway, +ly toward the channel, z up from oz."""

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
    "pave": ("/Game/Bay/MI_Bay_PaveLight", "M_Prcdx_Pave", (0.60, 0.61, 0.62), 0.60, 0.0, 0.0),
    "pave_alt": (None, "M_Prcdx_PaveAlt", (0.51, 0.52, 0.53), 0.65, 0.0, 0.0),
    "walk": ("/Game/City/RiverWalk/Banks/M_RWB_Paving", "M_Prcdx_Walk", (0.58, 0.57, 0.55), 0.62, 0.0, 0.0),
    "limestone": ("/Game/City/RiverWalk/Banks/M_RWB_Limestone", "M_Prcdx_Limestone", (0.66, 0.64, 0.60), 0.60, 0.0, 0.0),
    "float_dark": (None, "M_Prcdx_FloatDark", (0.13, 0.14, 0.15), 0.65, 0.0, 0.0),
    "steel": ("/Game/Bay/M_Bay_Steel", "M_Prcdx_Steel", (0.50, 0.51, 0.52), 0.35, 0.9, 0.0),
    "stainless": ("/Game/Bay/BoatsDetail/M_Boatd_Stainless", "M_Prcdx_Stainless", (0.62, 0.63, 0.65), 0.25, 1.0, 0.0),
    "darkmetal": ("/Game/City/Storefronts/MI/MI_SF_BlackMetal", "M_Prcdx_BlackMetal", (0.02, 0.02, 0.022), 0.40, 0.85, 0.0),
    "granite": ("/Game/City/Grid/MI_Grid_Granite", "M_Prcdx_BlackStone", (0.16, 0.16, 0.17), 0.35, 0.0, 0.0),
    "glass": ("/Game/City/Storefronts/MI/MI_SF_Glass", "M_Prcdx_Glass", (0.03, 0.045, 0.06), 0.03, 0.4, 0.0),
    "boat_glass": ("/Game/Bay/BoatsDetail/M_Boatd_Glass", "M_Prcdx_BoatGlass", (0.02, 0.035, 0.06), 0.05, 0.3, 0.0),
    "white": ("/Game/Bay/BoatsDetail/M_Boatd_GelWhite", "M_Prcdx_White", (0.84, 0.85, 0.86), 0.35, 0.0, 0.0),
    "navy": ("/Game/Bay/BoatsDetail/M_Boatd_GelNavy", "M_Prcdx_Navy", (0.02, 0.05, 0.13), 0.25, 0.0, 0.0),
    "antifoul": ("/Game/Bay/BoatsDetail/M_Boatd_Antifoul", "M_Prcdx_Antifoul", (0.012, 0.016, 0.03), 0.6, 0.0, 0.0),
    "bulb": ("/Game/City/StreetLife/M_Lifex_BulbWarm", "M_Prcdx_Bulb", (1.0, 0.78, 0.5), 0.4, 0.0, 12.0),
    "led": (None, "M_Prcdx_WarmStrip", (1.0, 0.60, 0.28), 0.5, 0.0, 10.0),
    "lens": ("/Game/City/StreetLife/M_Lifex_UplightLens", "M_Prcdx_WarmDisc", (1.0, 0.85, 0.65), 0.5, 0.0, 14.0),
    "flame": (None, "M_Prcdx_Flame", (0.8, 0.4, 0.08), 0.15, 0.0, 3.0),
    "wire": ("/Game/City/StreetLife/M_Lifex_Wire", "M_Prcdx_Wire", (0.02, 0.02, 0.02), 0.5, 0.0, 0.0),
    "black": ("/Game/City/StreetLife/M_Lifex_Black", "M_Prcdx_Black", (0.012, 0.012, 0.013), 0.40, 0.0, 0.0),
    "planter": ("/Game/City/StreetLife/M_Lifex_PlanterStone", "M_Prcdx_PlanterStone", (0.55, 0.55, 0.53), 0.70, 0.0, 0.0),
    "soil": ("/Game/City/StreetLife/M_Lifex_Soil", "M_Prcdx_Soil", (0.025, 0.022, 0.02), 0.95, 0.0, 0.0),
    "leaf": ("/Game/City/StreetLife/M_Lifex_Leaf", "M_Prcdx_Leaf", (0.045, 0.08, 0.03), 0.6, 0.0, 0.0),
    "leaf2": ("/Game/City/StreetLife/MI_Lifex_Leaf_shrub_a", "M_Prcdx_Leaf2", (0.04, 0.09, 0.03), 0.6, 0.0, 0.0),
    "canvas_navy": ("/Game/City/StreetLife/M_Lifex_UmbNavy", "M_Prcdx_CanvasNavy", (0.03, 0.05, 0.10), 0.85, 0.0, 0.0),
    "marble": (None, "M_Prcdx_MarbleWhite", (0.86, 0.86, 0.84), 0.14, 0.0, 0.0),
    "cushion_white": (None, "M_Prcdx_CushionWhite", (0.74, 0.73, 0.70), 0.90, 0.0, 0.0),
    "cushion_char": (None, "M_Prcdx_CushionCharcoal", (0.07, 0.072, 0.078), 0.85, 0.0, 0.0),
    "cushion_navy": (None, "M_Prcdx_CushionNavy", (0.05, 0.08, 0.14), 0.90, 0.0, 0.0),
    "rubber": (None, "M_Prcdx_Rubber", (0.020, 0.020, 0.022), 0.80, 0.0, 0.0),
    "rope": (None, "M_Prcdx_Rope", (0.58, 0.58, 0.56), 0.95, 0.0, 0.0),
    "navred": (None, "M_Prcdx_NavRed", (0.90, 0.05, 0.03), 0.30, 0.0, 6.0),
    "navgreen": (None, "M_Prcdx_NavGreen", (0.05, 0.80, 0.20), 0.30, 0.0, 6.0),
    "screen": (None, "M_Prcdx_HelmScreen", (0.10, 0.22, 0.35), 0.20, 0.0, 1.5),
    "sign_panel": (None, "M_Prcdx_SignPanel", (0.03, 0.04, 0.06), 0.35, 0.2, 0.15),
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
    # translucent shell the flat spec cannot express: the kiosk glazing.
    M["kiosk_glass"] = make_mat("M_Prcdx_KioskGlass", (0.35, 0.45, 0.48), 0.05, 0.0, 0.0, opacity=0.22)
    NO_SHADOW_MATS.add(M["kiosk_glass"])
    made += 1
    log(f"materials: {reused} reused from the bay, boats-detail, street-life, storefront and banks kits, {made} made in {ASSETS}")
    return M


MESH_PATHS = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",
    "round_planter": "/Game/City/StreetLife/SM_Lifex_RoundPlanter",
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",
}


def load_meshes():
    G = {}
    for key, path in MESH_PATHS.items():
        if not unreal.EditorAssetLibrary.does_asset_exist(path):
            raise RuntimeError(f"mesh missing on main: {path} (needed by par_river_cruise_docks)")
        sm = unreal.load_asset(path)
        if sm is None:
            raise RuntimeError(f"mesh did not load: {path} (needed by par_river_cruise_docks)")
        G[key] = sm
    log(f"meshes: {len(G)} loaded from the exterior and street-life kits")
    return G


# ------------------------------------------------------------------ site checks
def angdiff(a, b):
    return (a - b + 180.0) % 360.0 - 180.0


def cm_per_deg(th, off):
    a, b = DP.ring(off)
    t = math.radians(th)
    return math.hypot(a * math.sin(t), b * math.cos(t)) * math.pi / 180.0


def arc_keepout_ok(c):
    """13.5 m of arc from a bridge centre, 11.5 m from an outer stair, 24 m from
    the falls, sampled across the whole site extent (c +- 10 deg)."""
    stairs = DP.STAIRS_OUTER
    for i in range(-9, 10):
        th = (c + i) % 360.0
        step = cm_per_deg(th, 650.0)
        for b in DP.BRIDGES:
            if abs(angdiff(th, b)) * step < 1350.0:
                return False, f"theta {th:.0f} inside the bridge keep at {b:.0f}"
        for s in stairs:
            if abs(angdiff(th, s)) * step < 1150.0:
                return False, f"theta {th:.0f} inside the stair keep at {s:.0f}"
        if abs(angdiff(th, 90.0)) * step < 2400.0:
            return False, f"theta {th:.0f} inside the falls keep"
    return True, "clear of bridges, stairs and the falls"


def blockers(clear, box, margin):
    """Labels of the obstacle boxes that count against box: big River Walk boxes
    (over SMALL across) are left to the traces; everything else blocks by its box
    (rw_life.py's convention)."""
    out = []
    for i in clear._hits(box, margin):
        b, lb = clear.boxes[i]
        if b is None:
            continue
        if lb.startswith(RW_OTHERS) and max(b[1] - b[0], b[3] - b[2]) > SMALL:
            continue
        out.append(lb)
    return out


def trace_down(x, y, z_top, z_bot):
    """First hit tracing down, looking through the water surfaces and HLOD."""
    ignore = list(WATER_IGNORE)
    for _ in range(10):
        r = unreal.SystemLibrary.line_trace_single(
            WORLD, unreal.Vector(x, y, z_top), unreal.Vector(x, y, z_bot),
            unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore,
            unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return None
        t = h.to_tuple()
        if not t[0]:
            return None
        a = t[9] if len(t) > 9 else None
        if a is not None and ("HLOD" in a.get_actor_label()
                              or a.get_class().get_name().startswith("WorldPartitionHLOD")):
            ignore.append(a)
            continue
        pt = t[5]
        return pt.z, a.get_actor_label() if a is not None else ""
    return None


def in_site(x, y):
    s = DP.RW_SITE
    return s[0] <= x <= s[1] and s[2] <= y <= s[3]


# ------------------------------------------------------------------ furniture
def side_table(f, M, lx, ly):
    """A low round marble side table on a dark pedestal, for the bench lanterns."""
    g = f.sub(lx, ly)
    g.cyl("table_top", M["marble"], 0.0, 0.0, 44.0, 47.0, 26.0)
    g.cyl("table_nosing", M["marble"], 0.0, 0.0, 45.8, 46.8, 26.6)
    g.cyl("table_frame", M["darkmetal"], 0.0, 0.0, 2.0, 44.0, 2.8)
    g.cyl("table_frame", M["darkmetal"], 0.0, 0.0, 0.0, 2.0, 20.0)


def bench(f, M, lx, ly, face):
    """A honed stone bench with a charcoal cushion, facing `face` (frame degrees)."""
    g = f.sub(lx, ly, face)
    g.slab("bench_base", M["limestone"], -90.0, 90.0, -24.0, 24.0, 0.0, 38.0)
    g.box("bench_plinth", M["limestone"], -78.0, 0.0, 0.0, 24.0, 40.0, 40.0)
    g.box("bench_plinth", M["limestone"], 78.0, 0.0, 0.0, 24.0, 40.0, 40.0)
    g.slab("bench_cushion", M["cushion_char"], -88.0, 88.0, -22.0, 22.0, 38.0, 46.0)
    g.box("bench_back", M["limestone"], -88.0, 0.0, 66.0, 176.0, 10.0, 44.0, pitch=-6.0)
    g.box("bench_back_cap", M["granite"], -88.0, 0.0, 89.0, 180.0, 12.0, 3.0)
    count("benches")


def lantern(f, M, lx, ly, z):
    """A small hurricane lantern on a table or bench: glass, black base and cap, flame."""
    g = f.sub(lx, ly)
    g.cyl("lantern_base", M["black"], 0.0, 0.0, z, z + 1.5, 6.5)
    g.cyl("glass_lantern", M["kiosk_glass"], 0.0, 0.0, z + 1.5, z + 17.0, 5.5)
    g.cyl("flame_candle", M["flame"], 0.0, 0.0, z + 2.0, z + 8.0, 2.0)
    g.cyl("lantern_cap", M["black"], 0.0, 0.0, z + 17.0, z + 18.5, 5.0)


def planter_box(f, M, G, cx, cy, length):
    """A hollow stone planter running along lx, with visible soil and shrubs."""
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
    """A palm in the real round street-life planter with an uplight lens."""
    rs = 55.0 / 61.0
    f.mesh("round_planter", G["round_planter"], M["planter"], lx, ly, 0.0, s=rs)
    f.cyl("palm_soil", M["soil"], lx, ly, 45.0 * rs, 47.0, 49.0)
    f.mesh("palm", G["palm"], None, lx, ly, 46.0, yaw=yaw, s=0.68)
    f.cyl("uplight_body", M["black"], lx - 72.0, ly, 0.0, 2.0, 8.0)
    f.cyl("lens_uplight", M["lens"], lx - 72.0, ly, 2.0, 3.0, 5.5)
    count("palm_planters")


def cleat_x(f, M, lx, ly):
    """A deck-edge mooring cleat, bar along lx: base plate, two horns, top bar."""
    f.slab("cleat_base", M["stainless"], lx - 13.0, lx + 13.0, ly - 6.0, ly + 6.0, 0.0, 2.4)
    for sx in (-8.0, 8.0):
        f.box("cleat_horn", M["stainless"], lx + sx, ly, 5.4, 6.0, 10.0, 6.0)
    f.box("cleat_bar", M["stainless"], lx, ly, 9.9, 22.0, 4.0, 3.0)
    count("cleats")


def bollard_light(f, M, lx, ly):
    """A 76 cm deck bollard light: dark body, warm band under its cap."""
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


def rail_run(f, M, a, b, skip_first=False, skip_last=False):
    """Posts every ~170 cm along a straight local run plus top and mid tubes."""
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


def life_cabinet(f, M, cx, cy):
    """A life-ring station on the deck: hollow white cabinet on a post with a
    glass front facing along the deck, a red cross inside and a pull handle."""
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


# ------------------------------------------------------------------ the floating pontoon
def build_pontoon(f, M):
    """Main deck, floats, rub strakes, LED edges, piles, rails with boarding gaps,
    cleats, bollard lights and a life-ring cabinet. Deck top is f.oz = DECK."""
    segs = ((-PONTOON_HL, -502.0, 0), (-500.0, 498.0, 1), (500.0, PONTOON_HL, 0))  # 2 cm expansion gaps
    for x0, x1, alt in segs:
        f.slab("deck", M["pave_alt"] if alt else M["pave"], x0, x1, -120.0, 120.0, -15.0, 0.0)
        f.slab("deck_float", M["float_dark"], x0 + 40.0, x1 - 40.0, -100.0, 100.0, -165.0, -15.0)
    for sy in (-1.0, 1.0):                                 # rub strake + lit edge line
        f.slab("rub_strake", M["rubber"], -PONTOON_HL, PONTOON_HL, sy * 120.0, sy * 128.0, -55.0, -35.0)
        f.slab("led_edge", M["led"], -PONTOON_HL, PONTOON_HL, sy * 120.0, sy * 124.0, -6.0, -3.0)
    for px, py in ((-PONTOON_HL - 100.0, -180.0), (-PONTOON_HL - 100.0, 180.0),
                   (PONTOON_HL + 100.0, -180.0), (PONTOON_HL + 100.0, 180.0),
                   (-480.0, -190.0), (-480.0, 190.0),
                   (480.0, -190.0), (480.0, 190.0)):
        f.cyl("pile", M["darkmetal"], px, py, -320.0, 115.0, 16.0)
        f.cyl("pile_wet", M["rubber"], px, py, -60.0, 15.0, 16.8)
        f.cyl("pile_collar", M["darkmetal"], px, py, 103.0, 109.0, 18.5)
        f.cyl("pile_cap", M["darkmetal"], px, py, 109.0, 115.0, 19.0)
        f.ell("pile_cap_top", M["darkmetal"], px, py, 115.0, 19.0, 19.0, 4.0)
        count("piles")
    # railings: full walkway-side edge with a landing gap at the gangway (lx 394..566),
    # full channel-side edge with a boarding gap (300 cm) at each boat, short end rails.
    rail_run(f, M, (-PONTOON_HL + 6.0, -114.0), (394.0, -114.0))
    rail_run(f, M, (566.0, -114.0), (PONTOON_HL - 6.0, -114.0))
    rail_run(f, M, (PONTOON_HL - 6.0, -114.0), (PONTOON_HL - 6.0, 114.0), True, True)
    rail_run(f, M, (-PONTOON_HL + 6.0, -114.0), (-PONTOON_HL + 6.0, 114.0), True, True)
    for tcx in (-BOAT_DLX / 2.0, BOAT_DLX / 2.0):   # boarding gaps face the boats
        rail_run(f, M, (tcx - BOAT_HL - 60.0, 114.0), (tcx - 150.0, 114.0))
        rail_run(f, M, (tcx + 150.0, 114.0), (tcx + BOAT_HL + 60.0, 114.0))
        cleat_x(f, M, tcx - 330.0, 100.0)
        cleat_x(f, M, tcx + 330.0, 100.0)
        f.box("board_step", M["pave_alt"], tcx, 120.0, -1.0, 140.0, 40.0, 6.0)
        f.box("board_nosing", M["darkmetal"], tcx, 138.0, 2.5, 140.0, 4.0, 2.0)
        f.cyl("board_grab", M["stainless"], tcx + 90.0, 110.0, 0.0, 95.0, 1.8)
    for lx, ly in ((-850.0, -60.0), (850.0, -60.0), (-850.0, 60.0), (850.0, 60.0)):
        bollard_light(f, M, lx, ly)
    life_cabinet(f, M, -PONTOON_HL + 60.0, -60.0)
    count("pontoon")


# ------------------------------------------------------------------ ticket kiosk (walkway)
def build_kiosk(f, M):
    """A glazed ticket kiosk at lx -950: plinth, counter hatch facing the queue,
    route board inside, deep roof with lit cove, TICKETS blade, queue bench."""
    f.slab("kiosk_plinth", M["limestone"], -1150.0, -750.0, -820.0, -300.0, 0.0, 12.0)
    f.slab("kiosk_floor", M["pave"], -1130.0, -770.0, -800.0, -320.0, 12.0, 13.0)
    for px, py in ((-1130.0, -800.0), (-1130.0, -320.0), (-770.0, -800.0), (-770.0, -320.0)):
        f.box("kiosk_post", M["darkmetal"], px, py, 183.0, 14.0, 14.0, 342.0)
    for sy in (-800.0, -320.0):
        f.box("kiosk_sill", M["darkmetal"], -950.0, sy, 21.0, 364.0, 8.0, 18.0)
        f.box("kiosk_header", M["darkmetal"], -950.0, sy, 311.0, 364.0, 8.0, 18.0)
    f.box("kiosk_header", M["darkmetal"], -770.0, -560.0, 311.0, 8.0, 488.0, 18.0)
    f.box("kiosk_header", M["darkmetal"], -1130.0, -560.0, 311.0, 8.0, 488.0, 18.0)
    for x0, x1 in ((-1123.0, -957.0), (-943.0, -777.0)):
        for sy in (-800.0, -320.0):
            f.box("glass_kiosk", M["kiosk_glass"], (x0 + x1) / 2.0, sy, 166.0, x1 - x0, 2.0, 272.0)
    f.box("glass_kiosk", M["kiosk_glass"], -770.0, -560.0, 166.0, 2.0, 468.0, 272.0)
    # serving hatch on the west face (toward the queue bench)
    f.box("glass_kiosk", M["kiosk_glass"], -1130.0, -691.0, 166.0, 2.0, 172.0, 272.0)
    f.box("glass_kiosk", M["kiosk_glass"], -1130.0, -429.0, 166.0, 2.0, 172.0, 272.0)
    # serving counter through the hatch with a marble top and a foot rail
    f.box("kiosk_counter", M["granite"], -1140.0, -560.0, 53.0, 60.0, 250.0, 90.0)
    f.box("kiosk_counter_top", M["marble"], -1140.0, -560.0, 100.0, 76.0, 266.0, 4.0)
    f.box("kiosk_led", M["led"], -1170.8, -560.0, 92.0, 1.6, 250.0, 1.8)
    f.rod("kiosk_footrail", M["stainless"], (-1176.0, -670.0, 30.0), (-1176.0, -450.0, 30.0), 3.0)
    # route board inside on the east glass, readable from the gangway side at dusk
    f.box("kiosk_board", M["sign_panel"], -778.0, -560.0, 200.0, 2.0, 300.0, 120.0)
    f.box("kiosk_board_led", M["led"], -780.0, -560.0, 138.0, 1.0, 290.0, 1.6)
    f.text("kiosk_board", "SAILINGS  5 6 7 8 PM", -781.0, -560.0, 200.0, 90.0, 13.0, AMBER_TEXT)
    # roof slab with overhang, dark fascia, lit cove underneath
    f.slab("kiosk_roof", M["white"], -1210.0, -690.0, -890.0, -230.0, 352.0, 376.0)
    f.slab("kiosk_fascia", M["darkmetal"], -1210.0, -690.0, -898.0, -890.0, 356.0, 372.0)
    f.slab("kiosk_fascia", M["darkmetal"], -1210.0, -690.0, -230.0, -222.0, 356.0, 372.0)
    for sy in (-60.0, 60.0):
        f.box("kiosk_blade_arm", M["darkmetal"], -1175.0, -560.0 + sy, 290.0, 90.0, 4.0, 4.0)
    f.box("kiosk_blade", M["sign_panel"], -1225.0, -560.0, 290.0, 6.0, 220.0, 56.0)
    f.box("kiosk_blade_led", M["led"], -1225.0, -560.0, 260.0, 6.5, 210.0, 1.6)
    f.text("kiosk_tickets_w", "TICKETS", -1229.0, -560.0, 290.0, -90.0, 16.0, WHITE_TEXT)
    f.text("kiosk_tickets_e", "TICKETS", -1221.0, -560.0, 290.0, 90.0, 16.0, WHITE_TEXT)
    # queue bench and a lantern on its cushion by the hatch
    g = f.sub(-1250.0, -560.0, 90.0)
    g.box("bench_base", M["darkmetal"], 0.0, 0.0, 19.0, 44.0, 180.0, 38.0)
    g.box("bench_cushion", M["cushion_navy"], 0.0, 0.0, 42.0, 46.0, 184.0, 8.0)
    lantern(f, M, -1310.0, -560.0, 50.0)
    wx, wy = f.w(-950.0, -560.0)
    LIGHT_Q.append(("kiosk", wx, wy, WALK + 245.0, 450.0, 1500.0))
    count("kiosk")


# ------------------------------------------------------------------ waiting area (walkway)
def build_waiting(f, M, G):
    """Two benches facing the water, planters, palms, festoon strands and the
    brow gangway down to the pontoon. Everything sits within 3.2 m of the wall
    line (offsets 1180..1500), so the 2.8 m walking lane stays clear."""
    for lx in (-100.0, 950.0):
        bench(f, M, lx, -480.0, 90.0)
        side_table(f, M, lx, -605.0)
        lantern(f, M, lx, -605.0, 47.0)
    planter_box(f, M, G, 350.0, -660.0, 420.0)
    planter_box(f, M, G, 1040.0, -660.0, 420.0)
    palm_planter(f, M, G, -1180.0, -620.0, 25.0)
    palm_planter(f, M, G, 1180.0, -620.0, 205.0)
    # brow gangway at lx 480: a level brow on the walkway, then two short slabs
    # stepping down to the pontoon deck (top 6 above the walkway, then 0, then -6
    # against the deck top at -10: 4 cm steps, nothing coplanar).
    f.slab("gang_brow", M["pave"], 400.0, 560.0, -460.0, -140.0, 0.0, 6.0)
    f.box("gang_nosing", M["darkmetal"], 480.0, -143.0, 4.5, 160.0, 6.0, 3.0)
    f.slab("gang_ramp", M["pave_alt"], 400.0, 560.0, -140.0, -100.0, 0.0, 6.0)
    f.slab("gang_ramp2", M["pave_alt"], 400.0, 560.0, -100.0, -60.0, -12.0, -6.0)
    f.box("gang_nosing2", M["darkmetal"], 480.0, -62.0, -7.0, 160.0, 4.0, 2.0)
    rail_run(f, M, (400.0, -460.0), (400.0, -100.0))
    rail_run(f, M, (560.0, -460.0), (560.0, -100.0))
    # grab rails and posts where the ramp steps onto the deck (deck top is 10 down)
    for gx in (400.0, 560.0):
        f.tube("rail", M["steel"], (gx, -100.0, 100.0), (gx, -60.0, 92.0), 1.6)
        f.box("rail_post", M["steel"], gx, -60.0, 40.0, 4.0, 4.0, 104.0)
        f.cyl("rail_base", M["steel"], gx, -60.0, -12.0, -10.0, 7.0)
    for lx, ly in ((400.0, -440.0), (560.0, -440.0)):
        bollard_light(f, M, lx, ly)
    # festoon strands over the waiting area between four posts
    for lx in (-1100.0, -200.0, 700.0, 1150.0):
        festoon_post(f, M, lx, -700.0)
    strand3(f, M, (-1100.0, -700.0, 258.0), (-200.0, -700.0, 258.0))
    strand3(f, M, (-200.0, -700.0, 258.0), (700.0, -700.0, 258.0))
    strand3(f, M, (700.0, -700.0, 258.0), (1150.0, -700.0, 258.0))
    wx, wy = f.w(425.0, -560.0)
    LIGHT_Q.append(("waiting", wx, wy, WALK + 245.0, 450.0, 1500.0))
    count("waiting")


# ------------------------------------------------------------------ name pylon (walkway east end)
def build_pylon(f, M):
    """A lit name pylon at the east end: two posts, a panel with the dock name and
    a sailings line, an LED line under the panel, uplights at its feet."""
    for sy in (-90.0, 90.0):
        f.box("pylon_post", M["darkmetal"], 1100.0, -560.0 + sy, 90.0, 10.0, 10.0, 180.0)
    f.box("pylon_panel", M["sign_panel"], 1100.0, -560.0, 200.0, 8.0, 420.0, 110.0)
    f.box("pylon_led", M["led"], 1100.0, -560.0, 143.0, 8.5, 410.0, 1.6)
    f.box("pylon_base", M["granite"], 1100.0, -560.0, 8.0, 60.0, 460.0, 16.0)
    f.text("pylon_name_w", DOCK_NAME, 1095.0, -560.0, 200.0, -90.0, 17.0, WHITE_TEXT)
    f.text("pylon_name_e", DOCK_NAME, 1105.0, -560.0, 200.0, 90.0, 17.0, WHITE_TEXT)
    for sx in (-120.0, 120.0):
        f.cyl("uplight_body", M["black"], 1100.0 + sx, -560.0, 0.0, 2.0, 8.0)
        f.cyl("lens_uplight", M["lens"], 1100.0 + sx, -560.0, 2.0, 3.0, 5.5)
    count("pylon")


# ------------------------------------------------------------------ glass river boats
def hull_plan(f, key, mat, hl, hb, z0, z1):
    """A rounded hull plan: a box with a half round at each end."""
    f.slab(key, mat, -(hl - hb), hl - hb, -hb, hb, z0, z1)
    f.cyl(key, mat, hl - hb, 0.0, z0, z1, hb)
    f.cyl(key, mat, -(hl - hb), 0.0, z0, z1, hb)


def build_boat(b, M, tag, name, bx, by, yaw):
    """One small glass river boat, 8 m x 2.4 m, bow at +lx: white hull, full
    glasshouse with mullions and a lit roof, bench rows and a helm inside, open
    aft deck with rails, fenders on the dock side, nav lights and name boards."""
    hl, hb = BOAT_HL, BOAT_HB
    g = Frame(b, bx, by, WZ, yaw)          # boat local: lx from the stern, ly across, z absolute
    hull_plan(g, "boat_hull_low", M["antifoul"], hl, hb, -32.0, 14.0)
    hull_plan(g, "boat_boot", M["white"], hl + 1.0, hb + 1.0, 14.0, 22.0)
    hull_plan(g, "boat_hull_top", M["white"], hl + 1.5, hb + 1.5, 22.0, 58.0)
    hull_plan(g, "boat_rubrail", M["rubber"], hl + 4.0, hb + 4.0, 54.0, 60.0)
    hull_plan(g, "boat_deck", M["pave"], hl - 10.0, hb - 10.0, 58.0, 64.0)
    # rails: a full rail on the channel side (-ly), end arcs round both ends, and a
    # dock-side (+ly, toward the pontoon) rail with a 140 cm boarding gate amidships
    # where the pontoon step lands. Boat +ly faces the dock (frame yaw is the dock
    # yaw turned 180 deg), so port (red, left of the bow) sits on +ly.
    rz = 64.0 + 48.0
    g.rod("boat_rail", M["stainless"], (-(hl - hb), -(hb - 6.0), rz), (hl - hb, -(hb - 6.0), rz), 2.6)
    g.rod("boat_rail", M["stainless"], (-(hl - hb), hb - 6.0, rz), (-70.0, hb - 6.0, rz), 2.6)
    g.rod("boat_rail", M["stainless"], (70.0, hb - 6.0, rz), (hl - hb, hb - 6.0, rz), 2.6)
    for end in (-1.0, 1.0):
        cx = end * (hl - hb)
        for k in range(8):
            a0 = -90.0 + k * 22.5
            a1 = a0 + 22.5
            p0 = (cx + end * hb * math.cos(math.radians(a0)), hb * math.sin(math.radians(a0)), rz)
            p1 = (cx + end * hb * math.cos(math.radians(a1)), hb * math.sin(math.radians(a1)), rz)
            g.rod("boat_rail", M["stainless"], p0, p1, 2.6)
    for k in range(-4, 5):
        g.cyl("boat_stanchion", M["stainless"], k * 80.0, -(hb - 6.0), 64.0, rz, 1.4)
        if abs(k * 80.0) > 80.0:
            g.cyl("boat_stanchion", M["stainless"], k * 80.0, hb - 6.0, 64.0, rz, 1.4)
    for end in (-1.0, 1.0):
        for a in (-45.0, 0.0, 45.0):
            ex = end * (hl - hb) + end * (hb - 6.0) * math.cos(math.radians(a))
            for s in (-1.0, 1.0):
                g.cyl("boat_stanchion", M["stainless"], ex, s * (hb - 6.0) * math.sin(math.radians(a)),
                      64.0, rz, 1.4)
    # mooring cleats on the dock side (+ly)
    for sx in (-330.0, 330.0):
        g.slab("boat_cleat", M["stainless"], sx - 13.0, sx + 13.0, hb - 8.0, hb - 2.0, 64.0, 66.4)
        g.box("boat_cleat_bar", M["stainless"], sx, hb - 5.0, 70.4, 22.0, 4.0, 3.0)
    # glasshouse: glass walls from the deck to the roof, white mullions, white roof
    gh0, gh1, ghw = -250.0, 280.0, hb - 18.0
    for s in (-1.0, 1.0):
        g.box("glass_house", M["boat_glass"], 15.0, s * ghw, 135.0, gh1 - gh0, 1.6, 144.0)
        g.box("glass_house_end", M["boat_glass"], gh1, 0.0, 135.0, 1.6, 2.0 * ghw, 144.0)
    g.box("glass_house_end", M["boat_glass"], gh0, 0.0, 135.0, 1.6, 2.0 * ghw, 144.0)
    for lx in (-250.0, -160.0, -70.0, 20.0, 110.0, 200.0, 280.0):
        for s in (-1.0, 1.0):
            g.box("house_mullion", M["white"], lx, s * ghw, 135.0, 7.0, 7.0, 146.0)
    g.box("house_mullion", M["white"], gh1, 0.0, 135.0, 7.0, 2.0 * ghw + 7.0, 146.0)
    g.box("house_mullion", M["white"], gh0, 0.0, 135.0, 7.0, 2.0 * ghw + 7.0, 146.0)
    g.slab("house_roof", M["white"], gh0 - 8.0, gh1 + 8.0, -ghw - 8.0, ghw + 8.0, 205.0, 213.0)
    g.slab("house_roof_edge", M["navy"], gh0 - 8.0, gh1 + 8.0, -ghw - 8.0, -ghw - 4.0, 205.0, 213.0)
    g.slab("house_roof_edge", M["navy"], gh0 - 8.0, gh1 + 8.0, ghw + 4.0, ghw + 8.0, 205.0, 213.0)
    g.box("house_led", M["led"], 15.0, 0.0, 202.0, gh1 - gh0, 1.6, 2.0)
    for k in range(10):
        g.ell("bulb", M["bulb"], -220.0 + k * 52.0, 0.0, 200.0, 2.6, 2.6, 3.4)
    # interior: three bench rows either side of a 60 cm aisle, all facing the bow
    for r in range(3):
        bxr = -160.0 + r * 130.0
        for s in (-1.0, 1.0):
            y0, y1 = s * 30.0, s * (ghw - 8.0)
            ya, yb = min(y0, y1), max(y0, y1)
            g.slab("boat_bench_frame", M["stainless"], bxr - 22.0, bxr + 22.0, ya, yb, 64.0 + 38.0, 64.0 + 41.0)
            for ly in (ya + 4.0, yb - 4.0):
                g.box("boat_bench_frame", M["stainless"], bxr, ly, 64.0 + 19.0, 3.0, 3.0, 38.0)
            g.slab("boat_bench_seat", M["cushion_navy"], bxr - 21.0, bxr + 21.0, ya + 1.0, yb - 1.0,
                   64.0 + 41.0, 64.0 + 48.0)
            g.box("boat_bench_back", M["cushion_navy"], bxr - 24.0, (ya + yb) / 2.0, 64.0 + 66.0, 5.0,
                  yb - ya - 2.0, 34.0, pitch=-8.0)
    # helm at the front of the glasshouse, the skipper's stool behind it
    hx = 225.0
    g.slab("boat_helm", M["white"], hx - 24.0, hx + 24.0, -32.0, 32.0, 64.0, 64.0 + 88.0)
    g.box("boat_helm_screen", M["screen"], hx - 20.0, 0.0, 64.0 + 92.0, 2.0, 44.0, 22.0, pitch=-30.0)
    g.box("boat_wheel", M["black"], hx - 32.0, 0.0, 64.0 + 94.0, 3.0, 34.0, 34.0, pitch=-35.0)
    g.cyl("boat_skipper_seat", M["cushion_char"], hx - 58.0, 0.0, 64.0 + 46.0, 64.0 + 54.0, 19.0)
    g.cyl("boat_skipper_post", M["stainless"], hx - 58.0, 0.0, 64.0, 64.0 + 46.0, 2.8)
    # open aft deck: a bench for two and a lantern, rails round the stern
    g.box("boat_aft_bench", M["cushion_char"], -330.0, 0.0, 64.0 + 30.0, 90.0, 150.0, 10.0)
    g.box("boat_aft_base", M["darkmetal"], -330.0, 0.0, 64.0 + 12.0, 84.0, 140.0, 18.0)
    lantern(g, M, -330.0, 0.0, 64.0 + 40.0)
    # fenders on the dock side (+ly, toward the pontoon), nav lights, masthead light
    for t in (-250.0, 0.0, 250.0):
        g.cyl("boat_fender", M["white"], t, hb + 10.0, 14.0, 50.0, 9.0)
        g.cyl("boat_fender_line", M["darkmetal"], t, hb + 10.0, 50.0, 58.0, 1.2)
    g.box("nav_port", M["navred"], hl - 70.0, hb - 2.0, 64.0 + 54.0, 6.0, 5.0, 4.0)
    g.box("nav_starboard", M["navgreen"], hl - 70.0, -(hb - 2.0), 64.0 + 54.0, 6.0, 5.0, 4.0)
    g.cyl("nav_mast", M["stainless"], -hl + 30.0, 0.0, 213.0, 213.0 + 60.0, 1.6)
    g.ell("nav_light", M["lens"], -hl + 30.0, 0.0, 213.0 + 64.0, 3.2, 3.2, 3.2)
    for s in (-1.0, 1.0):                                       # the name on each bow, facing out
        g.text(f"boat_{tag}_{'p' if s > 0 else 's'}", name, hl - 150.0, s * (hb + 2.0), 40.0, 90.0 * s,
               18.0, WHITE_TEXT)
    wx, wy = g.w(15.0, 0.0)
    LIGHT_Q.append((f"boat_{tag}", wx, wy, WZ + 250.0, 300.0, 900.0))
    count("boats")


# ------------------------------------------------------------------ one dock site
# Site box in dock-frame coordinates: piles at lx +-1100, walkway pieces to ly -740,
# boat rails to ly +380, kiosk roof and festoon posts ~+380 over the walkway.
SITE_LX = 1250.0
SITE_LY0, SITE_LY1 = -880.0, 450.0
SITE_Z0 = WZ - 350.0
SITE_Z1 = WALK + 420.0


def frame_for(c):
    """Dock frame for centre theta c: origin on the pontoon centreline (offset
    760), +lx along the walkway, +ly toward the channel."""
    ox, oy = DP.at(c, 760.0)[:2]
    n = DP.at(c, 760.0)[2]
    return ox, oy, n + 90.0


def try_site(clear, M, G, out_batch, c):
    """Check one candidate centre whole, then queue the dock and its two boats
    into a scratch batch and merge it on success. True when built."""
    what = f"river cruise dock at theta {c:.0f}"
    ok, why = arc_keepout_ok(c)
    if not ok:
        log(f"skip {what}: {why}")
        return False
    ox, oy, yaw = frame_for(c)
    probe = Frame(out_batch, ox, oy, DECK, yaw)   # w()/aabb() only; queues nothing
    x0, x1, y0, y1 = probe.aabb(-SITE_LX, SITE_LX, SITE_LY0, SITE_LY1)
    for cx, cy in ((x0, y0), (x0, y1), (x1, y0), (x1, y1), (ox, oy)):
        if not in_site(cx, cy):
            log(f"skip {what}: corner ({cx:.0f},{cy:.0f}) outside RW_SITE")
            return False
    # clearance: big River Walk boxes are traced, everything else blocks by its box
    box = (x0, x1, y0, y1, SITE_Z0, SITE_Z1)
    hits = blockers(clear, box, MARGIN)
    if hits:
        log(f"skip {what}: blocked by {hits[0]}")
        clear.skipped += 1
        return False
    # walkway ground under every walkway piece must sit at river level
    for lx, ly in ((-1150.0, -820.0), (-750.0, -820.0), (-1150.0, -300.0), (-750.0, -300.0),
                   (-100.0, -480.0), (950.0, -480.0), (400.0, -460.0), (560.0, -460.0),
                   (1100.0, -650.0), (1100.0, -470.0), (-1180.0, -620.0), (1180.0, -620.0),
                   (-1100.0, -700.0), (1150.0, -700.0), (-100.0, -605.0), (950.0, -605.0)):
        px, py = probe.w(lx, ly)
        z = clear.ground(px, py)
        if z is None or abs(z - WALK) > 60.0:
            log(f"skip {what}: walkway not at river level at ({px:.0f},{py:.0f}) (z {z})")
            clear.skipped += 1
            return False
    # open water under the pontoon corners and every hull (five points a boat)
    step = (BOAT_DLX / 2.0) / cm_per_deg(c, 520.0)
    boat_the = (c - step, c + step)
    for lx, ly in ((-PONTOON_HL, -120.0), (-PONTOON_HL, 120.0),
                   (PONTOON_HL, -120.0), (PONTOON_HL, 120.0)):
        px, py = probe.w(lx, ly)
        h = trace_down(px, py, WZ + 60.0, FLOOR_Z - 100.0)
        if h is None or h[0] > WZ + 15.0:
            log(f"skip {what}: pontoon corner ({px:.0f},{py:.0f}) not open water")
            return False
    for bt in boat_the:
        bx, by = DP.at(bt, 520.0)[:2]
        byaw = DP.at(bt, 520.0)[2] - 90.0
        bf = Frame(out_batch, bx, by, WZ, byaw)
        for lx, ly in ((0, 0), (BOAT_HL - 60, 0), (60 - BOAT_HL, 0),
                       (0, BOAT_HB - 20), (0, 20 - BOAT_HB)):
            px, py = bf.w(lx, ly)
            h = trace_down(px, py, WZ + 60.0, FLOOR_Z - 100.0)
            if h is None or h[0] > WZ + 15.0:
                log(f"skip {what}: boat water at theta {bt:.1f} not open at ({px:.0f},{py:.0f})")
                return False
    # build into a scratch batch; merge only on success so a failure leaves no fragments
    local = Batch()
    n_text, n_light = len(TEXT_Q), len(LIGHT_Q)
    stat_snap = dict(STAT)
    try:
        f = Frame(local, ox, oy, DECK, yaw)
        build_pontoon(f, M)
        fw = Frame(local, ox, oy, WALK, yaw)
        build_kiosk(fw, M)
        build_waiting(fw, M, G)
        build_pylon(fw, M)
        for i, bt in enumerate(boat_the):
            tag = f"boat{i + 1}"
            bx, by = DP.at(bt, 520.0)[:2]
            byaw = DP.at(bt, 520.0)[2] - 90.0
            build_boat(local, M, tag, BOAT_NAMES[i], bx, by, byaw)
            # mooring lines from the boat's dock-side cleats to the pontoon cleats
            bf = Frame(local, bx, by, WZ, byaw)
            for sx in (-330.0, 330.0):
                wx0, wy0 = bf.w(sx, BOAT_HB - 5.0)
                tle = -BOAT_DLX / 2.0 if i == 0 else BOAT_DLX / 2.0
                wx1, wy1 = probe.w(tle + sx, 100.0)
                Frame(local, 0.0, 0.0, 0.0).tube(
                    "rope", M["rope"], (wx0, wy0, WZ + 72.0), (wx1, wy1, DECK + 12.0), 1.6)
                count("mooring_lines")
    except Exception:  # noqa: BLE001
        del TEXT_Q[n_text:]
        del LIGHT_Q[n_light:]
        STAT.clear()
        STAT.update(stat_snap)
        log(f"skip {what}: build failed, nothing queued:\n{traceback.format_exc()}")
        return False
    for key, (mesh, mat, ts) in local.q.items():
        out_batch.q.setdefault(key, (mesh, mat, []))[2].extend(ts)
    clear.claim(x0, x1, y0, y1, SITE_Z0, SITE_Z1)
    log(f"{DOCK_NAME} dock built at theta {c:.0f} ({ox:.0f},{oy:.0f}): pontoon, gangway, "
        f"kiosk, waiting area, pylon and 2 glass boats ({', '.join(BOAT_NAMES)})")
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
    log(f"water surfaces ignored by the open-water traces: {len(WATER_IGNORE)}")
    M = build_materials()
    G = load_meshes()
    n_old = clear_old()
    log(f"destroyed {n_old} {P}* actors (earlier run); nothing else touched")
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    B = Batch()
    made = False
    tried = 0
    for base in CANDIDATES:
        for d in SWEEP:
            c = (base + d) % 360.0
            tried += 1
            if try_site(clear, M, G, B, c):
                made = True
                break
        if made:
            break
    if not made:
        log(f"SKIPPED whole job (no clear site on the loop for the cruise dock, {tried} centres tried)")
    B.flush()
    spawn_texts()
    spawn_lights()
    log(f"made {'1 dock with 2 glass boats' if made else 'nothing'}; "
        f"clearance skipped {clear.skipped} spot(s)")
    for k in sorted(STAT):
        log(f"stat {k}: {STAT[k]}")


try:
    _base = os.path.splitext(__file__)[0]
except NameError:
    _base = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),
                         "Scripts", "par_river_cruise_docks")

try:
    main()
except Exception:  # noqa: BLE001
    L.append("ERROR:\n" + traceback.format_exc())
    print("[prcdx] ERROR\n" + traceback.format_exc())
    raise
finally:
    with open(_base + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
