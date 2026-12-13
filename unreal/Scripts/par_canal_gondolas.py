"""554. par_canal_gondolas (prefix pcgx_, folder City/Paradise/CanalGondolas).

Job (unreal/Jobs/SWARM.md table row 554, word for word): "Vegas-style canal walks on the east pad canals:
painted gondolas at landing steps, striped mooring poles, bridges, cafe tables at the water |
pcgx_ | City/Paradise/CanalGondolas | | open".

Where: the east pad canal corridor (job 42's bayx_east_streets: pad x 24000..40000, y -10000..12000;
corridor y -2000..2000, water band y -1000..1000, promenades on both banks at sidewalk level), read at run
time from bayx_east_blocks.json next to this script. Job 71 (the PC's canal cut) owns the channel, its
banks and railings, the Lumen Avenue road bridge and the two mouth footbridges; this job adds the life on
the water and at its edge and never touches job 42's streets, promenades, lanterns or job 43/44/69 pieces.

What it builds (every spot checked with city_clear.Clearance(own_prefix="pcgx_", allow_water=True) first,
claimed after, skipped and logged when blocked; the whole pad sits inside city_clear's bay-water rectangle,
so allow_water is on and the corridor rectangle below is what keeps the job inside its area):
- Eight painted gondolas, two in each stretch of canal between job 71's bridges (stretches split by the
  west mouth, the two planned mid-block footbridges, Lumen Avenue and the east mouth), one moored against
  each bank, bows alternating east/west. Each is a lofted double-ended hull built here the way
  bay_boats_detail.py lofts its yachts (30 stations, upswept sheer and rocker, black deck, gold sheer rail),
  with a cockpit coaming, passenger sofa and two armchairs, a raised gondolier platform aft, the steel
  ferro at the bow, a stern risso and oar, rope fenders on the bank side, a lit stern lantern and a warm
  point light. Hull colours rotate: oxblood, teal, navy, ivory, black, plum gloss.
- A stone landing stair at each gondola, projecting from its bank into the water: three full-height stone
  treads from the promenade down to a landing tread just above the water, so the gondola ties up at its
  own steps.
- Two striped mooring poles (paline) per gondola in the water between hull and bank: white poles with
  three bands in the gondola's colour, capped, with mooring ropes (thin cylinders) from each pole to the
  nearest end of the hull.
- Two stone footbridges at job 71's planned mid-block spans (x 27400..28000 between blocks SW/NW and
  x 35800..36400 from the globe block NE to SE): stepped stone decks (four 22 cm rises to a flat crown)
  on corbelled arch slabs over the water, solid stone parapets with cap stones following the steps,
  brass lantern posts with glass globes at the crown and a warm light under the arch, lit name signs on both
  faces ("WEST CANAL BRIDGE" / "EAST CANAL BRIDGE", invented names, no brands).
- A cafe cluster at each landing on the promenade behind the steps (round table, two chairs facing their
  table, a market umbrella, a stone planter with a shrub), keeping at least 4 m of walking lane clear
  between the water's edge and the tables on the 10 m promenades.

Photoreal pass (job 597, edits this script in place, same pcgx_ prefix and folder; every placement kept
unless listed here):
- the gondola hull is smoothed: 30 stations and a 13-point elliptical section (was 18 stations of 7
  points), and both ends are closed with a fan cap to a pointed stem (they were open rings).
- engine-cube furnishings give way to kit meshes and rounded parts: the cafe tables are the real
  SM_Hrtx_DtableTop/DtablePed marble-top pedestal tables, the cafe chairs the real
  SM_Hrtx_DchairFabric/DchairSteel dining chairs, the umbrellas the real SM_Hrtx_UmbBase/UmbPole/UmbCanopy
  market umbrella, and the planters SM_Hrtx_PlanterStone/PlanterCope/PlanterSoil; the gondola cushions
  are rounded ellipsoid pads with gold buttons, its coaming a brass-capped bullnose, its fenders
  rope-wrapped, its lantern a brass-framed frosted-glass housing with a lit core.
- every flat-colour material except the six hull paints is replaced by an existing textured kit material
  from main (granite, pale and mid stone, marble, black marble, brass, gold, chrome, glass, velvet and
  woven fabrics); the six hull paints stay gloss paint, no browns.
- bug fixes: the landing treads were three nested boxes filling the same space (now three tiled treads
  with cheek walls and a brass handrail); the bridge arch slabs poked into the deck slabs and the
  abutments into the landings (every layer now butts with a 1 cm joint); the striped pole's colour bands
  were solid cylinders inside the shaft (now the shaft is built as alternating painted segments); the
  cafe planter was built 20 cm outside its checked and claimed box; the gondola deck winding check
  flipped the hull as well as the deck (they are now checked and flipped separately).
- moves (all logged at the call): the cafe clusters move 60 cm back from the water (centre ly 1560 ->
  1620) so the real 3.5 m umbrella leaves 4.4 m of walking lane at the water's edge; the cafe planter
  moves from the east side (lx +205) to the west side (lx -190) and the umbrella from the table centre to
  lx +110, so the pole no longer runs through the table top and pedestal.

Water gating, exactly as bayx_east_life.py's canal boats work: a gondola, its steps, its poles and each
bridge are built only where open water is traced in the band (a short trace around the bay water level,
WATER_Z -3750: no hit, or a hit within [WATER_Z-6, WATER_Z+1]; the slab top at -3740 and the promenades
read dry). The wet span is sampled across the band at the bow, middle and stern and the hull is centred
in the span all three share, offset toward its bank. If job 71 has not cut the canal yet, the water-side
pieces are skipped, logged once ("job 71 has not cut it yet"), and the cafe clusters still build on the
promenades; re-running this script after job 71 lands completes the job. Each gondola tries its planned
centre, then 350 cm west, then 350 cm east, for a clear hull box (bridges and job 44's canal boats stay
clear); the steps and poles are checked on their own boxes and skipped independently if blocked.

Rules kept: additions only; destroys only pcgx_* actors at the start, hides/moves/edits nothing else;
no people, no real brands, no browns (hull, trim and furniture colours are gloss paints, gold, black,
steel and grey-green fabrics); point lights cast no shadows; repeated parts are instanced (one actor per
part/material/mesh); new materials and the two gondola meshes live in /Game/City/Paradise/CanalGondolas,
everything else is reused from the street-life, grid, hangout and storefront kits already on main.

Run in the live editor (PC session only, after jobs 42 and 71):
    py "Scripts/par_canal_gondolas.py"
Log: par_canal_gondolas.txt next to this script. Never saves. Safe to re-run: destroys every pcgx_*
actor first, then rebuilds to the same result.
Units are cm, z is up. Model: Muse Ember 1.1 Free (job 554), SubQ Savant 1.4 Free (job 597 photoreal pass).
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

P = "pcgx_"
FOLDER = "City/Paradise/CanalGondolas"
ASSETS = "/Game/City/Paradise/CanalGondolas"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"
BLOCKS_JSON = os.path.join(HERE, "bayx_east_blocks.json")

WATER_Z = -3750.0             # bay water surface; job 71's canal water is at bay height (bayx_east_life)
WET_TOL = 6.0                 # a trace hit this far under the water level (or none) is open water
DRY_OVER = 1.0                # a hit more than this over the water level is dry ground (slab top -3740)
GL = 1080.0                   # gondola length
GB = 145.0                    # gondola beam (real gondolas are ~1.4 m wide)
DRAFT = 22.0                  # keel below the waterline amidships

L = []
CNT = {}
LIGHT_Q = []                  # (label, x, y, z, intensity, radius)
TEXT_Q = []                   # (label, words, x, y, z, yaw, size, colour)
_IGNORE = []
WALK_Z = -3719.5              # promenade top (job 42 sidewalk level); measured again at run time
BAND = (-1000.0, 1000.0)
BRIDGE_SPANS = []             # (x0, x1) job 71 bridge spans from the json, grown when tested
PLAN = {}                     # corridor/band/bridges/walk level from bayx_east_blocks.json


def log(msg):
    L.append(str(msg))
    print("[pcgx] " + str(msg))


def count(key, n=1):
    CNT[key] = CNT.get(key, 0) + n


# ------------------------------------------------------------------ transforms and instancing
def tf(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(float(x), float(y), float(z)),
                            unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)),
                            unreal.Vector(float(sx), float(sy), float(sz)))


_sds = [None]


def ism_actor(label, sm, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent)."""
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
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts
    for _m in comp.get_materials():
        if _m is not None:
            mel.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """Queues instances by (material, mesh, shadow); each queue becomes one ISM actor. Sizes in cm.
    box() takes a centre z; boxb() takes a bottom/top pair, so no piece is built upside down."""

    def __init__(self):
        self.q = {}
        self.mats = {}

    def _key(self, mat, mesh, shadow):
        mk = mat.get_path_name() if mat is not None and hasattr(mat, "get_path_name") else None
        if mk is not None:
            self.mats[mk] = mat
        return (mk, mesh, bool(shadow))

    def add(self, mat, mesh, t, shadow=True):
        self.q.setdefault(self._key(mat, mesh, shadow), []).append(t)

    def box(self, name, mat, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        if sx < 0.5 or sy < 0.5 or sz < 0.5:
            log(f"WARNING: degenerate box {name} at ({x:.0f},{y:.0f},{z:.0f}) {sx:.1f}x{sy:.1f}x{sz:.1f}")
            return
        self.add(mat, CUBE, tf(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0), shadow)

    def boxb(self, name, mat, x, y, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        """A box from height z0 to z1 (either order given)."""
        lo, hi = min(z0, z1), max(z0, z1)
        self.box(name, mat, x, y, (lo + hi) / 2.0, sx, sy, hi - lo, yaw, pitch, roll, shadow)

    def cyl(self, name, mat, x, y, z0, z1, r, shadow=True):
        h = abs(z1 - z0)
        if h < 0.5 or r < 0.4:
            log(f"WARNING: degenerate cylinder {name} at ({x:.0f},{y:.0f}) h{h:.1f} r{r:.1f}")
            return
        self.add(mat, CYL, tf(x, y, (z0 + z1) / 2.0, 0.0, 0.0, 0.0, r / 50.0, r / 50.0, h / 100.0), shadow)

    def seg(self, name, mat, p0, p1, r, shadow=False):
        """A thin cylinder stretched between two world points (rails, ropes, oar)."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1.0 or r <= 0.3:
            return
        pitch = math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self.add(mat, CYL, tf((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0,
                              yaw, pitch, 0.0, r / 50.0, r / 50.0, ln / 100.0), shadow)

    def sph(self, name, mat, x, y, z, rx, ry, rz, yaw=0.0, shadow=True):
        if rx < 0.5 or ry < 0.5 or rz < 0.5:
            return
        self.add(mat, SPHERE, tf(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0), shadow)

    def cone(self, name, mat, x, y, z, r, h, yaw=0.0, shadow=True):
        if h < 0.5 or r < 0.4:
            return
        self.add(mat, CONE, tf(x, y, z, yaw, 0.0, 0.0, r / 50.0, r / 50.0, h / 100.0), shadow)

    def mesh(self, name, mat, path, t, shadow=True):
        self.add(mat, path, t, shadow)

    def flush(self):
        n = 0
        for (mk, mesh, shadow), ts in sorted(self.q.items(), key=lambda kv: (str(kv[0][0]), kv[0][1], kv[0][2])):
            short = mesh.split("/")[-1].split(".")[0].replace("SM_", "") if isinstance(mesh, str) \
                else mesh.get_name()
            mname = self.mats[mk].get_name() if mk else "own"
            for pre in ("M_Pcgx_", "M_Lifex_", "M_SF_", "MI_Grid_", "M_Hrtx_", "M_CEO_", "M_Lobby_",
                        "M_Ext_", "M_"):
                if mname.startswith(pre):
                    mname = mname[len(pre):]
                    break
            label = f"{mname.lower()}_{short}" + ("" if shadow else "_ns")
            ism_actor(label, mesh, self.mats.get(mk), ts, shadow)
            n += len(ts)
        log(f"instanced {n} pieces in {len(self.q)} actors")
        count("instances", n)
        count("ism_actors", len(self.q))
        self.q = {}
        self.mats = {}
        return n


B = Batch()
M = {}


def loc(x, y, yaw, lx, ly):
    """Boat-local (lx forward/bow, ly to port) to world for a gondola at (x, y) yaw."""
    r = math.radians(yaw)
    return x + math.cos(r) * lx - math.sin(r) * ly, y + math.sin(r) * lx + math.cos(r) * ly


def lbox(name, mat, boat, lx, ly, zc, sx, sy, sz, pitch=0.0, shadow=True):
    """A box in a gondola's frame: centre (lx, ly, zc), sizes along/across/up."""
    x, y, yaw = boat
    wx, wy = loc(x, y, yaw, lx, ly)
    B.box(name, mat, wx, wy, zc, sx, sy, sz, yaw=yaw, pitch=pitch, shadow=shadow)


def lseg(name, mat, boat, p0, p1, r, shadow=False):
    """A cylinder between two gondola-local points ((lx, ly, z) each)."""
    x, y, yaw = boat
    a = loc(x, y, yaw, p0[0], p0[1]) + (p0[2],)
    b = loc(x, y, yaw, p1[0], p1[1]) + (p1[2],)
    B.seg(name, mat, a, b, r, shadow)


def lcyl(name, mat, boat, lx, ly, z0, z1, r, shadow=True):
    """A vertical cylinder in a gondola's frame."""
    x, y, yaw = boat
    wx, wy = loc(x, y, yaw, lx, ly)
    B.cyl(name, mat, wx, wy, z0, z1, r, shadow)


def lsph(name, mat, boat, lx, ly, z, rx, ry, rz, shadow=True):
    """A scaled sphere in a gondola's frame (cushions, fenders, buttons)."""
    x, y, yaw = boat
    wx, wy = loc(x, y, yaw, lx, ly)
    B.sph(name, mat, wx, wy, z, rx, ry, rz, yaw=yaw, shadow=shadow)


# ------------------------------------------------------------------ plan (job 42's json)
def load_plan():
    global WALK_Z, BAND, BRIDGE_SPANS
    if os.path.exists(BLOCKS_JSON):
        with open(BLOCKS_JSON, encoding="utf-8") as f:
            data = json.load(f)
        levels = data.get("levels") or {}
        WALK_Z = float(levels.get("sidewalk_top", WALK_Z))
        canal = data.get("canal") or {}
        band = canal.get("water_band") or []
        if len(band) == 4:
            BAND = (float(band[2]), float(band[3]))
        BRIDGE_SPANS = [(float(b["x0"]), float(b["x1"])) for b in (canal.get("bridges") or [])
                        if b.get("x0") is not None and b.get("x1") is not None]
        PLAN["corridor"] = canal.get("corridor")
        PLAN["promenades"] = canal.get("promenades") or []
        log(f"plan from bayx_east_blocks.json: walk z {WALK_Z:.1f}, water band y {BAND[0]:.0f}..{BAND[1]:.0f}, "
            f"{len(BRIDGE_SPANS)} bridge spans {BRIDGE_SPANS}")
    else:
        log(f"WARNING: {BLOCKS_JSON} missing: using job 42's nominal corridor constants")
        BRIDGE_SPANS = [(30800.0, 32800.0), (24038.5, 24600.0), (39400.0, 39961.5),
                        (27400.0, 28000.0), (35800.0, 36400.0)]


# ------------------------------------------------------------------ materials and reused meshes
CAFE_MESHES = {  # the hangout kit's real furniture (pivots at the floor, centred, chairs face +x)
    "table_top": "/Game/City/Hangout/Downtown/SM_Hrtx_DtableTop",
    "table_ped": "/Game/City/Hangout/Downtown/SM_Hrtx_DtablePed",
    "chair_fabric": "/Game/City/Hangout/Downtown/SM_Hrtx_DchairFabric",
    "chair_steel": "/Game/City/Hangout/Downtown/SM_Hrtx_DchairSteel",
    "umb_base": "/Game/City/Hangout/Downtown/SM_Hrtx_UmbBase",
    "umb_pole": "/Game/City/Hangout/Downtown/SM_Hrtx_UmbPole",
    "umb_canopy": "/Game/City/Hangout/Downtown/SM_Hrtx_UmbCanopy",
    "planter": "/Game/City/Hangout/Downtown/SM_Hrtx_PlanterStone",
    "planter_cope": "/Game/City/Hangout/Downtown/SM_Hrtx_PlanterCope",
    "planter_soil": "/Game/City/Hangout/Downtown/SM_Hrtx_PlanterSoil",
}
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"
TEXT_MATS = ("/Game/City/Storefronts/M_SF_TextNeon", "/Game/City/Storefronts/M_SF_Text")

REUSE_MATS = {  # every path verified in unreal/Content/ on main
    "black": "/Game/City/StreetLife/M_Lifex_Black",
    "bulb": "/Game/City/StreetLife/M_Lifex_BulbWarm",
    "granite": "/Game/City/Grid/MI_Grid_Granite",
    "gold": "/Game/Materials/CEO/M_CEO_Gold",
    "brass": "/Game/Materials/Lobby/M_Lobby_Brass",
    "chrome": "/Game/Materials/CEO/M_CEO_Chrome",
    "glass": "/Game/Materials/M_Glass",
    "frost": "/Game/Materials/M_Glass_Frosted",
    "marble": "/Game/Materials/Lobby/M_Lobby_FloorMarble",
    "black_marble": "/Game/Materials/Exterior/M_Ext_BlackMarble",
    "velvet": "/Game/Materials/CEO/M_CEO_VelvetGold",
    "fabric_cream": "/Game/City/Hangout/Downtown/M_Hrtx_FabricLight",
    "fabric_teal": "/Game/City/Hangout/Downtown/M_Hrtx_FabricSlate",
    "fabric_ox": "/Game/Materials/CEO/M_CEO_Velvet",
    "fabric_white": "/Game/City/Hangout/Downtown/M_Hrtx_FabricWhite",
    "deckgrey": "/Game/City/Hangout/Downtown/M_Hrtx_StoneMid",
    "polewhite": "/Game/City/Hangout/Downtown/M_Hrtx_White",
    "rope": "/Game/City/Hangout/Downtown/M_Hrtx_FabricSlate",
    "stone_pale": "/Game/City/Hangout/Downtown/M_Hrtx_StonePale",
    "stone_mid": "/Game/City/Hangout/Downtown/M_Hrtx_StoneMid",
    "dark_stone": "/Game/City/Hangout/Downtown/M_Hrtx_DarkStone",
    "black_metal": "/Game/City/Hangout/Downtown/M_Hrtx_BlackMetal",
    "hrtx_steel": "/Game/City/Hangout/Downtown/M_Hrtx_Steel",
    "white": "/Game/City/Hangout/Downtown/M_Hrtx_White",
    "soil": "/Game/City/Hangout/Downtown/M_Hrtx_Soil",
}
NEW_MATS = {  # key: (asset name, linear rgb, roughness, metallic) -- gloss hull paints only, no browns
    "hull_red": ("M_Pcgx_HullOxblood", (0.300, 0.020, 0.030), 0.16, 0.0),
    "hull_teal": ("M_Pcgx_HullTeal", (0.006, 0.140, 0.150), 0.16, 0.0),
    "hull_navy": ("M_Pcgx_HullNavy", (0.012, 0.035, 0.130), 0.16, 0.0),
    "hull_ivory": ("M_Pcgx_HullIvory", (0.760, 0.760, 0.720), 0.22, 0.0),
    "hull_black": ("M_Pcgx_HullBlack", (0.012, 0.012, 0.014), 0.18, 0.0),
    "hull_plum": ("M_Pcgx_HullPlum", (0.150, 0.025, 0.110), 0.16, 0.0),
}
ALL_PATHS = tuple(REUSE_MATS.values()) + tuple(CAFE_MESHES.values())


def preflight():
    """Every asset this job loads is checked before any of its old actors are destroyed."""
    missing = sorted({p for p in ALL_PATHS if not unreal.EditorAssetLibrary.does_asset_exist(p)})
    if missing:
        raise RuntimeError("asset(s) missing on main, nothing destroyed: " + ", ".join(missing))
    if not unreal.EditorAssetLibrary.does_asset_exist(SHRUB):
        log(f"WARNING: shrub mesh missing ({SHRUB}); the planters stay bare")
    log(f"preflight: {len(set(ALL_PATHS))} mesh/material paths present")


def flat_material(name, rgb, rough, metal):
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
    mel.recompile_material(m)
    return m


def make_materials():
    for key in REUSE_MATS:
        m = unreal.load_asset(REUSE_MATS[key])
        if m is None:
            raise RuntimeError(f"reused material missing on main: {REUSE_MATS[key]} (key {key})")
        M[key] = m
    for key, (name, rgb, rough, metal) in NEW_MATS.items():
        M[key] = flat_material(name, rgb, rough, metal)
    log(f"materials: {len(M)} ready ({len(REUSE_MATS)} reused, {len(NEW_MATS)} made in {ASSETS})")


# ------------------------------------------------------------------ gondola hull meshes (bay_boats_detail's loft path)
class Geo:
    """Triangle soup: skin shares vertices (smooth), cover gets its own strips, caps fan to an apex.
    Winding is settled by the checks in build_meshes(), as bay_boats_detail.py does it."""

    def __init__(self):
        self.v, self.t = [], []

    def add(self, p):
        self.v.append((float(p[0]), float(p[1]), float(p[2])))
        return len(self.v) - 1

    def skin(self, rings):
        idx = [[self.add(p) for p in r] for r in rings]
        for i in range(len(rings) - 1):
            for j in range(len(rings[0]) - 1):
                a, b, c, d = idx[i][j], idx[i][j + 1], idx[i + 1][j], idx[i + 1][j + 1]
                self.t.extend([(a, b, c), (b, d, c)])
        return idx

    def deck(self, rings):
        """A flat cover across each ring's first/last points (the gunwales), strip by strip."""
        for i in range(len(rings) - 1):
            p0, s0 = rings[i][0], rings[i][-1]
            p1, s1 = rings[i + 1][0], rings[i + 1][-1]
            a, b, c, d = self.add(p0), self.add(s0), self.add(s1), self.add(p1)
            self.t.extend([(a, b, c), (a, c, d)])

    def fan(self, ring, apex, outward=1):
        """Close an end ring (gunwale -> keel -> gunwale) with a fan to an apex. outward +1 for the bow
        (+x), -1 for the stern: wound to match the skin under the hull's starting flip."""
        ai = self.add(apex)
        idx = [self.add(p) for p in ring]
        for j in range(len(idx) - 1):
            if outward > 0:
                self.t.append((idx[j], idx[j + 1], ai))
            else:
                self.t.append((idx[j], ai, idx[j + 1]))
        if outward > 0:
            self.t.append((idx[-1], idx[0], ai))
        else:
            self.t.append((idx[-1], ai, idx[0]))


def _sheer(x):
    """Gunwale height above the keel at local x (-540 stern .. +540 bow): flat amidships, swept up at the ends."""
    u = abs(x) / 540.0
    rise = 33.0 * max(0.0, (u - 0.55) / 0.45) ** 2 if u > 0.55 else 0.0
    return 52.0 + rise


def _keel(x):
    """Keel height (rocker): flat amidships, rising toward the upswept ends."""
    u = abs(x) / 540.0
    return 48.0 * max(0.0, (u - 0.60) / 0.40) ** 2.5 if u > 0.60 else 0.0


def _half(x):
    """Half beam at local x: full amidships, tapering to a near point at both ends (double-ender)."""
    u = abs(x) / 540.0
    return max(1.5, 72.5 * math.cos((u ** 3) * 0.94 * math.pi / 2.0))


def _section(x):
    """Half an elliptical hull section at x: gunwale -> keel -> gunwale, 13 shared points. Near the
    gunwale the side is steep; the bilge rounds off toward the keel."""
    hb, sh, ke = _half(x), _sheer(x), _keel(x)
    pts = []
    n = 6
    for i in range(n + 1):
        a = (i / n) * math.pi / 2.0
        pts.append((x, hb * math.cos(a), ke + (sh - ke) * (1.0 - math.sin(a) ** 1.15)))
    for i in range(n - 1, -1, -1):
        a = (i / n) * math.pi / 2.0
        pts.append((x, -hb * math.cos(a), ke + (sh - ke) * (1.0 - math.sin(a) ** 1.15)))
    return pts


def gondola_rings():
    xs = [-548.0, -540.0] + [-540.0 + 1080.0 * i / 27.0 for i in range(1, 27)] + [540.0, 548.0]
    return [_section(x) for x in xs]


def build_mesh(name, geo, flip):
    """A static mesh asset in ASSETS from a Geo (one material slot; the component carries the real material)."""
    path = f"{ASSETS}/{name}"
    sm = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if sm is None:
        sm = tools.create_asset(name, ASSETS, unreal.StaticMesh, None)
    if sm is None:
        raise RuntimeError("could not create " + path)
    d = unreal.StaticMesh.create_static_mesh_description(sm)
    d.reserve_new_vertices(len(geo.v))
    d.reserve_new_vertex_instances(len(geo.v))
    d.reserve_new_triangles(len(geo.t))
    vi = []
    for x, y, z in geo.v:
        vid = d.create_vertex()
        d.set_vertex_position(vid, unreal.Vector(x, y, z))
        ins = d.create_vertex_instance(vid)
        d.set_vertex_instance_uv(ins, unreal.Vector2D(0.0, 0.0), 0)
        vi.append(ins)
    pg = d.create_polygon_group()
    d.set_polygon_group_material_slot_name(pg, "pcgx")
    for a, b, c in geo.t:
        d.create_triangle(pg, [vi[a], vi[c], vi[b]] if flip else [vi[a], vi[b], vi[c]])
    sm.build_from_static_mesh_descriptions([d], False, False)
    for _ in range(max(sm.get_num_sections(0), 1) - len(sm.static_materials)):
        sm.add_material(unreal.load_asset("/Engine/EngineMaterials/DefaultMaterial"))
    return sm


def _facing_sign(mesh, tol):
    """Winding sign of a mesh seen from above: the XY-projected signed area of its triangles with every vertex
    within tol of the top. The cube is read with tol 0.01 (its top face only); the gondola deck with tol 40
    (its sheer runs 52..87, so every deck triangle counts, one consistent winding)."""
    res = unreal.ProceduralMeshLibrary.get_section_from_static_mesh(mesh, 0, 0)
    v, t = res[0], res[1]
    zmax = max(p.z for p in v)
    s = 0.0
    for i in range(0, len(t), 3):
        if min(v[t[i]].z, v[t[i + 1]].z, v[t[i + 2]].z) < zmax - tol:
            continue
        p, q, r = v[t[i]], v[t[i + 1]], v[t[i + 2]]
        s += (q.x - p.x) * (r.y - p.y) - (q.y - p.y) * (r.x - p.x)
    return 1 if s > 0 else -1


def _tri_normal(geo, tri, flip):
    a, b, c = tri
    if flip:
        b, c = c, b
    p, q, r = geo.v[a], geo.v[b], geo.v[c]
    u = (q[0] - p[0], q[1] - p[1], q[2] - p[2])
    v = (r[0] - p[0], r[1] - p[1], r[2] - p[2])
    return (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])


def _hull_check(geo, flip):
    """Pure-Python winding check for the hull (no Unreal): the starboard side must face +y, the bow
    cap +x and the stern cap -x when the flip is right. Returns (starboard y, bow x, stern x)."""
    ny = nx = nsx = 0.0
    for tri in geo.t:
        n = _tri_normal(geo, tri, flip)
        cy = sum(geo.v[i][1] for i in tri) / 3.0
        cx = sum(geo.v[i][0] for i in tri) / 3.0
        if cy > 40.0 and abs(cx) < 200.0:
            ny += n[1]
        if min(geo.v[i][0] for i in tri) > 545.0:
            nx += n[0]
        if max(geo.v[i][0] for i in tri) < -545.0:
            nsx += n[0]
    return ny, nx, nsx


def build_meshes():
    """The gondola hull (skin + end caps) and deck (cover) meshes. The hull's winding is checked in plain
    Python (starboard side out, bow cap forward, stern cap aft); the deck's is checked against the engine
    cube and only the deck is rebuilt when it faces down (the hull's flip is independent of it)."""
    rings = gondola_rings()
    hull_g, deck_g = Geo(), Geo()
    hull_g.skin(rings)
    hull_g.fan(rings[0], (-554.0, 0.0, (_keel(-548.0) + _sheer(-548.0)) / 2.0), outward=-1)
    hull_g.fan(rings[-1], (554.0, 0.0, (_keel(548.0) + _sheer(548.0)) / 2.0), outward=1)
    deck_g.deck(rings)
    hull_flip, deck_flip = True, False
    ny, nx, nsx = _hull_check(hull_g, hull_flip)
    if ny < 0.0 or nx < 0.0 or nsx > 0.0:
        hull_flip = not hull_flip
        ny, nx, nsx = _hull_check(hull_g, hull_flip)
        log("gondola hull wound inward: flipped (the cap and skin are authored together)")
    ok = ny > 0.0 and nx > 0.0 and nsx < 0.0
    log(f"gondola hull: {len(hull_g.v)} verts/{len(hull_g.t)} tris; starboard normal y {ny:+.0f}, "
        f"bow cap x {nx:+.0f}, stern cap x {nsx:+.0f} ({'outward' if ok else 'WRONG WAY'})")
    built = {"hull": build_mesh("SM_Pcgx_GondolaHull", hull_g, hull_flip),
             "deck": build_mesh("SM_Pcgx_GondolaDeck", deck_g, deck_flip)}
    try:
        want = _facing_sign(unreal.load_asset(CUBE), 0.01)
        got = _facing_sign(built["deck"], 40.0)
        if got != want:
            deck_flip = not deck_flip
            built["deck"] = build_mesh("SM_Pcgx_GondolaDeck", deck_g, deck_flip)
            got = _facing_sign(built["deck"], 40.0)
            log("gondola deck faced down: rebuilt the deck with the winding flipped (hull unchanged)")
        log(f"gondola deck facing {'matches' if got == want else 'DOES NOT MATCH'} the cube "
            f"(deck {len(deck_g.v)} verts/{len(deck_g.t)} tris)")
    except Exception:  # noqa: BLE001
        log("gondola deck winding check skipped (mesh could not be read back), kept the starting flip:\n"
            + traceback.format_exc())
    for k, sm in built.items():
        log(f"made {ASSETS}/SM_Pcgx_Gondola{'' if k == 'hull' else 'Deck'}: {sm.get_path_name()}")
    return built


# ------------------------------------------------------------------ traces (bayx_east_life's short-trace helpers)
def trace_z(x, y, z_from, z_to):
    """Top of the first visible thing between z_from and z_to at x, y (skipping our own, HLOD and landscape
    proxies, retrying past them); None on no hit."""
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    ignore = list(_IGNORE)
    for _ in range(12):
        r = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, z_from), unreal.Vector(x, y, z_to),
                                                    unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore,
                                                    unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return None
        t = h.to_tuple()
        if not t[0]:
            return None
        a = t[9] if len(t) > 9 else None
        if a is not None and ("HLOD" in a.get_actor_label() or a.get_class().get_name().startswith("Landscape")):
            ignore.append(a)
            continue
        return t[5].z
    return None


