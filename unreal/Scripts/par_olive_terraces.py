"""par_olive_terraces: Athens-style hillside terrace restaurants (job 413).

SWARM.md job table, row 413, word for word:
"| 413 | `par_olive_terraces` | Athens-style hillside terrace restaurants: whitewashed walls, blue accents, olive trees, stepped dining terraces with views over the bay | `potx_` | `City/Paradise/OliveTerraces` |  | open |"

SWARM.md, "### Island evenings (406-415, Dec 13): add-only", word for word: "Still Ryan's utopia rule, in new
places only. Additions only, your own prefix and folder, `city_clear.Clearance` before every piece, stand on
`clear.ground(x, y)`, and where that finds nothing usable, skip the spot and log it. Invented names, no people, no
real brands, no browns on furniture. Never build on Ryan's tower or inside another job's footprint; skip and log
instead. 406, 407, 408, 411 and 415 stay off the River Walk keep-out (`rw_keepout.py`), shipping lanes, the port
piers and the marina berths, and never cut a beach built by 318-323 or a pier from 392. 409, 410 and 414 read
blocks from `outskirts_plan.py` and stay off asphalt; 410 and 414 go in parks, clear of the trails (370), the dome
(380) and the canopy walks (381). 412 stays on open ground, 30 m or more from any building. 413 keeps clear of the
lookouts (373), the cliff bars (383) and the hot springs (395). Every RULES.md pass holds (bug pass, cleanup pass,
photoreal bar, cross-check by another AI family)."

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia. Tons of places to hang out like
clubs, bars, pubs, lounges rooftop views (like Athens!)..."

What it builds (label prefix potx_, folder City/Paradise/OliveTerraces; existing materials, existing kit meshes
and engine shapes only, no new assets): up to 4 hillside terrace restaurants, each a whitewashed pavilion at the
back of three stepped dining terraces that descend toward the bay. The pavilion has thick white walls built as
pieces round its openings, a colonnade front with warm glass side bays and an open serving hatch, a blue plaster
fascia and roof trim, blue side doors with steel handles, a serving counter, lit shelves, pendants, a flat roof
with parapet and planted roof boxes, and a vine pergola over the front apron. The middle tier carries two long
communal tables with benches and two round dining tables; the front tier carries two parasol round tables, a
telescope, benches and festoon lights; every tier has place settings, blue-cushioned chairs, white side parapets
with blue caps, blue tile trim on the white riser walls, central stairs between tiers, and potted olive trees at
the pavilion sides and tier corners. The lit name sign sits on the pavilion fascia facing the terraces and the
bay.

Photoreal pass (job 530, pass_par_olive_terraces): the terraces are rebuilt with the project's real kit meshes
where they exist and honest, properly thick pieces everywhere else, in the same footprint and the same places:
- Olive trees are the lathe-turned SM_Lifex_RoundPlanter pot (a soil disc just under its rim), the tapered
  SM_Lifex_Trunk and SM_Lifex_LeafA/LeafB leaf-card crowns sized from their own bounds, instead of a plain
  cylinder pot, a stick trunk and smooth sphere blobs. Planter shrubs and the pergola vines use the same cards.
- Benches are SM_ParkX_SlatSeat/SlatBack composite slats on SM_ParkX_Bar black steel legs, not boxes.
- Parasols are a real cone canopy with a hanging valance, eight under-canopy ribs and a finial, not a squashed
  sphere dome; tables get wine glasses and a candle.
- The pavilion side-bay glass is warm (lit), the front glass rail gets a steel cap, and the pavilion gets a
  framed menu board by the entrance.
- Fixed: side-window panes sat half a centimetre inside the pavilion wall (z-fighting); the stair cheeks poked
  through the deck above; the front lintel ran into the side walls; the back-door handle overlapped its door.
Every mesh above is an existing asset on main; if one is missing the pass logs it and falls back to the engine
shape it replaces, so the terraces still build.

Where (found at run time, nothing guessed in advance):
- Ship-channel slopes: both sides of the north-east sea channel city_ocean.py cut (heading HC 40 deg, cut half
  width 12 deg plus 10 deg falloff), at angular offsets 38 and 44 deg off the centreline - outside the
  channel_mansions band (14/18/22), the cliff bars (16/20/24), the beach_channel coves (15-22) and the hilltop
  lookouts (27/33) - at radii 42000..57000 cm, tried first up to 2 restaurants.
- Bay far-coast hills: radial spokes every 15 deg from -30 to 180 deg at radii 43000..57000 cm, excluding
  headings within 30 deg of the channel heading (the shipping lane), tried next up to 4 in total; any shortfall
  is then filled from the remaining channel candidates. Built centres keep 120 m apart.
- Every candidate must pass, in order: River Walk keep-out at centre and all four footprint corners
  (rw_keepout.py, applied here although 413 is not named in that list, as a safety belt), outside the port
  search box (district_plan.PORT_SEARCH grown by 3 km, the par_cliff_bars precedent), dry traced ground at
  every footprint sample, tier decks descending toward the bay by a walkable 30..340 cm a tier, the front deck
  at least 250 cm over the water, ground across-tiers spread at most 550 cm, and a real view out: ground
  18 m past the front rail at least 200 cm below the front deck (or water) at at least two of three sample
  lines. Anything failing a test, or blocked by city_clear.Clearance (which is also what keeps a built
  lookout, cliff bar or hot spring site untouched), is skipped and logged.
- The whole reach lies inside city_clear's bay-water plan rectangle, so the Clearance is made with
  allow_water=True (the par_hilltop_lookouts / par_cliff_bars / channel_mansions precedent: the shore hills
  are dry land inside that rectangle). The dry-ground and view sampling above is the real water guard.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with potx_, and nothing else. It
  never moves, hides, re-materials or deletes anything it did not make. Its "Removes" is nothing; it hides
  nothing. Materials are all loaded and checked before anything is destroyed.
- Every footprint is checked with city_clear.Clearance.is_clear before anything is placed for that site and
  claimed afterwards. Repeated parts are instanced (one ISM actor per part and material).
- Units are centimetres, z is up. Deck heights come from traced ground only (`clear.ground`), never a guessed
  height. No people, no real brands, invented names only, no browns on furniture. Point lights cast no shadows.

Run in the live editor (PC session only):
    py "Scripts/par_olive_terraces.py"
Log: par_olive_terraces.txt next to this script.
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
import rw_keepout as RWK  # noqa: E402 -- import-safe: defines rw_keepout(), audits only as __main__

P = "potx_"
FOLDER = "City/Paradise/OliveTerraces"

WATER_Z = -3750.0
HC = 40.0                    # ship-channel heading, degrees (city_ocean.py)
CHANNEL_OFFS = (38.0, 44.0)  # deg off the channel centreline, each side (outside lookouts at 27/33)
CHANNEL_RADII = (42000.0, 47000.0, 52000.0, 57000.0)
BAY_HEADINGS = tuple(float(h) for h in range(-30, 181, 15))
BAY_RADII = (43000.0, 50000.0, 57000.0)
CHANNEL_EXCL = 30.0          # deg around HC excluded on the bay spokes (12 cut + 10 falloff + margin)
MAXB = 4
MAX_CHANNEL_FIRST = 2
MIN_SPACING = 12000.0        # cm between built restaurant centres
PORT_BOX = (9000.0, 25000.0, 11000.0, 33000.0)   # district_plan.PORT_SEARCH grown by 3 km

LX0, LX1 = -1300.0, 1300.0   # footprint along the view direction (+lx faces the bay)
LYH = 1250.0                 # footprint half-width along the shore (ly)
SAMPLE_LX = (-1300.0, -875.0, -450.0, -25.0, 400.0, 850.0, 1300.0)
SAMPLE_LY = (-1250.0, -625.0, 0.0, 625.0, 1250.0)
TIER_BANDS = ((-1300.0, -875.0, -450.0), (-450.0, -25.0, 400.0), (400.0, 850.0, 1300.0))  # back, mid, front
TIER_EDGES = ((-1300.0, -450.0), (-450.0, 400.0), (400.0, 1300.0))
FOUND_BELOW = 120.0          # foundation walls start this far under the lowest sampled ground of their wall
AISLE = 190.0                # half-width of the clear central stair aisle (ly)

NAMES = ["ELIA TAVERNA", "OLEA TAVERNA", "KIMA ELEA", "NISI TABLE", "AURA TAVERNA", "PETRA ELEA"]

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
    "navy": ["/Game/City/StreetLife/M_Lifex_UmbNavy"],
    "blue": ["/Game/City/Storefronts/M_SF_PlasterNavy"],
    "leaf": ["/Game/City/StreetLife/M_Lifex_Leaf"],
    "leafb": ["/Game/City/StreetLife/M_Lifex_LeafA"],
    "bark": ["/Game/City/StreetLife/M_Lifex_Bark"],
    "soil": ["/Game/City/StreetLife/M_Lifex_Soil"],
    "planter": ["/Game/City/StreetLife/M_Lifex_PlanterStone"],
    "bulb": ["/Game/City/StreetLife/M_Lifex_BulbWarm"],
    "benchslat": ["/Game/Bay/ParkDetail/M_ParkX_BenchSlat"],
    "benchmetal": ["/Game/Bay/ParkDetail/M_ParkX_BlackMetal"],
}

TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

# Photoreal pass: existing kit meshes, optional. A missing one is logged and the engine shape it
# replaces is used, so the terraces still build.
REAL = {
    "round_planter": "/Game/City/StreetLife/SM_Lifex_RoundPlanter",   # foot z 0, rim top z 50, r 61
    "trunk": "/Game/City/StreetLife/SM_Lifex_Trunk",                  # z -50..50, r 50 at the foot
    "leaf_a": "/Game/City/StreetLife/SM_Lifex_LeafA",                 # crossed leaf-card cluster
    "leaf_b": "/Game/City/StreetLife/SM_Lifex_LeafB",
    "bench_seat": "/Game/Bay/ParkDetail/SM_ParkX_SlatSeat",           # 180 cm along its own y
    "bench_back": "/Game/Bay/ParkDetail/SM_ParkX_SlatBack",
    "bench_bar": "/Game/Bay/ParkDetail/SM_ParkX_Bar",
}
MESH_PATHS = {}     # key -> asset path, for the REAL keys that are present
MESH_BOUNDS = {}    # leaf key -> ((sx, sy, sz), (cx, cy, cz)) at scale 1

M = {}
LOG = []
COUNT = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"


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
    for key, path in REAL.items():
        if eal.does_asset_exist(path) and unreal.load_asset(path) is not None:
            MESH_PATHS[key] = path
        else:
            log(f"pass mesh {key} ({path}) is missing: the engine-shape fallback is used")
    for key in ("leaf_a", "leaf_b"):     # leaf clusters are sized from their own bounds, not guessed
        path = MESH_PATHS.get(key)
        sm = unreal.load_asset(path) if path is not None else None
        if sm is None:
            continue
        try:
            bb = sm.get_bounding_box()
            MESH_BOUNDS[key] = ((bb.max.x - bb.min.x, bb.max.y - bb.min.y, bb.max.z - bb.min.z),
                                ((bb.max.x + bb.min.x) / 2.0, (bb.max.y + bb.min.y) / 2.0,
                                 (bb.max.z + bb.min.z) / 2.0))
        except Exception as e:  # noqa: BLE001
            MESH_BOUNDS.pop(key, None)
            log(f"mesh {key}: bounds not read ({e}); the ellipsoid foliage fallback is used")
    log(f"materials: {len(M)} existing assets loaded, none created; text material present; "
        f"{len(MESH_PATHS)} of {len(REAL)} pass meshes loaded")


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
    a.set_actor_label(P + label)   # first: a failure below still leaves a potx_ actor to clean up next run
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


NO_SHADOW = ("bulb", "warm", "glass")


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

    def cone(self, label, mk, x, y, zc, r, h, yaw=0.0, pitch=0.0, roll=0.0):
        """The engine cone: base radius r at zc - h/2, apex at zc + h/2."""
        if h < 0.5 or r < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, zc, yaw, pitch, roll, r / 50.0, r / 50.0, h / 100.0))

    def mesh(self, label, mesh, mk, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        """An instance of an existing project mesh at (x, y, z), turned yaw. sx is uniform unless
        sy/sz override it; mk overrides the mesh's stand-in material."""
        sy = sx if sy is None else sy
        sz = sx if sz is None else sz
        if min(sx, sy, sz) < 0.01:
            return
        self._put(label, mesh, mk, xform(x, y, z, yaw, pitch, roll, sx, sy, sz))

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
    a.set_actor_label(P + label)   # first: a failure below still leaves a potx_ actor to clean up next run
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
    a.set_actor_label(P + label)   # first: a failure below still leaves a potx_ actor to clean up next run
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
    """A local offset (lx forward toward the bay, ly left) on an object at (ox, oy) turned yaw, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward (toward the bay/view), ly left, z absolute. Parts take z0..z1."""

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

    def cone(self, label, mk, lx, ly, z0, z1, r, yaw=0.0):
        """A cone with its base radius r at z0 and its apex at z1."""
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, (z0 + z1) / 2.0, r, z1 - z0, self.yaw + yaw)

    def mesh(self, label, key, lx, ly, zc, yaw=0.0, sx=1.0, sy=None, sz=None, mk=None):
        """An instance of the real kit mesh `key` at (lx, ly, zc), turned yaw. False when the mesh
        is not in the project, so the caller can fall back to its engine shape."""
        path = MESH_PATHS.get(key)
        if path is None:
            return False
        x, y = self.world(lx, ly)
        self.b.mesh(label, path, mk, x, y, zc, self.yaw + yaw, 0.0, 0.0, sx, sy, sz)
        return True

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.yaw + yaw)


