"""r3_resort_life (SWARM.md job 356, label prefix rsrl_, folder City/Ring3/Resort/Life):

SWARM.md job table, row 356, word for word:
"| 356 | `r3_resort_life` | Lagoon Resort life: pool bars, floating loungers, cabana rows with
lights, tiki torches, beach volleyball, palm groves | `rsrl_` | `City/Ring3/Resort/Life` | 198 | open |"

SWARM.md, "Ring 3 life (349-359, Dec 13)", word for word (the parts that bind this job):
"Layer 2 for ring 3, the same way Ring 2 life (143-150) was done: what stands on and between
the buildings 190-198 put up, loaded with places to hang out (Ryan's utopia rule). Read that
district's script first (`r3_lakeside.py` etc.) and match its look; find its buildings at run
time with `city_clear.Clearance` and dress around them, never through them. Stand everything
on `clear.ground(x, y)`, and where that finds nothing or only water, skip the spot and log it
(ring 3's landscape is unchecked). Stay off asphalt except parked and moving cars (357); keep
kerbs, crossings and building doors clear. Stay inside your district's blocks from
`outskirts_plan.DISTRICTS_RING3` (357-359 cover all of ring 3). Invented names only, no real
brands, no people, no browns on furniture."

What it builds (add-only life layer for the Lagoon Resort, on top of r3_resort.py's hotels,
lagoon, cabana rows, beach club and villas and hang_resort.py's hangout places; engine shapes
and the district's existing materials plus a few new canvas/fabric/LED materials made in
/Game/City/Ring3/Resort/Life, no new assets). Seven places, each on its own stone plinth with
a paved deck, each logged where it went or why it was skipped:
  1 SALT ARIA        a lagoon pool bar: service counter with stools, back-bar with lit
                     bottles, shade sails, a sofa lounge on the deck, planters, lanterns.
  2 DRIFT FLOATS     a wading pool with open water and four floating loungers (bright
                     inflatable pads with cushions), deck loungers, an umbrella, lanterns.
  3 FROND ROW        a row of three curtained cabanas with daybeds, festoon lights strung
                     over their fronts, side tables, planters, lanterns.
  4 TORCH WALK       a paved torch-lit walk: six tiki torches, a shrub hedge, benches,
                     festoon poles, lanterns.
  5 DUNE COURT       a sand beach-volleyball court with boundary lines, a taped net on
                     posts, a ball on the sand, benches, an umbrella, lanterns.
  6 PALM GROVE       a palm grove: six palms with uplights, shrubs, a hammock, a cafe set.
  7 COCO GROVE       a second grove: six palms with uplights, shrubs, a bench, a cafe set.

Where (checked at run time, nothing guessed): the fourteen resort blocks of
district_plan.theme_blocks("resort") (outskirts_plan DISTRICTS_RING3 "resort": columns E-K,
rows S9-S10). At the start the script traces a 250 cm grid over each block's buildable square
(15 m EDGE_KEEP inside the block line) and keeps only points that hit a trusted dry surface
(resort deck/paving, sand, lawn, plinth, lot pad, ground) - never water/pool surfaces, roofs,
walls, glass, lamps, vegetation or furniture. For each planned place it tries grid centres
nearest the block centre first (blocks nearest the district centre first, rotated per place
so the places spread), requiring every grid point under the place's plinth to be dry and
level (ground range at most 60 cm), then checks the whole plinth box with
city_clear.Clearance.is_clear before building, and claims it after. A place that fits nowhere
is logged and skipped; a district with no room ends cleanly.

Safety: the only actors destroyed are rsrl_* from a previous run of this script (destroyed
after materials are loaded, so a missing material leaves the old build intact). Nothing
existing is moved, hidden, re-materialled or deleted; nothing is hidden by this job. Repeated
parts are instanced (one InstancedStaticMeshComponent actor per part and material), signs are
lit TextRender actors, lights are shadowless point lights (two per place at most), and there
are no people.

Run in the live editor (PC session only, after job 198 r3_resort):
    py "Scripts/r3_resort_life.py"
Log: r3_resort_life.txt next to this script. Safe to re-run (destroys only rsrl_* first).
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
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "rsrl_"
FOLDER = "City/Ring3/Resort/Life"
GAME = "/Game/City/Ring3/Resort/Life"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"
PALM = "/Game/Exterior/Props/SM_ext_palm"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

INNER_HALF = 3000.0      # buildable square half-size: 90 m block less OP.EDGE_KEEP (1500) a side
RIM = 150.0              # plinth rim past the footprint, each side (checked and claimed too)
GRID = 250.0             # pre-scan grid pitch (cm)
MAX_RANGE = 60.0         # max ground height range under a plinth (cm)
WARM = (255, 205, 150)

L = []
CNT = {}
TEXTS = []               # (label, text, x, y, z, yaw, size) spawned after the batch flush
LIGHTS = []              # (label, x, y, z, candela, radius, (r, g, b))
M = {}
SKIPPED = []

# reused materials (each checked with does_asset_exist before anything is destroyed) and the few
# new ones made in GAME. Every REUSE path below was verified under unreal/Content/ on this branch.
REUSE = {
    "stone": "/Game/City/Plazas/M_PLZ_Stone",
    "stone_light": "/Game/City/Storefronts/MI/MI_SF_StoneLight",
    "stone_white": "/Game/City/Storefronts/MI/MI_SF_PaleStone",
    "paver": "/Game/City/RealBuildings/M_RB_Pavers",
    "sand": "/Game/Bay/M_Bay_Sand",
    "water": "/Game/City/Plazas/M_PLZ_Water",
    "pool_floor": "/Game/City/Plazas/M_PLZ_White",
    "black": "/Game/City/StreetLife/M_Lifex_Black",
    "steel": "/Game/City/StreetLife/M_Lifex_BrushedSteel",
    "brass": "/Game/City/Storefronts/MI/MI_SF_BrassGold",
    "planter": "/Game/City/StreetLife/M_Lifex_PlanterStone",
    "soil": "/Game/City/StreetLife/M_Lifex_Soil",
    "bulb": "/Game/City/StreetLife/M_Lifex_BulbWarm",
    "table_top": "/Game/City/StreetLife/M_Lifex_TableTop",
}
NEW_MATS = {             # key: (asset name, rgb linear, rough, metal, emissive gain)
    "fabric_sand": ("M_Rsrl_FabricSand", (0.80, 0.74, 0.62), 0.90, 0.0, 0.0),
    "fabric_coral": ("M_Rsrl_FabricCoral", (0.55, 0.16, 0.10), 0.88, 0.0, 0.0),
    "fabric_aqua": ("M_Rsrl_FabricAqua", (0.02, 0.28, 0.30), 0.88, 0.0, 0.0),
    "fabric_navy": ("M_Rsrl_FabricNavy", (0.015, 0.04, 0.10), 0.90, 0.0, 0.0),
    "cushion_white": ("M_Rsrl_CushionWhite", (0.83, 0.82, 0.79), 0.92, 0.0, 0.0),
    "float_coral": ("M_Rsrl_FloatCoral", (0.62, 0.12, 0.08), 0.45, 0.0, 0.0),
    "float_aqua": ("M_Rsrl_FloatAqua", (0.02, 0.38, 0.40), 0.45, 0.0, 0.0),
    "float_lemon": ("M_Rsrl_FloatLemon", (0.75, 0.60, 0.08), 0.45, 0.0, 0.0),
    "net_white": ("M_Rsrl_NetWhite", (0.80, 0.80, 0.78), 0.85, 0.0, 0.0),
    "dark_panel": ("M_Rsrl_DarkPanel", (0.018, 0.022, 0.028), 0.45, 0.2, 0.0),
    "white_paint": ("M_Rsrl_WhitePaint", (0.76, 0.76, 0.75), 0.55, 0.0, 0.0),
    "grey_base": ("M_Rsrl_GreyBase", (0.30, 0.30, 0.31), 0.80, 0.0, 0.0),
    "coal": ("M_Rsrl_Coal", (0.014, 0.014, 0.015), 0.90, 0.0, 0.0),
    "led_warm": ("M_Rsrl_LedWarm", (1.0, 0.62, 0.30), 0.40, 0.0, 6.0),
    "flame_o": ("M_Rsrl_FlameOrange", (1.0, 0.36, 0.05), 0.40, 0.0, 3.0),
    "flame_y": ("M_Rsrl_FlameYellow", (1.0, 0.72, 0.25), 0.40, 0.0, 4.0),
    "bottle_teal": ("M_Rsrl_BottleTeal", (0.02, 0.13, 0.10), 0.15, 0.0, 0.7),
    "bottle_amber": ("M_Rsrl_BottleAmber", (0.30, 0.12, 0.02), 0.15, 0.0, 0.7),
    "bottle_clear": ("M_Rsrl_BottleClear", (0.55, 0.54, 0.50), 0.20, 0.0, 0.4),
}

# a traced point is a buildable surface only if its actor label names ground and nothing else.
# rsrl_ names this run's own platforms (claimed through Clearance, so they also fail is_clear).
GROUND_WORDS = ("deck", "paving", "pave", "sand", "lawn", "court", "plinth", "pad", "lot", "ground",
                "landscape", "terrain", "walk", "plaza", "floor", "slab", "boardwalk", "stone",
                "marble", "inlay")
BLOCK_WORDS = ("water", "pool", "roof", "podium", "glass", "umb", "cabana", "canopy", "pergola",
               "wall", "rail", "sign", "house", "gar_slab", "rt_deck", "htl_", "villa_body",
               "villa_core", "bc_house", "sofa", "chair", "lounger", "daybed", "table", "bench",
               "fire", "fountain", "lamp", "stool", "dj_", "curtain", "cushion", "pillow", "towel",
               "palm", "frond", "tree", "leaf", "shrub", "hedge", "bush", "flower", "topiary",
               "bar_counter", "bar_top", "bar_back", "counter", "rsrl")


def log(msg):
    L.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    CNT[key] = CNT.get(key, 0) + n


def tf(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=1.0, sz=1.0):
    return unreal.Transform(unreal.Vector(float(x), float(y), float(z)),
                            unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)),
                            unreal.Vector(float(sx), float(sy), float(sz)))


def loc_xy(x, y, yaw, lx, ly):
    r = math.radians(yaw)
    return x + math.cos(r) * lx - math.sin(r) * ly, y + math.sin(r) * lx + math.cos(r) * ly


# ------------------------------------------------------------------ instancing
_sds = [None]


def ism_actor(label, sm, mat_list, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent)."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(label if label.startswith(P) else P + label)   # first: a failure below is still cleaned up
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
    for i, m_ in enumerate(mat_list or []):
        if m_ is not None:
            comp.set_material(i, m_)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            base = _m.get_base_material()
            if base is not None:
                mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


class Batch:
    """Queues instances by (material key, mesh, shadow) in world space and flushes to ISM actors."""

    def __init__(self):
        self.q = {}

    def add(self, mk, mesh, t, shadow=True):
        e = self.q.setdefault((mk, mesh, shadow), [])
        e.append(t)

    def snapshot(self):
        return {k: len(v) for k, v in self.q.items()}

    def rollback(self, snap):
        for k in list(self.q):
            if k not in snap:
                del self.q[k]
            else:
                del self.q[k][snap[k]:]

    def box(self, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        """A box centred at (x, y, z), sizes in cm, never a zero-size piece."""
        if min(sx, sy, sz) < 0.5:
            return
        self.add(mk, CUBE, tf(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0), shadow)

    def cyl(self, mk, x, y, z0, z1, r, shadow=True):
        h = abs(z1 - z0)
        if h < 0.5 or r < 0.3:
            return
        self.add(mk, CYL, tf(x, y, (z0 + z1) / 2.0, 0.0, 0.0, 0.0, r / 50.0, r / 50.0, h / 100.0), shadow)

    def sph(self, mk, x, y, z, rx, ry, rz, yaw=0.0, shadow=False):
        if min(rx, ry, rz) < 0.3:
            return
        self.add(mk, SPHERE, tf(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0), shadow)

    def cone(self, mk, x, y, z, r, h, yaw=0.0, shadow=True):
        if h < 0.5 or r < 0.3:
            return
        self.add(mk, CONE, tf(x, y, z, yaw, 0.0, 0.0, r / 50.0, r / 50.0, h / 100.0), shadow)

    def mesh(self, path, x, y, z, yaw=0.0, s=1.0, sy=None, sz=None, shadow=True):
        """An existing mesh with its own materials (mk None): palms and shrubs."""
        self.add(None, path, tf(x, y, z, yaw, 0.0, 0.0, s, s if sy is None else sy,
                                s if sz is None else sz), shadow)

    def flush(self):
        n = 0
        for (mk, mesh, shadow) in sorted(self.q, key=lambda k: (str(k[0]), k[1], k[2])):
            ts = self.q[(mk, mesh, shadow)]
            if not ts:
                continue
            short = mesh.split("/")[-1].replace("SM_", "")
            label = f"{mk or 'own'}_{short}" + ("" if shadow else "_ns")
            ism_actor(P + label, mesh, [M[mk]] if mk else [], ts, shadow)
            n += len(ts)
        k = len([1 for v in self.q.values() if v])
        self.q = {}
        return k, n


B = Batch()


# ------------------------------------------------------------------ materials
def make_mat(name, rgb, rough, metal, emit):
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
        log(f"  note: material {name}: used_with_instanced_static_meshes not set ({e})")
    col = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    col.set_editor_property("constant", unreal.LinearColor(float(rgb[0]), float(rgb[1]), float(rgb[2]), 1.0))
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
    """Reuse first, make the rest in GAME. Runs before anything is destroyed: a missing reused
    asset stops the run with the previous build intact (RULES checklist item 8)."""
    for key, path in REUSE.items():
        if not unreal.EditorAssetLibrary.does_asset_exist(path):
            raise RuntimeError(f"missing existing material (should be on main): {path}")
        mat = unreal.load_asset(path)
        if mat is None:
            raise RuntimeError(f"existing material would not load: {path}")
        M[key] = mat
    for key, (name, rgb, rough, metal, emit) in NEW_MATS.items():
        M[key] = make_mat(name, rgb, rough, metal, emit)
    for path, what in ((PALM, "palm mesh"), (SHRUB, "shrub mesh"), (CONE, "engine cone")):
        if unreal.load_asset(path) is None:
            raise RuntimeError(f"missing {what} (should be on main): {path}")
    log(f"materials: {len(REUSE)} reused from main, {len(NEW_MATS)} made in {GAME}")


# ------------------------------------------------------------------ local frame
class Frame:
    """A place frame: lx forward (the way the place faces), ly left, lz up from the deck top (oz)."""

    def __init__(self, cx, cy, oz, yaw):
        self.cx, self.cy, self.oz, self.yaw = float(cx), float(cy), float(oz), float(yaw)

    def at(self, lx, ly):
        return loc_xy(self.cx, self.cy, self.yaw, lx, ly)

    def at3(self, lx, ly, lz):
        x, y = self.at(lx, ly)
        return x, y, self.oz + lz

    def sub(self, lx, ly, dyaw=0.0, dz=0.0):
        x, y = self.at(lx, ly)
        return Frame(x, y, self.oz + dz, self.yaw + dyaw)

    def box(self, mk, lx, ly, z0, sx, sy, sz, dyaw=0.0, shadow=True, pitch=0.0, roll=0.0):
        """A box from local z0 up sz, centred at (lx, ly), sx along the frame's forward, sy across."""
        if min(sx, sy, sz) < 0.5:
            return
        x, y = self.at(lx, ly)
        B.box(mk, x, y, self.oz + z0 + sz / 2.0, sx, sy, sz, yaw=self.yaw + dyaw,
              pitch=pitch, roll=roll, shadow=shadow)

    def cyl(self, mk, lx, ly, z0, z1, r, shadow=True):
        x, y = self.at(lx, ly)
        B.cyl(mk, x, y, self.oz + z0, self.oz + z1, r, shadow)

    def sph(self, mk, lx, ly, zc, rx, ry, rz, dyaw=0.0, shadow=False):
        x, y = self.at(lx, ly)
        B.sph(mk, x, y, self.oz + zc, rx, ry, rz, yaw=self.yaw + dyaw, shadow=shadow)

    def cone(self, mk, lx, ly, zc, r, h, dyaw=0.0, shadow=True):
        x, y = self.at(lx, ly)
        B.cone(mk, x, y, self.oz + zc, r, h, yaw=self.yaw + dyaw, shadow=shadow)

    def palm(self, lx, ly, yaw_deg, s=0.9, z0=44.0):
        x, y = self.at(lx, ly)
        B.mesh(PALM, x, y, self.oz + z0, yaw=yaw_deg, s=s)
        bump("palms")

    def shrub(self, lx, ly, yaw_deg, s=1.3, z0=44.0):
        x, y = self.at(lx, ly)
        B.mesh(SHRUB, x, y, self.oz + z0, yaw=yaw_deg, s=s)
        bump("shrubs")

    def text(self, label, txt, lx, ly, lz, size, dyaw=0.0):
        x, y = self.at(lx, ly)
        TEXTS.append((label, txt, x, y, self.oz + lz, self.yaw + dyaw, size))

    def light(self, label, lx, ly, lz, cd, radius, color=WARM):
        x, y = self.at(lx, ly)
        LIGHTS.append((label, x, y, self.oz + lz, cd, radius, color))


