"""beach_east_pad: job 320 of the office swarm. Beach clubs (add-only) on the east pad's
shore round the Neon District (label prefix bchex_, folder City/Beaches/EastPad).

SWARM.md job 320, word for word: "Beach clubs (add-only) on the east pad's shore round the
Neon District: sand beaches, beachside pools with swim-up bars, cabanas, gazebos, daybeds,
fire pits, boardwalk bars."
Ryan (Dec 13, beaches, word for word): "Get some nice beaches with all kinds of nice beach side
pools with bars in the pools and seating area's and gazebos and cabanas and that nice shit on
the beaches."
Ryan (Dec 13, utopia rule, word for word): "We need to remember this needs to be utopia. Tons of
places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!). Dubai + Vegas +
Miami + bougie Chicago + Rodeo drive + Hawaii paradise ... all loaded with places to hang out and
enjoy the ambiance of that place while talking to others. This is a virtual world!"

What it builds: 3 to 6 linear beach clubs on the east pad's west and east waterfront walks
(bay_slab_e, x 24000..40000, y -10000..12000, slab top about -3740): each a sand beach strip
(dry sand sloping to a darker wet-sand band at the water edge, edged with beams) with daybeds,
umbrellas, side tables, palms and a glass wind screen, backed by a boardwalk garden with a
beachside pool (stone rim, water, swim-up counter with stools in the water, back bar with lit
bottles), a curtained cabana with a daybed, a gazebo, a fire pit with benches, string lights, a
lit invented-name sign and warm lights. Names: WESTLIGHT COVE, PALM CURRENT, CORAL DRIFT,
GLOWTIDE BEACH, SUNSET NEON, TEAL TIDE (neon teal/pink + Miami/Hawaii look).

Where (runtime-checked, nothing guessed): the waterfront walks from bayx_east_blocks.json
(west x 24038..24600, east x 39400..39961), never in the canal corridor (club footprints stay
|y| 2750 or more), never on streets, crossings or junctions, never in job 69's globe plaza
circle, never outside the pad's inner edge (so never over open water). Club slots sit in the
lamp gaps on both walks (read from the blocks file, never copied); every box is checked first
with city_clear.Clearance(own_prefix="bchex_", allow_water=True) and claimed after; blocked
slots are skipped and logged. A partial slot (sand strip or pool garden alone) is built only
where its own box is clear.

Rules kept: additions only (destroys only its own bchex_* actors first; hides, moves or
re-materials nothing); every spot clearance-checked; ground from clear.ground(); instanced
parts (one actor per part+material); no light actor casts shadows (at most 12); no people, no
real brands, invented names only; new materials only in /Game/City/Beaches/EastPad.

Run in the live editor (PC session only, after jobs 42, 43, 44, 228):
    py "Scripts/beach_east_pad.py"
Log: beach_east_pad.txt next to this script. Safe to re-run (destroys only bchex_* first).
"""

import json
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

P = "bchex_"
FOLDER = "City/Beaches/EastPad"
ASSETS = "/Game/City/Beaches/EastPad"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"
PALM = "/Game/Exterior/Props/SM_ext_palm"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"
TEXT_NEON = "/Game/City/Storefronts/M_SF_TextNeon"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"
BLOCKS_JSON = os.path.join(HERE, "bayx_east_blocks.json")

BLACK = "/Game/City/StreetLife/M_Lifex_Black"
STEEL = "/Game/City/StreetLife/M_Lifex_BrushedSteel"
PLANTER = "/Game/City/StreetLife/M_Lifex_PlanterStone"
BULB = "/Game/City/StreetLife/M_Lifex_BulbWarm"
GLASS = "/Game/City/Storefronts/M_SF_Glass"
SAND = "/Game/Bay/M_Bay_Sand"
WATER = "/Game/Bay/M_Bay_Water"
STONE = "/Game/Bay/MI_Bay_StoneWhite"
DECKM = "/Game/Bay/MI_Bay_Boardwalk"

L = []
CNT = {}


def log(msg):
    L.append(str(msg))
    print(str(msg))


def count(key, n=1):
    CNT[key] = CNT.get(key, 0) + n


def tf(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=1.0, sz=1.0):
    return unreal.Transform(unreal.Vector(float(x), float(y), float(z)),
                            unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)),
                            unreal.Vector(float(sx), float(sy), float(sz)))


def loc_xy(x, y, yaw, lx, ly):
    r = math.radians(yaw)
    return x + math.cos(r) * lx - math.sin(r) * ly, y + math.sin(r) * lx + math.cos(r) * ly


_sds = [None]


def ism_actor(label, sm, mats, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent)."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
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
    for i, m_ in enumerate(mats):
        if m_ is not None:
            comp.set_material(i, m_)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for _m in comp.get_materials():
        if _m is not None:
            mel.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