def leaf_mass(f, label, mk, lx, ly, z, rx, ry, rz, yaw=0.0, key="leaf_a"):
    """A mass of foliage: the real SM_Lifex leaf-card cluster scaled to the ellipsoid it replaces,
    over a smaller matte core, when its bounds read; otherwise the ellipsoid itself. Same centre
    and size either way."""
    mb = MESH_BOUNDS.get(key)
    if mb:
        size, centre = mb
        if min(size) > 1.0:
            sx, sy, sz = 2.0 * rx / size[0], 2.0 * ry / size[1], 2.0 * rz / size[2]
            r = math.radians(yaw)
            ox, oy = centre[0] * sx, centre[1] * sy
            f.mesh(label, key, lx - (math.cos(r) * ox - math.sin(r) * oy),
                   ly - (math.sin(r) * ox + math.cos(r) * oy), z - centre[2] * sz,
                   yaw, sx, sy=sy, sz=sz, mk=mk)
            f.ell(label + "_core", mk, lx, ly, z, rx * 0.52, ry * 0.52, rz * 0.52, yaw)
            return
    f.ell(label, mk, lx, ly, z, rx, ry, rz, yaw)


# ------------------------------------------------------------------ site search
def ang_diff(a, b):
    """Smallest absolute difference between headings a and b, degrees."""
    return abs((a - b + 180.0) % 360.0 - 180.0)


