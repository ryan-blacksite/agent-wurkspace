"""61. port_entry (prefix portx_, folder Bay/Port, new materials only in /Game/Bay/Port). Job section in
unreal/Jobs/SWARM.md, job 61.

Ryan's request, word for word: "The only way in is by boat. The port of entry is Ellis Island: you arrive, fill out your
information, then enter the world."

SWARM.md job 61 also asks for (word for word): "a stone seawall edge, a landing plaza with palms, and the **arrivals
hall**: a grand, bright, modern glass and white-stone hall (think a modern take on a historic immigration hall: tall
arched windows, a clock), with welcome desks inside where people "fill out their information", seating, and big doors
out to the plaza. Two ferry piers with two ferries (sleek white passenger ferries). On the mainland, a matching ferry
pier at `PORT_FERRY_MAINLAND` off the tower's waterfront plaza, a short walk from the "Tower Plaza" tram station."

Dec 12 quality pass: rebuilt to the photoreal bar (real palms, paving with joints and granite bands, a coped and railed
seawall, arched windows with glazing bars and stone mouldings, a portico, a detailed clock tower, furnished interior,
fountains, detailed piers and ferries, no blob palms, no thick glass slabs). No people.

What it builds:
- An island in open bay water. The spot is found by a clear-spot search inside district_plan.PORT_SEARCH: water all
  round, and at least 80 m from any shore, pad or pier. The search logs the spot it picked and why the others were
  refused.
  Footprint district_plan.PORT_ISLAND (70 m across x, 90 m along y):
  - an ashlar seawall from the sea bed to 10 cm over the plaza, a pale stone coping with joints and a black steel
    railing all round, opened (with flush granite thresholds) where the two piers land;
  - the landing plaza: pale 1.5 m pavers with real joints in a grid of dark granite bands, a tiered central fountain
    and two smaller ones, palms in stone planters, hedge beds, stone benches and lantern posts.
- The arrivals hall, 44 m x 26 m and 19 m to the cornice, on a granite podium 60 cm over the plaza:
  - six tall arched windows on each long front (5 m wide, 14.5 m to the crown): 2.4 cm clear (translucent) glass
    with black glazing bars, radial bars in the arch, stone arch mouldings with keystones, sills; pilasters with
    bases and capitals between them, an architrave and a deep cornice, a parapet with coping;
  - a portico of five 1.2 m stone columns (bases and capitals) over the two central bays, with granite steps, a stone
    entablature lettered "PORT OF ENTRY" and lit soffit; two big doorways, each with four tall glass doors held open;
  - glass side walls between stone fins; two glass roof lanterns and a clock tower on the roof (string courses, a lit
    clock with hour marks on each of its four faces, a cornice, a glass lantern stage and a stepped cap with a finial);
  - inside: polished stone floor slabs, roof beams, drum pendants, five welcome counters (where people "fill out their
    information": kick, LED, monitors, tablet stands, numbered signs on posts, queue posts with belts, staff stools),
    a lettered welcome banner, double-sided benches at both ends and four palms in planters.
- Two ferry piers (36 m, on steel piles with headstocks, jointed deck, fenders, bollards, railing, lamps, a gangway)
  off the island's south side, each with a sleek white passenger ferry (about 33 m: rounded bow, black boot-top and
  navy sheer stripes, glazed main and upper saloons with mullions, wheelhouse, radar mast, stacks, stainless rails,
  life rings, its name on both sides) moored beside it.
- On the mainland, a matching ferry pier (30 m) off the bank of the tower's waterfront plaza near
  district_plan.PORT_FERRY_MAINLAND (moved off pier1, see MAIN_PIER), with one ferry moored beside it.
Invented names only ("PORT OF ENTRY", ferry names), no real brands.

Method: additions only; destroys only its own portx_ actors at the start; never saves. Trees and shrubs only inside its
own boxes may go (city_clear.Clearance(..., allow_water=True, clear_vegetation=True)). The island stands on traced sea
bed heights (pieces run from below the sea bed up), the mainland pier and ferry are clear-checked one by one. Every
repeated part is instanced (one InstancedStaticMeshComponent actor per part and material); lights cast no shadows.

Run in the live editor:  py "Scripts/port_entry.py"
Log: port_entry.txt next to this script.
"""

import math
import os
import random
import sys
import traceback

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import unreal

import city_clear
import city_plan
import district_plan as DP

PREFIX = "portx_"
FOLDER = "Bay/Port"
ASSETS = "/Game/Bay/Port"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
PALM = "/Game/Exterior/Props/SM_ext_palm"       # on main: unreal/Content/Exterior/Props/SM_ext_palm.uasset
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"     # on main: unreal/Content/Exterior/Props/SM_ext_shrub.uasset

# Existing materials (each checked on main under unreal/Content/).
OLD_MATS = {
    "stone": "/Game/Bay/MI_Bay_StoneWhite",
    "concrete": "/Game/Bay/MI_Bay_ConcreteWhite",
    "pave": "/Game/Bay/MI_Bay_PaveLight",
    # every "glass" pane here is meant to be seen through (hall windows, door leaves, the tower lantern stage, the
    # roof lanterns): building_kit.py's two-sided translucent lobby glass, not the opaque facade glass
    "glass": "/Game/City/RealBuildings/M_RB_LobbyGlass",
    "ashlar": "/Game/Bay/SeawallDetail/M_Wallx_Ashlar",
    "steel": "/Game/Bay/M_Bay_Steel",
    "black": "/Game/Bay/ParkDetail/M_ParkX_BlackMetal",
    "fer_white": "/Game/Bay/BoatsDetail/M_Boatd_GelWhite",
    "fer_glass": "/Game/Bay/BoatsDetail/M_Boatd_Glass",
    "fer_grey": "/Game/Bay/BoatsDetail/M_Boatd_GelGrey",
    "fer_steel": "/Game/Bay/BoatsDetail/M_Boatd_Stainless",
}

WATER_Z = city_plan.WATER_Z          # -3750: bay water surface
FLOOR_Z = -3700.0                    # landing plaza top, level with the boardwalk
PIER_BOT = -3740.0                   # pier deck underside, 10 cm above the water
SEA_FALLBACK = -4550.0               # sea floor from city_ocean.py (ZT); used only where a trace finds nothing
SEARCH_STEP = 500.0                  # grid step for the island search, cm
BUF = 8000.0                         # 80 m of open water all round the island footprint
TERRAIN_SPAN = city_clear.TERRAIN_SPAN
SKIP_CLASSES = ("Landscape", "LandscapeProxy", "LandscapeStreamingProxy", "WorldPartitionHLOD")

ISL_W, ISL_L = DP.PORT_ISLAND        # 7000 x 9000 cm: 70 m across x, 90 m along y
ISL_HX, ISL_HY = ISL_W / 2.0, ISL_L / 2.0
ISL_WALL = 120.0                     # seawall thickness
RIM_TOP = FLOOR_Z + 10.0             # seawall top, 10 cm proud of the plaza
COPE_TOP = RIM_TOP + 12.0            # coping blocks on it
PIER_X = ((-3000.0, -2400.0), (2400.0, 3000.0))   # the two island piers (x offsets), off the south side
PAVE = 150.0                         # plaza paver module; granite bands every 4th joint (6 m)

# Arrivals hall, as offsets from the island centre (cm). Front (south) faces the plaza and the piers.
HX0, HX1 = -2200.0, 2200.0          # 44 m across
HY0, HY1 = 1200.0, 3800.0           # 26 m deep
FT = FLOOR_Z + 60.0                 # hall floor top: the podium stands 60 cm over the plaza
WALL_H = 1900.0                     # floor to roof underside: 19 m
W_TOP = FT + WALL_H
ROOF_TOP = W_TOP + 60.0
SILL = FT + 48.0                    # window sill top
ZT = FT + 1200.0                    # springing line of the arches (12 m)
ARCH_R = 250.0                      # arch radius: windows are 5 m wide
ARCH_TOP = ZT + ARCH_R
ENT0 = ARCH_TOP + 70.0              # entablature (architrave) bottom
N_WIN, WIN_W, PIER_W = 6, 500.0, 200.0   # 6 windows, 5 m wide, 2 m piers: 6*5 + 7*2 = 44 m
SIDE_T = 80.0                       # hall wall thickness
DOOR_H = 420.0                      # the doorways: 4.2 m doors, glass above
DOORS = (2, 3)                      # the front's two central bays are doorways
PORT_X = 1500.0                     # portico half width (columns at 0, +-700, +-1400)
PORT_Y0 = HY0 - 630.0               # portico deck front edge; two steps below it
TOWER = (-400.0, 400.0, 2100.0, 2900.0)               # clock tower on the roof
LANTERNS = ((-1800.0, -600.0, 2100.0, 2900.0), (600.0, 1800.0, 2100.0, 2900.0))   # glass roof lanterns
COUNTERS = (-1200.0, -600.0, 0.0, 600.0, 1200.0)      # welcome counters (x), at y CY_DESK
CY_DESK = 2500.0

# Mainland pier and ferry (absolute cm, from district_plan.PORT_FERRY_MAINLAND).
# Dec 12: moved off PORT_FERRY_MAINLAND's y 2000, which sits on the bay's pier1 (y 1500..1900, piles to y 1890) and its
# moored boats; the open water between pier1 and pier2 is clear.
MAIN_PIER = (6500.0, 9500.0, 200.0, 800.0)       # x0, x1, y0, y1: starts on the bank's edge at x 6500
MAIN_FERRY = (8000.0, -330.0, 0.0)               # origin x, y, yaw: alongside the pier's south edge

# Ferry, local frame (x forward, cm).
F_X0, F_X1, F_BEAM = -1400.0, 1300.0, 400.0      # hull box, half beam; the rounded bow runs on to x 1850
F_BOW = 550.0
F_HB, F_HT = -3830.0, -3610.0                    # hull bottom (80 cm draft) and main deck

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty

LOG_LINES = []
COUNTS = {}
TEXTS = []
LIGHTS = []         # (label, x, y, z, (r, g, b), intensity, radius)
CLEAR = None
WORLD = None
WATER_IGNORE = []
M = {}


def log(msg):
    print(msg)
    LOG_LINES.append(str(msg))


def count(key, n=1):
    COUNTS[key] = COUNTS.get(key, 0) + n


def frange(a, b, step):
    out = []
    v = a
    while v < b - 1e-6:
        out.append(v)
        v += step
    return out


# ------------------------------------------------------------------ instancing
def tf(x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
    """Transform from a centre and sizes in cm (engine shapes are 100 cm across at scale 1, centred)."""
    return unreal.Transform(unreal.Vector(float(x), float(y), float(z)),
                            unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)),
                            unreal.Vector(sx / 100.0, sy / 100.0, sz / 100.0))


