"""par_open_air_markets_coast: Open-air craft markets on the coast road (job 903 of the office swarm).

SWARM.md job table, row 903, word for word:
"| 903 | `par_open_air_markets_coast` | Open-air craft markets on the coast road: shaded stalls, a central
food court, palms and seating | `poamx_` | `City/Paradise/CoastMarkets` |  | open |"

Governing text (SWARM.md intro, "City build-out" Dec 11, "Outside cleanup" Dec 12 and "Wave 2
(Ryan, Dec 12 night): jobs 80-111"; job 903 has no dedicated section beyond the row, so the road it
names is read from the plans that built it): additions only, your own prefix and folder,
`city_clear.Clearance(own_prefix="poamx_")` before placing, claim after, stand on `clear.ground(x, y)`,
skip and log where that finds nothing usable. The look: modern, whites, light and mid greys, glass,
brushed and dark metal, invented names only, no people, no real brands, no browns on anything new.
Ryan's Dec 13 utopia rule: tons of places to hang out and talk, added on top of what is built, never
tearing out or swapping a built building. The "coast road" is Bay Drive (`tower_city_bay.py`
`road_bay_drive`, x 6100..24000, y -11900..-10300; re-laid by `cl_bay_drive.py`): the market fronts
its south side, on the dry `bay_ground_south` paving, east of the River Walk road bridge and off
every River Walk piece. Nothing is built on the carriageway, the sidewalks, the bridge box, the
inlet, or the River Walk street ring round the loop.

What it builds (label prefix poamx_, folder City/Paradise/CoastMarkets; existing materials and
engine shapes only, instanced one actor per part, no new assets, nothing hidden, nothing removed
except its own prefix):
- One open-air craft market, 48 x 21 m, on a raised stone-paver pad (plinth skirt from under the
  lowest traced ground, kerb ring with entry gaps and traced entry steps on the road side and the
  south side), tried at candidate centres along the south side of Bay Drive (centre y -13600,
  footprint kept at least 1.5 m clear of the road rectangle, west edge at x 11800 or east of it --
  clear of the road-bridge box ending at x 11200 -- east edge at x 20500 or west of it, clear of
  the River Walk site's east corridor). A candidate is refused, with the reason logged, when any of
  its 16 ground samples is missing, on water (bay level -3750), inside the River Walk keep-out
  (`rw_keepout.py`), or inside the ellipse of the River Walk street ring (`district_plan` RING
  outer_bank + 9 m, so rw_streets' street and promenade stay clear), when the traced ground spreads
  more than 80 cm, when the footprint touches the Bay Drive rectangle grown 150 cm, or when
  `Clearance.is_clear` reports the whole footprint and its full height blocked. The corridor is
  inside city_clear's coarse bay-water rectangle (x > 6500 covers the dry bay_ground_south lot),
  so the Clearance is built with allow_water=True and the ground traces above do the real dry-land
  check, as the other bay jobs do. The first candidate that passes every check is built whole into
  a scratch batch, merged and claimed; if none passes, nothing is built and the log says why.
- Twelve shaded craft stalls in two rows facing the central aisle (front posts, sloped striped
  canopies with valances, stone counters with battened fronts, back shelves, a lit invented name
  board and bulbs per stall). Goods rotate by stall: pottery vases and bowls, folded textile
  stacks, glass bottles and trays of small brass pieces, with crates beside each stall.
- A central food court on a low stone deck in the gap between the stall rows: back-to-back counters
  with a shelved, lit spine (bottles and cups), stools on both faces, a flat canopy on four posts
  with fascia name boards, hanging menu boards and pendants.
- Seating everywhere people would linger: the food-court stools, two long shared tables with
  benches and place settings at the pad's east and west ends, two round cafe tables with chairs in
  the stall gaps, and four slat benches along the aisle.
- Palms in steel grates (the project's real palm mesh), round planters with shrubs at the pad
  corners, festoon poles with sagging lantern strings round the pad edges, litter bins, bollards
  at the entry landings, a lit gateway board over the west road entry ("COAST CRAFT MARKET"), and
  four warm shadowless point lights. No people, no real brands, no browns.

Run in the live editor (PC session only):
    py "Scripts/par_open_air_markets_coast.py"
Log: par_open_air_markets_coast.txt next to this script. Safe to re-run: it destroys every poamx_
actor first (after every reused asset path has been loaded, so a missing asset stops the run
before anything is destroyed) and then rebuilds the same market on the same spot.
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
import city_plan as CP  # noqa: E402
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "poamx_"
FOLDER = "City/Paradise/CoastMarkets"

LX = "/Game/City/StreetLife/"
PD = "/Game/Bay/ParkDetail/"
PLZ = "/Game/City/Plazas/"
SFMI = "/Game/City/Storefronts/MI/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
# Existing materials only, first choice first. Every path was checked against unreal/Content on
# this branch. A key with no loadable path stops the run before anything is destroyed (RULES.md
# checklist item 8).
MATS = {
    "pave": [PD + "MI_ParkX_Pave", LX + "M_Lifex_PaverField"],
    "pave_border": [PD + "MI_ParkX_Border", LX + "M_Lifex_PaverBorder"],
    "stone": [PLZ + "M_PLZ_Stone", RB + "M_RB_PathGranite"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "stone_white": [PLZ + "M_PLZ_White"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "soil": [LX + "M_Lifex_Soil"],
    "black": [LX + "M_Lifex_Black"],
    "dark_metal": [SFMI + "MI_SF_BlackMetal", PLZ + "M_PLZ_DarkMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "white_metal": [RB + "M_RB_LightMetal", LX + "M_Lifex_BrushedSteel"],
    "brass": [SFMI + "MI_SF_BrassGold", LX + "M_Lifex_Bronze"],
    "glass": [SFMI + "MI_SF_Glass"],
    "bottle": [SFMI + "MI_SF_Bottle", SFMI + "MI_SF_Glass"],
    "crate": [LX + "M_Lifex_PlanterConcrete", PLZ + "M_PLZ_Concrete"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "glow_warm": [SG + "M_SGN_GlowWarm"],
    "glow_white": [SG + "M_SGN_GlowWhite"],
    "wire": [LX + "M_Lifex_Wire"],
    "fabric_cream": [LX + "M_Lifex_UmbCream"],
    "fabric_sage": [LX + "M_Lifex_UmbSage"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy"],
    "canopy_red": [SFMI + "MI_SF_AwningRed", LX + "M_Lifex_AwningRed"],
    "canopy_teal": [LX + "M_Lifex_AwningTeal"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_a"],
    "leaf": [PD + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "bloom": [PD + "M_ParkX_Bloom"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "bench_slat": [PD + "M_ParkX_BenchSlat", LX + "M_Lifex_BrushedSteel"],
    "shelfglow": [LX + "M_Lifex_ShelfGlow", SG + "M_SGN_GlowWarm"],
}

TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

MARKET_SIGN = "COAST CRAFT MARKET"
FOOD_SIGN = "THE COAST KITCHEN"
STALL_NAMES = ["Kiln & Coast Pottery", "Dune & Loom Textiles", "Glasshouse Beads",
               "The Stone Carver", "Marina Baskets", "Pale Fire Glass", "Harbour Clay Co",
               "Woven Tide", "The Brass Atelier", "Coral & Canvas", "Salt Pan Ceramics",
               "The Linen Cart", "Fern & Flint", "Blue Hour Glass", "The Basket Weaver",
               "Portside Pottery"]
NAME_STEMS = ["Alder", "Bramble", "Cinder", "Dune", "Ember", "Flint", "Harbour", "Juniper",
              "Marlow", "Porcelain", "Saffron", "Tidewater", "Wren"]
NAME_TAILS = ["Pottery", "Textiles", "Glassworks", "Studio", "Cart"]
FLOWERS = ["flower_white", "flower_red", "flower_gold", "bloom"]
CANOPIES = [("fabric_cream", "canopy_teal"), ("fabric_sage", "fabric_cream"),
            ("fabric_navy", "fabric_cream"), ("canopy_red", "fabric_cream")]
CLOTH = ["fabric_cream", "canopy_teal", "fabric_navy", "canopy_red", "fabric_sage"]

# Site search (see the docstring): the market fronts the south side of Bay Drive.
SITE_L, SITE_W = 4800.0, 2100.0       # pad, 48 x 21 m (length along world x, yaw always 0)
CLAIM_HALF_W = 1400.0                 # claimed strip: pad plus the entry landings both sides
BAY_DRIVE = (6100.0, 24000.0, -11900.0, -10300.0)   # tower_city_bay road_bay_drive
ROAD_GROW = 150.0
BRIDGE_EAST_X = 11800.0               # keep the west edge east of the road-bridge box (ends 11200)
EAST_EDGE_X = 20500.0                 # keep the east edge west of the bayx_south west walk (21000)
FLAT_TOL = 80.0                       # max ground spread under the site (cm)
WATER_TOL = 5.0
HEADROOM = 1100.0                     # clearance box top over pad top (palm crowns reach ~1060)
RING_BUFFER = 900.0                   # ellipse buffer past outer_bank for the RW street ring
CANDIDATE_CXS = (15000.0, 17250.0, 13800.0, 16100.0, 18300.0, 12750.0)
CENTRE_Y = -13600.0
MAX_LIGHTS = 8

MESH_PATHS = {
    # Real kit meshes under unreal/Content, verified on this branch. A missing one leaves its
    # hand-built fallback in place (never a crash; this job never creates an asset).
    "palm": "/Game/Exterior/Props/SM_ext_palm",          # ~9.5 m palm, pivot at the base
    "round_planter": LX + "SM_Lifex_RoundPlanter",       # stone drum, pivot at the foot, lip top z 50, r 61
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",        # a real pruned shrub ~1 m, pivot at the soil
}

LOG = []
COUNT = {}
SKIPPED = []
SEQ = {"text": 0, "light": 0}
M = {}
MS = {}
_capped = [False]
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

# River Walk street-ring ellipse (rw_streets builds the street from outer_bank to outer_bank + 6 m):
# no sample of this site may fall inside it, grown by RING_BUFFER.
_RING_A, _RING_B = DP.ring(DP.RING["outer_bank"] + RING_BUFFER)


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only, first choice first. A missing key stops the run before
    anything is destroyed (RULES.md checklist item 8)."""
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
    for mesh in (CUBE, CYL, SPHERE):
        if unreal.load_asset(mesh) is None:
            raise RuntimeError(f"required engine mesh missing: {mesh}")
    log(f"materials: {len(M)} existing assets loaded, none created")