class Batch:
    """Queues instances by (material key, mesh, shadow); each queue becomes one ISM actor."""

    def __init__(self):
        self.q = {}

    def add(self, mk, mesh, t, shadow=True):
        self.q.setdefault((mk, mesh, shadow), []).append(t)

    def box(self, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        if sx < 0.1 or sy < 0.1 or sz < 0.1:
            return
        self.add(mk, CUBE, tf(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0), shadow)

    def obox(self, mk, x, y, z, yaw, lx, ly, lz, shadow=True, pitch=0.0):
        if lx < 0.1 or ly < 0.1 or lz < 0.1:
            return
        self.add(mk, CUBE, tf(x, y, z, yaw, pitch, 0.0, lx / 100.0, ly / 100.0, lz / 100.0), shadow)

    def cyl(self, mk, x, y, z0, z1, r, shadow=True):
        h = abs(z1 - z0)
        if h < 0.1 or r < 0.05:
            return
        self.add(mk, CYL, tf(x, y, (z0 + z1) / 2.0, 0.0, 0.0, 0.0, r / 50.0, r / 50.0, h / 100.0), shadow)

    def sph(self, mk, x, y, z, rx, ry, rz, yaw=0.0, shadow=True):
        self.add(mk, SPHERE, tf(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0), shadow)

    def cone(self, mk, x, y, z, r, h, yaw=0.0, shadow=True):
        if h < 0.1 or r < 0.05:
            return
        self.add(mk, CONE, tf(x, y, z, yaw, 0.0, 0.0, r / 50.0, r / 50.0, h / 100.0), shadow)

    def mesh(self, mk, path, x, y, z, yaw=0.0, s=1.0, sz=None, shadow=True):
        self.add(mk, path, tf(x, y, z, yaw, 0.0, 0.0, s, s, s if sz is None else sz), shadow)

    def flush(self):
        n = 0
        for (mk, mesh, shadow), ts in sorted(self.q.items(), key=lambda kv: (str(kv[0][0]), kv[0][1], kv[0][2])):
            short = mesh.split("/")[-1].replace("SM_", "")
            ism_actor(f"{mk or 'own'}_{short}" + ("" if shadow else "_ns"), mesh,
                      [M[mk]] if mk else [], ts, shadow)
            n += len(ts)
        log(f"instanced {n} pieces in {len(self.q)} actors")
        count("instances", n)
        self.q = {}


B = Batch()
M = {}

NEW_MATS = {
    "sandwet": ("M_Bchex_SandWet", (0.23, 0.18, 0.12), 0.55, 0.0, None),
    "fabric_t": ("M_Bchex_FabricTeal", (0.05, 0.30, 0.32), 0.90, 0.0, None),
    "fabric_c": ("M_Bchex_FabricCoral", (0.55, 0.16, 0.12), 0.90, 0.0, None),
    "fabric_w": ("M_Bchex_FabricWhite", (0.82, 0.81, 0.77), 0.92, 0.0, None),
    "neon_t": ("M_Bchex_NeonTeal", (0.0, 0.95, 0.85), 0.4, 0.0, 9.0),
    "neon_p": ("M_Bchex_NeonPink", (1.0, 0.10, 0.55), 0.4, 0.0, 9.0),
    "lamp": ("M_Bchex_Lamp", (1.0, 0.80, 0.58), 0.4, 0.0, 6.0),
    "fire": ("M_Bchex_Fire", (1.0, 0.45, 0.10), 0.5, 0.0, 5.0),
    "bottle_g": ("M_Bchex_BottleGreen", (0.08, 0.38, 0.14), 0.15, 0.0, 0.9),
    "bottle_a": ("M_Bchex_BottleAmber", (0.85, 0.45, 0.10), 0.15, 0.0, 0.9),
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
    except Exception as e:  # noqa: BLE001
        log(f"  note: {name}: used_with_instanced_static_meshes not set ({e})")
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


def load_materials():
    for key, path in (("black", BLACK), ("steel", STEEL), ("planter", PLANTER), ("bulb", BULB),
                      ("glass", GLASS), ("sand", SAND), ("water", WATER), ("stone", STONE),
                      ("deck", DECKM)):
        a = unreal.load_asset(path)
        if a is None:
            raise RuntimeError(f"missing existing material (all should be on main): {path}")
        M[key] = a
    for key, (name, rgb, rough, metal, emit) in NEW_MATS.items():
        M[key] = make_mat(name, rgb, rough, metal, emit)
    log(f"materials: {len(M)} ready")


def point_light(label, x, y, z, cd, radius, color=(255, 190, 130)):
    lamp = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = lamp.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(cd))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=color[0], g=color[1], b=color[2], a=255))
    c.set_editor_property("cast_shadows", False)
    lamp.set_actor_label(P + label)
    lamp.set_folder_path(FOLDER + "/Lights")
    count("lights")
    return lamp


