"""par_terrace_vineyard_bars: Vineyard terrace bars on the south slopes (job 827).

SWARM.md job table, row 827, word for word:
"| 827 | `par_terrace_vineyard_bars` | Vineyard terrace bars on the south slopes: stepped vines with a glass tasting pavilion and lounge chairs | `ptvbx_` | `City/Paradise/VineyardBars` |  | open |"

SWARM.md, "### Passes on 752-789 and paradise layer 8 (797-837, Dec 13)" (the section that governs
this job), word for word: "797-817 are photoreal passes on done scripts, all written by Muse models, so
SubQ Savant or Quinn take them, never a Muse worker. 818-837 are add-only hangouts for every family, with
the same rules as 739-758: own prefix and folder, `city_clear.Clearance` before every piece, stand on
`clear.ground(x, y)`, skip and log where that finds nothing, invented names, no people, no real brands, no
browns on furniture, never Ryan's tower, clear of every earlier job's pieces. The rideable ones (819 wave
rider park, 821 sky trams, 826 resort river rapids, 834 dune buggy park) must be usable by the user.
Anything in the bay stays clear of every boat lane. Every RULES.md pass holds. No final pass."

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia. Tons of places to hang out
like clubs, bars, pubs, lounges rooftop views (like Athens!)..."

What it builds (label prefix ptvbx_, folder City/Paradise/VineyardBars; engine shapes and existing materials
only, no new assets): up to 3 vineyard terrace bar sites, one per qualifying slope block. Each site is four
level terraces stepping down a real slope, held by stone platform faces with limestone cap strips:
- the pavilion terrace (second from the top): a glass tasting pavilion - six black-metal columns, a stone
  roof slab with planted boxes on top and a lit invented name on the front fascia, full glass back and side
  walls with black mullions, open colonnade front facing downhill; inside, a stone bar counter with a dark
  top, brass foot rail, back-bar shelves of standing bottles against the glass, seven bar stools, upright
  barrels at the counter ends, two round tasting tables with chairs; on the deck in front, four lounge
  chairs facing the view with side tables, two umbrellas, round tables in the side bays, festoon lights on
  dark poles, and a glass balustrade along the front edge (stair gap left open);
- the other three terraces: soil strips with trellised vine rows (posts, two wire lines, vine trunks and
  leaf clusters, broken at the central path), a stepping-slab path, and small olive trees;
- stone stairs with cheek walls link terrace to terrace down the central path.
Point lights cast no shadows; two per site (one in the pavilion, one over the deck).

Where (found at run time, nothing guessed in advance):
- Blocks of the slope and southern districts (`outskirts_plan.district_blocks`): hillside first (the city's
  terraced slope district, where job 117 already put vineyard terraces), then the southern ring rows
  (oldtown, sports, cinema, resort), then south and southwest. `Clearance` skips every built block, so a
  villa, a job 117 vineyard or an earlier hangout piece is never touched.
- For each block the downhill direction is measured, not assumed: ground averaged 18 m east, west, north
  and south of the block centre picks the facing (local +lx runs downhill, +ly runs along the contour).
  The footprint (56 m downhill x 54 m along the contour) stays inside the block's EDGE_KEEP interior.
- A block qualifies only if traced ground is dry land at all 98 footprint samples, ground varies at most
  8 m within any one terrace band, and the four terrace tops (band highest ground + 30 cm) step down at
  least 70 cm each and at least 3 m in total - a real slope a stair can climb. A quick `blocked_by` probe
  at the centre, then the full `Clearance.is_clear` on the whole footprint box, pass before anything is
  queued, and the centre and footprint corners sit outside the River Walk keep-out. Skips are logged and
  the search moves on. At most 3 sites are built.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with ptvbx_, and nothing else. It
  never moves, hides, re-materials or deletes anything it did not make. Its "Removes" is nothing; it hides
  nothing. Materials are all loaded and checked before anything is destroyed.
- Every footprint is checked with city_clear.Clearance.is_clear before anything is placed for that site and
  claimed afterwards. Terrace heights come from traced ground only (`clear.ground`), never a guessed
  height. Repeated parts are instanced (one ISM actor per part, mesh and material).
- Units are centimetres, z is up. No two surfaces share a height over the same ground. No people, no real
  brands, invented names only, no browns on furniture.

Run in the live editor (PC session only):
    py "Scripts/par_terrace_vineyard_bars.py"
Log: par_terrace_vineyard_bars.txt next to this script.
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

P = "ptvbx_"
FOLDER = "City/Paradise/VineyardBars"

WATER_Z = -3750.0
MAXB = 3
DISTRICT_ORDER = ("hillside", "oldtown", "sports", "south", "southwest", "cinema", "resort")

LX0, LX1 = -2800.0, 2800.0      # footprint downhill (+lx) and uphill limits, cm
LYH = 2700.0                    # footprint half-width along the contour (+ly)
BANDS = ((-2800.0, -2000.0), (-2000.0, 600.0), (600.0, 1700.0), (1700.0, 2800.0))   # terraces T1..T4
PAVILION_BAND = 1               # terrace index carrying the pavilion (its top is the site datum F); the band is deep so the stair from T1 lands clear behind the pavilion
SAMPLE_LX = tuple(-2600.0 + 400.0 * i for i in range(14))    # -2600 .. 2600
SAMPLE_LY = (-2400.0, -1600.0, -800.0, 0.0, 800.0, 1600.0, 2400.0)
FOUND_BELOW = 100.0             # foundations start this far under the lowest sampled ground
TOP_ABOVE = 30.0                # terrace top sits this far over its band's highest traced ground
BAND_SPREAD_MAX = 800.0         # allowed ground variation within one terrace band, cm
STEP_MIN = 70.0                 # each terrace steps down at least this far (a stair-able retaining edge)
DROP_MIN = 300.0                # total fall across the site: a real slope, not a flat lot

# Pavilion (z relative to the pavilion terrace top F): footprint lx is set per site in build_pavilion -
# back glass starts 260 cm past the T1 stair landing, front is 1150 cm downhill of that, so the pavilion
# never sits on the stair run. PYH is its half width along ly.
PYH = 1500.0                    # pavilion half width along ly
PAV_DEPTH = 1150.0
ROOF_Z0, ROOF_Z1 = 340.0, 368.0
VINE_ROWS = ((-2600.0, -2250.0), (), (950.0, 1400.0), (2050.0, 2500.0))   # soil-strip centre lx per terrace
ENTRY_DROP_MAX = 420.0          # max T1->T2 drop: the stair run must leave room for the pavilion behind it

NAMES = ["TERRA SOLANA", "VITE LUNA", "CASA DEL SOL"]

# Existing materials only (builders copied/adapted from par_wine_caves.py under this job's prefix).
# Every path below was checked under unreal/Content on this branch. A missing one stops the run before
# anything is destroyed (RULES checklist item 8).
MATS = {
    "stone": "/Game/City/Plazas/M_PLZ_Stone",
    "stonelight": "/Game/City/Storefronts/M_SF_StoneLight",
    "stonedark": "/Game/City/Plazas/M_PLZ_StoneDark",
    "darkstone": "/Game/City/RealBuildings/M_RB_DarkStone",
    "limestone": "/Game/City/RealBuildings/M_RBT_Limestone",
    "granite": "/Game/City/RealBuildings/M_RB_PathGranite",
    "concrete": "/Game/City/Plazas/M_PLZ_Concrete",
    "darkmetal": "/Game/City/Plazas/M_PLZ_DarkMetal",
    "glass": "/Game/City/Storefronts/M_SF_Glass",
    "blackmetal": "/Game/City/Storefronts/M_SF_BlackMetal",
    "steel": "/Game/City/StreetLife/M_Lifex_BrushedSteel",
    "brass": "/Game/City/Storefronts/M_SF_BrassGold",
    "navy": "/Game/City/Storefronts/M_SF_PlasterNavy",
    "cream": "/Game/City/StreetLife/M_Lifex_UmbCream",
    "umbnavy": "/Game/City/StreetLife/M_Lifex_UmbNavy",
    "leaf": "/Game/City/StreetLife/M_Lifex_Leaf",
    "leafb": "/Game/City/StreetLife/M_Lifex_LeafA",
    "vine": "/Game/City/StreetLife/M_Lifex_LeafB",
    "bark": "/Game/City/StreetLife/M_Lifex_Bark",
    "soil": "/Game/City/StreetLife/M_Lifex_Soil",
    "planter": "/Game/City/StreetLife/M_Lifex_PlanterStone",
    "bulb": "/Game/City/StreetLife/M_Lifex_BulbWarm",
    "bottle": "/Game/City/Storefronts/M_SF_Bottle",
    "candle": "/Game/City/StreetLife/M_Lifex_Candle",
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

M = {}
LOG = []
COUNT = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only; anything missing stops the run before any destroy."""
    for key, path in MATS.items():
        if not eal.does_asset_exist(path):
            raise RuntimeError(f"required material missing ({key}): {path}")
        mat = unreal.load_asset(path)
        if mat is None:
            raise RuntimeError(f"material failed to load ({key}): {path}")
        M[key] = mat
    if not eal.does_asset_exist(TEXT_MAT):
        raise RuntimeError(f"required asset missing: {TEXT_MAT}")
    log(f"materials: {len(M)} existing assets loaded, none created; text material present")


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
    a.set_actor_label(P + label)   # first: a failure below still leaves a ptvbx_ actor to clean up next run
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
    for _m in comp.get_materials():                                   # Map Check: ISM use flagged, or it warns
        if _m is not None:
            base = _m.get_base_material()
            if base is not None and base.get_path_name() not in _flagged:
                _flagged.add(base.get_path_name())
                try:
                    mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
                except Exception as e:  # noqa: BLE001
                    log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