def surface(x, y, ref):
    """A paved surface at x, y within 40 cm of the expected level ref (a short trace, so a canopy is never taken)."""
    return trace_z(x, y, ref + 40.0, ref - 40.0)


def is_water(x, y):
    """Open water at x, y: nothing (or a hit at the water level) between 3 m over and 3 m under it. The slab
    top (-3740) and the promenades read dry, which is exactly how an uncut canal band must read."""
    h = trace_z(x, y, WATER_Z + 300.0, WATER_Z - 300.0)
    return h is None or WATER_Z - WET_TOL <= h <= WATER_Z + DRY_OVER


def wet_span(x):
    """(y0, y1) of the open water across the band at world x, sampled every 50 cm; None when dry."""
    wet = [float(y) for y in range(int(BAND[0]) + 50, int(BAND[1]) - 49, 50) if is_water(x, float(y))]
    return (min(wet), max(wet)) if wet else None


def clear_ok(clear, x0, x1, y0, y1, z0, z1, margin, what):
    return clear.is_clear(x0, x1, y0, y1, z0, z1, margin=margin, what=what)


# ------------------------------------------------------------------ the gondola itself
def build_gondola(boat, bank, hull_key, fabric_key, meshes):
    """Hull and deck instances plus trim, seating, ferro, oar and lantern, in the boat's frame
    (boat = (x, y, yaw); keel z is WATER_Z - DRAFT, z below is absolute)."""
    x, y, yaw = boat
    keel = WATER_Z - DRAFT
    B.mesh("gondola_hull", M[hull_key], meshes["hull"].get_path_name(), tf(x, y, keel, yaw))
    B.mesh("gondola_deck", M["black"], meshes["deck"].get_path_name(), tf(x, y, keel, yaw))
    deck_z = keel + 52.0                      # flat deck amidships (sheer is level there)
    fab = M[fabric_key]
    # gunwale: a black bullnose all along the sheer with a gold inlay, plus the black rub strake
    for sgn in (1, -1):
        rail = [(lx, sgn * _half(lx), keel + _sheer(lx) + 2.0) for lx in range(-540, 541, 30)]
        for p0, p1 in zip(rail, rail[1:]):
            lseg("gunwale_rail", M["black"], boat, p0, p1, 4.0)
        inlay = [(lx, sgn * _half(lx), keel + _sheer(lx) + 5.4) for lx in range(-540, 541, 30)]
        for p0, p1 in zip(inlay, inlay[1:]):
            lseg("gunwale_inlay", M["gold"], boat, p0, p1, 1.2)
        rub = [(lx, sgn * (_half(lx) * 0.94 + 1.2), keel + _keel(lx) + 0.62 * (_sheer(lx) - _keel(lx)))
               for lx in range(-540, 541, 60)]
        for p0, p1 in zip(rub, rub[1:]):
            lseg("rub_strake", M["black"], boat, p0, p1, 3.0)
    # foredeck gold centre stripe from the cockpit front to the bow
    fore = [(lx, 0.0, keel + _sheer(lx) + 0.8) for lx in range(250, 541, 30)]
    for p0, p1 in zip(fore, fore[1:]):
        lseg("foredeck_stripe", M["gold"], boat, p0, p1, 1.0)
    # cockpit coaming (rim round the seating well) with a brass bullnose top, and the sole inside it
    for sgn in (1, -1):
        lbox("coaming", M["black"], boat, -10, sgn * 52, deck_z + 8, 510, 8, 16)
        lseg("coaming_brass", M["brass"], boat, (-265, sgn * 52, deck_z + 17), (245, sgn * 52, deck_z + 17), 4.0)
    lbox("cockpit_front", M["black"], boat, 241, 0, deck_z + 8, 8, 104, 16)
    lseg("cockpit_front_brass", M["brass"], boat, (241, -52, deck_z + 17), (241, 52, deck_z + 17), 4.0)
    lbox("cockpit_back", M["black"], boat, -261, 0, deck_z + 8, 8, 104, 16)
    lseg("cockpit_back_brass", M["brass"], boat, (-261, -52, deck_z + 17), (-261, 52, deck_z + 17), 4.0)
    lbox("sole", M["deckgrey"], boat, -10, 0, deck_z + 2, 490, 92, 4)
    for k in range(-7, 8):                      # plank seams across the sole
        lbox("sole_seam", M["black"], boat, -10 + k * 32, 0, deck_z + 4.25, 1.2, 90, 0.5, shadow=False)
    # passenger sofa aft of centre, facing the bow: base, rounded cushion with buttons, backrest and arms
    lbox("sofa_base", M["black"], boat, -170, 0, deck_z + 11, 108, 88, 20)
    lsph("sofa_seat", fab, boat, -168, 0, deck_z + 27, 48, 36, 8)
    for k in (-1, 0, 1):
        lsph("sofa_button", M["gold"], boat, -168 + k * 30, 0, deck_z + 34.5, 2.0, 2.0, 1.2, shadow=False)
    lbox("sofa_back", M["black"], boat, -216, 0, deck_z + 42, 12, 86, 40, pitch=10.0)
    lbox("sofa_backpad", fab, boat, -211, 0, deck_z + 44, 8, 82, 36, pitch=10.0)
    lseg("sofa_backroll", M["brass"], boat, (-208, -41, deck_z + 63), (-208, 41, deck_z + 63), 4.0)
    for sgn in (1, -1):
        lbox("sofa_arm_base", M["black"], boat, -170, sgn * 41, deck_z + 22, 104, 8, 12)
        lseg("sofa_arm", M["brass"], boat, (-222, sgn * 41, deck_z + 30), (-118, sgn * 41, deck_z + 30), 3.5)
    # two armchairs forward of the sofa, facing the bow, with a low brass flower box between them
    for sgn in (1, -1):
        lbox("chair_base", M["black"], boat, 120, sgn * 23, deck_z + 9, 58, 38, 16)
        lsph("chair_seat", fab, boat, 122, sgn * 23, deck_z + 22, 27, 18, 6)
        lbox("chair_back", M["black"], boat, 94, sgn * 23, deck_z + 38, 10, 36, 36, pitch=10.0)
        lbox("chair_backpad", fab, boat, 99, sgn * 23, deck_z + 40, 6, 32, 30, pitch=10.0)
        for a in (1, -1):
            lseg("chair_arm", M["brass"], boat, (96, sgn * 23 + a * 17, deck_z + 28),
                 (146, sgn * 23 + a * 17, deck_z + 28), 3.0)
    lbox("flower_box", M["brass"], boat, 120, 0, deck_z + 10, 52, 8, 12)
    lbox("flower_box_rim", M["gold"], boat, 120, 0, deck_z + 16.5, 56, 11, 2)
    for k in range(3):
        lsph("flower", (M["fabric_white"], M["hull_red"], M["velvet"])[k], boat, 106 + k * 14, 0,
             deck_z + 21, 4.0, 4.0, 3.5, shadow=False)
    # gondolier's raised platform aft (clear of the cockpit back wall), the oar shipped on its forcola
    lbox("stern_platform", M["stone_mid"], boat, -350, 0, deck_z + 4, 150, 84, 8)
    lbox("stern_platform_trim", M["brass"], boat, -424, 0, deck_z + 8.2, 2, 84, 2)
    lseg("oar", M["black"], boat, (-235, -18, deck_z + 34), (-455, -6, keel + 92), 3.0)
    lbox("oar_blade", M["black"], boat, -478, -4, keel + 97, 62, 13, 3.5, pitch=-38.0)
    lcyl("forcola_post", M["hrtx_steel"], boat, -315, -15, deck_z + 8, deck_z + 28, 4.0)
    lseg("forcola_fork", M["brass"], boat, (-315, -15, deck_z + 26), (-315, -23, deck_z + 40), 2.2)
    lseg("forcola_fork", M["brass"], boat, (-315, -15, deck_z + 26), (-315, -7, deck_z + 40), 2.2)
    # the ferro: steel prow blade with six forward teeth, a rear tooth and the doge curl on top
    lbox("ferro_blade", M["chrome"], boat, 524, 0, keel + 92, 8, 3.5, 102, pitch=-7.0)
    for k in range(6):
        lbox("ferro_tooth", M["chrome"], boat, 541, 0, keel + 58 + 13 * k, 32, 3.0, 6)
    lbox("ferro_rear_tooth", M["chrome"], boat, 501, 0, keel + 128, 28, 3.0, 6)
    wx, wy = loc(x, y, yaw, 537, 0)
    B.sph("ferro_curl", M["chrome"], wx, wy, keel + 150, 16, 4.0, 20, yaw=yaw)
    # stern risso: the upswept tail curl
    lbox("risso", M["chrome"], boat, -529, 0, keel + 96, 8, 3.5, 60, pitch=14.0)
    wx, wy = loc(x, y, yaw, -541, 0)
    B.sph("risso_curl", M["chrome"], wx, wy, keel + 130, 14, 4.0, 17, yaw=yaw)
    # rope fenders hanging on the bank side (toward the landing), each a stack of wrapped coils
    to_bank = bank * math.cos(math.radians(yaw))
    ly = to_bank * (_half(0) + 7)
    for lx in (-230, 230):
        lseg("fender_hang", M["rope"], boat, (lx, ly, keel + _sheer(lx)), (lx, ly, keel + 44), 1.2)
        for k, zz in enumerate((16.0, 27.0, 38.0)):
            lsph("fender", M["rope"], boat, lx, ly, keel + zz, 6.0, 6.0, 6.0 if k else 5.0)
    # lit stern lantern: brass post and cap, frosted glass housing, warm core
    lx, ly2 = -395, to_bank * 30
    wx, wy = loc(x, y, yaw, lx, ly2)
    zl = deck_z + 78.0
    B.cyl("lantern_post", M["brass"], wx, wy, deck_z + 8, zl - 10, 2.4)
    B.cyl("lantern_collar", M["gold"], wx, wy, zl - 10, zl - 4, 4.0)
    B.cyl("lantern_glass", M["frost"], wx, wy, zl - 4, zl + 12, 6.0, shadow=False)
    B.sph("lantern_core", M["bulb"], wx, wy, zl + 4, 3.0, 3.0, 5.0, shadow=False)
    B.cone("lantern_cap", M["brass"], wx, wy, zl + 18, 8.0, 12.0, shadow=False)
    B.sph("lantern_finial", M["gold"], wx, wy, zl + 26.5, 2.5, 2.5, 2.5, shadow=False)
    LIGHT_Q.append((f"gondola_{int(x)}_{int(y)}", wx, wy, zl + 4, 45.0, 550.0))
    count("gondolas")