def load_meshes():
    """The project's real kit meshes this job reuses, when they exist on main. A missing one
    leaves its hand-built fallback in place (never stops the run)."""
    for key, path in MESH_PATHS.items():
        if eal.does_asset_exist(path):
            MS[key] = path
    missing = sorted(k for k in MESH_PATHS if k not in MS)
    log(f"real meshes: {len(MS)}/{len(MESH_PATHS)} loaded" +
        (f" (fallbacks: {', '.join(missing)})" if missing else ""))


class Names:
    """Invented names that never run dry and never repeat (seeded, so a re-run matches)."""

    def __init__(self, pool, stems, tails, tag):
        self.pool = list(pool)
        random.Random(OP.seed(tag + "-names")).shuffle(self.pool)
        self.stems = list(stems)
        self.tails = list(tails)
        self.rng = random.Random(OP.seed(tag + "-more"))
        self.used = set()

    def pop(self):
        while self.pool:
            n = self.pool.pop()
            if n not in self.used:
                self.used.add(n)
                return n
        for _ in range(1000):
            n = f"The {self.rng.choice(self.stems)} {self.rng.choice(self.tails)}"
            if n not in self.used:
                self.used.add(n)
                return n
        raise RuntimeError("no free name")


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
    if sm is None:
        raise RuntimeError(f"mesh did not load: {mesh}")
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)             # labelled first: a failure below still leaves a poamx_ actor
    a.set_folder_path(FOLDER)
    if _sds[0] is None:
        _sds[0] = unreal.get_editor_subsystem(unreal.SubobjectDataSubsystem)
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    base = mat.get_base_material() if mat is not None and hasattr(mat, "get_base_material") else None
    if base is not None and base.get_path_name() not in _flagged:
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