def channel_candidates():
    """(x, y, yaw, label) on both channel slopes. yaw faces the channel centreline at the same radius."""
    out = []
    ax, ay = math.cos(math.radians(HC)), math.sin(math.radians(HC))
    for r in CHANNEL_RADII:
        for side in (-1.0, 1.0):
            for doff in CHANNEL_OFFS:
                a = math.radians(HC + side * doff)
                x, y = r * math.cos(a), r * math.sin(a)
                yaw = math.degrees(math.atan2(ay * r - y, ax * r - x))
                out.append((x, y, yaw, f"channel r{r:.0f} off{side * doff:+.0f}"))
    return out


def bay_candidates():
    """(x, y, yaw, label) on the far-coast hill ring. yaw faces the tower/bay (the origin)."""
    out = []
    for r in BAY_RADII:
        for h in BAY_HEADINGS:
            if ang_diff(h, HC) < CHANNEL_EXCL:
                continue    # the shipping lane and the channel coves
            a = math.radians(h)
            x, y = r * math.cos(a), r * math.sin(a)
            yaw = math.degrees(math.atan2(-y, -x))
            out.append((x, y, yaw, f"bay head{h:+.0f} r{r:.0f}"))
    return out


def dry(z):
    """True when a traced ground height is real dry land well over the water."""
    return z is not None and z > WATER_Z + 60.0


def evaluate(clear, cand):
    """Full site test for one candidate. Returns a plan dict, or None (the skip reason is logged)."""
    x, y, yaw, label = cand
    # River Walk keep-out and the port box first: plain maths, no traces wasted on forbidden ground.
    corners = [rel(x, y, yaw, lx, ly) for lx in (LX0, LX1) for ly in (-LYH, LYH)]
    for (cx, cy) in [(x, y)] + corners:
        if RWK.rw_keepout(cx, cy):
            log(f"skip {label} at ({x:.0f}, {y:.0f}): inside the River Walk keep-out")
            return None
        if PORT_BOX[0] <= cx <= PORT_BOX[1] and PORT_BOX[2] <= cy <= PORT_BOX[3]:
            log(f"skip {label} at ({x:.0f}, {y:.0f}): inside the port search box")
            return None
    zc = clear.ground(x, y)
    if not dry(zc) or zc <= WATER_Z + 250.0:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): centre ground {zc} is water or no ground")
        return None
    # Footprint grid: dry land at every sample, or the site is refused (foundations need ground).
    samples = {}
    misses = 0
    for lx in SAMPLE_LX:
        for ly in SAMPLE_LY:
            sx, sy = rel(x, y, yaw, lx, ly)
            z = clear.ground(sx, sy)
            samples[(lx, ly)] = z
            if not dry(z):
                misses += 1
    if misses:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): {misses}/{len(SAMPLE_LX) * len(SAMPLE_LY)} samples water or no ground")
        return None
    # Tier decks from the ground in each band: 12 cm over the highest traced ground in the band, so no
    # deck is buried, and descending toward the bay by a walkable step at each boundary.
    decks, band_min, band_max = [], [], []
    for band in TIER_BANDS:
        zs = [samples[(lx, ly)] for lx in band for ly in SAMPLE_LY]
        band_min.append(min(zs))
        band_max.append(max(zs))
        decks.append(max(zs) + 12.0)
    za, zm, zf = decks
    for nm, d in (("back-to-mid", za - zm), ("mid-to-front", zm - zf)):
        if not 30.0 <= d <= 340.0:
            log(f"skip {label} at ({x:.0f}, {y:.0f}): {nm} drop {d:.0f} cm is not a walkable terrace step "
                f"(ground does not fall toward the bay here)")
            return None
    if zf - WATER_Z < 250.0:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): front deck only {zf - WATER_Z:.0f} cm over the water")
        return None
    spread = max(band_max[i] - band_min[i] for i in range(3))
    if spread > 550.0:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): ground varies {spread:.0f} cm across a tier, too uneven to terrace")
        return None
    # The view out: ground past the front rail must fall away toward the bay (or reach open water).
    views = 0
    for ly in (-800.0, 0.0, 800.0):
        sx, sy = rel(x, y, yaw, LX1 + 1800.0, ly)
        z = clear.ground(sx, sy)
        if z is None or z <= WATER_Z + 120.0 or z <= zf - 200.0:
            views += 1
    if views < 2:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): no fall-away view past the front rail ({views}/3 lines fall away)")
        return None
    return {"x": x, "y": y, "yaw": yaw, "label": label, "za": za, "zm": zm, "zf": zf,
            "zlo": min(band_min) - FOUND_BELOW,
            "band_min": band_min, "zc": zc, "views": views}


