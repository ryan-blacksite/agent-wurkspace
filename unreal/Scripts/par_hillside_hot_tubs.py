"""par_hillside_hot_tubs: hillside hot tub terraces facing the sunset (job 833).

SWARM.md job table, row 833, word for word:
"| 833 | `par_hillside_hot_tubs` | Hillside hot tub terraces: stepped stone terraces with hot tubs facing
the sunset and a small spa bar | `phhtx_` | `City/Paradise/HillsideHotTubs` |  | open |"

SWARM.md, "### Passes on 752-789 and paradise layer 8 (797-837, Dec 13)" (the section that governs
this job), word for word: "818-837 are add-only hangouts for every family, with the same rules as
739-758: own prefix and folder, `city_clear.Clearance` before every piece, stand on
`clear.ground(x, y)`, skip and log where that finds nothing, invented names, no people, no real
brands, no browns on furniture, never Ryan's tower, clear of every earlier job's pieces. ... Every
RULES.md pass holds. No final pass."

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia. Tons of places to
hang out like clubs, bars, pubs, lounges rooftop views (like Athens!)..."

What it builds (label prefix phhtx_, folder City/Paradise/HillsideHotTubs; engine shapes, existing
materials and the project's own palm/shrub/round-planter meshes only, no new assets): up to three
hillside hot tub terraces. Each is three stone terraces stepping down a real slope toward the sunset
(world -x; local +lx runs downhill and faces the sunset, so the tubs, loungers and the west glass
rail all look west, the par_sunset_piers convention):
- stone terrace shells: ashlar retaining walls with granite lips, slab and 110 cm-module pale stone
  pavers, stone stairs with cheek walls and steel handrails between the terraces (switchback sides);
- four round hot tubs (two on the middle terrace, two on the lower): segmented stone outer walls
  with a wide pale rim, tiled inner walls, open water below the rim, lit jet dots just above the
  waterline, entry treads on the uphill side, a soil planter with shrubs behind, and soft steam;
- loungers facing the sunset west of the tubs, side tables, a stone fire table with benches between
  the middle tubs, lanterns by the stairs;
- a small spa bar on the upper terrace: stone-topped counter with stools, back-bar shelves of standing
  bottles against a dark panel, a pergola over it, and the lit invented name on its front beam;
- planter shrubs and palm planters along the side edges, festoon lights over the lower terrace, a
  paneled glass rail on the sunset edge, and three shadowless warm point lights per site.

Where (found at run time, nothing guessed in advance): blocks of the northern slope districts
(`outskirts_plan.district_blocks`), Hillside first (ring 2 northwest, E-I x N6-N7 -- the city's
terraced slope district), then Wellness, then Northwest. Nine candidate centres per block (block
centre, then offsets out to 10 m), the footprint (34 m west-east x 38 m) always inside the block's
EDGE_KEEP interior. A site qualifies only if traced ground is dry land at all 63 footprint samples,
each terrace band varies by at most 5 m, the three deck tops (band highest ground + 15 cm) step down
50..480 cm a terrace toward the west (the sunset), at least two of three ground samples 9 m past the
west rail fall below the lower deck (an open sunset view, not a hill in the face), and the whole
footprint box passes `city_clear.Clearance.is_clear` -- so every built villa, vineyard, hangout and
paradise piece already there is never touched. Centres and corners also stay out of the River Walk
keep-out. Built centres keep 110 m apart; at most three sites are built. Everything rejected is
skipped and logged.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with phhtx_, and nothing
  else. It never moves, hides, re-materials or deletes anything it did not make. Its "Removes" is
  nothing; it hides nothing. Materials and meshes are all checked before anything is destroyed.
- Every footprint is checked with `Clearance.is_clear` before anything is placed for that site and
  claimed afterwards. Terrace heights come from traced ground only (`clear.ground`), never a guessed
  height. Repeated parts are instanced (one ISM actor per part, mesh and material).
- Units are centimetres, z is up. No two surfaces share a height over the same ground. No people, no
  real brands, invented names only, no browns on furniture. Point lights cast no shadows.
- The Batch/Frame builders follow par_hot_springs.py (job 395) under this job's own prefix.

Run in the live editor (PC session only):
    py "Scripts/par_hillside_hot_tubs.py"
Log: par_hillside_hot_tubs.txt next to this script. Safe to re-run: same sites, same pieces.
Model: Muse Ember 1.1 Free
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
import outskirts_plan as OP  # noqa: E402 -- import-safe (plan constants only)
import rw_keepout as RWK  # noqa: E402 -- import-safe: defines rw_keepout(), audits only as __main__

P = "phhtx_"
FOLDER = "City/Paradise/HillsideHotTubs"

# ------------------------------------------------------------------ where: the northern slope blocks
WATER_Z = -3750.0
SUNSET_YAW = 180.0             # local +lx faces world -x (west, the sunset)
DISTRICT_ORDER = ("hillside", "wellness", "northwest")
MAXB = 3
MIN_SPACING = 11000.0          # cm between built terrace centres
OFFSETS = ((0.0, 0.0), (-1000.0, 0.0), (1000.0, 0.0), (0.0, -1000.0), (0.0, 1000.0),
           (-1000.0, -1000.0), (-1000.0, 1000.0), (1000.0, -1000.0), (1000.0, 1000.0))

# ------------------------------------------------------------------ the terrace plan
LX0, LX1 = -1700.0, 1700.0     # footprint downhill span: -lx uphill (east), +lx downhill (west, sunset)
LYH = 1900.0                   # footprint half-width along the contour
BANDS = ((-1700.0, -600.0), (-600.0, 600.0), (600.0, 1700.0))   # upper (bar), middle (tubs), lower (tubs)
NB = len(BANDS)
SAMPLE_LX = tuple(-1700.0 + 425.0 * i for i in range(9))        # 9 lines, none on a band boundary
SAMPLE_LY = tuple(-LYH + 3800.0 * j / 6.0 for j in range(7))
BAND_SPREAD_MAX = 500.0        # ground variation allowed inside one terrace band, cm
STEP_MIN, STEP_MAX = 50.0, 480.0    # deck drop from one terrace to the next, cm
TOTAL_DROP_MIN = 180.0         # a real slope a stair can climb, cm
FOUND_BELOW = 180.0            # foundations start this far under the lowest ground of their band
TOP_ABOVE = 15.0               # a deck top sits this far over its band's highest traced ground
CHECK_TOP = 1200.0             # cm over the upper deck checked/claimed: pergola, palms, festoons all fit
STAIR_W = 240.0
STAIR_LY = (-1350.0, 1350.0)   # stair centres: down to the middle terrace south side, then switchback north
STEP_RUN = 28.0
VIEW_LX = 2600.0               # sunset-view sample line, 9 m past the west rail
WALL_T = 120.0                 # retaining wall thickness

NAMES = ["SOLSTICE SOAK SPA", "WESTLIGHT TERRACE", "CALDERA HOT TUBS", "LASTLIGHT SOAKS"]

# Existing materials only. Every path below was checked under unreal/Content on this branch
# (RULES checklist item 8). A missing key stops the run before anything is destroyed.
MATS = {
    "stone": ["/Game/City/Plazas/M_PLZ_Stone"],
    "stonelight": ["/Game/City/Storefronts/M_SF_StoneLight"],
    "stonedark": ["/Game/City/Plazas/M_PLZ_StoneDark"],
    "darkstone": ["/Game/City/RealBuildings/M_RB_DarkStone"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete"],
    "granite": ["/Game/City/RealBuildings/M_RB_PathGranite"],
    "glass": ["/Game/City/Storefronts/M_SF_Glass"],
    "roofglass": ["/Game/City/Rooftops/M_Roof_Glass"],
    "warm": ["/Game/City/Shops/M_SHOP_WarmGlass"],
    "blackmetal": ["/Game/City/Storefronts/M_SF_BlackMetal"],
    "steel": ["/Game/City/StreetLife/M_Lifex_BrushedSteel"],
    "brass": ["/Game/City/Storefronts/M_SF_BrassGold"],
    "cream": ["/Game/City/StreetLife/M_Lifex_UmbCream"],
    "navy": ["/Game/City/StreetLife/M_Lifex_UmbNavy"],
    "tile": ["/Game/City/Shops/M_CAF_TileCharcoal", "/Game/City/Plazas/M_PLZ_StoneDark"],
    "soil": ["/Game/City/StreetLife/M_Lifex_Soil"],
    "planter": ["/Game/City/StreetLife/M_Lifex_PlanterStone"],
    "bulb": ["/Game/City/StreetLife/M_Lifex_BulbWarm"],
    "glow": ["/Game/City/StreetLife/M_Lifex_LampGlow"],
    "ember": ["/Game/City/StreetLife/M_Lifex_Candle"],
    "water": ["/Game/City/Plazas/M_PLZ_Water"],
    "steam": ["/Game/City/Plazas/M_PLZ_Jet"],
    "bottle": ["/Game/City/Storefronts/M_SF_Bottle", "/Game/City/Storefronts/M_SF_Glass"],
}
PALM = "/Game/Exterior/Props/SM_ext_palm"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"
ROUND_PLANTER = "/Game/City/StreetLife/SM_Lifex_RoundPlanter"  # foot at z 0, rim top z 50, r 61 at scale 1
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

M = {}
LOG = []
COUNT = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only, first choice first. A key with nothing loadable stops the run before
    anything is destroyed (RULES checklist item 8)."""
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
    for path in (PALM, SHRUB, ROUND_PLANTER, TEXT_MAT):
        if not eal.does_asset_exist(path):
            raise RuntimeError(f"required asset missing: {path}")
    log(f"materials: {len(M)} existing assets loaded, none created; palm, shrub, planter and text present")


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)      # first: a failure below still leaves a phhtx_ actor to clean up next run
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
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM, or PIE aborts
    mel = unreal.MaterialEditingLibrary
    for _m in comp.get_materials():                                   # Map Check: ISM use flagged, or it warns
        if _m is not None:
            base = _m.get_base_material()
            if base is not None and base.get_path_name() not in _flagged:
                _flagged.add(base.get_path_name())
                try:
                    mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
                except Exception as e:  # noqa: BLE001
                    log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
            break
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


