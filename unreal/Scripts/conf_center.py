"""Job 63, conf_center: the conference center on the front two thirds of growth block D-S2 (label prefix confx_, folder
City/ConfCenter, new materials only in /Game/City/ConfCenter).

Ryan's request (SWARM.md job 63), word for word:
"On the front two thirds of `CONF_CENTER_BLOCK` (a downtown growth pad; job 24's garage takes its back third and serves
the venue): a conference center for real summits. A long low glass hall with a deep canopy over a front plaza, a main
hall (column-free, a stage, rows of seats, two big screens), four breakout rooms, a pre-function foyer with a café, and
banner frames on the facade for whatever event is on (job 66's frames). Exteriors fully detailed; the main hall and
foyer enterable."

SWARM.md, city build-out look (Dec 11-12), word for word: "The look for all of them: a modern Dubai-style downtown.
Whites, light and mid greys, glass, brushed and dark metal, dark greys and blacks. **No browns** (no wood, terracotta,
tan or bronze-brown on anything new). Real-looking, real proportions, nothing cartoonish."

Dec 12 quality pass: rebuilt to the photoreal bar (thin curtain wall with trim, kerbs, lit and furnished interiors,
no flat single-material blocks, no warm tan light material).

Where (all from the plan modules): district_plan.CONF_CENTER_BLOCK (D-S2) and city_plan.block(). The back (west) third
stays free for job 24's garage. The venue faces east, onto the avenue between columns D and C.

What it builds:
- The hall, about 39 m x 78 m and 9 m tall, on a dark granite plinth set on the traced ground:
  - an aluminium curtain wall (2.4 cm glass in 1.5 m bays, 6 cm mullions, two transom lines, head and sill tracks,
    corner posts) on the east front, the north end, the foyer's south return and the breakout rooms' west side, with
    slim aluminium fins (18 cm deep) every 3 m on the front outside the canopy;
  - white stone rainscreen panels with real joints on the main hall's west wall and the solid south end, and two
    emergency exits (dark steel doors under blade canopies) onto the west walkway;
  - a white roof fascia over a dark shadow gap, an inner parapet upstand, an aluminium coping, a grey roof membrane
    and a louvre-screened plant enclosure with two air handlers.
- The entrance: four sliding glass door pairs (shown open, 1.4 m clear each) under operator headers, a flush granite
  threshold and a recessed entrance mat.
- The pre-function foyer (12 m deep, the whole front): polished pale stone floor slabs, white stone panels on the
  main hall wall, a white ceiling with light lines, a registration desk with a lit backdrop, the cafe (back counter
  with coffee machines, front counter with a pastry case, menu board, pendants, six tables), two lounge groups,
  planters, and "MAIN HALL" and breakout room signs.
- The main hall (column-free, 26 m x 42 m): charcoal carpet, dark acoustic wall panels, a black ceiling with a downlight
  grid, a 24 m stage with nosing light and steps, a lit event backdrop, a lectern and a panel lounge, a lighting truss
  with spots, two 16:9 screens, eleven rows of upholstered seats in three blocks with aisles, a tech desk, four double
  doors from the foyer (held open) and lit exit signs.
- Four breakout rooms (two at each end, 9 m x 27 m): glass fronts to the foyer with an open door, grey carpet, white
  ceilings with light lines, a wall screen and ten round tables with six chairs each.
- Four backlit event banner frames on the solid south facade (job 66's frames, labelled confx_banner_*) showing an
  invented summit.
- The front plaza: pale 75 x 150 cm pavers in running bond with real joints and dark granite bands, a granite
  street edge, a 12 m deep thin white canopy on slender steel columns with downlights and the venue name, benches,
  bins, bollards, two raised palm planters with built-in benches, a lit monument sign and light poles. Paved
  walkways with gravel and shrub beds along the north and south ends, and a service walkway along the west side.
- Invented names only: "SUMMIT HALL" (the name job 66's ads already use for the conference center) and a generic
  "FUTURE CITIES SUMMIT". No people.

Method, as the city rules ask:
- Additions only: at the start it destroys only its own confx_ actors. Removes only trees and shrubs inside its own
  pieces' boxes (landmark rule: city_clear.Clearance(..., clear_vegetation=True), each one logged).
- Heights come from downward ground traces (Clearance.ground) started just above the pad. The hall is all-or-nothing
  (blocked or uneven: logged, nothing built). The canopy, each paving tile and each planter, bench, sign, pole and
  bollard are checked one by one and skipped (logged) where blocked. Ground pieces run from below the lowest ground
  sample, so nothing floats or sinks.
- Every repeated piece is instanced: one InstancedStaticMeshComponent actor per part and material. Lights cast no
  shadows. Never saves anything.

Run in the live editor (PC session only):   py "Scripts/conf_center.py"
Log: conf_center.txt next to this script.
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
import city_plan as CP  # noqa: E402
import district_plan as DP  # noqa: E402
import city_clear as CC  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "confx_"
FOLDER = "City/ConfCenter"
ASSETS = "/Game/City/ConfCenter"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
PALM = "/Game/Exterior/Props/SM_ext_palm"       # on main: unreal/Content/Exterior/Props/SM_ext_palm.uasset
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"     # on main: unreal/Content/Exterior/Props/SM_ext_shrub.uasset

VENUE = "SUMMIT HALL"            # invented; job 66's ads name the conference center the same
EVENT = "FUTURE CITIES SUMMIT"   # invented, generic
BLOCK = DP.CONF_CENTER_BLOCK
G = CP.G
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

# ------------------------------------------------------------------ layout (cm, world axes; the front faces +x)
BX0, BX1, BY0, BY1 = CP.block(BLOCK)
GARAGE_EDGE = BX0 + (BX1 - BX0) / 3.0          # west of this is job 24's
EDGE = 40.0                                     # stay inside the block line (job 34's sidewalk reaches 25 cm in)
HX0, HX1 = GARAGE_EDGE + 450.0, BX1 - 1650.0    # the hall: 39 m deep
HY0, HY1 = BY0 + 600.0, BY1 - 600.0             # and 78 m long
MID = (HY0 + HY1) / 2.0
MOD = 150.0                                     # curtain wall bay; the paving joints follow it
FOY = 1200.0                                    # foyer depth behind the east glass
FX0 = HX1 - FOY                                 # foyer back line: main hall and breakout room fronts
ROOM = 900.0                                    # breakout room width (y)
MY0, MY1 = HY0 + 2 * ROOM, HY1 - 2 * ROOM       # main hall, 42 m along y
DOOR_HW = 600.0                                 # entrance: four 3 m door bays, two either side of MID
CAN_D, CAN_HW = 1200.0, 2400.0                  # canopy depth (x) and half length (y)
CAN_Z0, CAN_Z1 = 560.0, 612.0                   # canopy soffit and fascia top above the floor
CAN_COLS = (-2050.0, -1225.0, -400.0, 400.0, 1225.0, 2050.0)
HALL_DOORS = (-1700.0, -600.0, 600.0, 1700.0)   # main hall double doors (y offsets from MID)
EXITS = (-2000.0, 2000.0)                       # main hall emergency exits in the west wall (y offsets)
EXIT_HW = 60.0                                  # half width of an exit's framed opening
SCREEN_Y = 1560.0                               # main hall screens either side of the stage
STAGE_D, STAGE_HW, STAGE_H = 800.0, 1200.0, 90.0
ROWS, ROW_PITCH, SEAT_W = 11, 100.0, 55.0
GROUND_SPREAD = 60.0                            # most the pad may vary under the venue; more: skip

# heights above the finished floor FL
KERB = 12.5
TR1, TR2, HEAD, REVEAL, ROOF, PARAPET = 300.0, 560.0, 780.0, 795.0, 870.0, 905.0
CEIL = 788.0                                    # interior ceilings 788..794.5

L = []
placed = {}
TEXT_Q = []
LIGHTS = [0]


def log(msg):
    L.append(str(msg))
    print("conf_center: " + str(msg))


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

    def box(self, key, mat, x, y, z, sx, sy, sz, yaw=0.0):
        if sx < 0.3 or sy < 0.3 or sz < 0.3:
            if self.warned < 20:
                log(f"WARNING: degenerate box {key} at ({x:.0f},{y:.0f},{z:.0f}) {sx:.1f}x{sy:.1f}x{sz:.1f}, skipped")
            self.warned += 1
            return
        self._add(key, CUBE, mat, xform(x, y, z, yaw, 0.0, sx / 100.0, sy / 100.0, sz / 100.0))

    def slab(self, key, mat, x0, x1, y0, y1, z0, z1):
        self.box(key, mat, (x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0, abs(x1 - x0), abs(y1 - y0), abs(z1 - z0))

    def cyl(self, key, mat, x, y, z0, z1, r):
        h = abs(z1 - z0)
        if h < 0.3 or r < 0.3:
            return
        self._add(key, CYL, mat, xform(x, y, (z0 + z1) / 2.0, 0.0, 0.0, r / 50.0, r / 50.0, h / 100.0))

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


def rbox(B, key, mat, cx, cy, yaw, lx, ly, z0, z1, sx, sy):
    """A box of size sx x sy at local (lx, ly) in a frame at (cx, cy) turned by yaw (degrees), from z0 to z1."""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    B.box(key, mat, cx + c * lx - s * ly, cy + s * lx + c * ly, (z0 + z1) / 2.0, sx, sy, z1 - z0, yaw)


def rcyl(B, key, mat, cx, cy, yaw, lx, ly, z0, z1, r):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    B.cyl(key, mat, cx + c * lx - s * ly, cy + s * lx + c * ly, z0, z1, r)


def text(label, txt, x, y, z, yaw, size, color=(255, 255, 255)):
    """Queue a TextRender name; it reads from the side its yaw points at (yaw 0: read from +x)."""
    TEXT_Q.append((label, txt, x, y, z, yaw, size, unreal.Color(r=color[0], g=color[1], b=color[2], a=255)))


def spawn_texts():
    n = 0
    for label, txt, x, y, z, yaw, size, color in TEXT_Q:
        try:
            a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                          unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
            c = a.text_render
            try:
                c.set_editor_property("text", txt)
            except Exception:  # noqa: BLE001
                c.set_text(txt)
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
    log(f"text: {n} names, signs and event titles")
    count("text", n)


def point_light(label, x, y, z, cd, radius, color=(255, 246, 236)):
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
        # stone, paving and ground
        "stone": ("M_CC_StoneWhite", (0.80, 0.80, 0.79), 0.55),
        "granite": ("M_CC_GraniteDark", (0.085, 0.09, 0.095), 0.38),
        "paving": ("M_CC_Paving", (0.63, 0.63, 0.62), 0.78),
        "bed": ("M_CC_PavingJoint", (0.20, 0.205, 0.21), 0.90),
        "gravel": ("M_CC_Gravel", (0.70, 0.70, 0.69), 0.95),
        "soil": ("M_CC_Soil", (0.03, 0.03, 0.032), 0.95),
        "floor": ("M_CC_PolishedFloor", (0.83, 0.83, 0.82), 0.14),
        "mat": ("M_CC_EntranceMat", (0.12, 0.125, 0.13), 0.95),
        "carpet": ("M_CC_CarpetCharcoal", (0.09, 0.095, 0.11), 0.95),
        "carpet_grey": ("M_CC_CarpetGrey", (0.30, 0.31, 0.33), 0.95),
        # skins and metals
        "white": ("M_CC_WhitePanel", (0.88, 0.89, 0.90), 0.32, 0.2),
        "wall": ("M_CC_WallWhite", (0.86, 0.865, 0.87), 0.70),
        "alu": ("M_CC_Aluminium", (0.70, 0.72, 0.74), 0.30, 1.0),
        "steel": ("M_CC_BrushedMetal", (0.55, 0.57, 0.59), 0.28, 1.0),
        "dark": ("M_CC_DarkMetal", (0.045, 0.05, 0.055), 0.36, 0.85),
        "black": ("M_CC_Black", (0.014, 0.014, 0.016), 0.50, 0.2),
        "membrane": ("M_CC_RoofMembrane", (0.44, 0.45, 0.46), 0.88),
        "plant": ("M_CC_PlantGrey", (0.62, 0.635, 0.65), 0.45, 0.4),
        "acoustic": ("M_CC_AcousticPanel", (0.15, 0.16, 0.18), 0.92),
        "ceil_dark": ("M_CC_CeilingDark", (0.03, 0.032, 0.036), 0.85),
        "quartz": ("M_CC_Quartz", (0.92, 0.92, 0.915), 0.18),
        "upholstery": ("M_CC_SeatCharcoal", (0.17, 0.18, 0.20), 0.82),
        "sofa": ("M_CC_SofaGrey", (0.52, 0.53, 0.55), 0.86),
        # glass
        "glass": ("M_CC_Glass", (0.04, 0.065, 0.08), 0.03, 0.35, None, 0.24),
        "glass_int": ("M_CC_GlassInterior", (0.06, 0.08, 0.09), 0.03, 0.2, None, 0.14),
        "frost": ("M_CC_GlassFrosted", (0.86, 0.88, 0.89), 0.5, 0.0, None, 0.65),
        # light: neutral and cool whites, no warm tans
        "led": ("M_CC_LED_White", (1.00, 0.97, 0.93), 0.40, 0.0, 6.0),
        "downlight": ("M_CC_Downlight", (1.00, 0.98, 0.95), 0.40, 0.0, 9.0),
        "screen": ("M_CC_Screen", (0.12, 0.34, 0.70), 0.30, 0.0, 2.4),
        "screen_dim": ("M_CC_ScreenDim", (0.05, 0.12, 0.25), 0.30, 0.0, 1.2),
        "banner": ("M_CC_BannerNavy", (0.025, 0.06, 0.14), 0.50, 0.0, 1.4),
        "accent": ("M_CC_BannerCyan", (0.10, 0.72, 0.95), 0.40, 0.0, 3.5),
        "exit": ("M_CC_ExitGreen", (0.05, 0.85, 0.32), 0.40, 0.0, 4.0),
    }
    out = {}
    for key, s in specs.items():
        out[key] = make_mat(*s)
    log(f"materials: {len(out)} in {ASSETS}")
    return out


# ------------------------------------------------------------------ clearance
def spot(clear, what, x0, x1, y0, y1, z0, z1, margin=30.0):
    """True when the box is clear (trees and shrubs in it are removed now); False (logged) when something blocks it."""
    if not clear.is_clear(x0, x1, y0, y1, z0, z1, margin=margin, what=what):
        clear.rollback()
        return False
    return clear.commit()


def site(clear):
    """Ground under the hall and its grounds, from a grid of traces started just above the pad (4 m, above the highest
    pad it accepts). (g, gmin) or None."""
    zs = []
    for x in (GARAGE_EDGE + 100.0, HX0 + 200.0, (HX0 + HX1) / 2.0, FX0, HX1 - 200.0, HX1 + 600.0, BX1 - 150.0):
        for y in (BY0 + 150.0, HY0 + 200.0, MY0, MID - 1500.0, MID, MID + 1500.0, MY1, HY1 - 200.0, BY1 - 150.0):
            z = clear.ground(x, y, z_top=G + 400.0)
            if z is None or not G - 100.0 <= z <= G + 300.0:
                log(f"skip venue: ground trace at ({x:.0f}, {y:.0f}) is {z}; expected the pad near {G:.0f}")
                return None
            zs.append(z)
    g, gmin = max(zs), min(zs)
    if g - gmin > GROUND_SPREAD:
        log(f"skip venue: the pad varies {g - gmin:.0f} cm under the venue (most {GROUND_SPREAD:.0f})")
        return None
    log(f"ground: {len(zs)} traces, {gmin:.1f}..{g:.1f}")
    return g, gmin


# ------------------------------------------------------------------ facades
SIDES = {"E": (HX1, 1.0, "y"), "W": (HX0, -1.0, "y"), "N": (HY1, 1.0, "x"), "S": (HY0, -1.0, "x")}


def fslab(B, side, key, mat, a0, a1, n0, n1, z0, z1):
    """A box on a facade: a0..a1 along it, n0..n1 out from its line (positive is outside), z0..z1 world."""
    line, out, axis = SIDES[side]
    w0, w1 = sorted((line + out * n0, line + out * n1))
    if axis == "y":
        B.slab(key, mat, w0, w1, a0, a1, z0, z1)
    else:
        B.slab(key, mat, a0, a1, w0, w1, z0, z1)


def curtain(B, M, side, a0, a1, fl, e0=3.0, e1=3.0, door=None, fins=False, fin_skip=None):
    """Curtain wall a0..a1 (on the 1.5 m grid): glass, mullions, transoms, head and sill tracks. The run's end pieces
    stop e0 / e1 short of its ends (a corner post or a wall end is there). door = (d0, d1): no low glass, sill or mid
    mullions there; the door bays' edge mullions come down to the threshold."""
    n_bays = int(round((a1 - a0) / MOD))
    tiers = ((fl + KERB + 5.5, fl + TR1 - 3.0), (fl + TR1 + 3.0, fl + TR2 - 3.0), (fl + TR2 + 3.0, fl + HEAD - 8.0))
    for k in range(n_bays):
        p0, p1 = a0 + k * MOD, a0 + (k + 1) * MOD
        in_door = door is not None and door[0] <= p0 and p1 <= door[1]
        g0 = p0 + (e0 if k == 0 else 3.0)
        g1 = p1 - (e1 if k == n_bays - 1 else 3.0)
        for t, (z0, z1) in enumerate(tiers):
            if in_door and t == 0:
                continue
            fslab(B, side, "facade_glass", M["glass"], g0, g1, -1.2, 1.2, z0, z1)
        for z in (TR1, TR2):
            fslab(B, side, "facade_transom", M["alu"], g0, g1, -10.0, 4.0, fl + z - 3.0, fl + z + 3.0)
        fslab(B, side, "facade_head", M["alu"], g0, g1, -10.0, 4.0, fl + HEAD - 8.0, fl + HEAD)
        if not in_door:
            fslab(B, side, "facade_sill", M["alu"], g0, g1, -10.0, 4.0, fl + KERB, fl + KERB + 5.5)
        if k == 0:
            continue
        z0 = fl + KERB
        if door is not None and door[0] <= p0 <= door[1]:
            z0 = fl + (TR1 - 3.0 if int(round((p0 - door[0]) / MOD)) % 2 == 1 else 0.5)
        fslab(B, side, "facade_mullion", M["alu"], p0 - 3.0, p0 + 3.0, -12.0, 6.0, z0, fl + HEAD)
        if fins and int(round((p0 - a0) / MOD)) % 2 == 0 and not (fin_skip and fin_skip[0] <= p0 <= fin_skip[1]):
            fslab(B, side, "facade_fin", M["alu"], p0 - 2.5, p0 + 2.5, 6.0, 24.0, fl + KERB, fl + HEAD - 8.0)
    count("glass_bays", n_bays)


