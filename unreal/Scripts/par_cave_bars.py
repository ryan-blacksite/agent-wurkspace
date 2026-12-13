"""par_cave_bars: cave bars cut into the hills (SWARM.md job 666).

SWARM.md job table, row 666, word for word:
"| 666 | `par_cave_bars` | Cave bars cut into the hills: a stone-arched entrance, a vaulted cave lounge, "
"a long bar, a terrace outside | `pcavx_` | `City/Paradise/CaveBars` |  | open |"

SWARM.md, "### Paradise layer 4 (650-669, Dec 13): add-only", word for word (the part that governs
this job): "Same rules as 630-649: your own prefix and folder, `city_clear.Clearance` before every
piece, stand on `clear.ground(x, y)`, skip and log where that finds nothing, invented names, no
people, no real brands, no browns on furniture, never Ryan's tower, clear of every earlier job's
pieces. ... Every RULES.md pass holds. No final pass."

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia. Tons of places to
hang out like clubs, bars, pubs, lounges rooftop views (like Athens!)..."

What it builds (label prefix pcavx_, folder City/Paradise/CaveBars; engine shapes and existing
project materials only, no new assets, nothing hidden, nothing removed except its own prefix):
up to 3 cave bars, each one designed composition on a hillside:
  - a stone entrance facade with a true arched opening (radial voussoir stones, keystone, proud
    limestone quoins, coursed jambs and header, wing retaining walls stepping back into the hill,
    wall lanterns flanking the arch, a lit name plaque over it);
  - a vaulted cave lounge behind it: barrel vault of straight stone segments, a long bar with
    fluted front, granite top, brass foot rail, six stools, a lit bottle back-bar and pendants,
    a banquette under three true recessed candle niches in the back wall, a fireplace with mantel
    candles in the side wall, a sofa-and-armchair group round a coffee table facing the fire,
    applied candle alcoves on the fireplace wall, stone tile floor;
  - a terrace outside the mouth at the same level: stone slab on retaining foundations, glass
    rails on stone curbs, a pergola dining set, a fire-table lounge, view loungers, palm and
    shrub planters, festoon lights, and a solid stone stair with cheek walls down the slope to
    a landing with lantern bollards;
  - a rock shell over the vault (outer vault segments, eave skirts, ridge boulders) so the bar
    reads as cut into the hill, not built on it. The hill itself is never touched: the cave floor
    is set 40 cm over the highest traced ground inside the cave, and every wall runs down past
    the lowest traced ground under it.
Point lights cast no shadows and are capped; the rest of the night glow is emissive. No people,
no real brands, invented names only, no browns.

Where (found at run time, nothing guessed in advance): hill slopes in two reaches, in bands
offset from the earlier hill jobs so the bars do not land on their pieces (city_clear is still
the real guard: a 200 cm margin clearance box must pass, and the box is claimed after):
  - ship-channel slopes (city_ocean.py heading 40 deg): angular offsets 19/30/36 deg off the
    centreline at radii 48000/54000/60000 cm, yaw facing the channel centreline; tried first,
    up to 2 bars;
  - far-coast hill ring: spokes every 24 deg offset 6 deg from job 383's grid, radii
    47000/56000 cm, yaw facing the city/bay, headings within 26 deg of the channel excluded;
    tried next, then any remaining channel candidates fill the third bar.
Every candidate must pass, in order: River Walk keep-out and the port search box clear at the
centre and all footprint corners; dry traced ground at every sample (cave, terrace, behind the
back wall, and down the stair line, never water); cave ground spread at most 450 cm and terrace
spread at most 600 cm; no terrace ground over the finished deck; ground falling away at the
front edge; a stair landing 120..650 cm below the floor with a non-rising stair line; built bars
keep 120 m apart. Anything failing a test, or blocked by city_clear.Clearance, is skipped and
logged.
The channel and far-coast reaches sit inside city_clear's bay-water plan rectangle, so the
Clearance is made with allow_water=True (the par_cliff_bars / par_hilltop_lookouts precedent);
the dry-ground sampling above is the real water guard.

Run in the live editor (PC session only):
    py "Scripts/par_cave_bars.py"
Log: par_cave_bars.txt next to this script. Safe to re-run: it loads every reused asset first
(a missing one stops the run before anything is destroyed), then destroys only pcavx_ actors.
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

try:
    import rw_keepout as RWK  # noqa: E402 -- import-safe: defines rw_keepout(), audits only as __main__
except Exception:  # noqa: BLE001
    RWK = None

P = "pcavx_"
FOLDER = "City/Paradise/CaveBars"

WATER_Z = -3750.0
HC = 40.0                                   # ship-channel heading, degrees (city_ocean.py)
CHANNEL_OFFS = (19.0, 30.0, 36.0)           # deg off the centreline, each side (outside the 12 deg cut)
CHANNEL_RADII = (48000.0, 54000.0, 60000.0)
BAY_HEADINGS = tuple(-174.0 + 24.0 * k for k in range(15))   # offset 6 deg from job 383's 12 deg grid
BAY_RADII = (47000.0, 56000.0)
CHANNEL_EXCL = 26.0                         # deg around HC excluded on the bay spokes (the shipping lane)
MAXB = 3
MAX_CHANNEL_FIRST = 2
MIN_SPACING = 12000.0                       # cm between built cave-bar centres
PORT_BOX = (9000.0, 25000.0, 11000.0, 33000.0)   # district_plan.PORT_SEARCH grown by 3 km (par_cliff_bars)

# Local frame: lx forward out of the cave toward the terrace/view (downhill), ly left, z rel. floor top.
CAVE_BACK = -1350.0                         # inner face of the back wall
BACK_OUT = -1520.0                          # outer face of the back wall
MOUTH = 0.0                                 # mouth / inner facade plane
FACADE_FRONT = 170.0                        # outer face of the entrance facade
TERR_FRONT = 1500.0                         # terrace front rail
STAIR_END = 2550.0                          # last tread meets the landing here
LAND_END = 2980.0                           # landing far edge
CAVE_LY = 1150.0                            # inner side-wall faces
WALL_OUT = 1380.0                           # outer side-wall faces
FACADE_LY = 1400.0                          # facade half width
VAULT_SPRING = 380.0                        # vault springing height over the floor
VAULT_RISE = 185.0                          # vault crown is SPRING + RISE = 565
ARCH_R = 210.0                              # entrance arch opening radius (semicircle)
ARCH_SPRING = 260.0                         # arch springing height: opening top is 470
SAMPLE_LX = (-1500.0, -1000.0, -500.0, 0.0, 500.0, 1000.0, 1500.0)
SAMPLE_LY = (-1400.0, -700.0, 0.0, 700.0, 1400.0)
FOUND_BELOW = 150.0                         # foundations start this far under the lowest traced ground
MAX_LIGHTS = 18
FP_LY = 2600.0                              # footprint half-width incl. wing walls and foot boulders
# (lx, ly, rx, ry, rz) entrance-foot and wing boulders; their ground is traced in evaluate() too.
BOULDERS = [(-60.0, -1560.0, 190.0, 150.0, 110.0), (-60.0, 1560.0, 170.0, 140.0, 100.0),
            (-470.0, -1950.0, 210.0, 160.0, 120.0), (-470.0, 1950.0, 180.0, 150.0, 105.0),
            (-930.0, -2324.0, 160.0, 130.0, 95.0), (-930.0, 2324.0, 190.0, 140.0, 100.0)]

NAMES = ["ANTRON CAVE", "SPILIA BAR", "KAVO HOLLOW"]

# Existing materials only, one path each. Every path below was checked under unreal/Content on this
# branch. A missing one stops the run before anything is destroyed (RULES checklist item 8).
MATS = {
    "stone": "/Game/City/Plazas/M_PLZ_Stone",
    "stonelight": "/Game/City/Storefronts/M_SF_StoneLight",
    "stonedark": "/Game/City/Plazas/M_PLZ_StoneDark",
    "darkstone": "/Game/City/RealBuildings/M_RB_DarkStone",
    "limestone": "/Game/City/RealBuildings/M_RBT_Limestone",
    "granite": "/Game/City/RealBuildings/M_RB_PathGranite",
    "concrete": "/Game/City/Plazas/M_PLZ_Concrete",
    "rockface": "/Game/Bay/MI_Bay_Rock",
    "rockdark": "/Game/Bay/M_Bay_Coast",
    "pavers": "/Game/City/StreetLife/M_Lifex_PaverField",
    "glass": "/Game/City/Storefronts/M_SF_Glass",
    "warmglass": "/Game/City/Shops/M_SHOP_WarmGlass",
    "blackmetal": "/Game/City/Storefronts/M_SF_BlackMetal",
    "darkmetal": "/Game/City/Plazas/M_PLZ_DarkMetal",
    "steel": "/Game/City/StreetLife/M_Lifex_BrushedSteel",
    "brass": "/Game/City/Storefronts/M_SF_BrassGold",
    "cream": "/Game/City/StreetLife/M_Lifex_UmbCream",
    "navy": "/Game/City/StreetLife/M_Lifex_UmbNavy",
    "velvet": "/Game/City/Storefronts/M_SF_AwningGreen",
    "bulb": "/Game/City/StreetLife/M_Lifex_BulbWarm",
    "glow": "/Game/City/StreetLife/M_Lifex_LampGlow",
    "shelfglow": "/Game/City/StreetLife/M_Lifex_ShelfGlow",
    "bottle": "/Game/City/Storefronts/M_SF_Bottle",
    "amber": "/Game/City/Storefronts/M_SF_Amber",
    "candle": "/Game/City/StreetLife/M_Lifex_Candle",
    "leaf": "/Game/City/StreetLife/M_Lifex_Leaf",
    "leafb": "/Game/City/StreetLife/M_Lifex_LeafA",
    "soil": "/Game/City/StreetLife/M_Lifex_Soil",
    "planter": "/Game/City/StreetLife/M_Lifex_PlanterStone",
    "black": "/Game/City/StreetLife/M_Lifex_Black",
}
PALM = "/Game/Exterior/Props/SM_ext_palm"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

M = {}
LOG = []
COUNT = {}
SEQ = {"text": 0, "light": 0}
_capped = [False]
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
    for path in (PALM, TEXT_MAT):
        if not eal.does_asset_exist(path):
            raise RuntimeError(f"required asset missing: {path}")
    log(f"materials: {len(M)} existing assets loaded, none created; palm mesh and text material present")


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
    a.set_actor_label(P + label)   # first: a failure below still leaves a pcavx_ actor to clean up next run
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


NO_SHADOW = ("glow", "bulb", "shelfglow", "warmglass", "glass")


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

    def box(self, label, mk, x, y, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, zc, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, x, y, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        """A cylinder centred on x, y, zc, its axis along local z before the turn."""
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, zc, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, zc, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, zc, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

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
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if COUNT.get("lights", 0) >= MAX_LIGHTS:
        if not _capped[0]:
            _capped[0] = True
            log(f"  light cap reached ({MAX_LIGHTS}): the rest of the lights are emissive only")
        return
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
    """A local offset (lx forward out of the cave, ly left) on an object at (ox, oy) turned yaw, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward (out of the cave), ly left, oz the cave floor top (absolute z).
    Parts take z0..z1 as heights relative to oz (negative buries below the floor)."""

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
        """A cylinder centred at (lx, ly, zc rel. floor); pitch 90 lays it along local x, roll 90 along local y."""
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


def vault_z(ly, half=1150.0):
    """Interior barrel-vault underside centreline height at |ly| (parabola, crown 565)."""
    t = max(-1.0, min(1.0, ly / half))
    return VAULT_SPRING + VAULT_RISE * (1.0 - t * t)


def ground_rel(plan, lx, ly):
    """Traced ground height nearest (lx, ly), relative to the cave floor (for boulder seating)."""
    best = None
    for (sx, sy), z in plan["samples"].items():
        if z is None:
            continue
        d = (sx - lx) ** 2 + (sy - ly) ** 2
        if best is None or d < best[0]:
            best = (d, z)
    return None if best is None else best[1] - plan["F"]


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
                continue    # the shipping lane and job 322's channel coves
            a = math.radians(h)
            x, y = r * math.cos(a), r * math.sin(a)
            yaw = math.degrees(math.atan2(-y, -x))
            out.append((x, y, yaw, f"bay head{h:+.0f} r{r:.0f}"))
    return out


def dry(z):
    """True when a traced ground height is real dry land well over the water."""
    return z is not None and z > WATER_Z + 60.0


def keepout(x, y):
    """True when x, y is inside the River Walk keep-out (never build there)."""
    if RWK is None:
        return False
    try:
        return bool(RWK.rw_keepout(x, y))
    except Exception:  # noqa: BLE001
        return False


def evaluate(clear, cand):
    """Ground tests for one candidate. Returns a plan dict, or None (the skip reason is logged)."""
    x, y, yaw, label = cand
    # River Walk keep-out and the port box first: plain maths, no traces wasted on forbidden ground.
    # Corners cover the whole composition including the stair and the wing walls.
    corners = [rel(x, y, yaw, lx, ly) for lx in (-1700.0, LAND_END) for ly in (-FP_LY, FP_LY)]
    for (cx, cy) in [(x, y)] + corners:
        if keepout(cx, cy):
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
    # Boulder spots get their own traced ground (decorative only: a miss there does not refuse the site).
    for (lx, ly, _rx, _ry, _rz) in BOULDERS:
        sx, sy = rel(x, y, yaw, lx, ly)
        samples[(lx, ly)] = clear.ground(sx, sy)
    cave_zs = [samples[(lx, ly)] for lx in SAMPLE_LX if lx <= 0.0 for ly in SAMPLE_LY]
    terr_zs = [samples[(lx, ly)] for lx in SAMPLE_LX if lx >= 500.0 for ly in SAMPLE_LY]
    # The cave floor sits 40 cm over the highest traced ground inside the cave, so the hill can
    # never poke through the lounge floor between samples.
    floor = max(cave_zs) + 40.0
    cave_spread = max(cave_zs) - min(cave_zs)
    if cave_spread > 450.0:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): ground varies {cave_spread:.0f} cm inside the cave, too steep for one floor")
        return None
    terr_spread = max(terr_zs) - min(terr_zs)
    if terr_spread > 600.0:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): ground varies {terr_spread:.0f} cm under the terrace, too steep for one deck")
        return None
    if max(terr_zs) > floor - 25.0:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): terrace ground rises to {max(terr_zs):.0f}, over the deck at {floor:.0f}")
        return None
    front_zs = [samples[(1500.0, ly)] for ly in SAMPLE_LY]
    if min(front_zs) < floor - 650.0:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): ground at the terrace rail drops to {min(front_zs):.0f}, "
            f"{floor - min(front_zs):.0f} cm under the deck (retaining wall too tall)")
        return None
    if min(front_zs) > floor - 120.0:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): ground barely falls at the terrace rail "
            f"(lowest {floor - min(front_zs):.0f} cm under the deck); not a hillside site")
        return None
    # Behind the back wall the hill must still be there: the cave is cut into it, not freestanding.
    behind = []
    for ly in (-700.0, 0.0, 700.0):
        sx, sy = rel(x, y, yaw, -2200.0, ly)
        z = clear.ground(sx, sy)
        if not dry(z):
            log(f"skip {label} at ({x:.0f}, {y:.0f}): no dry ground behind the back wall at ly {ly:.0f}")
            return None
        behind.append(z)
    # The stair line out front: dry, falling (within tolerance), landing 120..650 under the floor.
    stair_pts = {}
    for lx, ly in ((1900.0, 0.0), (2300.0, 0.0), (2700.0, 0.0), (2900.0, -150.0), (2900.0, 150.0)):
        sx, sy = rel(x, y, yaw, lx, ly)
        z = clear.ground(sx, sy)
        if not dry(z):
            log(f"skip {label} at ({x:.0f}, {y:.0f}): no dry ground on the stair line at lx {lx:.0f}, ly {ly:.0f}")
            return None
        stair_pts[(lx, ly)] = z
    land_rel = stair_pts[(2700.0, 0.0)] - floor + 15.0
    drop = -land_rel
    if not 120.0 <= drop <= 650.0:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): stair landing {drop:.0f} cm under the floor, "
            f"need 120..650 for a walkable stone stair")
        return None
    if stair_pts[(2300.0, 0.0)] > stair_pts[(1900.0, 0.0)] + 60.0 or \
            stair_pts[(2700.0, 0.0)] > stair_pts[(2300.0, 0.0)] + 60.0:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): stair line rises ({stair_pts[(1900.0, 0.0)]:.0f} / "
            f"{stair_pts[(2300.0, 0.0)]:.0f} / {stair_pts[(2700.0, 0.0)]:.0f})")
        return None
    for ly in (-150.0, 150.0):
        if abs((stair_pts[(2900.0, ly)] - floor) - land_rel) > 150.0:
            log(f"skip {label} at ({x:.0f}, {y:.0f}): landing corner ground is uneven at ly {ly:.0f}")
            return None
    all_zs = cave_zs + terr_zs + behind + list(stair_pts.values())
    return {"x": x, "y": y, "yaw": yaw, "label": label, "F": floor, "samples": samples,
            "found_rel": (min(all_zs) - FOUND_BELOW) - floor,
            "terr_found_rel": (min(terr_zs) - FOUND_BELOW) - floor,
            "land_rel": land_rel, "zlo": min(all_zs) - 250.0}


# ------------------------------------------------------------------ small parts (ztop is rel. floor)
def candle(f, lx, ly, zbase, h=14.0, r=4.0):
    """A candle in a brass holder: wax body and an emissive flame (no real light per candle)."""
    f.cyl("cnd_holder", "brass", lx, ly, zbase, zbase + 2.5, r * 1.5)
    f.cyl("cnd_wax", "candle", lx, ly, zbase + 2.5, zbase + 2.5 + h, r)
    f.ell("cnd_flame", "bulb", lx, ly, zbase + h + 6.5, 2.2, 2.2, 4.5)
    bump("candles")


def sofa(f, tag, lx, ly, ztop=0.0, yaw=0.0):
    """A two-seat lounge sofa with deep-green cushions and a navy pillow, facing local +x turned yaw."""
    g = f.sub(lx, ly, yaw)
    g.box(f"{tag}_base", "blackmetal", 0.0, 0.0, ztop, ztop + 38.0, 80.0, 210.0)
    g.box(f"{tag}_back", "blackmetal", -37.0, 0.0, ztop + 38.0, ztop + 85.0, 14.0, 210.0)
    g.box(f"{tag}_arm_l", "blackmetal", 0.0, 101.0, ztop + 38.0, ztop + 64.0, 80.0, 12.0)
    g.box(f"{tag}_arm_r", "blackmetal", 0.0, -101.0, ztop + 38.0, ztop + 64.0, 80.0, 12.0)
    g.box(f"{tag}_seat", "velvet", 2.0, 0.0, ztop + 38.0, ztop + 54.0, 70.0, 196.0)
    g.box(f"{tag}_cush_l", "velvet", -26.0, 50.0, ztop + 42.0, ztop + 80.0, 12.0, 88.0, pitch=-10.0)
    g.box(f"{tag}_cush_r", "velvet", -26.0, -50.0, ztop + 42.0, ztop + 80.0, 12.0, 88.0, pitch=-10.0)
    g.box(f"{tag}_pillow", "navy", -18.0, 58.0, ztop + 54.0, ztop + 88.0, 16.0, 34.0, yaw=18.0)


def armchair(f, tag, lx, ly, ztop=0.0, yaw=0.0):
    """A single lounge chair facing local +x turned yaw, cream cushion, navy pillow."""
    g = f.sub(lx, ly, yaw)
    g.box(f"{tag}_base", "blackmetal", 0.0, 0.0, ztop, ztop + 36.0, 78.0, 82.0)
    g.box(f"{tag}_back", "blackmetal", -36.0, 0.0, ztop + 36.0, ztop + 82.0, 14.0, 82.0)
    g.box(f"{tag}_arm_l", "blackmetal", 0.0, 37.0, ztop + 36.0, ztop + 62.0, 78.0, 10.0)
    g.box(f"{tag}_arm_r", "blackmetal", 0.0, -37.0, ztop + 36.0, ztop + 62.0, 78.0, 10.0)
    g.box(f"{tag}_seat", "cream", 2.0, 0.0, ztop + 36.0, ztop + 52.0, 68.0, 66.0)
    g.box(f"{tag}_cush", "cream", -25.0, 0.0, ztop + 40.0, ztop + 78.0, 12.0, 62.0, pitch=-10.0)
    g.box(f"{tag}_pillow", "navy", -16.0, 0.0, ztop + 52.0, ztop + 82.0, 15.0, 36.0, yaw=-14.0)


def coffee_table(f, tag, lx, ly, ztop=0.0, along_x=True):
    """A low granite coffee table on four black legs; along_x swaps its long axis."""
    sx, sy = (170.0, 62.0) if along_x else (62.0, 170.0)
    f.box(f"{tag}_top", "granite", lx, ly, ztop + 38.0, ztop + 46.0, sx, sy)
    for dx in (-sx / 2.0 + 12.0, sx / 2.0 - 12.0):
        for dy in (-sy / 2.0 + 10.0, sy / 2.0 - 10.0):
            f.box(f"{tag}_leg", "blackmetal", lx + dx, ly + dy, ztop, ztop + 38.0, 5.0, 5.0)
    candle(f, lx, ly, ztop + 46.0, h=11.0, r=3.4)


def round_table(f, tag, lx, ly, ztop=0.0, with_candle=True):
    f.cyl(f"{tag}_top", "granite", lx, ly, ztop + 68.0, ztop + 75.0, 38.0)
    f.cyl(f"{tag}_ped", "blackmetal", lx, ly, ztop + 8.0, ztop + 68.0, 6.0)
    f.cyl(f"{tag}_foot", "blackmetal", lx, ly, ztop, ztop + 8.0, 24.0)
    if with_candle:
        candle(f, lx, ly, ztop + 75.0, h=12.0, r=3.6)
        f.cyl(f"{tag}_glass", "warmglass", lx + 20.0, ly + 14.0, ztop + 75.0, ztop + 84.0, 3.2)


def dining_set(f, tag, lx, ly, ztop=0.0):
    """A round white dining table with four chairs facing it."""
    f.cyl(f"{tag}_top", "limestone", lx, ly, ztop + 70.0, ztop + 77.0, 62.0)
    f.cyl(f"{tag}_ped", "blackmetal", lx, ly, ztop, ztop + 70.0, 7.0)
    f.cyl(f"{tag}_foot", "blackmetal", lx, ly, ztop, ztop + 6.0, 30.0)
    candle(f, lx, ly, ztop + 77.0, h=12.0, r=3.6)
    for a in (0.0, 90.0, 180.0, 270.0):
        g = f.sub(lx, ly, a)
        g.box(f"{tag}_seat", "cream", 102.0, 0.0, ztop + 42.0, ztop + 50.0, 46.0, 46.0)
        g.box(f"{tag}_backr", "blackmetal", 124.0, 0.0, ztop + 50.0, ztop + 96.0, 6.0, 46.0)
        for sx in (86.0, 120.0):
            for sy in (-18.0, 18.0):
                g.box(f"{tag}_cleg", "blackmetal", sx, sy, ztop, ztop + 42.0, 4.0, 4.0)


def lounger(f, tag, lx, ly, ztop=0.0, yaw=0.0):
    """A sun lounger facing local +x turned yaw: cream cushion, black frame, raised backrest."""
    g = f.sub(lx, ly, yaw)
    g.box(f"{tag}_bed", "cream", 0.0, 0.0, ztop + 30.0, ztop + 44.0, 185.0, 70.0)
    g.box(f"{tag}_frame", "blackmetal", 0.0, 0.0, ztop + 21.0, ztop + 30.0, 178.0, 62.0)
    for sx in (-80.0, 80.0):
        for sy in (-26.0, 26.0):
            g.box(f"{tag}_leg", "blackmetal", sx, sy, ztop, ztop + 21.0, 6.0, 6.0)
    g.box(f"{tag}_rest", "cream", -72.0, 0.0, ztop + 44.0, ztop + 80.0, 60.0, 70.0, pitch=-28.0)


def side_table(f, tag, lx, ly, ztop=0.0):
    f.cyl(f"{tag}_top", "granite", lx, ly, ztop + 52.0, ztop + 58.0, 22.0)
    f.cyl(f"{tag}_ped", "blackmetal", lx, ly, ztop + 6.0, ztop + 52.0, 3.0)
    f.cyl(f"{tag}_foot", "blackmetal", lx, ly, ztop, ztop + 6.0, 14.0)
    candle(f, lx, ly, ztop + 58.0, h=10.0, r=3.2)


def planter_shrub(f, tag, lx, ly, ztop=0.0, big=False):
    """A stone planter with soil and an irregular multi-cluster shrub (no single smooth ball)."""
    r = 85.0 if big else 58.0
    f.cyl(f"{tag}_pot", "planter", lx, ly, ztop, ztop + 52.0, r)
    f.cyl(f"{tag}_soil", "soil", lx, ly, ztop + 47.0, ztop + 53.0, r - 8.0)
    f.ell(f"{tag}_bush_a", "leaf", lx, ly, ztop + 100.0, r * 0.72, r * 0.72, 44.0)
    f.ell(f"{tag}_bush_b", "leafb", lx + r * 0.42, ly - r * 0.3, ztop + 82.0, r * 0.46, r * 0.46, 30.0)
    f.ell(f"{tag}_bush_c", "leaf", lx - r * 0.38, ly + r * 0.34, ztop + 86.0, r * 0.42, r * 0.42, 28.0)
    f.ell(f"{tag}_bush_d", "leafb", lx + r * 0.1, ly + r * 0.44, ztop + 112.0, r * 0.34, r * 0.34, 24.0)


def palm_planter(f, tag, lx, ly, ztop=0.0):
    f.cyl(f"{tag}_pot", "planter", lx, ly, ztop, ztop + 60.0, 92.0)
    f.cyl(f"{tag}_soil", "soil", lx, ly, ztop + 55.0, ztop + 61.0, 84.0)
    x, y = f.world(lx, ly)
    f.b._put(tag + "_palm", PALM, None, xform(x, y, f.oz + ztop + 56.0, f.yaw, 0.0, 0.0, 0.9, 0.9, 0.9))
    bump("palms")


def pergola(f, tag, cx, cy, w, d, ztop=0.0):
    """Four black posts, perimeter beams and open slats; a warm strip under the front (+lx) beam."""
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
    f.box(f"{tag}_strip", "bulb", cx + w / 2.0, cy, ztop + 272.0, ztop + 279.0, 6.0, d - 40.0)


def festoon(f, tag, corners, ztop=0.0):
    """Dark poles at corners with sagging lit wires between consecutive pairs (a closed loop)."""
    for (lx, ly) in corners:
        f.cyl(f"{tag}_pole", "blackmetal", lx, ly, ztop, ztop + 300.0, 4.5)
        f.box(f"{tag}_cap", "bulb", lx, ly, ztop + 300.0, ztop + 308.0, 10.0, 10.0)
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
                f.box(f"{tag}_bulb", "bulb", p[0], p[1], p[2] - 12.0, p[2] - 4.0, 7.0, 7.0)
            prev = p


def pendant(f, tag, lx, ly, z_top, z_globe):
    """A globe pendant hanging on a thin black rod from the vault underside at z_top."""
    f.cyl(f"{tag}_rod", "blackmetal", lx, ly, z_globe + 14.0, z_top, 1.6)
    f.cyl(f"{tag}_cap", "blackmetal", lx, ly, z_globe + 8.0, z_globe + 16.0, 9.0)
    f.ell(f"{tag}_globe", "bulb", lx, ly, z_globe, 11.0, 11.0, 14.0)


# ------------------------------------------------------------------ shell: walls, vault, facade, floors
def build_back_wall(f, plan):
    """Back wall built round three true recessed candle niches (cavity 140 deep into the wall)."""
    found = plan["found_rel"]
    cx = (CAVE_BACK + BACK_OUT) / 2.0
    thick = CAVE_BACK - BACK_OUT
    # Bands below and above the niches (niches: z 110..310, width 130 at ly -720/0/720).
    # The top band runs to 700 so no slit opens between the vault shells at the back.
    f.box("back_low", "stone", cx, 0.0, found, 110.0, thick, 2 * WALL_OUT)
    f.box("back_top", "stone", cx, 0.0, 310.0, 700.0, thick, 2 * WALL_OUT)
    pier_ranges = ((-WALL_OUT, -785.0), (-655.0, -65.0), (65.0, 655.0), (785.0, WALL_OUT))
    for (y0, y1) in pier_ranges:
        f.box("back_pier", "stone", cx, (y0 + y1) / 2.0, 110.0, 310.0, thick, y1 - y0)
    for c in (-720.0, 0.0, 720.0):
        # Niche back panel, cheeks and a proud stone shelf the candles stand on (shelf top z110).
        f.box("niche_back", "darkstone", -1497.0, c, 110.0, 310.0, 16.0, 130.0)
        for s in (-1.0, 1.0):
            f.box("niche_cheek", "stonedark", -1420.0, c + s * 58.0, 110.0, 310.0, 140.0, 14.0)
        f.box("niche_shelf", "stonelight", -1412.0, c, 94.0, 110.0, 156.0, 150.0)
        f.box("niche_lintel", "limestone", -1344.0, c, 310.0, 332.0, 28.0, 168.0)   # proud trim over the mouth
        for dy, h in ((-36.0, 17.0), (0.0, 23.0), (36.0, 14.0)):
            candle(f, -1438.0, c + dy, 110.0, h=h, r=4.2)
    # Rock annex behind the wall: the hill mass the cave is cut into.
    f.box("back_annex", "rockface", -1610.0, 0.0, found, 580.0, 180.0, 2500.0)
    f.box("back_annex_cap", "rockdark", -1610.0, 0.0, 580.0, 650.0, 196.0, 2300.0)
    bump("back wall with niches")


def build_side_walls(f, plan):
    """Side walls from below the lowest ground to the vault springing, with course ledges outside."""
    found = plan["found_rel"]
    for s in (-1.0, 1.0):
        f.box(f"side_wall{'p' if s > 0 else 'm'}", "stone", -675.0, s * (CAVE_LY + 115.0), found, VAULT_SPRING + 20.0,
              1350.0, 230.0)
        # Exterior course ledges (proud of the outer face) so the flank reads as coursed stone.
        for z0 in (140.0, 270.0):
            f.box(f"side_ledge{'p' if s > 0 else 'm'}", "stonedark", -675.0, s * (WALL_OUT + 9.0), z0, z0 + 18.0,
                  1350.0, 18.0)
        # Interior skirting and a dark trim line, proud of the inner face.
        f.box(f"side_skirt{'p' if s > 0 else 'm'}", "stonedark", -675.0, s * (CAVE_LY - 8.0), 0.0, 18.0, 1350.0, 16.0)
        f.box(f"side_trim{'p' if s > 0 else 'm'}", "darkstone", -675.0, s * (CAVE_LY - 7.0), 298.0, 314.0, 1350.0, 14.0)
        # Pilasters proud of the inner face, with limestone capitals just under the springing.
        # The fireplace wall skips the centre pilaster: the fire surround stands there instead.
        for lx in (-1150.0, -700.0, -250.0):
            if s < 0.0 and lx == -700.0:
                continue
            f.box(f"pilaster{'p' if s > 0 else 'm'}", "darkstone", lx, s * (CAVE_LY - 23.0), 18.0, VAULT_SPRING, 120.0, 46.0)
            f.box(f"pilcap{'p' if s > 0 else 'm'}", "limestone", lx, s * (CAVE_LY - 27.0), 336.0, 360.0, 152.0, 54.0)
    bump("side walls")


def build_vaults(f, plan):
    """Interior barrel vault (straight chords between parabola points) and the rock shell over it."""
    # Interior segments: centres on the parabola, chord length +8 so joints close by embedding.
    pts = [(-CAVE_LY + 2 * CAVE_LY * i / 8.0) for i in range(9)]
    for i in range(8):
        y0, y1 = pts[i], pts[i + 1]
        z0, z1 = vault_z(y0), vault_z(y1)
        ln = math.hypot(y1 - y0, z1 - z0) + 8.0
        roll = math.degrees(math.atan2(z1 - z0, y1 - y0))
        f.boxc(f"vault_in{i}", "stonedark", CAVE_BACK + 677.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0,
               1360.0, ln, 22.0, roll=roll)
    # Outer rock shell: same curve lifted 105, wider span, thicker slabs.
    opts = [(-1240.0 + 2480.0 * i / 8.0) for i in range(9)]
    for i in range(8):
        y0, y1 = opts[i], opts[i + 1]
        z0 = vault_z(max(-1150.0, min(1150.0, y0)), 1150.0) + 105.0 + 28.0 * (1.0 - (y0 / 1240.0) ** 2)
        z1 = vault_z(max(-1150.0, min(1150.0, y1)), 1150.0) + 105.0 + 28.0 * (1.0 - (y1 / 1240.0) ** 2)
        ln = math.hypot(y1 - y0, z1 - z0) + 10.0
        roll = math.degrees(math.atan2(z1 - z0, y1 - y0))
        mk = "rockface" if i % 2 == 0 else "rockdark"
        f.boxc(f"vault_rock{i}", mk, CAVE_BACK + 677.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0,
               1370.0, ln, 40.0, roll=roll)
    # Stone ribs across the vault underside, following the same chords, proud 15 below the lining.
    for rib_lx in (-1125.0, -775.0, -425.0):
        for i in range(8):
            y0, y1 = pts[i], pts[i + 1]
            z0, z1 = vault_z(y0), vault_z(y1)
            ln = math.hypot(y1 - y0, z1 - z0) + 4.0
            roll = math.degrees(math.atan2(z1 - z0, y1 - y0))
            f.boxc("vault_rib", "darkstone", rib_lx, (y0 + y1) / 2.0, (z0 + z1) / 2.0 - 14.0,
                   30.0, ln, 24.0, roll=roll)
    # Eave skirts cover the wall/vault junction outside; ridge boulders sit along the crown.
    for s in (-1.0, 1.0):
        f.box(f"eave_skirt{'p' if s > 0 else 'm'}", "rockdark", CAVE_BACK + 677.0, s * 1340.0, 360.0, 505.0, 1370.0, 200.0)
    for (lx, rx, ry, rz, yw) in ((-1200.0, 170.0, 130.0, 68.0, 20.0), (-850.0, 140.0, 115.0, 60.0, 75.0),
                                 (-500.0, 180.0, 135.0, 72.0, 130.0), (-150.0, 150.0, 120.0, 62.0, 190.0)):
        f.ell("ridge_boulder", "rockface", lx, 0.0, 716.0 + rz * 0.25, rx, ry, rz, yaw=yw)
    bump("vaults")


def build_facade(f, plan, rng):
    """The stone entrance facade: coursed jambs, header, proud arch stones, quoins, wing walls."""
    found = plan["found_rel"]
    # Jambs either side of the 420-wide opening, in three courses with a stepped-back middle course.
    courses = [(found, 150.0, 170.0), (150.0, 320.0, 164.0), (320.0, 470.0, 170.0)]
    for s in (-1.0, 1.0):
        for ci, (z0, z1, front) in enumerate(courses):
            mk = "stone" if ci != 1 else "stonelight"
            f.box(f"jamb{'p' if s > 0 else 'm'}_{ci}", mk, front / 2.0, s * (ARCH_R + (FACADE_LY - ARCH_R) / 2.0),
                  z0, z1, front, FACADE_LY - ARCH_R)
        # Limestone quoins wrapping the outer corners, proud front and side.
        for qi in range(4):
            z0 = qi * 118.0
            f.box(f"quoin{'p' if s > 0 else 'm'}_{qi}", "limestone", 95.0, s * 1392.0, z0, z0 + 118.0, 190.0, 56.0)
        # Dark lining panel on the jamb's inner face inside the opening.
        f.box(f"arch_line{'p' if s > 0 else 'm'}", "darkstone", 85.0, s * (ARCH_R - 6.0), 0.0, ARCH_SPRING, 170.0, 12.0)
    # Header over the arch in two courses; the arch stones sit 13 cm proud of its face.
    f.box("header_lo", "stone", 85.0, 0.0, 470.0, 610.0, 170.0, 2 * FACADE_LY)
    f.box("header_hi", "stonelight", 87.0, 0.0, 610.0, 745.0, 174.0, 2 * FACADE_LY)
    # Voussoir arch stones: nine radial stones on a 255 mid-radius, keystone at the crown.
    for i in range(9):
        th = math.pi * i / 8.0
        ly = 255.0 * math.cos(th)
        zc = ARCH_SPRING + 255.0 * math.sin(th)
        roll = math.degrees(math.atan2(math.cos(th), -math.sin(th)))   # tangent along local y
        mk = "granite" if i == 4 else "limestone"
        depth = 112.0 if i == 4 else 94.0
        f.boxc(f"arch_stone{i}", mk, 85.0, ly, zc, 196.0, 92.0, depth, roll=roll)
    # Threshold stone through the opening, flush with cave and terrace floors.
    f.box("threshold", "granite", 90.0, 0.0, -18.0, 0.0, 180.0, 460.0)
    # Wing retaining walls stepping back into the hill from each facade corner, with stone copings.
    # Segment centres run along the wing direction from the facade corner (lx 85, ly +-1400).
    for s in (-1.0, 1.0):
        yaw_rel = math.degrees(math.atan2(s * 370.0, -430.0))
        dx, dy = math.cos(math.radians(yaw_rel)), math.sin(math.radians(yaw_rel))
        for i, top in enumerate((560.0, 430.0, 310.0)):
            dist = 280.0 + i * 430.0
            lx = 85.0 + dx * dist
            ly = s * FACADE_LY + dy * dist
            f.box(f"wing{'p' if s > 0 else 'm'}_{i}", "stone", lx, ly, found, top, 560.0, 64.0, yaw=yaw_rel)
            f.box(f"wingcap{'p' if s > 0 else 'm'}_{i}", "limestone", lx, ly, top, top + 14.0, 560.0, 84.0, yaw=yaw_rel)
    # Boulders at the facade foot and along the wings, seated on the traced ground there.
    for (lx, ly, rx, ry, rz) in BOULDERS:
        gz = ground_rel(plan, lx, ly)
        if gz is None:
            log(f"  boulder at ({lx:.0f}, {ly:.0f}): no traced ground, skipped")
            continue
        f.ell("foot_boulder", "rockface", lx, ly, gz + rz * 0.35, rx, ry, rz, yaw=rng.uniform(0.0, 360.0))
    bump("facade with arch")


def build_floors(f, plan):
    """Cave stone tiles on a dark slab, terrace pavers on concrete, retaining foundations."""
    # Cave floor: dark slab (the joints) + limestone tiles 5 thick, tops at 0.
    f.box("cave_slab", "stonedark", CAVE_BACK / 2.0, 0.0, -40.0, -5.0, -CAVE_BACK, 2 * CAVE_LY)
    nx, ny = 12, 21
    for i in range(nx):
        for j in range(ny):
            f.boxc("cave_tile", "limestone", CAVE_BACK + (i + 0.5) * (-CAVE_BACK) / nx,
                   -CAVE_LY + (j + 0.5) * 2 * CAVE_LY / ny, -2.5,
                   (-CAVE_BACK) / nx - 2.0, 2 * CAVE_LY / ny - 2.0, 5.0)
    # Terrace: concrete slab, paver field, dark edge bands front and sides.
    f.box("terr_slab", "concrete", (FACADE_FRONT + 10.0 + TERR_FRONT) / 2.0, 0.0, -40.0, -5.0,
          TERR_FRONT - FACADE_FRONT - 10.0, 2 * FACADE_LY)
    nx, ny = 12, 25
    tx0 = FACADE_FRONT + 10.0
    for i in range(nx):
        for j in range(ny):
            f.boxc("terr_paver", "pavers", tx0 + (i + 0.5) * (TERR_FRONT - tx0) / nx,
                   -FACADE_LY + (j + 0.5) * 2 * FACADE_LY / ny, -2.5,
                   (TERR_FRONT - tx0) / nx - 2.0, 2 * FACADE_LY / ny - 2.0, 5.0)
    # Edge bands 6 proud of the tiles; the front band stops at the stair gap and the side bands
    # butt its ends, so no two band tops overlap.
    for s in (-1.0, 1.0):
        f.box(f"terr_band_f{'p' if s > 0 else 'm'}", "stonedark", TERR_FRONT - 45.0, s * 770.0, -5.0, 1.0, 50.0, 1260.0)
        f.box(f"terr_band_s{'p' if s > 0 else 'm'}", "stonedark", (tx0 + TERR_FRONT - 70.0) / 2.0, s * (FACADE_LY - 45.0),
              -5.0, 1.0, TERR_FRONT - 70.0 - tx0, 50.0)
    # Retaining foundations under the terrace edges, tops butting the slab underside, faces proud 4-6.
    tf = plan["terr_found_rel"]
    f.box("terr_found_f", "stonedark", TERR_FRONT - 22.0, 0.0, tf, -40.0, 52.0, 2 * FACADE_LY + 8.0)
    for s in (-1.0, 1.0):
        f.box(f"terr_found_s{'p' if s > 0 else 'm'}", "stonedark", (tx0 + TERR_FRONT) / 2.0, s * (FACADE_LY - 20.0),
              tf, -40.0, TERR_FRONT - tx0, 52.0)
    bump("floors and terrace foundations")


def glass_rail_along_x(f, tag, lx0, lx1, ly, ztop, step=200.0):
    """Frameless glass balustrade along local x at (ly): steel shoe, glass, posts, top rail."""
    f.box(f"{tag}_shoe", "steel", (lx0 + lx1) / 2.0, ly, ztop + 28.0, ztop + 40.0, abs(lx1 - lx0), 16.0)
    f.box(f"{tag}_glass", "glass", (lx0 + lx1) / 2.0, ly, ztop + 40.0, ztop + 102.0, abs(lx1 - lx0), 8.0)
    f.box(f"{tag}_toprail", "steel", (lx0 + lx1) / 2.0, ly, ztop + 102.0, ztop + 110.0, abs(lx1 - lx0), 14.0)
    n = max(1, int(round((lx1 - lx0) / step)))
    for i in range(n + 1):
        lx = lx0 + (lx1 - lx0) * i / n
        f.box(f"{tag}_post", "steel", lx, ly, ztop + 28.0, ztop + 102.0, 10.0, 10.0)


def glass_rail_along_y(f, tag, lx, ly0, ly1, ztop, step=200.0):
    """Frameless glass balustrade along local y at (lx)."""
    f.box(f"{tag}_shoe", "steel", lx, (ly0 + ly1) / 2.0, ztop + 28.0, ztop + 40.0, 16.0, abs(ly1 - ly0))
    f.box(f"{tag}_glass", "glass", lx, (ly0 + ly1) / 2.0, ztop + 40.0, ztop + 102.0, 8.0, abs(ly1 - ly0))
    f.box(f"{tag}_toprail", "steel", lx, (ly0 + ly1) / 2.0, ztop + 102.0, ztop + 110.0, 14.0, abs(ly1 - ly0))
    n = max(1, int(round((ly1 - ly0) / step)))
    for i in range(n + 1):
        ly = ly0 + (ly1 - ly0) * i / n
        f.box(f"{tag}_post", "steel", lx, ly, ztop + 28.0, ztop + 102.0, 10.0, 10.0)


def build_terrace_rails(f, plan):
    """Stone curbs and glass rails round the terrace, with a stair gap and lit piers at the front."""
    # Front curb runs (gap ly -110..110 for the stair) and side curbs butt-ended at the corners.
    for s in (-1.0, 1.0):
        f.box(f"curb_f{'p' if s > 0 else 'm'}", "stonedark", TERR_FRONT - 32.0, s * 755.0, 0.0, 28.0, 64.0, 1290.0)
        f.box(f"pier{'p' if s > 0 else 'm'}", "stone", TERR_FRONT - 32.0, s * 98.0, 0.0, 95.0, 64.0, 24.0)
        f.box(f"piercap{'p' if s > 0 else 'm'}", "bulb", TERR_FRONT - 32.0, s * 98.0, 95.0, 103.0, 70.0, 30.0)
        f.box(f"curb_s{'p' if s > 0 else 'm'}", "stonedark", (FACADE_FRONT + TERR_FRONT - 64.0) / 2.0, s * (FACADE_LY - 14.0),
              0.0, 28.0, TERR_FRONT - 64.0 - FACADE_FRONT, 28.0)
        # Corner post closing the glass-rail corner; its finial sits proud of the top rails.
        f.box(f"corner_post{'p' if s > 0 else 'm'}", "steel", TERR_FRONT - 22.0, s * (FACADE_LY - 14.0), 28.0, 116.0, 18.0, 18.0)
    glass_rail_along_y(f, "rail_f_l", TERR_FRONT - 22.0, -FACADE_LY + 23.0, -122.0, 0.0)
    glass_rail_along_y(f, "rail_f_r", TERR_FRONT - 22.0, 122.0, FACADE_LY - 23.0, 0.0)
    for s in (-1.0, 1.0):
        glass_rail_along_x(f, f"rail_s{'p' if s > 0 else 'm'}", FACADE_FRONT + 10.0, TERR_FRONT - 31.0, s * (FACADE_LY - 14.0), 0.0)
    bump("terrace rails")


def build_stair(f, plan):
    """A solid stone stair from the terrace front down the slope to a landing, cheek walls per tread."""
    land = plan["land_rel"]
    drop = -land
    intervals = max(2, int(math.ceil(drop / 17.0)))
    steps = intervals - 1
    riser = drop / intervals
    run = (STAIR_END - TERR_FRONT) / steps
    for i in range(1, steps + 1):
        top = -riser * i
        lx0 = TERR_FRONT + (i - 1) * run
        f.box(f"stair_{i}", "stonelight", lx0 + run / 2.0, 0.0, top - 170.0, top, run, 240.0)
        for s in (-1.0, 1.0):
            f.box(f"stair_cheek{'p' if s > 0 else 'm'}_{i}", "stone", lx0 + run / 2.0, s * 126.0,
                  top - 170.0, top + 40.0, run, 12.0)
    # Landing slab on a buried foundation, lantern bollards at its far corners.
    f.box("landing", "stonedark", (STAIR_END + LAND_END) / 2.0, 0.0, land - 190.0, land,
          LAND_END - STAIR_END, 340.0)
    f.box("landing_edge", "limestone", LAND_END - 30.0, 0.0, land - 16.0, land + 2.0, 56.0, 340.0)
    for s in (-1.0, 1.0):
        wx, wy = f.world(LAND_END - 90.0, s * 140.0)
        f.b.cyl("land_bol_pole", "blackmetal", wx, wy, f.oz + land - 55.0, 270.0, 4.5)
        f.b.ell("land_bol_globe", "glow", wx, wy, f.oz + land + 82.0, 8.0, 8.0, 10.0)
        f.b.cyl("land_bol_cap", "blackmetal", wx, wy, f.oz + land + 92.0, 5.0, 6.0)
    bump(f"stair {steps} treads to landing")


# ------------------------------------------------------------------ interior
def build_bar(f, rng):
    """The long bar along the left wall: fluted stone front, granite top, stools, lit back-bar."""
    # Counter body, fluted front strips (proud of the room face), granite top with overhang.
    f.box("bar_body", "darkstone", -675.0, 922.0, 0.0, 102.0, 950.0, 85.0)
    for lx in range(-1130, -219, 42):
        f.box("bar_flute", "blackmetal", float(lx), 874.0, 8.0, 94.0, 16.0, 12.0)
    f.box("bar_top", "granite", -675.0, 920.0, 102.0, 116.0, 990.0, 130.0)
    f.box("bar_strip", "bulb", -675.0, 862.0, 92.0, 100.0, 900.0, 15.0)   # warm strip tucked under the top overhang
    # Brass foot rail along the room face on three posts.
    f.rod("bar_footrail", "brass", -675.0, 848.0, 28.0, 900.0, 4.0, pitch=90.0)
    for lx in (-1050.0, -675.0, -300.0):
        f.cyl("bar_rail_post", "blackmetal", lx, 848.0, 0.0, 28.0, 3.0)
        f.cyl("bar_rail_foot", "blackmetal", lx, 848.0, 0.0, 6.0, 12.0)
    # Six stools facing the bar (+ly).
    for lx in (-1050.0, -890.0, -730.0, -570.0, -410.0, -250.0):
        f.cyl("stool_seat", "cream", lx, 760.0, 74.0, 86.0, 21.0)
        f.cyl("stool_rim", "blackmetal", lx, 760.0, 68.0, 74.0, 23.0)
        f.cyl("stool_post", "blackmetal", lx, 760.0, 10.0, 68.0, 3.5)
        f.cyl("stool_foot", "blackmetal", lx, 760.0, 0.0, 10.0, 19.0)
    # Back-bar against the wall: posts, black back panel, three lit shelves with bottles.
    f.box("bb_post_l", "blackmetal", -1100.0, 1088.0, 0.0, 240.0, 14.0, 14.0)
    f.box("bb_post_r", "blackmetal", -250.0, 1088.0, 0.0, 240.0, 14.0, 14.0)
    f.box("bb_back", "black", -675.0, 1135.0, 0.0, 245.0, 950.0, 14.0)
    bottle_mks = ("bottle", "amber", "warmglass", "bottle")
    for si, z in enumerate((70.0, 125.0, 180.0)):
        f.box(f"bb_shelf{si}", "granite", -675.0, 1088.0, z, z + 6.0, 890.0, 56.0)
        f.box(f"bb_glow{si}", "shelfglow", -675.0, 1062.0, z - 8.0, z, 850.0, 10.0)
        for k in range(14):
            lx = -1085.0 + k * 62.0 + rng.uniform(-7.0, 7.0)
            h = rng.uniform(24.0, 38.0)
            f.cyl(f"bb_bottle{si}_{k}", bottle_mks[(k + si) % 4], lx, 1088.0, z + 6.0, z + 6.0 + h, 5.0)
    # Pendants over the counter, hung from the vault underside at ly 920.
    for lx in (-1000.0, -675.0, -350.0):
        pendant(f, "bar_pendant", lx, 920.0, vault_z(920.0) - 12.0, 335.0)
    f.light("bar_light", -675.0, 900.0, 320.0, 1500.0, 2500.0)
    bump("long bar")


def build_fireplace(f):
    """Fireplace in the right wall: stone surround, black firebox, embers and logs, mantel candles."""
    # Surround jambs and lintel proud of the inner face (ly -1150), granite mantel shelf.
    for lx in (-780.0, -520.0):
        f.box("fp_jamb", "stone", lx, -1120.0, 0.0, 190.0, 70.0, 60.0)
    f.box("fp_lintel", "stonelight", -650.0, -1117.0, 190.0, 240.0, 330.0, 65.0)
    f.box("fp_mantel", "granite", -650.0, -1115.0, 240.0, 256.0, 390.0, 90.0)
    # Firebox: black back panel set on the wall face, dark cheeks giving it depth.
    f.box("fp_back", "black", -650.0, -1143.0, 8.0, 190.0, 230.0, 14.0)
    for lx in (-736.0, -564.0):
        f.box("fp_cheek", "darkstone", lx, -1113.0, 8.0, 190.0, 18.0, 46.0)
    f.box("fp_hearth", "stonedark", -650.0, -1065.0, 0.0, 14.0, 360.0, 170.0)
    # Ember bed and stacked logs (axis along lx, pitch 90).
    f.box("fp_embers", "bulb", -650.0, -1090.0, 14.0, 28.0, 160.0, 60.0)
    for (ly, zc) in ((-1104.0, 36.0), (-1088.0, 36.0), (-1072.0, 36.0), (-1092.0, 50.0)):
        f.rod("fp_log", "darkstone", -650.0, ly, zc, 140.0, 6.5, pitch=90.0)
    # Mantel candles and a small stack of books (dark boxes, no browns).
    for lx in (-770.0, -650.0, -530.0):
        candle(f, lx, -1115.0, 256.0, h=15.0, r=4.0)
    f.box("fp_books", "navy", -490.0, -1120.0, 256.0, 278.0, 46.0, 34.0)
    f.box("fp_books2", "blackmetal", -490.0, -1120.0, 278.0, 292.0, 38.0, 28.0)
    f.light("fp_light", -650.0, -950.0, 130.0, 800.0, 1700.0, rgb=(255, 165, 85))
    bump("fireplace")


def build_banquette(f):
    """Banquette along the back wall under the candle niches, with three round tables."""
    f.box("banq_base", "darkstone", -1240.0, 0.0, 0.0, 42.0, 180.0, 1900.0)
    for c in (-792.0, -475.0, -158.0, 158.0, 475.0, 792.0):
        f.box("banq_seat", "velvet", -1232.0, c, 42.0, 58.0, 165.0, 300.0)
        f.box("banq_back", "velvet", -1318.0, c, 58.0, 118.0, 42.0, 300.0, pitch=-10.0)
    for ly in (-600.0, 0.0, 600.0):
        f.box("banq_pillow", "navy", -1285.0, ly, 58.0, 94.0, 36.0, 46.0, pitch=-10.0, yaw=12.0)
    for ly in (-550.0, 0.0, 550.0):
        round_table(f, "banq_table", -1000.0, ly)
    bump("banquette")


def build_side_niches(f):
    """Applied candle alcoves on the fireplace wall (ly-): one between the back pilaster and the
    fire, one by the mouth. Framed dark panel, granite shelf, candles. (The bar wall carries the
    back-bar instead.)"""
    for lx in (-950.0, -75.0):
        f.box("alcove_back", "darkstone", lx, -1146.0, 150.0, 265.0, 110.0, 8.0)
        for dx in (-55.0, 55.0):
            f.box("alcove_side", "stonelight", lx + dx, -1135.0, 140.0, 275.0, 14.0, 30.0)
        f.box("alcove_top", "stonelight", lx, -1135.0, 265.0, 282.0, 124.0, 30.0)
        f.box("alcove_shelf", "granite", lx, -1120.0, 132.0, 150.0, 130.0, 60.0)
        candle(f, lx - 26.0, -1122.0, 150.0, h=16.0, r=4.0)
        candle(f, lx + 26.0, -1122.0, 150.0, h=12.0, r=4.0)
    bump("side candle alcoves")


def build_lounge(f):
    """Centre lounge: sofa and armchairs facing each other across a coffee table, fire behind the chairs."""
    sofa(f, "sofa_main", -650.0, -330.0, yaw=-90.0)
    armchair(f, "chair_a", -950.0, -880.0, yaw=90.0)
    armchair(f, "chair_b", -350.0, -880.0, yaw=90.0)
    coffee_table(f, "ctab_main", -650.0, -580.0, along_x=True)
    round_table(f, "side_round", -650.0, -920.0)
    # A second round table with two chairs near the mouth on the bar side, clear of the stools.
    round_table(f, "entry_table", -280.0, 420.0)
    for a, (lx, ly) in enumerate(((-280.0, 285.0), (-280.0, 555.0))):
        g = f.sub(lx, ly, 90.0 if a == 0 else -90.0)
        g.box("entry_chair_seat", "cream", 0.0, 0.0, 42.0, 50.0, 46.0, 46.0)
        g.box("entry_chair_back", "blackmetal", -22.0, 0.0, 50.0, 96.0, 6.0, 46.0)
        for sx in (-18.0, 18.0):
            for sy in (-18.0, 18.0):
                g.box("entry_chair_leg", "blackmetal", sx, sy, 0.0, 42.0, 4.0, 4.0)
    # Planters inside: one by the mouth on the lounge side, one clear of the bar stools on the other.
    planter_shrub(f, "entry_plant_l", -90.0, 640.0, big=True)
    planter_shrub(f, "entry_plant_r", -170.0, -880.0, big=True)
    # Centre pendants over the lounge and the banquette tables.
    pendant(f, "lounge_pendant", -650.0, -500.0, vault_z(-500.0) - 12.0, 400.0)
    pendant(f, "banq_pendant", -1000.0, 0.0, vault_z(0.0) - 12.0, 420.0)
    f.light("lounge_light", -650.0, -550.0, 330.0, 1100.0, 2300.0)
    bump("lounge seating")


def build_interior(f, plan, rng):
    build_fireplace(f)
    build_banquette(f)
    build_side_niches(f)
    build_bar(f, rng)
    build_lounge(f)


# ------------------------------------------------------------------ terrace dressing
def build_fire_table(f, tag, lx, ly):
    """A low stone fire table with glowing embers and dark logs, sofas either side along lx."""
    f.box(f"{tag}_base", "darkstone", lx, ly, 0.0, 52.0, 95.0, 170.0)
    f.box(f"{tag}_rim_f", "steel", lx + 44.0, ly, 52.0, 60.0, 8.0, 176.0)
    f.box(f"{tag}_rim_b", "steel", lx - 44.0, ly, 52.0, 60.0, 8.0, 176.0)
    f.box(f"{tag}_rim_l", "steel", lx, ly + 84.0, 52.0, 60.0, 80.0, 8.0)
    f.box(f"{tag}_rim_r", "steel", lx, ly - 84.0, 52.0, 60.0, 80.0, 8.0)
    f.box(f"{tag}_embers", "bulb", lx, ly, 50.0, 56.0, 72.0, 148.0)
    for k in (-1.0, 0.0, 1.0):
        f.rod(f"{tag}_log", "darkstone", lx + k * 18.0, ly, 62.0, 120.0, 6.0, roll=90.0)
    sofa(f, tag + "_sofa_w", lx - 230.0, ly, yaw=0.0)
    sofa(f, tag + "_sofa_e", lx + 230.0, ly, yaw=180.0)
    f.light(f"{tag}_light", lx, ly, 150.0, 700.0, 1800.0, rgb=(255, 170, 90))


def build_terrace(f, plan, name, rng):
    """Pergola dining, fire-table lounge, loungers, planters, festoons, sign and arch lanterns."""
    pergola(f, "dine_pg", 750.0, 850.0, 800.0, 760.0)
    dining_set(f, "dine_set", 750.0, 850.0)
    build_fire_table(f, "fire", 750.0, -700.0)
    for i, ly in enumerate((550.0, 800.0, 1050.0)):
        lounger(f, f"vl{i}", 1220.0, ly)
    side_table(f, "st1", 1220.0, 675.0)
    side_table(f, "st2", 1220.0, 925.0)
    for (lx, ly) in ((350.0, -1180.0), (250.0, 1220.0), (1350.0, -1220.0), (1350.0, 1220.0)):
        palm_planter(f, "terr_palm", lx, ly)
    planter_shrub(f, "terr_shrub_l", 620.0, -1210.0, big=True)
    festoon(f, "terr_fest", [(300.0, -1050.0), (300.0, 1050.0), (1420.0, 1050.0), (1420.0, -1050.0)])
    # Lit name plaque centred over the arch, proud of the header face, text in front of it.
    f.box("sign_plaque", "darkmetal", 181.0, 0.0, 598.0, 706.0, 22.0, 1040.0)
    f.box("sign_plaque_trim", "brass", 181.0, 0.0, 706.0, 714.0, 26.0, 1060.0)
    f.text("sign_name", name, 205.0, 0.0, 652.0, 44.0, (255, 214, 160))
    # Wall lanterns flanking the arch on the facade face.
    for s in (-1.0, 1.0):
        f.box(f"arch_lant_arm{'p' if s > 0 else 'm'}", "blackmetal", 182.0, s * 330.0, 338.0, 352.0, 26.0, 10.0)
        f.ell(f"arch_lant_globe{'p' if s > 0 else 'm'}", "bulb", 200.0, s * 330.0, 322.0, 11.0, 11.0, 15.0)
        f.cyl(f"arch_lant_cap{'p' if s > 0 else 'm'}", "blackmetal", 200.0, s * 330.0, 334.0, 342.0, 8.0)
    f.light("terr_light", 800.0, 0.0, 320.0, 1000.0, 2600.0)
    f.light("mouth_light", 260.0, 0.0, 360.0, 600.0, 1600.0)
    bump("terrace dressing " + name)


def build_site(b, plan, name, rng):
    f = Frame(b, plan["x"], plan["y"], plan["F"], plan["yaw"])
    build_back_wall(f, plan)
    build_side_walls(f, plan)
    build_vaults(f, plan)
    build_facade(f, plan, rng)
    build_floors(f, plan)
    build_terrace_rails(f, plan)
    build_stair(f, plan)
    build_interior(f, plan, rng)
    build_terrace(f, plan, name, rng)
    log(f"built '{name}' at ({plan['x']:.0f}, {plan['y']:.0f}) yaw {plan['yaw']:.0f} "
        f"({plan['label']}; floor z {plan['F']:.0f}, landing {plan['land_rel']:.0f} rel.)")


# ------------------------------------------------------------------ run
def main():
    load_materials()            # before anything is destroyed: a missing asset stops the run
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    # The channel and far-coast reaches sit inside city_clear's bay-water rectangle, so
    # allow_water=True (the par_cliff_bars precedent). Sites still need dry traced ground
    # at every sample; see evaluate().
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)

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
                    f"{MIN_SPACING:.0f} cm of a cave bar already built this run")
                return
        tag = f"b{built:02d}_"
        name = NAMES[built % len(NAMES)]
        # Axis-aligned bound of the whole rotated composition (back annex to landing, wings wide).
        corners = [rel(plan["x"], plan["y"], plan["yaw"], lx, ly)
                   for lx in (-1700.0, LAND_END) for ly in (-FP_LY, FP_LY)]
        x0 = min(c[0] for c in corners)
        x1 = max(c[0] for c in corners)
        y0 = min(c[1] for c in corners)
        y1 = max(c[1] for c in corners)
        z0, z1 = plan["zlo"], plan["F"] + 1100.0
        if not clear.is_clear(x0, x1, y0, y1, z0, z1, 200.0, what=f"{tag} {name} cave bar ({cand[3]})"):
            return
        build_site(b, plan, name, random.Random(6660 + built))
        clear.claim(x0, x1, y0, y1, z0, z1)
        centres.append((plan["x"], plan["y"]))
        built += 1
        bump("bars")
        log(f"built {name} at ({plan['x']:.0f}, {plan['y']:.0f}) facing {plan['yaw']:.0f} deg ({cand[3]})")

    ci = 0
    while ci < len(chan) and built < MAX_CHANNEL_FIRST:
        attempt(chan[ci])
        ci += 1
    log(f"ship-channel phase: {built} bar(s) built, {ci} candidates tried")
    bi = 0
    while bi < len(bay) and built < MAXB:
        attempt(bay[bi])
        bi += 1
    log(f"bay phase: {built} bar(s) built, {bi} candidates tried")
    while ci < len(chan) and built < MAXB:
        attempt(chan[ci])
        ci += 1
    log(f"channel fill phase: {built} bar(s) built, {ci}/{len(chan)} channel candidates tried")

    b.flush()
    log(f"done: {built} cave bars, {COUNT}")
    log(f"spots not clear: {clear.skipped}")
    if not built:
        log("WARNING: no cave-bar site passed every check this run; nothing was built")


try:
    main()
except Exception:  # noqa: BLE001
    log("ERROR")
    log(traceback.format_exc())
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")
except Exception:  # noqa: BLE001
    pass
print("PAR_CAVE_BARS DONE")
