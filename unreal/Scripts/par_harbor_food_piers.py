"""832 par_harbor_food_piers (label prefix phfpx_, folder City/Paradise/FoodPiers).

SWARM.md table row 832, word for word:
    "Food piers on the harbor: a long pier lined with food stalls, shared tables
    and a bar at the end | `phfpx_` | `City/Paradise/FoodPiers` | | open"

Governing section "### Passes on 752-789 and paradise layer 8 (797-837, Dec 13)",
word for word in substance: "818-837 are add-only hangouts for every family, with
the same rules as 739-758: own prefix and folder, `city_clear.Clearance` before
every piece, stand on `clear.ground(x, y)`, skip and log where that finds
nothing, invented names, no people, no real brands, no browns on furniture, never
Ryan's tower, clear of every earlier job's pieces. ... Anything in the bay stays
clear of every boat lane. Every RULES.md pass holds. No final pass." Plus the
City build-out rules in RULES.md (additions only; one `Clearance` at the start,
check before placing, claim after; stand on traced ground; never save; destroy
only your own prefix) and Ryan's Dec 13 utopia rule, word for word: "We need to
remember this needs to be utopia. Tons of places to hang out like clubs, bars,
pubs, lounges rooftop views (like Athens!). Dubai + Vegas + Miami + bougie
Chicago + Rodeo drive + Hawaii paradise ... all loaded with places to hang out
and enjoy the ambiance of that place while talking to others. This is a virtual
world!" A food pier you can walk out, graze stall to stall and sit with a view
is exactly that layer.

What it builds and where (runtime-checked, nothing guessed in advance): ONE new
food pier running east (+x) off the west boardwalk (tower_city_bay shore deck
x 5600..6500, coping/rail at x ~6485, boardwalk top -3700) out over open bay
water (WATER_A: x >= 6500, y >= -9000). Stem lx 0..6000 (60 m, 8 m wide),
rectangular head lx 6000..9000 (30 m, 24 m across), deck top PT 1 cm proud of
the boardwalk (-3699, never coplanar). Local frame: origin (ROOT_X=6500, cy),
yaw 0, +lx east over the water, +ly north along the shore, lz up from PT.
  - root landing butting the boardwalk edge, entry sign ("FOOD PIER", both faces)
  - six food stalls lining the stem (three a side, fronts facing the centre
    walkway, 3.4 m of clear walking width kept): stone-topped counters, back
    walls with battens, striped sloped canopies, lit name signs, shelves with
    food props, hanging lanterns. Invented names only, skill games none.
  - six shared tables with benches on the head, planters, litter bins
  - a bar at the far east end ("TIDE & EMBER"): back cabinet with bottle
    shelves and a menu board, stone counter with stools, slatted pergola roof,
    lit sign facing the pier
  - steel rails round stem and head (segmented round the stall bays, as in
    par_pier_arcades), globe lamps with festoon strings, shadowless warm point
    lights (7)
The pier centre cy is found at run time from ( -1200, -5500, -2500, 500, -6500,
3000 ): a candidate is refused, with the reason logged, when the traced
boardwalk ground at the root is not flat at coping height, any footprint sample
is not open water (traced ground must read the water surface, never anything
solid above it), is inside the River Walk keep-out or the ship-channel wedge,
touches a hard exclusion (both bay piers, both oyster-bar decks, the marina
field), or city_clear reports any pier box blocked (allow_water=True: the coarse
bay-water rectangle is waived, real obstacles are not). The first candidate
that passes every check wins and is claimed; if none passes, nothing is built.
The boardwalk rail still crosses the pier root exactly as it crosses the bay
piers (the PC opens a gate there; this script touches nothing existing).

Materials: grey composite decking (no brown wood anywhere), white, stainless
steel, dark granite, sea-glass greens, canvas stripes, warm lamps. New flat
materials go in /Game/City/Paradise/FoodPiers; every reused mesh/material path
was verified under unreal/Content/ on this branch and is re-checked at run time
before any phfpx_* actor is destroyed, so a missing asset leaves a previous
build intact. Instanced: one ISM actor per part+material.
Safety: the ONLY actors ever destroyed are phfpx_* from a previous run of this
script; nothing existing is moved, hidden, re-materialled or deleted, and
nothing is hidden by this job.

Run in the live editor (PC session only):
    py "Scripts/par_harbor_food_piers.py"
Log: par_harbor_food_piers.txt next to this script. Never saves. Safe to re-run.
Units are cm, z is up. Bay water surface WZ -3750 (tower_city_bay.WZ).
Model: Muse Spark 1.3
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

P = "phfpx_"
FOLDER = "City/Paradise/FoodPiers"
GAME = "/Game/City/Paradise/FoodPiers"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt" if "__file__" in globals() else None

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

WZ = -3750.0                  # bay water surface (tower_city_bay.WZ)
BOARD_TOP = -3700.0           # boardwalk / bay pier deck top
PT = BOARD_TOP + 1.0          # this pier's deck top: 1 cm proud, never coplanar
ROOT_X = 6500.0               # water edge; the pier starts here and runs east
ROOT_BAND = (-3710.0, -3690.0)  # traced boardwalk top must sit in this band

STEM_LX1 = 6000.0             # stem runs lx 0..6000 off the boardwalk
STEM_HALF = 400.0             # stem half width (8 m)
HEAD_LX1 = 9000.0             # head east edge (world x 15500 at most)
HEAD_HALF = 1200.0            # head half width (24 m across)

PILE_BOT = WZ - 160.0         # pile feet (about 1.3 m under the bay floor flats)

STALL_LX = (1200.0, 2700.0, 4200.0)   # stall centres along the stem
BAR = (7900.0, 8700.0, -450.0, 450.0)  # bar block (lx0, lx1, ly0, ly1)

CANDIDATES = (-1200.0, -5500.0, -2500.0, 500.0, -6500.0, 3000.0)

# Hard exclusion rectangles (world x0, x1, y0, y1): the two existing bay piers,
# the two oyster-bar decks past their tips, and the marina field. Boats, rails,
# lamps and beaches stay the job of the runtime Clearance checks.
EXCL_RECTS = [
    ("bay pier1 deck", 6500.0, 10700.0, 1300.0, 2100.0),
    ("bay pier2 deck", 6500.0, 9900.0, -4700.0, -3900.0),
    ("oyster bar A (poysx)", 11170.0, 13370.0, 1100.0, 2300.0),
    ("oyster bar B (poysx)", 10400.0, 12200.0, -4850.0, -3750.0),
    ("marina field", 6510.0, 17404.0, 5700.0, 11800.0),
]

# Reused assets (every path verified under unreal/Content/ on this branch).
REUSED = {
    "steel": "/Game/Bay/M_Bay_Steel",
    "white": "/Game/Bay/M_Bay_BoatWhite",
    "glass": "/Game/Bay/M_Bay_BoatGlass",
    "stone": "/Game/Bay/MI_Bay_StoneWhite",
    "black": "/Game/Materials/Exterior/M_Ext_Black",
    "brush": "/Game/City/StreetLife/M_Lifex_BrushedSteel",
    "bulb": "/Game/City/StreetLife/M_Lifex_BulbWarm",
    "glowwarm": "/Game/City/Signage/M_SGN_GlowWarm",
    "darkmetal": "/Game/City/Furniture/M_Furn_DarkMetal",
    "concrete": "/Game/City/Plazas/M_PLZ_Concrete",
    "tealglass": "/Game/Bay/MI_Bay_GlassTeal",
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
    print("[phfpx] " + str(msg))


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
            raise ValueError("phfpx part %s mixes meshes" % key)
        if e[1] is not mat:
            raise ValueError("phfpx part %s mixes materials" % key)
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
    """Local frame: origin (ROOT_X, cy), yaw 0, +lx east over the water,
    +ly north along the shore, lz up from the pier deck top PT."""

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

    def boxc(self, key, mat_key, lx, ly, lz, sx, sy, sz, dyaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        if min(sx, sy, sz) < 0.5:
            bump("degenerate_skipped")
            return
        x, y = self.pt(lx, ly)
        self.b.add(key, CUBE, MAT[mat_key],
                   xform(x, y, self.oz + lz, yaw=self.yaw + dyaw, pitch=pitch, roll=roll,
                         sx=sx / 100.0, sy=sy / 100.0, sz=sz / 100.0), shadow)

    def cylv(self, key, mat_key, lx, ly, lz0, lz1, r):
        if lz1 - lz0 < 0.5 or r < 0.5:
            bump("degenerate_skipped")
            return
        x, y = self.pt(lx, ly)
        self.b.add(key, CYL, MAT[mat_key],
                   xform(x, y, self.oz + (lz0 + lz1) / 2.0, yaw=self.yaw,
                         sx=r / 50.0, sy=r / 50.0, sz=abs(lz1 - lz0) / 100.0))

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
    """face_deg: 0 = +lx (east, out over the water), 90 = +ly (north),
    180 = -lx (west, back toward the boardwalk), -90 = -ly (south)."""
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
    for key, path in REUSED.items():
        MAT[key] = unreal.load_asset(path)
        bump("materials_reused")
    # Grey composite decking in two close tones (no saturated brown anywhere),
    # dark substrate, six stall canvas accents, warm bulb glow, menu green.
    MAT["deck_a"] = make_mat("M_Phfpx_DeckA", (0.42, 0.43, 0.44), rough=0.85)
    MAT["deck_b"] = make_mat("M_Phfpx_DeckB", (0.32, 0.33, 0.35), rough=0.85)
    MAT["deck_dark"] = make_mat("M_Phfpx_DeckDark", (0.09, 0.09, 0.10), rough=0.9, metal=0.2)
    MAT["coral"] = make_mat("M_Phfpx_Coral", (0.55, 0.16, 0.11), rough=0.6)
    MAT["teal"] = make_mat("M_Phfpx_Teal", (0.08, 0.35, 0.36), rough=0.6)
    MAT["amber"] = make_mat("M_Phfpx_Amber", (0.62, 0.38, 0.10), rough=0.6)
    MAT["leaf"] = make_mat("M_Phfpx_Leaf", (0.10, 0.28, 0.10), rough=0.9)
    MAT["cream"] = make_mat("M_Phfpx_Cream", (0.84, 0.81, 0.72), rough=0.8)
    MAT["chili"] = make_mat("M_Phfpx_Chili", (0.48, 0.08, 0.06), rough=0.55)
    MAT["menu"] = make_mat("M_Phfpx_Menu", (0.05, 0.14, 0.12), rough=0.5)
    MAT["food"] = make_mat("M_Phfpx_Food", (0.72, 0.48, 0.22), rough=0.55)
    MAT["fruit"] = make_mat("M_Phfpx_Fruit", (0.55, 0.65, 0.12), rough=0.5)
    bump("materials_made", 11)
    log("materials: %d reused from main, 11 made in %s" % (CNT.get("materials_reused", 0), GAME))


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
def footprint_points(cy):
    pts = []
    for lx in (100.0, 1500.0, 3000.0, 4500.0, 5900.0):
        for ly in (-STEM_HALF, 0.0, STEM_HALF):
            pts.append((ROOT_X + lx, cy + ly))
    for lx in (6100.0, 7000.0, 7900.0, 8800.0, 8950.0):
        for ly in (-HEAD_HALF, -600.0, 0.0, 600.0, HEAD_HALF):
            pts.append((ROOT_X + lx, cy + ly))
    return pts


def check_candidate(cy):
    """(True, gz) when a pier centred at cy fits, else (False, reason)."""
    # Root ground: flat boardwalk at coping height (never a guessed z).
    samples = [(6200.0, cy - 250.0), (6200.0, cy + 250.0),
               (6350.0, cy - 250.0), (6350.0, cy + 250.0)]
    zs = []
    for (x, y) in samples:
        z = CLEAR.ground(x, y, -3400.0)
        if z is None:
            return False, "no ground traced at (%.0f, %.0f)" % (x, y)
        zs.append(z)
    glo, ghi = min(zs), max(zs)
    if ghi - glo > 6.0 or not (ROOT_BAND[0] <= ghi <= ROOT_BAND[1]):
        return False, "root ground %.1f..%.1f is not the flat boardwalk" % (glo, ghi)
    gz = ghi
    # Open water under the pier: the traced ground must read the water surface,
    # never anything solid above it (islands, barges, slabs, dry land).
    for (wx, wy) in footprint_points(cy):
        if wx < ROOT_X - 1.0:
            continue
        z = CLEAR.ground(wx, wy, WZ + 400.0)
        if z is None:
            return False, "no water traced at (%.0f, %.0f)" % (wx, wy)
        if z > WZ + 20.0:
            return False, "not open water at (%.0f, %.0f): traced %.0f" % (wx, wy, z)
    # River Walk keep-out over the whole footprint.
    if RWK is not None:
        for (x, y) in footprint_points(cy):
            why = RWK.rw_keepout_why(x, y)
            if why:
                return False, "inside the River Walk keep-out (%s) at (%.0f, %.0f)" % (
                    "+".join(why), x, y)
    # Ship channel (city_ocean.py: heading 40 deg): refuse any far-out sample
    # inside the widened wedge.
    for (x, y) in footprint_points(cy):
        if math.hypot(x, y) >= 36000.0:
            d = abs(math.degrees(math.atan2(y, x)) - 40.0)
            if d <= 32.0:
                return False, "inside the ship channel wedge at (%.0f, %.0f)" % (x, y)
    # Hard exclusions for the neighbouring jobs' built pieces and waters.
    stem_rect = (ROOT_X, ROOT_X + STEM_LX1, cy - STEM_HALF, cy + STEM_HALF)
    head_rect = (ROOT_X + STEM_LX1, ROOT_X + HEAD_LX1, cy - HEAD_HALF, cy + HEAD_HALF)
    for (name, x0, x1, y0, y1) in EXCL_RECTS:
        if rects_overlap(stem_rect, (x0, x1, y0, y1)) or rects_overlap(head_rect, (x0, x1, y0, y1)):
            return False, "footprint touches %s" % name
    # city_clear boxes (allow_water=True: the coarse bay-water rectangle is
    # waived, real obstacles are not). Edge-on at margin 0 plus inset copies at
    # the usual 50 cm, plus each destination piece.
    checks = [
        ("stem footprint", 0.0, STEM_LX1, -STEM_HALF, STEM_HALF, WZ - 300.0, PT + 400.0, 0.0),
        ("head footprint", STEM_LX1, HEAD_LX1, -HEAD_HALF, HEAD_HALF, WZ - 300.0, PT + 520.0, 0.0),
        ("stem near-miss", 60.0, STEM_LX1 - 60.0, -STEM_HALF + 60.0, STEM_HALF - 60.0,
         WZ - 300.0, PT + 400.0, 50.0),
        ("head near-miss", STEM_LX1 + 60.0, HEAD_LX1 - 60.0, -HEAD_HALF + 60.0, HEAD_HALF - 60.0,
         WZ - 300.0, PT + 520.0, 50.0),
        ("end bar", BAR[0] - 20.0, BAR[1] + 20.0, BAR[2] - 20.0, BAR[3] + 20.0,
         PT, PT + 400.0, 50.0),
        ("entry sign", 60.0, 240.0, -320.0, 320.0, gz - 200.0, gz + 420.0, 50.0),
    ]
    for (what, lx0, lx1, ly0, ly1, z0, z1, margin) in checks:
        b = world_aabb(ROOT_X, cy, 0.0, lx0, lx1, ly0, ly1, z0, z1)
        if not CLEAR.is_clear(b[0], b[1], b[2], b[3], b[4], b[5], margin=margin,
                              what="candidate y %.0f %s" % (cy, what)):
            return False, "%s blocked (see skip line above)" % what
    return True, gz


def claim_pier(cy, gz):
    def claim(lx0, lx1, ly0, ly1, z0, z1):
        b = world_aabb(ROOT_X, cy, 0.0, lx0, lx1, ly0, ly1, z0, z1)
        CLEAR.claim(b[0], b[1], b[2], b[3], b[4], b[5])
    claim(0.0, STEM_LX1, -STEM_HALF, STEM_HALF, WZ - 800.0, PT + 410.0)
    claim(STEM_LX1, HEAD_LX1, -HEAD_HALF, HEAD_HALF, WZ - 800.0, PT + 470.0)
    claim(BAR[0] - 20.0, BAR[1] + 20.0, BAR[2] - 20.0, BAR[3] + 20.0, PT, PT + 400.0)
    claim(0.0, 240.0, -STEM_HALF, STEM_HALF, gz - 200.0, gz + 420.0)


# ------------------------------------------------------------------ deck
def _plank_tone(row_i, seg_i):
    return "deck_b" if (row_i * 37 + seg_i * 17) % 11 < 2 else "deck_a"


def plank_field(f, lx0, lx1, ly0, ly1, top_lz, seg_len):
    """Deck planks: ~30 cm boards on a 30 cm pitch, 2 cm gaps, butt-jointed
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