class Batch:
    """Queues instances by (part, mesh, material) and turns each queue into one ISM actor at the end."""

    def __init__(self):
        self.q = {}
        self.warned = 0

    def add(self, key, mesh, mat, t):
        self.q.setdefault((key, mesh, mat), []).append(t)

    def _ok(self, key, *sizes):
        if min(sizes) < 0.3:
            if self.warned < 20:
                log(f"WARNING: degenerate {key} ({', '.join('%.1f' % s for s in sizes)}), skipped")
            self.warned += 1
            count("degenerate_skipped")
            return False
        return True

    def box(self, key, mat, x0, x1, y0, y1, z0, z1):
        x0, x1 = sorted((x0, x1))
        y0, y1 = sorted((y0, y1))
        z0, z1 = sorted((z0, z1))
        if self._ok(key, x1 - x0, y1 - y0, z1 - z0):
            self.add(key, CUBE, mat, tf((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0, x1 - x0, y1 - y0, z1 - z0))

    def obox(self, key, mat, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if self._ok(key, sx, sy, sz):
            self.add(key, CUBE, mat, tf(x, y, z, sx, sy, sz, yaw, pitch, roll))

    def cyl(self, key, mat, x, y, z0, z1, d, d2=None, yaw=0.0):
        """Upright cylinder d across (an ellipse d x d2 turned by yaw when d2 is given) from z0 to z1."""
        d2 = d if d2 is None else d2
        if self._ok(key, d, d2, z1 - z0):
            self.add(key, CYL, mat, tf(x, y, (z0 + z1) / 2.0, d, d2, z1 - z0, yaw))

    def disc(self, key, mat, x, y, z, d, t, normal_yaw):
        """A disc d across and t thick standing upright, facing along normal_yaw."""
        if self._ok(key, d, t):
            self.add(key, CYL, mat, tf(x, y, z, d, d, t, normal_yaw, 90.0))

    def mesh(self, key, path, x, y, z, yaw, scale):
        self.add(key, path, None, tf(x, y, z, 100.0 * scale, 100.0 * scale, 100.0 * scale, yaw))

    def flush(self):
        so = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
        names = {}
        total = 0
        for (key, mesh, mat), ts in self.q.items():
            names[key] = names.get(key, 0) + 1
            label = PREFIX + key + ("" if names[key] == 1 else "_%d" % names[key])
            sm = unreal.load_asset(mesh)
            if sm is None:
                log(f"mesh {mesh} did not load: {key} skipped")
                continue
            a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
            root = so.k2_gather_subobject_data_for_instance(a)[0]
            res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,
                                       new_class=unreal.InstancedStaticMeshComponent, blueprint_context=None))
            handle = res[0] if isinstance(res, tuple) else res
            data = so.k2_find_subobject_data_from_handle(handle)
            comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(data)
            comp.set_static_mesh(sm)
            if mat is not None:
                comp.set_material(0, M[mat])
            a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the ISM or PIE aborts
            for m in comp.get_materials():       # flag ISM use on the base material, or Map Check warns it is missing
                if m is not None:
                    mel.set_base_material_usage(m.get_base_material(),
                                                unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
            comp.set_mobility(unreal.ComponentMobility.STATIC)
            comp.add_instances(list(ts), False, True)
            a.set_actor_label(label)
            a.set_folder_path(FOLDER)
            total += len(ts)
        log("port_entry: %d instanced actors, %d instances" % (len(self.q), total))
        count("instances", total)


B = Batch()


class Frame:
    """A local frame at (ox, oy) turned by yaw: lx forward, ly across. Boxes keep the frame's yaw."""

    def __init__(self, ox, oy, yaw):
        self.ox, self.oy, self.yaw = ox, oy, yaw
        self.c, self.s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def pt(self, lx, ly):
        return self.ox + self.c * lx - self.s * ly, self.oy + self.s * lx + self.c * ly

    def box(self, key, mat, lx0, lx1, ly0, ly1, z0, z1, pitch=0.0):
        x, y = self.pt((lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0)
        B.obox(key, mat, x, y, (z0 + z1) / 2.0, abs(lx1 - lx0), abs(ly1 - ly0), abs(z1 - z0), self.yaw, pitch)

    def cyl(self, key, mat, lx, ly, z0, z1, d, d2=None):
        x, y = self.pt(lx, ly)
        B.cyl(key, mat, x, y, z0, z1, d, d2, self.yaw)

    def disc(self, key, mat, lx, ly, z, d, t, normal_local_yaw):
        x, y = self.pt(lx, ly)
        B.disc(key, mat, x, y, z, d, t, self.yaw + normal_local_yaw)


def subtract(r, holes):
    """Rectangle r = (x0, x1, y0, y1) minus the holes (rectangles), as a list of rectangles."""
    out = [r]
    for h in holes:
        nxt = []
        for a in out:
            if h[0] >= a[1] or h[1] <= a[0] or h[2] >= a[3] or h[3] <= a[2]:
                nxt.append(a)
                continue
            if a[0] < h[0]:
                nxt.append((a[0], h[0], a[2], a[3]))
            if h[1] < a[1]:
                nxt.append((h[1], a[1], a[2], a[3]))
            ix0, ix1 = max(a[0], h[0]), min(a[1], h[1])
            if a[2] < h[2]:
                nxt.append((ix0, ix1, a[2], h[2]))
            if h[3] < a[3]:
                nxt.append((ix0, ix1, h[3], a[3]))
        out = nxt
    return [a for a in out if a[1] - a[0] > 0.3 and a[3] - a[2] > 0.3]


def text(label, txt, x, y, z, yaw, size, color=(255, 255, 255)):
    """Queue a TextRender; it reads from the side its yaw points at (yaw 0: read from +x, -90: from -y)."""
    TEXTS.append((label, txt, x, y, z, yaw, size, color))


# ------------------------------------------------------------------ materials
def make_mat(name, rgb, rough=0.5, metal=0.0, emit=None, opacity=None):
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        m = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, ASSETS, unreal.Material,
                                                                      unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        log(f"  note: {name}: used_with_instanced_static_meshes not set ({e})")
    if opacity is not None:
        m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
        m.set_editor_property("two_sided", True)
        try:
            m.set_editor_property("translucency_lighting_mode",
                                  unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
        except Exception as e:  # noqa: BLE001
            log(f"  note: {name}: translucency lighting not set ({e})")
        fr = mel.create_material_expression(m, unreal.MaterialExpressionFresnel, -700, 300)
        fr.set_editor_property("exponent", 3.0)
        lo = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -700, 450)
        lo.set_editor_property("r", float(opacity))
        hi = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -700, 520)
        hi.set_editor_property("r", min(1.0, float(opacity) + 0.4))
        lerp = mel.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, -450, 400)
        mel.connect_material_expressions(lo, "", lerp, "A")
        mel.connect_material_expressions(hi, "", lerp, "B")
        mel.connect_material_expressions(fr, "", lerp, "Alpha")
        mel.connect_material_property(lerp, "", MP.MP_OPACITY)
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
    for key, path in OLD_MATS.items():
        m = unreal.load_asset(path)
        if m is None:
            raise RuntimeError(f"material {path} is missing: its bay job has not run")
        M[key] = m
    new = {
        "granite": ("M_Portx_GraniteDark", (0.08, 0.085, 0.09), 0.35),
        "joint": ("M_Portx_Joint", (0.22, 0.225, 0.23), 0.9),
        "soil": ("M_Portx_Soil", (0.03, 0.03, 0.032), 0.95),
        "water": ("M_Portx_FountainWater", (0.03, 0.11, 0.13), 0.04, 0.0, None, 0.45),
        "spray": ("M_Portx_Spray", (0.90, 0.95, 1.00), 0.2, 0.0, 0.4, 0.22),
        "led": ("M_Portx_LED", (1.00, 0.97, 0.92), 0.4, 0.0, 6.0),
        "lamp": ("M_Portx_Lamp", (1.00, 0.95, 0.86), 0.4, 0.0, 8.0),
        "dial": ("M_Portx_ClockDial", (0.95, 0.95, 0.93), 0.3, 0.0, 1.6),
        "screen": ("M_Portx_Screen", (0.10, 0.30, 0.62), 0.3, 0.0, 2.0),
        "navy": ("M_Portx_Navy", (0.015, 0.035, 0.09), 0.3),
        "banner": ("M_Portx_BannerNavy", (0.02, 0.05, 0.12), 0.5, 0.0, 1.2),
        "red": ("M_Portx_LifeRingRed", (0.62, 0.04, 0.04), 0.5),
        "rubber": ("M_Portx_Rubber", (0.02, 0.02, 0.022), 0.9),
    }
    for key, spec in new.items():
        M[key] = make_mat(*spec)
    log("port_entry: %d materials (%d existing, %d new in %s)" % (len(M), len(OLD_MATS), len(new), ASSETS))


# ------------------------------------------------------------------ small pieces
def palm_planter(x, y, base, rng, size=300.0, key="planter"):
    """A square white stone planter with a granite cap, a palm and four shrubs at its corners."""
    h, t = 60.0, 20.0
    x0, x1, y0, y1 = x - size / 2.0, x + size / 2.0, y - size / 2.0, y + size / 2.0
    for a0, a1, b0, b1 in ((x0, x1, y0, y0 + t), (x0, x1, y1 - t, y1), (x0, x0 + t, y0 + t, y1 - t),
                           (x1 - t, x1, y0 + t, y1 - t)):
        B.box(key + "_wall", "stone", a0, a1, b0, b1, base, base + h)
    for a0, a1, b0, b1 in ((x0 - 3, x1 + 3, y0 - 3, y0 + t + 2), (x0 - 3, x1 + 3, y1 - t - 2, y1 + 3),
                           (x0 - 3, x0 + t + 2, y0 + t + 2, y1 - t - 2), (x1 - t - 2, x1 + 3, y0 + t + 2, y1 - t - 2)):
        B.box(key + "_cap", "granite", a0, a1, b0, b1, base + h, base + h + 5.0)
    B.box(key + "_soil", "soil", x0 + t, x1 - t, y0 + t, y1 - t, base, base + h - 8.0)
    B.mesh("palm", PALM, x, y, base + h - 8.0, rng.uniform(0.0, 360.0), rng.uniform(0.95, 1.12))
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            B.mesh("planter_shrub", SHRUB, x + sx * (size / 2.0 - 55.0), y + sy * (size / 2.0 - 55.0), base + h - 8.0,
                   rng.uniform(0.0, 360.0), rng.uniform(0.55, 0.7))
    count("palms")


def stone_bench(x, y, base, along_x=True):
    """A white stone bench seat on two black steel legs."""
    lx, ly = (120.0, 25.0) if along_x else (25.0, 120.0)
    B.box("bench_seat", "stone", x - lx, x + lx, y - ly, y + ly, base + 38.0, base + 46.0)
    for s in (-1.0, 1.0):
        if along_x:
            B.box("bench_leg", "black", x + s * 95.0 - 5.0, x + s * 95.0 + 5.0, y - 20.0, y + 20.0, base, base + 38.0)
        else:
            B.box("bench_leg", "black", x - 20.0, x + 20.0, y + s * 95.0 - 5.0, y + s * 95.0 + 5.0, base, base + 38.0)
    count("benches")


def lantern_post(label, x, y, base, h=450.0):
    """A black lantern post: base, pole, lit glass lantern and cap."""
    B.cyl("lamp_base", "black", x, y, base, base + 60.0, 30.0)
    B.cyl("lamp_pole", "black", x, y, base + 60.0, base + h, 13.0)
    B.box("lamp_lantern_base", "black", x - 20.0, x + 20.0, y - 20.0, y + 20.0, base + h, base + h + 6.0)
    B.box("lamp_lantern", "lamp", x - 16.0, x + 16.0, y - 16.0, y + 16.0, base + h + 6.0, base + h + 56.0)
    B.box("lamp_lantern_cap", "black", x - 22.0, x + 22.0, y - 22.0, y + 22.0, base + h + 56.0, base + h + 64.0)
    B.cyl("lamp_finial", "black", x, y, base + h + 64.0, base + h + 80.0, 10.0)
    LIGHTS.append((label, x, y, base + h + 30.0, (1.0, 0.94, 0.85), 1200.0, 1500.0))
    count("lamp_posts")


def chair(x, y, yaw, base):
    """A staff stool-chair whose front points along yaw: steel legs, black seat and back."""
    f = Frame(x, y, yaw)
    for lx, ly in ((17.0, 17.0), (17.0, -17.0), (-17.0, 17.0), (-17.0, -17.0)):
        f.cyl("stool_leg", "steel", lx, ly, base, base + 64.0, 2.5)
    for s in (-1.0, 1.0):
        f.box("stool_footbar", "steel", -15.75, 15.75, s * 16.5, s * 17.5, base + 26.0, base + 28.0)
    f.box("stool_seat", "black", -22.0, 22.0, -22.0, 22.0, base + 64.0, base + 70.0)
    f.box("stool_back", "black", -24.0, -20.0, -20.0, 20.0, base + 70.0, base + 100.0)
    count("stools")


def railing_run(key, ax, ay, bx, by, base, h=105.0, post=200.0):
    """A straight black railing from (ax, ay) to (bx, by), along x or along y: 5 cm posts about every 2 m, a top rail
    over them that runs 2.5 cm past the end posts, and a mid rail between the posts."""
    along_x = abs(by - ay) < 1e-6
    a0, a1 = sorted((ax, bx)) if along_x else sorted((ay, by))
    c = ay if along_x else ax
    L = a1 - a0
    if L < 10.0:
        return
    n = max(1, int(round(L / post)))
    pts = [a0 + L * k / n for k in range(n + 1)]

    def put(k, p0, p1, w, z0, z1):
        if along_x:
            B.box(k, "black", p0, p1, c - w, c + w, z0, z1)
        else:
            B.box(k, "black", c - w, c + w, p0, p1, z0, z1)

    for p in pts:
        put(key + "_post", p - 2.5, p + 2.5, 2.5, base, base + h - 5.0)
    put(key + "_toprail", a0 - 2.5, a1 + 2.5, 2.5, base + h - 5.0, base + h)
    for p, q in zip(pts[:-1], pts[1:]):
        put(key + "_rail", p + 2.5, q - 2.5, 1.5, base + 45.0, base + 48.0)
    count("railing_m", int(L / 100.0))


