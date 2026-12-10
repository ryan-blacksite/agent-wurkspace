"""Job 17, city_enterable: two empty office towers you can walk into, on blocks B-N1 and B-S1.

Ryan (Dec 9): "This whole city is going to be like dubai ... just way better! ... we can have some empty buildings
downtown that people start to occupy." Job 17: on blocks B-N1 and B-S1, an empty office tower each, built to walk
into: a double-height glass lobby with doors on the street, an elevator core with lifts, stairs, and open, empty
floor plates (every 380 cm) with lighting, a curtain wall, and nothing inside. Heights from HEIGHTS["enterable"].
Mark them as available: a discreet lit "AVAILABLE" plaque at the door. The level's office tower (tower_build.py)
is the style match.

What it builds, per tower (about 40 x 40 m footprint, a 30 m forecourt between the block edge and the glass):
- Forecourt: pale pavers, a dark granite path to the door, two raised planters with shrubs, light bollards.
- Double-height glass lobby (760 cm): curtain wall on all four sides, an 800 cm wide opening on the street side that
  is a real doorway (no glass, no collision; the sliding door leaves are parked open behind the side lights), a
  canopy over it, and the lit AVAILABLE plaque on a black stele beside it.
- Elevator core: 4 lifts (closed chrome doors at every floor, so nobody walks into the shaft), call plates, indicator
  strips, dark stone walls, a machine-room overrun on the roof.
- Stair core: a walkable switchback stair (two flights per storey, 295 cm wide) from the lobby to the roof, open
  door at every floor, EXIT signs, a head house on the roof.
- Floor slabs every 380 cm above the lobby (stone top, white soffit, real collision), holes for both cores,
  emissive ceiling panels, a few RectLights (lobby, then one every third floor). Floors are otherwise empty.
- Curtain wall: continuous mullions, spandrel bands, floor-to-ceiling glass panes, corner posts.
- Roof: membrane, parapet with a metal coping, plant boxes, aviation light.
Everything repeated is an InstancedStaticMeshComponent (a few dozen actors per tower, not thousands).

Both entrances face the AXIS boulevard (B-N1 faces south, B-S1 faces north): the nearest street, and the one that
runs to Ryan's tower. Heights: seeded with city_plan.seed(block), so any other job gets the same number.
The ground is taken to be flat at city_plan.G (-3800); if the grid job reports either block as needs_grading,
stop and tell Bridget.

Label prefix entx_, folder City/Enterable, new assets in /Game/City/Enterable. Safe to re-run: it deletes every
entx_ actor first. It does not save anything.

Run:  py "Scripts/city_enterable.py"
"""
import math
import os
import random
import sys

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import importlib  # noqa: E402
import city_plan as CP  # noqa: E402
importlib.reload(CP)

P = "entx_"
FOLDER = "City/Enterable"
ASSETS = "/Game/City/Enterable"
CUBE, CYL, SPHERE = "/Engine/BasicShapes/Cube", "/Engine/BasicShapes/Cylinder", "/Engine/BasicShapes/Sphere"

G = CP.G
STOREY = CP.STOREY          # 380
LOBBY = 2 * STOREY          # 760
SLAB = 35.0
TOP_STONE = 3.0

W, D = 4000.0, 4000.0       # footprint: u -2000..2000 across the front, v 0..4000 deep
HW = W / 2
BAY = 200.0
NBAY = int(W / BAY)         # 20
DOOR_BAYS = (8, 9, 10, 11)  # u -400..400: the entrance opening
FORECOURT = 3000.0          # block edge to glass

LIFT = (-900.0, 900.0, 2300.0, 3700.0)      # u0 u1 v0 v1, outer faces of the lift core
STAIR = (1000.0, 1900.0, 3050.0, 3700.0)
WALL = 25.0
LIFT_CX = (-600.0, -200.0, 200.0, 600.0)
LIFT_DOOR_W = 110.0
STAIR_DOOR = (1390.0, 1510.0)

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
tools = unreal.AssetToolsHelpers.get_asset_tools()
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
LOG = []
made = []


def log(s):
    LOG.append(s)
    unreal.log("city_enterable: " + s)


# ----------------------------------------------------------------------------------------------- materials
def ld(path):
    return unreal.load_asset(path)


def flat(name, rgb, rough, metal=0.0, glow=0.0):
    path = f"{ASSETS}/{name}"
    m = ld(path) or tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -500, 0)
    c.set_editor_property("constant", unreal.LinearColor(*rgb, 1.0))
    mel.connect_material_property(c, "", MP.MP_BASE_COLOR)
    if glow:
        g = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -250, 200)
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -500, 250)
        k.set_editor_property("r", glow)
        mel.connect_material_expressions(c, "", g, "A")
        mel.connect_material_expressions(k, "", g, "B")
        mel.connect_material_property(g, "", MP.MP_EMISSIVE_COLOR)
    for val, prop, y in ((rough, MP.MP_ROUGHNESS, 400), (metal, MP.MP_METALLIC, 500)):
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -250, y)
        k.set_editor_property("r", val)
        mel.connect_material_property(k, "", prop)
    mel.recompile_material(m)
    return m