def solid(B, M, side, a0, a1, fl, doors=()):
    """Solid wall a0..a1 with white stone rainscreen panels (about 1.5 m x 2.55 m, 1 cm joints) and dark steel exit
    doors (1.04 m leaves in 1.2 m framed openings, on flush thresholds) at the given centres."""
    dw, dh = EXIT_HW, 240.0
    cuts = sorted(doors)
    a = a0
    for c in cuts:
        fslab(B, side, "wall_body", M["wall"], a, c - dw, -24.0, 6.0, fl + KERB, fl + HEAD)
        fslab(B, side, "wall_body", M["wall"], c - dw, c + dw, -24.0, 6.0, fl + dh + 8.0, fl + HEAD)
        a = c + dw
    fslab(B, side, "wall_body", M["wall"], a, a1, -24.0, 6.0, fl + KERB, fl + HEAD)
    courses = ((fl + KERB, fl + 267.0), (fl + 268.0, fl + 523.0), (fl + 524.0, fl + HEAD - 0.5))
    n_bays = max(1, int(round((a1 - a0) / MOD)))
    pw = (a1 - a0) / n_bays                       # panels about 1.5 m, evened out over the wall
    for k in range(n_bays):
        p0, p1 = a0 + k * pw + 0.5, a0 + (k + 1) * pw - 0.5
        for ci, (z0, z1) in enumerate(courses):
            hit = [c for c in cuts if p0 < c + dw and c - dw < p1]
            if ci == 0 and hit:
                c = hit[0]
                if p0 < c - dw:
                    fslab(B, side, "wall_panel", M["stone"], p0, c - dw, 6.0, 10.0, z0, z1)
                if c + dw < p1:
                    fslab(B, side, "wall_panel", M["stone"], c + dw, p1, 6.0, 10.0, z0, z1)
                fslab(B, side, "wall_panel", M["stone"], max(p0, c - dw), min(p1, c + dw), 6.0, 10.0, fl + dh + 9.0, z1)
                continue
            fslab(B, side, "wall_panel", M["stone"], p0, p1, 6.0, 10.0, z0, z1)
    for c in cuts:
        # flush threshold in the kerb's place (carpet inside 0.5 cm lower, the walkway 2.5 cm lower)
        fslab(B, side, "exit_threshold", M["granite"], c - dw, c + dw, -24.0, 25.0, fl - 1.5, fl + 2.0)
        fslab(B, side, "exit_door", M["dark"], c - dw + 8.0, c + dw - 8.0, 0.0, 4.0, fl + 2.5, fl + dh)
        fslab(B, side, "exit_frame", M["dark"], c - dw, c - dw + 8.0, -24.0, 11.0, fl + 2.0, fl + dh + 8.0)
        fslab(B, side, "exit_frame", M["dark"], c + dw - 8.0, c + dw, -24.0, 11.0, fl + 2.0, fl + dh + 8.0)
        fslab(B, side, "exit_frame", M["dark"], c - dw + 8.0, c + dw - 8.0, -24.0, 11.0, fl + dh, fl + dh + 8.0)
        fslab(B, side, "exit_pull", M["steel"], c + dw - 30.0, c + dw - 26.0, 4.0, 9.0, fl + 95.0, fl + 135.0)
        fslab(B, side, "exit_blade_canopy", M["white"], c - 110.0, c + 110.0, 11.0, 110.0, fl + 262.0, fl + 270.0)
        count("exit_doors")