NO_SHADOW = ("glow", "water", "bulb", "sign", "warm", "steam", "ember")


class Batch:
    """Queues instances by (part label, mesh, material key). flush() makes one ISM actor per queue."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is not None and mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        """A cylinder centred on x, y, z, its axis along local z before the turn."""
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not any(w in (mk or "") for w in NO_SHADOW)
            ism_actor(f"{label}_{(mk or 'own')}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      M[mk] if mk is not None else None, ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces."""
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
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
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward (downhill, toward the sunset), ly left, z absolute. Parts take z0..z1."""

    def __init__(self, b, ox, oy, yaw=0.0):
        self.b, self.ox, self.oy, self.yaw = b, ox, oy, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A cylinder centred at (lx, ly, zc); pitch 90 lays it along local x, roll 90 along local y."""
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, zc, length, r, self.yaw + yaw, pitch, roll)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, zc, rx, ry, rz, self.yaw + yaw)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, zc, intensity, radius, rgb)

    def palm(self, label, lx, ly, z, s=0.9, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b._put(label, PALM, None, xform(x, y, z, self.yaw + yaw, 0.0, 0.0, s, s, s))
        bump("palms")

    def mesh(self, label, mesh, mk, lx, ly, zc, sx=1.0, sy=1.0, sz=1.0, yaw=0.0, pitch=0.0, roll=0.0):
        """One instance of a real mesh at (lx, ly, zc) in this frame; the mesh's own pivot applies."""
        x, y = self.world(lx, ly)
        self.b._put(label, mesh, mk, xform(x, y, zc, self.yaw + yaw, pitch, roll, sx, sy, sz))

    def shrub(self, label, lx, ly, z, s=0.75):
        """One real SM_ext_shrub at the soil (lx, ly, z); yaw is deterministic per spot."""
        yaw = float((int(lx * 7) + int(ly * 13)) % 360)
        self.mesh(label, SHRUB, None, lx, ly, z, s, s, s, yaw=yaw)
        bump("shrubs")

    def sub(self, lx, ly, yaw=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.yaw + yaw)


# ------------------------------------------------------------------ sites
def candidates():
    """(x, y, block rect, label) for every candidate centre, Hillside blocks first, centre-out."""
    out = []
    for district in DISTRICT_ORDER:
        for block_name in OP.district_blocks(district):
            bx0, bx1, by0, by1 = OP.block(block_name)
            cx, cy = (bx0 + bx1) / 2.0, (by0 + by1) / 2.0
            for dx, dy in OFFSETS:
                out.append((cx + dx, cy + dy, (bx0, bx1, by0, by1),
                            f"{district} {block_name} off({dx:.0f},{dy:.0f})"))
    return out


def footprint_aabb(x, y, yaw, lx0, lx1, ly0, ly1):
    """Axis-aligned box round one rotated footprint rectangle."""
    pts = [rel(x, y, yaw, lx, ly) for lx in (lx0, lx1) for ly in (ly0, ly1)]
    return (min(p[0] for p in pts), max(p[0] for p in pts),
            min(p[1] for p in pts), max(p[1] for p in pts))


def evaluate(clear, cand, centres):
    """Full site test for one candidate. Returns a plan dict, or None (the skip reason is logged)."""
    x, y, block, label = cand
    bx0, bx1, by0, by1 = block
    corners = [rel(x, y, SUNSET_YAW, lx, ly) for lx in (LX0, LX1) for ly in (-LYH, LYH)]
    for (cx, cy) in [(x, y)] + corners:
        if RWK.rw_keepout(cx, cy):
            log(f"skip {label} at ({x:.0f}, {y:.0f}): inside the River Walk keep-out")
            return None
    if any(not (bx0 + OP.EDGE_KEEP <= cx <= bx1 - OP.EDGE_KEEP and
                by0 + OP.EDGE_KEEP <= cy <= by1 - OP.EDGE_KEEP) for (cx, cy) in corners):
        log(f"skip {label} at ({x:.0f}, {y:.0f}): footprint leaves the block's EDGE_KEEP interior")
        return None
    for (bx, by, bname) in centres:
        if math.hypot(x - bx, y - by) < MIN_SPACING:
            log(f"skip {label} at ({x:.0f}, {y:.0f}): within {MIN_SPACING:.0f} cm of {bname}")
            return None
    zc = clear.ground(x, y)
    if zc is None or zc <= WATER_Z + 100.0:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): centre ground {zc} is water or no ground")
        return None
    band_zs = [[] for _ in range(NB)]
    zmin, zmax = None, None
    for lx in SAMPLE_LX:
        for ly in SAMPLE_LY:
            sx, sy = rel(x, y, SUNSET_YAW, lx, ly)
            z = clear.ground(sx, sy)
            if z is None or z <= WATER_Z + 100.0:
                log(f"skip {label} at ({x:.0f}, {y:.0f}): sample ({lx:.0f}, {ly:.0f}) is water or no ground")
                return None
            band_zs[0 if lx < BANDS[0][1] else 1 if lx < BANDS[1][1] else 2].append(z)
            zmin = z if zmin is None else min(zmin, z)
            zmax = z if zmax is None else max(zmax, z)
    if any(not zs for zs in band_zs):
        log(f"skip {label}: a band got no ground samples")
        return None
    band_min = [min(zs) for zs in band_zs]
    band_max = [max(zs) for zs in band_zs]
    for k in range(NB):
        if band_max[k] - band_min[k] > BAND_SPREAD_MAX:
            log(f"skip {label} at ({x:.0f}, {y:.0f}): band {k} ground varies "
                f"{band_max[k] - band_min[k]:.0f} cm, too uneven to terrace")
            return None
    decks = [band_max[k] + TOP_ABOVE for k in range(NB)]
    for k in range(NB - 1):
        step = decks[k] - decks[k + 1]
        if not STEP_MIN <= step <= STEP_MAX:
            log(f"skip {label} at ({x:.0f}, {y:.0f}): terrace step {k}->{k + 1} is {step:.0f} cm "
                f"(not {STEP_MIN:.0f}..{STEP_MAX:.0f}; the ground does not fall toward the sunset)")
            return None
    if decks[0] - decks[2] < TOTAL_DROP_MIN:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): total fall {decks[0] - decks[2]:.0f} cm is not a real slope")
        return None
    # the sunset view: ground 9 m past the west rail should fall away, not wall the site in
    open_view = 0
    for ly in (-1200.0, 0.0, 1200.0):
        sx, sy = rel(x, y, SUNSET_YAW, VIEW_LX, ly)
        z = clear.ground(sx, sy)
        if z is not None and z < decks[2] + 80.0:
            open_view += 1
    if open_view < 2:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): no open sunset view past the west rail "
            f"({open_view}/3 samples fall away)")
        return None
    x0, x1, y0, y1 = footprint_aabb(x, y, SUNSET_YAW, LX0, LX1, -LYH, LYH)
    z0, z1 = min(band_min) - FOUND_BELOW, decks[0] + CHECK_TOP
    if not clear.is_clear(x0, x1, y0, y1, z0, z1, 50.0, what=f"{label} hot tub terraces"):
        return None
    return {"x": x, "y": y, "yaw": SUNSET_YAW, "label": label, "decks": decks, "band_min": band_min,
            "zmin": zmin, "zmax": zmax, "box": (x0, x1, y0, y1, z0, z1)}