_TEXT = [None]


def text_at(label, text, x, y, z, yaw, size, color=(180, 255, 245)):
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", text)
    except Exception:  # noqa: BLE001
        c.set_text(text)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color", unreal.Color(r=color[0], g=color[1], b=color[2], a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VertTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log(f"  text alignment not set for {label} ({e})")
    if _TEXT[0] is None:
        _TEXT[0] = unreal.load_asset(TEXT_NEON) or unreal.load_asset(TEXT_MAT)
        if _TEXT[0] is None:
            log("  text materials missing: signs use the default text material")
    if _TEXT[0] is not None:
        c.set_editor_property("text_material", _TEXT[0])
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    count("signs")
    return a


# ------------------------------------------------------------------ piece builders
# Local frame: lx toward the water, ly along the shore, lz up from the traced deck top.

def sand_strip(cx, cy, z, yaw, lx0, lx1, ly0, ly1):
    """Sand beach: dry sand with a darker wet band at the water (+lx) edge, beamed all round."""
    wet = 60.0
    B.obox("sand", M["sand"], *loc_xy(cx, cy, yaw, (lx0 + lx1 - wet) / 2.0, (ly0 + ly1) / 2.0),
           z + 3.0, yaw, lx1 - lx0 - wet, ly1 - ly0, 6.0, shadow=False)
    B.obox("sand_wet", M["sandwet"], *loc_xy(cx, cy, yaw, lx1 - wet / 2.0, (ly0 + ly1) / 2.0),
           z + 2.5, yaw, wet, ly1 - ly0, 5.0, shadow=False)
    for lx in (lx0, lx1):
        wx, wy = loc_xy(cx, cy, yaw, lx, (ly0 + ly1) / 2.0)
        B.obox("sand_beam", M["deck"], wx, wy, z + 4.0, yaw, 10.0, ly1 - ly0 + 20.0, 8.0)
    for ly in (ly0, ly1):
        wx, wy = loc_xy(cx, cy, yaw, (lx0 + lx1) / 2.0, ly)
        B.obox("sand_beam", M["deck"], wx, wy, z + 4.0, yaw, lx1 - lx0 + 20.0, 10.0, 8.0)
    count("sand_strips")


def deck_patch(cx, cy, z, yaw, lx0, lx1, ly0, ly1, skip=None):
    """Boardwalk deck slab (top z+8) with edge beams; skip is (lx0,lx1,ly0,ly1) left open (the pool)."""
    parts = [(lx0, lx1, ly0, ly1)]
    if skip is not None:
        sx0, sx1, sy0, sy1 = skip
        parts = [(lx0, sx0, ly0, ly1), (sx1, lx1, ly0, ly1),
                 (sx0, sx1, ly0, sy0), (sx0, sx1, sy1, ly1)]
    for ax0, ax1, ay0, ay1 in parts:
        if ax1 - ax0 < 5.0 or ay1 - ay0 < 5.0:
            continue
        wx, wy = loc_xy(cx, cy, yaw, (ax0 + ax1) / 2.0, (ay0 + ay1) / 2.0)
        B.obox("deck", M["deck"], wx, wy, z + 4.0, yaw, ax1 - ax0, ay1 - ay0, 8.0)
    for lx in (lx0, lx1):
        wx, wy = loc_xy(cx, cy, yaw, lx, (ly0 + ly1) / 2.0)
        B.obox("deck_beam", M["black"], wx, wy, z + 5.0, yaw, 8.0, ly1 - ly0 + 16.0, 10.0)
    count("decks")


def pool_unit(cx, cy, z, yaw, lx, ly, length, width):
    """Beachside pool: stone rim, water 18 cm under the rim top, basin floor, entry steps."""
    wx, wy = loc_xy(cx, cy, yaw, lx, ly)
    rim, top, wt = 20.0, 60.0, 42.0
    for ox, oy, llx, lly in ((0.0, length / 2.0 + rim / 2.0, width + 2 * rim, rim),
                             (0.0, -length / 2.0 - rim / 2.0, width + 2 * rim, rim),
                             (width / 2.0 + rim / 2.0, 0.0, rim, length),
                             (-width / 2.0 - rim / 2.0, 0.0, rim, length)):
        px, py = loc_xy(wx, wy, yaw, ox, oy)
        B.obox("pool_rim", M["stone"], px, py, z + top / 2.0, yaw, llx, lly, top)
    B.obox("pool_water", M["water"], wx, wy, z + wt - 2.0, yaw, width, length, 4.0, shadow=False)
    B.obox("pool_floor", M["stone"], wx, wy, z + 4.0, yaw, width, length, 8.0, shadow=False)
    for i in range(3):  # entry steps at the water-side end, every top below the water top
        top = 20.0 + i * 10.0
        sx, sy = loc_xy(wx, wy, yaw, width / 2.0 - 30.0 - i * 45.0, length / 2.0 - 60.0)
        B.obox("pool_step", M["stone"], sx, sy, z + top - 4.0, yaw, 40.0, 100.0, 8.0,
               shadow=False)
    count("pools")