# ------------------------------------------------------------------ festoon wires (world space)
def festoon(p0, p1, sag=60.0, step=260.0):
    """A sagging wire with warm bulbs between two world points (hangs above head height)."""
    ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t,
                    p0[2] + (p1[2] - p0[2]) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        hl = math.hypot(c[0] - a[0], c[1] - a[1])
        if hl < 0.5:
            continue
        B.box("black", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, c[2] - a[2]), 1.2, 1.2, math.degrees(math.atan2(c[1] - a[1], c[0] - a[0])),
              -math.degrees(math.atan2(c[2] - a[2], hl)), 0.0, False)
    for p in pts[1:-1]:
        B.cyl("black", p[0], p[1], p[2] - 8.0, p[2] - 3.0, 1.5, False)
        B.sph("bulb", p[0], p[1], p[2] - 9.0, 4.0, 4.0, 5.5)
    bump("festoon spans")


# ------------------------------------------------------------------ shared pieces (all in a Frame)
def planter(f, lx, ly, dyaw, kind):
    """A stone planter 180 long (v) x 64 deep (u) x 44 high, soil on top; kind 'palm' or 'shrub'."""
    pf = f.sub(lx, ly, dyaw)
    pf.box("planter", 0.0, 0.0, 0.0, 64.0, 180.0, 40.0)
    pf.box("soil", 0.0, 0.0, 40.0, 52.0, 168.0, 4.0, shadow=False)
    if kind == "palm":
        pf.palm(0.0, 0.0, yaw_deg=pf.yaw + 35.0, s=0.9, z0=44.0)
    else:
        for v, yd in ((-55.0, 20.0), (0.0, 140.0), (55.0, 260.0)):
            pf.shrub(0.0, v, yaw_deg=pf.yaw + yd, s=1.25, z0=44.0)
    bump("planters")