def see_through_glass(name="M_Enterable_Glass"):
    """Low-E office glass: dark blue-grey, more reflective and more opaque at grazing angles (Fresnel), clearer
    face-on, so the facade reads mostly as sky reflection from the street and you still see out from inside."""
    m = ld(f"{ASSETS}/{name}") or tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property("two_sided", True)
    for prop, val in (("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING),
                      ("screen_space_reflections", False), ("allow_front_layer_translucency", False)):
        try:
            m.set_editor_property(prop, val)          # per-pixel surface lighting; no SSR / front layer (sparkle noise)
        except Exception as e:  # noqa: BLE001
            log(f"glass property {prop} not set: {e}")
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -700, 0)
    c.set_editor_property("constant", unreal.LinearColor(0.035, 0.06, 0.08, 1.0))
    mel.connect_material_property(c, "", MP.MP_BASE_COLOR)
    fr = mel.create_material_expression(m, unreal.MaterialExpressionFresnel, -700, 300)
    fr.set_editor_property("exponent", 3.0)
    lo = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -700, 450)
    lo.set_editor_property("r", 0.38)                                  # opacity face-on
    hi = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -700, 520)
    hi.set_editor_property("r", 0.92)                                  # opacity at grazing angles
    lerp = mel.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, -450, 400)
    mel.connect_material_expressions(lo, "", lerp, "A")
    mel.connect_material_expressions(hi, "", lerp, "B")
    mel.connect_material_expressions(fr, "", lerp, "Alpha")
    mel.connect_material_property(lerp, "", MP.MP_OPACITY)
    for val, prop, y in ((0.02, MP.MP_ROUGHNESS, 200), (0.35, MP.MP_METALLIC, 300), (1.0, MP.MP_SPECULAR, 100)):
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -450, y)
        k.set_editor_property("r", val)
        mel.connect_material_property(k, "", prop)
    mel.recompile_material(m)
    return m


def first(*paths):
    for p in paths:
        m = ld(p)
        if m:
            return m
    return None


def sky(variant):
    """Job 12's curtain-wall instances: /Game/Bay/SkylineDetail/MI_Sky_<variant>_Flat (None if missing)."""
    for suffix in ("_Flat", ""):
        m = ld(f"/Game/Bay/SkylineDetail/MI_Sky_{variant}{suffix}")
        if m:
            return m
    return None


def materials():
    m = {
        "stone": first("/Game/Materials/M_Floor_Stone"),
        "paint": first("/Game/Materials/M_Wall_Paint"),
        "core": first("/Game/Materials/M_Core_Stone", "/Game/Materials/M_Floor_Stone"),
        "chrome": first("/Game/Materials/CEO/M_CEO_Chrome", "/Game/Materials/M_Steel"),
        "black": first("/Game/Materials/Eli/M_Eli_MatteBlack", "/Game/Materials/Exterior/M_Ext_Black"),
        "white": first("/Game/Materials/CEO/M_Break_White", "/Game/Materials/M_Wall_Paint"),
        "glass": first("/Game/Materials/M_Glass_Exterior", "/Game/Materials/M_Glass"),
        "bronze": first("/Game/Materials/Exterior/M_Ext_Bronze", "/Game/Materials/CEO/M_CEO_Bronze", "/Game/Materials/M_Frame"),
        "pavers": first("/Game/Materials/Exterior/M_Ext_Pavers", "/Game/Materials/M_Ground"),
        "granite": first("/Game/Materials/Exterior/M_Ext_BlackMarble", "/Game/Materials/Exterior/M_Ext_Black"),
        "soil": first("/Game/Materials/Exterior/M_Ext_Soil", "/Game/Materials/M_Ground"),
        "leaf": first("/Game/Materials/Exterior/M_Ext_Leaf"),
        "warm": first("/Game/Materials/Exterior/M_Ext_WarmStrip", "/Game/Materials/Tower/M_Tower_Downlight"),
        "glow": first("/Game/Materials/Tower/M_Tower_Downlight"),
        "green": first("/Game/Materials/Tower/M_Tower_LED_Green"),
        "red": first("/Game/Materials/Tower/M_Roof_AviationRed", "/Game/Materials/Tower/M_Tower_LED_Red"),
        "membrane": first("/Game/Materials/Tower/M_Roof_Membrane", "/Game/Materials/M_Wall_Paint"),
        "metal": first("/Game/Materials/Tower/M_Roof_Metal", "/Game/Materials/M_Steel"),
        "grille": first("/Game/Materials/Tower/M_Roof_Grille", "/Game/Materials/M_Steel"),
    }
    if m["glow"] is None:
        m["glow"] = flat("M_Enterable_Downlight", (1.0, 0.97, 0.92), 0.5, glow=12.0)
    if m["green"] is None:
        m["green"] = flat("M_Enterable_ExitGreen", (0.05, 0.9, 0.2), 0.3, glow=30.0)
    if m["red"] is None:
        m["red"] = flat("M_Enterable_AviationRed", (0.9, 0.02, 0.02), 0.3, glow=40.0)
    if m["leaf"] is None:
        m["leaf"] = flat("M_Enterable_Shrub", (0.06, 0.16, 0.05), 0.8)
    if m["warm"] is None:
        m["warm"] = flat("M_Enterable_WarmStrip", (1.0, 0.8, 0.55), 0.4, glow=10.0)
    m["glow_dim"] = flat("M_Enterable_DownlightDim", (1.0, 0.97, 0.92), 0.5, glow=4.0)   # upper floors: ~1/3 of the lobby
    m["blind"] = flat("M_Enterable_Blind", (0.62, 0.62, 0.60), 0.85)
    m["plaque"] = flat("M_Enterable_Plaque", (1.0, 0.9, 0.72), 0.5, glow=4.0)     # a soft lit panel, text sits on it
    m["spandrel"] = sky("Spandrel") or m["bronze"]
    m["glass"] = see_through_glass()                      # vision glass: see-through (MI_Sky_* is opaque fake reflection)
    # the opaque MI_Sky_* tint goes on the spandrels, parapet and corner posts only (not on any glass)
    m["sky_post"] = sky("Dark") or m["black"]
    log(f"skyline materials: spandrel={'yes' if sky('Spandrel') else 'no'}, Dark={'yes' if sky('Dark') else 'no'}")
    missing = [k for k, v in m.items() if v is None]
    if missing:
        raise RuntimeError(f"materials missing: {missing}")
    return m


