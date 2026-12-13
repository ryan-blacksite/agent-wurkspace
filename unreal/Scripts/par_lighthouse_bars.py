"""par_lighthouse_bars: lighthouse bars on the breakwater points (job 820).

SWARM.md job table, row 820, word for word:
"| 820 | `par_lighthouse_bars` | Lighthouse bars on the breakwater points: a white lighthouse with a bar at its base and a terrace around it | `plhbx_` | `City/Paradise/LighthouseBars` |  | open |"

SWARM.md, "### Passes on 752-789 and paradise layer 8 (797-837, Dec 13)", word for word
(the part that governs this job): "797-817 are photoreal passes on done scripts, all
written by Muse models, so SubQ Savant or Quinn take them, never a Muse worker. 818-837
are add-only hangouts for every family, with the same rules as 739-758: own prefix and
folder, `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip
and log where that finds nothing, invented names, no people, no real brands, no browns
on furniture, never Ryan's tower, clear of every earlier job's pieces. The rideable ones
(819 wave rider park, 821 sky trams, 826 resort river rapids, 834 dune buggy park) must
be usable by the user. Anything in the bay stays clear of every boat lane. Every
RULES.md pass holds. No final pass."

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia.
Tons of places to hang out like clubs, bars, pubs, lounges rooftop views (like
Athens!)..."

What it builds (label prefix plhbx_, folder City/Paradise/LighthouseBars; engine shapes
and existing materials and meshes only, no new assets): up to three detached rock
breakwater fingers off the bay's west and south shores, each with a white lighthouse
and a bar terrace at its tip. Detached (starting 6 m off the shore wall, reached by
boat) so no piece touches the seawall, its coping, its railing or its riprap: every
piece is over open water and clearance-checked. Each site:
- a 40 m rock arm: concrete core from below the waterline to a flat cap walk at shore
  deck height, real SM_Wallx_Stone riprap rocks along both faces, a dark border on the
  walk, steel-post rails both edges, bollard lights, cleats near the root and a boat
  ladder on the root end face;
- a round tip terrace (19 m across): stone parapet on the landward half with an entry
  gap where the arm lands, glass rail on the seaward half, pavers;
- a 12 m white tapered lighthouse (24 render courses, two dark granite bands, three
  spiral slit windows with warm glass, landward door with stone steps, steel-ringed
  gallery with glass balustrade, lantern room with 8 mullions and a glowing lamp core,
  dark cap dome, brass finial, warm shadowless beacon light);
- the bar at its base: counter with stone top and stools under a slatted pergola with a
  warm strip, freestanding back bar with three lit shelves of necked bottles, two lounge
  sofas with a coffee table, a dining set, two sea-facing loungers with a side table, a
  fire bowl with two chairs, a brass telescope at the sea rail, palm and shrub planters,
  a festoon loop over the terrace, and a lit invented-name sign on a stone blade wall.
Where (found at run time, nothing guessed in advance): two fingers off the west shore
(x 7100..11700 at y 1500 and y -4500, running +x) and one off the south shore
(x 11000, y -8400..-3800, running +y). Each candidate is refused, with the reason
logged, when: the shore deck trace landward of the root is not flat promenade height;
any arm sample is not open water; any footprint corner or centre is inside the River
Walk keep-out or the port search box; or the whole-site box is not clear under
city_clear.Clearance (allow_water=True: the whole bay lies inside city_clear's
bay-water plan rectangle; the dry-deck and open-water sampling above is the real water
guard, and real obstacles -- marina berths, island clubs, barges, swim platforms --
still block).

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with plhbx_,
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
    py "Scripts/par_lighthouse_bars.py"
Log: par_lighthouse_bars.txt next to this script.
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

P = "plhbx_"
FOLDER = "City/Paradise/LighthouseBars"

WATER_Z = -3750.0
PORT_BOX = (9000.0, 25000.0, 11000.0, 33000.0)   # district_plan.PORT_SEARCH, per par_lighthouse.py

ARM_L = 4000.0             # breakwater arm length (lx 0..ARM_L), tip terrace past it
ARM_HALF = 380.0           # arm core half width
TIP_LX = 4600.0            # tip terrace centre (lx), radius TIP_R
TIP_R = 950.0
ROOT_OFF = 600.0           # arms start this far off the shore wall (detached: clear of
                           # coping, railing and riprap boxes)
DECK_BAND = (-3720.0, -3670.0)   # traced shore promenade height the cap walk must match
DECK_FLAT = 60.0           # max ground range over the root samples
FOUND_BELOW = 300.0        # core walls start this far under the waterline

TOWER_R0 = 250.0           # tower radius at its plinth top
TOWER_R1 = 165.0           # tower radius at the gallery
TOWER_H = 1200.0           # tower shaft height above its plinth (24 courses of 50 cm)
PLINTH_H = 40.0

NAMES = ("GULL POINT", "SALT MOLE", "EMBER REEF")

# Candidate fingers: (root x, root y, yaw deg, name). yaw 0 runs +x (west shore),
# yaw 90 runs +y (south shore). Tried in order; up to three are built.
CANDIDATES = (
    (7100.0, 1500.0, 0.0, NAMES[0]),
    (7100.0, -4500.0, 0.0, NAMES[1]),
    (11000.0, -8400.0, 90.0, NAMES[2]),
)
MAX_BUILT = 3

# Existing materials only. Every path below was checked under unreal/Content on this
# branch. A key with no loadable path stops the run before anything is destroyed.
MATS = {
    "white": ["/Game/City/RealBuildings/M_RBT_Render"],
    "limestone": ["/Game/City/RealBuildings/M_RBT_Limestone"],
    "stone": ["/Game/City/Plazas/M_PLZ_Stone"],
    "stonelight": ["/Game/City/Storefronts/M_SF_StoneLight"],
    "darkstone": ["/Game/City/RealBuildings/M_RB_DarkStone"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete"],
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
    a.set_actor_label(P + label)   # first: a failure below still leaves a plhbx_ actor to clean up next run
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
    """A local offset (lx forward seaward, ly left) on an object at (ox, oy) turned yaw, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward (seaward along the arm), ly left, z absolute. Parts take z0..z1."""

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
    """True when a trace found open water (or nothing) at an arm sample."""
    return z is None or z <= WATER_Z + 60.0


def evaluate(clear, cand):
    """Full site test for one candidate. Returns a plan dict, or None (the skip reason is logged)."""
    rx, ry, yaw, name = cand
    # Shore deck trace landward of the root: the cap walk matches the promenade, never a guess.
    # The arm itself starts ROOT_OFF off the wall, so these traces stay on the deck, never in air.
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
    # Arm corridor: open water at every sample past the root, or the finger would sit on land.
    for lx in (1200.0, 2400.0, 3600.0, TIP_LX):
        sx, sy = rel(rx, ry, yaw, lx, 0.0)
        z = clear.ground(sx, sy, deck + 1200.0)
        if not water(z):
            log(f"skip {name} at ({rx:.0f}, {ry:.0f}): lx {lx:.0f} traces "
                f"{('none' if z is None else f'{z:.0f}')}, not open water")
            return None
    # River Walk keep-out and the port search box first: plain maths, no traces wasted.
    corners = [rel(rx, ry, yaw, lx, ly)
               for lx in (-200.0, TIP_LX + TIP_R + 200.0) for ly in (-TIP_R - 200.0, TIP_R + 200.0)]
    for (cx, cy) in [(rx, ry)] + corners:
        if RWK.rw_keepout(cx, cy):
            log(f"skip {name} at ({rx:.0f}, {ry:.0f}): inside the River Walk keep-out")
            return None
        if PORT_BOX[0] <= cx <= PORT_BOX[1] and PORT_BOX[2] <= cy <= PORT_BOX[3]:
            log(f"skip {name} at ({rx:.0f}, {ry:.0f}): inside the port search box")
            return None
    return {"x": rx, "y": ry, "yaw": yaw, "name": name, "deck": deck,
            "zlo": WATER_Z - FOUND_BELOW}


# ------------------------------------------------------------------ small builders (after par_lighthouse.py)
def arm_rail(f, tag, lx0, lx1, ly, ztop):
    """Breakwater walk rail: dark posts every 3 m with two horizontal rails."""
    lx = lx0
    while lx <= lx1 + 1.0:
        f.box(f"{tag}_post", "blackmetal", lx, ly, ztop, ztop + 105.0, 9.0, 9.0)
        lx += 300.0
    f.box(f"{tag}_rail_t", "blackmetal", (lx0 + lx1) / 2.0, ly, ztop + 97.0, ztop + 105.0, lx1 - lx0, 7.0)
    f.box(f"{tag}_rail_m", "blackmetal", (lx0 + lx1) / 2.0, ly, ztop + 55.0, ztop + 61.0, lx1 - lx0, 5.0)


def pergola(f, tag, cx, cy, w, d, ztop):
    """Four dark posts, perimeter beams and open slats over a w x d area; warm strip under
    the seaward (+lx) beam, which runs along the bar counter."""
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


def sofa(f, tag, lx, ly, ztop, yaw=0.0):
    """A two-seat lounge sofa with cream cushions and a navy throw pillow, facing local +x turned yaw."""
    g = f.sub(lx, ly, yaw)
    g.box(f"{tag}_base", "blackmetal", 0.0, 0.0, ztop, ztop + 38.0, 80.0, 210.0)
    g.box(f"{tag}_back", "blackmetal", -37.0, 0.0, ztop + 38.0, ztop + 85.0, 14.0, 210.0)
    g.box(f"{tag}_arm_l", "blackmetal", 0.0, 101.0, ztop + 38.0, ztop + 62.0, 80.0, 12.0)
    g.box(f"{tag}_arm_r", "blackmetal", 0.0, -101.0, ztop + 38.0, ztop + 62.0, 80.0, 12.0)
    g.box(f"{tag}_seat", "cream", 2.0, 0.0, ztop + 38.0, ztop + 54.0, 70.0, 196.0)
    # Back cushions recline: positive pitch tips the top of the slab toward -lx (the back
    # panel), so the top rests on it instead of leaning forward over the seat.
    g.box(f"{tag}_cush_l", "cream", -26.0, 50.0, ztop + 42.0, ztop + 78.0, 12.0, 88.0, pitch=10.0)
    g.box(f"{tag}_cush_r", "cream", -26.0, -50.0, ztop + 42.0, ztop + 78.0, 12.0, 88.0, pitch=10.0)
    g.box(f"{tag}_pillow", "navy", -20.0, 60.0, ztop + 54.0, ztop + 86.0, 16.0, 34.0, yaw=18.0)


def coffee_table(f, tag, lx, ly, ztop):
    f.box(f"{tag}_top", "stonelight", lx, ly, ztop + 38.0, ztop + 44.0, 60.0, 110.0)
    for sx in (-22.0, 22.0):
        for sy in (-45.0, 45.0):
            f.box(f"{tag}_leg", "blackmetal", lx + sx, ly + sy, ztop, ztop + 38.0, 5.0, 5.0)


def dining_set(f, tag, lx, ly, ztop):
    """A round white table with four dining chairs facing it."""
    f.cyl(f"{tag}_top", "white", lx, ly, ztop + 70.0, ztop + 76.0, 65.0)
    f.cyl(f"{tag}_ped", "blackmetal", lx, ly, ztop, ztop + 70.0, 7.0)
    f.cyl(f"{tag}_foot", "blackmetal", lx, ly, ztop, ztop + 6.0, 30.0)
    for a in (0.0, 90.0, 180.0, 270.0):
        g = f.sub(lx, ly, a)
        g.box(f"{tag}_seat", "cream", 105.0, 0.0, ztop + 42.0, ztop + 50.0, 46.0, 46.0)
        g.box(f"{tag}_backr", "blackmetal", 126.0, 0.0, ztop + 50.0, ztop + 96.0, 6.0, 46.0)
        for sx in (88.0, 122.0):
            for sy in (-18.0, 18.0):
                g.box(f"{tag}_cleg", "blackmetal", sx, sy, ztop, ztop + 42.0, 4.0, 4.0)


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
    """A stone planter with soil and one real SM_ext_shrub."""
    r = 85.0 if big else 58.0
    f.cyl(f"{tag}_pot", "planter", lx, ly, ztop, ztop + 55.0, r)
    f.cyl(f"{tag}_soil", "soil", lx, ly, ztop + 50.0, ztop + 56.0, r - 8.0)
    f.shrub(f"{tag}_shrub", lx, ly, ztop + 52.0, 1.02 if big else 0.78)


def palm_planter(f, tag, lx, ly, ztop):
    f.cyl(f"{tag}_pot", "planter", lx, ly, ztop, ztop + 62.0, 95.0)
    f.cyl(f"{tag}_soil", "soil", lx, ly, ztop + 57.0, ztop + 63.0, 87.0)
    f.palm(tag + "_palm", lx, ly, ztop + 58.0, 0.9, yaw=float((int(lx * 3) + int(ly * 7)) % 360))


def telescope(f, tag, lx, ly, ztop):
    """A coin telescope: foot, post, mount head, tube pitched up toward the sea (+lx)."""
    f.cyl(f"{tag}_foot", "blackmetal", lx, ly, ztop, ztop + 8.0, 24.0)
    f.cyl(f"{tag}_post", "blackmetal", lx, ly, ztop + 8.0, ztop + 142.0, 4.0)
    f.box(f"{tag}_head", "blackmetal", lx, ly, ztop + 142.0, ztop + 154.0, 14.0, 14.0)
    s32, c32 = math.sin(math.radians(32.0)), math.cos(math.radians(32.0))
    f.rod(f"{tag}_tube", "brass", lx, ly, ztop + 150.0, 70.0, 9.0, pitch=-32.0)
    f.rod(f"{tag}_eye", "blackmetal", lx - 40.0 * s32, ly, ztop + 150.0 - 40.0 * c32, 12.0, 3.5, pitch=-32.0)
    f.rod(f"{tag}_rim", "blackmetal", lx + 37.0 * s32, ly, ztop + 150.0 + 37.0 * c32, 5.0, 10.5, pitch=-32.0)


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


# ------------------------------------------------------------------ the breakwater finger
def tower_radius(h):
    """Tower radius at height h over the plinth top (taper from TOWER_R0 to TOWER_R1)."""
    return TOWER_R0 + (TOWER_R1 - TOWER_R0) * min(1.0, max(0.0, h / TOWER_H))


def build_arm(f, tag, plan, deck):
    """Rock arm from lx 0 to ARM_L: concrete core, cap walk, riprap, rails, bollards, cleats."""
    zlo = plan["zlo"]
    f.box(f"{tag}_core", "concrete", ARM_L / 2.0, 0.0, zlo, deck - 25.0, ARM_L, ARM_HALF * 2.0)
    # Cap walk butts the dark border strips edge to edge (no coplanar overlap, no flicker).
    f.box(f"{tag}_cap", "concrete", ARM_L / 2.0, 0.0, deck - 25.0, deck, ARM_L, ARM_HALF * 2.0 + 8.0)
    bw = 26.0
    f.box(f"{tag}_bord_n", "darkstone", ARM_L / 2.0, ARM_HALF + 17.0, deck - 25.0, deck, ARM_L, bw)
    f.box(f"{tag}_bord_s", "darkstone", ARM_L / 2.0, -ARM_HALF - 17.0, deck - 25.0, deck, ARM_L, bw)
    # Riprap: real stones along both faces, seated low at the waterline so their tops stay
    # under the walk (the cap is only ~55 cm over the water here).
    i = 0
    lx = 150.0
    while lx <= ARM_L - 100.0:
        for s, ly in ((1.0, ARM_HALF + 170.0), (-1.0, -ARM_HALF - 170.0)):
            jitter = float((i * 37) % 13 - 6)
            ss = 1.0 + 0.12 * float((i * 29) % 5 - 2)
            pitch = float((i * 41 + (7 if s > 0 else 0)) % 21 - 10)
            roll = float((i * 53 + (11 if s > 0 else 0)) % 21 - 10)
            f.rock(f"{tag}_rock", STONES[i % 6], lx, ly + s * jitter * 4.0, WATER_Z - 40.0,
                   1.6 * ss, 1.3 * ss, 1.3 * ss, yaw=jitter, pitch=pitch, roll=roll)
            i += 1
        lx += 420.0
    bump("rocks", i)
    # Walk rails both edges (ending where the tip terrace starts) and bollard lights.
    arm_rail(f, tag + "_rn", 100.0, ARM_L - 300.0, ARM_HALF - 30.0, deck)
    arm_rail(f, tag + "_rs", 100.0, ARM_L - 300.0, -ARM_HALF + 30.0, deck)
    lx = 600.0
    while lx <= ARM_L - 200.0:
        for s in (1.0, -1.0):
            f.cyl(f"{tag}_bol", "blackmetal", lx, s * (ARM_HALF - 130.0), deck, deck + 75.0, 5.0)
            f.box(f"{tag}_bolcap", "bulb", lx, s * (ARM_HALF - 130.0), deck + 75.0, deck + 84.0, 16.0, 16.0)
        lx += 900.0
    # Boat cleats near the root and a ladder on the root end face (boats tie up; users climb up).
    for lx in (500.0, 900.0):
        f.box(f"{tag}_cleat", "steel", lx, -ARM_HALF + 10.0, deck, deck + 22.0, 46.0, 14.0)
        f.box(f"{tag}_cleatbar", "steel", lx, -ARM_HALF + 10.0, deck + 22.0, deck + 30.0, 30.0, 8.0)
    for s in (-30.0, 30.0):
        f.box(f"{tag}_ladrail", "steel", -6.0, s, WATER_Z + 60.0, deck + 110.0, 6.0, 6.0)
    rung = WATER_Z + 120.0
    while rung <= deck - 30.0:
        f.box(f"{tag}_ladrung", "steel", -6.0, 0.0, rung - 3.0, rung + 3.0, 6.0, 66.0)
        rung += 90.0


def build_tip(f, tag, plan, deck):
    """Round tip terrace at (TIP_LX, 0): core, cap, landward parapet with entry gap,
    seaward glass rail, riprap ring. Returns the terrace top (deck)."""
    zlo = plan["zlo"]
    f.cyl(f"{tag}_tipcore", "concrete", TIP_LX, 0.0, zlo, deck - 25.0, TIP_R)
    f.cyl(f"{tag}_tipcap", "concrete", TIP_LX, 0.0, deck - 25.0, deck, TIP_R + 30.0)
    # Paver field on the cap: ~110 cm modules with 2 cm joints, tops 0.5 cm under deck.
    n = 9
    for i in range(n):
        for j in range(n):
            lx = TIP_LX - TIP_R + (i + 0.5) * (2.0 * TIP_R / n)
            ly = -TIP_R + (j + 0.5) * (2.0 * TIP_R / n)
            if (lx - TIP_LX) ** 2 + ly ** 2 > (TIP_R - 60.0) ** 2:
                continue
            f.boxc(f"{tag}_paver", "stonelight", lx, ly, deck - 3.0,
                   2.0 * TIP_R / n - 2.0, 2.0 * TIP_R / n - 2.0, 5.0)
    # Landward stone parapet (angles 100..260 deg, entry gap round 180 deg where the arm lands).
    for k in range(9):
        a = 100.0 + k * 20.0
        if abs(a - 180.0) < 25.0:
            continue
        ar = math.radians(a)
        lx, ly = TIP_LX + (TIP_R - 30.0) * math.cos(ar), (TIP_R - 30.0) * math.sin(ar)
        seg = 2.0 * (TIP_R - 30.0) * math.sin(math.radians(10.0)) - 6.0
        f.box(f"{tag}_par", "white", lx, ly, deck, deck + 55.0, 24.0, seg, yaw=a + 90.0)
        f.box(f"{tag}_cap", "limestone", lx, ly, deck + 55.0, deck + 63.0, 32.0, seg, yaw=a + 90.0)
    # Seaward glass rail (angles -70..70): posts, steel shoe, glass chords.
    posts = []
    for k in range(11):
        a = -70.0 + k * 14.0
        ar = math.radians(a)
        posts.append((TIP_LX + (TIP_R - 30.0) * math.cos(ar), (TIP_R - 30.0) * math.sin(ar), a))
    for (lx, ly, _a) in posts:
        f.box(f"{tag}_spost", "steel", lx, ly, deck, deck + 100.0, 8.0, 8.0)
    for k in range(len(posts) - 1):
        (x0, y0), (x1, y1) = posts[k][:2], posts[k + 1][:2]
        mx, my = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        ln = math.hypot(x1 - x0, y1 - y0) + 8.0
        ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
        f.box(f"{tag}_sshoe", "steel", mx, my, deck, deck + 12.0, ln, 10.0, yaw=ang)
        f.box(f"{tag}_sglass", "roofglass", mx, my, deck + 12.0, deck + 100.0, ln, 4.0, yaw=ang)
    # Riprap ring on the seaward half, seated low at the waterline.
    for k in range(12):
        a = -75.0 + k * (150.0 / 11.0)
        ar = math.radians(a)
        lx, ly = TIP_LX + (TIP_R + 260.0) * math.cos(ar), (TIP_R + 260.0) * math.sin(ar)
        ss = 1.0 + 0.12 * float((k * 29) % 5 - 2)
        f.rock(f"{tag}_tiprock", STONES[k % 6], lx, ly, WATER_Z - 40.0,
               1.6 * ss, 1.3 * ss, 1.3 * ss, yaw=float((k * 37) % 13 - 6),
               pitch=float((k * 41) % 21 - 10), roll=float((k * 53) % 21 - 10))
    bump("rocks", 12)
    return deck


def build_tower(f, tag, deck):
    """White tapered lighthouse at the tip centre: plinth, 24 courses with two dark bands,
    spiral slit windows, landward door, gallery with glass balustrade, lantern room with
    lounge lamp, cap dome, finial and beacon. Returns the lantern-room floor."""
    tx, ty = TIP_LX, 0.0
    base = deck + PLINTH_H
    f.cyl(f"{tag}_plinth", "stone", tx, ty, deck, base, 320.0)
    for i in range(24):
        h0 = i * 50.0
        r = tower_radius(h0 + 25.0)
        mk = "darkstone" if 8 <= i <= 10 or 16 <= i <= 18 else "white"
        f.cyl(f"{tag}_shaft", mk, tx, ty, base + h0, base + h0 + 50.0, r)
    bump("tower_courses", 24)
    f.cyl(f"{tag}_ring", "steel", tx, ty, base + TOWER_H - 24.0, base + TOWER_H, tower_radius(TOWER_H) + 14.0)
    # Three slit windows spiralling up the seaward side.
    for (h, a) in ((450.0, 20.0), (750.0, 65.0), (1050.0, 110.0)):
        r = tower_radius(h)
        ar = math.radians(a)
        ca, sa = math.cos(ar), math.sin(ar)
        zc = base + h
        f.box(f"{tag}_winframe", "blackmetal", tx + (r + 1.0) * ca, ty + (r + 1.0) * sa,
              zc - 45.0, zc + 45.0, 18.0, 48.0, yaw=a)
        f.box(f"{tag}_winpane", "warm", tx + (r + 5.0) * ca, ty + (r + 5.0) * sa,
              zc - 34.0, zc + 34.0, 8.0, 34.0, yaw=a)
        f.box(f"{tag}_winsill", "steel", tx + (r + 4.0) * ca, ty + (r + 4.0) * sa,
              zc - 51.0, zc - 43.0, 22.0, 56.0, yaw=a)
    bump("tower_windows", 3)
    # Tall glass door on the landward side (-lx), two stone steps down to the terrace.
    f.box(f"{tag}_doorframe", "blackmetal", tx - TOWER_R0 + 3.0, ty, base, base + 232.0, 24.0, 108.0)
    f.box(f"{tag}_doorglass", "warm", tx - TOWER_R0 - 5.0, ty, base + 10.0, base + 200.0, 6.0, 82.0)
    f.box(f"{tag}_doorpull", "steel", tx - TOWER_R0 - 10.0, ty + 32.0, base + 80.0, base + 140.0, 6.0, 6.0)
    f.box(f"{tag}_step_a", "stone", tx - 320.0 - 55.0, ty, deck, deck + 12.0, 110.0, 170.0)
    f.box(f"{tag}_step_b", "stone", tx - 320.0 - 5.0, ty, deck, deck + 24.0, 90.0, 170.0)
    # Gallery deck with glass balustrade: posts, steel shoe, glass chords, dark top rail.
    gal = base + TOWER_H
    f.cyl(f"{tag}_gallery", "darkstone", tx, ty, gal, gal + 24.0, 280.0)
    gtop = gal + 24.0
    npost = 16
    for k in range(npost):
        a = 360.0 * k / npost
        ar = math.radians(a)
        f.box(f"{tag}_galpost", "steel", tx + 258.0 * math.cos(ar), ty + 258.0 * math.sin(ar),
              gtop, gtop + 105.0, 8.0, 8.0)
        am = math.radians(a + 360.0 / npost / 2.0)
        chord = 2.0 * 258.0 * math.sin(math.radians(360.0 / npost / 2.0)) + 8.0
        mx, my = tx + 256.0 * math.cos(am), ty + 256.0 * math.sin(am)
        f.box(f"{tag}_galshoe", "steel", mx, my, gtop, gtop + 12.0, chord, 10.0, yaw=a + 97.5)
        f.box(f"{tag}_galglass", "roofglass", mx, my, gtop + 12.0, gtop + 97.0, chord, 4.0, yaw=a + 97.5)
        f.box(f"{tag}_galtoprail", "blackmetal", mx, my, gtop + 97.0, gtop + 105.0, chord, 8.0, yaw=a + 97.5)
    # Lantern room: dark plinth, glass room with 8 mullions, glowing lamp core on a stem.
    f.cyl(f"{tag}_lantplinth", "blackmetal", tx, ty, gtop, gtop + 40.0, 180.0)
    gz0, gz1 = gtop + 40.0, gtop + 260.0
    for k in range(8):
        a = 45.0 * k
        ar = math.radians(a)
        am = math.radians(a + 22.5)
        f.box(f"{tag}_mullion", "blackmetal", tx + 156.0 * math.cos(ar), ty + 156.0 * math.sin(ar),
              gz0, gz1, 6.0, 10.0, yaw=a)
        # Pane on the chord between mullions, ends buried in the mullion faces
        # (chord 119 cm, mullions 10 cm: 116 cm pane ends land 3 cm inside each mullion).
        f.box(f"{tag}_lantglass", "roofglass", tx + 156.0 * math.cos(am), ty + 156.0 * math.sin(am),
              gz0, gz1, 116.0, 4.0, yaw=a + 112.5)
    f.cyl(f"{tag}_lampstem", "blackmetal", tx, ty, gz0, gz0 + 30.0, 7.0)
    f.cyl(f"{tag}_lampcore", "bulb", tx, ty, gz0 + 30.0, gz1 - 30.0, 48.0)
    f.cyl(f"{tag}_lampcap_b", "blackmetal", tx, ty, gz0 + 18.0, gz0 + 30.0, 64.0)
    f.cyl(f"{tag}_lampcap_t", "blackmetal", tx, ty, gz1 - 30.0, gz1 - 18.0, 64.0)
    # Cap dome, brass finial and a warm shadowless beacon light.
    f.cyl(f"{tag}_lantring", "darkmetal", tx, ty, gz1, gz1 + 26.0, 172.0)
    f.ell(f"{tag}_dome", "darkmetal", tx, ty, gz1 + 96.0, 196.0, 196.0, 96.0)
    f.ell(f"{tag}_finial", "brass", tx, ty, gz1 + 198.0, 22.0, 22.0, 22.0)
    f.light(f"{tag}_beacon", tx, ty, (gz0 + gz1) / 2.0, 6000.0, 15000.0, (255, 225, 180))
    bump("lighthouses")
    return gtop


def build_bar(f, tag, deck):
    """The bar at the tower's base (landward side): pergola, counter with stools, back bar
    with lit bottle shelves. The counter sits west of the tower door steps, clear of them."""
    cx, cy = TIP_LX - 620.0, 0.0
    pergola(f, tag + "_barpg", cx, cy, 560.0, 620.0, deck)
    f.box(f"{tag}_counter", "blackmetal", cx + 40.0, cy, deck, deck + 104.0, 90.0, 480.0)
    f.box(f"{tag}_ctop", "stonelight", cx + 40.0, cy, deck + 104.0, deck + 112.0, 104.0, 496.0)
    f.box(f"{tag}_cstrip", "bulb", cx + 83.0, cy, deck + 20.0, deck + 26.0, 6.0, 400.0)
    for ly in (-320.0, -160.0, 0.0, 160.0, 320.0):
        f.cyl(f"{tag}_stool_seat", "cream", cx + 140.0, ly, deck + 72.0, deck + 80.0, 21.0)
        f.cyl(f"{tag}_stool_post", "blackmetal", cx + 140.0, ly, deck + 8.0, deck + 72.0, 3.5)
        f.cyl(f"{tag}_stool_foot", "blackmetal", cx + 140.0, ly, deck, deck + 8.0, 20.0)
    # Back bar: dark back panel on posts, three lit shelves with necked bottles.
    f.box(f"{tag}_bb_post_l", "blackmetal", cx - 226.0, cy + 170.0, deck, deck + 220.0, 12.0, 12.0)
    f.box(f"{tag}_bb_post_r", "blackmetal", cx - 226.0, cy - 170.0, deck, deck + 220.0, 12.0, 12.0)
    f.box(f"{tag}_bb_back", "darkstone", cx - 236.0, cy, deck, deck + 220.0, 8.0, 364.0)
    for z in (deck + 65.0, deck + 115.0, deck + 165.0):
        f.box(f"{tag}_bb_shelf", "stonelight", cx - 212.0, cy, z, z + 5.0, 40.0, 300.0)
        f.box(f"{tag}_bb_strip", "glow", cx - 220.0, cy, z - 3.0, z, 24.0, 300.0)
        for j in range(6):
            mk = ("bottle", "warm", "glass")[j % 3]
            ly = cy - 125.0 + j * 50.0
            f.cyl(f"{tag}_bottle", mk, cx - 212.0, ly, z + 5.0, z + 30.0, 5.0)
            f.cyl(f"{tag}_bneck", mk, cx - 212.0, ly, z + 30.0, z + 38.0, 1.8)
    f.box(f"{tag}_bb_glow", "glow", cx - 228.0, cy, deck + 208.0, deck + 214.0, 8.0, 364.0)
    f.light(f"{tag}_bar_light", cx, cy, deck + 250.0, 1800.0, 2600.0)


def build_terrace(f, tag, deck, name):
    """Terrace dressing round the tower: lounge sofas, dining set, loungers, fire bowl,
    telescope, sign, festoon, planting."""
    tx = TIP_LX
    # Two sofas facing each other across a coffee table, north of the tower.
    sofa(f, tag + "_sofa_a", tx + 80.0, 460.0, deck, yaw=90.0)
    sofa(f, tag + "_sofa_b", tx + 80.0, 720.0, deck, yaw=-90.0)
    coffee_table(f, tag + "_ctab", tx + 80.0, 590.0, deck)
    f.light(f"{tag}_lounge_light", tx + 80.0, 590.0, deck + 250.0, 1500.0, 2400.0)
    # Dining set south of the tower.
    dining_set(f, tag + "_dine", tx + 60.0, -560.0, deck)
    # Two sea-facing loungers with a side table, east of the tower.
    lounger(f, tag + "_vl_a", tx + 560.0, -140.0, deck)
    lounger(f, tag + "_vl_b", tx + 560.0, 140.0, deck)
    f.cyl(f"{tag}_vl_tab", "stonelight", tx + 560.0, 0.0, deck + 52.0, deck + 58.0, 22.0)
    f.cyl(f"{tag}_vl_tabped", "blackmetal", tx + 560.0, 0.0, deck, deck + 52.0, 3.0)
    f.cyl(f"{tag}_vl_tabfoot", "blackmetal", tx + 560.0, 0.0, deck, deck + 6.0, 14.0)
    # Fire bowl with two chairs, south-west of the tower.
    f.cyl(f"{tag}_firebowl", "blackmetal", tx - 350.0, -550.0, deck + 30.0, deck + 55.0, 55.0, ry=40.0)
    f.box(f"{tag}_embers", "bulb", tx - 350.0, -550.0, deck + 52.0, deck + 58.0, 70.0, 70.0)
    f.cyl(f"{tag}_fireped", "blackmetal", tx - 350.0, -550.0, deck, deck + 30.0, 10.0)
    sofa(f, tag + "_fire_a", tx - 470.0, -550.0, deck, yaw=0.0)
    sofa(f, tag + "_fire_b", tx - 230.0, -550.0, deck, yaw=180.0)
    f.light(f"{tag}_fire_light", tx - 350.0, -550.0, deck + 150.0, 1200.0, 2000.0, (255, 170, 90))
    # Telescope at the sea rail.
    telescope(f, tag + "_scope", tx + 700.0, 450.0, deck)
    # Festoon loop over the terrace (poles on the cap, inside its rim).
    festoon(f, tag + "_fest", [(tx - 620.0, -700.0), (tx - 620.0, 700.0),
                              (tx + 620.0, 700.0), (tx + 620.0, -700.0)], deck)
    # Sign: a stone blade wall by the arm entry, lit name facing the sea and the terrace.
    f.box(f"{tag}_signwall", "stone", 3900.0, -560.0, deck, deck + 230.0, 20.0, 440.0)
    f.box(f"{tag}_signcap", "limestone", 3900.0, -560.0, deck + 230.0, deck + 238.0, 28.0, 456.0)
    f.text(f"{tag}_sign_sea", name, 3911.0, -560.0, deck + 125.0, 40.0, (255, 214, 160))
    f.text(f"{tag}_sign_land", name, 3889.0, -560.0, deck + 125.0, 40.0, (255, 214, 160), yaw=180.0)
    # Planting: palms flanking the arm entry, shrubs at the terrace corners (all on the cap).
    palm_planter(f, tag + "_palm_n", 4150.0, 700.0, deck)
    palm_planter(f, tag + "_palm_s", 4150.0, -700.0, deck)
    planter_shrub(f, tag + "_pf_n", tx + 620.0, 620.0, deck)
    planter_shrub(f, tag + "_pf_s", tx + 620.0, -620.0, deck)
    planter_shrub(f, tag + "_pg_n", tx - 500.0, 620.0, deck, big=True)
    planter_shrub(f, tag + "_pg_s", tx - 500.0, -620.0, deck, big=True)
    # Tower uplights at the plinth (the shaft reads white at night, not grey).
    for a in (45.0, 135.0, 225.0, 315.0):
        ar = math.radians(a)
        ux, uy = tx + 420.0 * math.cos(ar), 420.0 * math.sin(ar)
        f.box(f"{tag}_upbox", "blackmetal", ux, uy, deck, deck + 14.0, 24.0, 24.0)
        f.box(f"{tag}_uplens", "warm", ux, uy, deck + 14.0, deck + 18.0, 20.0, 20.0)


def build_site(b, plan):
    """Queue one whole breakwater finger. Nothing is spawned until Batch.flush()."""
    f = Frame(b, plan["x"], plan["y"], plan["yaw"])
    deck = plan["deck"]
    build_arm(f, "bw_", plan, deck)
    build_tip(f, "bw_", plan, deck)
    build_tower(f, "bw_", deck)
    build_bar(f, "bw_", deck)
    build_terrace(f, "bw_", deck, plan["name"])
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
    log(f"candidates: {len(CANDIDATES)} detached breakwater fingers (west shore x2, south shore x1)")
    for cand in CANDIDATES:
        if built >= MAX_BUILT:
            break
        plan = evaluate(clear, cand)
        if plan is None:
            continue
        # One rotated box round the whole finger (arm, terrace, tower, rocks), plus margin.
        corners = [rel(plan["x"], plan["y"], plan["yaw"], lx, ly)
                   for lx in (-300.0, TIP_LX + TIP_R + 500.0)
                   for ly in (-TIP_R - 400.0, TIP_R + 400.0)]
        x0 = min(c[0] for c in corners)
        x1 = max(c[0] for c in corners)
        y0 = min(c[1] for c in corners)
        y1 = max(c[1] for c in corners)
        z0 = plan["zlo"]
        z1 = plan["deck"] + PLINTH_H + TOWER_H + 24.0 + 260.0 + 26.0 + 220.0
        if not clear.is_clear(x0, x1, y0, y1, z0, z1, 50.0, what=f"breakwater finger {plan['name']}"):
            continue
        deck = build_site(b, plan)
        clear.claim(x0, x1, y0, y1, z0, z1)
        built += 1
        log(f"built {plan['name']} lighthouse bar at root ({plan['x']:.0f}, {plan['y']:.0f}) "
            f"facing {plan['yaw']:.0f} deg (deck {deck:.0f})")
    b.flush()
    log(f"done: {built} lighthouse bar(s), {COUNT}")
    if not built:
        log("WARNING: no breakwater finger passed every check this run; nothing was built")


try:
    main()
except Exception:
    log("ERROR")
    log(traceback.format_exc())
with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w") as fh:
    fh.write("\n".join(LOG) + "\n")
print("PAR_LIGHTHOUSE_BARS DONE")