NO_SHADOW = ("glow", "bulb", "glass", "wire", "bloom", "flower", "bottle", "shelfglow")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. The market builds into its own Batch, merged only
    when the whole build succeeds."""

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
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, label, mesh, mk, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        """One instance of a real kit mesh (its own pivot, scale factors about it)."""
        sy = sx if sy is None else sy
        sz = sx if sz is None else sz
        if min(sx, sy, sz) < 0.01:
            return
        self._put(label, mesh, mk, xform(x, y, z, yaw, pitch, roll, sx, sy, sz))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items(),
                                            key=lambda kv: (kv[0][0], kv[0][1], kv[0][2] or "")):
            shadow = mk is None or not any(w in mk for w in NO_SHADOW)
            ism_actor(f"{label}_{mk or 'own'}_{mesh.rsplit('/', 1)[-1]}",
                      mesh, M[mk] if mk is not None else None, ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


_text_mat = [None, False]   # (asset, tried): loaded once, then reused for every sign


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces."""
    a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                   unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", text)
    except Exception:  # noqa: BLE001
        c.set_text(text)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log(f"  text alignment not set for {label}: {e}")
    if not _text_mat[1]:
        _text_mat[1] = True
        if eal.does_asset_exist(TEXT_MAT):
            _text_mat[0] = unreal.load_asset(TEXT_MAT)
    if _text_mat[0] is not None:
        try:
            c.set_editor_property("text_material", _text_mat[0])
        except Exception:  # noqa: BLE001
            pass
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + f"{label}_{SEQ['text']}")
    SEQ["text"] += 1
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if COUNT.get("lights", 0) >= MAX_LIGHTS:
        if not _capped[0]:
            _capped[0] = True
            log(f"  light cap reached ({MAX_LIGHTS}): the rest of the lights are emissive only")
        return
    a = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + f"{label}_{SEQ['light']}")
    SEQ["light"] += 1
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx along the market (east), ly across it (north toward Bay Drive), z up
    from oz. Parts take z0..z1 (heights above the frame) unless *c (a centre height). World
    pieces are axis-aligned to the frame yaw (always 0 for the market itself)."""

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
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def mesh(self, label, mesh_key, mk, lx, ly, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        x, y = self.world(lx, ly)
        self.b.mesh(label, MS[mesh_key], mk, x, y, self.oz + z, self.yaw + yaw, pitch, roll, sx, sy, sz)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


def land(clear, x, y):
    """Top z of the land at x, y: clear.ground, but None over water (or no ground)."""
    z = clear.ground(x, y)
    if z is None or abs(z - CP.WATER_Z) <= WATER_TOL:
        return None
    return z


def keepout(x, y):
    """True when x, y is inside the River Walk keep-out (never build there)."""
    if RWK is None:
        return False
    try:
        return bool(RWK.rw_keepout(x, y))
    except Exception:  # noqa: BLE001
        return False


def in_rw_ring(x, y):
    """True when x, y is inside the River Walk street-ring ellipse (outer_bank + buffer)."""
    cx, cy = DP.LOOP_C
    return ((x - cx) / _RING_A) ** 2 + ((y - cy) / _RING_B) ** 2 <= 1.0


def touches_bay_drive(x0, x1, y0, y1):
    """True when the rect (grown by ROAD_GROW) overlaps the Bay Drive road rectangle."""
    rx0, rx1, ry0, ry1 = BAY_DRIVE
    return x0 - ROAD_GROW < rx1 and rx0 - ROAD_GROW < x1 and y0 - ROAD_GROW < ry1 and ry0 - ROAD_GROW < y1


# ------------------------------------------------------------------ small parts
def planter(f, rng, lx, ly):
    """A round planter with soil, a shrub and a ring of flowers, on the pad. The real lifex
    round-planter kit drum and a real pruned shrub mesh when they are under Content, else the
    hand-built drum and clumps; the shrub sits in the soil, not over it."""
    s = 0.80
    if MS.get("round_planter"):
        # kit drum (built by street_life.py): pivot at the foot, lip top z 50 at scale 1, r 61
        top = 50.0 * s
        f.mesh("pl_body", "round_planter", "planter", lx, ly, 0.0, sx=s, sy=s, sz=s)
        f.cyl("pl_soil", "soil", lx, ly, top - 1.5, top + 0.8, 34.0)
        if MS.get("shrub"):
            f.mesh("pl_shrub", "shrub", "shrub", lx, ly, top + 0.8, sx=0.65, sy=0.65, sz=0.65)
        else:
            f.ell("pl_shrub", "shrub", lx, ly, top + 24.0, 24.0, 24.0, 24.0)
        for a, d, r in ((35.0, 17.0, 16.0), (215.0, 17.0, 15.0)):
            x, y = rel(lx, ly, a, d, 0.0)
            f.ell("pl_shrub2", "shrub", x, y, top + r - 4.0, r, r, r - 2.0)
        for k in range(6):
            x, y = rel(lx, ly, k * 60.0, 26.0, 0.0)
            f.ell("pl_flower", rng.choice(("flower_white", "flower_red", "flower_gold", "bloom")), x, y,
                  top + 3.0, 7.0, 7.0, 5.0)
        bump("planters")
        return
    f.cyl("pl_plinth", "stone", lx, ly, -2.0, 8.0, 44.0)
    f.cyl("pl_body", "planter", lx, ly, 8.0, 62.0, 38.0)
    f.cyl("pl_lip", "planter", lx, ly, 62.0, 70.0, 42.0)
    f.cyl("pl_soil", "soil", lx, ly, 70.0, 72.0, 34.0)
    f.ell("pl_shrub", "shrub", lx, ly, 94.0, 26.0, 26.0, 24.0)          # bottom at 70, in the soil top (72)
    for a, d, zc, r in ((35.0, 17.0, 89.0, 19.0), (215.0, 17.0, 88.0, 18.0)):
        x, y = rel(lx, ly, a, d, 0.0)
        f.ell("pl_shrub2", "shrub", x, y, zc, r, r, r - 2.0)
    for k in range(6):
        x, y = rel(lx, ly, k * 60.0, 26.0, 0.0)
        f.ell("pl_flower", rng.choice(("flower_white", "flower_red", "flower_gold", "bloom")), x, y,
              75.0, 7.0, 7.0, 5.0)
    bump("planters")


def palm(f, rng, lx, ly):
    """A palm in a steel grate on the pad: the project's real palm mesh when it is under
    Content (pivot at its base, ~9.5 m tall), else a trunk with flat ellipsoid fronds."""
    f.box("palm_grate", "dark_metal", lx, ly, 0.0, 4.0, 140.0, 140.0)
    f.cyl("palm_soil", "soil", lx, ly, 4.0, 6.0, 52.0)
    if MS.get("palm"):
        s = rng.uniform(0.95, 1.12)
        f.mesh("palm_tree", "palm", None, lx, ly, 4.0, yaw=rng.uniform(0.0, 360.0), sx=s, sy=s, sz=s)
    else:
        f.cyl("palm_trunk", "dark_metal", lx, ly, 4.0, 520.0, 9.0)
        for k in range(8):
            a = k * 45.0 + rng.uniform(-8.0, 8.0)
            x, y = rel(lx, ly, a, 95.0, 0.0)
            f.ell("palm_frond", "leaf", x, y, 545.0, 78.0, 17.0, 6.0, yaw=a)
        bump("palm fallbacks")
    bump("palms")


def bollard(f, lx, ly):
    """A slim black path bollard with a brass band and a warm glowing head under a cap.
    Stands on the frame's own surface (pad top, or a landing frame at ground level)."""
    f.box("boll_base", "black", lx, ly, -1.0, 2.0, 18.0, 18.0)
    f.cyl("boll_pole", "black", lx, ly, 0.0, 66.0, 5.5)
    f.cyl("boll_band", "brass", lx, ly, 62.0, 68.0, 6.5)
    f.cyl("boll_glass", "bulb_warm", lx, ly, 67.5, 84.0, 5.0)
    f.cyl("boll_cap", "black", lx, ly, 83.5, 90.0, 7.0)
    bump("bollards")