# ----------------------------------------------------------------------------------------------- instancing
_sds = [None]


def xform(x, y, z, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0), unreal.Vector(sx, sy, sz))


def ism_actor(label, sm, mat, transforms, collide=True, shadow=True):
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root, new_class=unreal.InstancedStaticMeshComponent,
                                                             blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(ld(sm))
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", shadow)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    if not collide:
        comp.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    made.append(a)
    return a


class Part:
    """One tower's instanced pieces, keyed by (name, mesh, material). All coordinates are the tower's own:
    u across the front (0 on the axis), v from the front glass line into the building, z world."""
    def __init__(self, tag, cx, yf, dv):
        self.tag, self.cx, self.yf, self.dv = tag, cx, yf, dv
        self.q = {}

    def wxy(self, u, v):
        return self.cx + u, self.yf + self.dv * v

    def _add(self, key, mesh, mat, t, collide, shadow):
        self.q.setdefault(key, (mesh, mat, [], collide, shadow))[2].append(t)

    def box(self, key, mat, u0, u1, v0, v1, z0, z1, collide=True, shadow=True):
        xa, ya = self.wxy(u0, v0)
        xb, yb = self.wxy(u1, v1)
        self._add(key, CUBE, mat, xform((xa + xb) / 2, (ya + yb) / 2, (z0 + z1) / 2,
                                        abs(xb - xa) / 100, abs(yb - ya) / 100, abs(z1 - z0) / 100), collide, shadow)

    def cyl(self, key, mat, u, v, z0, z1, r, collide=True):
        x, y = self.wxy(u, v)
        self._add(key, CYL, mat, xform(x, y, (z0 + z1) / 2, r / 50, r / 50, (z1 - z0) / 100), collide, True)

    def ell(self, key, mat, u, v, z, rx, ry, rz):
        x, y = self.wxy(u, v)
        self._add(key, SPHERE, mat, xform(x, y, z, rx / 50, ry / 50, rz / 50), True, True)

    def flush(self):
        n = 0
        for key, (mesh, mat, ts, collide, shadow) in self.q.items():
            ism_actor(f"{P}{self.tag}_{key}", mesh, mat, ts, collide, shadow)
            n += len(ts)
        k = len(self.q)
        self.q = {}
        return k, n


def rect_minus(u0, u1, v0, v1, holes):
    """Split a rectangle into boxes that leave the (axis-aligned, non-overlapping) holes open."""
    vs = sorted({v0, v1} | {x for h in holes for x in (h[2], h[3]) if v0 < x < v1})
    out = []
    for a, b in zip(vs, vs[1:]):
        cuts = sorted((h[0], h[1]) for h in holes if h[2] <= a and h[3] >= b)
        cur = u0
        for c0, c1 in cuts:
            if c0 > cur:
                out.append((cur, c0, a, b))
            cur = max(cur, c1)
        if cur < u1:
            out.append((cur, u1, a, b))
    return out