# ------------------------------------------------------------------ small builders
def wall_blocks(f, tag, fixed, a, b_, axis, z_bot, z_top, thick=WALL_T):
    """One retaining wall as ashlar courses (~170 x 65 cm blocks, 2 cm joints, running bond,
    coursed down from z_top). axis 'y' runs along ly at lx=fixed; axis 'x' runs along lx at
    ly=fixed. One block in nine is darkstone, hashed by course/block so it never checkerboards."""
    courses = []
    zt = z_top
    while zt > z_bot + 0.5:
        zb = max(z_bot, zt - 65.0)
        courses.append((zb, zt))
        zt = zb
    for ci, (zb, zt) in enumerate(courses):
        segs = []
        start = a - (85.0 if ci % 2 else 0.0)
        while start < b_ - 0.5:
            end = min(b_, start + 170.0)
            lo, hi = max(a, start), min(b_, end)
            if hi - lo > 4.0:
                segs.append([lo, hi])
            start = end
        if len(segs) > 1 and segs[0][1] - segs[0][0] < 30.0:      # no sliver blocks at the run ends
            segs[1][0] = segs[0][0]
            segs.pop(0)
        if len(segs) > 1 and segs[-1][1] - segs[-1][0] < 30.0:
            segs[-2][1] = segs[-1][1]
            segs.pop()
        for bi, (lo, hi) in enumerate(segs):
            mk = "darkstone" if (bi * 7 + ci * 13) % 9 == 4 else "stone"
            mid, ln = (lo + hi) / 2.0, hi - lo - 2.0
            if axis == "y":
                f.box(f"{tag}_block", mk, fixed, mid, zb + 1.0, zt - 1.0 if zt < z_top else zt, thick, ln)
            else:
                f.box(f"{tag}_block", mk, mid, fixed, zb + 1.0, zt - 1.0 if zt < z_top else zt, ln, thick)


