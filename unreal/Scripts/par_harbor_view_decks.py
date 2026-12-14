"""par_harbor_view_decks: harbor view decks on the breakwater (job 917).

SWARM.md job table, row 917, word for word:
"| 917 | `par_harbor_view_decks` | Harbor view decks on the breakwater: raised decks with telescopes, benches and a kiosk bar | `phvdx_` | `City/Paradise/HarborViewDecks` |  | open |"

SWARM.md, "### Passes on 835-876 and paradise layer 10 (881-917, Dec 13)", word for word
(the part that governs this job): "881-897 are photoreal passes on done scripts, all
written by Muse models, so SubQ Savant or Quinn take them, never a Muse worker. 898-917
are add-only hangouts for every family, with the same rules as 739-758: own prefix and
folder, `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip
and log where that finds nothing, invented names, no people, no real brands, no browns
on furniture, never Ryan's tower, clear of every earlier job's pieces. The rideable ones
(901 alpine slide, 904 pool bars sunken, 905 trampoline parks, 913 waterpark tower) must
be usable by the user. Anything in the bay stays clear of every boat lane. Every
RULES.md pass holds. No final pass."

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia.
Tons of places to hang out like clubs, bars, pubs, lounges rooftop views (like
Athens!)..."

What it builds (label prefix phvdx_, folder City/Paradise/HarborViewDecks; engine shapes
and existing materials and meshes only, no new assets): up to three detached rock
breakwater stubs off the bay's west and south shores, each with a raised harbor-view
deck and a kiosk bar. Detached (starting 6 m off the shore wall) so no piece touches
the seawall, its coping, its railing or its riprap: every piece is over open water and
clearance-checked. Each site:
- a short rock stub: concrete core from below the waterline to a flat cap walk at shore
  deck height, real SM_Wallx_Stone riprap along both faces, dark border strips on the
  walk, steel-post rails both edges, bollard lights, cleats near the root and a boat
  ladder on the root end face;
- a widened pad at the stub's end (concrete block, riprap round its outer faces, rail
  round three sides);
- a raised view deck on the pad: six steel posts, a plank platform 2.4 m over the cap
  with a dark fascia, a six-tread stair with handrails, railing all round (gap only at
  the stair head), two brass coin telescopes aimed at the harbor horizon, three
  plank-and-steel benches facing the water, a four-pole shade sail, and a festoon wire
  with globe bulbs;
- a kiosk bar on the cap: counter with a stone top and stools under a slatted canopy
  with a warm strip, a freestanding back bar with two lit shelves of necked bottles, a
  lit invented-name blade sign, palm and shrub planters, and warm shadowless lights.
Where (found at run time, nothing guessed in advance): two stubs off the west shore
(root x 7100 at y 4800 and y -7400, running +x) and one off the south shore (root
x 8000, y -8400, running +y). The gaps were picked against the neighbours on main:
the swim baths (x 6325..13000, y cy+-1750 for cy in -3983..2086), the marina
(x 6500..17600, y 5600..12100), the lighthouse fingers (x 6800..13600 at y 1500 and
-4500; x 9600..12400 south), the island clubs and party barges (the sunset-piers
exclusion set), the port search water and the canal mouth. Each candidate is refused,
with the reason logged, when: the shore trace landward of the root is not flat
promenade height; any stub/pad/deck sample is not open water; any footprint corner is
inside the River Walk keep-out, the road-bridge box, the port box, a neighbour
exclusion, a baths box or a lighthouse-finger box; or the whole-site box is not clear
under city_clear.Clearance (allow_water=True: the whole bay lies inside city_clear's
bay-water plan rectangle; the dry-deck and open-water sampling above is the real water
guard, and real obstacles -- marina berths, island clubs, barges, boats, swim baths --
still block).

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with phvdx_,
  and nothing else. It never moves, hides, re-materials or deletes anything it did not
  make. Its "Removes" is nothing; it hides nothing. Materials are all loaded and
  checked before anything is destroyed.
- The footprint is checked with city_clear.Clearance.is_clear before anything is placed
  and claimed afterwards. Repeated parts are instanced (one ISM actor per part and
  material).
- Units are centimetres, z is up. Deck heights come from traced ground only
  (`clear.ground`), never a guessed height. No people, no real brands, invented names
  only, no browns. Point lights cast no shadows.

Run in the live editor (PC session only):
    py "Scripts/par_harbor_view_decks.py"
Log: par_harbor_view_decks.txt next to this script.
Model: Muse Spark 1.3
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
import rw_keepout as RWK  # noqa: E402 -- import-safe: defines rw_keepout(), audits only as __main__

P = "phvdx_"
FOLDER = "City/Paradise/HarborViewDecks"

WATER_Z = -3750.0
PORT_BOX = (9000.0, 25000.0, 11000.0, 33000.0)   # district_plan.PORT_SEARCH, per par_lighthouse.py
ROAD_BRIDGE = (5800.0, 11200.0, -12200.0, -10000.0)  # rw_keepout road-bridge box + 3 m margin

STUB_L = 2000.0          # rock stub length (lx 0..STUB_L), pad past it
STUB_HALF = 300.0        # stub core half width
PAD_LX0 = 1900.0         # pad runs lx PAD_LX0..PAD_LX1 (overlaps the stub end)
PAD_LX1 = 3700.0
PAD_HALF = 550.0         # pad half width
DECK_LX0 = 2100.0        # raised deck platform lx DECK_LX0..DECK_LX1
DECK_LX1 = 3500.0
DECK_HALF = 500.0        # raised deck half width
DECK_UP = 240.0          # raised deck walk surface over the cap
ROOT_OFF = 600.0         # stubs start this far off the shore wall (detached: clear of
                         # coping, railing and riprap boxes)
DECK_BAND = (-3720.0, -3670.0)   # traced shore promenade the cap walk must match
DECK_FLAT = 60.0         # max ground range over the root samples
FOUND_BELOW = 300.0      # cores start this far under the waterline

NAMES = ("GULLWATCH", "SALTLINE", "TIDEGLASS")

# Candidate stubs: (root x, root y, yaw deg, name). yaw 0 runs +x (west shore),
# yaw 90 runs +y (south shore). Tried in order; up to three are built.
CANDIDATES = (
    (7100.0, 4800.0, 0.0, NAMES[0]),
    (7100.0, -7400.0, 0.0, NAMES[1]),
    (8000.0, -8400.0, 90.0, NAMES[2]),
)
MAX_BUILT = 3

# Neighbour exclusion rectangles (world x0, x1, y0, y1): the sunset-piers set for the
# islands, barges, port water and canal mouth, plus the marina, the swim baths and the
# lighthouse fingers already on main. A candidate whose site box touches one is refused.
EXCL_RECTS = [
    ("canal mouth", 18500.0, 24250.0, -2100.0, 2100.0),
    ("SOLSTICE CAY island", 11950.0, 18050.0, -7800.0, -3200.0),
    ("PALMIRA CAY island", 16950.0, 23050.0, -3800.0, 800.0),
    ("CORALINE CAY island", 18450.0, 24550.0, 1200.0, 5800.0),
    ("NEON TIDE barge", 19900.0, 24100.0, 1300.0, 3700.0),
    ("VELVET CURRENT barge", 18400.0, 22600.0, -4700.0, -2300.0),
    ("GOLDEN WAKE barge", 19900.0, 24100.0, -8700.0, -6300.0),
    ("HARBOUR LIGHT barge", 18400.0, 22600.0, 4300.0, 6700.0),
    ("port search water", 11700.0, 22300.0, 13700.0, 30300.0),
    ("marina", 6500.0, 17600.0, 5600.0, 12100.0),
    ("swim baths cy -3983", 6325.0, 13000.0, -5733.0, -2233.0),
    ("swim baths cy -2466", 6325.0, 13000.0, -4216.0, -716.0),
    ("swim baths cy -645", 6325.0, 13000.0, -2395.0, 1105.0),
    ("swim baths cy 872", 6325.0, 13000.0, -878.0, 2622.0),
    ("swim baths cy 2086", 6325.0, 13000.0, 336.0, 3836.0),
    ("lighthouse finger west 1", 6800.0, 13600.0, 100.0, 2900.0),
    ("lighthouse finger west 2", 6800.0, 13600.0, -5900.0, -3100.0),
    ("lighthouse finger south", 9600.0, 12400.0, -8600.0, -2800.0),
]

# Existing materials only. Every path below was checked under unreal/Content on this
# branch. A key with no loadable path stops the run before anything is destroyed.
MATS = {
    "white": ["/Game/City/RealBuildings/M_RBT_Render"],
    "limestone": ["/Game/City/RealBuildings/M_RBT_Limestone"],
    "stone": ["/Game/City/Plazas/M_PLZ_Stone"],
    "stonelight": ["/Game/City/Storefronts/M_SF_StoneLight"],
    "darkstone": ["/Game/City/RealBuildings/M_RB_DarkStone"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete"],
    "deck": ["/Game/City/Storefronts/M_SF_Deck"],
    "glass": ["/Game/City/Storefronts/M_SF_Glass"],
    "bottle": ["/Game/City/Storefronts/M_SF_Bottle"],
    "warm": ["/Game/City/Shops/M_SHOP_WarmGlass"],
    "roofglass": ["/Game/City/Rooftops/M_Roof_Glass"],
    "blackmetal": ["/Game/City/Storefronts/M_SF_BlackMetal"],
    "darkmetal": ["/Game/City/Plazas/M_PLZ_DarkMetal"],
    "steel": ["/Game/City/StreetLife/M_Lifex_BrushedSteel"],
    "brass": ["/Game/City/Storefronts/M_SF_BrassGold"],
    "cream": ["/Game/City/StreetLife/M_Lifex_UmbCream"],
    "navy": ["/Game/City/StreetLife/M_Lifex_UmbNavy"],
    "soil": ["/Game/City/StreetLife/M_Lifex_Soil"],
    "planter": ["/Game/City/StreetLife/M_Lifex_PlanterStone"],
    "bulb": ["/Game/City/StreetLife/M_Lifex_BulbWarm"],
    "glow": ["/Game/City/StreetLife/M_Lifex_LampGlow"],
}

PALM = "/Game/Exterior/Props/SM_ext_palm"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"   # ~1 m strap-leaf shrub, pivot at the soil
STONES = ["/Game/Bay/SeawallDetail/SM_Wallx_Stone%d" % i for i in range(6)]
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
    for path in (PALM, SHRUB, TEXT_MAT) + tuple(STONES):
        if not eal.does_asset_exist(path):
            raise RuntimeError(f"required asset missing: {path}")
    log(f"materials: {len(M)} existing assets loaded, none created; palm, shrub, stones and text material present")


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
    a.set_actor_label(P + label)   # first: a failure below still leaves a phvdx_ actor to clean up next run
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


NO_SHADOW = ("glow", "bulb", "warm")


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

    def text(self, label, txt, x, y, z, yaw, size, rgb):
        self.texts.append((label, txt, x, y, z, yaw, size, rgb))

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


def text_now(label, txt, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces."""
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", txt)
    except Exception:  # noqa: BLE001
        c.set_text(txt)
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
    """A local offset (lx forward seaward, ly left) on an object at (ox, oy) turned yaw, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward (seaward along the stub), ly left, z absolute. Parts take z0..z1."""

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

    def text(self, label, txt, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, txt, x, y, zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, zc, intensity, radius, rgb)

    def palm(self, label, lx, ly, z, s=0.9, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b._put(label, PALM, None, xform(x, y, z, self.yaw + yaw, 0.0, 0.0, s, s, s))
        bump("palms")

    def shrub(self, label, lx, ly, z, s=0.75):
        """One real SM_ext_shrub at the soil (lx, ly, z); yaw is deterministic per spot."""
        x, y = self.world(lx, ly)
        yaw = float((int(lx * 7) + int(ly * 13)) % 360)
        self.b._put(label, SHRUB, None, xform(x, y, z, self.yaw + yaw, 0.0, 0.0, s, s, s))
        bump("shrubs")

    def rock(self, label, mesh, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        """One real SM_Wallx_Stone riprap stone, centred on (lx, ly, zc), gently tilted."""
        x, y = self.world(lx, ly)
        self.b._put(label, mesh, "darkstone", xform(x, y, zc, self.yaw + yaw, pitch, roll, sx, sy, sz))

    def sub(self, lx, ly, yaw=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.yaw + yaw)


# ------------------------------------------------------------------ site search
def dry(z):
    """True when a traced ground height is real dry promenade near the deck band."""
    return z is not None and DECK_BAND[0] <= z <= DECK_BAND[1]


def water(z):
    """True when a trace found open water (or nothing) at a stub sample."""
    return z is None or z <= WATER_Z + 60.0


def rects_overlap(a, b):
    return a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]


def site_box(plan):
    """World axis-aligned box round the whole stub (lx -100..PAD_LX1+400, ly +-750)."""
    corners = [rel(plan["x"], plan["y"], plan["yaw"], lx, ly)
               for lx in (-100.0, PAD_LX1 + 400.0) for ly in (-750.0, 750.0)]
    return (min(c[0] for c in corners), max(c[0] for c in corners),
            min(c[1] for c in corners), max(c[1] for c in corners))


def evaluate(clear, cand):
    """Full site test for one candidate. Returns a plan dict, or None (the skip reason is logged)."""
    rx, ry, yaw, name = cand
    # Shore trace landward of the root: the cap walk matches the promenade, never a guess.
    # The stub itself starts ROOT_OFF off the wall, so these traces stay on the deck, never in air.
    bx, by = rel(rx, ry, yaw, -ROOT_OFF - 400.0, 0.0)
    zs = []
    for (ox, oy) in ((0.0, 0.0), (0.0, 300.0), (0.0, -300.0), (-250.0, 0.0)):
        sx, sy = rel(bx, by, yaw, ox, oy)
        z = clear.ground(sx, sy, DECK_BAND[1] + 1200.0)
        if not dry(z):
            log(f"skip {name} at ({rx:.0f}, {ry:.0f}): shore trace at ({sx:.0f}, {sy:.0f}) "
                f"is {('none' if z is None else f'{z:.0f}')}, not flat promenade; no deck to match")
            return None
        zs.append(z)
    if max(zs) - min(zs) > DECK_FLAT:
        log(f"skip {name} at ({rx:.0f}, {ry:.0f}): shore ground range {max(zs) - min(zs):.0f} cm, not one flat deck")
        return None
    deck = sum(zs) / len(zs)
    # Stub corridor: open water at every sample past the root, or the stub would sit on land.
    for lx in (600.0, 1400.0, 2200.0, 3000.0, 3600.0):
        for ly in (0.0, 420.0, -420.0):
            sx, sy = rel(rx, ry, yaw, lx, ly)
            z = clear.ground(sx, sy, deck + 1200.0)
            if not water(z):
                log(f"skip {name} at ({rx:.0f}, {ry:.0f}): lx {lx:.0f} ly {ly:.0f} traces "
                    f"{('none' if z is None else f'{z:.0f}')}, not open water")
                return None
    # Neighbour math first: keep-out, road bridge, port box, then every exclusion rect.
    x0, x1, y0, y1 = site_box({"x": rx, "y": ry, "yaw": yaw})
    plan_rect = (x0, x1, y0, y1)
    for (cx, cy) in [(rx, ry),
                     (x0, y0), (x0, y1), (x1, y0), (x1, y1),
                     ((x0 + x1) / 2.0, (y0 + y1) / 2.0)]:
        if RWK.rw_keepout(cx, cy):
            log(f"skip {name} at ({rx:.0f}, {ry:.0f}): inside the River Walk keep-out")
            return None
    if rects_overlap(plan_rect, (ROAD_BRIDGE[0], ROAD_BRIDGE[1], ROAD_BRIDGE[2], ROAD_BRIDGE[3])):
        log(f"skip {name} at ({rx:.0f}, {ry:.0f}): inside the road-bridge box")
        return None
    if rects_overlap(plan_rect, (PORT_BOX[0], PORT_BOX[1], PORT_BOX[2], PORT_BOX[3])):
        log(f"skip {name} at ({rx:.0f}, {ry:.0f}): inside the port search box")
        return None
    for (label, ex0, ex1, ey0, ey1) in EXCL_RECTS:
        if rects_overlap(plan_rect, (ex0, ex1, ey0, ey1)):
            log(f"skip {name} at ({rx:.0f}, {ry:.0f}): touches the {label} exclusion")
            return None
    return {"x": rx, "y": ry, "yaw": yaw, "name": name, "deck": deck,
            "zlo": WATER_Z - FOUND_BELOW}


# ------------------------------------------------------------------ small builders
def stub_rail(f, tag, lx0, lx1, ly, ztop):
    """Stub walk rail: dark posts every 3 m with two horizontal rails."""
    lx = lx0
    while lx <= lx1 + 1.0:
        f.box(f"{tag}_post", "blackmetal", lx, ly, ztop, ztop + 105.0, 9.0, 9.0)
        lx += 300.0
    f.box(f"{tag}_rail_t", "blackmetal", (lx0 + lx1) / 2.0, ly, ztop + 97.0, ztop + 105.0, lx1 - lx0, 7.0)
    f.box(f"{tag}_rail_m", "blackmetal", (lx0 + lx1) / 2.0, ly, ztop + 55.0, ztop + 61.0, lx1 - lx0, 5.0)


def canopy(f, tag, cx, cy, w, d, ztop):
    """Four dark posts, perimeter beams and open slats over a w x d area; warm strip under
    the seaward (+lx) beam, which runs along the kiosk counter."""
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box(f"{tag}_post", "blackmetal", cx + sx * w / 2.0, cy + sy * d / 2.0,
                  ztop, ztop + 280.0, 14.0, 14.0)
    f.box(f"{tag}_beam_f", "blackmetal", cx + w / 2.0, cy, ztop + 280.0, ztop + 296.0, 12.0, d + 20.0)
    f.box(f"{tag}_beam_b", "blackmetal", cx - w / 2.0, cy, ztop + 280.0, ztop + 296.0, 12.0, d + 20.0)
    f.box(f"{tag}_beam_l", "blackmetal", cx, cy + d / 2.0, ztop + 280.0, ztop + 296.0, w - 12.0, 12.0)
    f.box(f"{tag}_beam_r", "blackmetal", cx, cy - d / 2.0, ztop + 280.0, ztop + 296.0, w - 12.0, 12.0)
    x = cx - w / 2.0
    while x <= cx + w / 2.0:
        f.box(f"{tag}_slat", "darkmetal", x + 4.5, cy, ztop + 296.0, ztop + 304.0, 9.0, d + 20.0)
        x += 42.0
    f.box(f"{tag}_strip", "bulb", cx + w / 2.0, cy, ztop + 273.0, ztop + 280.0, 6.0, d - 40.0)


def bench(f, tag, lx, ly, ztop, yaw=0.0):
    """A plank-and-steel bench facing local +x turned yaw: three seat slats, two back
    slats on posts, four steel legs. Seat and back slats use different batch keys."""
    g = f.sub(lx, ly, yaw)
    for sx in (-80.0, 80.0):
        for sy in (-18.0, 18.0):
            g.box(f"{tag}_leg", "blackmetal", sx, sy, ztop, ztop + 45.0, 6.0, 6.0)
    for dx in (-18.0, 0.0, 18.0):
        g.box(f"{tag}_seat_slat", "deck", dx, 0.0, ztop + 45.0, ztop + 51.0, 15.0, 180.0)
    for sz in (68.0, 90.0):
        # Back slats recline: positive pitch tips the top toward -lx (the rear posts).
        g.box(f"{tag}_back_slat", "deck", -30.0, 0.0, ztop + sz - 6.0, ztop + sz + 6.0, 12.0, 180.0, pitch=10.0)
    for sy in (-80.0, 80.0):
        g.box(f"{tag}_backpost", "blackmetal", -32.0, sy, ztop + 45.0, ztop + 96.0, 6.0, 6.0)
    bump("benches")


def telescope(f, tag, lx, ly, ztop):
    """A coin telescope: foot, post, mount head, brass tube pitched up toward the harbor (+lx)."""
    f.cyl(f"{tag}_foot", "blackmetal", lx, ly, ztop, ztop + 8.0, 24.0)
    f.cyl(f"{tag}_post", "blackmetal", lx, ly, ztop + 8.0, ztop + 142.0, 4.0)
    f.box(f"{tag}_head", "blackmetal", lx, ly, ztop + 142.0, ztop + 154.0, 14.0, 14.0)
    # Negative pitch raises the seaward (+lx) end of the tube toward the horizon.
    f.rod(f"{tag}_tube", "brass", lx, ly, ztop + 150.0, 70.0, 9.0, pitch=-14.0)
    s14, c14 = math.sin(math.radians(14.0)), math.cos(math.radians(14.0))
    f.rod(f"{tag}_eye", "blackmetal", lx - 40.0 * c14, ly, ztop + 150.0 - 40.0 * s14, 12.0, 3.5, pitch=-14.0)
    f.rod(f"{tag}_rim", "blackmetal", lx + 37.0 * c14, ly, ztop + 150.0 + 37.0 * s14, 5.0, 10.5, pitch=-14.0)
    bump("telescopes")


def planter_shrub(f, tag, lx, ly, ztop, big=False):
    """A stone planter with soil and one real SM_ext_shrub."""
    r = 85.0 if big else 58.0
    f.cyl(f"{tag}_pot", "planter", lx, ly, ztop, ztop + 55.0, r)
    f.cyl(f"{tag}_soil", "soil", lx, ly, ztop + 50.0, ztop + 56.0, r - 8.0)
    f.shrub(f"{tag}_shrub", lx, ly, ztop + 52.0, 1.02 if big else 0.78)


def palm_planter(f, tag, lx, ly, ztop):
    f.cyl(f"{tag}_pot", "planter", lx, ly, ztop, ztop + 62.0, 95.0)
    f.cyl(f"{tag}_soil", "soil", lx, ly, ztop + 57.0, ztop + 63.0, 87.0)
    f.palm(tag + "_palm", lx, ly, ztop + 58.0, 0.9, yaw=float((int(lx * 3) + int(ly * 7)) % 360))


def festoon(f, tag, corners, ztop):
    """Dark poles at corners with sagging lit wires between consecutive pairs (a closed loop)."""
    for (lx, ly) in corners:
        f.cyl(f"{tag}_pole", "blackmetal", lx, ly, ztop, ztop + 300.0, 4.5)
        f.ell(f"{tag}_cap", "bulb", lx, ly, ztop + 304.0, 6.0, 6.0, 6.0)
    for k in range(len(corners)):
        p0, p1 = corners[k], corners[(k + 1) % len(corners)]
        span = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        n = max(4, int(span / 90.0))
        prev = None
        for i in range(n + 1):
            t = i / float(n)
            sag = 60.0 * 4.0 * t * (1.0 - t)
            p = (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t, ztop + 300.0 - sag)
            if prev is not None:
                mx, my, mz = (prev[0] + p[0]) / 2.0, (prev[1] + p[1]) / 2.0, (prev[2] + p[2]) / 2.0
                ln = math.hypot(p[0] - prev[0], p[1] - prev[1])
                ang = math.degrees(math.atan2(p[1] - prev[1], p[0] - prev[0]))
                f.box(f"{tag}_wire", "blackmetal", mx, my, mz - 1.5, mz + 1.5, ln + 4.0, 2.0, yaw=ang)
            if 0 < i < n and i % 2 == 0:
                # A globe bulb hanging on the wire: centre 8 cm under it, top meets the wire.
                f.ell(f"{tag}_bulb", "bulb", p[0], p[1], p[2] - 8.0, 4.0, 4.0, 6.0)
            prev = p


# ------------------------------------------------------------------ the breakwater stub
def build_stub(f, tag, plan, deck, idx):
    """Rock stub lx 0..STUB_L: concrete core, cap walk, riprap, rails, bollards, cleats, ladder."""
    zlo = plan["zlo"]
    f.box(f"{tag}_core", "concrete", STUB_L / 2.0, 0.0, zlo, deck - 20.0, STUB_L, STUB_HALF * 2.0)
    # Cap walk butts the dark border strips edge to edge (no coplanar overlap, no flicker).
    f.box(f"{tag}_cap", "concrete", STUB_L / 2.0, 0.0, deck - 20.0, deck, STUB_L, STUB_HALF * 2.0 + 8.0)
    bw = 26.0
    f.box(f"{tag}_bord_n", "darkstone", STUB_L / 2.0, STUB_HALF + 17.0, deck - 20.0, deck, STUB_L, bw)
    f.box(f"{tag}_bord_s", "darkstone", STUB_L / 2.0, -STUB_HALF - 17.0, deck - 20.0, deck, STUB_L, bw)
    # Riprap: real stones along both faces, seated low at the waterline so their tops
    # stay under the walk.
    i = 0
    lx = 150.0
    while lx <= STUB_L - 100.0:
        for s, ly in ((1.0, STUB_HALF + 170.0), (-1.0, -STUB_HALF - 170.0)):
            jitter = float((i * 37 + idx * 5) % 13 - 6)
            ss = 1.0 + 0.12 * float((i * 29) % 5 - 2)
            pitch = float((i * 41 + (7 if s > 0 else 0)) % 21 - 10)
            roll = float((i * 53 + (11 if s > 0 else 0)) % 21 - 10)
            f.rock(f"{tag}_rock", STONES[i % 6], lx, ly + s * jitter * 4.0, WATER_Z - 40.0,
                   1.6 * ss, 1.3 * ss, 1.3 * ss, yaw=jitter, pitch=pitch, roll=roll)
            i += 1
        lx += 420.0
    bump("rocks", i)
    # Walk rails both edges and bollard lights.
    stub_rail(f, tag + "_rn", 100.0, STUB_L - 100.0, STUB_HALF - 30.0, deck)
    stub_rail(f, tag + "_rs", 100.0, STUB_L - 100.0, -STUB_HALF + 30.0, deck)
    lx = 600.0
    while lx <= STUB_L - 200.0:
        for s in (1.0, -1.0):
            f.cyl(f"{tag}_bol", "blackmetal", lx, s * (STUB_HALF - 130.0), deck, deck + 75.0, 5.0)
            f.box(f"{tag}_bolcap", "bulb", lx, s * (STUB_HALF - 130.0), deck + 75.0, deck + 84.0, 16.0, 16.0)
        lx += 900.0
    # Boat cleats near the root and a ladder on the root end face (boats tie up; users climb up).
    for lx in (500.0, 900.0):
        f.box(f"{tag}_cleat", "steel", lx, -STUB_HALF + 10.0, deck, deck + 22.0, 46.0, 14.0)
        f.box(f"{tag}_cleatbar", "steel", lx, -STUB_HALF + 10.0, deck + 22.0, deck + 30.0, 30.0, 8.0)
    for s in (-30.0, 30.0):
        f.box(f"{tag}_ladrail", "steel", -6.0, s, WATER_Z + 60.0, deck + 110.0, 6.0, 6.0)
    rung = WATER_Z + 120.0
    while rung <= deck - 30.0:
        f.box(f"{tag}_ladrung", "steel", -6.0, 0.0, rung - 3.0, rung + 3.0, 6.0, 66.0)
        rung += 90.0


def build_pad(f, tag, plan, deck, idx):
    """Widened pad lx PAD_LX0..PAD_LX1: block, cap, riprap ring, rails on three sides."""
    zlo = plan["zlo"]
    mid = (PAD_LX0 + PAD_LX1) / 2.0
    ln = PAD_LX1 - PAD_LX0
    f.box(f"{tag}_core", "concrete", mid, 0.0, zlo, deck - 20.0, ln, PAD_HALF * 2.0)
    f.box(f"{tag}_cap", "concrete", mid, 0.0, deck - 20.0, deck, ln, PAD_HALF * 2.0 + 8.0)
    # Riprap ring on the north, south and seaward faces, seated low at the waterline.
    i = 0
    lx = PAD_LX0 + 150.0
    while lx <= PAD_LX1 - 100.0:
        for s, ly in ((1.0, PAD_HALF + 170.0), (-1.0, -PAD_HALF - 170.0)):
            jitter = float((i * 37 + idx * 7) % 13 - 6)
            ss = 1.0 + 0.12 * float((i * 29 + 1) % 5 - 2)
            f.rock(f"{tag}_padrock", STONES[(i + 2) % 6], lx, ly + s * jitter * 4.0, WATER_Z - 40.0,
                   1.6 * ss, 1.3 * ss, 1.3 * ss, yaw=jitter,
                   pitch=float((i * 41) % 21 - 10), roll=float((i * 53) % 21 - 10))
            i += 1
        lx += 420.0
    ly = -PAD_HALF + 100.0
    while ly <= PAD_HALF - 100.0:
        ss = 1.0 + 0.12 * float((i * 29 + 3) % 5 - 2)
        f.rock(f"{tag}_padrock", STONES[(i + 4) % 6], PAD_LX1 + 170.0, ly, WATER_Z - 40.0,
               1.6 * ss, 1.3 * ss, 1.3 * ss, yaw=float((i * 37) % 13 - 6),
               pitch=float((i * 41) % 21 - 10), roll=float((i * 53) % 21 - 10))
        i += 1
        ly += 420.0
    bump("rocks", i)
    # Rails on the north, south and seaward edges (the landward edge joins the stub walk).
    stub_rail(f, tag + "_pn", PAD_LX0, PAD_LX1 - 60.0, PAD_HALF - 30.0, deck)
    stub_rail(f, tag + "_ps", PAD_LX0, PAD_LX1 - 60.0, -PAD_HALF + 30.0, deck)
    # East edge rail: posts stepped along the edge, rails running along it.
    ly = -PAD_HALF + 90.0
    while ly <= PAD_HALF - 90.0 + 1.0:
        f.box(f"{tag}_pe_post", "blackmetal", PAD_LX1 - 30.0, ly, deck, deck + 105.0, 9.0, 9.0)
        ly += 300.0
    elen = (PAD_HALF - 90.0) * 2.0
    f.box(f"{tag}_pe_rail_t", "blackmetal", PAD_LX1 - 30.0, 0.0, deck + 97.0, deck + 105.0, 7.0, elen)
    f.box(f"{tag}_pe_rail_m", "blackmetal", PAD_LX1 - 30.0, 0.0, deck + 55.0, deck + 61.0, 5.0, elen)


def build_deck(f, tag, deck):
    """The raised view deck: posts, plank platform, stair, railing, telescopes, benches,
    shade sail and festoon. Returns the walk surface height."""
    walk = deck + DECK_UP
    mid = (DECK_LX0 + DECK_LX1) / 2.0
    ln = DECK_LX1 - DECK_LX0
    wd = DECK_HALF * 2.0
    # Six steel posts from the pad cap to the platform joists.
    for lx in (DECK_LX0 + 120.0, mid, DECK_LX1 - 120.0):
        for ly in (-DECK_HALF + 80.0, DECK_HALF - 80.0):
            f.box(f"{tag}_post", "steel", lx, ly, deck, walk - 30.0, 24.0, 24.0)
            f.box(f"{tag}_shoe", "blackmetal", lx, ly, deck, deck + 12.0, 34.0, 34.0)
    # Joists sit on the posts, plank field (10 cm planks with 2 cm joints) on the joists;
    # the dark fascia's top sits 4 cm under the plank tops (no coplanar faces, no flicker).
    for ly in (-DECK_HALF + 80.0, 0.0, DECK_HALF - 80.0):
        f.box(f"{tag}_joist", "darkmetal", mid, ly, walk - 30.0, walk - 10.0, ln, 12.0)
    n = 10
    for i in range(n):
        ly = -DECK_HALF + (i + 0.5) * (wd / n)
        f.box(f"{tag}_plank", "deck", mid, ly, walk - 10.0, walk, ln - 8.0, wd / n - 2.0)
    f.box(f"{tag}_fas_n", "darkmetal", mid, DECK_HALF - 4.0, walk - 50.0, walk - 4.0, ln, 8.0)
    f.box(f"{tag}_fas_s", "darkmetal", mid, -DECK_HALF + 4.0, walk - 50.0, walk - 4.0, ln, 8.0)
    f.box(f"{tag}_fas_e", "darkmetal", DECK_LX1 - 4.0, 0.0, walk - 50.0, walk - 4.0, 8.0, wd)
    f.box(f"{tag}_fas_w", "darkmetal", DECK_LX0 + 4.0, 0.0, walk - 50.0, walk - 4.0, 8.0, wd)
    # Stair down the landward edge to the pad: six treads, stringers, handrails.
    # The handrail runs parallel to the slope (rise DECK_UP over run 192): negative
    # pitch tips the top of the rail toward +lx (the deck side), matching the slope.
    rise, run, nstep, sw = DECK_UP / 6.0, 32.0, 6, 220.0
    for i in range(nstep):
        top = walk - (i + 1) * rise
        f.box(f"{tag}_tread", "deck", DECK_LX0 - (i + 0.5) * run, 0.0, top - 8.0, top, run - 2.0, sw)
    slope = math.degrees(math.atan2(DECK_UP, nstep * run))
    hlen = math.hypot(DECK_UP, nstep * run)
    for s in (1.0, -1.0):
        f.box(f"{tag}_stringer", "darkmetal", DECK_LX0 - nstep * run / 2.0, s * (sw / 2.0 - 4.0),
              deck - 20.0, walk - 60.0, hlen, 8.0, pitch=-slope)
        f.box(f"{tag}_hrail", "steel", DECK_LX0 - nstep * run / 2.0, s * (sw / 2.0 - 4.0),
              (deck + walk) / 2.0 + 90.0, (deck + walk) / 2.0 + 98.0, hlen, 6.0, pitch=-slope)
        for i in (0, nstep - 1):
            f.box(f"{tag}_hpost", "steel", DECK_LX0 - i * run, s * (sw / 2.0 - 4.0),
                  walk - (i + 1) * rise, walk - (i + 1) * rise + 98.0, 7.0, 7.0)
    # Railing all round the platform (gap only at the stair head, ly -115..115 west).
    # Posts at the west corners, flanking the stair gap, and along the east edge.
    for (plx, ply) in ((DECK_LX0 + 30.0, DECK_HALF - 30.0), (DECK_LX0 + 30.0, -(DECK_HALF - 30.0)),
                       (DECK_LX0 + 30.0, 115.0), (DECK_LX0 + 30.0, -115.0),
                       (DECK_LX1 - 30.0, DECK_HALF - 30.0), (DECK_LX1 - 30.0, -(DECK_HALF - 30.0)),
                       (DECK_LX1 - 30.0, 0.0)):
        f.box(f"{tag}_dpost_e", "steel", plx, ply, walk, walk + 105.0, 8.0, 8.0)
    px = DECK_LX0 + 60.0
    while px <= DECK_LX1 - 30.0:
        f.box(f"{tag}_dpost_n", "steel", px, DECK_HALF - 30.0, walk, walk + 105.0, 8.0, 8.0)
        f.box(f"{tag}_dpost_s", "steel", px, -DECK_HALF + 30.0, walk, walk + 105.0, 8.0, 8.0)
        px += 280.0
    for _s, ly in ((1.0, DECK_HALF - 30.0), (-1.0, -DECK_HALF + 30.0)):
        f.box(f"{tag}_drailt", "steel", mid, ly, walk + 97.0, walk + 105.0, ln - 60.0, 7.0)
        f.box(f"{tag}_drailm", "steel", mid, ly, walk + 55.0, walk + 61.0, ln - 60.0, 5.0)
    f.box(f"{tag}_drailt_e", "steel", DECK_LX1 - 30.0, 0.0, walk + 97.0, walk + 105.0, 7.0, wd - 60.0)
    f.box(f"{tag}_drailm_e", "steel", DECK_LX1 - 30.0, 0.0, walk + 55.0, walk + 61.0, 5.0, wd - 60.0)
    # A life ring hung on the seaward rail: white disc facing the water, navy straps.
    f.rod(f"{tag}_lifering", "white", DECK_LX1 - 30.0, 180.0, walk + 80.0, 8.0, 30.0, pitch=90.0)
    f.rod(f"{tag}_lifering_hole", "navy", DECK_LX1 - 30.0, 180.0, walk + 80.0, 10.0, 13.0, pitch=90.0)
    for (dy, dz) in ((0.0, 30.0), (0.0, -30.0), (30.0, 0.0), (-30.0, 0.0)):
        f.box(f"{tag}_lifering_strap", "navy", DECK_LX1 - 30.0, 180.0 + dy, walk + 80.0 + dz,
              walk + 82.0 + dz, 10.0, 10.0)
    bump("liferings")
    for s in (1.0, -1.0):
        # Landward rail in two runs, leaving the stair gap open.
        for (cy, cl) in ((DECK_HALF - 30.0 - (DECK_HALF - 145.0) / 2.0, DECK_HALF - 145.0),
                         (-DECK_HALF + 30.0 + (DECK_HALF - 145.0) / 2.0, DECK_HALF - 145.0)):
            f.box(f"{tag}_drailt_w", "steel", DECK_LX0 + 30.0, cy, walk + 97.0, walk + 105.0, 7.0, cl)
            f.box(f"{tag}_drailm_w", "steel", DECK_LX0 + 30.0, cy, walk + 55.0, walk + 61.0, 5.0, cl)
    # Two telescopes at the seaward corners, aimed at the harbor horizon.
    telescope(f, tag + "_scope_n", DECK_LX1 - 220.0, DECK_HALF - 160.0, walk)
    telescope(f, tag + "_scope_s", DECK_LX1 - 220.0, -DECK_HALF + 160.0, walk)
    # Three benches facing the water.
    for ly in (-280.0, 0.0, 280.0):
        bench(f, tag + "_bench", DECK_LX0 + 420.0, ly, walk)
    # Shade sail over the rear half: four poles and a sloped cream cloth.
    for lx in (DECK_LX0 + 200.0, DECK_LX0 + 700.0):
        for ly in (-DECK_HALF + 80.0, DECK_HALF - 80.0):
            f.cyl(f"{tag}_sailpole", "steel", lx, ly, walk, walk + 330.0, 5.0)
            f.box(f"{tag}_sailfoot", "blackmetal", lx, ly, walk, walk + 10.0, 20.0, 20.0)
    f.box(f"{tag}_sail", "cream", DECK_LX0 + 450.0, 0.0, walk + 300.0, walk + 308.0,
          560.0, 2.0 * (DECK_HALF - 80.0), pitch=5.0)
    # Festoon loop between the sail poles (inset so no pole shares a sail pole's spot).
    festoon(f, tag + "_fest", [(DECK_LX0 + 260.0, -DECK_HALF + 130.0), (DECK_LX0 + 260.0, DECK_HALF - 130.0),
                               (DECK_LX0 + 640.0, DECK_HALF - 130.0), (DECK_LX0 + 640.0, -DECK_HALF + 130.0)],
            walk)
    f.light(f"{tag}_deck_light", DECK_LX0 + 450.0, 0.0, walk + 260.0, 1500.0, 2400.0)
    return walk


def build_kiosk(f, tag, deck, name, idx):
    """The kiosk bar on the cap: canopy, counter with stools, back bar with lit bottle
    shelves. The counter sits on the cap centreline, clear of the walk rails."""
    cx, cy = 1050.0, 0.0
    canopy(f, tag + "_kpg", cx, cy, 500.0, 560.0, deck)
    f.box(f"{tag}_counter", "blackmetal", cx + 40.0, cy, deck, deck + 104.0, 90.0, 440.0)
    f.box(f"{tag}_ctop", "stonelight", cx + 40.0, cy, deck + 104.0, deck + 112.0, 104.0, 456.0)
    f.box(f"{tag}_cstrip", "bulb", cx + 83.0, cy, deck + 20.0, deck + 26.0, 6.0, 400.0)
    for ly in (-300.0, -100.0, 100.0, 300.0):
        f.cyl(f"{tag}_stool_seat", "cream", cx + 140.0, ly, deck + 72.0, deck + 80.0, 21.0)
        f.cyl(f"{tag}_stool_post", "blackmetal", cx + 140.0, ly, deck + 8.0, deck + 72.0, 3.5)
        f.cyl(f"{tag}_stool_foot", "blackmetal", cx + 140.0, ly, deck, deck + 8.0, 20.0)
    # Back bar: dark back panel on posts, two lit shelves with necked bottles.
    f.box(f"{tag}_bb_post_l", "blackmetal", cx - 226.0, cy + 170.0, deck, deck + 220.0, 12.0, 12.0)
    f.box(f"{tag}_bb_post_r", "blackmetal", cx - 226.0, cy - 170.0, deck, deck + 220.0, 12.0, 12.0)
    f.box(f"{tag}_bb_back", "darkstone", cx - 236.0, cy, deck, deck + 220.0, 8.0, 364.0)
    for z in (deck + 65.0, deck + 115.0):
        f.box(f"{tag}_bb_shelf", "stonelight", cx - 212.0, cy, z, z + 5.0, 40.0, 300.0)
        f.box(f"{tag}_bb_strip", "glow", cx - 220.0, cy, z - 3.0, z, 24.0, 300.0)
        for j in range(6):
            mk = ("bottle", "warm", "glass")[j % 3]
            ly = cy - 125.0 + j * 50.0
            f.cyl(f"{tag}_bottle", mk, cx - 212.0, ly, z + 5.0, z + 30.0, 5.0)
            f.cyl(f"{tag}_bneck", mk, cx - 212.0, ly, z + 30.0, z + 38.0, 1.8)
    f.box(f"{tag}_bb_glow", "glow", cx - 228.0, cy, deck + 208.0, deck + 214.0, 8.0, 364.0)
    f.light(f"{tag}_kiosk_light", cx, cy, deck + 250.0, 1800.0, 2600.0)
    # Blade sign on a post at the cap's edge: lit name facing the sea and the shore.
    f.box(f"{tag}_signpost", "blackmetal", 1560.0, -140.0, deck, deck + 250.0, 12.0, 12.0)
    f.box(f"{tag}_signblade", "darkstone", 1560.0, -140.0, deck + 120.0, deck + 230.0, 10.0, 300.0)
    f.text(f"{tag}_sign_sea_{idx}", name, 1566.0, -140.0, deck + 175.0, 40.0, (255, 214, 160))
    f.text(f"{tag}_sign_land_{idx}", name, 1554.0, -140.0, deck + 175.0, 40.0, (255, 214, 160), yaw=180.0)
    # Planting: palms flanking the pad entry, shrubs at the pad corners (all on the cap).
    palm_planter(f, tag + "_palm_n", PAD_LX0 + 120.0, PAD_HALF - 140.0, deck)
    palm_planter(f, tag + "_palm_s", PAD_LX0 + 120.0, -PAD_HALF + 140.0, deck)
    planter_shrub(f, tag + "_pf_n", PAD_LX1 - 140.0, PAD_HALF - 120.0, deck)
    planter_shrub(f, tag + "_pf_s", PAD_LX1 - 140.0, -PAD_HALF + 120.0, deck)
    # Two cap benches facing the water, clear of the stair foot.
    bench(f, tag + "_cap_a", 300.0, 190.0, deck)
    bench(f, tag + "_cap_b", 300.0, -190.0, deck)


def build_site(b, plan, idx):
    """Queue one whole breakwater stub with its raised deck and kiosk. Nothing is spawned
    until Batch.flush()."""
    f = Frame(b, plan["x"], plan["y"], plan["yaw"])
    deck = plan["deck"]
    tag = "bw_"
    build_stub(f, tag, plan, deck, idx)
    build_pad(f, tag, plan, deck, idx)
    build_deck(f, tag, deck)
    build_kiosk(f, tag, deck, plan["name"], idx)
    return deck


# ------------------------------------------------------------------ run
def main():
    load_materials()
    # The whole bay lies inside city_clear's bay-water plan rectangle, so allow_water=True
    # (the sunset-piers / over-water precedent). The dry-deck and open-water sampling in
    # evaluate() is the real water guard; real obstacles still block.
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)

    removed = 0
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
            removed += 1
    log(f"removed {removed} actors with prefix {P}")

    b = Batch()
    built = 0
    log(f"candidates: {len(CANDIDATES)} detached breakwater stubs (west shore x2, south shore x1)")
    for idx, cand in enumerate(CANDIDATES):
        if built >= MAX_BUILT:
            break
        plan = evaluate(clear, cand)
        if plan is None:
            continue
        # One axis-aligned box round the whole stub (cap, pad, raised deck, rocks), plus margin.
        x0, x1, y0, y1 = site_box(plan)
        z0 = plan["zlo"]
        z1 = plan["deck"] + DECK_UP + 460.0
        if not clear.is_clear(x0, x1, y0, y1, z0, z1, 50.0, what=f"harbor view deck {plan['name']}"):
            continue
        deck = build_site(b, plan, idx)
        clear.claim(x0, x1, y0, y1, z0, z1)
        built += 1
        log(f"built {plan['name']} harbor view deck at root ({plan['x']:.0f}, {plan['y']:.0f}) "
            f"facing {plan['yaw']:.0f} deg (deck {deck:.0f})")
    b.flush()
    log(f"done: {built} harbor view deck(s), {COUNT}")
    if not built:
        log("WARNING: no breakwater stub passed every check this run; nothing was built")


try:
    main()
except Exception:
    log("ERROR")
    log(traceback.format_exc())
with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w") as fh:
    fh.write("\n".join(LOG) + "\n")
print("PAR_HARBOR_VIEW_DECKS DONE")