def build_landing(cx, bank, wet_edge, prom_z):
    """A stone landing stair at (cx, bank): three tiled full-height treads from the promenade into the
    water, cheek walls and a brass handrail. Checked by the caller; pieces queued here."""
    wz = WATER_Z
    width = 300.0
    # (depth into the water from the bank face, top z), shallow to deep: each tread fills its own band
    treads = [(40.0, prom_z - 1.5), (80.0, wz + 17.0), (118.0, wz + 7.0)]
    prev = 1.0
    for depth, top in treads:
        outer = wet_edge - bank * prev
        inner = wet_edge - bank * depth
        cy = (outer + inner) / 2.0
        B.boxb("landing_tread", M["granite"], cx, cy, wz - 55.0, top, width, abs(outer - inner))
        count("landing_treads")
        prev = depth
    # cheek walls either side of the treads, with a brass handrail on top of them
    for sgn in (1, -1):
        sx = cx + sgn * 159.0
        B.boxb("landing_cheek", M["stone_pale"], sx, wet_edge - bank * 59.5, wz - 55.0, prom_z + 8.0, 18.0, 117.0)
        B.cyl("landing_post", M["brass"], sx, wet_edge - bank * 10.0, prom_z + 8.0, prom_z + 96.0, 3.5)
        B.cyl("landing_post", M["brass"], sx, wet_edge - bank * 110.0, prom_z + 8.0, prom_z + 96.0, 3.5)
        B.seg("landing_rail", M["brass"], (sx, wet_edge - bank * 10.0, prom_z + 96.0),
              (sx, wet_edge - bank * 110.0, prom_z + 96.0), 3.0)
    # brass-ring bollards on the top tread for the mooring line
    by = wet_edge - bank * 22.0
    for sgn in (1, -1):
        B.cyl("landing_bollard", M["brass"], cx + sgn * 110.0, by, prom_z - 1.5, prom_z + 22.0, 6.0)
        B.sph("landing_bollard_cap", M["gold"], cx + sgn * 110.0, by, prom_z + 26.0, 8.0, 8.0, 5.0)
    count("landings")