def swim_bar(cx, cy, z, yaw, lx, ly, length):
    """Swim-up bar: counter on the pool's inland rim, stools standing in the water, back bar + bottles."""
    wx, wy = loc_xy(cx, cy, yaw, lx, ly)
    B.obox("swim_counter", M["black"], wx, wy, z + 80.0, yaw, 60.0, length, 100.0)
    B.obox("swim_top", M["stone"], wx, wy, z + 132.0, yaw, 80.0, length + 16.0, 4.0)
    B.obox("swim_led", M["lamp"], *loc_xy(wx, wy, yaw, 34.0, 0.0),
           z + 70.0, yaw, 3.0, length, 3.0, shadow=False)
    bx, by = loc_xy(wx, wy, yaw, -52.0, 0.0)
    B.obox("swim_backbar", M["black"], bx, by, z + 110.0, yaw, 12.0, length - 40.0, 220.0)
    for i, sz in enumerate((70.0, 140.0, 210.0)):
        sx, sy = loc_xy(wx, wy, yaw, -34.0, 0.0)
        B.obox("swim_shelf", M["steel"], sx, sy, z + sz, yaw, 36.0, length - 40.0, 3.0)
        for k in range(max(2, int(length / 90.0))):
            oy = -length / 2.0 + 40.0 + k * 90.0
            px, py = loc_xy(sx, sy, yaw, 0.0, oy)
            B.cyl("swim_bottle", M["bottle_g"] if (k + i) % 2 == 0 else M["bottle_a"],
                  px, py, z + sz + 1.5, z + sz + 26.0, 7.0, shadow=False)
    for k in range(max(2, int(length / 150.0))):  # stools in the water, seats above the surface
        oy = -length / 2.0 + 90.0 + k * 150.0
        px, py = loc_xy(wx, wy, yaw, 75.0, oy)
        B.cyl("swim_stool_leg", M["steel"], px, py, z + 8.0, z + 40.0, 4.0, shadow=False)
        B.cyl("swim_stool", M["fabric_t"], px, py, z + 40.0, z + 52.0, 24.0, shadow=False)
    count("swim_bars")


def daybed(cx, cy, z, yaw, lx, ly, fabric, pillow):
    wx, wy = loc_xy(cx, cy, yaw, lx, ly)
    B.obox("bed_base", M["black"], wx, wy, z + 18.0, yaw, 110.0, 210.0, 36.0)
    B.obox("bed_mattress", M[fabric], wx, wy, z + 45.0, yaw, 100.0, 200.0, 14.0)
    px, py = loc_xy(wx, wy, yaw, -30.0, 0.0)
    B.obox("bed_pillow", M[pillow], px, py, z + 55.0, yaw, 36.0, 70.0, 12.0, shadow=False)
    tx, ty = loc_xy(wx, wy, yaw, 0.0, 135.0)
    B.cyl("bed_table_leg", M["steel"], tx, ty, z + 0.0, z + 45.0, 3.0)
    B.cyl("bed_table", M["stone"], tx, ty, z + 45.0, z + 48.0, 28.0)
    count("daybeds")


def umbrella(cx, cy, z, yaw, lx, ly, fabric):
    wx, wy = loc_xy(cx, cy, yaw, lx, ly)
    B.cyl("umb_pole", M["steel"], wx, wy, z + 0.0, z + 230.0, 3.0)
    B.cone("umb_canopy", M[fabric], wx, wy, z + 185.0, 130.0, 45.0)
    B.sph("umb_finial", M["steel"], wx, wy, z + 238.0, 5.0, 5.0, 6.0, shadow=False)
    count("umbrellas")


def cabana(cx, cy, z, yaw, lx, ly, roof, curtain, fabric, pillow):
    wx, wy = loc_xy(cx, cy, yaw, lx, ly)
    for ox in (-120.0, 120.0):
        for oy in (-150.0, 150.0):
            px, py = loc_xy(wx, wy, yaw, ox, oy)
            B.obox("cab_post", M["fabric_w"], px, py, z + 128.0, yaw, 12.0, 12.0, 256.0)
    B.obox("cab_roof", M[roof], wx, wy, z + 260.0, yaw, 300.0, 360.0, 10.0)
    B.obox("cab_trim", M["lamp"], wx, wy, z + 258.0, yaw, 302.0, 362.0, 2.0, shadow=False)
    bx, by = loc_xy(wx, wy, yaw, -120.0, 0.0)
    B.obox("cab_back_curtain", M[curtain], bx, by, z + 128.0, yaw, 4.0, 300.0, 220.0, shadow=False)
    for oy in (-150.0, 150.0):
        px, py = loc_xy(wx, wy, yaw, 0.0, oy)
        B.obox("cab_side_curtain", M[curtain], px, py, z + 128.0, yaw, 240.0, 4.0, 220.0, shadow=False)
    dx, dy = loc_xy(wx, wy, yaw, 10.0, 0.0)
    daybed(dx, dy, z, yaw, 0.0, 0.0, fabric, pillow)
    count("cabanas")