def pile(f, lx, ly, top_lz=-34.0):
    """One steel pile from fixed feet below the bay floor up to the substrate."""
    f.cylv("pile", "steel", lx, ly, PILE_BOT - PT, top_lz, 24.0)
    bump("piles")


def build_deck(f):
    # Stem substrate + edge fascia (inset 8 cm so fascia faces stay single).
    f.boxr("substrate", "deck_dark", 0.0, STEM_LX1, -STEM_HALF + 8.0, STEM_HALF - 8.0,
           -34.0, -9.0, shadow=False)
    for (ly0, ly1) in ((-STEM_HALF, -STEM_HALF + 8.0), (STEM_HALF - 8.0, STEM_HALF)):
        f.boxr("fascia", "deck_dark", 0.0, STEM_LX1, ly0, ly1, -34.0, -9.0)
    # Head substrate + fascia (west edge, long edges, east end).
    f.boxr("substrate_head", "deck_dark", STEM_LX1, HEAD_LX1 - 8.0,
           -HEAD_HALF + 8.0, HEAD_HALF - 8.0, -34.0, -9.0, shadow=False)
    for (lx0, lx1, ly0, ly1) in (
            (STEM_LX1, HEAD_LX1, -HEAD_HALF, -HEAD_HALF + 8.0),
            (STEM_LX1, HEAD_LX1, HEAD_HALF - 8.0, HEAD_HALF),
            (HEAD_LX1 - 8.0, HEAD_LX1, -HEAD_HALF, HEAD_HALF)):
        f.boxr("fascia_head", "deck_dark", lx0, lx1, ly0, ly1, -34.0, -9.0)
    # Beams: stem transverses + edges, head transverses + edges. Beam tops touch
    # the substrate underside (-34).
    for lx in (800.0, 1800.0, 2800.0, 3800.0, 4800.0, 5600.0):
        f.boxr("beam", "darkmetal", lx - 25.0, lx + 25.0, -335.0, 335.0, -115.0, -34.0)
        for ly in (-305.0, 305.0):
            pile(f, lx, ly)
    for side in (-1.0, 1.0):
        f.boxr("beam_edge", "darkmetal", 0.0, STEM_LX1, side * 370.0 - 25.0, side * 370.0 + 25.0,
               -115.0, -34.0)
    for lx in (800.0, 2800.0, 4800.0):
        for ly in (-370.0, 370.0):
            pile(f, lx, ly)
    for lx in (6400.0, 7200.0, 8000.0, 8600.0):
        f.boxr("beam_head", "darkmetal", lx - 25.0, lx + 25.0, -1050.0, 1050.0, -115.0, -34.0)
    for side in (-1.0, 1.0):
        f.boxr("beam_edge_head", "darkmetal", STEM_LX1, HEAD_LX1,
               side * 1135.0 - 25.0, side * 1135.0 + 25.0, -115.0, -34.0)
    f.boxr("beam_edge_head", "darkmetal", HEAD_LX1 - 80.0, HEAD_LX1 - 30.0,
           -HEAD_HALF, HEAD_HALF, -115.0, -34.0)
    for (ly0, ly1) in ((-HEAD_HALF, -STEM_HALF), (STEM_HALF, HEAD_HALF)):
        f.boxr("beam_edge_head", "darkmetal", STEM_LX1 + 25.0, STEM_LX1 + 75.0, ly0, ly1,
               -115.0, -34.0)
    for lx in (6400.0, 7200.0, 8000.0, 8600.0):
        for ly in (-1000.0, 1000.0, -1135.0, 1135.0):
            pile(f, lx, ly)
    for ly in (-1135.0, -1000.0, -500.0, 0.0, 500.0, 1000.0, 1135.0):
        pile(f, 8950.0, ly)
    # Planks: stem and head at the plateau.
    plank_field(f, 0.0, STEM_LX1, -STEM_HALF, STEM_HALF, 0.0, 900.0)
    plank_field(f, STEM_LX1, HEAD_LX1, -HEAD_HALF, HEAD_HALF, 0.0, 560.0)
    log("deck: stem lx 0..%.0f x %.0f, head %.0f..%.0f x %.0f, top lz 0, piles to fixed feet" % (
        STEM_LX1, 2 * STEM_HALF, STEM_LX1, HEAD_LX1, 2 * HEAD_HALF))


