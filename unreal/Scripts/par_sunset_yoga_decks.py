"""par_sunset_yoga_decks: job 952 of the office swarm.

SWARM.md job 952, word for word: "Sunset yoga decks: timber-free stone and composite
decks on the shore with mats, shade sails and a juice bar" | `psydx_` |
`City/Paradise/YogaDecks`

Rules that govern it (SWARM.md "Passes on 825-917 and paradise layer 11 (918-958,
Dec 14)"): add-only hangouts, own prefix and folder, `city_clear.Clearance` before every
piece, stand on `clear.ground(x, y)`, skip and log where that finds nothing, invented
names, no people, no real brands, no browns on furniture, never Ryan's tower, clear of
every earlier job's pieces and every boat lane. The merge gate (Dec 14, effective now):
only this script is handed in; new materials only under /Game/Jobs/par_sunset_yoga_decks;
only psydx_* actors touched; no tower/office paths; no save/delete/shell calls. Every
RULES.md pass holds. No final pass.

What it builds (prefix psydx_, actor folder City/Paradise/YogaDecks, new flat materials
in /Game/Jobs/par_sunset_yoga_decks, everything else existing materials): up to five
sunset yoga decks on the east pad's west waterfront walk (the walk faces west over open
bay water, toward the sunset). Each deck (760 cm deep x 1500 cm long, timber-free
throughout: pale stone slab with a grey composite border course, black metal, steel,
glass, white fabric): a stone slab with a raised composite instructor platform, six yoga
mats in sage/teal/slate/cream under a fabric shade on black metal posts, a juice bar
counter with stools and lit bottles plus a back shelf, two shower posts with falling
water, round drain pads and a stone modesty screen, a glass wind screen along the sunset
(water) edge, two composite-top benches, planter palms and shrubs, lantern posts,
string lights round the deck edge, and a lit invented-name sign (EMBER HOUR, DUSK
SALUTE, SUNSET CLUB, LAST LIGHT, EVENING GLOW).

Where (runtime-checked, nothing guessed): lamp-gap midpoints on the west promenade walk
(x about 24148, from bayx_east_blocks.json), never in the canal corridor (|y| under
2850), never inside job 69's globe plaza circle, never outside the pad's inner edge (so
never over open water). Every box is checked first with
city_clear.Clearance(own_prefix="psydx_", allow_water=True) and claimed after; blocked
slots are skipped and logged.

Rules kept: additions only (destroys only its own psydx_* actors first; hides, moves or
re-materials nothing); every spot clearance-checked; ground from clear.ground();
instanced parts (one actor per part+material); no light casts shadows (at most 12); no
people, no real brands, invented names only; new materials only in the job folder.

Run in the live editor (PC session only, after jobs 42, 228, 320):
    py "Scripts/par_sunset_yoga_decks.py"
Log: par_sunset_yoga_decks.txt next to this script. Safe to re-run (destroys only psydx_* first).
Model: Muse Spark 1.3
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

P = "psydx_"
FOLDER = "City/Paradise/YogaDecks"
ASSETS = "/Game/Jobs/par_sunset_yoga_decks"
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
WATER = "/Game/Bay/M_Bay_Water"
STONE = "/Game/Bay/MI_Bay_StoneWhite"

L = []
CNT = {}
LIGHTS = [0]
MAX_LIGHTS = 12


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
    "matsage": ("M_Psydx_MatSage", (0.45, 0.55, 0.42), 0.85, 0.0, None),
    "matteal": ("M_Psydx_MatTeal", (0.20, 0.45, 0.47), 0.85, 0.0, None),
    "matslate": ("M_Psydx_MatSlate", (0.28, 0.33, 0.42), 0.85, 0.0, None),
    "matcream": ("M_Psydx_MatCream", (0.82, 0.80, 0.72), 0.85, 0.0, None),
    "sail": ("M_Psydx_Sail", (0.93, 0.92, 0.88), 0.90, 0.0, None),
    "comp": ("M_Psydx_Composite", (0.42, 0.42, 0.43), 0.80, 0.0, None),
    "signwarm": ("M_Psydx_SignWarm", (1.0, 0.82, 0.60), 0.4, 0.0, 5.0),
    "bottle_g": ("M_Psydx_BottleGreen", (0.08, 0.38, 0.14), 0.15, 0.0, 0.9),
    "bottle_a": ("M_Psydx_BottleAmber", (0.85, 0.45, 0.10), 0.15, 0.0, 0.9),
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
                      ("glass", GLASS), ("water", WATER), ("stone", STONE)):
        a = unreal.load_asset(path)
        if a is None:
            raise RuntimeError(f"missing existing material (all should be on main): {path}")
        M[key] = a
    for key, (name, rgb, rough, metal, emit) in NEW_MATS.items():
        M[key] = make_mat(name, rgb, rough, metal, emit)
    log(f"materials: {len(M)} ready")


def point_light(label, x, y, z, cd, radius, color=(255, 190, 130)):
    if LIGHTS[0] >= MAX_LIGHTS:
        log(f"  light budget used up: {label} skipped")
        return None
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
    LIGHTS[0] += 1
    count("lights")
    return lamp


_TEXT = [None]


def text_at(label, text, x, y, z, yaw, size, color=(255, 225, 180)):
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
# Local frame: lx toward the water (west, the sunset), ly along the shore, lz up from the
# deck top z (the traced walk top). Deck footprint: lx -380..380, ly -750..750.


def stone_deck(cx, cy, z, yaw):
    """Pale stone slab (top z+8) with a grey composite border course (top z+10) and a
    raised composite instructor platform at the east end (top z+16). Timber-free: stone,
    composite and black metal only."""
    wx, wy = loc_xy(cx, cy, yaw, 0.0, 0.0)
    B.obox("deck_slab", M["stone"], wx, wy, z + 4.0, yaw, 760.0, 1500.0, 8.0)
    for lx in (-380.0, 380.0):
        px, py = loc_xy(cx, cy, yaw, lx, 0.0)
        B.obox("deck_border", M["comp"], px, py, z + 5.0, yaw, 12.0, 1500.0, 10.0)
    for ly in (-750.0, 750.0):
        px, py = loc_xy(cx, cy, yaw, 0.0, ly)
        B.obox("deck_border", M["comp"], px, py, z + 5.0, yaw, 760.0, 12.0, 10.0)
    px, py = loc_xy(cx, cy, yaw, -50.0, 290.0)  # instructor platform east of the mats, faces sunset
    B.obox("deck_stage", M["comp"], px, py, z + 12.0, yaw, 140.0, 120.0, 8.0)
    B.obox("deck_stage_trim", M["black"], px, py, z + 14.0, yaw, 142.0, 122.0, 2.0, shadow=False)
    count("decks")


def yoga_mat(cx, cy, z, yaw, lx, ly, mat):
    """One 185 x 70 cm mat, 3 cm thick, with a darker strap band across its middle."""
    wx, wy = loc_xy(cx, cy, yaw, lx, ly)
    B.obox("mat", M[mat], wx, wy, z + 1.5, yaw, 185.0, 70.0, 3.0)
    B.obox("mat_strap", M["black"], wx, wy, z + 3.75, yaw, 12.0, 72.0, 1.5, shadow=False)
    count("mats")


def shade_sail(cx, cy, z, yaw, lx0, lx1, ly0, ly1):
    """Four black metal posts with a pitched white fabric sail over the mat field."""
    for lx in (lx0, lx1):
        for ly in (ly0, ly1):
            wx, wy = loc_xy(cx, cy, yaw, lx, ly)
            B.obox("sail_post", M["black"], wx, wy, z + 142.0, yaw, 10.0, 10.0, 284.0)
            B.sph("sail_cap", M["bulb"], wx, wy, z + 288.0, 6.0, 6.0, 6.0, shadow=False)
    wx, wy = loc_xy(cx, cy, yaw, (lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0)
    B.obox("sail", M["sail"], wx, wy, z + 285.0, yaw, lx1 - lx0 + 40.0, ly1 - ly0 + 40.0, 3.0,
           shadow=False)
    count("sails")


def juice_bar(cx, cy, z, yaw, lx, ly):
    """Juice counter along ly with a composite top, three stools, lit bottles and a back shelf."""
    wx, wy = loc_xy(cx, cy, yaw, lx, ly)
    B.obox("bar_body", M["black"], wx, wy, z + 50.0, yaw, 60.0, 320.0, 100.0)
    B.obox("bar_top", M["comp"], wx, wy, z + 102.0, yaw, 80.0, 336.0, 4.0)
    B.obox("bar_led", M["signwarm"], wx, wy, z + 70.0, yaw, 62.0, 320.0, 3.0, shadow=False)
    for k, oy in enumerate((-110.0, 0.0, 110.0)):
        px, py = loc_xy(wx, wy, yaw, 105.0, oy)
        B.cyl("bar_stool_leg", M["steel"], px, py, z + 0.0, z + 45.0, 4.0, shadow=False)
        B.cyl("bar_stool", M["matteal"], px, py, z + 45.0, z + 57.0, 24.0, shadow=False)
    for k in range(6):
        oy = -125.0 + k * 50.0
        px, py = loc_xy(wx, wy, yaw, -10.0, oy)
        B.cyl("bar_bottle", M["bottle_g"] if k % 2 == 0 else M["bottle_a"],
              px, py, z + 104.0, z + 129.0, 7.0, shadow=False)
    bx, by = loc_xy(wx, wy, yaw, -140.0, 0.0)  # back shelf with more bottles
    B.obox("bar_shelf", M["black"], bx, by, z + 40.0, yaw, 40.0, 280.0, 80.0)
    for k in range(5):
        oy = -110.0 + k * 55.0
        px, py = loc_xy(bx, by, yaw, 0.0, oy)
        B.cyl("bar_jar", M["bottle_a"] if k % 2 else M["bottle_g"],
              px, py, z + 81.5, z + 103.0, 9.0, shadow=False)
    count("juice_bars")


def shower_post(cx, cy, z, yaw, lx, ly):
    """Outdoor shower: steel pipe, arm and rain head, falling water, round drain pad with a
    dark grate. The modesty screen stands one per pair (see shower_screen)."""
    wx, wy = loc_xy(cx, cy, yaw, lx, ly)
    B.cyl("shower_drain", M["stone"], wx, wy, z + 0.0, z + 6.0, 45.0, shadow=False)
    B.obox("shower_grate", M["black"], wx, wy, z + 6.5, yaw, 30.0, 30.0, 2.0, shadow=False)
    B.cyl("shower_pipe", M["steel"], wx, wy, z + 6.0, z + 225.0, 4.0)
    hx, hy = loc_xy(wx, wy, yaw, 28.0, 0.0)
    B.obox("shower_arm", M["steel"], (wx + hx) / 2.0, (wy + hy) / 2.0, z + 225.0, yaw,
           32.0, 6.0, 6.0)
    B.cyl("shower_head", M["steel"], hx, hy, z + 219.0, z + 225.0, 16.0, shadow=False)
    B.cyl("shower_water", M["water"], hx, hy, z + 6.0, z + 219.0, 13.0, shadow=False)
    count("showers")


def shower_screen(cx, cy, z, yaw, lx, ly0, ly1):
    """Low stone modesty screen east of a shower pair."""
    wx, wy = loc_xy(cx, cy, yaw, lx, (ly0 + ly1) / 2.0)
    B.obox("screen_wall", M["stone"], wx, wy, z + 90.0, yaw, 12.0, ly1 - ly0, 180.0)
    B.obox("screen_cap", M["stone"], wx, wy, z + 182.0, yaw, 16.0, ly1 - ly0 + 8.0, 5.0)
    count("screens")


def wind_screen(cx, cy, z, yaw, lx, ly0, ly1):
    """Glass wind screen along the sunset edge: steel posts, glass, steel cap."""
    for ly in range(int(ly0), int(ly1) + 1, 200):
        wx, wy = loc_xy(cx, cy, yaw, lx, float(ly))
        B.obox("wind_post", M["steel"], wx, wy, z + 53.0, yaw, 6.0, 6.0, 106.0)
    wx, wy = loc_xy(cx, cy, yaw, lx, (ly0 + ly1) / 2.0)
    B.obox("wind_glass", M["glass"], wx, wy, z + 53.0, yaw, 2.0, ly1 - ly0, 106.0, shadow=False)
    B.obox("wind_cap", M["steel"], wx, wy, z + 108.5, yaw, 6.0, ly1 - ly0, 5.0)
    count("windscreens")


def bench(cx, cy, z, yaw, lx, ly, along_y=True):
    wx, wy = loc_xy(cx, cy, yaw, lx, ly)
    llx, lly = (44.0, 180.0) if along_y else (180.0, 44.0)
    B.obox("bench_top", M["comp"], wx, wy, z + 45.5, yaw, llx, lly, 7.0)
    for s in (-1.0, 1.0):
        ox, oy = (0.0, s * 65.0) if along_y else (s * 65.0, 0.0)
        px, py = loc_xy(wx, wy, yaw, ox, oy)
        B.obox("bench_leg", M["black"], px, py, z + 21.0, yaw, 36.0, 36.0, 42.0)
    count("benches")


def planter_shrub(cx, cy, z, yaw, lx, ly):
    wx, wy = loc_xy(cx, cy, yaw, lx, ly)
    B.obox("planter", M["planter"], wx, wy, z + 22.0, yaw, 90.0, 90.0, 44.0)
    B.obox("planter_soil", M["black"], wx, wy, z + 44.5, yaw, 78.0, 78.0, 3.0, shadow=False)
    B.mesh("", SHRUB, wx, wy, z + 46.0, yaw=yaw, s=1.0)  # asset keeps its own materials
    count("shrubs")


def planter_palm(cx, cy, z, yaw, lx, ly):
    wx, wy = loc_xy(cx, cy, yaw, lx, ly)
    B.obox("planter", M["planter"], wx, wy, z + 22.0, yaw, 120.0, 120.0, 44.0)
    B.obox("planter_soil", M["black"], wx, wy, z + 44.5, yaw, 108.0, 108.0, 3.0, shadow=False)
    B.mesh("", PALM, wx, wy, z + 46.0, yaw=yaw + 20.0, s=0.9)  # asset keeps its own materials
    count("palms")


def lantern(cx, cy, z, yaw, lx, ly):
    """A warm lantern on a slim post."""
    wx, wy = loc_xy(cx, cy, yaw, lx, ly)
    B.obox("lant_base", M["black"], wx, wy, z + 4.0, yaw, 20.0, 20.0, 8.0)
    B.cyl("lant_post", M["black"], wx, wy, z + 8.0, z + 170.0, 3.0)
    B.sph("lant_glow", M["signwarm"], wx, wy, z + 182.0, 12.0, 12.0, 14.0, shadow=False)
    count("lanterns")


def string_edge(cx, cy, z, yaw, lx0, lx1, ly0, ly1, h=300.0):
    """Four corner poles with sagging bulb wires round the deck edge."""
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


def sign_unit(cx, cy, z, yaw, lx, ly, text):
    wx, wy = loc_xy(cx, cy, yaw, lx, ly)
    for s in (-1.0, 1.0):
        px, py = loc_xy(wx, wy, yaw, 0.0, s * 165.0)
        B.obox("sign_post", M["black"], px, py, z + 117.0, yaw, 10.0, 10.0, 234.0)
    B.obox("sign_blade", M["black"], wx, wy, z + 190.0, yaw, 8.0, 360.0, 80.0)
    B.obox("sign_neon", M["signwarm"], wx, wy, z + 148.0, yaw, 10.0, 360.0, 3.0, shadow=False)
    fx, fy = loc_xy(wx, wy, yaw, 6.0, 0.0)
    kx, ky = loc_xy(wx, wy, yaw, -6.0, 0.0)
    tsize = min(55.0, 620.0 / max(1, len(text)))
    text_at("sign_" + text.lower().replace(" ", "_"), text, fx, fy, z + 190.0, yaw, tsize)
    text_at("sign_" + text.lower().replace(" ", "_") + "_r", text, kx, ky, z + 190.0,
            yaw + 180.0, tsize)
    count("sign_units")


# ------------------------------------------------------------------ deck assembly
# Deck rect: lx -380..380, ly -750..750. Mat field under the sail (lx -300..200,
# ly -270..170); juice bar at the south end; showers at the north end; sign and benches
# on the east edge; glass wind screen on the sunset edge.

MAT_COLS = ("matsage", "matteal", "matslate", "matcream")


def build_deck(cx, cy, z, yaw, name):
    stone_deck(cx, cy, z, yaw)
    for i, lx in enumerate((-175.0, 75.0)):
        for j, ly in enumerate((-200.0, -50.0, 100.0)):
            yoga_mat(cx, cy, z + 8.0, yaw, lx, ly, MAT_COLS[(i + j) % len(MAT_COLS)])
    shade_sail(cx, cy, z + 8.0, yaw, -300.0, 200.0, -270.0, 170.0)
    juice_bar(cx, cy, z + 8.0, yaw, -40.0, 560.0)
    shower_post(cx, cy, z + 8.0, yaw, 180.0, -520.0)
    shower_post(cx, cy, z + 8.0, yaw, 180.0, -620.0)
    shower_screen(cx, cy, z + 8.0, yaw, 110.0, -700.0, -440.0)
    wind_screen(cx, cy, z + 8.0, yaw, 360.0, -600.0, 600.0)
    bench(cx, cy, z + 8.0, yaw, -330.0, 250.0)
    bench(cx, cy, z + 8.0, yaw, 300.0, 250.0)
    planter_palm(cx, cy, z + 8.0, yaw, -310.0, 600.0)
    planter_palm(cx, cy, z + 8.0, yaw, -310.0, -600.0)
    planter_shrub(cx, cy, z + 8.0, yaw, 305.0, 600.0)
    planter_shrub(cx, cy, z + 8.0, yaw, 305.0, -600.0)
    lantern(cx, cy, z + 8.0, yaw, -360.0, 60.0)
    lantern(cx, cy, z + 8.0, yaw, -360.0, -480.0)
    lantern(cx, cy, z + 8.0, yaw, 280.0, 420.0)
    lantern(cx, cy, z + 8.0, yaw, 280.0, -420.0)
    string_edge(cx, cy, z + 8.0, yaw, -365.0, 365.0, -735.0, 735.0)
    sign_unit(cx, cy, z + 8.0, yaw, -330.0, -240.0, name)
    bx, by = loc_xy(cx, cy, yaw, -40.0, 560.0)
    point_light(name.lower().replace(" ", "_") + "_bar", bx, by, z + 330.0, 60.0, 1500.0)
    sx, sy = loc_xy(cx, cy, yaw, -330.0, -240.0)
    point_light(name.lower().replace(" ", "_") + "_sign", sx, sy, z + 300.0, 40.0, 1200.0)
    count("decks_placed")


# ------------------------------------------------------------------ siting
NAMES = ["EMBER HOUR", "DUSK SALUTE", "SUNSET CLUB", "LAST LIGHT", "EVENING GLOW"]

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
    return data, inner, lamps_w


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

    data, inner, lamps_w = load_plan()
    gx, gy = globe_plaza(data["blocks"])
    log(f"globe plaza circle at ({gx:.0f},{gy:.0f}) r {GLOBE_R:.0f}: decks keep 100 cm clear of it")
    log(f"pad inner x {inner[0]:.0f}..{inner[1]:.0f} y {inner[2]:.0f}..{inner[3]:.0f}")
    log(f"west promenade lamps: {len(lamps_w)}")

    clear = CC.Clearance(own_prefix=P, allow_water=True, log=log)
    load_materials()

    if not unreal.EditorAssetLibrary.does_asset_exist(PALM):
        raise RuntimeError(f"missing palm mesh (should be on main): {PALM}")
    if not unreal.EditorAssetLibrary.does_asset_exist(SHRUB):
        log(f"  note: {SHRUB} missing: shrubs skipped")
    for path in (CUBE, CYL, SPHERE, CONE):
        if unreal.load_asset(path) is None:
            raise RuntimeError(f"missing engine mesh: {path}")

    # Candidate deck slots: lamp-gap midpoints on the west walk (sunset side). The deck
    # box (x 24050..24880, y cy +- 800) spans the walk's shore strip and the blocks'
    # west garden strip, and keeps the canal corridor and the globe plaza clear.
    yaw = 180.0  # local +lx faces -x: west, over open water, toward the sunset
    ax0, ax1 = 24050.0, 24880.0
    cands = []
    for seg in ((-9961.0, -2000.0), (2000.0, 11961.0)):
        for cy in gaps(lamps_w, seg[0] + 900.0, seg[1] - 900.0, 2000.0):
            cands.append(cy)
    log(f"candidate slots: {len(cands)} lamp gaps wide enough for a deck")

    built = []  # cy of each placed deck
    for name in NAMES:
        placed = False
        for cy in cands:
            for dy in (0.0, 450.0, -450.0):
                yy = cy + dy
                if any(abs(yy - py) < 1900.0 for py in built):
                    continue
                if abs(yy) < 2000.0 + 850.0:
                    continue  # canal corridor plus the deck half-length
                if rect_hits_circle(ax0, ax1, yy - 800.0, yy + 800.0, gx, gy, GLOBE_R + 100.0):
                    continue
                if not (inner[0] <= ax0 and ax1 <= inner[1]
                        and inner[2] <= yy - 800.0 and yy + 800.0 <= inner[3]):
                    continue
                acx = (ax0 + ax1) / 2.0
                samples = [clear.ground(px, py) for px, py in
                           ((acx, yy), (acx - 300.0, yy - 600.0), (acx + 300.0, yy - 600.0),
                            (acx - 300.0, yy + 600.0), (acx + 300.0, yy + 600.0))]
                if any(s is None for s in samples):
                    log(f"skip {name} at ({acx:.0f},{yy:.0f}): no ground")
                    continue
                if max(samples) - min(samples) > 60.0:
                    log(f"skip {name} at ({acx:.0f},{yy:.0f}): walk not level "
                        f"({min(samples):.0f}..{max(samples):.0f})")
                    continue
                gz = min(samples)
                if not clear.is_clear(ax0, ax1, yy - 800.0, yy + 800.0, gz + 1.0, gz + 650.0,
                                      what=f"{name} deck at ({acx:.0f},{yy:.0f})"):
                    continue
                build_deck(acx, yy, gz, yaw, name)
                clear.claim(ax0, ax1, yy - 800.0, yy + 800.0, gz + 1.0, gz + 650.0)
                built.append(yy)
                log(f"place {name} at ({acx:.0f},{yy:.0f}) yaw {yaw:.0f}")
                placed = True
                break
            if placed:
                break
        if not placed:
            log(f"no clear slot for {name}: skipped")
    if len(built) < 2:
        log(f"WARNING: only {len(built)} sunset decks placed (want 2-5)")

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
