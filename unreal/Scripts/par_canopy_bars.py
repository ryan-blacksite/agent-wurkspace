"""par_canopy_bars: canopy bars on rooftops downtown (job 703 of the office swarm).

SWARM.md job 703, word for word:
"| 703 | `par_canopy_bars` | Canopy bars on rooftops downtown: a deep pergola covered in vines and lanterns, a
central bar, banquettes, glass balustrades | `pcanx_` | `City/Paradise/CanopyBars` |  | open |"

Governing text (SWARM.md, "Passes on 630-661 and paradise layer 5 (670-716, Dec 13)"), word for word:
"697-716 are add-only hangouts for every family, with the same rules as 650-669: own prefix and folder,
`city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log where that finds nothing,
invented names, no people, no real brands, no browns on furniture, never Ryan's tower, clear of every earlier
job's pieces. ... Anything in the bay stays clear of every boat lane. Every RULES.md pass holds. No final pass."

What it builds (label prefix pcanx_, folder City/Paradise/CanopyBars; existing materials, existing meshes and
engine shapes only, no new assets, nothing hidden, nothing removed except its own prefix):
- Up to four canopy bars on downtown roofs. Roofs are found the way par_rooftop_gardens.py (job 391) finds them:
  a 6 m lattice of downward traces past World Partition HLOD stand-ins and hidden actors, keeping flat points on
  the real buildings' own "_rooftop" slab (hqk_/bldk_/entx_) and on generated downtown towers (towx_, accepted
  only where the trace hits that tower's own actor), at least 15 m over street datum G, clustered by (host actor,
  height). Ryan's tower is outside the scanned grid and a protected area to Clearance anyway. The landmark
  supertall block C-N1 (the observation deck's roof, job 62) is skipped explicitly.
- A roof plane another job has already dressed is skipped whole (pieces from hrtx_, amdtx_, pskx_, wsbx_, prcx_,
  prgx_, pdjx_, prhtx_, prtx_, prkx_, psgdx_, pobsx_, pobx_, pyogx_, pkdx_, nl332x_, obsx_). One bar per roof plane
  and per host building, bars at least 80 m apart, up to four. Largest traced roofs first.
- A bar spot (24x18 m down to 19x15 m, long axis along x) is searched centre-out inside the traced flat area and
  must pass all of: city_clear.Clearance over its footprint with a 4 m margin (for real buildings a literal
  is_clear(); for towx_ towers only the host tower's own whole-tower bounding box may block, the exception
  hang_rooftops.py and obs_deck.py make, because that box covers its own roof - every other actor still blocks
  at the full margin); no dressed-roof piece within 4 m of the footprint; and a dense trace grid over the whole
  deck (plus a 2 m ring outside it on towx_ towers) landing on the host roof at the one height, so parapet tops,
  penthouses and slab edges reject the spot. The validated box is then claimed. Everything not validated is
  skipped and logged.
- Each bar, on a jointed paver deck with a dark border course, a stone path in from the west gate, and a glass
  balustrade round the edge (gate gap in the west rail, warm cap lights at the gate posts): a deep pergola
  covering most of the deck (black-metal posts, front/back and side beams butted edge to edge, two crossed
  layers of slats on top), the pergola roof and edges covered in climbing vines - real leaf-card clusters
  (SM_Lifex_LeafA/B) with hanging edge strands, vine stems up the corner posts and small white/gold blooms;
  lanterns hanging from the slats in three rows (rod, cap, frame posts, warm glow core, base plate); a central
  double-sided island bar under the pergola (finned steel-and-black body, footrails on supports both sides, a
  jointed white stone top, warm lit strips under the overhang, bottles with necks along the centre, two beer
  taps, glasses and ice wells on the top, stools both sides); banquettes along the north and south pergola
  edges facing the bar (segmented seat and back cushions, throw pillows, coffee tables with a book, a candle
  and a vase); a daybed with side tables at the east end; corner planters inside the pergola and potted shrubs
  at the outer deck corners, all planted with shrubs and leaf cards; its invented name lit on a panel mounted
  flat on the south pergola post faces under the beam; two low warm point lights (no shadows, capped).
  No people, no real brands, no browns.
- Additions only. Destroys only its own pcanx_ actors at the start (re-running is safe). Removes: nothing,
  hides nothing. Instanced: one ISM actor per part across the whole job.

Run in the live editor (PC session only):
    py "Scripts/par_canopy_bars.py"
Log: par_canopy_bars.txt next to this script.
Model: Muse Ember 1.1 Free
"""
import math
import os
import random
import re
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import city_plan as CP  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

P = "pcanx_"
FOLDER = "City/Paradise/CanopyBars"

# ------------------------------------------------------------------ roof finding (par_rooftop_gardens.py's method)
STEP = 600.0             # scan lattice (6 m)
ROOF_MIN = 1500.0        # a roof must be at least this far above street datum G (15 m)
FLAT_TOL = 60.0          # neighbours / support samples count as the same roof within this (cm)
FLAT_R = 320.0           # neighbour sampling radius for the flat test
FLAT_NEED = 6            # of the 8 neighbours
MARGIN = 400.0           # keep 4 m clear of rooftop plant, parapets, cores and hatches
CHECK_H = 420.0          # clearance height over the roof (vine canopy top is deck + ~345)
MAX_BARS = 4
MAX_LIGHTS = 8           # two per bar
MIN_SEP = 8000.0         # bars at least 80 m apart
SEED = 70317

ROOF_SURFACE = re.compile(r"_rooftop(_\d+)?$")   # the real buildings' own roof slab
REAL_PREFIXES = ("hqk_", "bldk_", "entx_")
# jobs that dress downtown roofs: a roof plane carrying any of their pieces is already dressed and is skipped whole
DRESSED_PREFIXES = ("hrtx_", "amdtx_", "pskx_", "wsbx_", "prcx_", "prgx_", "pdjx_", "prhtx_", "prtx_", "prkx_",
                    "psgdx_", "pobsx_", "pobx_", "pyogx_", "pkdx_", "nl332x_", "obsx_")
DressedBox = []          # filled in run(): [(box, label)] for those prefixes, from the Clearance scan

SIZES = [(2400.0, 1800.0), (2200.0, 1650.0), (2000.0, 1550.0), (1900.0, 1500.0)]   # deck (w along x, d along y)
NAMES = ["VINE & LANTERN", "THE PERGOLA CLUB", "CANOPY TERRACE BAR", "UNDER THE VINES"]