# ------------------------------------------------------------------ the island: seawall and plaza
def island_core(cx, cy, holes):
    """Fill columns from the sea bed up to under the plaza, one per 10 m cell, and the joint bed on top (not under the
    podium and steps, which stand on the fill)."""
    ix0, ix1 = cx - ISL_HX + ISL_WALL, cx + ISL_HX - ISL_WALL
    iy0, iy1 = cy - ISL_HY + ISL_WALL, cy + ISL_HY - ISL_WALL
    iw, il = (ix1 - ix0) / 7.0, (iy1 - iy0) / 9.0
    for i in range(7):
        for j in range(9):
            xa, ya = ix0 + i * iw, iy0 + j * il
            zb = seabed_at(xa + iw / 2.0, ya + il / 2.0) - 100.0
            B.box("island_fill", "pave", xa, xa + iw, ya, ya + il, zb, FLOOR_Z - 3.0)
            for r in subtract((xa, xa + iw, ya, ya + il), holes):
                B.box("plaza_bed", "joint", r[0], r[1], r[2], r[3], FLOOR_Z - 3.0, FLOOR_Z - 2.0)


def grid_lines(lo, hi, org):
    """Joint lines (centre, half width) across lo..hi on a PAVE grid from org; every 4th a 20 cm granite band."""
    out = []
    for k in range(int(math.floor((lo - org) / PAVE)) - 1, int(math.ceil((hi - org) / PAVE)) + 2):
        c = org + k * PAVE
        hw = 10.0 if k % 4 == 0 else 0.6
        if c + hw > lo and c - hw < hi:
            out.append((c, hw, k % 4 == 0))
    return out


def plaza_paving(cx, cy, holes):
    """Pale 1.5 m pavers with 1.2 cm joints (the joint bed shows 2 cm down) in a grid of 20 cm dark granite bands every
    6 m, flush at the plaza top, cut round the podium. The grid is centred on the hall's axis, so it is symmetric."""
    ix0, ix1 = cx - ISL_HX + ISL_WALL, cx + ISL_HX - ISL_WALL
    iy0, iy1 = cy - ISL_HY + ISL_WALL, cy + ISL_HY - ISL_WALL
    xl = grid_lines(ix0, ix1, cx)
    yl = grid_lines(iy0, iy1, cy)
    z0, z1 = FLOOR_Z - 2.0, FLOOR_Z

    def put(key, mat, r):
        for p in subtract(r, holes):
            B.box(key, mat, p[0], p[1], p[2], p[3], z0, z1)

    xs = [ix0] + [v for c, hw, _ in xl for v in (max(ix0, c - hw), min(ix1, c + hw))] + [ix1]
    ys = [iy0] + [v for c, hw, _ in yl for v in (max(iy0, c - hw), min(iy1, c + hw))] + [iy1]
    # tiles: between consecutive joints both ways
    for i in range(0, len(xs) - 1, 2):
        for j in range(0, len(ys) - 1, 2):
            if xs[i + 1] - xs[i] > 0.3 and ys[j + 1] - ys[j] > 0.3:
                put("plaza_paver", "pave", (xs[i], xs[i + 1], ys[j], ys[j + 1]))
    # granite bands: those running along y are cut at the bands running along x, which run through
    for c, hw, band in yl:
        if band:
            put("plaza_band", "granite", (ix0, ix1, max(iy0, c - hw), min(iy1, c + hw)))
    yb = [(max(iy0, c - hw), min(iy1, c + hw)) for c, hw, band in yl if band]
    for c, hw, band in xl:
        if not band:
            continue
        a = iy0
        for b0, b1 in yb + [(iy1, iy1)]:
            if b0 > a:
                # between two cross bands this band runs whole, over the thin joints
                put("plaza_band", "granite", (max(ix0, c - hw), min(ix1, c + hw), a, b0))
            a = max(a, b1)


def seawall(cx, cy):
    """Ashlar seawall from the sea bed up, a jointed stone coping on top and a black railing, opened at the piers."""
    x0, x1 = cx - ISL_HX, cx + ISL_HX
    y0, y1 = cy - ISL_HY, cy + ISL_HY
    gaps = [(cx + a, cx + b) for a, b in PIER_X]
    # south wall pieces around the pier openings, north wall, east and west walls (between the long walls)
    runs = []
    a = x0
    for g0, g1 in gaps:
        runs.append(("S", a, g0))
        a = g1
    runs.append(("S", a, x1))
    runs += [("N", x0, x1), ("W", y0 + ISL_WALL, y1 - ISL_WALL), ("E", y0 + ISL_WALL, y1 - ISL_WALL)]

    def rect(side, p, q, n0, n1):
        """Plan rectangle along a side: p..q along it, n0..n1 inward from its outer face (negative: outside)."""
        if side == "S":
            return (p, q, y0 + n0, y0 + n1)
        if side == "N":
            return (p, q, y1 - n1, y1 - n0)
        if side == "W":
            return (x0 + n0, x0 + n1, p, q)
        return (x1 - n1, x1 - n0, p, q)

    for side, p, q in runs:
        n = max(1, int(round((q - p) / 1000.0)))
        for k in range(n):
            a0, a1 = p + (q - p) * k / n, p + (q - p) * (k + 1) / n
            r = rect(side, a0, a1, 0.0, ISL_WALL)
            zb = seabed_at((r[0] + r[1]) / 2.0, (r[2] + r[3]) / 2.0) - 150.0
            B.box("seawall", "ashlar", r[0], r[1], r[2], r[3], zb, RIM_TOP)
            count("seawall_segments")
        # coping: ~1.5 m stone blocks with 1 cm joints, overhanging the outer face by 5 cm. The east and west runs stop
        # at the long walls' coping, which runs over the corners.
        cp = p - 5.0 if side in "NS" and p == x0 else p
        cq = q + 5.0 if side in "NS" and q == x1 else q
        nb = max(1, int(round((cq - cp) / 150.0)))
        for k in range(nb):
            a0 = cp + (cq - cp) * k / nb + (0.5 if k > 0 else 0.0)
            a1 = cp + (cq - cp) * (k + 1) / nb - (0.5 if k < nb - 1 else 0.0)
            r = rect(side, a0, a1, -5.0, ISL_WALL)
            B.box("seawall_coping", "stone", r[0], r[1], r[2], r[3], RIM_TOP, COPE_TOP)
        # railing on the coping, 30 cm in from the outer face; the east and west runs carry the corner posts
        if side in "NS":
            yy = (y0 + 30.0) if side == "S" else (y1 - 30.0)
            railing_run("seawall_rail", p + (35.0 if p == x0 else 15.0), yy, q - (35.0 if q == x1 else 15.0), yy,
                        COPE_TOP)
        else:
            xx = (x0 + 30.0) if side == "W" else (x1 - 30.0)
            railing_run("seawall_rail", xx, y0 + 30.0, xx, y1 - 30.0, COPE_TOP)
    # flush granite thresholds where the piers land
    for g0, g1 in gaps:
        zb = seabed_at((g0 + g1) / 2.0, y0 + ISL_WALL / 2.0) - 150.0
        B.box("seawall", "ashlar", g0, g1, y0, y0 + ISL_WALL, zb, FLOOR_Z - 2.0)
        B.box("pier_threshold", "granite", g0, g1, y0, y0 + ISL_WALL, FLOOR_Z - 2.0, FLOOR_Z)


def ring_plates(key, mat, x, y, r, z0, z1, n=16, t=2.0):
    """A hollow round sheet (falling water, a splash) as n thin upright plates on a circle of radius r."""
    chord = 2.0 * r * math.tan(math.pi / n)
    for k in range(n):
        th = 360.0 * (k + 0.5) / n
        B.obox(key, mat, x + math.cos(math.radians(th)) * r, y + math.sin(math.radians(th)) * r, (z0 + z1) / 2.0,
               t, chord, z1 - z0, th)


def fountain(key, x, y, r_out, big):
    """A round fountain on the paving: a basin wall of 24 white stone segments, a dark granite basin floor, water, and
    jets; the big one has a two-tier stone bowl with water falling from both rims as hollow sheets. The pedestal and the
    jets stand in the water, as they would."""
    n, t, h = 24, 40.0, 50.0
    r_mid = r_out - t / 2.0
    chord = 2.0 * r_out * math.sin(math.pi / n)
    for k in range(n):
        th = 360.0 * k / n
        B.obox(key + "_rim", "stone", x + math.cos(math.radians(th)) * r_mid, y + math.sin(math.radians(th)) * r_mid,
               FLOOR_Z + h / 2.0, t, chord, h, th)
    r_water = (r_out - t) * math.cos(math.pi / n) - 1.0
    wz = FLOOR_Z + h - 12.0
    B.cyl(key + "_floor", "granite", x, y, FLOOR_Z, FLOOR_Z + 2.0, 2.0 * r_water)
    B.cyl(key + "_water", "water", x, y, FLOOR_Z + 2.5, wz, 2.0 * r_water)
    if big:
        B.cyl(key + "_pedestal", "stone", x, y, FLOOR_Z + 2.0, FLOOR_Z + 95.0, 80.0)
        B.cyl(key + "_bowl", "stone", x, y, FLOOR_Z + 95.0, FLOOR_Z + 115.0, 270.0)
        B.cyl(key + "_bowl_water", "water", x, y, FLOOR_Z + 115.0, FLOOR_Z + 117.0, 250.0)
        B.cyl(key + "_pedestal", "stone", x, y, FLOOR_Z + 117.0, FLOOR_Z + 190.0, 40.0)
        B.cyl(key + "_bowl", "stone", x, y, FLOOR_Z + 190.0, FLOOR_Z + 202.0, 130.0)
        B.cyl(key + "_jet", "spray", x, y, FLOOR_Z + 202.0, FLOOR_Z + 460.0, 12.0)
        ring_plates(key + "_veil", "spray", x, y, 67.0, FLOOR_Z + 118.0, FLOOR_Z + 189.0, n=16)
        ring_plates(key + "_veil", "spray", x, y, 138.0, wz + 1.0, FLOOR_Z + 94.0, n=24)
        for k in range(8):
            th = math.radians(22.5 + 45.0 * k)
            B.cyl(key + "_jet", "spray", x + math.cos(th) * (r_water - 60.0), y + math.sin(th) * (r_water - 60.0),
                  wz + 1.0, wz + 120.0, 6.0)
    else:
        B.cyl(key + "_nozzle", "steel", x, y, FLOOR_Z + 2.0, wz + 4.0, 16.0)
        B.cyl(key + "_jet", "spray", x, y, wz + 4.0, wz + 230.0, 10.0)
        ring_plates(key + "_splash", "spray", x, y, 36.0, wz + 1.0, wz + 26.0, n=12)
    count("fountains")


def hedge_bed(x0, x1, y0, y1, rng):
    """A long low granite-kerbed bed with clipped shrubs every metre."""
    B.box("hedge_kerb", "granite", x0, x1, y0, y0 + 12.0, FLOOR_Z, FLOOR_Z + 35.0)
    B.box("hedge_kerb", "granite", x0, x1, y1 - 12.0, y1, FLOOR_Z, FLOOR_Z + 35.0)
    B.box("hedge_kerb", "granite", x0, x0 + 12.0, y0 + 12.0, y1 - 12.0, FLOOR_Z, FLOOR_Z + 35.0)
    B.box("hedge_kerb", "granite", x1 - 12.0, x1, y0 + 12.0, y1 - 12.0, FLOOR_Z, FLOOR_Z + 35.0)
    B.box("hedge_soil", "soil", x0 + 12.0, x1 - 12.0, y0 + 12.0, y1 - 12.0, FLOOR_Z, FLOOR_Z + 28.0)
    long_x = (x1 - x0) > (y1 - y0)
    a0, a1 = (x0, x1) if long_x else (y0, y1)
    for v in frange(a0 + 50.0, a1 - 40.0, 100.0):
        px, py = (v, (y0 + y1) / 2.0) if long_x else ((x0 + x1) / 2.0, v)
        B.mesh("hedge_shrub", SHRUB, px, py, FLOOR_Z + 28.0, rng.uniform(0.0, 360.0), rng.uniform(0.75, 0.9))