def roof_edge(B, M, side, a0, a1, fl):
    """Shadow gap, white fascia, inner parapet upstand and aluminium coping along one side. a0 / a1 give each of the
    four pieces' ends (E and W run the full length, N and S stop at their inner faces)."""
    fslab(B, side, "roof_reveal", M["dark"], a0[0], a1[0], -23.0, 12.0, fl + HEAD, fl + REVEAL)
    fslab(B, side, "roof_fascia", M["white"], a0[1], a1[1], 12.0, 70.0, fl + REVEAL, fl + PARAPET)
    fslab(B, side, "roof_upstand", M["white"], a0[2], a1[2], -20.0, 12.0, fl + ROOF, fl + PARAPET)
    fslab(B, side, "roof_coping", M["alu"], a0[3], a1[3], -22.0, 72.0, fl + PARAPET, fl + PARAPET + 4.0)


def build_envelope(B, M, g, gmin):
    fl = g + 15.0
    base = gmin - 15.0
    # plinth slab under the whole hall, out to the kerb faces
    B.slab("hall_slab", M["granite"], HX0 - 25.0, HX1 + 25.0, HY0 - 25.0, HY1 + 25.0, base, fl - 1.5)
    # kerb / sill upstand all round, cut at the entrance and deeper under the solid walls
    kerbs = [("E", HY0 - 25.0, MID - DOOR_HW - 3.0, -14.0), ("E", MID + DOOR_HW + 3.0, HY1 + 25.0, -14.0),
             ("W", HY0 + 24.0, MY0 - 15.0, -14.0), ("W", MY1 + 15.0, HY1 + 25.0, -14.0),
             ("N", HX0 + 14.0, HX1 - 14.0, -14.0),
             ("S", HX0 - 25.0, FX0, -24.0), ("S", FX0, HX1 - 14.0, -14.0)]
    kerbs += [("W", p, q, -24.0) for p, q in door_gaps([MID + e for e in EXITS], EXIT_HW, MY0 - 15.0, MY1 + 15.0)]
    for side, a0, a1, n_in in kerbs:
        fslab(B, side, "hall_kerb", M["granite"], a0, a1, n_in, 25.0, fl - 1.5, fl + KERB)
    # glass
    curtain(B, M, "E", HY0, HY1, fl, e0=12.0, e1=12.0, door=(MID - DOOR_HW, MID + DOOR_HW), fins=True,
            fin_skip=(MID - CAN_HW - 10.0, MID + CAN_HW + 10.0))
    curtain(B, M, "N", HX0, HX1, fl, e0=12.0, e1=12.0)
    curtain(B, M, "S", FX0, HX1, fl, e0=0.0, e1=12.0)
    curtain(B, M, "W", HY0, MY0, fl, e0=24.0, e1=15.0)
    curtain(B, M, "W", MY1, HY1, fl, e0=15.0, e1=12.0)
    for cx, cy in ((HX1, HY1), (HX1, HY0), (HX0, HY1)):
        ox, oy = (1.0 if cx == HX1 else -1.0), (1.0 if cy == HY1 else -1.0)
        xs = sorted((cx - ox * 12.0, cx + ox * 6.0))
        ys = sorted((cy - oy * 12.0, cy + oy * 6.0))
        B.slab("facade_corner_post", M["alu"], xs[0], xs[1], ys[0], ys[1], fl + KERB, fl + HEAD)
    # solid walls: the main hall's west wall (with the two exits) and the south end of the breakout rooms
    solid(B, M, "W", MY0 - 15.0, MY1 + 15.0, fl, doors=[MID + e for e in EXITS])
    solid(B, M, "S", HX0 - 6.0, FX0, fl)
    for z0, z1 in ((fl + KERB, fl + 267.0), (fl + 268.0, fl + 523.0), (fl + 524.0, fl + HEAD - 0.5)):
        # stone return round the open south-west corner, over the wall's end
        B.slab("wall_panel", M["stone"], HX0 - 10.0, HX0 - 6.0, HY0 - 10.0, HY0 + 24.0, z0, z1)
    # roof: slab, membrane, edges
    B.slab("roof_slab", M["wall"], HX0, HX1, HY0, HY1, fl + REVEAL, fl + ROOF)
    B.slab("roof_membrane", M["membrane"], HX0 + 20.0, HX1 - 20.0, HY0 + 20.0, HY1 - 20.0, fl + ROOF, fl + ROOF + 2.5)
    for side in ("E", "W"):
        roof_edge(B, M, side, (HY0 - 12.0, HY0 - 70.0, HY0 - 12.0, HY0 - 72.0),
                  (HY1 + 12.0, HY1 + 70.0, HY1 + 12.0, HY1 + 72.0), fl)
    for side in ("N", "S"):
        roof_edge(B, M, side, (HX0 + 23.0, HX0 - 12.0, HX0 + 20.0, HX0 + 22.0),
                  (HX1 - 23.0, HX1 + 12.0, HX1 - 20.0, HX1 - 22.0), fl)
    build_roof_plant(B, M, fl)


def build_roof_plant(B, M, fl):
    rz = fl + ROOF + 2.5
    x0, x1, y0, y1 = HX0 + 850.0, HX0 + 1600.0, MID - 800.0, MID + 800.0
    for ys in ((MID - 620.0, MID - 160.0), (MID + 160.0, MID + 620.0)):
        for xr in (x0 + 120.0, x1 - 120.0):
            B.slab("plant_rail", M["dark"], xr - 8.0, xr + 8.0, ys[0], ys[1], rz, rz + 15.0)
        B.slab("plant_ahu", M["plant"], x0 + 80.0, x1 - 80.0, ys[0] + 10.0, ys[1] - 10.0, rz + 15.0, rz + 185.0)
        for k in range(6):
            xx = x0 + 160.0 + k * 85.0
            B.slab("plant_ahu_louvre", M["dark"], xx, xx + 50.0, ys[0] + 9.0, ys[0] + 10.0, rz + 60.0, rz + 150.0)
        for xf in (x0 + 230.0, x1 - 230.0):
            B.cyl("plant_fan_ring", M["dark"], xf, (ys[0] + ys[1]) / 2.0, rz + 185.0, rz + 200.0, 70.0)
    # louvre screen round the plant: vertical blades every 20 cm
    for a0, a1, fix, along_x in ((x0, x1, y0, True), (x0, x1, y1, True), (y0 + 20.0, y1 - 20.0, x0, False),
                                 (y0 + 20.0, y1 - 20.0, x1, False)):
        n = int(round((a1 - a0) / 20.0))
        for k in range(n):
            a = a0 + 10.0 + k * 20.0
            if along_x:
                B.slab("plant_screen_blade", M["alu"], a - 1.5, a + 1.5, fix - 6.0, fix + 6.0, rz, rz + 230.0)
            else:
                B.slab("plant_screen_blade", M["alu"], fix - 6.0, fix + 6.0, a - 1.5, a + 1.5, rz, rz + 230.0)
    count("roof_plant", 2)


# ------------------------------------------------------------------ entrance
def build_entrance(B, M, fl):
    d0, d1 = MID - DOOR_HW, MID + DOOR_HW
    B.slab("entrance_threshold", M["granite"], HX1 - 14.0, HX1 + 25.0, d0 - 3.0, d1 + 3.0, fl - 1.5, fl + 0.5)
    B.slab("entrance_mat", M["mat"], HX1 - 314.0, HX1 - 14.0, d0, d1, fl - 1.5, fl - 0.5)
    k = 0
    a = d0
    while a < d1 - 1.0:
        # fixed side lights, the sliding leaves stacked open behind them, and the operator header
        for s0, s1, st in ((a + 3.0, a + 75.0, a + 75.0), (a + 225.0, a + 297.0, a + 222.0)):
            fslab(B, "E", "door_fixed_glass", M["glass"], s0, s1, -1.2, 1.2, fl + 2.0, fl + 268.0)
            fslab(B, "E", "door_fixed_shoe", M["alu"], s0, s1, -3.0, 3.0, fl + 0.5, fl + 2.0)
            fslab(B, "E", "door_fixed_stile", M["alu"], st, st + 3.0, -6.0, 4.0, fl + 0.5, fl + 268.0)
        for s0, s1 in ((a + 3.0, a + 80.0), (a + 220.0, a + 297.0)):
            fslab(B, "E", "door_leaf_glass", M["glass"], s0 + 3.0, s1 - 3.0, -10.4, -8.0, fl + 6.0, fl + 262.0)
            for e0, e1 in ((s0, s0 + 3.0), (s1 - 3.0, s1)):
                fslab(B, "E", "door_leaf_stile", M["alu"], e0, e1, -11.0, -7.4, fl + 2.0, fl + 266.0)
            fslab(B, "E", "door_leaf_rail", M["alu"], s0 + 3.0, s1 - 3.0, -11.0, -7.4, fl + 2.0, fl + 6.0)
            fslab(B, "E", "door_leaf_rail", M["alu"], s0 + 3.0, s1 - 3.0, -11.0, -7.4, fl + 262.0, fl + 266.0)
        fslab(B, "E", "door_header", M["dark"], a + 3.0, a + 297.0, -16.0, 6.0, fl + 268.0, fl + TR1 - 3.0)
        fslab(B, "E", "door_sensor", M["black"], a + 140.0, a + 160.0, 6.0, 9.0, fl + 276.0, fl + 286.0)
        a += 300.0
        k += 1
    count("entrance_doors", k)


# ------------------------------------------------------------------ furniture
def chair(B, M, x, y, yaw, z, key="chair"):
    """A stacking chair whose front points along yaw: steel legs, charcoal seat and back."""
    for lx, ly in ((17.0, 18.0), (17.0, -18.0), (-17.0, 18.0), (-17.0, -18.0)):
        rcyl(B, key + "_leg", M["steel"], x, y, yaw, lx, ly, z, z + 43.0, 1.3)
    rbox(B, key + "_seat", M["upholstery"], x, y, yaw, 0.0, 0.0, z + 43.0, z + 49.0, 44.0, 44.0)
    rbox(B, key + "_back", M["upholstery"], x, y, yaw, -21.0, 0.0, z + 49.0, z + 88.0, 4.0, 42.0)
    count("chairs")