# ------------------------------------------------------------------ materials and meshes (all verified under unreal/Content/)
PLZ = "/Game/City/Plazas/"
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
RW = "/Game/City/RiverWalk/Life/"
FURN = "/Game/City/Furniture/"
MATS = {
    "pave": [PLZ + "M_PLZ_Stone"],
    "deck_dark": [PLZ + "M_PLZ_StoneDark"],
    "stone": [PLZ + "M_PLZ_White"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "black": [FURN + "M_Furn_DarkMetal", LX + "M_Lifex_Black"],
    "steel": [PLZ + "M_PLZ_Steel", LX + "M_Lifex_BrushedSteel"],
    "glass": [SF + "MI_SF_Glass"],
    "glow": [SG + "M_SGN_GlowWarm"],
    "bulb": [LX + "M_Lifex_BulbWarm"],
    "leaf": [LX + "MI_Lifex_Leaf_s1", LX + "M_Lifex_LeafA"],
    "leaf2": [LX + "MI_Lifex_Leaf_s3"],
    "vine": [RW + "M_Rwx_VineStem"],
    "cream": [RW + "M_Rwx_CanvasWhite"],
    "charcoal": [RW + "M_Rwx_CushionCharcoal"],
    "teal": [LX + "M_Lifex_AwningTeal"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "soil": [LX + "M_Lifex_Soil"],
    "bottle": [SF + "MI_SF_Bottle"],
    "bloom_white": [LX + "M_Lifex_FlowerWhite"],
    "bloom_gold": [LX + "M_Lifex_FlowerGold"],
}
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"            # on main: unreal/Content/Exterior/Props/SM_ext_shrub.uasset
LEAF_PATHS = ["/Game/City/StreetLife/SM_Lifex_LeafA",  # on main: Content/City/StreetLife/SM_Lifex_LeafA.uasset
              "/Game/City/StreetLife/SM_Lifex_LeafB"]  # on main: Content/City/StreetLife/SM_Lifex_LeafB.uasset
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"           # on main: Content/City/Storefronts/M_SF_Text.uasset

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
NO_SHADOW = ("glass", "glow", "bulb", "leaf")

M = {}
LEAF_MESHES = []         # loaded leaf-card mesh paths (load_materials); empty means ellipsoid fallback
SHRUB_OK = [False]

L = []
COUNTS = {}
SKIPPED = [0]


def log(msg):
    L.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNTS[key] = COUNTS.get(key, 0) + n


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def load_materials():
    """Existing materials only. A key with nothing loadable stops the run before anything is destroyed
    (RULES.md checklist item 8). The leaf-card and shrub meshes degrade to built foliage when missing."""
    for key, paths in MATS.items():
        for i, path in enumerate(paths):
            if not eal.does_asset_exist(path):
                continue
            mat = unreal.load_asset(path)
            if mat is not None:
                M[key] = mat
                if i:
                    log(f"material {key}: first choice missing, using {path}")
                break
        else:
            raise RuntimeError(f"no existing material for '{key}' (tried {', '.join(paths)})")
    for need in (CUBE, CYL, SPHERE):
        if unreal.load_asset(need) is None:
            raise RuntimeError(f"required engine mesh missing: {need}")
    if not eal.does_asset_exist(TEXT_MAT) or unreal.load_asset(TEXT_MAT) is None:
        raise RuntimeError(f"required text material missing: {TEXT_MAT}")
    LEAF_MESHES.clear()
    for path in LEAF_PATHS:
        if eal.does_asset_exist(path) and unreal.load_asset(path) is not None:
            LEAF_MESHES.append(path)
    SHRUB_OK[0] = eal.does_asset_exist(SHRUB) and unreal.load_asset(SHRUB) is not None
    log(f"materials: {len(M)} existing materials loaded; leaf-card meshes: {len(LEAF_MESHES)} of {len(LEAF_PATHS)}; "
        f"shrub mesh: {'yes' if SHRUB_OK[0] else 'no'}")


# ------------------------------------------------------------------ instancing
_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
    if sm is None:
        log(f"mesh {mesh} did not load: {label} skipped")
        return None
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
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts
    for _m in comp.get_materials():
        if _m is not None:
            try:
                base = _m.get_base_material()
            except Exception:  # noqa: BLE001
                continue
            if base is not None and base.get_path_name() not in _flagged:
                _flagged.add(base.get_path_name())
                try:
                    mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
                except Exception as e:  # noqa: BLE001
                    log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """Queues instances by (part label, mesh, material key, no_shadow); flush() makes one ISM actor per queue."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t, no_shadow):
        if mk is not None and mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk, no_shadow), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0),
                  any(w in (mk or "") for w in NO_SHADOW))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        """A cylinder centred on x, y, z, its axis along local z before the turn (pitch 90 lays it along x)."""
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0),
                  any(w in (mk or "") for w in NO_SHADOW))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0),
                  any(w in (mk or "") for w in NO_SHADOW))

    def mesh(self, label, mesh_path, mk, x, y, z, yaw, sx, sy, sz, no_shadow=False):
        self._put(label, mesh_path, mk, xform(x, y, z, yaw, 0.0, 0.0, sx, sy, sz), no_shadow)

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts.extend(other.texts)
        self.lights.extend(other.lights)

    def flush(self):
        n = 0
        for (label, mesh, mk, no_shadow), ts in sorted(self.q.items(), key=lambda kv: kv[0][0]):
            ism_actor(f"{label}_{(mk or 'own')}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      M[mk] if mk is not None else None, ts, not no_shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []
        return n


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces, its outward normal."""
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    a.set_actor_label(P + label)   # first: a failure below still leaves a pcanx_ actor to clean up next run
    a.set_folder_path(FOLDER + "/Signs")
    c = a.text_render
    try:
        c.set_editor_property("text", text)
    except Exception:  # noqa: BLE001
        c.set_text(text)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log(f"  text alignment not set for {label}: {e}")
    try:
        c.set_editor_property("text_material", unreal.load_asset(TEXT_MAT))
    except Exception as e:  # noqa: BLE001
        log(f"  text material not set for {label}: {e}")
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if COUNTS.get("lights", 0) >= MAX_LIGHTS:
        log(f"  light budget used up: {label} skipped")
        return
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    a.set_actor_label(P + label)   # first: a failure below still leaves a pcanx_ actor to clean up next run
    a.set_folder_path(FOLDER + "/Lights")
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    c.set_editor_property("cast_shadows", False)
    bump("lights")


def leaf_cluster(b, x, y, z, s, sz, rng):
    """One leaf-card cluster (or, when the kit meshes did not load, one flattened foliage ellipsoid)."""
    if LEAF_MESHES:
        path = LEAF_MESHES[rng.randrange(len(LEAF_MESHES))]
        b.mesh("leafcard", path, rng.choice(("leaf", "leaf2")), x, y, z, rng.uniform(0.0, 360.0), s, s, sz,
               no_shadow=True)
    else:
        b.ell("leafball", rng.choice(("leaf", "leaf2")), x, y, z + 14.0, 34.0 * s, 30.0 * s, 16.0 * sz + 6.0,
              rng.uniform(0.0, 360.0))
    bump("leaf_cluster")


def shrub(b, x, y, z, s, rng):
    if SHRUB_OK[0]:
        b.mesh("shrub", SHRUB, None, x, y, z, rng.uniform(0.0, 360.0), s, s, s)
        bump("shrub")
    leaf_cluster(b, x + rng.uniform(-6, 6), y + rng.uniform(-6, 6), z + s * 30.0, s * 0.85, s * 0.5, rng)


# ------------------------------------------------------------------ layout
def venue_layout(w, d):
    """Derived dimensions for one bar on a w x d deck, or (None, why) when they cannot hold. Long axis is x."""
    Lp, Dp = w - 340.0, d - 340.0                       # pergola footprint (170 cm in from the deck edges)
    blen = min(920.0, Lp - 640.0)                       # central bar length
    blen_b = Lp - 560.0                                 # banquette length
    if Dp < 1100.0 or blen < 780.0 or blen_b < 800.0:
        return None, f"deck {w:.0f} x {d:.0f} too small for the pergola, bar and banquettes"
    table_y = Dp / 2 - 225.0                            # coffee-table centre (abs) in front of a banquette
    walk = (table_y - 35.0) - 126.0                     # stool back (126) to table edge, min 150 cm kept
    if walk < 150.0:
        return None, f"stool-to-table walkway only {walk:.0f} cm"
    daybed_gap = (Lp / 2 - 150.0 - 37.0) - (blen / 2 + 18.0)
    if daybed_gap < 100.0:
        return None, f"bar-end to daybed gap only {daybed_gap:.0f} cm"
    return {"Lp": Lp, "Dp": Dp, "blen": blen, "blen_b": blen_b, "table_y": table_y}, ""


# ------------------------------------------------------------------ the bar itself (axis-aligned pieces, centre cx, cy)
def build_site(b, scx, scy, zr, w, d, lay, idx, name, rng):
    zd = zr + 12.0                                      # deck (paver) tops
    Lp, Dp = lay["Lp"], lay["Dp"]
    blen, blen_b = lay["blen"], lay["blen_b"]

    def bx(label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        b.box(label, mk, scx + lx, scy + ly, zd + (z0 + z1) / 2.0, sx, sy, z1 - z0, yaw, pitch, roll)

    def cyl1(label, mk, lx, ly, z0, z1, r, pitch=0.0, roll=0.0):
        b.cyl(label, mk, scx + lx, scy + ly, zd + (z0 + z1) / 2.0, z1 - z0, r, 0.0, pitch, roll)

    def rod1(label, mk, lx, ly, zc, length, r, pitch=0.0, roll=0.0):
        """A horizontal cylinder centred on (lx, ly, zc): pitch 90 lays it along x, roll 90 along y."""
        b.cyl(label, mk, scx + lx, scy + ly, zd + zc, length, r, 0.0, pitch, roll)

    def ell1(label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        b.ell(label, mk, scx + lx, scy + ly, zd + zc, rx, ry, rz, yaw)

    # ---- deck: dark sub-slab (roof rel. 0..6), jointed border course (6..13), pale pavers (6..12) inset by the border
    b.box("deck_sub", "deck_dark", scx, scy, zr + 3.0, w, d, 6.0)
    bw = 24.0
    iw, idd = w - 2 * bw, d - 2 * bw
    nx, ny = max(1, int(round(iw / 110.0))), max(1, int(round(idd / 110.0)))
    pw, pd = iw / nx, idd / ny
    for i in range(nx):
        for j in range(ny):
            b.box("deck_pave", "pave", scx - iw / 2 + pw * (i + 0.5), scy - idd / 2 + pd * (j + 0.5), zr + 9.0,
                  pw - 2.0, pd - 2.0, 6.0)
    nseg = max(1, int(round(w / 210.0)))
    for k in range(nseg):                               # south/north border strips, jointed stones
        a, bb = -w / 2 + w * k / nseg, -w / 2 + w * (k + 1) / nseg - 0.6
        for sy in (-1.0, 1.0):
            b.box("deck_bord", "deck_dark", scx + (a + bb) / 2, scy + sy * (d / 2 - bw / 2),
                  zr + 9.5, bb - a, bw, 7.0)
    nseg_y = max(1, int(round((d - 2 * bw) / 210.0)))
    for k in range(nseg_y):                             # west/east border strips, butted between the long strips
        a, bb = -idd / 2 + idd * k / nseg_y, -idd / 2 + idd * (k + 1) / nseg_y - 0.6
        for sx in (-1.0, 1.0):
            b.box("deck_bord", "deck_dark", scx + sx * (w / 2 - bw / 2), scy + (a + bb) / 2, zr + 9.5, bw, bb - a, 7.0)
    # stone path from the west gate to the pergola, jointed slabs sitting on the paver tops
    px = -w / 2 + bw + 45.0
    while px + 44.0 < -Lp / 2 - 8.0:
        bx("deck_path", "concrete", px, 0.0, 0.0, 1.5, 88.0, 150.0)
        px += 92.0

    # ---- glass balustrade on the border tops (border top is zd + 1), gate gap in the west rail
    hw, hd = w / 2 - 12.0, d / 2 - 12.0
    gw = 85.0
    runs = [((-hw, -hd), (-hw, -gw)), ((-hw, gw), (-hw, hd)),
            ((-hw, hd), (hw, hd)), ((hw, hd), (hw, -hd)), ((hw, -hd), (-hw, -hd))]
    posts_done = set()

    def rail_post(lx, ly):
        key = (round(lx), round(ly))
        if key not in posts_done:
            bx("rail_post", "black", lx, ly, 1.0, 113.0, 6.0, 6.0)
            posts_done.add(key)

    for p0, p1 in runs:
        ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        if ln < 1.0:
            continue
        n = max(1, int(round(ln / 145.0)))
        pts = [(p0[0] + (p1[0] - p0[0]) * i / n, p0[1] + (p1[1] - p0[1]) * i / n) for i in range(n + 1)]
        for (lx, ly) in pts:
            rail_post(lx, ly)
        for a, bb2 in zip(pts[:-1], pts[1:]):
            horiz = abs(bb2[0] - a[0]) > abs(bb2[1] - a[1])
            if horiz:
                x0, x1 = min(a[0], bb2[0]) + 4, max(a[0], bb2[0]) - 4
                if x1 - x0 < 4:
                    continue
                bx("rail_shoe", "black", (x0 + x1) / 2, a[1], 1.0, 14.0, x1 - x0, 8.0)
                bx("rail_glass", "glass", (x0 + x1) / 2, a[1], 14.0, 107.0, x1 - x0, 1.4)
                bx("rail_top", "steel", (x0 + x1) / 2, a[1], 107.0, 114.0, x1 - x0, 9.0)
            else:
                y0, y1 = min(a[1], bb2[1]) + 4, max(a[1], bb2[1]) - 4
                if y1 - y0 < 4:
                    continue
                bx("rail_shoe", "black", a[0], (y0 + y1) / 2, 1.0, 14.0, 8.0, y1 - y0)
                bx("rail_glass", "glass", a[0], (y0 + y1) / 2, 14.0, 107.0, 1.4, y1 - y0)
                bx("rail_top", "steel", a[0], (y0 + y1) / 2, 107.0, 114.0, 9.0, y1 - y0)
    for gy in (-gw, gw):                                # warm cap lights on the gate posts
        bx("rail_cap", "glow", -hw, gy, 113.0, 121.0, 10.0, 10.0)

    # ---- deep pergola: posts, butted beams, two crossed slat layers
    post_pts = set()
    npx = max(2, int(math.ceil(Lp / 380.0)))
    for i in range(npx + 1):
        lx = -Lp / 2 + Lp * i / npx
        post_pts.add((round(lx), round(-Dp / 2)))
        post_pts.add((round(lx), round(Dp / 2)))
    npy = max(2, int(math.ceil(Dp / 380.0)))
    for j in range(npy + 1):
        ly = -Dp / 2 + Dp * j / npy
        if round(ly) != 0:                              # no post in the west gate opening (y 0)
            post_pts.add((round(-Lp / 2), round(ly)))
        post_pts.add((round(Lp / 2), round(ly)))
    for (lx, ly) in sorted(post_pts):
        bx("perg_post", "black", lx, ly, 0.0, 274.0, 14.0, 14.0)
    bump("pergola_post", len(post_pts))
    for sy in (-1.0, 1.0):                              # front/back beams along x
        bx("perg_beam", "black", 0.0, sy * Dp / 2, 274.0, 292.0, Lp + 32.0, 16.0)
    for sx in (-1.0, 1.0):                              # side beams butted between the front/back beams
        bx("perg_beam", "black", sx * Lp / 2, 0.0, 274.0, 292.0, 16.0, Dp - 16.0)
    slat_xs = []
    sxp = -Lp / 2 + 16.0
    while sxp <= Lp / 2 - 15.0:
        slat_xs.append(sxp)
        bx("perg_slat", "black", sxp, 0.0, 292.0, 300.0, 10.0, Dp + 64.0)
        sxp += 32.0
    syp = -Dp / 2 + 85.0
    while syp <= Dp / 2 - 80.0:                         # second layer along x, on top of the first
        bx("perg_slat2", "black", 0.0, syp, 300.0, 306.0, Lp + 64.0, 10.0)
        syp += 170.0
    bump("pergola_slat", len(slat_xs))

    # ---- vines: canopy leaf cards over the pergola top, hanging strands at the edges, stems up the corner posts
    gx = -Lp / 2 - 20.0
    gi = 0
    while gx <= Lp / 2 + 20.0:
        gy = -Dp / 2 - 20.0
        while gy <= Dp / 2 + 20.0:
            jx, jy = gx + rng.uniform(-26, 26), gy + rng.uniform(-26, 26)
            leaf_cluster(b, scx + jx, scy + jy, zd + 304.0 + rng.uniform(-4, 14),
                         rng.uniform(0.5, 0.8), rng.uniform(0.30, 0.45), rng)
            if gi % 13 == 0:
                ell1("bloom", rng.choice(("bloom_white", "bloom_gold")), jx, jy, 324.0, 7.0, 7.0, 6.0)
            gy += 80.0
            gi += 1
        gx += 80.0
    ex = -Lp / 2 - 24.0                                 # hanging foliage just outside the south/north beams
    while ex <= Lp / 2 + 24.0:
        for sy in (-1.0, 1.0):
            leaf_cluster(b, scx + ex + rng.uniform(-18, 18), scy + sy * (Dp / 2 + 20.0),
                         zd + rng.uniform(222.0, 268.0), rng.uniform(0.42, 0.60), rng.uniform(0.45, 0.65), rng)
        ex += 130.0
    ey = -Dp / 2 - 24.0                                 # ... and outside the east/west beams
    while ey <= Dp / 2 + 24.0:
        for sx in (-1.0, 1.0):
            leaf_cluster(b, scx + sx * (Lp / 2 + 20.0), scy + ey + rng.uniform(-18, 18),
                         zd + rng.uniform(222.0, 268.0), rng.uniform(0.42, 0.60), rng.uniform(0.45, 0.65), rng)
        ey += 130.0
    for sx in (-1.0, 1.0):                              # vine stems climbing the four corner posts, leaves on the posts
        for sy in (-1.0, 1.0):
            px_, py_ = sx * Lp / 2, sy * Dp / 2
            cyl1("vine_stem", "vine", px_ + sx * 9.0, py_, 18.0, 262.0, 1.1)
            cyl1("vine_stem", "vine", px_, py_ + sy * 9.0, 18.0, 262.0, 1.1)
            for hz in (80.0, 155.0, 230.0):
                leaf_cluster(b, scx + px_ + sx * 16.0, scy + py_ + rng.uniform(-8, 8), zd + hz,
                             rng.uniform(0.34, 0.48), rng.uniform(0.35, 0.5), rng)

    # ---- lanterns hanging from the slats: quarter rows and a centre row over the bar
    def lantern(lx, ly):
        cyl1("lant_rod", "black", lx, ly, 247.0, 292.0, 1.2)
        bx("lant_cap", "black", lx, ly, 244.0, 247.0, 20.0, 20.0)
        bx("lant_glow", "bulb", lx, ly, 206.0, 244.0, 11.0, 11.0)
        for ox in (-6.0, 6.0):
            for oy in (-6.0, 6.0):
                bx("lant_frame", "black", lx + ox, ly + oy, 206.0, 244.0, 1.6, 1.6)
        bx("lant_base", "black", lx, ly, 203.0, 206.0, 20.0, 20.0)
        bump("lantern")

    def slat_aligned_x(target):
        return min(slat_xs, key=lambda v: abs(v - target)) if slat_xs else target

    for row_y in (-Dp * 0.28, Dp * 0.28):
        tx = -Lp / 2 + 220.0
        while tx <= Lp / 2 - 200.0:
            lantern(slat_aligned_x(tx), row_y)
            tx += 420.0
    tx = -blen / 2 + 140.0
    while tx <= blen / 2 - 120.0:
        lantern(slat_aligned_x(tx), 0.0)
        tx += 450.0

    # ---- central double-sided island bar
    bx("bar_plinth", "black", 0.0, 0.0, 0.0, 10.0, blen - 24.0, 56.0)
    bx("bar_body", "black", 0.0, 0.0, 10.0, 100.0, blen, 64.0)
    fx = -blen / 2 + 14.0
    while fx <= blen / 2 - 13.0:                        # steel fins proud of both faces
        for sy in (-1.0, 1.0):
            bx("bar_fin", "steel", fx, sy * 34.5, 12.0, 96.0, 6.0, 5.0)
        fx += 18.0
    for sy in (-1.0, 1.0):                              # footrails on support arms, lit strip under the top
        rod1("bar_rail", "steel", 0.0, sy * 52.0, 28.0, blen - 40.0, 2.5, pitch=90.0)
        ax = -blen / 2 + 90.0
        while ax <= blen / 2 - 80.0:
            bx("bar_railarm", "steel", ax, sy * 44.0, 25.0, 31.0, 3.0, 14.0)
            ax += 180.0
        bx("bar_strip", "glow", 0.0, sy * 40.0, 96.0, 100.0, blen - 20.0, 4.0)
    for k in range(4):                                  # jointed white stone top
        a = -(blen + 36.0) / 2 + (blen + 36.0) * k / 4
        bb2 = -(blen + 36.0) / 2 + (blen + 36.0) * (k + 1) / 4 - 0.6
        bx("bar_top", "stone", (a + bb2) / 2, 0.0, 100.0, 107.0, bb2 - a, 92.0)
    for sx in (-1.0, 1.0):                              # ice wells: dark panels on the top
        bx("bar_well", "deck_dark", sx * blen * 0.18, 0.0, 107.0, 108.2, 150.0, 34.0)
    nbx = -blen / 2 + 70.0                              # bottles with necks along the top centre
    bi = 0
    while nbx <= blen / 2 - 60.0:
        mk = "glass" if bi % 4 == 3 else "bottle"
        bjx, bjy = nbx + rng.uniform(-4, 4), rng.uniform(-6, 6)
        cyl1("bottle", mk, bjx, bjy, 107.0, 134.0, 4.2)
        cyl1("bottle_neck", mk, bjx, bjy, 134.0, 143.0, 1.6)
        bump("bottle")
        nbx += 58.0
        bi += 1
    for tx in (-blen * 0.28, blen * 0.28):              # beer taps at the centre line, spouts toward +y
        cyl1("tap_post", "steel", tx, -6.0, 107.0, 131.0, 2.0)
        rod1("tap_spout", "steel", tx, 2.0, 129.0, 18.0, 1.6, roll=90.0)
        cyl1("tap_handle", "black", tx + 6.0, -6.0, 131.0, 141.0, 1.4)
        bump("beer_tap")
    for sy in (-1.0, 1.0):                              # glasses along both front edges of the top
        gx2 = -blen / 2 + 60.0
        while gx2 <= blen / 2 - 50.0:
            cyl1("glass_cup", "glass", gx2, sy * 30.0, 107.0, 116.0, 3.2)
            bump("glass_cup")
            gx2 += 95.0

    def stool(lx, ly, seat_mk="charcoal", high=64.0):
        cyl1("stool_base", "black", lx, ly, 0.0, 6.0, 19.0)
        cyl1("stool_stem", "steel", lx, ly, 6.0, high - 6.0, 3.0)
        cyl1("stool_foot", "steel", lx, ly, 18.0, 21.0, 14.0)
        cyl1("stool_seat", seat_mk, lx, ly, high - 6.0, high + 2.0, 24.0)
        bump("stool")

    for sy in (-1.0, 1.0):                              # stools both sides of the island bar
        stx = -blen / 2 + 55.0
        while stx <= blen / 2 - 54.0:
            stool(stx, sy * 102.0)
            stx += 98.0

    # ---- banquettes along the north (+1) and south (-1) pergola edges, facing the bar
    nseg_b = max(2, int(round(blen_b / 210.0)))
    for side in (1.0, -1.0):
        by = side * (Dp / 2 - 25.0)                     # back panel centre line
        bx("banq_panel", "black", 0.0, by, 0.0, 98.0, blen_b, 18.0)
        bx("banq_cap", "steel", 0.0, by, 98.0, 102.0, blen_b + 8.0, 22.0)
        bx("banq_base", "black", 0.0, side * (Dp / 2 - 64.0), 0.0, 38.0, blen_b, 60.0)
        for k in range(nseg_b):
            a = -blen_b / 2 + blen_b * k / nseg_b
            bb2 = -blen_b / 2 + blen_b * (k + 1) / nseg_b - 3.0
            bx("banq_seat", "cream", (a + bb2) / 2, side * (Dp / 2 - 66.0), 38.0, 52.0, bb2 - a, 64.0)
            bx("banq_back", "charcoal", (a + bb2) / 2, side * (Dp / 2 - 41.0), 52.0, 96.0, bb2 - a, 14.0)
        px_ = -blen_b / 2 + 130.0
        pi = 0
        while px_ <= blen_b / 2 - 120.0:                # throw pillows upright against the back cushions
            bx("banq_pillow", "teal" if pi % 2 else "cream", px_, side * (Dp / 2 - 55.0), 52.0, 94.0, 42.0, 13.0)
            bump("pillow")
            px_ += 420.0
            pi += 1
        for txx in (-blen_b / 4, blen_b / 4):           # coffee tables in front of the banquette
            ty = side * lay["table_y"]
            bx("table_top", "stone", txx, ty, 50.0, 55.0, 190.0, 74.0)
            for ox in (-78.0, 78.0):
                bx("table_leg", "black", txx + ox, ty, 0.0, 50.0, 6.0, 60.0)
            bx("table_book", "cream", txx - 50.0, ty, 55.0, 58.0, 24.0, 17.0, yaw=12.0)
            cyl1("table_candle", "glow", txx + 45.0, ty + 10.0, 55.0, 66.0, 4.0)
            cyl1("table_vase", "stone", txx + 60.0, ty - 14.0, 55.0, 69.0, 5.0)
            ell1("table_bloom", "bloom_white", txx + 60.0, ty - 14.0, 76.0, 7.0, 7.0, 6.0)
            bump("coffee_table")
        bump("banquette")

    # ---- daybed at the east end, facing the bar, with two side tables
    dbx = Lp / 2 - 150.0
    bx("daybed_base", "black", dbx, 0.0, 0.0, 36.0, 74.0, 196.0)
    for k in range(3):
        a = -95.0 + 190.0 * k / 3
        bb2 = -95.0 + 190.0 * (k + 1) / 3 - 3.0
        bx("daybed_pad", "cream", dbx - 7.0, (a + bb2) / 2, 36.0, 50.0, 56.0, bb2 - a)
    bx("daybed_panel", "black", dbx + 29.0, 0.0, 36.0, 92.0, 16.0, 196.0)
    for k in range(3):
        a = -95.0 + 190.0 * k / 3
        bb2 = -95.0 + 190.0 * (k + 1) / 3 - 3.0
        bx("daybed_back", "charcoal", dbx + 14.0, (a + bb2) / 2, 50.0, 90.0, 14.0, bb2 - a)
    for py_ in (-55.0, 55.0):
        bx("daybed_pillow", "teal", dbx, py_, 50.0, 92.0, 13.0, 42.0)
        bump("pillow")
    bump("daybed")
    for ty in (-150.0, 150.0):
        cyl1("side_table_top", "stone", dbx, ty, 50.0, 54.0, 27.0)
        cyl1("side_table_stem", "black", dbx, ty, 6.0, 50.0, 3.0)
        cyl1("side_table_base", "black", dbx, ty, 0.0, 6.0, 16.0)
        bump("side_table")

    # ---- planters: inside the pergola corners, and pots at the outer deck corners
    def planter(lx, ly, size, body_h, shrub_s):
        bx("planter", "planter", lx, ly, 0.0, body_h, size, size)
        rim_w, half = 12.0, size / 2
        bx("planter_rim", "planter", lx, ly - half + rim_w / 2, body_h, body_h + 7.0, size, rim_w)
        bx("planter_rim", "planter", lx, ly + half - rim_w / 2, body_h, body_h + 7.0, size, rim_w)
        bx("planter_rim", "planter", lx - half + rim_w / 2, ly, body_h, body_h + 7.0, rim_w, size - 2 * rim_w)
        bx("planter_rim", "planter", lx + half - rim_w / 2, ly, body_h, body_h + 7.0, rim_w, size - 2 * rim_w)
        bx("planter_soil", "soil", lx, ly, body_h, body_h + 4.0, size - 2 * rim_w, size - 2 * rim_w)
        shrub(b, scx + lx, scy + ly, zd + body_h + 4.0, shrub_s, rng)
        bump("planter")

    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            planter(sx * (Lp / 2 - 128.0), sy * (Dp / 2 - 128.0), 100.0, 50.0, 0.55)
            planter(sx * (Lp / 2 + 82.0), sy * (Dp / 2 + 82.0), 74.0, 42.0, 0.45)

    # ---- lit invented-name panel mounted flat on the south post faces, facing south (-y: yaw -90),
    # straps from its top back to the underside of the south beam
    bx("sign_panel", "black", 0.0, -(Dp / 2 + 10.0), 206.0, 252.0, 400.0, 6.0)
    south_xs = sorted({lx for (lx, ly) in post_pts if ly == round(-Dp / 2)})

    def strap_x(target, picked):
        """A strap x inside the panel span, closest to target (>=40 cm from every south post, >=80 cm from the other strap)."""
        cands = [v for v in [(a + b2) / 2.0 for a, b2 in zip(south_xs[:-1], south_xs[1:])] if abs(v) <= 180.0]
        cands += [float(v) for v in range(-180, 181, 30)]
        for v in sorted(set(cands), key=lambda v: abs(v - target)):
            if all(abs(v - p) > 40.0 for p in south_xs) and all(abs(v - q) > 80.0 for q in picked):
                return v
        return target

    straps = []
    for target in (150.0, -150.0):
        straps.append(strap_x(target, straps))
    for rx in straps:
        bx("sign_strap", "black", rx, -(Dp / 2) - 1.0, 252.0, 274.0, 4.0, 18.0)
    b.text(f"sign{idx}", name, scx, scy - Dp / 2 - 16.0, zd + 229.0, -90.0, 30.0, (255, 214, 160))
    bump("sign_panel")

    # ---- two low warm lights, no shadows
    b.light(f"bar{idx}", scx, scy, zd + 235.0, 50.0, 1050.0)
    b.light(f"east{idx}", scx + dbx, scy, zd + 200.0, 30.0, 800.0)
    bump("site")


# ------------------------------------------------------------------ roof finding (city_rooftops.py's method)
_IGN = []


def hidden_actors():
    """Actors the roof traces look through: every actor whose meshes are all hidden (jobs hide old buildings and
    keep their collision on). Our own are all destroyed before the scan."""
    out = []
    for a in ea.get_all_level_actors():
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if comps and not any(c.is_visible() for c in comps):
            out.append(a)
    return out


def roof_at(clear, x, y):
    """(top z, label of the actor hit) under (x, y): the same downward complex trace as Clearance.ground(), past
    World Partition HLOD stand-ins and hidden actors; this job's own pieces are all destroyed at the start and
    only spawned at the end."""
    ignore = list(_IGN)
    for _ in range(8):
        r = unreal.SystemLibrary.line_trace_single(clear.world, unreal.Vector(x, y, 60000.0),
                                                   unreal.Vector(x, y, -20000.0),
                                                   unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                                                   True, ignore, unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return None, ""
        t = h.to_tuple()
        if not t[0]:
            return None, ""
        actor = t[9] if len(t) > 9 and isinstance(t[9], unreal.Actor) else next(
            (v for v in t if isinstance(v, unreal.Actor)), None)
        if actor is not None and ("HLOD" in actor.get_actor_label() or "HLOD" in actor.get_class().get_name()):
            ignore.append(actor)
            continue
        return t[5].z, (actor.get_actor_label() if actor is not None else "")
    return None, ""


def roof_class(label):
    """'real' for a real building's rooftop slab, 'towx' for a generated tower's own mesh, else None."""
    if label.startswith(REAL_PREFIXES) and ROOF_SURFACE.search(label):
        return "real"
    if label.startswith("towx_") and "beacon" not in label:
        return "towx"
    return None


def block_tag(label):
    """towx_B_N2_p0 -> B_N2 (the block tag inside a generated tower's label)."""
    rest = label[5:]
    return rest.split("_p")[0] if "_p" in rest else rest


def host_match(who, cluster):
    """True when a trace hit on `who` is the cluster host's own roof surface."""
    if cluster["kind"] == "real":
        return roof_class(who) == "real" and who.split("_rooftop")[0] == cluster["label"].split("_rooftop")[0]
    return who.startswith("towx_" + cluster["tag"])


def host_key(cluster):
    """One bar per host building: the real building's slab prefix before '_rooftop', or the tower's block tag."""
    if cluster["kind"] == "real":
        return cluster["label"].split("_rooftop")[0]
    return "towx_" + cluster["tag"]


def scan(clear):
    """Flat roof points on the downtown grid, clustered by (host actor, height). Returns roof clusters with a
    bounding box (expanded by one lattice step: a flat point's roof extends past the sample)."""
    x0, x1 = -55330.0, -7330.0
    y0, y1 = -37500.0, 25500.0
    clusters = {}
    nx = int((x1 - x0) / STEP)
    ny = int((y1 - y0) / STEP)
    for i in range(nx):
        x = x0 + (i + 0.5) * STEP
        for j in range(ny):
            y = y0 + (j + 0.5) * STEP
            z, who = roof_at(clear, x, y)
            if z is None or z < CP.G + ROOF_MIN:
                continue
            kind = roof_class(who)
            if kind is None:
                continue
            probe = {"kind": kind, "label": who, "tag": block_tag(who) if kind == "towx" else ""}
            good = 0
            for k in range(8):
                a = math.radians(k * 45.0)
                zn, wn = roof_at(clear, x + FLAT_R * math.cos(a), y + FLAT_R * math.sin(a))
                if zn is not None and abs(zn - z) <= FLAT_TOL and host_match(wn, probe):
                    good += 1
            if good < FLAT_NEED:
                continue
            ckey = (who, kind, int(round(z / 100.0)))
            c = clusters.setdefault(ckey, {"label": who, "kind": kind,
                                            "tag": probe["tag"], "zs": [], "pts": []})
            c["zs"].append(z)
            c["pts"].append((x, y))
    out = []
    for c in clusters.values():
        xs = [p[0] for p in c["pts"]]
        ys = [p[1] for p in c["pts"]]
        zs = sorted(c["zs"])
        c["z"] = zs[len(zs) // 2]
        c["bbox"] = (min(xs) - STEP, max(xs) + STEP, min(ys) - STEP, max(ys) + STEP)
        c["npts"] = len(c["pts"])
        c["area"] = (c["bbox"][1] - c["bbox"][0]) * (c["bbox"][3] - c["bbox"][2])
        out.append(c)
    out.sort(key=lambda c: (-c["area"], -c["z"], c["label"]))
    log(f"roof clusters: {len(out)} flat roof planes (real slabs and tower roofs, >=15 m up)")
    for c in out[:30]:
        bb = c["bbox"]
        log(f"  roof {c['label']} [{c['kind']}] z {c['z']:.0f} ({(c['z'] - CP.G) / 100:.0f} m up), "
            f"{(bb[1] - bb[0]) / 100:.0f} x {(bb[3] - bb[2]) / 100:.0f} m traced, {c['npts']} flat points")
    return out


def dressed_on_roof(cluster):
    """A piece another job dressed this roof plane with (its box within the traced roof bbox, grown 12 m, at
    roof level), or None. Such a roof is already dressed, so the whole plane is skipped."""
    bb = cluster["bbox"]
    x0, x1, y0, y1 = bb[0] - 1200.0, bb[1] + 1200.0, bb[2] - 1200.0, bb[3] + 1200.0
    z0, z1 = cluster["z"] - 100.0, cluster["z"] + 900.0
    for (box, label) in DressedBox:
        if box[0] < x1 and x0 < box[1] and box[2] < y1 and y0 < box[3] and box[4] < z1 and z0 < box[5]:
            return label
    return None


def dressed_near(x0, x1, y0, y1, z):
    """A dressed-roof piece within 4 m of the bar footprint (at deck height), or None."""
    for (box, label) in DressedBox:
        if box[0] < x1 + MARGIN and x0 - MARGIN < box[1] and box[2] < y1 + MARGIN and y0 - MARGIN < box[3] \
                and box[4] < z + CHECK_H and z < box[5]:
            return label
    return None


def clearance_ok(clear, cluster, cx, cy, z, w, d):
    """The 4 m clearance check over the bar box. For a real building's slab this is a literal
    Clearance.is_clear(). For a generated tower, only the host tower's own pieces may block (its whole-tower
    bounding box covers its own roof; hang_rooftops.py and obs_deck.py make the same exception) - every other
    actor still blocks, and the protected areas / bay water always block."""
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2
    if cluster["kind"] == "real":
        return clear.is_clear(x0, x1, y0, y1, z + 1, z + CHECK_H, margin=MARGIN, what=""), ""
    why = clear.blocked_by(x0, x1, y0, y1, z + 1, z + CHECK_H, margin=MARGIN)
    if why is None:
        return True, ""
    if why.startswith("protected"):
        return False, why
    accepted = ("towx_" + cluster["tag"], "towx_beacons")
    try:
        hits = clear._hits((x0, x1, y0, y1, z + 1, z + CHECK_H), MARGIN)  # noqa: SLF001 - see hang_rooftops precedent
        labels = {clear.boxes[i][1] for i in hits if clear.boxes[i][0] is not None}
    except Exception as e:  # noqa: BLE001
        return False, f"towx exception unavailable ({e}); first blocker {why}"
    bad = sorted(lb for lb in labels if not any(lb.startswith(a) for a in accepted))
    if bad:
        return False, bad[0]
    return True, ""


def support_ok(clear, cluster, cx, cy, z, w, d):
    """Dense trace grid over the bar: every sample must land on the host roof at the one height. For towx_
    towers a ring 2 m outside the bar is sampled too, so same-mesh clutter (penthouse, parapet, crane base)
    just outside the rail also rejects the spot (the 4 m margin cannot see inside one mesh)."""
    pts = []
    xs = []
    x = cx - w / 2 + 75
    while x <= cx + w / 2 - 74:
        xs.append(x)
        x += 150.0
    ys = []
    y = cy - d / 2 + 75
    while y <= cy + d / 2 - 74:
        ys.append(y)
        y += 150.0
    for gx in xs:
        for gy in ys:
            pts.append((gx, gy))
    per = []
    nxx = max(2, int(w / 150.0))
    nyy = max(2, int(d / 150.0))
    for i in range(nxx + 1):
        per.append((cx - w / 2 + 20 + (w - 40) * i / nxx, cy - d / 2 + 20))
        per.append((cx - w / 2 + 20 + (w - 40) * i / nxx, cy + d / 2 - 20))
    for j in range(nyy + 1):
        per.append((cx - w / 2 + 20, cy - d / 2 + 20 + (d - 40) * j / nyy))
        per.append((cx + w / 2 - 20, cy - d / 2 + 20 + (d - 40) * j / nyy))
    pts += per
    if cluster["kind"] == "towx":
        ap = 200.0
        for i in range(9):
            t = i / 8.0
            pts.append((cx - w / 2 - ap + (w + 2 * ap) * t, cy - d / 2 - ap))
            pts.append((cx - w / 2 - ap + (w + 2 * ap) * t, cy + d / 2 + ap))
            pts.append((cx - w / 2 - ap, cy - d / 2 - ap + (d + 2 * ap) * t))
            pts.append((cx + w / 2 + ap, cy - d / 2 - ap + (d + 2 * ap) * t))
    for (gx, gy) in pts:
        zn, who = roof_at(clear, gx, gy)
        if zn is None or abs(zn - z) > FLAT_TOL or not host_match(who, cluster):
            return False, (gx, gy, zn, who)
    return True, None


def try_spot(clear, cluster, w, d, tries=18):
    """Search centre-out inside the traced flat area for one validated bar spot. Returns (cx, cy) or None."""
    bb = cluster["bbox"]
    cx0, cx1 = bb[0] + w / 2, bb[1] - w / 2
    cy0, cy1 = bb[2] + d / 2, bb[3] - d / 2
    if cx1 < cx0 or cy1 < cy0:
        return None
    mx, my = (bb[0] + bb[1]) / 2, (bb[2] + bb[3]) / 2
    cands = []
    gx = cx0
    while gx <= cx1 + 1:
        gy = cy0
        while gy <= cy1 + 1:
            cands.append((math.hypot(gx - mx, gy - my), gx, gy))
            gy += 250.0
        gx += 250.0
    cands.sort()
    tried = 0
    for _dist, gx, gy in cands:
        if tried >= tries:
            break
        tried += 1
        ok, _why = clearance_ok(clear, cluster, gx, gy, cluster["z"], w, d)
        if not ok:
            continue
        if dressed_near(gx - w / 2, gx + w / 2, gy - d / 2, gy + d / 2, cluster["z"]) is not None:
            continue
        ok, _bad = support_ok(clear, cluster, gx, gy, cluster["z"], w, d)
        if not ok:
            continue
        return gx, gy
    return None


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    load_materials()   # before destroying anything: a missing material stops the run with the city untouched
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors")

    clear = CC.Clearance(own_prefix=P, log=log)
    _IGN[:] = hidden_actors()
    log(f"roof traces look through {len(_IGN)} hidden actors (and HLOD stand-ins)")
    DressedBox.clear()
    DressedBox.extend((box, who) for (box, who) in clear.boxes
                      if box is not None and who.startswith(DRESSED_PREFIXES))
    log(f"dressed-roof pieces to keep clear of: {len(DressedBox)}")
    clusters = scan(clear)

    # drop roof planes another job has already dressed, the landmark supertall roof, and planes too small
    free = []
    dressed_skip = 0
    for c in clusters:
        bb = c["bbox"]
        bw, bh = bb[1] - bb[0], bb[3] - bb[2]
        if bw < SIZES[-1][0] or bh < SIZES[-1][1]:
            continue
        if (c["kind"] == "towx" and c["tag"] == "C_N1") or "C_N1" in c["label"] or "C-N1" in c["label"]:
            log(f"  roof {c['label']} is the landmark supertall (C-N1, observation deck job 62): skipped")
            continue
        on = dressed_on_roof(c)
        if on is not None:
            dressed_skip += 1
            log(f"  roof {c['label']} at z {c['z']:.0f} already dressed ({on}): skipped whole")
            continue
        free.append(c)
    log(f"roof planes kept for canopy bars: {len(free)} ({dressed_skip} already dressed, skipped whole)")

    b = Batch()
    bars = 0
    used_hosts = set()
    centres = []
    for cluster in free:
        if bars >= MAX_BARS:
            break
        hk = host_key(cluster)
        if hk in used_hosts:
            continue
        bb = cluster["bbox"]
        bmx, bmy = (bb[0] + bb[1]) / 2, (bb[2] + bb[3]) / 2
        if any(math.hypot(bmx - px, bmy - py) < MIN_SEP for (px, py) in centres):
            continue
        found = None
        for (w, d) in SIZES:
            lay, why = venue_layout(w, d)
            if lay is None:
                log(f"  layout {w:.0f} x {d:.0f} cm rejected on {cluster['label']}: {why}")
                continue
            spot = try_spot(clear, cluster, w, d)
            if spot:
                found = (w, d, lay, spot[0], spot[1])
                break
        if not found:
            log(f"no validated 19 m+ canopy-bar spot on roof {cluster['label']} at z {cluster['z']:.0f}: skipped")
            SKIPPED[0] += 1
            continue
        w, d, lay, gx, gy = found
        # claim the bar box before building, so a later bar cannot overlap it
        clear.claim(gx - w / 2, gx + w / 2, gy - d / 2, gy + d / 2,
                    cluster["z"] + 1, cluster["z"] + CHECK_H)
        vb = Batch()
        rng = random.Random(SEED + bars * 9917)
        saved_counts = dict(COUNTS)
        try:
            build_site(vb, gx, gy, cluster["z"], w, d, lay, bars + 1,
                       NAMES[bars % len(NAMES)], rng)
        except Exception as e:  # noqa: BLE001
            log(f"canopy bar on {cluster['label']} failed ({e}); its queued pieces were dropped\n"
                f"{traceback.format_exc()[-1200:]}")
            COUNTS.clear()
            COUNTS.update(saved_counts)
            SKIPPED[0] += 1
            continue
        b.merge(vb)
        bars += 1
        used_hosts.add(hk)
        centres.append((gx, gy))
        log(f"canopy bar {bars}: '{NAMES[(bars - 1) % len(NAMES)]}' ({w / 100:.0f} x {d / 100:.0f} m) on "
            f"{cluster['label']} roof at ({gx:.0f},{gy:.0f},{cluster['z']:.0f}), "
            f"{(cluster['z'] - CP.G) / 100:.0f} m over the street")
    bump("bars_built", bars)

    b.flush()
    log("placed counts: " + (", ".join(f"{k} {v}" for k, v in sorted(COUNTS.items())) or "nothing"))
    if bars < MAX_BARS:
        log(f"WARNING: only {bars} canopy bars validated (target {MAX_BARS} downtown roofs)")
    log(f"canopy bars built: {bars} (target {MAX_BARS} downtown roofs)")
    log(f"skipped {SKIPPED[0]} roofs/spots that were not clear or not validated; "
        f"clearance skipped {clear.skipped} spot checks")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-1800:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