# ------------------------------------------------------------------ small builders
def glass_rail_along_y(f, tag, lx, ly0, ly1, ztop, step=200.0):
    """A frameless glass balustrade along local y at (lx): posts, a steel shoe, a glass panel and
    a steel cap rail."""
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


def olive_tree(f, tag, lx, ly, z0, seed, planter_r=95.0, h=400.0):
    """A potted olive: lathe-turned stone planter when the kit mesh loads, a gnarled trunk with two
    leaning limbs, and a loose silvery crown of real leaf cards (ellipsoids where a mesh is missing)."""
    rng = random.Random(seed)
    if "round_planter" in MESH_PATHS:        # foot z 0, rim top z 50, r 61 at scale 1
        s = planter_r / 61.0
        rim = 50.0 * s
        f.mesh(f"{tag}_pot", "round_planter", lx, ly, z0, rng.uniform(0.0, 360.0), s, mk="planter")
        f.cyl(f"{tag}_soil", "soil", lx, ly, z0 + rim - 8.0, z0 + rim - 2.0, planter_r - 10.0)
        gz = z0 + rim - 2.0
    else:
        f.cyl(f"{tag}_pot", "planter", lx, ly, z0, z0 + 55.0, planter_r)
        f.cyl(f"{tag}_soil", "soil", lx, ly, z0 + 50.0, z0 + 58.0, planter_r - 8.0)
        gz = z0 + 58.0
    trunk_h = h * 0.38
    if not f.mesh(f"{tag}_trunk", "trunk", lx, ly, gz + trunk_h / 2.0, rng.uniform(0.0, 360.0),
                  15.0 / 50.0, sy=15.0 / 50.0, sz=trunk_h / 100.0, mk="bark"):
        f.cyl(f"{tag}_trunk", "bark", lx, ly, gz - 10.0, gz + trunk_h, 15.0)
    f.rod(f"{tag}_limb_a", "bark", lx + 20.0, ly, gz + trunk_h + 28.0, 120.0, 8.0, pitch=38.0)
    f.rod(f"{tag}_limb_b", "bark", lx, ly - 20.0, gz + trunk_h + 28.0, 120.0, 8.0, roll=-38.0)
    for i in range(6):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(15.0, 85.0)
        dx, dy = rel(0.0, 0.0, a, rr, 0.0)
        sc = rng.uniform(50.0, 90.0)
        mk = "leaf" if i % 2 == 0 else "leafb"
        leaf_mass(f, f"{tag}_crown", mk, lx + dx, ly + dy, gz + h * rng.uniform(0.55, 0.82),
                  sc, sc * 0.9, sc * 0.55, yaw=a, key="leaf_a" if i % 2 == 0 else "leaf_b")
    bump("olives")


def shrub_planter(f, tag, lx, ly, z0):
    """A rectangular stone planter with soil (3 cm proud of the rim) and a multi-cluster shrub."""
    f.box(f"{tag}_pot", "planter", lx, ly, z0, z0 + 55.0, 130.0, 320.0)
    f.box(f"{tag}_soil", "soil", lx, ly, z0 + 41.0, z0 + 58.0, 114.0, 304.0)
    leaf_mass(f, f"{tag}_bush_a", "leaf", lx, ly - 80.0, z0 + 100.0, 62.0, 72.0, 42.0, key="leaf_a")
    leaf_mass(f, f"{tag}_bush_b", "leafb", lx + 18.0, ly + 70.0, z0 + 92.0, 50.0, 58.0, 34.0, key="leaf_b")
    leaf_mass(f, f"{tag}_bush_c", "leaf", lx - 14.0, ly + 10.0, z0 + 112.0, 44.0, 50.0, 30.0, key="leaf_a")