def waste_bin(f, lx, ly):
    """A dark-metal litter bin with a lid, beside the tables."""
    f.cyl("bin_body", "dark_metal", lx, ly, 0.0, 84.0, 26.0)
    f.cyl("bin_lid", "black", lx, ly, 84.0, 96.0, 30.0)
    f.cyl("bin_rim", "steel", lx, ly, 80.0, 86.0, 27.5)
    bump("bins")


def lantern_string(b, p0, p1, sag=55.0, step=250.0):
    """A sagging wire with glowing paper lanterns between two world points (over head height)."""
    ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t,
                    p0[2] + (p1[2] - p0[2]) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        hl = math.hypot(dx, dy)
        if hl < 0.5:
            continue
        b.box("lant_wire", "wire", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, dz), 1.2, 1.2, math.degrees(math.atan2(dy, dx)),
              -math.degrees(math.atan2(dz, hl)))
    for i, p in enumerate(pts[1:-1]):
        b.cyl("lant_holder", "black", p[0], p[1], p[2] - 2.0, 6.0, 1.0)
        b.ell("lant_globe", "bulb_warm" if i % 2 == 0 else "bulb_amber", p[0], p[1], p[2] - 18.0,
              11.0, 11.0, 13.0)
    bump("lantern spans")
    bump("paper lanterns", max(0, len(pts) - 2))


def bench(f, lx, ly, yaw):
    """A slat bench facing local +ly of its turn: three seat slats on a steel rail (the back
    slats carry their own label, so they never merge into the seat batch), two back slats on
    posts, steel legs."""
    bf = f.sub(lx, ly, yaw, 0.0)
    for px in (-75.0, 75.0):
        bf.box("bench_leg", "dark_metal", px, 0.0, 0.0, 42.0, 6.0, 40.0)
        bf.box("bench_post", "dark_metal", px, -20.0, 0.0, 88.0, 6.0, 6.0)
    bf.box("bench_rail", "steel", 0.0, 0.0, 40.0, 45.0, 170.0, 36.0)
    for off in (-14.0, 0.0, 14.0):
        bf.box("bench_seat_slat", "bench_slat", 0.0, off, 45.0, 49.0, 180.0, 11.0)
    for z0, z1 in ((64.0, 72.0), (80.0, 88.0)):
        bf.box("bench_back_slat", "steel", 0.0, -22.0, z0, z1, 180.0, 4.0)
    bump("benches")


def cafe_chair(f, lx, ly, yaw):
    """A cafe chair facing local +x of its turn: seat, back and four slim legs."""
    cf = f.sub(lx, ly, yaw, 0.0)
    cf.box("chair_seat", "black", 0.0, 0.0, 45.0, 50.0, 46.0, 44.0)
    cf.box("chair_back", "black", -24.0, 0.0, 50.0, 92.0, 5.0, 44.0)
    cf.box("chair_backrail", "steel", -24.0, 0.0, 84.0, 88.0, 6.0, 46.0)
    for sx in (-18.0, 18.0):
        for sy in (-17.0, 17.0):
            cf.box("chair_leg", "dark_metal", sx, sy, 0.0, 45.0, 4.0, 4.0)
    bump("cafe chairs")


def cafe_table(f, lx, ly, rng):
    """A round cafe table with two chairs facing it across the aisle."""
    f.cyl("table_top", "stone_white", lx, ly, 72.0, 76.0, 55.0)
    f.cyl("table_pole", "steel", lx, ly, 8.0, 72.0, 4.0)
    f.cyl("table_base", "dark_metal", lx, ly, 0.0, 8.0, 28.0)
    f.cyl("table_cup", "stone_white", lx + 18.0, ly + 10.0, 76.0, 84.0, 4.0)
    f.ell("table_bloom", rng.choice(FLOWERS), lx - 20.0, ly - 12.0, 82.0, 9.0, 9.0, 7.0)
    cafe_chair(f, lx - 95.0, ly, 0.0)
    cafe_chair(f, lx + 95.0, ly, 180.0)
    bump("cafe tables")


def long_table(f, lx, ly, yaw):
    """A long shared table turned `yaw`: a stone top on steel frames, benches both sides
    (seat bottoms on their rails, never floating) and place settings down its length."""
    tf = f.sub(lx, ly, yaw, 0.0)
    W, D, H = 420.0, 110.0, 75.0
    tf.box("table_top", "stone_white", 0.0, 0.0, H, H + 5.0, W, D)
    tf.box("table_edge", "dark_metal", 0.0, 0.0, H - 4.0, H, W + 4.0, D + 4.0)
    for sx in (-1.0, 1.0):
        tf.box("table_leg", "black", sx * (W / 2.0 - 14.0), 0.0, -2.0, H - 4.0, 6.0, D - 12.0)
    tf.box("table_stretcher", "black", 0.0, 0.0, 20.0, 24.0, W - 44.0, 5.0)
    for sy in (-1.0, 1.0):                          # bench seats, 45 cm high
        by = sy * (D / 2.0 + 32.0)
        for sx in (-1.0, 1.0):
            tf.box("table_bench_leg", "black", sx * (W / 2.0 - 30.0), by, -2.0, 42.0, 6.0, 28.0)
        tf.box("table_bench_rail", "steel", 0.0, by, 38.0, 42.0, W - 30.0, 32.0)
        for off in (-11.0, 0.0, 11.0):              # three seat slats on the rail, gaps between
            tf.box("table_bench", "bench_slat", 0.0, by + off, 42.0, 47.0, W - 20.0, 10.0)
    for px in (-140.0, 0.0, 140.0):                 # place settings down the table
        for py in (-28.0, 28.0):
            tf.cyl("table_plate", "stone_white", px, py, H + 5.0, H + 6.5, 13.0)
            tf.cyl("table_cup", "glass", px + 18.0, py, H + 5.0, H + 14.0, 3.4)
            tf.box("table_napkin", "fabric_cream", px - 21.0, py, H + 5.0, H + 6.0, 14.0, 8.0)
    bump("shared tables")


