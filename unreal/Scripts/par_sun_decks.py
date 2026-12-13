"""par_sun_decks: sun decks on the ship channel slopes (job 704).

SWARM.md job table, row 704, word for word:
"| 704 | `par_sun_decks` | Sun decks on the ship channel slopes: timber decks stepped down the slope, loungers, parasols, a bar shed, views across the water | `psunx_` | `City/Paradise/SunDecks` |  | open |"

SWARM.md, "### Passes on 630-661 and paradise layer 5 (670-716, Dec 13)", word for word (the part that
governs this job): "697-716 are add-only hangouts for every family, with the same rules as 650-669: own
prefix and folder, `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log
where that finds nothing, invented names, no people, no real brands, no browns on furniture, never Ryan's
tower, clear of every earlier job's pieces. The rideable ones (702 snorkel reef, 707 lagoon slides) must be
usable: water the user can swim in, a slide with a walkable launch. Anything in the bay stays clear of every
boat lane. Every RULES.md pass holds. No final pass."

SWARM.md, "### Paradise layer 4 (650-669, Dec 13): add-only", word for word: "Same rules as 630-649: your own
prefix and folder, `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log
where that finds nothing, invented names, no people, no real brands, no browns on furniture, never Ryan's
tower, clear of every earlier job's pieces."

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia. Tons of places to
hang out like clubs, bars, pubs, lounges rooftop views (like Athens!)..."

What it builds (label prefix psunx_, folder City/Paradise/SunDecks; engine shapes and existing materials
only, no new assets): up to 6 sun decks on the ship-channel slopes, each three timber-board platforms
stepped down the slope on dark posts, joists and bearers (back tier with the bar shed, mid tier a row of
sun loungers under parasols, front tier loungers, side tables, a telescope and festoon lights), open-riser
timber stairs in a central aisle between tiers, glass balustrades on the front and side edges, a low
timber rail at the back with a gate gap at the aisle, planters and palms, a lit invented-name sign on the
bar shed, and warm shadowless night lights. Every deck faces the channel centreline (across the water).
The plank construction is the job's "timber decks", built in the city's pale grey composite tones (the
city_marina / beach_channel precedent): no browns anywhere, pale board tops over a dark understructure.
Where (found at run time, nothing guessed in advance):
- Both slopes of the north-east sea channel city_ocean.py cut (heading HC 40 deg, cut half width 12 deg
  plus 10 deg falloff). Candidates sit at angular offsets 30 and 36 deg off the centreline, each side --
  between the hilltop lookouts (27/33 deg, job 373), the cliff bars (16/20/24 deg, job 383), the olive
  terraces (38/44 deg, job 413) and the channel mansions (14/18/22 deg, job 324) -- at radii
  45000..65000 cm from the city centre. The first 6 sites that clear are built; built centres keep
  120 m apart. Every candidate must pass, in order: River Walk keep-out at the centre and all four
  footprint corners (rw_keepout.py), outside the port search box (district_plan.PORT_SEARCH, 3 km
  margin), dry traced ground at every footprint sample, tier decks descending toward the water by
  45..340 cm a tier (so the platforms step down the slope, never up it), the front deck at least
  350 cm over the water, ground across any one tier varying by at most 550 cm, and a real cliff drop:
  ground 12 m past the front rail at least 250 cm below the front deck (or water) at at least two of
  three sample lines. Anything failing a test, or blocked by city_clear.Clearance, is skipped and logged.
- The whole reach lies inside city_clear's bay-water plan rectangle, so the Clearance is made with
  allow_water=True (the par_cliff_bars / channel_mansions / par_hilltop_lookouts precedent: the shore
  hills are dry land inside that rectangle). The dry-ground and cliff-drop sampling is the real water
  guard: no deck stands over water, and no pier is built.
Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with psunx_, and nothing else.
  It never moves, hides, re-materials or deletes anything it did not make. Its "Removes" is nothing;
  it hides nothing. Materials are all loaded and checked before anything is destroyed.
- Every footprint is checked with city_clear.Clearance.is_clear before anything is placed for that
  site and claimed afterwards. Repeated parts are instanced (one ISM actor per part and material).
- Units are centimetres, z is up. Deck heights come from traced ground only (`clear.ground`), never a
  guessed height. No people, no real brands, invented names only, no browns. Point lights cast no shadows.

Run in the live editor (PC session only):
    py "Scripts/par_sun_decks.py"
Log: par_sun_decks.txt next to this script.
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

P = "psunx_"
FOLDER = "City/Paradise/SunDecks"

WATER_Z = -3750.0
HC = 40.0                    # ship-channel heading, degrees (city_ocean.py)
CHANNEL_OFFS = (30.0, 36.0)          # deg off the channel centreline, each side (between jobs 373/383/413)
CHANNEL_RADII = (45000.0, 50000.0, 55000.0, 60000.0, 65000.0)
MAXB = 6
MIN_SPACING = 12000.0        # cm between built deck centres
PORT_BOX = (9000.0, 25000.0, 11000.0, 33000.0)   # district_plan.PORT_SEARCH grown by 3 km

LX0, LX1 = -1100.0, 1100.0   # footprint along the view direction (+lx faces the water)
LYH = 1200.0                 # footprint half-width along the shore (ly)
SAMPLE_LX = (-1100.0, -750.0, -400.0, 0.0, 400.0, 750.0, 1100.0)
SAMPLE_LY = (-1200.0, -600.0, 0.0, 600.0, 1200.0)
TIER_BANDS = ((-1100.0, -750.0, -400.0), (-400.0, 0.0, 400.0), (400.0, 750.0, 1100.0))  # back, mid, front
TIER_EDGES = ((-1100.0, -370.0), (-370.0, 370.0), (370.0, 1100.0))
FOUND_BELOW = 150.0          # foundation posts start this far under the lowest sampled ground of their tier
AISLE = 170.0                # half-width of the central stair aisle (ly)

NAMES = ["SOLANA DECK", "BRISA DECK", "AZUR DECK", "MARALTA DECK", "SOLMAR DECK", "VENTA DECK"]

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
    "brass": ["/Game/City/Storefronts/M_SF_BrassGold"],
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
    a.set_actor_label(P + label)   # first: a failure below still leaves a psunx_ actor to clean up next run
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
    # Footprint grid: dry land at every sample, or the site is refused (posts need ground).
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
    # deck is buried, and descending toward the water by a walkable step at each boundary.
    decks, band_min, band_max = [], [], []
    for band in TIER_BANDS:
        zs = [samples[(lx, ly)] for lx in band for ly in SAMPLE_LY]
        band_min.append(min(zs))
        band_max.append(max(zs))
        decks.append(max(zs) + 12.0)
    za, zm, zf = decks
    for nm, d in (("back-to-mid", za - zm), ("mid-to-front", zm - zf)):
        if not 45.0 <= d <= 340.0:
            log(f"skip {label} at ({x:.0f}, {y:.0f}): {nm} drop {d:.0f} cm is not a walkable terrace step "
                f"(ground does not fall toward the water here)")
            return None
    if zf - WATER_Z < 350.0:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): front deck only {zf - WATER_Z:.0f} cm over the water, not a cliff")
        return None
    spread = max(band_max[i] - band_min[i] for i in range(3))
    if spread > 550.0:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): ground varies {spread:.0f} cm across a tier, too uneven to terrace")
        return None
    # The cliff itself: ground past the front rail must fall away steeply (or reach open water).
    drops = 0
    for ly in (-800.0, 0.0, 800.0):
        sx, sy = rel(x, y, yaw, LX1 + 1200.0, ly)
        z = clear.ground(sx, sy)
        if z is None or z <= WATER_Z + 120.0 or z <= zf - 250.0:
            drops += 1
    if drops < 2:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): no cliff drop past the front rail ({drops}/3 lines fall away)")
        return None
    return {"x": x, "y": y, "yaw": yaw, "label": label, "za": za, "zm": zm, "zf": zf,
            "zlo": min(band_min) - FOUND_BELOW, "band_min": band_min, "zc": zc, "drops": drops}


# ------------------------------------------------------------------ builders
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


def plank_deck(f, tag, lx0, lx1, ztop, tier_min):
    """One stepped timber platform: pale boards over dark joists, bearers, fascias and posts. Posts run
    from 150 cm under the lowest traced ground in the tier up to the bearers, so nothing floats."""
    depth = lx1 - lx0
    # Boards: 15 cm boards fitted exactly across the tier (pitch just under 16 cm, sub-centimetre shadow
    # gaps, last board butting the far edge), running across the full width, every sixth a shade darker.
    steps = max(1, int(math.ceil((depth - 15.0) / 16.0)))
    pitch = (depth - 15.0) / steps
    for i in range(steps + 1):
        mk = "stone" if i % 6 == 5 else "stonelight"
        f.boxc(f"{tag}_plank", mk, lx0 + 7.5 + i * pitch, 0.0, ztop - 1.5, 15.0, 2 * LYH, 3.0)
    # Joists under the boards, along local x every 60 cm across the width (butt the board undersides).
    for i in range(40):
        ly = -1170.0 + i * 60.0
        f.boxc(f"{tag}_joist", "darkmetal", (lx0 + lx1) / 2.0, ly, ztop - 9.0, depth - 8.0, 9.0, 12.0)
    # Bearers along local y at the tier thirds, and posts under them to the ground.
    for k in (1.0 / 3.0, 2.0 / 3.0):
        blx = lx0 + depth * k
        f.boxc(f"{tag}_bearer", "darkmetal", blx, 0.0, ztop - 24.0, 16.0, 2 * LYH - 16.0, 18.0)
        for ly in (-1150.0, -575.0, 0.0, 575.0, 1150.0):
            f.box(f"{tag}_post", "darkmetal", blx, ly, tier_min - FOUND_BELOW, ztop - 33.0, 14.0, 14.0)
    # Edge fascias just under the boards (tops 4 cm under the deck top, never coplanar with the boards).
    f.boxc(f"{tag}_fascia_f", "darkmetal", lx1 - 2.0, 0.0, ztop - 13.0, 4.0, 2 * LYH, 18.0)
    f.boxc(f"{tag}_fascia_b", "darkmetal", lx0 + 2.0, 0.0, ztop - 13.0, 4.0, 2 * LYH, 18.0)
    for s in (1.0, -1.0):
        f.boxc(f"{tag}_fascia_s", "darkmetal", (lx0 + lx1) / 2.0, s * (LYH - 2.0), ztop - 13.0,
               depth - 8.0, 4.0, 18.0)


def timber_stairs(f, tag, boundary, z_hi, z_lo):
    """Open-riser timber stairs in the central aisle from the upper deck down into the lower tier:
    pale treads on dark sloped stringers, steel handrails, and support posts to the lower deck."""
    drop = z_hi - z_lo
    n = max(2, int(math.ceil(drop / 18.0)) - 1)
    riser = drop / (n + 1.0)
    run = 34.0
    for i in range(n):
        top = z_hi - (i + 1) * riser
        lx = boundary + (i + 0.5) * run
        f.boxc(f"{tag}_tread", "stonelight", lx, 0.0, top - 2.0, 36.0, 340.0, 4.0)
        if i % 3 == 0:
            for s in (1.0, -1.0):
                f.box(f"{tag}_railpost", "steel", lx, s * 162.0, top, top + 95.0, 7.0, 7.0)
    run_len = n * run
    mid_lx = boundary + run_len / 2.0
    midz = (z_hi + z_lo) / 2.0
    ang = math.degrees(math.atan2(drop, run_len))
    for s in (1.0, -1.0):
        f.box(f"{tag}_stringer", "darkmetal", mid_lx, s * 150.0, midz - 32.0, midz - 8.0,
              math.hypot(run_len, drop) + 120.0, 8.0, pitch=-ang)
        f.box(f"{tag}_handrail", "steel", mid_lx, s * 162.0, midz + 88.0, midz + 96.0,
              math.hypot(run_len, drop) + 40.0, 8.0, pitch=-ang)
    # Support posts from the lower deck up to the flight underside at mid-flight.
    i = n // 2
    top_mid = z_hi - (i + 1) * riser
    lx_mid = boundary + (i + 0.5) * run
    if top_mid - 4.0 > z_lo + 40.0:
        for s in (1.0, -1.0):
            f.box(f"{tag}_suppost", "darkmetal", lx_mid, s * 150.0, z_lo, top_mid - 4.0, 12.0, 12.0)


def build_shell(f, tag, plan):
    """The three planked platforms on posts, the timber stairs, glass rails and the back rail."""
    za, zm, zf = plan["za"], plan["zm"], plan["zf"]
    decks = (za, zm, zf)
    for k, (lx0, lx1) in enumerate(TIER_EDGES):
        plank_deck(f, f"{tag}_t{k}", lx0, lx1, decks[k], plan["band_min"][k])
    timber_stairs(f, tag + "_st_ab", -370.0, za, zm)
    timber_stairs(f, tag + "_st_bc", 370.0, zm, zf)
    # Glass rails: the front edge full width on the front deck, and both side edges per tier (stepped
    # with the decks, runs abutting at the tier boundaries like a stepped balustrade).
    glass_rail_along_y(f, tag + "_rail_front", LX1 - 12.0, -LYH + 16.0, LYH - 16.0, zf)
    side_rail_runs = ((-1076.0, -370.0), (-370.0, 370.0), (370.0, 1082.0))
    for k, (lx0, lx1) in enumerate(side_rail_runs):
        for s in (1.0, -1.0):
            glass_rail_along_x(f, f"{tag}_rail_side{k}", lx0, lx1, s * (LYH - 12.0), decks[k])
    # Back timber rail with a gate gap at the aisle: posts, a top rail and a mid rail.
    for s in (1.0, -1.0):
        ly0, ly1 = (AISLE, LYH - 12.0) if s > 0 else (-(LYH - 12.0), -AISLE)
        seg = ly1 - ly0
        n = max(1, int(round(seg / 200.0)))
        for i in range(n + 1):
            ly = ly0 + seg * i / n
            f.box(f"{tag}_brail_post", "darkmetal", LX0 + 12.0, ly, za, za + 100.0, 8.0, 8.0)
        f.boxc(f"{tag}_brail_top", "darkmetal", LX0 + 12.0, (ly0 + ly1) / 2.0, za + 96.0, 10.0, seg, 8.0)
        f.boxc(f"{tag}_brail_mid", "darkmetal", LX0 + 12.0, (ly0 + ly1) / 2.0, za + 51.0, 6.0, seg, 6.0)


def lounger(f, tag, lx, ly, ztop, yaw=0.0, towel="navy"):
    """A sun lounger: cushion on a black metal frame with legs, backrest raised toward -lx, towel on the bed."""
    g = f.sub(lx, ly, yaw)
    g.box(f"{tag}_bed", "cream", 0.0, 0.0, ztop + 30.0, ztop + 44.0, 185.0, 70.0)
    g.box(f"{tag}_frame", "blackmetal", 0.0, 0.0, ztop + 21.0, ztop + 30.0, 178.0, 62.0)
    for sx in (-80.0, 80.0):
        for sy in (-26.0, 26.0):
            g.box(f"{tag}_leg", "blackmetal", sx, sy, ztop, ztop + 21.0, 6.0, 6.0)
    g.box(f"{tag}_rest", "cream", -72.0, 0.0, ztop + 44.0, ztop + 80.0, 60.0, 70.0, pitch=-28.0)
    g.boxc(f"{tag}_towel", towel, 25.0, 0.0, ztop + 45.0, 130.0, 56.0, 2.0)


def parasol(f, tag, lx, ly, ztop, mk="cream"):
    """A sun parasol: steel pole with five flat canvas panels butting edge to edge (no overlaps)."""
    f.cyl(f"{tag}_pole", "steel", lx, ly, ztop, ztop + 240.0, 4.0)
    for (dx, dy) in ((0.0, 0.0), (94.0, 0.0), (-94.0, 0.0), (0.0, 94.0), (0.0, -94.0)):
        f.box(f"{tag}_canopy", mk, lx + dx, ly + dy, ztop + 225.0, ztop + 245.0, 94.0, 94.0)
    f.cyl(f"{tag}_finial", "steel", lx, ly, ztop + 245.0, ztop + 257.0, 3.0)


def side_table(f, tag, lx, ly, ztop):
    f.cyl(f"{tag}_top", "stonelight", lx, ly, ztop + 52.0, ztop + 58.0, 22.0)
    f.cyl(f"{tag}_ped", "blackmetal", lx, ly, ztop, ztop + 52.0, 3.0)
    f.cyl(f"{tag}_foot", "blackmetal", lx, ly, ztop, ztop + 6.0, 14.0)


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


def telescope(f, tag, lx, ly, ztop):
    f.cyl(f"{tag}_foot", "blackmetal", lx, ly, ztop, ztop + 8.0, 24.0)
    f.cyl(f"{tag}_post", "blackmetal", lx, ly, ztop + 8.0, ztop + 142.0, 4.0)
    f.rod(f"{tag}_tube", "brass", lx, ly, ztop + 140.0, 70.0, 9.0, pitch=32.0)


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


def build_bar_shed(f, tag, za, name):
    """The bar shed on the back tier, left of the aisle: four posts, a slatted flat roof, a counter
    facing the water with stools, a back-bar with lit bottles, and the lit name on a panel on the front beam."""
    cy = -650.0
    for (lx, ly) in ((-1040.0, -1040.0), (-1040.0, -260.0), (-460.0, -1040.0), (-460.0, -260.0)):
        f.box(f"{tag}_shedpost", "darkmetal", lx, ly, za, za + 280.0, 14.0, 14.0)
    f.box(f"{tag}_beam_f", "darkmetal", -460.0, cy, za + 280.0, za + 296.0, 12.0, 820.0)
    f.box(f"{tag}_beam_b", "darkmetal", -1040.0, cy, za + 280.0, za + 296.0, 12.0, 820.0)
    for ly in (-1040.0, -260.0):
        f.box(f"{tag}_beam_s", "darkmetal", -750.0, ly, za + 280.0, za + 296.0, 568.0, 12.0)
    lx = -1046.0
    while lx <= -454.0:
        f.box(f"{tag}_slat", "darkmetal", lx + 4.5, cy, za + 296.0, za + 304.0, 9.0, 820.0)
        lx += 42.0
    # Lit name on a dark sign panel bolted to the front beam's water face (panel back butts the beam).
    f.box(f"{tag}_signpanel", "darkstone", -450.0, cy, za + 248.0, za + 296.0, 8.0, 560.0)
    f.text(f"{tag}_sign", name, -440.0, cy, za + 272.0, 34.0, (255, 214, 160))
    # Counter facing the water (+lx) with a pale top, a lit strip under its front lip, and stools.
    f.box(f"{tag}_counter", "blackmetal", -500.0, cy, za, za + 104.0, 80.0, 560.0)
    f.box(f"{tag}_ctop", "stonelight", -500.0, cy, za + 104.0, za + 112.0, 96.0, 576.0)
    f.box(f"{tag}_cstrip", "bulb", -458.0, cy, za + 88.0, za + 94.0, 6.0, 480.0)
    for ly in (-850.0, -650.0, -450.0):
        f.cyl(f"{tag}_stool_seat", "cream", -400.0, ly, za + 72.0, za + 80.0, 21.0)
        f.cyl(f"{tag}_stool_post", "blackmetal", -400.0, ly, za + 8.0, za + 72.0, 3.5)
        f.cyl(f"{tag}_stool_foot", "blackmetal", -400.0, ly, za, za + 8.0, 20.0)
    # Back-bar against the shed's back posts: panel, three lit shelves with bottles, a glow strip.
    f.box(f"{tag}_bb_post_l", "blackmetal", -1060.0, cy + 200.0, za, za + 230.0, 12.0, 12.0)
    f.box(f"{tag}_bb_post_r", "blackmetal", -1060.0, cy - 200.0, za, za + 230.0, 12.0, 12.0)
    f.box(f"{tag}_bb_back", "darkstone", -1068.0, cy, za, za + 230.0, 8.0, 424.0)
    for z in (za + 70.0, za + 120.0, za + 170.0):
        f.box(f"{tag}_bb_shelf", "stonelight", -1046.0, cy, z, z + 5.0, 44.0, 360.0)
        for j in range(7):
            mk = ("bulb", "warm", "glass")[j % 3]
            f.cyl(f"{tag}_bottle", mk, -1046.0, cy - 150.0 + j * 50.0, z + 5.0, z + 32.0, 5.0)
    f.box(f"{tag}_bb_glow", "glow", -1062.0, cy, za + 218.0, za + 224.0, 8.0, 424.0)


def build_back_tier(f, tag, za, name):
    """Back tier: the bar shed left of the aisle, two view loungers and planting on the right."""
    build_bar_shed(f, tag + "_shed", za, name)
    lounger(f, tag + "_lg_a", -750.0, 480.0, za, towel="navy")
    lounger(f, tag + "_lg_b", -750.0, 760.0, za, towel="cream")
    palm_planter(f, tag + "_palmr", -1000.0, 1050.0, za)
    planter_shrub(f, tag + "_pr", -550.0, 1050.0, za, big=True)


def build_mid_tier(f, tag, zm):
    """Middle tier: a row of four sun loungers facing the water, parasols between the pairs."""
    for i, (ly, tw) in enumerate(((-900.0, "navy"), (-450.0, "cream"), (450.0, "navy"), (900.0, "cream"))):
        lounger(f, f"{tag}_ml{i}", 0.0, ly, zm, towel=tw)
    parasol(f, tag + "_umb_a", 0.0, -675.0, zm)
    parasol(f, tag + "_umb_b", 0.0, 675.0, zm, mk="navy")
    side_table(f, tag + "_st_a", 150.0, -675.0, zm)
    side_table(f, tag + "_st_b", 150.0, 675.0, zm)
    planter_shrub(f, tag + "_pm_l", -250.0, -1050.0, zm)
    palm_planter(f, tag + "_pm_r", -250.0, 1050.0, zm)


def build_front_tier(f, tag, zf):
    """Front tier: a row of view loungers with parasols and side tables, telescope at the rail,
    festoon lights overhead and corner planting."""
    for i, (ly, tw) in enumerate(((-900.0, "cream"), (-450.0, "navy"), (450.0, "cream"), (900.0, "navy"))):
        lounger(f, f"{tag}_vl{i}", 750.0, ly, zf, towel=tw)
    parasol(f, tag + "_umb_a", 750.0, -675.0, zf)
    parasol(f, tag + "_umb_b", 750.0, 675.0, zf, mk="navy")
    side_table(f, tag + "_st_a", 900.0, -675.0, zf)
    side_table(f, tag + "_st_b", 900.0, 675.0, zf)
    telescope(f, tag + "_scope", 1000.0, 1100.0, zf)
    planter_shrub(f, tag + "_pf_l", 550.0, -1050.0, zf)
    planter_shrub(f, tag + "_pf_r", 550.0, 1050.0, zf)
    festoon(f, tag + "_fest", [(500.0, -1100.0), (500.0, 1100.0), (1050.0, 1100.0), (1050.0, -1100.0)], zf)


def build_deck(b, cand_tag, plan, name):
    """Queue one whole sun deck for a passed candidate. Nothing is spawned until Batch.flush()."""
    f = Frame(b, plan["x"], plan["y"], plan["yaw"])
    za, zm, zf = plan["za"], plan["zm"], plan["zf"]
    build_shell(f, cand_tag, plan)
    build_back_tier(f, cand_tag, za, name)
    build_mid_tier(f, cand_tag, zm)
    build_front_tier(f, cand_tag, zf)
    f.light(f"{cand_tag}_bar_light", -750.0, -650.0, za + 250.0, 1800.0, 2600.0)
    f.light(f"{cand_tag}_lounge_light", 0.0, 0.0, zm + 250.0, 1000.0, 2200.0)
    f.light(f"{cand_tag}_front_light", 750.0, 0.0, zf + 240.0, 1200.0, 2400.0)


# ------------------------------------------------------------------ run
def main():
    load_materials()
    # The whole reach sits inside city_clear's bay-water rectangle, so allow_water=True (the
    # par_cliff_bars / channel_mansions precedent). Sites still need dry traced ground at every
    # sample and a real cliff drop; see evaluate().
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
    log(f"candidates: {len(cands)} ship-channel sites (offsets {CHANNEL_OFFS} deg)")

    for cand in cands:
        if built >= MAXB:
            break
        plan = evaluate(clear, cand)
        if plan is None:
            continue
        for (bx, by) in centres:
            if math.hypot(plan["x"] - bx, plan["y"] - by) < MIN_SPACING:
                log(f"skip {cand[3]} at ({plan['x']:.0f}, {plan['y']:.0f}): within "
                    f"{MIN_SPACING:.0f} cm of a sun deck already built this run")
                break
        else:
            tag = f"d{built:02d}_"
            name = NAMES[built % len(NAMES)]
            hx = math.hypot(LX1 - LX0, 2 * LYH) / 2.0 + 400.0   # rotated footprint bounding box, plus margin
            x0, x1 = plan["x"] - hx, plan["x"] + hx
            y0, y1 = plan["y"] - hx, plan["y"] + hx
            z0, z1 = plan["zlo"], plan["za"] + 800.0
            if not clear.is_clear(x0, x1, y0, y1, z0, z1, 50.0, what=f"{tag} {name} sun deck ({cand[3]})"):
                continue
            build_deck(b, tag, plan, name)
            clear.claim(x0, x1, y0, y1, z0, z1)
            centres.append((plan["x"], plan["y"]))
            built += 1
            bump("decks")
            log(f"built {name} at ({plan['x']:.0f}, {plan['y']:.0f}) facing {plan['yaw']:.0f} deg "
                f"({cand[3]}; decks back/mid/front {plan['za']:.0f}/{plan['zm']:.0f}/{plan['zf']:.0f}, "
                f"{plan['zf'] - WATER_Z:.0f} cm over the water, {plan['drops']}/3 cliff lines)")

    b.flush()
    log(f"done: {built} sun decks, {COUNT}")
    if not built:
        log("WARNING: no sun-deck site passed every check this run; nothing was built")


try:
    main()
except Exception:
    log("ERROR")
    log(traceback.format_exc())
with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w") as fh:
    fh.write("\n".join(LOG) + "\n")
print("PAR_SUN_DECKS DONE")