def round_dining(f, tag, lx, ly, ztop, parasol=False, site_idx=0):
    """A round stone table, four blue-backed chairs, place settings, wine glasses, a candle and an
    olive bowl; optional parasol with a cone canopy, hanging valance and ribs."""
    f.cyl(f"{tag}_top", "stonelight", lx, ly, ztop + 70.0, ztop + 76.0, 58.0)
    f.cyl(f"{tag}_ped", "blackmetal", lx, ly, ztop, ztop + 70.0, 7.0)
    f.cyl(f"{tag}_foot", "blackmetal", lx, ly, ztop, ztop + 6.0, 30.0)
    for a in (0.0, 90.0, 180.0, 270.0):
        g = f.sub(lx, ly, a)
        # chair centred 105 cm out along the sub-frame's +lx, facing back to the table
        for sx in (88.0, 122.0):
            for sy in (-17.0, 17.0):
                g.cyl(f"{tag}_cleg", "blackmetal", sx, sy, ztop, ztop + 42.0, 2.0)
        g.box(f"{tag}_seat", "cream", 105.0, 0.0, ztop + 42.0, ztop + 47.0, 44.0, 44.0)
        g.box(f"{tag}_seatpad", "navy", 105.0, 0.0, ztop + 47.0, ztop + 50.0, 38.0, 38.0)
        for sy in (-19.0, 19.0):
            g.box(f"{tag}_backr", "blackmetal", 126.0, sy, ztop + 42.0, ztop + 98.0, 4.0, 4.0)
        g.box(f"{tag}_backrail", "blackmetal", 126.0, 0.0, ztop + 94.0, ztop + 98.0, 4.0, 42.0)
        g.box(f"{tag}_backpad", "navy", 122.5, 0.0, ztop + 56.0, ztop + 90.0, 3.0, 36.0)
    for (px, py) in ((38.0, 0.0), (-38.0, 0.0), (0.0, 38.0), (0.0, -38.0)):
        f.cyl(f"{tag}_plate", "white", lx + px, ly + py, ztop + 76.0, ztop + 78.5, 11.0)
        gx, gy = lx + px * 1.45, ly + py * 1.45
        f.cyl(f"{tag}_gstem", "glass", gx, gy, ztop + 76.0, ztop + 84.0, 1.0)
        f.cyl(f"{tag}_gcup", "glass", gx, gy, ztop + 84.0, ztop + 92.0, 3.0)
    f.cyl(f"{tag}_bowl", "darkstone", lx, ly, ztop + 76.0, ztop + 83.0, 13.0)
    f.ell(f"{tag}_bowlleaf", "leafb", lx, ly, ztop + 88.0, 15.0, 15.0, 8.0)
    f.cyl(f"{tag}_candle", "bulb", lx - 20.0, ly + 20.0, ztop + 76.0, ztop + 86.0, 3.5)
    if parasol:
        mk = "cream" if site_idx % 2 == 0 else "navy"
        f.cyl(f"{tag}_pole", "blackmetal", lx, ly, ztop, ztop + 250.0, 3.5)
        f.cone(f"{tag}_canopy", mk, lx, ly, ztop + 238.0, ztop + 262.0, 195.0)
        for i in range(12):      # the hanging valance round the rim
            a = i * 30.0 + 15.0
            px, py = rel(0.0, 0.0, a, 190.0, 0.0)
            f.box(f"{tag}_valance", mk, lx + px, ly + py, ztop + 224.0, ztop + 238.0, 4.0, 100.0,
                  yaw=a)
        for i in range(8):       # under-canopy ribs from the hub down to the rim
            a = i * 45.0
            px, py = rel(0.0, 0.0, a, 97.5, 0.0)
            f.rod(f"{tag}_rib", "steel", lx + px, ly + py, ztop + 250.0, 196.5, 1.5,
                  yaw=a, pitch=97.0)
        f.cyl(f"{tag}_finial", "steel", lx, ly, ztop + 262.0, ztop + 274.0, 4.0)
    bump("round_tables")


def communal_table(f, tag, lx, ly, ztop):
    """A long communal table with a navy runner, place settings and cushioned benches on both sides."""
    f.box(f"{tag}_top", "stonelight", lx, ly, ztop + 72.0, ztop + 80.0, 90.0, 380.0)
    f.box(f"{tag}_runner", "navy", lx, ly, ztop + 80.0, ztop + 82.0, 30.0, 340.0)
    for sx in (-32.0, 32.0):
        for sy in (-160.0, 160.0):
            f.box(f"{tag}_leg", "blackmetal", lx + sx, ly + sy, ztop, ztop + 72.0, 6.0, 6.0)
    for s in (1.0, -1.0):
        bx = lx + s * 82.0
        f.box(f"{tag}_bench", "cream", bx, ly, ztop + 44.0, ztop + 52.0, 42.0, 340.0)
        f.box(f"{tag}_benchpad", "navy", bx, ly, ztop + 52.0, ztop + 58.0, 36.0, 330.0)
        for sy in (-140.0, 140.0):
            f.box(f"{tag}_bleg", "blackmetal", bx, ly + sy, ztop, ztop + 44.0, 34.0, 8.0)
    for sx in (-28.0, 28.0):
        for sy in (-140.0, -47.0, 47.0, 140.0):
            f.cyl(f"{tag}_plate", "white", lx + sx, ly + sy, ztop + 80.0, ztop + 82.5, 11.0)
    bump("communal_tables")


def bench(f, tag, lx, ly, ztop):
    """A back bench facing +lx (the bay), for two people: real composite slats on a black steel
    frame when the kit meshes load, otherwise pale stone slats on dark steel."""
    if "bench_seat" in MESH_PATHS and "bench_back" in MESH_PATHS:
        sy = 300.0 / 180.0       # the slat meshes are 180 cm along their own y
        for k in range(5):
            f.mesh(f"{tag}_seat", "bench_seat", lx + (k - 2.0) * 10.5, ly, ztop + 47.0, 0.0,
                   sy=sy, mk="benchslat")
        for k in range(2):
            f.mesh(f"{tag}_back", "bench_back", lx - 26.0, ly, ztop + 65.0 + k * 11.0, 0.0,
                   sy=sy, mk="benchslat")
        if "bench_bar" in MESH_PATHS:
            for sy2 in (-125.0, 125.0):
                f.mesh(f"{tag}_leg", "bench_bar", lx, ly + sy2, ztop + 22.0, 0.0,
                       sx=0.06, sy=0.05, sz=0.44, mk="benchmetal")
                f.mesh(f"{tag}_post", "bench_bar", lx - 26.0, ly + sy2, ztop + 39.0, 0.0,
                       sx=0.06, sy=0.05, sz=0.78, mk="benchmetal")
    else:
        f.box(f"{tag}_seat", "cream", lx, ly, ztop + 44.0, ztop + 52.0, 48.0, 300.0)
        f.box(f"{tag}_pad", "navy", lx, ly, ztop + 52.0, ztop + 58.0, 42.0, 290.0)
        f.box(f"{tag}_back", "blackmetal", lx - 22.0, ly, ztop + 52.0, ztop + 92.0, 5.0, 300.0)
        f.box(f"{tag}_backpad", "navy", lx - 19.0, ly, ztop + 60.0, ztop + 86.0, 3.0, 280.0)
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
        f.box(f"{tag}_cap", "bulb", lx, ly, ztop + 320.0, ztop + 328.0, 10.0, 10.0)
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
                f.ell(f"{tag}_bulb", "bulb", p[0], p[1], p[2] - 6.0, 4.0, 4.0, 5.0)
            prev = p