def lip_run(f, tag, fixed_lx, a, b_, z_deck, skip=None):
    """Granite coping along ly at lx=fixed_lx, in ~170 cm blocks with 2 cm joints, top at z_deck+2.
    skip is an optional (lo, hi) ly interval left open (a stair gap)."""
    runs = [(-LYH + WALL_T, LYH - WALL_T)] if skip is None else \
        [(-LYH + WALL_T, skip[0]), (skip[1], LYH - WALL_T)]
    for (r0, r1) in runs:
        ly = r0
        while ly < r1 - 0.5:
            hi = min(r1, ly + 170.0)
            if hi - ly > 4.0:
                f.box(f"{tag}_lip", "granite", fixed_lx, (ly + hi) / 2.0, z_deck - 5.0, z_deck + 2.0,
                      40.0, hi - ly - 2.0)
            ly = hi


def band_shell(f, tag, k, lx0, lx1, deck, gmin, stair_gap=None):
    """Slab, ashlar retaining walls and granite lips for one terrace band. The front (downhill)
    wall keeps a gap for the stairs on bands 0 and 1. Walls butt at the corners: the front (and
    back, on the first band) run the full width, the side walls stop at their faces."""
    back_in = lx0 + WALL_T if k == 0 else lx0           # inner face of the back wall (band 0 only)
    front_in = lx1 - WALL_T
    f.box(f"{tag}_slab", "concrete", (back_in + front_in) / 2.0, 0.0, deck - 45.0, deck - 5.0,
          front_in - back_in, 2 * LYH - 2 * WALL_T)
    z_bot, z_top = gmin - FOUND_BELOW, deck - 5.0
    runs = [(-LYH, LYH)] if stair_gap is None else [(-LYH, stair_gap[0]), (stair_gap[1], LYH)]
    for (a, b_) in runs:
        wall_blocks(f, f"{tag}_front", lx1 - WALL_T / 2.0, a, b_, "y", z_bot, z_top)
    x_start = lx0 + WALL_T if k == 0 else lx0
    lip_x0 = lx0 if k == 0 else x_start      # band 0 side coping runs onto the back wall top at the corners
    for s in (1.0, -1.0):
        wall_blocks(f, f"{tag}_side", s * (LYH - WALL_T / 2.0), x_start, front_in, "x", z_bot, z_top)
        # side coping from the back inner face to the front wall's outer face, butted by the front lip
        f.box(f"{tag}_sidelip", "granite", (lip_x0 + lx1) / 2.0, s * (LYH - WALL_T / 2.0),
              deck - 5.0, deck + 2.0, lx1 - lip_x0, WALL_T)
    if k == 0:
        wall_blocks(f, f"{tag}_back", lx0 + WALL_T / 2.0, -LYH, LYH, "y", z_bot, z_top)
        lip_run(f, f"{tag}_back", lx0 + 20.0, -LYH, LYH, deck)
    lip_run(f, f"{tag}_front", lx1 - 20.0, -LYH, LYH, deck, skip=stair_gap)
    bump("terrace bands")


def pavers(f, tag, lx0, lx1, ly0, ly1, deck, skip=()):
    """The terrace paving: a 110 cm module with 2 cm joints. Top at deck. skip holds
    (lx0, lx1, ly0, ly1) rectangles left bare (a stair run)."""
    nx = max(1, int(round((lx1 - lx0) / 110.0)))
    ny = max(1, int(round((ly1 - ly0) / 110.0)))
    pw, pd = (lx1 - lx0) / nx, (ly1 - ly0) / ny
    laid = 0
    for i in range(nx):
        cx = lx0 + (i + 0.5) * pw
        for j in range(ny):
            cy = ly0 + (j + 0.5) * pd
            if any(sx0 <= cx <= sx1 and sy0 <= cy <= sy1 for (sx0, sx1, sy0, sy1) in skip):
                continue
            f.boxc(f"{tag}_paver", "stonelight", cx, cy, deck - 2.5, pw - 2.0, pd - 2.0, 5.0)
            laid += 1
    bump("pavers", laid)


def stair_count(drop, room):
    """Steps in a run of drop cm descending into a band room cm deep: never overruns the band."""
    n = max(2, int(round(drop / 20.0)))
    return max(2, min(n, int((room - 140.0) / STEP_RUN)))