def gazebo(cx, cy, z, yaw, lx, ly, neon):
    wx, wy = loc_xy(cx, cy, yaw, lx, ly)
    for k in range(6):
        a = math.radians(k * 60.0)
        px, py = wx + 130.0 * math.cos(a), wy + 130.0 * math.sin(a)
        B.obox("gaz_post", M["fabric_w"], px, py, z + 125.0, yaw + math.degrees(a), 12.0, 12.0, 250.0)
    B.cone("gaz_roof", M["fabric_w"], wx, wy, z + 250.0, 200.0, 90.0)
    B.cone("gaz_trim", M[neon], wx, wy, z + 250.0, 202.0, 8.0, shadow=False)
    B.cyl("gaz_table", M["stone"], wx, wy, z + 0.0, z + 70.0, 45.0)
    B.cyl("gaz_bench", M["deck"], wx, wy, z + 20.0, z + 45.0, 90.0)
    B.sph("gaz_lamp", M["lamp"], wx, wy, z + 235.0, 10.0, 10.0, 12.0, shadow=False)
    count("gazebos")


def firepit(cx, cy, z, yaw, lx, ly):
    wx, wy = loc_xy(cx, cy, yaw, lx, ly)
    B.cyl("fire_bowl", M["black"], wx, wy, z + 0.0, z + 45.0, 55.0)
    B.cyl("fire_coals", M["fire"], wx, wy, z + 38.0, z + 48.0, 45.0, shadow=False)
    B.sph("fire_flame", M["fire"], wx, wy, z + 70.0, 16.0, 16.0, 26.0, shadow=False)
    for k in range(4):
        a = math.radians(45.0 + k * 90.0)
        B.obox("fire_bench", M["deck"], wx + 120.0 * math.cos(a), wy + 120.0 * math.sin(a),
               z + 18.0, math.degrees(a) + 90.0, 90.0, 40.0, 36.0)
    count("firepits")


def string_posts(cx, cy, z, yaw, lx0, lx1, ly0, ly1, h=300.0):
    corners = [(lx0, ly0), (lx1, ly0), (lx1, ly1), (lx0, ly1)]
    tops = []
    for lx, ly in corners:
        wx, wy = loc_xy(cx, cy, yaw, lx, ly)
        B.obox("string_pole", M["black"], wx, wy, z + h / 2.0, yaw, 8.0, 8.0, h)
        tops.append((wx, wy, z + h))
    for i in range(4):
        ax, ay, az = tops[i]
        bx, by, bz = tops[(i + 1) % 4]
        prev = None
        for s in range(9):
            t = s / 8.0
            sag = 26.0 * math.sin(math.pi * t)
            wx, wy, wz = ax + (bx - ax) * t, ay + (by - ay) * t, az - sag
            B.sph("string_bulb", M["bulb"], wx, wy, wz - 6.0, 5.0, 5.0, 5.0, shadow=False)
            if prev is not None:
                mx, my, mz = (prev[0] + wx) / 2, (prev[1] + wy) / 2, (prev[2] + wz) / 2
                B.obox("string_wire", M["black"], mx, my, mz,
                       math.degrees(math.atan2(wy - prev[1], wx - prev[0])),
                       math.dist(prev, (wx, wy, wz)), 1.2, 1.2, shadow=False)
            prev = (wx, wy, wz)
    count("string_runs", 4)


def planter_palm(cx, cy, z, yaw, lx, ly):
    wx, wy = loc_xy(cx, cy, yaw, lx, ly)
    B.obox("planter", M["planter"], wx, wy, z + 22.0, yaw, 120.0, 120.0, 44.0)
    B.obox("planter_soil", M["black"], wx, wy, z + 44.5, yaw, 108.0, 108.0, 3.0, shadow=False)
    B.mesh("", PALM, wx, wy, z + 46.0, yaw=yaw + 20.0, s=0.9)  # asset keeps its own materials
    count("palms")


def glass_screen(cx, cy, z, yaw, lx, ly0, ly1):
    for ly in range(int(ly0), int(ly1) + 1, 200):
        wx, wy = loc_xy(cx, cy, yaw, lx, float(ly))
        B.obox("screen_post", M["steel"], wx, wy, z + 53.0, yaw, 6.0, 6.0, 106.0)
    wx, wy = loc_xy(cx, cy, yaw, lx, (ly0 + ly1) / 2.0)
    B.obox("screen", M["glass"], wx, wy, z + 53.0, yaw, 2.0, ly1 - ly0, 106.0, shadow=False)
    B.obox("screen_cap", M["steel"], wx, wy, z + 108.0, yaw, 6.0, ly1 - ly0, 5.0)
    count("screens")