# ------------------------------------------------------------------ pavilion
def side_window(f, tag, lx_c, side, za):
    """A warm-glass window on a pavilion side wall, framed with perimeter navy bars (never a solid slab)."""
    ly_c = side * 822.5          # the wall face is at +/-820: the pane sits flush on it
    f.box(f"{tag}_pane", "warm", lx_c, ly_c, za + 90.0, za + 230.0, 140.0, 5.0)
    o = side * 828.0             # frame bars butt the pane's outer face (825), never inside it
    # horizontal bars between the verticals, verticals between the horizontals: butt joints, no overlaps
    f.box(f"{tag}_fbar_t", "navy", lx_c, o, za + 230.0, za + 238.0, 140.0, 6.0)
    f.box(f"{tag}_fbar_b", "navy", lx_c, o, za + 82.0, za + 90.0, 140.0, 6.0)
    for s in (-1.0, 1.0):
        f.box(f"{tag}_fbar_v", "navy", lx_c + s * 74.0, o, za + 90.0, za + 230.0, 8.0, 6.0)


def build_pavilion(f, tag, za, name):
    """The whitewashed restaurant pavilion on the back tier: walls round the openings, roof, interior."""
    # walls: back and sides as pieces; the front is a colonnade with an open serving hatch in the middle bay
    f.box(f"{tag}_pav_back", "white", -1238.0, 0.0, za, za + 302.0, 24.0, 1640.0)
    for s in (1.0, -1.0):
        f.box(f"{tag}_pav_side", "white", -988.0, s * 808.0, za, za + 302.0, 476.0, 24.0)
    for ly in (-410.0, 0.0, 410.0):
        f.box(f"{tag}_pav_colbase", "stonelight", -750.0, ly, za, za + 12.0, 36.0, 36.0)
        f.box(f"{tag}_pav_col", "white", -750.0, ly, za + 12.0, za + 258.0, 28.0, 28.0)
    f.box(f"{tag}_pav_lintel", "white", -750.0, 0.0, za + 258.0, za + 302.0, 32.0, 1592.0)
    # blue fascia panel on the lintel face with the lit name facing the terraces (+lx)
    f.box(f"{tag}_pav_fascia", "blue", -730.0, 0.0, za + 258.0, za + 302.0, 8.0, 900.0)
    f.box(f"{tag}_pav_signstrip", "bulb", -726.0, 0.0, za + 253.0, za + 257.0, 4.0, 880.0)
    f.text(f"{tag}_sign", name, -725.0, 0.0, za + 280.0, 36.0, (255, 230, 190))
    # warm (lit) glass in the two side bays on low white walls, navy perimeter frames just proud of the
    # glass (frame bars span the pane only, so they butt the pane edges and clear the columns and side walls)
    for s in (1.0, -1.0):
        cy = s * 610.0
        f.box(f"{tag}_pav_lowwall", "white", -752.0, cy, za, za + 64.0, 14.0, 360.0)
        f.box(f"{tag}_pav_glass", "warm", -752.0, cy, za + 64.0, za + 246.0, 5.0, 360.0)
        f.box(f"{tag}_pav_gf_t", "navy", -746.0, cy, za + 246.0, za + 254.0, 6.0, 360.0)
        f.box(f"{tag}_pav_gf_b", "navy", -746.0, cy, za + 56.0, za + 64.0, 6.0, 360.0)
        for ly in (cy - 180.0, cy + 180.0):
            f.box(f"{tag}_pav_gf_v", "navy", -746.0, ly, za + 64.0, za + 246.0, 6.0, 8.0)
    # flat roof slab, blue front fascia, low parapet and planted roof boxes
    f.box(f"{tag}_pav_roof", "white", -995.0, 0.0, za + 302.0, za + 330.0, 550.0, 1720.0)
    f.box(f"{tag}_pav_rooffascia", "blue", -717.0, 0.0, za + 302.0, za + 330.0, 6.0, 1720.0)
    f.box(f"{tag}_pav_rpar_b", "white", -1262.0, 0.0, za + 330.0, za + 375.0, 16.0, 1688.0)
    for s in (1.0, -1.0):
        f.box(f"{tag}_pav_rpar_s", "white", -987.0, s * 852.0, za + 330.0, za + 375.0, 534.0, 16.0)
    for ly in (-500.0, 0.0, 500.0):
        shrub_planter(f, f"{tag}_roofpl", -1000.0, ly, za + 330.0)
    # blue doors on the side walls and the back wall with navy frames, steel handles, side windows
    for s in (1.0, -1.0):
        f.box(f"{tag}_pav_door", "blue", -1000.0, s * 823.0, za, za + 210.0, 100.0, 6.0)
        f.box(f"{tag}_pav_dframe_t", "navy", -1000.0, s * 826.0, za + 210.0, za + 218.0, 116.0, 6.0)
        for sx in (-58.0, 58.0):
            f.box(f"{tag}_pav_dframe_v", "navy", -1000.0 + sx, s * 826.0, za, za + 210.0, 6.0, 6.0)
        f.box(f"{tag}_pav_dhandle", "steel", -965.0, s * 829.0, za + 98.0, za + 106.0, 18.0, 6.0)
        side_window(f, f"{tag}_pav_win", -1150.0, s, za)
        side_window(f, f"{tag}_pav_win", -850.0, s, za)
    f.box(f"{tag}_pav_bdoor", "blue", -1254.0, 0.0, za, za + 215.0, 8.0, 110.0)
    f.box(f"{tag}_pav_bhandle", "steel", -1261.0, 35.0, za + 100.0, za + 108.0, 6.0, 18.0)
    # interior seen through the hatch: serving counter with jars, back shelves with bottles, pendants
    f.box(f"{tag}_counter", "blackmetal", -850.0, 0.0, za, za + 96.0, 60.0, 700.0)
    f.box(f"{tag}_ctop", "stonelight", -850.0, 0.0, za + 96.0, za + 104.0, 76.0, 716.0)
    for j, ly in enumerate((-240.0, -120.0, 0.0, 120.0, 240.0)):
        mk = ("warm", "glass", "bulb")[j % 3]
        f.cyl(f"{tag}_jar", mk, -850.0, ly, za + 104.0, za + 128.0, 13.0)
    for z in (za + 150.0, za + 205.0):
        f.box(f"{tag}_shelf", "stonelight", -1208.0, 0.0, z, z + 6.0, 36.0, 900.0)
        for j in range(7):
            mk = ("warm", "glass", "bulb")[j % 3]
            f.cyl(f"{tag}_shelfjar", mk, -1208.0, -300.0 + j * 100.0, z + 6.0, z + 30.0, 9.0)
    for ly in (-260.0, 260.0):
        f.cyl(f"{tag}_pendrod", "blackmetal", -800.0, ly, za + 235.0, za + 302.0, 2.0)
        f.cone(f"{tag}_pendbulb", "bulb", -800.0, ly, za + 221.0, za + 235.0, 10.0)
    # bar stools at the counter on the apron
    for ly in (-200.0, 0.0, 200.0):
        f.cyl(f"{tag}_stool_seat", "cream", -700.0, ly, za + 72.0, za + 80.0, 21.0)
        f.cyl(f"{tag}_stool_post", "blackmetal", -700.0, ly, za + 8.0, za + 72.0, 3.5)
        f.cyl(f"{tag}_stool_foot", "blackmetal", -700.0, ly, za, za + 8.0, 20.0)
    # a framed menu board on the apron, by the entrance and clear of the pergola posts
    g = f.sub(-560.0, 860.0, 200.0)
    for sx in (-34.0, 34.0):
        g.box(f"{tag}_menu_post", "blackmetal", -4.5, sx, za, za + 95.0, 4.0, 4.0)
    g.box(f"{tag}_menu_board", "blackmetal", 0.0, 0.0, za + 62.0, za + 152.0, 5.0, 86.0)
    g.box(f"{tag}_menu_paper", "white", 3.0, 0.0, za + 68.0, za + 146.0, 1.0, 74.0)
    g.text(f"{tag}_menu_text", "MENU", 4.0, 0.0, za + 108.0, 13.0, (40, 60, 90))
    # vine pergola over the front apron, carried from the lintel to two posts clear of the tables
    for s in (1.0, -1.0):
        f.box(f"{tag}_pgpost", "blackmetal", -500.0, s * 680.0, za, za + 252.0, 14.0, 14.0)
        f.box(f"{tag}_pgbeam", "blackmetal", -597.0, s * 680.0, za + 252.0, za + 268.0, 274.0, 12.0)
        for lx in (-680.0, -600.0, -520.0):
            leaf_mass(f, f"{tag}_vine", "leaf", lx, s * 680.0, za + 236.0, 34.0, 48.0, 16.0, key="leaf_a")
    x = -715.0
    while x <= -475.0:
        f.box(f"{tag}_pgslat", "darkmetal", x, 0.0, za + 268.0, za + 276.0, 10.0, 1400.0)
        x += 42.0
    for s in (1.0, -1.0):
        f.cyl(f"{tag}_pgrod", "blackmetal", -631.0, s * 450.0, za + 225.0, za + 268.0, 2.0)
        f.box(f"{tag}_pgbulb", "bulb", -631.0, s * 450.0, za + 214.0, za + 225.0, 11.0, 11.0)
    bump("pavilions")


