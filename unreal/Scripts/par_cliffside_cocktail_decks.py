"""par_cliffside_cocktail_decks: Cliffside cocktail decks (job 1029).

SWARM.md job table, row 1029, word for word:
"| 1029 | `par_cliffside_cocktail_decks` | Cliffside cocktail decks: wooden decks on the coastal
cliffs with cocktail bars and sunset loungers | `pccdx_` | `City/Paradise/CliffDecks` |  | open |"

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia. Tons of places
to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!)..."

What it builds (label prefix pccdx_, folder City/Paradise/CliffDecks; engine shapes and existing
materials only, no new assets): up to 4 cliffside cocktail decks on the coastal cliffs, each three
wooden plank tiers stepping down toward the sea, held by stone foundation walls and a dark timber
sub-frame, with frameless glass rails on every open edge, a back parapet with a gated gap, and
stairs with timber treads down the central aisle:
- back tier: the cocktail bar under a timber pergola - a back-bar with lit shelves and bottles,
  a counter with a stone top, a lit fascia and a steel foot rail, three stools, glasses and a
  garnish tray on the top; two view loungers and planters beside it.
- middle tier: a round dining table with four chairs and a facing pair of lounge sofas round a
  coffee table, with planters and a palm at the corners.
- front tier: a row of sunset loungers with side tables, a brass telescope at the rail, shrub
  planters, festoon lights on dark poles, and a lit invented-name sign facing the sea.
Warm shadowless point lights: three per deck. No people, no real brands, invented names only.

Where (found at run time, nothing guessed in advance):
- Ship-channel cliffs: both slopes of the north-east sea channel city_ocean.py cut (heading
  HC 40 deg), at angular offsets 86 and 98 deg off the centreline, outside every earlier cliff job's
  band (cliff bars 16/20/24, lookouts 27/33, olive terraces 38/44, restaurants 40/46, wine terraces
  59/71, igloos 74/81), at radii 48000..68000 cm, tried first up to 2 decks.
- Bay far-coast cliffs: radial spokes every 20 deg from -20 to 160 deg at radii 48000..66000 cm,
  excluding headings within 30 deg of the channel heading (the shipping lane), tried next up to
  4 decks in total; any shortfall is filled from the remaining channel candidates. Built centres
  keep 120 m apart.
- Every candidate must pass, in order: River Walk keep-out at centre and all four footprint corners
  (rw_keepout.py), outside the port search box (district_plan.PORT_SEARCH grown by 3 km, the
  par_cliff_bars precedent), dry traced ground at every footprint sample, tier decks descending
  toward the sea by a walkable 45..380 cm a tier, the front deck at least 350 cm over the water,
  ground variation across any one tier at most 700 cm, and a real cliff drop: ground 12 m past the
  front rail at least 250 cm below the front deck (or water) at two of three sample lines. The
  footprint is then checked with city_clear.Clearance.is_clear and claimed; anything failing a
  test, or blocked by an earlier job's pieces, is skipped and logged.
- The whole reach lies inside city_clear's bay-water plan rectangle, so the Clearance is made with
  allow_water=True (the par_cliff_bars / par_cliff_wine_terraces precedent: the shore hills are dry
  land inside that rectangle). The dry-ground and cliff-drop sampling is the real water guard: any
  water or no ground under a terrace skips the site.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with pccdx_, and nothing
  else. It never moves, hides, re-materials or deletes anything it did not make. Its "Removes" is
  nothing; it hides nothing. Materials and the palm mesh are loaded and checked before anything is
  destroyed.
- Every footprint is checked with city_clear.Clearance.is_clear before anything is placed for that
  site and claimed afterwards. Repeated parts are instanced (one ISM actor per part, mesh and
  material).
- Units are centimetres, z is up. Deck heights come from traced ground only (`clear.ground`), never
  a guessed height. Point lights cast no shadows.

Run in the live editor (PC session only):
    py "Scripts/par_cliffside_cocktail_decks.py"
Log: par_cliffside_cocktail_decks.txt next to this script.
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

P = "pccdx_"
FOLDER = "City/Paradise/CliffDecks"

WATER_Z = -3750.0
HC = 40.0                    # ship-channel heading, degrees (city_ocean.py)
CHANNEL_OFFS = (86.0, 98.0)   # deg off the channel centreline, each side (outside every earlier band)
CHANNEL_RADII = (48000.0, 53000.0, 58000.0, 63000.0, 68000.0)
BAY_HEADINGS = tuple(-20.0 + 20.0 * k for k in range(10))   # -20 .. 160 deg
BAY_RADII = (48000.0, 54000.0, 60000.0, 66000.0)
CHANNEL_EXCL = 30.0           # deg around HC excluded on the bay spokes (shipping lane + margin)
MAXB = 4
MAX_CHANNEL_FIRST = 2
MIN_SPACING = 12000.0         # cm between built deck centres
PORT_BOX = (9000.0, 25000.0, 11000.0, 33000.0)   # district_plan.PORT_SEARCH grown by 3 km

LX0, LX1 = -1100.0, 1100.0    # footprint along the view direction (+lx faces the sea)
LYH = 1300.0                 # footprint half-width along the shore (ly)
SAMPLE_LX = (-1100.0, -700.0, -350.0, 0.0, 350.0, 700.0, 1100.0)
SAMPLE_LY = (-1300.0, -650.0, 0.0, 650.0, 1300.0)
TIER_BANDS = ((-1100.0, -700.0, -350.0), (-350.0, 0.0, 350.0), (350.0, 700.0, 1100.0))  # back, mid, front
TIER_EDGES = ((-1100.0, -350.0), (-350.0, 350.0), (350.0, 1100.0))
FOUND_BELOW = 120.0           # foundation walls start this far under the lowest sampled ground of their wall
AISLE = 170.0                # half-width of the clear central stair aisle (ly)

NAMES = ["SOL Y MAR", "LUNA AZUL", "COSTA VIVA", "SUNSET AT NINE", "ROCA ROSA", "MAR DE ORO"]

# Existing materials only. Every path below was checked under unreal/Content on this branch. A key
# with no loadable path stops the run before anything is destroyed (RULES checklist item 8).
MATS = {
    "white": ["/Game/City/RealBuildings/M_RBT_Render"],
    "limestone": ["/Game/City/RealBuildings/M_RBT_Limestone"],
    "stone": ["/Game/City/Plazas/M_PLZ_Stone"],
    "stonelight": ["/Game/City/Storefronts/M_SF_StoneLight"],
    "darkstone": ["/Game/City/RealBuildings/M_RB_DarkStone"],
    "glass": ["/Game/City/Storefronts/M_SF_Glass"],
    "roofglass": ["/Game/City/Rooftops/M_Roof_Glass"],
    "blackmetal": ["/Game/City/Storefronts/M_SF_BlackMetal"],
    "darkmetal": ["/Game/City/Plazas/M_PLZ_DarkMetal"],
    "steel": ["/Game/City/StreetLife/M_Lifex_BrushedSteel"],
    "brass": ["/Game/City/Storefronts/M_SF_BrassGold"],
    "cream": ["/Game/City/StreetLife/M_Lifex_UmbCream"],
    "umbnavy": ["/Game/City/StreetLife/M_Lifex_UmbNavy"],
    "leaf": ["/Game/City/StreetLife/M_Lifex_Leaf"],
    "leafb": ["/Game/City/StreetLife/M_Lifex_LeafA"],
    "soil": ["/Game/City/StreetLife/M_Lifex_Soil"],
    "planter": ["/Game/City/StreetLife/M_Lifex_PlanterStone"],
    "bulb": ["/Game/City/StreetLife/M_Lifex_BulbWarm"],
    "glow": ["/Game/City/StreetLife/M_Lifex_LampGlow"],
    "bottle": ["/Game/City/Storefronts/M_SF_Bottle"],
    "wood": ["/Game/City/StreetLife/M_Lifex_WoodDark", "/Game/City/RealBuildings/M_RB_Pavers"],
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
    a.set_actor_label(P + label)   # first: a failure below still leaves a pccdx_ actor to clean up next run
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


NO_SHADOW = ("glow", "bulb")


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
    a.set_actor_label(P + label)   # first: a failure below still leaves a pccdx_ actor to clean up next run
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
    a.set_actor_label(P + label)   # first: a failure below still leaves a pccdx_ actor to clean up next run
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
    """A local offset (lx forward toward the sea, ly left) on an object at (ox, oy) turned yaw, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward (toward the sea/view), ly left, z absolute. Parts take z0..z1."""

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
    # deck is buried, and descending toward the sea by a walkable step at each boundary.
    decks, band_min, band_max = [], [], []
    for band in TIER_BANDS:
        zs = [samples[(lx, ly)] for lx in band for ly in SAMPLE_LY]
        band_min.append(min(zs))
        band_max.append(max(zs))
        decks.append(max(zs) + 12.0)
    za, zm, zf = decks
    for nm, d in (("back-to-mid", za - zm), ("mid-to-front", zm - zf)):
        if not 45.0 <= d <= 380.0:
            log(f"skip {label} at ({x:.0f}, {y:.0f}): {nm} drop {d:.0f} cm is not a walkable terrace step "
                f"(ground does not fall toward the sea here)")
            return None
    if zf - WATER_Z < 350.0:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): front deck only {zf - WATER_Z:.0f} cm over the water, not a cliff")
        return None
    spread = max(band_max[i] - band_min[i] for i in range(3))
    if spread > 700.0:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): ground varies {spread:.0f} cm across a tier, too uneven to deck")
        return None
    # The cliff itself: ground past the front rail must fall away steeply (or reach open water).
    drops = 0
    for ly in (-1000.0, 0.0, 1000.0):
        sx, sy = rel(x, y, yaw, LX1 + 1200.0, ly)
        z = clear.ground(sx, sy)
        if z is None or z <= WATER_Z + 120.0 or z <= zf - 250.0:
            drops += 1
    if drops < 2:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): no cliff drop past the front rail ({drops}/3 lines fall away)")
        return None
    return {"x": x, "y": y, "yaw": yaw, "label": label, "za": za, "zm": zm, "zf": zf,
            "zlo": min(band_min) - FOUND_BELOW, "band_min": band_min, "zc": zc, "drops": drops}


# ------------------------------------------------------------------ deck shell
def glass_rail_along_x(f, tag, lx0, lx1, ly, ztop, inward, step=200.0):
    """A frameless glass balustrade along local x at (ly): a steel shoe on the deck, the glass pane
    butted just behind it toward the deck interior (inward = ly direction to the interior), and slim
    posts standing on the shoe behind the pane - no two pieces fill the same space."""
    n = max(1, int(round((lx1 - lx0) / step)))
    for i in range(n + 1):
        lx = lx0 + (lx1 - lx0) * i / n
        f.box(f"{tag}_post", "steel", lx, ly, ztop + 12.0, ztop + 108.0, 8.0, 8.0)
    f.box(f"{tag}_shoe", "steel", (lx0 + lx1) / 2.0, ly, ztop, ztop + 12.0, abs(lx1 - lx0), 10.0)
    f.box(f"{tag}_glass", "roofglass", (lx0 + lx1) / 2.0, ly + inward * 6.0, ztop + 12.0, ztop + 105.0,
          abs(lx1 - lx0), 4.0)


def glass_rail_along_y(f, tag, lx, ly0, ly1, ztop, inward, step=200.0):
    """A frameless glass balustrade along local y at (lx), deck interior toward inward*lx: steel shoe,
    glass pane butted behind it, posts standing on the shoe behind the pane."""
    n = max(1, int(round((ly1 - ly0) / step)))
    for i in range(n + 1):
        ly = ly0 + (ly1 - ly0) * i / n
        f.box(f"{tag}_post", "steel", lx, ly, ztop + 12.0, ztop + 108.0, 8.0, 8.0)
    f.box(f"{tag}_shoe", "steel", lx, (ly0 + ly1) / 2.0, ztop, ztop + 12.0, 10.0, abs(ly1 - ly0))
    f.box(f"{tag}_glass", "roofglass", lx + inward * 6.0, (ly0 + ly1) / 2.0, ztop + 12.0, ztop + 105.0,
          4.0, abs(ly1 - ly0))


def stairs(f, tag, boundary, z_hi, z_lo):
    """Timber steps in the central aisle from the upper tier deck (at boundary) down into the lower."""
    drop = z_hi - z_lo
    n = max(2, int(math.ceil(drop / 18.0)) - 1)
    riser = drop / (n + 1.0)
    run = 34.0
    half = AISLE - 24.0
    for i in range(n):
        top = z_hi - (i + 1) * riser
        lx = boundary + (i + 0.5) * run
        f.box(f"{tag}_tread", "wood", lx, 0.0, z_lo, top, run, 2 * half)
        for s in (1.0, -1.0):
            f.box(f"{tag}_cheek", "darkstone", lx, s * (AISLE - 18.0), z_lo, top + 42.0, run, 12.0)


def plank_deck(f, tag, lx0, lx1, ztop):
    """Decking boards running along ly, 16 cm wide with 4 cm gaps over the dark sub-frame; each column
    is two boards with a staggered butt joint, like a real boardwalk."""
    y0, y1 = -LYH + 16.0, LYH - 16.0
    pitch = 20.0
    n = max(1, int(round((lx1 - lx0) / pitch)))
    w = (lx1 - lx0) / n
    span = (y1 - y0) - 400.0
    for i in range(n):
        lx = lx0 + (i + 0.5) * w
        jy = y0 + 200.0 + ((i * 173.0) % span)
        f.box(f"{tag}_plank", "wood", lx, (y0 + jy) / 2.0 - 1.0, ztop - 6.0, ztop, w - 4.0, jy - y0 - 2.0)
        f.box(f"{tag}_plank", "wood", lx, (jy + y1) / 2.0 + 1.0, ztop - 6.0, ztop, w - 4.0, y1 - jy - 2.0)


def build_shell(f, tag, plan):
    """Stone foundations, the timber sub-frame and the three plank tiers, risers, stairs, glass rails
    and the back parapet with its gate."""
    za, zm, zf = plan["za"], plan["zm"], plan["zf"]
    decks = (za, zm, zf)
    # Foundation walls: front and back wings run past the sides to embed in the slope; side walls are
    # built per tier so their tops step with the decks. Wall tops sit 42 cm under the deck (below the
    # sub-frame), bottoms 120 cm under the lowest traced ground along that wall.
    f.box(f"{tag}_found_front", "stone", LX1, 0.0, plan["band_min"][2] - FOUND_BELOW, zf - 42.0,
          120.0, 2 * LYH + 240.0)
    f.box(f"{tag}_found_back", "stone", LX0, 0.0, plan["band_min"][0] - FOUND_BELOW, za - 42.0,
          120.0, 2 * LYH + 240.0)
    for k, (lx0, lx1) in enumerate(TIER_EDGES):
        for s in (1.0, -1.0):
            f.box(f"{tag}_found_side", "stone", (lx0 + lx1) / 2.0, s * LYH,
                  plan["band_min"][k] - FOUND_BELOW, decks[k] - 42.0, lx1 - lx0, 120.0)
    # Sub-frame (dark timber joists under the boards) and the boardwalk planks, per tier. The back and
    # mid sub-frames stop 20 cm short of their front edge, where the riser wall stands.
    for k, (lx0, lx1) in enumerate(TIER_EDGES):
        deck = decks[k]
        slab_lx1 = lx1 - 20.0 if k < 2 else lx1
        f.box(f"{tag}_subdeck", "darkmetal", (lx0 + slab_lx1) / 2.0, 0.0, deck - 30.0, deck - 6.0,
              slab_lx1 - lx0, 2 * LYH - 60.0)
        plank_deck(f, f"{tag}_pl{k}", lx0, lx1, deck)
        for s in (1.0, -1.0):
            f.box(f"{tag}_rim", "wood", (lx0 + lx1) / 2.0, s * (LYH - 10.0), deck - 40.0, deck - 6.0,
                  lx1 - lx0, 20.0)
    # Riser walls between tiers, stopped at the central stair aisle; tops just under the upper boards.
    for (boundary, z_hi, z_lo) in ((-350.0, za, zm), (350.0, zm, zf)):
        for s in (1.0, -1.0):
            lo = AISLE if s > 0 else -LYH
            hi = LYH if s > 0 else -AISLE
            f.box(f"{tag}_riser", "wood", boundary - 10.0, (lo + hi) / 2.0, z_lo, z_hi - 6.0, 20.0, hi - lo)
    stairs(f, tag + "_st_ab", -350.0, za, zm)
    stairs(f, tag + "_st_bc", 350.0, zm, zf)
    # Glass rails: the front edge full width on the front tier, and both side edges per tier (stepped
    # with the decks). Side runs are inset at the tier boundaries so no two posts share a spot.
    glass_rail_along_y(f, tag + "_rail_front", LX1 - 12.0, -LYH + 16.0, LYH - 16.0, zf, inward=-1.0)
    side_rail_runs = ((-1076.0, -360.0), (-340.0, 340.0), (360.0, 1060.0))
    for k, (lx0, lx1) in enumerate(side_rail_runs):
        for s in (1.0, -1.0):
            glass_rail_along_x(f, f"{tag}_rail_side{k}", lx0, lx1, s * (LYH - 12.0), decks[k], inward=-s)
    # Back parapet with a gate gap at the aisle, and lit gate piers flanking it.
    for s in (1.0, -1.0):
        ly0, ly1 = (AISLE, LYH - 14.0) if s > 0 else (-(LYH - 14.0), -AISLE)
        f.box(f"{tag}_par_back", "white", LX0 + 12.0, (ly0 + ly1) / 2.0, za, za + 55.0, 24.0, ly1 - ly0)
        f.box(f"{tag}_parcap_back", "limestone", LX0 + 12.0, (ly0 + ly1) / 2.0, za + 55.0, za + 63.0,
              32.0, ly1 - ly0)
        f.box(f"{tag}_pier", "stone", LX0 + 12.0, s * 250.0, za, za + 190.0, 60.0, 60.0)
        f.box(f"{tag}_piercap", "bulb", LX0 + 12.0, s * 250.0, za + 190.0, za + 200.0, 64.0, 64.0)


# ------------------------------------------------------------------ furniture
def pergola(f, tag, cx, cy, w, d, ztop):
    """Four dark posts, perimeter beams and open slats over a w x d area at (cx, cy); warm strip under
    the front (+lx) beam."""
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box(f"{tag}_post", "blackmetal", cx + sx * w / 2.0, cy + sy * d / 2.0,
                  ztop, ztop + 280.0, 14.0, 14.0)
    f.box(f"{tag}_beam_f", "darkmetal", cx + w / 2.0, cy, ztop + 280.0, ztop + 296.0, 12.0, d + 20.0)
    f.box(f"{tag}_beam_b", "darkmetal", cx - w / 2.0, cy, ztop + 280.0, ztop + 296.0, 12.0, d + 20.0)
    # Side beams stop at the front/back beams' inner faces, so no beam tops overlap at the corners.
    f.box(f"{tag}_beam_l", "darkmetal", cx, cy + d / 2.0, ztop + 280.0, ztop + 296.0, w - 12.0, 12.0)
    f.box(f"{tag}_beam_r", "darkmetal", cx, cy - d / 2.0, ztop + 280.0, ztop + 296.0, w - 12.0, 12.0)
    x = cx - w / 2.0
    while x <= cx + w / 2.0:
        f.box(f"{tag}_slat", "wood", x + 4.5, cy, ztop + 296.0, ztop + 304.0, 9.0, d + 20.0)
        x += 42.0
    f.box(f"{tag}_strip", "bulb", cx + w / 2.0, cy, ztop + 272.0, ztop + 279.0, 6.0, d - 40.0)


def sofa(f, tag, lx, ly, ztop, yaw=0.0):
    """A two-seat lounge sofa with cream cushions and a navy throw pillow, facing local +x turned yaw."""
    g = f.sub(lx, ly, yaw)
    g.box(f"{tag}_base", "blackmetal", 0.0, 0.0, ztop, ztop + 38.0, 80.0, 210.0)
    g.box(f"{tag}_back", "blackmetal", -37.0, 0.0, ztop + 38.0, ztop + 85.0, 14.0, 210.0)
    g.box(f"{tag}_arm_l", "blackmetal", 0.0, 101.0, ztop + 38.0, ztop + 62.0, 80.0, 12.0)
    g.box(f"{tag}_arm_r", "blackmetal", 0.0, -101.0, ztop + 38.0, ztop + 62.0, 80.0, 12.0)
    g.box(f"{tag}_seat", "cream", 2.0, 0.0, ztop + 38.0, ztop + 54.0, 70.0, 196.0)
    g.box(f"{tag}_cush_l", "cream", -26.0, 50.0, ztop + 42.0, ztop + 78.0, 12.0, 88.0, pitch=-10.0)
    g.box(f"{tag}_cush_r", "cream", -26.0, -50.0, ztop + 42.0, ztop + 78.0, 12.0, 88.0, pitch=-10.0)
    g.box(f"{tag}_pillow", "umbnavy", -20.0, 60.0, ztop + 54.0, ztop + 86.0, 16.0, 34.0, yaw=18.0)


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


# ------------------------------------------------------------------ tiers
def cocktail_bar(f, tag, za):
    """Back tier, left: the cocktail bar under its pergola - counter, stools, back-bar with lit
    shelves and bottles, glasses on the top and a warm glow."""
    cx, cy = -690.0, -620.0
    pergola(f, tag + "_barpg", cx, cy, 760.0, 820.0, za)
    # Counter: dark metal body, stone top, lit fascia and a steel foot rail.
    f.box(f"{tag}_counter", "blackmetal", -640.0, cy, za, za + 104.0, 90.0, 560.0)
    f.box(f"{tag}_ctop", "stonelight", -640.0, cy, za + 104.0, za + 112.0, 108.0, 580.0)
    f.box(f"{tag}_cglow", "bulb", -590.0, cy, za + 18.0, za + 24.0, 6.0, 480.0)
    f.rod(f"{tag}_footrail", "steel", -566.0, cy, za + 20.0, 520.0, 4.0, roll=90.0)
    for ly in (cy - 180.0, cy, cy + 180.0):
        f.cyl(f"{tag}_stool_seat", "cream", -520.0, ly, za + 72.0, za + 80.0, 21.0)
        f.cyl(f"{tag}_stool_post", "blackmetal", -520.0, ly, za + 8.0, za + 72.0, 3.5)
        f.cyl(f"{tag}_stool_foot", "blackmetal", -520.0, ly, za, za + 8.0, 20.0)
    # Back bar against the slope side: posts, a dark panel, three lit shelves with bottles, a glow strip.
    for s in (-1.0, 1.0):
        f.box(f"{tag}_bb_post", "blackmetal", -1040.0, cy + s * 210.0, za, za + 235.0, 12.0, 12.0)
    f.box(f"{tag}_bb_back", "darkstone", -1056.0, cy, za, za + 235.0, 8.0, 432.0)
    for z in (za + 72.0, za + 122.0, za + 172.0):
        f.box(f"{tag}_bb_shelf", "stonelight", -1032.0, cy, z, z + 5.0, 40.0, 396.0)
        for j in range(7):
            mk = ("bulb", "bottle", "glass")[j % 3]
            f.cyl(f"{tag}_bb_bottle", mk, -1032.0, cy - 150.0 + j * 50.0, z + 5.0, z + 32.0, 5.0)
    f.box(f"{tag}_bb_glow", "glow", -1032.0, cy, za + 222.0, za + 228.0, 8.0, 432.0)
    # On the counter: bottles, tumblers, a garnish tray and an ice bucket.
    for j in range(5):
        f.cyl(f"{tag}_ct_bottle", ("bulb", "bottle", "glass")[j % 3], -650.0,
              cy - 190.0 + j * 95.0, za + 112.0, za + 138.0, 4.5)
    for j in range(4):
        f.cyl(f"{tag}_ct_glass", "glass", -610.0, cy - 120.0 + j * 80.0, za + 112.0, za + 124.0, 4.0)
    f.box(f"{tag}_garnish", "steel", -660.0, cy + 220.0, za + 112.0, za + 118.0, 40.0, 24.0)
    f.cyl(f"{tag}_ice", "steel", -610.0, cy + 230.0, za + 112.0, za + 134.0, 13.0)
    # Beside the bar: two view loungers and planting.
    lounger(f, tag + "_lg_a", -700.0, 520.0, za)
    lounger(f, tag + "_lg_b", -700.0, 800.0, za)
    palm_planter(f, tag + "_palmr", -920.0, 1120.0, za)
    planter_shrub(f, tag + "_pr", -450.0, 1150.0, za, big=True)


def build_mid_tier(f, tag, zm):
    """Middle tier: a round dining set left of the aisle and a facing pair of sofas round a coffee
    table right of it, with planters and a palm at the corners."""
    dining_set(f, tag + "_dine", 0.0, -700.0, zm)
    sofa(f, tag + "_sofa_a", 0.0, 800.0, zm, yaw=-90.0)
    sofa(f, tag + "_sofa_b", 0.0, 500.0, zm, yaw=90.0)
    coffee_table(f, tag + "_ctab", 0.0, 650.0, zm)
    planter_shrub(f, tag + "_pm_l", -250.0, -1150.0, zm)
    palm_planter(f, tag + "_pm_r", -250.0, 1150.0, zm)


def build_front_tier(f, tag, zf, name):
    """Front tier: sunset loungers with side tables, a telescope, planters, festoon lights and the
    lit invented-name sign facing the sea."""
    for i, ly in enumerate((350.0, 650.0, 950.0)):
        lounger(f, f"{tag}_vl{i}", 700.0, ly, zf)
    side_table(f, tag + "_st1", 700.0, 500.0, zf)
    side_table(f, tag + "_st2", 700.0, 800.0, zf)
    telescope(f, tag + "_scope", 980.0, 1150.0, zf)
    planter_shrub(f, tag + "_pf_l", 450.0, -1150.0, zf)
    planter_shrub(f, tag + "_pf_r", 450.0, 1150.0, zf)
    festoon(f, tag + "_fest", [(520.0, -1250.0), (520.0, 1250.0), (1040.0, 1250.0), (1040.0, -1250.0)], zf)
    # Sign: a stone blade wall just inside the front rail, lit name facing out over the sea (+lx).
    f.box(f"{tag}_signwall", "stone", LX1 - 40.0, -1000.0, zf, zf + 230.0, 20.0, 520.0)
    f.text(f"{tag}_sign", name, LX1 - 26.0, -1000.0, zf + 135.0, 38.0, (255, 214, 160))


def build_deck(b, cand_tag, plan, name):
    """Queue one whole cocktail deck for a passed candidate. Nothing is spawned until Batch.flush()."""
    f = Frame(b, plan["x"], plan["y"], plan["yaw"])
    za, zm, zf = plan["za"], plan["zm"], plan["zf"]
    build_shell(f, cand_tag, plan)
    cocktail_bar(f, cand_tag, za)
    build_mid_tier(f, cand_tag, zm)
    build_front_tier(f, cand_tag, zf, name)
    f.light(f"{cand_tag}_bar_light", -690.0, -620.0, za + 250.0, 1800.0, 2600.0)
    f.light(f"{cand_tag}_lounge_light", 0.0, 650.0, zm + 260.0, 1200.0, 2200.0)
    f.light(f"{cand_tag}_sunset_light", 700.0, 650.0, zf + 180.0, 900.0, 1800.0, (255, 175, 95))


# ------------------------------------------------------------------ run
def main():
    load_materials()
    # The whole reach sits inside city_clear's bay-water rectangle, so allow_water=True (the
    # par_cliff_bars / par_cliff_wine_terraces precedent). Sites still need dry traced ground at
    # every sample and a real cliff drop; see evaluate().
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
                    f"{MIN_SPACING:.0f} cm of a deck already built this run")
                return
        tag = f"d{built:02d}_"
        name = NAMES[built % len(NAMES)]
        hx = math.hypot(LX1 - LX0, 2 * LYH) / 2.0 + 400.0   # rotated footprint bounding box, plus margin
        x0, x1 = plan["x"] - hx, plan["x"] + hx
        y0, y1 = plan["y"] - hx, plan["y"] + hx
        z0, z1 = plan["zlo"], plan["za"] + 800.0
        if not clear.is_clear(x0, x1, y0, y1, z0, z1, 50.0,
                              what=f"{tag} {name} cocktail deck ({cand[3]})"):
            return
        build_deck(b, tag, plan, name)
        clear.claim(x0, x1, y0, y1, z0, z1)
        centres.append((plan["x"], plan["y"]))
        built += 1
        bump("decks")
        log(f"built {name} at ({plan['x']:.0f}, {plan['y']:.0f}) facing {plan['yaw']:.0f} deg "
            f"({cand[3]}; decks back/mid/front {plan['za']:.0f}/{plan['zm']:.0f}/{plan['zf']:.0f}, "
            f"{plan['zf'] - WATER_Z:.0f} cm over the water, {plan['drops']}/3 cliff lines)")

    ci = 0
    while ci < len(chan) and built < MAX_CHANNEL_FIRST:
        attempt(chan[ci])
        ci += 1
    log(f"ship-channel phase: {built} deck(s) built, {ci} candidates tried")
    bi = 0
    while bi < len(bay) and built < MAXB:
        attempt(bay[bi])
        bi += 1
    log(f"bay phase: {built} deck(s) built, {bi} candidates tried")
    while ci < len(chan) and built < MAXB:
        attempt(chan[ci])
        ci += 1
    log(f"channel fill phase: {built} deck(s) built, {ci}/{len(chan)} channel candidates tried")

    b.flush()
    log(f"done: {built} cocktail decks, {COUNT}")
    if not built:
        log("WARNING: no cliff site passed every check this run; nothing was built")


try:
    main()
except Exception:
    log("ERROR")
    log(traceback.format_exc())
with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as fh:
    fh.write("\n".join(LOG) + "\n")
print("PAR_CLIFFSIDE_COCKTAIL_DECKS DONE")