# ------------------------------------------------------------------ the craft stall
def stall_goods(sf, fs, kind, rng):
    """The wares on one stall's counter (top z 100) and back shelves (tops z 134 and 194 in the
    stall frame): pottery, folded textiles, glass, or trays of small brass pieces."""
    if kind == 0:                                   # pottery: vases and bowls on the counter
        for px, r, h in ((-150.0, 13.0, 42.0), (-60.0, 10.0, 30.0), (30.0, 15.0, 48.0), (120.0, 11.0, 34.0)):
            sf.cyl("goods_vase", "stone_white" if px < 0 else "canopy_teal", px, fs * 30.0, 100.0, 100.0 + h, r)
            sf.cyl("goods_vase_neck", "stone_white" if px < 0 else "canopy_teal", px, fs * 30.0,
                   100.0 + h, 106.0 + h, r * 0.55)
        for px in (-105.0, 75.0):
            sf.cyl("goods_bowl", "steel", px, fs * 78.0, 100.0, 109.0, 15.0)
    elif kind == 1:                                 # folded textiles: three stacks on the counter
        for si, px in enumerate((-140.0, 0.0, 140.0)):
            for k in range(3):
                sf.box("goods_cloth", CLOTH[(si + k) % len(CLOTH)], px, fs * 35.0,
                       100.0 + k * 7.0, 106.0 + k * 7.0, 96.0, 64.0)
        for bi, px in enumerate((-70.0, 70.0)):     # rolled bolts standing at the counter's back edge
            sf.cyl("goods_bolt", CLOTH[bi % len(CLOTH)], px, -fs * 45.0, 100.0, 138.0, 11.0)
    elif kind == 2:                                 # glass: bottles in a row, small bowls in front
        for i in range(6):
            px = -150.0 + i * 60.0
            sf.cyl("goods_bottle", "bottle", px, fs * 25.0, 100.0, 126.0, 6.0)
            sf.cyl("goods_bottle_neck", "bottle", px, fs * 25.0, 126.0, 136.0, 2.5)
        for px in (-120.0, 0.0, 120.0):
            sf.cyl("goods_bowl", "glass", px, fs * 80.0, 100.0, 108.0, 13.0)
    else:                                           # trays of small brass pieces
        for px in (-130.0, 0.0, 130.0):
            sf.box("goods_tray", "dark_metal", px, fs * 35.0, 100.0, 106.0, 100.0, 62.0)
            for k in range(4):
                sf.ell("goods_bead", "brass", px - 33.0 + k * 22.0, fs * 35.0, 110.0, 6.0, 6.0, 4.0)
    # back shelves (both kinds of stall): small pots and cloth bundles sitting on the shelf tops
    for zi, tz in enumerate((134.0, 194.0)):
        for k in range(4):
            px = -165.0 + k * 110.0
            sf.cyl("shelf_pot", "stone_white" if (k + zi) % 2 == 0 else "canopy_teal", px, -fs * 105.0,
                   tz, tz + 22.0, 12.0)
            if k % 2 == 0:
                sf.box("shelf_cloth", CLOTH[(k + zi) % len(CLOTH)], px + 38.0, -fs * 105.0,
                       tz, tz + 9.0, 44.0, 26.0)


def stall(f, lx, ly, side, name, canopy_pair, kind, rng):
    """One shaded craft stall, front facing the central aisle. `side` is +1 on the north row
    (ly +680) and -1 on the south row; the front faces -side in local ly (fs = -side). The canopy
    slopes down toward the front: front posts meet its underside at 262, back posts at 297, so
    the canopy rolls fs * 9.0 degrees (positive roll lowers local +y)."""
    fs = -side
    sf = f.sub(lx, ly, 0.0, 0.0)
    # counter: stone body, pale top, battened dark front, end panels, kick plate
    sf.box("stall_counter", "stone", 0.0, fs * 20.0, 0.0, 92.0, 500.0, 170.0)
    sf.box("stall_top", "stone_white", 0.0, fs * 20.0, 92.0, 100.0, 530.0, 200.0)
    sf.box("stall_front", "dark_metal", 0.0, fs * 108.0, 6.0, 92.0, 500.0, 6.0)
    for i in range(7):
        sf.box("stall_batten", "fabric_cream", -180.0 + i * 60.0, fs * 114.0, 10.0, 88.0, 14.0, 4.0)
    for px in (-253.0, 253.0):        # applied end panels, outer faces 6 cm proud of the counter
        sf.box("stall_end", "dark_metal", px, fs * 20.0, 6.0, 92.0, 6.0, 170.0)
    sf.box("stall_kick", "black", 0.0, fs * 105.0, 0.0, 6.0, 492.0, 6.0)
    # back shelf unit: uprights and two shelves (goods sit on their tops, in stall_goods)
    for px in (-230.0, 230.0):
        sf.box("stall_shelf_leg", "black", px, -fs * 105.0, 0.0, 194.0, 8.0, 8.0)
    for tz in (128.0, 188.0):
        sf.box("stall_shelf", "stone_white", 0.0, -fs * 105.0, tz, tz + 6.0, 480.0, 34.0)
    # canopy posts (outside the counter top's ends) and sloped striped canopy over a dark deck
    for px in (-275.0, 275.0):
        sf.box("stall_post", "black", px, fs * 115.0, 0.0, 262.0, 8.0, 8.0)
        sf.box("stall_post", "black", px, -fs * 115.0, 0.0, 297.0, 8.0, 8.0)
    sf.boxc("stall_deck", "dark_metal", 0.0, 0.0, 279.0, 560.0, 300.0, 3.0, roll=fs * 9.0)
    cmk, smk = canopy_pair
    for vi in range(5):
        sf.boxc("stall_canopy", cmk if vi % 2 == 0 else smk,
                -224.0 + vi * 112.0, 0.0, 283.0, 112.0, 300.0, 3.0, roll=fs * 9.0)
    for vi in range(5):
        sf.box("stall_valance", cmk if vi % 2 == 0 else smk,
               -224.0 + vi * 112.0, fs * 152.0, 214.0, 252.0, 112.0, 3.0)
    # lit name board hung below the valance on straps proud of its face, bulbs at its foot
    sf.box("stall_board", "black", 0.0, fs * 152.0, 176.0, 210.0, 420.0, 3.0)
    for px in (-160.0, 160.0):
        sf.box("stall_hanger", "black", px, fs * 155.0, 210.0, 236.0, 4.0, 4.0)
    sf.box("stall_signface", "glow_white", 0.0, fs * 154.5, 181.0, 205.0, 400.0, 2.0)
    sf.text("stall_name", name, 0.0, fs * 157.0, 193.0, 11.0, (48, 34, 16), yaw=90.0 * fs)
    for px in (-180.0, -90.0, 0.0, 90.0, 180.0):
        sf.ell("stall_bulb", "bulb_warm", px, fs * 157.0, 208.0, 4.0, 4.0, 6.0)
    # warm strip hung under the canopy over the vendor space
    sf.box("stall_strip", "glow_warm", 0.0, 0.0, 266.0, 270.0, 440.0, 4.0)
    for px in (-180.0, 180.0):
        sf.box("stall_striphang", "black", px, 0.0, 270.0, 278.0, 4.0, 4.0)
    stall_goods(sf, fs, kind, rng)
    # a stacked pair of crates on the ground at the stall's side, cloth rolls on top; the
    # eastmost stall takes its crates on the west side, so they stay inside the pad and kerb
    crate_x = -320.0 if lx > 1900.0 else 320.0
    sf.box("stall_sidecrate", "crate", crate_x, -fs * 40.0, 0.0, 32.0, 70.0, 70.0)
    sf.box("stall_sidecrate", "crate", crate_x, -fs * 40.0, 32.0, 62.0, 62.0, 62.0, yaw=8.0)
    sf.cyl("stall_roll", CLOTH[kind % len(CLOTH)], crate_x, -fs * 40.0, 62.0, 86.0, 9.0)
    bump("market stalls")