def build_shell(f, tag, plan):
    """Foundations, the three stepped slabs and paver decks, white risers with blue trim, stairs,
    side parapets with blue caps, back parapet flanking the pavilion, and the front glass rail."""
    za, zm, zf = plan["za"], plan["zm"], plan["zf"]
    decks = (za, zm, zf)
    f.box(f"{tag}_found_front", "stone", LX1, 0.0, plan["band_min"][2] - FOUND_BELOW, zf - 5.0, 120.0, 2 * LYH + 240.0)
    f.box(f"{tag}_found_back", "stone", LX0, 0.0, plan["band_min"][0] - FOUND_BELOW, za - 5.0, 120.0, 2 * LYH + 240.0)
    side_runs = ((-1240.0, -450.0), (-450.0, 400.0), (400.0, 1240.0))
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
    for (boundary, z_hi, z_lo) in ((-450.0, za, zm), (400.0, zm, zf)):
        for s in (1.0, -1.0):
            lo = AISLE if s > 0 else -LYH
            hi = LYH if s > 0 else -AISLE
            f.box(f"{tag}_riser", "white", boundary - 10.0, (lo + hi) / 2.0, z_lo, z_hi - 5.0, 20.0, hi - lo)
            f.box(f"{tag}_risertrim", "blue", boundary + 3.0, (lo + hi) / 2.0, z_hi - 88.0, z_hi - 5.0, 6.0, hi - lo)
    stairs(f, tag + "_st_ab", -450.0, za, zm)
    stairs(f, tag + "_st_bc", 400.0, zm, zf)
    # white side parapets with blue caps, stepped per tier; front run stops short of the glass rail
    side_par_runs = ((-1300.0, -450.0), (-450.0, 400.0), (400.0, 1276.0))
    for k, (lx0, lx1) in enumerate(side_par_runs):
        for s in (1.0, -1.0):
            f.box(f"{tag}_par_side", "white", (lx0 + lx1) / 2.0, s * (LYH - 12.0), decks[k], decks[k] + 55.0,
                  lx1 - lx0, 24.0)
            f.box(f"{tag}_parcap_side", "blue", (lx0 + lx1) / 2.0, s * (LYH - 12.0), decks[k] + 55.0, decks[k] + 63.0,
                  lx1 - lx0, 32.0)
    # back parapet in two runs flanking the pavilion, with lit gate piers at their inner ends
    for s in (1.0, -1.0):
        cy = s * 1083.0
        f.box(f"{tag}_par_back", "white", LX0 + 12.0, cy, za, za + 55.0, 24.0, 286.0)
        f.box(f"{tag}_parcap_back", "blue", LX0 + 12.0, cy, za + 55.0, za + 63.0, 32.0, 286.0)
        f.box(f"{tag}_pier", "stone", -1270.0, s * 880.0, za, za + 190.0, 60.0, 60.0)
        f.box(f"{tag}_piercap", "bulb", -1270.0, s * 880.0, za + 190.0, za + 200.0, 64.0, 64.0)
    glass_rail_along_y(f, tag + "_rail_front", LX1 - 12.0, -LYH + 40.0, LYH - 40.0, zf)