def build_plaza(cx, cy, rng):
    fountain("fountain_main", cx, cy - 1600.0, 500.0, True)
    for s in (-1.0, 1.0):
        fountain("fountain_side", cx + s * 1700.0, cy - 3000.0, 280.0, False)
        hedge_bed(cx + s * 860.0 - (160.0 if s > 0 else 0.0), cx + s * 860.0 + (0.0 if s > 0 else 160.0),
                  cy - 2300.0, cy - 900.0, rng)
        for dy in (-3400.0, -2000.0, -600.0, 1800.0, 3300.0):
            palm_planter(cx + s * (3150.0 if dy < 0 else 2900.0), cy + dy, FLOOR_Z, rng)
        palm_planter(cx + s * 1000.0, cy - 3900.0, FLOOR_Z, rng)
        for dy in (-2700.0, -1200.0):
            stone_bench(cx + s * 1400.0, cy + dy, FLOOR_Z, along_x=False)
        for dy in (-600.0, -2300.0, -4000.0):
            lantern_post("plaza_lamp_%s_%d" % ("e" if s > 0 else "w", int(-dy)), cx + s * 1800.0, cy + dy, FLOOR_Z)
    LIGHTS.append(("fountain_light", cx, cy - 1600.0, FLOOR_Z + 250.0, (0.92, 0.97, 1.0), 600.0, 900.0))


# ------------------------------------------------------------------ the arrivals hall
def arch_strips():
    """Horizontal strips filling the arch: (z0, z1, half width of the glass at the strip's top)."""
    n = 32
    h = ARCH_R / n
    out = []
    for k in range(n):
        za, zb = ZT + k * h, ZT + (k + 1) * h
        out.append((za, zb, math.sqrt(max(0.0, ARCH_R ** 2 - (zb - ZT) ** 2))))
    return out


def facade(cx, yo, d, front):
    """One long front of the hall. yo is its outer face, d = +1 for the front (the wall runs y yo..yo+80) and -1 for
    the back (yo-80..yo). n is measured inward from the outer face; negative n is proud of it."""
    x0, x1 = cx + HX0, cx + HX1

    def Y(n0, n1):
        return yo + d * n0, yo + d * n1

    starts = [x0 + PIER_W + i * (WIN_W + PIER_W) for i in range(N_WIN)]
    edges, prev = [], x0
    for s in starts:
        edges.append((prev, s))
        prev = s + WIN_W
    edges.append((prev, x1))
    # piers and the frieze band
    for a, b in edges:
        B.box("hall_wall", "stone", a, b, *Y(0.0, SIDE_T), FT - 2.0, ARCH_TOP)
    B.box("hall_wall", "stone", x0, x1, *Y(0.0, SIDE_T), ARCH_TOP, W_TOP)
    # pilasters on the piers (outer face), with bases and capitals; inner face plain
    for a, b in edges:
        pc = (a + b) / 2.0
        B.box("pilaster_base", "stone", pc - 75.0, pc + 75.0, *Y(-28.0, 0.0), FT, FT + 50.0)
        B.box("pilaster", "stone", pc - 60.0, pc + 60.0, *Y(-20.0, 0.0), FT + 50.0, ARCH_TOP + 40.0)
        B.box("pilaster_capital", "stone", pc - 75.0, pc + 75.0, *Y(-28.0, 0.0), ARCH_TOP + 40.0, ENT0)
    # architrave and cornice (the portico carries its own across its width)
    for a, b in ((x0, x1),) if not front else ((x0, cx - PORT_X - 80.0), (cx + PORT_X + 80.0, x1)):
        B.box("architrave", "stone", a, b, *Y(-10.0, 0.0), ENT0, ENT0 + 60.0)
        aa = a - (60.0 if a == x0 else 0.0)
        bb = b + (60.0 if b == x1 else 0.0)
        B.box("cornice_bed", "stone", a - (25.0 if a == x0 else 0.0), b + (25.0 if b == x1 else 0.0), *Y(-25.0, 0.0),
              W_TOP - 80.0, W_TOP - 50.0)
        B.box("cornice", "stone", aa, bb, *Y(-60.0, 0.0), W_TOP - 50.0, W_TOP + 10.0)
    # windows and doorways
    strips = arch_strips()
    for i, s in enumerate(starts):
        xc = s + WIN_W / 2.0
        door = front and i in DOORS
        gz0 = FT + DOOR_H + 25.0 if door else SILL
        if door:
            build_doorway(s, Y, d)
        else:
            B.box("window_sill", "stone", s, s + WIN_W, *Y(0.0, SIDE_T), FT - 2.0, SILL)
            B.box("window_sill", "stone", s - 10.0, s + WIN_W + 10.0, *Y(-6.0, 0.0), SILL - 8.0, SILL)
        B.box("window_glass", "glass", s, s + WIN_W, *Y(38.8, 41.2), gz0, ZT)
        for za, zb, hw in strips:
            if hw >= 1.0:
                B.box("window_glass", "glass", xc - hw, xc + hw, *Y(38.8, 41.2), za, zb)
                if WIN_W / 2.0 - hw > 0.3:          # the lowest course is a sliver under 0.3 cm: none there
                    B.box("arch_spandrel", "stone", s, xc - hw, *Y(0.0, SIDE_T), za, zb)
                    B.box("arch_spandrel", "stone", xc + hw, s + WIN_W, *Y(0.0, SIDE_T), za, zb)
            else:
                B.box("arch_spandrel", "stone", s, s + WIN_W, *Y(0.0, SIDE_T), za, zb)
        # glazing bars, capped on both faces of the glass: transoms run through, the mullions stop at them
        levels = ([] if door else [FT + 400.0, FT + 800.0]) + [ZT - 3.0]
        for n0, n1 in ((34.8, 38.8), (41.2, 45.2)):
            for z in levels:
                B.box("glazing_bar", "black", s, s + WIN_W, *Y(n0, n1), z, z + 6.0)
            for xv in (s + WIN_W / 3.0, s + 2.0 * WIN_W / 3.0):
                for za, zb in zip([gz0] + [z + 6.0 for z in levels[:-1]], levels):
                    B.box("glazing_bar", "black", xv - 3.0, xv + 3.0, *Y(n0, n1), za, zb)
            for phi in (30.0, 60.0, 90.0, 120.0, 150.0):
                r0, r1 = 30.0, ARCH_R - 14.0
                rm = (r0 + r1) / 2.0
                pitch = phi if phi <= 90.0 else phi - 180.0
                yy = sum(Y(n0, n1)) / 2.0
                B.obox("glazing_bar_arch", "black", xc + math.cos(math.radians(phi)) * rm, yy,
                       ZT + 3.0 + math.sin(math.radians(phi)) * rm, r1 - r0, 4.0, 6.0, 0.0, pitch)
        # stone arch mouldings round the opening on both faces (they start 14 cm inside the arch, so they also hide the
        # stepped edge of the spandrel courses), springers and a keystone outside
        nseg = 21
        for key, ri, ro, n0, n1 in (("arch_moulding", ARCH_R - 14.0, ARCH_R + 35.0, -12.0, 0.0),
                                    ("arch_moulding_inner", ARCH_R - 14.0, ARCH_R + 20.0, SIDE_T, SIDE_T + 8.0)):
            yy = sum(Y(n0, n1)) / 2.0
            chord = 2.0 * ro * math.sin(math.radians(90.0 / nseg))
            rm = (ri + ro) / 2.0
            for k in range(nseg):
                phi = 180.0 * (k + 0.5) / nseg
                if key == "arch_moulding" and k == nseg // 2:
                    B.box("arch_keystone", "stone", xc - 32.0, xc + 32.0, *Y(-18.0, 0.0), ZT + ri, ZT + ARCH_R + 60.0)
                    continue
                B.obox(key, "stone", xc + math.cos(math.radians(phi)) * rm, yy,
                       ZT + math.sin(math.radians(phi)) * rm, chord, n1 - n0, ro - ri, 0.0, phi - 90.0)
        for a, b in ((s - 35.0, s), (s + WIN_W, s + WIN_W + 35.0)):
            B.box("arch_springer", "stone", a, b, *Y(-12.0, 0.0), ZT - 30.0, ZT)
        count("arched_windows")


def build_doorway(s, Y, d):
    """A 5 m doorway: black frame, centre post and transom, four tall glass doors held open into the hall."""
    B.box("doorway_threshold", "granite", s, s + WIN_W, *Y(0.0, SIDE_T), FT - 2.0, FT)
    for a, b in ((s, s + 10.0), (s + 245.0, s + 255.0), (s + WIN_W - 10.0, s + WIN_W)):
        B.box("door_frame", "black", a, b, *Y(30.0, 50.0), FT, FT + DOOR_H)
    B.box("door_frame", "black", s, s + WIN_W, *Y(30.0, 50.0), FT + DOOR_H, FT + DOOR_H + 25.0)
    for h in (s + 10.0, s + 241.0, s + 255.0, s + 486.0):
        # leaf turned 90 degrees inward against the frame: 4 cm stiles and rails round a glass panel
        y0, y1 = Y(50.0, 168.0)
        ya, yb = sorted((y0, y1))
        B.box("door_leaf_frame", "black", h, h + 4.0, ya, ya + 4.0, FT + 2.0, FT + DOOR_H - 5.0)
        B.box("door_leaf_frame", "black", h, h + 4.0, yb - 4.0, yb, FT + 2.0, FT + DOOR_H - 5.0)
        B.box("door_leaf_frame", "black", h, h + 4.0, ya + 4.0, yb - 4.0, FT + 2.0, FT + 14.0)
        B.box("door_leaf_frame", "black", h, h + 4.0, ya + 4.0, yb - 4.0, FT + DOOR_H - 15.0, FT + DOOR_H - 5.0)
        B.box("door_leaf_glass", "glass", h + 1.4, h + 2.6, ya + 4.0, yb - 4.0, FT + 14.0, FT + DOOR_H - 15.0)
        B.box("door_pull", "steel", h - 3.0 if h > s + 250.0 else h + 4.0, h if h > s + 250.0 else h + 7.0,
              ya + 90.0, ya + 94.0, FT + 90.0, FT + 200.0)
    yt = sum(Y(29.0, 29.5)) / 2.0                         # just proud of the transom's outer face
    text("arrivals_%d" % int(s), "ARRIVALS", s + WIN_W / 2.0, yt, FT + DOOR_H + 12.0, -90.0 if d > 0 else 90.0, 18.0)
    count("doorways")


def side_wall(cx, cy, xo, d):
    """A short end wall: six full-height stone fins with glass between (sill, transom caps, stone head band)."""
    ys0, ys1 = cy + HY0 + SIDE_T, cy + HY1 - SIDE_T

    def X(n0, n1):
        return xo + d * n0, xo + d * n1

    fins = [ys0 + 40.0 + k * (ys1 - ys0 - 80.0) / 5.0 for k in range(6)]
    for yf in fins:
        B.box("side_fin", "stone", *X(0.0, SIDE_T), yf - 40.0, yf + 40.0, FT - 2.0, W_TOP)
        B.box("side_fin_face", "stone", *X(-15.0, 0.0), yf - 30.0, yf + 30.0, FT, W_TOP - 80.0)
    for a, b in zip(fins[:-1], fins[1:]):
        a, b = a + 40.0, b - 40.0
        B.box("window_sill", "stone", *X(0.0, SIDE_T), a, b, FT - 2.0, SILL)
        B.box("side_head", "stone", *X(0.0, SIDE_T), a, b, W_TOP - 60.0, W_TOP)
        B.box("window_glass", "glass", *X(38.8, 41.2), a, b, SILL, W_TOP - 60.0)
        levels = (FT + 400.0, FT + 800.0, FT + 1200.0, FT + 1600.0)
        for n0, n1 in ((34.8, 38.8), (41.2, 45.2)):
            for z in levels:
                B.box("glazing_bar", "black", *X(n0, n1), a, b, z, z + 6.0)
            for za, zb in zip((SILL,) + tuple(z + 6.0 for z in levels), levels + (W_TOP - 60.0,)):
                B.box("glazing_bar", "black", *X(n0, n1), (a + b) / 2.0 - 3.0, (a + b) / 2.0 + 3.0, za, zb)
    # the cornice and parapet run along it too
    B.box("cornice_bed", "stone", *X(-25.0, 0.0), cy + HY0, cy + HY1, W_TOP - 80.0, W_TOP - 50.0)
    B.box("cornice", "stone", *X(-60.0, 0.0), cy + HY0, cy + HY1, W_TOP - 50.0, W_TOP + 10.0)


