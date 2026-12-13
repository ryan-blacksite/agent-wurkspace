"""par_vineyard_hills: A vineyard on the far hills (job 708).

SWARM.md job table, row 708, word for word:
"| 708 | `par_vineyard_hills` | A vineyard on the far hills: rows of vines on terraces, a tasting house with a terrace, a barrel shed, olive trees on the paths | `pvntx_` | `City/Paradise/VineyardHills` |  | open |"

SWARM.md, "### Passes on 630-661 and paradise layer 5 (670-716, Dec 13)" (the section that governs this job),
word for word: "670-696 are photoreal passes on the 630-661 scripts, all written by Muse models, so SubQ Savant or Quinn take
them, never a Muse worker. 697-716 are add-only hangouts for every family, with the same rules as 650-669: own
prefix and folder, `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log where that
finds nothing, invented names, no people, no real brands, no browns on furniture, never Ryan's tower, clear of every
earlier job's pieces. The rideable ones (702 snorkel reef, 707 lagoon slides) must be usable: water
the user can swim in, a slide with a walkable launch. Anything in the bay stays clear of every boat lane. Every
RULES.md pass holds. No final pass."

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia. Tons of places to hang out
like clubs, bars, pubs, lounges rooftop views (like Athens!)..."

What it builds (label prefix pvntx_, folder City/Paradise/VineyardHills; engine shapes and existing materials
only, no new assets): ONE vineyard on a far-hills slope, found at run time. Five contour bands step down a real
slope, held by stone platforms with cap courses, retaining walls with caps and a central stair aisle:
- top band: a tasting house facing downhill over the vines - stone plinth, white walls built as pieces round
  their openings, warm-glass side windows with navy mullions proud of the glass, an open serving bay in the
  middle of the front colonnade, a serving counter with bottles and glasses, back-bar shelves with bottles,
  pendants, bar stools on the apron, a flat roof slab with a navy fascia carrying the lit invented name, a
  parapet and planted roof boxes. In front of the house: its paved terrace with two round parasol tables,
  chairs, planters and festoon lights.
- second band: a barrel shed - stone back and side walls left open at the front, dark-metal front posts, a
  flat roof slab with fascia, two rows of upright barrels inside, a work table with bottles and glasses, a
  hanging bulb string, and two barrel tables with stone tops on the apron outside.
- third, fourth and fifth bands: vine rows on soil strips - dark posts, two wire lines (broken at the central
  stair path), vine trunks and leaf clusters with colour variation, gaps left at the stair aisle.
- olive trees line both sides of the central stair path on the three vine bands and flank the house path:
  bark trunks with limbs, silvery-green canopies and small fruit dots.
- the front band ends in a frameless glass rail with a steel shoe across the downhill edge.
Materials stay in the city palette: white render, limestone, stone, granite, glass, dark metal, steel, navy,
cream and greens. No browns anywhere, barrels included (dark-stained stave drums in dark metal with steel
hoops, the hang_sports_r barrel-table precedent). Point lights cast no shadows; there are none outside the
tasting house, its terrace and the barrel shed.

Where (found at run time, nothing guessed in advance):
- Far-hills blocks of `outskirts_plan.district_blocks` in this order: the ring 2 hillside district first
  (the actual hills), then the ring 3 far districts estates, campus, fashion, market, music, lakeside, cinema
  and resort, then the far-west ring 2 districts techpark and gardens. Ring 1 is skipped on purpose: job 561
  (`par_wine_terraces`) already built its three wine terraces across the ring 1 outskirts, so a vineyard there
  would crowd built work; `Clearance` would skip its occupied blocks anyway.
- For each block the downhill direction is measured, not assumed: ground averaged at 18 m east, west, north
  and south of the block centre picks the facing (local +lx runs downhill and out over the vines, +ly runs
  along the contour). The footprint (56 m downhill x 54 m along the contour) stays inside the block's
  EDGE_KEEP interior (60 m x 60 m).
- A block qualifies only if traced ground is dry land at every sample (samples in the five bands plus the
  direction samples), each band falls 50..380 cm to the next downhill band (a walkable terrace step, so the
  stairs fit), and the ground varies at most 650 cm across any one band (the contour line is level enough to
  terrace). A quick `blocked_by` probe at the centre, then the full `Clearance.is_clear` on the whole
  footprint box, must both pass - that is what keeps a built block, a villa, an earlier paradise or hangout
  piece untouched - and the centre and footprint corners must sit outside the River Walk keep-out
  (`rw_keepout.py`, a safety belt; these blocks are far from it). Anything failing a test is skipped and
  logged, and the search moves to the next block. At most 1 site is built ("A vineyard").

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with pvntx_, and nothing else. It
  never moves, hides, re-materials or deletes anything it did not make. Its "Removes" is nothing; it hides
  nothing. Materials are all loaded and checked before anything is destroyed.
- Every footprint is checked with city_clear.Clearance.is_clear before anything is placed for the site and
  claimed afterwards. Deck heights come from traced ground only (`clear.ground`), never a guessed height.
  Repeated parts are instanced (one ISM actor per part, mesh and material).
- Units are centimetres, z is up. No people, no real brands, invented names only, no browns on furniture.

Run in the live editor (PC session only):
    py "Scripts/par_vineyard_hills.py"
Log: par_vineyard_hills.txt next to this script.
Model: Muse Spark 1.3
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

P = "pvntx_"
FOLDER = "City/Paradise/VineyardHills"

WATER_Z = -3750.0
MAXB = 1
# Far hills first (ring 2 hillside), then the far ring 3 districts, then the far-west ring 2 districts.
# Ring 1 is skipped on purpose: job 561 already built its wine terraces there.
DISTRICT_ORDER = ("hillside",
                  "estates", "campus", "fashion", "market", "music",
                  "lakeside", "cinema", "resort",
                  "techpark", "gardens")

LX0, LX1 = -2800.0, 2800.0      # footprint downhill (+lx) and uphill, cm
LYH = 2700.0                    # footprint half-width along the contour (+ly)
BAND_EDGES = ((-2800.0, -1400.0), (-1400.0, -280.0), (-280.0, 840.0),
              (840.0, 1960.0), (1960.0, 2800.0))  # house, shed, vines, vines, vines
SAMPLE_LX = (-2520.0, -2240.0, -1960.0, -1120.0, -840.0, -560.0, 0.0, 280.0, 560.0,
             1120.0, 1400.0, 1680.0, 2240.0, 2380.0, 2520.0)
SAMPLE_LY = (-2250.0, -1350.0, -450.0, 450.0, 1350.0, 2250.0)
AISLE = 190.0                   # half-width of the clear central stair aisle (ly)
FOUND_BELOW = 100.0             # foundations start this far under the lowest sampled ground
DROP_MIN, DROP_MAX = 50.0, 380.0   # allowed fall from one band to the next downhill band, cm
BAND_SPREAD_MAX = 650.0         # allowed ground variation across one contour band, cm

NAMES = ["VIGNA LONTANA"]

# Existing materials only. Every path below was checked under unreal/Content on this branch. A key with
# no loadable path stops the run before anything is destroyed (RULES checklist item 8).
MATS = {
    "render": ["/Game/City/RealBuildings/M_RBT_Render"],
    "limestone": ["/Game/City/RealBuildings/M_RBT_Limestone"],
    "stone": ["/Game/City/Plazas/M_PLZ_Stone"],
    "stonelight": ["/Game/City/Storefronts/M_SF_StoneLight"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete"],
    "granite": ["/Game/City/RealBuildings/M_RB_PathGranite"],
    "glass": ["/Game/City/Storefronts/M_SF_Glass"],
    "roofglass": ["/Game/City/Rooftops/M_Roof_Glass"],
    "warm": ["/Game/City/Shops/M_SHOP_WarmGlass"],
    "blackmetal": ["/Game/City/Storefronts/M_SF_BlackMetal"],
    "darkmetal": ["/Game/City/Plazas/M_PLZ_DarkMetal"],
    "steel": ["/Game/City/StreetLife/M_Lifex_BrushedSteel"],
    "navy": ["/Game/City/Storefronts/M_SF_PlasterNavy"],
    "cream": ["/Game/City/StreetLife/M_Lifex_UmbCream"],
    "umbcream": ["/Game/City/StreetLife/M_Lifex_UmbCream"],
    "umbnavy": ["/Game/City/StreetLife/M_Lifex_UmbNavy"],
    "leaf": ["/Game/City/StreetLife/M_Lifex_Leaf"],
    "leafb": ["/Game/City/StreetLife/M_Lifex_LeafA"],
    "vine": ["/Game/City/StreetLife/M_Lifex_LeafB"],
    "fruit": ["/Game/City/StreetLife/M_Lifex_FruitGreen"],
    "bark": ["/Game/City/StreetLife/M_Lifex_Bark"],
    "soil": ["/Game/City/StreetLife/M_Lifex_Soil"],
    "planter": ["/Game/City/StreetLife/M_Lifex_PlanterStone"],
    "bulb": ["/Game/City/StreetLife/M_Lifex_BulbWarm"],
    "wire": ["/Game/City/StreetLife/M_Lifex_Wire"],
    "bottle": ["/Game/City/Storefronts/M_SF_Bottle"],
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
    """Existing materials only; a key with nothing loadable stops the run before any destroy."""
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
    a.set_actor_label(P + label)   # first: a failure below still leaves a pvntx_ actor to clean up next run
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


NO_SHADOW = ("bulb", "warm")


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
    a.set_actor_label(P + label)   # first: a failure below still leaves a pvntx_ actor to clean up next run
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
    a.set_actor_label(P + label)   # first: a failure below still leaves a pvntx_ actor to clean up next run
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
    """A local offset (lx forward/downhill, ly left along the contour) on an object at (ox, oy) turned yaw,
    in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward (downhill, the view), ly left, z absolute. Parts take z0..z1."""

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

    def sub(self, lx, ly, yaw=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.yaw + yaw)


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


def evaluate(clear, block):
    """Full site test for one far-hills block. Returns a plan dict, or None (the skip reason is logged)."""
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
    # Quick probe before the band traces: a built block usually blocks its own centre box.
    hx = (abs(math.cos(math.radians(yaw))) * (LX1 - LX0) + abs(math.sin(math.radians(yaw))) * 2 * LYH) / 2.0
    hy = (abs(math.sin(math.radians(yaw))) * (LX1 - LX0) + abs(math.cos(math.radians(yaw))) * 2 * LYH) / 2.0
    why = clear.blocked_by(cx - hx, cx + hx, cy - hy, cy + hy, zc - 300.0, zc + 1500.0)
    if why is not None:
        log(f"skip {block} at ({cx:.0f}, {cy:.0f}): blocked by {why}")
        return None
    # Band samples in the downhill frame: dry land everywhere, level along each contour band, and a
    # walkable step down from band to band, so the terraces stand out of the slope, never buried in it.
    samples = {}
    misses = 0
    for lx in SAMPLE_LX:
        for ly in SAMPLE_LY:
            sx, sy = rel(cx, cy, yaw, lx, ly)
            z = clear.ground(sx, sy)
            samples[(lx, ly)] = z
            if not dry(z):
                misses += 1
    if misses:
        log(f"skip {block} at ({cx:.0f}, {cy:.0f}): {misses}/{len(SAMPLE_LX) * len(SAMPLE_LY)} samples water or no ground")
        return None
    tops, band_min, band_max = [], [], []
    for (lx0, lx1) in BAND_EDGES:
        zs = [samples[(lx, ly)] for lx in SAMPLE_LX if lx0 < lx < lx1 for ly in SAMPLE_LY]
        band_min.append(min(zs))
        band_max.append(max(zs))
        tops.append(max(zs) + 20.0)     # cap top: 20 cm over the highest traced ground in the band
    for k in range(4):
        drop = tops[k] - tops[k + 1]
        if not DROP_MIN <= drop <= DROP_MAX:
            log(f"skip {block} at ({cx:.0f}, {cy:.0f}): band {k + 1} drop {drop:.0f} cm is not a walkable "
                f"vineyard terrace step (ground does not fall steadily downhill here)")
            return None
    for k in range(5):
        spread = band_max[k] - band_min[k]
        if spread > BAND_SPREAD_MAX:
            log(f"skip {block} at ({cx:.0f}, {cy:.0f}): ground varies {spread:.0f} cm across band {k + 1}, "
                f"too uneven along the contour to terrace")
            return None
    return {"block": block, "x": cx, "y": cy, "yaw": yaw, "tops": tops,
            "zlo": min(band_min) - FOUND_BELOW, "zc": zc}


# ------------------------------------------------------------------ small builders
def stairs(f, tag, boundary, z_hi, z_lo):
    """Stone steps in the central aisle from the upper band surface (at boundary) down into the lower band."""
    drop = z_hi - z_lo
    if drop < 40.0:
        return
    n = max(2, int(math.ceil(drop / 18.0)) - 1)
    riser = drop / (n + 1.0)
    run = 30.0
    for i in range(n):
        top = z_hi - (i + 1) * riser
        lx = boundary + (i + 0.5) * run
        f.box(f"{tag}_tread", "granite", lx, 0.0, z_lo, top, run, 2 * AISLE - 40.0)
        for s in (1.0, -1.0):
            f.box(f"{tag}_cheek", "stone", lx, s * (AISLE - 6.0), z_lo, top + 30.0, run, 12.0)


def bottle(f, tag, lx, ly, z0):
    """A wine bottle standing on z0: dark body and a short neck."""
    f.cyl(f"{tag}_body", "bottle", lx, ly, z0, z0 + 26.0, 6.0)
    f.cyl(f"{tag}_neck", "bottle", lx, ly, z0 + 26.0, z0 + 37.0, 2.2)


def glass(f, tag, lx, ly, z0):
    """A small wine glass standing on z0."""
    f.cyl(f"{tag}_cup", "glass", lx, ly, z0 + 3.0, z0 + 11.0, 3.2)
    f.cyl(f"{tag}_stem", "glass", lx, ly, z0, z0 + 3.0, 1.2)


def barrel(f, tag, lx, ly, z0, as_table=False):
    """An upright barrel: a bulging dark stave drum in five segments (narrow ends, wide middle),
    three steel hoops at the joints, and a dark lid. As a table it carries a stone top disc instead."""
    for (za, zb, r) in ((0.0, 17.0, 24.0), (17.0, 34.0, 30.0), (34.0, 51.0, 33.0),
                        (51.0, 68.0, 30.0), (68.0, 85.0, 24.0)):
        f.cyl(f"{tag}_stave", "darkmetal", lx, ly, z0 + za, z0 + zb, r)
    f.cyl(f"{tag}_hoop_a", "steel", lx, ly, z0 + 14.0, z0 + 20.0, 28.0)
    f.cyl(f"{tag}_hoop_b", "steel", lx, ly, z0 + 65.0, z0 + 71.0, 28.0)
    f.cyl(f"{tag}_hoop_c", "steel", lx, ly, z0 + 3.0, z0 + 9.0, 25.5)
    if as_table:
        f.cyl(f"{tag}_tabletop", "stonelight", lx, ly, z0 + 85.0, z0 + 92.0, 48.0)
    else:
        f.cyl(f"{tag}_lid", "blackmetal", lx, ly, z0 + 85.0, z0 + 90.0, 24.0)
    bump("barrels")


def vine_row(f, tag, lx, z0, rng):
    """One trellis row along the contour (site ly) on a soil strip at site lx, standing on z0.
    A gap is left at the central stair path (|ly| < 380) so the aisle stays walkable."""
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
        g.rod(f"{tag}_wire", "wire", seg_c, 0.0, z0 + 150.0, seg_l, 1.6, pitch=90.0)
        g.rod(f"{tag}_wire", "wire", seg_c, 0.0, z0 + 185.0, seg_l, 1.6, pitch=90.0)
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


def olive_tree(f, tag, lx, ly, z0, rng, h=400.0):
    """An olive tree standing on z0 beside a path: a bark trunk with two limbs, a silvery-green
    canopy in three clusters, and small fruit dots. No planter: it grows out of the terrace soil."""
    trunk_h = h * 0.42
    f.cyl(f"{tag}_trunk", "bark", lx, ly, z0 - 10.0, z0 + trunk_h, 14.0)
    f.rod(f"{tag}_limb_a", "bark", lx + 18.0, ly, z0 + trunk_h + 24.0, 110.0, 7.0, pitch=38.0)
    f.rod(f"{tag}_limb_b", "bark", lx, ly - 18.0, z0 + trunk_h + 24.0, 110.0, 7.0, roll=-38.0)
    cz = z0 + trunk_h + 90.0
    f.ell(f"{tag}_canopy", "leafb", lx, ly, cz, 95.0 + rng.uniform(-12.0, 12.0),
          105.0 + rng.uniform(-12.0, 12.0), 62.0 + rng.uniform(-8.0, 8.0))
    f.ell(f"{tag}_canopy", "leaf", lx + 55.0, ly + 30.0, cz - 28.0, 62.0 + rng.uniform(-8.0, 8.0),
          70.0 + rng.uniform(-8.0, 8.0), 44.0 + rng.uniform(-6.0, 6.0))
    f.ell(f"{tag}_canopy", "leaf", lx - 52.0, ly - 34.0, cz - 20.0, 58.0 + rng.uniform(-8.0, 8.0),
          64.0 + rng.uniform(-8.0, 8.0), 40.0 + rng.uniform(-6.0, 6.0))
    for _ in range(6):
        f.ell(f"{tag}_fruit", "fruit", lx + rng.uniform(-80.0, 80.0), ly + rng.uniform(-85.0, 85.0),
              cz + rng.uniform(-45.0, 30.0), 5.0, 5.0, 5.0)
    bump("olive trees")


def round_table(f, tag, lx, ly, ztop, mk):
    """A round stone parasol table with four chairs and plate settings."""
    f.cyl(f"{tag}_top", "stonelight", lx, ly, ztop + 70.0, ztop + 76.0, 58.0)
    f.cyl(f"{tag}_ped", "blackmetal", lx, ly, ztop, ztop + 70.0, 7.0)
    f.cyl(f"{tag}_foot", "blackmetal", lx, ly, ztop, ztop + 6.0, 30.0)
    for a in (0.0, 90.0, 180.0, 270.0):
        g = f.sub(lx, ly, a)
        g.box(f"{tag}_seat", "cream", 105.0, 0.0, ztop + 42.0, ztop + 50.0, 46.0, 46.0)
        g.box(f"{tag}_backr", "blackmetal", 126.0, 0.0, ztop + 42.0, ztop + 96.0, 6.0, 46.0)
        g.box(f"{tag}_backpad", "navy", 121.5, 0.0, ztop + 56.0, ztop + 88.0, 4.0, 38.0)
        for sx in (88.0, 122.0):
            for sy in (-17.0, 17.0):
                g.box(f"{tag}_cleg", "blackmetal", sx, sy, ztop, ztop + 42.0, 4.0, 4.0)
    for (px, py) in ((36.0, 0.0), (-36.0, 0.0), (0.0, 36.0), (0.0, -36.0)):
        f.cyl(f"{tag}_plate", "render", lx + px, ly + py, ztop + 76.0, ztop + 78.5, 11.0)
    bottle(f, tag + "_bottle", lx + 14.0, ly + 14.0, ztop + 76.0)
    umbrella(f, tag + "_umb", lx, ly, ztop, mk)
    bump("round tables")


def umbrella(f, tag, lx, ly, ztop, mk):
    """A terrace umbrella standing beside a table: pole, flattened canopy and a steel finial."""
    f.cyl(f"{tag}_pole", "blackmetal", lx, ly, ztop, ztop + 240.0, 3.5)
    f.cyl(f"{tag}_base", "blackmetal", lx, ly, ztop, ztop + 7.0, 22.0)
    f.ell(f"{tag}_canopy", mk, lx, ly, ztop + 241.0, 185.0, 185.0, 24.0)
    f.cyl(f"{tag}_finial", "steel", lx, ly, ztop + 263.0, ztop + 275.0, 4.0)
    bump("umbrellas")


def festoon(f, tag, corners, ztop):
    """Dark poles at corners with sagging lit wires between consecutive pairs (a closed loop)."""
    for (lx, ly) in corners:
        f.cyl(f"{tag}_pole", "blackmetal", lx, ly, ztop, ztop + 340.0, 4.5)
        f.box(f"{tag}_cap", "bulb", lx, ly, ztop + 340.0, ztop + 348.0, 10.0, 10.0)
    for k in range(len(corners)):
        p0, p1 = corners[k], corners[(k + 1) % len(corners)]
        span = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        n = max(4, int(span / 90.0))
        prev = None
        for i in range(n + 1):
            t = i / float(n)
            sag = 45.0 * 4.0 * t * (1.0 - t)
            p = (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t, ztop + 340.0 - sag)
            if prev is not None:
                mx, my, mz = (prev[0] + p[0]) / 2.0, (prev[1] + p[1]) / 2.0, (prev[2] + p[2]) / 2.0
                ln = math.hypot(p[0] - prev[0], p[1] - prev[1])
                ang = math.degrees(math.atan2(p[1] - prev[1], p[0] - prev[0]))
                f.box(f"{tag}_wire", "blackmetal", mx, my, mz - 1.5, mz + 1.5, ln + 4.0, 2.0, yaw=ang)
            if 0 < i < n and i % 2 == 0:
                f.box(f"{tag}_bulb", "bulb", p[0], p[1], p[2] - 12.0, p[2] - 4.0, 7.0, 7.0)
            prev = p


def planter_shrub(f, tag, lx, ly, z0):
    """A rectangular stone planter with soil (3 cm proud of the rim) and a multi-cluster shrub."""
    f.box(f"{tag}_pot", "planter", lx, ly, z0, z0 + 55.0, 130.0, 320.0)
    f.box(f"{tag}_soil", "soil", lx, ly, z0 + 41.0, z0 + 58.0, 114.0, 304.0)
    f.ell(f"{tag}_bush_a", "leaf", lx, ly - 80.0, z0 + 100.0, 62.0, 72.0, 42.0)
    f.ell(f"{tag}_bush_b", "leafb", lx + 18.0, ly + 70.0, z0 + 92.0, 50.0, 58.0, 34.0)
    f.ell(f"{tag}_bush_c", "leaf", lx - 14.0, ly + 10.0, z0 + 112.0, 44.0, 50.0, 30.0)


# ------------------------------------------------------------------ tasting house
def side_window(f, tag, lx_c, side, z0):
    """A warm-glass pane on a tasting-house side wall, framed with perimeter navy bars proud of the glass."""
    ly_c = side * 1188.0
    f.box(f"{tag}_pane", "warm", lx_c, ly_c, z0 + 90.0, z0 + 230.0, 220.0, 20.0)
    o = side * 1204.0
    f.box(f"{tag}_fbar_t", "navy", lx_c, o, z0 + 230.0, z0 + 238.0, 220.0, 6.0)
    f.box(f"{tag}_fbar_b", "navy", lx_c, o, z0 + 82.0, z0 + 90.0, 220.0, 6.0)
    for s in (-1.0, 1.0):
        f.box(f"{tag}_fbar_v", "navy", lx_c + s * 114.0, o, z0 + 90.0, z0 + 230.0, 8.0, 6.0)


def build_tasting_house(f, tag, s0, name):
    """The tasting house on the top band, centre lx -2240, facing downhill (+lx) over the terraces. Deck s0."""
    # back and side walls as pieces round the window openings; the front is a colonnade with an open bay
    f.box(f"{tag}_back", "render", -2688.0, 0.0, s0, s0 + 300.0, 24.0, 2400.0)
    for s in (1.0, -1.0):
        f.box(f"{tag}_side_sill", "render", -2238.0, s * 1188.0, s0, s0 + 90.0, 876.0, 24.0)
        f.box(f"{tag}_side_lintel", "render", -2238.0, s * 1188.0, s0 + 230.0, s0 + 300.0, 876.0, 24.0)
        for lx_c in (-2550.0, -2238.0, -1926.0):
            side_window(f, f"{tag}_win", lx_c, s, s0)
        # white piers filling the window band exactly: between the panes (92 cm), and the 16 cm end
        # gaps back to the back wall and forward to the front column line, so no slot is left open
        for (lx_c, pw) in ((-2394.0, 92.0), (-2082.0, 92.0), (-2668.0, 16.0), (-1808.0, 16.0)):
            f.box(f"{tag}_side_pier", "render", lx_c, s * 1188.0, s0 + 90.0, s0 + 230.0, pw, 24.0)
    for ly in (-1200.0, -450.0, 450.0, 1200.0):
        f.box(f"{tag}_col", "render", -1800.0, ly, s0, s0 + 258.0, 28.0, 28.0)
    # navy fascia beam over the colonnade (72 cm tall, underside on the column tops, front 6 cm
    # behind the roof slab edge so no faces are coplanar, top 2 cm under the slab top), carrying the name
    f.box(f"{tag}_fascia", "navy", -1772.0, 0.0, s0 + 258.0, s0 + 330.0, 72.0, 2400.0)
    f.text(f"{tag}_sign", name, -1728.0, 0.0, s0 + 294.0, 38.0, (255, 230, 190))
    # warm glass in the two front side bays on low white walls, navy frames just proud of the glass
    for s in (1.0, -1.0):
        cy = s * 825.0
        f.box(f"{tag}_lowwall", "render", -1802.0, cy, s0, s0 + 64.0, 14.0, 710.0)
        f.box(f"{tag}_glass", "roofglass", -1802.0, cy, s0 + 64.0, s0 + 258.0, 5.0, 710.0)
        f.box(f"{tag}_gf_t", "navy", -1796.0, cy, s0 + 246.0, s0 + 254.0, 6.0, 710.0)
        f.box(f"{tag}_gf_b", "navy", -1796.0, cy, s0 + 56.0, s0 + 64.0, 6.0, 710.0)
        for ly in (cy - 355.0, cy + 355.0):
            f.box(f"{tag}_gf_v", "navy", -1796.0, ly, s0 + 64.0, s0 + 258.0, 6.0, 8.0)
    # flat roof slab with parapet and planted roof boxes
    f.box(f"{tag}_roof", "render", -2240.0, 0.0, s0 + 302.0, s0 + 332.0, 1020.0, 2640.0)
    for s in (1.0, -1.0):
        f.box(f"{tag}_rpar_s", "render", -2240.0, s * 1312.0, s0 + 332.0, s0 + 375.0, 988.0, 16.0)
    f.box(f"{tag}_rpar_b", "render", -2734.0, 0.0, s0 + 332.0, s0 + 375.0, 16.0, 2640.0)
    for ly in (-700.0, 700.0):
        planter_shrub(f, f"{tag}_roofpl", -2290.0, ly, s0 + 332.0)
    # navy back door with a steel handle, proud of the back wall face (lx -2700)
    f.box(f"{tag}_bdoor", "navy", -2704.0, 400.0, s0, s0 + 215.0, 8.0, 110.0)
    f.box(f"{tag}_bhandle", "steel", -2712.0, 445.0, s0 + 100.0, s0 + 108.0, 6.0, 18.0)
    # interior seen through the open bay: stone floor, serving counter, back shelves, pendants
    f.box(f"{tag}_floor", "stonelight", -2234.0, 0.0, s0, s0 + 6.0, 864.0, 2352.0)
    f.box(f"{tag}_counter", "blackmetal", -1950.0, 0.0, s0 + 6.0, s0 + 102.0, 60.0, 1500.0)
    f.box(f"{tag}_ctop", "stonelight", -1950.0, 0.0, s0 + 102.0, s0 + 110.0, 76.0, 1560.0)
    for ly in (-450.0, -150.0, 150.0, 450.0):
        bottle(f, f"{tag}_cbottle", -1950.0, ly, s0 + 110.0)
    for ly in (-300.0, 0.0, 300.0):
        glass(f, f"{tag}_cglass", -1930.0, ly, s0 + 110.0)
    for z in (s0 + 150.0, s0 + 205.0):
        f.box(f"{tag}_shelf", "stonelight", -2658.0, 0.0, z, z + 6.0, 36.0, 1800.0)
        for j in range(9):
            bottle(f, f"{tag}_shelfbottle", -2658.0, -800.0 + j * 200.0, z + 6.0)
    for ly in (-500.0, 500.0):
        f.cyl(f"{tag}_pendrod", "blackmetal", -2050.0, ly, s0 + 235.0, s0 + 302.0, 2.0)
        f.box(f"{tag}_pendbulb", "bulb", -2050.0, ly, s0 + 221.0, s0 + 235.0, 14.0, 14.0)
    # bar stools at the counter on the front apron (clear of the open bay's sightline to the shelves)
    for ly in (-450.0, 0.0, 450.0):
        f.cyl(f"{tag}_stool_seat", "cream", -1650.0, ly, s0 + 72.0, s0 + 80.0, 21.0)
        f.cyl(f"{tag}_stool_post", "blackmetal", -1650.0, ly, s0 + 8.0, s0 + 72.0, 3.5)
        f.cyl(f"{tag}_stool_foot", "blackmetal", -1650.0, ly, s0, s0 + 8.0, 20.0)
    bump("tasting houses")


# ------------------------------------------------------------------ barrel shed
def build_barrel_shed(f, tag, s1, cx, cyoff):
    """The barrel shed on the second band, centred on (cx, cyoff) in site lx/ly: stone back and side
    walls open at the front, dark-metal front posts, a flat roof slab with fascia, barrels in rows
    inside, a work table with bottles and glasses along the back wall, a hanging bulb string, and
    two barrel tables on the apron outside. Deck s1. The shed sits to one side so the central
    stair aisle stays walkable past it."""
    g = f.sub(cx, cyoff)
    # back wall and side walls; the front (+lx) stays open
    g.box(f"{tag}_back", "stone", -440.0, 0.0, s1, s1 + 280.0, 30.0, 2000.0)
    for s in (1.0, -1.0):
        g.box(f"{tag}_side", "stone", 0.0, s * 985.0, s1, s1 + 280.0, 880.0, 30.0)
    # dark-metal front posts on the open face
    for ly in (-970.0, -485.0, 0.0, 485.0, 970.0):
        g.box(f"{tag}_post", "blackmetal", 435.0, ly, s1, s1 + 280.0, 18.0, 18.0)
    # flat roof slab with a navy fascia, its front 5 cm proud of the slab edge
    g.box(f"{tag}_roof", "concrete", 0.0, 0.0, s1 + 280.0, s1 + 310.0, 940.0, 2060.0)
    g.box(f"{tag}_fascia", "navy", 465.0, 0.0, s1 + 238.0, s1 + 310.0, 20.0, 2000.0)
    # stone floor inside, 2 cm over the band cap so no faces are coplanar
    g.box(f"{tag}_floor", "stonelight", 0.0, 0.0, s1, s1 + 8.0, 840.0, 1940.0)
    # two rows of four upright barrels inside, clear of the walls and the front posts
    for lx in (-300.0, -120.0, 60.0, 240.0):
        for ly in (-600.0, 600.0):
            barrel(g, f"{tag}_stored", lx, ly, s1 + 8.0)
    # a work table with bottles and glasses along the back wall
    g.box(f"{tag}_worktop", "stonelight", -330.0, 0.0, s1 + 86.0, s1 + 94.0, 70.0, 900.0)
    for sx in (-360.0, -300.0):
        for sy in (-400.0, 400.0):
            g.box(f"{tag}_workleg", "blackmetal", sx, sy, s1 + 8.0, s1 + 86.0, 6.0, 6.0)
    for j in range(5):
        bottle(g, f"{tag}_wbottle", -330.0, -320.0 + j * 160.0, s1 + 94.0)
    for j in range(3):
        glass(g, f"{tag}_wglass", -308.0, -240.0 + j * 240.0, s1 + 94.0)
    # a hanging bulb string under the roof: a straight wire with lit bulbs
    g.box(f"{tag}_swire", "blackmetal", 0.0, 0.0, s1 + 262.0, s1 + 266.0, 700.0, 3.0)
    for ly in (-600.0, -300.0, 0.0, 300.0, 600.0):
        g.cyl(f"{tag}_srod", "blackmetal", 0.0, ly, s1 + 266.0, s1 + 282.0, 1.5)
        g.box(f"{tag}_sbulb", "bulb", 0.0, ly, s1 + 250.0, s1 + 262.0, 10.0, 10.0)
    # two barrel tables with stone tops on the apron outside the open front
    for ly in (-700.0, 700.0):
        barrel(g, f"{tag}_btable", 510.0, ly, s1, as_table=True)
        bottle(g, f"{tag}_btbottle", 528.0, ly - 15.0, s1 + 92.0)
        glass(g, f"{tag}_btglass", 490.0, ly + 20.0, s1 + 92.0)
    bump("barrel sheds")


# ------------------------------------------------------------------ one vineyard site
def build_shell(f, tag, plan):
    """Foundations, the five band platforms, retaining walls with caps, stair aisles, parapets and the
    front glass rail. Returns the five band surfaces (paver tops on the top two bands, cap tops below)."""
    tops = plan["tops"]
    surfaces = [tops[0] + 5.0, tops[1] + 5.0, tops[2], tops[3], tops[4]]
    zlo = plan["zlo"]
    for k, (lx0, lx1) in enumerate(BAND_EDGES):
        cx = (lx0 + lx1) / 2.0
        depth = lx1 - lx0
        f.box(f"{tag}_found", "stone", cx, 0.0, zlo, tops[k] - 35.0, depth, 2 * LYH)
        f.box(f"{tag}_slab", "concrete", cx, 0.0, tops[k] - 35.0, tops[k] - 5.0, depth, 2 * LYH)
        f.box(f"{tag}_cap", "granite", cx, 0.0, tops[k] - 5.0, tops[k], depth, 2 * LYH)
        if k < 2:   # large stone pavers with 3 cm joints on the house and shed bands
            nx = 4
            ny = 19
            for i in range(nx):
                for j in range(ny):
                    f.boxc(f"{tag}_paver", "stonelight", lx0 + (i + 0.5) * depth / nx,
                           -LYH + (j + 0.5) * 2 * LYH / ny, tops[k] + 2.5,
                           depth / nx - 3.0, 2 * LYH / ny - 3.0, 5.0)
    # retaining walls at each band boundary, in two runs leaving the stair aisle clear
    for k in range(4):
        boundary = BAND_EDGES[k][1]
        z_hi, z_lo = surfaces[k], surfaces[k + 1]
        for s in (1.0, -1.0):
            lo = AISLE if s > 0 else -LYH
            hi = LYH if s > 0 else -AISLE
            mid = (lo + hi) / 2.0
            f.box(f"{tag}_retain", "stone", boundary + 30.0, mid, z_lo, z_hi - 8.0, 60.0, hi - lo)
            f.box(f"{tag}_retaincap", "limestone", boundary + 30.0, mid, z_hi - 8.0, z_hi + 10.0, 76.0, hi - lo)
        stairs(f, f"{tag}_st{k}", boundary, z_hi, z_lo)
    # white side parapets with stone caps on the house terrace, stepped at its own level
    s0 = surfaces[0]
    for s in (1.0, -1.0):
        f.box(f"{tag}_par_side", "render", -2100.0, s * (LYH - 12.0), s0, s0 + 55.0, 1400.0, 24.0)
        f.box(f"{tag}_parcap_side", "limestone", -2100.0, s * (LYH - 12.0), s0 + 55.0, s0 + 63.0, 1400.0, 32.0)
    # back parapet on the top band, flanking the tasting house, with lit gate piers at its inner ends
    for s in (1.0, -1.0):
        cy = s * 1975.0
        f.box(f"{tag}_par_back", "render", LX0 + 12.0, cy, s0, s0 + 55.0, 24.0, 1450.0)
        f.box(f"{tag}_parcap_back", "limestone", LX0 + 12.0, cy, s0 + 55.0, s0 + 63.0, 32.0, 1450.0)
        f.box(f"{tag}_pier", "stone", -2760.0, s * 1250.0, s0, s0 + 170.0, 60.0, 60.0)
        f.box(f"{tag}_piercap", "bulb", -2760.0, s * 1250.0, s0 + 170.0, s0 + 180.0, 64.0, 64.0)
    # frameless glass rail with steel shoe across the front (downhill) edge of the lowest vine band
    s4 = surfaces[4]
    rail_lx = LX1 - 80.0
    f.box(f"{tag}_rail_shoe", "steel", rail_lx, 0.0, s4, s4 + 12.0, 12.0, 2 * LYH - 80.0)
    f.box(f"{tag}_rail_glass", "roofglass", rail_lx, 0.0, s4 + 12.0, s4 + 105.0, 4.0, 2 * LYH - 80.0)
    n = int((2 * LYH - 80.0) / 200.0)
    for i in range(n + 1):
        ly = -(LYH - 40.0) + i * (2 * LYH - 80.0) / n
        f.box(f"{tag}_rail_post", "steel", rail_lx, ly, s4, s4 + 108.0, 8.0, 8.0)
    return surfaces


def build_site(b, tag, plan, name, site_idx):
    """Queue the whole vineyard (shell, tasting house and terrace, barrel shed, vine rows, olives)."""
    f = Frame(b, plan["x"], plan["y"], plan["yaw"])
    s0, s1, s2, s3, s4 = build_shell(f, tag, plan)
    build_tasting_house(f, tag, s0, name)
    build_barrel_shed(f, tag, s1, -840.0, 1200.0)
    rng = random.Random(708000 + site_idx * 1000)
    # the tasting house terrace: two round parasol tables on the apron in front of the colonnade,
    # inside a festoon-lit loop that stays on the house band, clear of the roof
    round_table(f, f"{tag}_terr", -1600.0, 1950.0, s0, "umbcream")
    round_table(f, f"{tag}_terr", -1600.0, -1950.0, s0, "umbnavy")
    festoon(f, f"{tag}_fest", [(-1650.0, -2300.0), (-1650.0, 2300.0),
                               (-1450.0, 2300.0), (-1450.0, -2300.0)], s0)
    for ly in (-700.0, 700.0):
        planter_shrub(f, f"{tag}_terrpl", -1600.0, ly, s0)
    # vine rows: one soil strip per lower band, each with its own trellis row
    for (s_band, band_c) in ((s2, 280.0), (s3, 1400.0), (s4, 2380.0)):
        # soil strips stop at the central stair path, so the treads never run through a strip
        for s in (1.0, -1.0):
            f.box(f"{tag}_soil", "soil", band_c, s * (380.0 + (5000.0 / 2.0 - 380.0) / 2.0),
                  s_band, s_band + 8.0, 760.0, 5000.0 / 2.0 - 380.0)
        vine_row(f, f"{tag}_vine", band_c, s_band + 8.0, rng)
    # olive trees on the paths: both sides of the central stair aisle on the three vine bands,
    # and a pair flanking the house path on the top band
    for (s_band, band_c) in ((s2, 280.0), (s3, 1400.0), (s4, 2380.0)):
        for s in (1.0, -1.0):
            for off in (-300.0, 300.0):
                olive_tree(f, f"{tag}_olive", band_c + off, s * 330.0, s_band + 8.0, rng)
    for s in (1.0, -1.0):
        olive_tree(f, f"{tag}_olive", -1500.0, s * 1500.0, s0, rng)
    f.light(f"{tag}_house_light", -2050.0, 0.0, s0 + 240.0, 1600.0, 2800.0)
    f.light(f"{tag}_shed_light", -840.0, 1200.0, s1 + 240.0, 1000.0, 2200.0)
    f.light(f"{tag}_terr_light", -1600.0, 0.0, s0 + 300.0, 900.0, 2200.0)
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
    log(f"candidates: {len(blocks)} far-hills blocks in districts {', '.join(DISTRICT_ORDER)} "
        f"(ring 1 skipped: job 561 already built its wine terraces there)")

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
        tag = f"s{built:02d}_"
        name = NAMES[built % len(NAMES)]
        corners = [rel(plan["x"], plan["y"], plan["yaw"], lx, ly)
                   for lx in (LX0, LX1) for ly in (-LYH, LYH)]
        x0 = min(c[0] for c in corners)
        x1 = max(c[0] for c in corners)
        y0 = min(c[1] for c in corners)
        y1 = max(c[1] for c in corners)
        z0 = plan["zlo"]
        z1 = max(plan["tops"]) + 950.0
        if not clear.is_clear(x0, x1, y0, y1, z0, z1, 50.0, what=f"{tag} {name} vineyard ({block})"):
            continue
        build_site(b, tag, plan, name, built)
        clear.claim(x0, x1, y0, y1, z0, z1)
        built += 1
        log(f"built {name} on block {block} at ({plan['x']:.0f}, {plan['y']:.0f}) facing {plan['yaw']:.0f} deg "
            f"(band tops {'/'.join(f'{t:.0f}' for t in plan['tops'])}, "
            f"drops {'/'.join(f'{plan['tops'][k] - plan['tops'][k + 1]:.0f}' for k in range(4))} cm)")
    log(f"search: {tried} blocks tried, {built} vineyard(s) built")

    b.flush()
    log(f"done: {built} vineyard(s), {COUNT}")
    if not built:
        log("WARNING: no far-hills slope passed every check this run; nothing was built")


try:
    main()
except Exception:
    log("ERROR")
    log(traceback.format_exc())
with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w") as fh:
    fh.write("\n".join(LOG) + "\n")
print("PAR_VINEYARD_HILLS DONE")