def lantern(f, lx, ly):
    f.cyl("black", lx, ly, 0.0, 6.0, 14.0)
    f.cyl("black", lx, ly, 6.0, 170.0, 3.0)
    f.sph("bulb", lx, ly, 178.0, 11.0, 11.0, 12.0)
    f.cone("black", lx, ly, 194.0, 16.0, 13.0)
    bump("lanterns")


def uplight(f, lx, ly):
    """A small ground uplight: dark housing and a warm emissive lens (the glow reads at night)."""
    f.cyl("black", lx, ly, 0.0, 10.0, 9.0)
    f.box("led_warm", lx, ly, 10.0, 12.0, 12.0, 3.0, shadow=False)
    bump("uplights")


def side_table(f, lx, ly, bottle=True):
    f.cyl("black", lx, ly, 0.0, 4.0, 20.0)
    f.cyl("black", lx, ly, 4.0, 54.0, 3.0)
    f.cyl("stone_white", lx, ly, 54.0, 58.0, 30.0)
    bump("side tables")
    if bottle:
        f.cyl("bottle_teal", lx + 8.0, ly - 6.0, 58.0, 82.0, 3.5, shadow=False)
        bump("bottles")


def umbrella(f, lx, ly, mk):
    """A parasol: weighted base, white pole, a cone canopy and a finial ball."""
    f.cyl("grey_base", lx, ly, 0.0, 9.0, 26.0)
    f.cyl("white_paint", lx, ly, 9.0, 245.0, 2.5)
    f.cone(mk, lx, ly, 257.0, 145.0, 55.0)
    f.sph("white_paint", lx, ly, 288.0, 5.0, 5.0, 5.0)
    bump("umbrellas")


def lounger(f, lx, ly, dyaw, cushion="cushion_white"):
    """A pool lounger 176 long: dark frame, cushion pad, a stepped reclined back, a towel."""
    lf = f.sub(lx, ly, dyaw)
    for u in (-68.0, 68.0):
        for v in (-24.0, 24.0):
            lf.box("black", u, v, 0.0, 6.0, 6.0, 30.0)
    lf.box("dark_panel", 0.0, 0.0, 30.0, 176.0, 64.0, 8.0)
    lf.box(cushion, 0.0, 0.0, 38.0, 168.0, 58.0, 10.0)
    lf.box(cushion, -82.0, 0.0, 38.0, 14.0, 58.0, 40.0)     # stepped back, lower step
    lf.box(cushion, -90.0, 0.0, 78.0, 14.0, 58.0, 34.0)     # stepped back, upper step
    lf.box("fabric_sand", 30.0, 0.0, 48.0, 100.0, 40.0, 3.0, shadow=False)
    bump("loungers")


def daybed(f, lx, ly, dyaw, cushion="cushion_white", pillow="fabric_coral"):
    """A daybed 210 x 170: slatted base, mattress, headboard and pillow at the back (-u)."""
    df = f.sub(lx, ly, dyaw)
    for u in (-80.0, 80.0):
        for v in (-70.0, 70.0):
            df.box("black", u, v, 0.0, 8.0, 8.0, 14.0)
    df.box("grey_base", 0.0, 0.0, 14.0, 210.0, 170.0, 20.0)
    for k in range(5):
        df.box("white_paint", -84.0 + k * 42.0, 0.0, 34.0, 14.0, 160.0, 4.0)
    df.box(cushion, 0.0, 0.0, 38.0, 196.0, 156.0, 14.0)
    df.box("grey_base", -102.0, 0.0, 34.0, 10.0, 170.0, 74.0)      # headboard on the base top
    df.box(pillow, -72.0, 0.0, 52.0, 40.0, 110.0, 12.0)
    df.box("fabric_sand", 40.0, 0.0, 52.0, 90.0, 100.0, 3.0, shadow=False)
    bump("daybeds")


