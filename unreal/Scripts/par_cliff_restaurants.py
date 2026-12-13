"""par_cliff_restaurants: cliff-edge restaurants on the channel slopes (job 783).

SWARM.md job table, row 783, word for word:
"| 783 | `par_cliff_restaurants` | Cliff-edge restaurants on the channel slopes: cantilevered glass dining rooms with sea views and a terrace bar | `pcrsx_` | `City/Paradise/CliffRestaurants` |  | open |"

SWARM.md, "### Passes on 712-751 and paradise layer 7 (759-796, Dec 13)", word for
word (the part that governs this job): "777-796 are add-only hangouts for every
family, with the same rules as 739-758: own prefix and folder,
`city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and
log where that finds nothing, invented names, no people, no real brands, no browns
on furniture, never Ryan's tower, clear of every earlier job's pieces. ... Anything
in the bay stays clear of every boat lane. Every RULES.md pass holds. No final
pass."

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia.
Tons of places to hang out like clubs, bars, pubs, lounges rooftop views (like
Athens!)..."

What it builds (label prefix pcrsx_, folder City/Paradise/CliffRestaurants; engine
shapes and existing materials only, no new assets): up to 3 cliff-edge restaurants,
each a stone back house (kitchen/entry block with a roof-deck waiting lounge under a
pergola, reached by an outside stair) joined to a cantilevered full-glass dining
hall (steel beams and diagonal struts over the drop, mullioned glass on three
sides, tables with chairs, pendant bulbs, a glowing ceiling, a bar counter with
stools) that opens through a sliding-glass gap onto a lower terrace bar deck on
steel piles (bar with back-bar shelves, stools, a fire table with sofas, loungers,
planters and palms, festoon lights, a lit invented-name sign facing the water) and
an entry pad with gate piers and a second lit sign facing the hill path. Facing is
toward the water below: toward the ship-channel centreline.

Where (found at run time, nothing guessed in advance): both slopes of the
north-east sea channel city_ocean.py cut (heading HC 40 deg, cut half width 12 deg
plus 10 deg falloff), at angular offsets 40/46 deg off the centreline on each side
(clear of the mansions at 14/18/22, the cliff bars at 16/20/24, the lookouts at
27/33 and the sun decks at 30/36), radii 48000..63000 cm, up to 3 restaurants with
150 m between centres. Every candidate must pass, in order: River Walk keep-out at
centre and all four footprint corners (rw_keepout.py), outside the port search box
(district_plan.PORT_SEARCH, 3 km margin), dry traced ground at every back/mid
sample (the parts that stand on the slope) with at most 800 cm of variation, any
trace (dry land or water surface) under the mid/hall-front and terrace zones and a real
cliff drop or open water past the front rail, and the terrace deck at least 300 cm
over the water. Built centres keep 150 m apart. Anything failing a test, or blocked
by city_clear.Clearance, is skipped and logged.
- The whole reach lies inside city_clear's bay-water plan rectangle, so the
  Clearance is made with allow_water=True (the par_hilltop_lookouts /
  channel_mansions / beach_far_coast precedent: the shore hills are dry land inside
  that rectangle). The dry-ground and drop sampling above is the real water guard:
  any no-ground sample under a house or hall footing skips the site.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with
  pcrsx_, and nothing else. It never moves, hides, re-materials or deletes
  anything it did not make. Its "Removes" is nothing; it hides nothing. Materials
  are all loaded and checked before anything is destroyed.
- Every footprint is checked with city_clear.Clearance.is_clear before anything is
  placed for that site and claimed afterwards. Repeated parts are instanced (one
  ISM actor per part and material).
- Units are centimetres, z is up. Deck heights come from traced ground only
  (`clear.ground`), never a guessed height. No people, no real brands, invented
  names only, no browns. Point lights cast no shadows.

Run in the live editor (PC session only):
    py "Scripts/par_cliff_restaurants.py"
Log: par_cliff_restaurants.txt next to this script.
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

P = "pcrsx_"
FOLDER = "City/Paradise/CliffRestaurants"

WATER_Z = -3750.0
HC = 40.0                    # ship-channel heading, degrees (city_ocean.py)
CHANNEL_OFFS = (40.0, 46.0)  # deg off the channel centreline, each side (clear of 14-36 bands)
CHANNEL_RADII = (48000.0, 53000.0, 58000.0, 63000.0)
MAXB = 3
MIN_SPACING = 15000.0        # cm between built restaurant centres
PORT_BOX = (9000.0, 25000.0, 11000.0, 33000.0)   # district_plan.PORT_SEARCH grown by 3 km

# Footprint, local: lx forward toward the water, ly left. Entry pad -1900..-1700,
# back house -1700..-500, glass hall -500..+1100, terrace bar +1100..+2100.
LX0, LX1 = -1900.0, 2100.0
LYH = 1000.0
BACK_LX = (-1900.0, -1700.0, -1240.0, -780.0, -320.0, 100.0)  # must all be dry land
SAMPLE_LY = (-1000.0, -500.0, 0.0, 500.0, 1000.0)
MID_LX = (600.0,)            # beams pass over: any trace (dry or water) is enough
FRONT_LX = (1100.0, 1600.0, 2100.0)  # piles: any trace (dry or water) is enough
MAX_RANGE = 800.0            # max traced-ground range over the back samples a site can step into
FOUND_BELOW = 120.0          # foundation walls start this far under the lowest sampled ground
TERRACE_DROP = 130.0         # terrace bar deck below the dining deck

NAMES = ["AKROTIRI TABLE", "PELAGOS", "KYMATA", "THALASSI", "VOTSALO"]

# Existing materials only. Every path below was checked under unreal/Content on this branch. A key with
# no loadable path stops the run before anything is destroyed (RULES checklist item 8).
MATS = {
    "white": ["/Game/City/RealBuildings/M_RBT_Render"],
    "limestone": ["/Game/City/RealBuildings/M_RBT_Limestone"],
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
    "cream": ["/Game/City/StreetLife/M_Lifex_UmbCream"],
    "navy": ["/Game/City/StreetLife/M_Lifex_UmbNavy"],
    "leaf": ["/Game/City/StreetLife/M_Lifex_Leaf"],
    "leafb": ["/Game/City/StreetLife/M_Lifex_LeafA"],
    "soil": ["/Game/City/StreetLife/M_Lifex_Soil"],
    "planter": ["/Game/City/StreetLife/M_Lifex_PlanterStone"],
    "bulb": ["/Game/City/StreetLife/M_Lifex_BulbWarm"],
    "glow": ["/Game/City/StreetLife/M_Lifex_LampGlow"],
    "sign": ["/Game/City/RealBuildings/M_RBT_PavilionGlow"],
}

PALM = "/Game/Exterior/Props/SM_ext_palm"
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
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves a pcrsx_ actor to clean up next run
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


NO_SHADOW = ("glow", "bulb", "sign", "warm")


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
    """A local offset (lx forward toward the water, ly left) on an object at (ox, oy) turned yaw, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward (toward the water/view), ly left, z absolute. Parts take z0..z1."""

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

    def palm(self, label, lx, ly, z, s=0.9):
        x, y = self.world(lx, ly)
        self.b._put(label, PALM, None, xform(x, y, z, self.yaw, 0.0, 0.0, s, s, s))
        bump("palms")

    def sub(self, lx, ly, yaw=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.yaw + yaw)


# ------------------------------------------------------------------ site search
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


def dry(z):
    """True when a traced ground height is real dry land well over the water."""
    return z is not None and z > WATER_Z + 60.0


def wet_or_ground(z):
    """True when a trace hit something at or above the water (dry land or the water surface itself)."""
    return z is not None and z > WATER_Z - 200.0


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
    # Back samples: the entry pad, back house and hall footings must stand on dry land.
    back = {}
    for lx in BACK_LX:
        for ly in SAMPLE_LY:
            sx, sy = rel(x, y, yaw, lx, ly)
            z = clear.ground(sx, sy)
            back[(lx, ly)] = z
            if not dry(z):
                log(f"skip {label} at ({x:.0f}, {y:.0f}): back sample ({lx:.0f}, {ly:.0f}) "
                    f"ground {z} is water or no ground")
                return None
    bzs = list(back.values())
    if max(bzs) - min(bzs) > MAX_RANGE:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): back ground varies {max(bzs) - min(bzs):.0f} cm, "
            f"too steep to step into")
        return None
    # Mid samples (under the hall front): beams span, so any trace at/above the water is enough.
    for lx in MID_LX:
        for ly in SAMPLE_LY:
            sx, sy = rel(x, y, yaw, lx, ly)
            if not wet_or_ground(clear.ground(sx, sy)):
                log(f"skip {label} at ({x:.0f}, {y:.0f}): no trace at all under the hall front")
                return None
    # Front samples (under the terrace piles): any trace at/above the water is enough.
    for lx in FRONT_LX:
        for ly in SAMPLE_LY:
            sx, sy = rel(x, y, yaw, lx, ly)
            if not wet_or_ground(clear.ground(sx, sy)):
                log(f"skip {label} at ({x:.0f}, {y:.0f}): no trace at all under the terrace")
                return None
    zb = max(bzs) + 12.0          # dining deck: 12 cm over the highest traced ground under the house
    zt = zb - TERRACE_DROP
    if zt - WATER_Z < 300.0:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): terrace deck only {zt - WATER_Z:.0f} cm over the water")
        return None
    # The cliff itself: ground past the front rail must fall away steeply (or reach open water).
    drops = 0
    for ly in (-800.0, 0.0, 800.0):
        sx, sy = rel(x, y, yaw, LX1 + 1200.0, ly)
        z = clear.ground(sx, sy)
        if z is None or z <= WATER_Z + 120.0 or z <= zt - 250.0:
            drops += 1
    if drops < 2:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): no cliff drop past the front rail ({drops}/3 lines fall away)")
        return None
    return {"x": x, "y": y, "yaw": yaw, "label": label, "zb": zb, "zt": zt,
            "zlo": min(bzs) - FOUND_BELOW, "drops": drops}


# ------------------------------------------------------------------ shared builders
def glass_rail_along_x(f, tag, lx0, lx1, ly, ztop, step=200.0):
    """A frameless glass balustrade along local x at (ly): posts, a steel shoe and a glass panel."""
    n = max(1, int(round((lx1 - lx0) / step)))
    for i in range(n + 1):
        lx = lx0 + (lx1 - lx0) * i / n
        f.box(f"{tag}_post", "steel", lx, ly, ztop, ztop + 108.0, 8.0, 8.0)
    f.box(f"{tag}_shoe", "steel", (lx0 + lx1) / 2.0, ly, ztop, ztop + 12.0, abs(lx1 - lx0), 10.0)
    f.box(f"{tag}_glass", "roofglass", (lx0 + lx1) / 2.0, ly, ztop + 12.0, ztop + 105.0, abs(lx1 - lx0), 4.0)


def glass_rail_along_y(f, tag, lx, ly0, ly1, ztop, step=200.0):
    """A frameless glass balustrade along local y at (lx): posts, a steel shoe and a glass panel."""
    n = max(1, int(round((ly1 - ly0) / step)))
    for i in range(n + 1):
        ly = ly0 + (ly1 - ly0) * i / n
        f.box(f"{tag}_post", "steel", lx, ly, ztop, ztop + 108.0, 8.0, 8.0)
    f.box(f"{tag}_shoe", "steel", lx, (ly0 + ly1) / 2.0, ztop, ztop + 12.0, 10.0, abs(ly1 - ly0))
    f.box(f"{tag}_glass", "roofglass", lx, (ly0 + ly1) / 2.0, ztop + 12.0, ztop + 105.0, 4.0, abs(ly1 - ly0))


def sofa(f, tag, lx, ly, ztop, yaw=0.0):
    """A two-seat lounge sofa with cream cushions, facing local +x turned yaw."""
    g = f.sub(lx, ly, yaw)
    g.box(f"{tag}_base", "blackmetal", 0.0, 0.0, ztop, ztop + 38.0, 80.0, 210.0)
    g.box(f"{tag}_back", "blackmetal", -37.0, 0.0, ztop + 38.0, ztop + 85.0, 14.0, 210.0)
    g.box(f"{tag}_arm_l", "blackmetal", 0.0, 101.0, ztop + 38.0, ztop + 62.0, 80.0, 12.0)
    g.box(f"{tag}_arm_r", "blackmetal", 0.0, -101.0, ztop + 38.0, ztop + 62.0, 80.0, 12.0)
    g.box(f"{tag}_seat", "cream", 2.0, 0.0, ztop + 38.0, ztop + 54.0, 70.0, 196.0)
    g.box(f"{tag}_cush_l", "navy", -26.0, 50.0, ztop + 42.0, ztop + 78.0, 12.0, 88.0, pitch=-10.0)
    g.box(f"{tag}_cush_r", "navy", -26.0, -50.0, ztop + 42.0, ztop + 78.0, 12.0, 88.0, pitch=-10.0)


def coffee_table(f, tag, lx, ly, ztop):
    f.box(f"{tag}_top", "stonelight", lx, ly, ztop + 38.0, ztop + 44.0, 60.0, 110.0)
    for sx in (-22.0, 22.0):
        for sy in (-45.0, 45.0):
            f.box(f"{tag}_leg", "blackmetal", lx + sx, ly + sy, ztop, ztop + 38.0, 5.0, 5.0)


def dining_chair(f, tag, tx, ty, ang, ztop):
    """One dining chair at angle ang (deg, local) round a table at (tx, ty), facing the table."""
    r = math.radians(ang)
    g = f.sub(tx + 105.0 * math.cos(r), ty + 105.0 * math.sin(r), yaw=ang + 180.0)
    g.box(f"{tag}_seat", "cream", 0.0, 0.0, ztop + 44.0, ztop + 51.0, 46.0, 46.0)
    g.box(f"{tag}_backr", "blackmetal", -25.0, 0.0, ztop + 51.0, ztop + 98.0, 6.0, 46.0)
    g.box(f"{tag}_pad", "navy", -19.0, 0.0, ztop + 51.0, ztop + 88.0, 5.0, 38.0)
    for sx in (-18.0, 18.0):
        for sy in (-18.0, 18.0):
            g.box(f"{tag}_leg", "blackmetal", sx, sy, ztop, ztop + 44.0, 4.0, 4.0)


def dining_set(f, tag, lx, ly, ztop):
    """A round white table with four dining chairs facing it, and a pendant bulb above."""
    f.cyl(f"{tag}_top", "white", lx, ly, ztop + 70.0, ztop + 76.0, 65.0)
    f.cyl(f"{tag}_ped", "blackmetal", lx, ly, ztop, ztop + 70.0, 7.0)
    f.cyl(f"{tag}_foot", "blackmetal", lx, ly, ztop, ztop + 6.0, 30.0)
    for k, a in enumerate((45.0, 135.0, 225.0, 315.0)):
        dining_chair(f, f"{tag}_c{k}", lx, ly, a, ztop)
    f.cyl(f"{tag}_stem", "blackmetal", lx, ly, ztop + 250.0, ztop + 336.0, 2.0)
    f.box(f"{tag}_pend", "bulb", lx, ly, ztop + 232.0, ztop + 250.0, 12.0, 12.0)


def bar_stool(f, tag, lx, ly, ztop, yaw=0.0):
    g = f.sub(lx, ly, yaw)
    g.cyl(f"{tag}_seat", "cream", 0.0, 0.0, ztop + 72.0, ztop + 80.0, 21.0)
    g.cyl(f"{tag}_post", "blackmetal", 0.0, 0.0, ztop + 8.0, ztop + 72.0, 3.5)
    g.cyl(f"{tag}_foot", "blackmetal", 0.0, 0.0, ztop, ztop + 8.0, 20.0)


def lounger(f, tag, lx, ly, ztop, yaw=0.0):
    """A sun lounger: cushion on a black metal frame with legs, backrest raised toward -lx."""
    g = f.sub(lx, ly, yaw)
    g.box(f"{tag}_bed", "cream", 0.0, 0.0, ztop + 30.0, ztop + 44.0, 185.0, 70.0)
    g.box(f"{tag}_frame", "blackmetal", 0.0, 0.0, ztop + 21.0, ztop + 30.0, 178.0, 62.0)
    for sx in (-80.0, 80.0):
        for sy in (-26.0, 26.0):
            g.box(f"{tag}_leg", "blackmetal", sx, sy, ztop, ztop + 21.0, 6.0, 6.0)
    g.box(f"{tag}_rest", "cream", -72.0, 0.0, ztop + 44.0, ztop + 80.0, 60.0, 70.0, pitch=-28.0)


def planter_shrub(f, tag, lx, ly, ztop, big=False):
    """A stone planter with soil and an irregular multi-cluster shrub (no single smooth ball)."""
    r = 85.0 if big else 58.0
    f.cyl(f"{tag}_pot", "planter", lx, ly, ztop, ztop + 55.0, r)
    f.cyl(f"{tag}_soil", "soil", lx, ly, ztop + 50.0, ztop + 56.0, r - 8.0)
    f.ell(f"{tag}_bush_a", "leaf", lx, ly, ztop + 102.0, r * 0.72, r * 0.72, 46.0)
    f.ell(f"{tag}_bush_b", "leafb", lx + r * 0.42, ly - r * 0.3, ztop + 84.0, r * 0.46, r * 0.46, 32.0)
    f.ell(f"{tag}_bush_c", "leaf", lx - r * 0.38, ly + r * 0.34, ztop + 88.0, r * 0.42, r * 0.42, 30.0)
    f.ell(f"{tag}_bush_d", "leafb", lx + r * 0.1, ly + r * 0.44, ztop + 112.0, r * 0.34, r * 0.34, 26.0)


def palm_planter(f, tag, lx, ly, ztop):
    f.cyl(f"{tag}_pot", "planter", lx, ly, ztop, ztop + 62.0, 95.0)
    f.cyl(f"{tag}_soil", "soil", lx, ly, ztop + 57.0, ztop + 63.0, 87.0)
    f.palm(tag + "_palm", lx, ly, ztop + 58.0, 0.9)


def pergola(f, tag, cx, cy, w, d, ztop):
    """Four dark posts, perimeter beams and open slats over a w x d area at (cx, cy); a warm strip
    under the +lx beam."""
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box(f"{tag}_post", "blackmetal", cx + sx * w / 2.0, cy + sy * d / 2.0,
                  ztop, ztop + 280.0, 14.0, 14.0)
    f.box(f"{tag}_beam_f", "blackmetal", cx + w / 2.0, cy, ztop + 280.0, ztop + 296.0, 12.0, d + 20.0)
    f.box(f"{tag}_beam_b", "blackmetal", cx - w / 2.0, cy, ztop + 280.0, ztop + 296.0, 12.0, d + 20.0)
    # Side beams stop at the front/back beams' inner faces, so no beam tops overlap at the corners.
    f.box(f"{tag}_beam_l", "blackmetal", cx, cy + d / 2.0, ztop + 280.0, ztop + 296.0, w - 12.0, 12.0)
    f.box(f"{tag}_beam_r", "blackmetal", cx, cy - d / 2.0, ztop + 280.0, ztop + 296.0, w - 12.0, 12.0)
    x = cx - w / 2.0
    while x <= cx + w / 2.0:
        f.box(f"{tag}_slat", "darkmetal", x + 4.5, cy, ztop + 296.0, ztop + 304.0, 9.0, d + 20.0)
        x += 42.0
    f.box(f"{tag}_strip", "bulb", cx + w / 2.0, cy, ztop + 272.0, ztop + 279.0, 6.0, d - 40.0)


def umbrella(f, tag, lx, ly, ztop):
    """A shade umbrella: steel pole, eight alternating cream/navy panels pitched like a canopy,
    and a black finial."""
    f.cyl(f"{tag}_pole", "steel", lx, ly, ztop, ztop + 240.0, 4.0)
    for k in range(8):
        g = f.sub(lx, ly, k * 45.0)
        g.box(f"{tag}_panel", "cream" if k % 2 == 0 else "navy", 62.0, 0.0, ztop + 232.0,
              ztop + 246.0, 100.0, 100.0, pitch=12.0)
    f.cyl(f"{tag}_fin", "blackmetal", lx, ly, ztop + 246.0, ztop + 258.0, 3.0)


def festoon(f, tag, corners, ztop):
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


def fire_table(f, tag, lx, ly, ztop):
    """A low stone fire table: steel rim, glowing ember bed with dark logs, two sofas facing across it."""
    f.box(f"{tag}_base", "darkstone", lx, ly, ztop, ztop + 52.0, 95.0, 170.0)
    f.box(f"{tag}_rim_f", "steel", lx + 44.0, ly, ztop + 52.0, ztop + 60.0, 8.0, 176.0)
    f.box(f"{tag}_rim_b", "steel", lx - 44.0, ly, ztop + 52.0, ztop + 60.0, 8.0, 176.0)
    f.box(f"{tag}_rim_l", "steel", lx, ly + 84.0, ztop + 52.0, ztop + 60.0, 80.0, 8.0)
    f.box(f"{tag}_rim_r", "steel", lx, ly - 84.0, ztop + 52.0, ztop + 60.0, 80.0, 8.0)
    f.box(f"{tag}_embers", "bulb", lx, ly, ztop + 50.0, ztop + 56.0, 72.0, 148.0)
    for k in (-1.0, 0.0, 1.0):
        f.rod(f"{tag}_log", "darkstone", lx + k * 14.0, ly, ztop + 60.0, 120.0, 6.0, roll=90.0)
    sofa(f, tag + "_sofa_w", lx - 150.0, ly, ztop)
    sofa(f, tag + "_sofa_e", lx + 150.0, ly, ztop, yaw=180.0)


# ------------------------------------------------------------------ restaurant builders
def build_entry(f, tag, plan, name):
    """Entry pad behind the back house: a stone base block, pavers, gate piers with lit caps, a
    stone blade sign wall with the lit name facing the hill path (-lx)."""
    zb = plan["zb"]
    zlo = plan["zlo"]
    # Solid stone base block under the whole pad, inset 5 cm so its faces never sit
    # coplanar with the slab's, so the pad never floats over the slope.
    f.box(f"{tag}_base", "stone", -1835.0, 0.0, zlo, zb - 10.0, 120.0, 890.0)
    f.box(f"{tag}_padslab", "concrete", -1835.0, 0.0, zb - 35.0, zb - 5.0, 130.0, 900.0)
    for j in range(8):
        f.boxc(f"{tag}_padpav", "stonelight", -1835.0,
               -450.0 + (j + 0.5) * 900.0 / 8, zb - 2.5, 128.0, 900.0 / 8 - 2.0, 5.0)
    for s in (1.0, -1.0):
        f.box(f"{tag}_pier", "stone", -1860.0, s * 320.0, zb, zb + 190.0, 60.0, 60.0)
        f.box(f"{tag}_piercap", "bulb", -1860.0, s * 320.0, zb + 190.0, zb + 200.0, 64.0, 64.0)
    # Blade sign wall with the name facing the arriving path (-lx): the text sits 6 cm in front
    # of the wall face, facing -x (yaw 180), so it never sits inside the stone.
    f.box(f"{tag}_signwall", "stone", -1885.0, 280.0, zb, zb + 230.0, 20.0, 300.0)
    f.text(f"{tag}_sign", name, -1901.0, 280.0, zb + 135.0, 38.0, (255, 214, 160), yaw=180.0)


def build_back_house(f, tag, plan):
    """Stone back house: kitchen/entry block with a roof-deck waiting lounge under a pergola,
    reached by an outside stair on the +ly side."""
    zb = plan["zb"]
    zlo = plan["zlo"]
    # Foundation: back wall and side walls from below the lowest ground to just under the slab
    # (tops 3 cm under the slab top, so no two visible faces are coplanar where they meet).
    f.box(f"{tag}_found_back", "stone", -1700.0, 0.0, zlo, zb - 8.0, 120.0, 1520.0)
    f.box(f"{tag}_found_L", "stone", -1100.0, 700.0, zlo, zb - 8.0, 1320.0, 120.0)
    f.box(f"{tag}_found_R", "stone", -1100.0, -700.0, zlo, zb - 8.0, 1320.0, 120.0)
    # Floor slab (top 5 under the deck) and paver field (ends clear of the hall pavers).
    f.box(f"{tag}_slab", "concrete", -1100.0, 0.0, zb - 35.0, zb - 5.0, 1200.0, 1400.0)
    for i in range(10):
        for j in range(13):
            f.boxc(f"{tag}_pav", "stonelight", -1645.0 + (i + 0.5) * 109.0,
                   -700.0 + (j + 0.5) * 1400.0 / 13, zb - 2.5, 107.0, 1400.0 / 13 - 2.0, 5.0)
    # Side walls (full run) and rear wall with a 460 cm entry opening at ly 0. A limestone
    # plinth course at the base and a dark coping at the top break the flat stone runs.
    for s in (1.0, -1.0):
        f.box(f"{tag}_wall_side", "stone", -1100.0, s * 680.0, zb, zb + 420.0, 1200.0, 40.0)
        f.box(f"{tag}_plinth_side", "limestone", -1100.0, s * 680.0, zb, zb + 60.0, 1210.0, 52.0)
        f.box(f"{tag}_cope_side", "darkmetal", -1100.0, s * 680.0, zb + 420.0, zb + 432.0,
              1210.0, 46.0)
    f.box(f"{tag}_wall_rear_l", "stone", -1700.0, 465.0, zb, zb + 420.0, 40.0, 470.0)
    f.box(f"{tag}_wall_rear_r", "stone", -1700.0, -465.0, zb, zb + 420.0, 40.0, 470.0)
    f.box(f"{tag}_plinth_rear_l", "limestone", -1700.0, 465.0, zb, zb + 60.0, 52.0, 470.0)
    f.box(f"{tag}_plinth_rear_r", "limestone", -1700.0, -465.0, zb, zb + 60.0, 52.0, 470.0)
    f.box(f"{tag}_cope_rear", "darkmetal", -1700.0, 0.0, zb + 420.0, zb + 432.0, 46.0, 1400.0)
    f.box(f"{tag}_lintel", "stone", -1700.0, 0.0, zb + 330.0, zb + 420.0, 40.0, 460.0)
    f.box(f"{tag}_door_glass_l", "glass", -1700.0, 160.0, zb, zb + 330.0, 8.0, 140.0)
    f.box(f"{tag}_door_glass_r", "glass", -1700.0, -160.0, zb, zb + 330.0, 8.0, 140.0)
    # Front wall (shared with the hall): stone ends, a glass band with a 300 cm open passage in
    # the middle (the walkable route from the house into the hall), and a header over the passage.
    for s in (1.0, -1.0):
        f.box(f"{tag}_front_seg", "stone", -500.0, s * 830.0, zb, zb + 420.0, 40.0, 340.0)
    f.box(f"{tag}_front_lintel", "stone", -500.0, 0.0, zb + 290.0, zb + 420.0, 40.0, 1320.0)
    f.box(f"{tag}_front_hdr", "blackmetal", -500.0, 0.0, zb + 230.0, zb + 290.0, 44.0, 300.0)
    for s in (1.0, -1.0):
        f.box(f"{tag}_front_glass", "glass", -503.0, s * 405.0, zb, zb + 290.0, 6.0, 510.0)
        for ly in (200.0, 330.0, 460.0, 590.0):
            f.box(f"{tag}_front_mull", "blackmetal", -503.0, s * ly, zb, zb + 290.0, 10.0, 10.0)
    # A warm glowing ceiling under the roof slab, and a service counter with stools inside.
    f.box(f"{tag}_ceil", "warm", -1100.0, 0.0, zb + 400.0, zb + 406.0, 1100.0, 1300.0)
    f.box(f"{tag}_svc", "blackmetal", -1100.0, 500.0, zb, zb + 104.0, 800.0, 90.0)
    f.box(f"{tag}_svctop", "stonelight", -1100.0, 500.0, zb + 104.0, zb + 112.0, 816.0, 106.0)
    f.box(f"{tag}_svcstrip", "bulb", -1100.0, 453.0, zb + 20.0, zb + 26.0, 720.0, 6.0)
    for lx in (-1400.0, -1100.0, -800.0):
        bar_stool(f, f"{tag}_svcst{int(lx)}", lx, 350.0, zb)
    # Roof slab with overhangs, dark perimeter fascia, parapet with a limestone cap, pavers.
    f.box(f"{tag}_roof", "white", -1100.0, 0.0, zb + 420.0, zb + 460.0, 1340.0, 1540.0)
    f.box(f"{tag}_fascia_f", "darkmetal", -430.0, 0.0, zb + 420.0, zb + 460.0, 14.0, 1554.0)
    f.box(f"{tag}_fascia_b", "darkmetal", -1770.0, 0.0, zb + 420.0, zb + 460.0, 14.0, 1554.0)
    for s in (1.0, -1.0):
        f.box(f"{tag}_fascia_s", "darkmetal", -1100.0, s * 770.0, zb + 420.0, zb + 460.0, 1326.0, 14.0)
    for s in (1.0, -1.0):
        if s < 0:
            f.box(f"{tag}_par_side", "white", -1100.0, s * 735.0, zb + 460.0, zb + 520.0, 1280.0, 30.0)
            f.box(f"{tag}_parcap_side", "limestone", -1100.0, s * 735.0, zb + 520.0, zb + 528.0, 1288.0, 38.0)
        else:
            # The +ly parapet stops at the stair landing gap (lx -800..-650).
            f.box(f"{tag}_par_side_a", "white", -1270.0, 735.0, zb + 460.0, zb + 520.0, 940.0, 30.0)
            f.box(f"{tag}_parcap_side_a", "limestone", -1270.0, 735.0, zb + 520.0, zb + 528.0, 948.0, 38.0)
            f.box(f"{tag}_par_side_b", "white", -555.0, 735.0, zb + 460.0, zb + 520.0, 190.0, 30.0)
            f.box(f"{tag}_parcap_side_b", "limestone", -555.0, 735.0, zb + 520.0, zb + 528.0, 198.0, 38.0)
    f.box(f"{tag}_par_back", "white", -1740.0, 0.0, zb + 460.0, zb + 520.0, 30.0, 1500.0)
    f.box(f"{tag}_parcap_back", "limestone", -1740.0, 0.0, zb + 520.0, zb + 528.0, 38.0, 1508.0)
    # The front parapet (overlooking the hall roof) runs full width: the stair lands through the
    # side gap, never here.
    f.box(f"{tag}_par_front", "white", -445.0, 0.0, zb + 460.0, zb + 520.0, 30.0, 1440.0)
    f.box(f"{tag}_parcap_front", "limestone", -445.0, 0.0, zb + 520.0, zb + 528.0, 38.0, 1448.0)
    for i in range(12):
        for j in range(14):
            f.boxc(f"{tag}_roofpav", "stonelight", -1690.0 + (i + 0.5) * 98.0,
                   -700.0 + (j + 0.5) * 1400.0 / 14, zb + 462.5, 96.0, 98.0, 5.0)
    # Roof-deck lounge: pergola, two sofas facing the coffee table, planters, a glow strip
    # hung just under the pergola's front beam.
    pergola(f, tag + "_roofpg", -1300.0, -250.0, 560.0, 640.0, zb + 465.0)
    sofa(f, tag + "_rsofa_a", -1300.0, -350.0, zb + 465.0, yaw=90.0)
    sofa(f, tag + "_rsofa_b", -1300.0, -100.0, zb + 465.0, yaw=-90.0)
    coffee_table(f, tag + "_rctab", -1300.0, -225.0, zb + 465.0)
    planter_shrub(f, tag + "_rpr_a", -1600.0, 550.0, zb + 465.0)
    planter_shrub(f, tag + "_rpr_b", -1000.0, 550.0, zb + 465.0)
    f.box(f"{tag}_roofstrip", "bulb", -1020.0, -250.0, zb + 737.0, zb + 744.0, 6.0, 600.0)
    # Outside stair on the +ly side: a pier, twin steel stringers and open stone treads climbing
    # from the entry pad level to the roof deck, landing through the side-parapet gap; a sloped
    # top rail and posts on the outer edge follow the climb.
    f.cyl(f"{tag}_st_pier", "concrete", -1500.0, 860.0, zlo, zb, 30.0)
    run_l, rise = 780.0, 460.0
    sl = math.hypot(run_l, rise)
    sp = math.degrees(math.atan2(rise, run_l))
    n = 26
    riser = rise / n
    for i in range(n):
        top = zb + (i + 1) * riser
        lx = -1500.0 + (i + 0.5) * (run_l / n)
        f.box(f"{tag}_st_tread", "stonelight", lx, 860.0, top - 6.0, top, run_l / n + 2.0, 150.0)
    for ly in (800.0, 920.0):
        f.box(f"{tag}_st_string", "steel", -1110.0, ly, zb + 218.0, zb + 242.0, sl + 40.0, 8.0,
              pitch=sp)
    for i in range(0, n, 4):
        top = zb + (i + 1) * riser
        lx = -1500.0 + (i + 0.5) * (run_l / n)
        f.box(f"{tag}_st_post", "steel", lx, 928.0, top, top + 105.0, 8.0, 8.0)
    f.box(f"{tag}_st_rail", "steel", -1110.0, 928.0, zb + 331.0, zb + 339.0, sl + 40.0, 8.0,
          pitch=sp)
    f.light(f"{tag}_entry_light", -1500.0, 0.0, zb + 380.0, 1500.0, 2400.0)


def build_hall(f, tag, plan):
    """The cantilevered glass dining hall: steel beams and diagonal struts over the drop, mullioned
    glass on three sides, tables, pendants, a glowing ceiling, and a bar counter with stools."""
    zb = plan["zb"]
    zh = zb
    zlo = plan["zlo"]
    # Two longitudinal steel beams on concrete piers, running from the back house under the
    # hall; a diagonal strut on each side runs from a pier down low up to the beam's front end.
    for s in (1.0, -1.0):
        f.box(f"{tag}_beam", "steel", 100.0, s * 850.0, zh - 60.0, zh - 20.0, 2900.0, 24.0)
        f.box(f"{tag}_pier", "concrete", -200.0, s * 850.0, zlo, zh - 60.0, 120.0, 120.0)
        f.box(f"{tag}_pier_back", "concrete", -1200.0, s * 850.0, zlo, zh - 60.0, 120.0, 120.0)
        run_l, drop = 1200.0, 360.0
        length = math.hypot(run_l, drop)
        pitch = math.degrees(math.atan2(drop, run_l))
        f.box(f"{tag}_strut", "steel", 400.0, s * 850.0, zh - 229.0, zh - 211.0, length, 18.0,
              pitch=pitch)
    # Floor slab (top 5 under the deck) and paver field.
    f.box(f"{tag}_slab", "concrete", 300.0, 0.0, zh - 35.0, zh - 5.0, 1600.0, 2000.0)
    for i in range(15):
        for j in range(19):
            f.boxc(f"{tag}_pav", "stonelight", -480.0 + (i + 0.5) * 1570.0 / 15,
                   -1000.0 + (j + 0.5) * 2000.0 / 19, zh - 2.5, 1570.0 / 15 - 2.0,
                   2000.0 / 19 - 2.0, 5.0)
    # Corner posts, then glass on the front and both sides with mullions. The front glass leaves
    # a 240 cm open sliding gap at ly -120..+120 onto the terrace (panels parked).
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box(f"{tag}_post", "blackmetal", 1097.0 if sx > 0 else -497.0, sy * 997.0,
                  zh, zh + 340.0, 14.0, 14.0)
    f.box(f"{tag}_glass_front_l", "glass", 1097.0, -560.0, zh, zh + 340.0, 6.0, 880.0)
    f.box(f"{tag}_glass_front_r", "glass", 1097.0, 560.0, zh, zh + 340.0, 6.0, 880.0)
    f.box(f"{tag}_header_gap", "blackmetal", 1097.0, 0.0, zh + 300.0, zh + 340.0, 10.0, 240.0)
    for ly in (-875.0, -625.0, -375.0, 375.0, 625.0, 875.0):
        f.box(f"{tag}_mull_front", "blackmetal", 1097.0, ly, zh, zh + 340.0, 10.0, 10.0)
    for s in (1.0, -1.0):
        f.box(f"{tag}_glass_side", "glass", 300.0, s * 997.0, zh, zh + 340.0, 1594.0, 6.0)
        for lx in (-375.0, -125.0, 125.0, 375.0, 625.0, 875.0):
            f.box(f"{tag}_mull_side", "blackmetal", lx, s * 997.0, zh, zh + 340.0, 10.0, 10.0)
    # Roof slab with overhangs, dark fascia, and a warm glowing ceiling set below the slab.
    f.box(f"{tag}_roof", "white", 325.0, 0.0, zh + 340.0, zh + 380.0, 1850.0, 2160.0)
    f.box(f"{tag}_fascia_f", "darkmetal", 1250.0, 0.0, zh + 340.0, zh + 380.0, 14.0, 2164.0)
    f.box(f"{tag}_fascia_b", "darkmetal", -600.0, 0.0, zh + 340.0, zh + 380.0, 14.0, 2164.0)
    f.box(f"{tag}_fascia_l", "darkmetal", 325.0, 1080.0, zh + 340.0, zh + 380.0, 1836.0, 14.0)
    f.box(f"{tag}_fascia_r", "darkmetal", 325.0, -1080.0, zh + 340.0, zh + 380.0, 1836.0, 14.0)
    f.box(f"{tag}_ceil", "warm", 300.0, 0.0, zh + 330.0, zh + 336.0, 1500.0, 1900.0)
    # Six dining sets in two columns, and the bar counter with back-bar shelves and stools.
    for i, lx in enumerate((-100.0, 450.0)):
        for j, ly in enumerate((-550.0, 0.0, 550.0)):
            dining_set(f, f"{tag}_d{i}{j}", lx, ly, zh)
    f.box(f"{tag}_bar", "blackmetal", -330.0, -400.0, zh, zh + 104.0, 90.0, 600.0)
    f.box(f"{tag}_bartop", "stonelight", -330.0, -400.0, zh + 104.0, zh + 112.0, 104.0, 616.0)
    f.box(f"{tag}_barstrip", "bulb", -283.0, -400.0, zh + 20.0, zh + 26.0, 6.0, 520.0)
    for ly in (-620.0, -470.0, -320.0):
        bar_stool(f, f"{tag}_bst{int(ly)}", -210.0, ly, zh, yaw=-90.0)
    # Foot rail on the stool side of the counter.
    f.rod(f"{tag}_footrail", "steel", -262.0, -400.0, zh + 25.0, 560.0, 4.0, roll=90.0)
    for ly in (-620.0, -470.0, -320.0):
        f.box(f"{tag}_fr_bracket", "blackmetal", -274.0, ly, zh, zh + 25.0, 22.0, 6.0)
    f.box(f"{tag}_bb_post_l", "blackmetal", -455.0, -680.0, zh, zh + 230.0, 12.0, 12.0)
    f.box(f"{tag}_bb_post_r", "blackmetal", -455.0, -120.0, zh, zh + 230.0, 12.0, 12.0)
    f.box(f"{tag}_bb_back", "darkstone", -471.0, -400.0, zh, zh + 230.0, 8.0, 584.0)
    for z in (zh + 70.0, zh + 120.0, zh + 170.0):
        f.box(f"{tag}_bb_shelf", "stonelight", -447.0, -400.0, z, z + 5.0, 40.0, 520.0)
        for j in range(9):
            mk = ("bulb", "warm", "glass")[j % 3]
            f.cyl(f"{tag}_bottle", mk, -447.0, -620.0 + j * 55.0, z + 5.0, z + 32.0, 5.0)
    f.box(f"{tag}_bb_glow", "glow", -447.0, -400.0, zh + 218.0, zh + 224.0, 8.0, 584.0)
    # Host stand by the sliding gap.
    f.box(f"{tag}_host", "blackmetal", 800.0, -300.0, zh, zh + 110.0, 50.0, 40.0)
    f.box(f"{tag}_hosttop", "stonelight", 800.0, -300.0, zh + 110.0, zh + 116.0, 56.0, 46.0)
    planter_shrub(f, tag + "_hpr_l", -350.0, 900.0, zh, big=True)
    planter_shrub(f, tag + "_hpr_r", 950.0, -900.0, zh)
    f.light(f"{tag}_hall_light_a", 175.0, -275.0, zh + 260.0, 1600.0, 2400.0)
    f.light(f"{tag}_hall_light_b", 175.0, 275.0, zh + 260.0, 1600.0, 2400.0)


def build_terrace(f, tag, plan, name):
    """The lower terrace bar deck on steel piles: slab, bar with back-bar, stools, fire table with
    sofas, loungers, planting, festoon lights, glass rails and the waterside sign."""
    zt = plan["zt"]
    # Six steel piles down 1600 cm under the deck, with two cross beams and the slab.
    for lx in (1200.0, 2000.0):
        for ly in (-800.0, 0.0, 800.0):
            f.cyl(f"{tag}_pile", "steel", lx, ly, zt - 1600.0, zt - 30.0, 22.0)
    for lx in (1200.0, 2000.0):
        f.box(f"{tag}_crossbeam", "steel", lx, 0.0, zt - 90.0, zt - 30.0, 30.0, 1700.0)
    f.box(f"{tag}_slab", "concrete", 1600.0, 0.0, zt - 30.0, zt - 5.0, 1000.0, 2000.0)
    for i in range(9):
        for j in range(19):
            f.boxc(f"{tag}_pav", "stonelight", 1150.0 + (i + 0.5) * 950.0 / 9,
                   -1000.0 + (j + 0.5) * 2000.0 / 19, zt - 2.5, 950.0 / 9 - 2.0,
                   2000.0 / 19 - 2.0, 5.0)
    # Three shallow steps up through the sliding gap from the terrace to the hall floor.
    f.box(f"{tag}_thr_a", "stonelight", 1180.0, 0.0, zt + 25.0, zt + 43.0, 120.0, 332.0)
    f.box(f"{tag}_thr_b", "stonelight", 1060.0, 0.0, zt + 68.0, zt + 86.0, 120.0, 332.0)
    # Bar counter with stools facing the bar (and the water beyond it), back-bar behind.
    f.box(f"{tag}_bar", "blackmetal", 1480.0, 300.0, zt, zt + 104.0, 90.0, 520.0)
    f.box(f"{tag}_bartop", "stonelight", 1480.0, 300.0, zt + 104.0, zt + 112.0, 104.0, 536.0)
    f.box(f"{tag}_barstrip", "bulb", 1527.0, 300.0, zt + 20.0, zt + 26.0, 6.0, 440.0)
    for ly in (120.0, 270.0, 420.0):
        bar_stool(f, f"{tag}_tst{int(ly)}", 1600.0, ly, zt, yaw=90.0)
    # Foot rail on the stool side of the counter.
    f.rod(f"{tag}_footrail", "steel", 1545.0, 300.0, zt + 25.0, 500.0, 4.0, roll=90.0)
    for ly in (120.0, 270.0, 420.0):
        f.box(f"{tag}_fr_bracket", "blackmetal", 1539.0, ly, zt, zt + 25.0, 28.0, 6.0)
    f.box(f"{tag}_bb_post_l", "blackmetal", 1345.0, 80.0, zt, zt + 230.0, 12.0, 12.0)
    f.box(f"{tag}_bb_post_r", "blackmetal", 1345.0, 520.0, zt, zt + 230.0, 12.0, 12.0)
    f.box(f"{tag}_bb_back", "darkstone", 1329.0, 300.0, zt, zt + 230.0, 8.0, 464.0)
    for z in (zt + 70.0, zt + 120.0, zt + 170.0):
        f.box(f"{tag}_bb_shelf", "stonelight", 1353.0, 300.0, z, z + 5.0, 40.0, 400.0)
        for j in range(7):
            mk = ("bulb", "warm", "glass")[j % 3]
            f.cyl(f"{tag}_bottle", mk, 1353.0, 130.0 + j * 55.0, z + 5.0, z + 32.0, 5.0)
    f.box(f"{tag}_bb_glow", "glow", 1353.0, 300.0, zt + 218.0, zt + 224.0, 8.0, 464.0)
    # Fire-table lounge on the south half, loungers facing the water on the north half,
    # and two shade umbrellas over the open deck (clear of the bar, steps and festoon poles).
    fire_table(f, tag + "_fire", 1750.0, -550.0, zt)
    lounger(f, tag + "_lg0", 1750.0, 550.0, zt)
    lounger(f, tag + "_lg1", 1750.0, 800.0, zt)
    umbrella(f, tag + "_umb_a", 1450.0, -350.0, zt)
    umbrella(f, tag + "_umb_b", 1700.0, 150.0, zt)
    # Planting: palms at the back corners (clear of the festoon poles), shrubs along the rails.
    palm_planter(f, tag + "_palm_l", 1200.0, -880.0, zt)
    palm_planter(f, tag + "_palm_r", 1200.0, 880.0, zt)
    planter_shrub(f, tag + "_tpr_l", 2000.0, -880.0, zt)
    planter_shrub(f, tag + "_tpr_r", 2000.0, 880.0, zt)
    festoon(f, tag + "_fest", [(1300.0, -780.0), (1300.0, 780.0), (1950.0, 780.0), (1950.0, -780.0)], zt)
    # Glass rails: the front edge full width, and both sides from the hall to the front corners
    # (with a corner post bridging each side run to the front run).
    glass_rail_along_y(f, tag + "_rail_front", 2088.0, -984.0, 984.0, zt)
    for s in (1.0, -1.0):
        glass_rail_along_x(f, tag + "_rail_side", 1100.0, 2076.0, s * 988.0, zt)
        f.box(f"{tag}_corner_post", "steel", 2082.0, s * 988.0, zt, zt + 108.0, 10.0, 10.0)
    # Sign: a stone blade wall just inside the front rail, lit name facing out over the water (+lx).
    f.box(f"{tag}_signwall", "stone", 2060.0, 450.0, zt, zt + 230.0, 20.0, 520.0)
    f.text(f"{tag}_sign", name, 2074.0, 450.0, zt + 135.0, 38.0, (255, 214, 160))
    f.light(f"{tag}_bar_light", 1450.0, 300.0, zt + 250.0, 1500.0, 2200.0)
    f.light(f"{tag}_fire_light", 1750.0, -550.0, zt + 150.0, 1100.0, 1900.0, (255, 170, 90))


def build_restaurant(b, cand_tag, plan, name):
    """Queue one whole cliff restaurant for a passed candidate. Nothing is spawned until Batch.flush()."""
    f = Frame(b, plan["x"], plan["y"], plan["yaw"])
    build_entry(f, cand_tag + "entry_", plan, name)
    build_back_house(f, cand_tag + "house_", plan)
    build_hall(f, cand_tag + "hall_", plan)
    build_terrace(f, cand_tag + "terr_", plan, name)


# ------------------------------------------------------------------ run
def main():
    load_materials()
    # The whole reach sits inside city_clear's bay-water rectangle, so allow_water=True (the
    # par_hilltop_lookouts / channel_mansions precedent). Sites still need dry traced ground under
    # every house and hall footing plus a real cliff drop; see evaluate().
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
    cands = channel_candidates()
    log(f"candidates: {len(cands)} ship-channel sites (offsets {CHANNEL_OFFS} deg, radii {CHANNEL_RADII})")

    for cand in cands:
        if built >= MAXB:
            break
        plan = evaluate(clear, cand)
        if plan is None:
            continue
        if any(math.hypot(plan["x"] - bx, plan["y"] - by) < MIN_SPACING for (bx, by) in centres):
            log(f"skip {cand[3]} at ({plan['x']:.0f}, {plan['y']:.0f}): within {MIN_SPACING:.0f} cm "
                f"of a restaurant already built this run")
            continue
        tag = f"r{built:02d}_"
        name = NAMES[built % len(NAMES)]
        hx = math.hypot(LX1 - LX0, 2 * LYH) / 2.0 + 400.0   # rotated footprint bounding box, plus margin
        x0, x1 = plan["x"] - hx, plan["x"] + hx
        y0, y1 = plan["y"] - hx, plan["y"] + hx
        z0 = min(plan["zlo"], plan["zt"] - 1650.0)
        z1 = plan["zb"] + 950.0
        if not clear.is_clear(x0, x1, y0, y1, z0, z1, 50.0, what=f"{tag} {name} restaurant ({cand[3]})"):
            continue
        build_restaurant(b, tag, plan, name)
        clear.claim(x0, x1, y0, y1, z0, z1)
        centres.append((plan["x"], plan["y"]))
        built += 1
        bump("restaurants")
        log(f"built {name} at ({plan['x']:.0f}, {plan['y']:.0f}) facing {plan['yaw']:.0f} deg "
            f"({cand[3]}; decks dining {plan['zb']:.0f} / terrace {plan['zt']:.0f}, "
            f"{plan['zt'] - WATER_Z:.0f} cm over the water, {plan['drops']}/3 cliff lines)")

    b.flush()
    log(f"done: {built} cliff restaurants, {COUNT}")
    if not built:
        log("WARNING: no cliff site passed every check this run; nothing was built")


try:
    main()
except Exception:
    log("ERROR")
    log(traceback.format_exc())
with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w") as fh:
    fh.write("\n".join(LOG) + "\n")
print("PAR_CLIFF_RESTAURANTS DONE")