# ------------------------------------------------------------------ the central food court
def food_court(f):
    """The central food court on its low stone deck (top z 12): back-to-back counters facing
    both stall rows, a shelved spine with bottles and cups, stools on both faces, a flat canopy
    on four posts with fascia name boards both sides, hanging menu boards and pendants."""
    f.box("food_deck", "stone", 0.0, 0.0, 0.0, 12.0, 1700.0, 1000.0)
    cf = f.sub(0.0, 0.0, 0.0, 12.0)
    for sy in (-1.0, 1.0):                          # counters facing out to both aisles
        cf.box("food_counter", "stone", 0.0, sy * 140.0, 0.0, 104.0, 1100.0, 170.0)
        cf.box("food_top", "stone_white", 0.0, sy * 140.0, 104.0, 112.0, 1180.0, 210.0)
        cf.box("food_front", "dark_metal", 0.0, sy * 228.0, 8.0, 104.0, 1100.0, 6.0)
        cf.box("food_rail", "brass", 0.0, sy * 240.0, 74.0, 80.0, 1100.0, 5.0)
        for px in (-420.0, -140.0, 140.0, 420.0):   # stools at the counter
            cf.cyl("food_stool_seat", "dark_metal", px, sy * 300.0, 62.0, 70.0, 22.0)
            cf.cyl("food_stool_pole", "black", px, sy * 300.0, 6.0, 58.0, 3.0)
            cf.cyl("food_stool_base", "black", px, sy * 300.0, 0.0, 6.0, 16.0)
    # shelved spine between the counters: bottles and cups both sides, lit shelf strips
    cf.box("food_spine", "black", 0.0, 0.0, 104.0, 252.0, 1100.0, 44.0)
    rng = random.Random(OP.seed("poamx-food"))
    for sy in (-1.0, 1.0):
        for tz in (150.0, 205.0):
            cf.box("food_shelf", "glass", 0.0, sy * 34.0, tz - 2.0, tz + 2.0, 1040.0, 22.0)
            cf.box("food_shelfglow", "shelfglow", 0.0, sy * 34.0, tz + 2.0, tz + 5.0, 1040.0, 16.0)
            for k in range(8):
                px = -455.0 + k * 130.0
                if (k + (1 if sy > 0 else 0)) % 2 == 0:
                    cf.cyl("food_bottle", "bottle", px, sy * 34.0, tz + 2.0,
                           tz + 2.0 + rng.uniform(20.0, 30.0), 4.0)
                else:
                    cf.cyl("food_cup", "stone_white", px, sy * 34.0, tz + 2.0, tz + 12.0, 4.5)
    # steam pots and bowl stacks on both counter tops
    for sy in (-1.0, 1.0):
        for px in (-380.0, -60.0, 260.0):
            cf.cyl("food_pot", "steel", px, sy * 175.0, 112.0, 136.0, 21.0)
            cf.cyl("food_pot_lid", "steel", px, sy * 175.0, 136.0, 140.0, 22.0)
            cf.ell("food_pot_knob", "black", px, sy * 175.0, 143.0, 4.5, 4.5, 4.0)
        for px in (430.0, 480.0):
            for k in range(3):
                cf.cyl("food_bowl", "stone_white", px, sy * 175.0, 112.0 + k * 6.0, 117.0 + k * 6.0, 12.0)
    # canopy on four posts standing clear of the counters, lanterns hung under it
    for px in (-620.0, 620.0):
        for py in (-260.0, 260.0):
            cf.box("food_post", "black", px, py, 0.0, 268.0, 12.0, 12.0)
            cf.box("food_postfoot", "dark_metal", px, py, 0.0, 8.0, 26.0, 26.0)
    cf.box("food_canopy", "dark_metal", 0.0, 0.0, 268.0, 284.0, 1360.0, 600.0)
    cf.box("food_canopytrim", "white_metal", 0.0, 0.0, 284.0, 290.0, 1380.0, 620.0)
    # a low roof lantern on the canopy: white curb, glass band and a dark cap, so the roof
    # reads finished from the road and the air instead of one bare slab
    cf.box("food_lant_curb", "white_metal", 0.0, 0.0, 290.0, 298.0, 700.0, 300.0)
    cf.box("food_lant_glass", "glass", 0.0, 0.0, 298.0, 332.0, 680.0, 280.0)
    cf.box("food_lant_cap", "dark_metal", 0.0, 0.0, 332.0, 342.0, 720.0, 320.0)
    for sy in (-1.0, 1.0):                          # fascia name boards and menu boards both sides
        cf.box("food_fascia", "black", 0.0, sy * 302.0, 228.0, 268.0, 1100.0, 10.0)
        cf.text("food_name", FOOD_SIGN, 0.0, sy * 310.0, 248.0, 20.0, (255, 244, 224), yaw=90.0 * sy)
        cf.box("food_menu", "black", 0.0, sy * 274.0, 184.0, 224.0, 640.0, 3.0)
        for px in (-260.0, 260.0):
            cf.box("food_menustrap", "black", px, sy * 274.0, 224.0, 268.0, 4.0, 3.0)
        cf.box("food_menuface", "glow_warm", 0.0, sy * 276.5, 189.0, 219.0, 620.0, 2.0)
        cf.text("food_menu_text", "MENU", 0.0, sy * 279.0, 204.0, 13.0, (52, 36, 16), yaw=90.0 * sy)
    for px in (-480.0, -160.0, 160.0, 480.0):
        for py in (-140.0, 140.0):
            cf.box("food_pendant_wire", "black", px, py, 240.0, 268.0, 2.0, 2.0)
            cf.box("food_pendant", "bulb_warm", px, py, 218.0, 240.0, 16.0, 16.0, 22.0)
    cf.light("food_light", 0.0, 0.0, 230.0, 320.0, 1200.0)
    bump("food court counters", 2)
    bump("food court stools", 8)


