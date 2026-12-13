"""867 par_market_food_halls_waterfront (label prefix pwfhx_, folder City/Paradise/WaterfrontFoodHalls).

SWARM.md table row 867, word for word:
    "Waterfront food halls: glass halls on the quay with counters, long shared
    tables and an outdoor deck | `pwfhx_` | `City/Paradise/WaterfrontFoodHalls` |  | open"

Governing section "Passes on 790-834 and paradise layer 9 (838-880, Dec 13)",
word for word in substance: "861-880 are add-only hangouts for every family, with
the same rules as 739-758: own prefix and folder, `city_clear.Clearance` before
every piece, stand on `clear.ground(x, y)`, skip and log where that finds
nothing, invented names, no people, no real brands, no browns on furniture,
never Ryan's tower, clear of every earlier job's pieces. ... Anything in the
bay stays clear of every boat lane. Every RULES.md pass holds. No final pass."
Plus the City build-out rules in RULES.md (additions only; one Clearance at the
start, check before placing, claim after; stand on traced ground, never a
guessed height; never save; destroy only your own prefix) and Ryan's Dec 13
utopia rule, word for word: "We need to remember this needs to be utopia. Tons
of places to hang out like clubs, bars, pubs, lounges rooftop views (like
Athens!). Dubai + Vegas + Miami + bougie Chicago + Rodeo drive + Hawaii
paradise ... all loaded with places to hang out and enjoy the ambiance of that
place while talking to others. This is a virtual world!" Two glass food halls
on the quay, counters along the back wall, long shared tables inside and out,
is exactly that layer.

What it builds and where (runtime-checked, nothing guessed in advance): ONE
quay-side food-hall terrace, 56 m along the shore x 24 m deep, on a raised
stone platform (top 85 cm over the highest traced ground under it, plinth
skirt buried below the lowest trace): paver slabs, a grey composite outdoor
deck along the bay edge, two glass halls (25 x 12.6 m, 4.3 m to the flat roof
slab with overhang, clerestory band, skylight strips and small roof plant):
white steel columns with base/capital plates, full-height glass front with a
sliding-door centre bay, glass end walls (door in each inner end wall), battened
white back wall, three food counters per hall (stone tops, lit shelf rows with
jars/crates/bottles, counter props, invented name signs), two long shared
tables with benches per hall, menu boards, fascia signs on both faces ("THE
SALT HALL" / "THE EMBER HALL"); between the halls an entry gap with a lit
"QUAY FOOD HALLS" gantry facing in and out; on the outdoor deck three shared
tables under a slatted pergola with festoon strings, planters, bins and globe
lamps; railings along the bay edge, stone steps down at the inland centre
entry and at both shore ends. Warm shadowless point lights (7). Counters,
tables, benches stand on the paver top (lz 5) or the deck top (lz 6), never
coplanar with a surface below.

Site search: candidates are tried in order and the first that passes every
check wins and is claimed; if none passes, nothing is built.
  1. West quay: terrace on the flat plaza east of Ryan's tower plaza
     (tower_city_bay plaza_east, x 1560..5600), centre x 3350, yaw -90 (local
     +lx runs south along the shore, local +ly east toward the bay), centre y
     2400, 1600, 800, 0, -400 (terrace y always inside the plaza strip).
  2. South quay: terrace on the empty flat lot south of Bay Drive
     (x 23000/25400/27500, y -14200, yaw 0, bay side north), clear of the road
     by 150 cm and checked against the River Walk keep-out.
Every candidate is refused, with the reason logged, when the traced ground
grid under the terrace is missing anywhere or spreads more than 80 cm, when
any sample is inside the River Walk keep-out, when the footprint touches the
Bay Drive rectangle, or when city_clear reports the terrace, either hall, or
the gantry box blocked (real obstacles, margin 50 cm, plus an inset copy at
margin 0; vegetation is NOT cleared, so a tree or palm in the way refuses the
spot). Ryan's tower plaza is protected inside city_clear itself. Both sites
are on dry land: nothing is built on water, in a boat lane, or over the bay.

Materials: existing mats only where they exist (verified under
unreal/Content/ on this branch and re-checked at run time before any pwfhx_
actor is destroyed, so a missing asset leaves a previous build intact), plus
eight new flat mats in /Game/City/Paradise/WaterfrontFoodHalls (two grey deck
tones, three stall accents, menu green, cream and fruit food props). No
browns. Instanced: one ISM actor per part+material.
Safety: the ONLY actors ever destroyed are pwfhx_* from a previous run of
this script; nothing existing is moved, hidden, re-materialled or deleted,
and nothing is hidden by this job.

Run in the live editor (PC session only):
    py "Scripts/par_market_food_halls_waterfront.py"
Log: par_market_food_halls_waterfront.txt next to this script. Never saves.
Safe to re-run. Units are cm, z is up.
Model: Muse Ember 1.1 Free
"""

import math
import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else None
if HERE and HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "pwfhx_"
FOLDER = "City/Paradise/WaterfrontFoodHalls"
GAME = "/Game/City/Paradise/WaterfrontFoodHalls"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt" if "__file__" in globals() else None

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

# Terrace plan (local frame, lz 0 = platform top). lx runs along the shore,
# ly runs inland (-) to bay side (+). Paver top is lz 5, deck top lz 6: every
# piece stands on one of those, never coplanar with the surface below.
TERR_LX = 2800.0                 # terrace half length along shore (56 m total)
TERR_LY0, TERR_LY1 = -400.0, 2000.0
DECK_LY0, DECK_LY1 = 1420.0, 1980.0
BASE = 5.0                       # furniture base on pavers
DBASE = 6.0                      # furniture base on the outdoor deck
PLATFORM_LIFT = 85.0             # platform top over highest traced ground
FLAT_TOL = 80.0                  # max traced ground spread under the terrace
HEADROOM = 620.0                 # clearance box top over platform (roof plant 560)

HALL_CX = (-1450.0, 1450.0)      # hall centres along lx
HALL_HX = 1250.0                 # hall half length (25 m)
HALL_LY0, HALL_LY1 = 120.0, 1380.0
HALL_NAMES = ("THE SALT HALL", "THE EMBER HALL")
COUNTERS = (                     # per hall: (rel lx centre, invented name, accent mat key)
    (-780.0, "COPPER SKEWER", "coral"),
    (0.0, "MANGO TABLE", "teal"),
    (780.0, "SALT & LIME", "amber"),
)
COUNTERS_B = (
    (-780.0, "BAO & BROTH", "teal"),
    (0.0, "CRISP CATCH", "coral"),
    (780.0, "FIG & FERN", "amber"),
)

# Bay Drive (tower_city_bay road_bay_drive): no candidate footprint may touch
# it, grown by 150 cm. The west candidates are far from it; the south ones sit
# south of it on purpose.
BAY_DRIVE = (6100.0, 24000.0, -11900.0, -10300.0)
ROAD_GROW = 150.0