def build_portico(cx, cy):
    y0 = cy + PORT_Y0
    yf = cy + HY0
    # deck and two granite steps up from the plaza
    B.box("podium", "granite", cx - PORT_X, cx + PORT_X, y0, yf - 100.0, FLOOR_Z - 3.0, FT - 2.0)
    B.box("portico_step", "granite", cx - PORT_X, cx + PORT_X, y0 - 60.0, y0 - 30.0, FLOOR_Z - 3.0, FLOOR_Z + 20.0)
    B.box("portico_step", "granite", cx - PORT_X, cx + PORT_X, y0 - 30.0, y0, FLOOR_Z - 3.0, FLOOR_Z + 40.0)
    # five columns: square plinth, torus, shaft, echinus and abacus
    zc = ENT0 - 40.0
    for k in range(5):
        x = cx + (k - 2) * 700.0
        y = y0 + 130.0
        B.box("column_plinth", "stone", x - 75.0, x + 75.0, y - 75.0, y + 75.0, FT, FT + 30.0)
        B.cyl("column_torus", "stone", x, y, FT + 30.0, FT + 45.0, 140.0)
        B.cyl("column_shaft", "stone", x, y, FT + 45.0, zc, 120.0)
        B.cyl("column_echinus", "stone", x, y, zc, zc + 20.0, 140.0)
        B.box("column_abacus", "stone", x - 80.0, x + 80.0, y - 80.0, y + 80.0, zc + 20.0, ENT0)
        count("columns")
    # entablature block over the deck, mouldings on its front and sides, roof slab, parapet
    B.box("portico_entablature", "stone", cx - PORT_X - 20.0, cx + PORT_X + 20.0, y0 + 40.0, yf, ENT0, W_TOP + 60.0)
    B.box("architrave", "stone", cx - PORT_X - 20.0, cx + PORT_X + 20.0, y0 + 30.0, y0 + 40.0, ENT0, ENT0 + 60.0)
    B.box("cornice_bed", "stone", cx - PORT_X - 20.0, cx + PORT_X + 20.0, y0 + 15.0, y0 + 40.0, W_TOP - 80.0,
          W_TOP - 50.0)
    B.box("cornice", "stone", cx - PORT_X - 80.0, cx + PORT_X + 80.0, y0 - 20.0, y0 + 40.0, W_TOP - 50.0, W_TOP + 10.0)
    for s in (-1.0, 1.0):
        xa, xb = sorted((cx + s * (PORT_X + 20.0), cx + s * (PORT_X + 80.0)))
        B.box("cornice", "stone", xa, xb, y0 + 40.0, yf - 60.0, W_TOP - 50.0, W_TOP + 10.0)
    B.box("parapet", "stone", cx - PORT_X - 20.0, cx + PORT_X + 20.0, y0 + 40.0, y0 + 80.0, W_TOP + 60.0, W_TOP + 160.0)
    B.box("parapet_coping", "stone", cx - PORT_X - 25.0, cx + PORT_X + 25.0, y0 + 35.0, y0 + 85.0, W_TOP + 160.0,
          W_TOP + 170.0)
    for s in (-1.0, 1.0):
        # side parapets run back onto the hall roof to meet its own parapet
        xa, xb = sorted((cx + s * (PORT_X - 20.0), cx + s * (PORT_X + 20.0)))
        B.box("parapet", "stone", xa, xb, y0 + 80.0, yf + 40.0, W_TOP + 60.0, W_TOP + 160.0)
        xa, xb = sorted((cx + s * (PORT_X - 25.0), cx + s * (PORT_X + 25.0)))
        B.box("parapet_coping", "stone", xa, xb, y0 + 85.0, yf + 45.0, W_TOP + 160.0, W_TOP + 170.0)
    text("portico_name", "PORT OF ENTRY", cx, y0 + 36.0, (ENT0 + 60.0 + W_TOP - 80.0) / 2.0, -90.0, 115.0)
    # lit soffit
    for k in range(4):
        for yy in (y0 + 300.0, y0 + 500.0):
            x = cx + (k - 1.5) * 700.0
            B.cyl("portico_downlight", "led", x, yy, ENT0 - 1.0, ENT0, 30.0)
    for k in range(3):
        LIGHTS.append(("portico_light_%d" % k, cx + (k - 1) * 900.0, y0 + 350.0, ENT0 - 80.0, (1.0, 0.96, 0.9), 900.0,
                       1500.0))


def clock(face_x, face_y, normal_yaw, zc):
    """A lit clock on a tower face (outer face point face_x, face_y; normal_yaw points outward): black rim, white dial,
    twelve hour marks, hands at nine o'clock."""
    f = Frame(face_x, face_y, normal_yaw)            # local x outward from the face, ly along it
    f.disc("clock_rim", "black", 3.0, 0.0, zc, 440.0, 6.0, 0.0)
    f.disc("clock_dial", "dial", 7.0, 0.0, zc, 400.0, 2.0, 0.0)
    for k in range(12):
        th = math.radians(30.0 * k)
        ly, lz = math.sin(th) * 170.0, math.cos(th) * 170.0
        big = k % 3 == 0
        sy, sz = (10.0, 32.0) if big and k % 6 == 0 else ((32.0, 10.0) if big else (14.0, 14.0))
        x, y = f.pt(8.5, ly)
        B.obox("clock_mark", "black", x, y, zc + lz, 1.0, sy, sz, normal_yaw)
    x, y = f.pt(9.5, -55.0)
    B.obox("clock_hand", "black", x, y, zc, 1.0, 120.0, 12.0, normal_yaw)        # hour hand, along the face
    x, y = f.pt(10.5, 0.0)
    B.obox("clock_hand", "black", x, y, zc + 75.0, 1.0, 8.0, 160.0, normal_yaw)  # minute hand, up
    f.disc("clock_boss", "black", 12.0, 0.0, zc, 24.0, 2.0, 0.0)


def build_tower(cx, cy):
    x0, x1, y0, y1 = cx + TOWER[0], cx + TOWER[1], cy + TOWER[2], cy + TOWER[3]
    z0 = ROOF_TOP
    B.box("tower", "stone", x0, x1, y0, y1, z0, z0 + 1500.0)
    # string courses (front and back runs cover the corners)
    for za, zb, p in ((z0, z0 + 60.0, 15.0), (z0 + 700.0, z0 + 730.0, 10.0), (z0 + 1260.0, z0 + 1290.0, 10.0)):
        B.box("tower_course", "stone", x0 - p, x1 + p, y0 - p, y0, za, zb)
        B.box("tower_course", "stone", x0 - p, x1 + p, y1, y1 + p, za, zb)
        B.box("tower_course", "stone", x0 - p, x0, y0, y1, za, zb)
        B.box("tower_course", "stone", x1, x1 + p, y0, y1, za, zb)
    zc = z0 + 1000.0
    xm, ym = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    clock(xm, y0, -90.0, zc)
    clock(xm, y1, 90.0, zc)
    clock(x0, ym, 180.0, zc)
    clock(x1, ym, 0.0, zc)
    # cornice, glass lantern stage between stone corner posts, stepped cap, finial
    B.box("tower_cornice", "stone", x0 - 40.0, x1 + 40.0, y0 - 40.0, y1 + 40.0, z0 + 1500.0, z0 + 1540.0)
    lz0, lz1 = z0 + 1540.0, z0 + 1940.0
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            px, py = xm + sx * 250.0, ym + sy * 250.0
            B.box("tower_post", "stone", px - 50.0, px + 50.0, py - 50.0, py + 50.0, lz0, lz1)
    for s in (-1.0, 1.0):
        B.box("tower_glass", "glass", xm - 200.0, xm + 200.0, ym + s * 250.0 - 1.2, ym + s * 250.0 + 1.2, lz0, lz1)
        B.box("tower_glass", "glass", xm + s * 250.0 - 1.2, xm + s * 250.0 + 1.2, ym - 200.0, ym + 200.0, lz0, lz1)
        for o in (-1.0, 1.0):
            g0, g1 = s * 250.0 + o * 1.2, s * 250.0 + o * 5.2       # bar on each face of the glass
            B.box("glazing_bar", "black", xm - 3.0, xm + 3.0, ym + g0, ym + g1, lz0, lz1)
            B.box("glazing_bar", "black", xm + g0, xm + g1, ym - 3.0, ym + 3.0, lz0, lz1)
    B.box("tower_lantern_ceiling", "led", xm - 200.0, xm + 200.0, ym - 200.0, ym + 200.0, lz1 - 2.0, lz1)
    B.box("tower_cap", "stone", xm - 330.0, xm + 330.0, ym - 330.0, ym + 330.0, lz1, lz1 + 40.0)
    B.box("tower_cap", "stone", xm - 250.0, xm + 250.0, ym - 250.0, ym + 250.0, lz1 + 40.0, lz1 + 80.0)
    B.box("tower_cap", "stone", xm - 160.0, xm + 160.0, ym - 160.0, ym + 160.0, lz1 + 80.0, lz1 + 120.0)
    B.cyl("tower_finial", "steel", xm, ym, lz1 + 120.0, lz1 + 300.0, 14.0)
    B.cyl("tower_finial_ball", "steel", xm, ym, lz1 + 300.0, lz1 + 330.0, 34.0)
    B.cyl("tower_finial", "steel", xm, ym, lz1 + 330.0, lz1 + 380.0, 8.0)
    LIGHTS.append(("tower_lantern_light", xm, ym, lz0 + 200.0, (1.0, 0.96, 0.9), 800.0, 900.0))
    count("clock_faces", 4)


def build_roof(cx, cy):
    x0, x1, y0, y1 = cx + HX0, cx + HX1, cy + HY0, cy + HY1
    holes = [(cx + a, cx + b, cy + c, cy + e) for a, b, c, e in LANTERNS]
    for r in subtract((x0, x1, y0, y1), holes):
        B.box("roof_slab", "concrete", r[0], r[1], r[2], r[3], W_TOP, ROOF_TOP)
    tw = (cx + TOWER[0], cx + TOWER[1], cy + TOWER[2], cy + TOWER[3])
    inner = (x0 + 40.0, x1 - 40.0, y0 + 40.0, y1 - 40.0)
    kerbs = [(h[0] - 30.0, h[1] + 30.0, h[2] - 30.0, h[3] + 30.0) for h in holes]
    tw_c = (tw[0] - 15.0, tw[1] + 15.0, tw[2] - 15.0, tw[3] + 15.0)        # the tower's base course
    for r in subtract(inner, kerbs + [tw_c]):
        B.box("roof_membrane", "fer_grey", r[0], r[1], r[2], r[3], ROOF_TOP, ROOF_TOP + 2.0)
    # parapet with coping on the wall line (the portico's front covers the middle of the south one)
    B.box("parapet", "stone", x0, x1, y1 - 40.0, y1, ROOF_TOP, ROOF_TOP + 100.0)
    for a, b in ((x0, cx - PORT_X - 20.0), (cx + PORT_X + 20.0, x1)):
        B.box("parapet", "stone", a, b, y0, y0 + 40.0, ROOF_TOP, ROOF_TOP + 100.0)
    B.box("parapet", "stone", x0, x0 + 40.0, y0 + 40.0, y1 - 40.0, ROOF_TOP, ROOF_TOP + 100.0)
    B.box("parapet", "stone", x1 - 40.0, x1, y0 + 40.0, y1 - 40.0, ROOF_TOP, ROOF_TOP + 100.0)
    B.box("parapet_coping", "stone", x0 - 5.0, x1 + 5.0, y1 - 45.0, y1 + 5.0, ROOF_TOP + 100.0, ROOF_TOP + 110.0)
    for a, b in ((x0 - 5.0, cx - PORT_X - 25.0), (cx + PORT_X + 25.0, x1 + 5.0)):
        B.box("parapet_coping", "stone", a, b, y0 - 5.0, y0 + 45.0, ROOF_TOP + 100.0, ROOF_TOP + 110.0)
    B.box("parapet_coping", "stone", x0 - 5.0, x0 + 45.0, y0 + 45.0, y1 - 45.0, ROOF_TOP + 100.0, ROOF_TOP + 110.0)
    B.box("parapet_coping", "stone", x1 - 45.0, x1 + 5.0, y0 + 45.0, y1 - 45.0, ROOF_TOP + 100.0, ROOF_TOP + 110.0)
    # glass lanterns over the two roof openings: stone kerb, glass walls with bars, glass top on a rail-and-member frame
    for h in holes:
        k = (h[0] - 30.0, h[1] + 30.0, h[2] - 30.0, h[3] + 30.0)
        B.box("lantern_kerb", "stone", k[0], k[1], k[2], h[2], ROOF_TOP, ROOF_TOP + 60.0)
        B.box("lantern_kerb", "stone", k[0], k[1], h[3], k[3], ROOF_TOP, ROOF_TOP + 60.0)
        B.box("lantern_kerb", "stone", k[0], h[0], h[2], h[3], ROOF_TOP, ROOF_TOP + 60.0)
        B.box("lantern_kerb", "stone", h[1], k[1], h[2], h[3], ROOF_TOP, ROOF_TOP + 60.0)
        gz0, gz1 = ROOF_TOP + 60.0, ROOF_TOP + 260.0
        mx = [v for v in frange(h[0] + 100.0, h[1] - 50.0, 100.0)]
        for yy in (h[2] - 15.0, h[3] + 15.0):
            B.box("lantern_glass", "glass", h[0] - 15.0, h[1] + 15.0, yy - 1.2, yy + 1.2, gz0, gz1)
            for v in mx:
                B.box("glazing_bar", "black", v - 2.5, v + 2.5, yy + (1.2 if yy > h[3] else -5.2),
                      yy + (5.2 if yy > h[3] else -1.2), gz0, gz1)
        for xx in (h[0] - 15.0, h[1] + 15.0):
            B.box("lantern_glass", "glass", xx - 1.2, xx + 1.2, h[2] - 13.8, h[3] + 13.8, gz0, gz1)
        # top frame: a 12 cm perimeter rail over the wall glass and 5 cm cross members under the top bars, so the
        # glass reads clear from the hall below (the south and north rails run the full length and cover the corners)
        B.box("lantern_top_rail", "black", h[0] - 20.0, h[1] + 20.0, h[2] - 20.0, h[2] - 8.0, gz1, gz1 + 8.0)
        B.box("lantern_top_rail", "black", h[0] - 20.0, h[1] + 20.0, h[3] + 8.0, h[3] + 20.0, gz1, gz1 + 8.0)
        B.box("lantern_top_rail", "black", h[0] - 20.0, h[0] - 8.0, h[2] - 8.0, h[3] + 8.0, gz1, gz1 + 8.0)
        B.box("lantern_top_rail", "black", h[1] + 8.0, h[1] + 20.0, h[2] - 8.0, h[3] + 8.0, gz1, gz1 + 8.0)
        for v in mx:
            B.box("lantern_top_member", "black", v - 2.5, v + 2.5, h[2] - 8.0, h[3] + 8.0, gz1, gz1 + 8.0)
        B.box("lantern_top_glass", "glass", h[0] - 10.0, h[1] + 10.0, h[2] - 10.0, h[3] + 10.0, gz1 + 8.0, gz1 + 10.4)
        for v in mx:
            B.box("glazing_bar", "black", v - 2.5, v + 2.5, h[2] - 10.0, h[3] + 10.0, gz1 + 10.4, gz1 + 14.0)
        count("roof_lanterns")