# ------------------------------------------------------------------ rails/lamps
def rail_x(f, lx0, lx1, ly):
    n = max(1, int(round((lx1 - lx0) / 180.0)))
    for i in range(n + 1):
        f.cylv("rail_post", "steel", lx0 + (lx1 - lx0) * i / n, ly, 0.0, 105.0, 4.0)
    f.boxr("rail_top", "steel", lx0, lx1, ly - 3.5, ly + 3.5, 105.0, 112.0)
    f.boxr("rail_mid", "steel", lx0, lx1, ly - 3.0, ly + 3.0, 55.0, 61.0)
    bump("rail_posts", n + 1)


def rail_y(f, ly0, ly1, lx):
    n = max(1, int(round((ly1 - ly0) / 180.0)))
    for i in range(n + 1):
        f.cylv("rail_post", "steel", lx, ly0 + (ly1 - ly0) * i / n, 0.0, 105.0, 4.0)
    f.boxr("rail_top", "steel", lx - 3.5, lx + 3.5, ly0, ly1, 105.0, 112.0)
    f.boxr("rail_mid", "steel", lx - 3.0, lx + 3.0, ly0, ly1, 55.0, 61.0)
    bump("rail_posts", n + 1)


def build_railings(f):
    # Stem rails segmented round the six stall bays (centres 1200/2700/4200,
    # bays centre +-350): the stall back closes the edge behind its bay.
    for ly in (-STEM_HALF + 15.0, STEM_HALF - 15.0):
        for (x0, x1) in ((0.0, 850.0), (1550.0, 2350.0), (3050.0, 3850.0), (4550.0, STEM_LX1)):
            rail_x(f, x0, x1, ly)
    # Head rails inset 25 cm from the long edges, the east end, and the west
    # edge either side of the stem junction.
    rail_x(f, STEM_LX1, HEAD_LX1, -HEAD_HALF + 25.0)
    rail_x(f, STEM_LX1, HEAD_LX1, HEAD_HALF - 25.0)
    rail_y(f, -HEAD_HALF, HEAD_HALF, HEAD_LX1 - 45.0)
    rail_y(f, -HEAD_HALF, -STEM_HALF, STEM_LX1 + 45.0)
    rail_y(f, STEM_HALF, HEAD_HALF, STEM_LX1 + 45.0)
    bump("railings")
    log("railings: both stem edges (segmented round the stalls) and round the whole head")