# ------------------------------------------------------------------ gateway and festoon poles
def gateway(f):
    """The lit market sign over the west road entry: two posts just inside the pad, a board
    across them facing the road (+ly), lanterns hanging at both sides of the board."""
    for px in (-1750.0, -1250.0):
        f.box("gw_base", "dark_metal", px, 950.0, 0.0, 10.0, 30.0, 30.0)
        f.box("gw_post", "black", px, 950.0, 10.0, 360.0, 18.0, 18.0)
        f.box("gw_collar", "brass", px, 950.0, 336.0, 360.0, 24.0, 24.0)
    f.box("gw_board", "black", -1500.0, 960.0, 300.0, 372.0, 560.0, 12.0)
    f.box("gw_face", "glow_warm", -1500.0, 968.0, 308.0, 364.0, 520.0, 2.0)
    f.text("gw_name", MARKET_SIGN, -1500.0, 972.0, 336.0, 26.0, (52, 36, 16), yaw=90.0)
    for px in (-1680.0, -1320.0):
        f.cyl("gw_rod", "black", px, 960.0, 266.0, 300.0, 1.2)
        f.ell("gw_lantern", "bulb_amber", px, 960.0, 252.0, 11.0, 11.0, 14.0)
    f.light("gw_light", -1500.0, 700.0, 300.0, 180.0, 1000.0)
    bump("gateway signs")


def festoon_pole(f, lx, ly):
    """A slim festoon pole at a pad corner: base, pole, brass collar and finial; strings hang
    from its top (z 430)."""
    f.cyl("fest_base", "dark_metal", lx, ly, 0.0, 8.0, 14.0)
    f.cyl("fest_post", "black", lx, ly, 8.0, 430.0, 3.5)
    f.cyl("fest_collar", "brass", lx, ly, 404.0, 430.0, 5.0)
    f.ell("fest_finial", "brass", lx, ly, 436.0, 4.0, 4.0, 6.0)
    bump("festoon poles")


# ------------------------------------------------------------------ one market
STALL_LXS = (-2050.0, -1400.0, -750.0, 750.0, 1400.0, 2050.0)
# road-side (north) entries are at lx +-1500 (gaps in the north kerb, in build_market)