def build_pole(px, py, hull_key):
    """One striped mooring pole (palina) in the water: a white shaft built as segments with three painted
    bands (no cylinders inside each other), a brass collar and a gold finial."""
    wz = WATER_Z
    z = wz - 170.0
    for b0, b1 in ((38.0, 62.0), (94.0, 118.0), (150.0, 174.0)):
        B.cyl("pole", M["polewhite"], px, py, z, wz + b0, 9.0)
        B.cyl("pole_band", M[hull_key], px, py, wz + b0, wz + b1, 9.3)
        z = wz + b1
    B.cyl("pole", M["polewhite"], px, py, z, wz + 180.0, 9.0)
    B.cyl("pole_collar", M["brass"], px, py, wz + 180.0, wz + 188.0, 10.5)
    B.sph("pole_finial", M["gold"], px, py, wz + 198.0, 10.0, 10.0, 10.0)
    count("poles")


# ------------------------------------------------------------------ bridges
def build_bridge(clear, bx, name, sign_words):
    """A stepped stone footbridge at job 71's planned mid-block span centred on bx. Returns True when built.
    Deck: landing slabs at promenade level, four 22 cm rises a side to a flat crown 88 cm over the
    promenade; corbelled arch slabs under the crown over the water (1 cm joint to the deck above);
    solid parapets with cap stones, an arch ring on each face and lit glass lanterns at the crown."""
    prom = surface(bx, BAND[1] + 150.0, WALK_Z)
    prom_s = surface(bx, BAND[0] - 150.0, WALK_Z)
    if prom is None or prom_s is None:
        log(f"  bridge {name} at x {bx:.0f} skipped: promenade not traced at one or both banks")
        return False
    prom = (prom + prom_s) / 2.0
    if not all(is_water(bx, yy) for yy in (-400.0, 0.0, 400.0)):
        log(f"  bridge {name} at x {bx:.0f} skipped: no open water traced under the span (job 71 not cut yet)")
        return False
    wz = WATER_Z
    rise, crown = 22.0, prom + 88.0
    half_w = 280.0
    x0, x1 = bx - half_w - 20.0, bx + half_w + 20.0
    z_top = crown + 240.0
    # check box is the built geometry (landings end at y +/-1252) plus a small margin: job 44/269 pieces
    # stand off the planned span, and a generous box would reject the bridge for furniture it never touches
    if not clear_ok(clear, x0, x1, -1280.0, 1280.0, wz - 70.0, z_top, 5.0, f"{name} bridge"):
        return False
    stone, pale = M["granite"], M["stone_pale"]
    # abutment masses under the landings, top 1 cm under the landing slabs (no poking through them),
    # 500 wide so the parapets (inner face +/-256) never cut into them
    for sgn in (1, -1):
        B.boxb("bridge_abutment", stone, bx, sgn * 1125.0, wz - 60.0, prom - 26.0, 500.0, 250.0)
    # corbelled arch slabs: each top 1 cm under the deck slab above, stepping down toward the banks
    arch = [(0.0, 500.0, prom + 61.0),
            (375.0, 250.0, prom + 39.0), (-375.0, 250.0, prom + 39.0),
            (625.0, 250.0, prom + 17.0), (-625.0, 250.0, prom + 17.0),
            (875.0, 250.0, prom - 5.0), (-875.0, 250.0, prom - 5.0)]
    for cy_, sy_, top in arch:
        B.boxb("bridge_arch", stone, bx, cy_, top - 30.0, top, 500.0, sy_)
    # decorative arch ring on both faces, following the arch underside (short stones, 3 cm joints);
    # it sits 4 cm into the 500-wide arch and butts the parapet's inner face at +/-256
    ring = [(-1000.0, prom - 36.0), (-870.0, prom - 28.0), (-700.0, prom - 8.0), (-500.0, prom + 10.0),
            (-250.0, prom + 26.0), (0.0, prom + 30.0), (250.0, prom + 26.0), (500.0, prom + 10.0),
            (700.0, prom - 8.0), (870.0, prom - 28.0), (1000.0, prom - 36.0)]
    for sx in (bx - half_w + 29.0, bx + half_w - 29.0):
        for (ya, za), (yb, zb) in zip(ring, ring[1:]):
            dy, dz = yb - ya, zb - za
            ln = math.hypot(dy, dz)
            if ln < 4.0:
                continue
            roll = math.degrees(math.atan2(dz, dy))
            B.box("bridge_arch_ring", pale, sx, (ya + yb) / 2.0, (za + zb) / 2.0,
                  10.0, ln - 3.0, 20.0, pitch=0.0, roll=roll, shadow=True)
        B.box("bridge_keystone", pale, sx, 0.0, prom + 40.0, 10.0, 26.0, 34.0)
    # deck slabs: (centre y, width along y, top z). Landings sit 1 cm over the promenade top (clear of the
    # coplanar-flicker rule), with the abutment top 1 cm under the landing slab below them.
    deck = [(-1125.0, 250.0, prom + 1.0), (1125.0, 250.0, prom + 1.0),
            (-875.0, 250.0, prom + rise), (875.0, 250.0, prom + rise),
            (-625.0, 250.0, prom + 2 * rise), (625.0, 250.0, prom + 2 * rise),
            (-375.0, 250.0, prom + 3 * rise), (375.0, 250.0, prom + 3 * rise),
            (0.0, 500.0, crown)]
    for cy_, sy_, top in deck:
        # the walkway deck fits between the parapets (they are the outer walls, no coplanar faces)
        B.boxb("bridge_deck", stone, bx, cy_, top - 26.0, top, 2 * (half_w - 24.0), sy_)
        # parapet wall on each edge following this tread (dropped 40 cm below the tread top so it seals
        # against the arch slabs and abutments with no slit), and its cap stone
        for sx in (bx - half_w + 12.0, bx + half_w - 12.0):
            B.boxb("bridge_parapet", stone, sx, cy_, top - 40.0, top + 92.0, 24.0, sy_)
            B.boxb("bridge_cap", pale, sx, cy_, top + 92.0, top + 102.0, 36.0, sy_ + 4.0)
    # lit glass lanterns on the crown parapets and a warm light under the arch
    for sx in (bx - half_w + 12.0, bx + half_w - 12.0):
        B.cyl("bridge_lantern_post", M["brass"], sx, 0.0, crown + 102.0, crown + 190.0, 3.0)
        B.cyl("bridge_lantern_glass", M["glass"], sx, 0.0, crown + 190.0, crown + 212.0, 8.0, shadow=False)
        B.sph("bridge_lantern_core", M["bulb"], sx, 0.0, crown + 201.0, 5.0, 5.0, 6.0, shadow=False)
        B.cone("bridge_lantern_cap", M["brass"], sx, 0.0, crown + 218.0, 11.0, 12.0, shadow=False)
        B.sph("bridge_lantern_finial", M["gold"], sx, 0.0, crown + 227.0, 3.0, 3.0, 3.0, shadow=False)
    LIGHT_Q.append((f"{name}_arch", bx, 0.0, wz + 45.0, 55.0, 520.0))
    for sgn, face in ((1, "e"), (-1, "w")):
        sx = bx + sgn * (half_w + 2.0)
        B.boxb(f"sign_{name}_{face}_frame", M["brass"], sx, 0.0, crown + 16.0, crown + 80.0, 3.0, 340.0)
        B.boxb(f"sign_{name}_{face}_plaque", M["black_marble"], sx + sgn * 2.0, 0.0, crown + 19.0, crown + 77.0,
               2.0, 328.0)
        TEXT_Q.append((f"sign_{name}_{face}", sign_words, sx + sgn * 4.5, 0.0, crown + 48.0,
                       0.0 if sgn > 0 else 180.0, 30.0, (170, 255, 240)))
    clear.claim(x0, x1, -1280.0, 1280.0, wz - 70.0, z_top)
    count("bridges")
    log(f"  bridge {name}: built at x {bx:.0f}, crown z {crown:.0f} over promenade z {prom:.0f}")
    return True