def pier_lamp(f, lx, ly):
    f.cylv("lamp_base", "darkmetal", lx, ly, 0.0, 14.0, 17.0)
    f.cylv("lamp_post", "black", lx, ly, 14.0, 306.0, 6.0)
    f.cylv("lamp_collar", "darkmetal", lx, ly, 298.0, 310.0, 9.0)
    f.ell("lamp_globe", "bulb", lx, ly, 322.0, 17.0, 17.0, 19.0, shadow=False)
    f.cylv("lamp_cap", "darkmetal", lx, ly, 338.0, 344.0, 23.0)
    bump("lamps")


def bollard(f, lx, ly):
    f.cylv("bollard_base", "darkmetal", lx, ly, 0.0, 10.0, 13.0)
    f.cylv("bollard_post", "black", lx, ly, 10.0, 52.0, 8.0)
    f.ell("bollard_globe", "bulb", lx, ly, 60.0, 9.0, 9.0, 10.0, shadow=False)
    bump("bollards")


def festoon(f, lx):
    pts = [(lx, -355.0, 300.0), (lx, -177.5, 278.0), (lx, 0.0, 270.0),
           (lx, 177.5, 278.0), (lx, 355.0, 300.0)]
    for p0, p1 in zip(pts, pts[1:]):
        f.seg("festoon_wire", "black", p0, p1, 1.6, shadow=False)
    for (bx, by, bz) in pts[1:-1]:
        f.ell("festoon_bulb", "bulb", bx, by, bz - 5.0, 5.0, 5.0, 6.0, shadow=False)
    bump("festoons")


