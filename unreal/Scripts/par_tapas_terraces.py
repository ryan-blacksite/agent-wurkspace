"""par_tapas_terraces: tapas terraces on the hillside streets (job 745).

SWARM.md job table, row 745, word for word:
"| 745 | `par_tapas_terraces` | Tapas terraces on the hillside streets: stepped terraces with small tables, a tapas counter, string lights, sea views | `ptapx_` | `City/Paradise/TapasTerraces` |  | open |"

Governing rules (no dedicated section text names this job, so the city-wide rules govern it):
- City build-out (Dec 11, jobs 24-33): additions only, every spot checked clear with
  `Scripts/city_clear.py`, scripts only, one shared checkout, no big files, never save.
- Outside cleanup (Dec 12, jobs 42-53): whites, greys, glass, brushed and dark metal, no
  browns, real proportions, invented names; reuse the existing part builders.
- Wave 2 (Dec 12 night, jobs 80-111): the model rule (bulk city work runs on Haiku, Luna,
  OpenCode Go free, Muse Spark and the local Qwen; no local models on the PC while Unreal
  is open), the look (modern Dubai-style downtown, whites, light and mid greys, glass,
  brushed and dark metal, dark greys and blacks, no browns), and the layers (district
  buildings, then streets and blocks, then detail and props).
- Dec 13, Ryan: the city is a utopia, "tons of places to hang out like clubs, bars, pubs,
  lounges rooftop views (like Athens!)". Every city job adds places where people gather
  and talk. Never tear out, move or swap a built piece. Same add-only rules as the
  hangout layer (265-289): additions only, your own prefix and folder,
  `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log
  where that finds nothing usable. Invented names, no people, no real brands, no browns
  on furniture. No final pass.

What it builds (label prefix ptapx_, folder City/Paradise/TapasTerraces; engine shapes and
existing materials only, no new assets): up to 4 tapas terraces on the hillside district
streets (ring 2 hillside, outskirts_plan E-I x N6-N7). Each site is three stepped dining
terraces descending toward the view (east toward the city and the bay), cut into the
slope on stone plinths:
- back (uphill) tier: a whitewashed tapas bar facing the terraces - walls built as pieces
  round their openings, an open serving hatch in the front wall with a counter carrying a
  row of tapas bowls, back-bar shelves with bottles and jars, pendants, bar stools on the
  apron, a flat roof slab with a red fascia carrying the lit invented name, a capped
  parapet, planted roof boxes and a vent, and a framed TAPAS menu board by the entry.
- middle and front tiers: small square tapas tables (stone tops, four chairs each, tapas
  bowls with olives, plates, glasses, a bottle and a candle), cream and red parasols,
  white side parapets with stone caps, central stone stairs between the tiers, potted
  olives and shrub planters at the tier corners, festoon string lights on dark poles
  round each tier, and a frameless glass view rail with a steel shoe across the front
  edge. Two bay-facing benches and a brass telescope stand at the rail.
- warm shadowless night lights: one over the serving hatch, one over the middle tier.
Materials stay in the city palette: white render, limestone, stone, granite, glass, dark
metal, steel, brass, cream, red and navy (the Spanish accent), greens. There are no
browns anywhere, furniture included. Point lights cast no shadows.

Where (found at run time, nothing guessed in advance):
- Blocks of the ring 2 hillside district in `outskirts_plan.district_blocks("hillside")`
  order (ten blocks, E-I x N6-N7), each tried at its centre and then at 15 m offsets that
  stay inside the block's EDGE_KEEP interior. The terraces sit inside the block lines, so
  the ring 2 streets, kerbs and lamps stay clear.
- Each candidate faces the lowest of east / north-east / south-east (the view always
  looks out over the city toward the bay), measured from traced ground, never assumed.
- A candidate qualifies only if traced ground is dry land at every sample (35 samples),
  each tier falls 30..340 cm to the next tier toward the view (a walkable terrace step),
  the ground varies at most 550 cm across any one tier, the view past the front rail
  falls away (ground 18 m out at least 200 cm below the front deck on at least two of
  three sample lines), and the full `Clearance.is_clear` box passes - that is what keeps
  a built villa, vineyard, lounge, earlier paradise or hangout piece untouched. The
  centre and footprint corners must sit outside the River Walk keep-out (`rw_keepout.py`,
  a safety belt; these blocks are far north-west of it). Anything failing a test is
  skipped and logged. At most 4 sites are built.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with ptapx_,
  and nothing else. It never moves, hides, re-materials or deletes anything it did not
  make. Its "Removes" is nothing; it hides nothing. Materials are all loaded and checked
  before anything is destroyed.
- Every footprint is checked with city_clear.Clearance.is_clear before anything is placed
  for that site and claimed afterwards. Deck heights come from traced ground only
  (`clear.ground`), never a guessed height. Repeated parts are instanced (one ISM actor
  per part, mesh and material).
- Units are centimetres, z is up. No people, no real brands, invented names only, no
  browns. Point lights cast no shadows.

Run in the live editor (PC session only):
    py "Scripts/par_tapas_terraces.py"
Log: par_tapas_terraces.txt next to this script.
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

P = "ptapx_"
FOLDER = "City/Paradise/TapasTerraces"

WATER_Z = -3750.0
MAXB = 4
FACINGS = (0.0, 45.0, -45.0)   # east, north-east, south-east: always out over the city to the bay

LX0, LX1 = -1200.0, 1200.0     # footprint along the view (+lx faces the city/bay)
LYH = 1100.0                   # footprint half-width across the view (ly)
TIER_EDGES = ((-1200.0, -400.0), (-400.0, 400.0), (400.0, 1200.0))  # back, mid, front
SAMPLE_LX = (-1200.0, -800.0, -400.0, 0.0, 400.0, 800.0, 1200.0)
SAMPLE_LY = (-1100.0, -550.0, 0.0, 550.0, 1100.0)
OFFSETS = ((0.0, 0.0), (1500.0, 1500.0), (-1500.0, 1500.0), (1500.0, -1500.0),
           (-1500.0, -1500.0), (1500.0, 0.0), (-1500.0, 0.0), (0.0, 1500.0), (0.0, -1500.0))
FOUND_BELOW = 120.0            # foundations start this far under the lowest sampled ground
DROP_MIN, DROP_MAX = 30.0, 340.0    # allowed fall from one tier to the next toward the view
SPREAD_MAX = 550.0             # allowed ground variation across one tier
AISLE = 190.0                  # half-width of the clear central stair aisle (ly)

NAMES = ["CASA SOL", "BAR LUNA", "SOL ALTO", "MIRADOR", "SAL Y SOL", "TAPA CIELO"]

# Existing materials only. Every path below was checked under unreal/Content on this branch. A key with
# no loadable path stops the run before anything is destroyed (RULES checklist item 8).
MATS = {
    "white": ["/Game/City/RealBuildings/M_RBT_Render"],
    "stone": ["/Game/City/Plazas/M_PLZ_Stone"],
    "stonelight": ["/Game/City/Storefronts/M_SF_StoneLight"],
    "darkstone": ["/Game/City/RealBuildings/M_RB_DarkStone"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete"],
    "glass": ["/Game/City/Storefronts/M_SF_Glass"],
    "warm": ["/Game/City/Shops/M_SHOP_WarmGlass"],
    "roofglass": ["/Game/City/Rooftops/M_Roof_Glass"],
    "blackmetal": ["/Game/City/Storefronts/M_SF_BlackMetal"],
    "darkmetal": ["/Game/City/Plazas/M_PLZ_DarkMetal"],
    "steel": ["/Game/City/StreetLife/M_Lifex_BrushedSteel"],
    "brass": ["/Game/City/Storefronts/M_SF_BrassGold"],
    "cream": ["/Game/City/StreetLife/M_Lifex_UmbCream"],
    "red": ["/Game/City/Storefronts/M_SF_AwningRed"],
    "navy": ["/Game/City/Storefronts/M_SF_PlasterNavy"],
    "leaf": ["/Game/City/StreetLife/M_Lifex_Leaf"],
    "leafb": ["/Game/City/StreetLife/M_Lifex_LeafA"],
    "bark": ["/Game/City/StreetLife/M_Lifex_Bark"],
    "soil": ["/Game/City/StreetLife/M_Lifex_Soil"],
    "planter": ["/Game/City/StreetLife/M_Lifex_PlanterStone"],
    "bulb": ["/Game/City/StreetLife/M_Lifex_BulbWarm"],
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
    if sm is None:
        log(f"mesh {mesh} did not load: {label} skipped")
        return None
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves a ptapx_ actor to clean up next run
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


NO_SHADOW = ("bulb", "warm", "roofglass")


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
    a.set_actor_label(P + label)   # first: a failure below still leaves a ptapx_ actor to clean up next run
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
    a.set_actor_label(P + label)   # first: a failure below still leaves a ptapx_ actor to clean up next run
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
    """A local offset (lx forward toward the view, ly left) on an object at (ox, oy) turned yaw, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward (toward the view), ly left, z absolute. Parts take z0..z1."""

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


def facing_yaw(clear, cx, cy):
    """The lowest of east / north-east / south-east at 18 m out, so the view faces the bay."""
    zc = clear.ground(cx, cy)
    if not dry(zc):
        return None
    best = None
    for yaw in FACINGS:
        r = math.radians(yaw)
        z = clear.ground(cx + 1800.0 * math.cos(r), cy + 1800.0 * math.sin(r))
        if not dry(z):
            return None
        if best is None or z < best[0]:
            best = (z, yaw)
    return best[1] if best is not None else None


def evaluate(clear, block, ox, oy):
    """Full site test for one offset inside a hillside block. Returns a plan dict, or None (logged)."""
    x0b, x1b, y0b, y1b = OP.block(block)
    cx, cy = (x0b + x1b) / 2.0 + ox, (y0b + y1b) / 2.0 + oy
    where = f"{block} off({ox:.0f},{oy:.0f})"
    yaw = facing_yaw(clear, cx, cy)
    if yaw is None:
        log(f"skip {where} at ({cx:.0f}, {cy:.0f}): no dry ground at the centre or the facing samples")
        return None
    corners = [rel(cx, cy, yaw, lx, ly) for lx in (LX0, LX1) for ly in (-LYH, LYH)]
    for (px, py) in [(cx, cy)] + corners:
        if RWK.rw_keepout(px, py):
            log(f"skip {where} at ({cx:.0f}, {cy:.0f}): inside the River Walk keep-out")
            return None
    # Quick probe before the 35 band traces: a built villa or vineyard usually blocks its own centre box.
    hx = (abs(math.cos(math.radians(yaw))) * (LX1 - LX0)
          + abs(math.sin(math.radians(yaw))) * 2 * LYH) / 2.0
    hy = (abs(math.sin(math.radians(yaw))) * (LX1 - LX0)
          + abs(math.cos(math.radians(yaw))) * 2 * LYH) / 2.0
    why = clear.blocked_by(cx - hx, cx + hx, cy - hy, cy + hy, -20000.0, 20000.0)
    if why is not None:
        log(f"skip {where} at ({cx:.0f}, {cy:.0f}): blocked by {why}")
        return None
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
        log(f"skip {where} at ({cx:.0f}, {cy:.0f}): {misses}/{len(SAMPLE_LX) * len(SAMPLE_LY)} samples water or no ground")
        return None
    # Tier decks from the ground in each band: 12 cm over the highest traced ground in the band, so no
    # deck is buried, and descending toward the view by a walkable step at each boundary.
    decks, band_min, band_max = [], [], []
    for (lx0, lx1) in TIER_EDGES:
        zs = [samples[(lx, ly)] for lx in SAMPLE_LX if lx0 < lx < lx1 for ly in SAMPLE_LY]
        band_min.append(min(zs))
        band_max.append(max(zs))
        decks.append(max(zs) + 12.0)
    za, zm, zf = decks
    for nm, d in (("back-to-mid", za - zm), ("mid-to-front", zm - zf)):
        if not DROP_MIN <= d <= DROP_MAX:
            log(f"skip {where} at ({cx:.0f}, {cy:.0f}): {nm} drop {d:.0f} cm is not a walkable terrace step "
                f"(ground does not fall toward the view here)")
            return None
    for k in range(3):
        spread = band_max[k] - band_min[k]
        if spread > SPREAD_MAX:
            log(f"skip {where} at ({cx:.0f}, {cy:.0f}): ground varies {spread:.0f} cm across tier {k + 1}, "
                f"too uneven to terrace")
            return None
    # The sea view: ground past the front rail must fall away toward the city (or reach open ground far below).
    views = 0
    for ly in (-700.0, 0.0, 700.0):
        sx, sy = rel(cx, cy, yaw, LX1 + 1800.0, ly)
        z = clear.ground(sx, sy)
        if z is None or z <= zf - 200.0:
            views += 1
    if views < 2:
        log(f"skip {where} at ({cx:.0f}, {cy:.0f}): no fall-away view past the front rail ({views}/3 lines fall away)")
        return None
    return {"block": block, "where": where, "x": cx, "y": cy, "yaw": yaw,
            "za": za, "zm": zm, "zf": zf,
            "zlo": min(band_min) - FOUND_BELOW, "zc": clear.ground(cx, cy), "views": views}


# ------------------------------------------------------------------ small builders
def glass_rail_along_y(f, tag, lx, ly0, ly1, ztop, step=200.0):
    """A frameless glass view balustrade along local y at (lx): posts, a steel shoe, glass and a steel cap."""
    n = max(1, int(round((ly1 - ly0) / step)))
    for i in range(n + 1):
        ly = ly0 + (ly1 - ly0) * i / n
        f.box(f"{tag}_post", "steel", lx, ly, ztop, ztop + 105.0, 8.0, 8.0)
    f.box(f"{tag}_shoe", "steel", lx, (ly0 + ly1) / 2.0, ztop, ztop + 12.0, 10.0, abs(ly1 - ly0))
    f.box(f"{tag}_glass", "roofglass", lx, (ly0 + ly1) / 2.0, ztop + 12.0, ztop + 105.0, 4.0, abs(ly1 - ly0))
    f.box(f"{tag}_cap", "steel", lx, (ly0 + ly1) / 2.0, ztop + 105.0, ztop + 112.0, 12.0, abs(ly1 - ly0))


def stairs(f, tag, boundary, z_hi, z_lo):
    """Stone steps in the central aisle from the upper tier deck (at boundary) down into the lower tier."""
    drop = z_hi - z_lo
    n = max(2, int(math.ceil(drop / 18.0)) - 1)
    riser = drop / (n + 1.0)
    run = 34.0
    for i in range(n):
        top = z_hi - (i + 1) * riser
        lx = boundary + (i + 0.5) * run
        f.box(f"{tag}_tread", "stonelight", lx, 0.0, z_lo, top, run, 332.0)
        for s in (1.0, -1.0):
            # the cheek follows the steps but never pokes through the deck above it
            f.box(f"{tag}_cheek", "stone", lx, s * 172.0, z_lo, min(top + 42.0, z_hi - 6.0), run, 12.0)
    # a slim steel handrail on each cheek, following the flight's slope
    dx, dz = n * run - 20.0, z_lo - z_hi
    ln = math.hypot(dx, dz)
    pitch = math.degrees(math.atan2(dx, dz))
    for s in (1.0, -1.0):
        f.rod(f"{tag}_hrrail", "steel", boundary + 20.0 + dx / 2.0, s * 172.0,
              (z_hi + z_lo) / 2.0 + 70.0, ln, 2.0, pitch=pitch)
        f.cyl(f"{tag}_hrpost", "steel", boundary + 20.0, s * 172.0, z_hi - riser, z_hi + 70.0, 2.0)
        f.cyl(f"{tag}_hrpost", "steel", boundary + n * run, s * 172.0, z_lo + riser, z_lo + 70.0, 2.0)


def potted_olive(f, tag, lx, ly, z0, seed, planter_r=95.0, h=400.0):
    """A potted olive: round stone planter, short gnarled trunk with two leaning limbs, loose silvery crown."""
    rng = random.Random(seed)
    f.cyl(f"{tag}_pot", "planter", lx, ly, z0, z0 + 55.0, planter_r)
    f.cyl(f"{tag}_soil", "soil", lx, ly, z0 + 50.0, z0 + 58.0, planter_r - 8.0)
    gz = z0 + 58.0
    f.cyl(f"{tag}_trunk", "bark", lx, ly, gz - 10.0, gz + h * 0.38, 15.0)
    f.rod(f"{tag}_limb_a", "bark", lx + 20.0, ly, gz + h * 0.38 + 28.0, 120.0, 8.0, pitch=38.0)
    f.rod(f"{tag}_limb_b", "bark", lx, ly - 20.0, gz + h * 0.38 + 28.0, 120.0, 8.0, roll=-38.0)
    for i in range(6):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(15.0, 85.0)
        dx, dy = rel(0.0, 0.0, a, rr, 0.0)
        sc = rng.uniform(50.0, 90.0)
        mk = "leaf" if i % 2 == 0 else "leafb"
        f.ell(f"{tag}_crown", mk, lx + dx, ly + dy, gz + h * rng.uniform(0.55, 0.82),
              sc, sc * 0.9, sc * 0.55, yaw=a)
    bump("olives")


def shrub_planter(f, tag, lx, ly, z0):
    """A rectangular stone planter with soil (3 cm proud of the rim) and a multi-cluster shrub."""
    f.box(f"{tag}_pot", "planter", lx, ly, z0, z0 + 55.0, 130.0, 320.0)
    f.box(f"{tag}_soil", "soil", lx, ly, z0 + 41.0, z0 + 58.0, 114.0, 304.0)
    f.ell(f"{tag}_bush_a", "leaf", lx, ly - 80.0, z0 + 100.0, 62.0, 72.0, 42.0)
    f.ell(f"{tag}_bush_b", "leafb", lx + 18.0, ly + 70.0, z0 + 92.0, 50.0, 58.0, 34.0)
    f.ell(f"{tag}_bush_c", "leaf", lx - 14.0, ly + 10.0, z0 + 112.0, 44.0, 50.0, 30.0)


def bottle(f, tag, lx, ly, z0):
    """A wine bottle standing on z0: dark body and a short neck."""
    f.cyl(f"{tag}_body", "bottle", lx, ly, z0, z0 + 26.0, 6.0)
    f.cyl(f"{tag}_neck", "bottle", lx, ly, z0 + 26.0, z0 + 37.0, 2.2)


def wine_glass(f, tag, lx, ly, z0):
    """A small wine glass standing on z0."""
    f.cyl(f"{tag}_cup", "glass", lx, ly, z0 + 3.0, z0 + 11.0, 3.2)
    f.cyl(f"{tag}_stem", "glass", lx, ly, z0, z0 + 3.0, 1.2)


def tapas_bowl(f, tag, lx, ly, z0, seed):
    """A small tapas bowl with olives: a dark stone bowl and green olive ellipsoids."""
    rng = random.Random(seed)
    f.cyl(f"{tag}_bowl", "darkstone", lx, ly, z0, z0 + 9.0, 13.0)
    for _ in range(3):
        f.ell(f"{tag}_olive", "leafb", lx + rng.uniform(-6.0, 6.0), ly + rng.uniform(-6.0, 6.0),
              z0 + 10.0, 3.5, 3.5, 3.0)


def tapas_table(f, tag, lx, ly, ztop, seed, parasol=False, site_idx=0):
    """A small square tapas table for four: stone top, pedestal, four chairs, tapas bowls with
    olives, plates, glasses, a bottle and a candle; optional parasol."""
    f.box(f"{tag}_top", "stonelight", lx, ly, ztop + 72.0, ztop + 80.0, 100.0, 100.0)
    f.cyl(f"{tag}_ped", "blackmetal", lx, ly, ztop, ztop + 72.0, 7.0)
    f.cyl(f"{tag}_foot", "blackmetal", lx, ly, ztop, ztop + 6.0, 30.0)
    for a in (0.0, 90.0, 180.0, 270.0):
        g = f.sub(lx, ly, a)
        # chair centred 100 cm out along the sub-frame's +lx, facing back to the table
        g.box(f"{tag}_seat", "cream", 100.0, 0.0, ztop + 42.0, ztop + 50.0, 44.0, 44.0)
        g.box(f"{tag}_seatpad", "red", 100.0, 0.0, ztop + 50.0, ztop + 53.0, 38.0, 38.0)
        g.box(f"{tag}_backr", "blackmetal", 121.0, 0.0, ztop + 42.0, ztop + 96.0, 6.0, 44.0)
        g.box(f"{tag}_backpad", "red", 116.5, 0.0, ztop + 56.0, ztop + 88.0, 4.0, 36.0)
        for sx in (83.0, 117.0):
            for sy in (-17.0, 17.0):
                g.box(f"{tag}_cleg", "blackmetal", sx, sy, ztop, ztop + 42.0, 4.0, 4.0)
    for (px, py, i) in ((30.0, 0.0, 0), (-30.0, 0.0, 1), (0.0, 30.0, 2), (0.0, -30.0, 3)):
        f.cyl(f"{tag}_plate", "white", lx + px, ly + py, ztop + 80.0, ztop + 82.5, 11.0)
        tapas_bowl(f, f"{tag}_tapa{i}", lx + px * 0.45, ly + py * 0.45, ztop + 80.0, seed + i * 17)
    wine_glass(f, tag + "_glass_a", lx + 18.0, ly + 18.0, ztop + 80.0)
    wine_glass(f, tag + "_glass_b", lx - 18.0, ly - 18.0, ztop + 80.0)
    bottle(f, tag + "_bottle", lx - 10.0, ly + 22.0, ztop + 80.0)
    f.cyl(f"{tag}_candle", "bulb", lx + 22.0, ly - 14.0, ztop + 80.0, ztop + 90.0, 3.5)
    if parasol:
        mk = "cream" if (site_idx % 2 == 0) else "red"
        f.cyl(f"{tag}_pole", "blackmetal", lx, ly, ztop + 80.0, ztop + 248.0, 3.5)
        f.ell(f"{tag}_canopy", mk, lx, ly, ztop + 249.0, 165.0, 165.0, 24.0)
        f.cyl(f"{tag}_finial", "steel", lx, ly, ztop + 271.0, ztop + 283.0, 4.0)
        bump("parasols")
    bump("tapas_tables")


def bench(f, tag, lx, ly, ztop):
    """A back bench facing +lx (the view), for two people."""
    f.box(f"{tag}_seat", "cream", lx, ly, ztop + 44.0, ztop + 52.0, 48.0, 300.0)
    f.box(f"{tag}_pad", "red", lx, ly, ztop + 52.0, ztop + 58.0, 42.0, 290.0)
    f.box(f"{tag}_back", "blackmetal", lx - 22.0, ly, ztop + 52.0, ztop + 92.0, 5.0, 300.0)
    f.box(f"{tag}_backpad", "red", lx - 19.0, ly, ztop + 60.0, ztop + 86.0, 3.0, 280.0)
    for sy in (-125.0, 125.0):
        f.box(f"{tag}_leg", "blackmetal", lx, ly + sy, ztop, ztop + 44.0, 44.0, 8.0)


def telescope(f, tag, lx, ly, ztop):
    f.cyl(f"{tag}_foot", "blackmetal", lx, ly, ztop, ztop + 8.0, 24.0)
    f.cyl(f"{tag}_post", "blackmetal", lx, ly, ztop + 8.0, ztop + 125.0, 4.0)
    f.rod(f"{tag}_tube", "brass", lx, ly, ztop + 140.0, 70.0, 9.0, pitch=32.0)


def festoon(f, tag, corners, ztop):
    """Dark poles at corners with sagging lit wires between consecutive pairs (a closed loop)."""
    for (lx, ly) in corners:
        f.cyl(f"{tag}_pole", "blackmetal", lx, ly, ztop, ztop + 320.0, 4.5)
        f.cyl(f"{tag}_cap", "bulb", lx, ly, ztop + 320.0, ztop + 331.0, 5.0)
    for k in range(len(corners)):
        p0, p1 = corners[k], corners[(k + 1) % len(corners)]
        span = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        n = max(4, int(span / 90.0))
        prev = None
        for i in range(n + 1):
            t = i / float(n)
            sag = 50.0 * 4.0 * t * (1.0 - t)
            p = (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t, ztop + 320.0 - sag)
            if prev is not None:
                mx, my, mz = (prev[0] + p[0]) / 2.0, (prev[1] + p[1]) / 2.0, (prev[2] + p[2]) / 2.0
                ln = math.hypot(p[0] - prev[0], p[1] - prev[1])
                ang = math.degrees(math.atan2(p[1] - prev[1], p[0] - prev[0]))
                f.box(f"{tag}_wire", "blackmetal", mx, my, mz - 1.5, mz + 1.5, ln + 4.0, 2.0, yaw=ang)
            if 0 < i < n and i % 2 == 0:
                f.ell(f"{tag}_bulb", "bulb", p[0], p[1], p[2] - 8.0, 4.0, 4.0, 5.0)
            prev = p


# ------------------------------------------------------------------ the tapas bar
def side_window(f, tag, lx_c, side, za):
    """A warm-glass window on a bar side wall, framed with perimeter navy bars (never a solid slab)."""
    ly_c = side * 788.0          # the wall face is at +/-788: the pane sits flush on it
    f.box(f"{tag}_pane", "warm", lx_c, ly_c, za + 90.0, za + 210.0, 200.0, 5.0)
    o = side * 794.0             # frame bars butt the pane's outer face (791), never inside it
    # horizontal bars between the verticals, verticals between the horizontals: butt joints, no overlaps
    f.box(f"{tag}_fbar_t", "navy", lx_c, o, za + 210.0, za + 218.0, 200.0, 6.0)
    f.box(f"{tag}_fbar_b", "navy", lx_c, o, za + 82.0, za + 90.0, 200.0, 6.0)
    for s in (-1.0, 1.0):
        f.box(f"{tag}_fbar_v", "navy", lx_c + s * 104.0, o, za + 90.0, za + 210.0, 8.0, 6.0)


def build_bar(f, tag, za, name):
    """The whitewashed tapas bar on the back tier: walls round the openings, hatch, counter, roof."""
    # back wall (centre lx -1138, thickness 24, ly -800..800): door opening ly -55..55, window ly 480..640
    for (ly0, ly1) in ((-800.0, -55.0), (55.0, 480.0), (640.0, 800.0)):
        f.box(f"{tag}_bwall", "white", -1138.0, (ly0 + ly1) / 2.0, za, za + 300.0, 24.0, ly1 - ly0)
    f.box(f"{tag}_bwall", "white", -1138.0, 0.0, za + 210.0, za + 300.0, 24.0, 110.0)      # door lintel
    f.box(f"{tag}_bwall", "white", -1138.0, 560.0, za, za + 100.0, 24.0, 160.0)           # below window
    f.box(f"{tag}_bwall", "white", -1138.0, 560.0, za + 220.0, za + 300.0, 24.0, 160.0)    # above window
    f.box(f"{tag}_bpane", "warm", -1138.0, 560.0, za + 100.0, za + 220.0, 5.0, 160.0)
    f.box(f"{tag}_bdoor", "red", -1138.0, 0.0, za, za + 210.0, 6.0, 110.0)                # red back door
    f.box(f"{tag}_bhandle", "steel", -1144.0, 38.0, za + 100.0, za + 108.0, 6.0, 18.0)
    # side walls (centres ly +/-788, thickness 24): runs between the back wall inner face (-1126) and
    # the front wall inner face (-462), so the corners butt instead of overlapping
    for s in (1.0, -1.0):
        for (lx0, lx1) in ((-1126.0, -920.0), (-680.0, -462.0)):
            f.box(f"{tag}_swall", "white", (lx0 + lx1) / 2.0, s * 788.0, za, za + 300.0, lx1 - lx0, 24.0)
        f.box(f"{tag}_swall", "white", -800.0, s * 788.0, za, za + 90.0, 240.0, 24.0)
        f.box(f"{tag}_swall", "white", -800.0, s * 788.0, za + 210.0, za + 300.0, 240.0, 24.0)
        side_window(f, f"{tag}_swin", -800.0, s, za)
    # front wall (centre lx -450, thickness 24, ly -800..800): two windows and a central serving hatch
    for (ly0, ly1) in ((-800.0, -680.0), (-300.0, -200.0), (200.0, 300.0), (680.0, 800.0)):
        f.box(f"{tag}_fwalls", "white", -450.0, (ly0 + ly1) / 2.0, za, za + 300.0, 24.0, ly1 - ly0)
    for (ly0, ly1) in ((-680.0, -300.0), (300.0, 680.0)):
        cy = (ly0 + ly1) / 2.0
        f.box(f"{tag}_fwallb", "white", -450.0, cy, za, za + 90.0, 24.0, ly1 - ly0)
        f.box(f"{tag}_fwalla", "white", -450.0, cy, za + 210.0, za + 300.0, 24.0, ly1 - ly0)
        f.box(f"{tag}_fwinpane", "warm", -450.0, cy, za + 90.0, za + 210.0, 5.0, ly1 - ly0)
        # navy perimeter frame proud of the wall front face (-438), bars butting at the corners
        f.box(f"{tag}_fwintrim_t", "navy", -432.0, cy, za + 210.0, za + 218.0, 6.0, ly1 - ly0)
        f.box(f"{tag}_fwintrim_b", "navy", -432.0, cy, za + 82.0, za + 90.0, 6.0, ly1 - ly0)
        for s in (-1.0, 1.0):
            f.box(f"{tag}_fwintrim_v", "navy", -432.0, cy + s * ((ly1 - ly0) / 2.0 + 3.0),
                  za + 90.0, za + 210.0, 6.0, 6.0)
        # stone sill butted to the wall face under the frame
        f.box(f"{tag}_sill", "stonelight", -422.0, cy, za + 70.0, za + 82.0, 32.0, (ly1 - ly0) + 32.0)
    f.box(f"{tag}_lintel", "white", -450.0, 0.0, za + 230.0, za + 300.0, 24.0, 400.0)     # hatch lintel
    # red fascia on the lintel front face, lit name just proud of it, facing the terraces (+lx)
    f.box(f"{tag}_fascia", "red", -434.0, 0.0, za + 240.0, za + 296.0, 8.0, 620.0)
    f.box(f"{tag}_signstrip", "bulb", -430.0, 0.0, za + 235.0, za + 240.0, 4.0, 600.0)
    f.text(f"{tag}_sign", name, -426.0, 0.0, za + 268.0, 34.0, (255, 230, 190))
    # interior seen through the hatch: serving counter with tapas bowls, back shelves, pendants
    f.box(f"{tag}_counter", "darkmetal", -560.0, 0.0, za, za + 96.0, 70.0, 640.0)
    f.box(f"{tag}_ctop", "stonelight", -560.0, 0.0, za + 96.0, za + 104.0, 86.0, 656.0)
    for j, ly in enumerate((-240.0, -120.0, 0.0, 120.0, 240.0)):
        tapas_bowl(f, f"{tag}_cbowl{j}", -560.0, ly, za + 104.0, 745100 + j)
    f.box(f"{tag}_glassguard", "glass", -520.0, 0.0, za + 104.0, za + 140.0, 4.0, 640.0)
    for z in (za + 150.0, za + 205.0):
        f.box(f"{tag}_shelf", "stonelight", -1108.0, 0.0, z, z + 6.0, 36.0, 700.0)
        for j in range(7):
            mk = ("warm", "glass", "bottle")[j % 3]
            f.cyl(f"{tag}_shelfjar", mk, -1108.0, -300.0 + j * 100.0, z + 6.0, z + 30.0, 9.0)
    for ly in (-160.0, 160.0):
        f.cyl(f"{tag}_pendrod", "blackmetal", -450.0, ly, za + 214.0, za + 230.0, 2.0)
        f.ell(f"{tag}_pendbulb", "bulb", -450.0, ly, za + 207.0, 7.0, 7.0, 8.0)
    # bar stools at the counter on the back-tier apron (lx -490 stands on za)
    for ly in (-200.0, 0.0, 200.0):
        f.cyl(f"{tag}_stool_seat", "cream", -490.0, ly, za + 72.0, za + 80.0, 21.0)
        f.cyl(f"{tag}_stool_post", "blackmetal", -490.0, ly, za + 8.0, za + 72.0, 3.5)
        f.cyl(f"{tag}_stool_foot", "blackmetal", -490.0, ly, za, za + 8.0, 20.0)
    # flat roof slab with red front fascia, capped parapet, planted roof boxes and a vent
    f.box(f"{tag}_proof", "white", -794.0, 0.0, za + 300.0, za + 332.0, 712.0, 1624.0)
    f.box(f"{tag}_proofascia", "red", -434.0, 0.0, za + 300.0, za + 332.0, 8.0, 1400.0)
    for s in (1.0, -1.0):
        f.box(f"{tag}_rpar_s", "white", -794.0, s * 800.0, za + 332.0, za + 382.0, 696.0, 24.0)
        f.box(f"{tag}_rparcap_s", "red", -794.0, s * 800.0, za + 382.0, za + 390.0, 712.0, 32.0)
    f.box(f"{tag}_rpar_f", "white", -442.0, 0.0, za + 332.0, za + 382.0, 24.0, 1624.0)
    f.box(f"{tag}_rparcap_f", "red", -442.0, 0.0, za + 382.0, za + 390.0, 32.0, 1616.0)
    f.box(f"{tag}_rpar_b", "white", -1150.0, 0.0, za + 332.0, za + 382.0, 24.0, 1624.0)
    f.box(f"{tag}_rparcap_b", "red", -1150.0, 0.0, za + 382.0, za + 390.0, 32.0, 1616.0)
    for ly in (-420.0, 0.0, 420.0):
        shrub_planter(f, f"{tag}_roofpl", -794.0, ly, za + 332.0)
    f.box(f"{tag}_vent", "white", -1020.0, -600.0, za + 332.0, za + 410.0, 90.0, 90.0)
    f.box(f"{tag}_ventcap", "red", -1020.0, -600.0, za + 410.0, za + 418.0, 110.0, 110.0)
    # a framed TAPAS menu board on the back tier, in front of the solid front-wall run
    g = f.sub(-500.0, 720.0, 200.0)
    for sx in (-34.0, 34.0):
        g.box(f"{tag}_menu_post", "blackmetal", -4.5, sx, za, za + 95.0, 4.0, 4.0)
    g.box(f"{tag}_menu_board", "blackmetal", 0.0, 0.0, za + 62.0, za + 152.0, 5.0, 86.0)
    g.box(f"{tag}_menu_paper", "white", 3.0, 0.0, za + 68.0, za + 146.0, 1.0, 74.0)
    g.text(f"{tag}_menu_text", "TAPAS", 4.0, 0.0, za + 108.0, 13.0, (150, 40, 40))
    bump("bars")


def build_shell(f, tag, plan):
    """Foundations, the three stepped slabs and paver decks, white risers with red trim, stairs,
    side parapets with stone caps, back parapet flanking the bar with lit gate piers, and the
    front glass view rail."""
    za, zm, zf = plan["za"], plan["zm"], plan["zf"]
    decks = (za, zm, zf)
    f.box(f"{tag}_found_front", "stone", LX1, 0.0, plan["band_min"][2] - FOUND_BELOW, zf - 5.0, 120.0, 2 * LYH + 240.0)
    f.box(f"{tag}_found_back", "stone", LX0, 0.0, plan["band_min"][0] - FOUND_BELOW, za - 5.0, 120.0, 2 * LYH + 240.0)
    side_runs = ((-1140.0, -400.0), (-400.0, 400.0), (400.0, 1140.0))
    for k, (lx0, lx1) in enumerate(side_runs):
        for s in (1.0, -1.0):
            f.box(f"{tag}_found_side", "stone", (lx0 + lx1) / 2.0, s * LYH,
                  plan["band_min"][k] - FOUND_BELOW, decks[k] - 5.0, lx1 - lx0, 120.0)
    for k, (lx0, lx1) in enumerate(TIER_EDGES):
        deck = decks[k]
        slab_lx1 = lx1 - 20.0 if k < 2 else lx1
        f.box(f"{tag}_slab", "concrete", (lx0 + slab_lx1) / 2.0, 0.0, deck - 35.0, deck - 5.0,
              slab_lx1 - lx0, 2 * LYH)
        nx = max(1, int(round((lx1 - lx0) / 114.0)))
        ny = max(1, int(round(2 * LYH / 112.0)))
        for i in range(nx):
            for j in range(ny):
                f.boxc(f"{tag}_paver", "stonelight", lx0 + (i + 0.5) * (lx1 - lx0) / nx,
                       -LYH + (j + 0.5) * 2 * LYH / ny, deck - 2.5,
                       (lx1 - lx0) / nx - 2.0, 2 * LYH / ny - 2.0, 5.0)
    for (boundary, z_hi, z_lo) in ((-400.0, za, zm), (400.0, zm, zf)):
        for s in (1.0, -1.0):
            lo = AISLE if s > 0 else -LYH
            hi = LYH if s > 0 else -AISLE
            f.box(f"{tag}_riser", "white", boundary - 10.0, (lo + hi) / 2.0, z_lo, z_hi - 5.0, 20.0, hi - lo)
            f.box(f"{tag}_risertrim", "red", boundary + 3.0, (lo + hi) / 2.0, z_hi - 60.0, z_hi - 5.0, 6.0, hi - lo)
    stairs(f, tag + "_st_ab", -400.0, za, zm)
    stairs(f, tag + "_st_bc", 400.0, zm, zf)
    # white side parapets with stone caps, stepped per tier; front run butts the glass rail shoe
    side_par_runs = ((-1200.0, -400.0), (-400.0, 400.0), (400.0, 1183.0))
    for k, (lx0, lx1) in enumerate(side_par_runs):
        for s in (1.0, -1.0):
            f.box(f"{tag}_par_side", "white", (lx0 + lx1) / 2.0, s * (LYH - 12.0), decks[k], decks[k] + 55.0,
                  lx1 - lx0, 24.0)
            f.box(f"{tag}_parcap_side", "stone", (lx0 + lx1) / 2.0, s * (LYH - 12.0), decks[k] + 55.0, decks[k] + 63.0,
                  lx1 - lx0, 32.0)
    # back parapet in two runs flanking the bar, butted to the side parapets, with lit
    # gate piers at their inner ends
    for s in (1.0, -1.0):
        cy = s * 1008.0
        f.box(f"{tag}_par_back", "white", LX0 + 12.0, cy, za, za + 55.0, 24.0, 136.0)
        f.box(f"{tag}_parcap_back", "stone", LX0 + 12.0, cy, za + 55.0, za + 63.0, 32.0, 136.0)
        f.box(f"{tag}_pier", "stone", -1170.0, s * 880.0, za, za + 190.0, 60.0, 60.0)
        f.box(f"{tag}_piercap", "bulb", -1170.0, s * 880.0, za + 190.0, za + 200.0, 64.0, 64.0)
    glass_rail_along_y(f, tag + "_rail_front", LX1 - 12.0, -LYH + 40.0, LYH - 40.0, zf)


def build_site(b, tag, plan, name, site_idx):
    """Queue one whole tapas terrace for a passed candidate."""
    f = Frame(b, plan["x"], plan["y"], plan["yaw"])
    za, zm, zf = plan["za"], plan["zm"], plan["zf"]
    build_shell(f, tag, plan)
    build_bar(f, tag, za, name)
    # middle tier: two tapas tables with parasols either side of the stair aisle
    tapas_table(f, tag + "_mid_n", -40.0, 620.0, zm, 745200 + site_idx * 100 + 1, parasol=True, site_idx=site_idx)
    tapas_table(f, tag + "_mid_s", -40.0, -620.0, zm, 745200 + site_idx * 100 + 2, parasol=True, site_idx=site_idx + 1)
    festoon(f, tag + "_fest_m", [(-360.0, -980.0), (-360.0, 980.0), (360.0, 980.0), (360.0, -980.0)], zm)
    # front tier: two tapas tables, bay-facing benches and a telescope at the view rail
    tapas_table(f, tag + "_front_n", 780.0, 600.0, zf, 745200 + site_idx * 100 + 3, parasol=False)
    tapas_table(f, tag + "_front_s", 780.0, -600.0, zf, 745200 + site_idx * 100 + 4, parasol=True, site_idx=site_idx)
    bench(f, tag + "_bench_n", 1020.0, 880.0, zf)
    bench(f, tag + "_bench_s", 1020.0, -880.0, zf)
    telescope(f, tag + "_scope", 1075.0, 0.0, zf)
    potted_olive(f, tag + "_ol_front_n", 1050.0, 600.0, zf, 745300 + site_idx * 100 + 1, planter_r=85.0, h=360.0)
    potted_olive(f, tag + "_ol_front_s", 1050.0, -600.0, zf, 745300 + site_idx * 100 + 2, planter_r=85.0, h=360.0)
    festoon(f, tag + "_fest_f", [(440.0, -980.0), (440.0, 980.0), (1100.0, 980.0), (1100.0, -980.0)], zf)
    # back tier corners: olives flanking the bar and shrubs by the gate piers
    potted_olive(f, tag + "_ol_bar_n", -700.0, 980.0, za, 745300 + site_idx * 100 + 3)
    potted_olive(f, tag + "_ol_bar_s", -700.0, -980.0, za, 745300 + site_idx * 100 + 4)
    shrub_planter(f, tag + "_shrub_n", -1050.0, 900.0, za)
    shrub_planter(f, tag + "_shrub_s", -1050.0, -900.0, za)
    f.light(f"{tag}_hatch_light", -520.0, 0.0, za + 250.0, 1800.0, 2600.0)
    f.light(f"{tag}_mid_light", -40.0, 0.0, zm + 300.0, 1400.0, 2700.0)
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

    blocks = OP.district_blocks("hillside")
    log(f"candidates: {len(blocks)} hillside blocks {blocks} with {len(OFFSETS)} offsets each, "
        f"facings {FACINGS} deg (views face the city and the bay)")

    b = Batch()
    built = 0
    tried = 0
    for block in blocks:
        if built >= MAXB:
            break
        for (ox, oy) in OFFSETS:
            if built >= MAXB:
                break
            tried += 1
            plan = evaluate(clear, block, ox, oy)
            if plan is None:
                continue
            tag = f"t{built:02d}_"
            name = NAMES[built % len(NAMES)]
            hx = math.hypot(LX1 - LX0, 2 * LYH) / 2.0 + 400.0   # rotated footprint box, plus margin
            x0, x1 = plan["x"] - hx, plan["x"] + hx
            y0, y1 = plan["y"] - hx, plan["y"] + hx
            z0 = plan["zlo"]
            z1 = max(plan["za"], plan["zm"], plan["zf"]) + 500.0
            if not clear.is_clear(x0, x1, y0, y1, z0, z1, 50.0,
                                  what=f"{tag} {name} tapas terrace ({plan['where']})"):
                continue
            build_site(b, tag, plan, name, built)
            clear.claim(x0, x1, y0, y1, z0, z1)
            built += 1
            log(f"built {name} on {plan['where']} at ({plan['x']:.0f}, {plan['y']:.0f}) facing {plan['yaw']:.0f} deg "
                f"(decks {'/'.join(f'{d:.0f}' for d in (plan['za'], plan['zm'], plan['zf']))}, "
                f"drops {plan['za'] - plan['zm']:.0f}/{plan['zm'] - plan['zf']:.0f} cm, {plan['views']}/3 view lines)")
            break   # one terrace per block: keep the district's streets and villas untouched
    log(f"search: {tried} candidates tried, {built} tapas terrace(s) built")

    b.flush()
    log(f"done: {built} tapas terraces, {COUNT}")
    if not built:
        log("WARNING: no hillside street site passed every check this run; nothing was built")


try:
    main()
except Exception:
    log("ERROR")
    log(traceback.format_exc())
with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w") as fh:
    fh.write("\n".join(LOG) + "\n")
print("PAR_TAPAS_TERRACES DONE")