# ------------------------------------------------------------------ cafe clusters
def build_cafe(clear, cx, bank, idx):
    """One cafe cluster on the promenade at a landing: real dining table and two chairs facing it,
    market umbrella beside the table, stone planter with a shrub. Tries (0, +300, -300) along x for a
    clear footprint; keeps a 4.4 m walking lane at the water's edge."""
    cy = bank * 1620.0
    prom = surface(cx, cy, WALK_Z)
    if prom is None:
        log(f"  cafe cluster {idx} at ({cx:.0f},{cy:.0f}) skipped: no promenade traced there")
        return False
    for shift in (0.0, 300.0, -300.0):
        x = cx + shift
        g = surface(x, cy, WALK_Z)
        if g is None or abs(g - prom) > 6.0:
            continue
        if not clear_ok(clear, x - 320.0, x + 300.0, cy - 190.0, cy + 190.0, g - 2.0, g + 272.0, 20.0,
                        f"cafe cluster {idx}"):
            continue
        gz = g
        fab = (M["fabric_teal"], M["fabric_cream"], M["fabric_ox"])[idx % 3]
        B.mesh("cafe_table_top", M["marble"], CAFE_MESHES["table_top"], tf(x, cy, gz))
        B.mesh("cafe_table_ped", M["black_metal"], CAFE_MESHES["table_ped"], tf(x, cy, gz))
        B.cyl("cafe_table_collar", M["black_metal"], x, cy, gz + 68.0, gz + 73.0, 12.0)
        for sgn in (1, -1):          # two chairs facing the table across it
            fy = cy + sgn * 105.0
            face_yaw = -90.0 if sgn > 0 else 90.0
            B.mesh("cafe_chair_fabric", fab, CAFE_MESHES["chair_fabric"], tf(x, fy, gz, face_yaw))
            B.mesh("cafe_chair_steel", M["hrtx_steel"], CAFE_MESHES["chair_steel"], tf(x, fy, gz, face_yaw))
        ux = x + 110.0               # umbrella beside the table: its pole never runs through the top
        B.mesh("cafe_umb_base", M["dark_stone"], CAFE_MESHES["umb_base"], tf(ux, cy, gz))
        B.mesh("cafe_umb_pole", M["hrtx_steel"], CAFE_MESHES["umb_pole"], tf(ux, cy, gz))
        B.mesh("cafe_umb_canopy", (M["fabric_white"], M["fabric_teal"])[idx % 2],
               CAFE_MESHES["umb_canopy"], tf(ux, cy, gz))
        px = x - 190.0              # planter on the other side, inside the checked box
        B.mesh("cafe_planter", M["stone_mid"], CAFE_MESHES["planter"], tf(px, cy, gz))
        B.mesh("cafe_planter_cope", M["stone_pale"], CAFE_MESHES["planter_cope"], tf(px, cy, gz))
        B.mesh("cafe_planter_soil", M["soil"], CAFE_MESHES["planter_soil"], tf(px, cy, gz))
        if unreal.load_asset(SHRUB) is not None:
            B.mesh("cafe_shrub", None, SHRUB, tf(px, cy, gz + 52.0, (idx * 47.0) % 360.0, 0.0, 0.0,
                                                0.45, 0.45, 0.45))
        # table dressing: two plates, a brass vase with three flowers
        for sgn in (1, -1):
            B.cyl("cafe_plate", M["white"], x + 12.0, cy + sgn * 16.0, gz + 78.0, gz + 79.0, 9.0, shadow=False)
        B.cyl("cafe_vase", M["brass"], x + 20.0, cy, gz + 78.0, gz + 94.0, 4.0, shadow=False)
        for k in range(3):
            B.sph("cafe_flower", (M["fabric_white"], M["hull_red"], M["velvet"])[k],
                  x + 20.0 + 5.0 * math.cos(k * 2.1), cy + 5.0 * math.sin(k * 2.1), gz + 97.0,
                  3.5, 3.5, 3.0, shadow=False)
        clear.claim(x - 320.0, x + 300.0, cy - 190.0, cy + 190.0, gz - 2.0, gz + 272.0)
        count("cafe_clusters")
        if shift:
            log(f"  cafe cluster {idx} shifted {shift:+.0f} cm along the promenade for a clear spot")
        return True
    return False