def sign_unit(cx, cy, z, yaw, lx, ly, text, neon, blen=420.0):
    wx, wy = loc_xy(cx, cy, yaw, lx, ly)
    poff = blen / 2.0 - 80.0
    for s in (-1.0, 1.0):
        px, py = loc_xy(wx, wy, yaw, 0.0, s * poff)
        B.obox("sign_post", M["black"], px, py, z + 122.0, yaw, 10.0, 10.0, 244.0)
    B.obox("sign_blade", M["black"], wx, wy, z + 200.0, yaw, 8.0, blen, 90.0)
    B.obox("sign_neon", M[neon], wx, wy, z + 153.5, yaw, 10.0, blen, 3.0, shadow=False)
    fx, fy = loc_xy(wx, wy, yaw, 6.0, 0.0)
    kx, ky = loc_xy(wx, wy, yaw, -6.0, 0.0)
    tsize = min(55.0, 620.0 / max(1, len(text)))
    text_at("sign_" + text.lower().replace(" ", "_"), text, fx, fy, z + 200.0, yaw, tsize)
    text_at("sign_" + text.lower().replace(" ", "_") + "_r", text, kx, ky, z + 200.0, yaw + 180.0,
            tsize)
    count("sign_units")


def lantern(cx, cy, z, yaw, lx, ly):
    """A warm lantern on a slim post (no string span needed)."""
    wx, wy = loc_xy(cx, cy, yaw, lx, ly)
    B.obox("lant_base", M["black"], wx, wy, z + 4.0, yaw, 20.0, 20.0, 8.0)
    B.cyl("lant_post", M["black"], wx, wy, z + 8.0, z + 170.0, 3.0)
    B.sph("lant_glow", M["lamp"], wx, wy, z + 182.0, 12.0, 12.0, 14.0, shadow=False)
    count("lanterns")


def lifeguard(cx, cy, z, yaw, lx, ly):
    wx, wy = loc_xy(cx, cy, yaw, lx, ly)
    for ox in (-55.0, 55.0):
        for oy in (-55.0, 55.0):
            px, py = loc_xy(wx, wy, yaw, ox, oy)
            B.obox("guard_leg", M["fabric_w"], px, py, z + 95.0, yaw, 10.0, 10.0, 190.0)
    B.obox("guard_platform", M["fabric_w"], wx, wy, z + 185.0, yaw, 140.0, 140.0, 8.0)
    B.obox("guard_seat", M["fabric_c"], wx, wy, z + 200.0, yaw, 60.0, 60.0, 30.0)
    for ox in (-60.0, 60.0):
        for oy in (-60.0, 60.0):
            px, py = loc_xy(wx, wy, yaw, ox, oy)
            B.obox("guard_roofpost", M["fabric_w"], px, py, z + 250.0, yaw, 8.0, 8.0, 130.0)
    B.obox("guard_roof", M["fabric_c"], wx, wy, z + 318.0, yaw, 170.0, 170.0, 8.0)
    gx, gy = loc_xy(wx, wy, yaw, 75.0, 0.0)
    B.obox("guard_board", M["fabric_w"], gx, gy, z + 90.0, yaw, 8.0, 40.0, 170.0)
    count("lifeguards")


# ------------------------------------------------------------------ club assembly
# Box A (shore): 220 deep x 1400 long sand strip. Box B (garden): 460 deep x 1400
# long deck with pool, swim-up bar, fire pit, cabana, gazebo, sign. Lx toward the water.

def build_shore(cx, cy, z, yaw, fabric, pillow):
    sand_strip(cx, cy, z, yaw, -100.0, 100.0, -700.0, 700.0)
    for ly in (-450.0, 0.0, 450.0):
        daybed(cx, cy, z + 6.0, yaw, -30.0, ly, fabric, pillow)
    for ly in (-225.0, 225.0):
        umbrella(cx, cy, z + 6.0, yaw, -30.0, ly, fabric)
    for lx, ly in ((-70.0, -560.0), (-70.0, 560.0)):
        planter_palm(cx, cy, z + 6.0, yaw, lx, ly)
    for ly in (-560.0, 560.0):  # low shrubs by the screen posts (plants round the posts)
        wx, wy = loc_xy(cx, cy, yaw, 50.0, ly)
        B.obox("shrub_pot", M["planter"], wx, wy, z + 6.0 + 11.0, yaw, 90.0, 90.0, 22.0)
        B.mesh("", SHRUB, wx, wy, z + 6.0 + 22.0, yaw=yaw, s=1.2)  # asset keeps its own materials
        count("shrubs")
    string_posts(cx, cy, z + 6.0, yaw, -90.0, 90.0, -680.0, 680.0)
    glass_screen(cx, cy, z + 6.0, yaw, 85.0, -620.0, 620.0)