def festoon_posts(f, lx):
    """Two slim poles carrying a festoon span where no lamp stands nearby."""
    for side in (-1.0, 1.0):
        f.cylv("festoon_pole", "darkmetal", lx, side * 355.0, 0.0, 300.0, 4.0)
    festoon(f, lx)


def build_lamps(f):
    for lx in (1950.0, 3450.0, 4950.0):
        for side in (-1.0, 1.0):
            pier_lamp(f, lx, side * (STEM_HALF - 45.0))
        festoon(f, lx)
    for (lx, ly) in ((6140.0, -950.0), (6140.0, 950.0), (8860.0, -1000.0), (8860.0, 1000.0),
                     (7500.0, -1080.0), (7500.0, 1080.0)):
        pier_lamp(f, lx, ly)
    festoon_posts(f, 7500.0)
    bollard(f, 6100.0, -500.0)
    bollard(f, 6100.0, 500.0)
    bollard(f, 7700.0, -560.0)
    bollard(f, 7700.0, 560.0)
    add_light(f, "stem_a", 1950.0, 0.0, 320.0, 600.0, 1300.0)
    add_light(f, "stem_b", 3450.0, 0.0, 320.0, 600.0, 1300.0)
    add_light(f, "stem_c", 4950.0, 0.0, 320.0, 600.0, 1300.0)
    add_light(f, "head_w", 6500.0, 0.0, 320.0, 800.0, 1600.0)
    add_light(f, "head_e", 8300.0, 0.0, 340.0, 900.0, 1700.0)
    log("lamps: globe posts in the stall gaps and on the head, festoons, 4 bollards, 7 lights")


# ------------------------------------------------------------------ entry sign
def build_entry_sign(f, gz_lz):
    for side in (-1.0, 1.0):
        f.cylv("sign_base", "darkmetal", 150.0, side * 290.0, gz_lz, gz_lz + 12.0, 20.0)
        f.cylv("sign_post", "white", 150.0, side * 290.0, gz_lz, gz_lz + 360.0, 9.0)
    f.boxr("sign_panel", "black", 135.0, 175.0, -320.0, 320.0, gz_lz + 295.0, gz_lz + 390.0)
    f.boxr("sign_trim", "white", 132.0, 178.0, -320.0, 320.0, gz_lz + 390.0, gz_lz + 398.0)
    f.boxr("sign_led", "glowwarm", 130.0, 136.0, -300.0, 300.0, gz_lz + 300.0, gz_lz + 307.0,
           shadow=False)
    f.boxr("sign_led", "glowwarm", 174.0, 180.0, -300.0, 300.0, gz_lz + 300.0, gz_lz + 307.0,
           shadow=False)
    add_text(f, "entry_land", "FOOD PIER", 132.0, 0.0, gz_lz + 342.0, 180.0, 54.0)
    add_text(f, "entry_pier", "FOOD PIER", 178.0, 0.0, gz_lz + 342.0, 0.0, 54.0)
    bump("entry_signs")
    log("entry sign at the pier root: posts, panel, lit strips, FOOD PIER on both faces")


# ------------------------------------------------------------------ food stalls
STALLS = (
    (1.0, "SMOKE & SKEWER", "coral"),
    (1.0, "MANGO GROVE", "teal"),
    (1.0, "EMBER BOWL", "amber"),
    (-1.0, "BAO BAY", "teal"),
    (-1.0, "CRISP CATCH", "coral"),
    (-1.0, "SALT & LIME", "leaf"),
)


def food_props(f, s, lx_c, ak):
    """Counter props: skewer trays, stacked bowls, bottles with necks, fruit."""
    for i, off in enumerate((-220.0, -140.0, -60.0)):
        # tray + skewers
        f.boxc("tray", "darkmetal", lx_c + off, s * 218.0, 115.0, 56.0, 30.0, 6.0, shadow=False)
        for k in range(3):
            f.seg("skewer", "cream",
                  (lx_c + off - 20.0 + k * 18.0, s * 208.0, 120.0),
                  (lx_c + off - 20.0 + k * 18.0, s * 228.0, 120.0), 1.8, shadow=False)
            f.ell("skewer_meat", "food", lx_c + off - 20.0 + k * 18.0, s * 218.0, 121.0,
                  7.0, 7.0, 6.0, shadow=False)
    # stacked bowls
    for i, off in enumerate((60.0, 130.0)):
        for k in range(3):
            f.cylv("bowl", "cream", lx_c + off, s * 218.0, 112.0 + k * 11.0, 123.0 + k * 11.0, 20.0)
    # bottles with necks + fruit bowl
    for off in (200.0, 250.0):
        f.cylv("bottle", "tealglass", lx_c + off, s * 218.0, 112.0, 138.0, 6.0)
        f.cylv("bottle", "tealglass", lx_c + off, s * 218.0, 138.0, 147.0, 2.3)
    f.cylv("fruitbowl", "darkmetal", lx_c + 290.0, s * 218.0, 112.0, 118.0, 24.0)
    for i, (dx, mat) in enumerate(((-10.0, "fruit"), (8.0, "chili"), (0.0, "fruit"))):
        f.ell("fruit_%s" % mat, mat, lx_c + 290.0 + dx, s * 218.0, 124.0 + (i % 2) * 8.0,
              8.0, 8.0, 8.0, shadow=False)
    bump("food_props")