# ----------------------------------------------------------------------------------------------- lights
def point(label, x, y, z, cd, radius, color=(255, 214, 160), shadows=False):
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    c.set_editor_property("intensity", cd)
    c.set_editor_property("attenuation_radius", radius)
    c.set_editor_property("light_color", unreal.Color(r=color[0], g=color[1], b=color[2], a=255))
    c.set_editor_property("cast_shadows", shadows)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    made.append(a)
    return a


def rect_down(label, x, y, z, size, cd, radius, shadows=False):
    a = ea.spawn_actor_from_class(unreal.RectLight, unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=-90.0, yaw=0.0))
    c = a.get_component_by_class(unreal.RectLightComponent)
    c.set_mobility(unreal.ComponentMobility.MOVABLE)
    c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    c.set_editor_property("intensity", cd)
    c.set_editor_property("source_width", size)
    c.set_editor_property("source_height", size)
    c.set_editor_property("attenuation_radius", radius)
    c.set_editor_property("use_temperature", True)
    c.set_editor_property("temperature", 4200.0)
    c.set_editor_property("cast_shadows", shadows)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    made.append(a)
    return a


def text_actor(label, text, x, y, z, yaw, size, color):
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", text)
    except Exception:  # noqa: BLE001
        c.set_text(text)
    c.set_editor_property("world_size", size)
    c.set_editor_property("text_render_color", color)
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log(f"text alignment not set: {e}")
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    made.append(a)
    return a