def build_garden(cx, cy, z, yaw, name, neon, fabric, pillow, guard):
    deck_patch(cx, cy, z, yaw, -230.0, 230.0, -700.0, 700.0,
               skip=(-120.0, 120.0, -700.0, -300.0))
    pool_unit(cx, cy, z + 8.0, yaw, 0.0, -500.0, 400.0, 240.0)
    swim_bar(cx, cy, z + 8.0, yaw, -170.0, -500.0, 360.0)
    firepit(cx, cy, z + 8.0, yaw, 60.0, -140.0)
    cabana(cx, cy, z + 8.0, yaw, 0.0, 150.0, "fabric_w", fabric, fabric, pillow)
    gazebo(cx, cy, z + 8.0, yaw, 0.0, 520.0, neon)
    lantern(cx, cy, z + 8.0, yaw, -170.0, -240.0)
    lantern(cx, cy, z + 8.0, yaw, 170.0, 80.0)
    planter_palm(cx, cy, z + 8.0, yaw, -175.0, 630.0)
    planter_palm(cx, cy, z + 8.0, yaw, -185.0, -120.0)
    sign_unit(cx, cy, z + 8.0, yaw, 185.0, 540.0, name, neon, blen=260.0)
    if guard:
        lifeguard(cx, cy, z + 8.0, yaw, 150.0, -620.0)
    bx, by = loc_xy(cx, cy, yaw, -170.0, -500.0)
    point_light(name.lower().replace(" ", "_") + "_bar", bx, by, z + 320.0, 60.0, 1500.0)
    gx, gy = loc_xy(cx, cy, yaw, 0.0, 520.0)
    point_light(name.lower().replace(" ", "_") + "_gazebo", gx, gy, z + 300.0, 45.0, 1300.0)


# ------------------------------------------------------------------ siting
NAMES = [
    ("WESTLIGHT COVE", "neon_t", "fabric_t", "fabric_c", True),
    ("PALM CURRENT", "neon_p", "fabric_w", "fabric_t", False),
    ("CORAL DRIFT", "neon_t", "fabric_c", "fabric_w", False),
    ("GLOWTIDE BEACH", "neon_p", "fabric_t", "fabric_w", False),
    ("SUNSET NEON", "neon_t", "fabric_w", "fabric_c", False),
    ("TEAL TIDE", "neon_p", "fabric_c", "fabric_t", False),
]

GLOBE_R = 3200.0


def globe_plaza(blocks):
    b = next((x for x in blocks if x.get("name") == "NE"), None)
    if b is None:
        raise RuntimeError("bayx_east_blocks.json has no NE block: cannot keep clear of the globe plaza")
    cx, cy = (b["x0"] + b["x1"]) / 2.0, (b["y0"] + b["y1"]) / 2.0
    side = next((s for s, v in b.get("faces", {}).items() if v == "canal_promenade"), "S")
    d = GLOBE_R + 100.0
    if side == "S":
        cy = b["y0"] + d
    elif side == "N":
        cy = b["y1"] - d
    elif side == "W":
        cx = b["x0"] + d
    else:
        cx = b["x1"] - d
    return cx, cy


def rect_hits_circle(x0, x1, y0, y1, cx, cy, r):
    return math.hypot(min(max(cx, x0), x1) - cx, min(max(cy, y0), y1) - cy) < r


def load_plan():
    if not os.path.exists(BLOCKS_JSON):
        raise RuntimeError("bayx_east_blocks.json is missing: job 42 must be merged and run first")
    with open(BLOCKS_JSON, encoding="utf-8") as f:
        data = json.load(f)
    inner = data["pad"]["inner"]
    lamps_w = sorted(p[1] for p in data.get("lamps", [])
                     if p[2] == "promenade" and abs(p[0] - 24148.5) < 500.0)
    lamps_e = sorted(p[1] for p in data.get("lamps", [])
                     if p[2] == "promenade" and abs(p[0] - 39851.5) < 500.0)
    return data, inner, lamps_w, lamps_e


def gaps(lamps, lo, hi, need):
    """Midpoints of lamp gaps at least `need` wide inside (lo, hi)."""
    pts = [lo] + [p for p in lamps if lo < p < hi] + [hi]
    out = []
    for a, b in zip(pts, pts[1:]):
        if b - a >= need:
            out.append((a + b) / 2.0)
    return out


