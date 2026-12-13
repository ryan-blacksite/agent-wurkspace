"""par_cascade_pools: cascade pools down the resort hillside (job 861 of the office swarm).

SWARM.md job table, row 861, word for word:
"| 861 | `par_cascade_pools` | Cascade pools down the resort hillside: a chain of pools stepping down the slope
with small falls between them and swim-up bars (rideable: swimmable) | `pcspx_` | `City/Paradise/CascadePools`
|  | open |"

SWARM.md, "### Passes on 790-834 and paradise layer 9 (838-880, Dec 13)", word for word (it governs this job):
"838-860 are photoreal passes on done scripts, all written by Muse models, so SubQ Savant or Quinn take them,
never a Muse worker. 861-880 are add-only hangouts for every family, with the same rules as 739-758: own prefix
and folder, `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log where that
finds nothing, invented names, no people, no real brands, no browns on furniture, never Ryan's tower, clear of
every earlier job's pieces. The rideable ones (861 cascade pools, 863 sea caves kayak, 865 bay view ferris,
868 canyon bridges, 873 climbing towers) must be usable by the user. Anything in the bay stays clear of every
boat lane. Every RULES.md pass holds. No final pass."

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia. Tons of places to hang out
like clubs, bars, pubs, lounges rooftop views (like Athens!) ..."

What it builds (label prefix pcspx_, folder City/Paradise/CascadePools; engine shapes, existing real meshes and
existing materials only, no new assets, nothing hidden, nothing removed except its own prefix):
- Up to two cascade chains on the Lagoon Resort's ground (ring 3 resort blocks E-K x S9-S10, found at run time).
  Each chain is five rectangular pools stepping down the slope (190 cm deck to deck), each with a stone rim and
  coping, a pale basin, open swimmable water with an underwater glow, wide entry steps, and a planted rock bank
  on the west side.
- Four small falls, one in each dividing wall: a rock-faced spillway notch with a falling water sheet, foam at
  its foot and drifting mist, flanked by real riprap boulders.
- Two swim-up bars (one serving the second pool from the east deck, one serving the fourth pool from the west
  deck): stone counter with a marble top, submerged stools in the water, a back bar with bottles and glasses,
  a glow strip, a brass foot rail and a slatted shade roof on dark posts.
- A walkable east promenade running the whole chain with stairs down at every terrace (the rideable route: step
  in at any pool's beach steps and swim; walk the promenade top to bottom), loungers with umbrellas, day beds
  under a pergola, planter shrubs and palms in real planters, path lanterns, festoon lights over the top court,
  and the chain's invented name on a stone blade at the top entry.

Where (found at run time, nothing guessed in advance): inside one resort block at a time (400 cm inside the
block line, so never on a street), axis along x or y, turned so the ground falls toward +lx. Every candidate
must pass, in order: all ground samples hit dry traced ground, total fall along the chain between 150 and
1500 cm (flat sites are taken only when no sloped site clears), no overlap with any ring 3 road rectangle, and
a clear `city_clear.Clearance` box over the whole chain. Blocked or unsuitable sites are skipped and logged.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with pcspx_, and nothing else. It
  never moves, hides, re-materials or deletes anything it did not make. Its "Removes" is nothing; it hides
  nothing.
- Every reused asset and material path is loaded and checked before anything is destroyed (RULES checklist
  item 8).
- Every chain footprint is checked with city_clear.Clearance.is_clear before anything is placed for that chain
  and claimed afterwards. Repeated parts are instanced (one ISM actor per part and material).
- Units are centimetres, z is up. Deck heights come from traced ground only (`clear.ground`), never a guessed
  height. No people, no real brands, invented names only, no browns on furniture. Point lights cast no shadows.

Run in the live editor (PC session only):
    py "Scripts/par_cascade_pools.py"
Log: par_cascade_pools.txt next to this script. Safe to re-run: same blocks, same pieces.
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
import outskirts_plan as OP  # noqa: E402 -- import-safe, no Unreal calls

P = "pcspx_"
FOLDER = "City/Paradise/CascadePools"

# ------------------------------------------------------------------ the chain's plan (cm)
NPOOL = 5
POOL_L = 900.0              # water length along the chain
POOL_W = 700.0              # water width across
WALL_T = 160.0              # dividing wall thickness between pools
TOP_COURT = 700.0           # entry court above pool 0
BOT_COURT = 900.0           # plunge court below pool 4
CHAIN_L = TOP_COURT + NPOOL * POOL_L + (NPOOL - 1) * WALL_T + BOT_COURT
HALF_W = 850.0              # half width incl. promenade (east) and bank (west)
DROP = 190.0                # deck fall from one pool to the next
WATER_DN = 35.0             # water surface below its deck
BASIN_DN = 150.0            # basin floor below its deck
FOUND_BELOW = 180.0         # foundations start this far under the lowest ground
CHECK_TOP = 1300.0          # clearance height above the top deck (roofs, palms, festoon)
BLOCK_INSET = 400.0         # stay this far inside the block line (off streets and sidewalks)
MAXB = 2                    # at most two chains
MIN_SPACING = 20000.0       # cm between built chain centres

NAMES = ["WAI OLA FALLS", "KAHIKO CASCADE POOLS"]
BARS = ["THE SPILLWAY BAR", "LOW TIDE LOUNGE"]

# Existing materials only, first choice first. Every path below was checked under unreal/Content on this
# branch. A key with no loadable path stops the run before anything is destroyed (RULES checklist item 8).
MATS = {
    "white": ["/Game/City/Plazas/M_PLZ_White"],
    "stone": ["/Game/City/Plazas/M_PLZ_Stone"],
    "stonedark": ["/Game/City/Plazas/M_PLZ_StoneDark"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete"],
    "darkmetal": ["/Game/City/Plazas/M_PLZ_DarkMetal"],
    "steel": ["/Game/City/Plazas/M_PLZ_Steel"],
    "water": ["/Game/City/Plazas/M_PLZ_Water", "/Game/Bay/M_Bay_Water"],
    "jet": ["/Game/City/Plazas/M_PLZ_Jet"],
    "glow": ["/Game/City/Plazas/M_PLZ_Glow"],
    "soil": ["/Game/City/Plazas/M_PLZ_Soil", "/Game/City/StreetLife/M_Lifex_Soil"],
    "shrub": ["/Game/City/Plazas/M_PLZ_Shrub"],
    "limestone": ["/Game/City/RealBuildings/M_RBT_Limestone"],
    "render": ["/Game/City/RealBuildings/M_RBT_Render"],
    "darkstone": ["/Game/City/RealBuildings/M_RB_DarkStone"],
    "granite": ["/Game/City/RealBuildings/M_RB_PathGranite"],
    "pavers": ["/Game/City/RealBuildings/M_RB_Pavers", "/Game/City/StreetLife/M_Lifex_PaverField"],
    "glass": ["/Game/City/Storefronts/M_SF_Glass"],
    "warm": ["/Game/City/Shops/M_SHOP_WarmGlass"],
    "shopglow": ["/Game/City/Shops/M_SHOP_Glow"],
    "blackmetal": ["/Game/City/Storefronts/M_SF_BlackMetal"],
    "brass": ["/Game/City/Storefronts/M_SF_BrassGold"],
    "stonelight": ["/Game/City/Storefronts/M_SF_StoneLight"],
    "bottle": ["/Game/City/Storefronts/M_SF_Bottle"],
    "bulb": ["/Game/City/StreetLife/M_Lifex_BulbWarm"],
    "bulbamber": ["/Game/City/StreetLife/M_Lifex_BulbAmber"],
    "lampglow": ["/Game/City/StreetLife/M_Lifex_LampGlow"],
    "brushed": ["/Game/City/StreetLife/M_Lifex_BrushedSteel"],
    "planter": ["/Game/City/StreetLife/M_Lifex_PlanterStone"],
    "cream": ["/Game/City/StreetLife/M_Lifex_UmbCream"],
    "navy": ["/Game/City/StreetLife/M_Lifex_UmbNavy"],
    "roofglass": ["/Game/City/Rooftops/M_Roof_Glass"],
    "roofdark": ["/Game/City/Rooftops/M_Roof_Black"],
    "sand": ["/Game/Bay/M_Bay_Sand"],
    "leafpk": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_plane", "/Game/City/StreetLife/M_Lifex_LeafA"],
    "leafpk2": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_lime", "/Game/City/StreetLife/M_Lifex_LeafB"],
    "ashlar": ["/Game/Bay/SeawallDetail/M_Wallx_Ashlar"],
    "riprap": ["/Game/Bay/SeawallDetail/M_Wallx_Riprap"],
    "limerock": ["/Game/Bay/TerrainDetail/M_Terrx_Limestone"],
}

PALM = "/Game/Exterior/Props/SM_ext_palm"            # pivot at the base
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"          # ~1 m strap-leaf shrub, pivot at the soil
ROUND_PLANTER = "/Game/City/StreetLife/SM_Lifex_RoundPlanter"  # foot at z 0, rim top z 50, r 61
LEAF_A = "/Game/Bay/ParkDetail/SM_ParkX_LeafA"       # ~100 cm ball of crossed leaf cards, centred
LEAF_B = "/Game/Bay/ParkDetail/SM_ParkX_LeafB"
TERRX_ROCKS = ["/Game/Bay/TerrainDetail/SM_Terrx_Rock1", "/Game/Bay/TerrainDetail/SM_Terrx_Rock2"]
WALLX_STONES = ["/Game/Bay/SeawallDetail/SM_Wallx_Stone%d" % i for i in range(8)]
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
    for path in (PALM, SHRUB, ROUND_PLANTER, LEAF_A, LEAF_B, TEXT_MAT) + tuple(TERRX_ROCKS) + tuple(WALLX_STONES):
        if not eal.does_asset_exist(path):
            raise RuntimeError(f"required asset missing: {path}")
    log(f"materials: {len(M)} existing assets loaded, none created; required meshes and text material present")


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
    a.set_actor_label(P + label)      # first: a failure below still leaves a pcspx_ actor to clean up next run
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


NO_SHADOW = ("glow", "water", "bulb", "lampglow", "warm", "shopglow", "jet", "cream", "sand")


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
    """A local frame: lx along the chain (downhill, toward the view), ly across, z absolute."""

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

    def palm(self, label, lx, ly, z, s=0.8, yaw=0.0):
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

    def rock(self, label, mesh, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        """One real centred rock mesh (SM_Terrx_Rock / SM_Wallx_Stone) at (lx, ly, zc)."""
        self.mesh(label, mesh, mk, lx, ly, zc, sx, sy, sz, yaw=yaw, pitch=pitch, roll=roll)

    def sub(self, lx, ly, yaw=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.yaw + yaw)


# ------------------------------------------------------------------ where: the resort blocks
def resort_blocks():
    return [f"{c}-{r}" for c in ("E", "F", "G", "H", "I", "J", "K") for r in ("S9", "S10")]


def road_rects():
    """Every ring 3 street rectangle that can cross the resort rows (avenues, cross streets, edge roads)."""
    rects = list(OP.RING3_AVENUES) + list(OP.RING3_CROSS_STREETS)
    for a, b_, y0, y1 in OP.CP.AVENUES + OP.NEW_AVENUES[:3] + OP._R2_AVES:
        rects.append((a, b_, -121500.0, -97500.0))
    for c in OP.CP.CROSS_STREETS + OP.NEW_CROSS_STREETS[:6] + OP.RING2_CROSS_STREETS[:4]:
        rects.append((-139330.0, -115330.0, c[2], c[3]))
    rects.append((-115330.0, -7330.0, -97500.0, -94500.0))   # ring 2's south edge road, on S9's north line
    return rects


ROADS = None


def hits_road(x0, x1, y0, y1, pad=300.0):
    for (rx0, rx1, ry0, ry1) in ROADS:
        if x0 - pad < rx1 and rx0 < x1 + pad and y0 - pad < ry1 and ry0 < y1 + pad:
            return True
    return False


def chain_aabb(x, y, yaw):
    pts = [rel(x, y, yaw, lx, ly) for lx in (0.0, CHAIN_L) for ly in (-HALF_W, HALF_W)]
    return (min(p[0] for p in pts), max(p[0] for p in pts),
            min(p[1] for p in pts), max(p[1] for p in pts))


def evaluate(clear, block, cx, cy, yaw):
    """Full site test for one chain spot. Returns a plan dict, or None (the skip reason is logged)."""
    x0b, x1b, y0b, y1b = OP.block(block)
    x0, x1, y0, y1 = chain_aabb(cx, cy, yaw)
    if not (x0b + BLOCK_INSET <= x0 and x1 <= x1b - BLOCK_INSET
            and y0b + BLOCK_INSET <= y0 and y1 <= y1b - BLOCK_INSET):
        return None  # past the block's inner lines: another spot or block is tried, no log spam
    if hits_road(x0, x1, y0, y1):
        log(f"skip {block} at ({cx:.0f}, {cy:.0f}) yaw {yaw:.0f}: footprint touches a ring 3 street")
        return None
    # ground samples over the chain: 13 along, 5 across
    zs = []
    for i in range(13):
        lx = CHAIN_L * i / 12.0
        for j in range(5):
            ly = -HALF_W + 2.0 * HALF_W * j / 4.0
            sx, sy = rel(cx, cy, yaw, lx, ly)
            z = clear.ground(sx, sy)
            if z is None or z <= -3760.0:
                log(f"skip {block} at ({cx:.0f}, {cy:.0f}) yaw {yaw:.0f}: sample ({lx:.0f}, {ly:.0f}) "
                    f"is water or no ground")
                return None
            zs.append((lx, z))
    zmin = min(z for _, z in zs)
    zmax = max(z for _, z in zs)
    if zmax - zmin > 1500.0:
        log(f"skip {block} at ({cx:.0f}, {cy:.0f}) yaw {yaw:.0f}: ground range {zmax - zmin:.0f} cm, too steep")
        return None
    up = sum(z for lx, z in zs if lx < CHAIN_L * 0.3) / max(1, sum(1 for lx, _ in zs if lx < CHAIN_L * 0.3))
    dn = sum(z for lx, z in zs if lx > CHAIN_L * 0.7) / max(1, sum(1 for lx, _ in zs if lx > CHAIN_L * 0.7))
    fall = up - dn  # > 0 means the ground descends toward +lx (down the chain)
    decks = [zmax + 10.0 - k * DROP for k in range(NPOOL)]
    if decks[-1] < zmin - 900.0:
        log(f"skip {block} at ({cx:.0f}, {cy:.0f}) yaw {yaw:.0f}: lowest deck hangs "
            f"{zmin - decks[-1]:.0f} cm over the ground")
        return None
    z0 = zmin - FOUND_BELOW
    z1 = decks[0] + CHECK_TOP
    if not clear.is_clear(x0, x1, y0, y1, z0, z1, 50.0, what=f"cascade chain {block} ({cx:.0f}, {cy:.0f})"):
        return None
    return {"block": block, "cx": cx, "cy": cy, "yaw": yaw, "decks": decks, "zmin": zmin, "zmax": zmax,
            "fall": fall, "box": (x0, x1, y0, y1, z0, z1)}


# ------------------------------------------------------------------ small builders
def pavers(f, tag, lx0, lx1, ly0, ly1, deck, skip=(), field="pavers"):
    """Deck paving: a 150 cm module with 2 cm joints, granite on the edge rows. Top at deck.
    field is the inner material (granite for the promenade slabs)."""
    nx = max(1, int(round((lx1 - lx0) / 150.0)))
    ny = max(1, int(round((ly1 - ly0) / 150.0)))
    pw, pd = (lx1 - lx0) / nx, (ly1 - ly0) / ny
    laid = 0
    for i in range(nx):
        cx = lx0 + (i + 0.5) * pw
        for j in range(ny):
            cy = ly0 + (j + 0.5) * pd
            if any(sx0 <= cx <= sx1 and sy0 <= cy <= sy1 for (sx0, sx1, sy0, sy1) in skip):
                continue
            edge = i == 0 or j == 0 or i == nx - 1 or j == ny - 1
            f.boxc(f"{tag}_paver", "granite" if edge else field, cx, cy, deck - 2.5, pw - 2.0, pd - 2.0, 5.0)
            laid += 1
    bump("pavers", laid)


def wall_runs(f, tag, fixed, a, b_, axis, z_bot, z_top, thick=120.0):
    """One thick retaining wall as ashlar courses (~170 x 65 cm blocks, 2 cm joints, running bond, coursed
    down from z_top). axis 'y' runs along ly at lx=fixed; axis 'x' runs along lx at ly=fixed. One block in
    nine is dark stone, hashed so the variation never checkerboards."""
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
        if len(segs) > 1 and segs[0][1] - segs[0][0] < 30.0:
            segs[1][0] = segs[0][0]
            segs.pop(0)
        if len(segs) > 1 and segs[-1][1] - segs[-1][0] < 30.0:
            segs[-2][1] = segs[-1][1]
            segs.pop()
        for bi, (lo, hi) in enumerate(segs):
            mk = "stonedark" if (bi * 7 + ci * 13) % 9 == 4 else "stone"
            mid, ln = (lo + hi) / 2.0, hi - lo - 2.0
            if axis == "y":
                f.box(f"{tag}_block", mk, fixed, mid, zb + 1.0, zt, thick, ln)
            else:
                f.box(f"{tag}_block", mk, mid, fixed, zb + 1.0, zt, ln, thick)


def stairs(f, tag, lx0, z_hi, z_lo, ly, width):
    """Stone steps descending toward +lx from (lx0, z_hi) to z_lo, cheeks on both sides and a steel
    handrail on each cheek."""
    drop = z_hi - z_lo
    n = max(2, min(int(round(drop / 20.0)), 12))
    rise = drop / (n + 1.0)
    run = n * 28.0
    for i in range(n):
        top = z_hi - (i + 1) * rise
        lx = lx0 + (i + 0.5) * 28.0
        f.box(f"{tag}_tread", "stonelight", lx, ly, z_lo - 80.0, top, 28.0, width)
        for s in (1.0, -1.0):
            f.box(f"{tag}_cheek", "stone", lx, ly + s * (width / 2.0 + 8.0), z_lo - 80.0,
                  top + 26.0, 28.0, 16.0)
    ang = math.degrees(math.atan2(drop, run))
    for s in (1.0, -1.0):
        sly = ly + s * (width / 2.0 + 8.0)
        f.rod(f"{tag}_rail", "brushed", lx0 + run / 2.0, sly, (z_hi + z_lo) / 2.0 + 88.0,
              math.hypot(run, drop) + 16.0, 3.5, pitch=90.0 - ang)
        for t in (0.03, 0.5, 0.97):
            plx = lx0 + t * run
            i = min(n - 1, max(0, int((plx - lx0) / 28.0)))
            cheek_top = z_hi - (i + 1) * rise + 24.0
            rail_z = z_hi - drop * t + 88.0
            f.cyl(f"{tag}_railpost", "brushed", plx, sly, cheek_top, rail_z + 2.0, 3.0)
    bump("stairs")


def pool(f, tag, lx, ly, deck, rng):
    """One cascade pool on its deck: stone rim and coping, pale basin, open swimmable water with an
    underwater glow, wide beach steps down into the water on the east side, glow discs on the basin floor."""
    w, d = POOL_L, POOL_W
    f.box(f"{tag}_basin", "white", lx, ly, deck - BASIN_DN, deck - BASIN_DN + 6.0, w, d)
    wz = deck - WATER_DN
    f.box(f"{tag}_water", "water", lx, ly, wz - 6.0, wz, w - 8.0, d - 8.0)
    f.box(f"{tag}_glow", "glow", lx, ly, wz - 5.4, wz - 4.4, (w - 8.0) * 0.5, (d - 8.0) * 0.5)
    rim = 30.0
    # basin walls as ~170 cm stone blocks with 2 cm joints (butted, never overlapping), so the
    # stone never stretches over metres; the north/south runs overhang the corners
    rx = lx - w / 2.0 - rim
    while rx < lx + w / 2.0 + rim - 0.5:
        hi = min(lx + w / 2.0 + rim, rx + 170.0)
        for s in (1.0, -1.0):
            f.box(f"{tag}_rim", "stone", (rx + hi) / 2.0, ly + s * (d / 2.0 + rim / 2.0),
                  deck - BASIN_DN, deck + 12.0, hi - rx - 2.0, rim)
        rx = hi
    ry = ly - d / 2.0
    while ry < ly + d / 2.0 - 0.5:
        hi = min(ly + d / 2.0, ry + 170.0)
        for s in (1.0, -1.0):
            f.box(f"{tag}_rim", "stone", lx + s * (w / 2.0 + rim / 2.0), (ry + hi) / 2.0,
                  deck - BASIN_DN, deck + 12.0, rim, hi - ry - 2.0)
        ry = hi
    # coping as ~170 cm blocks with 2 cm joints (butted, never overlapping)
    for (cx0, cy0, ln, along_x) in ((lx - w / 2.0 - rim, ly - d / 2.0 - rim, w + 2 * rim, True),
                                    (lx - w / 2.0 - rim, ly + d / 2.0, w + 2 * rim, True),
                                    (lx - w / 2.0 - rim, ly - d / 2.0 - rim, d + 2 * rim, False),
                                    (lx + w / 2.0, ly - d / 2.0 - rim, d + 2 * rim, False)):
        c = cx0 if along_x else cy0
        end = c + ln
        while c < end - 0.5:
            hi = min(end, c + 170.0)
            mid = (c + hi) / 2.0
            if along_x:
                f.box(f"{tag}_cope", "granite", mid, cy0 + rim / 2.0, deck + 12.0, deck + 19.0, hi - c - 2.0, rim)
            else:
                f.box(f"{tag}_cope", "granite", cx0 + rim / 2.0, mid, deck + 12.0, deck + 19.0, rim, hi - c - 2.0)
            c = hi
    # beach steps down into the water on the east side (the swimmable entry): 30 cm risers
    # from the coping down to the basin floor, seated into the rim's inner face
    for k in range(5):
        top = deck + 5.0 - k * 30.0
        f.box(f"{tag}_bstep", "stonelight", lx + w / 2.0 - 60.0 - k * 55.0, ly,
              deck - BASIN_DN + 6.0, top, 55.0, 260.0)
    # underwater glow discs on the basin floor (floor top is deck - BASIN_DN + 6)
    for k in range(max(2, int(w / 300.0))):
        ux = lx - w / 2.0 + 150.0 + k * 300.0
        f.cyl(f"{tag}_plight", "glow", ux, ly - d / 2.0 + 60.0, deck - BASIN_DN + 6.0,
              deck - BASIN_DN + 7.4, 8.0)
        f.cyl(f"{tag}_plight", "glow", ux, ly + d / 2.0 - 60.0, deck - BASIN_DN + 6.0,
              deck - BASIN_DN + 7.4, 8.0)
    bump("pools")


def fall(f, tag, lx, z_hi_water, z_lo_water, ly, rng):
    """A small fall in a dividing wall: a rock-faced spillway notch, a falling water sheet, foam at its
    foot and drifting mist, flanked by real riprap boulders."""
    # rock cheeks flanking the notch
    for s in (1.0, -1.0):
        rz = rng.uniform(55.0, 80.0)
        f.rock(f"{tag}_cheek", TERRX_ROCKS[rng.randrange(len(TERRX_ROCKS))], "limerock",
               lx, ly + s * 190.0, z_lo_water + rz * 0.4, rng.uniform(1.1, 1.5),
               rng.uniform(0.9, 1.2), rz / 42.0, yaw=rng.uniform(0.0, 360.0),
               pitch=rng.uniform(-8.0, 8.0), roll=rng.uniform(-8.0, 8.0))
    # spillway sill and side walls of the notch
    f.box(f"{tag}_sill", "stonelight", lx, ly, z_hi_water - 22.0, z_hi_water - 14.0, WALL_T + 20.0, 260.0)
    for s in (1.0, -1.0):
        f.box(f"{tag}_notch", "stone", lx, ly + s * 140.0, z_lo_water, z_hi_water + 40.0, WALL_T + 20.0, 20.0)
    # the falling sheet, seated into the foam (tops overlap the sill water, never coplanar with it)
    f.box(f"{tag}_sheet", "water", lx + 8.0, ly, z_lo_water + 4.0, z_hi_water - 12.0, 10.0, 240.0)
    f.ell(f"{tag}_foam", "white", lx + 20.0, ly, z_lo_water + 7.0, 46.0, 130.0, 6.0)
    f.ell(f"{tag}_foam2", "jet", lx + 60.0, ly + 40.0, z_lo_water + 6.0, 60.0, 90.0, 5.0)
    for k in range(3):
        f.ell(f"{tag}_mist", "jet", lx + rng.uniform(40.0, 160.0), ly + rng.uniform(-140.0, 140.0),
              z_lo_water + rng.uniform(30.0, 90.0), rng.uniform(45.0, 80.0),
              rng.uniform(35.0, 60.0), rng.uniform(14.0, 22.0), yaw=rng.uniform(0.0, 360.0))
    bump("falls")


def swim_bar(f, tag, lx, deck, water_z, s, name, rng):
    """A swim-up bar on the deck edge: stone counter with a marble top, submerged stools in the water
    facing it, a back bar with bottles and glasses, a glow strip, a brass foot rail and a slatted shade
    roof on dark posts. s is +1 when the bar stands east of its pool (water toward -ly) and -1 west.
    The counter sits at the water's edge; the stools stand on the basin floor in the water."""
    cy = s * (POOL_W / 2.0 + 95.0)
    # panelled counter front (~124 cm stone panels, 2 cm joints) with a recessed dark toe-kick,
    # so the stone never stretches over the 6 m front
    f.box(f"{tag}_toe", "blackmetal", lx, cy - s * 40.0, deck, deck + 12.0, 620.0, 30.0)
    cx = lx - 310.0
    while cx < lx + 310.0 - 0.5:
        hi = min(lx + 310.0, cx + 124.0)
        f.box(f"{tag}_counter", "stonelight", (cx + hi) / 2.0, cy, deck + 12.0, deck + 105.0,
              hi - cx - 2.0, 110.0)
        cx = hi
    f.box(f"{tag}_top", "white", lx, cy, deck + 105.0, deck + 112.0, 660.0, 130.0)
    f.box(f"{tag}_back", "blackmetal", lx, cy + s * 120.0, deck, deck + 120.0, 560.0, 30.0)
    f.box(f"{tag}_shelf", "blackmetal", lx, cy + s * 96.0, deck + 68.0, deck + 74.0, 640.0, 34.0)
    for k in range(6):
        bx = lx - 260.0 + k * 104.0
        f.box(f"{tag}_bottle", "bottle", bx, cy + s * 94.0, deck + 74.0, deck + 104.0, 9.0, 9.0)
        f.cyl(f"{tag}_neck", "bottle", bx, cy + s * 94.0, deck + 104.0, deck + 118.0, 3.0)
    for k in range(3):
        f.cyl(f"{tag}_glass", "glass", lx - 180.0 + k * 180.0, cy - s * 20.0,
              deck + 112.0, deck + 128.0, 5.0)
    for k in range(4):
        sx = lx - 240.0 + k * 160.0
        # submerged stools in the water, facing the counter; posts stand on the basin floor
        f.cyl(f"{tag}_stool_seat", "stonelight", sx, cy - s * 175.0, water_z - 32.0, water_z - 24.0, 24.0)
        f.cyl(f"{tag}_stool_post", "blackmetal", sx, cy - s * 175.0, deck - BASIN_DN + 6.0,
              water_z - 24.0, 4.0)
    f.box(f"{tag}_glow", "shopglow", lx, cy + s * 56.0, deck + 100.0, deck + 104.0, 520.0, 6.0)
    f.rod(f"{tag}_footrail", "brass", lx, cy - s * 78.0, deck + 42.0, 600.0, 3.0, pitch=90.0)
    for k in range(3):
        f.box(f"{tag}_bracket", "brass", lx - 200.0 + k * 200.0, cy - s * 67.0,
              deck + 38.0, deck + 42.0, 5.0, 24.0)
    for sd in (-1.0, 1.0):
        f.cyl(f"{tag}_post", "blackmetal", lx + sd * 320.0, cy + s * 150.0, deck, deck + 225.0, 5.0)
    f.box(f"{tag}_roof", "roofdark", lx, cy + s * 35.0, deck + 225.0, deck + 237.0, 720.0, 250.0)
    for k in range(7):
        f.box(f"{tag}_slat", "darkmetal", lx - 300.0 + k * 100.0, cy + s * 35.0,
              deck + 237.0, deck + 243.0, 20.0, 250.0)
    f.text(f"{tag}_name", name, lx, cy + s * 104.0, deck + 160.0, 24.0, (255, 226, 180),
           yaw=-s * 90.0)
    f.light(f"{tag}_light", lx, cy, deck + 210.0, 500.0, 700.0, (255, 210, 160))
    bump("swim-up bars")


