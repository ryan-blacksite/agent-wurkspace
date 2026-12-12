"""Job 64, strip_arena: the arena at the west end of the Strip, with bars round it (label prefix arenx_, folder
City/Strip/Arena, new materials only in /Game/City/Strip/Arena).

SWARM.md job 64, word for word:
"On `STRIP_ARENA_BLOCKS` at the west end of the Strip: an arena for game nights and concerts. An oval glass and white
panel bowl with a lit LED band round the top (showing a generic event graphic), a big forecourt plaza facing the
boulevard, and a row of sports bars and pubs with patios along the forecourt. Exterior only, plus the main entrance
hall."

SWARM.md's Strip theme (job 36, which also covers 64 and 65):
"The boulevard is the cross street between rows S4 and S5 (y -49500..-46500), from the Paseo west to the west edge
avenue. ... The towers are tall, curved or stepped glass in white, silver and pale grey (no gold, no brown), lit at
night. `STRIP_ARENA_BLOCKS` and `STRIP_THEATER_BLOCK` are kept for 64 and 65."

Where (all from the plan modules, nothing hard-coded):
- district_plan.STRIP_ARENA_BLOCKS gives the two blocks, outskirts_plan.block() their rectangles. The boulevard is the
  gap between them (checked against district_plan.DISTRICTS["strip"]["centre"]); the arena takes the block on one
  side (D-S5, south of the Strip), its forecourt and entrance face the boulevard, and the other block (D-S4, across
  the Strip) becomes the fan square: a row of bars round a square with a big outdoor screen, facing the arena.
- Everything is laid out in a frame whose +y points at the boulevard, so it is right whichever side the arena is on.

What it builds:
- The arena (about 72 m x 48 m, about 40 m to the top of the roof) on a stone site terrace set on the measured ground:
  - a lit concourse ring at street level: a glass wall set back under the overhanging bowl, white columns, a warm
    lit back wall, ceiling light lines and a lit soffit edge, so the ring glows from the street;
  - the sculpted bowl above it: five flaring tiers of white metal panels (each panel its own piece, with real joints)
    and dark glass ribbons with mullions, a warm light line under every tier's ledge, and slim white fins leaning out
    with the flare;
  - the LED band round the top: a black media ring with an LED-mesh of slats over a wave graphic in blue, cyan,
    violet and white, the event title panels front and back, white edge lines, then a white cornice;
  - a shallow pale metal dome roof with 36 ribs and a lit oculus drum;
  - four gates (glass doors in steel portals under lit canopies with gate letters) and the main entrance hall.
- The main entrance hall (enterable) on the boulevard side: a glass box with open doors, a deep cantilevered canopy
  on tie rods with downlights and the arena's invented name, the name again in big letters on the roof, and inside a
  polished floor, columns, two box-office counters, a turnstile line, lit ceiling strips and a hanging welcome screen.
  It opens straight into the concourse ring.
- The forecourt plaza: pale paving with real joints and dark granite bands, a granite medallion in front of the doors,
  palms with uplights, light masts, benches, two lit event pylons at the Strip edge, bollards, and grand steps down
  to the sidewalk when the terrace sits above it. Planted beds with trees round the bowl's sides and back. The
  terrace's faces are coursed ashlar, and its back and sides carry a glass balustrade wherever the deck stands more
  than 50 cm over job 34's sidewalks outside.
- Six sports bars and pubs along the forecourt (three each side, facing the plaza), and four more on the fan square
  across the Strip: two storeys, lit storefronts showing the bar and its screens inside, sign bands with invented
  names, awnings or canopies, patios with planters, glass screens, tables, umbrellas, heaters and string lights; some
  with a roof terrace.
- The fan square: paving (with steps down to the sidewalk when it stands proud of it), a big outdoor screen on steel
  legs, beer-garden tables, string lights, trees in planters, and a grove on the rest of the block. Grove crowns and
  the square's tall pieces keep 90 cm inside the block line, clear of job 34's street-tree crowns over the sidewalks.

Method, as the city rules ask:
- Additions only: at the start it destroys only its own arenx_ actors. Removes: only trees and shrubs inside its own
  pieces' boxes (landmark rule: city_clear.Clearance(..., clear_vegetation=True), each one logged).
- Heights come from downward ground traces (Clearance.ground), never a guess. The arena terrace is all-or-nothing
  (blocked or far too steep: logged, nothing built there); the bars, square and trees on the other block are checked
  one by one and skipped (logged) where blocked or too steep.
- Every repeated piece is instanced: one InstancedStaticMeshComponent actor per part and material.
- No browns: white, pale stone, greys, glass, brushed and dark metal, black, green planting, warm and cool light.

Run in the live editor (PC session only, after jobs 34 and 36 are in the level):
    py "Scripts/strip_arena.py"
Log: strip_arena.txt next to this script.
"""
import math
import os
import random
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import city_plan as CP  # noqa: E402
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "arenx_"
FOLDER = "City/Strip/Arena"
ASSETS = "/Game/City/Strip/Arena"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
PALM = "/Game/Exterior/Props/SM_ext_palm"       # on main: unreal/Content/Exterior/Props/SM_ext_palm.uasset

ARENA_NAME = "SOLSTICE ARENA"                     # invented
EVENT_TITLE = "GAME NIGHT"
EVENT_TITLE_BACK = "LIVE TONIGHT"
BAR_NAMES = ["THE BLUE LINE", "EXTRA TIME", "FULL COURT", "THE BULLPEN", "SIXTH MAN TAP",
             "GRANDSTAND", "POWER PLAY", "THE DUGOUT", "BUZZER BEATER", "HAT TRICK HOUSE"]

G = CP.G
GROUND_MAX = 50000.0     # a trace hit above this is the sky or a stray hit, not ground
KEEP = 30.0              # buildings stay this far inside the block line; job 34's sidewalk starts 0.5 cm outside it,
                         # filled above the block's ground, so the strip between gets a sill at sidewalk level

# ------------------------------------------------------------------ the arena (site frame: +x along the Strip, +y toward it,
# origin at the block centre, z up from the terrace deck)
BA, BB = 3600.0, 2400.0  # bowl semi-axes at the main skin line (72 m x 48 m)
BCY = -1600.0            # bowl centre: 4 m of terrace behind it, the forecourt in front
N = 128                  # straight pieces round one ring (even, so alternating tops close)
SITE_SLOPE = 1200.0      # ground range under the terrace it can bridge as a retaining podium; more: skip
MAX_FRONT_DROP = 600.0   # terrace deck above the sidewalk: more than the grand steps can climb in front: skip
Z_STEP = 25.0            # deck above the highest ground under the terrace
FOUND = 150.0            # the podium reaches this far below the lowest ground
STEP_RUN, STEP_MAX_RISE = 36.0, 16.0

CONC_O = -220.0          # concourse glass, set back under the bowl
CONC_BACK = -940.0       # the concourse's lit back wall
CONC_H = 815.0           # concourse ceiling
SKIN_Z0 = 900.0          # the bowl's skin starts here
TIERS, TIER_H, PANEL_H, FLARE = 5, 320.0, 196.0, 60.0
LED_Z0 = SKIN_Z0 + TIERS * TIER_H     # 2500
LED_Z1 = LED_Z0 + 650.0               # 3150
LED_O = TIERS * FLARE                 # 300
CORNICE_Z1 = LED_Z1 + 140.0           # 3290
DOME_RZ = 560.0
GATES = {"A": 0.0, "B": 55.0, "C": 125.0, "D": 180.0}   # ellipse angles (degrees, 90 = the Strip side)

HALL_HW = 1500.0         # main entrance hall half width
HALL_FRONT = 1900.0      # its glass front (y in the site frame)
HALL_H = 822.0
CANOPY_Y1, CANOPY_HW, CANOPY_Z = 2600.0, 2000.0, 520.0

FC_HW = 2440.0           # forecourt half width between the bar patios
BAR_W, BAR_D, PATIO_D = 1260.0, 1300.0, 700.0
BAR_ROW_Y0 = 520.0       # forecourt bar rows run from here to the Strip edge

# ------------------------------------------------------------------ the fan square block
FS_BAR_W = 1150.0
FS_STEP_ROOM = 300.0     # room in front of each bar's patio for steps up to its plinth
FS_SQ_HW = 1800.0
FS_SQ_DEPTH = 3200.0
BAR_SLOPE = 150.0        # ground range under a bar and its patio; more: skip that bar
GROVE_CROWN = 290.0      # a grove tree's crown reaches (110 + 140) x 1.1 = 275 cm from its trunk
CROWN_ROOM = 90.0        # job 34's street-tree crowns reach up to ~65 cm into the block (R = H x 0.36 x 1.12 plus
                         # a leaf mass, from a trunk 350 cm outside): crowns and tall boxes keep this far in
SQ_HIGH_INSET = CROWN_ROOM - KEEP   # above 2.5 m the fan square keeps CROWN_ROOM back from the block line
GUARD_H = 50.0           # deck edges standing more than this over the ground outside get a glass balustrade
GUARD_RUN = 300.0        # the edge is measured, and glazed, in runs this long
EDGE_RUN = 250.0         # the block-line strips and the flights down to the Strip are fitted to job 34's sidewalk in
                         # runs about this long
SQ_SLOPE = 120.0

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

    def __init__(self):
        self.q = {}
        self.warned = 0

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

    def cyl(self, key, mat, x, y, z0, z1, r, yaw=0.0, pitch=0.0):
        h = abs(z1 - z0)
        if h < 0.3 or r < 0.3:
            return
        self._add(key, CYL, mat, xform(x, y, (z0 + z1) / 2.0, yaw, pitch, r / 50.0, r / 50.0, h / 100.0))

    def ell(self, key, mat, x, y, z, rx, ry, rz, yaw=0.0):
        if rx < 0.3 or ry < 0.3 or rz < 0.3:
            return
        self._add(key, SPHERE, mat, xform(x, y, z, yaw, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, key, path, x, y, z, yaw, scale):
        self._add(key, path, None, xform(x, y, z, yaw, 0.0, scale, scale, scale))

    def flush(self):
        n = 0
        names = {}
        for (key, mesh, mname), (mat, ts) in self.q.items():
            names[key] = names.get(key, 0) + 1
            label = key if names[key] == 1 else f"{key}_{mname}"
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

    def wrect(self, lx0, lx1, ly0, ly1):
        pts = [self.w(a, b) for a in (lx0, lx1) for b in (ly0, ly1)]
        return (min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts))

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

    def mesh(self, key, path, lx, ly, lz, yaw, scale):
        x, y = self.w(lx, ly)
        self.b.mesh(key, path, x, y, self.oz + lz, self.yaw + yaw, scale)

    def text(self, label, text, lx, ly, lz, yaw, size, color):
        x, y = self.w(lx, ly)
        TEXT_Q.append((label, text, x, y, self.oz + lz, self.yaw + yaw, size, color))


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
    log(f"text: {n} lit names and titles")
    count("text", n)


