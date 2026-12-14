"""par_night_market_boats (job 957, prefix pnmbx_, folder City/Paradise/MarketBoats).

SWARM.md table row 957, word for word:
"| 957 | `par_night_market_boats` | Night market boats: moored food boats along a quay
with lantern strings, tables and a dock walk | `pnmbx_` | `City/Paradise/MarketBoats` |  | open |"

Governing section (SWARM.md, "Passes on 825-917 and paradise layer 11 (918-958, Dec 14)"),
word for word in substance: "941-958 are add-only hangouts for every family: own prefix
and folder, `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`,
skip and log where that finds nothing, invented names, no people, no real brands, no
browns on furniture, never Ryan's tower, clear of every earlier job's pieces and every
boat lane. Every merge gate and RULES.md rule holds. No final pass." Plus RULES.md:
additions only, one Clearance at the start, check before placing and claim after,
destroy only your own prefix, never save, and the Dec 13 utopia rule (places where
people gather and talk). The City build-out look also governs: whites, greys, glass,
dark metal, no browns, real proportions, invented names only.

Where (all read at run time; a blocked cluster is skipped whole and logged):
the west boardwalk quay of the bay (tower_city_bay shore deck x 5600..6500, deck top
z -3700, coping at x 6440..6500, rail at x 6485), which fronts open bay water
(WATER_A: x >= 6500, y >= -9000, water surface WZ -3750). Three planned cluster
centres along that quay (y 3900 north gap, y -900 mid gap, y -6600 south gap), each
searched in 200 cm steps up to +-1600 cm, trio of boats first, then a pair, then a
single boat. A candidate is refused, with the reason logged, when its box touches a
hard exclusion (the two bay pier decks, the marina field, the port search water),
stands in the River Walk keep-out, crosses the north-east shipping-lane wedge, does
not trace open water under every hull and dock-walk sample point, traces no standable
boardwalk shore for a gangplank, or city_clear reports its whole box blocked
(allow_water=True: these pieces float, as in jobs 29, 372, 394 and 649; real
obstacles still block). Each built cluster is claimed whole. Nothing existing is
hidden, moved, re-materialled or destroyed. The boardwalk rail crosses each
gangplank landing exactly as it crosses the bay piers and job 832's pier root (the
PC opens a gate there; this script touches nothing existing).

What it builds (per cluster, built into a scratch batch and merged only on success):
- A floating dock walk paralleling the quay (centre x 6850, deck top 45 cm over the
  water, 5 m wide, length by cluster size): dark floats below, paved deck in three
  slabs with 2 cm expansion gaps and dark edge bands, a warm LED line under the
  boat edge, steel mooring piles at the corners and between boats, cleats and
  fenders on the boat edge, grab posts at each serving counter, west and end rails
  (west rail segmented round the two gangplank gaps), hollow planters with leafy
  shrubs at both ends, bins, lantern poles along the west edge, shared tables
  with benches, place plates and a table lantern each, stools along the boat
  counters, and a lit entrance pylon ("LANTERN QUAY") at the north end.
- One to three moored food boats east of the dock walk, bow north (yaw 90), each
  900 x 300 cm from the bay kit's lofted hull meshes (bottom, stripe, topsides,
  deck layers, reused under this prefix and verified before anything is destroyed):
  gloss hull paints rotating (deep teal, oxblood, white, navy), a grey sole over the
  flat aft deck, steel rub rail amidships, rope fenders and cleats on the dock
  side, a stern lantern. Specialties rotate by site: a noodle boat, a skewer boat
  and a tea-and-melon boat, each with a granite-topped serving counter on the dock
  side (LED line, brass foot rail and brackets, menu board with lit words), three
  lidded steam pots, bowl stacks, a back prep cabinet with a bottle shelf, a
  striped canvas canopy on black posts with a lit specialty sign on the dock edge,
  hanging paper lanterns under the canopy, and a slatted produce crate on the stern
  deck. Boat furniture feet follow the hull sheer (deck rise by station).
- Two brow gangplanks from the dock walk west edge to traced boardwalk ground
  (shore traces must land in the boardwalk/coping height band, skipped per plank
  and logged when they do not; a cluster with no valid gangplank is skipped whole),
  sagging festoon strings pole-to-pole along the dock and from each dock pole to
  the nearest boat canopy corner, hanging paper lanterns, and two warm shadowless
  point lights per cluster. The gaps between boats stay open water: only the
  dock kerb, piles and ropes sit between hulls, so the bay stays passable east of
  the longest hull (x ~7420) everywhere.

Materials: reused bay / street-life / signage mats verified under unreal/Content/
on this branch before any pnmbx_* actor is destroyed; new flat gloss paints, canvas
and paper-lantern materials are created only under /Game/Jobs/par_night_market_boats.
No browns (gloss paints, slate crates, grey rope, cream/teal canvas). One ISM actor
per part and material; texts and lights spawned per piece, all labelled pnmbx_*.
No people, no real brands.

Run in the live editor (PC session only):
    py "Scripts/par_night_market_boats.py"
Log: par_night_market_boats.txt next to this script. Never saves. Safe to re-run.
Units are cm, z is up. Model: Muse Ember 1.1 Free.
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

try:
    import rw_keepout as RWK  # noqa: E402 -- import-safe: pure maths, no build on import
except Exception:  # noqa: BLE001
    RWK = None

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "pnmbx_"
FOLDER = "City/Paradise/MarketBoats"
ASSETS = "/Game/Jobs/par_night_market_boats"   # new materials only here (merge gate rule 5)
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

WZ = -3750.0                    # bay water surface (tower_city_bay.WZ)
DOCK_TOP = WZ + 45.0            # floating dock walk deck top, 45 cm over the water
DOCK_CX = 6850.0                # dock walk centre x (6600..7100 at 500 wide)
BOAT_CX = 7270.0                # boat centreline x: dock east edge 7100 + 20 fender gap + 150 half beam
BOAT_L = 900.0
BOAT_B = 300.0
SPACING = 1020.0                # boat centre spacing along the quay (120 cm tip gap)
BOARD_X = 6470.0                # traced shore landing x (on the coping strip / boardwalk edge)
Z1 = WZ + 370.0                 # top of every cluster clearance box (canopy / pole globes stay under it)
Z0 = WZ - 220.0

TEXT_MAT = "/Game/City/Storefronts/M_SF_TextNeon"

L = []
STAT = {}
TEXT_Q = []                     # (label, words, x, y, z, yaw, size, colour)
LIGHT_Q = []                    # (label, x, y, z, candela, radius)


def log(msg):
    L.append(str(msg))
    print("[pnmbx] " + str(msg))


def count(key, n=1):
    STAT[key] = STAT.get(key, 0) + n


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw=0.0, pitch=0.0, sx=1.0, sy=None, sz=None, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]


def ism_actor(label, sm, mat, transforms, shadow=True):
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for _m in comp.get_materials():
        if _m is not None:
            mel.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    if not shadow:
        comp.set_editor_property("cast_shadow", False)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("bulb", "wire", "led", "glow", "lantern", "leaf", "paper", "produce", "glass")


class Batch:
    """Queues instances by (part, mesh, material); one ISM actor per queue at flush."""

    def __init__(self):
        self.q = {}
        self.warned = 0

    def _add(self, key, mesh, mat, t):
        mname = mat.get_name() if mat is not None else "-"
        self.q.setdefault((key, mesh, mname), (mat, []))[1].append(t)

    def box(self, key, mat, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if sx < 0.5 or sy < 0.5 or sz < 0.5:
            if self.warned < 20:
                log(f"WARNING: degenerate box {key} at ({x:.0f},{y:.0f},{z:.0f}) "
                    f"{sx:.1f}x{sy:.1f}x{sz:.1f}, skipped")
            self.warned += 1
            return
        self._add(key, CUBE, mat, xform(x, y, z, yaw, pitch, sx / 100.0, sy / 100.0, sz / 100.0, roll))

    def cyl(self, key, mat, x, y, z0, z1, r, yaw=0.0, pitch=0.0, roll=0.0):
        h = abs(z1 - z0)
        if h < 0.5 or r < 0.5:
            return
        self._add(key, CYL, mat, xform(x, y, (z0 + z1) / 2.0, yaw, pitch, r / 50.0, r / 50.0, h / 100.0, roll))

    def ell(self, key, mat, x, y, z, rx, ry, rz, yaw=0.0):
        if rx < 0.5 or ry < 0.5 or rz < 0.5:
            return
        self._add(key, SPHERE, mat, xform(x, y, z, yaw, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, key, mesh, mat, t):
        self._add(key, mesh, mat, t)

    def flush(self):
        names = {}
        for (key, _mesh, _mname) in self.q:
            names[key] = names.get(key, 0) + 1
        n = 0
        for (key, mesh, mname), (mat, ts) in sorted(self.q.items(), key=lambda kv: (kv[0][0], kv[0][2], kv[0][1])):
            if names[key] == 1:
                label = key
            else:
                short = mesh.split("/")[-1].replace("SM_", "") if isinstance(mesh, str) else mesh.get_name()
                label = f"{key}_{mname}_{short}"
            ism_actor(label, mesh, mat, ts, shadow=not key.startswith(NO_SHADOW))
            n += len(ts)
        log(f"instanced {n} pieces in {len(self.q)} actors")
        count("instances", n)
        count("ism_actors", len(self.q))
        self.q = {}
        return n


class Frame:
    """A local frame: +lx forward, +ly to its left, z up from oz."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw
        r = math.radians(yaw)
        self.c, self.s = math.cos(r), math.sin(r)

    def w(self, lx, ly):
        return self.ox + self.c * lx - self.s * ly, self.oy + self.s * lx + self.c * ly

    def sub(self, lx, ly, yaw=0.0, dz=0.0):
        x, y = self.w(lx, ly)
        return Frame(self.b, x, y, self.oz + dz, self.yaw + yaw)

    def box(self, key, mat, lx, ly, lz, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.w(lx, ly)
        self.b.box(key, mat, x, y, self.oz + lz, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def slab(self, key, mat, lx0, lx1, ly0, ly1, z0, z1):
        self.box(key, mat, (lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0, (z0 + z1) / 2.0,
                 abs(lx1 - lx0), abs(ly1 - ly0), abs(z1 - z0))

    def cyl(self, key, mat, lx, ly, z0, z1, r):
        x, y = self.w(lx, ly)
        self.b.cyl(key, mat, x, y, self.oz + z0, self.oz + z1, r)

    def ell(self, key, mat, lx, ly, lz, rx, ry, rz, yaw=0.0):
        x, y = self.w(lx, ly)
        self.b.ell(key, mat, x, y, self.oz + lz, rx, ry, rz, self.yaw + yaw)

    def rod(self, key, mat, a, b, w, h=None):
        """A straight bar of square section w (x h) from local point a to b (each (lx, ly, lz))."""
        h = w if h is None else h
        dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
        self.box(key, mat, (a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0, (a[2] + b[2]) / 2.0,
                 ln, w, h, yaw, pitch)

    def text(self, label, words, lx, ly, lz, normal_deg, size, colour):
        x, y = self.w(lx, ly)
        TEXT_Q.append((label, words, x, y, self.oz + lz, self.yaw + normal_deg, size, colour))

    def aabb(self, lx0, lx1, ly0, ly1):
        pts = [self.w(a, b) for a in (lx0, lx1) for b in (ly0, ly1)]
        return min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)


def world_rod(b, key, mat, p, q, w, h=None):
    Frame(b, 0.0, 0.0, 0.0).rod(key, mat, p, q, w, h)


def seg_tube(b, key, mat, pa, pb, r):
    """A round bar between two world points pa, pb (each (x, y, z))."""
    dx, dy, dz = pb[0] - pa[0], pb[1] - pa[1], pb[2] - pa[2]
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    if ln < 1.0 or r <= 0.3:
        return
    yaw = math.degrees(math.atan2(dy, dx))
    pitch = math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
    b._add(key, CYL, mat, xform((pa[0] + pb[0]) / 2.0, (pa[1] + pb[1]) / 2.0, (pa[2] + pb[2]) / 2.0,
                                yaw, pitch, r / 50.0, r / 50.0, ln / 100.0))


def strand(b, pa, pb):
    """A sagging festoon wire between two world points, with bulbs at the nodes."""
    span = math.hypot(pb[0] - pa[0], pb[1] - pa[1])
    sag = min(0.05 * span, 30.0)
    n = 10
    pts = []
    for j in range(n + 1):
        t = j / float(n)
        pts.append((pa[0] + (pb[0] - pa[0]) * t, pa[1] + (pb[1] - pa[1]) * t,
                    pa[2] + (pb[2] - pa[2]) * t - sag * 4.0 * t * (1.0 - t)))
    for j in range(n):
        world_rod(b, "wire", M["wire"], pts[j], pts[j + 1], 0.9)
        if 0 < j < n:
            x, y, z = pts[j]
            b.ell("bulb", M["bulb_warm"], x, y, z - 5.0, 3.0, 3.0, 4.2)
            b.cyl("bulb_socket", M["black"], x, y, z - 2.0, z + 0.6, 1.2)
            count("string_bulbs")


# ------------------------------------------------------------------ materials (reuse verified first, then make ours in ASSETS)
REUSE_MATS = {
    "deck_pave": "/Game/Bay/MI_Bay_PaveLight",
    "trim": "/Game/Bay/M_Bay_Trim",
    "steel": "/Game/Bay/M_Bay_Steel",
    "white": "/Game/Bay/M_Bay_BoatWhite",
    "granite": "/Game/City/Grid/MI_Grid_Granite",
    "stone_white": "/Game/Bay/MI_Bay_StoneWhite",
    "concrete": "/Game/Bay/MI_Bay_ConcreteWhite",
    "navy": "/Game/Bay/BoatsDetail/M_Boatd_GelNavy",
    "antifoul": "/Game/Bay/BoatsDetail/M_Boatd_Antifoul",
    "brush": "/Game/City/StreetLife/M_Lifex_BrushedSteel",
    "black": "/Game/City/StreetLife/M_Lifex_Black",
    "wire": "/Game/City/StreetLife/M_Lifex_Wire",
    "bulb_warm": "/Game/City/StreetLife/M_Lifex_BulbWarm",
    "brass": "/Game/City/Storefronts/MI/MI_SF_BrassGold",
    "leaf": "/Game/Bay/M_Bay_Leaf",
    "soil": "/Game/City/Plazas/M_PLZ_Soil",
    "fruit_green": "/Game/City/StreetLife/M_Lifex_FruitGreen",
    "fruit_orange": "/Game/City/StreetLife/M_Lifex_FruitOrange",
    "fruit_red": "/Game/City/StreetLife/M_Lifex_FruitRed",
    "flower_gold": "/Game/City/StreetLife/M_Lifex_FlowerGold",
    "sign_panel": "/Game/City/Signage/M_SGN_Charcoal",
    "glow_warm": "/Game/City/Signage/M_SGN_GlowWarm",
    "crate_cream": "/Game/City/StreetLife/M_Lifex_PlanterConcrete",
}
# key: (asset name, linear rgb, roughness, metallic, emissive) -- gloss paints / canvas / lanterns, no browns
NEW_MATS = {
    "hull_teal": ("M_Pnmbx_HullTeal", (0.008, 0.160, 0.170), 0.18, 0.0, 0.0),
    "hull_ox": ("M_Pnmbx_HullOxblood", (0.280, 0.020, 0.030), 0.18, 0.0, 0.0),
    "canvas_cream": ("M_Pnmbx_CanvasCream", (0.780, 0.740, 0.640), 0.90, 0.0, 0.0),
    "canvas_teal": ("M_Pnmbx_CanvasTeal", (0.030, 0.220, 0.240), 0.90, 0.0, 0.0),
    "canvas_coral": ("M_Pnmbx_CanvasCoral", (0.650, 0.160, 0.080), 0.85, 0.0, 0.0),
    "crate_slate": ("M_Pnmbx_CrateSlate", (0.160, 0.200, 0.200), 0.60, 0.25, 0.0),
    "sole_grey": ("M_Pnmbx_SoleGrey", (0.320, 0.340, 0.360), 0.55, 0.0, 0.0),
    "cushion_grey": ("M_Pnmbx_CushionGrey", (0.620, 0.620, 0.600), 0.90, 0.0, 0.0),
    "rope": ("M_Pnmbx_RopeGrey", (0.550, 0.540, 0.500), 0.90, 0.0, 0.0),
    "lantern_red": ("M_Pnmbx_LanternRed", (0.850, 0.180, 0.080), 0.60, 0.0, 2.5),
    "lantern_amber": ("M_Pnmbx_LanternAmber", (1.000, 0.620, 0.200), 0.60, 0.0, 2.5),
}
M = {}

HULL_MESHES = {
    "bottom": "/Game/Bay/BoatsDetail/SM_Boatd_HullBottom",
    "stripe": "/Game/Bay/BoatsDetail/SM_Boatd_HullStripe",
    "top": "/Game/Bay/BoatsDetail/SM_Boatd_HullTopsides",
    "deck": "/Game/Bay/BoatsDetail/SM_Boatd_HullDeck",
}


def flat_material(name, rgb, rough, metal, emit):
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


def load_assets_first():
    """Verify every reused asset path before anything is destroyed (a missing one
    stops the run with the previous build intact); then make this job's own flat
    paints under ASSETS and load the bay hull meshes the boats are built from."""
    for key, path in REUSE_MATS.items():
        if not unreal.EditorAssetLibrary.does_asset_exist(path):
            raise RuntimeError(f"reused material missing on main: {path} (key {key})")
        m = unreal.load_asset(path)
        if m is None:
            raise RuntimeError(f"reused material did not load: {path} (key {key})")
        M[key] = m
    if not unreal.EditorAssetLibrary.does_asset_exist(TEXT_MAT):
        raise RuntimeError(f"text material missing on main: {TEXT_MAT}")
    for key, path in HULL_MESHES.items():
        if not unreal.EditorAssetLibrary.does_asset_exist(path):
            raise RuntimeError(f"bay hull mesh missing on main: {path} (key {key})")
        if unreal.load_asset(path) is None:
            raise RuntimeError(f"bay hull mesh did not load: {path} (key {key})")
    for key, (name, rgb, rough, metal, emit) in NEW_MATS.items():
        M[key] = flat_material(name, rgb, rough, metal, emit)
    log(f"materials: {len(REUSE_MATS)} reused (verified), {len(NEW_MATS)} made in {ASSETS}; "
        f"{len(HULL_MESHES)} bay hull meshes verified")


def destroy_own():
    n = 0
    for a in list(ea.get_all_level_actors()):
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
            n += 1
    log(f"destroyed {n} existing {P}* actors from earlier runs (own prefix only)")
    count("destroyed", n)


# ------------------------------------------------------------------ bay hull maths (copied from bay_boats_detail via par_water_taxis)
SHEER = 30.0
SHEER_FROM = 0.30
Z_WL = 20.0
HULL_SQUAT = 0.85


def hull_height(length):
    return min(260.0, max(90.0, 0.11 * length)) * HULL_SQUAT


HH = hull_height(BOAT_L)                    # 84.15 for the 900 cm food boat
KEEL_Z = WZ - HH * Z_WL / 100.0
DECK_Z = KEEL_Z + HH                        # flat aft deck line, WZ + ~67


def deck_rise(lx):
    """Deck rise over the flat line at boat-local lx (stern -450 .. bow +450)."""
    t = (lx + BOAT_L / 2.0) / BOAT_L
    frac = max(0.0, (t - SHEER_FROM) / (1.0 - SHEER_FROM)) ** 2
    return HH * SHEER * frac / 100.0


# ------------------------------------------------------------------ traces
def trace_z(x, y, z_top, z_bot):
    """Top hit z on a short vertical trace, or None. Own pieces are only queued
    (in a Batch) until the final flush, so the ignore list is the empty list."""
    r = unreal.SystemLibrary.line_trace_single(
        unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(),
        unreal.Vector(x, y, z_top), unreal.Vector(x, y, z_bot),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [],
        unreal.DrawDebugTrace.NONE, True)
    h = CC.hit_of(r)
    if h is None:
        return None
    t = h.to_tuple()
    if not t[0]:
        return None
    return float(t[5].z)


def is_open_water(x, y):
    """Open bay water at x, y: no hit, or a hit at the water level. A hit over the
    level is a deck, hull or rock; a hit well under it is the bed or dry ground."""
    h = trace_z(x, y, WZ + 320.0, WZ - 320.0)
    return h is None or WZ - 6.0 <= h <= WZ + 1.0


def rects_overlap(a, b):
    return a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]


def in_shipping_lane(x, y):
    """True inside the north-east sea-channel wedge (city_ocean: heading 40 deg,
    half width 12 deg, falloff to 22 deg) at its radial ramp distance."""
    rad = math.hypot(x, y)
    if rad < 38000.0:
        return False
    ang = abs(math.degrees(math.atan2(y, x)) - 40.0)
    ang = min(ang, 360.0 - ang)
    return ang < 22.0


# Hard exclusions (world x0, x1, y0, y1): the two bay pier decks and the marina
# field from tower_city_bay / job 832, plus the port search water (job 61).
EXCL_RECTS = [
    ("bay pier1 deck", (6500.0, 10700.0, 1300.0, 2100.0)),
    ("bay pier2 deck", (6500.0, 9900.0, -4700.0, -3900.0)),
    ("marina field", (6510.0, 17404.0, 5700.0, 11800.0)),
    ("port search water", (9000.0, 25000.0, 11000.0, 33000.0)),
]

# ------------------------------------------------------------------ produce crate
FRUIT_FILLS = ["fruit_orange", "fruit_red", "flower_gold", "fruit_green"]


def build_crate(g, fill_key):
    """One open slatted crate in frame g (110 x 92 footprint, rim at z 33), heaped
    with produce in three nested layers sitting inside the crate."""
    crate = M["crate_slate"]
    g.box("crate_base", crate, 0.0, 0.0, 2.5, 108.0, 92.0, 5.0)
    for sx in (-50.0, 50.0):
        for sy in (-42.0, 42.0):
            g.box("crate_post", crate, sx, sy, 15.0, 7.0, 7.0, 30.0)
    for zc in (10.0, 19.0, 28.0):
        for sy in (-45.0, 45.0):
            g.box("crate_slat", crate, 0.0, sy, zc, 108.0, 4.0, 6.0)
        for sx in (-53.0, 53.0):
            g.box("crate_slat", crate, sx, 0.0, zc, 4.0, 90.0, 6.0)
    for sy in (-45.0, 45.0):
        g.box("crate_rim", M["crate_cream"], 0.0, sy, 31.5, 112.0, 6.0, 3.0)
    for sx in (-53.0, 53.0):
        g.box("crate_rim", M["crate_cream"], sx, 0.0, 31.5, 6.0, 96.0, 3.0)
    layers = [(16.0, 0.0, 0.0, 5, 3), (29.0, 9.0, 8.0, 4, 2), (41.0, 0.0, 0.0, 3, 2)]
    for zc, ox, oy, nx, ny in layers:
        for ix in range(nx):
            for iy in range(ny):
                px = ox + (ix - (nx - 1) / 2.0) * 19.0
                py = oy + (iy - (ny - 1) / 2.0) * 26.0
                g.ell("produce_" + fill_key, M[fill_key], px, py, zc, 10.5, 10.5, 10.5)
    count("crates")


# ------------------------------------------------------------------ one food boat
SPECIALTIES = [
    ("noodles", "NOODLES", "NOODLES - SOUP - TEA", ("canvas_cream", "canvas_teal")),
    ("skewers", "SKEWERS", "SKEWERS - RICE - CORN", ("canvas_cream", "canvas_coral")),
    ("tea", "TEA & MELON", "TEA - MELON - MOCHI", ("canvas_teal", "canvas_cream")),
]
HULL_TOPS = ["hull_teal", "hull_ox", "white", "navy"]
HULL_STRIPES = ["white", "navy", "hull_teal", "white"]


def build_boat(b, cx, cy, spec_idx, hull_idx, boat_no):
    """Queue one moored food boat (bow north, serving face +ly toward the dock walk)
    into batch b. Returns its Frame (oz = flat deck line DECK_Z)."""
    _key, sign_words, menu_words, canopy_mats = SPECIALTIES[spec_idx % len(SPECIALTIES)]
    yaw = 90.0
    f = Frame(b, cx, cy, DECK_Z, yaw)
    # lofted bay-kit hull: origin at the stern keel, scaled stern->bow as par_water_taxis does
    sx, sy = f.w(-BOAT_L / 2.0, 0.0)
    ht = xform(sx, sy, KEEL_Z, yaw, 0.0, BOAT_L / 100.0, BOAT_B / 33.0, HH / 100.0)
    b.mesh("hull_bottom", HULL_MESHES["bottom"], M["antifoul"], ht)
    b.mesh("hull_stripe", HULL_MESHES["stripe"], M[HULL_STRIPES[hull_idx % len(HULL_STRIPES)]], ht)
    b.mesh("hull_top", HULL_MESHES["top"], M[HULL_TOPS[hull_idx % len(HULL_TOPS)]], ht)
    b.mesh("hull_deck", HULL_MESHES["deck"], M["concrete"], ht)
    # grey sole over the flat aft deck (deck rise there is under 1 cm), steel rub rail amidships
    f.slab("boat_sole", M["sole_grey"], -440.0, -60.0, -100.0, 100.0, -2.0, 1.5)
    for sgn in (1, -1):
        pts = [(lx, sgn * 149.0, deck_rise(lx) + 2.0) for lx in (-340.0, -190.0, -40.0, 110.0, 200.0)]
        for p0, p1 in zip(pts, pts[1:]):
            f.rod("rub_rail", M["brush"], p0, p1, 4.0)
    # serving counter on the dock side (+ly): black body sunk 6 cm into the deck curve,
    # granite top with overhang, LED line and brass foot rail on the serving face
    f.box("counter_body", M["black"], -110.0, 82.0, 44.0, 440.0, 76.0, 100.0)
    f.box("counter_top", M["granite"], -110.0, 84.0, 96.0, 460.0, 92.0, 4.0)
    f.box("counter_led", M["glow_warm"], -110.0, 121.0, 86.0, 430.0, 2.0, 2.0)
    for lx in (-302.0, -272.0, 52.0, 82.0):
        f.box("counter_reveal", M["brush"], lx, 121.0, 44.0, 3.0, 2.0, 80.0)
    f.rod("counter_footrail", M["brass"], (-320.0, 133.0, 26.0), (100.0, 133.0, 26.0), 3.0)
    for lx in (-280.0, -110.0, 60.0):
        f.rod("counter_bracket", M["steel"], (lx, 120.0, 18.0), (lx, 133.0, 26.0), 2.0)
    # three lidded steam pots on the counter back row, bowl stacks at both ends
    for lx in (-250.0, -110.0, 30.0):
        f.cyl("steam_pot", M["brush"], lx, 58.0, 98.0, 120.0, 19.0)
        f.cyl("steam_pot_lid", M["brush"], lx, 58.0, 120.0, 124.0, 20.0)
        f.ell("steam_pot_knob", M["black"], lx, 58.0, 127.0, 4.5, 4.5, 4.0)
    for lx in (-315.0, 85.0):
        for k in range(3):
            f.cyl("bowl_stack", M["white"], lx, 102.0, 98.0 + k * 6.0, 103.0 + k * 6.0, 12.0)
    # lit menu board on the serving face, words 2 cm proud of its face
    f.box("menu_board", M["sign_panel"], -110.0, 120.0, 48.0, 260.0, 2.0, 52.0)
    f.text(f"menu{boat_no}", menu_words, -110.0, 123.0, 48.0, 90.0, 11.0,
           unreal.Color(r=255, g=220, b=170, a=255))
    # back prep cabinet on the far side with a granite top, two shelf posts and a bottle shelf
    f.box("prep_cabinet", M["black"], -110.0, -92.0, 40.0, 440.0, 62.0, 92.0)
    f.box("prep_top", M["granite"], -110.0, -92.0, 88.0, 450.0, 70.0, 4.0)
    for lx in (-315.0, 95.0):
        f.box("shelf_post", M["black"], lx, -100.0, 125.0, 5.0, 5.0, 74.0)
    f.box("shelf_board", M["granite"], -110.0, -100.0, 162.0, 430.0, 28.0, 4.0)
    for k in range(6):
        bx = -280.0 + k * 68.0
        f.cyl("bottle_body", M["navy"], bx, -100.0, 164.0, 186.0, 5.0)
        f.cyl("bottle_neck", M["navy"], bx, -100.0, 186.0, 194.0, 2.0)
    # produce crate on the stern sole, a second crate at the serving end on the deck rise there
    build_crate(f.sub(-385.0, -35.0, 0.0, 1.5), FRUIT_FILLS[boat_no % len(FRUIT_FILLS)])
    build_crate(f.sub(165.0, 45.0, 0.0, deck_rise(165.0) - 1.0), FRUIT_FILLS[(boat_no + 2) % len(FRUIT_FILLS)])
    # canopy: four posts (feet on the deck sheer), top rails, striped panels along the boat
    top = 238.0
    for px in (-340.0, 140.0):
        for py in (-105.0, 105.0):
            foot = deck_rise(px) + 1.0
            f.box("canopy_post", M["black"], px, py, (foot + top) / 2.0, 7.0, 7.0, top - foot)
            f.cyl("canopy_foot", M["brush"], px, py, foot, foot + 3.0, 9.0)
    for py in (-105.0, 105.0):
        f.box("canopy_rail", M["black"], -100.0, py, top - 4.0, 494.0, 6.0, 8.0)
    for px in (-340.0, 140.0):
        f.box("canopy_rail_end", M["black"], px, 0.0, top - 4.0, 6.0, 216.0, 8.0)
    for k in range(4):
        f.box("canopy_panel", M[canopy_mats[k % 2]], -278.75 + k * 122.5, 0.0, top + 1.0, 122.5, 220.0, 3.0)
    # lit specialty sign mounted under the dock-side canopy rail (board top overlaps the
    # rail underside), words proud of its dock-facing face
    f.box("sign_board", M["sign_panel"], -110.0, 109.0, 210.0, 440.0, 6.0, 44.0)
    f.box("sign_strip", M["brass"], -110.0, 109.0, 226.0, 440.0, 8.0, 4.0)
    f.text(f"sign{boat_no}", sign_words, -110.0, 114.0, 210.0, 90.0, 22.0,
           unreal.Color(r=255, g=225, b=180, a=255))
    # hanging paper lanterns under the canopy on the dock half
    for li, lx in enumerate((-260.0, -100.0, 60.0)):
        f.cyl("lantern_drop", M["black"], lx, 70.0, 212.0, top, 1.2)
        mk = "lantern_red" if (boat_no + li) % 2 else "lantern_amber"
        f.ell("paper_lantern", M[mk], lx, 70.0, 202.0, 14.0, 14.0, 12.0)
        f.cyl("lantern_cap", M["black"], lx, 70.0, 212.0, 215.0, 5.0)
    # rope fenders and cleats on the dock side, stern lantern at the transom
    for lx in (-250.0, -40.0, 170.0):
        f.cyl("fender", M["rope"], lx, 158.0, deck_rise(lx) - 42.0, deck_rise(lx) + 2.0, 9.0)
        f.rod("fender_line", M["black"], (lx, 158.0, deck_rise(lx) + 2.0), (lx, 149.0, deck_rise(lx) + 8.0), 1.6)
    for lx in (-320.0, 320.0):
        f.box("cleat", M["brush"], lx, 122.0, deck_rise(lx) + 4.0, 26.0, 10.0, 6.0)
    f.cyl("stern_lantern_post", M["black"], -432.0, 88.0, deck_rise(-432.0), deck_rise(-432.0) + 62.0, 2.2)
    f.ell("paper_lantern_stern", M["lantern_amber"], -432.0, 88.0, deck_rise(-432.0) + 72.0, 11.0, 11.0, 10.0)
    count("boats")
    return f


# ------------------------------------------------------------------ dock walk pieces
def rail_run(f, lx0, lx1, ly, z0=0.0):
    """Posts every ~400 cm plus top and mid rails between local points (lx0, ly) and (lx1, ly)."""
    ln = abs(lx1 - lx0)
    n = max(1, int(math.ceil(ln / 400.0)))
    for i in range(n + 1):
        lx = lx0 + (lx1 - lx0) * i / float(n)
        f.box("rail_post", M["brush"], lx, ly, z0 + 52.0, 5.0, 5.0, 105.0)
        f.cyl("rail_base", M["steel"], lx, ly, z0, z0 + 2.0, 7.0)
    for h in (100.0, 55.0):
        f.rod("rail", M["brush"], (lx0, ly, z0 + h), (lx1, ly, z0 + h), 3.5)
    count("rail_runs")


def planter(f, lx, ly):
    """A hollow steel planter (220 along lx x 44 across ly) with soil, coping and shrubs."""
    for sy in (-20.0, 20.0):
        f.box("planter_wall", M["black"], lx, ly + sy, 28.0, 220.0, 4.0, 56.0)
    for sx in (-108.0, 108.0):
        f.box("planter_wall_end", M["black"], lx + sx, ly, 28.0, 4.0, 44.0, 56.0)
    f.slab("planter_soil", M["soil"], lx - 104.0, lx + 104.0, ly - 17.0, ly + 17.0, 42.0, 48.0)
    for sy in (-21.0, 21.0):
        f.box("planter_coping", M["granite"], lx, ly + sy, 58.0, 224.0, 6.0, 4.0)
    for i, dx in enumerate((-62.0, 0.0, 62.0)):
        f.ell("leaf_shrub", M["leaf"], lx + dx, ly, 72.0, 26.0, 20.0, 24.0, yaw=(i * 120.0) % 360.0)
    count("planters")


def shared_table(f, lx, ly):
    """A long shared table (180 x 70) with benches on both long sides, a lantern
    and two place plates on top. Legs butt the top slab underside."""
    for sx in (-72.0, 72.0):
        for sy in (-24.0, 24.0):
            f.box("table_leg", M["black"], lx + sx, ly + sy, 36.0, 5.0, 5.0, 72.0)
    for sy in (-24.0, 24.0):
        f.rod("table_stretcher", M["black"], (lx - 72.0, ly + sy, 18.0), (lx + 72.0, ly + sy, 18.0), 4.0)
    f.box("table_top", M["stone_white"], lx, ly, 73.5, 180.0, 70.0, 3.0)
    for sy in (-62.0, 62.0):
        f.slab("bench_seat", M["concrete"], lx - 80.0, lx + 80.0, ly + sy - 17.0, ly + sy + 17.0, 44.0, 48.0)
        for sx in (-62.0, 62.0):
            f.box("bench_leg", M["black"], lx + sx, ly + sy, 22.0, 5.0, 26.0, 44.0)
    f.cyl("table_lantern_base", M["black"], lx, ly, 75.0, 77.0, 8.0)
    f.ell("table_lantern", M["lantern_amber"], lx, ly, 85.0, 9.0, 9.0, 8.0)
    f.cyl("table_lantern_cap", M["black"], lx, ly, 93.0, 95.0, 5.0)
    for sx in (-48.0, 48.0):
        f.cyl("plate", M["white"], lx + sx, ly, 75.0, 77.0, 11.0)
        f.box("napkin", M["cushion_grey"], lx + sx, ly - 20.0, 75.8, 16.0, 12.0, 1.6)
    count("shared_tables")


def stool(f, lx, ly):
    f.cyl("stool_base", M["black"], lx, ly, 0.0, 3.0, 19.0)
    f.cyl("stool_stem", M["brush"], lx, ly, 3.0, 58.0, 2.6)
    f.cyl("stool_seat", M["cushion_grey"], lx, ly, 58.0, 64.0, 21.0)


def build_dock(b, cy, size, dock_half, boat_offsets, gangs):
    """Queue the floating dock walk for one cluster into batch b.
    gangs: list of (gang_lx, shore_gz) with a valid traced shore landing."""
    d = Frame(b, DOCK_CX, cy, DOCK_TOP, 90.0)   # lx north along the quay, ly west toward it
    # floats and the paved deck: three slabs along lx with 2 cm expansion gaps
    for sy in (-130.0, 130.0):
        d.slab("dock_float", M["trim"], -dock_half, dock_half, sy - 70.0, sy + 70.0, -215.0, -12.0)
    edges = [(-dock_half, -dock_half / 3.0 - 1.0), (-dock_half / 3.0 + 1.0, dock_half / 3.0 - 1.0),
             (dock_half / 3.0 + 1.0, dock_half)]
    for i, (a0, a1) in enumerate(edges):
        d.slab(f"dock_deck{i}", M["deck_pave"], a0, a1, -235.0, 235.0, -12.0, 0.0)
        for sy in (-242.5, 242.5):
            d.slab("dock_edge", M["trim"], a0, a1, sy - 7.5, sy + 7.5, -12.0, 1.0)
        d.box("dock_led", M["glow_warm"], (a0 + a1) / 2.0, -251.0, -6.0, abs(a1 - a0), 2.0, 3.0)
    # mooring piles: corners past the ends, plus pairs mid-way between boats on the east edge
    pile_spots = [(-dock_half - 80.0, -215.0), (-dock_half - 80.0, 215.0),
                  (dock_half + 80.0, -215.0), (dock_half + 80.0, 215.0)]
    for i in range(len(boat_offsets) - 1):
        mid = (boat_offsets[i] + boat_offsets[i + 1]) / 2.0
        pile_spots.append((mid, -225.0))
    for lx, ly in pile_spots:
        d.cyl("moor_pile", M["steel"], lx, ly, -215.0, 65.0, 11.0)
        d.cyl("moor_pile_wet", M["trim"], lx, ly, -85.0, -20.0, 11.8)
        d.cyl("moor_cap", M["black"], lx, ly, 65.0, 72.0, 14.0)
        d.ell("moor_cap_top", M["black"], lx, ly, 72.0, 14.0, 14.0, 4.0)
    count("mooring_piles", len(pile_spots))
    # cleats on the boat edge at each boat's bow and stern stations
    for off in boat_offsets:
        for lx in (off - 320.0, off + 320.0):
            d.box("dock_cleat_base", M["brush"], lx, -228.0, 1.2, 26.0, 10.0, 2.4)
            d.box("dock_cleat_bar", M["brush"], lx, -228.0, 6.0, 8.0, 26.0, 4.0)
            d.box("dock_cleat_horn", M["brush"], lx, -228.0, 3.0, 24.0, 6.0, 6.0)
    # hanging fenders on the boat edge between the boats
    for off in boat_offsets:
        for dx in (-180.0, 180.0):
            d.cyl("dock_fender", M["white"], off + dx, -258.0, -38.0, 4.0, 11.0)
            d.rod("dock_fender_rope", M["rope"], (off + dx, -258.0, 2.0), (off + dx, -244.0, 12.0), 1.4)
    # grab posts at each serving counter, stools facing the boats along the east edge
    for off in boat_offsets:
        d.cyl("grab_post", M["brush"], off, -238.0, 0.0, 95.0, 2.2)
        d.ell("grab_ball", M["brush"], off, -238.0, 97.0, 4.0, 4.0, 4.0)
        for dx in (-270.0, -90.0, 90.0, 270.0):
            stool(d, off + dx, -195.0)
    # shared tables (filtered to this dock length), planters at both ends, bins at the east corners
    for lx in (-1050.0, -350.0, 350.0, 1050.0):
        if abs(lx) <= dock_half - 250.0:
            shared_table(d, lx, 35.0)
    planter(d, -(dock_half - 190.0), 120.0)
    planter(d, dock_half - 190.0, 120.0)
    for lx in (-(dock_half - 260.0), dock_half - 260.0):
        d.cyl("litter_bin", M["black"], lx, -175.0, 0.0, 55.0, 17.0)
        d.cyl("bin_rim", M["brush"], lx, -175.0, 55.0, 58.0, 18.0)
    # west rail segmented round the gangplank gaps, plus both end rails (corner posts
    # are the west rail's end posts, at lx = +-(dock_half - 6); end rails add interior posts only)
    edge = dock_half - 6.0
    starts = [-edge] + [g + 110.0 for g, _gz in gangs]
    ends = [g - 110.0 for g, _gz in gangs] + [edge]
    for a0, a1 in zip(starts, ends):
        if a1 - a0 > 60.0:
            rail_run(d, a0, a1, 242.0)
    for lx in (-edge, edge):
        for ly in (-121.0, 0.0, 121.0):
            d.box("rail_post", M["brush"], lx, ly, 52.0, 5.0, 5.0, 105.0)
        for h in (100.0, 55.0):
            d.rod("rail", M["brush"], (lx, -242.0, h), (lx, 242.0, h), 3.5)
    # lantern poles along the west edge (filtered to this dock length)
    pole_lxs = [v for v in (-1400.0, -700.0, 0.0, 700.0, 1400.0) if abs(v) <= dock_half - 200.0]
    for lx in pole_lxs:
        d.cyl("pole_base", M["steel"], lx, 205.0, 0.0, 3.0, 13.0)
        d.cyl("pole_post", M["black"], lx, 205.0, 3.0, 272.0, 2.4)
        d.cyl("pole_collar", M["brass"], lx, 205.0, 238.0, 246.0, 3.4)
        d.ell("paper_lantern_pole", M["lantern_amber"], lx, 205.0, 283.0, 12.0, 12.0, 11.0)
        d.cyl("pole_cap", M["black"], lx, 205.0, 294.0, 297.0, 4.0)
    # lit entrance pylon at the north end, panel facing the quay (+ly)
    pyl = dock_half - 170.0
    for dx in (-60.0, 60.0):
        d.box("pylon_post", M["black"], pyl + dx, 185.0, 102.0, 7.0, 7.0, 204.0)
    d.box("pylon_panel", M["sign_panel"], pyl, 185.0, 178.0, 170.0, 4.0, 46.0)
    d.box("pylon_strip", M["glow_warm"], pyl, 185.0, 203.0, 170.0, 6.0, 3.0)
    d.text("pylon", "LANTERN QUAY", pyl, 189.0, 178.0, 90.0, 16.0,
           unreal.Color(r=255, g=225, b=180, a=255))
    # gangplanks west to the traced boardwalk shore
    for gang_lx, gz in gangs:
        dwx, dwy = d.w(gang_lx, 240.0)
        a = (dwx, dwy, DOCK_TOP + 3.0)
        sh = (BOARD_X, dwy, gz + 3.0)
        world_rod(b, "gangplank", M["trim"], a, sh, 110.0, 5.0)
        d.box("gang_hinge", M["brush"], gang_lx, 246.0, 2.0, 118.0, 10.0, 7.0)
        for side in (1, -1):
            pa = (dwx, dwy + side * 50.0, DOCK_TOP + 92.0)
            ps = (BOARD_X, dwy + side * 50.0, gz + 92.0)
            world_rod(b, "gang_rail", M["brush"], pa, ps, 2.6)
            b.cyl("gang_post", M["brush"], pa[0], pa[1], DOCK_TOP, DOCK_TOP + 92.0, 2.2)
            b.cyl("gang_post", M["brush"], ps[0], ps[1], gz, gz + 92.0, 2.2)
        count("gangplanks")
    count("dock_walks")
    return d, pole_lxs


BQ = Batch()


def try_cluster(clear, cy, size, site_label, site_idx):
    """Check and build one cluster (size boats) centred at quay y = cy. True when built."""
    offsets = [(i - (size - 1) / 2.0) * SPACING for i in range(size)]
    dock_half = 700.0 if size == 1 else (1110.0 if size == 2 else 1600.0)
    label = f"{site_label} y {cy:.0f} x{size}"
    rect = (6560.0, 7560.0, cy - dock_half - 100.0, cy + dock_half + 100.0)
    for name, er in EXCL_RECTS:
        if rects_overlap(rect, er):
            log(f"skip {label}: hard exclusion {name} {er}")
            return False
    dock_fr = Frame(None, DOCK_CX, cy, DOCK_TOP, 90.0)
    boat_frs = [Frame(None, BOAT_CX, cy + off, DECK_Z, 90.0) for off in offsets]
    # River Walk keep-out and shipping-lane samples
    samples = [dock_fr.w(lx, ly) for lx in (-dock_half, 0.0, dock_half) for ly in (-200.0, 0.0, 200.0)]
    samples += [(BOAT_CX, cy + off) for off in offsets]
    if RWK is not None:
        for x, y in samples:
            why = RWK.rw_keepout_why(x, y)
            if why:
                log(f"skip {label}: River Walk keep-out at ({x:.0f},{y:.0f}): {why}")
                return False
    for x, y in samples:
        if in_shipping_lane(x, y):
            log(f"skip {label}: shipping lane at ({x:.0f},{y:.0f})")
            return False
    # open water under every hull (5 points) and dock-walk sample (9 points)
    for bf in boat_frs:
        for lx, ly in ((-250.0, -80.0), (-250.0, 80.0), (250.0, -80.0), (250.0, 80.0), (0.0, 0.0)):
            px, py = bf.w(lx, ly)
            if not is_open_water(px, py):
                log(f"skip {label}: no open water at ({px:.0f},{py:.0f}) (deck, hull, rock or bed traced)")
                return False
    for lx in (-dock_half + 200.0, 0.0, dock_half - 200.0):
        for ly in (-150.0, 0.0, 150.0):
            px, py = dock_fr.w(lx, ly)
            if not is_open_water(px, py):
                log(f"skip {label}: no open water under dock walk at ({px:.0f},{py:.0f})")
                return False
    # gangplank shores: traced boardwalk/coping ground at the landing x (stand on traced ground)
    gangs = []
    for gang_lx in (-(dock_half - 350.0), dock_half - 350.0):
        _wx, wy = dock_fr.w(gang_lx, 248.0)
        gz = clear.ground(BOARD_X, wy)
        if gz is None or not (DOCK_TOP - 15.0 <= gz <= DOCK_TOP + 45.0):
            log(f"  {label}: gangplank at y {wy:.0f} skipped (shore ground {gz} not boardwalk height)")
        else:
            gangs.append((gang_lx, float(gz)))
    if not gangs:
        log(f"skip {label}: no standable boardwalk shore for a gangplank")
        return False
    # whole-cluster axis-aligned box (dock walk, hulls, piles, lantern tops), east of the quay rail
    x0 = y0 = 1e18
    x1 = y1 = -1e18
    for fr, lx0, lx1, ly0, ly1 in [(dock_fr, -dock_half - 130.0, dock_half + 130.0, -275.0, 275.0)] + \
            [(bf, -490.0, 490.0, -200.0, 200.0) for bf in boat_frs]:
        bx0, bx1, by0, by1 = fr.aabb(lx0, lx1, ly0, ly1)
        x0, x1 = min(x0, bx0), max(x1, bx1)
        y0, y1 = min(y0, by0), max(y1, by1)
    if not clear.is_clear(x0, x1, y0, y1, Z0, Z1, margin=50.0, what=label):
        return False
    local = Batch()
    n_text, n_light = len(TEXT_Q), len(LIGHT_Q)
    stat_snap = dict(STAT)
    try:
        d_frame, pole_lxs = build_dock(local, cy, size, dock_half, offsets, gangs)
        boat_frames = []
        for i, off in enumerate(offsets):
            boat_frames.append(build_boat(local, BOAT_CX, cy + off, site_idx + i, site_idx * 2 + i, site_idx * 3 + i))
        # mooring ropes: boat cleats to dock cleats (world points from both frames)
        for bf, off in zip(boat_frames, offsets):
            for blx in (-320.0, 320.0):
                ax, ay = bf.w(blx, 125.0)
                bx, by = d_frame.w(off + blx, -228.0)
                seg_tube(local, "mooring_rope", M["rope"], (ax, ay, DECK_Z + deck_rise(blx) + 8.0),
                         (bx, by, DOCK_TOP + 10.0), 2.4)
                count("mooring_ropes")
        # festoon strings: pole to pole along the dock, then each pole to its nearest canopy corner
        pole_tops = []
        for lx in pole_lxs:
            wx, wy = d_frame.w(lx, 205.0)
            pole_tops.append((wx, wy, DOCK_TOP + 268.0))
        for pa, pb in zip(pole_tops, pole_tops[1:]):
            strand(local, pa, pb)
            count("string_strands")
        canopy_corners = []
        for bf in boat_frames:
            for clx in (-340.0, 140.0):
                wx, wy = bf.w(clx, 105.0)
                canopy_corners.append((wx, wy, DECK_Z + 236.0))
        for pa in pole_tops:
            if not canopy_corners:
                break
            pb = min(canopy_corners, key=lambda q: (q[0] - pa[0]) ** 2 + (q[1] - pa[1]) ** 2)
            strand(local, pa, pb)
            count("string_strands")
    except Exception:  # noqa: BLE001
        del TEXT_Q[n_text:]
        del LIGHT_Q[n_light:]
        STAT.clear()
        STAT.update(stat_snap)
        log(f"skip {label}: build failed, nothing queued:\n{traceback.format_exc()}")
        return False
    for key, (mat, ts) in local.q.items():
        BQ.q.setdefault(key, (mat, []))[1].extend(ts)
    LIGHT_Q.append((f"dock_{site_idx}_{size}", DOCK_CX, cy, DOCK_TOP + 280.0, 700.0, 2000.0))
    LIGHT_Q.append((f"boats_{site_idx}_{size}", BOAT_CX, cy, DECK_Z + 230.0, 500.0, 1600.0))
    clear.claim(x0, x1, y0, y1, Z0, Z1)
    count("clusters")
    desc = ", ".join(f"{SPECIALTIES[(site_idx + i) % 3][1]} boat at y {cy + off:.0f}" for i, off in enumerate(offsets))
    log(f"{label}: built {desc}; dock walk y {cy - dock_half:.0f}..{cy + dock_half:.0f}, "
        f"{len(gangs)} gangplank(s) to traced boardwalk ground")
    return True


def sweep(limit, step):
    """[0, +d, -d, ...] up to limit."""
    out = [0.0]
    d = step
    while d <= limit + 0.001:
        out.append(d)
        out.append(-d)
        d += step
    return out


SITES = [
    (3900.0, "north quay"),
    (-900.0, "mid quay"),
    (-6600.0, "south quay"),
]


def search(clear):
    made = 0
    for si, (cy0, site_label) in enumerate(SITES):
        done = False
        for size in (3, 2, 1):
            for shift in sweep(1600.0, 200.0):
                if try_cluster(clear, cy0 + shift, size, site_label, si):
                    made += 1
                    done = True
                    break
            if done:
                break
        if not done:
            log(f"{site_label} site (planned y {cy0:.0f}): SKIPPED whole "
                 f"(no clear open-water spot for trio, pair or single boat in +-1600 cm)")
    return made


# ------------------------------------------------------------------ lights and text
_SEQ = {"light": 0, "text": 0}
_TEXT_MAT_CACHE = []


def point_light(label, x, y, z, cd, radius):
    lamp = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = lamp.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    try:
        c.set_editor_property("use_temperature", True)
        c.set_editor_property("temperature", 2700.0)
    except Exception:  # noqa: BLE001
        try:
            c.set_editor_property("light_color", unreal.Color(r=255, g=196, b=138, a=255))
        except Exception:  # noqa: BLE001
            pass
    c.set_editor_property("intensity", float(cd))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("cast_shadows", False)
    lamp.set_actor_label(P + f"{label}_{_SEQ['light']}")
    _SEQ["light"] += 1
    lamp.set_folder_path(FOLDER + "/Lights")
    count("lights")


def text_at(label, words, x, y, z, yaw, size, colour):
    """A lit TextRender (its own actor); it reads from the side its +x faces."""
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", words)
    except Exception:  # noqa: BLE001
        c.set_text(words)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color", colour)
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log(f"  text alignment not set for {label}: {e}")
    if not _TEXT_MAT_CACHE:
        _TEXT_MAT_CACHE.append(unreal.load_asset(TEXT_MAT))
        if _TEXT_MAT_CACHE[0] is None:
            log(f"  note: text material {TEXT_MAT} missing, signs use the default text material")
    mat = _TEXT_MAT_CACHE[0]
    if mat is not None:
        try:
            c.set_editor_property("text_material", mat)
        except Exception:  # noqa: BLE001
            pass
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + f"{label}_{_SEQ['text']}")
    _SEQ["text"] += 1
    a.set_folder_path(FOLDER + "/Signs")
    count("signs")


# ------------------------------------------------------------------ run
def run():
    load_assets_first()
    destroy_own()
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    made = search(clear)
    BQ.flush()
    for label, x, y, z, cd, radius in LIGHT_Q:
        try:
            point_light(label, x, y, z, cd, radius)
        except Exception:  # noqa: BLE001
            log(f"  light {label} failed:\n{traceback.format_exc()}")
    for label, words, x, y, z, yaw, size, colour in TEXT_Q:
        try:
            text_at(label, words, x, y, z, yaw, size, colour)
        except Exception:  # noqa: BLE001
            log(f"  sign {label} failed:\n{traceback.format_exc()}")
    log(f"done: {STAT.get('clusters', 0)} clusters ({STAT.get('boats', 0)} food boats), "
        f"{STAT.get('dock_walks', 0)} dock walks, {STAT.get('gangplanks', 0)} gangplanks, "
        f"{STAT.get('shared_tables', 0)} shared tables, {STAT.get('crates', 0)} produce crates, "
        f"{STAT.get('mooring_piles', 0)} mooring piles, {STAT.get('mooring_ropes', 0)} mooring ropes, "
        f"{STAT.get('string_strands', 0)} festoon strands ({STAT.get('string_bulbs', 0)} bulbs), "
        f"{STAT.get('signs', 0)} signs, {STAT.get('lights', 0)} point lights, "
        f"{STAT.get('instances', 0)} instanced pieces in {STAT.get('ism_actors', 0)} actors; "
        f"clearance skipped {clear.skipped} spot(s); planned sites built {made} of {len(SITES)}")


try:
    _base = os.path.splitext(__file__)[0]
except NameError:
    _base = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),
                         "Scripts", "par_night_market_boats")

try:
    run()
except Exception:  # noqa: BLE001
    L.append("ERROR:\n" + traceback.format_exc())
    print("[pnmbx] ERROR\n" + traceback.format_exc())
    raise
finally:
    if BQ.q:
        BQ.flush()
    with open(_base + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