def counter(x, y):
    """A welcome counter facing south (visitors on the south side, staff on the north)."""
    B.box("counter_kick", "black", x - 150.0, x + 150.0, y - 37.0, y + 37.0, FT, FT + 10.0)
    B.box("counter_body", "stone", x - 160.0, x + 160.0, y - 45.0, y + 45.0, FT + 10.0, FT + 105.0)
    B.box("counter_led", "led", x - 155.0, x + 155.0, y - 46.0, y - 45.0, FT + 96.0, FT + 100.0)
    B.box("counter_top", "black", x - 170.0, x + 170.0, y - 55.0, y + 55.0, FT + 105.0, FT + 110.0)
    for dx in (-80.0, 80.0):
        # staff monitor facing north, tablet stand facing the visitors
        B.box("counter_monitor_stand", "black", x + dx - 4.0, x + dx + 4.0, y + 8.0, y + 14.0, FT + 110.0, FT + 120.0)
        B.box("counter_monitor", "black", x + dx - 28.0, x + dx + 28.0, y + 10.0, y + 13.0, FT + 120.0, FT + 155.0)
        B.box("counter_monitor_face", "screen", x + dx - 26.0, x + dx + 26.0, y + 13.0, y + 14.0, FT + 122.0,
              FT + 153.0)
        B.box("counter_tablet_stand", "steel", x + dx - 3.0, x + dx + 3.0, y - 38.0, y - 32.0, FT + 110.0, FT + 124.0)
        B.box("counter_tablet", "black", x + dx - 14.0, x + dx + 14.0, y - 41.0, y - 38.0, FT + 124.0, FT + 144.0)
        B.box("counter_tablet_face", "screen", x + dx - 12.0, x + dx + 12.0, y - 42.0, y - 41.0, FT + 126.0,
              FT + 142.0)
        chair(x + dx, y + 100.0, -90.0, FT)
    # queue posts with belts in front, two lanes
    for px in (x - 120.0, x, x + 120.0):
        for py in (y - 180.0, y - 420.0):
            B.cyl("queue_post_base", "black", px, py, FT, FT + 3.0, 34.0)
            B.cyl("queue_post", "steel", px, py, FT + 3.0, FT + 95.0, 6.0)
        B.box("queue_belt", "navy", px - 1.0, px + 1.0, y - 417.0, y - 183.0, FT + 84.0, FT + 90.0)
    count("counters")


def build_interior(cx, cy, rng):
    x0, x1, y0, y1 = cx + HX0, cx + HX1, cy + HY0, cy + HY1
    # podium (granite, 1 m round the hall) and polished floor slabs on it, inside and round the walls
    B.box("podium", "granite", x0 - 100.0, x1 + 100.0, y0 - 100.0, y1 + 100.0, FLOOR_Z - 3.0, FT - 2.0)
    regions = [(x0 + SIDE_T, x1 - SIDE_T, y0 + SIDE_T, y1 - SIDE_T)]
    regions += [(x0 - 100.0, x1 + 100.0, y0 - 100.0, y0), (x0 - 100.0, x1 + 100.0, y1, y1 + 100.0),
                (x0 - 100.0, x0, y0, y1), (x1, x1 + 100.0, y0, y1)]
    regions += [(cx - PORT_X, cx + PORT_X, cy + PORT_Y0, y0 - 100.0)]
    for r in regions:
        floor_slabs(*r)
    # roof beams over each pier line, drum pendants, interior lights
    for i in range(1, N_WIN):
        bx = x0 + PIER_W / 2.0 + i * (WIN_W + PIER_W)
        B.box("roof_beam", "concrete", bx - 30.0, bx + 30.0, y0 + SIDE_T, y1 - SIDE_T, W_TOP - 120.0, W_TOP)
    for i in (1, 2, 4, 5):
        bx = x0 + PIER_W / 2.0 + i * (WIN_W + PIER_W)
        for yy in (cy + 1850.0, cy + 3000.0):
            B.cyl("pendant_cable", "black", bx, yy, FT + 960.0, W_TOP - 120.0, 1.5)
            B.cyl("pendant_drum", "stone", bx, yy, FT + 900.0, FT + 960.0, 140.0)
            B.cyl("pendant_diffuser", "lamp", bx, yy, FT + 898.0, FT + 900.0, 130.0)
            LIGHTS.append(("hall_light_%d_%d" % (i, int(yy - cy)), bx, yy, FT + 850.0, (1.0, 0.96, 0.9), 2500.0,
                           2200.0))
    # welcome counters, each with a numbered sign on a post at its back edge, and the welcome banner behind them
    for k, dx in enumerate(COUNTERS):
        x, y = cx + dx, cy + CY_DESK
        counter(x, y)
        B.box("counter_sign_post", "steel", x - 3.0, x + 3.0, y + 37.0, y + 43.0, FT + 110.0, FT + 250.0)
        B.box("counter_sign", "black", x - 40.0, x + 40.0, y + 36.0, y + 44.0, FT + 250.0, FT + 300.0)
        text("counter_number_%d" % (k + 1), str(k + 1), x, y + 35.0, FT + 275.0, -90.0, 36.0)
    B.box("welcome_banner", "banner", cx - 700.0, cx + 700.0, cy + 3200.0, cy + 3206.0, FT + 600.0, FT + 820.0)
    for sx in (-650.0, 650.0):
        B.cyl("welcome_banner_cable", "steel", cx + sx, cy + 3203.0, FT + 820.0, W_TOP, 1.0)
    text("welcome_title", "WELCOME", cx, cy + 3197.0, FT + 740.0, -90.0, 90.0)
    text("welcome_sub", "PLEASE FILL OUT YOUR INFORMATION AT ANY DESK", cx, cy + 3197.0, FT + 650.0, -90.0, 24.0,
         (200, 225, 245))
    # double-sided benches at both ends (seats facing in and out, a stone back between)
    for s in (-1.0, 1.0):
        xb = cx + s * 1850.0
        for yb in (1700.0, 2250.0, 2800.0, 3350.0):
            y = cy + yb
            B.box("hall_bench_back", "stone", xb - 6.0, xb + 6.0, y - 120.0, y + 120.0, FT + 38.0, FT + 90.0)
            for o in (-1.0, 1.0):
                xa, xb2 = sorted((xb + o * 6.0, xb + o * 56.0))
                B.box("hall_bench_seat", "stone", xa, xb2, y - 120.0, y + 120.0, FT + 38.0, FT + 46.0)
            for ly in (-100.0, 100.0):
                B.box("hall_bench_leg", "black", xb - 50.0, xb + 50.0, y + ly - 4.0, y + ly + 4.0, FT, FT + 38.0)
            count("benches")
    for px, py in ((-1000.0, 3550.0), (1000.0, 3550.0), (-1850.0, 1420.0), (1850.0, 1420.0)):
        palm_planter(cx + px, cy + py, FT, rng, size=240.0, key="hall_planter")