def point_light(label, x, y, z, cd, radius, color=(255, 214, 165)):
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
        # stone and paving
        "stone": ("M_Arenx_Stone", (0.72, 0.715, 0.70), 0.72),
        "stone_dark": ("M_Arenx_StoneDark", (0.36, 0.37, 0.38), 0.62),
        "paving": ("M_Arenx_Paving", (0.62, 0.615, 0.595), 0.76),
        "joint": ("M_Arenx_Joint", (0.30, 0.30, 0.30), 0.85),
        "granite": ("M_Arenx_Granite", (0.12, 0.125, 0.13), 0.42),
        "polished": ("M_Arenx_PolishedFloor", (0.80, 0.80, 0.785), 0.16),
        "polished_dark": ("M_Arenx_PolishedDark", (0.06, 0.062, 0.066), 0.14, 0.2),
        # skins and metals
        "panel": ("M_Arenx_WhitePanel", (0.86, 0.87, 0.88), 0.32, 0.35),
        "panel_grey": ("M_Arenx_GreyPanel", (0.50, 0.515, 0.53), 0.36, 0.30),
        "charcoal": ("M_Arenx_Charcoal", (0.075, 0.078, 0.085), 0.46, 0.25),
        "white": ("M_Arenx_White", (0.90, 0.90, 0.89), 0.45),
        "silver": ("M_Arenx_Silver", (0.72, 0.74, 0.76), 0.24, 1.0),
        "steel": ("M_Arenx_Steel", (0.58, 0.60, 0.62), 0.32, 1.0),
        "dark": ("M_Arenx_DarkMetal", (0.045, 0.047, 0.052), 0.38, 0.90),
        "black": ("M_Arenx_Black", (0.012, 0.012, 0.014), 0.50, 0.30),
        "roof": ("M_Arenx_RoofMetal", (0.70, 0.71, 0.72), 0.38, 0.55),
        "membrane": ("M_Arenx_RoofMembrane", (0.42, 0.43, 0.44), 0.85),
        # glass
        "glass": ("M_Arenx_Glass", (0.035, 0.055, 0.070), 0.04, 0.70),
        "glass_clear": ("M_Arenx_GlassClear", (0.040, 0.065, 0.080), 0.02, 0.35, None, 0.30),
        # light
        "conc_wall": ("M_Arenx_ConcourseWall", (0.92, 0.86, 0.74), 0.55, 0.0, 1.3),
        "bar_glow": ("M_Arenx_BarInterior", (1.00, 0.74, 0.46), 0.60, 0.0, 1.1),
        "warm": ("M_Arenx_WarmLED", (1.00, 0.82, 0.56), 0.40, 0.0, 6.0),
        "soffit_glow": ("M_Arenx_SoffitGlow", (1.00, 0.90, 0.76), 0.50, 0.0, 0.9),
        "led_white": ("M_Arenx_LED_White", (1.00, 0.98, 0.95), 0.40, 0.0, 8.0),
        "led_blue": ("M_Arenx_LED_Blue", (0.10, 0.40, 1.00), 0.40, 0.0, 7.0),
        "led_cyan": ("M_Arenx_LED_Cyan", (0.15, 0.85, 1.00), 0.40, 0.0, 6.0),
        "led_violet": ("M_Arenx_LED_Violet", (0.55, 0.22, 1.00), 0.40, 0.0, 6.0),
        "led_dim": ("M_Arenx_LED_Dim", (0.02, 0.05, 0.13), 0.50, 0.0, 1.6),
        "screen": ("M_Arenx_Screen", (0.30, 0.55, 0.95), 0.30, 0.0, 2.6),
        "sign": ("M_Arenx_SignWhite", (1.00, 0.95, 0.86), 0.40, 0.0, 4.0),
        # planting and fabric
        "leaf1": ("M_Arenx_LeafA", (0.060, 0.120, 0.050), 0.78),
        "leaf2": ("M_Arenx_LeafB", (0.085, 0.160, 0.070), 0.78),
        "leaf3": ("M_Arenx_LeafC", (0.045, 0.090, 0.042), 0.82),
        "trunk": ("M_Arenx_Trunk", (0.11, 0.105, 0.10), 0.90),
        "soil": ("M_Arenx_Soil", (0.025, 0.025, 0.026), 0.95),
        "canvas": ("M_Arenx_CanvasWhite", (0.86, 0.86, 0.84), 0.82),
        "canvas_dark": ("M_Arenx_CanvasCharcoal", (0.09, 0.095, 0.10), 0.85),
    }
    out = {}
    for key, s in specs.items():
        out[key] = make_mat(*s)
    log(f"materials: {len(out)} in {ASSETS}")
    return out


# ------------------------------------------------------------------ where: the Strip's west end, from the plans
def find_site():
    names = list(DP.STRIP_ARENA_BLOCKS)
    rects = {n: OP.block(n) for n in names}
    strip_y = DP.DISTRICTS["strip"]["centre"][1]
    y_lo, y_hi = None, None
    if len(names) >= 2:
        a, b = rects[names[0]], rects[names[1]]
        lo, hi = (a, b) if a[2] < b[2] else (b, a)
        if hi[2] > lo[3] and abs(a[0] - b[0]) < 1.0:
            y_lo, y_hi = lo[3], hi[2]
            strip_y = (y_lo + y_hi) / 2.0
    # the arena takes the block south of the boulevard (further from downtown); the other one is the fan square
    south = [n for n in names if (rects[n][2] + rects[n][3]) / 2.0 < strip_y]
    north = [n for n in names if n not in south]
    arena = south[0] if south else names[0]
    fan = north[0] if north else None
    log(f"STRIP_ARENA_BLOCKS {names}: arena on {arena} {rects[arena]}, fan square on {fan} "
        f"{rects.get(fan)}; boulevard axis y {strip_y:.0f}"
        + (f" (gap y {y_lo:.0f}..{y_hi:.0f})" if y_lo is not None else " (from DISTRICTS['strip'])"))
    if abs(strip_y - DP.DISTRICTS["strip"]["centre"][1]) > 100.0:
        log(f"note: the gap between the blocks ({strip_y:.0f}) is not the Strip's centre line "
            f"({DP.DISTRICTS['strip']['centre'][1]:.0f}); building to the blocks")
    west = min(r[0] for r in rects.values())
    log(f"the Strip's west end: block line x {west:.0f}, the west edge avenue beyond it")
    return arena, fan, strip_y


def frame_for(b, block, strip_y, oz):
    """Site frame on a block: origin at its centre, +y pointing at the boulevard. Returns (frame, half x, half y)."""
    x0, x1, y0, y1 = OP.block(block)
    cy = (y0 + y1) / 2.0
    yaw = 0.0 if strip_y > cy else 180.0
    return Frame(b, (x0 + x1) / 2.0, cy, oz, yaw), (x1 - x0) / 2.0, (y1 - y0) / 2.0


def ground(clear, x, y):
    z = clear.ground(x, y)
    if z is None or z > GROUND_MAX or z < -20000.0:
        return None
    return z


def ground_rect(clear, f, lx0, lx1, ly0, ly1, n=5):
    """(min, max, known, total) of the ground under a local rectangle on an n x n grid."""
    hs, tot = [], 0
    for i in range(n):
        for j in range(n):
            lx = lx0 + (lx1 - lx0) * i / (n - 1.0)
            ly = ly0 + (ly1 - ly0) * j / (n - 1.0)
            tot += 1
            z = ground(clear, *f.w(lx, ly))
            if z is not None:
                hs.append(z)
    if not hs:
        return None
    return min(hs), max(hs), len(hs), tot


# ------------------------------------------------------------------ ellipse rings (site frame, z from the deck)
def ell_at(o, t):
    """Point on the bowl's ellipse at offset o (cm, + outward) and angle t (rad); its tangent yaw and arc rate."""
    a, b = BA + o, BB + o
    x, y = a * math.cos(t), BCY + b * math.sin(t)
    tx, ty = -a * math.sin(t), b * math.cos(t)
    return x, y, math.degrees(math.atan2(ty, tx)), math.hypot(tx, ty)


def ring(f, key, mat, o, z0, z1, thick, n=N, skip=None, gap=-8.0, jit=0.4):
    """A closed ring of n straight pieces round the bowl at offset o (centre of the thickness). Each piece is as long as
    the ring's outer edge needs (so no wedge gaps), minus gap (negative: overlap). Neighbouring tops alternate by jit."""
    for i in range(n):
        t = 2.0 * math.pi * (i + 0.5) / n
        if skip is not None and skip(i, t):
            continue
        x, y, yaw, _ = ell_at(o, t)
        rate = ell_at(o + thick / 2.0, t)[3]
        seg = rate * 2.0 * math.pi / n - gap
        dz = jit if i % 2 else 0.0
        f.box(key, mat, x, y, (z0 + z1 + dz) / 2.0, seg, thick, (z1 - z0) + dz, yaw)


def boundary(o, i, n=N):
    """Point and outward-normal yaw at the joint before piece i."""
    t = 2.0 * math.pi * i / n
    x, y, yaw, _ = ell_at(o, t)
    return x, y, yaw - 90.0, t


def in_hall(x, y, pad=40.0):
    return abs(x) < HALL_HW + pad and y > BCY


def near_gate(x, y, dist):
    for g in GATES.values():
        gx, gy, _, _ = ell_at(0.0, math.radians(g))
        if math.hypot(x - gx, y - gy) < dist:
            return True
    return False


# ------------------------------------------------------------------ small parts
def tree(f, M, rng, lx, ly, z0, scale=1.0):
    """A broadleaf tree: trunk, two limbs, a loose crown of seven leaf masses in three greens."""
    h = rng.uniform(700.0, 900.0) * scale
    f.cyl("tree_trunk", M["trunk"], lx, ly, z0, z0 + h * 0.55, rng.uniform(12.0, 16.0) * scale)
    for s in (-1.0, 1.0):
        a = rng.uniform(0.0, 360.0)
        f.box("tree_limb", M["trunk"], lx + s * 14.0, ly, z0 + h * 0.58, 150.0 * scale, 11.0 * scale,
              11.0 * scale, yaw=a, pitch=s * 38.0)
    for i in range(7):
        ang = rng.uniform(0.0, 2.0 * math.pi)
        rr = rng.uniform(20.0, 110.0) * scale
        rad = rng.uniform(95.0, 140.0) * scale
        f.ell(("tree_crown1", "tree_crown2", "tree_crown3")[i % 3], M[("leaf1", "leaf2", "leaf3")[i % 3]],
              lx + math.cos(ang) * rr, ly + math.sin(ang) * rr, z0 + h * (0.68 + 0.05 * i),
              rad, rad * rng.uniform(0.85, 1.05), rad * rng.uniform(0.6, 0.8))


def planter_tree(f, M, rng, lx, ly, size=320.0, scale=0.9):
    s = size / 2.0
    for dx0, dx1, dy0, dy1 in ((-s, s, -s, -s + 18.0), (-s, s, s - 18.0, s), (-s, -s + 18.0, -s + 18.0, s - 18.0),
                               (s - 18.0, s, -s + 18.0, s - 18.0)):
        f.slab("planter_wall", M["stone_dark"], lx + dx0, lx + dx1, ly + dy0, ly + dy1, 0.0, 56.0)
    f.slab("planter_cap", M["stone"], lx - s - 2.0, lx + s + 2.0, ly - s - 2.0, ly - s + 20.0, 56.0, 60.0)
    f.slab("planter_cap", M["stone"], lx - s - 2.0, lx + s + 2.0, ly + s - 20.0, ly + s + 2.0, 56.0, 60.0)
    f.slab("planter_soil", M["soil"], lx - s + 18.0, lx + s - 18.0, ly - s + 18.0, ly + s - 18.0, 0.0, 50.0)
    for k in range(4):
        a = math.radians(45.0 + 90.0 * k)
        f.ell("shrub", M["leaf2"] if k % 2 else M["leaf3"], lx + math.cos(a) * s * 0.55, ly + math.sin(a) * s * 0.55,
              62.0, 34.0, 30.0, 22.0)
    tree(f, M, rng, lx, ly, 50.0, scale)


def palm(f, M, palm_ok, rng, lx, ly):
    """A palm in a round steel grate with an uplight (the palm mesh when it loads, else nothing but the grate)."""
    f.cyl("grate", M["dark"], lx, ly, 0.0, 2.2, 75.0)
    f.cyl("grate_soil", M["soil"], lx, ly, 0.0, 2.6, 40.0)
    f.cyl("uplight", M["warm"], lx + 48.0, ly, 0.0, 3.4, 7.0)
    if palm_ok:
        f.mesh("palm", PALM, lx, ly, 0.0, rng.uniform(0.0, 360.0), rng.uniform(1.05, 1.25))
        count("palm")


def bench(f, M, lx, ly, yaw):
    g = f.sub(lx, ly, yaw)
    g.slab("bench_seat", M["stone"], -24.0, 24.0, -110.0, 110.0, 34.0, 46.0)
    for y in (-85.0, 85.0):
        g.slab("bench_leg", M["dark"], -18.0, 18.0, y - 8.0, y + 8.0, 0.0, 34.0)
    g.slab("bench_back", M["dark"], -26.0, -20.0, -100.0, 100.0, 46.0, 86.0)


def bollard(f, M, lx, ly):
    f.cyl("bollard", M["dark"], lx, ly, 0.0, 90.0, 10.0)
    f.cyl("bollard_glow", M["warm"], lx, ly, 74.0, 80.0, 10.6)