def round_table(B, M, x, y, z, r, h=74.0, key="table"):
    B.cyl(key + "_base", M["dark"], x, y, z, z + 3.0, min(26.0, r * 0.7))
    B.cyl(key + "_column", M["steel"], x, y, z + 3.0, z + h - 3.0, 4.0)
    B.cyl(key + "_top", M["quartz"], x, y, z + h - 3.0, z + h, r)


def lounge_chair(B, M, x, y, yaw, z):
    rbox(B, "lounge_chair_base", M["dark"], x, y, yaw, 0.0, 0.0, z, z + 8.0, 64.0, 66.0)
    rbox(B, "lounge_chair_seat", M["sofa"], x, y, yaw, 4.0, 0.0, z + 8.0, z + 40.0, 56.0, 66.0)
    rbox(B, "lounge_chair_back", M["sofa"], x, y, yaw, -30.0, 0.0, z + 8.0, z + 80.0, 8.0, 66.0)
    count("lounge_chairs")


def sofa(B, M, x, y, yaw, z):
    """A three-seat sofa whose front points along yaw: plinth, seat, back and arms."""
    rbox(B, "sofa_plinth", M["dark"], x, y, yaw, 0.0, 0.0, z, z + 10.0, 80.0, 200.0)
    rbox(B, "sofa_seat", M["sofa"], x, y, yaw, 7.0, 0.0, z + 10.0, z + 42.0, 66.0, 170.0)
    rbox(B, "sofa_back", M["sofa"], x, y, yaw, -33.0, 0.0, z + 10.0, z + 80.0, 14.0, 200.0)
    for s in (-1.0, 1.0):
        rbox(B, "sofa_arm", M["sofa"], x, y, yaw, 7.0, s * 92.5, z + 10.0, z + 60.0, 66.0, 15.0)
    count("sofas")


def planter_pot(B, M, x, y, fl, rng):
    B.cyl("pot", M["white"], x, y, fl, fl + 85.0, 45.0)
    B.cyl("pot_soil", M["soil"], x, y, fl + 85.0, fl + 87.0, 41.0)
    B.mesh("pot_shrub", SHRUB, x, y, fl + 87.0, rng.uniform(0.0, 360.0), 0.9)


# ------------------------------------------------------------------ inside
def door_gaps(c_list, hw, a0, a1):
    """The runs between door openings (centres c_list, half width hw) along a0..a1."""
    runs, a = [], a0
    for c in sorted(c_list):
        runs.append((a, c - hw))
        a = c + hw
    runs.append((a, a1))
    return [(p, q) for p, q in runs if q - p > 1.0]


def acoustic_panels(B, M, a0, a1, fixed, n0, n1, along_x, fl, cuts=(), cut_h=262.0, key="hall_acoustic", mat=None,
                    z0=1.5):
    """Wall lining panels (about 1.2 m wide, 1 cm gaps) on a wall face, cut round doors: by default the main hall's
    dark fabric acoustic panels standing on its carpet (z0 above the floor)."""
    mat = M["acoustic"] if mat is None else mat
    n = max(1, int(round((a1 - a0) / 120.0)))
    w = (a1 - a0) / n
    top = fl + CEIL - 1.0

    def put(q0, q1, z0, z1):
        if q1 - q0 < 1.0:
            return
        if along_x:
            B.slab(key, mat, q0, q1, fixed + n0, fixed + n1, z0, z1)
        else:
            B.slab(key, mat, fixed + n0, fixed + n1, q0, q1, z0, z1)

    for k in range(n):
        p0, p1 = a0 + k * w + 0.5, a0 + (k + 1) * w - 0.5
        hit = [(c, hw) for c, hw in cuts if p0 < c + hw and c - hw < p1]
        if not hit:
            put(p0, p1, fl + z0, top)
            continue
        c, hw = hit[0]
        put(p0, p1, fl + cut_h, top)
        put(p0, min(p1, c - hw), fl + z0, fl + cut_h)
        put(max(p0, c + hw), p1, fl + z0, fl + cut_h)