# ----------------------------------------------------------------------------------------------- one tower
def build_tower(name, mat):
    x0, x1, y0, y1 = CP.block(name)
    cx = (x0 + x1) / 2
    south_of_axis = y1 <= CP.AXIS[2]                  # the block lies south of the boulevard: street on its +y side
    if south_of_axis:
        yf, dv, out_yaw = y1 - FORECOURT, -1.0, 90.0
    else:
        yf, dv, out_yaw = y0 + FORECOURT, 1.0, -90.0
    tag = name.replace("-", "").lower()
    rng = random.Random(CP.seed(name))
    lo, hi = CP.HEIGHTS["enterable"]
    height = lo + rng.random() * (hi - lo)

    F1 = G + 8.0
    F2 = F1 + LOBBY
    nst = int((height - 8.0 - LOBBY) // STOREY)       # storeys above the lobby; the last slab is the roof
    levels = [F1, F2] + [F2 + STOREY * k for k in range(1, nst + 1)]
    FR = levels[-1]
    upper = levels[1:]                                # every slab: F2 .. FR (FR is the roof)
    log(f"{name}: facing {'north' if south_of_axis else 'south'} onto the axis, height {height:.0f}, "
        f"{nst + 1} storeys over the lobby, roof z {FR:.0f}, forecourt from y {yf - dv * FORECOURT:.0f}")

    pt = Part(tag, cx, yf, dv)
    B = pt.box

    # ---------------------------------------------------------------- forecourt
    B("plaza", mat["pavers"], -4000, 4000, -FORECOURT, 0, G + 2.0, G + 6.0)
    B("path", mat["granite"], -500, 500, -FORECOURT, 0, G + 2.0, G + 6.8)
    for s in (-1, 1):
        u0, u1 = (s * 900, s * 3700) if s > 0 else (-3700, -900)
        B("planter", mat["granite"], u0, u1, -2600, -1700, G + 2.0, G + 47.0)
        B("soil", mat["soil"], u0 + 12, u1 - 12, -2588, -1712, G + 40.0, G + 47.5)
        for i in range(11):
            u = u0 + 150 + i * (u1 - u0 - 300) / 10.0 + rng.uniform(-20, 20)
            v = -2150 + rng.uniform(-260, 260)
            r = rng.uniform(55, 95)
            pt.ell("shrub", mat["leaf"], u, v, G + 47.5 + r * 0.55, r, r * 0.9, r * 0.75)
    for i, u in enumerate((-3900, -2400, -1300, 1300, 2400, 3900)):                  # bollards with a warm band
        pt.cyl("bollard", mat["black"], u, -250, G + 6.0, G + 100.0, 11.0)
        pt.cyl("bollard_glow", mat["warm"], u, -250, G + 82.0, G + 88.0, 11.6, collide=False)

    # ---------------------------------------------------------------- lobby floor and the slabs
    B("lobbyfloor", mat["stone"], -HW, HW, 0, D, F1 - SLAB, F1)
    holes = [LIFT, STAIR]
    for z in upper:
        roof = z == FR
        for (a0, a1, b0, b1) in rect_minus(-HW + 5, HW - 5, 5, D - 5, holes):
            B("slab", mat["white"], a0, a1, b0, b1, z - SLAB, z - TOP_STONE)
            B("rooftop" if roof else "slabtop", mat["membrane"] if roof else mat["stone"], a0, a1, b0, b1, z - TOP_STONE, z)

    # ---------------------------------------------------------------- ceiling lights (emissive panels) + rect lights
    panel_uv = [(u, v) for u in (-1500, -750, 0, 750, 1500) for v in (500, 1250, 2000)]
    panel_uv += [(u, 3850) for u in (-1500, -750, 0, 750, 1500)]
    panel_uv += [(-1500, 2650), (-1500, 3350), (1500, 2650)]
    lit_floor = {z: (k == 0 or rng.random() > 0.3) for k, z in enumerate(upper)}   # some upper floors dark
    for k, z in enumerate(upper):
        if not lit_floor[z]:
            continue
        for u, v in panel_uv:
            B("ceilpanel" if k == 0 else "ceilpaneldim", mat["glow"] if k == 0 else mat["glow_dim"], u - 60, u + 60, v - 60, v + 60, z - SLAB - 3.0, z - SLAB, collide=False, shadow=False)
    # lobby: the soffit is the underside of the F2 slab, 725 cm up; panels there plus four rect lights
    for k, z in enumerate(upper[:-1]):
        if k == 0:
            for u, v in ((-1000, 1000), (1000, 1000), (-1000, 2000), (1000, 2000)):
                x, y = pt.wxy(u, v)
                rect_down(f"{tag}_lobby_rect{int(u)}_{int(v)}", x, y, z - SLAB - 6.0, 120.0, 900.0, 1600.0)
        elif k % 3 == 0 and lit_floor[z]:
            x, y = pt.wxy(0, 1250)
            rect_down(f"{tag}_floor{k + 1}_rect", x, y, z - SLAB - 6.0, 120.0, 90.0, 1400.0)

    # ---------------------------------------------------------------- curtain wall
    out_m, in_m = 10.0, 6.0

    def wall(side, a0, a1, z0, z1, key, m, out=out_m, inn=in_m, collide=True):
        """A box on a facade: a0..a1 along it, `out` proud of the glass line, `inn` behind it."""
        if side == "front":
            B(key, m, a0, a1, -out, inn, z0, z1, collide)
        elif side == "back":
            B(key, m, a0, a1, D - inn, D + out, z0, z1, collide)
        elif side == "left":
            B(key, m, -HW - out, -HW + inn, a0, a1, z0, z1, collide)
        else:
            B(key, m, HW - inn, HW + out, a0, a1, z0, z1, collide)

    def span(side):
        return (-HW, HW) if side in ("front", "back") else (0.0, D)

    sides = ("front", "back", "left", "right")
    blind_p = {z: rng.uniform(0.25, 0.55) for z in upper}          # coverage differs floor to floor
    for side in sides:
        a_lo, a_hi = span(side)
        nb = int((a_hi - a_lo) / BAY)
        # mullions: continuous, tower height; the doorway ones start at the transom
        for i in range(nb + 1):
            a = a_lo + i * BAY
            door_jamb = side == "front" and -400 < a < 400
            z_lo = F1 + 376.0 if door_jamb else F1
            wall(side, a - 4, a + 4, z_lo, FR + 110.0, "mullion", mat["black"], out=out_m, inn=in_m)
        # lobby panes (two tall, split at a transom), none in the doorway below the transom
        wall(side, a_lo, a_hi, F1 + 376.0, F1 + 384.0, "transom", mat["black"], out=12.0, inn=8.0)
        for i in range(nb):
            a0, a1 = a_lo + i * BAY + 4.5, a_lo + (i + 1) * BAY - 4.5
            door = side == "front" and i in DOOR_BAYS
            if not door:
                wall(side, a0, a1, F1 + 2.0, F1 + 376.0, "pane", mat["glass"], out=2.0, inn=2.0)
            wall(side, a0, a1, F1 + 384.0, F2 - SLAB, "pane", mat["glass"], out=2.0, inn=2.0)
        # upper storeys: spandrel band over each slab edge, floor-to-ceiling glass above it
        for k, z in enumerate(upper):
            if z == FR:
                wall(side, a_lo, a_hi, z - SLAB, z + 110.0, "parapet", mat["spandrel"], out=8.0, inn=14.0)
                wall(side, a_lo - 14, a_hi + 14, z + 110.0, z + 118.0, "coping", mat["metal"], out=18.0, inn=22.0)
                continue
            wall(side, a_lo, a_hi, z - SLAB, z + 60.0, "spandrel", mat["spandrel"], out=8.0, inn=8.0)
            for i in range(nb):
                a0, a1 = a_lo + i * BAY + 4.5, a_lo + (i + 1) * BAY - 4.5
                wall(side, a0, a1, z + 60.0, z + STOREY - SLAB, "pane", mat["glass"], out=2.0, inn=2.0)
                if rng.random() < blind_p[z]:                  # interior roller blind, light grey, varied drop
                    drop = rng.choice((70.0, 120.0, 180.0, 240.0, 285.0))
                    top = z + STOREY - SLAB - 4.0
                    wall(side, a0 + 3, a1 - 3, top - drop, top, "blind", mat["blind"], out=-18.0, inn=24.0, collide=False)
    for su in (-1, 1):                                    # corner posts
        for v0 in (0.0, D):
            u = su * HW
            B("corner", mat["sky_post"], u - 14, u + 14, v0 - 14, v0 + 14, F1, FR + 110.0)

    # ---------------------------------------------------------------- entrance: canopy, header, parked door leaves
    B("canopy", mat["white"], -800, 800, -450, 0, F1 + 392.0, F1 + 424.0)
    B("canopy_edge", mat["chrome"], -800, 800, -454, -450, F1 + 392.0, F1 + 424.0)
    B("canopy_glow", mat["warm"], -780, 780, -440, -420, F1 + 388.0, F1 + 392.0 - 0.5, collide=False, shadow=False)
    B("track", mat["black"], -820, 820, 14, 46, F1 + 352.0, F1 + 376.0)
    for s in (-1, 1):
        u0, u1 = (-800, -400) if s < 0 else (400, 800)
        B("leaf_glass", mat["glass"], u0 + 6, u1 - 6, 28, 31, F1 + 8.0, F1 + 348.0)
        for (a, b, c, d) in ((u0, u0 + 6, F1 + 4, F1 + 352), (u1 - 6, u1, F1 + 4, F1 + 352),
                             (u0, u1, F1 + 4, F1 + 12), (u0, u1, F1 + 344, F1 + 352)):
            B("leaf_frame", mat["chrome"], a, b, 26, 33, c, d)
    # threshold plate in the doorway (flush, walkable)
    B("threshold", mat["chrome"], -400, 400, -6, 12, F1 - 1.0, F1 + 0.5, collide=False)

    # ---------------------------------------------------------------- lift core
    u0, u1, v0, v1 = LIFT
    core_top = FR + 500.0
    B("liftwall", mat["core"], u0, u0 + WALL, v0 + WALL, v1, F1, core_top)
    B("liftwall", mat["core"], u1 - WALL, u1, v0 + WALL, v1, F1, core_top)
    B("liftwall", mat["core"], u0 + WALL, u1 - WALL, v1 - WALL, v1, F1, core_top)
    edges = [u0] + [e for c in LIFT_CX for e in (c - LIFT_DOOR_W / 2, c + LIFT_DOOR_W / 2)] + [u1]
    for i in range(0, len(edges), 2):                     # piers between the openings, whole height
        B("liftpier", mat["core"], edges[i], edges[i + 1], v0, v0 + WALL, F1, core_top)
    lift_levels = levels[:-1]
    for k, L in enumerate(lift_levels):
        nxt = levels[k + 1]
        for c in LIFT_CX:
            B("lifthead", mat["core"], c - LIFT_DOOR_W / 2, c + LIFT_DOOR_W / 2, v0, v0 + WALL, L + 230.0, nxt)
            B("liftdoor", mat["chrome"], c - LIFT_DOOR_W / 2, c - 1.0, v0 + 6, v0 + 12, L, L + 228.0)
            B("liftdoor", mat["chrome"], c + 1.0, c + LIFT_DOOR_W / 2, v0 + 6, v0 + 12, L, L + 228.0)
            B("liftframe", mat["chrome"], c - LIFT_DOOR_W / 2 - 6, c - LIFT_DOOR_W / 2, v0 - 1, v0 + 3, L, L + 232.0)
            B("liftframe", mat["chrome"], c + LIFT_DOOR_W / 2, c + LIFT_DOOR_W / 2 + 6, v0 - 1, v0 + 3, L, L + 232.0)
            B("liftframe", mat["chrome"], c - LIFT_DOOR_W / 2 - 6, c + LIFT_DOOR_W / 2 + 6, v0 - 1, v0 + 3, L + 228.0, L + 234.0)
            B("liftind", mat["warm"], c - 14, c + 14, v0 - 1.5, v0, L + 244.0, L + 250.0, collide=False, shadow=False)
        for c in (-400.0, 0.0, 400.0):
            B("callplate", mat["chrome"], c - 4, c + 4, v0 - 1.5, v0, L + 100.0, L + 116.0, collide=False)
            B("calldot", mat["warm"], c - 1.5, c + 1.5, v0 - 2.0, v0 - 1.5, L + 106.0, L + 110.0, collide=False, shadow=False)
    # the roof level of the lift front: solid wall above the last header, then the cap
    B("liftpier", mat["core"], u0, u1, v0, v0 + WALL, FR, core_top)
    B("liftcap", mat["metal"], u0 - 40, u1 + 40, v0 - 40, v1 + 40, core_top, core_top + 30.0)
    # lobby: granite cladding on the lift-core face (a band over the doors, wings either side)
    cv0, cv1 = v0 - 26.0, v0 - 1.0
    B("lobbyclad", mat["granite"], u0, u1, cv0, cv1, F1 + 236.0, F2 - SLAB)
    B("lobbyclad", mat["granite"], -1500, u0, cv0, v0 + WALL, F1, F2 - SLAB)
    B("lobbyclad", mat["granite"], u0, u0 + 14, cv0, cv1, F1, F1 + 236.0)
    B("lobbyclad", mat["granite"], u1 - 14, u1, cv0, cv1, F1, F1 + 236.0)
    B("lobbycladtrim", mat["warm"], -1500, u0, cv0 - 2, cv0, F1 + 300.0, F1 + 306.0, collide=False, shadow=False)
    # reception desk block (a stone plinth with a pale top and a warm base glow) facing the door
    B("deskbody", mat["granite"], -450, 450, 1300, 1700, F1, F1 + 108.0)
    B("desktop", mat["white"], -462, 462, 1290, 1710, F1 + 108.0, F1 + 114.0)
    B("deskglow", mat["warm"], -440, 440, 1288, 1291, F1 + 6.0, F1 + 12.0, collide=False, shadow=False)
    # a second AVAILABLE plaque on the wing wall, readable from the doorway
    B("plaque_panel", mat["plaque"], -1360, -1040, cv0 - 1.5, cv0, F1 + 150.0, F1 + 250.0, collide=False, shadow=False)
    ix, iy = pt.wxy(-1200.0, cv0 - 3.0)
    text_actor(f"{tag}_lobby_available", "AVAILABLE", ix, iy, F1 + 215.0, out_yaw, 16.0, unreal.Color(r=18, g=18, b=20, a=255))
    text_actor(f"{tag}_lobby_sub", "OFFICES TO LET", ix, iy, F1 + 175.0, out_yaw, 7.0, unreal.Color(r=40, g=40, b=44, a=255))
    # the desk and the wing plaque get their own light so they read from the doorway
    dx, dy = pt.wxy(0.0, 1500.0)
    point(f"{tag}_desk_light", dx, dy, F1 + 330.0, 120.0, 1000.0, color=(255, 226, 190), shadows=True)
    wx2, wy2 = pt.wxy(-1200.0, cv0 - 150.0)
    point(f"{tag}_wing_light", wx2, wy2, F1 + 230.0, 40.0, 500.0)
    # warm cove at the foot of the lobby face of the core
    B("liftcove", mat["warm"], u0 + 30, u1 - 30, v0 - 3, v0, F1 + 4.0, F1 + 10.0, collide=False, shadow=False)

    # ---------------------------------------------------------------- stair core
    s0, s1, t0, t1 = STAIR
    head_top = FR + 330.0
    B("stairwall", mat["core"], s0, s0 + WALL, t0 + WALL, t1, F1, head_top)
    B("stairwall", mat["core"], s1 - WALL, s1, t0 + WALL, t1, F1, head_top)
    B("stairwall", mat["core"], s0 + WALL, s1 - WALL, t1 - WALL, t1, F1, head_top)
    B("stairpier", mat["core"], s0, STAIR_DOOR[0], t0, t0 + WALL, F1, head_top)
    B("stairpier", mat["core"], STAIR_DOOR[1], s1, t0, t0 + WALL, F1, head_top)
    B("stairhead", mat["core"], STAIR_DOOR[0], STAIR_DOOR[1], t0, t0 + WALL, F1 + 220.0, F2)
    for L in levels[1:]:
        B("stairhead", mat["core"], STAIR_DOOR[0], STAIR_DOOR[1], t0, t0 + WALL, L + 220.0, L + STOREY if L != FR else head_top)
    for L in levels:
        B("stairframe", mat["black"], STAIR_DOOR[0] - 4, STAIR_DOOR[0], t0 - 1, t0 + 3, L, L + 224.0)
        B("stairframe", mat["black"], STAIR_DOOR[1], STAIR_DOOR[1] + 4, t0 - 1, t0 + 3, L, L + 224.0)
        B("stairframe", mat["black"], STAIR_DOOR[0] - 4, STAIR_DOOR[1] + 4, t0 - 1, t0 + 3, L + 220.0, L + 226.0)
        B("exitsign", mat["green"], 1425, 1475, t0 - 3.0, t0 - 1.0, L + 236.0, L + 250.0, collide=False, shadow=False)
    B("stairrooftop", mat["metal"], s0 - 30, s1 + 30, t0 - 30, t1 + 30, head_top, head_top + 25.0)
    # flights: two per storey. base levels: every 380 from the lobby floor up to the roof
    bases = [F1 + STOREY * k for k in range(0, int(round((FR - F1) / STOREY)) + 1)]
    riser = (STOREY / 2.0) / 11.0
    for k, Lb in enumerate(bases):
        B("stairpad", mat["stone"], s0 + WALL, s1 - WALL, t0 + WALL, 3180.0, Lb - 16.0, Lb)
        if Lb == bases[-1]:
            continue
        for i in range(10):                                # flight A rises toward the back
            top = Lb + riser * (i + 1)
            B("tread", mat["stone"], 1030, 1330, 3180.0 + 28.0 * i, 3180.0 + 28.0 * (i + 1), top - 22.0, top)
        B("midland", mat["stone"], s0 + WALL, s1 - WALL, 3460.0, t1 - WALL, Lb + STOREY / 2 - 22.0, Lb + STOREY / 2)
        for j in range(10):                                # flight B comes back toward the front
            top = Lb + STOREY / 2 + riser * (j + 1)
            B("tread", mat["stone"], 1570, 1870, 3460.0 - 28.0 * (j + 1), 3460.0 - 28.0 * j, top - 22.0, top)
        B("stairlight", mat["glow"], 1420, 1480, t1 - WALL - 3, t1 - WALL, Lb + 250.0, Lb + 290.0, collide=False, shadow=False)

    # ---------------------------------------------------------------- roof plant
    for u, v, w, d, h in ((-1500, 600, 500, 300, 160), (-600, 600, 500, 300, 160), (400, 600, 500, 300, 160),
                          (1400, 700, 400, 400, 130), (-1500, 1700, 300, 600, 120)):
        B("plant", mat["metal"], u - w / 2, u + w / 2, v - d / 2, v + d / 2, FR, FR + h)
        B("plantgrille", mat["grille"], u - w / 2 + 20, u + w / 2 - 20, v - d / 2 + 20, v + d / 2 - 20, FR + h, FR + h + 3.0)
    B("roofrail", mat["black"], u0 - 40, u1 + 40, v0 - 40, v1 + 40, core_top + 30.0, core_top + 120.0)
    pt.cyl("mast", mat["metal"], 0.0, 3000.0, core_top + 30.0, core_top + 330.0, 8.0)
    pt.ell("aviation", mat["red"], 0.0, 3000.0, core_top + 340.0, 14, 14, 14)

    # ---------------------------------------------------------------- plaque (lit AVAILABLE) on a black stele
    B("stele", mat["black"], -720, -580, -120, -70, F1 + 2.0, F1 + 150.0)
    B("stele_cap", mat["chrome"], -724, -576, -124, -66, F1 + 150.0, F1 + 154.0)
    B("plaque_panel", mat["plaque"], -705, -595, -121.5, -120.0, F1 + 60.0, F1 + 138.0, collide=False, shadow=False)
    px, py = pt.wxy(-650.0, -123.0)
    text_actor(f"{tag}_plaque_available", "AVAILABLE", px, py, F1 + 112.0, out_yaw, 11.0, unreal.Color(r=18, g=18, b=20, a=255))
    text_actor(f"{tag}_plaque_sub", "OFFICES TO LET", px, py, F1 + 82.0, out_yaw, 5.0, unreal.Color(r=40, g=40, b=44, a=255))
    ox, oy = pt.wxy(-650.0, -170.0)
    point(f"{tag}_plaque_glow", ox, oy, F1 + 110.0, 6.0, 260.0)
    for u in (-1000.0, 1000.0):                           # soft wash on the forecourt and doors at dusk
        wx, wy = pt.wxy(u, -250.0)
        point(f"{tag}_door_wash{int(u)}", wx, wy, F1 + 330.0, 25.0, 900.0)

    kinds, n = pt.flush()
    log(f"{name}: {kinds} instanced actors, {n} instances")
    return kinds, n


# ----------------------------------------------------------------------------------------------- run
def run():
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"cleared {len(gone)} {P} actors")
    plan = {b: CP.ZONE.get(b) for b in ("B-N1", "B-S1")}
    if any(v != "enterable" for v in plan.values()):
        raise RuntimeError(f"city_plan zones changed: {plan}")
    mat = materials()
    tot_k = tot_n = 0
    for b in ("B-N1", "B-S1"):
        k, n = build_tower(b, mat)
        tot_k += k
        tot_n += n
    log(f"made {len(made)} actors ({tot_k} instanced, {tot_n} instances) in {FOLDER}")


try:
    run()
except Exception as e:   # noqa: BLE001
    import traceback
    log(f"FAILED: {e}\n{traceback.format_exc()}")
try:
    with open(os.path.splitext(__file__)[0] + ".txt", "w") as f:
        f.write("\n".join(LOG))
except Exception:  # noqa: BLE001
    pass
unreal.log("MCPENTERABLE " + " | ".join(LOG)[-1500:])
