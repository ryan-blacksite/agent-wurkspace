"""par_underwater_dining: a glass-dome restaurant under the lagoon reached by a glass tunnel (job 1124).

SWARM.md job table, row 1124, word for word:
"| 1124 | `par_underwater_dining` | Underwater dining: a glass-dome restaurant under the lagoon
reached by a glass tunnel | `pudx_` | `City/Paradise/UnderwaterDining` |  | open |"

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia. Tons of places to
hang out like clubs, bars, pubs, lounges rooftop views (like Athens!). Dubai + Vegas + Miami +
bougie Chicago + Rodeo drive + Hawaii paradise ... all loaded with places to hang out and enjoy the
ambiance of that place while talking to others. This is a virtual world!"

What it builds (label prefix pudx_, folder City/Paradise/UnderwaterDining; engine shapes and
existing project materials only, no new assets): THE GLASS ABYSS, an underwater restaurant in open
bay water.
- A stepped stone island raised out of the bay on the traced seabed (rock waterline tier, stone
  tiers, a main slab), with a lagoon sunk into its top: sand floor, a blue water volume, a stone
  coping wall ring round it, rocks, coral, kelp, fish and bubble columns under the surface.
- In the middle of the lagoon, a faceted glass dome restaurant: a dark stone base ring on the
  sand, six stepped glass bands with steel ribs and ring beams, a steel waterline band and
  uplights on the outside, a glass cap and brass finial on top. The dome floor sits 4.2 m below
  the lagoon surface and the crown breaks the surface by about 5 m less than its height, so most
  of the glass is underwater and diners look out through it at the fish.
- Inside the dome: a central round bar with stools and lit bottles, eight round dining tables
  with chairs facing the glass, plates, glasses and candle lanterns, pendant lights from the
  crown, planters flanking the portal and a host stand.
- Reached by a glass tunnel: from a dry entry pavilion on a raised west deck (glass walls, flat
  roof, lit name sign, reception desk, palms in planters) a stepped glass tunnel with steel ribs
  slopes down through the lagoon water into the dome's west portal.
- A pier runs west from the deck on piles over the bay water, with rails and lamp posts, steps
  down to a floating boat landing, a moored tender and a pier-head sign.
Invented names only, no people, no real brands, no browns on furniture. Point lights cast no
shadows.

Where (runtime-checked, nothing guessed in advance): the first fully clear site from a list of
preferred centres in open bay water (WATER_A x >= 6500, y >= -9000; WATER_B x -2500..6500,
y >= 6500, per tower_city_bay.py), each tried with a spiral of offsets. A candidate needs open
water at its centre and island corners (seabed traced from just above the water ignoring
water-surface actors, the par_island_clubs.py / port_entry.py recipe; the bay ground plane is
only about 50 cm under the water surface, which is why the lagoon is a raised basin sunk into a
built island instead of a pit dug in the bay), no River Walk keep-out point (rw_keepout.py), no
overlap with the port search water, the far-shore slab or the par_lagoon_villas lagoon, no part
in the ship-channel wedge refuse radius, and a clear city_clear box over the whole island, pier,
landing and boat. A candidate that fails is logged and the next is tried; if none passes, the
script ends cleanly with nothing built. The Clearance is made with allow_water=True, as every
over-water bay job (29, 371, 372, 398) does.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with pudx_, and nothing
  else. It never moves, hides or deletes anything it did not make. Its "Removes" is nothing.
- Materials load (existing assets only, first choice first) before anything is destroyed, so a
  missing asset stops the run with the old build standing (RULES checklist item 8).
- Every footprint is checked with city_clear.Clearance before anything is placed and claimed
  after. Units are centimetres, z is up. Heights come from the traced seabed and the fixed bay
  water datum (WZ -3750, tower_city_bay.py), never from a guessed land height.
- Repeated parts are instanced (one InstancedStaticMeshComponent actor per part, mesh and
  material). No two new surfaces share a height over the same ground.

Run in the live editor (PC session only):
    py "Scripts/par_underwater_dining.py"
Log: par_underwater_dining.txt next to this script. Safe to re-run: it destroys every pudx_
actor first.
Model: Muse Ember 1.1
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

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "pudx_"
FOLDER = "City/Paradise/UnderwaterDining"

WZ = -3750.0                 # bay water surface (tower_city_bay.WZ)
SLAB_TOP = -3600.0           # island main slab top = lagoon basin base
SAND_TOP = -3592.0           # lagoon sand floor top (8 cm proud of the slab, never coplanar)
LAGOON_TOP = -3180.0         # lagoon water surface (4.2 m over the sand)
DECK_TOP = -3270.0           # raised west deck top (pavilion floor)
DOME_FLOOR = -3560.0         # dome interior floor top (32 cm over the sand)
SEA_FALLBACK = -4550.0       # city_ocean sea floor; only where a trace finds nothing

DOME_CX = 500.0              # dome / lagoon centre, local lx (island centre = local origin)
DOME_R = 950.0               # dome base radius
WATER_RX, WATER_RY = 2200.0, 1550.0        # lagoon water ellipse radii about (DOME_CX, 0)
SAND_RX, SAND_RY = 2350.0, 1680.0

# Claim box about the island centre (local): pier landing west to island tier east.
CLAIM_X0, CLAIM_X1, CLAIM_Y0, CLAIM_Y1 = -7700.0, 3500.0, -2400.0, 2400.0
CLAIM_TOP = -2550.0          # over the finial ball

# tower_city_bay.py water rectangles (the real water planes).
WATER_A = (6500.0, 400000.0, -9000.0, 400000.0)
WATER_B = (-2500.0, 6500.0, 6500.0, 400000.0)

# Other jobs' water: port search (par_island_clubs PORT_EXCL), far-shore east slab + apron,
# par_lagoon_villas lagoon.
HARD_RECTS = [
    (9000.0, 25000.0, 11000.0, 33000.0),
    (22900.0, 41100.0, -11100.0, 13100.0),
    (-1200.0, 5200.0, 10800.0, 17200.0),
]
# city_ocean.py channel refuse (par_overwater_dining SHIP_REFUSE_R / heading precedent).
SHIP_HEADING, SHIP_REFUSE_R, SHIP_REFUSE_HALF = 40.0, 36000.0, 22.0

PREFS = [(14500.0, 7500.0), (11500.0, -4500.0), (-600.0, 27500.0), (17500.0, -8000.0)]
OFFSETS = [(0.0, 0.0)]
for _r in (2500.0, 5000.0, 7500.0):
    for _sx, _sy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
        OFFSETS.append((_sx * _r, _sy * _r))

NAME = "THE GLASS ABYSS"

# Existing materials only, first choice first (the par_santorini_terraces_v2 / par_island_clubs /
# par_aquarium material sets, all checked under unreal/Content on main). A key with nothing
# loadable stops the run before anything is destroyed.
MATS = {
    "stone_white": ["/Game/Bay/MI_Bay_StoneWhite", "/Game/City/Plazas/M_PLZ_White"],
    "stone": ["/Game/City/Plazas/M_PLZ_Stone", "/Game/Bay/MI_Bay_StoneWhite"],
    "stonelight": ["/Game/City/Storefronts/M_SF_StoneLight", "/Game/City/Plazas/M_PLZ_White"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete"],
    "darkstone": ["/Game/City/RealBuildings/M_RB_DarkStone", "/Game/City/Plazas/M_PLZ_StoneDark"],
    "sand": ["/Game/Bay/M_Bay_Sand"],
    "rock": ["/Game/Bay/MI_Bay_Rock", "/Game/City/Plazas/M_PLZ_Stone"],
    "glass": ["/Game/City/Storefronts/M_SF_Glass", "/Game/City/Rooftops/M_Roof_Glass"],
    "teal": ["/Game/Bay/MI_Bay_GlassTeal", "/Game/City/Storefronts/M_SF_Glass"],
    "water": ["/Game/City/Plazas/M_PLZ_Water", "/Game/Bay/M_Bay_Water"],
    "blackmetal": ["/Game/City/Storefronts/M_SF_BlackMetal", "/Game/City/StreetLife/M_Lifex_Black"],
    "steel": ["/Game/City/StreetLife/M_Lifex_BrushedSteel"],
    "brass": ["/Game/City/Storefronts/M_SF_BrassGold", "/Game/City/StreetLife/M_Lifex_BrushedSteel"],
    "cream": ["/Game/City/StreetLife/M_Lifex_UmbCream"],
    "navy": ["/Game/City/StreetLife/M_Lifex_UmbNavy", "/Game/City/Storefronts/M_SF_PlasterNavy"],
    "leaf": ["/Game/City/StreetLife/M_Lifex_Leaf"],
    "soil": ["/Game/City/StreetLife/M_Lifex_Soil", "/Game/City/Plazas/M_PLZ_Soil"],
    "planter": ["/Game/City/StreetLife/M_Lifex_PlanterStone"],
    "bulb": ["/Game/City/StreetLife/M_Lifex_BulbWarm"],
    "glowwarm": ["/Game/City/Signage/M_SGN_GlowWarm", "/Game/City/StreetLife/M_Lifex_BulbWarm"],
    "glowcool": ["/Game/City/Signage/M_SGN_GlowCool", "/Game/City/StreetLife/M_Lifex_LampGlow"],
    "sign": ["/Game/City/RealBuildings/M_RBT_PavilionGlow", "/Game/City/Signage/M_SGN_GlowWhite"],
    "white": ["/Game/City/RealBuildings/M_RBT_Render", "/Game/City/Plazas/M_PLZ_White"],
    "warm": ["/Game/City/Shops/M_SHOP_WarmGlass", "/Game/City/Signage/M_SGN_GlowWarm"],
    "fish_b": ["/Game/Bay/M_Bay_car_b", "/Game/City/Storefronts/M_SF_PlasterNavy"],
    "fish_r": ["/Game/Bay/M_Bay_car_r", "/Game/City/StreetLife/M_Lifex_FlowerRed"],
    "fish_s": ["/Game/Bay/M_Bay_car_s", "/Game/City/StreetLife/M_Lifex_Leaf"],
    "fish_y": ["/Game/Bay/M_Bay_car_y", "/Game/City/StreetLife/M_Lifex_BulbWarm"],
}
PALM = "/Game/Exterior/Props/SM_ext_palm"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

M = {}
LOG = []
COUNT = {}
SEQ = {"text": 0, "light": 0}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

WORLD = None
WATER_IGNORE = []
CLEAR = None
SEABED = {}


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only, first choice first. A key with nothing loadable stops the run
    before anything is destroyed (RULES checklist item 8)."""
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
    for path in (PALM, TEXT_MAT):
        if not eal.does_asset_exist(path):
            raise RuntimeError(f"required asset missing: {path}")
    log(f"materials: {len(M)} existing assets loaded, none created; palm and text material present")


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
        raise RuntimeError(f"mesh for {label} did not load: {mesh}")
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
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("glass", "teal", "water", "bulb", "glowwarm", "glowcool", "sign", "warm")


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

    def cone(self, label, mk, x, y, z, length, r):
        """A cone centred on x, y, z, point up (coral)."""
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, z, 0.0, 0.0, 0.0, r / 50.0, r / 50.0, length / 100.0))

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
            shadow = not any(w in (mk or "") for w in NO_SHADOW) and "glass" not in label and "water" not in label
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
    c.set_editor_property("text_render_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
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
    a.set_actor_label(P + f"{label}_{SEQ['text']}")
    SEQ["text"] += 1
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small point light, no shadows (Map Check: no shadows a light doesn't need)."""
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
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
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward, ly left, z absolute. Parts take z0..z1 (or a centre z)."""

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

    def cone(self, label, mk, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, (z0 + z1) / 2.0, z1 - z0, r)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, zc, rx, ry, rz, self.yaw + yaw)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, zc, intensity, radius, rgb)

    def palm(self, label, lx, ly, z, s=0.9):
        x, y = self.world(lx, ly)
        self.b._put(label, PALM, None, xform(x, y, z, self.yaw, 0.0, 0.0, s, s, s))
        bump("palms")

    def sub(self, lx, ly, yaw=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.yaw + yaw)


# ------------------------------------------------------------------ ground truth (seabed)
def _trace_floor(x, y):
    r = unreal.SystemLibrary.line_trace_single(
        WORLD, unreal.Vector(x, y, -3000.0), unreal.Vector(x, y, -20000.0),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, WATER_IGNORE,
        unreal.DrawDebugTrace.NONE, True)
    h = CC.hit_of(r)
    if h is None:
        return None
    t = h.to_tuple()
    if not t[0]:
        return None
    return t[5].z


def raw_seabed(x, y):
    """Traced floor height with the water ignored, or None on no hit (no fallback)."""
    key = (int(round(x / 100.0)), int(round(y / 100.0)))
    if key not in SEABED:
        SEABED[key] = _trace_floor(x, y)
    return SEABED[key]


def seabed_at(x, y):
    """Sea bed height under x, y (par_island_clubs recipe); SEA_FALLBACK where nothing traces."""
    z = raw_seabed(x, y)
    if z is None or z > WZ - 50.0:
        bump("seabed_fallback")
        return SEA_FALLBACK
    return z


def keepout(x, y):
    """True when x, y is inside the River Walk keep-out (never build there)."""
    if RWK is None:
        return False
    try:
        return bool(RWK.rw_keepout(x, y))
    except Exception:  # noqa: BLE001
        return False


# ------------------------------------------------------------------ siting
def _in_water_rects(x, y):
    for (x0, x1, y0, y1) in (WATER_A, WATER_B):
        if x0 <= x <= x1 and y0 <= y <= y1:
            return True
    return False


def _rects_overlap(a, b):
    return a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]


def check_candidate(cx, cy):
    """(True, seabed_min, why) when the whole restaurant fits at island centre (cx, cy)."""
    claim = (cx + CLAIM_X0, cx + CLAIM_X1, cy + CLAIM_Y0, cy + CLAIM_Y1)
    # island corners must sit in real bay water (not over a shore slab or the far shore)
    for lx, ly in ((-2800.0, -1900.0), (2800.0, -1900.0), (-2800.0, 1900.0), (2800.0, 1900.0), (0.0, 0.0)):
        if not _in_water_rects(cx + lx, cy + ly):
            return False, None, f"island corner ({lx:.0f}, {ly:.0f}) is not in bay water"
        if keepout(cx + lx, cy + ly):
            return False, None, f"keep-out at local ({lx:.0f}, {ly:.0f})"
        zb = raw_seabed(cx + lx, cy + ly)
        if zb is not None and zb > WZ - 50.0:
            return False, None, f"not open water at local ({lx:.0f}, {ly:.0f}) (traced {zb:.0f})"
    for r in HARD_RECTS:
        if _rects_overlap(claim, r):
            return False, None, f"overlaps another job's water {r}"
    rr = math.hypot(cx, cy)
    if rr > SHIP_REFUSE_R:
        ang = math.degrees(math.atan2(cy, cx)) % 360.0
        diff = min(abs(ang - SHIP_HEADING), 360.0 - abs(ang - SHIP_HEADING))
        if diff < SHIP_REFUSE_HALF:
            return False, None, "inside the ship-channel wedge"
    zb_min = min(z for z in (raw_seabed(cx + CLAIM_X0 + 500.0, cy + CLAIM_Y0 + 500.0),
                             raw_seabed(cx + CLAIM_X1 - 500.0, cy + CLAIM_Y1 - 500.0),
                             raw_seabed(cx, cy)) if z is not None) if any(
        raw_seabed(cx + dx, cy + dy) is not None
        for dx, dy in ((CLAIM_X0 + 500.0, CLAIM_Y0 + 500.0), (CLAIM_X1 - 500.0, CLAIM_Y1 - 500.0), (0.0, 0.0))) else SEA_FALLBACK
    why = CLEAR.blocked_by(claim[0], claim[1], claim[2], claim[3], zb_min - 250.0, CLAIM_TOP, margin=50.0)
    if why is not None:
        return False, None, f"blocked by {why}"
    return True, zb_min, "open water, clear"


def find_site():
    for (px, py) in PREFS:
        for (ox, oy) in OFFSETS:
            cx, cy = px + ox, py + oy
            ok, zb, why = check_candidate(cx, cy)
            if ok:
                log(f"site: clear at island centre ({cx:.0f}, {cy:.0f}) (preferred {px:.0f}, {py:.0f} "
                    f"offset {ox:.0f}, {oy:.0f}); seabed {zb:.0f}; {why}")
                return cx, cy, zb
            log(f"  skip candidate ({cx:.0f}, {cy:.0f}): {why}")
    return None


# ------------------------------------------------------------------ small parts
def planter_palm(f, lx, ly, z0):
    """A stone planter cylinder with soil and a real palm mesh (pivot at the soil)."""
    f.cyl("pln_pot", "planter", lx, ly, z0, z0 + 55.0, 95.0)
    f.cyl("pln_soil", "soil", lx, ly, z0 + 48.0, z0 + 57.0, 82.0)
    f.palm("pln_palm", lx, ly, z0 + 55.0, 0.85)
    bump("planters")


def chair(f, lx, ly, yaw):
    """A dining chair facing local +x turned yaw (back on the -x side), on the dome floor."""
    g = f.sub(lx, ly, yaw)
    z0 = DOME_FLOOR
    g.box("chr_seat", "cream", 0.0, 0.0, z0 + 44.0, z0 + 50.0, 46.0, 46.0)
    g.box("chr_back", "cream", -21.0, 0.0, z0 + 50.0, z0 + 96.0, 6.0, 44.0)
    g.box("chr_backtop", "darkstone", -21.0, 0.0, z0 + 92.0, z0 + 98.0, 7.0, 46.0)
    for sx in (-18.0, 18.0):
        for sy in (-18.0, 18.0):
            g.box("chr_leg", "blackmetal", sx, sy, z0, z0 + 44.0, 4.0, 4.0)
    bump("chairs")


def dining_table(f, lx, ly, ang):
    """A round table with two chairs flanking it, all facing outward at angle ang (deg)."""
    z0 = DOME_FLOOR
    f.cyl("tab_top", "stonelight", lx, ly, z0 + 72.0, z0 + 78.0, 54.0)
    f.cyl("tab_stem", "blackmetal", lx, ly, z0 + 4.0, z0 + 72.0, 5.0)
    f.cyl("tab_foot", "blackmetal", lx, ly, z0, z0 + 4.0, 30.0)
    # candle lantern and two place settings on the top
    f.cyl("tab_candle", "glowwarm", lx, ly, z0 + 78.0, z0 + 92.0, 5.0)
    a = math.radians(ang)
    tx, ty = -math.sin(a), math.cos(a)      # tangent unit
    for s in (-1.0, 1.0):
        px, py = lx + s * 30.0 * math.cos(a), ly + s * 30.0 * math.sin(a)
        f.cyl("tab_plate", "white", px, py, z0 + 78.0, z0 + 79.6, 10.0)
        gx, gy = lx + s * 18.0 * math.cos(a) + 14.0 * tx, ly + s * 18.0 * math.sin(a) + 14.0 * ty
        f.cyl("tab_glass", "teal", gx, gy, z0 + 78.0, z0 + 88.0, 3.2)
        chair(f, lx + s * 64.0 * tx, ly + s * 64.0 * ty, ang)
    bump("dining tables")


def bar_stool(f, lx, ly):
    z0 = DOME_FLOOR
    f.cyl("stl_foot", "blackmetal", lx, ly, z0, z0 + 4.0, 19.0)
    f.cyl("stl_stem", "steel", lx, ly, z0, z0 + 72.0, 3.2)
    f.cyl("stl_seat", "navy", lx, ly, z0 + 72.0, z0 + 80.0, 22.0)
    f.cyl("stl_cush", "cream", lx, ly, z0 + 80.0, z0 + 86.0, 20.0)
    bump("bar stools")


def lamp_post(b, x, y, z0):
    """A pier lamp: dark pole, warm globe, cap. Stands on the deck at z0."""
    b.cyl("lamp_pole", "blackmetal", x, y, (z0 + z0 + 290.0) / 2.0, 290.0, 3.5)
    b.ell("lamp_globe", "bulb", x, y, z0 + 302.0, 11.0, 11.0, 13.0)
    b.cyl("lamp_cap", "blackmetal", x, y, (z0 + 314.0 + z0 + 320.0) / 2.0, 6.0, 12.0)
    bump("pier lamps")


# ------------------------------------------------------------------ the island and lagoon
def build_island(f, seabed):
    """Stepped stone island: rock waterline tier, stone tier, main slab (top = basin base)."""
    f.cyl("isl_tier0", "rock", 0.0, 0.0, seabed - 120.0, WZ + 70.0, 3350.0, ry=2250.0)
    f.cyl("isl_tier1", "stone", 0.0, 0.0, WZ + 30.0, SLAB_TOP - 20.0, 3200.0, ry=2120.0)
    f.cyl("isl_slab", "stone", 0.0, 0.0, SLAB_TOP - 60.0, SLAB_TOP, 3100.0, ry=2050.0)
    # raised west deck block the pavilion stands on (east face is the basin wall by the tunnel)
    f.box("isl_deck", "stone", -2425.0, 0.0, SLAB_TOP, DECK_TOP, 1450.0, 2360.0)
    f.box("isl_deckcap", "stonelight", -2425.0, 0.0, DECK_TOP, DECK_TOP + 6.0, 1470.0, 2380.0)
    bump("island tiers")
    # rocks half-submerged round the waterline tier (seeded scatter on the tier ellipse)
    rng = random.Random(1124)
    for _ in range(14):
        a = math.radians(rng.uniform(0.0, 360.0))
        rx = rng.uniform(3250.0, 3450.0)
        x, y = rx * math.cos(a), rx * 0.67 * math.sin(a)
        f.ell("isl_rock", "rock", x, y, WZ - 20.0, rng.uniform(90.0, 220.0),
              rng.uniform(70.0, 160.0), rng.uniform(60.0, 130.0), yaw=rng.uniform(0.0, 180.0))
    bump("waterline rocks", 14)


def build_basin(f, rng):
    """The lagoon sunk in the island top: sand floor, water volume, coping wall ring, and the
    underwater dressing (rocks, coral, kelp, fish, bubbles) round the dome."""
    f.cyl("lag_sand", "sand", DOME_CX, 0.0, SLAB_TOP - 10.0, SAND_TOP, SAND_RX, ry=SAND_RY)
    f.cyl("lag_water", "water", DOME_CX, 0.0, SAND_TOP + 2.0, LAGOON_TOP, WATER_RX, ry=WATER_RY)
    # coping wall ring: stone segments on the slab round the water edge, pale cap segments on top
    n = 44
    for i in range(n):
        t = 2.0 * math.pi * i / n
        px, py = DOME_CX + 2400.0 * math.cos(t), 1670.0 * math.sin(t)
        yaw = math.degrees(math.atan2(1670.0 * math.cos(t), -2400.0 * math.sin(t)))
        f.box("lag_cope", "stone", px, py, SLAB_TOP, LAGOON_TOP + 50.0, 300.0, 95.0, yaw=yaw)
        f.box("lag_copecap", "stonelight", px, py, LAGOON_TOP + 50.0, LAGOON_TOP + 85.0, 306.0, 118.0, yaw=yaw)
    bump("coping segments", n)

    def in_lagoon(lx, ly, rr_from_dome):
        if ((lx - DOME_CX) / 2150.0) ** 2 + (ly / 1500.0) ** 2 > 0.95:
            return False
        return math.hypot(lx - DOME_CX, ly) >= rr_from_dome

    # rocks on the sand round the dome base
    placed = 0
    tries = 0
    while placed < 9 and tries < 120:
        tries += 1
        a = math.radians(rng.uniform(0.0, 360.0))
        r = rng.uniform(1120.0, 1900.0)
        lx, ly = DOME_CX + r * math.cos(a), r * math.sin(a)
        if not in_lagoon(lx, ly, 1100.0):
            continue
        f.ell("lag_rock", "rock", lx, ly, SAND_TOP + rng.uniform(20.0, 70.0),
              rng.uniform(60.0, 150.0), rng.uniform(50.0, 110.0), rng.uniform(45.0, 110.0),
              yaw=rng.uniform(0.0, 180.0))
        placed += 1
    bump("lagoon rocks", placed)
    # coral cones with pale tips
    placed = 0
    tries = 0
    while placed < 10 and tries < 140:
        tries += 1
        a = math.radians(rng.uniform(0.0, 360.0))
        r = rng.uniform(1150.0, 1950.0)
        lx, ly = DOME_CX + r * math.cos(a), r * math.sin(a)
        if not in_lagoon(lx, ly, 1120.0):
            continue
        h = rng.uniform(45.0, 95.0)
        mk = ("fish_r", "glowwarm", "cream")[placed % 3]
        f.cone("lag_coral", mk, lx, ly, SAND_TOP, SAND_TOP + h, rng.uniform(16.0, 32.0))
        placed += 1
    bump("corals", placed)
    # kelp strands from the sand
    placed = 0
    tries = 0
    while placed < 14 and tries < 160:
        tries += 1
        a = math.radians(rng.uniform(0.0, 360.0))
        r = rng.uniform(1200.0, 2000.0)
        lx, ly = DOME_CX + r * math.cos(a), r * math.sin(a)
        if not in_lagoon(lx, ly, 1180.0):
            continue
        h = rng.uniform(180.0, 420.0)
        f.cyl("lag_kelp", "leaf", lx, ly, SAND_TOP, SAND_TOP + h, rng.uniform(3.5, 6.0))
        f.ell("lag_kelptop", "leaf", lx, ly, SAND_TOP + h, 12.0, 12.0, 18.0)
        placed += 1
    bump("kelp", placed)
    # fish circling the dome, all below the lagoon surface
    placed = 0
    tries = 0
    fish_mats = ("fish_b", "fish_r", "fish_s", "fish_y")
    while placed < 26 and tries < 300:
        tries += 1
        a = math.radians(rng.uniform(0.0, 360.0))
        r = rng.uniform(1180.0, 1980.0)
        lx, ly = DOME_CX + r * math.cos(a), r * math.sin(a)
        if not in_lagoon(lx, ly, 1150.0):
            continue
        z = rng.uniform(SAND_TOP + 120.0, LAGOON_TOP - 90.0)
        heading = rng.uniform(0.0, 360.0)
        lng = rng.uniform(34.0, 68.0)
        f.ell("lag_fish", fish_mats[placed % 4], lx, ly, z, lng / 2.0, lng * 0.17, lng * 0.24, yaw=heading)
        ha = math.radians(heading)
        tx, ty = lx - math.cos(ha) * lng * 0.58, ly - math.sin(ha) * lng * 0.58
        f.box("lag_fishtail", "darkstone", tx, ty, z - lng * 0.20, z + lng * 0.20,
              lng * 0.30, 2.5, yaw=heading)
        placed += 1
    bump("fish", placed)
    # bubble columns by the dome glass
    for (bx, by) in ((DOME_CX - 1080.0, 260.0), (DOME_CX + 760.0, -820.0), (DOME_CX + 300.0, 1020.0)):
        for k in range(4):
            r_ = 5.0 + k * 1.6
            f.ell("lag_bubble", "glowcool", bx + k * 9.0, by - k * 6.0, SAND_TOP + 90.0 + k * 85.0,
                  r_, r_, r_ * 1.25)
    bump("bubble columns", 3)


# ------------------------------------------------------------------ the dome
DOME_BANDS = [   # (radius, z0, z1) stepped glass bands, lowest first
    (950.0, -3500.0, -3310.0),
    (905.0, -3310.0, -3150.0),
    (815.0, -3150.0, -3010.0),
    (680.0, -3010.0, -2895.0),
    (510.0, -2895.0, -2795.0),
    (330.0, -2795.0, -2715.0),
]


def build_dome(f):
    """Faceted glass dome: stone base ring, six stepped glass bands with ribs and ring beams,
    a waterline algae band, uplights, glass cap and finial. The west panes of the two lowest
    bands are left out for the tunnel portal."""
    # base ring on the sand, steel trim on top of it (never coplanar with the sand top)
    f.cyl("dome_base", "darkstone", DOME_CX, 0.0, SAND_TOP - 8.0, -3500.0, 985.0)
    f.cyl("dome_basetrim", "steel", DOME_CX, 0.0, -3500.0, -3482.0, 995.0)
    # dome floor: pale disc 32 cm over the sand with a dark inlay ring disc on it
    f.cyl("dome_floor", "stonelight", DOME_CX, 0.0, DOME_FLOOR - 14.0, DOME_FLOOR, 1050.0)
    f.cyl("dome_inlay", "darkstone", DOME_CX, 0.0, DOME_FLOOR, DOME_FLOOR + 6.0, 820.0)
    for bi, (r, z0, z1) in enumerate(DOME_BANDS):
        n = max(8, int(round(2.0 * math.pi * r / 440.0)))
        step = 360.0 / n
        chord = 2.0 * r * math.sin(math.radians(step / 2.0))
        for i in range(n):
            ang = i * step
            mid = ang + step / 2.0
            # portal gap: skip the west panes of the two lowest bands
            if bi < 2:
                diff = min(abs(mid - 180.0), 360.0 - abs(mid - 180.0))
                if diff < step / 2.0 + 7.0:
                    continue
            mx, my = DOME_CX + r * math.cos(math.radians(mid)), r * math.sin(math.radians(mid))
            f.box("dome_pane", "teal" if bi < 2 else "glass", mx, my, z0, z1, 5.0, chord - 16.0, yaw=mid)
            # rib at the segment joint (outboard end of the pane)
            jx, jy = DOME_CX + (r + 4.0) * math.cos(math.radians(ang)), (r + 4.0) * math.sin(math.radians(ang))
            f.box("dome_rib", "steel", jx, jy, z0, z1, 13.0, 12.0, yaw=ang)
            # ring beam segment at the band top, proud of the glass
            bx, by = DOME_CX + (r + 7.0) * math.cos(math.radians(mid)), (r + 7.0) * math.sin(math.radians(mid))
            f.box("dome_ring", "blackmetal", bx, by, z1 - 5.0, z1 + 5.0, 18.0, chord + 4.0, yaw=mid)
        bump("dome bands")
    # waterline algae band: segmented ring where the glass crosses the lagoon surface
    r_wl, n_wl = 915.0, 28
    chord_wl = 2.0 * r_wl * math.sin(math.pi / n_wl)
    for i in range(n_wl):
        mid = i * 360.0 / n_wl + 180.0 / n_wl
        if min(abs(mid - 180.0), 360.0 - abs(mid - 180.0)) < 20.0:
            continue    # leave the portal arch clear
        mx, my = DOME_CX + r_wl * math.cos(math.radians(mid)), r_wl * math.sin(math.radians(mid))
        f.box("dome_waterline", "teal", mx, my, LAGOON_TOP - 14.0, LAGOON_TOP + 12.0, 10.0, chord_wl - 4.0, yaw=mid)
    bump("waterline segments", n_wl)
    # uplight discs on the base ring face
    for k in range(6):
        ang = 30.0 + k * 60.0
        ux, uy = DOME_CX + 992.0 * math.cos(math.radians(ang)), 992.0 * math.sin(math.radians(ang))
        f.box("dome_uplight", "glowcool", ux, uy, -3480.0, -3458.0, 16.0, 26.0, yaw=ang)
    # glass cap disc, steel rim, finial rod and brass ball
    f.cyl("dome_cap", "glass", DOME_CX, 0.0, -2715.0, -2695.0, 330.0)
    f.cyl("dome_caprim", "steel", DOME_CX, 0.0, -2722.0, -2706.0, 348.0)
    f.cyl("dome_finial", "brass", DOME_CX, 0.0, -2695.0, -2608.0, 9.0)
    f.ell("dome_finball", "brass", DOME_CX, 0.0, -2594.0, 19.0, 19.0, 19.0)
    bump("domes")
    # portal frame at the west gap: two posts sized to the band radii + a head beam under the roof
    for s in (-1.0, 1.0):
        a = math.radians(180.0 + s * 17.0)
        for (r, z0, z1) in ((950.0, -3500.0, -3310.0), (905.0, -3310.0, -3150.0)):
            px, py = DOME_CX + (r + 6.0) * math.cos(a), (r + 6.0) * math.sin(a)
            f.box("dome_portpost", "blackmetal", px, py, z0, z1, 16.0, 16.0, yaw=180.0 + s * 17.0)
    f.box("dome_portbeam", "blackmetal", DOME_CX - 952.0, 0.0, -3185.0, -3155.0, 20.0, 560.0)
    f.box("dome_portglow", "glowcool", DOME_CX - 964.0, 0.0, -3172.0, -3168.0, 3.0, 520.0)
    bump("dome portals")
    # name on the east face of the base ring, facing the lagoon
    f.text("sign_dome", NAME, DOME_CX + 1018.0, 0.0, -3435.0, 34.0, (255, 226, 180), yaw=0.0)


def build_dome_interior(f):
    """Central bar, perimeter dining tables facing the glass, pendants, portal planters, host stand."""
    # central round bar
    f.cyl("bar_counter", "darkstone", DOME_CX, 0.0, DOME_FLOOR, DOME_FLOOR + 104.0, 330.0)
    f.cyl("bar_top", "stonelight", DOME_CX, 0.0, DOME_FLOOR + 104.0, DOME_FLOOR + 112.0, 362.0)
    f.cyl("bar_footrail", "brass", DOME_CX, 0.0, DOME_FLOOR + 40.0, DOME_FLOOR + 46.0, 356.0)
    f.cyl("bar_glow", "glowwarm", DOME_CX, 0.0, DOME_FLOOR + 96.0, DOME_FLOOR + 100.0, 340.0)
    for k in range(6):
        a = math.radians(30.0 + k * 60.0)
        bar_stool(f, DOME_CX + 455.0 * math.cos(a), 455.0 * math.sin(a))
    # bottle display ring on the bar top
    for k in range(8):
        a = math.radians(k * 45.0)
        bx, by = DOME_CX + 205.0 * math.cos(a), 205.0 * math.sin(a)
        mk = ("teal", "warm", "glowwarm")[k % 3]
        f.cyl("bar_bottle", mk, bx, by, DOME_FLOOR + 112.0, DOME_FLOOR + 142.0, 4.5)
    bump("central bars")
    # eight dining tables round the glass, clear of the west portal
    for ang in (15.0, 60.0, 105.0, 150.0, 210.0, 255.0, 300.0, 345.0):
        a = math.radians(ang)
        dining_table(f, DOME_CX + 690.0 * math.cos(a), 690.0 * math.sin(a), ang)
    # pendants: one from the crown centre, four over the bar ring
    f.cyl("pend_rod", "blackmetal", DOME_CX, 0.0, -3020.0, -2695.0, 2.0)
    f.ell("pend_shade", "blackmetal", DOME_CX, 0.0, -3028.0, 34.0, 34.0, 12.0)
    f.ell("pend_bulb", "bulb", DOME_CX, 0.0, -3046.0, 11.0, 11.0, 14.0)
    for ang in (45.0, 135.0, 225.0, 315.0):
        a = math.radians(ang)
        px, py = DOME_CX + 380.0 * math.cos(a), 380.0 * math.sin(a)
        f.cyl("pend_rod", "blackmetal", px, py, -2980.0, -2762.0, 1.8)
        f.ell("pend_shade", "blackmetal", px, py, -2988.0, 26.0, 26.0, 10.0)
        f.ell("pend_bulb", "bulb", px, py, -3002.0, 9.0, 9.0, 11.0)
    bump("pendants", 5)
    # planters flanking the portal inside, host stand beside the door
    for s in (-1.0, 1.0):
        a = math.radians(180.0 + s * 38.0)
        px, py = DOME_CX + 800.0 * math.cos(a), 800.0 * math.sin(a)
        f.box("pln_box", "darkstone", px, py, DOME_FLOOR, DOME_FLOOR + 52.0, 150.0, 60.0, yaw=180.0 + s * 38.0)
        f.box("pln_soil", "soil", px, py, DOME_FLOOR + 44.0, DOME_FLOOR + 54.0, 130.0, 44.0, yaw=180.0 + s * 38.0)
        f.ell("pln_leaf", "leaf", px, py, DOME_FLOOR + 96.0, 62.0, 42.0, 48.0, yaw=180.0 + s * 38.0)
    f.box("host_stand", "darkstone", DOME_CX - 820.0, -300.0, DOME_FLOOR, DOME_FLOOR + 112.0, 110.0, 52.0)
    f.box("host_top", "brass", DOME_CX - 820.0, -300.0, DOME_FLOOR + 112.0, DOME_FLOOR + 118.0, 122.0, 62.0)
    bump("dome planters", 2)
    f.light("dome_light", DOME_CX, 0.0, -3060.0, 900.0, 1800.0, (255, 214, 170))


# ------------------------------------------------------------------ tunnel and pavilion
TUN_X0, TUN_X1 = -1700.0, -480.0          # tunnel floor run (pavilion face to dome floor edge)
TUN_Z0, TUN_Z1 = DECK_TOP + 8.0, DOME_FLOOR    # floor tops at the two ends


def build_tunnel(f, seabed):
    """Stepped glass tunnel from the pavilion portal down through the lagoon water into the dome:
    flat treads stepping down (no pitched pieces), stepped side glass and roof panes, steel rib
    bands, support posts to the sand."""
    n = 10
    run = (TUN_X1 - TUN_X0) / n
    drop = (TUN_Z0 - TUN_Z1) / n
    for i in range(n):
        lx = TUN_X0 + (i + 0.5) * run
        top = TUN_Z0 - i * drop
        f.box("tun_tread", "concrete", lx, 0.0, top - 14.0, top, run + 2.0, 380.0)
        f.box("tun_edge", "glowcool", lx, -186.0, top - 14.0, top - 10.0, run + 2.0, 4.0)
        f.box("tun_edge", "glowcool", lx, 186.0, top - 14.0, top - 10.0, run + 2.0, 4.0)
        for s in (-1.0, 1.0):
            f.box("tun_glass", "teal", lx, s * 178.0, top, top + 268.0, run + 2.0, 4.0)
        f.box("tun_roof", "glass", lx, 0.0, top + 268.0, top + 282.0, run + 2.0, 380.0)
        if i % 2 == 0:
            bx = TUN_X0 + i * run
            for s in (-1.0, 1.0):
                f.box("tun_ribpost", "steel", bx, s * 182.0, top, top + 270.0, 9.0, 11.0)
            f.box("tun_ribbeam", "steel", bx, 0.0, top + 256.0, top + 268.0, 9.0, 392.0)
    bump("tunnel treads", n)
    # support posts from the tunnel underside down to the sand, outside the glass
    for i in (1, 4, 7):
        lx = TUN_X0 + (i + 0.5) * run
        top = TUN_Z0 - i * drop
        for s in (-1.0, 1.0):
            f.cyl("tun_post", "blackmetal", lx, s * 205.0, SAND_TOP - 8.0, top - 12.0, 10.0)
            f.cyl("tun_postcap", "steel", lx, s * 205.0, top - 26.0, top - 12.0, 14.0)
    bump("tunnel posts", 6)
    # threshold slab into the dome floor + portal glow strips
    f.box("tun_thresh", "stonelight", -500.0, 0.0, DOME_FLOOR - 14.0, DOME_FLOOR + 14.0, 90.0, 380.0)
    f.light("tun_light_a", -1150.0, 0.0, -3180.0, 500.0, 1200.0, (195, 228, 255))
    f.light("tun_light_b", -450.0, 0.0, -3350.0, 500.0, 1200.0, (195, 228, 255))


def glass_wall_x(f, y, x0, x1, z0, z1, tag):
    """A glass curtain run along local x at fixed ly=y, mullioned, between z0 and z1."""
    ln = x1 - x0
    mx = (x0 + x1) / 2.0
    f.boxc(f"{tag}_skin", "glass", mx, y, (z0 + z1) / 2.0, ln, 4.0, z1 - z0)
    n = max(2, int(round(ln / 170.0)) + 1)
    for i in range(n):
        f.box(f"{tag}_mull", "blackmetal", x0 + i * ln / (n - 1), y, z0, z1, 9.0, 10.0)
    for zz in (z0 + 4.0, (z0 + z1) / 2.0, z1 - 4.0):
        f.box(f"{tag}_rail", "blackmetal", mx, y, zz - 4.0, zz + 4.0, ln, 11.0)


def glass_wall_y(f, x, y0, y1, z0, z1, tag):
    """A glass curtain run along local y at fixed lx=x, mullioned, between z0 and z1."""
    ln = y1 - y0
    my = (y0 + y1) / 2.0
    f.boxc(f"{tag}_skin", "glass", x, my, (z0 + z1) / 2.0, 4.0, ln, z1 - z0)
    n = max(2, int(round(ln / 170.0)) + 1)
    for i in range(n):
        f.box(f"{tag}_mull", "blackmetal", x, y0 + i * ln / (n - 1), z0, z1, 10.0, 9.0)
    for zz in (z0 + 4.0, (z0 + z1) / 2.0, z1 - 4.0):
        f.box(f"{tag}_rail", "blackmetal", x, my, zz - 4.0, zz + 4.0, 11.0, ln)


def build_pavilion(f):
    """Dry entry pavilion on the raised west deck: glass box, flat roof, lit signs, desk, palms."""
    zf = DECK_TOP + 8.0            # pavilion floor slab top
    f.box("pav_floor", "stonelight", -2410.0, 0.0, DECK_TOP + 2.0, zf, 1420.0, 1650.0)
    zt = -2880.0                   # roof underside
    # corner and mid posts
    for px in (-3050.0, -1750.0):
        for py in (-790.0, 790.0):
            f.box("pav_post", "blackmetal", px, py, zf, zt, 14.0, 14.0)
    for py in (-790.0, 790.0):
        f.box("pav_post", "blackmetal", -2400.0, py, zf, zt, 12.0, 12.0)
    # glass walls: west with a door gap, north and south full, east with the tunnel portal gap
    glass_wall_y(f, -3050.0, -790.0, -170.0, zf, zt, "pav_w1")
    glass_wall_y(f, -3050.0, 170.0, 790.0, zf, zt, "pav_w2")
    f.box("pav_doorhead", "blackmetal", -3050.0, 0.0, zt - 110.0, zt, 12.0, 360.0)
    glass_wall_x(f, -790.0, -3050.0, -1750.0, zf, zt, "pav_s")
    glass_wall_x(f, 790.0, -3050.0, -1750.0, zf, zt, "pav_n")
    glass_wall_y(f, -1750.0, -790.0, -195.0, zf, zt, "pav_e1")
    glass_wall_y(f, -1750.0, 195.0, 790.0, zf, zt, "pav_e2")
    f.box("pav_porthead", "blackmetal", -1750.0, 0.0, zt - 120.0, zt, 12.0, 410.0)
    # flat roof: slab, pale soffit band under it, dark fascia with a warm LED line
    f.box("pav_roof", "white", -2400.0, 0.0, zt, zt + 26.0, 1560.0, 1760.0)
    f.box("pav_soffit", "glowwarm", -2400.0, 0.0, zt - 6.0, zt, 1480.0, 1680.0)
    f.box("pav_fascia", "blackmetal", -3172.0, 0.0, zt - 40.0, zt + 26.0, 10.0, 1760.0)
    # sign board on the west fascia (arrival side) with the restaurant name both ways
    f.box("pav_signback", "blackmetal", -3182.0, 0.0, zt - 150.0, zt - 30.0, 8.0, 980.0)
    f.text("sign_main", NAME, -3188.0, 0.0, zt - 78.0, 42.0, (255, 226, 180), yaw=180.0)
    f.text("sign_sub", "UNDER THE LAGOON", -3188.0, 0.0, zt - 122.0, 20.0, (195, 228, 255), yaw=180.0)
    f.text("sign_sub", "UNDER THE LAGOON", -3176.0, 0.0, zt - 122.0, 20.0, (195, 228, 255), yaw=0.0)
    # reception desk with a stone top and glow line, facing the doors
    f.box("pav_desk", "darkstone", -2620.0, -320.0, zf, zf + 104.0, 90.0, 330.0)
    f.box("pav_desktop", "stonelight", -2620.0, -320.0, zf + 104.0, zf + 112.0, 104.0, 344.0)
    f.box("pav_desglow", "glowwarm", -2668.0, -320.0, zf + 36.0, zf + 42.0, 3.0, 300.0)
    # two pendant globes over the desk (emissive) and a warm light
    for py in (-420.0, -220.0):
        f.cyl("pav_pendrod", "blackmetal", -2620.0, py, zt - 90.0, zt, 1.6)
        f.ell("pav_pendbulb", "bulb", -2620.0, py, zt - 104.0, 10.0, 10.0, 12.0)
    f.light("pav_light", -2450.0, 0.0, zt - 60.0, 750.0, 1500.0, (255, 214, 170))
    bump("pavilions")
    # palms in planters on the raised deck outside the pavilion corners
    planter_palm(f, -2950.0, 1010.0, DECK_TOP + 6.0)
    planter_palm(f, -2950.0, -1010.0, DECK_TOP + 6.0)
    # planter boxes flanking the tunnel portal on the deck edge
    for s in (-1.0, 1.0):
        f.box("pav_pln", "planter", -1720.0, s * 330.0, zf, zf + 52.0, 120.0, 220.0)
        f.box("pav_plnsoil", "soil", -1720.0, s * 330.0, zf + 42.0, zf + 54.0, 100.0, 200.0)
        f.ell("pav_plnleaf", "leaf", -1720.0, s * 330.0, zf + 98.0, 58.0, 92.0, 48.0)
    bump("portal planters", 2)


# ------------------------------------------------------------------ pier, landing, boat
PIER_TOP = -3268.0


def build_pier(f, cx, cy, seabed):
    """Pier west from the raised deck over the bay: plank deck on beams and piles, rails, lamps,
    steps down to a floating landing with a moored tender and a pier-head sign."""
    # deck planks (butt-jointed segments, two grey tones) from the landing stairs to the deck face
    x0, x1 = -5600.0, -3050.0
    plen = x1 - x0
    nseg = int(plen // 310.0)
    seg = plen / nseg
    for i in range(nseg):
        mk = "darkstone" if i % 3 == 0 else "concrete"
        f.box("pier_plank", mk, x0 + (i + 0.5) * seg, 0.0, PIER_TOP - 8.0, PIER_TOP, seg - 3.0, 380.0)
    # beams under the deck and pile pairs down to the traced seabed
    for s in (-1.0, 1.0):
        f.box("pier_beam", "steel", (x0 + x1) / 2.0, s * 150.0, PIER_TOP - 42.0, PIER_TOP - 8.0, plen - 60.0, 12.0)
    px = x0 + 200.0
    npiles = 0
    while px <= x1 - 150.0:
        for s in (-1.0, 1.0):
            zb = seabed_at(cx + px, cy + s * 150.0)
            f.cyl("pier_pile", "blackmetal", px, s * 150.0, zb - 80.0, PIER_TOP - 30.0, 17.0)
            f.cyl("pier_pilecap", "steel", px, s * 150.0, PIER_TOP - 44.0, PIER_TOP - 30.0, 21.0)
            npiles += 1
        px += 420.0
    bump("pier piles", npiles)
    # rails both sides: posts, top rail, mid rail
    for s in (-1.0, 1.0):
        f.box("pier_railtop", "steel", (x0 + x1) / 2.0, s * 182.0, PIER_TOP + 88.0, PIER_TOP + 95.0, plen - 20.0, 6.0)
        f.box("pier_railmid", "steel", (x0 + x1) / 2.0, s * 182.0, PIER_TOP + 44.0, PIER_TOP + 49.0, plen - 20.0, 5.0)
        qx = x0 + 120.0
        while qx <= x1 - 100.0:
            f.box("pier_railpost", "steel", qx, s * 182.0, PIER_TOP, PIER_TOP + 92.0, 6.0, 6.0)
            qx += 300.0
    bump("pier rails")
    # lamps along the pier
    wb = f.b
    for (lx, ly) in ((-4900.0, 150.0), (-4000.0, -150.0), (-3300.0, 150.0)):
        wx, wy = f.world(lx, ly)
        lamp_post(wb, wx, wy, PIER_TOP)
    # steps down the west end to the floating landing (solid chunky treads)
    nstep = 9
    run = 94.0
    drop = (PIER_TOP - (WZ + 30.0)) / nstep
    for i in range(nstep):
        top = PIER_TOP - (i + 1) * drop
        lx = x0 - (i + 0.5) * run
        f.box("pier_step", "stone", lx, 0.0, top - 150.0, top, run + 8.0, 400.0)
    bump("landing steps", nstep)
    # floating landing at bay-water level with guide piles, cleats and fenders
    f.box("land_float", "concrete", -6875.0, 0.0, WZ - 110.0, WZ + 30.0, 850.0, 860.0)
    f.box("land_edge", "darkstone", -6875.0, -432.0, WZ - 95.0, WZ + 34.0, 850.0, 10.0)
    f.box("land_edge", "darkstone", -6875.0, 432.0, WZ - 95.0, WZ + 34.0, 850.0, 10.0)
    for (gx, gy) in ((-7250.0, -380.0), (-7250.0, 380.0), (-6500.0, -380.0), (-6500.0, 380.0)):
        f.cyl("land_pile", "blackmetal", gx, gy, seabed_at(cx + gx, cy + gy) - 60.0, WZ + 120.0, 15.0)
        f.cyl("land_pilecap", "steel", gx, gy, WZ + 104.0, WZ + 122.0, 19.0)
    for gy in (-300.0, 300.0):
        f.box("land_cleat", "steel", -6550.0, gy, WZ + 30.0, WZ + 37.0, 26.0, 7.0)
    bump("landings")
    # pier-head sign on two posts at the landing, facing arriving boats (west)
    for s in (-1.0, 1.0):
        f.box("head_post", "blackmetal", -7120.0, s * 300.0, WZ + 30.0, WZ + 330.0, 10.0, 10.0)
    f.box("head_board", "blackmetal", -7120.0, 0.0, WZ + 210.0, WZ + 320.0, 8.0, 660.0)
    f.text("sign_head", NAME, -7128.0, 0.0, WZ + 272.0, 30.0, (255, 226, 180), yaw=180.0)
    f.text("sign_head2", "GLASS TUNNEL DINING", -7128.0, 0.0, WZ + 232.0, 17.0, (195, 228, 255), yaw=180.0)
    # moored tender south of the landing, bow east
    g = f.sub(-6875.0, -820.0)
    g.box("boat_hull", "white", 0.0, 0.0, WZ - 40.0, WZ + 22.0, 640.0, 230.0)
    g.box("boat_sheer", "steel", 0.0, 0.0, WZ + 22.0, WZ + 30.0, 644.0, 234.0)
    g.box("boat_deck", "stonelight", 0.0, 0.0, WZ + 30.0, WZ + 36.0, 590.0, 196.0)
    g.box("boat_console", "blackmetal", 60.0, 0.0, WZ + 36.0, WZ + 96.0, 100.0, 120.0)
    g.box("boat_screen", "teal", 105.0, 0.0, WZ + 70.0, WZ + 104.0, 4.0, 116.0)
    g.box("boat_bench", "cream", -230.0, 0.0, WZ + 36.0, WZ + 58.0, 90.0, 170.0)
    g.box("boat_motor", "blackmetal", -345.0, 0.0, WZ - 45.0, WZ + 25.0, 46.0, 48.0)
    for s in (-1.0, 1.0):
        g.box("boat_bow", "white", 330.0, s * 62.0, WZ - 18.0, WZ + 28.0, 150.0, 5.0)
        g.cyl("boat_fender", "darkstone", 150.0, s * 122.0, WZ - 25.0, WZ + 15.0, 9.0)
    bump("tender boats")
    f.light("pier_light", -4400.0, 0.0, PIER_TOP + 260.0, 550.0, 1400.0, (255, 214, 170))


# ------------------------------------------------------------------ run
def main():
    global WORLD, WATER_IGNORE, CLEAR
    load_materials()
    WORLD = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    WATER_IGNORE = [a for a in ea.get_all_level_actors() if "water" in a.get_actor_label().lower()]
    CLEAR = CC.Clearance(own_prefix=P, log=log, allow_water=True)

    removed = 0
    for a in list(ea.get_all_level_actors()):
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
            removed += 1
    log(f"removed {removed} actors with prefix {P} (only {P} actors are ever destroyed)")

    site = find_site()
    b = Batch()
    if site is None:
        log("WARNING: no clear open-water site for the underwater restaurant this run; nothing was built")
        log(f"done: 0 restaurants, {COUNT}")
        return
    cx, cy, seabed = site
    f = Frame(b, cx, cy, 0.0)
    rng = random.Random(1124)
    build_island(f, seabed)
    build_basin(f, rng)
    build_dome(f)
    build_dome_interior(f)
    build_tunnel(f, seabed)
    build_pavilion(f)
    build_pier(f, cx, cy, seabed)
    # underwater lagoon lights either side of the dome (cool, no shadows)
    f.light("lag_light_w", DOME_CX - 1600.0, 0.0, -3300.0, 600.0, 1600.0, (170, 220, 255))
    f.light("lag_light_e", DOME_CX + 1600.0, 0.0, -3300.0, 600.0, 1600.0, (170, 220, 255))
    CLEAR.claim(cx + CLAIM_X0, cx + CLAIM_X1, cy + CLAIM_Y0, cy + CLAIM_Y1, seabed - 250.0, CLAIM_TOP)
    b.flush()
    log(f"built {NAME} at island centre ({cx:.0f}, {cy:.0f}), seabed {seabed:.0f}, lagoon surface {LAGOON_TOP:.0f}")
    log(f"done: 1 underwater restaurant, {COUNT}")


try:
    main()
except Exception:
    log("ERROR")
    log(traceback.format_exc())
with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w") as fh:
    fh.write("\n".join(LOG) + "\n")
print("PAR_UNDERWATER_DINING DONE")
