"""Job 62, obs_deck: a glass sky lounge crown on the landmark supertall, and its street lobby (label prefix obsx_,
folder City/ObsDeck, new materials only in /Game/City/ObsDeck).

SWARM.md job 62, word for word:
"Ryan: "the stupid-tall building in the middle of the city ... with a hangout area at the top." That's the landmark
supertall on `OBS_TOWER_BLOCK` (job 16's `towx_` landmark, 600 m). Add a crown to it: the top two storeys become a glass
sky lounge (floor-to-ceiling glass all round, a bar, seating groups facing the view, a walk-round outdoor terrace behind a
tall glass wall), and a lit spire above. Enterable at the top. Don't move or rebuild the tower; add on top and log the
roof height you found. At its base, a grand entrance lobby on the street with the deck's name."

Where (from the plan modules and the tower's own design, nothing guessed):
- district_plan.OBS_TOWER_BLOCK names the block, city_plan.block() gives its rectangle; job 16 (city_towers.py,
  design_landmark) centres the supertall on that block. Its crown ends in a flat metal coping (a rounded triangle,
  inscribed radius about 5.1 m, plan top 543.8 m above the street), and its octagonal spire rises from the middle of
  that coping to 600 m. The tower is one generated mesh per twist group, so no part of it can be hidden or replaced.
- The roof is found with downward traces round the spire, on the coping itself (not the spire tip), and logged with
  the plan value beside it. The crown is seated on that coping and built round the spire, which keeps rising through
  the lounge's core and out of its roof. Nothing of the tower is moved, hidden or rebuilt.

What it builds:
- The sky crown: a round two-storey glass pod (27 m across) that sits on the coping and cantilevers out over the old
  lantern on a sloped white metal underside with a lit edge, so it reads as one solid crown from the street.
  - Lower lounge (floor-to-ceiling glass all round, 40 facets with silver mullions): the curved bar with a quartz top,
    lit front, footrail, stools, a lit back bar with bottles round the core, pendants over it, and seating groups of
    two lounge chairs and a side table on rugs along the glass, an inner row of sofas with coffee tables and a low
    banquette, every one turned to face the view; two lift doors on the core. Its ceiling is the upper floor's
    underside in soffit panel (the upper floor is a 3 cm polished stone layer on top), with lit rings touching it.
  - A real stair between the floors: a switchback in its own stairwell opening, two flights of 12 risers
    (18.75 cm rise, 28 cm treads), a half landing, a stepped stone balustrade between the flights, glass guards and
    handrails, and glass guard walls round the opening upstairs.
  - Upper lounge (glass all round, with two sliding doors out to the terrace), more seating facing the view, lift
    doors, a lit ceiling cove.
  - The walk-round terrace on the lower lounge's roof, behind a 3 m tall glass wall on silver posts, with paving,
    stone benches facing out, planters, high tables and uplights at the foot of the glass.
  - The roof: a lit soffit line over the terrace, roof plant behind a crown of 36 leaning white fins with lit edges and
    a lit ring on top, lit collars up the old spire (sized from its plan taper), and uplights at its foot.
  - Warm halo lines on every slab edge, so the crown reads from downtown at night.
- The street lobby: a double-height glass pavilion on a corner plaza of the block, facing the street on that side
  (the first of the four corners, south first, that is clear), with a deep canopy carrying the deck's invented name
  SKY CROWN, sliding doors, a reception desk, a queue line, an express lift portal, a screen wall, benches, indoor
  trees and lit ceiling lines. Granite steps with steel nosings under the canopy take up the drop from the floor to
  the street traced just past the front (at most 17 cm a riser); the glass walls stand on the granite plinth, under
  dark head channels; the roof has a low upstand with a steel coping and two low condensers on its membrane.

Method, as the city rules ask:
- Additions only: at the start it destroys only its own obsx_ actors. Removes: only trees and shrubs inside the
  lobby's box (landmark rule: city_clear, clear_vegetation, each one logged).
- The crown: the only things allowed inside its box are the landmark's own towx_ pieces (Clearance sees the tower as
  one big bounding box that covers the whole crown); anything else there and the crown is skipped and logged. Its
  geometry clears the real tower: it starts on the coping top and stays outside the spire's collar.
- The lobby: Clearance sees the tower's base as one bounding box over the whole corner plazas, so the lobby checks the
  real tower with the base's plan outline (job 16's hexagonal pavilion, its oversailing slab and entrance canopy) and
  with traces over its footprint (nothing may stand over it), and checks everything else with Clearance.
- Heights come from traces, never a guess. Every repeated piece is instanced: one InstancedStaticMeshComponent actor
  per part and material. No browns: whites, greys, glass, brushed and dark metal, black, green planting, warm light.

Run in the live editor (PC session only, with job 16's towers in the level):
    py "Scripts/obs_deck.py"
Log: obs_deck.txt next to this script.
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
import city_plan as CP  # noqa: E402
import district_plan as DP  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "obsx_"
FOLDER = "City/ObsDeck"
ASSETS = "/Game/City/ObsDeck"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
TOWER = "towx_"                       # job 16's label prefix: the landmark's own pieces

DECK_NAME = "SKY CROWN"               # invented
DECK_LINE = "OBSERVATION DECK AND SKY LOUNGE"
BAR_NAME = "CROWN BAR"

G = CP.G
# ------------------------------------------------------------------ the landmark's top, from city_towers.design_landmark
# (z above the street: the crown lantern's metal coping caps at 54380 cm, a rounded triangle whose straight sides sit
# 0.5 * 3600 * 0.285 = 513 cm from the centre; the spire is an octagon of circumradius 170 cm on a 1.6x collar 120 cm
# tall, tapering to 0.38 at 55 % of its height and to 0.07 at the 60000 cm tip)
PLAN_COPING = 54380.0
PLAN_TIP = 60000.0
SPIRE_R, SPIRE_COLLAR_R = 170.0, 272.0
ROOF_TOL = 300.0          # the traced coping may differ from the plan by this much; more: not the expected crown

# ------------------------------------------------------------------ the crown (z up from the traced coping top)
SEAT_R = 470.0            # the crown's underside meets the coping inside its 513 cm inscribed circle
R1 = 1350.0               # outer edge of the lower slab and the terrace
RG1 = 1300.0              # lower lounge glass (apothem of the 40 facets)
RG2 = 930.0               # upper lounge glass (apothem of the 28 facets)
RT = 1318.0               # terrace glass wall (apothem of its 64 panes)
R_ROOF = 1080.0           # upper roof, overhanging the terrace
R_CORE = 330.0            # core round the spire (its collar is 272)
Z_SOFFIT = 470.0          # the sloped underside rises from 0 at SEAT_R to this at R1
Z1 = 600.0                # lower lounge floor
Z2 = Z1 + 450.0           # upper lounge floor and terrace (1050)
Z3 = Z2 + 420.0           # upper roof slab underside (1470)
Z_ROOF = Z3 + 72.0        # roof top (1542)
FIN_H, FIN_LEAN, FIN_R = 600.0, 8.0, 1000.0
CROWN_TOP = Z_ROOF + FIN_H + 40.0

THETA_S = 200.0           # stairwell bearing (degrees, in the crown's frame)
THETA_L = 0.0             # lift doors
BAR_A0, BAR_A1 = 50.0, 130.0
DOORS = (THETA_S + 120.0, THETA_S - 120.0)     # upper lounge sliding doors to the terrace
RISE, TREAD, RISERS = 18.75, 28.0, 12          # per flight; 24 risers x 18.75 = 450 floor to floor
FLIGHT_W = 130.0
HOLE_X0, HOLE_X1, HOLE_HY = 330.0, 775.0, 160.0    # stairwell opening in the upper floor (stair frame)
LAND_X1 = HOLE_X1 - (RISERS - 1) * TREAD           # 467: the half landing runs from the core to here

# ------------------------------------------------------------------ the street lobby
LOBBY_SIZES = ((1700.0, 1150.0), (1500.0, 1050.0))  # frontage x depth
LOBBY_H = 820.0
LOBBY_RECESS = 350.0      # the glass front stands back under the canopy
KEEP = 30.0               # inside the block line (the sidewalk is part of the street)
LOBBY_FLAT = 60.0         # ground range under the lobby it can take; more: next spot
STEP_RISE = 17.0          # entrance steps under the canopy: at most this rise, this tread
STEP_TREAD = 35.0
# the landmark's base (city_towers.design_landmark): a hexagon of circumradius 1.1 * 3600 with vertices at 0, 60, ...
# degrees, a transfer slab oversailing it by 380, an entrance canopy toward -y up to about 22 m wide
BASE_APOTHEM = 3960.0 * math.cos(math.radians(30.0))
BASE_GROW = 380.0 + 150.0
BASE_CANOPY = (-1200.0, 1200.0, -4500.0, -3300.0)  # u0, u1, v0, v1 round the block centre

L = []
placed = {}
TEXT_Q = []
LIGHTS = [0]


def log(msg):
    L.append(str(msg))
    print(str(msg))


def count(key, n=1):
    placed[key] = placed.get(key, 0) + n


def xform(x, y, z, yaw=0.0, pitch=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def pol(r, a):
    t = math.radians(a)
    return r * math.cos(t), r * math.sin(t)


def angdiff(a, b):
    return (a - b + 180.0) % 360.0 - 180.0


# ------------------------------------------------------------------ instancing
_sds = [None]


def ism_actor(label, sm, mat, transforms):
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts the attach
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            mel.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """Queues instances by (part, mesh, material) and turns each queue into one ISM actor at the end."""

    def __init__(self, prefix=""):
        self.q = {}
        self.warned = 0
        self.prefix = prefix

    def _add(self, key, mesh, mat, t):
        mname = mat.get_name() if mat is not None else "-"
        self.q.setdefault((key, mesh, mname), (mat, []))[1].append(t)

    def box(self, key, mat, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0):
        if sx < 0.3 or sy < 0.3 or sz < 0.3:
            if self.warned < 20:
                log(f"WARNING: degenerate box {key} at ({x:.0f},{y:.0f},{z:.0f}) {sx:.1f}x{sy:.1f}x{sz:.1f}, skipped")
            self.warned += 1
            return
        self._add(key, CUBE, mat, xform(x, y, z, yaw, pitch, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, key, mat, x, y, z0, z1, r):
        h = abs(z1 - z0)
        if h < 0.3 or r < 0.3:
            return
        self._add(key, CYL, mat, xform(x, y, (z0 + z1) / 2.0, 0.0, 0.0, r / 50.0, r / 50.0, h / 100.0))

    def ell(self, key, mat, x, y, z, rx, ry, rz, yaw=0.0):
        if rx < 0.3 or ry < 0.3 or rz < 0.3:
            return
        self._add(key, SPHERE, mat, xform(x, y, z, yaw, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def flush(self):
        n = 0
        names = {}
        for (key, mesh, mname), (mat, ts) in self.q.items():
            names[key] = names.get(key, 0) + 1
            label = self.prefix + (key if names[key] == 1 else f"{key}_{mname}")
            ism_actor(label, mesh, mat, ts)
            n += len(ts)
        log(f"instanced {n} pieces in {len(self.q)} actors")
        count("instances", n)
        count("ism_actors", len(self.q))
        self.q = {}


class Frame:
    """A local frame: +x forward, +y to its left, z up from oz; yaw is the frame's heading in the world."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw
        r = math.radians(yaw)
        self.c, self.s = math.cos(r), math.sin(r)

    def w(self, lx, ly):
        return self.ox + self.c * lx - self.s * ly, self.oy + self.s * lx + self.c * ly

    def sub(self, lx, ly, yaw=0.0, dz=0.0):
        x, y = self.w(lx, ly)
        return Frame(self.b, x, y, self.oz + dz, self.yaw + yaw)

    def box(self, key, mat, lx, ly, lz, sx, sy, sz, yaw=0.0, pitch=0.0):
        x, y = self.w(lx, ly)
        self.b.box(key, mat, x, y, self.oz + lz, sx, sy, sz, self.yaw + yaw, pitch)

    def slab(self, key, mat, lx0, lx1, ly0, ly1, z0, z1):
        self.box(key, mat, (lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0, (z0 + z1) / 2.0,
                 abs(lx1 - lx0), abs(ly1 - ly0), abs(z1 - z0))

    def cyl(self, key, mat, lx, ly, z0, z1, r):
        x, y = self.w(lx, ly)
        self.b.cyl(key, mat, x, y, self.oz + z0, self.oz + z1, r)

    def ell(self, key, mat, lx, ly, lz, rx, ry, rz, yaw=0.0):
        x, y = self.w(lx, ly)
        self.b.ell(key, mat, x, y, self.oz + lz, rx, ry, rz, self.yaw + yaw)

    def text(self, label, text, lx, ly, lz, yaw, size, color):
        """A lit TextRender; yaw (frame-relative) is the way the text faces."""
        x, y = self.w(lx, ly)
        TEXT_Q.append((label, text, x, y, self.oz + lz, self.yaw + yaw, size, color))

    # round pieces about the frame's origin
    def ring(self, key, mat, r_out, z0, z1, n, thick, overlap=4.0, a0=0.0):
        """n tangent boxes whose outer faces lie on a polygon of apothem r_out: a closed band round the origin."""
        ln = 2.0 * r_out * math.tan(math.pi / n) + overlap
        for i in range(n):
            a = a0 + (i + 0.5) * 360.0 / n
            x, y = pol(r_out - thick / 2.0, a)
            self.box(key, mat, x, y, (z0 + z1) / 2.0, ln, thick, z1 - z0, yaw=a + 90.0)

    def radial(self, key, mat, r0, r1, z0, z1, a, width):
        x, y = pol((r0 + r1) / 2.0, a)
        self.box(key, mat, x, y, (z0 + z1) / 2.0, r1 - r0, width, z1 - z0, yaw=a)


def spawn_texts():
    n = 0
    for label, text, x, y, z, yaw, size, color in TEXT_Q:
        try:
            a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                          unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
            c = a.text_render
            try:
                c.set_editor_property("text", text)
            except Exception:  # noqa: BLE001
                c.set_text(text)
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
    log(f"text: {n} lit names and signs")
    count("text", n)


def point_light(label, x, y, z, cd, radius, color=(255, 214, 170)):
    try:
        a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
        c = a.point_light_component
        c.set_editor_property("intensity", cd)
        c.set_editor_property("attenuation_radius", radius)
        c.set_editor_property("light_color", unreal.Color(r=color[0], g=color[1], b=color[2], a=255))
        c.set_editor_property("cast_shadows", False)
        a.set_actor_label(P + label)
        a.set_folder_path(FOLDER + "/Lights")
        LIGHTS[0] += 1
    except Exception as e:  # noqa: BLE001
        log(f"light {label} not made: {e}")


WHITE_TEXT = unreal.Color(r=244, g=247, b=255, a=255)
WARM_TEXT = unreal.Color(r=255, g=226, b=180, a=255)


# ------------------------------------------------------------------ materials
def make_mat(name, rgb, rough=0.5, metal=0.0, emit=None, opacity=None):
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
    if opacity is not None:
        m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
        m.set_editor_property("two_sided", True)
        for prop, val in (("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING),
                          ("screen_space_reflections", False), ("allow_front_layer_translucency", False)):
            try:
                m.set_editor_property(prop, val)
            except Exception as e:  # noqa: BLE001
                log(f"  note: {name}: {prop} not set ({e})")
        fr = mel.create_material_expression(m, unreal.MaterialExpressionFresnel, -700, 300)
        fr.set_editor_property("exponent", 3.0)
        lo = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -700, 450)
        lo.set_editor_property("r", float(opacity))
        hi = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -700, 520)
        hi.set_editor_property("r", 0.9)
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
    specs = {
        # skins and metals
        "panel": ("M_Obsx_WhitePanel", (0.86, 0.87, 0.88), 0.30, 0.35),
        "panel_soft": ("M_Obsx_SoffitPanel", (0.80, 0.81, 0.82), 0.40, 0.30),
        "silver": ("M_Obsx_Silver", (0.72, 0.74, 0.76), 0.22, 1.0),
        "steel": ("M_Obsx_BrushedSteel", (0.58, 0.60, 0.62), 0.32, 1.0),
        "dark": ("M_Obsx_DarkMetal", (0.045, 0.047, 0.052), 0.38, 0.90),
        "black": ("M_Obsx_Black", (0.012, 0.012, 0.014), 0.50, 0.30),
        "mech": ("M_Obsx_PlantGrey", (0.32, 0.33, 0.34), 0.55, 0.40),
        "membrane": ("M_Obsx_RoofMembrane", (0.40, 0.41, 0.42), 0.85),
        # stone and floors
        "stone": ("M_Obsx_WhiteStone", (0.80, 0.80, 0.79), 0.45),
        "floor": ("M_Obsx_PolishedStone", (0.82, 0.82, 0.80), 0.14),
        "floor_dark": ("M_Obsx_PolishedGranite", (0.065, 0.068, 0.072), 0.16, 0.15),
        "paving": ("M_Obsx_TerracePaving", (0.64, 0.64, 0.62), 0.74),
        "joint": ("M_Obsx_Joint", (0.28, 0.28, 0.28), 0.85),
        "granite": ("M_Obsx_Granite", (0.13, 0.135, 0.14), 0.45),
        "quartz": ("M_Obsx_Quartz", (0.93, 0.93, 0.92), 0.18),
        # soft goods
        "carpet": ("M_Obsx_Rug", (0.11, 0.115, 0.125), 0.95),
        "fabric": ("M_Obsx_FabricPale", (0.70, 0.71, 0.72), 0.90),
        "fabric_dark": ("M_Obsx_FabricSlate", (0.20, 0.22, 0.25), 0.90),
        "leather": ("M_Obsx_LeatherBlack", (0.03, 0.03, 0.032), 0.42),
        # glass
        "glass": ("M_Obsx_Glass", (0.040, 0.065, 0.080), 0.02, 0.35, None, 0.24),
        "glass_dark": ("M_Obsx_GlassTint", (0.030, 0.045, 0.055), 0.03, 0.55, None, 0.42),
        "bottle_clear": ("M_Obsx_BottleClear", (0.55, 0.66, 0.70), 0.05, 0.10),
        "bottle_green": ("M_Obsx_BottleGreen", (0.05, 0.20, 0.11), 0.06, 0.10),
        "bottle_blue": ("M_Obsx_BottleBlue", (0.06, 0.12, 0.32), 0.06, 0.10),
        # light
        "glow_warm": ("M_Obsx_GlowWarm", (1.0, 0.78, 0.52), 0.5, 0.0, 8.0),
        "glow_halo": ("M_Obsx_GlowHalo", (1.0, 0.95, 0.88), 0.5, 0.0, 16.0),
        "glow_cool": ("M_Obsx_GlowCool", (0.82, 0.90, 1.0), 0.5, 0.0, 14.0),
        "glow_soft": ("M_Obsx_GlowSoft", (1.0, 0.86, 0.66), 0.5, 0.0, 3.0),
        "shelf_glow": ("M_Obsx_ShelfGlow", (1.0, 0.90, 0.76), 0.5, 0.0, 5.0),
        "screen_sky": ("M_Obsx_ScreenSky", (0.22, 0.46, 0.95), 0.4, 0.0, 4.0),
        "screen_dusk": ("M_Obsx_ScreenDusk", (0.95, 0.55, 0.40), 0.4, 0.0, 3.5),
        "screen_city": ("M_Obsx_ScreenCity", (0.05, 0.08, 0.16), 0.4, 0.0, 2.0),
        "sign": ("M_Obsx_SignWhite", (0.95, 0.96, 1.0), 0.4, 0.0, 6.0),
        # planting
        "leaf1": ("M_Obsx_Leaf1", (0.07, 0.20, 0.07), 0.80),
        "leaf2": ("M_Obsx_Leaf2", (0.10, 0.25, 0.09), 0.80),
        "soil": ("M_Obsx_Soil", (0.025, 0.025, 0.026), 0.95),
        "trunk": ("M_Obsx_Trunk", (0.11, 0.105, 0.10), 0.90),
    }
    M = {}
    for key, spec in specs.items():
        name, rgb = spec[0], spec[1]
        rough = spec[2] if len(spec) > 2 else 0.5
        metal = spec[3] if len(spec) > 3 else 0.0
        emit = spec[4] if len(spec) > 4 else None
        opacity = spec[5] if len(spec) > 5 else None
        M[key] = make_mat(name, rgb, rough, metal, emit, opacity)
    log(f"materials: {len(M)} in {ASSETS}")
    return M