def light_mast(f, M, lx, ly, yaw, h=1200.0):
    f.cyl("mast_base", M["dark"], lx, ly, 0.0, 60.0, 24.0)
    f.cyl("mast", M["steel"], lx, ly, 60.0, h, 11.0)
    g = f.sub(lx, ly, yaw)
    g.slab("mast_arm", M["dark"], -80.0, 80.0, -6.0, 6.0, h - 12.0, h)
    for dx in (-70.0, 0.0, 70.0):
        g.slab("mast_head", M["dark"], dx - 22.0, dx + 22.0, -18.0, 18.0, h - 40.0, h - 12.0)
        g.slab("mast_lens", M["warm"], dx - 18.0, dx + 18.0, -14.0, 14.0, h - 42.0, h - 40.0)


def table_set(f, M, lx, ly, rng, umbrella=False, umat=None):
    """A bistro table with three chairs facing it, and sometimes a market umbrella."""
    f.cyl("tbl_base", M["dark"], lx, ly, 0.0, 4.0, 24.0)
    f.cyl("tbl_col", M["steel"], lx, ly, 4.0, 72.0, 3.5)
    f.cyl("tbl_top", M["white"], lx, ly, 72.0, 75.0, 36.0)
    a0 = rng.uniform(0.0, 120.0)
    for k in range(3):
        ang = math.radians(a0 + k * 120.0)
        cx, cy = lx + math.cos(ang) * 64.0, ly + math.sin(ang) * 64.0
        cyaw = math.degrees(math.atan2(ly - cy, lx - cx))       # +x of the chair points at the table
        g = f.sub(cx, cy, cyaw)
        g.slab("chair_seat", M["charcoal"], -20.0, 20.0, -21.0, 21.0, 43.0, 47.0)
        g.slab("chair_back", M["charcoal"], -22.0, -18.0, -20.0, 20.0, 47.0, 84.0)
        for lx2, ly2 in ((-17.0, -17.0), (-17.0, 17.0), (17.0, -17.0), (17.0, 17.0)):
            g.slab("chair_leg", M["steel"], lx2 - 1.5, lx2 + 1.5, ly2 - 1.5, ly2 + 1.5, 0.0, 43.0)
    if umbrella:
        f.cyl("umb_pole", M["steel"], lx, ly, 75.0, 255.0, 2.6)
        f.cyl("umb_canopy", umat or M["canvas"], lx, ly, 245.0, 252.0, 125.0)
        f.cyl("umb_crown", umat or M["canvas"], lx, ly, 252.0, 262.0, 40.0)
        f.cyl("umb_cap", M["dark"], lx, ly, 262.0, 268.0, 5.0)


def heater(f, M, lx, ly):
    f.cyl("heat_base", M["dark"], lx, ly, 0.0, 8.0, 22.0)
    f.cyl("heat_pole", M["steel"], lx, ly, 8.0, 200.0, 4.0)
    f.cyl("heat_glow", M["warm"], lx, ly, 200.0, 214.0, 15.0)
    f.cyl("heat_hood", M["dark"], lx, ly, 214.0, 222.0, 42.0)


def string_lights(f, M, p0, p1, z, sag=28.0, every=50.0):
    """Bulbs along a sagging line from p0 to p1 (local xy), hung at z."""
    d = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    n = max(2, int(d / every))
    for k in range(1, n):
        s = k / float(n)
        f.ell("bulb", M["warm"], p0[0] + (p1[0] - p0[0]) * s, p0[1] + (p1[1] - p0[1]) * s,
              z - sag * 4.0 * s * (1.0 - s), 4.5, 4.5, 5.5)


def steps(f, M, lx0, lx1, ly0, top, bottom, n, run, key="step"):
    """n solid steps from top (at ly0) descending toward +y to bottom; a warm line under every third nosing."""
    if n <= 0:
        return 0.0
    rise = (top - bottom) / n
    for i in range(n):
        y0 = ly0 + i * run
        zt = top - rise * (i + 1)
        f.slab(key, M["stone"], lx0, lx1, y0, y0 + run + (2.0 if i < n - 1 else 0.0), min(bottom, zt) - 60.0, zt)
        if i % 3 == 2 and i < n - 1:
            f.slab("step_light", M["warm"], lx0 + 20.0, lx1 - 20.0, y0 + run - 1.0, y0 + run + 1.0,
                   zt - 6.0, zt - 3.0)
    return rise


def edge_walk_runs(clear, f, side, a0, a1, hx, hy, deck):
    """Job 34's sidewalk just outside one block line of the frame (side N = +y, toward the Strip; S, E = +x, W),
    in runs along it from a0 to a1 (local): [(a, b, sidewalk z at a, at b, block ground 15 cm inside the line)], z
    absolute, None where nothing was found. The sidewalk is read at 60 and 250 cm out and the lower kept (a hit on a
    street tree's crown doesn't count); a reading over the deck is ignored. Take it before anything is claimed."""
    out = {"N": 1.0, "S": -1.0, "E": 1.0, "W": -1.0}[side]

    def pt(t, d):
        return (t, out * (hy + d)) if side in ("N", "S") else (out * (hx + d), t)

    def walk(t):
        zs = [ground(clear, *f.w(*pt(t, d))) for d in (60.0, 250.0)]
        zs = [z for z in zs if z is not None and z < deck]
        return min(zs) if zs else None

    n = max(1, int(math.ceil((a1 - a0) / EDGE_RUN)))
    ts = [a0 + (a1 - a0) * i / n for i in range(n + 1)]
    zs = [walk(t) for t in ts]
    runs = []
    for i in range(n):
        wl, wr = zs[i], zs[i + 1]
        if (wl is None) != (wr is None):
            wl = wr = wl if wr is None else wr
        runs.append((ts[i], ts[i + 1], wl, wr, ground(clear, *f.w(*pt((ts[i] + ts[i + 1]) / 2.0, -15.0)))))
    return runs


def edge_slab(f, M, key, mat, side, a, b, zl, zr, inner, line, bot):
    """A slab across the edge strip from inner to line (local), along the edge from a to b, its top sloping from zl
    (at a) to zr (at b) like job 34's sidewalk segments, down to bot (local z throughout)."""
    ln = b - a
    pit = math.degrees(math.atan2(zr - zl, ln))
    th = (zl + zr) / 2.0 - bot
    c, sn = math.cos(math.radians(pit)), math.sin(math.radians(pit))
    mid, cross = (a + b) / 2.0 + sn * th / 2.0, (inner + line) / 2.0
    lx, ly, yaw = (mid, cross, 0.0) if side in ("N", "S") else (cross, mid, 90.0)
    f.box(key, mat, lx, ly, (zl + zr) / 2.0 - c * th / 2.0, ln / c, abs(line - inner), th, yaw, pit)


def edge_sills(clear, f, M, runs, side, inner, line, deck_z, what):
    """Sills at sidewalk level in the strip between a podium face (inner) and the block line (line), run by run,
    wherever job 34's sidewalk stands above the block's ground (else that strip was a trench up to 50 cm deep between
    the two). Each run is checked (margin 0: job 34 starts 0.5 cm past the line) and claimed. Returns runs built."""
    built = 0
    for a, b, wl, wr, g in runs:
        if wl is None or (g is not None and min(wl, wr) <= g + 2.0):
            continue
        zl, zr = min(wl, deck_z) - deck_z, min(wr, deck_z) - deck_z
        low = min(zl, zr, (g - deck_z) if g is not None else zl) - 30.0
        r = f.wrect(*((a, b, inner, line) if side in ("N", "S") else (inner, line, a, b)))
        z0, z1 = deck_z + low, deck_z + max(zl, zr) + 1.0
        if not clear.is_clear(r[0], r[1], r[2], r[3], z0, z1, margin=0.0, what=f"{what} sill"):
            clear.rollback()
            continue
        if not clear.claim(r[0], r[1], r[2], r[3], z0, z1):
            continue
        edge_slab(f, M, "edge_sill", M["stone_dark"], side, a, b, zl, zr, inner, line, low)
        built += 1
    return built


def strip_flight(f, M, runs, y_top, y_edge, n, rise, deck_z, key):
    """Steps from y_top toward the Strip (+y), n level treads of one rise across the flight, cut in the runs; each
    run keeps the treads standing more than 4 cm over the sidewalk in front of it (they die into the slope) and ends
    in a landing whose top follows job 34's sidewalk to y_edge, flush with it. A run with no sidewalk reading keeps
    the whole flight. Returns [kept treads per run]."""
    kept = []
    for a, b, wl, wr, g in runs:
        if wl is None:
            tops = [-rise * (k + 1) for k in range(n)]
            zl = zr = -rise * n
        else:
            zl, zr = min(wl, deck_z) - deck_z, min(wr, deck_z) - deck_z
            tops = [-rise * (k + 1) for k in range(n) if -rise * (k + 1) > max(zl, zr) + 4.0]
        low = min([zl, zr] + tops + ([g - deck_z] if g is not None else [])) - 60.0
        for k, zt in enumerate(tops):
            y0 = y_top + k * STEP_RUN
            last = k == len(tops) - 1
            f.slab(key, M["stone"], a, b, y0, y0 + STEP_RUN + (0.0 if last else 2.0), low, zt)
            if k % 3 == 2 and not last:
                f.slab("step_light", M["warm"], a + 5.0, b - 5.0, y0 + STEP_RUN - 1.0, y0 + STEP_RUN + 1.0,
                       zt - 6.0, zt - 3.0)
        foot = y_top + len(tops) * STEP_RUN
        if wl is not None and foot < y_edge - 1.0:
            edge_slab(f, M, key.replace("step", "landing"), M["stone"], "N", a, b, zl, zr, foot, y_edge, low)
        kept.append(len(tops))
    return kept


# ------------------------------------------------------------------ the arena: terrace, steps, paving
def terrace_guard_runs(clear, f, hx, hy, deck):
    """The open deck edges away from the Strip (the back, and the sides up to the first forecourt bar, whose back
    wall closes the rest), measured in GUARD_RUN lengths 100 cm outside the block line, on job 34's sidewalks.
    Returns [(side, a, b, height of the deck over the ground outside)], a..b along the edge in local cm; the height
    is None where nothing was hit (glazed anyway)."""
    ex, ey0 = hx - KEEP, -hy + KEEP
    runs = []
    for side, a0, a1 in (("S", -ex, ex), ("W", ey0, BAR_ROW_Y0 - 10.0), ("E", ey0, BAR_ROW_Y0 - 10.0)):
        n = max(1, int(math.ceil((a1 - a0) / GUARD_RUN)))
        for i in range(n):
            a, b = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
            m = (a + b) / 2.0
            lx, ly = {"S": (m, -hy - 100.0), "W": (-hx - 100.0, m), "E": (hx + 100.0, m)}[side]
            g = ground(clear, *f.w(lx, ly))
            runs.append((side, a, b, None if g is None else deck - g))
    return runs