def stall(f, side, lx_c, name, ak):
    """One food stall at lx_c on side (+1 north / -1 south), front facing the
    centre walkway. Back wall sits just inside the stem edge (ly +-395)."""
    s = side
    ly_back = s * 395.0
    # Floor mat, back wall with battens, side cheeks.
    f.boxr("stall_floor", "stone", lx_c - 350.0, lx_c + 350.0,
           min(s * 170.0, s * 395.0), max(s * 170.0, s * 395.0), 0.0, 4.0, shadow=False)
    f.boxr("stall_back", "white", lx_c - 350.0, lx_c + 350.0,
           min(ly_back - s * 5.0, ly_back + s * 5.0),
           max(ly_back - s * 5.0, ly_back + s * 5.0), 4.0, 250.0)
    for off in (-340.0, -170.0, 0.0, 170.0, 340.0):
        f.boxc("stall_batten", "darkmetal", lx_c + off, s * 382.0, 127.0, 10.0, 6.0, 246.0)
    for off in (-345.0, 345.0):
        f.boxr("stall_side", "white", lx_c + off - 5.0, lx_c + off + 5.0,
               min(s * 180.0, s * 390.0), max(s * 180.0, s * 390.0), 4.0, 250.0)
    # Canopy posts: front posts at the counter corners, rear posts just inside
    # the back wall, clear of shelves and battens.
    for off in (-338.0, 338.0):
        f.cylv("stall_post", "darkmetal", lx_c + off, s * 200.0, 4.0, 256.0, 4.5)
        f.cylv("stall_post", "darkmetal", lx_c + off, s * 340.0, 4.0, 282.0, 4.5)
    # Counter: dark plinth set back, stone top overhanging toward the walkway.
    f.boxr("stall_plinth", "black", lx_c - 330.0, lx_c + 330.0,
           min(s * 210.0, s * 250.0), max(s * 210.0, s * 250.0), 4.0, 102.0)
    f.boxr("stall_top", "stone", lx_c - 340.0, lx_c + 340.0,
           min(s * 175.0, s * 255.0), max(s * 175.0, s * 255.0), 102.0, 112.0)
    f.boxr("stall_led", "glowwarm", lx_c - 330.0, lx_c + 330.0,
           min(s * 178.0, s * 184.0), max(s * 178.0, s * 184.0), 112.0, 117.0, shadow=False)
    # Food shelves on the back wall, above counter height.
    for z_top in (128.0, 184.0):
        f.boxr("stall_shelf", "white", lx_c - 310.0, lx_c + 310.0,
               min(s * 348.0, s * 388.0), max(s * 348.0, s * 388.0), z_top - 5.0, z_top)
        for j, off in enumerate((-240.0, -120.0, 0.0, 120.0, 240.0)):
            if j % 2 == 0:
                f.boxc("stall_crate", "cream", lx_c + off, s * 366.0, z_top + 12.0,
                       44.0, 36.0, 24.0)
                f.ell("stall_produce", "fruit", lx_c + off, s * 366.0, z_top + 28.0,
                      18.0, 14.0, 8.0, shadow=False)
            else:
                f.cylv("stall_jar", "tealglass", lx_c + off, s * 366.0, z_top, z_top + 26.0, 9.0)
    food_props(f, s, lx_c, ak)
    # Striped canopy sloped down toward the walkway, with a front valance.
    roll = s * math.degrees(math.atan2(30.0, 210.0))
    for i, off in enumerate((-300.0, -200.0, -100.0, 0.0, 100.0, 200.0, 300.0)):
        mat_key = ak if i % 2 == 0 else "white"
        key = "stall_canopy_" + ak if i % 2 == 0 else "stall_canopy_white"
        f.boxc(key, mat_key, lx_c + off, s * 285.0, 270.0, 95.0, 250.0, 7.0, roll=roll)
    f.boxr("stall_valance_" + ak, ak, lx_c - 350.0, lx_c + 350.0,
           min(s * 150.0, s * 160.0), max(s * 150.0, s * 160.0), 250.0, 262.0)
    # Name sign over the counter, facing the walkway centre, hung from canopy.
    f.boxr("stall_sign", "black", lx_c - 260.0, lx_c + 260.0,
           min(s * 165.0, s * 173.0), max(s * 165.0, s * 173.0), 192.0, 246.0)
    for off in (-200.0, 200.0):
        f.seg("stall_sign_rod", "steel", (lx_c + off, s * 169.0, 246.0),
              (lx_c + off, s * 195.0, 257.0), 2.5, shadow=False)
    add_text(f, "stall", name, lx_c, s * 160.0, 219.0, -s * 90.0, 36.0)
    # Lanterns hanging from the canopy front corners on short cords.
    for off in (-320.0, 320.0):
        f.seg("stall_lantern_cord", "black", (lx_c + off, s * 200.0, 258.0),
              (lx_c + off, s * 200.0, 230.0), 1.6, shadow=False)
        f.ell("stall_lantern", "bulb", lx_c + off, s * 200.0, 216.0, 11.0, 11.0, 13.0,
              shadow=False)
    # Menu board on the walkway-side cheek, on two legs.
    f.boxr("menu_board", "menu", lx_c + 296.0, lx_c + 336.0,
           min(s * 176.0, s * 180.0), max(s * 176.0, s * 180.0), 120.0, 190.0)
    for m_off in (302.0, 330.0):
        f.boxc("menu_leg", "darkmetal", lx_c + m_off, s * 178.0, 60.0, 6.0, 6.0, 120.0)
    bump("stalls")
    log("stall %s: centre lx %.0f, side %s, counter, shelves, canopy, sign" % (
        name, lx_c, "north" if s > 0 else "south"))


def build_stalls(f):
    for i, lx_c in enumerate(STALL_LX):
        for (side, name, ak) in (STALLS[i * 2], STALLS[i * 2 + 1]):
            snap = f.b.snapshot()
            n_texts = len(TEXTS)
            n_lights = len(LIGHTS)
            cnt_before = dict(CNT)
            try:
                stall(f, side, lx_c, name, ak)
            except Exception:  # noqa: BLE001
                f.b.rollback(snap)
                del TEXTS[n_texts:]
                del LIGHTS[n_lights:]
                CNT.clear()
                CNT.update(cnt_before)
                log("stall %s: builder failed, its pieces were dropped:\n%s" % (
                    name, traceback.format_exc()[-1200:]))
                continue