def cabana(f, lx, ly, dyaw, roof_mk, curtain_mk, cushion_mk, pillow_mk):
    """A 266 x 316 cabana: four posts, beams, a canvas roof with valances, back and side
    curtains (the front stays open), a hanging lantern and a daybed inside."""
    cf = f.sub(lx, ly, dyaw)
    for u in (-105.0, 105.0):
        for v in (-125.0, 125.0):
            cf.cyl("white_paint", u, v, 0.0, 255.0, 5.0)
    for u in (-105.0, 105.0):                                    # beams along v, over the posts
        cf.box("white_paint", u, 0.0, 255.0, 12.0, 262.0, 12.0)
    for v in (-125.0, 125.0):                                    # side beams butting the cross beams
        cf.box("white_paint", 0.0, v, 255.0, 198.0, 12.0, 10.0)
    cf.box(roof_mk, 0.0, 0.0, 267.0, 266.0, 316.0, 8.0)
    cf.box(roof_mk, 128.0, 0.0, 240.0, 4.0, 300.0, 27.0)         # front valance under the roof edge
    for v in (-152.0, 152.0):
        cf.box(roof_mk, 0.0, v, 240.0, 240.0, 4.0, 27.0)
    cf.box(curtain_mk, -118.0, 0.0, 20.0, 3.0, 240.0, 247.0)     # drawn at the back, hem to roof underside
    for v in (-142.0, 142.0):                                    # side curtains, front part open
        cf.box(curtain_mk, -45.0, v, 20.0, 150.0, 3.0, 247.0)
    cf.box("black", 105.0, 0.0, 232.0, 4.0, 4.0, 23.0, shadow=False)   # lantern wire from the front beam
    cf.sph("bulb", 105.0, 0.0, 222.0, 9.0, 9.0, 11.0)
    daybed(cf, 10.0, 0.0, 0.0, cushion=cushion_mk, pillow=pillow_mk)
    bump("cabanas")


def sofa(f, lx, ly, dyaw, fabric="fabric_aqua"):
    """A 220 cm sofa facing +u of its turn: legs, base, seat and back cushions, arms, pillows."""
    sf = f.sub(lx, ly, dyaw)
    for u in (-32.0, 32.0):
        for v in (-85.0, 85.0):
            sf.box("black", u, v, 0.0, 6.0, 6.0, 14.0)
    sf.box(fabric, -6.0, 0.0, 14.0, 84.0, 220.0, 30.0)
    for v in (-50.0, 50.0):
        sf.box("cushion_white", 10.0, v, 44.0, 68.0, 84.0, 12.0)
        sf.box("cushion_white", -22.0, v, 56.0, 14.0, 84.0, 36.0)
    sf.box(fabric, -36.0, 0.0, 44.0, 16.0, 220.0, 52.0)          # back panel on the base top
    for v in (-102.0, 102.0):
        sf.box(fabric, -6.0, v, 44.0, 84.0, 14.0, 24.0)          # arms on the base top
    sf.box("fabric_coral", 2.0, 62.0, 56.0, 28.0, 34.0, 12.0, dyaw=18.0, shadow=False)
    sf.box("fabric_navy", 2.0, -62.0, 56.0, 28.0, 34.0, 12.0, dyaw=-14.0, shadow=False)
    bump("sofas")


def armchair(f, lx, ly, dyaw):
    """A 105 cm armchair facing +u of its turn, in cushion white over an aqua base."""
    af = f.sub(lx, ly, dyaw)
    for u in (-28.0, 28.0):
        for v in (-38.0, 38.0):
            af.box("black", u, v, 0.0, 6.0, 6.0, 14.0)
    af.box("fabric_aqua", -4.0, 0.0, 14.0, 80.0, 100.0, 28.0)
    af.box("cushion_white", 8.0, 0.0, 42.0, 62.0, 76.0, 12.0)
    af.box("fabric_aqua", -34.0, 0.0, 42.0, 16.0, 100.0, 50.0)
    af.box("cushion_white", -20.0, 0.0, 54.0, 14.0, 76.0, 34.0)
    for v in (-44.0, 44.0):
        af.box("fabric_aqua", -4.0, v, 42.0, 76.0, 12.0, 22.0)
    af.box("fabric_coral", 2.0, 0.0, 54.0, 28.0, 30.0, 12.0, dyaw=12.0, shadow=False)
    bump("armchairs")


def chair(f, lx, ly, dyaw):
    """A simple cafe chair facing +u: seat, back and four legs."""
    cf = f.sub(lx, ly, dyaw)
    cf.box("dark_panel", 0.0, 0.0, 44.0, 42.0, 42.0, 4.0)
    cf.box("dark_panel", -20.0, 0.0, 48.0, 4.0, 40.0, 38.0)
    for u in (-18.0, 18.0):
        for v in (-18.0, 18.0):
            cf.box("black", u, v, 0.0, 3.0, 3.0, 44.0)
    bump("cafe chairs")


def cafe_set(f, lx, ly, umbrella_mk=None):
    """A round cafe table with two chairs facing it; optionally an umbrella on the table."""
    f.cyl("black", lx, ly, 0.0, 3.0, 24.0)
    f.cyl("black", lx, ly, 3.0, 72.0, 3.0)
    f.cyl("table_top", lx, ly, 72.0, 76.0, 38.0)
    chair(f, lx + 62.0, ly, 180.0)
    chair(f, lx - 62.0, ly, 0.0)
    bump("cafe tables")
    if umbrella_mk:
        f.cyl("black", lx, ly, 76.0, 250.0, 2.5)
        f.cone(umbrella_mk, lx, ly, 262.0, 140.0, 50.0)
        f.sph("black", lx, ly, 290.0, 4.0, 4.0, 4.0)
        bump("umbrellas")


def bench(f, lx, ly, dyaw):
    """A backless stone bench 180 long: two feet and four slats, no brown wood anywhere."""
    bf = f.sub(lx, ly, dyaw)
    for v in (-70.0, 70.0):
        bf.box("stone", 0.0, v, 0.0, 44.0, 20.0, 38.0)
    for k in range(4):
        bf.box("stone_white", 0.0, -33.0 + k * 22.0, 38.0, 44.0, 14.0, 6.0)
    bump("benches")


def bar_counter(f, lx, length):
    """A bar counter along ly at lx, front facing +lx: recessed plinth, fluted front, stone
    top, LED strip under the lip and a brass foot rail. Stools are the caller's."""
    f.box("black", lx - 6.0, 0.0, 0.0, 60.0, length - 10.0, 10.0)
    f.box("dark_panel", lx, 0.0, 10.0, 74.0, length, 92.0)
    f.box("stone_white", lx, 0.0, 102.0, 104.0, length + 28.0, 7.0)
    ly = -length / 2.0 + 20.0
    while ly <= length / 2.0 - 20.0:
        f.box("black", lx + 40.0, ly, 16.0, 6.0, 9.0, 76.0)
        ly += 22.0
    f.box("led_warm", lx + 44.0, 0.0, 94.0, 4.0, length - 16.0, 4.0, shadow=False)
    f.box("brass", lx + 58.0, 0.0, 26.0, 5.0, length - 40.0, 5.0, shadow=False)
    for by in (-length / 2.0 + 60.0, 0.0, length / 2.0 - 60.0):
        f.box("brass", lx + 48.0, by, 26.0, 24.0, 5.0, 5.0, shadow=False)
    bump("bar counters")


def stool(f, lx, ly, seat_mk="fabric_sand", base_z=0.0, seat_z=68.0):
    """A bar stool: foot disc, stem and a round seat disc (base_z/seat_z for stools in water)."""
    f.cyl("steel", lx, ly, base_z, base_z + 4.0, 13.0 if base_z else 16.0)
    f.cyl("steel", lx, ly, base_z + 4.0, seat_z, 4.0)
    f.cyl(seat_mk, lx, ly, seat_z, seat_z + 8.0, 22.0)
    bump("stools")