def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors")

    data, inner, lamps_w, lamps_e = load_plan()
    gx, gy = globe_plaza(data["blocks"])
    log(f"globe plaza circle at ({gx:.0f},{gy:.0f}) r {GLOBE_R:.0f}: clubs keep 100 cm clear of it")
    log(f"pad inner x {inner[0]:.0f}..{inner[1]:.0f} y {inner[2]:.0f}..{inner[3]:.0f}")
    log(f"promenade lamps: {len(lamps_w)} west, {len(lamps_e)} east")

    clear = CC.Clearance(own_prefix=P, allow_water=True, log=log)
    load_materials()

    if unreal.EditorAssetLibrary.does_asset_exist(PALM):
        log(f"palm mesh ok: {PALM}")
    else:
        raise RuntimeError(f"missing palm mesh (should be on main): {PALM}")
    if not unreal.EditorAssetLibrary.does_asset_exist(SHRUB):
        log(f"  note: {SHRUB} missing: shrubs skipped")
    for path in (CUBE, CYL, SPHERE, CONE):
        if unreal.load_asset(path) is None:
            raise RuntimeError(f"missing engine mesh: {path}")

    # candidate club slots: lamp-gap midpoints on each walk (shore box + garden box share cy).
    # west walk x 24038..24600: shore box on the coping side, garden box on the block edge.
    # east walk x 39400..39961: mirrored. Both keep a walking lane on the walk.
    walks = [
        ("west", 180.0, 24080.0, 24300.0, 24350.0, 24810.0, lamps_w),
        ("east", 0.0, 39660.0, 39880.0, 39050.0, 39510.0, lamps_e),
    ]
    cands = []
    for side, yaw, ax0, ax1, bx0, bx1, lamps in walks:
        for seg in ((-9961.0, -2000.0), (2000.0, 11961.0)):
            for cy in gaps(lamps, seg[0] + 800.0, seg[1] - 800.0, 2000.0):
                cands.append((side, yaw, cy, ax0, ax1, bx0, bx1))
    log(f"candidate slots: {len(cands)} lamp gaps wide enough for a club")

    built = []  # (name, yy)
    for name, neon, fabric, pillow, guard in NAMES:
        placed = False
        for (side, yaw, cy, ax0, ax1, bx0, bx1) in cands:
            for dy in (0.0, 400.0, -400.0, 800.0, -800.0):
                yy = cy + dy
                if any(abs(yy - py) < 1800.0 for _, py in built):
                    continue
                if abs(yy) < 2000.0 + 750.0:
                    continue  # canal corridor plus the club half-length
                if side == "east" and rect_hits_circle(bx0, bx1, yy - 750.0, yy + 750.0,
                                                       gx, gy, GLOBE_R + 100.0):
                    continue
                if not (inner[0] <= ax0 and ax1 <= inner[1] and inner[0] <= bx0 and bx1 <= inner[1]
                        and inner[2] <= yy - 750.0 and yy + 750.0 <= inner[3]):
                    continue
                acx, bcx = (ax0 + ax1) / 2.0, (bx0 + bx1) / 2.0
                gz = clear.ground(acx, yy)
                gz2 = clear.ground(bcx, yy)
                if gz is None or gz2 is None:
                    log(f"skip {name} at ({acx:.0f},{yy:.0f}): no ground")
                    continue
                if abs(gz - gz2) > 30.0:
                    log(f"note {name} at ({acx:.0f},{yy:.0f}): walk/block-edge ground differs "
                        f"({gz:.0f} vs {gz2:.0f}), building at the lower")
                gz = min(gz, gz2)
                ok_a = clear.is_clear(ax0, ax1, yy - 700.0, yy + 700.0, gz + 1.0, gz + 600.0,
                                      what=f"{name} shore at ({acx:.0f},{yy:.0f})")
                ok_b = clear.is_clear(bx0, bx1, yy - 700.0, yy + 700.0, gz + 1.0, gz + 600.0,
                                      what=f"{name} garden at ({bcx:.0f},{yy:.0f})")
                if not ok_a and not ok_b:
                    continue
                if ok_a:
                    build_shore(acx, yy, gz, yaw, fabric, pillow)
                    clear.claim(ax0, ax1, yy - 700.0, yy + 700.0, gz + 1.0, gz + 600.0)
                if ok_b:
                    build_garden(bcx, yy, gz, yaw, name, neon, fabric, pillow, guard and ok_a)
                    clear.claim(bx0, bx1, yy - 700.0, yy + 700.0, gz + 1.0, gz + 600.0)
                kind = "full" if (ok_a and ok_b) else ("shore-only" if ok_a else "garden-only")
                built.append((name, yy))
                count("places")
                log(f"place {name} ({kind}) at shore ({acx:.0f},{yy:.0f}) yaw {yaw:.0f}")
                placed = True
                break
            if placed:
                break
        if not placed:
            log(f"no clear slot for {name}: skipped")
    if len(built) < 3:
        log(f"WARNING: only {len(built)} beach clubs placed (want 3-6)")

    B.flush()
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(CNT.items())) or "nothing"))
    log(f"skipped {clear.skipped} spots that were not clear")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-1800:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