CANDIDATES = (
    ("west quay", 3350.0, 2400.0, -90.0),
    ("west quay", 3350.0, 1600.0, -90.0),
    ("west quay", 3350.0, 800.0, -90.0),
    ("west quay", 3350.0, 0.0, -90.0),
    ("west quay", 3350.0, -400.0, -90.0),
    ("south quay", 23000.0, -14200.0, 0.0),
    ("south quay", 25400.0, -14200.0, 0.0),
    ("south quay", 27500.0, -14200.0, 0.0),
)

# Reused assets (every path verified under unreal/Content/ on this branch).
REUSED = {
    "steel": "/Game/Bay/M_Bay_Steel",
    "white": "/Game/Bay/M_Bay_BoatWhite",
    "stone": "/Game/Bay/MI_Bay_StoneWhite",
    "black": "/Game/Materials/Exterior/M_Ext_Black",
    "brush": "/Game/City/StreetLife/M_Lifex_BrushedSteel",
    "bulb": "/Game/City/StreetLife/M_Lifex_BulbWarm",
    "glowwarm": "/Game/City/Signage/M_SGN_GlowWarm",
    "darkmetal": "/Game/City/Furniture/M_Furn_DarkMetal",
    "concrete": "/Game/City/Plazas/M_PLZ_Concrete",
    "plzwhite": "/Game/City/Plazas/M_PLZ_White",
    "glass": "/Game/City/Storefronts/M_SF_Glass",
    "tealglass": "/Game/Bay/MI_Bay_GlassTeal",
    "pave": "/Game/City/StreetLife/M_Lifex_PaverField",
    "paveborder": "/Game/City/StreetLife/M_Lifex_PaverBorder",
    "tabletop": "/Game/City/StreetLife/M_Lifex_TableTop",
    "leaf": "/Game/Bay/ParkDetail/MI_ParkX_Leaf_plane",
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

L = []
CNT = {}
TEXTS = []            # (label, text, x, y, z, yaw, size)
LIGHTS = []           # (label, x, y, z, intensity, radius)
MAT = {}
CLEAR = None


def log(msg):
    L.append(str(msg))
    print("[pwfhx] " + str(msg))


def bump(key, n=1):
    CNT[key] = CNT.get(key, 0) + n


def xform(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(float(x), float(y), float(z)),
                            unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)),
                            unreal.Vector(float(sx), float(sy), float(sz)))


def frame_pt(ox, oy, yaw, lx, ly):
    c = math.cos(math.radians(yaw))
    s = math.sin(math.radians(yaw))
    return (ox + c * lx - s * ly, oy + s * lx + c * ly)


def world_aabb(ox, oy, yaw, lx0, lx1, ly0, ly1, z0, z1):
    pts = [frame_pt(ox, oy, yaw, lx, ly) for lx in (lx0, lx1) for ly in (ly0, ly1)]
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return (min(xs), max(xs), min(ys), max(ys), z0, z1)


def rects_overlap(a, b):
    return a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]


# ------------------------------------------------------------------ instancing
_sds = [None]