def back_bar(f, lx, length):
    """A back-bar behind a counter: cabinet, top, back panel, two bottle shelves with lit
    bottles, an LED strip and a brass top trim. The bartender aisle is in front of it (+lx)."""
    f.box("dark_panel", lx, 0.0, 0.0, 58.0, length, 96.0)
    f.box("stone_white", lx, 0.0, 96.0, 78.0, length + 16.0, 7.0)
    f.box("dark_panel", lx - 33.0, 0.0, 0.0, 8.0, length, 232.0)
    f.box("brass", lx - 33.0, 0.0, 232.0, 10.0, length, 6.0, shadow=False)
    f.box("led_warm", lx + 2.0, 0.0, 186.0, 3.0, length - 90.0, 4.0, shadow=False)   # under the top shelf
    bottle_mks = ("bottle_teal", "bottle_amber", "bottle_clear")
    for zi, shelf_z in enumerate((135.0, 190.0)):
        f.box("steel", lx - 16.0, 0.0, shelf_z, 34.0, length - 70.0, 3.0, shadow=False)
        ly = -length / 2.0 + 55.0
        k = zi
        while ly <= length / 2.0 - 55.0:
            f.cyl(bottle_mks[k % 3], lx - 14.0, ly, shelf_z + 3.0, shelf_z + 26.0, 3.4, shadow=False)
            bump("bottles")
            ly += 55.0
            k += 1
    ly = -length / 2.0 + 60.0
    k = 0
    while ly <= length / 2.0 - 60.0:                    # a third row standing on the cabinet top
        f.cyl(bottle_mks[k % 3], lx + 12.0, ly, 103.0, 126.0, 3.4, shadow=False)
        bump("bottles")
        ly += 60.0
        k += 1


def tiki_torch(f, lx, ly):
    f.cyl("coal", lx, ly, 0.0, 185.0, 3.5)
    f.cyl("black", lx, ly, 185.0, 200.0, 9.0)
    f.cone("flame_o", lx, ly, 215.0, 8.0, 30.0, shadow=False)
    f.cone("flame_y", lx + 6.0, ly - 4.0, 211.0, 5.0, 22.0, shadow=False)
    bump("tiki torches")


def sign_corner(f, name, lx, ly, size=28.0, z_panel=205.0):
    """A lit name sign on two posts at a deck corner, blade facing +lx, text on both faces
    just in front of the blade (never inside it)."""
    plen = min(760.0, max(330.0, len(name) * size * 0.72 + 90.0))
    for sgn in (-1.0, 1.0):
        f.box("black", lx - 6.0, ly + sgn * (plen / 2.0 - 20.0), 0.0, 10.0, 10.0, z_panel)
    f.box("dark_panel", lx, ly, z_panel - 42.0, 8.0, plen, 84.0)
    f.box("led_warm", lx + 5.0, ly, z_panel - 46.0, 2.0, plen - 24.0, 4.0, shadow=False)
    f.text("sign_" + name[:12].replace(" ", "_").lower(), name, lx + 8.0, ly, z_panel, size)
    f.text("sign_" + name[:12].replace(" ", "_").lower() + "_b", name, lx - 13.0, ly, z_panel, size, dyaw=180.0)


# ------------------------------------------------------------------ the places (deck top is local z 0)
def build_poolbar(f):
    """Salt Aria: a lagoon pool bar - back-bar, counter with stools, shade sails, a sofa lounge."""
    back_bar(f, -460.0, 620.0)
    bar_counter(f, -220.0, 620.0)
    for sy in (-240.0, -120.0, 0.0, 120.0, 240.0):
        stool(f, -140.0, sy, seat_mk="fabric_sand")
    # shade sails over the bar and the lounge: tall posts at the front, lower at the back
    for lx, h in ((-520.0, 304.0), (60.0, 344.0)):
        for ly in (-360.0, 360.0):
            f.cyl("white_paint", lx, ly, 0.0, h, 6.0)
    sail = f.sub(-230.0, 0.0, 0.0, 4.0)          # sail pitched down toward the back posts
    sail.box("fabric_sand", 0.0, 0.0, 318.0, 600.0, 740.0, 4.0, pitch=3.8, shadow=False)
    for lx, h in ((260.0, 296.0), (620.0, 333.0)):
        for ly in (-330.0, 330.0):
            f.cyl("white_paint", lx, ly, 0.0, h, 6.0)
    sail2 = f.sub(440.0, 0.0, 0.0, 5.0)
    sail2.box("fabric_aqua", 0.0, 0.0, 308.0, 380.0, 680.0, 4.0, pitch=5.4, shadow=False)
    festoon(f.at3(60.0, -360.0, 292.0), f.at3(60.0, 360.0, 292.0), sag=55.0)
    sofa(f, 430.0, -150.0, 0.0)
    armchair(f, 430.0, 170.0, -90.0)
    side_table(f, 430.0, 0.0)
    cafe_set(f, 250.0, 220.0, umbrella_mk="fabric_sand")
    planter(f, -580.0, -380.0, 0.0, "palm")
    planter(f, -580.0, 380.0, 0.0, "shrub")
    planter(f, 560.0, -405.0, 0.0, "shrub")
    planter(f, 560.0, 405.0, 0.0, "palm")
    lantern(f, 660.0, 0.0)
    sign_corner(f, "SALT ARIA", 660.0, -260.0, size=28.0)
    f.light("light_saltaria_bar", -340.0, 0.0, 250.0, 60.0, 1500.0)
    f.light("light_saltaria_lounge", 430.0, 0.0, 240.0, 45.0, 1300.0)


def build_floats(f):
    """Drift Floats: a wading pool with open water and four floating loungers, deck seating."""
    # the pool: floor, four walls, open water, coping ring (never a slab over the water)
    f.box("pool_floor", 60.0, 0.0, 0.0, 560.0, 620.0, 8.0)
    f.box("stone", -230.0, 0.0, 0.0, 20.0, 620.0, 62.0)
    f.box("stone", 350.0, 0.0, 0.0, 20.0, 620.0, 62.0)
    for ly in (-320.0, 320.0):
        f.box("stone", 60.0, ly, 0.0, 560.0, 20.0, 62.0)
    f.box("water", 60.0, 0.0, 8.0, 560.0, 620.0, 46.0, shadow=False)
    f.box("stone_white", -230.0, 0.0, 62.0, 60.0, 680.0, 7.0)
    f.box("stone_white", 350.0, 0.0, 62.0, 60.0, 680.0, 7.0)
    for ly in (-320.0, 320.0):
        f.box("stone_white", 60.0, ly, 62.0, 520.0, 60.0, 7.0)
    f.box("stone", 390.0, -180.0, 0.0, 60.0, 170.0, 20.0)         # entry steps up the front wall
    f.box("stone", 450.0, -180.0, 0.0, 60.0, 170.0, 42.0)
    # four floating loungers: bright inflatable pads riding on the water with cushions
    floats = (("float_coral", -80.0, -150.0), ("float_aqua", -80.0, 150.0),
              ("float_lemon", 200.0, -150.0), ("float_coral", 200.0, 150.0))
    for mk, lx, ly in floats:
        f.sph(mk, lx, ly, 56.0, 115.0, 62.0, 13.0)
        f.box("cushion_white", lx, ly, 62.0, 150.0, 78.0, 9.0, shadow=False)
        f.box("fabric_coral", lx - 55.0, ly, 71.0, 30.0, 60.0, 10.0, shadow=False)
        f.cyl("white_paint", lx + 60.0, ly + 20.0, 62.0, 72.0, 5.0, shadow=False)
        bump("floating loungers")
    lounger(f, -330.0, -260.0, 90.0)
    lounger(f, -330.0, 260.0, 90.0, cushion="fabric_aqua")
    umbrella(f, -330.0, 0.0, "fabric_sand")
    side_table(f, -330.0, -140.0)
    side_table(f, -330.0, 140.0)
    planter(f, 480.0, -360.0, 0.0, "palm")
    planter(f, 480.0, 360.0, 0.0, "shrub")
    lantern(f, -480.0, -380.0)
    lantern(f, -480.0, 380.0)
    sign_corner(f, "DRIFT FLOATS", -500.0, -220.0, size=26.0)
    f.light("light_drift_pool", 60.0, 0.0, 190.0, 40.0, 1200.0, color=(190, 225, 255))
    f.light("light_drift_deck", -330.0, 0.0, 230.0, 40.0, 1200.0)