def build_restaurant(b, tag, plan, name, site_idx):
    """Queue one whole olive terrace restaurant for a passed candidate."""
    f = Frame(b, plan["x"], plan["y"], plan["yaw"])
    za, zm, zf = plan["za"], plan["zm"], plan["zf"]
    build_shell(f, tag, plan)
    build_pavilion(f, tag, za, name)
    # back-tier apron tables under the vine pergola (clear of the pavilion front and the pergola posts)
    round_dining(f, tag + "_apron", -600.0, 450.0, za, parasol=False, site_idx=site_idx)
    round_dining(f, tag + "_apron", -600.0, -450.0, za, parasol=False, site_idx=site_idx)
    olive_tree(f, tag + "_ol_pav", -1150.0, 1020.0, za, 413000 + site_idx * 100 + 1)
    olive_tree(f, tag + "_ol_pav", -1150.0, -1020.0, za, 413000 + site_idx * 100 + 2)
    # middle tier: communal tables, round tables, olives at the back corners
    communal_table(f, tag + "_comm", -50.0, 700.0, zm)
    communal_table(f, tag + "_comm", -50.0, -700.0, zm)
    round_dining(f, tag + "_mid", 200.0, 720.0, zm, parasol=False, site_idx=site_idx)
    round_dining(f, tag + "_mid", 200.0, -720.0, zm, parasol=False, site_idx=site_idx)
    olive_tree(f, tag + "_ol_mid", -250.0, 1020.0, zm, 413000 + site_idx * 100 + 3, planter_r=85.0)
    olive_tree(f, tag + "_ol_mid", -250.0, -1020.0, zm, 413000 + site_idx * 100 + 4, planter_r=85.0)
    # front tier: parasol tables, benches, telescope, olives at the front corners, festoon lights
    round_dining(f, tag + "_front", 700.0, 800.0, zf, parasol=True, site_idx=site_idx)
    round_dining(f, tag + "_front", 700.0, -800.0, zf, parasol=True, site_idx=site_idx + 1)
    bench(f, tag + "_bench", 1100.0, 450.0, zf)
    bench(f, tag + "_bench", 1100.0, -450.0, zf)
    telescope(f, tag + "_scope", 1150.0, 0.0, zf)
    olive_tree(f, tag + "_ol_front", 1150.0, 1080.0, zf, 413000 + site_idx * 100 + 5)
    olive_tree(f, tag + "_ol_front", 1150.0, -1080.0, zf, 413000 + site_idx * 100 + 6)
    festoon(f, tag + "_fest", [(550.0, -1000.0), (550.0, 1000.0), (950.0, 1000.0), (950.0, -1000.0)], zf)
    f.light(f"{tag}_pav_light", -800.0, 0.0, za + 240.0, 1800.0, 2600.0)
    f.light(f"{tag}_mid_light", 0.0, 0.0, zm + 300.0, 1200.0, 2400.0)
    f.light(f"{tag}_front_light", 750.0, 0.0, zf + 300.0, 1500.0, 2800.0)


# ------------------------------------------------------------------ run
def main():
    load_materials()
    # The whole reach sits inside city_clear's bay-water rectangle, so allow_water=True (the
    # par_hilltop_lookouts / par_cliff_bars precedent). Sites still need dry traced ground at every
    # sample and a real fall-away view; see evaluate().
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)

    removed = 0
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
            removed += 1
    log(f"removed {removed} actors with prefix {P}")

    b = Batch()
    built = 0
    centres = []
    chan = channel_candidates()
    bay = bay_candidates()
    log(f"candidates: {len(chan)} ship-channel, {len(bay)} bay (channel headings excluded)")

    def attempt(cand):
        nonlocal built
        if built >= MAXB:
            return
        plan = evaluate(clear, cand)
        if plan is None:
            return
        for (bx, by) in centres:
            if math.hypot(plan["x"] - bx, plan["y"] - by) < MIN_SPACING:
                log(f"skip {cand[3]} at ({plan['x']:.0f}, {plan['y']:.0f}): within "
                    f"{MIN_SPACING:.0f} cm of an olive terrace already built this run")
                return
        tag = f"r{built:02d}_"
        name = NAMES[built % len(NAMES)]
        hx = math.hypot(LX1 - LX0, 2 * LYH) / 2.0 + 400.0   # rotated footprint bounding box, plus margin
        x0, x1 = plan["x"] - hx, plan["x"] + hx
        y0, y1 = plan["y"] - hx, plan["y"] + hx
        z0, z1 = plan["zlo"], plan["za"] + 900.0
        if not clear.is_clear(x0, x1, y0, y1, z0, z1, 50.0, what=f"{tag} {name} olive terrace ({cand[3]})"):
            return
        build_restaurant(b, tag, plan, name, built)
        clear.claim(x0, x1, y0, y1, z0, z1)
        centres.append((plan["x"], plan["y"]))
        built += 1
        bump("restaurants")
        log(f"built {name} at ({plan['x']:.0f}, {plan['y']:.0f}) facing {plan['yaw']:.0f} deg "
            f"({cand[3]}; decks back/mid/front {plan['za']:.0f}/{plan['zm']:.0f}/{plan['zf']:.0f}, "
            f"{plan['zf'] - WATER_Z:.0f} cm over the water, {plan['views']}/3 view lines)")

    ci = 0
    while ci < len(chan) and built < MAX_CHANNEL_FIRST:
        attempt(chan[ci])
        ci += 1
    log(f"ship-channel phase: {built} restaurant(s) built, {ci} candidates tried")
    bi = 0
    while bi < len(bay) and built < MAXB:
        attempt(bay[bi])
        bi += 1
    log(f"bay phase: {built} restaurant(s) built, {bi} candidates tried")
    while ci < len(chan) and built < MAXB:
        attempt(chan[ci])
        ci += 1
    log(f"channel fill phase: {built} restaurant(s) built, {ci}/{len(chan)} channel candidates tried")

    b.flush()
    log(f"done: {built} olive terrace restaurants, {COUNT}")
    if not built:
        log("WARNING: no hillside site passed every check this run; nothing was built")


try:
    main()
except Exception:
    log("ERROR")
    log(traceback.format_exc())
with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w") as fh:
    fh.write("\n".join(LOG) + "\n")
print("PAR_OLIVE_TERRACES DONE")