# ------------------------------------------------------------------ lights and text
def point_light(label, x, y, z, cd, radius, colour=(255, 190, 130)):
    lamp = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = lamp.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(cd))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=colour[0], g=colour[1], b=colour[2], a=255))
    c.set_editor_property("cast_shadows", False)
    lamp.set_actor_label(P + label)
    lamp.set_folder_path(FOLDER + "/Lights")
    count("lights")


_TEXT_MAT = [None]


def text_at(label, words, x, y, z, yaw, size, colour):
    """A lit TextRender (its own actor); it reads from the side its +x faces. Errors are caught by the caller."""
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", words)
    except Exception:  # noqa: BLE001
        c.set_text(words)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color", unreal.Color(r=colour[0], g=colour[1], b=colour[2], a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log(f"  text alignment not set for {label}: {e}")
    if _TEXT_MAT[0] is None:
        _TEXT_MAT[0] = unreal.load_asset(TEXT_MATS[0]) or unreal.load_asset(TEXT_MATS[1])
        if _TEXT_MAT[0] is None:
            log("  text materials missing: bridge signs use the default text material")
    if _TEXT_MAT[0] is not None:
        c.set_editor_property("text_material", _TEXT_MAT[0])
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    count("signs")


# ------------------------------------------------------------------ stations
# (centre x, bank +1 north / -1 south, bow +1 east, hull material, cushion fabric)
# Two moored gondolas per stretch between job 71's bridges, one against each bank, bows alternating.
STATIONS = [
    (25600.0, +1, +1, "hull_red", "fabric_cream"),
    (26300.0, -1, -1, "hull_teal", "fabric_teal"),
    (29400.0, -1, +1, "hull_navy", "fabric_cream"),
    (29500.0, +1, -1, "hull_ivory", "fabric_ox"),
    (34100.0, +1, +1, "hull_black", "fabric_teal"),
    (34200.0, -1, -1, "hull_plum", "fabric_cream"),
    (37700.0, -1, +1, "hull_red", "fabric_teal"),
    (37800.0, +1, -1, "hull_teal", "fabric_ox"),
]
# job 71's planned mid-block footbridge spans (centres), from bayx_east_blocks.json bridges kind=foot mid-block
BRIDGE_BUILDS = [(27700.0, "westmid", "WEST CANAL BRIDGE"), (36100.0, "eastmid", "EAST CANAL BRIDGE")]