def build_cabanarow(f):
    """Frond Row: three curtained cabanas in a row with festoon lights over their fronts."""
    cabana(f, 0.0, -350.0, 0.0, "fabric_sand", "fabric_aqua", "cushion_white", "fabric_coral")
    cabana(f, 0.0, 0.0, 0.0, "fabric_aqua", "fabric_sand", "fabric_navy", "cushion_white")
    cabana(f, 0.0, 350.0, 0.0, "fabric_sand", "fabric_aqua", "cushion_white", "fabric_coral")
    for ly in (-175.0, 175.0):                                   # festoon posts between the cabanas
        f.cyl("black", 300.0, ly, 0.0, 300.0, 4.0)
        f.cyl("black", 300.0, ly, 0.0, 5.0, 12.0)
    festoon(f.at3(300.0, -525.0, 294.0), f.at3(300.0, 525.0, 294.0), sag=50.0)
    for lx in (-260.0, 260.0):
        for ly in (-525.0, 525.0):
            f.cyl("black", lx, ly, 0.0, 300.0, 4.0)
            f.cyl("black", lx, ly, 0.0, 5.0, 12.0)
    festoon(f.at3(-260.0, -525.0, 294.0), f.at3(260.0, -525.0, 294.0), sag=40.0)
    festoon(f.at3(-260.0, 525.0, 294.0), f.at3(260.0, 525.0, 294.0), sag=40.0)
    side_table(f, 300.0, -350.0)
    side_table(f, 300.0, 350.0)
    planter(f, -420.0, -480.0, 0.0, "palm")
    planter(f, -420.0, 480.0, 0.0, "shrub")
    planter(f, 420.0, -480.0, 0.0, "shrub")
    planter(f, 420.0, 480.0, 0.0, "palm")
    lantern(f, -480.0, 0.0)
    sign_corner(f, "FROND ROW", -480.0, -260.0, size=28.0)
    f.light("light_frondrow_mid", 0.0, 0.0, 250.0, 55.0, 1500.0)
    f.light("light_frondrow_front", 300.0, 0.0, 230.0, 35.0, 1200.0)


def build_torchwalk(f):
    """Torch Walk: a paved walk with tiki torches, a shrub hedge, benches and festoon poles."""
    f.box("stone_light", 0.0, 0.0, 0.5, 1150.0, 260.0, 5.5, shadow=False)   # the walk
    f.box("led_warm", 0.0, -140.0, 6.0, 1150.0, 3.0, 2.0, shadow=False)     # lit edge strips on the walk top
    f.box("led_warm", 0.0, 140.0, 6.0, 1150.0, 3.0, 2.0, shadow=False)
    for k, lx in enumerate((-450.0, -270.0, -90.0, 90.0, 270.0, 450.0)):
        tiki_torch(f, lx, 195.0 if k % 2 == 0 else -195.0)
    for lx in (-380.0, 0.0, 380.0):
        planter(f, lx, -260.0, 90.0, "shrub")                              # hedge behind the walk
    bench(f, -180.0, 260.0, 90.0)
    bench(f, 180.0, 260.0, 90.0)
    cafe_set(f, 480.0, 260.0, umbrella_mk="fabric_sand")
    for ly in (-200.0, 200.0):                                             # festoon poles over the walk
        f.cyl("black", -560.0, ly, 0.0, 300.0, 4.0)
        f.cyl("black", -560.0, ly, 0.0, 5.0, 12.0)
        f.cyl("black", 560.0, ly, 0.0, 300.0, 4.0)
        f.cyl("black", 560.0, ly, 0.0, 5.0, 12.0)
    festoon(f.at3(-560.0, -200.0, 294.0), f.at3(560.0, -200.0, 294.0), sag=55.0)
    festoon(f.at3(-560.0, 200.0, 294.0), f.at3(560.0, 200.0, 294.0), sag=55.0)
    lantern(f, -600.0, 0.0)
    lantern(f, 600.0, 0.0)
    sign_corner(f, "TORCH WALK", -620.0, -180.0, size=28.0)
    f.light("light_torchwalk_west", -300.0, 0.0, 240.0, 50.0, 1400.0)
    f.light("light_torchwalk_east", 300.0, 0.0, 240.0, 50.0, 1400.0)


def build_volley(f):
    """Dune Court: a sand volleyball court with lines, a taped net, a ball and sideline seats."""
    f.box("sand", 0.0, 0.0, 0.5, 1900.0, 1000.0, 5.5, shadow=False)
    sf = f.sub(0.0, 0.0, 0.0, 6.0)                                         # everything on the sand stands on its top
    for lx, ly, sx, sy in ((-900.0, 0.0, 5.0, 920.0), (900.0, 0.0, 5.0, 920.0),
                           (0.0, -460.0, 1800.0, 5.0), (0.0, 460.0, 1800.0)):
        sf.box("net_white", lx, ly, 0.0, sx, sy, 1.5, shadow=False)        # boundary lines
    for ly in (-500.0, 500.0):                                             # net posts with caps
        sf.cyl("steel", 0.0, ly, 0.0, 260.0, 7.0)
        sf.sph("grey_base", 0.0, ly, 263.0, 9.0, 9.0, 7.0)
    sf.box("net_white", 0.0, 0.0, 226.0, 6.0, 990.0, 24.0, shadow=False)   # top tape
    sf.box("net_white", 0.0, 0.0, 150.0, 5.0, 990.0, 8.0, shadow=False)    # bottom tape
    sf.box("fabric_navy", 0.0, -497.0, 150.0, 8.0, 14.0, 108.0, shadow=False)  # side bands
    sf.box("fabric_navy", 0.0, 497.0, 150.0, 8.0, 14.0, 108.0, shadow=False)
    ly = -440.0
    while ly <= 440.0:                                                     # mesh cords between the tapes
        sf.box("net_white", 0.0, ly, 158.0, 2.0, 2.0, 68.0, shadow=False)
        ly += 40.0
        bump("net cords")
    sf.sph("cushion_white", 320.0, 200.0, 11.0, 11.0, 11.0, 11.0, shadow=False)  # the ball on the sand
    bump("volleyballs")
    bench(f, -350.0, -560.0, 0.0)
    bench(f, 350.0, -560.0, 0.0)
    umbrella(f, 0.0, -560.0, "fabric_coral")
    side_table(f, 120.0, -560.0, bottle=False)
    planter(sf, -830.0, -420.0, 0.0, "palm")
    planter(sf, 830.0, -420.0, 0.0, "palm")
    planter(sf, -830.0, 420.0, 0.0, "shrub")
    planter(sf, 830.0, 420.0, 0.0, "shrub")
    lantern(f, -990.0, 0.0)
    lantern(f, 990.0, 0.0)
    sign_corner(f, "DUNE COURT", -990.0, -330.0, size=28.0)
    sf.light("light_dunecourt", 0.0, 0.0, 300.0, 60.0, 1600.0)


