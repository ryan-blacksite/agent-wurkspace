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
  bay_boats_detail.py lofts its yachts (16 stations, upswept sheer and rocker, black deck, gold sheer rail),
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
  lantern globes on steel posts at the crown and a warm light under the arch, lit name signs on both
  faces ("WEST CANAL BRIDGE" / "EAST CANAL BRIDGE", invented names, no brands).
- A cafe cluster at each landing on the promenade behind the steps (round table, two chairs facing their
  table, a market umbrella, a stone planter with a shrub), keeping at least 4 m of walking lane clear
  between the water's edge and the tables on the 10 m promenades.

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
everything else is reused from the street-life, grid and storefront kits already on main.

Run in the live editor (PC session only, after jobs 42 and 71):
    py "Scripts/par_canal_gondolas.py"
Log: par_canal_gondolas.txt next to this script. Never saves. Safe to re-run: destroys every pcgx_*
actor first, then rebuilds to the same result.
Units are cm, z is up. Model: Muse Ember 1.1 Free.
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
            short = mesh.split("/")[-1].replace("SM_", "") if isinstance(mesh, str) else mesh.get_name()
            mname = self.mats[mk].get_name() if mk else "own"
            for pre in ("M_Pcgx_", "M_Lifex_", "M_SF_", "MI_Grid_", "M_"):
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


# ------------------------------------------------------------------ materials
NEW_MATS = {  # key: (asset name, linear rgb, roughness, metallic) -- all gloss paint / trim, no browns
    "hull_red": ("M_Pcgx_HullRed", (0.30, 0.020, 0.030), 0.18, 0.0),
    "hull_teal": ("M_Pcgx_HullTeal", (0.008, 0.150, 0.160), 0.18, 0.0),
    "hull_navy": ("M_Pcgx_HullNavy", (0.015, 0.040, 0.140), 0.18, 0.0),
    "hull_ivory": ("M_Pcgx_HullIvory", (0.720, 0.680, 0.590), 0.24, 0.0),
    "hull_black": ("M_Pcgx_HullBlack", (0.014, 0.014, 0.016), 0.20, 0.0),
    "hull_plum": ("M_Pcgx_HullPlum", (0.170, 0.030, 0.130), 0.18, 0.0),
    "gold": ("M_Pcgx_Gold", (0.520, 0.360, 0.110), 0.30, 0.9),
    "black": ("M_Pcgx_BlackTrim", (0.014, 0.014, 0.015), 0.42, 0.2),
    "deckgrey": ("M_Pcgx_FloorGrey", (0.300, 0.310, 0.320), 0.50, 0.0),
    "polewhite": ("M_Pcgx_PoleWhite", (0.800, 0.800, 0.780), 0.30, 0.0),
    "rope": ("M_Pcgx_Rope", (0.180, 0.175, 0.160), 0.85, 0.0),
    "fabric_cream": ("M_Pcgx_FabricCream", (0.660, 0.600, 0.490), 0.90, 0.0),
    "fabric_teal": ("M_Pcgx_FabricTeal", (0.040, 0.240, 0.260), 0.90, 0.0),
    "fabric_ox": ("M_Pcgx_FabricOxblood", (0.300, 0.050, 0.060), 0.90, 0.0),
}
REUSE_MATS = {  # all verified in unreal/Content/ on main
    "steel": "/Game/City/StreetLife/M_Lifex_BrushedSteel",
    "black_life": "/Game/City/StreetLife/M_Lifex_Black",
    "bulb": "/Game/City/StreetLife/M_Lifex_BulbWarm",
    "granite": "/Game/City/Grid/MI_Grid_Granite",
}
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"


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
    """Triangle soup: skin shares vertices (smooth), cover gets its own strips. Winding is settled by the
    facing check in build_meshes(), exactly as bay_boats_detail.py does it for its deck."""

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