def hull_clear_of_bridges(cx):
    """True when a hull centred at cx (plus a margin) touches none of job 71's bridge spans."""
    for a, b in BRIDGE_SPANS:
        if cx - GL / 2.0 - 200.0 < b and a < cx + GL / 2.0 + 200.0:
            return False
    return True


def build_station(clear, meshes, st, idx):
    """One mooring: gondola + landing steps + striped poles + ropes, on its bank. Returns True when the
    gondola was built (steps/poles checked separately and may still be skipped, logged)."""
    cx0, bank, bow, hull_key, fabric_key = st
    yaw = 0.0 if bow > 0 else 180.0
    keel = WATER_Z - DRAFT
    hall = GL / 2.0
    for shift in (0.0, -350.0, 350.0):
        cx = cx0 + shift
        if not hull_clear_of_bridges(cx):
            continue
        spans = [wet_span(cx - 500.0), wet_span(cx), wet_span(cx + 500.0)]
        if any(s is None for s in spans):
            continue
        wy0 = max(s[0] for s in spans)
        wy1 = min(s[1] for s in spans)
        if wy1 - wy0 < GB + 180.0:
            continue
        cy = wy1 - (GB / 2.0 + 95.0) if bank > 0 else wy0 + (GB / 2.0 + 95.0)
        wet_edge = wy1 if bank > 0 else wy0
        r = (cx - hall - 60.0, cx + hall + 60.0, cy - GB / 2.0 - 40.0, cy + GB / 2.0 + 40.0)
        if not clear_ok(clear, r[0], r[1], r[2], r[3], keel, keel + 175.0, 10.0,
                        f"gondola {idx} at x {cx:.0f}"):
            continue
        # promenade height behind this bank (for the landing treads); the station is skipped whole without it
        prom = surface(cx, bank * 1300.0, WALK_Z)
        if prom is None:
            log(f"  gondola {idx} at x {cx:.0f} skipped: no promenade traced on its bank")
            continue
        build_gondola((cx, cy, yaw), bank, hull_key, fabric_key, meshes)
        clear.claim(r[0], r[1], r[2], r[3], keel, keel + 175.0)
        if shift:
            log(f"  gondola {idx} shifted {shift:+.0f} cm along the canal for open water / a clear hull box")
        # landing steps: own box, margin 0 so they may butt the bank face job 71 built
        sx0, sx1 = cx - 170.0, cx + 170.0
        sy_in = wet_edge - bank * 118.0
        sy0, sy1 = min(sy_in, wet_edge), max(sy_in, wet_edge)
        if clear_ok(clear, sx0, sx1, sy0, sy1, WATER_Z - 55.0, prom + 100.0, 0.0, f"landing {idx}"):
            build_landing(cx, bank, wet_edge, prom)
            clear.claim(sx0, sx1, sy0, sy1, WATER_Z - 55.0, prom + 100.0)
        # striped mooring poles between hull and bank, with ropes to the hull ends
        for end_sgn in (1, -1):
            px = cx + end_sgn * (hall + 25.0)
            py = cy + bank * 140.0
            if clear_ok(clear, px - 14.0, px + 14.0, py - 14.0, py + 14.0, WATER_Z - 170.0, WATER_Z + 210.0,
                        5.0, f"mooring pole {idx}"):
                build_pole(px, py, hull_key)
                clear.claim(px - 14.0, px + 14.0, py - 14.0, py + 14.0, WATER_Z - 170.0, WATER_Z + 210.0)
                # the rope lands on a brass cleat on the gunwale on this end of the hull
                to_bank = bank * math.cos(math.radians(yaw))
                lx = end_sgn * 420.0
                ly = to_bank * (_half(lx) + 2.0)
                ax, ay = loc(cx, cy, yaw, lx, ly)
                az = WATER_Z - DRAFT + _sheer(lx) + 8.0
                dx, dy = ax - px, ay - py
                ln = math.hypot(dx, dy) or 1.0
                p0 = (px + 8.0 * dx / ln, py + 8.0 * dy / ln, WATER_Z + 150.0)
                B.seg("mooring_rope", M["rope"], p0, (ax, ay, az), 2.6)
                B.sph("mooring_cleat", M["brass"], ax, ay, az, 4.0, 4.0, 2.5, shadow=False)
                count("ropes")
        log(f"  gondola {idx}: {hull_key} at ({cx:.0f},{cy:.0f}) bank {'north' if bank > 0 else 'south'}, "
            f"bow {'east' if bow > 0 else 'west'}")
        return True
    log(f"  gondola {idx} (planned x {cx0:.0f}, {'north' if bank > 0 else 'south'} bank) skipped: no open-water "
        f"span with a clear hull box at its centre or shifted spots")
    return False