def build_main_hall(B, M, fl):
    cz = fl + 1.5                                    # carpet top
    xw, xe = HX0 + 24.0, FX0 - 30.0                  # inner faces of the west and east walls
    ys, yn = MY0 + 15.0, MY1 - 15.0                  # inner faces of the south and north partitions
    B.slab("hall_carpet", M["carpet"], xw, xe, ys, yn, fl - 1.5, cz)
    # east wall to the foyer with four double doors (leaves held open flat against its foyer face)
    for p, q in door_gaps([MID + d for d in HALL_DOORS], 120.0, MY0 - 15.0, MY1 + 15.0):
        B.slab("hall_wall", M["wall"], FX0 - 30.0, FX0, p, q, fl - 1.5, fl + CEIL)
    for d in HALL_DOORS:
        c = MID + d
        B.slab("hall_wall", M["wall"], FX0 - 30.0, FX0, c - 120.0, c + 120.0, fl + 260.0, fl + CEIL)
        for j0, j1 in ((c - 120.0, c - 112.0), (c + 112.0, c + 120.0)):
            # jamb through the wall, with a 2 cm lip on each face standing on that side's floor
            B.slab("hall_door_frame", M["dark"], FX0 - 30.0, FX0, j0, j1, fl - 1.5, fl + 252.0)
            B.slab("hall_door_frame", M["dark"], FX0, FX0 + 2.0, j0, j1, fl, fl + 252.0)
            B.slab("hall_door_frame", M["dark"], FX0 - 32.0, FX0 - 30.0, j0, j1, cz, fl + 252.0)
        B.slab("hall_door_frame", M["dark"], FX0 - 32.0, FX0 + 2.0, c - 120.0, c + 120.0, fl + 252.0, fl + 260.0)
        B.slab("hall_door_threshold", M["steel"], FX0 - 30.0, FX0, c - 112.0, c + 112.0, fl - 1.5, fl + 0.5)
        for y0 in (c - 239.0, c + 121.0):
            B.slab("hall_door_leaf", M["dark"], FX0 + 2.5, FX0 + 7.0, y0, y0 + 118.0, fl + 1.0, fl + 252.0)
            B.slab("hall_door_vision", M["glass_int"], FX0 + 7.0, FX0 + 7.5, y0 + 40.0, y0 + 78.0, fl + 120.0, fl + 200.0)
        B.slab("exit_sign", M["exit"], xe - 8.0, xe - 4.0, c - 25.0, c + 25.0, fl + 268.0, fl + 286.0)
    # the foyer side of that wall: white stone panels 2 cm proud, cut round the door frames
    acoustic_panels(B, M, MY0 - 14.5, MY1 + 14.5, FX0, 0.0, 2.0, False, fl, cuts=[(MID + d, 120.0) for d in HALL_DOORS],
                    cut_h=260.0, key="foyer_wall_panel", mat=M["stone"], z0=0.0)
    for y in (MY0, MY1):
        B.slab("hall_partition", M["wall"], HX0 + 24.0, FX0 - 30.0, y - 15.0, y + 15.0, fl - 1.5, fl + CEIL)
    # acoustic panels on all four inner faces
    acoustic_panels(B, M, ys, yn, xw, 0.0, 4.0, False, fl, cuts=[(MID + e, 70.0) for e in EXITS], cut_h=250.0)
    acoustic_panels(B, M, ys, yn, xe, -4.0, 0.0, False, fl, cuts=[(MID + d, 128.0) for d in HALL_DOORS])
    acoustic_panels(B, M, xw + 4.0, xe - 4.0, ys, 0.0, 4.0, True, fl)
    acoustic_panels(B, M, xw + 4.0, xe - 4.0, yn, -4.0, 0.0, True, fl)
    for e in EXITS:
        B.slab("exit_sign", M["exit"], xw + 4.0, xw + 8.0, MID + e - 25.0, MID + e + 25.0, fl + 256.0, fl + 274.0)
    # black ceiling with a downlight grid
    B.slab("hall_ceiling", M["ceil_dark"], xw, xe, ys, yn, fl + CEIL, fl + CEIL + 6.5)
    nx, ny = int((xe - xw) // 300.0), int((yn - ys) // 300.0)
    hangers = [(xw + STAGE_D + 80.0, MID + d) for d in (-1200.0, 0.0, 1200.0)]
    for i in range(nx):
        for j in range(ny):
            x = xw + (xe - xw - (nx - 1) * 300.0) / 2.0 + i * 300.0
            y = ys + (yn - ys - (ny - 1) * 300.0) / 2.0 + j * 300.0
            if any(abs(x - hx) < 20.0 and abs(y - hy) < 20.0 for hx, hy in hangers):
                continue                              # a truss hanger comes down here
            B.cyl("hall_downlight", M["downlight"], x, y, fl + CEIL - 1.0, fl + CEIL, 9.0)
    # stage with nosing light and two steps at each end
    sx1 = xw + STAGE_D
    B.slab("stage", M["black"], xw + 4.0, sx1, MID - STAGE_HW, MID + STAGE_HW, cz, fl + STAGE_H)
    B.slab("stage_nosing_light", M["led"], sx1, sx1 + 1.0, MID - STAGE_HW, MID + STAGE_HW, fl + STAGE_H - 7.0,
           fl + STAGE_H - 4.0)
    for s in (-1.0, 1.0):
        y0, y1 = sorted((MID + s * (STAGE_HW - 30.0), MID + s * (STAGE_HW - 180.0)))
        B.slab("stage_step", M["black"], sx1, sx1 + 35.0, y0, y1, cz, fl + 60.0)
        B.slab("stage_step", M["black"], sx1 + 35.0, sx1 + 70.0, y0, y1, cz, fl + 30.0)
        B.slab("stage_step_light", M["led"], sx1 + 70.0, sx1 + 71.0, y0, y1, fl + 24.0, fl + 26.0)
    # lit event backdrop between the screens
    B.slab("stage_backdrop", M["banner"], xw + 4.0, xw + 10.0, MID - 1100.0, MID + 1100.0, fl + STAGE_H, fl + CEIL - 1.0)
    B.slab("stage_backdrop_line", M["accent"], xw + 10.0, xw + 11.0, MID - 1100.0, MID + 1100.0, fl + 380.0, fl + 386.0)
    text("stage_event", EVENT, xw + 13.0, MID, fl + 470.0, 0.0, 72.0)
    text("stage_venue", VENUE, xw + 13.0, MID, fl + 320.0, 0.0, 34.0, (200, 236, 250))
    # lectern and a panel lounge on the stage, facing the seats
    sz = fl + STAGE_H
    B.slab("lectern", M["black"], sx1 - 160.0, sx1 - 110.0, MID + 650.0, MID + 720.0, sz, sz + 112.0)
    B.slab("lectern_top", M["quartz"], sx1 - 164.0, sx1 - 106.0, MID + 646.0, MID + 724.0, sz + 112.0, sz + 115.0)
    B.slab("lectern_light", M["led"], sx1 - 110.0, sx1 - 109.0, MID + 650.0, MID + 720.0, sz + 104.0, sz + 106.0)
    for dy in (-480.0, -300.0, -120.0):
        lounge_chair(B, M, sx1 - 330.0, MID + dy, 0.0, sz)
    round_table(B, M, sx1 - 250.0, MID - 210.0, sz, 28.0, h=48.0, key="stage_table")
    # two 16:9 screens with black bezels
    for s in (-1.0, 1.0):
        c = MID + s * SCREEN_Y
        tag = "n" if s > 0 else "s"
        B.slab("screen_bezel", M["black"], xw + 4.0, xw + 14.0, c - 360.0, c + 360.0, fl + 340.0, fl + 745.0)
        B.slab("screen_face", M["screen"], xw + 14.0, xw + 15.0, c - 354.0, c + 354.0, fl + 346.0, fl + 739.0)
        text(f"screen_title_{tag}", EVENT, xw + 17.0, c, fl + 590.0, 0.0, 34.0)
        text(f"screen_sub_{tag}", "DAY ONE  |  OPENING KEYNOTE", xw + 17.0, c, fl + 520.0, 0.0, 20.0, (210, 232, 250))
    # lighting truss over the stage front, with spots
    tx = sx1 + 80.0
    for dx in (-12.5, 12.5):
        for zc in (fl + 702.5, fl + 727.5):
            B.slab("truss_chord", M["steel"], tx + dx - 2.5, tx + dx + 2.5, MID - 1300.0, MID + 1300.0, zc - 2.5, zc + 2.5)
        for k in range(53):
            y = MID - 1300.0 + k * 50.0
            B.slab("truss_lacing", M["steel"], tx + dx - 1.0, tx + dx + 1.0, y - 1.0, y + 1.0, fl + 705.0, fl + 725.0)
    for hx, hy in hangers:
        B.cyl("truss_hanger", M["steel"], hx, hy, fl + 730.0, fl + CEIL, 0.8)
    for k in range(12):
        y = MID - 1100.0 + k * 200.0
        B.slab("truss_spot", M["black"], tx - 9.0, tx + 9.0, y - 9.0, y + 9.0, fl + 672.0, fl + 700.0)
        B.cyl("truss_spot_lens", M["downlight"], tx, y, fl + 671.0, fl + 672.0, 7.0)
    # seats: eleven rows in three blocks, facing the stage (west)
    x0 = sx1 + 400.0
    blocks = ((MID - 1950.0, MID - 770.0), (MID - 600.0, MID + 600.0), (MID + 770.0, MID + 1950.0))
    seats = 0
    for r in range(ROWS):
        xf = x0 + r * ROW_PITCH
        for b0, b1 in blocks:
            n = int((b1 - b0) // SEAT_W)
            y0 = (b0 + b1) / 2.0 - n * SEAT_W / 2.0
            for i in range(n + 1):
                ya = y0 + i * SEAT_W
                B.slab("seat_standard", M["dark"], xf + 6.0, xf + 50.0, ya - 2.0, ya + 2.0, cz, fl + 62.0)
                B.slab("seat_arm", M["upholstery"], xf + 4.0, xf + 52.0, ya - 3.0, ya + 3.0, fl + 62.0, fl + 66.0)
            for i in range(n):
                yc = y0 + (i + 0.5) * SEAT_W
                B.slab("seat_pan", M["upholstery"], xf, xf + 47.0, yc - 24.0, yc + 24.0, fl + 42.0, fl + 49.0)
                B.slab("seat_back", M["upholstery"], xf + 47.0, xf + 55.0, yc - 24.0, yc + 24.0, fl + 42.0, fl + 94.0)
                B.slab("seat_back_shell", M["dark"], xf + 55.0, xf + 56.0, yc - 23.0, yc + 23.0, fl + 52.0, fl + 92.0)
                seats += 1
    count("seats", seats)
    # tech desk behind the centre block
    dx0 = x0 + ROWS * ROW_PITCH + 60.0
    B.slab("tech_riser", M["black"], dx0, dx0 + 180.0, MID - 260.0, MID + 260.0, cz, fl + 16.5)
    B.slab("tech_desk", M["black"], dx0 + 20.0, dx0 + 90.0, MID - 220.0, MID + 220.0, fl + 16.5, fl + 90.0)
    B.slab("tech_desk_top", M["dark"], dx0 + 16.0, dx0 + 94.0, MID - 224.0, MID + 224.0, fl + 90.0, fl + 93.0)
    for dy in (-140.0, 0.0, 140.0):
        B.slab("tech_monitor_stand", M["dark"], dx0 + 56.0, dx0 + 60.0, MID + dy - 4.0, MID + dy + 4.0, fl + 93.0,
               fl + 100.0)
        B.slab("tech_monitor", M["black"], dx0 + 57.0, dx0 + 60.0, MID + dy - 30.0, MID + dy + 30.0, fl + 100.0, fl + 136.0)
        B.slab("tech_monitor_face", M["screen_dim"], dx0 + 60.0, dx0 + 61.0, MID + dy - 28.0, MID + dy + 28.0,
               fl + 102.0, fl + 134.0)
    for i in range(3):
        chair(B, M, dx0 + 125.0, MID - 140.0 + i * 140.0, 180.0, fl + 16.5, key="tech_chair")
    k = 0
    for i in range(3):
        for j in (-1.5, -0.5, 0.5, 1.5):
            point_light(f"hall_light_{k}", xw + 600.0 + i * 700.0, MID + j * 1000.0, fl + 700.0, 900.0, 1600.0)
            k += 1
    count("main_hall")


def floor_slabs(B, M, x0, x1, y0, y1, fl, size=120.0):
    """Polished pale stone floor slabs (1.2 m, on a grid from the foyer's back line and the hall's south line) with
    4 mm grey joints, on a setting bed; their tops are the floor, fl."""
    B.slab("foyer_floor_bed", M["paving"], x0, x1, y0, y1, fl - 1.5, fl - 0.5)
    xs = [x0] + [FX0 + k * size for k in range(int(math.ceil((x0 - FX0) / size)), int(math.ceil((x1 - FX0) / size)))
                 if x0 < FX0 + k * size < x1] + [x1]
    ys = [y0] + [HY0 + k * size for k in range(int(math.ceil((y0 - HY0) / size)), int(math.ceil((y1 - HY0) / size)))
                 if y0 < HY0 + k * size < y1] + [y1]
    for i in range(len(xs) - 1):
        a0 = xs[i] + (0.2 if i > 0 else 0.0)
        a1 = xs[i + 1] - (0.2 if i < len(xs) - 2 else 0.0)
        for j in range(len(ys) - 1):
            b0 = ys[j] + (0.2 if j > 0 else 0.0)
            b1 = ys[j + 1] - (0.2 if j < len(ys) - 2 else 0.0)
            B.slab("foyer_floor", M["floor"], a0, a1, b0, b1, fl - 0.5, fl)


def build_foyer(B, M, fl, rng):
    x0, x1 = FX0, HX1 - 14.0
    mx = HX1 - 314.0                                  # the entrance mat's back edge
    for r in ((x0, mx, HY0 + 14.0, HY1 - 14.0), (mx, x1, HY0 + 14.0, MID - DOOR_HW), (mx, x1, MID + DOOR_HW, HY1 - 14.0)):
        floor_slabs(B, M, *r, fl)
    B.slab("foyer_ceiling", M["white"], x0, HX1 - 24.0, HY0 + 24.0, HY1 - 24.0, fl + CEIL, fl + CEIL + 6.5)
    for dx in (300.0, 600.0, 900.0):
        B.slab("foyer_light_line", M["led"], x0 + dx - 6.0, x0 + dx + 6.0, HY0 + 120.0, HY1 - 120.0, fl + CEIL - 1.0,
               fl + CEIL)
    for k in range(9):
        point_light(f"foyer_light_{k}", HX1 - 600.0, HY0 + 450.0 + k * 900.0, fl + 740.0, 700.0, 1500.0)
    text("foyer_main_hall", "MAIN HALL", FX0 + 4.0, MID, fl + 420.0, 0.0, 50.0, (232, 236, 240))
    for d in (-1150.0, 1150.0):
        planter_pot(B, M, FX0 + 80.0, MID + d, fl, rng)
    for d in (-850.0, 850.0):
        planter_pot(B, M, HX1 - 160.0, MID + d, fl, rng)
    # registration (south end): desk facing north, lit backdrop behind the staff side
    ry = HY0 + 600.0
    B.slab("reg_desk_kick", M["dark"], HX1 - 840.0, HX1 - 260.0, ry + 20.0, ry + 70.0, fl, fl + 10.0)
    B.slab("reg_desk_body", M["white"], HX1 - 850.0, HX1 - 250.0, ry + 10.0, ry + 80.0, fl + 10.0, fl + 100.0)
    B.slab("reg_desk_top", M["quartz"], HX1 - 854.0, HX1 - 246.0, ry, ry + 90.0, fl + 100.0, fl + 104.0)
    B.slab("reg_desk_light", M["led"], HX1 - 850.0, HX1 - 250.0, ry + 80.0, ry + 81.0, fl + 92.0, fl + 96.0)
    for k in range(5):
        x = HX1 - 790.0 + k * 120.0
        B.slab("reg_monitor_stand", M["dark"], x - 4.0, x + 4.0, ry + 28.0, ry + 34.0, fl + 104.0, fl + 112.0)
        B.slab("reg_monitor", M["black"], x - 26.0, x + 26.0, ry + 30.0, ry + 33.0, fl + 112.0, fl + 146.0)
        B.slab("reg_monitor_face", M["screen_dim"], x - 24.0, x + 24.0, ry + 29.0, ry + 30.0, fl + 114.0, fl + 144.0)
        chair(B, M, x, ry - 50.0, 90.0, fl, key="reg_chair")
    bx = (HX1 - 900.0 + HX1 - 200.0) / 2.0
    B.slab("reg_backdrop", M["white"], HX1 - 900.0, HX1 - 200.0, HY0 + 250.0, HY0 + 280.0, fl, fl + 350.0)
    B.slab("reg_backdrop_panel", M["banner"], HX1 - 860.0, HX1 - 240.0, HY0 + 280.0, HY0 + 281.0, fl + 140.0, fl + 330.0)
    text("reg_title", "REGISTRATION", bx, HY0 + 283.0, fl + 270.0, 90.0, 40.0)
    text("reg_event", EVENT, bx, HY0 + 283.0, fl + 200.0, 90.0, 24.0, (190, 232, 250))
    # cafe (north end): back counter against the glass, front counter, pastry case, menu board, pendants, tables
    cy = HY1
    B.slab("cafe_back_base", M["dark"], HX1 - 950.0, HX1 - 250.0, cy - 330.0, cy - 270.0, fl, fl + 92.0)
    B.slab("cafe_back_top", M["quartz"], HX1 - 954.0, HX1 - 246.0, cy - 335.0, cy - 265.0, fl + 92.0, fl + 96.0)
    for x in (HX1 - 820.0, HX1 - 680.0):
        B.slab("cafe_machine", M["steel"], x - 35.0, x + 35.0, cy - 325.0, cy - 280.0, fl + 96.0, fl + 152.0)
        B.slab("cafe_machine_face", M["black"], x - 30.0, x + 30.0, cy - 326.0, cy - 325.0, fl + 120.0, fl + 146.0)
    B.slab("cafe_fridge", M["glass_int"], HX1 - 500.0, HX1 - 300.0, cy - 331.0, cy - 330.0, fl + 10.0, fl + 85.0)
    B.slab("cafe_front_kick", M["dark"], HX1 - 945.0, HX1 - 425.0, cy - 550.0, cy - 480.0, fl, fl + 10.0)
    B.slab("cafe_front_body", M["white"], HX1 - 950.0, HX1 - 420.0, cy - 560.0, cy - 470.0, fl + 10.0, fl + 100.0)
    B.slab("cafe_front_top", M["quartz"], HX1 - 954.0, HX1 - 416.0, cy - 564.0, cy - 466.0, fl + 100.0, fl + 104.0)
    B.slab("cafe_pastry_case", M["glass_int"], HX1 - 900.0, HX1 - 700.0, cy - 545.0, cy - 490.0, fl + 104.0, fl + 140.0)
    B.slab("cafe_till", M["black"], HX1 - 560.0, HX1 - 520.0, cy - 530.0, cy - 500.0, fl + 104.0, fl + 130.0)
    B.slab("cafe_menu", M["black"], HX1 - 900.0, HX1 - 300.0, cy - 300.0, cy - 296.0, fl + 220.0, fl + 300.0)
    for x in (HX1 - 880.0, HX1 - 320.0):
        B.cyl("cafe_menu_hanger", M["steel"], x, cy - 298.0, fl + 300.0, fl + CEIL, 0.6)
    text("cafe_name", "SUMMIT CAFE", HX1 - 600.0, cy - 302.0, fl + 274.0, -90.0, 26.0)
    text("cafe_menu_line", "COFFEE  |  TEA  |  LIGHT BITES", HX1 - 600.0, cy - 302.0, fl + 240.0, -90.0, 13.0,
         (205, 210, 215))
    for k in range(4):
        x = HX1 - 860.0 + k * 140.0                  # clear of the foyer light lines
        B.cyl("cafe_pendant_cable", M["dark"], x, cy - 515.0, fl + 260.0, fl + CEIL, 0.5)
        B.cyl("cafe_pendant", M["dark"], x, cy - 515.0, fl + 235.0, fl + 260.0, 18.0)
        B.cyl("cafe_pendant_lens", M["downlight"], x, cy - 515.0, fl + 234.0, fl + 235.0, 16.0)
    for tx in (FX0 + 450.0, FX0 + 750.0, FX0 + 1030.0):
        for ty in (HY1 - 1550.0, HY1 - 1050.0):
            round_table(B, M, tx, ty, fl, 40.0, key="cafe_table")
            for a in (0.0, 120.0, 240.0):
                r = math.radians(a)
                chair(B, M, tx + math.cos(r) * 68.0, ty + math.sin(r) * 68.0, a + 180.0, fl, key="cafe_chair")
    # two lounge groups either side of the entrance axis
    for s in (-1.0, 1.0):
        c = MID + s * 1700.0
        sofa(B, M, HX1 - 450.0, c - 130.0, 90.0, fl)
        sofa(B, M, HX1 - 450.0, c + 130.0, -90.0, fl)
        B.slab("lounge_table_frame", M["dark"], HX1 - 505.0, HX1 - 395.0, c - 30.0, c + 30.0, fl, fl + 36.0)
        B.slab("lounge_table_top", M["quartz"], HX1 - 510.0, HX1 - 390.0, c - 35.0, c + 35.0, fl + 36.0, fl + 40.0)
    count("foyer")


def build_rooms(B, M, fl):
    # (number, inner y0, inner y1, the long solid wall that carries the screen)
    rooms = ((1, HY0 + 24.0, HY0 + ROOM - 10.0, "N"), (2, HY0 + ROOM + 10.0, MY0 - 15.0, "N"),
             (3, MY1 + 15.0, HY1 - ROOM - 10.0, "S"), (4, HY1 - ROOM + 10.0, HY1 - 14.0, "S"))
    for y in (HY0 + ROOM, HY1 - ROOM):
        # up to the glass head, then stepped back past the roof's shadow gap to the ceiling
        B.slab("room_partition", M["wall"], HX0 + 14.0, FX0 - 6.0, y - 10.0, y + 10.0, fl - 1.5, fl + HEAD)
        B.slab("room_partition", M["wall"], HX0 + 24.0, FX0 - 6.0, y - 10.0, y + 10.0, fl + HEAD, fl + CEIL)
    xw, xe = HX0 + 14.0, FX0 - 6.0
    xm = (xw + xe) / 2.0
    for i, y0, y1, screen_wall in rooms:
        B.slab("room_carpet", M["carpet_grey"], xw, xe, y0, y1, fl - 1.5, fl + 1.0)
        B.slab("room_ceiling", M["white"], HX0 + 24.0, xe, max(y0, HY0 + 24.0), min(y1, HY1 - 24.0), fl + CEIL,
               fl + CEIL + 6.5)
        yc = (y0 + y1) / 2.0
        for dy in (-220.0, 220.0):
            B.slab("room_light_line", M["led"], xw + 150.0, xe - 150.0, yc + dy - 6.0, yc + dy + 6.0, fl + CEIL - 1.0,
                   fl + CEIL)
        for dx in (800.0, 1900.0):
            point_light(f"room_{i}_light_{int(dx)}", HX0 + dx, yc, fl + 700.0, 500.0, 1100.0)
        # glass front to the foyer: posts, glass, frosted band, door, white bulkhead above, sign
        d0, d1 = yc - 75.0, yc + 75.0
        posts = [y0, (y0 + d0) / 2.0, d0, d1, (d1 + y1) / 2.0, y1]
        for j, p in enumerate(posts):
            q0 = p if j == 0 else (p - 4.0 if j == len(posts) - 1 else p - 2.0)
            B.slab("room_front_post", M["alu"], FX0 - 6.0, FX0, q0, q0 + 4.0, fl - 1.5, fl + TR1 - 4.0)
        for j in range(len(posts) - 1):
            p = posts[j] + (4.0 if j == 0 else 2.0)
            q = posts[j + 1] - (4.0 if j == len(posts) - 2 else 2.0)
            if posts[j] == d0:
                B.slab("room_front_glass", M["glass_int"], FX0 - 2.8, FX0 - 1.6, p, q, fl + 242.0, fl + TR1 - 4.0)
                continue
            B.slab("room_front_glass", M["glass_int"], FX0 - 2.8, FX0 - 1.6, p, q, fl - 1.5, fl + TR1 - 4.0)
            B.slab("room_front_band", M["frost"], FX0 - 1.6, FX0 - 1.0, p, q, fl + 100.0, fl + 130.0)
        B.slab("room_front_head", M["alu"], FX0 - 6.0, FX0 + 2.0, y0, y1, fl + TR1 - 4.0, fl + TR1)
        B.slab("room_door_head", M["alu"], FX0 - 6.0, FX0 + 2.0, d0 + 2.0, d1 - 2.0, fl + 238.0, fl + 242.0)
        B.slab("room_bulkhead", M["white"], FX0 - 8.0, FX0 + 4.0, y0, y1, fl + TR1, fl + HEAD)
        B.slab("room_bulkhead", M["white"], FX0 - 8.0, FX0 + 4.0, max(y0, HY0 + 24.0), min(y1, HY1 - 24.0), fl + HEAD,
               fl + CEIL)
        # the glass door leaf, swung open into the room against the post at d1
        B.slab("room_door_glass", M["glass_int"], FX0 - 130.0, FX0 - 10.0, d1 - 5.6, d1 - 4.4, fl + 8.0, fl + 230.0)
        for z0, z1 in ((fl + 1.0, fl + 8.0), (fl + 230.0, fl + 237.0)):
            B.slab("room_door_rail", M["alu"], FX0 - 130.0, FX0 - 10.0, d1 - 6.5, d1 - 3.5, z0, z1)
        B.slab("room_door_handle", M["steel"], FX0 - 125.0, FX0 - 122.0, d1 - 9.0, d1 - 6.5, fl + 80.0, fl + 160.0)
        text(f"room_sign_{i}", f"BREAKOUT {i}", FX0 + 6.0, yc, fl + 400.0, 0.0, 28.0, (230, 234, 238))
        # wall screen on the long solid wall, and ten round tables with six chairs each facing their table
        if screen_wall == "N":
            B.slab("room_screen", M["black"], xm - 160.0, xm + 160.0, y1 - 6.0, y1, fl + 100.0, fl + 280.0)
            B.slab("room_screen_face", M["screen_dim"], xm - 155.0, xm + 155.0, y1 - 7.0, y1 - 6.0, fl + 105.0, fl + 275.0)
            text(f"room_screen_text_{i}", "WORKSHOP", xm, y1 - 9.0, fl + 190.0, -90.0, 22.0)
        else:
            B.slab("room_screen", M["black"], xm - 160.0, xm + 160.0, y0, y0 + 6.0, fl + 100.0, fl + 280.0)
            B.slab("room_screen_face", M["screen_dim"], xm - 155.0, xm + 155.0, y0 + 6.0, y0 + 7.0, fl + 105.0, fl + 275.0)
            text(f"room_screen_text_{i}", "WORKSHOP", xm, y0 + 9.0, fl + 190.0, 90.0, 22.0)
        for k in range(5):
            tx = HX0 + 450.0 + k * 450.0
            for dy in (-210.0, 210.0):
                ty = yc + dy
                round_table(B, M, tx, ty, fl + 1.0, 90.0, key="room_table")
                for a in range(30, 360, 60):
                    r = math.radians(a)
                    chair(B, M, tx + math.cos(r) * 122.0, ty + math.sin(r) * 122.0, a + 180.0, fl + 1.0, key="room_chair")
    count("breakout_rooms", 4)


# ------------------------------------------------------------------ banners (job 66's frames)
BANNERS = (("FUTURE CITIES", "SUMMIT"), ("THREE DAYS", "80 SPEAKERS"), ("WORKSHOPS", "BREAKOUT ROOMS 1-4"),
           (VENUE, "WELCOME"))


def build_banners(B, M, fl):
    w = 520.0
    gap = (FX0 - HX0 - 4 * w) / 5.0
    y = HY0
    for k, (t1, t2) in enumerate(BANNERS):
        c = HX0 + gap + w / 2.0 + k * (w + gap)
        n = k + 1
        B.slab("banner_box", M["dark"], c - w / 2.0, c + w / 2.0, y - 30.0, y - 12.0, fl + 200.0, fl + 740.0)
        B.slab("banner_face", M["banner"], c - w / 2.0 + 12.0, c + w / 2.0 - 12.0, y - 31.0, y - 30.0, fl + 212.0,
               fl + 728.0)
        B.slab("banner_accent", M["accent"], c - w / 2.0 + 12.0, c + w / 2.0 - 12.0, y - 31.5, y - 31.0, fl + 300.0,
               fl + 316.0)
        for xx in (c - w / 2.0 + 40.0, c + w / 2.0 - 40.0):
            for zz in (fl + 240.0, fl + 700.0):
                B.slab("banner_standoff", M["steel"], xx - 5.0, xx + 5.0, y - 12.0, y - 10.0, zz - 5.0, zz + 5.0)
        text(f"banner_{n}_title", t1, c, y - 34.0, fl + 560.0, -90.0, 56.0)
        text(f"banner_{n}_sub", t2, c, y - 34.0, fl + 460.0, -90.0, 30.0, (180, 230, 250))
    count("banner_frames", 4)


# ------------------------------------------------------------------ outside
def build_canopy(B, M, clear, fl, g):
    x0, x1, y0, y1 = HX1 + 10.0, HX1 + 10.0 + CAN_D, MID - CAN_HW, MID + CAN_HW
    if not spot(clear, "front canopy", HX1 + 80.0, x1 + 10.0, y0 - 10.0, y1 + 10.0, g, fl + CAN_Z1 + 10.0):
        return False
    B.slab("canopy_deck", M["white"], x0, x1 - 4.0, y0, y1, fl + CAN_Z0 + 6.0, fl + CAN_Z1 - 8.0)
    B.slab("canopy_membrane", M["membrane"], x0, x1 - 4.0, y0 + 4.0, y1 - 4.0, fl + CAN_Z1 - 8.0, fl + CAN_Z1 - 5.0)
    B.slab("canopy_fascia", M["white"], x1 - 4.0, x1 + 4.0, y0 - 8.0, y1 + 8.0, fl + CAN_Z0, fl + CAN_Z1)
    B.slab("canopy_fascia", M["white"], x0, x1 - 4.0, y0 - 8.0, y0, fl + CAN_Z0, fl + CAN_Z1)
    B.slab("canopy_fascia", M["white"], x0, x1 - 4.0, y1, y1 + 8.0, fl + CAN_Z0, fl + CAN_Z1)
    B.slab("canopy_back_beam", M["white"], x0, x0 + 30.0, y0, y1, fl + CAN_Z0, fl + CAN_Z0 + 6.0)
    for i in range(4):
        for j in range(16):
            B.cyl("canopy_downlight", M["downlight"], x0 + 150.0 + i * 300.0, y0 + 150.0 + j * 300.0,
                  fl + CAN_Z0 + 5.0, fl + CAN_Z0 + 6.0, 8.0)
    pz = g + 14.5
    for dy in CAN_COLS:
        x = HX1 + 1060.0
        B.cyl("canopy_column_plate", M["dark"], x, MID + dy, pz, pz + 1.5, 28.0)
        B.cyl("canopy_column", M["steel"], x, MID + dy, pz + 1.5, fl + CAN_Z0 + 6.0, 16.0)
        point_light(f"canopy_light_{CAN_COLS.index(dy)}", HX1 + 600.0, MID + dy, fl + CAN_Z0 - 40.0, 500.0, 1400.0)
    text("canopy_name", VENUE, x1 + 6.0, MID, fl + (CAN_Z0 + CAN_Z1) / 2.0, 0.0, 34.0)
    count("canopy")
    return True


PAVER_W, PAVER_L = MOD / 2.0, MOD                # 75 x 150 cm granite-look slabs in running bond


def tile_edges(a0, a1, n, org):
    """n tiles from a0 to a1, with the inner edges moved to the middle of a paver row (org + 37.5 + k * 75), so no
    joint or granite band is ever split between two tiles."""
    e = [a0]
    for k in range(1, n):
        v = a0 + k * (a1 - a0) / n
        e.append(org + PAVER_W / 2.0 + round((v - org - PAVER_W / 2.0) / PAVER_W) * PAVER_W)
    e.append(a1)
    return e


def paving_tile(B, M, clear, what, x0, x1, y0, y1, g, base, across):
    """One tile of pale 75 x 150 cm pavers in running bond, flush at g + 14.5, on a dark bed that shows in the 1.2 cm
    joints. across "y": the rows run along x, one every 75 cm in y on the hall's grid, every sixth joint a 20 cm dark
    granite band; across "x": the rows run along y, one every 75 cm in x. Returns False (logged) when the tile is
    blocked."""
    if not spot(clear, what, x0, x1, y0, y1, base, g + 150.0, margin=10.0):
        return False
    pz = g + 14.5
    B.slab("paving_bed", M["bed"], x0, x1, y0, y1, base, pz - 2.0)
    lo, hi = (y0, y1) if across == "y" else (x0, x1)          # across the rows
    lo2, hi2 = (x0, x1) if across == "y" else (y0, y1)        # along the rows
    org, org2 = (HY0, HX0) if across == "y" else (HX0, HY0)

    def strip(key, mat, p, q):
        if q - p < 0.3:
            return
        if across == "y":
            B.slab(key, mat, lo2, hi2, p, q, pz - 2.0, pz)
        else:
            B.slab(key, mat, p, q, lo2, hi2, pz - 2.0, pz)

    def row(p, q, k):
        """The pavers of row k (between joint lines k and k + 1), every other row offset by half a paver."""
        if q - p < 0.3:
            return
        off = org2 + (PAVER_L / 2.0 if k % 2 else 0.0)
        m = int(math.floor((lo2 - off) / PAVER_L))
        while off + m * PAVER_L < hi2:
            c0, c1 = off + m * PAVER_L, off + (m + 1) * PAVER_L
            a0, a1 = max(lo2, c0 + 0.6), min(hi2, c1 - 0.6)
            if a1 - a0 >= 0.3:
                if across == "y":
                    B.slab("paving", M["paving"], a0, a1, p, q, pz - 2.0, pz)
                else:
                    B.slab("paving", M["paving"], p, q, a0, a1, pz - 2.0, pz)
            m += 1

    a = lo
    k0 = int(math.floor((lo - org) / PAVER_W)) - 1
    last = k0 - 1                                             # the last joint line laid; the row after it is next
    for k in range(k0, int(math.ceil((hi - org) / PAVER_W)) + 2):
        c = org + k * PAVER_W
        band = across == "y" and k % 6 == 0
        hw = 10.0 if band else 0.6
        f0, f1 = max(lo, c - hw), min(hi, c + hw)
        if f1 <= f0:
            continue
        row(a, f0, k - 1)
        if band:
            strip("paving_band", M["granite"], f0, f1)
        a, last = f1, k
    row(a, hi, last)
    count("paving_tiles")
    return True


def bench(B, M, x, y, g):
    """A stone bench along y on two dark steel legs."""
    pz = g + 14.5
    B.slab("bench_seat", M["stone"], x - 24.0, x + 24.0, y - 110.0, y + 110.0, pz + 34.0, pz + 46.0)
    for s in (-1.0, 1.0):
        B.slab("bench_leg", M["dark"], x - 18.0, x + 18.0, y + s * 85.0 - 6.0, y + s * 85.0 + 6.0, pz, pz + 34.0)
    count("benches")


def palm_planter(B, M, clear, what, x0, x1, y0, y1, g, base, rng):
    """A raised white stone planter with three palms in grates, shrubs, a granite cap and a bench along its east face."""
    if not spot(clear, what, x0, x1 + 60.0, y0, y1, base, g + 300.0):
        return False
    pz = g + 14.5
    t = 18.0
    for a0, a1, b0, b1 in ((x0, x1, y0, y0 + t), (x0, x1, y1 - t, y1), (x0, x0 + t, y0 + t, y1 - t),
                           (x1 - t, x1, y0 + t, y1 - t)):
        B.slab("planter_wall", M["stone"], a0, a1, b0, b1, pz, pz + 46.0)
    for a0, a1, b0, b1 in ((x0 - 2.0, x1 + 2.0, y0 - 2.0, y0 + t + 2.0), (x0 - 2.0, x1 + 2.0, y1 - t - 2.0, y1 + 2.0),
                           (x0 - 2.0, x0 + t + 2.0, y0 + t + 2.0, y1 - t - 2.0),
                           (x1 - t - 2.0, x1 + 2.0, y0 + t + 2.0, y1 - t - 2.0)):
        B.slab("planter_cap", M["granite"], a0, a1, b0, b1, pz + 46.0, pz + 50.0)
    B.slab("planter_soil", M["soil"], x0 + t, x1 - t, y0 + t, y1 - t, pz, pz + 38.0)
    cx = (x0 + x1) / 2.0
    for k in range(3):
        py = y0 + (k + 0.5) * (y1 - y0) / 3.0
        B.cyl("planter_grate", M["dark"], cx, py, pz + 38.0, pz + 40.0, 55.0)
        B.mesh("palm", PALM, cx, py, pz + 40.0, rng.uniform(0.0, 360.0), rng.uniform(1.0, 1.15))
        B.cyl("planter_uplight", M["led"], cx + 40.0, py, pz + 40.0, pz + 43.0, 6.0)
        count("palms")
    for k in range(int((y1 - y0 - 2 * t) // 90.0)):
        sy = y0 + t + 45.0 + k * 90.0
        if min(abs(sy - (y0 + (j + 0.5) * (y1 - y0) / 3.0)) for j in range(3)) < 70.0:
            continue                                  # keep the grates clear
        for sx in (x0 + t + 50.0, x1 - t - 50.0):
            B.mesh("planter_shrub", SHRUB, sx, sy, pz + 38.0, rng.uniform(0.0, 360.0), rng.uniform(0.7, 0.85))
    # bench along the east face, on dark brackets, under the cap's overhang
    B.slab("planter_bench", M["stone"], x1 + 2.0, x1 + 50.0, y0 + 60.0, y1 - 60.0, pz + 38.0, pz + 45.0)
    by = y0 + 120.0
    while by < y1 - 100.0:
        B.slab("planter_bench_bracket", M["dark"], x1 + 2.0, x1 + 40.0, by - 4.0, by + 4.0, pz, pz + 38.0)
        by += 200.0
    count("planters")
    return True


def light_pole(B, M, x, y, pz, h=600.0):
    B.cyl("pole_base", M["dark"], x, y, pz, pz + 50.0, 18.0)
    B.cyl("pole", M["steel"], x, y, pz + 50.0, pz + h, 7.0)
    B.slab("pole_head", M["dark"], x - 60.0, x + 8.0, y - 10.0, y + 10.0, pz + h, pz + h + 10.0)
    B.slab("pole_lens", M["downlight"], x - 56.0, x - 10.0, y - 7.0, y + 7.0, pz + h - 1.0, pz + h)
    count("light_poles")


def bollard_light(B, M, x, y, pz):
    B.cyl("bollard_light", M["dark"], x, y, pz, pz + 70.0, 9.0)
    B.cyl("bollard_light_lens", M["led"], x, y, pz + 70.0, pz + 80.0, 9.0)
    B.cyl("bollard_light_cap", M["dark"], x, y, pz + 80.0, pz + 90.0, 9.0)
    count("bollard_lights")


def build_plaza(B, M, clear, g, base, rng):
    px0, px1 = HX1 + 25.0, BX1 - EDGE
    py0, py1 = BY0 + EDGE, BY1 - EDGE
    nx, ny = 3, 15
    ye = tile_edges(py0, py1, ny, HY0)
    built = skipped = 0
    for i in range(nx):
        for j in range(ny):
            x0, x1 = px0 + i * (px1 - px0) / nx, px0 + (i + 1) * (px1 - px0) / nx
            y0, y1 = ye[j], ye[j + 1]
            edge = i == nx - 1
            if paving_tile(B, M, clear, f"plaza tile {i},{j}", x0, x1 - (40.0 if edge else 0.0), y0, y1, g, base, "y"):
                built += 1
                if edge:
                    B.slab("plaza_street_edge", M["granite"], x1 - 40.0, x1, y0, y1, base, g + 14.5)
            else:
                skipped += 1
    log(f"plaza: {built} paving tiles, {skipped} skipped")
    pz = g + 14.5
    # bollards along the street edge in front of the canopy
    n = 0
    y = MID - CAN_HW
    while y <= MID + CAN_HW + 1.0:
        x = BX1 - 190.0
        if spot(clear, "plaza bollard", x - 12.0, x + 12.0, y - 12.0, y + 12.0, pz, pz + 95.0, margin=10.0):
            B.cyl("bollard", M["steel"], x, y, pz, pz + 92.0, 10.0)
            B.cyl("bollard_cap", M["dark"], x, y, pz + 92.0, pz + 95.0, 10.0)
            n += 1
        y += 150.0
    count("bollards", n)
    # benches and bins under the canopy, clear of the columns and the entrance axis
    for dy in (-1600.0, -800.0, 800.0, 1600.0):
        x, yy = HX1 + 700.0, MID + dy
        if spot(clear, "canopy bench", x - 30.0, x + 30.0, yy - 115.0, yy + 115.0, pz, pz + 50.0, margin=10.0):
            bench(B, M, x, yy, g)
    for dy in (-1250.0, 1250.0):
        x, yy = HX1 + 700.0, MID + dy
        if spot(clear, "litter bin", x - 25.0, x + 25.0, yy - 25.0, yy + 25.0, pz, pz + 100.0, margin=10.0):
            B.cyl("bin", M["dark"], x, yy, pz, pz + 95.0, 22.0)
            B.cyl("bin_lid", M["steel"], x, yy, pz + 95.0, pz + 99.0, 23.0)
            count("bins")
    # palm planters either side of the canopy
    for s in (-1.0, 1.0):
        ya, yb = sorted((MID + s * 2900.0, MID + s * 4100.0))
        palm_planter(B, M, clear, f"palm planter {'north' if s > 0 else 'south'}", HX1 + 450.0, HX1 + 780.0, ya, yb,
                     g, base, rng)
    # monument sign facing the avenue
    sx0, sx1, sy0, sy1 = BX1 - 560.0, BX1 - 500.0, MID + 2700.0, MID + 3500.0
    if spot(clear, "monument sign", sx0 - 4.0, sx1 + 4.0, sy0 - 4.0, sy1 + 4.0, base, pz + 130.0):
        B.slab("sign_base", M["granite"], sx0 - 4.0, sx1 + 4.0, sy0 - 4.0, sy1 + 4.0, pz, pz + 10.0)
        B.slab("sign_body", M["stone"], sx0, sx1, sy0, sy1, pz + 10.0, pz + 120.0)
        B.slab("sign_cap", M["alu"], sx0 - 1.0, sx1 + 1.0, sy0 - 1.0, sy1 + 1.0, pz + 120.0, pz + 122.0)
        B.slab("sign_light_line", M["led"], sx1, sx1 + 1.0, sy0 + 20.0, sy1 - 20.0, pz + 18.0, pz + 20.0)
        text("sign_name", VENUE, sx1 + 2.0, (sy0 + sy1) / 2.0, pz + 84.0, 0.0, 34.0, (60, 64, 70))
        text("sign_sub", "CONFERENCE CENTER", sx1 + 2.0, (sy0 + sy1) / 2.0, pz + 48.0, 0.0, 14.0, (80, 84, 90))
        count("signs")
    # light poles on the flanks
    for s in (-1.0, 1.0):
        for dy in (3200.0, 4200.0):
            x, yy = BX1 - 250.0, MID + s * dy
            if spot(clear, "plaza light pole", x - 60.0, x + 25.0, yy - 25.0, yy + 25.0, base, pz + 620.0, margin=20.0):
                light_pole(B, M, x, yy, pz)
                point_light(f"plaza_light_{'n' if s > 0 else 's'}_{int(dy)}", x - 30.0, yy, pz + 560.0, 400.0, 1500.0)
    count("plaza")


def build_strips(B, M, clear, g, base, rng):
    """Walkways along the north, south and west sides, and gravel shrub beds along the north and south block edges."""
    pz = g + 14.5
    wx0 = GARAGE_EDGE + 50.0
    tiles = 0
    for s in (-1.0, 1.0):
        name = "north" if s > 0 else "south"
        line = HY1 if s > 0 else HY0
        w0, w1 = sorted((line + s * 25.0, line + s * 275.0))
        b0, b1 = sorted((line + s * 275.0, (BY1 - EDGE) if s > 0 else (BY0 + EDGE)))
        n = 8
        xe = tile_edges(wx0, HX1 + 25.0, n, HX0)
        for k in range(n):
            x0, x1 = xe[k], xe[k + 1]
            if paving_tile(B, M, clear, f"{name} walkway {k}", x0, x1, w0, w1, g, base, "x"):
                tiles += 1
            if spot(clear, f"{name} bed {k}", x0, x1, b0, b1, base, g + 200.0, margin=10.0):
                ke = (b0, b0 + 15.0) if s > 0 else (b1 - 15.0, b1)
                B.slab("bed_kerb", M["granite"], x0, x1, ke[0], ke[1], base, g + 20.0)
                g0, g1 = (b0 + 15.0, b1) if s > 0 else (b0, b1 - 15.0)
                B.slab("bed_gravel", M["gravel"], x0, x1, g0, g1, base, g + 10.0)
                xx = x0 + 60.0
                while xx < x1 - 40.0:
                    B.mesh("bed_shrub", SHRUB, xx + rng.uniform(-20.0, 20.0), (g0 + g1) / 2.0 + rng.uniform(-30.0, 30.0),
                           g + 10.0, rng.uniform(0.0, 360.0), rng.uniform(0.9, 1.25))
                    count("shrubs")
                    xx += 160.0
        for x in (wx0 + 600.0, (wx0 + HX1) / 2.0, HX1 - 400.0):
            yy = line + s * 255.0
            if spot(clear, f"{name} bollard light", x - 12.0, x + 12.0, yy - 12.0, yy + 12.0, pz, pz + 95.0, margin=5.0):
                bollard_light(B, M, x, yy, pz)
    # west service walkway: the two main hall exits open onto it
    n = 13
    ye = tile_edges(HY0 - 25.0, HY1 + 25.0, n, HY0)
    for k in range(n):
        y0, y1 = ye[k], ye[k + 1]
        if paving_tile(B, M, clear, f"west walkway {k}", wx0, HX0 - 25.0, y0, y1, g, base, "y"):
            tiles += 1
    for e in EXITS:
        x, yy = wx0 + 60.0, MID + e * 1.15            # beside each exit's path, not in it
        if spot(clear, "west bollard light", x - 12.0, x + 12.0, yy - 12.0, yy + 12.0, pz, pz + 95.0, margin=5.0):
            bollard_light(B, M, x, yy, pz)
    log(f"walkways: {tiles} tiles")


# ------------------------------------------------------------------ run
def main():
    old = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in old:
        ea.destroy_actor(a)
    log(f"removed {len(old)} prior {P} actors")
    log(f"block {BLOCK} x {BX0:.0f}..{BX1:.0f}, y {BY0:.0f}..{BY1:.0f}; back third kept free for job 24 "
        f"(x {BX0:.0f}..{GARAGE_EDGE:.0f})")
    clear = CC.Clearance(own_prefix=P, log=log, clear_vegetation=True)
    s = site(clear)                         # every ground sample first: ground() treats claimed boxes as obstacles
    if s is None:
        return
    g, gmin = s
    fl = g + 15.0
    base = gmin - 15.0
    env = (HX0 - 80.0, HX1 + 80.0, HY0 - 80.0, HY1 + 80.0, base, fl + 1150.0)   # roof plant tops out near fl + 1103
    if not spot(clear, "conference hall", *env):
        log("venue skipped: the hall's footprint is blocked")
        return
    M = build_materials()
    B = Batch()
    rng = random.Random(63)
    build_envelope(B, M, g, gmin)
    build_entrance(B, M, fl)
    build_foyer(B, M, fl, rng)
    build_main_hall(B, M, fl)
    build_rooms(B, M, fl)
    build_banners(B, M, fl)
    canopy = build_canopy(B, M, clear, fl, g)
    build_plaza(B, M, clear, g, base, rng)
    build_strips(B, M, clear, g, base, rng)
    B.flush()
    spawn_texts()
    log(f"lights: {LIGHTS[0]} point lights (no shadows)")
    log(f"hall x {HX0:.0f}..{HX1:.0f}, y {HY0:.0f}..{HY1:.0f}, floor z {fl:.1f}; canopy {'built' if canopy else 'skipped'}; "
        f"clearance skips {clear.skipped}, trees/shrubs cleared {clear.cleared}")
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(placed.items())))


try:
    main()
except Exception as exc:  # noqa: BLE001
    log(f"FAILED: {exc}\n{traceback.format_exc()}")
finally:
    try:
        with open(LOG_PATH, "w", encoding="utf-8") as f:
            f.write("\n".join(L) + "\n")
    except Exception:  # noqa: BLE001
        pass