def stairs(f, tag, boundary, z_hi, z_lo, ly, room):
    """Stone steps from the upper deck (at boundary) down into the lower deck, cheeks on both
    sides and a steel handrail on each cheek."""
    drop = z_hi - z_lo
    n = stair_count(drop, room)
    rise = drop / (n + 1.0)
    run = n * STEP_RUN
    for i in range(n):
        top = z_hi - (i + 1) * rise
        lx = boundary + (i + 0.5) * STEP_RUN
        f.box(f"{tag}_tread", "stonelight", lx, ly, z_lo - 80.0, top, STEP_RUN, STAIR_W)
        for s in (1.0, -1.0):
            f.box(f"{tag}_cheek", "stone", lx, ly + s * (STAIR_W / 2.0 + 8.0), z_lo - 80.0,
                  top + 26.0, STEP_RUN, 16.0)
    ang = math.degrees(math.atan2(drop, run))
    for s in (1.0, -1.0):
        sly = ly + s * (STAIR_W / 2.0 + 8.0)
        f.rod(f"{tag}_rail", "steel", boundary + run / 2.0, sly, (z_hi + z_lo) / 2.0 + 88.0,
              math.hypot(run, drop) + 16.0, 3.5, pitch=90.0 - ang)
        for t in (0.03, 0.5, 0.97):
            plx = boundary + t * run
            i = min(n - 1, max(0, int((plx - boundary) / STEP_RUN)))
            cheek_top = z_hi - (i + 1) * rise + 24.0
            rail_z = z_hi - drop * t + 88.0
            f.cyl(f"{tag}_railpost", "steel", plx, sly, cheek_top, rail_z + 2.0, 3.0)
    bump("stairs")
    return run


def lantern(f, tag, lx, ly, ztop):
    """A slim path lantern: foot disc, dark post, collar, glass lamp box, warm core, dark cap."""
    f.cyl(f"{tag}_foot", "blackmetal", lx, ly, ztop, ztop + 6.0, 9.0)
    f.cyl(f"{tag}_post", "blackmetal", lx, ly, ztop, ztop + 148.0, 4.0)
    f.cyl(f"{tag}_collar", "blackmetal", lx, ly, ztop + 138.0, ztop + 148.0, 6.5)
    f.box(f"{tag}_box", "glass", lx, ly, ztop + 148.0, ztop + 190.0, 20.0, 20.0)
    f.box(f"{tag}_core", "bulb", lx, ly, ztop + 152.0, ztop + 186.0, 11.0, 11.0)
    f.cyl(f"{tag}_cap", "blackmetal", lx, ly, ztop + 190.0, ztop + 198.0, 14.0)
    bump("lanterns")


def lounger(f, tag, lx, ly, ztop, yaw=0.0):
    """A sun lounger facing local +lx (the sunset): cushion on a black frame with legs,
    backrest raised toward -lx."""
    g = f.sub(lx, ly, yaw)
    g.box(f"{tag}_bed", "cream", 0.0, 0.0, ztop + 30.0, ztop + 44.0, 185.0, 70.0)
    g.box(f"{tag}_frame", "blackmetal", 0.0, 0.0, ztop + 21.0, ztop + 30.0, 178.0, 62.0)
    for sx in (-80.0, 80.0):
        for sy in (-26.0, 26.0):
            g.box(f"{tag}_leg", "blackmetal", sx, sy, ztop, ztop + 21.0, 6.0, 6.0)
    g.box(f"{tag}_rest", "cream", -72.0, 0.0, ztop + 44.0, ztop + 80.0, 60.0, 70.0, pitch=-28.0)
    g.box(f"{tag}_hinge", "blackmetal", -46.0, 0.0, ztop + 40.0, ztop + 52.0, 12.0, 62.0)


def side_table(f, tag, lx, ly, ztop):
    f.cyl(f"{tag}_top", "stonelight", lx, ly, ztop + 52.0, ztop + 58.0, 22.0)
    f.cyl(f"{tag}_collar", "blackmetal", lx, ly, ztop + 42.0, ztop + 52.0, 6.0)
    f.cyl(f"{tag}_ped", "blackmetal", lx, ly, ztop, ztop + 52.0, 3.0)
    f.cyl(f"{tag}_foot", "blackmetal", lx, ly, ztop, ztop + 6.0, 14.0)


def bench(f, tag, lx, ly, ztop):
    """A low stone bench along local y: pale top on black metal legs."""
    f.box(f"{tag}_top", "stonelight", lx, ly, ztop + 42.0, ztop + 49.0, 44.0, 210.0)
    for sy in (-82.0, 82.0):
        f.box(f"{tag}_leg", "blackmetal", lx, ly + sy, ztop, ztop + 42.0, 34.0, 14.0)


def planter_long(f, tag, lx0, lx1, ly, ztop):
    """A long stone planter along local x at (ly): stone box, coping frame, soil, shrubs."""
    cx, ln = (lx0 + lx1) / 2.0, lx1 - lx0
    f.box(f"{tag}_stone", "stone", cx, ly, ztop, ztop + 52.0, ln, 90.0)
    f.box(f"{tag}_cope", "stonelight", cx, ly - 41.0, ztop + 52.0, ztop + 58.0, ln + 6.0, 8.0)
    f.box(f"{tag}_cope", "stonelight", cx, ly + 41.0, ztop + 52.0, ztop + 58.0, ln + 6.0, 8.0)
    f.box(f"{tag}_cope", "stonelight", lx0 - 1.0, ly, ztop + 52.0, ztop + 58.0, 8.0, 74.0)
    f.box(f"{tag}_cope", "stonelight", lx1 + 1.0, ly, ztop + 52.0, ztop + 58.0, 8.0, 74.0)
    f.box(f"{tag}_soil", "soil", cx, ly, ztop + 48.0, ztop + 54.0, ln - 8.0, 74.0)
    x = lx0 + 80.0
    while x <= lx1 - 180.0:
        f.shrub(f"{tag}_shrub", x, ly, ztop + 52.0, 0.8)
        x += 260.0
    bump("planters")


def palm_planter(f, tag, lx, ly, ztop):
    """A palm in the round planter scaled to r 95 (rim top z 78), soil just under the rim."""
    rs = 95.0 / 61.0
    f.mesh(f"{tag}_pot", ROUND_PLANTER, "planter", lx, ly, ztop, rs, rs, rs)
    f.cyl(f"{tag}_soil", "soil", lx, ly, ztop + 72.0, ztop + 76.0, 87.0)
    f.palm(tag + "_palm", lx, ly, ztop + 74.0, 0.9, yaw=float((int(lx * 3) + int(ly * 7)) % 360))