# ------------------------------------------------------------------ head: tables, bar, dressing
def shared_table(f, lx, ly):
    # Stone top on a dark base, two benches; 240 x 120 cm seats eight.
    f.boxr("table_top", "stone", lx - 120.0, lx + 120.0, ly - 60.0, ly + 60.0, 74.0, 82.0)
    f.boxr("table_base", "darkmetal", lx - 90.0, lx + 90.0, ly - 30.0, ly + 30.0, 0.0, 74.0)
    f.boxr("table_nosing", "glowwarm", lx - 120.0, lx + 120.0, ly - 60.0, ly - 56.0,
           82.0, 86.0, shadow=False)
    for side in (-1.0, 1.0):
        f.boxr("bench_top", "deck_b", lx - 110.0, lx + 110.0, ly + side * 95.0 - 20.0,
               ly + side * 95.0 + 20.0, 44.0, 52.0)
        for off in (-80.0, 80.0):
            f.boxr("bench_leg", "darkmetal", lx + off - 6.0, lx + off + 6.0,
                   ly + side * 95.0 - 14.0, ly + side * 95.0 + 14.0, 0.0, 44.0)
    bump("tables")


def planter(f, lx, ly):
    f.boxr("planter_box", "concrete", lx - 60.0, lx + 60.0, ly - 60.0, ly + 60.0, 0.0, 55.0)
    f.boxr("planter_soil", "deck_dark", lx - 52.0, lx + 52.0, ly - 52.0, ly + 52.0, 46.0, 53.0,
           shadow=False)
    # Clipped shrub: three stacked leaf ellipsoids, no mesh-pivot risk.
    f.ell("shrub", "leaf", lx, ly, 95.0, 42.0, 42.0, 40.0)
    f.ell("shrub", "leaf", lx - 18.0, ly + 10.0, 128.0, 28.0, 28.0, 26.0, shadow=False)
    f.ell("shrub", "leaf", lx + 20.0, ly - 8.0, 122.0, 24.0, 24.0, 22.0, shadow=False)
    bump("planters")


def litter_bin(f, lx, ly):
    f.cylv("bin_body", "darkmetal", lx, ly, 0.0, 78.0, 26.0)
    f.cylv("bin_rim", "steel", lx, ly, 78.0, 86.0, 28.0)
    f.boxr("bin_slot", "black", lx - 26.0, lx + 26.0, ly - 4.0, ly + 4.0, 58.0, 70.0, shadow=False)
    bump("bins")


def build_bar(f):
    """The end bar: back cabinet with bottle shelves and menu board, stone
    counter with stools on the plaza side, slatted pergola roof, lit sign."""
    bx0, bx1, by0, by1 = BAR
    cx = (bx0 + bx1) / 2.0
    # Back cabinet (east) with teal lit panel, bottle shelves, menu boards.
    f.boxr("bar_back", "black", bx1 - 60.0, bx1, by0, by1, 0.0, 250.0)
    f.boxr("bar_panel", "tealglass", bx1 - 66.0, bx1 - 60.0, by0 + 60.0, by1 - 60.0,
           120.0, 210.0, shadow=False)
    for z_top in (120.0, 170.0, 215.0):
        f.boxr("bar_shelf", "white", bx1 - 110.0, bx1 - 60.0, by0 + 20.0, by1 - 20.0,
               z_top - 5.0, z_top)
        for j, ly in enumerate((by0 + 80.0, by0 + 200.0, by0 + 320.0, by0 + 440.0,
                                by0 + 560.0, by0 + 680.0)):
            if j % 2 == 0:
                f.cylv("bar_bottle", "tealglass", cx + (bx1 - 85.0 - cx), ly, z_top, z_top + 30.0,
                       5.5)
                f.cylv("bar_bottle", "tealglass", cx + (bx1 - 85.0 - cx), ly, z_top + 30.0,
                       z_top + 38.0, 2.0)
            else:
                f.cylv("bar_glass", "glass", cx + (bx1 - 85.0 - cx), ly, z_top, z_top + 16.0, 6.0)
    f.boxr("bar_menu", "menu", bx0 - 320.0, bx0 - 160.0, by1 - 130.0, by1 - 122.0,
           130.0, 220.0)
    f.boxr("bar_menu", "menu", bx0 - 320.0, bx0 - 160.0, by0 + 122.0, by0 + 130.0,
           130.0, 220.0)
    # Counter with stone top, LED under the front beam, six stools west.
    f.boxr("bar_body", "black", cx - 130.0, cx + 30.0, by0 + 40.0, by1 - 40.0, 0.0, 105.0)
    f.boxr("bar_top", "stone", cx - 150.0, cx + 50.0, by0 + 20.0, by1 - 20.0, 105.0, 115.0)
    f.boxr("bar_led", "glowwarm", cx - 150.0, cx - 144.0, by0 + 30.0, by1 - 30.0,
           88.0, 95.0, shadow=False)
    f.boxr("bar_foot", "brush", cx - 140.0, cx - 130.0, by0 + 30.0, by1 - 30.0, 25.0, 32.0)
    for j, ly in enumerate((by0 + 110.0, by0 + 250.0, by0 + 390.0, by0 + 530.0, by0 + 670.0,
                            by0 + 790.0)):
        f.cylv("stool_post", "darkmetal", cx - 220.0, ly, 0.0, 62.0, 4.0)
        f.cylv("stool_seat", "white", cx - 220.0, ly, 62.0, 74.0, 21.0)
        f.cylv("stool_ring", "steel", cx - 220.0, ly, 20.0, 24.0, 16.0)
    bump("stools", 6)
    # Counter props: bowls, glasses, a fruit crate.
    f.cylv("bar_bowl", "white", cx - 60.0, by0 + 150.0, 115.0, 123.0, 22.0)
    f.ell("bar_fruit", "fruit", cx - 60.0, by0 + 150.0, 128.0, 16.0, 16.0, 10.0, shadow=False)
    for j, ly in enumerate((0.0, 90.0, 200.0)):
        f.cylv("bar_glass", "glass", cx + 10.0, ly, 115.0, 131.0, 6.0)
    # Pergola: four posts clear of counter and cabinet, slatted roof, LED strip.
    for (px, py) in ((bx0 - 70.0, by0 + 60.0), (bx0 - 70.0, by1 - 60.0),
                     (bx1 + 50.0, by0 + 60.0), (bx1 + 50.0, by1 + 60.0)):
        f.cylv("pergola_post", "darkmetal", px, py, 0.0, 300.0, 7.0)
        f.cylv("pergola_foot", "steel", px, py, 0.0, 12.0, 12.0)
    for i in range(13):
        ly = by0 + 20.0 + i * ((by1 - by0 - 40.0) / 12.0)
        f.boxr("pergola_slat", "deck_b", bx0 - 78.0, bx1 + 60.0, ly - 7.0, ly + 7.0,
               300.0, 308.0)
    for (px0, px1) in ((bx0 - 80.0, bx0 - 68.0), (bx1 + 48.0, bx1 + 60.0)):
        f.boxr("pergola_beam", "darkmetal", px0, px1, by0 + 10.0, by1 - 10.0, 282.0, 300.0)
    f.boxr("pergola_led", "glowwarm", bx0 - 60.0, bx1 + 40.0, by0 + 66.0, by0 + 72.0,
           292.0, 298.0, shadow=False)
    # Lit sign facing the pier (west), hung from the pergola front beam.
    f.boxr("bar_sign", "black", bx0 - 100.0, bx0 - 80.0, -330.0, 330.0, 200.0, 280.0)
    for ly in (-250.0, 250.0):
        f.seg("bar_sign_rod", "steel", (bx0 - 90.0, ly, 280.0), (bx0 - 70.0, ly, 296.0),
              2.5, shadow=False)
    add_text(f, "bar_sign", "TIDE & EMBER", bx0 - 107.0, 0.0, 240.0, 180.0, 44.0)
    f.boxr("bar_sign_led", "glowwarm", bx0 - 105.0, bx0 - 99.0, -310.0, 310.0, 280.0, 287.0,
           shadow=False)
    add_light(f, "bar", cx, 0.0, 285.0, 1400.0, 1700.0)
    add_light(f, "bar_w", bx0 - 200.0, 0.0, 300.0, 900.0, 1600.0)
    bump("bars")
    log("bar TIDE & EMBER at lx %.0f..%.0f: cabinet, shelves, counter, stools, pergola, sign" % (
        bx0, bx1))