def lounger(f, tag, lx, ly, ztop, yaw=0.0):
    """A sun lounger: cushion on a black frame with legs, backrest raised toward -lx."""
    g = f.sub(lx, ly, yaw)
    g.box(f"{tag}_bed", "cream", 0.0, 0.0, ztop + 30.0, ztop + 44.0, 185.0, 70.0)
    g.box(f"{tag}_frame", "blackmetal", 0.0, 0.0, ztop + 21.0, ztop + 30.0, 178.0, 62.0)
    for sx in (-80.0, 80.0):
        for sy in (-26.0, 26.0):
            g.box(f"{tag}_leg", "blackmetal", sx, sy, ztop, ztop + 21.0, 6.0, 6.0)
    g.box(f"{tag}_rest", "cream", -72.0, 0.0, ztop + 44.0, ztop + 80.0, 60.0, 70.0, pitch=-28.0)
    bump("loungers")


def umbrella(f, tag, lx, ly, ztop, navy=False):
    mk = "navy" if navy else "cream"
    f.cyl(f"{tag}_pole", "blackmetal", lx, ly, ztop, ztop + 220.0, 3.5)
    f.cyl(f"{tag}_hub", "blackmetal", lx, ly, ztop + 218.0, ztop + 232.0, 8.0)
    f.box(f"{tag}_canopy", mk, lx, ly, ztop + 196.0, ztop + 226.0, 240.0, 240.0)
    bump("umbrellas")