def build_terrace_edges(f, M, hx, hy, bot, ly_front, n_steps, guards):
    """The podium's faces get ashlar coursing down to its foot (they stood as one bare slab face up to 2 m over job
    34's sidewalks), and the open edges a frameless glass balustrade with a steel cap, like the Strip edge's, on
    every run where the deck stands more than GUARD_H over the ground outside."""
    ex, ey0, ey1 = hx - KEEP, -hy + KEEP, hy - KEEP
    faces = [(-ex - 1.5, -ex, ey0, ey1), (ex, ex + 1.5, ey0, ey1), (-ex, ex, ey0 - 1.5, ey0)]
    if n_steps:
        faces += [(-ex, -FC_HW, ey1, ey1 + 1.5), (FC_HW, ex, ey1, ey1 + 1.5)]
    else:
        faces += [(-ex, ex, ey1, ey1 + 1.5)]
    courses = 0
    for k in range(1, int(-bot // 60.0)):
        z = -10.0 - 60.0 * k
        for x0, x1, y0, y1 in faces:
            f.slab("terrace_course", M["stone_dark"], x0, x1, y0, y1, z - 1.5, z + 1.5)
        courses += 1
    glazed = 0
    for side, a, b, h in guards:
        if h is not None and h <= GUARD_H:
            continue
        a, b = a + 1.0, b - 1.0                       # a 2 cm joint between panes
        if side == "S":
            f.slab("rail_glass", M["glass_clear"], a, b, ey0 + 10.0, ey0 + 12.0, 6.0, 110.0)
            f.slab("rail_cap", M["steel"], a - 1.0, b + 1.0, ey0 + 8.0, ey0 + 14.0, 110.0, 114.0)
        else:
            x = -ex + 11.0 if side == "W" else ex - 11.0
            f.slab("rail_glass", M["glass_clear"], x - 1.0, x + 1.0, a, b, 6.0, 110.0)
            f.slab("rail_cap", M["steel"], x - 3.0, x + 3.0, a - 1.0, b + 1.0, 110.0, 114.0)
        glazed += 1
    hs = [h for _, _, _, h in guards if h is not None] or [0.0]
    log(f"terrace edges: {courses} ashlar courses on the faces; deck {min(hs):.0f}..{max(hs):.0f} cm over the "
        f"ground outside the back and sides; {glazed} of {len(guards)} runs glazed")
    count("guard_runs", glazed)


def build_terrace(f, M, hx, hy, bot, ly_front, n_steps, drop, guards=(), front_runs=(), deck_z=0.0,
                  y_edge=None):
    ex, ey0, ey1 = hx - KEEP, -hy + KEEP, hy - KEEP
    rects = [(-ex, ex, ey0, ly_front)]
    if n_steps:
        rects += [(-ex, -FC_HW, ly_front, ey1), (FC_HW, ex, ly_front, ey1)]
    for r in rects:
        f.slab("terrace", M["stone"], r[0], r[1], r[2], r[3], bot, 0.0)
    # granite kerb round the deck edge
    f.slab("terrace_kerb", M["stone_dark"], -ex, ex, ey0, ey0 + 40.0, 0.0, 6.0)
    for s in (-1.0, 1.0):
        f.slab("terrace_kerb", M["stone_dark"], s * ex - 20.0, s * ex + 20.0, ey0 + 40.0, ey1, 0.0, 6.0)
    if not n_steps:
        f.slab("terrace_kerb", M["stone_dark"], -ex + 20.0, ex - 20.0, ey1 - 40.0, ey1, 0.0, 6.0)
    # paving: the deck is the field; joints every 120 cm across, dark granite bands every 600 cm
    for r in rects:
        y = r[2] + 120.0
        while y < r[3] - 60.0:
            band = abs((y - ey0) % 600.0) < 1.0
            if band:
                f.slab("pave_band", M["granite"], r[0] + 40.0, r[1] - 40.0, y - 20.0, y + 20.0, 0.0, 1.2)
            else:
                f.slab("pave_joint", M["joint"], r[0] + 40.0, r[1] - 40.0, y - 0.8, y + 0.8, 0.0, 0.6)
            y += 120.0
        x = r[0] + 120.0
        while x < r[1] - 60.0:
            f.slab("pave_joint", M["joint"], x - 0.8, x + 0.8, r[2] + 40.0, r[3] - 40.0, 0.0, 0.6)
            x += 120.0
    if n_steps:
        rise = drop / n_steps
        runs = list(front_runs) or [(-FC_HW, FC_HW, None, None, None)]
        kept = strip_flight(f, M, runs, ly_front, ey1 if y_edge is None else y_edge, n_steps, rise, deck_z,
                            "grand_step")
        for s in (-1.0, 1.0):
            # steel handrails down the steps, on posts, over the treads that run kept at the rail
            for xr in (s * 600.0, s * 1700.0):
                k_r = next((k for (a, b, *_), k in zip(runs, kept) if a <= xr <= b), n_steps)
                if k_r < 1:
                    continue
                run, dr = k_r * STEP_RUN, k_r * rise
                ang = math.degrees(math.atan2(-dr, run))
                ln = math.hypot(run, dr)
                g = f.sub(xr, ly_front + run / 2.0, 90.0)
                g.box("handrail_slope", M["steel"], 0.0, 0.0, -dr / 2.0 + 95.0, ln, 5.0, 5.0, 0.0, ang)
                for k in sorted(set(list(range(0, k_r, 4)) + [k_r - 1])):
                    py = ly_front + k * STEP_RUN + STEP_RUN / 2.0
                    pz = -rise * (k + 1)
                    f.cyl("handrail_post", M["steel"], xr, py, pz, pz + 95.0, 2.5)
            # glass railing along the side terraces' Strip edge, above the drop
            if drop > 30.0:
                xa, xb = (FC_HW, ex) if s > 0 else (-ex, -FC_HW)
                f.slab("rail_glass", M["glass_clear"], xa + 10.0, xb - 10.0, ey1 - 14.0, ey1 - 12.0, 6.0, 110.0)
                f.slab("rail_cap", M["steel"], xa + 10.0, xb - 10.0, ey1 - 16.0, ey1 - 10.0, 110.0, 114.0)
                f.slab("rail_glass", M["glass_clear"], s * FC_HW - 1.0, s * FC_HW + 1.0, ly_front + 10.0, ey1 - 16.0,
                       6.0, 110.0)
                f.slab("rail_cap", M["steel"], s * FC_HW - 3.0, s * FC_HW + 3.0, ly_front + 10.0, ey1 - 16.0,
                       110.0, 114.0)
        log(f"grand steps: {n_steps} steps of {rise:.1f} cm, run {STEP_RUN:.0f}, down {drop:.0f} cm to the lowest "
            f"sidewalk; {min(kept)}..{max(kept)} treads kept per run as the sidewalk slopes, landings flush with it")
    build_terrace_edges(f, M, hx, hy, bot, ly_front, n_steps, guards)
    count("terrace")


# ------------------------------------------------------------------ the arena bowl
def build_bowl(f, M):
    def hall_skip(i, t):
        x, y, _, _ = ell_at(CONC_O, t)
        return in_hall(x, y)

    # base: dark granite plinth ring and shadow gap at the foot of the concourse glass
    ring(f, "conc_sill", M["granite"], CONC_O, 0.0, 14.0, 36.0, skip=hall_skip)
    # concourse floor and lit back wall (the ring you see through the glass)
    ring(f, "conc_floor", M["polished"], (CONC_O + CONC_BACK) / 2.0, 0.0, 3.0, CONC_O - CONC_BACK)
    ring(f, "conc_wall", M["conc_wall"], CONC_BACK, 3.0, CONC_H, 40.0)
    for i in range(0, N, 16):
        x, y, nyaw, _ = boundary(CONC_BACK + 21.0, i)
        f.box("conc_portal", M["black"], x, y, 150.0, 3.0, 300.0, 296.0, nyaw)
    # concourse ceiling lines and the soffit under the overhang, with a lit edge
    ring(f, "soffit", M["white"], (CONC_BACK + 40.0) / 2.0, CONC_H, SKIN_Z0, 40.0 - CONC_BACK)
    for o in (-420.0, -720.0):
        ring(f, "conc_ceiling_light", M["warm"], o, CONC_H - 5.0, CONC_H - 2.0, 30.0)
    ring(f, "soffit_edge_light", M["warm"], 20.0, CONC_H - 4.0, CONC_H, 8.0)
    # concourse glass (clear, set back), transom and mullions
    ring(f, "conc_glass", M["glass_clear"], CONC_O, 14.0, CONC_H, 4.0, skip=hall_skip, gap=-0.5, jit=0.0)
    ring(f, "conc_transom", M["dark"], CONC_O + 3.0, 330.0, 338.0, 12.0, skip=hall_skip)
    for i in range(N):
        x, y, nyaw, _ = boundary(CONC_O + 4.0, i)
        if in_hall(x, y):
            continue
        f.box("conc_mullion", M["dark"], x, y, (14.0 + CONC_H) / 2.0, 14.0, 7.0, CONC_H - 14.0, nyaw)
    # white columns under the overhang
    ncol = 0
    for i in range(0, N, 4):
        x, y, _, _ = boundary(-60.0, i)
        if in_hall(x, y, 120.0) or near_gate(x, y, 520.0):
            continue
        f.cyl("column", M["white"], x, y, 0.0, CONC_H, 32.0)
        f.cyl("column_foot", M["granite"], x, y, 0.0, 10.0, 40.0)
        ncol += 1

    # the sculpted bowl: five flaring tiers of white metal panels over dark glass ribbons
    for k in range(TIERS):
        o = k * FLARE
        z0 = SKIN_Z0 + k * TIER_H
        ring(f, "skin_backing", M["dark"], o - 22.0, z0, z0 + TIER_H, 14.0)
        ring(f, "skin_panel", M["panel"], o, z0, z0 + PANEL_H, 30.0, gap=4.0, jit=0.0)
        ring(f, "skin_glass", M["glass"], o, z0 + PANEL_H, z0 + TIER_H, 20.0)
        for i in range(N):
            x, y, nyaw, _ = boundary(o + 13.0, i)
            f.box("skin_mullion", M["silver"], x, y, z0 + (PANEL_H + TIER_H) / 2.0, 10.0, 7.0, TIER_H - PANEL_H, nyaw)
        # the ledge where the next tier steps out: a white drip band with a warm light line under it
        o1 = (k + 1) * FLARE
        ring(f, "skin_ledge", M["panel"], (o - 20.0 + o1 + 15.0) / 2.0, z0 + TIER_H - 3.0, z0 + TIER_H + 2.0,
             (o1 + 15.0) - (o - 20.0))
        ring(f, "skin_ledge_light", M["warm"], o1 + 8.0, z0 + TIER_H - 7.0, z0 + TIER_H - 3.0, 6.0)
    # slim white fins leaning out with the flare
    lean = math.atan2(TIERS * FLARE, LED_Z0 - SKIN_Z0)
    fin_len = (LED_Z0 - SKIN_Z0) / math.cos(lean)
    for i in range(0, N, 4):
        x, y, nyaw, _ = boundary(30.0 + TIERS * FLARE / 2.0, i)
        f.box("skin_fin", M["panel"], x, y, (SKIN_Z0 + LED_Z0) / 2.0, 50.0, 14.0, fin_len, nyaw,
              -math.degrees(lean))

    # the LED band: black media ring, wave graphic, LED-mesh slats, edge lines, title panels front and back
    ring(f, "led_backing", M["black"], LED_O - 15.0, LED_Z0, LED_Z1, 30.0)
    cols = ("led_blue", "led_cyan", "led_violet", "led_white")
    lo, hi = LED_Z0 + 30.0, LED_Z1 - 30.0
    for i in range(N):
        t = 2.0 * math.pi * (i + 0.5) / N
        deg = math.degrees(t) % 360.0
        if min(abs(deg - 90.0), abs(deg - 270.0)) < 21.0:
            continue                                            # title panels go here
        x, y, yaw, rate = ell_at(LED_O + 6.0, t)
        seg = ell_at(LED_O + 10.0, t)[3] * 2.0 * math.pi / N - 1.5
        v = 0.5 + 0.5 * math.sin(3.0 * t + 1.3 * math.sin(2.0 * t))
        top = lo + (hi - lo) * (0.25 + 0.7 * v)
        key = cols[int(((t / (2.0 * math.pi)) * 8.0 + v * 1.6)) % 3] if v < 0.9 else "led_white"
        f.box("led_" + key, M[key], x, y, (lo + top) / 2.0, seg, 8.0, top - lo, yaw)
        f.box("led_dim", M["led_dim"], x, y, (top + hi) / 2.0, seg, 8.0, hi - top, yaw)
    for sign, title in ((1.0, EVENT_TITLE), (-1.0, EVENT_TITLE_BACK)):
        tc = 90.0 if sign > 0 else 270.0
        for i in range(N):
            t = 2.0 * math.pi * (i + 0.5) / N
            if abs((math.degrees(t) - tc + 180.0) % 360.0 - 180.0) >= 21.0:
                continue
            x, y, yaw, _ = ell_at(LED_O + 6.0, t)
            seg = ell_at(LED_O + 10.0, t)[3] * 2.0 * math.pi / N
            f.box("led_title_field", M["led_blue"], x, y, (lo + hi) / 2.0, seg, 8.0, hi - lo, yaw)
        tx, ty, _, _ = ell_at(LED_O + 26.0, math.radians(tc))
        f.text(f"event_title_{'front' if sign > 0 else 'back'}", title, tx, ty, (lo + hi) / 2.0,
               90.0 if sign > 0 else 270.0, 230.0, unreal.Color(r=255, g=252, b=244, a=255))
    z = LED_Z0 + 45.0
    while z < LED_Z1 - 20.0:
        ring(f, "led_slat", M["black"], LED_O + 20.0, z, z + 4.0, 3.0, jit=0.0)
        z += 45.0
    ring(f, "led_edge", M["led_white"], LED_O + 12.0, LED_Z0, LED_Z0 + 8.0, 12.0)
    ring(f, "led_edge", M["led_white"], LED_O + 12.0, LED_Z1 - 8.0, LED_Z1, 12.0)
    # cornice, its light line, the cap
    ring(f, "cornice", M["panel"], LED_O + 40.0, LED_Z1, CORNICE_Z1, 110.0)
    ring(f, "cornice_light", M["warm"], LED_O + 92.0, LED_Z1 - 6.0, LED_Z1 - 2.0, 8.0)
    ring(f, "cornice_cap", M["dark"], LED_O + 40.0, CORNICE_Z1, CORNICE_Z1 + 10.0, 116.0)

    # the roof: a shallow pale metal dome, 36 ribs, a lit oculus drum
    ra, rb = BA + LED_O - 10.0, BB + LED_O - 10.0
    f.ell("dome", M["roof"], 0.0, BCY, CORNICE_Z1, ra, rb, DOME_RZ)
    us = [0.22, 0.38, 0.54, 0.68, 0.80, 0.90, 0.97]
    for k in range(36):
        t = 2.0 * math.pi * k / 36.0
        pts = []
        for u in us:
            pts.append((ra * u * math.cos(t), BCY + rb * u * math.sin(t),
                        CORNICE_Z1 + DOME_RZ * math.sqrt(max(0.0, 1.0 - u * u)) + 4.0))
        for (x0, y0, z0), (x1, y1, z1) in zip(pts[:-1], pts[1:]):
            dh = math.hypot(x1 - x0, y1 - y0)
            f.box("dome_rib", M["silver"], (x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0,
                  math.hypot(dh, z1 - z0) + 6.0, 18.0, 10.0, math.degrees(math.atan2(y1 - y0, x1 - x0)),
                  math.degrees(math.atan2(z1 - z0, dh)))
    ztop = CORNICE_Z1 + DOME_RZ
    f.cyl("oculus_drum", M["panel"], 0.0, BCY, ztop - 90.0, ztop + 70.0, 640.0)
    f.cyl("oculus_light", M["warm"], 0.0, BCY, ztop + 70.0, ztop + 76.0, 646.0)
    f.cyl("oculus_glass", M["glass"], 0.0, BCY, ztop + 70.0, ztop + 84.0, 600.0)
    f.cyl("oculus_cap", M["dark"], 0.0, BCY, ztop + 84.0, ztop + 104.0, 90.0)
    count("arena_bowl")
    log(f"bowl: {2 * BA / 100:.0f} m x {2 * BB / 100:.0f} m, concourse glass {-CONC_O:.0f} cm under the bowl, "
        f"{ncol} columns, {TIERS} flared tiers, LED band z {LED_Z0:.0f}..{LED_Z1:.0f}, roof top {ztop + 104:.0f} "
        f"above the deck")
    return ztop + 104.0


def build_gates(f, M):
    for letter, deg in GATES.items():
        t = math.radians(deg)
        x, y, tyaw, _ = ell_at(CONC_O, t)
        nyaw = tyaw - 90.0
        g = f.sub(x, y, nyaw)                    # +x outward from the glass, +y along it
        for s in (-1.0, 1.0):
            g.slab("gate_jamb", M["dark"], -4.0, 16.0, s * 300.0 - 8.0, s * 300.0 + 8.0, 0.0, 340.0)
        g.slab("gate_head", M["dark"], -4.0, 16.0, -308.0, 308.0, 330.0, 346.0)
        for yy in (-150.0, 0.0, 150.0):
            g.slab("gate_stile", M["steel"], 2.0, 10.0, yy - 3.0, yy + 3.0, 14.0, 330.0)
        for yy in (-75.0, 75.0, -225.0, 225.0):
            g.slab("gate_pushbar", M["steel"], 8.0, 14.0, yy - 40.0, yy + 40.0, 100.0, 104.0)
        # canopy out past the columns, lit underneath, letter on its fascia
        g.slab("gate_canopy", M["panel"], -10.0, 620.0, -420.0, 420.0, 470.0, 500.0)
        g.slab("gate_canopy_glow", M["soffit_glow"], 20.0, 590.0, -390.0, 390.0, 467.0, 470.0)
        g.slab("gate_fascia", M["panel"], 606.0, 620.0, -420.0, 420.0, 450.0, 516.0)
        g.text(f"gate_{letter}", f"GATE {letter}", 622.0, 0.0, 483.0, 0.0, 40.0,
               unreal.Color(r=255, g=246, b=228, a=255))
        count("gate")


# ------------------------------------------------------------------ the main entrance hall
def build_hall(f, M):
    hw, yf = HALL_HW, HALL_FRONT
    yc = BCY + (BB + CONC_O) * math.sqrt(max(0.0, 1.0 - (hw / (BA + CONC_O)) ** 2))   # meets the concourse glass
    f.slab("hall_floor", M["polished"], -hw, hw, BCY + BB + CONC_O - 40.0, yf, 0.0, 4.0)
    f.slab("hall_floor_band", M["polished_dark"], -hw + 60.0, hw - 60.0, yf - 160.0, yf - 100.0, 4.0, 4.6)
    f.slab("hall_roof", M["panel"], -hw - 20.0, hw + 20.0, yc - 200.0, yf + 20.0, HALL_H, HALL_H + 58.0)
    f.slab("hall_fascia", M["panel"], -hw - 30.0, hw + 30.0, yf - 10.0, yf + 35.0, HALL_H, HALL_H + 85.0)
    f.slab("hall_roof_membrane", M["membrane"], -hw + 10.0, hw - 10.0, yc, yf - 10.0, HALL_H + 58.0, HALL_H + 60.0)
    # front glass, mullions, transom; four open doors in the middle
    gy = yf - 20.0
    f.slab("hall_glass", M["glass_clear"], -hw + 10.0, -480.0, gy - 2.0, gy + 2.0, 4.0, HALL_H)
    f.slab("hall_glass", M["glass_clear"], 480.0, hw - 10.0, gy - 2.0, gy + 2.0, 4.0, HALL_H)
    f.slab("hall_glass", M["glass_clear"], -480.0, 480.0, gy - 2.0, gy + 2.0, 338.0, HALL_H)
    f.slab("hall_transom", M["dark"], -hw + 10.0, hw - 10.0, gy - 6.0, gy + 6.0, 330.0, 338.0)
    nm = 12
    for k in range(nm + 1):
        x = -hw + 10.0 + (2.0 * hw - 20.0) * k / nm
        f.slab("hall_mullion", M["dark"], x - 5.0, x + 5.0, gy - 7.0, gy + 7.0, 4.0, HALL_H)
    for xh in (-480.0, -240.0, 0.0, 240.0):
        f.slab("hall_jamb", M["steel"], xh - 4.0, xh + 4.0, gy - 7.0, gy + 7.0, 4.0, 330.0)
        f.slab("hall_door", M["glass_clear"], xh + 3.0, xh + 5.0, gy - 232.0, gy - 8.0, 6.0, 326.0)
        f.slab("hall_door_stile", M["steel"], xh + 1.0, xh + 7.0, gy - 236.0, gy - 228.0, 6.0, 326.0)
        f.slab("hall_door_bar", M["steel"], xh + 5.0, xh + 9.0, gy - 200.0, gy - 120.0, 100.0, 104.0)
    f.slab("hall_jamb", M["steel"], 476.0, 484.0, gy - 7.0, gy + 7.0, 4.0, 330.0)
    # side walls: glass on a granite base, with mullions
    for s in (-1.0, 1.0):
        f.slab("hall_side_base", M["granite"], s * hw - 15.0, s * hw + 15.0, yc, yf - 10.0, 0.0, 30.0)
        f.slab("hall_glass", M["glass_clear"], s * hw - 2.0, s * hw + 2.0, yc, yf - 25.0, 30.0, HALL_H)
        y = yc
        while y < yf - 30.0:
            f.slab("hall_mullion", M["dark"], s * hw - 7.0, s * hw + 7.0, y - 5.0, y + 5.0, 30.0, HALL_H)
            y += 250.0
    # inside: columns, box-office counters, turnstiles, ceiling strips, welcome screen
    for x in (-750.0, 750.0):
        for y in (1000.0, 1550.0):
            f.cyl("hall_column", M["white"], x, y, 4.0, HALL_H, 34.0)
    for s in (-1.0, 1.0):
        x0, x1 = s * (hw - 260.0), s * (hw - 120.0)
        f.slab("box_office", M["white"], min(x0, x1), max(x0, x1), 950.0, 1600.0, 4.0, 110.0)
        f.slab("box_office_top", M["polished_dark"], min(x0, x1) - 6.0, max(x0, x1) + 6.0, 944.0, 1606.0, 110.0, 116.0)
        f.slab("box_office_light", M["warm"], s * (hw - 266.0) - 1.0, s * (hw - 266.0) + 1.0, 960.0, 1590.0,
               14.0, 18.0)
        f.slab("box_office_back", M["charcoal"], s * hw - s * 30.0 - 4.0, s * hw - s * 30.0 + 4.0, 940.0, 1610.0,
               4.0, 300.0)
        f.text(f"box_office_{'e' if s > 0 else 'w'}", "BOX OFFICE", s * (hw - 36.0), 1275.0, 250.0,
               180.0 if s > 0 else 0.0, 36.0, unreal.Color(r=255, g=240, b=214, a=255))
    yt = BCY + BB + CONC_O + 300.0
    for k in range(17):
        x = -1100.0 + k * 137.5
        f.slab("turnstile", M["steel"], x - 12.0, x + 12.0, yt - 60.0, yt + 60.0, 4.0, 104.0)
        f.slab("turnstile_top", M["polished_dark"], x - 13.0, x + 13.0, yt - 61.0, yt + 61.0, 104.0, 107.0)
        f.slab("turnstile_light", M["led_cyan"], x - 13.5, x + 13.5, yt + 40.0, yt + 50.0, 96.0, 98.0)
        if k < 16:
            f.slab("turnstile_flap", M["glass_clear"], x + 14.0, x + 54.0, yt - 1.0, yt + 1.0, 40.0, 100.0)
            f.slab("turnstile_flap", M["glass_clear"], x + 84.0, x + 124.0, yt - 1.0, yt + 1.0, 40.0, 100.0)
    for k in range(5):
        y = 1100.0 + k * 170.0
        f.slab("hall_ceiling_light", M["sign"], -hw + 120.0, hw - 120.0, y - 15.0, y + 15.0, HALL_H - 4.0, HALL_H - 1.0)
    ys = yt + 80.0
    f.slab("welcome_frame", M["black"], -620.0, 620.0, ys - 12.0, ys + 12.0, 540.0, 800.0)
    f.slab("welcome_screen", M["screen"], -600.0, 600.0, ys + 12.0, ys + 14.0, 556.0, 784.0)
    for x in (-500.0, 500.0):
        f.slab("welcome_hanger", M["steel"], x - 2.0, x + 2.0, ys - 2.0, ys + 2.0, 800.0, HALL_H)
    f.text("welcome", "WELCOME", 0.0, ys + 16.0, 670.0, 90.0, 90.0, unreal.Color(r=255, g=255, b=255, a=255))
    # the canopy on tie rods, lit underneath, the name on its fascia and on the roof
    cy1, chw, cz = CANOPY_Y1, CANOPY_HW, CANOPY_Z
    f.slab("canopy", M["panel"], -chw, chw, yf, cy1, cz, cz + 36.0)
    f.slab("canopy_glow", M["soffit_glow"], -chw + 100.0, chw - 100.0, yf + 60.0, cy1 - 60.0, cz - 3.0, cz)
    for i in range(9):
        for j in range(2):
            f.cyl("canopy_downlight", M["warm"], -chw + 300.0 + i * 425.0, yf + 230.0 + j * 280.0, cz - 5.0, cz - 3.0,
                  9.0)
    f.slab("canopy_fascia", M["panel"], -chw - 10.0, chw + 10.0, cy1 - 12.0, cy1 + 8.0, cz - 40.0, cz + 70.0)
    f.slab("canopy_fascia_light", M["warm"], -chw, chw, cy1 + 8.0, cy1 + 10.0, cz - 36.0, cz - 32.0)
    f.text("name_canopy", ARENA_NAME, 0.0, cy1 + 12.0, cz + 15.0, 90.0, 64.0, unreal.Color(r=255, g=248, b=232, a=255))
    for x in (-1600.0, -700.0, 700.0, 1600.0):
        dz = (HALL_H + 40.0) - (cz + 36.0)
        dy = (cy1 - 80.0) - yf
        g = f.sub(x, yf + dy / 2.0, 90.0)
        g.box("canopy_rod", M["steel"], 0.0, 0.0, cz + 36.0 + dz / 2.0, math.hypot(dy, dz), 4.0, 4.0, 0.0,
              -math.degrees(math.atan2(dz, dy)))
    f.slab("name_rail", M["dark"], -1400.0, 1400.0, yf - 4.0, yf + 10.0, HALL_H + 85.0, HALL_H + 95.0)
    f.text("name_roof", ARENA_NAME, 0.0, yf + 12.0, HALL_H + 180.0, 90.0, 150.0,
           unreal.Color(r=255, g=250, b=240, a=255))
    count("entrance_hall")
    return yt


# ------------------------------------------------------------------ the forecourt and the planting round the bowl
def build_forecourt(f, M, rng, palm_ok, hx, hy, ly_front, n_steps):
    y_open = ly_front - 120.0
    n = 0
    # granite medallion in front of the doors
    mc, mr = CANOPY_Y1 + 820.0, 700.0
    if mc + mr < y_open:
        for r, w, key in ((mr, 40.0, "granite"), (mr - 260.0, 26.0, "granite"), (180.0, 360.0, "polished_dark")):
            m = 48
            for i in range(m):
                a = 2.0 * math.pi * (i + 0.5) / m
                seg = 2.0 * math.pi * (r + w / 2.0) / m + 2.0
                f.box("medallion", M[key], r * math.cos(a), mc + r * math.sin(a), 0.75 + (0.1 if i % 2 else 0.0),
                      seg, w, 1.5, math.degrees(a) + 90.0)
        f.cyl("medallion_light", M["warm"], 0.0, mc, 0.0, 2.2, 90.0)
        n += 1
    # palms down both sides of the approach, benches between them
    for s in (-1.0, 1.0):
        for y in (CANOPY_Y1 + 350.0, CANOPY_Y1 + 900.0, CANOPY_Y1 + 1450.0):
            if y < y_open - 80.0:
                palm(f, M, palm_ok, rng, s * 1650.0, y)
                n += 1
        for y in (CANOPY_Y1 + 625.0, CANOPY_Y1 + 1175.0):
            if y < y_open - 120.0:
                bench(f, M, s * 1650.0, y, 0.0 if s < 0 else 180.0)
                count("bench")
    # light masts by the canopy, event pylons at the Strip edge
    for s in (-1.0, 1.0):
        light_mast(f, M, s * 2200.0, CANOPY_Y1 + 250.0, 90.0)
        x, y, _ = (*f.w(s * 2200.0, CANOPY_Y1 + 250.0), 0)
        point_light(f"plaza_light_{'e' if s > 0 else 'w'}", x, y, f.oz + 1120.0, 600.0, 2600.0)
        count("light_mast")
        py = y_open - 60.0
        if py > CANOPY_Y1 + 300.0:
            g = f.sub(s * 2150.0, py, 0.0)
            g.slab("pylon_base", M["granite"], -190.0, 190.0, -50.0, 50.0, 0.0, 60.0)
            g.slab("pylon_frame", M["panel"], -170.0, 170.0, -35.0, 35.0, 60.0, 960.0)
            for side in (-1.0, 1.0):
                g.slab("pylon_screen", M["led_blue"], -150.0, 150.0, side * 35.0, side * 37.0, 260.0, 900.0)
                g.slab("pylon_screen_band", M["led_white"], -150.0, 150.0, side * 37.0 - 1.0, side * 37.0 + 1.0,
                       300.0, 330.0)
                g.text(f"pylon_{'e' if s > 0 else 'w'}_{'n' if side > 0 else 's'}", "TONIGHT", 0.0, side * 40.0,
                       760.0, 90.0 if side > 0 else 270.0, 60.0, unreal.Color(r=255, g=255, b=255, a=255))
                g.text(f"pylon_name_{'e' if s > 0 else 'w'}_{'n' if side > 0 else 's'}", "SOLSTICE", 0.0,
                       side * 40.0, 220.0, 90.0 if side > 0 else 270.0, 34.0, unreal.Color(r=40, g=44, b=52, a=255))
            g.slab("pylon_cap", M["dark"], -175.0, 175.0, -40.0, 40.0, 960.0, 975.0)
            count("event_pylon")
    # bollards along the Strip edge when the plaza meets the sidewalk
    if not n_steps:
        x = -FC_HW + 120.0
        while x < FC_HW - 100.0:
            if abs(x) > 2000.0 or abs(x) < 1500.0:
                bollard(f, M, x, hy - KEEP - 70.0)
                count("bollard")
            x += 170.0
    # planting round the bowl: trees in stone planters along the sides and the back
    ex = hx - KEEP
    for s in (-1.0, 1.0):
        y = -hy + 500.0
        while y < BAR_ROW_Y0 - 300.0:
            if abs(y - BCY) > 900.0:                   # keep clear of the side gates' canopies
                planter_tree(f, M, rng, s * (ex - 260.0), y)
                count("planter_tree")
            y += 950.0
    for x in (-2700.0, -1350.0, 1350.0, 2700.0):     # none at the centre, under the bowl's overhang
        planter_tree(f, M, rng, x, -hy + KEEP + 230.0, 280.0, 0.8)
        count("planter_tree")
    log(f"forecourt: plaza x +-{FC_HW:.0f}, y {CANOPY_Y1:.0f}..{ly_front:.0f} in the site frame; {n} features")


# ------------------------------------------------------------------ a bar
def build_bar(f, M, rng, name, style, w=BAR_W, d=BAR_D, patio=PATIO_D):
    """One sports bar or pub. f: frame at the building's front centre on its floor, +x out through the front."""
    hw = w / 2.0
    gf, uf = 470.0, 400.0
    h = gf + uf
    body = M[("panel", "panel_grey", "charcoal", "panel")[style % 4]]
    trim = M["dark"] if style % 4 != 2 else M["silver"]
    # shell
    for s in (-1.0, 1.0):
        f.slab("bar_side", body, -d, 0.0, s * hw - (30.0 if s > 0 else 0.0), s * hw + (0.0 if s > 0 else 30.0), 0.0, h)
    f.slab("bar_back", body, -d, -d + 30.0, -hw + 30.0, hw - 30.0, 0.0, h)
    f.slab("bar_roof", M["membrane"], -d + 30.0, -30.0, -hw + 30.0, hw - 30.0, h - 40.0, h)
    for s in (-1.0, 1.0):
        f.slab("bar_parapet", body, -d, 0.0, s * hw - (25.0 if s > 0 else 0.0), s * hw + (0.0 if s > 0 else 25.0),
               h, h + 90.0)
    f.slab("bar_parapet", body, -d, -d + 25.0, -hw + 25.0, hw - 25.0, h, h + 90.0)
    f.slab("bar_parapet", body, -25.0, 0.0, -hw + 25.0, hw - 25.0, h, h + 90.0)
    f.slab("bar_parapet_cap", trim, -d - 3.0, 3.0, -hw - 3.0, hw + 3.0, h + 90.0, h + 94.0)
    # ground floor: lit storefront and the bar inside
    f.slab("bar_sill", M["granite"], -32.0, 2.0, -hw + 30.0, hw - 30.0, 0.0, 8.0)
    f.slab("bar_storefront", M["glass_clear"], -24.0, -20.0, -hw + 30.0, hw - 30.0, 8.0, gf - 90.0)
    nm = max(3, int((w - 60.0) / 160.0))
    for k in range(nm + 1):
        y = -hw + 30.0 + (w - 60.0) * k / nm
        if abs(y) < 110.0:
            continue
        f.slab("bar_mullion", trim, -28.0, -16.0, y - 4.0, y + 4.0, 8.0, gf - 90.0)
    for y in (-100.0, 0.0, 100.0):
        f.slab("bar_door_stile", M["steel"], -27.0, -17.0, y - 4.0, y + 4.0, 8.0, 300.0)
    f.slab("bar_door_head", M["steel"], -27.0, -17.0, -104.0, 104.0, 296.0, 304.0)
    for y in (-50.0, 50.0):
        f.slab("bar_door_pull", M["steel"], -16.0, -12.0, y - 3.0, y + 3.0, 90.0, 190.0)
    f.slab("bar_floor", M["polished_dark"], -420.0, -24.0, -hw + 30.0, hw - 30.0, 0.0, 3.0)
    f.slab("bar_interior", M["bar_glow"], -424.0, -416.0, -hw + 30.0, hw - 30.0, 3.0, gf - 90.0)
    f.slab("bar_ceiling", M["charcoal"], -416.0, -24.0, -hw + 30.0, hw - 30.0, gf - 92.0, gf - 88.0)
    f.slab("bar_counter", M["charcoal"], -360.0, -300.0, -hw + 160.0, hw - 160.0, 3.0, 110.0)
    f.slab("bar_counter_top", M["polished"], -366.0, -294.0, -hw + 154.0, hw - 154.0, 110.0, 115.0)
    f.slab("bar_shelf_light", M["warm"], -416.0, -404.0, -hw + 100.0, hw - 100.0, 180.0, 184.0)
    for y in (-hw / 3.0, hw / 3.0):
        f.slab("bar_tv", M["screen"], -416.0, -412.0, y - 70.0, y + 70.0, 230.0, 310.0)
        f.slab("bar_tv_frame", M["black"], -418.0, -415.0, y - 74.0, y + 74.0, 226.0, 314.0)
    for k in range(3):
        f.cyl("bar_pendant", M["warm"], -230.0, -hw / 2.0 + k * hw / 2.0, gf - 130.0, gf - 116.0, 14.0)
        f.cyl("bar_pendant_cord", M["dark"], -230.0, -hw / 2.0 + k * hw / 2.0, gf - 116.0, gf - 92.0, 0.8)
    # sign band with the lit name
    f.slab("bar_fascia", M["black"], -32.0, 8.0, -hw, hw, gf - 90.0, gf)
    for z in (gf - 84.0, gf - 10.0):
        f.slab("bar_fascia_line", M["sign"], 8.0, 10.0, -hw + 40.0, hw - 40.0, z, z + 4.0)
    col = (unreal.Color(r=255, g=244, b=222, a=255), unreal.Color(r=170, g=220, b=255, a=255),
           unreal.Color(r=255, g=210, b=150, a=255), unreal.Color(r=255, g=255, b=255, a=255))[style % 4]
    f.text("bar_name_" + name.replace(" ", "_").lower(), name, 12.0, 0.0, gf - 45.0, 0.0, 46.0, col)
    # awning or steel canopy over the patio edge
    if style % 2 == 0:
        f.slab("bar_canopy", M["dark"], 0.0, 220.0, -hw + 20.0, hw - 20.0, gf - 100.0, gf - 88.0)
        f.slab("bar_canopy_light", M["warm"], 200.0, 212.0, -hw + 30.0, hw - 30.0, gf - 103.0, gf - 100.0)
    else:
        umat = M["canvas_dark"] if style % 4 == 1 else M["canvas"]
        a = math.radians(16.0)
        f.box("bar_awning", umat, 95.0, 0.0, gf - 100.0 - 0.5 * 190.0 * math.sin(a), 190.0 / math.cos(a) * 1.0,
              w - 80.0, 4.0, 0.0, -16.0)
        f.slab("bar_awning_valance", umat, 186.0, 190.0, -hw + 40.0, hw - 40.0, gf - 100.0 - 190.0 * math.tan(a) - 30.0,
               gf - 100.0 - 190.0 * math.tan(a))
    # upper storey: piers, glass band, spandrel and head
    f.slab("bar_spandrel", body, -30.0, 0.0, -hw + 30.0, hw - 30.0, gf, gf + 60.0)
    f.slab("bar_upper_glass", M["glass"], -20.0, -14.0, -hw + 30.0, hw - 30.0, gf + 60.0, h - 60.0)
    f.slab("bar_head", body, -30.0, 0.0, -hw + 30.0, hw - 30.0, h - 60.0, h)
    npier = max(3, int(w / 210.0))
    for k in range(npier + 1):
        y = -hw + 30.0 + (w - 60.0) * k / npier
        f.slab("bar_pier", body, -30.0, 6.0, y - 12.0, y + 12.0, gf, h)
    f.slab("bar_upper_glow", M["bar_glow"], -200.0, -192.0, -hw + 40.0, hw - 40.0, gf + 60.0, h - 60.0)
    # roof: a terrace on some, plant on the rest
    if style % 3 == 1:
        f.slab("bar_roof_deck", M["stone_dark"], -d + 40.0, -40.0, -hw + 40.0, hw - 40.0, h, h + 4.0)
        f.slab("bar_roof_rail", M["glass_clear"], -12.0, -10.0, -hw + 10.0, hw - 10.0, h + 94.0, h + 190.0)
        for s in (-1.0, 1.0):
            f.slab("bar_roof_rail", M["glass_clear"], -d + 10.0, -12.0, s * (hw - 11.0) - 1.0, s * (hw - 11.0) + 1.0,
                   h + 94.0, h + 190.0)
        f.slab("bar_roof_rail_cap", M["steel"], -14.0, -8.0, -hw + 10.0, hw - 10.0, h + 190.0, h + 194.0)
        g = f.sub(0.0, 0.0, 0.0, h + 4.0)
        table_set(g, M, -260.0, -hw / 2.0, rng, True)
        table_set(g, M, -260.0, hw / 2.0, rng, True)
        table_set(g, M, -560.0, 0.0, rng, False)
        heater(g, M, -420.0, -hw + 120.0)
        f.slab("bar_roof_door", M["charcoal"], -d + 40.0, -d + 300.0, -150.0, 150.0, h, h + 290.0)
    else:
        for y in (-hw / 3.0, hw / 3.0):
            f.slab("bar_roof_plant", M["steel"], -d + 260.0, -d + 520.0, y - 90.0, y + 90.0, h, h + 130.0)
            f.slab("bar_roof_plant_grille", M["dark"], -d + 300.0, -d + 480.0, y - 70.0, y + 70.0, h + 130.0,
                   h + 134.0)
    # patio: deck, planters with glass screens, tables, umbrellas, heaters, string lights
    f.slab("patio_deck", M["stone"], 0.0, patio, -hw + 10.0, hw - 10.0, 0.0, 8.0)
    for y0, y1 in ((-hw + 10.0, -95.0), (95.0, hw - 10.0)):
        f.slab("patio_planter", M["charcoal"], patio - 60.0, patio, y0, y1, 8.0, 70.0)
        f.slab("patio_soil", M["soil"], patio - 52.0, patio - 8.0, y0 + 8.0, y1 - 8.0, 8.0, 66.0)
        f.slab("patio_screen", M["glass_clear"], patio - 31.0, patio - 29.0, y0 + 10.0, y1 - 10.0, 70.0, 140.0)
        k = int((y1 - y0) / 70.0)
        for i in range(k):
            f.ell("patio_shrub", M["leaf2"] if i % 2 else M["leaf1"], patio - 30.0, y0 + 35.0 + i * 70.0, 74.0,
                  30.0, 30.0, 18.0)
    umat = M["canvas_dark"] if style % 2 else M["canvas"]
    rows = (230.0, 470.0) if patio >= 650.0 else (300.0,)
    ny = max(1, int((w - 340.0) / 260.0) + 1)
    for r_i, lx in enumerate(rows):
        for j in range(ny):
            ly = -hw + 170.0 + (w - 340.0) * (j / (ny - 1.0) if ny > 1 else 0.5)
            table_set(f, M, lx, ly, rng, umbrella=((j + r_i) % 2 == 0), umat=umat)
    heater(f, M, 120.0, -hw + 90.0)
    heater(f, M, 120.0, hw - 90.0)
    for s in (-1.0, 1.0):
        f.cyl("string_post", M["dark"], patio - 30.0, s * (hw - 25.0), 70.0, 340.0, 4.0)
        string_lights(f, M, (10.0, s * (hw - 25.0)), (patio - 30.0, s * (hw - 25.0)), 335.0)
    string_lights(f, M, (patio - 30.0, -hw + 25.0), (patio - 30.0, hw - 25.0), 335.0)
    string_lights(f, M, (10.0, -hw + 25.0), (patio - 30.0, hw - 25.0), 345.0, sag=40.0)
    count("bar")


def forecourt_bars(f, M, rng, hx, hy, names):
    """Three bars down each side of the forecourt, facing the plaza."""
    ex = hx - KEEP
    y0, y1 = BAR_ROW_Y0, hy - KEEP
    gap = 46.0
    k = 3
    w = (y1 - y0 - gap * (k - 1)) / k
    made = 0
    for s in (-1.0, 1.0):
        front = s * (ex - BAR_D)                         # the building's front line
        for i in range(k):
            yc = y0 + w / 2.0 + i * (w + gap)
            g = f.sub(front, yc, 0.0 if s < 0 else 180.0, 8.0)     # +x of the bar points at the plaza
            build_bar(g, M, rng, names.pop(0), made, w=w, d=BAR_D - 20.0, patio=PATIO_D)
            made += 1
    log(f"forecourt bars: {made}, {w:.0f} cm frontage, building {BAR_D:.0f} deep, patio {PATIO_D:.0f}")


# ------------------------------------------------------------------ the arena site, start to finish
def build_arena(clear, M, rng, block, strip_y, palm_ok, names):
    b = Batch()
    f, hx, hy = frame_for(b, block, strip_y, 0.0)
    ex, ey0, ey1 = hx - KEEP, -hy + KEEP, hy - KEEP
    gr = ground_rect(clear, f, -ex, ex, ey0, ey1, n=7)
    if gr is None:
        log(f"skip arena: no ground under {block}")
        return names
    g_min, g_max, known, tot = gr
    if known < tot * 0.75:
        log(f"skip arena: only {known} of {tot} ground traces under {block} hit ground")
        return names
    if g_max - g_min > SITE_SLOPE:
        log(f"skip arena: ground under the terrace varies {g_max - g_min:.0f} cm (> {SITE_SLOPE:.0f})")
        return names
    deck = g_max + Z_STEP
    sw = [ground(clear, *f.w(dx, hy + 250.0)) for dx in (-2000.0, 0.0, 2000.0)]
    sw = sorted(z for z in sw if z is not None)
    sw_z = sw[len(sw) // 2] if sw else deck
    drop = deck - sw_z
    if drop > MAX_FRONT_DROP:
        log(f"skip arena: the terrace deck would stand {drop:.0f} cm above the Strip sidewalk (> {MAX_FRONT_DROP:.0f})")
        return names
    # job 34's sidewalk along the whole frontage (it slopes along the Strip), and outside the other block lines;
    # all measured outside the block, before the claim
    front_runs = edge_walk_runs(clear, f, "N", -FC_HW, FC_HW, hx, hy, deck)
    fw = [z for r in front_runs for z in r[2:4] if z is not None]
    if fw:
        drop = deck - min(fw)                  # the steps reach the lowest point of the sidewalk across the flight
    n_steps = int(math.ceil(drop / STEP_MAX_RISE)) if drop > 18.0 else 0
    ly_front = ey1 - n_steps * STEP_RUN
    bot = g_min - FOUND
    top_claim = deck + CORNICE_Z1 + DOME_RZ + 300.0
    guards = terrace_guard_runs(clear, f, hx, hy, deck)
    strips = [("N", edge_walk_runs(clear, f, "N", -hx, -FC_HW, hx, hy, deck), ey1, hy),
              ("N", edge_walk_runs(clear, f, "N", FC_HW, hx, hx, hy, deck), ey1, hy),
              ("S", edge_walk_runs(clear, f, "S", -hx, hx, hx, hy, deck), ey0, -hy),
              ("W", edge_walk_runs(clear, f, "W", ey0, ey1, hx, hy, deck), -ex, -hx),
              ("E", edge_walk_runs(clear, f, "E", ey0, ey1, hx, hy, deck), ex, hx)]
    wr = f.wrect(-ex, ex, ey0, ey1)
    if not clear.is_clear(wr[0], wr[1], wr[2], wr[3], bot, top_claim, margin=20.0, what="arena site"):
        clear.rollback()
        log("skip arena: the site is not clear; nothing built on it")
        return names
    if not clear.claim(wr[0], wr[1], wr[2], wr[3], bot, top_claim):
        log("skip arena: trees on the site couldn't be removed; nothing built on it")
        return names
    f.oz = deck
    log(f"arena site {block}: ground {g_min:.0f}..{g_max:.0f}, deck z {deck:.0f}, Strip sidewalk z {sw_z:.0f} "
        f"(lowest {deck - drop:.0f}; drop {drop:.0f}, {n_steps} steps), facing yaw {f.yaw:.0f}")
    # the flight's landings run on to the block line, over the 30 cm strip the site box leaves
    y_edge = hy
    lw = f.wrect(-FC_HW, FC_HW, ey1, hy)
    if not (clear.is_clear(lw[0], lw[1], lw[2], lw[3], bot, deck + 10.0, margin=0.0, what="grand steps landing")
            and clear.claim(lw[0], lw[1], lw[2], lw[3], bot, deck + 10.0)):
        clear.rollback()
        y_edge = ey1
    build_terrace(f, M, hx, hy, bot - deck, ly_front, n_steps, drop, guards, front_runs, deck, y_edge)
    sills = sum(edge_sills(clear, f, M, runs, side, inner, line, deck, "arena terrace")
                for side, runs, inner, line in strips)
    log(f"edge strips: {sills} of {sum(len(r) for _, r, _, _ in strips)} runs round the terrace get a sill at "
        f"sidewalk level (the rest: sidewalk not above the block's ground, or not clear)")
    count("edge_sills", sills)
    top = build_bowl(f, M)
    build_gates(f, M)
    build_hall(f, M)
    build_forecourt(f, M, rng, palm_ok, hx, hy, ly_front, n_steps)
    forecourt_bars(f, M, rng, hx, hy, names)
    for i, x in enumerate((-1200.0, 0.0, 1200.0)):
        wx, wy = f.w(x, (HALL_FRONT + CANOPY_Y1) / 2.0)
        point_light(f"canopy_light_{i}", wx, wy, deck + CANOPY_Z - 40.0, 400.0, 1500.0)
    for i, x in enumerate((-750.0, 750.0)):
        wx, wy = f.w(x, 1300.0)
        point_light(f"hall_light_{i}", wx, wy, deck + HALL_H - 120.0, 300.0, 1600.0)
    b.flush()
    log(f"arena built: deck {deck:.0f}, top of the roof z {deck + top:.0f}")
    return names


# ------------------------------------------------------------------ the fan square across the Strip
def build_fan_block(clear, M, rng, block, strip_y, palm_ok, names):
    b = Batch()
    f, hx, hy = frame_for(b, block, strip_y, 0.0)
    ey1 = hy - KEEP
    front = ey1 - FS_STEP_ROOM - PATIO_D          # bars' building front line, facing the Strip
    w = FS_BAR_W
    # plinths are w + 80 wide and is_clear keeps a 30 cm margin, so centres sit w + 180 apart
    xs = [FS_SQ_HW + 50.0 + w / 2.0, FS_SQ_HW + 50.0 + 1.5 * w + 180.0]
    # every ground sample is taken before anything on this block is claimed: Clearance.ground() treats this run's
    # claimed boxes as obstacles, so a sample inside one would skip the terrain and come back None
    sy0 = ey1 - FS_SQ_DEPTH
    gr_sq = ground_rect(clear, f, -FS_SQ_HW, FS_SQ_HW, sy0, ey1, n=5)
    g_walk = ground(clear, *f.w(0.0, hy + 250.0))
    sq_runs = edge_walk_runs(clear, f, "N", -FS_SQ_HW, FS_SQ_HW, hx, hy, 1e9)     # the sidewalk in front of the square
    bars = 0
    for s in (-1.0, 1.0):
        for x in xs:
            lx = s * x
            fx0, fx1 = lx - w / 2.0 - 40.0, lx + w / 2.0 + 40.0
            fy0, fy1 = front - BAR_D - 40.0, front + PATIO_D + 40.0
            gr = ground_rect(clear, f, fx0, fx1, fy0, fy1, n=4)
            name = names[0] if names else "THE CORNER"
            if gr is None or gr[2] < gr[3]:
                log(f"skip bar {name}: no ground under part of it")
                continue
            if gr[1] - gr[0] > BAR_SLOPE:
                log(f"skip bar {name}: ground varies {gr[1] - gr[0]:.0f} cm (> {BAR_SLOPE:.0f})")
                continue
            base = gr[1] + 15.0
            g_front = ground(clear, *f.w(lx, front + PATIO_D + 120.0))     # where the patio steps land
            wr = f.wrect(fx0, fx1, fy0, ey1)               # the plinth and the step room in front of it
            if not clear.is_clear(wr[0], wr[1], wr[2], wr[3], gr[0] - 80.0, base + 1200.0, margin=30.0,
                                  what=f"bar {name}"):
                clear.rollback()
                continue
            if not clear.claim(wr[0], wr[1], wr[2], wr[3], gr[0] - 80.0, base + 1200.0):
                log(f"skip bar {name}: trees in the way couldn't be removed")
                continue
            names.pop(0)
            g = f.sub(lx, front, 90.0)                  # +x of the bar points at the Strip
            g.oz = base
            g.slab("bar_plinth", M["stone"], -BAR_D - 40.0, PATIO_D + 40.0, -w / 2.0 - 40.0, w / 2.0 + 40.0,
                   gr[0] - 80.0 - base, 0.0)
            build_bar(g, M, rng, name, bars + 6, w=w, d=BAR_D, patio=PATIO_D)
            # steps from the sidewalk side up to the patio, when the plinth stands proud
            if g_front is not None and base - g_front > 20.0:
                n = min(8, int(math.ceil((base - g_front) / 18.0)))     # 8 x 32 cm stays inside the block
                steps(g.sub(PATIO_D + 40.0, 0.0, -90.0), M, -160.0, 160.0, 0.0, 0.0, g_front - base, n, 32.0,
                      "bar_step")
            log(f"bar {name}: ground {gr[0]:.0f}..{gr[1]:.0f}, floor z {base:.0f}")
            bars += 1
    # the square: paving, screen, beer-garden tables, string lights, trees
    gr = gr_sq
    square = False
    if gr is None or gr[2] < gr[3]:
        log("skip fan square: no ground under part of it")
    elif gr[1] - gr[0] > SQ_SLOPE:
        log(f"skip fan square: ground varies {gr[1] - gr[0]:.0f} cm (> {SQ_SLOPE:.0f})")
    else:
        top = gr[1] + 10.0
        # two boxes: the paving and steps run to the block edge, but above 2.5 m nothing on the square comes within
        # SQ_HIGH_INSET of it, so the tall box keeps back from the street trees' crowns over the Strip sidewalk
        # (one tall box to the edge took their leaf masses and left the trunks standing)
        wr = f.wrect(-FS_SQ_HW, FS_SQ_HW, sy0, ey1)
        wh = f.wrect(-FS_SQ_HW, FS_SQ_HW, sy0, ey1 - SQ_HIGH_INSET)
        if clear.is_clear(wr[0], wr[1], wr[2], wr[3], gr[0] - 60.0, top + 250.0, margin=10.0, what="fan square") \
                and clear.is_clear(wh[0], wh[1], wh[2], wh[3], top + 250.0, top + 1200.0, margin=10.0,
                                   what="fan square (screen, lights and trees)") \
                and clear.claim(wr[0], wr[1], wr[2], wr[3], gr[0] - 60.0, top + 250.0) \
                and clear.claim(wh[0], wh[1], wh[2], wh[3], top + 250.0, top + 1200.0):
            square = True
            q = Frame(b, f.ox, f.oy, top, f.yaw)
            # when the square stands proud of the Strip sidewalk, steps run down to it inside the square; they fit the
            # sidewalk run by run and end in landings flush with it at the block line (the 30 cm strip in front of
            # the square was a trench below the sidewalk)
            sw_sq = [min(z, top) for r in sq_runs for z in r[2:4] if z is not None]
            if not sw_sq and g_walk is not None:
                sw_sq = [min(g_walk, top)]
            drop_sq = top - min(sw_sq) if sw_sq else 0.0
            n_sq = min(10, int(math.ceil(drop_sq / STEP_MAX_RISE))) if drop_sq > 18.0 else 0
            sq_y1 = ey1 - n_sq * STEP_RUN
            q.slab("square_deck", M["paving"], -FS_SQ_HW, FS_SQ_HW, sy0, sq_y1, gr[0] - 60.0 - top, 0.0)
            lw = f.wrect(-FS_SQ_HW, FS_SQ_HW, ey1, hy)
            y_edge = hy
            if not (clear.is_clear(lw[0], lw[1], lw[2], lw[3], gr[0] - 60.0, top + 10.0, margin=0.0,
                                   what="fan square landing")
                    and clear.claim(lw[0], lw[1], lw[2], lw[3], gr[0] - 60.0, top + 10.0)):
                clear.rollback()
                y_edge = ey1
            if not n_sq:
                q.slab("square_kerb", M["stone_dark"], -FS_SQ_HW, FS_SQ_HW, ey1 - 30.0, ey1, 0.0, 4.0)
            strip_flight(q, M, sq_runs, sq_y1, y_edge, n_sq, drop_sq / n_sq if n_sq else 0.0, top, "square_step")
            y = sy0 + 150.0
            while y < sq_y1 - 60.0:
                q.slab("pave_joint", M["joint"], -FS_SQ_HW + 30.0, FS_SQ_HW - 30.0, y - 0.8, y + 0.8, 0.0, 0.6)
                y += 150.0
            x = -FS_SQ_HW + 150.0
            while x < FS_SQ_HW - 60.0:
                q.slab("pave_band" if abs(x) < 1.0 else "pave_joint", M["granite"] if abs(x) < 1.0 else M["joint"],
                       x - (20.0 if abs(x) < 1.0 else 0.8), x + (20.0 if abs(x) < 1.0 else 0.8), sy0 + 30.0,
                       sq_y1 - 30.0, 0.0, 1.2 if abs(x) < 1.0 else 0.6)
                x += 150.0
            # the big outdoor screen at the back, facing the Strip and the arena
            ys = sy0 + 300.0
            for x in (-720.0, 720.0):
                q.slab("screen_leg", M["dark"], x - 18.0, x + 18.0, ys - 18.0, ys + 18.0, 0.0, 1040.0)
                q.slab("screen_foot", M["granite"], x - 50.0, x + 50.0, ys - 50.0, ys + 50.0, 0.0, 40.0)
            q.slab("screen_frame", M["black"], -680.0, 680.0, ys - 14.0, ys + 14.0, 380.0, 1040.0)
            for z0, z1, key in ((410.0, 610.0, "led_blue"), (610.0, 810.0, "led_violet"), (810.0, 1010.0, "led_cyan")):
                q.slab("screen_face", M[key], -650.0, 650.0, ys + 14.0, ys + 16.0, z0, z1)
            q.text("fan_screen_title", EVENT_TITLE + " LIVE", 0.0, ys + 19.0, 710.0, 90.0, 110.0,
                   unreal.Color(r=255, g=255, b=255, a=255))
            q.slab("screen_back", M["charcoal"], -680.0, 680.0, ys - 16.0, ys - 14.0, 380.0, 1040.0)
            # beer-garden tables
            for y in (sy0 + 1200.0, sy0 + 1700.0, sy0 + 2200.0):
                for x in (-900.0, 900.0):
                    g = q.sub(x, y)
                    g.slab("garden_table", M["white"], -130.0, 130.0, -40.0, 40.0, 72.0, 76.0)
                    for dx in (-110.0, 110.0):
                        g.slab("garden_table_leg", M["dark"], dx - 4.0, dx + 4.0, -34.0, 34.0, 0.0, 72.0)
                    for dy in (-75.0, 75.0):
                        g.slab("garden_bench", M["charcoal"], -125.0, 125.0, dy - 15.0, dy + 15.0, 42.0, 46.0)
                        for dx in (-100.0, 100.0):
                            g.slab("garden_bench_leg", M["dark"], dx - 3.0, dx + 3.0, dy - 12.0, dy + 12.0, 0.0, 42.0)
            for y in (sy0 + 1450.0, sy0 + 1950.0, sy0 + 2450.0):
                for s in (-1.0, 1.0):
                    q.cyl("string_post", M["dark"], s * (FS_SQ_HW - 40.0), y, 0.0, 480.0, 5.0)
                string_lights(q, M, (-FS_SQ_HW + 40.0, y), (FS_SQ_HW - 40.0, y), 470.0, sag=60.0, every=60.0)
            for x in (-FS_SQ_HW + 260.0, FS_SQ_HW - 260.0):
                planter_tree(q, M, rng, x, sq_y1 - 330.0, 300.0, 0.85)
                palm(q, M, palm_ok, rng, x, sy0 + 700.0)
            for i, x in enumerate((-800.0, 800.0)):
                wx, wy = f.w(x, sy0 + 1900.0)
                point_light(f"square_light_{i}", wx, wy, top + 560.0, 300.0, 1800.0)
            log(f"fan square: x +-{FS_SQ_HW:.0f}, deck z {top:.0f}, {n_sq} steps to the Strip, screen, 6 garden tables")
        else:
            clear.rollback()
    # a grove on the rest of the block
    trees = 0
    # the crowns stay inside the block line (they hung over job 34's sidewalks and took its street trees' leaves)
    hx_in = hx - CROWN_ROOM - GROVE_CROWN
    for i in range(9):
        for j in range(9):
            lx = -hx_in + i * (2.0 * hx_in / 8.0) + rng.uniform(-150.0, 150.0)
            ly = -hy + KEEP + 250.0 + j * 1000.0 + rng.uniform(-150.0, 150.0)
            lx = max(-hx_in, min(hx_in, lx))
            ly = max(-hy + CROWN_ROOM + GROVE_CROWN, ly)
            if ly > front - BAR_D - 260.0 and abs(lx) > FS_SQ_HW - 100.0:
                continue                              # the bars and their plinths
            if ly > sy0 - 200.0 and abs(lx) <= FS_SQ_HW + 100.0:
                continue                              # the square
            wx, wy = f.w(lx, ly)
            gz = ground(clear, wx, wy)
            if gz is None:
                continue
            cr = GROVE_CROWN                          # the trunk and ring below, the whole crown above
            if not (clear.is_clear(wx - 90.0, wx + 90.0, wy - 90.0, wy + 90.0, gz, gz + 300.0, margin=40.0,
                                   what="grove tree")
                    and clear.is_clear(wx - cr, wx + cr, wy - cr, wy + cr, gz + 300.0, gz + 1150.0, margin=10.0,
                                       what="grove tree crown")):
                clear.rollback()
                continue
            if not (clear.claim(wx - 90.0, wx + 90.0, wy - 90.0, wy + 90.0, gz, gz + 300.0)
                    and clear.claim(wx - cr, wx + cr, wy - cr, wy + cr, gz + 300.0, gz + 1150.0)):
                continue
            t = Frame(b, wx, wy, gz, 0.0)
            t.cyl("grove_ring", M["stone_dark"], 0.0, 0.0, -10.0, 6.0, 70.0)
            t.cyl("grove_mulch", M["soil"], 0.0, 0.0, -10.0, 7.0, 60.0)
            tree(t, M, rng, 0.0, 0.0, 6.0, rng.uniform(0.9, 1.1))
            trees += 1
    b.flush()
    log(f"fan block {block}: {bars} bars, square {'built' if square else 'skipped'}, {trees} grove trees")
    count("grove_tree", trees)
    return names


# ------------------------------------------------------------------ run
def run():
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors")
    arena, fan, strip_y = find_site()
    clear = CC.Clearance(own_prefix=P, log=log, clear_vegetation=True)
    M = build_materials()
    palm_ok = unreal.EditorAssetLibrary.does_asset_exist(PALM)
    if not palm_ok:
        log(f"note: {PALM} is missing; palms are left out (grates and uplights stay)")
    names = list(BAR_NAMES)
    rng = random.Random(CP.seed(arena))
    try:
        names = build_arena(clear, M, rng, arena, strip_y, palm_ok, names)
    except Exception as e:  # noqa: BLE001
        log(f"FAILED on the arena: {e}\n{traceback.format_exc()[-1500:]}")
    if fan is not None:
        try:
            build_fan_block(clear, M, random.Random(CP.seed(fan)), fan, strip_y, palm_ok, names)
        except Exception as e:  # noqa: BLE001
            log(f"FAILED on the fan square: {e}\n{traceback.format_exc()[-1500:]}")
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
unreal.log("STRIPARENA " + " | ".join(L)[-1500:])