NO_SHADOW = ("bulb", "glass")


class Batch:
    """Queues instances by (part label, mesh, material key). flush() makes one ISM actor per queue.
    NOTE: box/cyl/ell all take centre z plus full sizes; frames convert z0..z1 to centres."""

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
    a.set_actor_label(P + label)   # first: a failure below still leaves a ptvbx_ actor to clean up next run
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
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    a.set_actor_label(P + label)   # first: a failure below still leaves a ptvbx_ actor to clean up next run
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


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward downhill, ly left) on an object at (ox, oy) turned yaw, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward (downhill, out of the pavilion front), ly left, oz the pavilion terrace
    top (absolute z). Parts take z0..z1 as heights relative to oz (negative buries below it)."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A cylinder centred at (lx, ly, zc rel. datum); pitch 90 lays it along local x, yaw 90 + pitch 90 along ly."""
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz, self.yaw + yaw)


# ------------------------------------------------------------------ site search
def dry(z):
    """True when a traced ground height is real dry land well over the water."""
    return z is not None and z > WATER_Z + 60.0


def downhill_yaw(clear, cx, cy):
    """The cardinal heading (0 east, 90 north, 180 west, 270 south) with the lowest sampled ground at 18 m
    out, averaged over three points each side. Returns (yaw, centre_z) or (None, None)."""
    zc = clear.ground(cx, cy)
    if not dry(zc):
        return None, None
    best = None
    for yaw, (dx, dy) in ((0.0, (1.0, 0.0)), (90.0, (0.0, 1.0)), (180.0, (-1.0, 0.0)), (270.0, (0.0, -1.0))):
        px, py = -dy, dx                    # perpendicular, for the side samples
        zs = []
        for off in (-1000.0, 0.0, 1000.0):
            z = clear.ground(cx + dx * 1800.0 + px * off, cy + dy * 1800.0 + py * off)
            if not dry(z):
                zs = None
                break
            zs.append(z)
        if zs is None:
            continue
        avg = sum(zs) / len(zs)
        if best is None or avg < best[0]:
            best = (avg, yaw)
    if best is None:
        return None, None
    return best[1], zc