def floor_slabs(x0, x1, y0, y1, size=100.0):
    """Polished white stone floor slabs on a 1 m world grid (so every region lines up) with 4 mm joints over the
    granite."""
    xs = [x0] + [v for v in (x0 + (size - (x0 % size)) + k * size for k in range(int((x1 - x0) // size) + 2))
                 if x0 < v < x1] + [x1]
    ys = [y0] + [v for v in (y0 + (size - (y0 % size)) + k * size for k in range(int((y1 - y0) // size) + 2))
                 if y0 < v < y1] + [y1]
    for i in range(len(xs) - 1):
        a0 = xs[i] + (0.2 if i > 0 else 0.0)
        a1 = xs[i + 1] - (0.2 if i < len(xs) - 2 else 0.0)
        for j in range(len(ys) - 1):
            b0 = ys[j] + (0.2 if j > 0 else 0.0)
            b1 = ys[j + 1] - (0.2 if j < len(ys) - 2 else 0.0)
            if a1 - a0 > 0.3 and b1 - b0 > 0.3:
                B.box("hall_floor", "stone", a0, a1, b0, b1, FT - 2.0, FT)


def build_hall(cx, cy, rng):
    build_interior(cx, cy, rng)
    facade(cx, cy + HY0, 1.0, True)
    facade(cx, cy + HY1, -1.0, False)
    side_wall(cx, cy, cx + HX0, 1.0)
    side_wall(cx, cy, cx + HX1, -1.0)
    build_portico(cx, cy)
    build_roof(cx, cy)
    build_tower(cx, cy)


# ------------------------------------------------------------------ piers and ferries
def pier(name, px0, px1, py0, py1, along_y, berth):
    """A concrete pier on steel piles with headstocks, a jointed deck, black fenders and bollards along the berth edge
    ("W", "E" or "S"), a railing on the far edge and the outer end, and two lamps."""
    B.box("pier_deck", "concrete", px0, px1, py0, py1, PIER_BOT, FLOOR_Z - 2.0)
    L0, L1 = (py0, py1) if along_y else (px0, px1)
    n = max(1, int(round((L1 - L0) / 300.0)))
    for k in range(n):
        a0 = L0 + (L1 - L0) * k / n + (0.5 if k > 0 else 0.0)
        a1 = L0 + (L1 - L0) * (k + 1) / n - (0.5 if k < n - 1 else 0.0)
        if along_y:
            B.box("pier_topping", "pave", px0, px1, a0, a1, FLOOR_Z - 2.0, FLOOR_Z)
        else:
            B.box("pier_topping", "pave", a0, a1, py0, py1, FLOOR_Z - 2.0, FLOOR_Z)
    # piles in pairs with a headstock beam across under the deck
    for v in frange(L0 + 300.0, L1 - 150.0, 600.0):
        if along_y:
            pts = [(px0 + 120.0, v), (px1 - 120.0, v)]
            B.box("pier_headstock", "concrete", px0 + 60.0, px1 - 60.0, v - 35.0, v + 35.0, PIER_BOT - 50.0, PIER_BOT)
        else:
            pts = [(v, py0 + 120.0), (v, py1 - 120.0)]
            B.box("pier_headstock", "concrete", v - 35.0, v + 35.0, py0 + 60.0, py1 - 60.0, PIER_BOT - 50.0, PIER_BOT)
        for x, y in pts:
            B.cyl("pier_pile", "steel", x, y, seabed_at(x, y) - 100.0, PIER_BOT - 50.0, 80.0)
            count("piles")
    # berth edge: fenders hung on the deck face, bollards on the deck; railing along the far edge and the end
    far_end = py0 if along_y else px1
    for v in frange(L0 + 150.0, L1 - 100.0, 300.0):
        if berth == "W":
            B.box("pier_fender", "rubber", px0 - 25.0, px0, v - 15.0, v + 15.0, WATER_Z - 15.0, FLOOR_Z - 5.0)
        elif berth == "E":
            B.box("pier_fender", "rubber", px1, px1 + 25.0, v - 15.0, v + 15.0, WATER_Z - 15.0, FLOOR_Z - 5.0)
        else:
            B.box("pier_fender", "rubber", v - 15.0, v + 15.0, py0 - 25.0, py0, WATER_Z - 15.0, FLOOR_Z - 5.0)
    for v in frange(L0 + 300.0, L1 - 100.0, 900.0):
        x, y = {"W": (px0 + 40.0, v + 150.0), "E": (px1 - 40.0, v + 150.0), "S": (v + 150.0, py0 + 40.0)}[berth]
        B.cyl("pier_bollard_base", "black", x, y, FLOOR_Z, FLOOR_Z + 6.0, 44.0)
        B.cyl("pier_bollard", "black", x, y, FLOOR_Z + 6.0, FLOOR_Z + 42.0, 30.0)
        B.cyl("pier_bollard_cap", "black", x, y, FLOOR_Z + 42.0, FLOOR_Z + 50.0, 40.0)
    if along_y:
        xr = px1 - 10.0 if berth == "W" else px0 + 10.0
        railing_run("pier_rail", xr, py1 - 20.0, xr, far_end + 10.0, FLOOR_Z)
        # the end rail stops 5 cm short of the side rail's corner post, under its top rail
        ea, eb = (px0 + 10.0, xr - 5.0) if berth == "W" else (xr + 5.0, px1 - 10.0)
        railing_run("pier_rail", ea, far_end + 10.0, eb, far_end + 10.0, FLOOR_Z)
        lamps = [(xr - (20.0 if berth == "W" else -20.0), v) for v in (py0 + 600.0, (py0 + py1) / 2.0 + 300.0)]
    else:
        railing_run("pier_rail", px0 + 20.0, py1 - 10.0, far_end - 10.0, py1 - 10.0, FLOOR_Z)
        railing_run("pier_rail", far_end - 10.0, py0 + 10.0, far_end - 10.0, py1 - 15.0, FLOOR_Z)
        lamps = [(v, py1 - 30.0) for v in ((px0 + px1) / 2.0 - 300.0, px1 - 600.0)]
    for k, (x, y) in enumerate(lamps):
        lantern_post("%s_lamp_%d" % (name, k), x, y, FLOOR_Z, h=400.0)
    count("piers")


def gangway(x0, y0, x1, y1, z0, z1, lip=60.0):
    """A steel gangway from (x0, y0) on a pier at z0 up to the ferry's side at (x1, y1) at z1, its underside on that
    line, with handrails and a flat steel lip running lip cm on over the ferry's deck; along x or along y."""
    run = math.hypot(x1 - x0, y1 - y0)
    length = math.hypot(run, z1 - z0)
    ang = math.degrees(math.atan2(z1 - z0, run))
    along_x = abs(x1 - x0) > abs(y1 - y0)
    sgn = 1.0 if (x1 - x0 if along_x else y1 - y0) > 0 else -1.0
    yaw = (0.0 if sgn > 0 else 180.0) if along_x else (90.0 if sgn > 0 else -90.0)
    mx, my, mz = (x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0
    B.obox("gangway_deck", "fer_steel", mx, my, mz + 2.5, length, 110.0, 5.0, yaw, ang)
    if along_x:
        B.box("gangway_lip", "fer_steel", x1, x1 + sgn * lip, y1 - 55.0, y1 + 55.0, z1, z1 + 5.0)
    else:
        B.box("gangway_lip", "fer_steel", x1 - 55.0, x1 + 55.0, y1, y1 + sgn * lip, z1, z1 + 5.0)
    for o in (-55.0, 55.0):
        ox, oy = (0.0, o) if along_x else (o, 0.0)
        B.obox("gangway_rail", "fer_steel", mx + ox, my + oy, mz + 103.0, length, 4.0, 4.0, yaw, ang)
        for t in (-0.4, 0.0, 0.4):
            px = mx + ox + (t * run * sgn if along_x else 0.0)
            py = my + oy + (0.0 if along_x else t * run * sgn)
            B.obox("gangway_post", "fer_steel", px, py, mz + t * (z1 - z0) + 53.0, 3.0, 3.0, 96.0)
    count("gangways")


def ferry(name, ox, oy, yaw):
    """A sleek white passenger ferry, about 33 m, floating with an 80 cm draft (local x forward)."""
    f = Frame(ox, oy, yaw)
    hb, ht = F_HB, F_HT
    # hull: a box and a rounded (elliptical) bow, black boot-top and navy sheer stripes. The bow is one elliptical
    # cylinder whose back half sits inside the hull box; its top is 0.5 cm under the deck and its keel 0.5 cm over the
    # box's, so no faces coincide.
    f.box("ferry_hull", "fer_white", F_X0, F_X1, -F_BEAM, F_BEAM, hb, ht)
    f.cyl("ferry_hull_bow", "fer_white", F_X1, 0.0, hb + 0.5, ht - 0.5, 2.0 * F_BOW, 2.0 * F_BEAM)
    for mat, za, zb in (("black", WATER_Z - 15.0, WATER_Z + 12.0), ("navy", ht - 50.0, ht - 32.0)):
        for s in (-1.0, 1.0):
            f.box("ferry_stripe", mat, F_X0, F_X1, s * F_BEAM, s * (F_BEAM + 2.0), za, zb)
        bow_band(f, mat, za, zb)
        f.box("ferry_stripe", mat, F_X0 - 2.0, F_X0, -F_BEAM - 2.0, F_BEAM + 2.0, za, zb)
    f.box("ferry_transom_step", "fer_grey", F_X0 - 60.0, F_X0, -300.0, 300.0, WATER_Z + 15.0, WATER_Z + 30.0)
    # main saloon: white walls, a continuous window band with black mullions, glass front, aft doors
    sx0, sx1, sw = -1150.0, 900.0, 330.0
    f.box("ferry_saloon", "fer_white", sx0, sx1, -sw, sw, ht, ht + 260.0)
    for s in (-1.0, 1.0):
        f.box("ferry_window", "fer_glass", sx0 + 50.0, sx1 - 40.0, s * sw, s * (sw + 2.0), ht + 90.0, ht + 220.0)
        for v in frange(sx0 + 50.0, sx1 - 39.0, 140.0):
            f.box("ferry_mullion", "black", v - 3.0, v + 3.0, s * (sw + 2.0), s * (sw + 5.0), ht + 90.0, ht + 220.0)
    f.box("ferry_window", "fer_glass", sx1, sx1 + 2.0, -sw + 30.0, sw - 30.0, ht + 90.0, ht + 220.0)
    f.box("ferry_door", "fer_glass", sx0 - 2.0, sx0, -100.0, 100.0, ht + 5.0, ht + 215.0)
    # upper deck, upper saloon, wheelhouse, stacks, mast
    u0 = ht + 260.0
    f.box("ferry_upper_deck", "fer_white", sx0 - 50.0, sx1 + 50.0, -360.0, 360.0, u0, u0 + 15.0)
    uz = u0 + 15.0
    f.box("ferry_upper_saloon", "fer_white", -700.0, 650.0, -300.0, 300.0, uz, uz + 230.0)
    for s in (-1.0, 1.0):
        f.box("ferry_window", "fer_glass", -650.0, 610.0, s * 300.0, s * 302.0, uz + 80.0, uz + 200.0)
        for v in frange(-650.0, 611.0, 140.0):
            f.box("ferry_mullion", "black", v - 3.0, v + 3.0, s * 302.0, s * 305.0, uz + 80.0, uz + 200.0)
    f.box("ferry_window", "fer_glass", 650.0, 652.0, -270.0, 270.0, uz + 80.0, uz + 200.0)
    rz = uz + 230.0
    f.box("ferry_upper_roof", "fer_white", -750.0, 700.0, -320.0, 320.0, rz, rz + 10.0)
    f.box("ferry_wheelhouse", "fer_white", 300.0, 650.0, -220.0, 220.0, rz + 10.0, rz + 200.0)
    for s in (-1.0, 1.0):
        f.box("ferry_window", "fer_glass", 330.0, 620.0, s * 220.0, s * 222.0, rz + 95.0, rz + 180.0)
    f.box("ferry_window", "fer_glass", 650.0, 652.0, -200.0, 200.0, rz + 95.0, rz + 180.0)
    f.box("ferry_wheelhouse_roof", "fer_white", 280.0, 680.0, -240.0, 240.0, rz + 200.0, rz + 210.0)
    f.cyl("ferry_mast", "fer_steel", 450.0, 0.0, rz + 210.0, rz + 330.0, 10.0)
    f.box("ferry_radar", "black", 420.0, 480.0, -90.0, 90.0, rz + 330.0, rz + 342.0)
    f.cyl("ferry_mast", "fer_steel", 450.0, 0.0, rz + 342.0, rz + 400.0, 6.0)
    f.cyl("ferry_mast_light", "lamp", 450.0, 0.0, rz + 400.0, rz + 412.0, 12.0)
    for s in (-1.0, 1.0):
        f.box("ferry_stack", "fer_grey", -640.0, -560.0, s * 150.0 - 25.0, s * 150.0 + 25.0, rz + 10.0, rz + 120.0)
        f.box("ferry_stack_top", "black", -640.0, -560.0, s * 150.0 - 25.0, s * 150.0 + 25.0, rz + 120.0, rz + 135.0)
    # stainless rails: upper deck all round; main deck along both sides (open at midships for the gangway), bow, stern
    rail_top = uz + 100.0
    edges = [((sx0 - 45.0, -355.0), (sx1 + 45.0, -355.0)), ((sx0 - 45.0, 355.0), (sx1 + 45.0, 355.0)),
             ((sx1 + 45.0, -355.0), (sx1 + 45.0, 355.0)), ((sx0 - 45.0, -355.0), (sx0 - 45.0, 355.0))]
    for k, ((ax, ay), (bx, by)) in enumerate(edges):
        # a closed rectangle: the long rails carry the corner posts and run over the corners, the end rails fit between
        ferry_rail(f, ax, ay, bx, by, uz, rail_top, first=k < 2, last=k < 2, ext=2.0 if k < 2 else -2.0)
    for s in (-1.0, 1.0):
        ferry_rail(f, F_X0 + 40.0, s * 392.0, -110.0, s * 392.0, ht, ht + 100.0)
        ferry_rail(f, 110.0, s * 392.0, F_X1, s * 392.0, ht, ht + 100.0)
    ferry_rail(f, F_X0 + 8.0, -392.0, F_X0 + 8.0, 392.0, ht, ht + 100.0)
    # bow rail following the ellipse; the side rails carry its two end posts, each joint post is drawn once
    pts = [(F_X1 + (F_BOW - 12.0) * math.cos(math.radians(a)), (F_BEAM - 8.0) * math.sin(math.radians(a)))
           for a in range(-90, 91, 15)]
    for k, ((ax, ay), (bx, by)) in enumerate(zip(pts[:-1], pts[1:])):
        ferry_rail(f, ax, ay, bx, by, ht - 0.5, ht + 100.0, first=False, last=k < len(pts) - 2)
    # life rings on the upper rail
    for s in (-1.0, 1.0):
        for lx in (-500.0, 300.0):
            f.disc("ferry_lifering", "red", lx, s * 362.0, uz + 60.0, 70.0, 8.0, 90.0)
            f.disc("ferry_lifering_hole", "fer_white", lx, s * 367.0, uz + 60.0, 40.0, 2.0, 90.0)
    for s in (-1.0, 1.0):
        x, y = f.pt(700.0, s * (F_BEAM + 4.0))
        text(name.lower().replace(" ", "_") + ("_port" if s > 0 else "_stbd"), name, x, y, ht - 75.0,
             yaw + (90.0 if s > 0 else -90.0), 40.0, (20, 30, 60))
    count("ferries")


def bow_band(f, mat, za, zb, n=12):
    """A 2 cm stripe round the elliptical bow, as n plates on its outline (local frame)."""
    pts = [(F_X1 + (F_BOW + 1.0) * math.cos(math.radians(a)), (F_BEAM + 1.0) * math.sin(math.radians(a)))
           for a in [-90.0 + 180.0 * k / n for k in range(n + 1)]]
    for (ax, ay), (bx, by) in zip(pts[:-1], pts[1:]):
        x, y = f.pt((ax + bx) / 2.0, (ay + by) / 2.0)
        B.obox("ferry_stripe_bow", mat, x, y, (za + zb) / 2.0, math.hypot(bx - ax, by - ay) + 1.0, 2.0, zb - za,
               f.yaw + math.degrees(math.atan2(by - ay, bx - ax)))


def ferry_rail(f, ax, ay, bx, by, z0, z1, first=True, last=True, ext=1.5):
    """A stainless rail on a ferry (local frame): posts about 1.2 m apart, a top rail over them running ext past each
    end, and a mid wire between the posts. first/last False leave out an end post that a joining rail already has."""
    L = math.hypot(bx - ax, by - ay)
    if L < 5.0:
        return
    n = max(1, int(round(L / 120.0)))
    ux, uy = (bx - ax) / L, (by - ay) / L
    yaw_l = f.yaw + math.degrees(math.atan2(uy, ux))
    for k in range(0 if first else 1, n + 1 if last else n):
        x, y = f.pt(ax + ux * L * k / n, ay + uy * L * k / n)
        B.cyl("ferry_rail_post", "fer_steel", x, y, z0, z1 - 3.0, 3.5)
    mx, my = f.pt((ax + bx) / 2.0, (ay + by) / 2.0)
    B.obox("ferry_rail", "fer_steel", mx, my, z1 - 1.5, L + 2.0 * ext, 4.0, 3.0, yaw_l)
    seg = L / n
    for k in range(n):
        x, y = f.pt(ax + ux * seg * (k + 0.5), ay + uy * seg * (k + 0.5))
        B.obox("ferry_rail_wire", "fer_steel", x, y, (z0 + z1) / 2.0, seg - 3.5, 1.0, 1.0, yaw_l)


def ferry_box(ox, oy, yaw):
    f = Frame(ox, oy, yaw)
    pts = [f.pt(lx, ly) for lx in (F_X0 - 60.0, F_X1 + F_BOW) for ly in (-F_BEAM - 5.0, F_BEAM + 5.0)]
    return (min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts))


def build_piers_and_ferries(cx, cy):
    """Two piers off the south face, each with a ferry moored on its outer side and a gangway across."""
    py0, py1 = cy - 8100.0, cy - ISL_HY
    names = ("ARRIVAL ONE", "ARRIVAL TWO")
    for k, (a, b) in enumerate(PIER_X):
        berth = "W" if a < 0 else "E"
        pier("pier_%s" % ("w" if a < 0 else "e"), cx + a, cx + b, py0, py1, True, berth)
        s = -1.0 if a < 0 else 1.0
        fx = cx + (a if a < 0 else b) + s * (F_BEAM + 100.0)
        fy = cy - 6500.0
        ferry(names[k], fx, fy, 90.0)
        edge = cx + (a if a < 0 else b)
        gangway(edge - s * 150.0, fy, fx - s * F_BEAM, fy, FLOOR_Z, F_HT)


def build_mainland():
    x0, x1, y0, y1 = MAIN_PIER
    if not CLEAR.is_clear(x0, x1, y0, y1, -3800.0, -3150.0, margin=0.0, what="mainland pier"):
        count("mainland_skipped")
        return
    if not CLEAR.commit():
        count("mainland_skipped")
        return
    pier("pier_mainland", x0, x1, y0, y1, False, "S")
    fx, fy, fyaw = MAIN_FERRY
    fb = ferry_box(fx, fy, fyaw)
    if CLEAR.is_clear(fb[0], fb[1], fb[2], fb[3], -3850.0, -2650.0, margin=50.0, what="mainland ferry") \
            and CLEAR.commit():
        ferry("CITY LINK", fx, fy, fyaw)
        gangway(fx, y0 + 150.0, fx, fy + F_BEAM, FLOOR_Z, F_HT)        # at the ferry's midship rail gap
    else:
        count("mainland_skipped")


def build_island(cx, cy, rng):
    holes = [(cx + HX0 - 100.0, cx + HX1 + 100.0, cy + HY0 - 100.0, cy + HY1 + 100.0),
             (cx - PORT_X, cx + PORT_X, cy + PORT_Y0 - 60.0, cy + HY0 - 100.0)]
    island_core(cx, cy, holes)
    seawall(cx, cy)
    plaza_paving(cx, cy, holes)
    build_plaza(cx, cy, rng)
    build_hall(cx, cy, rng)
    build_piers_and_ferries(cx, cy)


# ------------------------------------------------------------------ the search
def surface_boxes():
    """Plan boxes of every mesh above the water that is too thin to count as an obstacle (piers, decks, slabs, pads).
    city_clear skips anything under 40 cm thick, so a thin pier deck would otherwise pass. Terrain is left out, as in
    city_clear. Instanced meshes are left to city_clear, whose boxes already cover them."""
    out = []
    for a in eas.get_all_level_actors():
        label = a.get_actor_label()
        if label.startswith(PREFIX):
            continue
        if a.get_class().get_name().startswith(SKIP_CLASSES) or "HLOD" in label:
            continue
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            if not c.is_visible() or isinstance(c, unreal.InstancedStaticMeshComponent):
                continue
            o, e = unreal.SystemLibrary.get_component_bounds(c)[:2]
            if 2 * e.x > TERRAIN_SPAN and 2 * e.y > TERRAIN_SPAN:
                continue
            if o.z + e.z <= WATER_Z + 5.0:
                continue
            out.append((o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y, label))
    log("port_entry: %d above-water surfaces noted for the ring check" % len(out))
    return out


def plan_hit(q, surfaces):
    for x0, x1, y0, y1, label in surfaces:
        if q[0] < x1 and x0 < q[1] and q[2] < y1 and y0 < q[3]:
            return label
    return None


def in_water(x, y):
    return any(r[0] <= x <= r[1] and r[2] <= y <= r[3] for r in city_clear.WATER)


def water_all_round(bx0, bx1, by0, by1, step=2000.0):
    nx = int((bx1 - bx0) // step)
    ny = int((by1 - by0) // step)
    xs = [bx0 + i * step for i in range(nx + 1)] + [bx1]
    ys = [by0 + j * step for j in range(ny + 1)] + [by1]
    pts = [(x, by0) for x in xs] + [(x, by1) for x in xs] + [(bx0, y) for y in ys] + [(bx1, y) for y in ys]
    return all(in_water(x, y) for x, y in pts)


def find_site(surfaces):
    x0, x1, y0, y1 = DP.PORT_SEARCH
    mx, my = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    cands = [(x0 + i * SEARCH_STEP, y0 + j * SEARCH_STEP)
             for i in range(int((x1 - x0) // SEARCH_STEP) + 1)
             for j in range(int((y1 - y0) // SEARCH_STEP) + 1)]
    cands.sort(key=lambda p: math.hypot(p[0] - mx, p[1] - my))
    why = {}
    checked = 0
    for cx, cy in cands:
        checked += 1
        bx0, bx1 = cx - ISL_HX - BUF, cx + ISL_HX + BUF
        by0, by1 = cy - ISL_HY - BUF, cy + ISL_HY + BUF
        if not water_all_round(bx0, bx1, by0, by1):
            why["not open water all round"] = why.get("not open water all round", 0) + 1
            continue
        hit = plan_hit((bx0, bx1, by0, by1), surfaces)
        if hit:
            key = "shore, pad or pier: " + hit
            why[key] = why.get(key, 0) + 1
            continue
        hit = CLEAR.blocked_by(bx0, bx1, by0, by1, -5000.0, 20000.0, margin=0.0)
        if hit:
            key = "in the way: " + str(hit)
            why[key] = why.get(key, 0) + 1
            continue
        log("port_entry: site found at island centre (%.0f, %.0f) after %d of %d spots; refusals before it: %s"
            % (cx, cy, checked, len(cands), why or "none"))
        return cx, cy
    log("port_entry: no clear site in PORT_SEARCH after %d spots; refusals: %s" % (checked, why))
    return None


# ------------------------------------------------------------------ the sea bed and the spawn
def _trace_floor(x, y):
    r = unreal.SystemLibrary.line_trace_single(WORLD, unreal.Vector(x, y, -3000.0), unreal.Vector(x, y, -20000.0),
                                               unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, WATER_IGNORE,
                                               unreal.DrawDebugTrace.NONE, True)
    h = city_clear.hit_of(r)
    if h is None:
        return None
    t = h.to_tuple()
    if not t[0]:
        return None
    return t[5].z


SEABED = {}


def seabed_at(x, y):
    """Sea bed height under x, y, found by a trace started just above the water that ignores the water surface; falls
    back to SEA_FALLBACK. Cached per metre."""
    key = (int(round(x / 100.0)), int(round(y / 100.0)))
    if key not in SEABED:
        z = _trace_floor(x, y)
        if z is None or z > WATER_Z:
            count("seabed_fallback")
            z = SEA_FALLBACK
        SEABED[key] = z
    return SEABED[key]


def spawn_texts():
    n = 0
    for label, txt, x, y, z, yaw, size, color in TEXTS:
        try:
            a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                           unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
            c = a.text_render
            try:
                c.set_editor_property("text", txt)
            except Exception:  # noqa: BLE001
                c.set_text(txt)
            c.set_editor_property("world_size", float(size))
            c.set_editor_property("text_render_color", unreal.Color(r=color[0], g=color[1], b=color[2], a=255))
            try:
                c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
                c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
            except Exception as e:  # noqa: BLE001
                log(f"  text alignment not set for {label}: {e}")
            a.set_actor_label(PREFIX + label)
            a.set_folder_path(FOLDER + "/Text")
            n += 1
        except Exception as e:  # noqa: BLE001
            log(f"text {label} not made: {e}")
    count("texts", n)


def spawn_lights():
    for label, x, y, z, rgb, inten, rad in LIGHTS:
        try:
            a = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z),
                                           unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
            a.set_actor_label(PREFIX + label)
            a.set_folder_path(FOLDER + "/Lights")
            pc = a.point_light_component
            pc.set_editor_property("intensity", inten)
            pc.set_editor_property("attenuation_radius", rad)
            pc.set_editor_property("cast_shadows", False)
            pc.set_editor_property("light_color", unreal.Color(r=int(rgb[0] * 255), g=int(rgb[1] * 255),
                                                               b=int(rgb[2] * 255), a=255))
            count("lights")
        except Exception as ex:  # noqa: BLE001
            log("light %s failed: %s" % (label, ex))


def main():
    global CLEAR, WORLD, WATER_IGNORE
    log("port_entry: start (prefix %s, folder %s)" % (PREFIX, FOLDER))
    removed = 0
    for a in list(eas.get_all_level_actors()):
        if a.get_actor_label().startswith(PREFIX):
            try:
                eas.destroy_actor(a)
                removed += 1
            except Exception as ex:  # noqa: BLE001
                log("destroy failed: %s" % ex)
    log("port_entry: removed %d old actors with prefix %s" % (removed, PREFIX))

    WORLD = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    WATER_IGNORE = [a for a in eas.get_all_level_actors() if "water" in a.get_actor_label().lower()]
    CLEAR = city_clear.Clearance(own_prefix=PREFIX, log=log, allow_water=True, clear_vegetation=True)

    surfaces = surface_boxes()
    site = find_site(surfaces)
    if site is None:
        raise RuntimeError("no clear open-water spot inside PORT_SEARCH; nothing built")
    cx, cy = site
    centre_z = _trace_floor(cx, cy)
    log("port_entry: sea bed under the island centre: %s" % ("none (fallback %.0f)" % SEA_FALLBACK
                                                            if centre_z is None else "%.0f" % centre_z))
    build_materials()
    rng = random.Random(61)
    build_island(cx, cy, rng)
    CLEAR.claim(cx - ISL_HX - 500.0, cx + ISL_HX + 500.0, cy - 8100.0, cy + ISL_HY, -5000.0, 20000.0)  # with ferries
    build_mainland()
    B.flush()
    spawn_texts()
    spawn_lights()
    log("port_entry: done. island at (%.0f, %.0f). counts: %s; trees/shrubs cleared: %d"
        % (cx, cy, dict(sorted(COUNTS.items())), CLEAR.cleared))


try:
    main()
except Exception:  # noqa: BLE001
    log("port_entry ERROR:\n" + traceback.format_exc())
finally:
    txt = os.path.splitext(__file__)[0] + ".txt"
    with open(txt, "w") as fh:
        fh.write("\n".join(LOG_LINES) + "\n")
    print("port_entry: log wrote %s" % txt)