def hot_tub(f, tag, lx, ly, deck, r, rng):
    """A round hot tub, outer radius r, on the deck: segmented stone outer wall, wide pale rim
    capping it at deck+72, tiled inner wall, open water at deck+42 below the rim, lit jet dots
    just above the waterline, entry treads on the uphill (-lx) side, a shrub planter behind the
    treads, and soft steam over the water."""
    n = 20
    chord_o = 2.0 * (r - 19.0) * math.sin(math.pi / n)
    chord_r = 2.0 * (r - 24.0) * math.sin(math.pi / n)
    for i in range(n):
        a = 2.0 * math.pi * i / n
        ca, sa = math.cos(a), math.sin(a)
        yaw = math.degrees(a) + 90.0
        f.box(f"{tag}_wall", "stone", lx + (r - 19.0) * ca, ly + (r - 19.0) * sa,
              deck, deck + 62.0, chord_o + 3.0, 38.0, yaw=yaw)
        f.box(f"{tag}_rim", "stonelight", lx + (r - 24.0) * ca, ly + (r - 24.0) * sa,
              deck + 62.0, deck + 72.0, chord_r + 3.0, 56.0, yaw=yaw)
        f.box(f"{tag}_inner", "tile", lx + (r - 44.0) * ca, ly + (r - 44.0) * sa,
              deck + 10.0, deck + 52.0, 2.0 * (r - 44.0) * math.sin(math.pi / n) + 2.0, 12.0, yaw=yaw)
    f.cyl(f"{tag}_floor", "tile", lx, ly, deck + 6.0, deck + 10.0, r - 32.0)
    f.cyl(f"{tag}_water", "water", lx, ly, deck + 38.0, deck + 42.0, r - 48.0)
    for i in range(8):
        a = 2.0 * math.pi * i / 8.0
        f.box(f"{tag}_jet", "glow", lx + (r - 48.0) * math.cos(a), ly + (r - 48.0) * math.sin(a),
              deck + 44.0, deck + 50.0, 10.0, 6.0, yaw=math.degrees(a) + 90.0)
    f.box(f"{tag}_step_hi", "stonelight", lx - r - 18.0, ly, deck, deck + 38.0, 36.0, 160.0)
    f.box(f"{tag}_step_lo", "stonelight", lx - r - 54.0, ly, deck, deck + 19.0, 36.0, 160.0)
    f.box(f"{tag}_tubplanter", "stone", lx - r - 135.0, ly, deck, deck + 52.0, 70.0, 380.0)
    f.box(f"{tag}_tubsoil", "soil", lx - r - 135.0, ly, deck + 44.0, deck + 52.0, 54.0, 356.0)
    for dy in (-110.0, 110.0):
        f.shrub(f"{tag}_tubshrub", lx - r - 135.0, ly + dy, deck + 50.0, 0.55)
    for _ in range(3):
        f.ell(f"{tag}_steam", "steam", lx + rng.uniform(-60.0, 60.0), ly + rng.uniform(-60.0, 60.0),
              deck + rng.uniform(58.0, 78.0), rng.uniform(55.0, 85.0), rng.uniform(45.0, 75.0),
              rng.uniform(8.0, 12.0), yaw=rng.uniform(0.0, 360.0))
    bump("hot tubs")
    bump("steam puffs", 3)


def fire_table(f, tag, lx, ly, deck):
    """Stone fire table between the middle tubs: dark body, pale top, burner tray with glowing
    coals and three flames."""
    f.box(f"{tag}_body", "darkstone", lx, ly, deck, deck + 62.0, 220.0, 120.0)
    f.box(f"{tag}_top", "stonelight", lx, ly, deck + 62.0, deck + 72.0, 244.0, 144.0)
    f.box(f"{tag}_tray", "blackmetal", lx, ly, deck + 72.0, deck + 76.0, 150.0, 56.0)
    f.box(f"{tag}_coals", "ember", lx, ly, deck + 76.0, deck + 81.0, 132.0, 42.0)
    for dx in (-46.0, 0.0, 46.0):
        f.ell(f"{tag}_flame", "ember", lx + dx, ly, deck + 96.0, 15.0, 9.0, 24.0)
    bump("fire tables")


def stool(f, tag, lx, ly, ztop):
    """A bar stool west of the counter, facing the counter (local -lx): seat, stem, foot disc,
    foot ring, and a backrest on the +lx side behind the sitter."""
    f.cyl(f"{tag}_seat", "navy", lx, ly, ztop + 72.0, ztop + 80.0, 21.0)
    f.cyl(f"{tag}_stem", "blackmetal", lx, ly, ztop + 8.0, ztop + 72.0, 3.5)
    f.cyl(f"{tag}_foot", "blackmetal", lx, ly, ztop, ztop + 8.0, 20.0)
    f.cyl(f"{tag}_ring", "steel", lx, ly, ztop + 26.0, ztop + 30.0, 18.0)
    f.box(f"{tag}_back", "blackmetal", lx + 20.0, ly, ztop + 86.0, ztop + 110.0, 6.0, 46.0)
    for sy in (-16.0, 16.0):
        f.box(f"{tag}_backpost", "blackmetal", lx + 17.0, ly + sy, ztop + 74.0, ztop + 88.0, 4.0, 4.0)