# ------------------------------------------------------------------ traces and checks
def trace_down(clear, x, y, z_top, z_bottom=-20000.0, skip_veg=True):
    """First thing under x, y from z_top: (z, actor label) or None. Unlike Clearance.ground(), a hit on a tall object
    counts (the tower's coping is inside the tower's own bounding box); own pieces, HLOD and landscape proxies and,
    optionally, trees are passed through."""
    ignore = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for _ in range(12):
        r = unreal.SystemLibrary.line_trace_single(clear.world, unreal.Vector(x, y, z_top), unreal.Vector(x, y, z_bottom),
                                                   unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore,
                                                   unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return None
        t = h.to_tuple()
        if not t[0]:
            return None
        z = t[5].z
        a = t[9] if len(t) > 9 else None
        label = a.get_actor_label() if a is not None else ""
        if a is not None and (a.get_class().get_name().startswith(CC._SKIP_CLASSES) or "HLOD" in label
                              or (skip_veg and CC.is_vegetation(label))):
            ignore.append(a)
            continue
        return z, label
    return None


def obstacles(clear, box, margin):
    """Every live obstacle box overlapping box (grown by margin in plan) as (label, is_vegetation). Clearance answers
    only with the first one, and here the landmark's own bounding box always overlaps, so this lists them all."""
    try:
        return [(clear.boxes[i][1], clear._is_veg(i)) for i in clear._hits(box, margin)]
    except AttributeError:      # an older city_clear: fall back to its one-line answer
        why = clear.blocked_by(*box, margin=margin, veg_ok=True)
        return [] if why is None else [(why, False)]


def protected_hit(box):
    for name, r in CC.PROTECTED.items():
        if box[0] < r[1] and r[0] < box[1] and box[2] < r[3] and r[2] < box[3]:
            return name
    return None


# ------------------------------------------------------------------ furniture
def lounge_chair(f, M, lx, ly, face, mat):
    """An upholstered lounge chair whose seat faces `face` (frame degrees)."""
    g = f.sub(lx, ly, face)
    g.slab("chair_plinth", M["dark"], -34.0, 30.0, -32.0, 32.0, 0.0, 10.0)
    g.slab("chair_seat", mat, -30.0, 38.0, -36.0, 36.0, 10.0, 42.0)
    g.slab("chair_back", mat, -44.0, -28.0, -38.0, 38.0, 10.0, 88.0)
    for s in (-1.0, 1.0):
        g.slab("chair_arm", mat, -44.0, 34.0, s * 36.0 - 8.0, s * 36.0 + 8.0, 10.0, 60.0)
    g.slab("chair_cushion", M["fabric"] if mat is not M["fabric"] else M["fabric_dark"], -26.0, -18.0, -28.0, 28.0,
           42.0, 80.0)


def side_table(f, M, lx, ly, h=55.0, r=28.0):
    f.cyl("table_base", M["dark"], lx, ly, 0.0, 2.0, r * 0.7)
    f.cyl("table_stem", M["steel"], lx, ly, 2.0, h - 3.0, 3.0)
    f.cyl("table_top", M["quartz"], lx, ly, h - 3.0, h, r)


def seating_group(f, M, r, a, rug=True, mat=None):
    """Two lounge chairs side by side and a side table between them, all facing the view at bearing a."""
    g = f.sub(*pol(r, a), a)
    if rug:
        g.slab("rug", M["carpet"], -70.0, 70.0, -150.0, 150.0, 0.0, 1.5)
    for s in (-1.0, 1.0):
        lounge_chair(g, M, 0.0, s * 82.0, 0.0, mat or M["leather"])
    side_table(g, M, 0.0, 0.0)
    g.cyl("table_candle", M["glow_warm"], 0.0, 0.0, 55.0, 60.0, 3.0)


def sofa_group(f, M, r, a):
    """A three-seat sofa facing the view at bearing a, a low coffee table in front of it, on a rug."""
    g = f.sub(*pol(r, a), a)
    g.slab("rug", M["carpet"], -80.0, 150.0, -170.0, 170.0, 0.0, 1.5)
    g.slab("sofa_plinth", M["dark"], -48.0, 40.0, -120.0, 120.0, 0.0, 10.0)
    g.slab("sofa_seat", M["fabric"], -44.0, 46.0, -118.0, 118.0, 10.0, 42.0)
    g.slab("sofa_back", M["fabric"], -56.0, -38.0, -122.0, 122.0, 10.0, 84.0)
    for s in (-1.0, 1.0):
        g.slab("sofa_arm", M["fabric"], -56.0, 46.0, s * 122.0 - 10.0, s * 122.0 + 10.0, 10.0, 60.0)
    for y in (-78.0, 0.0, 78.0):
        g.slab("sofa_cushion", M["fabric_dark"], -34.0, -22.0, y - 36.0, y + 36.0, 42.0, 78.0)
    g.slab("coffee_table", M["quartz"], 90.0, 140.0, -70.0, 70.0, 36.0, 40.0)
    g.slab("coffee_table_base", M["dark"], 96.0, 134.0, -60.0, 60.0, 0.0, 36.0)


def stool(f, M, lx, ly, h=76.0):
    f.cyl("stool_base", M["steel"], lx, ly, 0.0, 2.0, 22.0)
    f.cyl("stool_post", M["steel"], lx, ly, 2.0, h - 8.0, 3.0)
    f.cyl("stool_ring", M["steel"], lx, ly, 26.0, 28.0, 16.0)
    f.cyl("stool_seat", M["leather"], lx, ly, h - 8.0, h, 20.0)


def high_table(f, M, lx, ly):
    f.cyl("table_base", M["dark"], lx, ly, 0.0, 2.0, 24.0)
    f.cyl("table_stem", M["steel"], lx, ly, 2.0, 102.0, 4.0)
    f.cyl("table_top", M["quartz"], lx, ly, 102.0, 106.0, 36.0)


def planter_shrubs(f, M, lx, ly, yaw, w=110.0, d=55.0, h=60.0):
    g = f.sub(lx, ly, yaw)
    g.slab("planter", M["granite"], -w / 2.0, w / 2.0, -d / 2.0, d / 2.0, 0.0, h)
    g.slab("planter_soil", M["soil"], -w / 2.0 + 5.0, w / 2.0 - 5.0, -d / 2.0 + 5.0, d / 2.0 - 5.0, h - 6.0, h - 2.0)
    for i, dx in enumerate((-w / 3.0, 0.0, w / 3.0)):
        g.ell("planter_shrub", M["leaf1" if i % 2 else "leaf2"], dx, 0.0, h + 14.0, w / 5.0, d / 2.4, 24.0)


def indoor_tree(f, M, lx, ly):
    f.cyl("tree_pot", M["granite"], lx, ly, 0.0, 70.0, 45.0)
    f.cyl("tree_soil", M["soil"], lx, ly, 70.0, 72.0, 40.0)
    f.cyl("tree_trunk", M["trunk"], lx, ly, 72.0, 260.0, 5.0)
    for i, (dx, dy, dz, rr) in enumerate(((0, 0, 300, 70), (35, -20, 250, 50), (-30, 25, 265, 52), (10, 30, 335, 42))):
        f.ell("tree_leaves", M["leaf1" if i % 2 else "leaf2"], lx + dx, ly + dy, dz, rr, rr * 0.9, rr * 0.8)


def lift_doors(f, M, a, z0, n=2):
    """n lift doors on the core at bearing a, with call buttons and a lit floor indicator over each."""
    for k in range(n):
        da = (k - (n - 1) / 2.0) * 34.0
        g = f.sub(*pol(R_CORE, a + da), a + da, dz=z0)
        g.slab("lift_portal", M["steel"], -20.0, 6.0, -75.0, 75.0, 0.0, 250.0)
        g.slab("lift_leaf", M["silver"], 6.0, 8.0, -55.0, 55.0, 0.0, 222.0)
        g.slab("lift_seam", M["dark"], 6.0, 8.6, -0.8, 0.8, 0.0, 222.0)
        g.slab("lift_head", M["black"], 6.0, 8.6, -55.0, 55.0, 228.0, 244.0)
        g.slab("lift_indicator", M["glow_cool"], 8.6, 9.2, -14.0, 14.0, 232.0, 240.0)
        g.slab("lift_button", M["glow_warm"], 6.0, 8.0, 64.0, 70.0, 104.0, 116.0)


# ------------------------------------------------------------------ the crown
def build_soffit(f, M):
    """The sloped underside from the coping seat out to the lower slab edge, its lit edge and the bearing ring."""
    n = 64
    dr, dz = R1 - SEAT_R, Z_SOFFIT
    ln = math.hypot(dr, dz)
    pitch = math.degrees(math.atan2(dz, dr))
    w = 2.0 * R1 * math.sin(math.pi / n) + 14.0
    for i in range(n):
        a = (i + 0.5) * 360.0 / n
        x, y = pol(SEAT_R + dr / 2.0, a)
        f.box("soffit_panel", M["panel_soft"], x, y, dz / 2.0, ln, w, 12.0, yaw=a, pitch=pitch)
    # a seam line every 4th panel, just proud of the soffit
    for i in range(0, n, 4):
        a = i * 360.0 / n
        x, y = pol(SEAT_R + dr / 2.0, a)
        f.box("soffit_seam", M["dark"], x, y, dz / 2.0 - 7.0, ln, 3.0, 4.0, yaw=a, pitch=pitch)
    # two lit rings on the underside (read from the street) and the bearing ring on the coping
    for rr in (820.0, 1150.0):
        zz = (rr - SEAT_R) / dr * dz
        f.ring("soffit_light", M["glow_halo"], rr + 10.0, zz - 12.0, zz - 6.0, 48, 20.0)
    f.cyl("bearing_ring", M["dark"], 0.0, 0.0, 0.0, 40.0, SEAT_R + 20.0)
    count("soffit_panel", n)


def build_glass_drum(f, M, key, r, z0, z1, n, doors=(), transom=None):
    """Floor-to-ceiling glass on n facets of apothem r between z0 and z1: dark sill and head, silver mullions on
    every joint, and sliding doors (slid open behind the next pane) at the bearings in doors."""
    pane = 2.0 * r * math.tan(math.pi / n)
    door_i = {int(round((d % 360.0) / (360.0 / n) - 0.5)) % n for d in doors}
    f.ring(key + "_sill", M["dark"], r + 6.0, z0, z0 + 12.0, n, 22.0)
    f.ring(key + "_head", M["dark"], r + 6.0, z1 - 14.0, z1, n, 22.0)
    rv = r / math.cos(math.pi / n)
    for i in range(n):
        a = (i + 0.5) * 360.0 / n
        x, y = pol(r, a)
        if i in door_i:
            zt = z0 + 240.0
            f.box(key + "_door_head", M["dark"], x, y, zt + 7.0, pane, 16.0, 14.0, yaw=a + 90.0)
            f.box(key + "_glass", M["glass"], x, y, (zt + 14.0 + z1 - 14.0) / 2.0, pane - 6.0, 2.0,
                  z1 - 14.0 - zt - 14.0, yaw=a + 90.0)
            # the two leaves, slid open behind the neighbouring panes
            for s in (-1.0, 1.0):
                lx, ly = pol(r - 10.0, a + s * math.degrees(pane * 0.75 / r))
                f.box(key + "_door_leaf", M["glass"], lx, ly, z0 + 12.0 + 113.0, pane / 2.0 - 4.0, 2.0, 226.0,
                      yaw=a + 90.0)
                fx, fy = pol(r - 10.0, a + s * math.degrees((pane * 0.5 + 2.0) / r))
                f.box(key + "_door_frame", M["silver"], fx, fy, z0 + 125.0, 5.0, 5.0, 226.0, yaw=a + 90.0)
            f.box(key + "_threshold", M["steel"], x, y, z0 + 1.0, pane, 26.0, 2.0, yaw=a + 90.0)
            count("door")
        else:
            f.box(key + "_glass", M["glass"], x, y, (z0 + z1) / 2.0, pane - 6.0, 2.0, z1 - z0 - 24.0, yaw=a + 90.0)
            if transom:
                f.box(key + "_transom", M["silver"], x, y, z0 + transom, pane, 10.0, 6.0, yaw=a + 90.0)
        mx, my = pol(rv, i * 360.0 / n)
        f.box(key + "_mullion", M["silver"], mx, my, (z0 + z1) / 2.0, 16.0, 9.0, z1 - z0, yaw=i * 360.0 / n)
    count(key + "_pane", n)


def build_stair(f, M):
    """The switchback between the floors in its own opening: flight A climbs inward on +y, a half landing at the
    core, flight B climbs back outward on -y and arrives on the upper floor at HOLE_X1."""
    s = f.sub(0.0, 0.0, THETA_S, dz=Z1)
    # flight A: bottom at HOLE_X1 (lower floor), up inward to the landing
    for i in range(RISERS - 1):
        x1 = HOLE_X1 - i * TREAD
        top = (i + 1) * RISE
        s.slab("stair_tread", M["stone"], x1 - TREAD, x1, 20.0, 20.0 + FLIGHT_W, 0.0, top)
        s.slab("stair_nosing", M["dark"], x1 - 4.0, x1 + 0.4, 22.0, 18.0 + FLIGHT_W, top - 1.0, top + 0.4)
    land = RISERS * RISE
    s.slab("stair_landing", M["stone"], HOLE_X0 - 30.0, LAND_X1, -20.0 - FLIGHT_W, 20.0 + FLIGHT_W, 0.0, land)
    s.slab("stair_nosing", M["dark"], LAND_X1 - 4.0, LAND_X1 + 0.4, 22.0, 18.0 + FLIGHT_W, land - 1.0, land + 0.4)
    # flight B: from the landing outward to the upper floor
    for j in range(RISERS - 1):
        x0 = LAND_X1 + j * TREAD
        top = land + (j + 1) * RISE
        s.slab("stair_tread", M["stone"], x0, x0 + TREAD, -20.0 - FLIGHT_W, -20.0, 0.0, top)
        s.slab("stair_nosing", M["dark"], x0 - 0.4, x0 + 4.0, -18.0 - FLIGHT_W, -22.0, top - 1.0, top + 0.4)
    # the stepped stone balustrade between the flights (95 cm above flight B, the higher one)
    for j in range(RISERS - 1):
        x0 = LAND_X1 + j * TREAD
        zt = land + (j + 1) * RISE + 95.0
        s.slab("stair_divider", M["stone"], x0, x0 + TREAD, -20.0, 20.0, 0.0, zt)
        s.slab("stair_divider_cap", M["dark"], x0, x0 + TREAD, -21.0, 21.0, zt, zt + 3.0)
    # glass guards and handrails on the outer sides of both flights, pitched with the flight
    run = (RISERS - 1) * TREAD
    rise = (RISERS - 1) * RISE
    ln = math.hypot(run, rise)
    pit = math.degrees(math.atan2(rise, run))
    xm = (LAND_X1 + HOLE_X1) / 2.0
    for side, yaw, zbase in ((1.0, 180.0, 0.0), (-1.0, 0.0, land)):
        y = side * (24.0 + FLIGHT_W)
        zc = zbase + rise / 2.0 + RISE / 2.0
        s.box("stair_guard", M["glass"], xm, y, zc + 50.0, ln, 2.0, 95.0, yaw=yaw, pitch=pit)
        s.box("stair_handrail", M["steel"], xm, y, zc + 100.0, ln, 5.0, 5.0, yaw=yaw, pitch=pit)
        s.box("stair_shoe", M["steel"], xm, y, zc + 2.0, ln, 6.0, 6.0, yaw=yaw, pitch=pit)
    # the half landing stands 2.25 m over the lower floor on its two open sides: glass guards with a handrail
    for side in (-1.0, 1.0):
        y = side * (24.0 + FLIGHT_W)
        s.slab("stair_guard", M["glass"], HOLE_X0 - 30.0, LAND_X1, y - 1.0, y + 1.0, land + 2.0, land + 97.0)
        s.slab("stair_handrail", M["steel"], HOLE_X0 - 30.0, LAND_X1, y - 2.5, y + 2.5, land + 97.0, land + 102.0)
    # upstairs: glass guard walls round the opening (both long sides, and the head over flight A)
    up = Z2 - Z1
    for side in (-1.0, 1.0):
        s.slab("hole_guard", M["glass"], HOLE_X0 - 30.0, HOLE_X1, side * HOLE_HY - 1.0, side * HOLE_HY + 1.0,
               up + 4.0, up + 110.0)
        s.slab("hole_guard_rail", M["steel"], HOLE_X0 - 30.0, HOLE_X1, side * HOLE_HY - 3.0, side * HOLE_HY + 3.0,
               up + 106.0, up + 112.0)
        s.slab("hole_guard_shoe", M["steel"], HOLE_X0 - 30.0, HOLE_X1, side * HOLE_HY - 4.0, side * HOLE_HY + 4.0,
               up, up + 6.0)
    s.slab("hole_guard", M["glass"], HOLE_X1 - 1.0, HOLE_X1 + 1.0, 22.0, HOLE_HY, up + 4.0, up + 110.0)
    s.slab("hole_guard_rail", M["steel"], HOLE_X1 - 3.0, HOLE_X1 + 3.0, 22.0, HOLE_HY, up + 106.0, up + 112.0)
    # the opening's lining: a white fascia on its long sides under the upper floor, inside the opening (so its top
    # meets the floor's edge without sharing the floor's top face), carrying the inner half of the guard shoe
    for side in (-1.0, 1.0):
        s.slab("hole_lining", M["panel"], HOLE_X0, HOLE_X1, side * HOLE_HY - 2.0 * side, side * HOLE_HY,
               up - 62.0, up)
    # the upper floor's edge where flight B arrives
    s.slab("stair_nosing", M["dark"], HOLE_X1 - 0.4, HOLE_X1 + 4.0, -18.0 - FLIGHT_W, -22.0, up - 1.0, up + 0.4)
    count("stair_flight", 2)


def _overlap(p, q):
    """True when two convex polygons (lists of (x, y)) overlap with some area (separating axis test)."""
    for poly in (p, q):
        for i in range(len(poly)):
            x0, y0 = poly[i]
            x1, y1 = poly[(i + 1) % len(poly)]
            nx, ny = y1 - y0, x0 - x1
            pa = [nx * x + ny * y for x, y in p]
            qa = [nx * x + ny * y for x, y in q]
            if max(pa) <= min(qa) + 1e-6 or max(qa) <= min(pa) + 1e-6:
                return False
    return True


def build_upper_slab(f, M):
    """The upper floor (and terrace) slab, with the stairwell opening left clear. Radial planks run from the core to
    the slab edge; a plank that would cross the opening starts just beyond it instead (the shortest cut that keeps
    the opening clear). Infill slabs in the stair's frame (beside the opening, behind it and past its head) cover what
    those cut planks leave; checked on a 4 cm sample of the whole upper disc: no gap anywhere outside the opening.
    Each piece is two layers: soffit panel underneath (the lower lounge's ceiling) and a 3 cm polished stone floor."""
    n = 72
    hw = R1 * math.sin(math.pi / n) * 1.15 + 1.0
    zb, zt = Z2 - 60.0, Z2
    r_end = R1 - 15.0
    hole = [(HOLE_X0, -HOLE_HY), (HOLE_X1, -HOLE_HY), (HOLE_X1, HOLE_HY), (HOLE_X0, HOLE_HY)]
    for i in range(n):
        a = (i + 0.5) * 360.0 / n
        t = math.radians(angdiff(a, THETA_S))        # the plank's bearing in the stair's frame
        c, sn = math.cos(t), math.sin(t)

        def plank(r0):
            return [(c * r - sn * w, sn * r + c * w) for r, w in ((r0, -hw), (r_end, -hw), (r_end, hw), (r0, hw))]

        r0 = R_CORE - 5.0
        while r0 < r_end and _overlap(plank(r0), hole):
            r0 += 2.0
        if r0 < r_end - 10.0:
            f.radial("upper_ceiling", M["panel_soft"], r0, r_end, zb, zt - 3.0, a, 2.0 * hw)
            f.radial("upper_slab", M["floor"], r0, r_end, zt - 3.0, zt, a, 2.0 * hw)
    s = f.sub(0.0, 0.0, THETA_S)
    infill = [(R_CORE - 80.0, HOLE_X1 + 85.0, side * HOLE_HY, side * 300.0) for side in (-1.0, 1.0)]  # beside it
    infill.append((R_CORE - 80.0, HOLE_X0, -HOLE_HY, HOLE_HY))       # behind it, to the core
    infill.append((HOLE_X1, HOLE_X1 + 85.0, -HOLE_HY, HOLE_HY))      # past its head
    for x0, x1, y0, y1 in infill:
        s.slab("upper_ceiling", M["panel_soft"], x0, x1, y0, y1, zb, zt - 3.0)
        s.slab("upper_slab", M["floor"], x0, x1, y0, y1, zt - 3.0, zt)


def build_crown(clear, M, cx, cy, deck):
    b = Batch()
    f = Frame(b, cx, cy, deck, 0.0)
    build_soffit(f, M)
    # lower slab: floor disc and its white edge with a halo line under it
    f.cyl("lower_slab", M["floor"], 0.0, 0.0, Z_SOFFIT + 1.0, Z1, R1 - 15.0)
    f.ring("slab_edge", M["panel"], R1, Z_SOFFIT, Z1 + 10.0, 64, 30.0)
    f.ring("halo_line", M["glow_halo"], R1 + 3.0, Z_SOFFIT + 4.0, Z_SOFFIT + 22.0, 64, 6.0)
    # core round the spire, both floors, with the lifts
    f.cyl("core", M["stone"], 0.0, 0.0, Z1, Z3, R_CORE)
    f.cyl("core_base", M["dark"], 0.0, 0.0, Z1, Z1 + 12.0, R_CORE + 3.0)
    f.cyl("core_base", M["dark"], 0.0, 0.0, Z2, Z2 + 12.0, R_CORE + 3.0)
    lift_doors(f, M, THETA_L, Z1)
    lift_doors(f, M, THETA_L, Z2)
    f.text("lift_sign_lower", DECK_NAME, *pol(R_CORE + 12.0, THETA_L), Z1 + 300.0, THETA_L, 34.0, WHITE_TEXT)
    # lower lounge glass all round
    build_glass_drum(f, M, "lower", RG1, Z1, Z2 - 60.0, 40)
    # the slab between the floors and the terrace on it
    build_upper_slab(f, M)
    f.ring("slab_edge", M["panel"], R1, Z2 - 75.0, Z2 + 15.0, 64, 30.0)
    f.ring("halo_line", M["glow_halo"], R1 + 3.0, Z2 - 70.0, Z2 - 54.0, 64, 6.0)
    for rr in (820.0, 1180.0):
        f.ring("ceiling_light", M["glow_warm"], rr, Z2 - 64.0, Z2 - 60.0, 48, 10.0)
    build_stair(f, M)
    build_bar(f, M)
    # seating groups along the glass all round the lower lounge, every one facing out; the walk from the lifts and
    # the foot of the stair stay open
    groups = 0
    low = f.sub(0.0, 0.0, 0.0, dz=Z1)
    for k in range(18):
        a = k * 20.0
        if abs(angdiff(a, THETA_S)) < 22.0 or abs(angdiff(a, THETA_L)) < 12.0:
            continue
        seating_group(low, M, 1080.0, a, mat=M["leather"] if k % 2 else M["fabric_dark"])
        groups += 1
    # an inner row of sofas with coffee tables on the open side away from the bar, also facing out
    for a in (255.0, 290.0, 325.0):
        sofa_group(low, M, 720.0, a)
        groups += 1
    # a low banquette on the free stretch of core between the bar and the stair, facing out
    for a in (152.0,):
        g = f.sub(*pol(R_CORE + 40.0, a), a, dz=Z1)
        g.slab("banquette", M["fabric_dark"], 0.0, 60.0, -110.0, 110.0, 0.0, 44.0)
        g.slab("banquette_back", M["fabric_dark"], -6.0, 10.0, -110.0, 110.0, 44.0, 95.0)
    count("seating_group", groups)
    # upper lounge
    build_glass_drum(f, M, "upper", RG2, Z2, Z3, 28, doors=DOORS, transom=300.0)
    up = 0
    for k in range(15):
        a = k * 24.0 + 12.0
        if abs(angdiff(a, THETA_S)) < 48.0 or abs(angdiff(a, THETA_L)) < 22.0 or \
                min(abs(angdiff(a, d)) for d in DOORS) < 18.0:
            continue
        seating_group(f.sub(0.0, 0.0, 0.0, dz=Z2), M, 790.0, a, mat=M["fabric"] if k % 2 else M["leather"])
        up += 1
    count("seating_group", up)
    f.text("lift_sign_upper", "TERRACE", *pol(R_CORE + 12.0, THETA_L), Z2 + 300.0, THETA_L, 30.0, WHITE_TEXT)
    for rr in (600.0, 860.0):
        f.ring("ceiling_light", M["glow_warm"], rr, Z3 - 4.0, Z3, 40, 10.0)
    # the terrace: paving on the slab, a tall glass wall on silver posts, benches, planters, high tables, uplights
    build_terrace(f, M)
    # the roof: overhang with a lit soffit line, roof slab, membrane, plant, crown fins, spire collars
    build_roof(f, M, deck)
    b.flush()
    # warm interior light (no shadows), so the lounges glow through the glass
    for i in range(4):
        x, y = f.w(*pol(850.0, 45.0 + i * 90.0))
        point_light(f"lower_light_{i}", x, y, deck + Z1 + 360.0, 1800.0, 1300.0)
    for i in range(2):
        x, y = f.w(*pol(640.0, 90.0 + i * 180.0))
        point_light(f"upper_light_{i}", x, y, deck + Z2 + 340.0, 1400.0, 1000.0)
    log(f"crown: lower lounge floor z {deck + Z1:.0f}, upper lounge / terrace z {deck + Z2:.0f}, roof z "
        f"{deck + Z_ROOF:.0f}, crown fins to z {deck + CROWN_TOP:.0f}; {groups + up} seating groups, a {BAR_NAME} bar, "
        f"a switchback stair ({2 * RISERS} risers of {RISE} cm, {TREAD:.0f} cm treads) in its own opening")


def build_bar(f, M):
    """The curved bar on the lower floor: quartz top, lit front, footrail, stools, a lit back bar round the core."""
    g = f.sub(0.0, 0.0, 0.0, dz=Z1)
    n = int((BAR_A1 - BAR_A0) / 5.0)
    r_front, r_back = 700.0, 600.0
    for i in range(n):
        a = BAR_A0 + (i + 0.5) * 5.0
        ln_o = 2.0 * r_front * math.tan(math.radians(2.5)) + 2.0
        x, y = pol((r_front + r_back) / 2.0, a)
        g.box("bar_body", M["stone"], x, y, 50.0, ln_o, r_front - r_back - 10.0, 100.0, yaw=a + 90.0)
        x, y = pol(r_front - 2.0, a)
        g.box("bar_front_glow", M["glow_soft"], x, y, 52.0, ln_o, 2.0, 70.0, yaw=a + 90.0)
        x, y = pol((r_front + r_back) / 2.0 + 5.0, a)
        g.box("bar_top", M["quartz"], x, y, 108.0, ln_o + 1.0, r_front - r_back + 14.0, 6.0, yaw=a + 90.0)
        x, y = pol(r_front + 18.0, a)
        g.box("bar_footrail", M["steel"], x, y, 22.0, ln_o, 4.0, 4.0, yaw=a + 90.0)
        x, y = pol(r_back + 10.0, a)
        g.box("bar_underbar", M["steel"], x, y, 45.0, ln_o - 1.0, 20.0, 90.0, yaw=a + 90.0)
    for i in range(n // 2 + 1):
        a = BAR_A0 + 3.0 + i * 10.0
        if a > BAR_A1 - 2.0:
            break
        stool(g, M, *pol(r_front + 55.0, a))
        count("stool")
    # the back bar round the core: cabinets, quartz counter, two lit shelves with bottles, a mirror-black back
    rb = R_CORE + 60.0
    for i in range(n):
        a = BAR_A0 + (i + 0.5) * 5.0
        ln_b = 2.0 * rb * math.tan(math.radians(2.5)) + 2.0
        x, y = pol(rb - 30.0, a)
        g.box("backbar_cabinet", M["dark"], x, y, 45.0, ln_b, 56.0, 90.0, yaw=a + 90.0)
        x, y = pol(rb - 28.0, a)
        g.box("backbar_top", M["quartz"], x, y, 93.0, ln_b + 1.0, 60.0, 6.0, yaw=a + 90.0)
        x, y = pol(R_CORE + 3.0, a)
        g.box("backbar_back", M["black"], x, y, 190.0, ln_b, 4.0, 190.0, yaw=a + 90.0)
        for zs in (150.0, 215.0):
            x, y = pol(R_CORE + 18.0, a)
            g.box("backbar_shelf", M["shelf_glow"], x, y, zs, ln_b - 1.0, 30.0, 3.0, yaw=a + 90.0)
            for k in range(3):
                bx, by = pol(R_CORE + 18.0, a - 1.5 + k * 1.5)
                key = ("bottle_clear", "bottle_green", "bottle_blue")[(i + k) % 3]
                g.cyl("bottle", M[key], bx, by, zs + 1.5, zs + 30.0, 3.6)
                g.cyl("bottle_neck", M[key], bx, by, zs + 30.0, zs + 40.0, 1.4)
    g.text("bar_sign", BAR_NAME, *pol(R_CORE + 10.0, (BAR_A0 + BAR_A1) / 2.0), 275.0, (BAR_A0 + BAR_A1) / 2.0, 30.0,
           WARM_TEXT)
    # pendants over the bar
    for i in range(7):
        a = BAR_A0 + 6.0 + i * (BAR_A1 - BAR_A0 - 12.0) / 6.0
        x, y = pol(650.0, a)
        g.cyl("pendant_cord", M["black"], x, y, 250.0, Z2 - Z1 - 60.0, 0.6)
        g.cyl("pendant_shade", M["dark"], x, y, 228.0, 250.0, 14.0)
        g.cyl("pendant_glow", M["glow_warm"], x, y, 226.0, 228.0, 12.0)
    count("bar")


def build_terrace(f, M):
    t = f.sub(0.0, 0.0, 0.0, dz=Z2)
    n = 72
    for i in range(n):
        a = (i + 0.5) * 360.0 / n
        t.radial("terrace_paving", M["paving"], RG2 + 22.0, RT - 20.0, 0.0, 2.0, a,
                 2.0 * RT * math.sin(math.pi / n) * 1.1)
    for rr in (1040.0, 1170.0):
        t.ring("terrace_joint", M["joint"], rr, 2.0, 2.6, 72, 1.6)
    for i in range(0, n, 3):
        t.radial("terrace_joint", M["joint"], RG2 + 22.0, RT - 20.0, 2.0, 2.6, i * 360.0 / n, 1.6)
    # the tall glass wall: 64 panes on silver posts, a base channel and a top rail
    nt = 64
    pane = 2.0 * RT * math.tan(math.pi / nt)
    t.ring("terrace_channel", M["dark"], RT + 8.0, 0.0, 16.0, nt, 24.0)
    t.ring("terrace_toprail", M["steel"], RT + 3.0, 300.0, 307.0, nt, 8.0)
    rv = RT / math.cos(math.pi / nt)
    for i in range(nt):
        a = (i + 0.5) * 360.0 / nt
        x, y = pol(RT - 4.0, a)
        t.box("terrace_glass", M["glass"], x, y, 158.0, pane - 4.0, 2.0, 284.0, yaw=a + 90.0)
        px, py = pol(rv - 4.0, i * 360.0 / nt)
        t.box("terrace_post", M["silver"], px, py, 154.0, 8.0, 6.0, 300.0, yaw=i * 360.0 / nt)
        if i % 2 == 0:
            ux, uy = pol(RT - 30.0, a)
            t.box("terrace_uplight", M["glow_warm"], ux, uy, 18.0, 14.0, 8.0, 4.0, yaw=a)
            t.box("terrace_uplight_body", M["dark"], ux, uy, 8.0, 18.0, 12.0, 16.0, yaw=a)
    # furniture: stone benches facing out, planters between, high tables by the doors
    benches = 0
    for k in range(12):
        a = k * 30.0 + 15.0
        if min(abs(angdiff(a, d)) for d in DOORS) < 16.0:
            continue
        g = t.sub(*pol(1150.0, a), a, dz=2.0)
        if k % 2 == 0:
            g.slab("bench_stone", M["stone"], -24.0, 24.0, -110.0, 110.0, 0.0, 42.0)
            g.slab("bench_cushion", M["fabric_dark"], -22.0, 22.0, -104.0, 104.0, 42.0, 48.0)
            g.slab("bench_shadow_gap", M["dark"], -20.0, 20.0, -106.0, 106.0, 0.0, 6.0)
            benches += 1
        else:
            planter_shrubs(g, M, 40.0, 0.0, 90.0, w=160.0, d=60.0)
            lounge_chair(g, M, -50.0, -60.0, 0.0, M["fabric_dark"])
            lounge_chair(g, M, -50.0, 60.0, 0.0, M["fabric_dark"])
    for d in DOORS:
        for s in (-1.0, 1.0):
            g = t.sub(*pol(1130.0, d + s * 17.0), d, dz=2.0)
            high_table(g, M, 0.0, 0.0)
            stool(g, M, 0.0, 55.0, 74.0)
            stool(g, M, 0.0, -55.0, 74.0)
    count("terrace_bench", benches)


def spire_radius(h, height):
    """The old spire's circumradius h above its base (city_towers Tower.spire, r = 170)."""
    if h <= 120.0:
        return SPIRE_COLLAR_R
    k = 0.55 * height
    if h <= k:
        return SPIRE_R * (1.0 - 0.62 * h / k)
    return SPIRE_R * (0.38 - 0.31 * (h - k) / (height - k))


def build_roof(f, M, deck):
    f.cyl("roof_slab", M["panel"], 0.0, 0.0, Z3, Z3 + 70.0, R_ROOF)
    f.cyl("roof_membrane", M["membrane"], 0.0, 0.0, Z3 + 70.0, Z_ROOF, R_ROOF - 20.0)
    f.ring("roof_soffit_light", M["glow_halo"], R_ROOF - 10.0, Z3 - 4.0, Z3, 48, 16.0)
    f.ring("halo_line", M["glow_halo"], R_ROOF + 3.0, Z3 + 22.0, Z3 + 38.0, 48, 6.0)
    for i in range(18):
        x, y = pol(R_ROOF - 60.0, i * 20.0 + 10.0)
        f.cyl("roof_downlight", M["glow_warm"], x, y, Z3 - 2.0, Z3, 7.0)
    # roof plant, hidden behind the fins
    for a in (40.0, 160.0, 280.0):
        g = f.sub(*pol(640.0, a), a, dz=Z_ROOF)
        g.slab("roof_plant", M["mech"], -70.0, 70.0, -100.0, 100.0, 0.0, 140.0)
        for z in range(20, 130, 18):
            g.slab("roof_plant_louvre", M["dark"], 70.0, 73.0, -94.0, 94.0, z, z + 6.0)
        g.cyl("roof_plant_fan", M["dark"], 0.0, 0.0, 140.0, 150.0, 45.0)
    f.slab("roof_hatch", M["mech"], 380.0, 480.0, -50.0, 50.0, Z_ROOF, Z_ROOF + 60.0)
    # the crown: 36 white fins leaning out from the roof edge, a lit edge on each, a lit ring on top
    n = 36
    lean = math.radians(FIN_LEAN)
    for i in range(n):
        a = i * 360.0 / n
        rc = FIN_R + FIN_H / 2.0 * math.tan(lean)
        x, y = pol(rc, a)
        f.box("crown_fin", M["panel"], x, y, Z_ROOF + FIN_H / 2.0, 70.0, 14.0, FIN_H / math.cos(lean), yaw=a,
              pitch=-FIN_LEAN)
        sx, sy = pol(rc + 37.0 * math.cos(lean), a)
        f.box("crown_fin_light", M["glow_halo"], sx, sy, Z_ROOF + FIN_H / 2.0 - 37.0 * math.sin(lean), 4.0, 6.0,
              FIN_H / math.cos(lean) - 20.0, yaw=a, pitch=-FIN_LEAN)
        bx, by = pol(FIN_R, a)
        f.box("crown_fin_shoe", M["dark"], bx, by, Z_ROOF + 15.0, 90.0, 24.0, 30.0, yaw=a)
    r_top = FIN_R + FIN_H * math.tan(lean)
    f.ring("crown_ring", M["panel"], r_top + 40.0, Z_ROOF + FIN_H, Z_ROOF + FIN_H + 40.0, n, 80.0)
    f.ring("crown_ring_light", M["glow_halo"], r_top + 2.0, Z_ROOF + FIN_H - 6.0, Z_ROOF + FIN_H, n, 30.0)
    f.ring("crown_ring_light", M["glow_cool"], r_top + 42.0, Z_ROOF + FIN_H + 14.0, Z_ROOF + FIN_H + 26.0, n, 3.0)
    # lit collars up the old spire, each sized to the spire where it sits
    height = max(1000.0, (G + PLAN_TIP) - deck)
    collars = 0
    for h in (CROWN_TOP + 200.0, CROWN_TOP + 800.0, CROWN_TOP + 1500.0, CROWN_TOP + 2300.0):
        if h > height - 300.0:
            continue
        r = spire_radius(h, height)
        f.cyl("spire_collar", M["glow_cool"], 0.0, 0.0, h, h + 45.0, r + 8.0)
        f.cyl("spire_collar_lip", M["dark"], 0.0, 0.0, h - 10.0, h, r + 14.0)
        f.cyl("spire_collar_lip", M["dark"], 0.0, 0.0, h + 45.0, h + 55.0, r + 14.0)
        collars += 1
    for i in range(4):
        x, y = pol(SPIRE_R + 90.0, 45.0 + i * 90.0)
        f.box("spire_uplight", M["dark"], x, y, Z_ROOF + 10.0, 30.0, 30.0, 20.0, yaw=45.0 + i * 90.0)
        f.box("spire_uplight_lens", M["glow_cool"], x, y, Z_ROOF + 21.0, 24.0, 24.0, 2.0, yaw=45.0 + i * 90.0)
    log(f"roof: 36 crown fins to z {deck + Z_ROOF + FIN_H + 40.0:.0f}, {collars} lit collars on the spire "
        f"(spire {height:.0f} cm tall above the coping)")


# ------------------------------------------------------------------ the street lobby
def base_hit(u, v):
    """True when a point (block-local) is under or within reach of the landmark's base: its hexagonal pavilion
    grown by the oversailing slab and a margin, or its entrance canopy toward the boulevard."""
    lim = BASE_APOTHEM + BASE_GROW
    for k in range(6):
        a = math.radians(30.0 + 60.0 * k)
        if u * math.cos(a) + v * math.sin(a) > lim:
            break
    else:
        return True
    return BASE_CANOPY[0] <= u <= BASE_CANOPY[1] and BASE_CANOPY[2] <= v <= BASE_CANOPY[3]


def find_lobby_spot(clear, cx, cy, hx, hy):
    """The first clear corner plaza: the boulevard side (-y) first, then the north side. Returns
    (frame args, W, D, ground z, world box) or None."""
    for (sv, su) in ((-1.0, 1.0), (-1.0, -1.0), (1.0, 1.0), (1.0, -1.0)):
        for W, D in LOBBY_SIZES:
            uc = su * (hx - KEEP - W / 2.0)
            vc = sv * (hy - KEEP - D / 2.0)
            yaw = 270.0 if sv < 0 else 90.0      # +x of the lobby frame points at its street
            where = f"{'south' if sv < 0 else 'north'}-{'east' if su > 0 else 'west'} corner, {W / 100:g} x {D / 100:g} m"
            # the tower's base, from its plan outline: walk the footprint's edges
            hit = False
            for i in range(21):
                t = i / 20.0
                for (u, v) in ((uc - W / 2.0 + t * W, vc - D / 2.0), (uc - W / 2.0 + t * W, vc + D / 2.0),
                               (uc - W / 2.0, vc - D / 2.0 + t * D), (uc + W / 2.0, vc - D / 2.0 + t * D)):
                    if base_hit(u, v):
                        hit = True
            if hit:
                log(f"lobby: {where}: under or against the tower's base")
                continue
            # traces over the footprint: ground everywhere, nothing standing over it (trees aside: they get cleared)
            zs = []
            bad = None
            for i in range(6):
                for j in range(5):
                    u = uc - W / 2.0 + 20.0 + i * (W - 40.0) / 5.0
                    v = vc - D / 2.0 + 20.0 + j * (D - 40.0) / 4.0
                    h = trace_down(clear, cx + u, cy + v, G + 20000.0)
                    if h is None:
                        bad = "no ground under part of it"
                        break
                    if h[1].startswith(TOWER):
                        bad = f"the tower ({h[1]}) stands over it"
                        break
                    zs.append(h[0])
                if bad:
                    break
            if bad is None and zs:
                med = sorted(zs)[len(zs) // 2]
                if max(zs) - min(zs) > LOBBY_FLAT:
                    bad = f"ground or something on it varies {max(zs) - min(zs):.0f} cm (> {LOBBY_FLAT:.0f}) " \
                          f"(z {min(zs):.0f}..{max(zs):.0f}, median {med:.0f})"
            if bad:
                log(f"lobby: {where}: {bad}")
                continue
            g0, g1 = min(zs), max(zs)
            box = (cx + uc - W / 2.0, cx + uc + W / 2.0, cy + vc - D / 2.0, cy + vc + D / 2.0, g0 - 30.0, g1 + LOBBY_H + 120.0)
            prot = protected_hit(box)
            if prot:
                log(f"lobby: {where}: protected area {prot}")
                continue
            others = [(lb, veg) for lb, veg in obstacles(clear, box, 30.0) if not lb.startswith(TOWER)]
            hard = sorted({lb for lb, veg in others if not veg})
            if hard:
                log(f"lobby: {where}: blocked by {', '.join(hard[:4])}")
                clear.skipped += 1
                continue
            return (cx + uc, cy + vc, yaw), W, D, g0, g1, box, where
    return None


def build_lobby(clear, M, cx, cy, hx, hy):
    spot = find_lobby_spot(clear, cx, cy, hx, hy)
    if spot is None:
        log("lobby: skipped, no clear corner plaza on the block (see above)")
        return
    (ox, oy, yaw), W, D, g0, g1, box, where = spot
    why = clear.clear_vegetation_in(*box, margin=30.0, what="the sky deck lobby")
    if why:
        log(f"lobby: skipped, {why}")
        return
    clear.claim(*box)
    floor = g1 + 10.0
    b = Batch("lobby_")
    f = Frame(b, ox, oy, floor, yaw)
    hx_, hy_ = D / 2.0, W / 2.0        # frame: +x to the street (depth), y along the frontage
    xf = hx_ - LOBBY_RECESS            # the glass front, under the canopy
    # the street just past the front: granite steps under the canopy take up the drop from the floor to it
    fz = []
    for k in range(7):
        wx, wy = f.w(hx_ + 25.0, -hy_ + 60.0 + k * (W - 120.0) / 6.0)
        h = trace_down(clear, wx, wy, floor + 300.0)
        if h is not None and floor - 150.0 < h[0] < floor + 60.0:
            fz.append(h[0])
    gf = min(fz) if fz else g0
    drop = floor - gf
    nr = 0 if drop <= 3.0 else min(int(math.ceil(drop / STEP_RISE)), 6)
    rise = drop / nr if nr else 0.0
    xs = hx_ - max(nr - 1, 0) * STEP_TREAD         # the top landing ends here; one tread per step below it
    zbot = min(g0, gf) - 30.0 - floor

    def step_top(x):
        return 0.0 if x < xs else -(int((x - xs) / STEP_TREAD) + 1) * rise
    # plinth and floors: dark granite border, pale polished field, entrance mat
    f.slab("plinth", M["granite"], -hx_, xs, -hy_, hy_, zbot, 0.0)
    f.slab("floor_field", M["floor"], -hx_ + 60.0, xf - 30.0, -hy_ + 60.0, hy_ - 60.0, 0.0, 0.6)
    f.slab("canopy_paving", M["floor_dark"], xf, xs, -hy_, hy_, 0.0, 0.6)
    f.slab("entrance_mat", M["carpet"], xf - 200.0, xf - 30.0, -150.0, 150.0, 0.6, 1.4)
    if nr:
        f.slab("step_nosing", M["steel"], xs - 5.0, xs + 0.4, -hy_ + 0.5, hy_ - 0.5, -1.0, 0.9)
    for k in range(1, nr):
        x0 = xs + (k - 1) * STEP_TREAD
        f.slab("step", M["granite"], x0, x0 + STEP_TREAD, -hy_, hy_, zbot, -k * rise)
        f.slab("step_nosing", M["steel"], x0 + STEP_TREAD - 5.0, x0 + STEP_TREAD + 0.4, -hy_ + 0.5, hy_ - 0.5,
               -k * rise - 1.0, -k * rise + 0.3)
    if drop < -3.0:
        log(f"lobby: the street past the front stands {-drop:.0f} cm over the floor (no steps)")
    elif rise > STEP_RISE:
        log(f"lobby: the street past the front is {drop:.0f} cm down; 6 steps of {rise:.1f} cm (over {STEP_RISE:.0f})")
    # roof and canopy: one white slab over all, a dark fascia band with the name, lit soffit lines
    f.slab("roof", M["panel"], -hx_, hx_, -hy_, hy_, LOBBY_H, LOBBY_H + 40.0)
    f.slab("roof_membrane", M["membrane"], -hx_ + 20.0, hx_ - 20.0, -hy_ + 20.0, hy_ - 20.0, LOBBY_H + 40.0,
           LOBBY_H + 42.0)
    f.slab("fascia", M["dark"], hx_ - 6.0, hx_ + 4.0, -hy_, hy_, LOBBY_H - 100.0, LOBBY_H + 60.0)
    for s in (-1.0, 1.0):
        f.slab("fascia", M["dark"], xf + 0.5, hx_ + 4.0, s * hy_ - 5.0, s * hy_ + 5.0, LOBBY_H - 100.0,
               LOBBY_H + 60.0)
        f.slab("roof_upstand", M["panel"], -hx_, xf + 2.0, s * hy_ - 12.0 * s, s * hy_, LOBBY_H + 40.0, LOBBY_H + 55.0)
        f.slab("roof_coping", M["steel"], -hx_ - 2.0, xf + 2.0, s * hy_ - 14.0 * s, s * hy_ + 2.0 * s, LOBBY_H + 55.0,
               LOBBY_H + 57.5)
    f.slab("roof_upstand", M["panel"], -hx_, -hx_ + 12.0, -hy_, hy_, LOBBY_H + 40.0, LOBBY_H + 55.0)
    f.slab("roof_coping", M["steel"], -hx_ - 2.0, -hx_ + 14.0, -hy_ - 2.0, hy_ + 2.0, LOBBY_H + 55.0, LOBBY_H + 57.5)
    for y in (-hy_ / 3.0, hy_ / 3.0):                 # low condensers (under the lobby's claimed height)
        x = -hx_ / 2.0
        f.slab("roof_unit", M["mech"], x - 90.0, x + 90.0, y - 55.0, y + 55.0, LOBBY_H + 42.0, LOBBY_H + 97.0)
        for z in range(52, 92, 10):                   # louvres 3 cm proud on both long faces
            for sy in (-1.0, 1.0):
                f.slab("roof_unit_louvre", M["dark"], x - 84.0, x + 84.0, y + sy * 55.0, y + sy * 58.0,
                       LOBBY_H + z, LOBBY_H + z + 5.0)
        for fx in (x - 42.0, x + 42.0):
            f.cyl("roof_unit_fan", M["dark"], fx, y, LOBBY_H + 97.0, LOBBY_H + 100.0, 34.0)
    f.slab("fascia_light", M["glow_halo"], hx_ + 4.0, hx_ + 6.0, -hy_, hy_, LOBBY_H - 100.0, LOBBY_H - 94.0)
    f.text("lobby_name", DECK_NAME, hx_ + 8.0, 0.0, LOBBY_H - 20.0, 0.0, 95.0, WHITE_TEXT)
    f.slab("canopy_soffit", M["panel_soft"], xf, hx_, -hy_, hy_, LOBBY_H - 104.0, LOBBY_H)
    for y in range(int(-hy_ + 150.0), int(hy_ - 100.0), 150):
        f.cyl("canopy_downlight", M["glow_warm"], (xf + hx_) / 2.0, float(y), LOBBY_H - 106.0, LOBBY_H - 104.0, 9.0)
    for s in (-1.0, 1.0):
        # down to the lowest step under its 13 cm radius, so no part of its foot hangs over a lower tread
        f.cyl("canopy_column", M["steel"], hx_ - 40.0, s * (hy_ - 40.0), step_top(hx_ - 27.0), LOBBY_H - 104.0, 13.0)
    # the glass front: mullions every 150, a transom at 320, sliding doors in the middle (slid open). It and the side
    # walls stand 10 cm inside the plinth's edge, so no frame or base hangs past the granite over the ground.
    hyg = hy_ - 10.0
    n = int(round(2.0 * hyg / 150.0))
    pw = 2.0 * hyg / n
    door = n // 2
    for i in range(n):
        y0 = -hyg + i * pw
        if i in (door - 1, door) and n % 2 == 0 or i == door and n % 2 == 1:
            f.slab("front_glass", M["glass"], xf - 1.0, xf + 1.0, y0 + 3.0, y0 + pw - 3.0, 334.0, LOBBY_H - 104.0)
            f.slab("door_head", M["dark"], xf - 8.0, xf + 8.0, y0, y0 + pw, 300.0, 334.0)
        else:
            f.slab("front_glass", M["glass"], xf - 1.0, xf + 1.0, y0 + 3.0, y0 + pw - 3.0, 4.0, 314.0)
            f.slab("front_glass", M["glass"], xf - 1.0, xf + 1.0, y0 + 3.0, y0 + pw - 3.0, 326.0, LOBBY_H - 104.0)
            f.slab("front_transom", M["silver"], xf - 7.0, xf + 7.0, y0, y0 + pw, 314.0, 326.0)
        f.slab("front_mullion", M["silver"], xf - 9.0, xf + 9.0, y0 - 4.0, y0 + 4.0, 0.0, LOBBY_H - 104.0)
    f.slab("front_mullion", M["silver"], xf - 9.0, xf + 9.0, hyg - 4.0, hyg + 4.0, 0.0, LOBBY_H - 104.0)
    dy0 = -hyg + (door - (1 if n % 2 == 0 else 0)) * pw
    dy1 = -hyg + (door + 1) * pw
    dw = dy1 - dy0
    for ya, yb in ((dy0 - dw / 2.0, dy0), (dy1, dy1 + dw / 2.0)):      # the two leaves, slid open behind the panes
        f.slab("door_leaf", M["glass"], xf - 15.0, xf - 13.0, ya + 2.0, yb - 2.0, 2.0, 296.0)
        f.slab("door_leaf_edge", M["silver"], xf - 16.0, xf - 12.0, yb - 4.0 if ya < dy0 else ya, yb if ya < dy0
               else ya + 4.0, 2.0, 296.0)
    f.slab("door_track", M["steel"], xf - 18.0, xf - 8.0, dy0 - (dy1 - dy0) / 2.0, dy1 + (dy1 - dy0) / 2.0,
           288.0, 300.0)
    f.slab("door_sill", M["steel"], xf - 20.0, xf - 6.0, dy0 - (dy1 - dy0) / 2.0, dy1 + (dy1 - dy0) / 2.0, 0.0, 2.0)
    f.text("lobby_line", DECK_NAME + "  " + DECK_LINE, xf + 4.0, 0.0, 360.0, 0.0, 26.0, WHITE_TEXT)
    # side walls: glass with mullions on a granite base, and the stone back wall with the express lifts
    xb = -hx_ + 40.0                   # the back wall's inner face: the side walls run from here to the front
    for s in (-1.0, 1.0):
        y = s * hyg
        f.slab("side_base", M["granite"], xb, xf, y - 10.0, y + 10.0, 0.0, 30.0)
        f.slab("side_head", M["dark"], xb, xf, y - 6.0, y + 6.0, LOBBY_H - 14.0, LOBBY_H)
        k = int(round((xf - xb) / 150.0))
        for i in range(k):
            x0 = xb + i * (xf - xb) / k
            x1 = x0 + (xf - xb) / k
            f.slab("side_glass", M["glass"], x0 + 3.0, x1 - 3.0, y - 1.0, y + 1.0, 28.0, LOBBY_H - 12.0)
            f.slab("side_mullion", M["silver"], max(x0 - 4.0, xb), x0 + 4.0, y - 9.0, y + 9.0, 0.0, LOBBY_H)
    f.slab("back_wall", M["stone"], -hx_, -hx_ + 40.0, -hy_, hy_, 0.0, LOBBY_H)
    for i, y in enumerate((-160.0, 160.0)):
        f.slab("lift_portal", M["steel"], -hx_ + 40.0, -hx_ + 56.0, y - 90.0, y + 90.0, 0.0, 290.0)
        f.slab("lift_leaf", M["silver"], -hx_ + 56.0, -hx_ + 58.0, y - 65.0, y + 65.0, 0.0, 260.0)
        f.slab("lift_seam", M["dark"], -hx_ + 58.0, -hx_ + 58.6, y - 0.8, y + 0.8, 0.0, 260.0)
        f.slab("lift_indicator", M["glow_cool"], -hx_ + 56.0, -hx_ + 57.0, y - 20.0, y + 20.0, 272.0, 282.0)
    f.slab("lift_sign_panel", M["black"], -hx_ + 40.0, -hx_ + 44.0, -360.0, 360.0, 330.0, 430.0)
    f.text("lift_sign", DECK_NAME + " EXPRESS", -hx_ + 46.0, 0.0, 380.0, 0.0, 40.0, WARM_TEXT)
    # reception desk, queue line, screen wall, benches, trees, ceiling lights
    rx = -hx_ + 420.0
    f.slab("desk_body", M["stone"], rx - 40.0, rx + 40.0, hy_ - 560.0, hy_ - 160.0, 0.0, 105.0)
    f.slab("desk_glow", M["glow_soft"], rx + 40.0, rx + 41.0, hy_ - 550.0, hy_ - 170.0, 10.0, 90.0)
    f.slab("desk_top", M["quartz"], rx - 46.0, rx + 46.0, hy_ - 566.0, hy_ - 154.0, 105.0, 110.0)
    for y in (hy_ - 450.0, hy_ - 280.0):
        f.slab("desk_screen", M["black"], rx - 30.0, rx - 28.0, y - 25.0, y + 25.0, 110.0, 150.0)
    qx0, qx1 = -hx_ + 160.0, xf - 260.0
    for s in (-1.0, 1.0):
        y = s * 110.0
        x = qx0
        prev = None
        while x <= qx1:
            f.cyl("stanchion_base", M["steel"], x, y, 0.0, 2.0, 16.0)
            f.cyl("stanchion_post", M["steel"], x, y, 2.0, 98.0, 3.0)
            if prev is not None:
                f.slab("stanchion_belt", M["black"], prev + 3.0, x - 3.0, y - 0.8, y + 0.8, 86.0, 94.0)
            prev = x
            x += 140.0
    sy = -hy_ + 60.0
    f.slab("screen_wall", M["dark"], -hx_ + 200.0, xf - 200.0, sy - 20.0, sy + 20.0, 0.0, 600.0)
    for z0, z1, key in ((200.0, 330.0, "screen_city"), (330.0, 440.0, "screen_dusk"), (440.0, 580.0, "screen_sky")):
        f.slab("screen_face", M[key], -hx_ + 220.0, xf - 220.0, sy + 20.0, sy + 22.0, z0, z1)
    f.text("screen_title", "THE VIEW FROM THE TOP", (xf - hx_) / 2.0, sy + 24.0, 140.0, 90.0, 40.0, WHITE_TEXT)
    for x in (-hx_ + 260.0, xf - 320.0):
        f.slab("bench", M["stone"], x - 90.0, x + 90.0, -hy_ + 300.0, -hy_ + 350.0, 0.0, 44.0)
        f.slab("bench_cushion", M["fabric_dark"], x - 86.0, x + 86.0, -hy_ + 302.0, -hy_ + 348.0, 44.0, 50.0)
    for x in (-hx_ + 120.0, xf - 110.0):
        indoor_tree(f, M, x, hy_ - 110.0)
    for x in range(int(-hx_ + 150.0), int(xf - 50.0), 160):
        f.slab("ceiling_light", M["glow_warm"], x - 4.0, x + 4.0, -hy_ + 80.0, hy_ - 80.0, LOBBY_H - 4.0, LOBBY_H)
    b.flush()
    for i, (x, y) in enumerate(((-hx_ / 2.0, -hy_ / 2.0), (xf / 2.0, hy_ / 2.0))):
        wx, wy = f.w(x, y)
        point_light(f"lobby_light_{i}", wx, wy, floor + 600.0, 2400.0, 1600.0)
    count("lobby")
    log(f"lobby: {where}, floor z {floor:.0f} (ground {g0:.0f}..{g1:.0f}), facing yaw {yaw:.0f}; named {DECK_NAME}; "
        f"street {drop:.0f} cm under the floor past the front ({len(fz)} of 7 traces): {nr} riser(s) of {rise:.1f} cm")


# ------------------------------------------------------------------ run
def find_roof(clear, cx, cy):
    """Trace the coping round the spire: 8 points at 400 cm (inside the coping, outside the spire's collar)."""
    plan = G + PLAN_COPING
    hits = []
    for i in range(8):
        x, y = pol(400.0, i * 45.0 + 22.5)
        h = trace_down(clear, cx + x, cy + y, G + PLAN_TIP + 1000.0, skip_veg=False)
        if h is not None:
            hits.append(h)
    tip = trace_down(clear, cx, cy, G + PLAN_TIP + 1000.0, skip_veg=False)
    log(f"spire tip trace: {'z %.0f (%s)' % tip if tip else 'no hit'}; plan tip z {G + PLAN_TIP:.0f}")
    if len(hits) < 6:
        log(f"crown: skipped, only {len(hits)} of 8 roof traces hit anything")
        return None
    zs = sorted(z for z, _ in hits)
    labels = sorted({lb for _, lb in hits})
    med = zs[len(zs) // 2]
    log(f"roof found: coping top z {med:.0f} ({(med - G) / 100.0:.1f} m above the street; traces "
        f"{zs[0]:.0f}..{zs[-1]:.0f} on {', '.join(labels)}); plan z {plan:.0f}")
    if any(not lb.startswith(TOWER) for lb in labels):
        log("crown: skipped, the roof traces hit something that isn't the landmark tower")
        return None
    if zs[-1] - zs[0] > 30.0:
        log("crown: skipped, the traced roof isn't flat (> 30 cm across the coping)")
        return None
    if abs(med - plan) > ROOF_TOL:
        log(f"crown: skipped, the traced roof is {med - plan:+.0f} cm off the plan coping: not the expected crown")
        return None
    return med


def run():
    # the plan and the materials first: if either fails, the last build stays in the level
    block = DP.OBS_TOWER_BLOCK
    x0, x1, y0, y1 = CP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    hx, hy = (x1 - x0) / 2.0, (y1 - y0) / 2.0
    log(f"{block}: x {x0:.0f}..{x1:.0f}, y {y0:.0f}..{y1:.0f}; the landmark stands at its centre {cx:.0f}, {cy:.0f}")
    M = build_materials()
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors")
    clear = CC.Clearance(own_prefix=P, log=log, clear_vegetation=True)
    try:
        deck = find_roof(clear, cx, cy)
        if deck is not None:
            box = (cx - R1 - 50.0, cx + R1 + 50.0, cy - R1 - 50.0, cy + R1 + 50.0, deck + 1.0, deck + CROWN_TOP + 50.0)
            others = sorted({lb for lb, _ in obstacles(clear, box, 0.0) if not lb.startswith(TOWER)})
            prot = protected_hit(box)
            if prot or others:
                log(f"crown: skipped, blocked by {prot or ', '.join(others[:4])}")
                clear.skipped += 1
            else:
                clear.claim(*box)
                build_crown(clear, M, cx, cy, deck)
                count("crown")
    except Exception as e:  # noqa: BLE001
        log(f"FAILED on the crown: {e}\n{traceback.format_exc()[-1500:]}")
    try:
        build_lobby(clear, M, cx, cy, hx, hy)
    except Exception as e:  # noqa: BLE001
        log(f"FAILED on the lobby: {e}\n{traceback.format_exc()[-1500:]}")
    spawn_texts()
    log(f"lights: {LIGHTS[0]} point lights, no shadows")
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(placed.items())))
    log(f"skipped {clear.skipped} spots that were not clear; cleared {clear.cleared} tree/shrub pieces in the way")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
unreal.log("OBSDECK " + " | ".join(L)[-1500:])