def build_market(b, cx, cy, pz, foot, landings, stall_names):
    """The whole market on its pad frame (centre cx, cy, pad top pz). `landings` maps "nw",
    "ne" and "s" to the traced ground at the entry landings just outside the pad."""
    f = Frame(b, cx, cy, pz, 0.0)
    hl, hw = SITE_L / 2.0, SITE_W / 2.0
    rng = random.Random(OP.seed("poamx-build"))
    # the pad: plinth skirt from under the lowest ground to 6 cm under the paver top, pavers
    # inset 60, border bands riding 1.2 cm proud, aisle strips east and west of the food deck
    f.box("pad_base", "concrete", 0.0, 0.0, foot - pz, -6.0, SITE_L, SITE_W)
    f.box("pad_pave", "pave", 0.0, 0.0, -6.0, 0.0, SITE_L - 120.0, SITE_W - 120.0)
    for sy in (-1.0, 1.0):
        f.box("pave_band", "pave_border", 0.0, sy * 900.0, 0.0, 1.2, SITE_L - 120.0, 120.0)
    for sx in (-1.0, 1.0):
        f.box("aisle_strip", "stone", sx * 1625.0, 0.0, 0.0, 1.2, 1550.0, 520.0)
    # kerb ring (entry gaps: two on the road side, one centre-south), then the entry steps
    for seg_c, seg_l in ((-2075.0, 650.0), (0.0, 2500.0), (2075.0, 650.0)):
        f.box("kerb_north", "kerb", seg_c, hw - 15.0, -6.0, 18.0, seg_l, 30.0)
    for seg_c, seg_l in ((-1325.0, 2150.0), (1325.0, 2150.0)):
        f.box("kerb_south", "kerb", seg_c, -(hw - 15.0), -6.0, 18.0, seg_l, 30.0)
    for sx in (-1.0, 1.0):
        # end kerbs run the pad's full width, closing the corners (they meet the long kerbs
        # inside the same 30 cm corner square, same material, no visible seam)
        f.box("kerb_end", "kerb", sx * (hl - 15.0), 0.0, -6.0, 18.0, 30.0, SITE_W)
    for lx_c, key in ((-1500.0, "nw"), (1500.0, "ne")):
        rise = pz - landings[key]
        n_steps = int(rise // 18.0)
        for i in range(n_steps):
            f.box("entry_step", "stone", lx_c, hw + 15.0 + 30.0 * i,
                  (landings[key] - 40.0) - pz, -18.0 * (i + 1), 500.0, 30.0)
        bump("entry steps", n_steps)
        bf = f.sub(lx_c - 330.0, hw + 200.0, 0.0, landings[key] - pz)   # bollard at the landing edge
        bollard(bf, 0.0, 0.0)
    rise = pz - landings["s"]
    n_steps = int(rise // 18.0)
    for i in range(n_steps):
        f.box("entry_step", "stone", 0.0, -(hw + 15.0 + 30.0 * i),
              (landings["s"] - 40.0) - pz, -18.0 * (i + 1), 500.0, 30.0)
    bump("entry steps", n_steps)
    bf = f.sub(330.0, -(hw + 200.0), 0.0, landings["s"] - pz)
    bollard(bf, 0.0, 0.0)
    bump("pad pieces", 12)
    gateway(f)
    # stall rows facing the centre aisle, then the central food court between them
    order = 0
    for side in (1.0, -1.0):
        for sx_ in STALL_LXS:
            stall(f, sx_, side * 680.0, side, stall_names.pop(),
                  CANOPIES[order % len(CANOPIES)], order % 4, rng)
            order += 1
    food_court(f)
    # seating: long shared tables at both pad ends (turned across the aisle), cafe tables in
    # the stall gaps, benches flanking the aisle at the entries
    long_table(f, -2180.0, 0.0, 90.0)
    long_table(f, 2180.0, 0.0, 90.0)
    cafe_table(f, -1075.0, 0.0, rng)
    cafe_table(f, 1075.0, 0.0, rng)
    for sx in (-1.0, 1.0):
        bench(f, sx * 1500.0, 320.0, 180.0)         # north benches face the aisle (south)
        bench(f, sx * 1500.0, -320.0, 0.0)          # south benches face the aisle (north)
    # palms in grates along both edges (clear of the festoon lines at ly +-860), planters at the
    # pad corners, festoon poles at the pad corners with strings round all four edges
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            palm(f, rng, sx * 1500.0, sy * 910.0)
            planter(f, rng, sx * 2250.0, sy * 910.0)
            festoon_pole(f, sx * 2100.0, sy * 860.0)
    tops = {}
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            wx, wy = f.world(sx * 2100.0, sy * 860.0)
            tops[(sx, sy)] = (wx, wy, pz + 430.0)
    lantern_string(b, tops[(-1.0, 1.0)], tops[(1.0, 1.0)])
    lantern_string(b, tops[(-1.0, -1.0)], tops[(1.0, -1.0)])
    lantern_string(b, tops[(-1.0, -1.0)], tops[(-1.0, 1.0)])
    lantern_string(b, tops[(1.0, -1.0)], tops[(1.0, 1.0)])
    waste_bin(f, -2180.0, 350.0)
    waste_bin(f, 2180.0, -350.0)
    waste_bin(f, -1075.0, -380.0)
    f.light("aisle_light_w", -1400.0, 0.0, 340.0, 220.0, 1400.0)
    f.light("aisle_light_e", 1400.0, 0.0, 340.0, 220.0, 1400.0)
    bump("markets")


def candidate_rect(cx, cy):
    """World rect claimed for the site: the pad plus the entry landings on both long sides."""
    return (cx - SITE_L / 2.0, cx + SITE_L / 2.0, cy - CLAIM_HALF_W, cy + CLAIM_HALF_W)


# Ground samples, local (lx, ly), in order; indices 13/14/15 are the entry landings
# (north-west, north-east, south-centre) whose heights the steps and bollards stand on.
SAMPLE_PTS = [(-2400.0, -1400.0), (2400.0, -1400.0), (-2400.0, 1400.0), (2400.0, 1400.0),
              (-2400.0, -1050.0), (2400.0, 1050.0), (-2400.0, 1050.0), (2400.0, -1050.0),
              (0.0, -1400.0), (0.0, 1400.0), (-2400.0, 0.0), (2400.0, 0.0), (0.0, 0.0),
              (-1500.0, 1250.0), (1500.0, 1250.0), (0.0, -1250.0)]


def try_candidate(clear, cx, cy):
    """(ok, reason, info). info is (pz, foot, landings, claim_box) when the site fits and is clear."""
    x0, x1, y0, y1 = candidate_rect(cx, cy)
    if x0 < BRIDGE_EAST_X:
        return False, f"west edge {x0:.0f} west of {BRIDGE_EAST_X:.0f} (road bridge box)", None
    if x1 > EAST_EDGE_X:
        return False, f"east edge {x1:.0f} east of {EAST_EDGE_X:.0f} (bayx_south corridor)", None
    if touches_bay_drive(x0, x1, y0, y1):
        return False, "footprint touches Bay Drive (grown 150 cm)", None
    zs = []
    for (lx_, ly_) in SAMPLE_PTS:
        qx, qy = cx + lx_, cy + ly_          # yaw is always 0 for this job
        if keepout(qx, qy):
            return False, "a sample is inside the River Walk keep-out", None
        if in_rw_ring(qx, qy):
            return False, "a sample is inside the River Walk street-ring ellipse", None
        z = land(clear, qx, qy)
        if z is None:
            return False, "no land (water or nothing under it)", None
        zs.append(z)
    if max(zs) - min(zs) > FLAT_TOL:
        return False, f"ground varies {max(zs) - min(zs):.0f} cm over limit {FLAT_TOL:.0f}", None
    pz = max(zs) + 12.0
    foot = min(zs) - 60.0
    top = pz + HEADROOM
    if not clear.is_clear(x0, x1, y0, y1, foot, top):
        why = clear.blocked_by(x0, x1, y0, y1, foot, top) or "blocked"
        return False, f"blocked by {why}", None
    landings = {"nw": zs[13], "ne": zs[14], "s": zs[15]}
    return True, "", (pz, foot, landings, (x0, x1, y0, y1, foot, top))


def sweep(limit, step):
    """[0, +d, -d, ...] up to limit."""
    out = [0.0]
    d = step
    while d <= limit + 0.001:
        out.append(d)
        out.append(-d)
        d += step
    return out


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run
    load_meshes()               # real kit meshes with hand-built fallbacks; never stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    # allow_water: the corridor is the dry bay_ground_south lot, which city_clear's coarse
    # bay-water rectangle (x > 6500) covers; the dry-land traces in try_candidate do the real
    # water check (a spot at bay level -3750 reads as water and is refused).
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    batch = Batch()
    stall_names = Names(STALL_NAMES, NAME_STEMS, NAME_TAILS, "poamx-stall")
    built = None                # (cx, cy) once the market is merged
    stopped = False             # a build failure stops the hunt (a bug, not a bad spot)
    reasons = {}

    for cx0 in CANDIDATE_CXS:
        if built is not None or stopped:
            break
        for dy in (0.0, -700.0, 700.0):
            if built is not None or stopped:
                break
            for dx in sweep(2000.0, 500.0):
                cx, cy = cx0 + dx, CENTRE_Y + dy
                ok, reason, info = try_candidate(clear, cx, cy)
                if not ok:
                    reasons[reason] = reasons.get(reason, 0) + 1
                    continue
                pz, foot, landings, claim_box = info
                local = Batch()
                snap = dict(COUNT)
                try:
                    build_market(local, cx, cy, pz, foot, landings, stall_names)
                except Exception as e:  # noqa: BLE001
                    COUNT.clear()
                    COUNT.update(snap)
                    log(f"market FAILED at ({cx:.0f}, {cy:.0f}), nothing from it kept: {e}\n"
                        f"{traceback.format_exc()[-1200:]}")
                    SKIPPED.append(f"({cx:.0f},{cy:.0f}) build failed")
                    reasons["build failed"] = reasons.get("build failed", 0) + 1
                    stopped = True        # stop: a build bug, not a bad spot -- do not hunt elsewhere
                    break
                clear.claim(*claim_box)
                batch.merge(local)
                built = (cx, cy)
                log(f"built {MARKET_SIGN} at ({cx:.0f}, {cy:.0f}, pad top {pz:.0f}) "
                    f"south of Bay Drive")
                break
    if built is None and not stopped:
        summary = ", ".join(f"{k} x{v}" for k, v in sorted(reasons.items(), key=lambda kv: -kv[1]))
        log(f"skip market: no candidate fitted ({summary or 'no candidates'})")
        SKIPPED.append("market (no clear spot south of Bay Drive)")

    batch.flush()
    log("market built: " + (f"1 at ({built[0]:.0f}, {built[1]:.0f})" if built else
                            "none (build failed, see above)" if stopped else "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")


def write_log():
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-2000:]}")
try:
    write_log()
except Exception:  # noqa: BLE001
    pass