def bar_pergola(f, tag, deck, name):
    """The spa bar on the upper terrace: pergola posts/beams/slats, counter with stools, back-bar
    shelves of bottles, and the lit name on the front (sunset) beam."""
    lx_b, lx_f = -1560.0, -1080.0       # back (uphill) and front (downhill) post lines, both on the pavers
    for px in (lx_b, lx_f):
        for py in (-1250.0, 1250.0):
            f.box(f"{tag}_post", "blackmetal", px, py, deck, deck + 285.0, 14.0, 14.0)
    f.box(f"{tag}_beam_f", "blackmetal", lx_f, 0.0, deck + 275.0, deck + 291.0, 12.0, 2520.0)
    f.box(f"{tag}_beam_b", "blackmetal", lx_b, 0.0, deck + 275.0, deck + 291.0, 12.0, 2520.0)
    for py in (-1250.0, 1250.0):
        f.box(f"{tag}_beam_s", "blackmetal", (lx_b + lx_f) / 2.0, py, deck + 275.0, deck + 291.0,
              lx_f - lx_b + 12.0, 12.0)
    lx = lx_b + 20.0
    while lx <= lx_f - 10.0:
        f.box(f"{tag}_slat", "darkstone", lx, 0.0, deck + 291.0, deck + 299.0, 9.0, 2520.0)
        lx += 42.0
    # back bar against the uphill posts
    for py in (-1020.0, 1020.0):
        f.box(f"{tag}_bb_post", "blackmetal", lx_b, py, deck, deck + 240.0, 12.0, 12.0)
    f.box(f"{tag}_bb_back", "darkstone", lx_b - 20.0, 0.0, deck, deck + 240.0, 8.0, 2040.0)
    for z in (deck + 70.0, deck + 120.0, deck + 170.0):
        f.box(f"{tag}_bb_shelf", "stonelight", lx_b + 2.0, 0.0, z, z + 5.0, 44.0, 1900.0)
        for j in range(15):
            ly = -800.0 + j * 114.0
            mk = ("bottle", "warm", "glass")[j % 3]
            f.cyl(f"{tag}_bottle", mk, lx_b + 2.0, ly, z + 5.0, z + 32.0, 5.0)
    f.box(f"{tag}_bb_glow", "glow", lx_b - 13.0, 0.0, deck + 218.0, deck + 224.0, 6.0, 1900.0)
    # counter: plinth, body with brass foot rail on brackets, stone top, bottles on top
    f.box(f"{tag}_c_plinth", "darkstone", -1350.0, 0.0, deck, deck + 10.0, 70.0, 2100.0)
    f.box(f"{tag}_c_body", "blackmetal", -1350.0, 0.0, deck + 10.0, deck + 104.0, 90.0, 2200.0)
    f.box(f"{tag}_c_top", "stonelight", -1350.0, 0.0, deck + 104.0, deck + 112.0, 134.0, 2280.0)
    f.box(f"{tag}_footrail", "brass", -1282.0, 0.0, deck + 24.0, deck + 30.0, 8.0, 2000.0)
    for ly in (-900.0, -450.0, 0.0, 450.0, 900.0):
        f.box(f"{tag}_railbracket", "brass", -1293.0, ly, deck + 24.0, deck + 30.0, 26.0, 6.0)
    for j in range(6):
        f.cyl(f"{tag}_cbottle", "bottle", -1382.0, -700.0 + j * 280.0, deck + 112.0, deck + 142.0, 4.5)
    for ly in (-800.0, -400.0, 0.0, 400.0, 800.0):
        stool(f, f"{tag}_stool", -1145.0, ly, deck)
    # lit name panel on the west face of the front beam, lettering just off its face, facing +lx
    f.box(f"{tag}_signpanel", "darkstone", lx_f - 12.0, 0.0, deck + 248.0, deck + 318.0, 12.0, 950.0)
    f.text(f"{tag}_sign", name, lx_f - 22.0, 0.0, deck + 283.0, 36.0, (255, 214, 160))
    bump("spa bars")


def glass_rail_y(f, tag, lx, ly0, ly1, ztop, step=200.0):
    """A paneled glass balustrade along local y at (lx): posts, shoe, one glass panel per bay
    with a shadow gap each side, and a steel top rail."""
    n = max(1, int(round((ly1 - ly0) / step)))
    bay = (ly1 - ly0) / n
    for i in range(n + 1):
        ly = ly0 + bay * i
        f.box(f"{tag}_post", "steel", lx, ly, ztop, ztop + 104.0, 8.0, 8.0)
        if i < n:
            f.box(f"{tag}_glass", "roofglass", lx, ly + bay / 2.0, ztop + 14.0, ztop + 102.0, 4.0, bay - 10.0)
    f.box(f"{tag}_shoe", "steel", lx, (ly0 + ly1) / 2.0, ztop, ztop + 12.0, 10.0, abs(ly1 - ly0))
    f.box(f"{tag}_toprail", "steel", lx, (ly0 + ly1) / 2.0, ztop + 102.0, ztop + 110.0, 10.0, abs(ly1 - ly0))


def festoon(f, tag, corners, deck):
    """Dark poles at the corners with sagging lit wires between consecutive pairs (closed loop),
    globe bulbs hanging on the wires."""
    for (lx, ly) in corners:
        f.cyl(f"{tag}_pole", "blackmetal", lx, ly, deck, deck + 300.0, 4.5)
        f.box(f"{tag}_cap", "bulb", lx, ly, deck + 300.0, deck + 308.0, 10.0, 10.0)
    for k in range(len(corners)):
        p0, p1 = corners[k], corners[(k + 1) % len(corners)]
        span = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        n = max(4, int(span / 90.0))
        prev = None
        for i in range(n + 1):
            t = i / float(n)
            sag = 60.0 * 4.0 * t * (1.0 - t)
            p = (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t, deck + 300.0 - sag)
            if prev is not None:
                mx, my, mz = (prev[0] + p[0]) / 2.0, (prev[1] + p[1]) / 2.0, (prev[2] + p[2]) / 2.0
                ln = math.hypot(p[0] - prev[0], p[1] - prev[1])
                ang = math.degrees(math.atan2(p[1] - prev[1], p[0] - prev[0]))
                f.box(f"{tag}_wire", "blackmetal", mx, my, mz - 1.5, mz + 1.5, ln + 4.0, 2.0, yaw=ang)
            if 0 < i < n and i % 2 == 0:
                f.ell(f"{tag}_bulb", "bulb", p[0], p[1], p[2] - 7.0, 4.5, 4.5, 7.0)
            prev = p
    bump("festoon poles", len(corners))