def build_grove(f, hammock):
    """A palm grove: six uplit palms on soil mounds, shrubs on mulch beds, and a hammock
    (PALM GROVE) or a bench (COCO GROVE)."""
    for k in range(6):
        a = math.radians(k * 60.0 + 15.0)
        lx, ly = 340.0 * math.cos(a), 340.0 * math.sin(a)
        f.cyl("soil", lx, ly, 0.0, 12.0, 80.0, shadow=False)               # soil mound under each palm
        f.palm(lx, ly, yaw_deg=math.degrees(a) + 40.0, s=1.0, z0=12.0)
        uplight(f, lx + 55.0, ly)
    for k in range(6):
        a = math.radians(k * 60.0 + 45.0)
        sx, sy = 190.0 * math.cos(a), 190.0 * math.sin(a)
        f.cyl("soil", sx, sy, 0.0, 8.0, 45.0, shadow=False)                # mulch bed under each shrub
        f.shrub(sx, sy, yaw_deg=math.degrees(a), s=1.2, z0=8.0)
    if hammock:
        for lx in (-250.0, 250.0):                                         # hammock posts
            f.cyl("white_paint", lx, 0.0, 0.0, 260.0, 6.0)
            f.sph("white_paint", lx, 0.0, 263.0, 8.0, 8.0, 8.0)
        segs, sag, top = 6, 70.0, 232.0                                   # sagging fabric in segments
        for i in range(segs):
            t0, t1 = i / segs, (i + 1) / segs
            x0 = -250.0 + 500.0 * t0
            x1 = -250.0 + 500.0 * t1
            z0 = top - sag * 4.0 * t0 * (1.0 - t0)
            z1 = top - sag * 4.0 * t1 * (1.0 - t1)
            ln = math.hypot(x1 - x0, z1 - z0)
            f.box("fabric_sand", (x0 + x1) / 2.0, 0.0, (z0 + z1) / 2.0 - 1.5, ln + 4.0, 90.0, 3.0,
                  pitch=math.degrees(math.atan2(z1 - z0, x1 - x0)), shadow=False)
        bump("hammocks")
    else:
        bench(f, 0.0, 0.0, 0.0)
        side_table(f, 130.0, 0.0)
    cafe_set(f, -40.0, 400.0, umbrella_mk="fabric_aqua")
    lantern(f, 430.0, -430.0)
    lantern(f, -430.0, -430.0)
    sign_corner(f, "PALM GROVE" if hammock else "COCO GROVE", -470.0, -300.0, size=28.0)
    f.light("light_palmgrove" if hammock else "light_cocogrove", 0.0, 0.0, 260.0, 55.0, 1500.0)
    f.light("light_grove_cafe" if hammock else "light_coco_cafe", -40.0, 400.0, 230.0, 35.0, 1100.0)


# (name, builder, footprint w x d along the place frame, clear height, yaw mode)
PLACES = [
    ("salt_aria_poolbar", build_poolbar, 1400.0, 1000.0, 420.0, "centre"),
    ("drift_floats", build_floats, 1150.0, 950.0, 380.0, "centre"),
    ("frond_row", build_cabanarow, 1600.0, 1200.0, 400.0, "centre"),
    ("torch_walk", build_torchwalk, 1350.0, 800.0, 380.0, "centre"),
    ("dune_court", build_volley, 2100.0, 1300.0, 450.0, "centre"),
    ("palm_grove", lambda f: build_grove(f, True), 1100.0, 1100.0, 600.0, "centre"),
    ("coco_grove", lambda f: build_grove(f, False), 1100.0, 1100.0, 600.0, "centre"),
]


