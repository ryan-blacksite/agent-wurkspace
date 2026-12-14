"""fix_west_edge_promenade (SWARM.md job 1151, label prefix fwepx_, folder City/Fix/WestEdge/Promenade):
West edge waterfront along the city's west edge, the line x = -101000 from y -97000 to y -7000.

Ryan's request (SWARM.md row 1151, word for word): "West edge (high). Where: the city's west edge, the line
x = -101000 from y -97000 to y -7000. Wrong: the lawn stops in a ruler-straight line and drops into the ocean:
no seawall, beach or walk. Do: build a waterfront along the edge under your prefix: a stepped stone seawall,
a 10 m promenade with palms, lamps and benches, four sunset decks out over the water with bars and daybeds,
and three pocket sand beaches with stairs down. Done: from (-90000, -40000, 5000) looking yaw -150 the edge
reads as a designed waterfront with no raw lawn-to-water line. Add-only, own prefix (RULES.md): never delete,
move, hide or edit another job's actors or materials; check each spot with `city_clear` and stand pieces on
`clear.ground()`."

What this builds (Unreal cm, z up; land east (+x), ocean west (-x); the edge line is x -101000):
- Stepped stone seawall for the full 900 m: a dark backing wall founded well below the traced west-side ground,
  two coursed stone terraces stepping down westward (tops 90 cm and 180 cm below the promenade), pale coping on
  top of the promenade's west edge, and two rows of rotated toe stones at the waterline. The wall is interrupted
  only at the three pocket beaches, where sand tiers and stone groynes take its place.
- A 10 m promenade (x -100950..-99950) along the whole edge, in levelled 30 m segments stood on traced ground
  (``clear.ground`` at five points per segment): dark border bands, a pale stone field, dark cross joints every
  12 m, a railing along the west edge (openings at the four deck stems and three beaches), lamp posts every
  30 m, a bench facing the water every 30 m, and palms in stone planters every 60 m along the east edge.
- Four sunset decks out over the water (centres y -83500, -62500, -38500, -14500), each a pile-supported stem
  and widened head reaching 36 m west of the promenade at promenade level: railings, a bar with canopy, back-bar
  shelves with lit bottles and stools, four daybeds with umbrellas, palms, festoon string lights, warm point
  lights and an invented-name sign facing back toward the city.
- Three pocket sand beaches (centres y -71500, -47500, -23500, one per 30 m segment), each four descending sand
  tiers (the lowest wet) between stone groynes, a central stone stair with cheek walls from the promenade down
  to the sand, daybeds and umbrellas on the tiers, palms, lanterns and a sign.

Add-only: the only actors ever destroyed are fwepx_* from a previous run of this script. Every segment, deck
and beach footprint is checked with city_clear (allow_water=True: the decks and seawall stand over the ocean)
before anything is queued there, claimed boxes keep later pieces off earlier ones, and anything blocked is
skipped and logged. New materials and actors live only under /Game/City/Fix/WestEdge/Promenade and the fwepx_
prefix; palms reuse the project's SM_ext_palm mesh when it loads, with a built trunk-and-fronds fallback.
Everything is one InstancedStaticMeshComponent per part+material (Batch, after beach_bayfront.py), so the
900 m frontage is a few dozen actors, not thousands. No save, no shell, no deletion of anything but fwepx_*.

Run in the live editor:
    py "Scripts/fix_west_edge_promenade.py"
Log: fix_west_edge_promenade.txt next to this script. Safe to re-run (destroys only fwepx_* first).
Model: Muse Ember 1.1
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

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "fwepx_"
FOLDER = "City/Fix/WestEdge/Promenade"
GAME = "/Game/City/Fix/WestEdge/Promenade"
LOG = os.path.splitext(__file__)[0] + ".txt"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
PALM_PATH = "/Game/Exterior/Props/SM_ext_palm"   # on main: unreal/Content/Exterior/Props/SM_ext_palm.uasset
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

Y0, Y1, SEG = -97000.0, -7000.0, 3000.0          # the west edge run, in 30 m promenade segments
EDGE_X = -101000.0
PROM_X0, PROM_X1 = -100950.0, -99950.0           # the 10 m promenade, just east of the lawn edge line
PROM_CX = (PROM_X0 + PROM_X1) / 2.0
RAIL_X = -100860.0                               # railing line, on the promenade's west edge
DECK_CENTRES = (-83500.0, -62500.0, -38500.0, -14500.0)
DECK_NAMES = ("AZURE PIER", "CORAL SUNSET", "WESTLIGHT DECK", "GOLDEN HOUR")
BEACH_CENTRES = (-71500.0, -47500.0, -23500.0)
BEACH_NAMES = ("POCKET BEACH", "COVE SANDS", "LITTLE SHORES")
DECK_HALF = 950.0                                # railing opening half-width at a deck stem
BEACH_HALF = SEG / 2.0                           # a pocket beach fills exactly one promenade segment

L = []
CNT = {}
LIGHTS = []                                      # (label, x, y, z, candela, radius)
TEXTS = []                                       # (label, text, x, y, z, yaw, size)
MAT = {}
PALM_SM = [None]
PALM_H = [950.0]
rng = random.Random(1151)


def log(msg):
    L.append(str(msg))


def bump(key, n=1):
    CNT[key] = CNT.get(key, 0) + n


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(float(x), float(y), float(z)),
                            unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)),
                            unreal.Vector(float(sx), float(sy), float(sz)))


def seg_index(y):
    """Index of the 30 m segment containing y (clamped to the run)."""
    return max(0, min(int((y - Y0) // SEG), int((Y1 - Y0) // SEG) - 1))


def near_centre(centres, y, half):
    return any(abs(y - c) <= half for c in centres)


def subtract_ranges(a, b, cuts):
    """[a, b] minus a list of (c0, c1) cut ranges -> remaining (r0, r1) intervals."""
    out = [(a, b)]
    for c0, c1 in cuts:
        nxt = []
        for r0, r1 in out:
            if c1 <= r0 or c0 >= r1:
                nxt.append((r0, r1))
                continue
            if c0 > r0:
                nxt.append((r0, c0))
            if c1 < r1:
                nxt.append((c1, r1))
        out = nxt
    return [(r0, r1) for r0, r1 in out if r1 - r0 >= 60.0]


# ------------------------------------------------------------------ instancing
_sds = [None]


def ism_actor(label, sm, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent)."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(label if label.startswith(P) else P + label)
    a.set_folder_path(FOLDER)
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(
        parent_handle=root, new_class=unreal.InstancedStaticMeshComponent, blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts the attach
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            unreal.MaterialEditingLibrary.set_base_material_usage(
                _m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


class Batch:
    """Queues instances by part key (one mesh + one material per key) and flushes to ISM actors."""

    def __init__(self):
        self.q = {}

    def add(self, key, sm, mat, t, shadow=True):
        e = self.q.get(key)
        if e is not None and e[0] is not sm and e[0] != sm:
            # never raise mid-build: split the key instead of losing the whole run
            key = key + "_b"
            e = self.q.get(key)
        if e is not None and e[1] is not mat:
            key = key + "_c"
            e = self.q.get(key)
        if e is None:
            e = self.q[key] = [sm, mat, [], shadow]
        e[2].append(t)

    def flush(self):
        n = 0
        for key in sorted(self.q):
            sm, mat, ts, shadow = self.q[key]
            if not ts:
                continue
            ism_actor(P + key, sm, mat, ts, shadow)
            n += len(ts)
        k = len([1 for v in self.q.values() if v[2]])
        self.q = {}
        return k, n


BT = Batch()


def box(key, mat, cx, cy, cz, dx, dy, dz, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
    """Engine cube (100 cm at scale 1, centred) sized dx x dy x dz cm at (cx, cy, cz)."""
    BT.add(key, CUBE, MAT[mat], xform(cx, cy, cz, yaw, dx / 100.0, dy / 100.0, dz / 100.0,
                                      pitch=pitch, roll=roll), shadow)
    bump(key)


def box_span(key, mat, x0, x1, y0, y1, z0, z1, yaw=0.0, shadow=True):
    """A box from its plan rectangle and bottom/top heights (the workhorse for slabs and walls)."""
    box(key, mat, (x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0,
        abs(x1 - x0), abs(y1 - y0), abs(z1 - z0), yaw=yaw, shadow=shadow)


def cyl(key, mat, cx, cy, cz, dia, height, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
    """Engine cylinder (100 cm diameter x 100 cm tall, axis z, centred) at (cx, cy, cz)."""
    BT.add(key, CYL, MAT[mat], xform(cx, cy, cz, yaw, dia / 100.0, dia / 100.0, height / 100.0,
                                     pitch=pitch, roll=roll), shadow)
    bump(key)


def cyl_between(key, mat, p0, p1, r, shadow=True):
    """A cylinder from p0 to p1 (centred mesh stretched between the points; festoon wires, lamp arms, trunks)."""
    dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    if ln < 1.0:
        return
    pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
    yaw = math.degrees(math.atan2(dy, dx))
    BT.add(key, CYL, MAT[mat],
           xform((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0,
                 yaw=yaw, sx=2.0 * r / 100.0, sy=2.0 * r / 100.0, sz=ln / 100.0, pitch=pitch), shadow)
    bump(key)


def sphere(key, mat, cx, cy, cz, dx, dy, dz, shadow=False):
    BT.add(key, SPHERE, MAT[mat], xform(cx, cy, cz, 0.0, dx / 100.0, dy / 100.0, dz / 100.0), shadow)
    bump(key)


# ------------------------------------------------------------------ materials (own, in this job's folder)
_pos = [0]


def _const3(m, r, g, b):
    _pos[0] += 1
    e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -800, _pos[0] * 60)
    e.set_editor_property("constant", unreal.LinearColor(float(r), float(g), float(b), 1.0))
    return e


def _const(m, v):
    _pos[0] += 1
    e = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -800, _pos[0] * 60)
    e.set_editor_property("r", float(v))
    return e


def make_mat(name, rgb, rough=0.8, metal=0.0, emit=0.0):
    path = f"{GAME}/{name}"
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, GAME, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        log(f"material {name}: used_with_instanced_static_meshes not set ({e})")
    mel.connect_material_property(_const3(m, rgb[0], rgb[1], rgb[2]), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(_const(m, rough), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(_const(m, metal), "", MP.MP_METALLIC)
    if emit:
        mel.connect_material_property(
            _const3(m, rgb[0] * emit, rgb[1] * emit, rgb[2] * emit), "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def build_materials():
    specs = {   # key: (name, rgb linear, rough, metal, emit)
        "paving": ("M_Fwepx_Paving", (0.52, 0.50, 0.46), 0.62, 0.0, 0.0),
        "paving_dark": ("M_Fwepx_PavingDark", (0.15, 0.155, 0.16), 0.55, 0.0, 0.0),
        "stone": ("M_Fwepx_Stone", (0.34, 0.34, 0.35), 0.78, 0.0, 0.0),
        "stone_dark": ("M_Fwepx_StoneDark", (0.13, 0.13, 0.14), 0.82, 0.0, 0.0),
        "stone_pale": ("M_Fwepx_StonePale", (0.66, 0.65, 0.61), 0.58, 0.0, 0.0),
        "sand": ("M_Fwepx_Sand", (0.52, 0.43, 0.29), 0.96, 0.0, 0.0),
        "sand_wet": ("M_Fwepx_SandWet", (0.30, 0.26, 0.20), 0.5, 0.0, 0.0),
        "deck": ("M_Fwepx_Deck", (0.21, 0.22, 0.23), 0.7, 0.05, 0.0),
        "deck_edge": ("M_Fwepx_DeckEdge", (0.07, 0.08, 0.09), 0.6, 0.2, 0.0),
        "black": ("M_Fwepx_Black", (0.012, 0.012, 0.013), 0.35, 0.4, 0.0),
        "steel": ("M_Fwepx_Steel", (0.45, 0.46, 0.47), 0.34, 0.9, 0.0),
        "canvas_white": ("M_Fwepx_CanvasWhite", (0.78, 0.77, 0.72), 0.88, 0.0, 0.0),
        "canvas_teal": ("M_Fwepx_CanvasTeal", (0.02, 0.20, 0.23), 0.86, 0.0, 0.0),
        "cushion_white": ("M_Fwepx_CushionWhite", (0.80, 0.79, 0.76), 0.92, 0.0, 0.0),
        "cushion_teal": ("M_Fwepx_CushionTeal", (0.02, 0.17, 0.19), 0.92, 0.0, 0.0),
        "coral": ("M_Fwepx_Coral", (0.55, 0.16, 0.10), 0.9, 0.0, 0.0),
        "bulb": ("M_Fwepx_BulbWarm", (1.0, 0.62, 0.30), 0.5, 0.0, 7.0),
        "led": ("M_Fwepx_LedWarm", (1.0, 0.60, 0.28), 0.5, 0.0, 5.0),
        "glass_dark": ("M_Fwepx_GlassDark", (0.03, 0.08, 0.10), 0.12, 0.3, 0.0),
        "bottle_teal": ("M_Fwepx_BottleTeal", (0.02, 0.14, 0.11), 0.18, 0.0, 0.7),
        "bottle_rose": ("M_Fwepx_BottleRose", (0.32, 0.09, 0.12), 0.18, 0.0, 0.7),
        "soil": ("M_Fwepx_Soil", (0.030, 0.028, 0.025), 0.98, 0.0, 0.0),
        "bark": ("M_Fwepx_Bark", (0.16, 0.15, 0.14), 0.95, 0.0, 0.0),
        "leaf": ("M_Fwepx_Leaf", (0.05, 0.12, 0.04), 0.75, 0.0, 0.0),
    }
    for key, (nm, rgb, rough, metal, emit) in specs.items():
        MAT[key] = make_mat(nm, rgb, rough, metal, emit)
        bump("materials")
    log(f"materials: {len(MAT)} made in {GAME}")


# ------------------------------------------------------------------ shared pieces (axis-aligned, facing the water = -x)
def ground(clear, x, y):
    """Traced ground height, or None (a trace starting well below the sky, per RULES.md)."""
    try:
        return clear.ground(x, y, z_top=15000.0)
    except Exception as e:  # noqa: BLE001
        log(f"ground trace failed at ({x:.0f}, {y:.0f}): {e}")
        return None


def palm_at(x, y, z, h_target):
    """A palm with its base at (x, y, z), scaled to h_target tall: the project's real palm mesh when it
    loaded, else a built trunk with drooping frond spokes."""
    if PALM_SM[0] is not None:
        s = h_target / PALM_H[0]
        BT.add("palm", PALM_SM[0], None, xform(x, y, z, rng.uniform(0.0, 360.0), s, s, s))
        bump("palms_real")
        return
    lean = rng.uniform(20.0, 60.0)
    crown = (x + lean, y + rng.uniform(-25.0, 25.0), z + h_target * 0.62)
    cyl_between("palm_trunk", "bark", (x, y, z - 20.0), crown, 13.0)
    sphere("palm_heart", "leaf", crown[0], crown[1], crown[2] + 18.0, 70.0, 70.0, 55.0)
    for k in range(7):
        a = math.radians(k * 51.0 + rng.uniform(-8.0, 8.0))
        tip = (crown[0] + math.cos(a) * 240.0, crown[1] + math.sin(a) * 240.0, crown[2] - 55.0)
        cyl_between("palm_frond", "leaf", crown, tip, 4.5, shadow=False)
    bump("palms_fallback")


def planter_palm(cx, cy, top, h_target=880.0):
    """A stone planter (170 x 170 x 44) with soil and a palm, standing on top at (cx, cy)."""
    box_span("planter", "stone_dark", cx - 85.0, cx + 85.0, cy - 85.0, cy + 85.0, top - 2.0, top + 42.0)
    box_span("planter_soil", "soil", cx - 72.0, cx + 72.0, cy - 72.0, cy + 72.0, top + 38.0, top + 46.0, shadow=False)
    palm_at(cx, cy, top + 44.0, h_target)


def bench(cx, cy, top):
    """A 190 cm bench facing the water (-x): seat, backrest on the east side, two legs."""
    for sgn in (-1.0, 1.0):
        box("bench_leg", "black", cx, cy + sgn * 78.0, top + 22.0, 40.0, 12.0, 44.0)
    box("bench_seat", "deck", cx, cy, top + 47.0, 50.0, 192.0, 9.0)
    box("bench_back", "deck", cx + 26.0, cy, top + 84.0, 9.0, 192.0, 62.0)
    box("bench_rail", "steel", cx + 26.0, cy, top + 112.0, 12.0, 192.0, 7.0)
    bump("benches")


def lamp(x, y, top):
    """Promenade lamp: post on the walk, short arm west over the edge, warm bulb head."""
    cyl("lamp_base", "black", x, y, top + 9.0, 36.0, 18.0)
    cyl("lamp_post", "black", x, y, top + 175.0, 11.0, 350.0)
    cyl_between("lamp_arm", "black", (x, y, top + 330.0), (x - 190.0, y, top + 348.0), 5.0)
    box("lamp_head", "black", x - 205.0, y, top + 340.0, 64.0, 26.0, 14.0)
    sphere("lamp_bulb", "bulb", x - 205.0, y, top + 328.0, 20.0, 20.0, 18.0)
    bump("lamps")


def daybed(cx, cy, base, cushion="cushion_white", pillow="coral"):
    """A daybed centred (cx, cy) on base, feet toward the water (-x), headboard east."""
    for a in (-82.0, 82.0):
        for b in (-40.0, 40.0):
            box("bed_leg", "black", cx + a, cy + b, base + 14.0, 10.0, 10.0, 28.0)
    box("bed_base", "deck_edge", cx, cy, base + 30.0, 210.0, 102.0, 16.0)
    box("bed_mattress", cushion, cx, cy, base + 45.0, 196.0, 92.0, 15.0)
    box("bed_pillow", pillow, cx + 62.0, cy, base + 60.0, 62.0, 78.0, 16.0)
    box("bed_headboard", "deck_edge", cx + 102.0, cy, base + 72.0, 10.0, 104.0, 96.0)
    bump("daybeds")


def umbrella(cx, cy, base, canvas="canvas_teal"):
    cyl("umbrella_base", "deck_edge", cx, cy, base + 6.0, 84.0, 12.0)
    cyl("umbrella_pole", "steel", cx, cy, base + 118.0, 7.0, 236.0)
    cyl("umbrella_canopy", canvas, cx, cy, base + 240.0, 262.0, 16.0)
    sphere("umbrella_finial", "steel", cx, cy, base + 256.0, 15.0, 15.0, 15.0)
    bump("umbrellas")


def side_table(cx, cy, base, bottle=True):
    cyl("table_base", "black", cx, cy, base + 6.0, 42.0, 12.0)
    cyl("table_post", "black", cx, cy, base + 30.0, 7.0, 48.0)
    cyl("table_top", "stone_pale", cx, cy, base + 56.0, 56.0, 8.0)
    if bottle:
        cyl("table_bottle", "bottle_teal", cx + 8.0, cy - 6.0, base + 76.0, 10.0, 32.0, shadow=False)
    bump("side_tables")


def festoon(p0, p1, sag=42.0):
    """One sagging string-light run from p0 to p1 (world points): wire segments and warm bulbs."""
    span = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    sag = min(sag, span * 0.07)
    pts = []
    for k in range(5):
        t = k / 4.0
        pts.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t,
                    p0[2] + (p1[2] - p0[2]) * t - sag * math.sin(math.pi * t)))
    for k in range(4):
        cyl_between("festoon_wire", "black", pts[k], pts[k + 1], 1.6, shadow=False)
    for t in (0.18, 0.38, 0.58, 0.78):
        wx = p0[0] + (p1[0] - p0[0]) * t
        wy = p0[1] + (p1[1] - p0[1]) * t
        wz = p0[2] + (p1[2] - p0[2]) * t - sag * math.sin(math.pi * t)
        sphere("festoon_bulb", "bulb", wx, wy, wz - 7.0, 11.0, 11.0, 13.0)
    bump("festoons")


def railing_run(x0, y0, x1, y1, top, along_y=True):
    """Posts and two rails from (x0, y0) to (x1, y1) at deck height top (axis-aligned runs only)."""
    if along_y:
        ln = abs(y1 - y0)
        if ln < 60.0:
            return
        n = max(1, int(math.ceil(ln / 200.0)))
        for i in range(n + 1):
            box("rail_post", "black", x0, y0 + (y1 - y0) * i / n, top + 52.0, 9.0, 9.0, 104.0)
        box("rail_top", "black", x0, (y0 + y1) / 2.0, top + 106.0, 11.0, ln + 11.0, 11.0)
        box("rail_mid", "black", x0, (y0 + y1) / 2.0, top + 58.0, 8.0, ln + 8.0, 8.0)
    else:
        ln = abs(x1 - x0)
        if ln < 60.0:
            return
        n = max(1, int(math.ceil(ln / 200.0)))
        for i in range(n + 1):
            box("rail_post", "black", x0 + (x1 - x0) * i / n, y0, top + 52.0, 9.0, 9.0, 104.0)
        box("rail_top", "black", (x0 + x1) / 2.0, y0, top + 106.0, ln + 11.0, 11.0, 11.0)
        box("rail_mid", "black", (x0 + x1) / 2.0, y0, top + 58.0, ln + 8.0, 8.0, 8.0)
    bump("rail_runs")


def add_light(label, x, y, z, cd, radius):
    LIGHTS.append((label, float(x), float(y), float(z), float(cd), float(radius)))
    bump("lights")


def add_sign(label, text, x, y, z, size):
    TEXTS.append((label, text, float(x), float(y), float(z), 0.0, float(size)))
    bump("signs")


# ------------------------------------------------------------------ segments: promenade + seawall
class Seg:
    def __init__(self, idx, y0, top, bottom, wall_bottom):
        self.idx, self.y0, self.top, self.bottom, self.wall_bottom = idx, y0, top, bottom, wall_bottom
        self.y1 = y0 + SEG
        self.yc = y0 + SEG / 2.0

    @property
    def is_beach(self):
        return near_centre(BEACH_CENTRES, self.yc, 1.0)


def sample_segments(clear):
    segs = []
    for i in range(int((Y1 - Y0) // SEG)):
        y0 = Y0 + i * SEG
        yc = y0 + SEG / 2.0
        pts = [(PROM_CX, y0 + 400.0), (PROM_CX, yc), (PROM_CX, y0 + SEG - 400.0),
               (PROM_X0 + 150.0, yc), (PROM_X1 - 150.0, yc)]
        gs = [g for g in (ground(clear, x, y) for x, y in pts) if g is not None]
        if not gs:
            log(f"segment {i} y {y0:.0f}: no ground traced on the promenade line, segment skipped this run")
            segs.append(Seg(i, y0, None, None, None))
            continue
        west = [g for g in (ground(clear, -101600.0, yc), ground(clear, -102300.0, yc)) if g is not None]
        top = max(gs) + 12.0
        bottom = min(gs) - 80.0
        # the seawall is founded well below whatever the trace found on the water side (or 9 m below the walk)
        wall_bottom = min([top - 900.0] + [g - 1200.0 for g in west])
        segs.append(Seg(i, y0, top, bottom, wall_bottom))
    return segs


def build_segment(clear, seg):
    if seg.top is None:
        return False
    top, bot = seg.top, seg.bottom
    # the whole strip (promenade slab + seawall over the water) must be clear of other jobs' pieces;
    # flat things you stand on (roads, pads) are surfaces in city_clear's scan, not obstacles
    if not clear.is_clear(-102050.0, PROM_X1, seg.y0, seg.y1, seg.wall_bottom, top + 40.0, margin=0.0,
                          what=f"promenade+seawall y {seg.y0:.0f}..{seg.y1:.0f}"):
        return False
    # claim the slab/wall volume itself (top at slab top, so furniture checks above it stay clear);
    # at a beach segment claim only the promenade slab east of the sand, so the beach can build west of it
    if seg.is_beach:
        clear.claim(PROM_X0, PROM_X1, seg.y0, seg.y1, bot, top)
    else:
        clear.claim(-102050.0, PROM_X1, seg.y0, seg.y1, seg.wall_bottom, top)

    # --- promenade paving: dark border bands either side of a pale stone field, butt edge to edge
    box_span("prom_paving_west", "paving_dark", PROM_X0, -100650.0, seg.y0, seg.y1, bot, top, shadow=False)
    box_span("prom_paving_field", "paving", -100650.0, -100250.0, seg.y0, seg.y1, bot, top, shadow=False)
    box_span("prom_paving_east", "paving_dark", -100250.0, PROM_X1, seg.y0, seg.y1, bot, top, shadow=False)
    if seg.idx % 4 == 0:   # a dark cross joint every 12 m, sitting 2 cm proud of the field
        box_span("prom_joint", "paving_dark", PROM_X0, PROM_X1, seg.y0 + 14.0, seg.y0 + 44.0,
                 top - 4.0, top + 2.0, shadow=False)

    # --- pale coping along the west edge (broken where a deck stem or a beach stair crosses it)
    cuts = [(c - DECK_HALF, c + DECK_HALF) for c in DECK_CENTRES]
    if seg.is_beach:
        cuts.append((seg.y0, seg.y1))
    for r0, r1 in subtract_ranges(seg.y0, seg.y1, cuts):
        box_span("prom_coping", "stone_pale", -101090.0, PROM_X0, r0, r1, top - 120.0, top + 16.0)

    # --- railing along the west edge, open at deck stems and beaches
    rcuts = cuts if not seg.is_beach else cuts  # beach range already in cuts (full segment)
    for r0, r1 in subtract_ranges(seg.y0, seg.y1, rcuts):
        railing_run(RAIL_X, r0, RAIL_X, r1, top, along_y=True)

    # --- stepped stone seawall (skipped at beach segments: the sand tiers and groynes replace it there)
    if not seg.is_beach:
        wb = seg.wall_bottom
        step1_top = top - 55.0
        # dark backing wall the terraces lean on, founded at wall_bottom
        box_span("seawall_back", "stone_dark", -101300.0, PROM_X0, seg.y0, seg.y1, wb, step1_top)
        # two coursed terraces stepping down westward, in ~3 m blocks with 12 cm joints
        for (tx0, tx1, ttop, key, mat) in ((-101650.0, -101300.0, top - 145.0, "seawall_step2", "stone"),
                                          (-102000.0, -101650.0, top - 235.0, "seawall_step3", "stone")):
            pos = seg.y0
            j = 0
            while pos < seg.y1 - 40.0:
                blen = min(rng.uniform(260.0, 340.0), seg.y1 - pos)
                m = mat if (j % 2 == 0) else "stone_dark"
                box_span(key, m, tx0, tx1, pos + 6.0, pos + blen - 6.0, ttop - 430.0, ttop)
                pos += blen
                j += 1
        # toe stones: two staggered rows of rotated blocks at the waterline, west of the lowest terrace
        for k in range(9):
            yy = seg.y0 + 170.0 + k * 320.0 + rng.uniform(-25.0, 25.0)
            sz = rng.uniform(62.0, 92.0)
            box("toe_stone", "stone" if k % 2 else "stone_dark", -102180.0, yy, top - 235.0 - 26.0,
                rng.uniform(95.0, 135.0), rng.uniform(210.0, 290.0), sz,
                yaw=rng.uniform(-24.0, 24.0), pitch=rng.uniform(-11.0, 11.0), roll=rng.uniform(-11.0, 11.0))
        for k in range(5):
            yy = seg.y0 + 420.0 + k * 580.0 + rng.uniform(-30.0, 30.0)
            box("toe_stone_low", "stone_dark", -102430.0, yy, top - 235.0 - 120.0,
                rng.uniform(110.0, 160.0), rng.uniform(240.0, 330.0), rng.uniform(70.0, 100.0),
                yaw=rng.uniform(-24.0, 24.0), pitch=rng.uniform(-11.0, 11.0), roll=rng.uniform(-11.0, 11.0))

    # --- furniture on the walk: lamp + bench every segment, a planter palm every other segment
    lamp_y = seg.yc + 1000.0
    if clear.is_clear(-100740.0, -100620.0, lamp_y - 70.0, lamp_y + 70.0, top, top + 380.0, margin=0.0,
                      what=f"lamp y {lamp_y:.0f}"):
        lamp(-100680.0, lamp_y, top)
    bench_y = seg.yc - 1000.0
    if clear.is_clear(-100790.0, -100620.0, bench_y - 120.0, bench_y + 120.0, top, top + 160.0, margin=0.0,
                      what=f"bench y {bench_y:.0f}"):
        bench(-100710.0, bench_y, top)
    if seg.idx % 2 == 0:
        palm_y = seg.yc + (500.0 if (seg.idx // 2) % 2 == 0 else -500.0)
        if clear.is_clear(-100290.0, -100100.0, palm_y - 220.0, palm_y + 220.0, top, top + 1000.0, margin=0.0,
                          what=f"promenade palm y {palm_y:.0f}"):
            planter_palm(-100195.0, palm_y, top)
    bump("segments_built")
    return True


# ------------------------------------------------------------------ sunset decks
def build_deck(clear, segs, cy, name):
    seg = segs[seg_index(cy)]
    if seg.top is None:
        log(f"deck {name} at y {cy:.0f}: its promenade segment has no ground, deck skipped")
        return False
    top = seg.top
    # check the over-water part west of the promenade claim, and the air above the whole deck
    if not clear.is_clear(-104600.0, -102060.0, cy - 1300.0, cy + 1300.0, top - 1800.0, top + 780.0, margin=0.0,
                          what=f"deck {name} over water"):
        return False
    if not clear.is_clear(-102060.0, PROM_X0, cy - 900.0, cy + 900.0, top, top + 780.0, margin=0.0,
                          what=f"deck {name} stem"):
        return False

    # stem (butts the promenade's west face) and widened head, edge to edge at the same level
    box_span("deck_stem", "deck", -103400.0, PROM_X0, cy - 900.0, cy + 900.0, top - 40.0, top, shadow=False)
    box_span("deck_head", "deck", -104600.0, -103400.0, cy - 1300.0, cy + 1300.0, top - 40.0, top, shadow=False)
    # dark fascia under the outer edges, and board joints standing 1.5 cm proud across the deck
    box_span("deck_fascia", "deck_edge", -104640.0, -104600.0, cy - 1300.0, cy + 1300.0, top - 78.0, top - 6.0)
    for sgn in (-1.0, 1.0):
        fy0, fy1 = (cy + 1300.0, cy + 1336.0) if sgn > 0 else (cy - 1336.0, cy - 1300.0)
        box_span("deck_fascia", "deck_edge", -104600.0, -103400.0, fy0, fy1, top - 78.0, top - 6.0)
    x = -104150.0
    while x < PROM_X0 - 200.0:
        half = 1300.0 if x < -103400.0 else 900.0
        box_span("deck_joint", "deck_edge", x, x + 18.0, cy - half, cy + half, top - 2.0, top + 1.5, shadow=False)
        x += 420.0

    # piles down to below the traced seabed/water surface under the deck
    for px, py_off in ((-104450.0, 1120.0), (-103550.0, 1120.0), (-104450.0, -1120.0), (-103550.0, -1120.0),
                       (-102600.0, 720.0), (-101650.0, 720.0), (-102600.0, -720.0), (-101650.0, -720.0),
                       (-104450.0, 0.0), (-103550.0, 0.0)):
        g = ground(clear, px, cy + py_off)
        zb = (g - 900.0) if g is not None else top - 2200.0
        cyl("deck_pile", "stone_dark", px, cy + py_off, (zb + top - 35.0) / 2.0, 68.0, (top - 35.0) - zb)

    # railings round the head's west, north and south edges and down the stem sides (east stays open)
    railing_run(-104540.0, cy - 1300.0, -104540.0, cy + 1300.0, top, along_y=True)
    for sgn in (-1.0, 1.0):
        railing_run(-104600.0, cy + sgn * 1240.0, -103400.0, cy + sgn * 1240.0, top, along_y=False)
        railing_run(-103400.0, cy + sgn * 840.0, PROM_X0 + 8.0, cy + sgn * 840.0, top, along_y=False)

    # --- the bar at the root of the head: counter facing the sunset, back bar behind it, canopy over both
    box_span("bar_counter", "stone_dark", -103690.0, -103610.0, cy - 700.0, cy + 700.0, top, top + 106.0)
    box_span("bar_counter_top", "stone_pale", -103730.0, -103565.0, cy - 740.0, cy + 740.0, top + 102.0, top + 116.0)
    box_span("bar_back", "deck_edge", -103280.0, -103225.0, cy - 700.0, cy + 700.0, top, top + 248.0)
    for zi, shelf_z in enumerate((top + 96.0, top + 158.0, top + 220.0)):
        box_span("bar_shelf", "steel", -103345.0, -103270.0, cy - 660.0, cy + 660.0, shelf_z, shelf_z + 7.0, shadow=False)
        if zi < 2:
            for k in range(9):
                by = cy - 560.0 + k * 140.0 + rng.uniform(-14.0, 14.0)
                cyl("bar_bottle", "bottle_teal" if k % 2 else "bottle_rose", -103305.0, by, shelf_z + 23.0,
                    10.0, 32.0, shadow=False)
    box_span("bar_led", "led", -103348.0, -103342.0, cy - 660.0, cy + 660.0, top + 214.0, top + 220.0, shadow=False)
    box_span("bar_sign_panel", "glass_dark", -103222.0, -103208.0, cy - 360.0, cy + 360.0,
             top + 158.0, top + 254.0, shadow=False)
    for px_ in (-103860.0, -103050.0):
        for sgn in (-1.0, 1.0):
            cyl("bar_canopy_post", "black", px_, cy + sgn * 800.0, top + 145.0, 9.0, 290.0)
    box_span("bar_canopy", "canvas_white", -103950.0, -102980.0, cy - 920.0, cy + 920.0, top + 284.0, top + 297.0)
    box_span("bar_canopy_trim", "led", -103956.0, -103944.0, cy - 920.0, cy + 920.0, top + 278.0, top + 284.0, shadow=False)
    for sy_off in (-500.0, -170.0, 170.0, 500.0):
        cyl("bar_stool_base", "black", -103860.0, cy + sy_off, top + 6.0, 32.0, 12.0)
        cyl("bar_stool_post", "steel", -103860.0, cy + sy_off, top + 42.0, 6.0, 72.0)
        cyl("bar_stool_seat", "deck_edge", -103860.0, cy + sy_off, top + 80.0, 38.0, 9.0)
    add_sign(f"deck_{name.split()[0].lower()}", name, -103195.0, cy, top + 206.0, 52.0)

    # --- daybeds and umbrellas on the head, palms at its corners, festoon lights round it
    for i, yo in enumerate((-950.0, -450.0, 450.0, 950.0)):
        daybed(-104180.0, cy + yo, top, cushion="cushion_white" if i % 2 else "cushion_teal",
               pillow="coral" if i % 2 else "cushion_white")
    umbrella(-104180.0, cy - 700.0, top, "canvas_teal")
    umbrella(-104180.0, cy + 700.0, top, "canvas_white")
    side_table(-104180.0, cy - 200.0, top)
    side_table(-104180.0, cy + 200.0, top)
    for sgn in (-1.0, 1.0):
        planter_palm(-104330.0, cy + sgn * 1050.0, top, h_target=820.0)
    corners = [(-104450.0, cy - 1150.0, top + 305.0), (-104450.0, cy + 1150.0, top + 305.0),
               (-103550.0, cy - 1150.0, top + 305.0), (-103550.0, cy + 1150.0, top + 305.0)]
    for cpt in corners:
        cyl("festoon_pole", "black", cpt[0], cpt[1], top + 150.0, 8.0, 300.0)
        cyl("festoon_base", "black", cpt[0], cpt[1], top + 6.0, 34.0, 12.0)
    for a_ in range(4):
        festoon(corners[a_], corners[(a_ + 1) % 4])
    add_light(f"deck_{name.split()[0].lower()}_bar", -103450.0, cy, top + 260.0, 85.0, 1300.0)
    add_light(f"deck_{name.split()[0].lower()}_head", -104150.0, cy, top + 250.0, 60.0, 1500.0)
    bump("decks_built")
    log(f"deck {name} at y {cy:.0f}: built, promenade top {top:.0f}")
    return True


# ------------------------------------------------------------------ pocket beaches
def build_beach(clear, segs, cy, name):
    seg = segs[seg_index(cy)]
    if seg.top is None:
        log(f"beach {name} at y {cy:.0f}: its promenade segment has no ground, beach skipped")
        return False
    top = seg.top
    corner_gs = [g for g in (ground(clear, x, y) for x in (-102500.0, -101050.0)
                             for y in (cy - BEACH_HALF, cy + BEACH_HALF)) if g is not None]
    beach_bottom = (min(corner_gs) - 350.0) if corner_gs else top - 1200.0
    if not clear.is_clear(-102650.0, PROM_X0, cy - BEACH_HALF, cy + BEACH_HALF, beach_bottom, top + 420.0,
                          margin=0.0, what=f"beach {name}"):
        return False

    # four descending sand tiers westward; the lowest is wet sand. Each tier is split either side of the stair.
    tiers = [(-101350.0, PROM_X0, top - 70.0, "sand"),
             (-101750.0, -101350.0, top - 165.0, "sand"),
             (-102150.0, -101750.0, top - 260.0, "sand"),
             (-102650.0, -102150.0, top - 370.0, "sand_wet")]
    for (tx0, tx1, ttop, mat) in tiers:
        for gy0, gy1 in ((cy - BEACH_HALF, cy - 230.0), (cy + 230.0, cy + BEACH_HALF)):
            box_span(f"beach_tier_{mat}", mat, tx0, tx1, gy0, gy1, beach_bottom, ttop, shadow=False)

    # stone groynes closing both ends of the cove, stepped with the tiers
    for sgn in (-1.0, 1.0):
        gy0, gy1 = cy + sgn * BEACH_HALF - (140.0 if sgn > 0 else 0.0), cy + sgn * BEACH_HALF + (0.0 if sgn > 0 else 140.0)
        for (tx0, tx1, ttop, _m) in tiers:
            box_span("beach_groyne", "stone", tx0, tx1, min(gy0, gy1), max(gy0, gy1), beach_bottom, ttop + 38.0)

    # the stair: solid stone steps from the promenade edge down across the tiers to the wet sand
    step_top = top
    sx = PROM_X0
    while step_top > top - 370.0 + 19.0:
        step_top -= 19.0
        box_span("beach_stair", "stone_pale", sx - 42.0, sx, cy - 210.0, cy + 210.0, beach_bottom, step_top)
        for sgn in (-1.0, 1.0):
            box_span("beach_stair_cheek", "stone_dark", sx - 42.0, sx,
                     cy + sgn * 210.0, cy + sgn * 272.0, beach_bottom, step_top + 52.0)
        sx -= 42.0
    # a landing slab where the stair meets the sand
    box_span("beach_landing", "stone_pale", sx - 260.0, sx, cy - 210.0, cy + 210.0, beach_bottom, top - 370.0)

    # furniture on the tiers: daybeds on the upper tiers both sides, umbrellas, palms at the top corners
    daybed(-101550.0, cy - 800.0, top - 165.0, cushion="cushion_white", pillow="coral")
    daybed(-101550.0, cy + 800.0, top - 165.0, cushion="cushion_teal", pillow="cushion_white")
    daybed(-101150.0, cy - 1150.0, top - 70.0, cushion="cushion_teal", pillow="coral")
    daybed(-101150.0, cy + 1150.0, top - 70.0, cushion="cushion_white", pillow="cushion_teal")
    umbrella(-101550.0, cy - 1150.0, top - 165.0, "canvas_white")
    umbrella(-101550.0, cy + 1150.0, top - 165.0, "canvas_teal")
    side_table(-101550.0, cy - 500.0, top - 165.0)
    side_table(-101550.0, cy + 500.0, top - 165.0)
    for sgn in (-1.0, 1.0):
        planter_palm(-101120.0, cy + sgn * 1300.0, top - 70.0, h_target=800.0)
        # ground lanterns on the lower tier corners
        cyl("beach_lantern_base", "black", -102000.0, cy + sgn * 1250.0, top - 260.0 + 5.0, 30.0, 10.0)
        sphere("beach_lantern", "bulb", -102000.0, cy + sgn * 1250.0, top - 245.0, 22.0, 22.0, 20.0)

    # sign on the promenade at the beach's north shoulder, facing back into the city
    sign_y = cy + 1050.0
    for sgn in (-1.0, 1.0):
        box("beach_sign_post", "black", -100900.0, sign_y + sgn * 250.0, top + 110.0, 12.0, 12.0, 220.0)
    box_span("beach_sign_panel", "glass_dark", -100910.0, -100895.0, sign_y - 330.0, sign_y + 330.0,
             top + 175.0, top + 268.0, shadow=False)
    add_sign(f"beach_{name.split()[0].lower()}", name, -100880.0, sign_y, top + 221.0, 46.0)
    add_light(f"beach_{name.split()[0].lower()}", -101600.0, cy, top + 180.0, 70.0, 1400.0)
    bump("beaches_built")
    log(f"beach {name} at y {cy:.0f}: built, promenade top {top:.0f}, sand bottom {beach_bottom:.0f}")
    return True


# ------------------------------------------------------------------ lights and text (after the batch flush)
def spawn_lights():
    n = 0
    for (label, x, y, z, cd, radius) in LIGHTS:
        lamp_a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(float(x), float(y), float(z)))
        lamp_a.set_actor_label(P + label)
        lamp_a.set_folder_path(FOLDER + "/Lights")
        c = lamp_a.point_light_component
        try:
            c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
        except Exception:  # noqa: BLE001
            pass
        c.set_editor_property("intensity", float(cd))
        c.set_editor_property("attenuation_radius", float(radius))
        c.set_editor_property("light_color", unreal.Color(r=255, g=190, b=130, a=255))
        c.set_editor_property("cast_shadows", False)
        n += 1
    log(f"lights: {n} warm point lights (no shadows)")


def spawn_texts():
    text_mat = None
    if unreal.EditorAssetLibrary.does_asset_exist(TEXT_MAT):
        text_mat = unreal.load_asset(TEXT_MAT)
    else:
        log(f"text material {TEXT_MAT} missing: signs use the default text material")
    n = 0
    for (label, text, x, y, z, yaw, size) in TEXTS:
        a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(float(x), float(y), float(z)),
                                      unreal.Rotator(roll=0.0, pitch=0.0, yaw=float(yaw)))
        a.set_actor_label(P + label)
        a.set_folder_path(FOLDER + "/Signs")
        c = a.text_render
        try:
            c.set_editor_property("text", text)
        except Exception:  # noqa: BLE001
            c.set_text(text)
        c.set_editor_property("world_size", float(size))
        c.set_editor_property("text_render_color", unreal.Color(r=255, g=236, b=205, a=255))
        try:
            c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
            c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
        except Exception as e:  # noqa: BLE001
            log(f"text {label}: alignment not set ({e})")
        if text_mat is not None:
            c.set_editor_property("text_material", text_mat)
        try:
            c.set_editor_property("cast_shadow", False)
        except Exception:  # noqa: BLE001
            pass
        n += 1
    log(f"signs: {n} lit invented-name text signs facing the city")


# ------------------------------------------------------------------ run
def run():
    # the real palm mesh, when present (its bounds give the scale for a target height); fallback otherwise
    if unreal.EditorAssetLibrary.does_asset_exist(PALM_PATH):
        PALM_SM[0] = unreal.load_asset(PALM_PATH)
        if PALM_SM[0] is not None:
            bb = PALM_SM[0].get_bounding_box()
            h = bb.max.z - bb.min.z
            if h > 10.0:
                PALM_H[0] = h
            log(f"palm mesh {PALM_PATH}: {PALM_H[0]:.0f} cm tall at scale 1")
    if PALM_SM[0] is None:
        log(f"palm mesh {PALM_PATH} not loaded: built fallback palms (trunk + fronds) will be used")

    prior = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in prior:
        ea.destroy_actor(a)
    log(f"destroyed {len(prior)} old fwepx_ actors (only fwepx_ actors are ever destroyed; nothing is hidden)")

    build_materials()
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)

    segs = sample_segments(clear)
    log("segment tops: " + ", ".join(f"{s.y0:.0f}:{s.top:.0f}" if s.top is not None else f"{s.y0:.0f}:none" for s in segs))

    for seg in segs:
        build_segment(clear, seg)

    decks = 0
    for cy, nm in zip(DECK_CENTRES, DECK_NAMES):
        if build_deck(clear, segs, cy, nm):
            decks += 1
    beaches = 0
    for cy, nm in zip(BEACH_CENTRES, BEACH_NAMES):
        if build_beach(clear, segs, cy, nm):
            beaches += 1
    log(f"decks built: {decks}/4, beaches built: {beaches}/3, workable segments: "
        f"{sum(1 for s in segs if s.top is not None)}/{len(segs)}")

    ka, ni = BT.flush()
    bump("instances", ni)
    log(f"made {ni} instances in {ka} instanced actors")
    spawn_lights()
    spawn_texts()
    counts = ", ".join(f"{k}={CNT.get(k, 0)}" for k in sorted(CNT))
    log("counts: " + counts)
    log("done: stepped seawall + 10 m promenade along x -101000 (y -97000..-7000), 4 sunset decks, 3 pocket beaches")


try:
    run()
except Exception as e:  # noqa: BLE001
    L.append(f"FAILED: {e} {traceback.format_exc()[-1800:]}")
unreal.log("FWE PROMENADE " + " | ".join(L[-14:]))
try:
    with open(LOG, "w", encoding="utf-8") as _f:
        _f.write(chr(10).join(L))
except Exception:  # noqa: BLE001
    pass