def ism_actor(label, sm, mat, transforms, shadow=True):
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    if sm is None:
        raise RuntimeError("mesh for %s did not load" % label)
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(label if label.startswith(P) else P + label)
    a.set_folder_path(FOLDER)
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(
        parent_handle=root, new_class=unreal.InstancedStaticMeshComponent, blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(
        so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for m_ in comp.get_materials():
        if m_ is not None:
            mel.set_base_material_usage(m_.get_base_material(),
                                        unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


class Batch:
    """Queues instances per part key (one mesh + one material per key)."""

    def __init__(self):
        self.q = {}

    def add(self, key, mesh, mat, t, shadow=True):
        e = self.q.setdefault(key, [mesh, mat, [], shadow])
        if e[0] is not mesh and e[0] != mesh:
            raise ValueError("pwfhx part %s mixes meshes" % key)
        if e[1] is not mat:
            raise ValueError("pwfhx part %s mixes materials" % key)
        e[2].append(t)

    def snapshot(self):
        return {k: len(v[2]) for k, v in self.q.items()}

    def rollback(self, snap):
        for k in list(self.q):
            if k not in snap:
                del self.q[k]
            else:
                del self.q[k][2][snap[k]:]

    def flush(self):
        actors = instances = 0
        for key in sorted(self.q):
            mesh, mat, ts, shadow = self.q[key]
            if not ts:
                continue
            ism_actor(P + key, mesh, mat, ts, shadow)
            actors += 1
            instances += len(ts)
            log("actor %s%s: %d instances" % (P, key, len(ts)))
        self.q = {}
        return actors, instances


class Frame:
    """Local frame: origin (ox, oy), yaw degrees, lz up from the platform top.
    Local +lx runs along the shore, +ly toward the bay."""

    def __init__(self, bt, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = bt, ox, oy, oz, yaw
        self.c = math.cos(math.radians(yaw))
        self.s = math.sin(math.radians(yaw))

    def pt(self, lx, ly):
        return (self.ox + self.c * lx - self.s * ly,
                self.oy + self.s * lx + self.c * ly)

    def pt3(self, lx, ly, lz):
        x, y = self.pt(lx, ly)
        return (x, y, self.oz + lz)

    def boxr(self, key, mat_key, lx0, lx1, ly0, ly1, lz0, lz1, shadow=True):
        lx0, lx1 = sorted((lx0, lx1))
        ly0, ly1 = sorted((ly0, ly1))
        lz0, lz1 = sorted((lz0, lz1))
        sx, sy, sz = lx1 - lx0, ly1 - ly0, lz1 - lz0
        if min(sx, sy, sz) < 0.5:
            bump("degenerate_skipped")
            return
        x, y = self.pt((lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0)
        self.b.add(key, CUBE, MAT[mat_key],
                   xform(x, y, self.oz + (lz0 + lz1) / 2.0, yaw=self.yaw,
                         sx=sx / 100.0, sy=sy / 100.0, sz=sz / 100.0), shadow)

    def boxc(self, key, mat_key, lx, ly, lz, sx, sy, sz, dyaw=0.0, shadow=True):
        if min(sx, sy, sz) < 0.5:
            bump("degenerate_skipped")
            return
        x, y = self.pt(lx, ly)
        self.b.add(key, CUBE, MAT[mat_key],
                   xform(x, y, self.oz + lz, yaw=self.yaw + dyaw,
                         sx=sx / 100.0, sy=sy / 100.0, sz=sz / 100.0), shadow)

    def cylv(self, key, mat_key, lx, ly, lz0, lz1, r, shadow=True):
        if lz1 - lz0 < 0.5 or r < 0.5:
            bump("degenerate_skipped")
            return
        x, y = self.pt(lx, ly)
        self.b.add(key, CYL, MAT[mat_key],
                   xform(x, y, self.oz + (lz0 + lz1) / 2.0, yaw=self.yaw,
                         sx=r / 50.0, sy=r / 50.0, sz=abs(lz1 - lz0) / 100.0), shadow)

    def ell(self, key, mat_key, lx, ly, lz, rx, ry, rz, dyaw=0.0, shadow=True):
        x, y = self.pt(lx, ly)
        self.b.add(key, SPHERE, MAT[mat_key],
                   xform(x, y, self.oz + lz, yaw=self.yaw + dyaw,
                         sx=2.0 * rx / 100.0, sy=2.0 * ry / 100.0, sz=2.0 * rz / 100.0), shadow)

    def seg(self, key, mat_key, p0, p1, r, shadow=True):
        a = self.pt3(*p0)
        b = self.pt3(*p1)
        dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1.0 or r < 0.4:
            bump("degenerate_skipped")
            return
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self.b.add(key, CYL, MAT[mat_key],
                   xform((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0, (a[2] + b[2]) / 2.0,
                         yaw=yaw, pitch=pitch, sx=r / 50.0, sy=r / 50.0, sz=ln / 100.0), shadow)


def add_text(f, label, text, lx, ly, lz, face_deg, size):
    """face_deg: 0 = +lx along shore, 90 = +ly (bay side), -90 = inland."""
    x, y = f.pt(lx, ly)
    TEXTS.append(("%02d_%s" % (len(TEXTS), label), text, x, y, f.oz + lz, f.yaw + face_deg, size))
    bump("signs")


def add_light(f, label, lx, ly, lz, intensity, radius):
    x, y = f.pt(lx, ly)
    LIGHTS.append((label, x, y, f.oz + lz, intensity, radius))
    bump("lights")


# ------------------------------------------------------------------ materials
_pos = [0]


def _node(mat, cls):
    _pos[0] += 1
    return mel.create_material_expression(mat, cls, -1200 + (_pos[0] % 10) * 140, (_pos[0] // 10) * 120)


def _const3(mat, rgb):
    e = _node(mat, unreal.MaterialExpressionConstant3Vector)
    e.set_editor_property("constant", unreal.LinearColor(float(rgb[0]), float(rgb[1]), float(rgb[2]), 1.0))
    return e


def _const(mat, value):
    e = _node(mat, unreal.MaterialExpressionConstant)
    e.set_editor_property("r", float(value))
    return e


def make_mat(name, rgb, rough=0.8, metal=0.0, emit=0.0):
    path = "%s/%s" % (GAME, name)
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, GAME, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError("could not create material %s" % path)
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as ex:  # noqa: BLE001
        log("material %s: used_with_instanced_static_meshes not set (%s)" % (name, ex))
    mel.connect_material_property(_const3(m, rgb), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(_const(m, rough), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(_const(m, metal), "", MP.MP_METALLIC)
    if emit:
        mel.connect_material_property(_const3(m, (rgb[0] * emit, rgb[1] * emit, rgb[2] * emit)), "",
                                      MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def build_materials():
    """Load every reused material (raise before anything is destroyed when one
    is missing), then make the eight new flat mats in this job's folder."""
    for key, path in REUSED.items():
        if not unreal.EditorAssetLibrary.does_asset_exist(path):
            raise RuntimeError("reused material missing: %s (%s)" % (key, path))
        MAT[key] = unreal.load_asset(path)
        if MAT[key] is None:
            raise RuntimeError("reused material did not load: %s" % path)
        bump("materials_reused")
    for mesh in (CUBE, CYL, SPHERE):
        if unreal.load_asset(mesh) is None:
            raise RuntimeError("engine mesh missing: %s" % mesh)
    if not unreal.EditorAssetLibrary.does_asset_exist(TEXT_MAT):
        raise RuntimeError("text material missing: %s" % TEXT_MAT)
    # Grey composite decking (no brown wood), stall accents, menu green, food.
    MAT["deck_a"] = make_mat("M_Pwfhx_DeckA", (0.40, 0.41, 0.43), rough=0.85)
    MAT["deck_b"] = make_mat("M_Pwfhx_DeckB", (0.30, 0.31, 0.33), rough=0.85)
    MAT["coral"] = make_mat("M_Pwfhx_Coral", (0.48, 0.15, 0.11), rough=0.6)
    MAT["teal"] = make_mat("M_Pwfhx_Teal", (0.07, 0.33, 0.34), rough=0.6)
    MAT["amber"] = make_mat("M_Pwfhx_Amber", (0.55, 0.32, 0.09), rough=0.6)
    MAT["menu"] = make_mat("M_Pwfhx_Menu", (0.05, 0.13, 0.11), rough=0.5)
    MAT["cream"] = make_mat("M_Pwfhx_Cream", (0.82, 0.79, 0.70), rough=0.8)
    MAT["fruit"] = make_mat("M_Pwfhx_Fruit", (0.50, 0.62, 0.12), rough=0.5)
    bump("materials_made", 8)
    log("materials: %d reused from main, 8 made in %s" % (CNT.get("materials_reused", 0), GAME))


# ------------------------------------------------------------------ text/lights
def spawn_texts():
    n = 0
    for label, words, x, y, z, yaw, size in TEXTS:
        try:
            a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                           unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
            c = a.text_render
            try:
                c.set_editor_property("text", words)
            except Exception:  # noqa: BLE001
                c.set_text(words)
            c.set_editor_property("world_size", float(size))
            try:
                c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
                c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
            except Exception as ex:  # noqa: BLE001
                log("text alignment not set for %s: %s" % (label, ex))
            try:
                c.set_editor_property("cast_shadow", False)
            except Exception:  # noqa: BLE001
                pass
            if unreal.EditorAssetLibrary.does_asset_exist(TEXT_MAT):
                try:
                    c.set_editor_property("text_material", unreal.load_asset(TEXT_MAT))
                except Exception as ex:  # noqa: BLE001
                    log("text material not set for %s: %s" % (label, ex))
            a.set_actor_label(P + label)
            a.set_folder_path(FOLDER + "/Text")
            n += 1
        except Exception as ex:  # noqa: BLE001
            log("text %s not made: %s" % (label, ex))
    log("texts: %d" % n)


def spawn_lights():
    n = 0
    for label, x, y, z, inten, rad in LIGHTS:
        try:
            a = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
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
        except Exception as ex:  # noqa: BLE001
            log("light %s not made: %s" % (label, ex))
    log("lights: %d" % n)


# ------------------------------------------------------------------ site search
def check_candidate(tag, ox, oy, yaw):
    """(True, (gz_min, gz_max)) when a terrace at (ox, oy, yaw) fits, else
    (False, reason). Ground is traced, never guessed; the platform top of the
    winning site is gz_max + PLATFORM_LIFT."""
    samples = []
    for lx in (-2600.0, -1300.0, 0.0, 1300.0, 2600.0):
        for ly in (-200.0, 400.0, 1000.0, 1600.0, 1900.0):
            samples.append(frame_pt(ox, oy, yaw, lx, ly))
    zs = []
    for (x, y) in samples:
        z = CLEAR.ground(x, y, -2600.0)
        if z is None:
            return False, "no ground traced at (%.0f, %.0f)" % (x, y)
        zs.append(z)
    gz_lo, gz_hi = min(zs), max(zs)
    if gz_hi - gz_lo > FLAT_TOL:
        return False, "ground %.1f..%.1f spreads %.0f cm (over %.0f)" % (
            gz_lo, gz_hi, gz_hi - gz_lo, FLAT_TOL)
    if RWK is not None:
        for (x, y) in samples:
            why = RWK.rw_keepout_why(x, y)
            if why:
                return False, "inside the River Walk keep-out (%s) at (%.0f, %.0f)" % (
                    "+".join(why), x, y)
    oz = gz_hi + PLATFORM_LIFT
    foot = world_aabb(ox, oy, yaw, -2980.0, 2980.0, -480.0, 2020.0, gz_lo - 200.0, oz + HEADROOM)
    road = (BAY_DRIVE[0] - ROAD_GROW, BAY_DRIVE[1] + ROAD_GROW,
            BAY_DRIVE[2] - ROAD_GROW, BAY_DRIVE[3] + ROAD_GROW)
    if rects_overlap(foot, road):
        return False, "footprint touches Bay Drive (grown %.0f cm)" % ROAD_GROW
    checks = [
        ("terrace footprint", foot, 50.0),
        ("terrace inset", world_aabb(ox, oy, yaw, -2870.0, 2870.0, -400.0, 1940.0,
                                     gz_lo - 200.0, oz + HEADROOM), 0.0),
    ]
    for cx in HALL_CX:
        checks.append(("hall at lx %.0f" % cx,
                       world_aabb(ox, oy, yaw, cx - HALL_HX - 120.0, cx + HALL_HX + 120.0,
                                  HALL_LY0 - 120.0, HALL_LY1 + 120.0, oz, oz + HEADROOM), 50.0))
    checks.append(("entry gantry",
                   world_aabb(ox, oy, yaw, -380.0, 380.0, -400.0, -300.0, oz, oz + 360.0), 50.0))
    for (what, b, margin) in checks:
        if not CLEAR.is_clear(b[0], b[1], b[2], b[3], b[4], b[5], margin=margin,
                              what="candidate %s (%s) %s" % (tag, "%.0f, %.0f" % (ox, oy), what)):
            return False, "%s blocked (see skip line above)" % what
    return True, (gz_lo, gz_hi)


def claim_site(ox, oy, yaw, gz_lo, oz):
    def claim(lx0, lx1, ly0, ly1, z0, z1):
        b = world_aabb(ox, oy, yaw, lx0, lx1, ly0, ly1, z0, z1)
        CLEAR.claim(b[0], b[1], b[2], b[3], b[4], b[5])
    claim(-2980.0, 2980.0, -480.0, 2020.0, gz_lo - 200.0, oz + HEADROOM)
    for cx in HALL_CX:
        claim(cx - HALL_HX - 120.0, cx + HALL_HX + 120.0, HALL_LY0 - 120.0, HALL_LY1 + 120.0,
              oz, oz + HEADROOM)


# ------------------------------------------------------------------ terrace + deck
def _plank_tone(row_i, seg_i):
    return "deck_b" if (row_i * 37 + seg_i * 17) % 11 < 2 else "deck_a"


def plank_field(f, lx0, lx1, ly0, ly1, top_lz, seg_len):
    """Deck planks: ~28 cm boards on a 30 cm pitch, 2 cm gaps, butt-jointed
    every seg_len along lx with the joint staggered per row."""
    span = ly1 - ly0
    n = max(1, int(round(span / 30.0)))
    step = span / n
    width = step - 2.0
    seg_i_len = int(seg_len)
    for i in range(n):
        y0 = ly0 + i * step + 1.0
        offset = (i * 137) % seg_i_len
        first = float(seg_len - offset) if offset else float(seg_len)
        cur = lx0
        seg_i = 0
        flen = first
        while cur < lx1 - 1.0:
            end = min(lx1, cur + flen)
            if end - (cur + 1.0) > 4.0:
                tone = _plank_tone(i, seg_i)
                f.boxr("plank_" + tone, tone, cur + 1.0, end - 1.0, y0, y0 + width,
                       top_lz - 9.0, top_lz, shadow=False)
                bump("planks")
            cur = end
            seg_i += 1
            flen = float(seg_len)


def build_terrace(f):
    # Plinth skirt buried below the lowest traced ground, solid platform top
    # at lz -6..0, paver slabs on top (lz 0..5) with 4 cm gaps.
    f.boxr("platform", "concrete", -TERR_LX, TERR_LX, TERR_LY0, TERR_LY1, -260.0, -6.0, shadow=False)
    f.boxr("platform_edge", "paveborder", -TERR_LX, TERR_LX, TERR_LY0, TERR_LY0 + 30.0, -6.0, 5.0,
           shadow=False)
    f.boxr("platform_edge", "paveborder", -TERR_LX, TERR_LX, TERR_LY1 - 30.0, TERR_LY1, -6.0, 5.0,
           shadow=False)
    for side in (-1.0, 1.0):
        ex0, ex1 = sorted((side * TERR_LX - 30.0, side * TERR_LX))
        f.boxr("platform_edge", "paveborder", ex0, ex1, TERR_LY0, TERR_LY1, -6.0, 5.0, shadow=False)
    lx = -TERR_LX + 34.0
    while lx < TERR_LX - 34.0:
        lx1 = min(lx + 196.0, TERR_LX - 34.0)
        ly = TERR_LY0 + 34.0
        while ly < TERR_LY1 - 34.0:
            ly1 = min(ly + 96.0, TERR_LY1 - 34.0)
            if ly < DECK_LY0 - 20.0:   # no pavers under the deck planks
                f.boxr("paver", "pave", lx + 2.0, lx1 - 2.0, ly + 2.0, ly1 - 2.0, 0.0, BASE, shadow=False)
                bump("pavers")
            ly += 100.0
        lx += 200.0
    # Outdoor deck along the bay edge: dark substrate, grey planks on top at
    # lz 6 (1 cm proud of the pavers, never coplanar), edge fascia.
    f.boxr("deck_sub", "black", -TERR_LX + 34.0, TERR_LX - 34.0, DECK_LY0 + 8.0, DECK_LY1 - 8.0,
           -40.0, -3.0, shadow=False)
    f.boxr("deck_fascia", "deck_b", -TERR_LX, TERR_LX, DECK_LY1 - 8.0, DECK_LY1, -40.0, -3.0)
    plank_field(f, -TERR_LX + 34.0, TERR_LX - 34.0, DECK_LY0, DECK_LY1, DBASE, 900.0)
    # Steps down: inland centre entry (between the halls) and both shore ends.
    # Solid stone treads from buried feet; tread tops 28/57 below the platform.
    for (lx0, lx1) in ((-350.0, 350.0),):
        f.boxr("step", "stone", lx0, lx1, TERR_LY0 - 28.0, TERR_LY0, -260.0, -28.0)
        f.boxr("step", "stone", lx0, lx1, TERR_LY0 - 56.0, TERR_LY0 - 28.0, -260.0, -57.0)
        bump("steps", 2)
    for side in (-1.0, 1.0):
        e = side * TERR_LX
        f.boxr("step_end", "stone", min(e, e + side * 28.0), max(e, e + side * 28.0),
               400.0, 1600.0, -260.0, -28.0)
        f.boxr("step_end", "stone", min(e + side * 28.0, e + side * 56.0),
               max(e + side * 28.0, e + side * 56.0), 400.0, 1600.0, -260.0, -57.0)
        bump("steps", 2)
    log("terrace: platform 56 x 24 m over traced ground, pavers, bay deck with grey planks, steps")


def build_railing(f):
    ly = DECK_LY1 - 35.0   # clear of the pergola posts at ly 1920
    n = max(1, int(round((2 * TERR_LX - 200.0) / 180.0)))
    for i in range(n + 1):
        lx = -TERR_LX + 100.0 + (2 * TERR_LX - 200.0) * i / n
        f.cylv("rail_post", "steel", lx, ly, DBASE, DBASE + 105.0, 4.0)
    f.boxr("rail_top", "steel", -TERR_LX + 100.0, TERR_LX - 100.0, ly - 3.5, ly + 3.5,
           DBASE + 105.0, DBASE + 112.0)
    f.boxr("rail_mid", "steel", -TERR_LX + 100.0, TERR_LX - 100.0, ly - 3.0, ly + 3.0,
           DBASE + 55.0, DBASE + 61.0)
    bump("rail_posts", n + 1)
    log("railing: bay edge of the outdoor deck, posts every ~1.8 m")


# ------------------------------------------------------------------ furniture
def shared_table(f, lx, ly, base, half_len=560.0):
    """Long shared table: stone top on a dark panel base, benches both long
    sides, a small lantern and bowl on top."""
    f.boxr("table_top", "tabletop", lx - half_len, lx + half_len, ly - 60.0, ly + 60.0,
           base + 74.0, base + 82.0)
    f.boxr("table_base", "darkmetal", lx - half_len + 60.0, lx + half_len - 60.0,
           ly - 30.0, ly + 30.0, base, base + 74.0)
    for side in (-1.0, 1.0):
        by = ly + side * 95.0
        f.boxr("bench_top", "deck_b", lx - half_len + 40.0, lx + half_len - 40.0,
               by - 20.0, by + 20.0, base + 44.0, base + 52.0)
        for off in (-half_len + 90.0, half_len - 90.0):
            f.boxr("bench_leg", "darkmetal", lx + off - 6.0, lx + off + 6.0,
                   by - 14.0, by + 14.0, base, base + 44.0)
    f.cylv("table_bowl", "cream", lx, ly, base + 82.0, base + 90.0, 18.0)
    for off in (-half_len + 70.0, half_len - 70.0):
        f.ell("table_lantern", "bulb", lx + off, ly, base + 93.0, 9.0, 9.0, 11.0, shadow=False)
    bump("tables")


def planter(f, lx, ly, base, w=120.0, d=120.0):
    f.boxr("planter_box", "concrete", lx - w / 2.0, lx + w / 2.0, ly - d / 2.0, ly + d / 2.0,
           base, base + 55.0)
    f.boxr("planter_soil", "black", lx - w / 2.0 + 8.0, lx + w / 2.0 - 8.0,
           ly - d / 2.0 + 8.0, ly + d / 2.0 - 8.0, base + 46.0, base + 53.0, shadow=False)
    for (dx, dy, dz, r) in ((-28.0, -18.0, 88.0, 33.0), (24.0, 14.0, 94.0, 30.0),
                            (0.0, 26.0, 108.0, 25.0), (-14.0, 28.0, 80.0, 23.0),
                            (28.0, -24.0, 82.0, 22.0)):
        f.ell("shrub", "leaf", lx + dx * w / 120.0, ly + dy * d / 120.0, base + dz, r, r * 0.85,
              r * 0.8)
    bump("planters")


def litter_bin(f, lx, ly, base):
    f.cylv("bin_body", "darkmetal", lx, ly, base, base + 78.0, 26.0)
    f.cylv("bin_rim", "steel", lx, ly, base + 78.0, base + 86.0, 28.0)
    f.boxr("bin_slot", "black", lx - 26.0, lx + 26.0, ly - 4.0, ly + 4.0,
           base + 58.0, base + 70.0, shadow=False)
    bump("bins")


def globe_lamp(f, lx, ly, base):
    f.cylv("lamp_base", "darkmetal", lx, ly, base, base + 14.0, 17.0)
    f.cylv("lamp_post", "black", lx, ly, base + 14.0, base + 306.0, 6.0)
    f.cylv("lamp_collar", "darkmetal", lx, ly, base + 298.0, base + 310.0, 9.0)
    f.ell("lamp_globe", "bulb", lx, ly, base + 322.0, 17.0, 17.0, 19.0, shadow=False)
    f.cylv("lamp_cap", "darkmetal", lx, ly, base + 338.0, base + 344.0, 23.0)
    bump("lamps")


# ------------------------------------------------------------------ halls
COL_DELTAS = (-1250.0, -750.0, -250.0, 250.0, 750.0, 1250.0)
BAY_CENTRES = (-1000.0, -500.0, 0.0, 500.0, 1000.0)


def hall_columns(f, cx):
    for rel in COL_DELTAS:
        for ly in (135.0, 1365.0):
            f.boxc("hall_column", "white", cx + rel, ly, BASE + 184.0, 20.0, 20.0, 367.0)
            f.boxc("hall_col_base", "brush", cx + rel, ly, BASE + 4.0, 34.0, 34.0, 8.0)
            f.boxc("hall_col_cap", "brush", cx + rel, ly, BASE + 360.0, 30.0, 30.0, 12.0)
    for rel in (-HALL_HX, HALL_HX):
        f.boxc("hall_column", "white", cx + rel, 750.0, BASE + 184.0, 20.0, 20.0, 367.0)
        f.boxc("hall_col_base", "brush", cx + rel, 750.0, BASE + 4.0, 34.0, 34.0, 8.0)
        f.boxc("hall_col_cap", "brush", cx + rel, 750.0, BASE + 360.0, 30.0, 30.0, 12.0)
    bump("hall_columns", 14)


def hall_glass_front(f, cx):
    # Front wall (bay side, ly 1370): sill, header, panes between columns.
    # The centre bay is the entrance: two door panels slid outboard of the
    # adjacent panes.
    f.boxr("hall_sill", "darkmetal", cx - HALL_HX, cx + HALL_HX, 1362.0, 1378.0, BASE, BASE + 20.0)
    f.boxr("hall_header", "darkmetal", cx - HALL_HX, cx + HALL_HX, 1362.0, 1378.0,
           BASE + 345.0, BASE + 367.0)
    for rel in BAY_CENTRES:
        if rel == 0.0:
            continue
        f.boxr("hall_glass", "glass", cx + rel - 231.0, cx + rel + 231.0, 1366.0, 1374.0,
               BASE + 20.0, BASE + 345.0, shadow=False)
        bump("glass_panes")
    for sgn in (-1.0, 1.0):
        f.boxr("hall_door", "glass", cx + sgn * 8.0, cx + sgn * 248.0, 1382.0, 1390.0,
               BASE + 20.0, BASE + 345.0, shadow=False)
        for eoff in (12.0, 244.0):
            f.boxc("hall_door_frame", "darkmetal", cx + sgn * eoff, 1386.0, BASE + 182.0,
                   8.0, 8.0, 325.0)
        f.boxc("hall_door_handle", "brush", cx + sgn * 30.0, 1395.0, BASE + 105.0, 6.0, 12.0, 90.0)
    f.boxr("hall_threshold", "darkmetal", cx - 250.0, cx + 250.0, 1360.0, 1400.0,
           BASE, BASE + 6.0, shadow=False)
    bump("hall_doors", 2)


def hall_glass_ends(f, cx, inner_sign):
    # End walls: glass panes in two bays about the mid column. The inner end
    # (facing the centre gap) has its bay-side pane replaced by a slid door.
    for sgn in (-1.0, 1.0):
        ex = cx + sgn * HALL_HX
        f.boxr("hall_sill_end", "darkmetal", ex - 8.0, ex + 8.0, HALL_LY0 + 15.0, HALL_LY1 - 15.0,
               BASE, BASE + 20.0)
        f.boxr("hall_header_end", "darkmetal", ex - 8.0, ex + 8.0, HALL_LY0 + 15.0, HALL_LY1 - 15.0,
               BASE + 345.0, BASE + 367.0)
        panes = [(442.0, 160.0, 725.0), (1075.0, 775.0, 1340.0)]
        for (pc, y0, y1) in panes:
            is_door = (sgn == inner_sign and pc > 750.0)
            if is_door:
                doff = sgn * 14.0
                f.boxr("hall_door_end", "glass", ex + doff - 4.0, ex + doff + 4.0, y0, y1,
                       BASE + 20.0, BASE + 345.0, shadow=False)
                for fy in (y0 + 6.0, y1 - 6.0):
                    f.boxc("hall_door_frame", "darkmetal", ex + doff, fy,
                           BASE + 182.0, 10.0, 8.0, 325.0)
                bump("hall_doors", 1)
            else:
                f.boxr("hall_glass_end", "glass", ex - 4.0, ex + 4.0, y0, y1,
                       BASE + 20.0, BASE + 345.0, shadow=False)
                bump("glass_panes")
    bump("hall_end_walls")


def hall_back_wall(f, cx):
    f.boxr("hall_back", "plzwhite", cx - HALL_HX, cx + HALL_HX, 120.0, 140.0, BASE, BASE + 367.0)
    for rel in range(-1125, 1126, 250):
        f.boxc("hall_batten", "darkmetal", cx + float(rel), 144.0, BASE + 184.0, 12.0, 8.0, 367.0)
    bump("back_battens", 10)


def hall_roof(f, cx, name):
    # Flat slab with overhang, open clerestory band under the front/back
    # edges held by slim posts, two skylight strips, small roof plant.
    f.boxr("hall_roof", "white", cx - HALL_HX - 110.0, cx + HALL_HX + 110.0, 20.0, 1470.0,
           BASE + 390.0, BASE + 425.0)
    # Open clerestory band between header top (BASE+367) and slab underside
    # (BASE+390), held by slim posts on the column lines.
    for rel in COL_DELTAS:
        f.boxc("hall_clere", "brush", cx + rel, 1464.0, BASE + 378.0, 8.0, 8.0, 23.0)
        f.boxc("hall_clere", "brush", cx + rel, 26.0, BASE + 378.0, 8.0, 8.0, 23.0)
    for (y0, y1) in ((430.0, 640.0), (860.0, 1070.0)):
        cy = (y0 + y1) / 2.0
        f.boxr("hall_skylight", "tealglass", cx - 1050.0, cx + 1050.0, y0, y1,
               BASE + 425.0, BASE + 439.0, shadow=False)
        f.boxr("hall_sky_rail", "white", cx - 1060.0, cx + 1060.0, y0 - 9.0, y0 + 1.0,
               BASE + 425.0, BASE + 441.0)
        f.boxr("hall_sky_rail", "white", cx - 1060.0, cx + 1060.0, y1 - 1.0, y1 + 9.0,
               BASE + 425.0, BASE + 441.0)
        for rel in (-700.0, -350.0, 0.0, 350.0, 700.0):
            f.boxc("hall_sky_bar", "white", cx + rel, cy, BASE + 433.0, 14.0, y1 - y0, 16.0)
    # Roof plant behind the back parapet line, clear of the skylights.
    f.boxr("roof_plant", "darkmetal", cx - 1150.0, cx - 900.0, 180.0, 340.0,
           BASE + 425.0, BASE + 510.0)
    f.cylv("roof_vent", "brush", cx - 1025.0, 260.0, BASE + 510.0, BASE + 555.0, 28.0)
    f.cylv("roof_vent_cap", "darkmetal", cx - 1025.0, 260.0, BASE + 555.0, BASE + 563.0, 36.0)
    f.boxr("roof_plant2", "brush", cx + HALL_HX - 300.0, cx + HALL_HX - 100.0, 1150.0, 1300.0,
           BASE + 425.0, BASE + 475.0)
    # Fascia sign panels on both faces over the clerestory band.
    f.boxr("hall_sign", "black", cx - 520.0, cx + 520.0, 1470.0, 1484.0,
           BASE + 347.0, BASE + 387.0)
    f.boxr("hall_sign_led", "glowwarm", cx - 500.0, cx + 500.0, 1484.0, 1490.0,
           BASE + 347.0, BASE + 353.0, shadow=False)
    add_text(f, "hall_sign", name, cx, 1498.0, BASE + 367.0, 90.0, 40.0)
    f.boxr("hall_sign", "black", cx - 520.0, cx + 520.0, 6.0, 20.0,
           BASE + 347.0, BASE + 387.0)
    f.boxr("hall_sign_led", "glowwarm", cx - 500.0, cx + 500.0, 0.0, 6.0,
           BASE + 347.0, BASE + 353.0, shadow=False)
    add_text(f, "hall_sign", name, cx, -8.0, BASE + 367.0, -90.0, 40.0)
    # Two straps per sign tying the panel to the slab face above it.
    for sgn in (-1.0, 1.0):
        f.boxc("hall_sign_strap", "darkmetal", cx + sgn * 400.0, 1477.0, BASE + 406.0,
               10.0, 14.0, 38.0)
        f.boxc("hall_sign_strap", "darkmetal", cx + sgn * 400.0, 13.0, BASE + 406.0,
               10.0, 14.0, 38.0)
    bump("hall_roofs")


def counter_props(f, lx_c):
    """Props on one counter top (top lz BASE+112, ly about 197)."""
    top = BASE + 112.0
    for off in (-220.0, -120.0):
        f.boxc("tray", "darkmetal", lx_c + off, 197.0, top + 3.0, 56.0, 30.0, 6.0, shadow=False)
        for k in range(3):
            f.seg("skewer", "cream", (lx_c + off - 20.0 + k * 18.0, 188.0, top + 8.0),
                  (lx_c + off - 20.0 + k * 18.0, 206.0, top + 8.0), 1.8, shadow=False)
            f.ell("skewer_bite", "menu", lx_c + off - 20.0 + k * 18.0, 197.0, top + 9.0,
                  7.0, 7.0, 6.0, shadow=False)
    for k in range(2):
        f.cylv("bowl", "cream", lx_c + 60.0, 197.0, top + k * 11.0, top + 11.0 + k * 11.0, 20.0)
    for off in (180.0, 230.0):
        f.cylv("bottle", "tealglass", lx_c + off, 197.0, top, top + 26.0, 6.0)
        f.cylv("bottle", "tealglass", lx_c + off, 197.0, top + 26.0, top + 35.0, 2.3)
    f.cylv("fruitbowl", "darkmetal", lx_c + 290.0, 197.0, top, top + 6.0, 24.0)
    for i, (dx, mk) in enumerate(((-10.0, "fruit"), (8.0, "coral"), (0.0, "fruit"))):
        f.ell("fruit_%s" % mk, mk, lx_c + 290.0 + dx, 197.0, top + 12.0 + (i % 2) * 8.0,
              8.0, 8.0, 8.0, shadow=False)
    bump("counter_props")


def food_counter(f, cx, rel, name, ak):
    """One food counter against the back wall: plinth, stone top, LED edge,
    two stocked shelves above, lit name sign facing the hall."""
    lx_c = cx + rel
    f.boxr("counter_plinth", "black", lx_c - 320.0, lx_c + 320.0, 160.0, 235.0,
           BASE, BASE + 100.0)
    f.boxr("counter_top", "stone", lx_c - 330.0, lx_c + 330.0, 150.0, 245.0,
           BASE + 100.0, BASE + 112.0)
    f.boxr("counter_led", "glowwarm", lx_c - 320.0, lx_c + 320.0, 239.0, 245.0,
           BASE + 92.0, BASE + 99.0, shadow=False)
    for z_top in (BASE + 167.0, BASE + 227.0):
        f.boxr("counter_shelf", "white", lx_c - 300.0, lx_c + 300.0, 140.0, 180.0,
               z_top - 7.0, z_top)
        for j, off in enumerate((-240.0, -120.0, 0.0, 120.0, 240.0)):
            if j % 2 == 0:
                f.cylv("shelf_jar", "tealglass", lx_c + off, 161.0, z_top, z_top + 26.0, 9.0)
            else:
                f.boxc("shelf_crate", "cream", lx_c + off, 161.0, z_top + 12.0, 44.0, 36.0, 24.0)
                f.ell("shelf_produce", "fruit", lx_c + off, 161.0, z_top + 28.0,
                      18.0, 14.0, 8.0, shadow=False)
    # Sign board mounted proud of the back-wall battens (batten face ly 148),
    # text 8 cm in front of its face, above the top shelf's props.
    f.boxr("counter_sign", ak, lx_c - 280.0, lx_c + 280.0, 148.0, 160.0,
           BASE + 275.0, BASE + 325.0)
    add_text(f, "counter", name, lx_c, 168.0, BASE + 300.0, 90.0, 32.0)
    counter_props(f, lx_c)
    bump("counters")


def build_hall(f, cx, counters, name, inner_sign):
    hall_columns(f, cx)
    hall_glass_front(f, cx)
    hall_glass_ends(f, cx, inner_sign)
    hall_back_wall(f, cx)
    hall_roof(f, cx, name)
    for (rel, cname, ak) in counters:
        food_counter(f, cx, rel, cname, ak)
    # Menu boards on the back wall between counters.
    for rel in (-390.0, 390.0):
        f.boxr("menu_board", "menu", cx + rel - 90.0, cx + rel + 90.0, 148.0, 160.0,
               BASE + 145.0, BASE + 210.0)
        f.boxr("menu_led", "glowwarm", cx + rel - 80.0, cx + rel + 80.0, 160.0, 164.0,
               BASE + 203.0, BASE + 208.0, shadow=False)
        bump("menu_boards")
    # Two long shared tables down the hall.
    for ly in (620.0, 1000.0):
        shared_table(f, cx, ly, BASE, half_len=550.0)
    log("hall %s at lx %.0f: columns, glass, roof, 3 counters, 2 shared tables" % (name, cx))
    bump("halls")


# ------------------------------------------------------------------ deck + entry
def build_deck(f):
    # Pergola over the outdoor deck: posts clear of the tables, beams, slats.
    for px in (-2600.0, -900.0, 900.0, 2600.0):
        for py in (1450.0, 1920.0):
            f.boxc("pergola_post", "darkmetal", px, py, DBASE + 147.0, 14.0, 14.0, 294.0)
            f.boxc("pergola_foot", "steel", px, py, DBASE + 4.0, 30.0, 30.0, 8.0)
    for py in (1450.0, 1920.0):
        f.boxr("pergola_beam", "darkmetal", -2700.0, 2700.0, py - 7.0, py + 7.0,
               DBASE + 276.0, DBASE + 294.0)
    lx = -2650.0
    while lx <= 2650.0:
        f.boxr("pergola_slat", "deck_b", lx - 7.0, lx + 7.0, 1440.0, 1930.0,
               DBASE + 294.0, DBASE + 302.0)
        lx += 45.0
    bump("pergola_posts", 8)
    # Three shared tables on the deck, clear of pergola posts.
    for lx in (-1750.0, 0.0, 1750.0):
        shared_table(f, lx, 1700.0, DBASE, half_len=480.0)
    # Festoon strings across the deck between the pergola beams.
    for lx in (-1750.0, 0.0, 1750.0):
        pts = [(lx, 1450.0, DBASE + 286.0), (lx, 1567.0, DBASE + 266.0),
               (lx, 1685.0, DBASE + 258.0), (lx, 1802.0, DBASE + 266.0),
               (lx, 1920.0, DBASE + 286.0)]
        for p0, p1 in zip(pts, pts[1:]):
            f.seg("festoon_wire", "black", p0, p1, 1.6, shadow=False)
        for (bx, by, bz) in pts[1:-1]:
            f.ell("festoon_bulb", "bulb", bx, by, bz - 6.0, 5.0, 5.0, 6.0, shadow=False)
        bump("festoons")
    planter(f, -2550.0, 1700.0, DBASE, 160.0, 120.0)
    planter(f, 2550.0, 1700.0, DBASE, 160.0, 120.0)
    litter_bin(f, -2400.0, 1500.0, DBASE)
    litter_bin(f, 2400.0, 1500.0, DBASE)
    globe_lamp(f, -2620.0, 1860.0, DBASE)
    globe_lamp(f, 2620.0, 1860.0, DBASE)
    log("outdoor deck: pergola, 3 shared tables, festoons, planters, bins, lamps")


def build_entry(f):
    # Lit gantry over the inland centre entry, sign facing both ways.
    for sgn in (-1.0, 1.0):
        f.cylv("gantry_base", "darkmetal", sgn * 330.0, -360.0, BASE, BASE + 12.0, 20.0)
        f.cylv("gantry_post", "white", sgn * 330.0, -360.0, BASE, BASE + 340.0, 9.0)
    f.boxr("gantry_panel", "black", -360.0, 360.0, -372.0, -348.0, BASE + 245.0, BASE + 330.0)
    f.boxr("gantry_trim", "white", -360.0, 360.0, -374.0, -346.0, BASE + 330.0, BASE + 338.0)
    f.boxr("gantry_led", "glowwarm", -340.0, 340.0, -378.0, -372.0, BASE + 250.0, BASE + 256.0,
           shadow=False)
    f.boxr("gantry_led", "glowwarm", -340.0, 340.0, -348.0, -342.0, BASE + 250.0, BASE + 256.0,
           shadow=False)
    add_text(f, "gantry", "QUAY FOOD HALLS", 0.0, -382.0, BASE + 287.0, -90.0, 44.0)
    add_text(f, "gantry", "QUAY FOOD HALLS", 0.0, -338.0, BASE + 287.0, 90.0, 44.0)
    planter(f, -560.0, -220.0, BASE, 220.0, 110.0)
    planter(f, 560.0, -220.0, BASE, 220.0, 110.0)
    planter(f, -2550.0, -150.0, BASE)
    planter(f, 2550.0, -150.0, BASE)
    litter_bin(f, -2400.0, -200.0, BASE)
    litter_bin(f, 2400.0, -200.0, BASE)
    globe_lamp(f, -2620.0, -260.0, BASE)
    globe_lamp(f, 2620.0, -260.0, BASE)
    globe_lamp(f, -420.0, -180.0, BASE)
    globe_lamp(f, 420.0, -180.0, BASE)
    bump("entry_gantries")
    log("entry: gantry with QUAY FOOD HALLS on both faces, entry planters, lamps, bins")


def queue_lights(f):
    for i, cx in enumerate(HALL_CX):
        add_light(f, "hall%d" % i, cx, 750.0, 300.0, 900.0, 1500.0)
        add_light(f, "counter%d" % i, cx, 320.0, 280.0, 500.0, 1100.0)
    add_light(f, "deck", 0.0, 1700.0, 320.0, 800.0, 1600.0)
    add_light(f, "entry", 0.0, -150.0, 300.0, 600.0, 1200.0)


# ------------------------------------------------------------------ run
def run():
    global CLEAR
    CLEAR = CC.Clearance(own_prefix=P, log=log)
    chosen = None
    for (tag, ox, oy, yaw) in CANDIDATES:
        ok, out = check_candidate(tag, ox, oy, yaw)
        if ok:
            chosen = (tag, ox, oy, yaw, out)
            log("site %s at (%.0f, %.0f) yaw %.0f: ground %.1f..%.1f, all checks passed" % (
                tag, ox, oy, yaw, out[0], out[1]))
            break
        log("candidate %s (%.0f, %.0f) refused: %s" % (tag, ox, oy, out))
    if chosen is None:
        log("no site passed; nothing built")
        return False
    tag, ox, oy, yaw, (gz_lo, gz_hi) = chosen
    oz = gz_hi + PLATFORM_LIFT
    claim_site(ox, oy, yaw, gz_lo, oz)
    bt = Batch()
    f = Frame(bt, ox, oy, oz, yaw=yaw)
    build_terrace(f)
    build_railing(f)
    build_hall(f, HALL_CX[0], COUNTERS, HALL_NAMES[0], inner_sign=1.0)
    build_hall(f, HALL_CX[1], COUNTERS_B, HALL_NAMES[1], inner_sign=-1.0)
    build_deck(f)
    build_entry(f)
    queue_lights(f)
    actors, instances = bt.flush()
    spawn_texts()
    spawn_lights()
    log("built: %s terrace at (%.0f, %.0f) yaw %.0f, platform top %.1f, 2 glass halls, "
        "6 counters, 4 hall tables + 3 deck tables, pergola deck, entry gantry; "
        "%d ISM actors, %d instances, %d texts, %d lights" % (
            tag, ox, oy, yaw, oz, actors, instances, len(TEXTS), len(LIGHTS)))
    log("note: sites are tried west quay first, then south quay; if the west quay "
        "plaza is occupied the south quay lot is used instead (see candidate log lines)")
    return True


def main():
    try:
        # Materials first: a missing reused asset stops the run before any
        # pwfhx_ actor is destroyed, so a previous build stays standing.
        build_materials()
        removed = 0
        for a in eas.get_all_level_actors():
            if a.get_actor_label().startswith(P):
                eas.destroy_actor(a)
                removed += 1
        log("removed %d previous %s actors (own prefix only)" % (removed, P))
        ok = run()
        log("counts: %s" % (", ".join("%s %d" % kv for kv in sorted(CNT.items())) or "none"))
        log("skipped by clearance: %d" % (CLEAR.skipped if CLEAR else 0))
        log("DONE" if ok else "DONE (nothing built)")
    except Exception:
        log("ERROR:\n" + traceback.format_exc())
        print("[pwfhx] ERROR\n" + traceback.format_exc())
    finally:
        if LOG_PATH:
            try:
                with open(LOG_PATH, "w") as fh:
                    fh.write("\n".join(L) + "\n")
            except Exception as ex:  # noqa: BLE001
                print("[pwfhx] log not written: %s" % ex)


main()