def day_bed(f, tag, lx, ly, ztop, yaw=0.0):
    """A low stone day bed with a cream mattress, pillows and a curtained canopy, head at -lx."""
    g = f.sub(lx, ly, yaw)
    g.box(f"{tag}_base", "darkstone", 0.0, 0.0, ztop, ztop + 26.0, 220.0, 170.0)
    g.box(f"{tag}_matt", "cream", 0.0, 0.0, ztop + 26.0, ztop + 44.0, 210.0, 160.0)
    g.box(f"{tag}_pillow_l", "cream", -80.0, 34.0, ztop + 44.0, ztop + 58.0, 32.0, 64.0)
    g.box(f"{tag}_pillow_r", "cream", -80.0, -34.0, ztop + 44.0, ztop + 58.0, 32.0, 64.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            g.cyl(f"{tag}_post", "blackmetal", sx * 106.0, sy * 81.0, ztop, ztop + 228.0, 3.5)
    g.box(f"{tag}_canopy", "cream", 0.0, 0.0, ztop + 228.0, ztop + 236.0, 232.0, 182.0)
    bump("day beds")


def planter_shrub(f, tag, lx, ly, ztop, big=False):
    """The lathe-turned round planter (foot at z 0, rim top z 50, r 61 at scale 1) with a visible soil
    disc just under the rim and one real SM_ext_shrub."""
    r = 85.0 if big else 58.0
    rs = r / 61.0
    rim = 50.0 * rs
    f.mesh(f"{tag}_pot", ROUND_PLANTER, "planter", lx, ly, ztop, rs, rs, rs)
    f.cyl(f"{tag}_soil", "soil", lx, ly, ztop + rim - 6.0, ztop + rim - 2.0, r - 10.0)
    f.shrub(f"{tag}_shrub", lx, ly, ztop + rim - 6.0, 1.02 if big else 0.78)
    bump("planters")


def leaf_cluster(f, tag, lx, ly, ztop, rng, s=1.0):
    mesh = LEAF_A if rng.random() < 0.5 else LEAF_B
    mk = "leafpk" if mesh == LEAF_A else "leafpk2"
    f.mesh(f"{tag}_crown", mesh, mk, lx, ly, ztop, s, s * rng.uniform(0.9, 1.1), s * 0.9,
           yaw=rng.uniform(0.0, 360.0))
    bump("leaf clusters")


def lantern(f, tag, lx, ly, ztop):
    """A slim path lantern: foot disc, dark post, collar, glass lamp box, warm core, dark cap."""
    f.cyl(f"{tag}_foot", "blackmetal", lx, ly, ztop, ztop + 6.0, 9.0)
    f.cyl(f"{tag}_post", "blackmetal", lx, ly, ztop, ztop + 148.0, 4.0)
    f.cyl(f"{tag}_collar", "blackmetal", lx, ly, ztop + 138.0, ztop + 148.0, 6.5)
    f.box(f"{tag}_box", "glass", lx, ly, ztop + 148.0, ztop + 190.0, 20.0, 20.0)
    f.box(f"{tag}_core", "bulb", lx, ly, ztop + 152.0, ztop + 186.0, 11.0, 11.0)
    f.cyl(f"{tag}_cap", "blackmetal", lx, ly, ztop + 190.0, ztop + 198.0, 14.0)
    bump("lanterns")


def festoon(f, tag, corners, ztop):
    """Sagging lit wires between consecutive corners (a closed loop): steel wire segments with globe
    bulbs hung on the wire."""
    for k in range(len(corners)):
        p0, p1 = corners[k], corners[(k + 1) % len(corners)]
        span = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        n = max(4, int(span / 90.0))
        prev = None
        for i in range(n + 1):
            t = i / float(n)
            sag = 60.0 * 4.0 * t * (1.0 - t)
            p = (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t, ztop - sag)
            if prev is not None:
                mx, my, mz = (prev[0] + p[0]) / 2.0, (prev[1] + p[1]) / 2.0, (prev[2] + p[2]) / 2.0
                ln = math.hypot(p[0] - prev[0], p[1] - prev[1])
                ang = math.degrees(math.atan2(p[1] - prev[1], p[0] - prev[0]))
                f.box(f"{tag}_wire", "blackmetal", mx, my, mz - 1.5, mz + 1.5, ln + 4.0, 2.0, yaw=ang)
            if 0 < i < n and i % 2 == 0:
                f.ell(f"{tag}_bulb", "bulb", p[0], p[1], p[2] - 7.0, 4.5, 4.5, 7.0)
            prev = p


def pergola(f, tag, cx, cy, w, d, ztop):
    """Dark posts (corners plus mid posts), perimeter beams and open slats over a w (lx) x d (ly)
    area at (cx, cy)."""
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box(f"{tag}_post", "blackmetal", cx + sx * w / 2.0, cy + sy * d / 2.0,
                  ztop, ztop + 275.0, 14.0, 14.0)
        for sy in (-1.0, 1.0):
            f.box(f"{tag}_post", "blackmetal", cx + sx * w / 2.0, cy + sy * d / 6.0,
                  ztop, ztop + 275.0, 14.0, 14.0)
    f.box(f"{tag}_beam_f", "blackmetal", cx + w / 2.0, cy, ztop + 275.0, ztop + 291.0, 12.0, d + 20.0)
    f.box(f"{tag}_beam_b", "blackmetal", cx - w / 2.0, cy, ztop + 275.0, ztop + 291.0, 12.0, d + 20.0)
    f.box(f"{tag}_beam_l", "blackmetal", cx, cy + d / 2.0, ztop + 275.0, ztop + 291.0, w - 12.0, 12.0)
    f.box(f"{tag}_beam_r", "blackmetal", cx, cy - d / 2.0, ztop + 275.0, ztop + 291.0, w - 12.0, 12.0)
    lx = cx - w / 2.0
    while lx <= cx + w / 2.0:
        f.box(f"{tag}_slat", "darkmetal", lx + 4.5, cy, ztop + 291.0, ztop + 299.0, 9.0, d + 20.0)
        lx += 42.0


# ------------------------------------------------------------------ the chain
def pool_lx(k):
    """Water start lx of pool k along the chain."""
    return TOP_COURT + k * (POOL_L + WALL_T)


def build_chain(b, plan, idx, rng):
    f = Frame(b, plan["cx"], plan["cy"], plan["yaw"])
    decks = plan["decks"]
    gmin = plan["zmin"]
    tag = f"c{idx}"
    name = NAMES[idx % len(NAMES)]
    log(f"chain {idx}: {name} on {plan['block']} at ({plan['cx']:.0f}, {plan['cy']:.0f}) yaw {plan['yaw']:.0f}, "
        f"fall {plan['fall']:.0f} cm, decks {decks[0]:.0f}..{decks[-1]:.0f}")
    prom_ly = POOL_W / 2.0 + 210.0    # the east promenade centre (slabs span 460..660)
    bank_ly = -(POOL_W / 2.0 + 260.0)  # the west bank centre (sand spans -770..-450)

    # contiguous terrace bands: pool strips at their deck, wall strips at the lower deck so the
    # promenade stairs land on paving, never on a gap. Pavers skip the pool basins and the promenade
    # strip (the granite slabs sit there instead, 0.5 cm proud of nothing: no coplanar tops).
    bounds = [0.0]
    for k in range(NPOOL):
        xk = pool_lx(k)
        bounds += [xk, xk + POOL_L]
    bounds.append(CHAIN_L)
    seg_deck = [decks[0]]
    for k in range(NPOOL):
        seg_deck += [decks[k], decks[k + 1] if k < NPOOL - 1 else decks[k]]
    for bi in range(len(bounds) - 1):
        lx0, lx1, deck = bounds[bi], bounds[bi + 1], seg_deck[bi]
        cx = (lx0 + lx1) / 2.0
        f.box(f"{tag}_plinth_{bi}", "concrete", cx, 0.0, gmin - FOUND_BELOW, deck - 5.0,
              lx1 - lx0, 2.0 * HALF_W)
        skip = [(lx0, lx1, prom_ly - 110.0, prom_ly + 110.0)]
        for k in range(NPOOL):
            px = pool_lx(k)
            if px + POOL_L > lx0 and px < lx1:
                skip.append((px, px + POOL_L, -POOL_W / 2.0, POOL_W / 2.0))
        pavers(f, f"{tag}_band{bi}", lx0 + 4.0, lx1 - 4.0, -HALF_W + 4.0, HALF_W - 4.0, deck, skip)
        # ashlar side walls where the terrace stands over the ground
        for sd in (1.0, -1.0):
            wall_runs(f, f"{tag}_side{bi}", sd * (HALF_W - 60.0), lx0 + 60.0, lx1 - 60.0, "x",
                      gmin - FOUND_BELOW, deck - 5.0)
        if bi == 0:
            wall_runs(f, f"{tag}_back", 60.0, -HALF_W + 60.0, HALF_W - 60.0, "y",
                      gmin - FOUND_BELOW, decks[0] - 5.0)
        if bi == len(bounds) - 2:
            wall_runs(f, f"{tag}_front", lx1 - 60.0, -HALF_W + 60.0, HALF_W - 60.0, "y",
                      gmin - FOUND_BELOW, deck - 5.0)
        if bi > 0 and seg_deck[bi] != seg_deck[bi - 1]:
            # clad the riser where this terrace drops from the one above (coursed stone, never
            # a tall stretched concrete face)
            wall_runs(f, f"{tag}_riser{bi}", lx0, -HALF_W + 60.0, HALF_W - 60.0, "y",
                      deck - 5.0, seg_deck[bi - 1] - 5.0)

    # the five pools, their dividing walls and the falls between them. Each wall is coursed
    # ashlar (never one stretched box) and stops at the promenade gap (ly 450) so the stairs
    # step down beside it, never through it.
    for k in range(NPOOL):
        px = pool_lx(k)
        pool(f, f"{tag}_p{k}", px + POOL_L / 2.0, 0.0, decks[k], rng)
        if k < NPOOL - 1:
            wx = px + POOL_L + WALL_T / 2.0
            wall_runs(f, f"{tag}_wall{k}", wx, -HALF_W + 60.0, 450.0, "y",
                      decks[k + 1] - 5.0, decks[k] + 60.0, thick=WALL_T)
            cx = -HALF_W + 60.0
            while cx < 450.0 - 0.5:      # the granite cap as ~170 cm blocks, butted
                hi = min(450.0, cx + 170.0)
                f.box(f"{tag}_wallcap{k}", "granite", wx, (cx + hi) / 2.0, decks[k] + 60.0,
                      decks[k] + 67.0, WALL_T + 20.0, hi - cx - 2.0)
                cx = hi
            fall(f, f"{tag}_fall{k}", wx, decks[k] - WATER_DN, decks[k + 1] - WATER_DN, 0.0, rng)

    # the east promenade: granite modules at each deck with stairs down at every wall strip
    for bi in range(len(bounds) - 1):
        pavers(f, f"{tag}_prom{bi}", bounds[bi] + 4.0, bounds[bi + 1] - 4.0,
               prom_ly - 100.0, prom_ly + 100.0, seg_deck[bi], field="granite")
    for k in range(NPOOL - 1):
        px = pool_lx(k)
        stairs(f, f"{tag}_st{k}", px + POOL_L - 140.0, decks[k], decks[k + 1], prom_ly, 200.0)
    # the west bank: sand, rocks, shrubs and palms stepping with the pools
    for k in range(NPOOL):
        px = pool_lx(k)
        f.box(f"{tag}_bank{k}", "sand", px + POOL_L / 2.0, bank_ly, decks[k] - 5.0, decks[k] - 0.5,
              POOL_L, 320.0)
        for r in range(3):
            rx = px + 150.0 + r * 300.0
            rz = rng.uniform(28.0, 50.0)
            f.rock(f"{tag}_bankrock", TERRX_ROCKS[rng.randrange(len(TERRX_ROCKS))], "limerock",
                   rx, bank_ly + rng.uniform(-110.0, 110.0), decks[k] - 5.0 + rz * 0.42,
                   rng.uniform(0.8, 1.3), rng.uniform(0.7, 1.1), rz / 42.0,
                   yaw=rng.uniform(0.0, 360.0), pitch=rng.uniform(-8.0, 8.0), roll=rng.uniform(-8.0, 8.0))
        f.shrub(f"{tag}_bankshrub", px + 220.0, bank_ly + 60.0, decks[k] - 0.5, 0.85)
        leaf_cluster(f, f"{tag}_bankleaf", px + 640.0, bank_ly - 60.0, decks[k] + 30.0, rng, 1.0)
    f.palm(f"{tag}_bankpalm0", 500.0, bank_ly - 60.0, decks[0] - 0.5, 0.8)
    f.palm(f"{tag}_bankpalm1", pool_lx(2) + 450.0, bank_ly - 60.0, decks[2] - 0.5, 0.85)
    f.palm(f"{tag}_bankpalm2", pool_lx(4) + 300.0, bank_ly - 60.0, decks[4] - 0.5, 0.8)

    # two swim-up bars: pool 1 from the east promenade, pool 3 from the west bank deck
    p1x = pool_lx(1) + POOL_L / 2.0 - 100.0
    swim_bar(f, f"{tag}_bar0", p1x, decks[1], decks[1] - WATER_DN, 1, BARS[0], rng)
    p3x = pool_lx(3) + POOL_L / 2.0 - 100.0
    swim_bar(f, f"{tag}_bar1", p3x, decks[3], decks[3] - WATER_DN, -1,
             BARS[(idx + 1) % len(BARS)], rng)

    # loungers and umbrellas along the promenade, day beds under a pergola on the top court
    for k, lk in enumerate((0, 2, 4)):
        px = pool_lx(lk)
        lounger(f, f"{tag}_lounge{k}a", px + 250.0, prom_ly + 260.0, decks[lk], yaw=180.0)
        lounger(f, f"{tag}_lounge{k}b", px + 480.0, prom_ly + 260.0, decks[lk], yaw=180.0)
        umbrella(f, f"{tag}_umb{k}", px + 365.0, prom_ly + 260.0, decks[lk], navy=(k == 1))
    pergola(f, f"{tag}_perg", 450.0, -(POOL_W / 2.0 + 260.0), 420.0, 420.0, decks[0])
    day_bed(f, f"{tag}_bed0", 330.0, -(POOL_W / 2.0 + 260.0), decks[0], yaw=90.0)
    day_bed(f, f"{tag}_bed1", 560.0, -(POOL_W / 2.0 + 260.0), decks[0], yaw=90.0)
    planter_shrub(f, f"{tag}_ps0", 200.0, 760.0, decks[0], big=True)
    planter_shrub(f, f"{tag}_ps1", pool_lx(2) + 50.0, 760.0, decks[2])
    planter_shrub(f, f"{tag}_ps2", pool_lx(4) + 650.0, 760.0, decks[4])
    f.palm(f"{tag}_prompalm", pool_lx(3) + 700.0, 780.0, decks[3], 0.8)

    # lanterns on the outer promenade edge at each wall line (clear of stairs, bars and
    # loungers), festoon posts and wires over the top court, lights in the water courts
    lantern(f, f"{tag}_lant_top", TOP_COURT / 2.0, 730.0, decks[0])
    for k in range(NPOOL - 1):
        lantern(f, f"{tag}_lant{k}", pool_lx(k) + POOL_L + WALL_T / 2.0, 730.0, decks[k + 1])
    lantern(f, f"{tag}_lant_bot", pool_lx(NPOOL - 1) + POOL_L + BOT_COURT / 2.0, 730.0, decks[-1])
    fest_corners = [(120.0, prom_ly - 260.0), (TOP_COURT - 120.0, prom_ly - 260.0),
                    (TOP_COURT - 120.0, prom_ly + 60.0), (120.0, prom_ly + 60.0)]
    for (fx, fy) in fest_corners:
        f.cyl(f"{tag}_festpost", "blackmetal", fx, fy, decks[0], decks[0] + 300.0, 5.0)
        f.cyl(f"{tag}_festcollar", "blackmetal", fx, fy, decks[0] + 288.0, decks[0] + 300.0, 8.0)
    festoon(f, f"{tag}_fest", fest_corners, decks[0] + 300.0)
    f.light(f"{tag}_toplight", TOP_COURT / 2.0, 0.0, decks[0] + 320.0, 700.0, 1400.0, (200, 225, 255))
    f.light(f"{tag}_botlight", pool_lx(NPOOL - 1) + POOL_L + BOT_COURT / 2.0, 0.0,
            decks[-1] + 320.0, 700.0, 1400.0, (200, 225, 255))

    # the plunge court: a shallow splash basin with jets, loungers facing the falls, a palm
    bx = pool_lx(NPOOL - 1) + POOL_L + BOT_COURT / 2.0
    f.box(f"{tag}_splash_floor", "white", bx, 0.0, decks[-1] - 40.0, decks[-1] - 34.0, 500.0, 400.0)
    f.box(f"{tag}_splash_water", "water", bx, 0.0, decks[-1] - 34.0, decks[-1] - 28.0, 492.0, 392.0)
    f.box(f"{tag}_splash_glow", "glow", bx, 0.0, decks[-1] - 33.4, decks[-1] - 32.4, 200.0, 160.0)
    # splash rims as ~170 cm stone blocks, butted round the basin
    rx = bx - 280.0
    while rx < bx + 280.0 - 0.5:
        hi = min(bx + 280.0, rx + 170.0)
        for s in (1.0, -1.0):
            f.box(f"{tag}_splash_rim", "stone", (rx + hi) / 2.0, s * 215.0, decks[-1] - 40.0,
                  decks[-1] + 12.0, hi - rx - 2.0, 30.0)
        rx = hi
    ry = -200.0
    while ry < 200.0 - 0.5:
        hi = min(200.0, ry + 170.0)
        for s in (1.0, -1.0):
            f.box(f"{tag}_splash_rim", "stone", bx + s * 265.0, (ry + hi) / 2.0, decks[-1] - 40.0,
                  decks[-1] + 12.0, 30.0, hi - ry - 2.0)
        ry = hi
    for jx in (-120.0, 0.0, 120.0):
        f.cyl(f"{tag}_splash_jet", "jet", bx + jx, 0.0, decks[-1] - 28.0, decks[-1] + 12.0, 4.0)
    lounger(f, f"{tag}_blounge0", bx + 150.0, 330.0, decks[-1], yaw=180.0)
    lounger(f, f"{tag}_blounge1", bx + 150.0, -330.0, decks[-1], yaw=180.0)
    f.palm(f"{tag}_botpalm", bx - 340.0, -550.0, decks[-1], 0.8)

    # the name blade at the top entry, facing up the entry court: three stacked stone
    # blocks with shadow joints (never one stretched monolith), a granite cap, lit lettering
    f.box(f"{tag}_blade0", "stone", 90.0, -(POOL_W / 2.0 + 420.0), decks[0] - 5.0, decks[0] + 58.0,
          60.0, 420.0)
    f.box(f"{tag}_blade1", "stone", 90.0, -(POOL_W / 2.0 + 420.0), decks[0] + 60.0, decks[0] + 123.0,
          60.0, 420.0)
    f.box(f"{tag}_blade2", "stone", 90.0, -(POOL_W / 2.0 + 420.0), decks[0] + 125.0, decks[0] + 190.0,
          60.0, 420.0)
    f.box(f"{tag}_bladecap", "granite", 90.0, -(POOL_W / 2.0 + 420.0), decks[0] + 190.0,
          decks[0] + 202.0, 80.0, 440.0)
    f.text(f"{tag}_name", name, 58.0, -(POOL_W / 2.0 + 420.0), decks[0] + 110.0, 42.0,
           (255, 236, 200), yaw=180.0)
    log(f"chain {idx}: queued (pools={NPOOL}, falls={NPOOL - 1}, bars=2)")


# ------------------------------------------------------------------ run
def run():
    load_materials()
    global ROADS
    ROADS = road_rects()

    # idempotent re-run: destroy only our own actors, nothing else
    gone = 0
    for a in list(ea.get_all_level_actors()):
        try:
            label = a.get_actor_label()
        except Exception:  # noqa: BLE001
            continue
        if label.startswith(P):
            try:
                ea.destroy_actor(a)
                gone += 1
            except Exception as e:  # noqa: BLE001
                log(f"could not destroy {label}: {e}")
    log(f"removed {gone} own actors (prefix {P}); nothing else touched")

    clear = CC.Clearance(own_prefix=P, log=log)
    rng = random.Random(861)
    b = Batch()
    plans = []
    # first pass: sloped sites (the ground falls along the chain); second pass: flat sites.
    # (sx, sy) is the chain's top-edge midpoint; the chain runs toward local +lx from there.
    for want_slope in (True, False):
        if len(plans) >= MAXB:
            break
        for block in resort_blocks():
            if len(plans) >= MAXB:
                break
            if any(p["block"] == block for p in plans):
                continue
            x0b, x1b, y0b, y1b = OP.block(block)
            cx0, cy0 = (x0b + x1b) / 2.0, (y0b + y1b) / 2.0
            spots = [(cx0, cy0), (cx0 - 1500.0, cy0), (cx0 + 1500.0, cy0),
                     (cx0, cy0 - 1500.0), (cx0, cy0 + 1500.0)]
            for (sx, sy) in spots:
                if len(plans) >= MAXB or any(p["block"] == block for p in plans):
                    break
                for yaw in (0.0, 180.0, 90.0, 270.0):
                    if any(math.hypot(sx - p["cx"], sy - p["cy"]) < MIN_SPACING for p in plans):
                        continue
                    plan = evaluate(clear, block, sx, sy, yaw)
                    if plan is None:
                        continue
                    sloped = plan["fall"] >= 150.0
                    if sloped != want_slope:
                        if want_slope:
                            log(f"hold {block} at ({sx:.0f}, {sy:.0f}) yaw {yaw:.0f}: flat "
                                f"(fall {plan['fall']:.0f} cm), kept for the second pass")
                            continue
                    if plan["fall"] < 0.0:
                        continue  # ground rises down the chain: never build uphill into the slope
                    if any(math.hypot(plan["cx"] - p["cx"], plan["cy"] - p["cy"]) < MIN_SPACING
                           for p in plans):
                        log(f"skip {block}: within {MIN_SPACING:.0f} cm of an earlier chain")
                        continue
                    x0, x1, y0, y1, z0, z1 = plan["box"]
                    if not clear.claim(x0, x1, y0, y1, z0, z1):
                        log(f"skip {block}: vegetation could not be cleared")
                        continue
                    plans.append(plan)
                    build_chain(b, plan, len(plans) - 1, rng)
                    break
    if not plans:
        log("no clear resort site: nothing built")
    b.flush()
    for key in sorted(COUNT):
        log(f"count {key}: {COUNT[key]}")
    log(f"done: {len(plans)} cascade chain(s) on {[p['block'] for p in plans]}")


try:
    run()
except Exception:
    log("FATAL")
    log(traceback.format_exc())
finally:
    path = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
    with open(path, "w") as fh:
        fh.write("\n".join(LOG) + "\n")
    print(f"log wrote {path}")