def gondola_rings():
    xs = [-548.0, -540.0, -470.0, -400.0, -325.0, -250.0, -175.0, -100.0, -35.0,
          35.0, 100.0, 175.0, 250.0, 325.0, 400.0, 470.0, 540.0, 548.0]
    rings = []
    for x in xs:
        hb, sh, ke = _half(x), _sheer(x), _keel(x)
        mid1 = ke + 0.18 * (sh - ke)
        mid2 = ke + 0.55 * (sh - ke)
        rings.append([(x, hb, sh), (x, hb * 0.93, mid2), (x, hb * 0.60, mid1), (x, 0.0, ke),
                      (x, -hb * 0.60, mid1), (x, -hb * 0.93, mid2), (x, -hb, sh)])
    return rings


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


def build_meshes():
    """The gondola hull (skin) and deck (cover) meshes, winding-checked against the engine cube, flipped and
    rebuilt if they face down -- bay_boats_detail.py's recipe, under this job's own asset names. The skin and
    the cover are wound opposite ways round (the skin runs stern to bow down one side and up the other, the
    cover runs across), so their flip flags start opposite and always flip together."""
    rings = gondola_rings()
    hull_g, deck_g = Geo(), Geo()
    hull_g.skin(rings)
    deck_g.deck(rings)
    deck_flip, hull_flip = False, True
    built = {"hull": build_mesh("SM_Pcgx_GondolaHull", hull_g, hull_flip),
             "deck": build_mesh("SM_Pcgx_GondolaDeck", deck_g, deck_flip)}
    try:
        want = _facing_sign(unreal.load_asset(CUBE), 0.01)
        got = _facing_sign(built["deck"], 40.0)
        if got != want:
            deck_flip, hull_flip = not deck_flip, not hull_flip
            built = {"hull": build_mesh("SM_Pcgx_GondolaHull", hull_g, hull_flip),
                     "deck": build_mesh("SM_Pcgx_GondolaDeck", deck_g, deck_flip)}
            log("gondola deck faced down: rebuilt both meshes with the winding flipped")
        log(f"gondola meshes: deck facing {'matches' if _facing_sign(built['deck'], 40.0) == want else 'DOES NOT MATCH'} "
            f"the cube (hull {len(hull_g.v)} verts/{len(hull_g.t)} tris, deck {len(deck_g.v)} verts/{len(deck_g.t)} tris)")
    except Exception:  # noqa: BLE001
        log("gondola winding check skipped (mesh could not be read back), kept the starting flips:\n"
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
    # gold sheer rails and black rub strakes following the hull line, both sides
    for sgn in (1, -1):
        rail = [(lx, sgn * (_half(lx) + 1.5), keel + _sheer(lx) + 2.5)
                for lx in (-470, -380, -290, -200, -110, -20, 70, 160, 250, 340, 430, 500)]
        for p0, p1 in zip(rail, rail[1:]):
            lseg("sheer_rail", M["gold"], boat, p0, p1, 3.2)
        # rub strake sits on the hull surface at 62% of the section height (width factor 0.94 there), so it
        # hugs the hull from the flat middle out to the upswept ends instead of floating off them
        rub = [(lx, sgn * (_half(lx) * 0.94 + 1.2), keel + _keel(lx) + 0.62 * (_sheer(lx) - _keel(lx)))
               for lx in (-430, -300, -170, -40, 90, 220, 350, 460)]
        for p0, p1 in zip(rub, rub[1:]):
            lseg("rub_strake", M["black"], boat, p0, p1, 2.6)
    # cockpit coaming (rim round the seating well) with a gold cap, and the light grey sole inside it
    for sgn in (1, -1):
        lbox("coaming", M["black"], boat, -10, sgn * 52, deck_z + 9, 510, 9, 18)
        lbox("coaming_cap", M["gold"], boat, -10, sgn * 52, deck_z + 19.5, 514, 13, 3)
    lbox("cockpit_front", M["black"], boat, 241, 0, deck_z + 9, 9, 112, 18)
    lbox("cockpit_front_cap", M["gold"], boat, 241, 0, deck_z + 19.5, 13, 116, 3)
    lbox("cockpit_back", M["black"], boat, -261, 0, deck_z + 9, 9, 112, 18)
    lbox("cockpit_back_cap", M["gold"], boat, -261, 0, deck_z + 19.5, 13, 116, 3)
    lbox("sole", M["deckgrey"], boat, -10, 0, deck_z + 1, 490, 92, 4)
    fab = M[fabric_key]
    # passenger sofa aft of centre, facing the bow: base, seat cushion, backrest and arms, each piece
    # seated on the one below (sole top is deck_z+3; base embedded 1 cm into it)
    lbox("sofa_base", M["black"], boat, -170, 0, deck_z + 11, 110, 90, 20)
    lbox("sofa_seat", fab, boat, -163, 0, deck_z + 24, 96, 84, 7)
    lbox("sofa_back", fab, boat, -218, 0, deck_z + 44, 14, 84, 46, pitch=10.0)
    for sgn in (1, -1):
        lbox("sofa_arm", fab, boat, -170, sgn * 41, deck_z + 32, 104, 8, 22)
    # two armchairs forward of the sofa, facing the bow, with a low flower box between them (Vegas trim)
    for sgn in (1, -1):
        lbox("chair_base", M["black"], boat, 120, sgn * 23, deck_z + 11, 62, 42, 20)
        lbox("chair_seat", fab, boat, 126, sgn * 23, deck_z + 24, 54, 38, 7)
        lbox("chair_back", fab, boat, 92, sgn * 23, deck_z + 42, 13, 38, 42, pitch=10.0)
        for a in (1, -1):
            lbox("chair_arm", fab, boat, 120, sgn * 23 + a * 19, deck_z + 30, 58, 8, 18)
    lbox("flower_box", M["gold"], boat, 120, 0, deck_z + 29, 52, 10, 12)
    for sgn in (1, -1):
        wx, wy = loc(x, y, yaw, 120, sgn * 8)
        B.sph("flower", fab, wx, wy, deck_z + 40, 9, 9, 7)
    # gondolier's raised platform aft (clear of the cockpit back wall), the oar shipped on its forcola post
    lbox("stern_platform", M["black"], boat, -350, 0, deck_z + 4, 150, 84, 9)
    lseg("oar", M["black"], boat, (-235, -18, deck_z + 34), (-455, -6, keel + 92), 3.0)
    lbox("oar_blade", M["black"], boat, -478, -4, keel + 97, 62, 15, 4, pitch=-38.0)
    lbox("forcola", M["steel"], boat, -315, -15, deck_z + 19, 10, 6, 34, pitch=-12.0)
    # the ferro: steel prow blade with six forward teeth, a rear tooth and the doge curl on top
    lbox("ferro_blade", M["steel"], boat, 522, 0, keel + 92, 9, 4, 102, pitch=-7.0)
    for k in range(6):
        lbox("ferro_tooth", M["steel"], boat, 540, 0, keel + 58 + 13 * k, 34, 3.5, 7)
    lbox("ferro_rear_tooth", M["steel"], boat, 500, 0, keel + 128, 30, 3.5, 7)
    wx, wy = loc(x, y, yaw, 536, 0)
    B.sph("ferro_curl", M["steel"], wx, wy, keel + 152, 17, 4.5, 21, yaw=yaw)
    # stern risso: the upswept tail curl
    lbox("risso", M["steel"], boat, -528, 0, keel + 96, 9, 4, 60, pitch=14.0)
    wx, wy = loc(x, y, yaw, -540, 0)
    B.sph("risso_curl", M["steel"], wx, wy, keel + 130, 15, 4.5, 18, yaw=yaw)
    # rope fenders hanging on the bank side (toward the landing) and the lit stern lantern. The local ly that
    # points at the boat's own bank flips with the yaw (cos is +1 bow-east, -1 bow-west).
    to_bank = bank * math.cos(math.radians(yaw))
    ly = to_bank * (_half(0) + 6)
    for lx in (-190, 170):
        lbox("fender", M["rope"], boat, lx, ly, keel + 26, 15, 12, 44)
    lx, ly2 = -395, to_bank * 30
    wx, wy = loc(x, y, yaw, lx, ly2)
    B.cyl("lantern_post", M["steel"], wx, wy, deck_z + 6, deck_z + 78, 2.4)
    B.sph("lantern_globe", M["bulb"], wx, wy, deck_z + 84, 8, 8, 8, shadow=False)
    LIGHT_Q.append((f"gondola_{int(x)}_{int(y)}", wx, wy, deck_z + 84, 45.0, 550.0))
    count("gondolas")


def build_landing(cx, bank, wet_edge, prom_z):
    """A stone landing stair at (cx, bank): three full-height treads from the promenade down into the water,
    butting the bank face at the traced wet edge. Checked by the caller; pieces queued here."""
    wz = WATER_Z
    width = 340.0
    # treads from the water out toward the bank: (depth into the water from the bank face, top z)
    treads = [(118.0, wz + 7.0), (80.0, wz + 17.0), (40.0, prom_z - 1.5)]
    for depth, top in treads:
        # centre of this tread along y: its outer edge sits 1 cm off the bank face
        outer = wet_edge - bank * 1.0
        inner = wet_edge - bank * depth
        cy = (outer + inner) / 2.0
        B.boxb("landing_tread", M["granite"], cx, cy, wz - 55.0, top, width, abs(outer - inner), shadow=True)
        count("landing_treads")
    # a brass-ring bollard on the top tread for the mooring line (own piece, on our own tread)
    by = wet_edge - bank * 22.0
    B.cyl("landing_bollard", M["gold"], cx - 120.0, by, prom_z - 1.5, prom_z + 26.0, 7.0)
    B.cyl("landing_bollard", M["gold"], cx + 120.0, by, prom_z - 1.5, prom_z + 26.0, 7.0)
    count("landings")


def build_pole(px, py, hull_key):
    """One striped mooring pole (palina) in the water: white shaft, three colour bands, capped top."""
    wz = WATER_Z
    B.cyl("pole", M["polewhite"], px, py, wz - 170.0, wz + 182.0, 9.0)
    for dz in (38.0, 94.0, 150.0):
        B.cyl("pole_band", M[hull_key], px, py, wz + dz, wz + dz + 24.0, 10.6, shadow=False)
    B.cone("pole_cap", M[hull_key], px, py, wz + 196.0, 13.0, 28.0, shadow=False)
    count("poles")


# ------------------------------------------------------------------ bridges
def build_bridge(clear, bx, name, sign_words):
    """A stepped stone footbridge at job 71's planned mid-block span centred on bx. Returns True when built.
    Deck: landing slabs at promenade level, four 22 cm rises a side to a flat crown 88 cm over the
    promenade; corbelled arch slabs under the crown over the water; solid parapets with cap stones."""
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
    z_top = crown + 92.0 + 12.0 + 130.0       # parapet + cap + lantern clearance
    # check box is the built geometry (landings end at y +/-1252) plus a small margin: job 44/269 pieces
    # stand off the planned span, and a generous box would reject the bridge for furniture it never touches
    if not clear_ok(clear, x0, x1, -1280.0, 1280.0, wz - 70.0, z_top, 5.0, f"{name} bridge"):
        return False
    stone = M["granite"]
    # abutment masses on both banks, top 2 cm under the promenade so no faces are coplanar with it
    for sgn in (1, -1):
        B.boxb("bridge_abutment", stone, bx, sgn * 850.0, wz - 60.0, prom - 2.0, 2 * half_w - 20.0, 800.0)
    # corbelled arch slabs over the water (flat stepped slabs, 14 cm thick), springing from the abutments
    for cy_, zz in ((0.0, wz + 80.0), (-320.0, wz + 62.0), (320.0, wz + 62.0),
                    (-640.0, wz + 44.0), (640.0, wz + 44.0)):
        B.boxb("bridge_arch", stone, bx, cy_, zz - 18.0, zz + 14.0, 2 * half_w - 30.0, 330.0)
    # deck slabs: (centre y, width along y, top z). Landings sit 1 cm over the promenade top (clear of the
    # coplanar-flicker rule), with the abutment top 2 cm under the promenade below them.
    deck = [(-1125.0, 250.0, prom + 1.0), (1125.0, 250.0, prom + 1.0),
            (-875.0, 250.0, prom + rise), (875.0, 250.0, prom + rise),
            (-625.0, 250.0, prom + 2 * rise), (625.0, 250.0, prom + 2 * rise),
            (-375.0, 250.0, prom + 3 * rise), (375.0, 250.0, prom + 3 * rise),
            (0.0, 500.0, crown)]
    for cy_, sy_, top in deck:
        B.boxb("bridge_deck", stone, bx, cy_, top - 26.0, top, 2 * half_w, sy_)
        # parapet wall on each edge following this tread (dropped 40 cm below the tread top so it seals
        # against the arch slabs and abutments with no slit), and its cap stone
        for sx in (bx - half_w + 12.0, bx + half_w - 12.0):
            B.boxb("bridge_parapet", stone, sx, cy_, top - 40.0, top + 92.0, 24.0, sy_)
            B.boxb("bridge_cap", M["black"], sx, cy_, top + 92.0, top + 102.0, 36.0, sy_ + 4.0)
    # lanterns on the crown parapets and a warm light under the arch
    for sx in (bx - half_w + 12.0, bx + half_w - 12.0):
        B.cyl("bridge_lantern_post", M["steel"], sx, 0.0, crown + 102.0, crown + 212.0, 3.0)
        B.sph("bridge_lantern_globe", M["bulb"], sx, 0.0, crown + 220.0, 11.0, 11.0, 11.0, shadow=False)
    LIGHT_Q.append((f"{name}_arch", bx, 0.0, wz + 58.0, 55.0, 520.0))
    TEXT_Q.append((f"sign_{name}_e", sign_words, bx + half_w + 3.0, 0.0, crown + 48.0, 0.0, 30.0, (170, 255, 240)))
    TEXT_Q.append((f"sign_{name}_w", sign_words, bx - half_w - 3.0, 0.0, crown + 48.0, 180.0, 30.0, (170, 255, 240)))
    clear.claim(x0, x1, -1280.0, 1280.0, wz - 70.0, z_top)
    count("bridges")
    log(f"  bridge {name}: built at x {bx:.0f}, crown z {crown:.0f} over promenade z {prom:.0f}")
    return True


# ------------------------------------------------------------------ cafe clusters
def build_cafe(clear, cx, bank, idx):
    """One cafe cluster on the promenade at a landing: round table, two chairs facing it, umbrella, planter.
    Tries (0, +300, -300) along x for a clear footprint; keeps a 4 m walking lane at the water's edge."""
    cy = bank * 1560.0
    prom = surface(cx, cy, WALK_Z)
    if prom is None:
        log(f"  cafe cluster {idx} at ({cx:.0f},{cy:.0f}) skipped: no promenade traced there")
        return False
    for shift in (0.0, 300.0, -300.0):
        x = cx + shift
        g = surface(x, cy, WALK_Z)
        if g is None or abs(g - prom) > 6.0:
            continue
        if not clear_ok(clear, x - 260.0, x + 260.0, cy - 150.0, cy + 150.0, g - 2.0, g + 270.0, 20.0,
                        f"cafe cluster {idx}"):
            continue
        gz = g
        # round table: white top, steel stem, disc foot; two chairs facing each other across it
        B.cyl("cafe_table_top", M["polewhite"], x, cy, gz + 72.0, gz + 76.0, 46.0)
        B.cyl("cafe_table_stem", M["steel"], x, cy, gz + 6.0, gz + 72.0, 4.0)
        B.cyl("cafe_table_foot", M["steel"], x, cy, gz - 1.0, gz + 6.0, 27.0)
        for sgn in (1, -1):      # two cups on the table, standing on its top
            B.cyl("cafe_cup", M["polewhite"], x + 16.0, cy + sgn * 18.0, gz + 76.0, gz + 84.0, 4.2, shadow=False)
        fab = (M["fabric_teal"], M["fabric_cream"], M["fabric_ox"])[idx % 3]
        for sgn in (1, -1):
            chair_y = cy + sgn * 105.0
            face_yaw = -90.0 if sgn > 0 else 90.0      # chairs face the table (and each other)
            boat = (x, chair_y, face_yaw)
            lbox("cafe_chair_seat", M["black_life"], boat, 0, 0, gz + 44.5, 44, 42, 5)
            lbox("cafe_chair_cushion", fab, boat, 2, 0, gz + 48, 40, 38, 4)
            lbox("cafe_chair_back", M["black_life"], boat, -20, 0, gz + 76, 5, 42, 64)
            lbox("cafe_chair_backpad", fab, boat, -16, 0, gz + 80, 4, 38, 42)
            for a in (1, -1):
                lbox("cafe_chair_leg", M["black_life"], boat, 0, a * 17, gz + 20, 40, 4, 42)
        # market umbrella over the table and a stone planter with a shrub beside the cluster
        B.cyl("cafe_umbrella_pole", M["steel"], x, cy, gz + 4.0, gz + 232.0, 2.4)
        B.cone("cafe_umbrella", fab, x, cy, gz + 228.0, 155.0, 52.0)
        B.sph("cafe_umbrella_tip", M["steel"], x, cy, gz + 260.0, 4.0, 4.0, 6.0, shadow=False)
        px = x + 205.0
        B.boxb("cafe_planter", M["granite"], px, cy, gz - 2.0, gz + 42.0, 140.0, 46.0)
        B.boxb("cafe_planter_rim", M["black"], px, cy, gz + 42.0, gz + 48.0, 150.0, 56.0)
        if unreal.load_asset(SHRUB) is not None:
            B.mesh("cafe_shrub", None, SHRUB, tf(px, cy, gz + 44.0, (idx * 47.0) % 360.0, 0.0, 0.0, 0.62, 0.62, 0.62))
        clear.claim(x - 260.0, x + 260.0, cy - 150.0, cy + 150.0, gz - 2.0, gz + 270.0)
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
        _TEXT_MAT[0] = unreal.load_asset("/Game/City/Storefronts/M_SF_TextNeon") or \
            unreal.load_asset("/Game/City/Storefronts/M_SF_Text")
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
        cy = wy1 - (GB / 2.0 + 90.0) if bank > 0 else wy0 + (GB / 2.0 + 90.0)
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
        if clear_ok(clear, sx0, sx1, sy0, sy1, WATER_Z - 55.0, prom + 28.0, 0.0, f"landing {idx}"):
            build_landing(cx, bank, wet_edge, prom)
            clear.claim(sx0, sx1, sy0, sy1, WATER_Z - 55.0, prom + 28.0)
        # striped mooring poles between hull and bank, with ropes to the hull ends
        for end_sgn in (1, -1):
            px = cx + end_sgn * (hall + 25.0)
            py = cy + bank * 140.0
            if clear_ok(clear, px - 14.0, px + 14.0, py - 14.0, py + 14.0, WATER_Z - 170.0, WATER_Z + 210.0,
                        5.0, f"mooring pole {idx}"):
                build_pole(px, py, hull_key)
                clear.claim(px - 14.0, px + 14.0, py - 14.0, py + 14.0, WATER_Z - 170.0, WATER_Z + 210.0)
                end_pt = (cx + end_sgn * 430.0, cy + bank * 55.0, WATER_Z + 40.0)
                B.seg("mooring_rope", M["rope"], (px, py, WATER_Z + 150.0), end_pt, 2.6)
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
    for i, st in enumerate(STATIONS, 1):
        build_cafe(clear, st[0], st[1], i)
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