# ------------------------------------------------------------------ run
def destroy_own():
    n = 0
    for a in list(ea.get_all_level_actors()):
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
            n += 1
    log(f"destroyed {n} existing {P}* actors from earlier runs (own prefix only)")
    count("destroyed", n)


def run():
    global _IGNORE
    load_plan()
    preflight()                 # every asset checked before any of this job's old actors is destroyed
    destroy_own()
    _IGNORE = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    make_materials()
    meshes = build_meshes()
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    # bridges first, so gondola stations keep clear of them (their spans are also hard-excluded below)
    for bx, name, words in BRIDGE_BUILDS:
        build_bridge(clear, bx, name, words)
    probes = [is_water(x, 0.0) for x in (26000.0, 29500.0, 34500.0, 38000.0)]
    if not any(probes):
        log("canal: no open water traced in the band at x 26000/29500/34500/38000 "
            "(job 71 has not cut it yet): no gondolas, landings, poles or bridges this run; "
            "cafe clusters on the promenades still build. Re-run after job 71.")
    n_gond = 0
    for i, st in enumerate(STATIONS, 1):
        if build_station(clear, meshes, st, i):
            n_gond += 1
    log(f"moored {n_gond} of {len(STATIONS)} planned gondolas")
    for i, st in enumerate(STATIONS, 1):
        build_cafe(clear, st[0], st[1], i)
    log("cafe clusters: centre 60 cm back from the water (ly 1560 -> 1620, the real 3.5 m umbrella needs the "
        "lane); umbrella beside the table (lx +110) and planter west (lx -190), so no pole runs through the table")
    B.flush()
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
    log(f"done: {CNT.get('gondolas', 0)} gondolas, {CNT.get('landings', 0)} landings ({CNT.get('landing_treads', 0)} treads), "
        f"{CNT.get('poles', 0)} striped mooring poles, {CNT.get('ropes', 0)} mooring ropes, "
        f"{CNT.get('bridges', 0)} bridges, {CNT.get('cafe_clusters', 0)} cafe clusters, "
        f"{CNT.get('lights', 0)} point lights, {CNT.get('signs', 0)} signs, {CNT.get('instances', 0)} instanced pieces "
        f"in {CNT.get('ism_actors', 0)} actors; clearance skipped {clear.skipped} spot(s)")


def main():
    try:
        run()
    except Exception:  # noqa: BLE001
        log("ERROR:\n" + traceback.format_exc())
    finally:
        if B.q:
            try:
                B.flush()
            except Exception:  # noqa: BLE001
                log("flush after error failed:\n" + traceback.format_exc())
        try:
            with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as f:
                f.write("\n".join(L) + "\n")
        except Exception:  # noqa: BLE001
            pass


if __name__ == "__main__":
    main()