def build_head(f):
    for (lx, ly) in ((6400.0, -700.0), (6400.0, 700.0), (7200.0, -700.0), (7200.0, 700.0),
                     (6800.0, 0.0), (7600.0, 0.0)):
        shared_table(f, lx, ly)
    for (lx, ly) in ((6140.0, -1080.0), (6140.0, 1080.0), (8860.0, -1000.0), (8860.0, 1000.0)):
        planter(f, lx, ly)
    litter_bin(f, 6100.0, -560.0)
    litter_bin(f, 6100.0, 560.0)
    litter_bin(f, 7700.0, -620.0)
    litter_bin(f, 7700.0, 620.0)
    build_bar(f)
    log("head: 6 shared tables, 4 planters, 4 bins, the end bar")


# ------------------------------------------------------------------ run
def run():
    global CLEAR
    build_materials()
    CLEAR = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    cy = gz = None
    for cand in CANDIDATES:
        ok, out = check_candidate(cand)
        if ok:
            cy, gz = cand, out
            log("pier centre y %.0f: root boardwalk top %.1f, all checks passed" % (cy, gz))
            break
        log("candidate y %.0f refused: %s" % (cand, out))
    if cy is None:
        log("no pier centre passed; nothing built")
        return False
    claim_pier(cy, gz)
    bt = Batch()
    f = Frame(bt, ROOT_X, cy, PT, yaw=0.0)
    gz_lz = gz - PT  # boardwalk top in deck-local height (about -1)
    build_deck(f)
    build_railings(f)
    build_entry_sign(f, gz_lz)
    build_stalls(f)
    build_head(f)
    build_lamps(f)
    actors, instances = bt.flush()
    spawn_texts()
    spawn_lights()
    log("built: pier at y %.0f (stem 60 m + 30x24 m head), 6 stalls, 6 shared tables, "
        "end bar, entry sign; %d ISM actors, %d instances, %d texts, %d lights" % (
            cy, actors, instances, len(TEXTS), len(LIGHTS)))
    log("note: the boardwalk rail still crosses the pier root at x ~6485; "
        "the PC opens a gate there (bay-pier precedent), this script touches nothing existing")
    return True


def main():
    try:
        # Re-check every reused asset before touching the old build, so a
        # missing asset leaves the previous build standing.
        missing = [p for p in list(REUSED.values()) + [CUBE, CYL, SPHERE, TEXT_MAT]
                   if not unreal.EditorAssetLibrary.does_asset_exist(p)]
        if missing:
            log("missing assets, old build left intact: %s" % ", ".join(missing))
            raise RuntimeError("missing assets: %s" % ", ".join(missing))
        for a in eas.get_all_level_actors():
            if a.get_actor_label().startswith(P):
                eas.destroy_actor(a)
        log("removed previous %s actors" % P)
        ok = run()
        log("counts: %s" % (", ".join("%s %d" % kv for kv in sorted(CNT.items())) or "none"))
        log("skipped by clearance: %d" % (CLEAR.skipped if CLEAR else 0))
        log("DONE" if ok else "DONE (nothing built)")
    except Exception:
        log("ERROR:\n" + traceback.format_exc())
        print("[phfpx] ERROR\n" + traceback.format_exc())
    finally:
        if LOG_PATH:
            try:
                with open(LOG_PATH, "w") as fh:
                    fh.write("\n".join(L) + "\n")
            except Exception as ex:  # noqa: BLE001
                print("[phfpx] log not written: %s" % ex)


main()