# ------------------------------------------------------------------ the site
def build_site(b, plan, tag, name, rng):
    f = Frame(b, plan["x"], plan["y"], plan["yaw"])
    decks = plan["decks"]
    # stair runs first (paver skips and tread placement share them)
    runs = []
    for k in range(NB - 1):
        drop = decks[k] - decks[k + 1]
        room = BANDS[k + 1][1] - BANDS[k + 1][0]
        runs.append(stair_count(drop, room) * STEP_RUN)
    for k, (lx0, lx1) in enumerate(BANDS):
        gap = (STAIR_LY[k] - 140.0, STAIR_LY[k] + 140.0) if k < NB - 1 else None
        band_shell(f, f"{tag}b{k}", k, lx0, lx1, decks[k], plan["band_min"][k], stair_gap=gap)
        skip = []
        if k > 0:
            skip.append((lx0 - 10.0, lx0 + runs[k - 1] + 30.0,
                         STAIR_LY[k - 1] - 150.0, STAIR_LY[k - 1] + 150.0))
        back_in = lx0 + WALL_T if k == 0 else lx0
        pavers(f, f"{tag}b{k}", back_in, lx1 - WALL_T, -LYH + WALL_T, LYH - WALL_T, decks[k], skip)
        if k < NB - 1:
            room = BANDS[k + 1][1] - BANDS[k + 1][0]
            stairs(f, f"{tag}s{k}", lx1, decks[k], decks[k + 1], STAIR_LY[k], room)
        for s in (1.0, -1.0):       # long planters inside both side walls, clear of the stairs
            planter_long(f, f"{tag}pl{k}{'n' if s > 0 else 's'}", lx0 + 180.0, lx1 - 180.0,
                         s * (LYH - 175.0), decks[k])
    # lanterns at each stair foot and head (clear of the treads and cheeks by 260 cm sideways)
    lantern(f, f"{tag}ln0", BANDS[0][1] - WALL_T - 110.0, STAIR_LY[0] - 280.0, decks[0])
    lantern(f, f"{tag}ln1", BANDS[1][0] + 110.0, STAIR_LY[0] + 280.0, decks[1])
    lantern(f, f"{tag}ln2", BANDS[1][1] - WALL_T - 110.0, STAIR_LY[1] + 280.0, decks[1])
    lantern(f, f"{tag}ln3", BANDS[2][0] + 270.0, STAIR_LY[1] - 280.0, decks[2])

    # upper terrace: the spa bar, and palms in round planters at the back corners
    bar_pergola(f, tag + "bar_", decks[0], name)
    for s in (1.0, -1.0):
        palm_planter(f, f"{tag}pm{'n' if s > 0 else 's'}", -1450.0, s * 1550.0, decks[0])

    # middle terrace: two hot tubs, sunset loungers west of them, fire table between
    for s in (1.0, -1.0):
        hot_tub(f, f"{tag}tubm{'n' if s > 0 else 's'}", -50.0, s * 980.0, decks[1], 190.0, rng)
        lounger(f, f"{tag}lgm{'n' if s > 0 else 's'}", 380.0, s * 980.0, decks[1])
        side_table(f, f"{tag}stm{'n' if s > 0 else 's'}", 380.0, s * 845.0, decks[1])
        bump("loungers")
    fire_table(f, f"{tag}fire", 0.0, 0.0, decks[1])
    bench(f, f"{tag}bn_e", -215.0, 0.0, decks[1])
    bench(f, f"{tag}bn_w", 215.0, 0.0, decks[1])

    # lower terrace: two hot tubs, a sunset lounger pair between them, glass rail, festoons
    for s in (1.0, -1.0):
        hot_tub(f, f"{tag}tubl{'n' if s > 0 else 's'}", 1050.0, s * 950.0, decks[2], 175.0, rng)
    for s in (1.0, -1.0):
        lounger(f, f"{tag}lgl{'n' if s > 0 else 's'}", 1050.0, s * 170.0, decks[2])
        bump("loungers")
    side_table(f, f"{tag}stl", 1050.0, 0.0, decks[2])
    glass_rail_y(f, f"{tag}rail", LX1 - 30.0, -LYH + WALL_T, LYH - WALL_T, decks[2] + 2.0)
    festoon(f, f"{tag}fst", [(720.0, -1620.0), (1580.0, -1400.0), (1580.0, 1400.0), (720.0, 1620.0)],
            decks[2])

    f.light(f"{tag}lt_bar", -1350.0, 0.0, decks[0] + 260.0, 1400.0, 2600.0)
    f.light(f"{tag}lt_mid", 0.0, 0.0, decks[1] + 200.0, 1100.0, 2200.0)
    f.light(f"{tag}lt_low", 1200.0, 0.0, decks[2] + 220.0, 1200.0, 2400.0)


# ------------------------------------------------------------------ run
def main():
    load_materials()
    removed = 0
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
            removed += 1
    log(f"removed {removed} actors with prefix {P}")
    clear = CC.Clearance(own_prefix=P, log=log)

    b = Batch()
    built = 0
    centres = []
    cands = candidates()
    log(f"candidates: {len(cands)} block-centre spots in {', '.join(DISTRICT_ORDER)}")
    for cand in cands:
        if built >= MAXB:
            break
        plan = evaluate(clear, cand, centres)
        if plan is None:
            continue
        tag = f"s{built:02d}_"
        name = NAMES[built % len(NAMES)]
        rng = random.Random(833 + built)
        build_site(b, plan, tag, name, rng)
        clear.claim(*plan["box"])
        centres.append((plan["x"], plan["y"], name))
        built += 1
        bump("terraces")
        log(f"built {name} at ({plan['x']:.0f}, {plan['y']:.0f}) facing {plan['yaw']:.0f} deg "
            f"({plan['label']}; ground {plan['zmin']:.0f}..{plan['zmax']:.0f}, decks " +
            "/".join(f"{d:.0f}" for d in plan["decks"]) + ")")
    b.flush()
    log(f"done: {built} hot tub terrace site(s), {COUNT}")
    if not built:
        log("WARNING: no hillside site passed every check this run; nothing was built")


try:
    main()
except Exception:
    log("ERROR")
    log(traceback.format_exc())
with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w") as fh:
    fh.write("\n".join(LOG) + "\n")
print("PAR_HILLSIDE_HOT_TUBS DONE")