# ------------------------------------------------------------------ ground scan and spot search
def trace_point(x, y, ignore):
    """(z, actor label) of the first hit straight down at (x, y), past HLOD stand-ins; (None, '') on no hit."""
    for _ in range(8):
        r = unreal.SystemLibrary.line_trace_single(_world[0], unreal.Vector(x, y, 60000.0),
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
        if actor is not None and ("HLOD" in actor.get_actor_label()
                                  or "HLOD" in actor.get_class().get_name()):
            ignore.append(actor)
            continue
        if actor is not None and actor.get_class().get_name().startswith("Landscape"):
            return t[5].z, "landscape"
        return t[5].z, (actor.get_actor_label() if actor is not None else "")
    return None, ""


_world = [None]


def is_dry(label):
    """True when a traced hit names a surface a place may stand on (never water, a roof, or furniture)."""
    if label == "landscape":
        return True
    low = label.lower()
    if any(w in low for w in BLOCK_WORDS):
        return False
    return any(w in low for w in GROUND_WORDS)


def block_centre(block):
    x0, x1, y0, y1 = OP.block(block)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


def front_yaw(block):
    """The cardinal yaw facing the district centre (r3_resort's convention), degrees."""
    cx, cy = block_centre(block)
    tx, ty = DP.DISTRICTS["resort"]["centre"]
    dx, dy = tx - cx, ty - cy
    if abs(dx) >= abs(dy):
        return 0.0 if dx > 0 else 180.0
    return 90.0 if dy > 0 else -90.0


def aabb_half(w, d, yaw):
    """Axis-aligned half extents of a w x d rectangle turned by a cardinal yaw."""
    if int(round(yaw)) % 180 == 90:
        return d / 2.0, w / 2.0
    return w / 2.0, d / 2.0


def offs_list():
    return [i * GRID for i in range(-12, 13)]


def scan_blocks(blocks, ignore):
    """Trace the GRID over every block's buildable square once: {block: {(ix, iy): (z, dry)}} in
    block-centre offsets, plus each block's lowest dry z."""
    cache, min_dry = {}, {}
    offs = offs_list()
    for block in blocks:
        cx, cy = block_centre(block)
        pts, zs = {}, []
        for ix in offs:
            for iy in offs:
                z, label = trace_point(cx + ix, cy + iy, list(ignore))
                dry = z is not None and is_dry(label)
                pts[(ix, iy)] = (z, dry)
                if dry:
                    zs.append(z)
        cache[block] = pts
        min_dry[block] = min(zs) if zs else None
        log(f"scan {block}: {len(zs)} of {len(pts)} grid points on dry buildable ground"
            + (f", lowest dry z {min(zs):.0f}" if zs else ", no dry ground"))
    return cache, min_dry


def find_spot(clear, cache, block_order, w, d, h, yaw_mode):
    """The first (block, cx, cy, yaw, mn, mx, aabb) where the plinth is dry, level and clear,
    or (None, tally) with the reasons nothing fitted."""
    tally = {}
    ew, ed = w + 2 * RIM, d + 2 * RIM
    for block in block_order:
        yaw = front_yaw(block)
        ahw, ahd = aabb_half(ew, ed, yaw)
        lim_x, lim_y = INNER_HALF - 100.0 - ahw, INNER_HALF - 100.0 - ahd
        if lim_x < 0 or lim_y < 0:
            tally["footprint too big for the buildable square"] = tally.get("footprint too big for the buildable square", 0) + 1
            continue
        cxb, cyb = block_centre(block)
        pts = cache[block]
        centres = [(ix, iy) for ix in offs_list() if abs(ix) <= lim_x for iy in offs_list() if abs(iy) <= lim_y]
        centres.sort(key=lambda p: (p[0] * p[0] + p[1] * p[1], p[0], p[1]))
        for ix, iy in centres:
            zs, bad = [], None
            for (jx, jy), (z, dry) in pts.items():
                if abs(jx - ix) <= ahw and abs(jy - iy) <= ahd:
                    if z is None:
                        bad = "no ground under the plinth"
                        break
                    if not dry:
                        bad = "water, roof or furniture under the plinth"
                        break
                    zs.append(z)
            if bad:
                tally[bad] = tally.get(bad, 0) + 1
                continue
            if len(zs) < 8:
                tally["too few ground samples"] = tally.get("too few ground samples", 0) + 1
                continue
            mn, mx = min(zs), max(zs)
            if mx - mn > MAX_RANGE:
                key = "ground varies over 60 cm"
                tally[key] = tally.get(key, 0) + 1
                continue
            x0, x1, y0, y1 = cxb + ix - ahw, cxb + ix + ahw, cyb + iy - ahd, cyb + iy + ahd
            why = clear.blocked_by(x0, x1, y0, y1, mn - 120.0, mx + 20.0 + h, margin=120.0)
            if why is not None:
                key = f"blocked by {why}"
                tally[key] = tally.get(key, 0) + 1
                continue
            # cross-check the scan against city_clear's own ground trace at the centre and inset
            # corners before trusting the spot (stand on clear.ground, never on a guessed height)
            agree = True
            for dx, dy in ((0.0, 0.0), (ahw - 200.0, ahd - 200.0), (-(ahw - 200.0), ahd - 200.0),
                           (ahw - 200.0, -(ahd - 200.0)), (-(ahw - 200.0), -(ahd - 200.0))):
                gz = clear.ground(cxb + ix + dx, cyb + iy + dy)
                if gz is None or gz < mn - 80.0 or gz > mx + 80.0:
                    agree = False
                    break
            if not agree:
                key = "city_clear ground disagrees with the scan"
                tally[key] = tally.get(key, 0) + 1
                continue
            return ({"block": block, "cx": cxb + ix, "cy": cyb + iy, "yaw": yaw, "mn": mn, "mx": mx,
                     "aabb": (x0, x1, y0, y1)}), tally
    return None, tally


# ------------------------------------------------------------------ platforms
def platform(cx, cy, yaw, w, d, mn, mx):
    """The place's own stone plinth and paved deck. Returns the deck-top z to build on."""
    B.box("stone", cx, cy, (mn - 100.0 + mx + 14.0) / 2.0, w + 2 * RIM, d + 2 * RIM,
          mx + 14.0 - (mn - 100.0), yaw)
    B.box("stone_light", cx, cy, mx + 17.0, w + 2 * RIM + 8.0, d + 2 * RIM + 8.0, 6.0, yaw)
    B.box("paver", cx, cy, mx + 24.5, w, d, 8.0, yaw)
    return mx + 28.5


def snapshot_all():
    return (B.snapshot(), len(TEXTS), len(LIGHTS), dict(CNT))


def rollback_all(snap):
    bs, nt, nl, cnt = snap
    B.rollback(bs)
    del TEXTS[nt:]
    del LIGHTS[nl:]
    CNT.clear()
    CNT.update(cnt)


# ------------------------------------------------------------------ signs and lights (spawned after the flush)
_used_text = set()
_used_light = set()


def uniq(seen, label):
    n, k = label, 2
    while n in seen:
        n = f"{label}_{k}"
        k += 1
    seen.add(n)
    return n


def spawn_texts():
    mat = unreal.load_asset(TEXT_MAT)
    if mat is None:
        log(f"  note: text material {TEXT_MAT} missing: signs use the default text material")
    for (label, txt, x, y, z, yaw, size) in TEXTS:
        a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                      unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
        c = a.text_render
        try:
            c.set_editor_property("text", txt)
        except Exception:  # noqa: BLE001
            c.set_text(txt)
        c.set_editor_property("world_size", float(size))
        c.set_editor_property("text_render_color", unreal.Color(r=255, g=226, b=180, a=255))
        try:
            c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
            c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
        except Exception as e:  # noqa: BLE001
            log(f"  text alignment not set for {label}: {e}")
        if mat is not None:
            try:
                c.set_editor_property("text_material", mat)
            except Exception as e:  # noqa: BLE001
                log(f"  text material not set for {label}: {e}")
        try:
            c.set_editor_property("cast_shadow", False)
        except Exception:  # noqa: BLE001
            pass
        a.set_actor_label(P + uniq(_used_text, label))
        a.set_folder_path(FOLDER + "/Signs")
        bump("signs")


def spawn_lights():
    for (label, x, y, z, cd, radius, color) in LIGHTS:
        a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
        c = a.point_light_component
        try:
            c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
        except Exception:  # noqa: BLE001
            pass
        c.set_editor_property("intensity", float(cd))
        c.set_editor_property("attenuation_radius", float(radius))
        c.set_editor_property("light_color", unreal.Color(r=color[0], g=color[1], b=color[2], a=255))
        c.set_editor_property("cast_shadows", False)
        a.set_actor_label(P + uniq(_used_light, label))
        a.set_folder_path(FOLDER + "/Lights")
        bump("lights")


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    load_materials()            # before anything is destroyed: a missing asset stops the run intact
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)     # the only actors this script ever destroys are its own rsrl_*
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    _world[0] = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    clear = CC.Clearance(own_prefix=P, log=log)
    own_now = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]

    blocks = DP.theme_blocks("resort")
    centre = DP.DISTRICTS["resort"]["centre"]
    block_order = sorted(blocks, key=lambda bl: math.hypot(block_centre(bl)[0] - centre[0],
                                                           block_centre(bl)[1] - centre[1]))
    log(f"resort blocks ({len(blocks)}), centre-out order: {', '.join(block_order)}")
    cache, _min_dry = scan_blocks(blocks, own_now)

    for pi, (name, builder, w, d, h, yaw_mode) in enumerate(PLACES):
        # rotate the block preference per place so the places spread across the resort
        # instead of every one taking the nearest block's first pocket
        rotated = block_order[pi % len(block_order):] + block_order[:pi % len(block_order)]
        spot, tally = find_spot(clear, cache, rotated, w, d, h, yaw_mode)
        if spot is None:
            detail = "; ".join(f"{k} ({v})" for k, v in sorted(tally.items(), key=lambda kv: -kv[1])[:4]) or "no candidate"
            log(f"skip {name}: no clear level spot in the resort blocks: {detail}")
            SKIPPED.append(name)
            continue
        x0, x1, y0, y1 = spot["aabb"]
        if not clear.is_clear(x0, x1, y0, y1, spot["mn"] - 120.0, spot["mx"] + 20.0 + h, margin=120.0,
                              what=f"{name} on {spot['block']}"):
            SKIPPED.append(name)
            continue
        snap = snapshot_all()
        try:
            deck_top = platform(spot["cx"], spot["cy"], spot["yaw"], w, d, spot["mn"], spot["mx"])
            builder(Frame(spot["cx"], spot["cy"], deck_top, spot["yaw"]))
        except Exception as e:  # noqa: BLE001
            rollback_all(snap)
            log(f"FAILED building {name} on {spot['block']}, its pieces dropped: {e}\n"
                f"{traceback.format_exc()[-1500:]}")
            SKIPPED.append(name)
            continue
        clear.claim(x0, x1, y0, y1, spot["mn"] - 120.0, spot["mx"] + 20.0 + h)
        bump("places")
        log(f"built {name} on {spot['block']} at ({spot['cx']:.0f},{spot['cy']:.0f}), deck z {deck_top:.0f}, "
            f"yaw {spot['yaw']:.0f}, ground {spot['mn']:.0f}..{spot['mx']:.0f}")

    actors, pieces = B.flush()
    log(f"instanced {pieces} pieces in {actors} actors")
    spawn_texts()
    spawn_lights()
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(CNT.items())) or "nothing"))
    log("skipped places: " + (", ".join(SKIPPED) or "none")
        + f"; clearance-rejected final checks: {clear.skipped}")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-2000:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L) + "\n")
except Exception:  # noqa: BLE001
    pass