def band_of(lx):
    for i, (a, b) in enumerate(BANDS):
        if a <= lx < b:
            return i
    return len(BANDS) - 1


def evaluate(clear, block):
    """Full site test for one outskirts block. Returns a plan dict, or None (the skip reason is logged)."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    yaw, zc = downhill_yaw(clear, cx, cy)
    if yaw is None:
        log(f"skip {block}: no dry ground at the centre or on a downhill sample")
        return None
    corners = [rel(cx, cy, yaw, lx, ly) for lx in (LX0, LX1) for ly in (-LYH, LYH)]
    for (px, py) in [(cx, cy)] + corners:
        if RWK.rw_keepout(px, py):
            log(f"skip {block} at ({cx:.0f}, {cy:.0f}): inside the River Walk keep-out")
            return None
    # Quick probe before the 98 band traces: a built block usually blocks its own centre box.
    hx = (abs(math.cos(math.radians(yaw))) * (LX1 - LX0) + abs(math.sin(math.radians(yaw))) * 2 * LYH) / 2.0
    hy = (abs(math.sin(math.radians(yaw))) * (LX1 - LX0) + abs(math.cos(math.radians(yaw))) * 2 * LYH) / 2.0
    why = clear.blocked_by(cx - hx, cx + hx, cy - hy, cy + hy, zc - 300.0, zc + 1500.0)
    if why is not None:
        log(f"skip {block} at ({cx:.0f}, {cy:.0f}): blocked by {why}")
        return None
    # Footprint samples: dry land everywhere, level enough within each terrace band.
    band_zs = [[] for _ in BANDS]
    misses = 0
    for lx in SAMPLE_LX:
        for ly in SAMPLE_LY:
            sx, sy = rel(cx, cy, yaw, lx, ly)
            z = clear.ground(sx, sy)
            if not dry(z):
                misses += 1
            else:
                band_zs[band_of(lx)].append(z)
    if misses:
        log(f"skip {block} at ({cx:.0f}, {cy:.0f}): {misses}/{len(SAMPLE_LX) * len(SAMPLE_LY)} "
            f"samples water or no ground")
        return None
    tops = []
    for i, zs in enumerate(band_zs):
        spread = max(zs) - min(zs)
        if spread > BAND_SPREAD_MAX:
            log(f"skip {block} at ({cx:.0f}, {cy:.0f}): ground varies {spread:.0f} cm in terrace band {i + 1}, "
                f"too rough for a level terrace")
            return None
        tops.append(max(zs) + TOP_ABOVE)
    drops = [tops[i] - tops[i + 1] for i in range(len(BANDS) - 1)]
    if min(drops) < STEP_MIN:
        log(f"skip {block} at ({cx:.0f}, {cy:.0f}): terrace steps {['%.0f' % d for d in drops]} cm, "
            f"need every step of at least {STEP_MIN:.0f} cm downhill")
        return None
    if tops[0] - tops[-1] < DROP_MIN:
        log(f"skip {block} at ({cx:.0f}, {cy:.0f}): total fall {tops[0] - tops[-1]:.0f} cm is under "
            f"{DROP_MIN:.0f} cm, not a slope")
        return None
    if drops[0] > ENTRY_DROP_MAX:
        log(f"skip {block} at ({cx:.0f}, {cy:.0f}): upper terrace steps down {drops[0]:.0f} cm into the "
            f"pavilion terrace, too steep for the stair run plus pavilion to fit behind it")
        return None
    floor = tops[PAVILION_BAND]
    zlo = min(min(zs) for zs in band_zs) - FOUND_BELOW
    return {"block": block, "x": cx, "y": cy, "yaw": yaw, "F": floor,
            "tops_rel": [t - floor for t in tops], "found_rel": zlo - floor, "zlo": zlo}


# ------------------------------------------------------------------ small parts (z rel. datum)
def candle(f, lx, ly, zbase, h=14.0, r=4.0):
    """A candle in a brass holder: wax body and an emissive flame (no real light per candle)."""
    f.cyl("cnd_holder", "brass", lx, ly, zbase, zbase + 2.5, r * 1.5)
    f.cyl("cnd_wax", "candle", lx, ly, zbase + 2.5, zbase + 2.5 + h, r)
    f.ell("cnd_flame", "bulb", lx, ly, zbase + h + 6.5, 2.2, 2.2, 4.5)
    bump("candles")


def bottle(f, lx, ly, z0):
    """A wine bottle standing on z0: dark body and a short neck."""
    f.cyl("btl_body", "bottle", lx, ly, z0, z0 + 26.0, 6.0)
    f.cyl("btl_neck", "bottle", lx, ly, z0 + 26.0, z0 + 37.0, 2.2)
    bump("bottles")


def glass(f, lx, ly, z0):
    """A small wine glass standing on z0."""
    f.cyl("gls_cup", "glass", lx, ly, z0 + 3.0, z0 + 11.0, 3.2)
    f.cyl("gls_stem", "glass", lx, ly, z0, z0 + 3.0, 1.2)


def barrel_upright(f, tag, lx, ly, z0):
    """An upright barrel: a bulging dark stave drum in five segments (narrow ends, wide middle),
    three steel hoops at the joints, and a dark lid."""
    for (za, zb, r) in ((0.0, 17.0, 24.0), (17.0, 34.0, 30.0), (34.0, 51.0, 33.0),
                        (51.0, 68.0, 30.0), (68.0, 85.0, 24.0)):
        f.cyl(f"{tag}_stave", "darkmetal", lx, ly, z0 + za, z0 + zb, r)
    f.cyl(f"{tag}_hoop_a", "steel", lx, ly, z0 + 14.0, z0 + 20.0, 28.0)
    f.cyl(f"{tag}_hoop_b", "steel", lx, ly, z0 + 65.0, z0 + 71.0, 28.0)
    f.cyl(f"{tag}_hoop_c", "steel", lx, ly, z0 + 3.0, z0 + 9.0, 25.5)
    f.cyl(f"{tag}_lid", "blackmetal", lx, ly, z0 + 85.0, z0 + 90.0, 24.0)
    bump("barrels")


def planter_shrub(f, tag, lx, ly, z0, along_x=False):
    """A rectangular stone planter with soil (3 cm proud of the rim) and a multi-cluster shrub.
    along_x turns the long axis (site sy) to run along site lx."""
    if along_x:
        g = f.sub(lx, ly, 90.0)
        planter_shrub(g, tag, 0.0, 0.0, z0)
        return
    f.box(f"{tag}_pot", "planter", lx, ly, z0, z0 + 55.0, 130.0, 320.0)
    f.box(f"{tag}_soil", "soil", lx, ly, z0 + 41.0, z0 + 58.0, 114.0, 304.0)
    f.ell(f"{tag}_bush_a", "leaf", lx, ly - 80.0, z0 + 100.0, 62.0, 72.0, 42.0)
    f.ell(f"{tag}_bush_b", "leafb", lx + 18.0, ly + 70.0, z0 + 92.0, 50.0, 58.0, 34.0)
    f.ell(f"{tag}_bush_c", "leaf", lx - 14.0, ly + 10.0, z0 + 112.0, 44.0, 50.0, 30.0)


def small_olive(f, tag, lx, ly, z0, s=1.0):
    """A small olive tree: bark trunk, two leaning limbs, silvery-green canopy clusters."""
    f.cyl(f"{tag}_trunk", "bark", lx, ly, z0, z0 + 170.0 * s, 9.0 * s)
    f.rod(f"{tag}_limb", "bark", lx + 28.0 * s, ly + 18.0 * s, z0 + 185.0 * s, 80.0 * s, 5.0 * s,
          yaw=30.0, pitch=42.0)
    f.rod(f"{tag}_limb", "bark", lx - 26.0 * s, ly - 20.0 * s, z0 + 182.0 * s, 76.0 * s, 5.0 * s,
          yaw=-140.0, pitch=45.0)
    f.ell(f"{tag}_can_a", "leafb", lx, ly, z0 + 245.0 * s, 105.0 * s, 95.0 * s, 62.0 * s)
    f.ell(f"{tag}_can_b", "leaf", lx + 52.0 * s, ly - 30.0 * s, z0 + 218.0 * s, 62.0 * s, 55.0 * s, 42.0 * s)
    f.ell(f"{tag}_can_c", "leaf", lx - 48.0 * s, ly + 34.0 * s, z0 + 224.0 * s, 58.0 * s, 52.0 * s, 40.0 * s)
    bump("olive trees")


def umbrella(f, tag, lx, ly, ztop, mk):
    """A terrace umbrella standing beside a table: pole, flattened canopy and a steel finial."""
    f.cyl(f"{tag}_pole", "blackmetal", lx, ly, ztop, ztop + 240.0, 3.5)
    f.cyl(f"{tag}_base", "blackmetal", lx, ly, ztop, ztop + 7.0, 22.0)
    f.ell(f"{tag}_canopy", mk, lx, ly, ztop + 241.0, 185.0, 185.0, 24.0)
    f.cyl(f"{tag}_finial", "steel", lx, ly, ztop + 263.0, ztop + 275.0, 4.0)
    bump("umbrellas")


def festoon(f, tag, corners, ztop=0.0):
    """Dark poles at corners with sagging lit wires between consecutive pairs (a closed loop)."""
    for (lx, ly) in corners:
        f.cyl(f"{tag}_pole", "blackmetal", lx, ly, ztop, ztop + 320.0, 4.5)
        f.box(f"{tag}_cap", "bulb", lx, ly, ztop + 320.0, ztop + 328.0, 10.0, 10.0)
    for k in range(len(corners)):
        p0, p1 = corners[k], corners[(k + 1) % len(corners)]
        span = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        n = max(4, int(span / 90.0))
        prev = None
        for i in range(n + 1):
            t = i / float(n)
            sag = 45.0 * 4.0 * t * (1.0 - t)
            p = (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t, ztop + 320.0 - sag)
            if prev is not None:
                mx, my, mz = (prev[0] + p[0]) / 2.0, (prev[1] + p[1]) / 2.0, (prev[2] + p[2]) / 2.0
                ln = math.hypot(p[0] - prev[0], p[1] - prev[1])
                ang = math.degrees(math.atan2(p[1] - prev[1], p[0] - prev[0]))
                f.box(f"{tag}_wire", "blackmetal", mx, my, mz - 1.5, mz + 1.5, ln + 4.0, 2.0, yaw=ang)
            if 0 < i < n and i % 2 == 0:
                f.box(f"{tag}_bulb", "bulb", p[0], p[1], p[2] - 12.0, p[2] - 4.0, 7.0, 7.0)
            prev = p


def vine_row(f, tag, lx, z0, rng):
    """One trellis row along the contour (site ly) on a soil strip at site lx, standing on z0.
    A gap is left at the central stair path (|ly| < 380) so the path stays walkable."""
    g = f.sub(lx, 0.0, 90.0)            # sub-frame +x runs along the site's ly (the contour)
    length = 4800.0
    for k in range(17):
        px = -length / 2.0 + k * 300.0
        if abs(px) < 380.0:
            continue
        g.box(f"{tag}_post", "blackmetal", px, 0.0, z0, z0 + 190.0, 10.0, 10.0)
    for s in (1.0, -1.0):               # gate posts carry the wire ends at the path gap
        g.box(f"{tag}_post", "blackmetal", s * 395.0, 0.0, z0, z0 + 190.0, 10.0, 10.0)
    for s in (1.0, -1.0):               # two wire lines, broken at the path gap
        seg_c = s * (380.0 + (length / 2.0 - 380.0) / 2.0)
        seg_l = length / 2.0 - 380.0
        g.rod(f"{tag}_wire", "blackmetal", seg_c, 0.0, z0 + 150.0, seg_l, 1.6, pitch=90.0)
        g.rod(f"{tag}_wire", "blackmetal", seg_c, 0.0, z0 + 185.0, seg_l, 1.6, pitch=90.0)
    for k in range(17):                 # vine trunks, offset from the posts
        px = -length / 2.0 + 120.0 + k * 300.0
        if px > length / 2.0 or abs(px) < 380.0:
            continue
        g.cyl(f"{tag}_trunk", "bark", px, 0.0, z0, z0 + 70.0, 4.0)
    m = int(length / 90.0)
    for k in range(m):
        px = -length / 2.0 + (k + 0.5) * (length / m)
        if abs(px) < 380.0:
            continue
        mk = ("vine", "leaf", "leafb")[rng.randrange(3)]
        g.ell(f"{tag}_leaf", mk, px + rng.uniform(-18.0, 18.0), rng.uniform(-30.0, 30.0),
              z0 + rng.uniform(90.0, 185.0), rng.uniform(36.0, 58.0), rng.uniform(30.0, 50.0),
              rng.uniform(34.0, 52.0))
    bump("vine rows")


def stairs(f, tag, boundary, z_hi, z_lo):
    """Stone steps in the central gap from the upper terrace surface down into the lower terrace."""
    drop = z_hi - z_lo
    if drop < 40.0:
        return
    n = max(2, int(math.ceil(drop / 18.0)) - 1)
    riser = drop / (n + 1.0)
    run = 30.0
    for i in range(n):
        top = z_hi - (i + 1) * riser
        lx = boundary + (i + 0.5) * run
        f.box(f"{tag}_tread", "granite", lx, 0.0, z_lo, top, run, 440.0)
        for s in (1.0, -1.0):
            f.box(f"{tag}_cheek", "stone", lx, s * 232.0, z_lo, top + 30.0, run, 24.0)


def lounger(f, tag, lx, ly):
    """A lounge chair facing +lx (downhill, to the view): cream seat, stepped reclined back,
    navy back pads, black-metal legs and armrests. Stands on the frame datum."""
    for dx in (-45.0, 45.0):
        for dy in (-24.0, 24.0):
            f.box(f"{tag}_leg", "blackmetal", lx + dx, ly + dy, 0.0, 38.0, 6.0, 6.0)
    f.box(f"{tag}_seat", "cream", lx, ly, 38.0, 50.0, 115.0, 62.0)
    f.box(f"{tag}_cushion", "navy", lx + 8.0, ly, 50.0, 57.0, 95.0, 54.0)
    # Stepped backrest rising behind the seat (-lx side), each slat 10 cm further back as it climbs.
    f.box(f"{tag}_back1", "cream", lx - 60.0, ly, 50.0, 82.0, 14.0, 62.0)
    f.box(f"{tag}_back2", "cream", lx - 70.0, ly, 82.0, 114.0, 14.0, 62.0)
    f.box(f"{tag}_back3", "cream", lx - 80.0, ly, 114.0, 146.0, 14.0, 62.0)
    f.box(f"{tag}_pad1", "navy", lx - 50.0, ly, 56.0, 76.0, 8.0, 54.0)
    f.box(f"{tag}_pad2", "navy", lx - 60.0, ly, 88.0, 108.0, 8.0, 54.0)
    f.box(f"{tag}_pad3", "navy", lx - 70.0, ly, 120.0, 140.0, 8.0, 54.0)
    for s in (1.0, -1.0):
        f.box(f"{tag}_arm", "blackmetal", lx + 6.0, ly + s * 35.0, 62.0, 68.0, 105.0, 8.0)
        f.box(f"{tag}_armsup", "blackmetal", lx + 48.0, ly + s * 35.0, 38.0, 62.0, 6.0, 6.0)
    bump("lounge chairs")


def side_table(f, tag, lx, ly):
    """A small round side table between loungers, with a bottle, a glass and a candle on top."""
    f.cyl(f"{tag}_top", "stonelight", lx, ly, 55.0, 61.0, 30.0)
    f.cyl(f"{tag}_ped", "blackmetal", lx, ly, 5.0, 55.0, 4.0)
    f.cyl(f"{tag}_foot", "blackmetal", lx, ly, 0.0, 5.0, 18.0)
    bottle(f, lx + 8.0, ly - 6.0, 61.0)
    glass(f, lx - 10.0, ly + 8.0, 61.0)
    candle(f, lx + 2.0, ly + 14.0, 61.0, h=11.0, r=3.4)


def round_table(f, tag, lx, ly, with_chairs=True):
    """A round stone tasting table with settings, a bottle, a glass and a candle; four chairs
    facing it (each chair in its own sub-frame turned to the table centre)."""
    f.cyl(f"{tag}_top", "stonelight", lx, ly, 70.0, 76.0, 58.0)
    f.cyl(f"{tag}_ped", "blackmetal", lx, ly, 6.0, 70.0, 7.0)
    f.cyl(f"{tag}_foot", "blackmetal", lx, ly, 0.0, 6.0, 30.0)
    for (px, py) in ((36.0, 0.0), (-36.0, 0.0), (0.0, 36.0), (0.0, -36.0)):
        f.cyl(f"{tag}_plate", "limestone", lx + px, ly + py, 76.0, 78.5, 11.0)
    bottle(f, lx + 14.0, ly + 14.0, 76.0)
    glass(f, lx - 18.0, ly - 10.0, 76.0)
    candle(f, lx - 12.0, ly + 20.0, 76.0, h=11.0, r=3.4)
    if with_chairs:
        for a in (0.0, 90.0, 180.0, 270.0):
            g = f.sub(lx, ly, a)
            g.box(f"{tag}_seat", "cream", 105.0, 0.0, 42.0, 50.0, 46.0, 46.0)
            g.box(f"{tag}_backr", "blackmetal", 126.0, 0.0, 42.0, 96.0, 6.0, 46.0)
            g.box(f"{tag}_backpad", "navy", 121.0, 0.0, 56.0, 88.0, 4.0, 38.0)
            for sx in (86.0, 120.0):
                for sy in (-17.0, 17.0):
                    g.box(f"{tag}_cleg", "blackmetal", sx, sy, 0.0, 42.0, 4.0, 4.0)
    bump("round tables")


def bar_stool(f, tag, lx, ly):
    """A bar stool: cream round seat on a black-metal pedestal with a foot disc."""
    f.cyl(f"{tag}_seat", "cream", lx, ly, 72.0, 80.0, 26.0)
    f.cyl(f"{tag}_ped", "blackmetal", lx, ly, 5.0, 72.0, 5.0)
    f.cyl(f"{tag}_foot", "blackmetal", lx, ly, 0.0, 5.0, 19.0)
    bump("bar stools")


# ------------------------------------------------------------------ terraces and pavilion
def build_terraces(f, plan):
    """The four stepped platforms: stone foundations from under the lowest traced ground, a concrete
    slab and granite cap per terrace (tops at the planned levels, which step downhill). The pavilion
    terrace gets stone pavers with 3 cm joints; the vine terraces get soil strips and vine rows."""
    found = plan["found_rel"]
    tops = plan["tops_rel"]
    for i, (a, b) in enumerate(BANDS):
        t = tops[i]
        cx = (a + b) / 2.0
        dep = b - a
        f.box(f"found_t{i + 1}", "stone", cx, 0.0, found, t - 35.0, dep, 2 * LYH)
        f.box(f"slab_t{i + 1}", "concrete", cx, 0.0, t - 35.0, t - 8.0, dep, 2 * LYH)
        if i == PAVILION_BAND:
            f.box(f"cap_t{i + 1}", "granite", cx, 0.0, t - 8.0, t - 5.0, dep, 2 * LYH)
            nx, ny = 9, 18
            for ii in range(nx):
                for jj in range(ny):
                    f.boxc("deck_paver", "stonelight", a + (ii + 0.5) * dep / nx,
                           -LYH + (jj + 0.5) * 2 * LYH / ny, t - 2.5,
                           dep / nx - 3.0, 2 * LYH / ny - 3.0, 5.0)
        else:
            f.box(f"cap_t{i + 1}", "granite", cx, 0.0, t - 8.0, t, dep, 2 * LYH)
            for row_lx in VINE_ROWS[i]:
                for s in (1.0, -1.0):
                    seg_c = s * (300.0 + (2550.0 - 300.0) / 2.0)
                    f.box("soil_strip", "soil", row_lx, seg_c, t, t + 8.0, 300.0, 2550.0 - 300.0)
    bump("terraces")


def build_vine_terraces(f, plan, rng):
    """Vine rows on their soil strips, the central stepping path, cap strips on the front edges and
    small olive trees - everything except the pavilion terrace dressing."""
    tops = plan["tops_rel"]
    for i, (a, b) in enumerate(BANDS):
        if i == PAVILION_BAND:
            continue
        t = tops[i]
        for row_lx in VINE_ROWS[i]:
            vine_row(f, f"vine_t{i + 1}", row_lx, t + 8.0, rng)
        # Stepping-slab path down the central gap, clear of the stair tread run at the uphill edge.
        lx = a + 420.0
        while lx < b - 120.0:
            f.boxc("path_slab", "granite", lx, 0.0, t + 3.5, 150.0, 380.0, 6.0)
            lx += 180.0
        # Limestone cap strip along the downhill front edge, split at the stair gap.
        if i < len(BANDS) - 1:
            for s in (1.0, -1.0):
                seg_c = s * (260.0 + (LYH - 260.0) / 2.0)
                f.box(f"frontcap_t{i + 1}", "limestone", b - 25.0, seg_c, t, t + 12.0,
                      50.0, LYH - 260.0)
        # Olive trees flanking the path, midway between the two vine rows (clear of both soil strips).
        for s in (1.0, -1.0):
            small_olive(f, f"olive_t{i + 1}", (VINE_ROWS[i][0] + VINE_ROWS[i][1]) / 2.0, s * 520.0, t, s=1.15)
    # Stairs between terraces down the central path.
    for i in range(len(BANDS) - 1):
        stairs(f, f"stair_t{i + 1}", BANDS[i][1], tops[i], tops[i + 1])
    bump("vine terraces")


def glass_wall_x(f, tag, lx_wall, ly0, ly1):
    """A glass wall running along ly at fixed lx (the pavilion back): panes, mullions and rails."""
    f.box(f"{tag}_pane", "glass", lx_wall, (ly0 + ly1) / 2.0, 15.0, 300.0, 8.0, ly1 - ly0)
    f.box(f"{tag}_railb", "blackmetal", lx_wall, (ly0 + ly1) / 2.0, 7.0, 15.0, 14.0, ly1 - ly0)
    f.box(f"{tag}_railt", "blackmetal", lx_wall, (ly0 + ly1) / 2.0, 300.0, 308.0, 14.0, ly1 - ly0)
    n = max(2, int((ly1 - ly0) / 730.0) + 1)
    for k in range(n + 1):
        ly = ly0 + (ly1 - ly0) * k / float(n)
        f.box(f"{tag}_mull", "blackmetal", lx_wall, ly, 15.0, 300.0, 12.0, 10.0)


def glass_wall_y(f, tag, ly_wall, lx0, lx1):
    """A glass wall running along lx at fixed ly (a pavilion side), same construction."""
    f.box(f"{tag}_pane", "glass", (lx0 + lx1) / 2.0, ly_wall, 15.0, 300.0, lx1 - lx0, 8.0)
    f.box(f"{tag}_railb", "blackmetal", (lx0 + lx1) / 2.0, ly_wall, 7.0, 15.0, lx1 - lx0, 14.0)
    f.box(f"{tag}_railt", "blackmetal", (lx0 + lx1) / 2.0, ly_wall, 300.0, 308.0, lx1 - lx0, 14.0)
    n = max(2, int((lx1 - lx0) / 550.0) + 1)
    for k in range(n + 1):
        lx = lx0 + (lx1 - lx0) * k / float(n)
        f.box(f"{tag}_mull", "blackmetal", lx, ly_wall, 15.0, 300.0, 10.0, 12.0)


def build_pavilion(f, plan, name, site_idx):
    """The glass tasting pavilion on the datum terrace: columns, roof with sign and planters, glass
    back/side walls, bar counter with stools and back-bar bottles, tasting tables, and the deck in
    front with lounge chairs, side tables, umbrellas, festoon lights and a glass front balustrade."""
    a2, b2 = BANDS[PAVILION_BAND]
    # Pavilion sits past the T1 stair landing (same tread arithmetic as stairs()), never on the run.
    drop_in = plan["tops_rel"][0] - plan["tops_rel"][1]
    run_in = max(2, int(math.ceil(drop_in / 18.0)) - 1) * 30.0
    PX0 = a2 + run_in + 260.0
    PX1 = PX0 + PAV_DEPTH
    # Columns and roof beams.
    for lx in (PX0 + 40.0, (PX0 + PX1) / 2.0, PX1 - 40.0):
        for ly in (-(PYH - 40.0), 0.0, PYH - 40.0):
            if lx == (PX0 + PX1) / 2.0 and ly == 0.0:
                continue    # leave the middle of the room clear
            f.box("pav_col", "blackmetal", lx, ly, 0.0, ROOF_Z0, 18.0, 18.0)
    f.box("pav_beam_front", "blackmetal", PX1 - 40.0, 0.0, 300.0, ROOF_Z0, 20.0, 2 * (PYH - 40.0))
    for s in (1.0, -1.0):
        f.box(f"pav_beam_side{'p' if s > 0 else 'm'}", "blackmetal", (PX0 + PX1) / 2.0, s * (PYH - 40.0),
              300.0, ROOF_Z0, PX1 - PX0 - 80.0, 20.0)
    # Roof slab, under-front LED strip, sign on the front fascia, planted boxes on the roof.
    f.box("pav_roof", "stonelight", (PX0 + PX1) / 2.0, 0.0, ROOF_Z0, ROOF_Z1,
          PX1 - PX0 + 120.0, 2 * (PYH + 60.0))
    f.box("pav_led", "bulb", PX1 - 15.0, 0.0, 296.0, 300.0, 30.0, 2 * (PYH - 200.0))
    f.text("sign", name, PX1 + 72.0, 0.0, (ROOF_Z0 + ROOF_Z1) / 2.0, 44.0, (255, 230, 190))
    for ly in (-900.0, 0.0, 900.0):
        planter_shrub(f, "roofpl", (PX0 + PX1) / 2.0, ly, ROOF_Z1)
    # Glass back and side walls (front stays an open colonnade to the view).
    glass_wall_x(f, "pav_glassback", PX0 + 30.0, -(PYH - 40.0), PYH - 40.0)
    for s in (1.0, -1.0):
        glass_wall_y(f, f"pav_glassside{'p' if s > 0 else 'm'}", s * (PYH - 30.0), PX0 + 30.0, PX1 - 30.0)
    # Bar counter along the back glass, with stools in front and bottles behind the counter top.
    f.box("bar_body", "stone", PX0 + 350.0, 0.0, 0.0, 108.0, 300.0, 2300.0)
    f.box("bar_top", "blackmetal", PX0 + 350.0, 0.0, 108.0, 116.0, 340.0, 2400.0)
    f.rod("bar_rail", "brass", PX0 + 530.0, 0.0, 25.0, 2300.0, 3.0, yaw=90.0, pitch=90.0)
    for k in range(5):          # brackets tying the foot rail back to the counter body
        f.box(f"bar_railbr{k}", "blackmetal", PX0 + 515.0, -920.0 + k * 460.0, 20.0, 30.0, 50.0, 8.0)
    f.box("bar_backcab", "darkmetal", PX0 + 90.0, 0.0, 0.0, 95.0, 80.0, 2300.0)
    for zb in (148.0, 208.0):
        f.box("bar_shelf", "blackmetal", PX0 + 75.0, 0.0, zb, zb + 5.0, 70.0, 2200.0)
        for k in range(18):
            bottle(f, PX0 + 75.0, -1020.0 + k * 120.0, zb + 5.0)
    for k in range(14):
        bottle(f, PX0 + 90.0, -1010.0 + k * 155.0, 95.0)
    for k in range(7):
        ly = -1050.0 + k * 350.0
        bar_stool(f, f"stool{k}", PX0 + 580.0, ly)
        glass(f, PX0 + 480.0, ly + 40.0, 116.0)
    for s in (1.0, -1.0):
        barrel_upright(f, "barrel", PX0 + 350.0, s * 1310.0, 0.0)
    # Round tasting tables inside, either side of the room centre.
    round_table(f, "pav_table_a", PX0 + 850.0, -780.0)
    round_table(f, "pav_table_b", PX0 + 850.0, 780.0)
    # Deck in front: lounge chairs facing the view, side tables and umbrellas between them.
    umk = "cream" if site_idx % 2 == 0 else "umbnavy"
    for k, ly in enumerate((-1650.0, -550.0, 550.0, 1650.0)):
        lounger(f, f"lounge{k}", PX1 + 300.0, ly)
    for k, ly in enumerate((-1100.0, 0.0, 1100.0)):
        side_table(f, f"side{k}", PX1 + 300.0, ly)
    for s in (1.0, -1.0):
        umbrella(f, f"umb{'p' if s > 0 else 'm'}", PX1 + 190.0, s * 1100.0, 0.0, umk)
    # Round tables in the deck side bays, planters flanking the pavilion, walking slabs to the front stair.
    round_table(f, "deck_table_a", PX0 + 400.0, -2050.0)
    round_table(f, "deck_table_b", PX0 + 400.0, 2050.0)
    for s in (1.0, -1.0):
        planter_shrub(f, "deckpl", PX1 + 100.0, s * 1950.0, 0.0)
        planter_shrub(f, "deckpl2", PX0 + 300.0, s * 2380.0, 0.0, along_x=True)
    lx = PX1 + 150.0
    while lx < b2 - 120.0:
        f.boxc("deck_slab", "granite", lx, 0.0, 3.5, 150.0, 380.0, 6.0)
        lx += 180.0
    # Low stone parapets along the deck side edges with limestone caps.
    for s in (1.0, -1.0):
        f.box(f"deck_par{'p' if s > 0 else 'm'}", "stone", (a2 + b2) / 2.0, s * (LYH - 12.0),
              0.0, 55.0, b2 - a2, 24.0)
        f.box(f"deck_parcap{'p' if s > 0 else 'm'}", "limestone", (a2 + b2) / 2.0, s * (LYH - 12.0),
              55.0, 68.0, b2 - a2, 36.0)
    # Glass balustrade along the deck front edge over the drop, stair gap left open.
    for s in (1.0, -1.0):
        seg_c = s * (300.0 + (2620.0 - 300.0) / 2.0)
        seg_l = 2620.0 - 300.0
        f.box(f"railglass{'p' if s > 0 else 'm'}", "glass", b2 - 10.0, seg_c, 0.0, 105.0, 8.0, seg_l)
        f.box(f"railhand{'p' if s > 0 else 'm'}", "blackmetal", b2 - 10.0, seg_c, 105.0, 115.0, 16.0, seg_l)
        for k in range(4):
            ly = s * (420.0 + k * 720.0)
            f.box(f"railpost{'p' if s > 0 else 'm'}", "blackmetal", b2 - 10.0, ly, 0.0, 105.0, 12.0, 12.0)
    # Festoon lights over the deck and the pavilion light.
    festoon(f, "fest", [(a2 + 150.0, -2550.0), (a2 + 150.0, 2550.0), (b2 - 100.0, 2550.0), (b2 - 100.0, -2550.0)])
    f.light("pav_light", (PX0 + PX1) / 2.0, 0.0, 300.0, 1200.0, 3000.0)
    f.light("deck_light", PX1 + 300.0, 0.0, 280.0, 1000.0, 3200.0)
    bump("pavilions")


def build_site(b, plan, name, site_idx):
    """Queue one whole vineyard terrace bar (platforms, vine terraces, pavilion and deck)."""
    f = Frame(b, plan["x"], plan["y"], plan["F"], plan["yaw"])
    rng = random.Random(827000 + site_idx * 1000)
    build_terraces(f, plan)
    build_vine_terraces(f, plan, rng)
    build_pavilion(f, plan, name, site_idx)
    bump("sites")


# ------------------------------------------------------------------ run
def main():
    load_materials()
    clear = CC.Clearance(own_prefix=P, log=log)

    removed = 0
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
            removed += 1
    log(f"removed {removed} actors with prefix {P}")

    blocks = []
    for d in DISTRICT_ORDER:
        blocks.extend(OP.district_blocks(d))
    log(f"candidates: {len(blocks)} outskirts blocks in districts {', '.join(DISTRICT_ORDER)}")

    b = Batch()
    built = 0
    tried = 0
    for block in blocks:
        if built >= MAXB:
            break
        tried += 1
        plan = evaluate(clear, block)
        if plan is None:
            continue
        name = NAMES[built % len(NAMES)]
        corners = [rel(plan["x"], plan["y"], plan["yaw"], lx, ly)
                   for lx in (LX0, LX1) for ly in (-LYH, LYH)]
        x0 = min(c[0] for c in corners)
        x1 = max(c[0] for c in corners)
        y0 = min(c[1] for c in corners)
        y1 = max(c[1] for c in corners)
        z0 = plan["zlo"]
        z1 = plan["F"] + 700.0
        if not clear.is_clear(x0, x1, y0, y1, z0, z1, 50.0, what=f"{name} vineyard terrace bar ({block})"):
            continue
        build_site(b, plan, name, built)
        clear.claim(x0, x1, y0, y1, z0, z1)
        log(f"built {name} on block {block} at ({plan['x']:.0f}, {plan['y']:.0f}) facing {plan['yaw']:.0f} deg "
            f"(pavilion terrace {plan['F']:.0f}, terrace tops rel. {['%.0f' % t for t in plan['tops_rel']]}, "
            f"foundations from {plan['zlo']:.0f})")
        built += 1
    log(f"search: {tried} blocks tried, {built} vineyard terrace bar(s) built")

    b.flush()
    log(f"done: {built} vineyard terrace bars, {COUNT}")
    if not built:
        log("WARNING: no slope block passed every check this run; nothing was built")


try:
    main()
except Exception:
    log("ERROR")
    log(traceback.format_exc())
with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w") as fh:
    fh.write("\n".join(LOG) + "\n")
print("PAR_TERRACE_VINEYARD_BARS DONE")
