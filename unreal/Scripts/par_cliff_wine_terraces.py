"""par_cliff_wine_terraces: Cliffside wine terraces (job 948).

SWARM.md job table, row 948, word for word:
"| 948 | `par_cliff_wine_terraces` | Cliffside wine terraces: stepped terraces with long tables, pergolas and a tasting bar facing the sea | `pcwtx_` | `City/Paradise/CliffWine` |  | open |"

SWARM.md, "### Passes on 825-917 and paradise layer 11 (918-958, Dec 14)" (the section that governs
this job), word for word: "918-940 are photoreal passes on done scripts by a different AI family from the
author; each pass also brings the script up to the merge gate rules at the top of this file (assets only
under `/Game/Jobs/<job>/`, no tower/office paths, own prefix only), or the gate sends it back. 941-958 are
add-only hangouts for every family: own prefix and folder, `city_clear.Clearance` before every piece, stand
on `clear.ground(x, y)`, skip and log where that finds nothing, invented names, no people, no real brands,
no browns on furniture, never Ryan's tower, clear of every earlier job's pieces and every boat lane. The
rideable ones (par_lagoon_zipline, par_lazy_river_loop) must be usable by the user. Every merge gate and
RULES.md rule holds. No final pass."

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia. Tons of places to hang
out like clubs, bars, pubs, lounges rooftop views (like Athens!)... just add that stuff in everywhere."

What it builds (label prefix pcwtx_, folder City/Paradise/CliffWine; engine shapes and existing materials
only, no new assets are created): up to 3 cliffside wine terraces, each three stepped stone tiers
descending a real cliff slope toward the sea, held by foundation walls, paver decks with joints, riser
walls with granite base courses, a central stair aisle with stone cheeks and limestone caps, glass rails
on every open edge and a back parapet with a gated gap and lit piers:
- top (back) tier: a tasting bar facing the sea - a stone back wall with a limestone cap and the lit
  invented name on its front face, a back-bar unit (posts, dark panel, three shelves with bottles and
  warm glow strips under them), a counter with a stone top, a bulb strip and a steel foot rail, four
  stools, bottles and glasses on the top, all under a vine-draped pergola; beside it a cluster of upright
  barrels with steel hoops, a barrel table with a stone top, two view loungers, a palm planter and a
  shrub planter.
- middle tier: two long communal wine tables under vine pergolas - navy runners, benches with navy pads,
  plate settings, bottles and glasses - plus two round parasol tables with chairs at the back corners and
  shrub planters at the front corners.
- front tier: two trellised vine rows on soil strips (dark posts, two wire lines broken at the stair
  aisle, vine trunks, varied leaf clusters and navy grape bunches hanging from the lower wire), barrel
  tables at the front corners, a brass telescope at the glass rail, shrub planters and festoon lights on
  dark poles over the rows.
Materials stay in the city palette: white render, limestone, stone, granite, dark stone, concrete, glass,
dark and brushed metal, steel, brass, navy, cream and greens. Barrels are dark-stained stave drums in
dark metal with steel hoops, never brown. Point lights cast no shadows; three per site.

Where (found at run time, nothing guessed in advance):
- Ship-channel cliffs: both slopes of the north-east sea channel city_ocean.py cut (heading HC 40 deg,
  cut half width 12 deg plus 10 deg falloff), at angular offsets 59 and 71 deg off the centreline -
  between the sunset-swing/rooftop-taverna band (50/56), the stargazing band (62/68), the alpine-slide
  62 deg and the glass-igloo band (74/81), and well outside the mansions (14/18/22), cliff bars
  (16/20/24), lookouts (27/33), sun decks (30/36), olive terraces (38/44) and cliff restaurants
  (40/46) - at radii 47000..67000 cm, tried first up to 2 sites.
- Bay far-coast cliffs: radial spokes every 15 deg from -22.5 to 172.5 deg (half a step off the cliff
  bars' 12 deg spokes and the olive terraces' 15 deg spokes) at radii 46500..66500 cm, excluding
  headings within 28 deg of the channel heading (the shipping lane), tried next up to 3 sites in total;
  any shortfall is then filled from the remaining channel candidates. Built centres keep 125 m apart.
- Every candidate must pass, in order: River Walk keep-out at centre and all four footprint corners
  (rw_keepout.py, a safety belt), outside the port search box (district_plan.PORT_SEARCH grown by 3 km,
  the par_cliff_bars precedent), dry traced ground at every footprint sample, tier decks descending
  toward the sea by a walkable 45..380 cm a tier, the front deck at least 350 cm over the water, ground
  variation across any one tier at most 650 cm, and a real cliff drop: ground 12 m past the front rail
  at least 250 cm below the front deck (or water) at at least two of three sample lines. The footprint
  is then checked with city_clear.Clearance.is_clear and claimed; anything failing a test, or blocked
  by an earlier job's pieces, is skipped and logged.
- The whole reach lies inside city_clear's bay-water plan rectangle, so the Clearance is made with
  allow_water=True (the par_cliff_bars / par_olive_terraces / channel_mansions precedent: the shore
  hills are dry land inside that rectangle). The dry-ground and cliff-drop sampling above is the real
  water guard: any water or no ground under a terrace skips the site.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with pcwtx_, and nothing else.
  It never moves, hides, re-materials or deletes anything it did not make. Its "Removes" is nothing;
  it hides nothing. Materials and the palm mesh are all loaded and checked before anything is destroyed.
- Every footprint is checked with city_clear.Clearance.is_clear before anything is placed for that site
  and claimed afterwards. Repeated parts are instanced (one ISM actor per part, mesh and material).
- Units are centimetres, z is up. Deck heights come from traced ground only (`clear.ground`), never a
  guessed height. No people, no real brands, invented names only, no browns on furniture.

Run in the live editor (PC session only):
    py "Scripts/par_cliff_wine_terraces.py"
Log: par_cliff_wine_terraces.txt next to this script.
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
import rw_keepout as RWK  # noqa: E402 -- import-safe: defines rw_keepout(), audits only as __main__

P = "pcwtx_"
FOLDER = "City/Paradise/CliffWine"

WATER_Z = -3750.0
HC = 40.0                    # ship-channel heading, degrees (city_ocean.py)
CHANNEL_OFFS = (59.0, 71.0)  # deg off the channel centreline, each side (see docstring bands)
CHANNEL_RADII = (47000.0, 52000.0, 57000.0, 62000.0, 67000.0)
BAY_HEADINGS = tuple(-22.5 + 15.0 * k for k in range(14))   # -22.5 .. 172.5 deg
BAY_RADII = (46500.0, 51500.0, 56500.0, 61500.0, 66500.0)
CHANNEL_EXCL = 28.0          # deg around HC excluded on the bay spokes (shipping lane + margin)
MAXB = 3
MAX_CHANNEL_FIRST = 2
MIN_SPACING = 12500.0        # cm between built terrace centres
PORT_BOX = (9000.0, 25000.0, 11000.0, 33000.0)   # district_plan.PORT_SEARCH grown by 3 km

LX0, LX1 = -1400.0, 1400.0   # footprint along the view direction (+lx faces the sea)
LYH = 1600.0                 # footprint half-width along the shore (ly)
SAMPLE_LX = (-1400.0, -900.0, -500.0, 0.0, 500.0, 900.0, 1400.0)
SAMPLE_LY = (-1600.0, -800.0, 0.0, 800.0, 1600.0)
TIER_BANDS = ((-1400.0, -900.0, -500.0), (-500.0, 0.0, 500.0), (500.0, 900.0, 1400.0))  # back, mid, front
TIER_EDGES = ((-1400.0, -500.0), (-500.0, 500.0), (500.0, 1400.0))
FOUND_BELOW = 120.0          # foundation walls start this far under the lowest sampled ground of their wall
AISLE = 190.0                # half-width of the clear central stair aisle (ly)

NAMES = ["CIMA DEL MARE", "VIGNA MARINA", "UVA DEL FARO", "TERRAZZA VITE", "ALTO MARE VINO", "VITE CLIFF"]

# Existing materials only. Every path below was checked under unreal/Content on this branch. A key with
# no loadable path stops the run before anything is destroyed (RULES checklist item 8).
MATS = {
    "white": ["/Game/City/RealBuildings/M_RBT_Render"],
    "limestone": ["/Game/City/RealBuildings/M_RBT_Limestone"],
    "stone": ["/Game/City/Plazas/M_PLZ_Stone"],
    "stonelight": ["/Game/City/Storefronts/M_SF_StoneLight"],
    "granite": ["/Game/City/RealBuildings/M_RB_PathGranite"],
    "darkstone": ["/Game/City/RealBuildings/M_RB_DarkStone"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete"],
    "glass": ["/Game/City/Storefronts/M_SF_Glass"],
    "roofglass": ["/Game/City/Rooftops/M_Roof_Glass"],
    "blackmetal": ["/Game/City/Storefronts/M_SF_BlackMetal"],
    "darkmetal": ["/Game/City/Plazas/M_PLZ_DarkMetal"],
    "steel": ["/Game/City/StreetLife/M_Lifex_BrushedSteel"],
    "brass": ["/Game/City/Storefronts/M_SF_BrassGold"],
    "cream": ["/Game/City/StreetLife/M_Lifex_UmbCream"],
    "umbnavy": ["/Game/City/StreetLife/M_Lifex_UmbNavy"],
    "navy": ["/Game/City/Storefronts/M_SF_PlasterNavy"],
    "leaf": ["/Game/City/StreetLife/M_Lifex_Leaf"],
    "leafb": ["/Game/City/StreetLife/M_Lifex_LeafA"],
    "bark": ["/Game/City/StreetLife/M_Lifex_Bark"],
    "soil": ["/Game/City/StreetLife/M_Lifex_Soil"],
    "planter": ["/Game/City/StreetLife/M_Lifex_PlanterStone"],
    "bulb": ["/Game/City/StreetLife/M_Lifex_BulbWarm"],
    "glow": ["/Game/City/StreetLife/M_Lifex_LampGlow"],
    "bottle": ["/Game/City/Storefronts/M_SF_Bottle"],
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
    a.set_actor_label(P + label)   # first: a failure below still leaves a pcwtx_ actor to clean up next run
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

    def cone(self, label, mk, x, y, z0, z1, r):
        """An engine cone: base radius r at z0 rising to its point at z1 (a parasol canopy)."""
        if min(r, z1 - z0) < 0.5:
            return
        self._put(label, CONE, mk, xform(x, y, (z0 + z1) / 2.0, 0.0, 0.0, 0.0,
                                         r / 50.0, r / 50.0, (z1 - z0) / 100.0))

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
    a.set_actor_label(P + label)   # first: a failure below still leaves a pcwtx_ actor to clean up next run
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
    a.set_actor_label(P + label)   # first: a failure below still leaves a pcwtx_ actor to clean up next run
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

    def cone(self, label, mk, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, z0, z1, r)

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
                continue    # the shipping lane and job 322's channel coves
            a = math.radians(h)
            x, y = r * math.cos(a), r * math.sin(a)
            yaw = math.degrees(math.atan2(-y, -x))
            out.append((x, y, yaw, f"bay head{h:+.1f} r{r:.0f}"))
    return out


def dry(z):
    """True when a traced ground height is real dry land well over the water."""
    return z is not None and z > WATER_Z + 60.0


def evaluate(clear, cand):
    """Full site test for one candidate. Returns a plan dict, or None (the skip reason is logged)."""
    x, y, yaw, label = cand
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
    if spread > 650.0:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): ground varies {spread:.0f} cm across a tier, too uneven to terrace")
        return None
    drops = 0
    for ly in (-1200.0, 0.0, 1200.0):
        sx, sy = rel(x, y, yaw, LX1 + 1200.0, ly)
        z = clear.ground(sx, sy)
        if z is None or z <= WATER_Z + 120.0 or z <= zf - 250.0:
            drops += 1
    if drops < 2:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): no cliff drop past the front rail ({drops}/3 lines fall away)")
        return None
    return {"x": x, "y": y, "yaw": yaw, "label": label, "za": za, "zm": zm, "zf": zf,
            "zlo": min(band_min) - FOUND_BELOW,
            "band_min": band_min, "zc": zc, "drops": drops}


# ------------------------------------------------------------------ small builders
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


def glass_rail_along_y(f, tag, lx, ly0, ly1, ztop, step=200.0):
    """A frameless glass balustrade along local y at (lx), deck interior toward -lx: steel shoe,
    glass pane butted behind it, posts standing on the shoe behind the pane."""
    n = max(1, int(round((ly1 - ly0) / step)))
    for i in range(n + 1):
        ly = ly0 + (ly1 - ly0) * i / n
        f.box(f"{tag}_post", "steel", lx, ly, ztop + 12.0, ztop + 108.0, 8.0, 8.0)
    f.box(f"{tag}_shoe", "steel", lx, (ly0 + ly1) / 2.0, ztop, ztop + 12.0, 10.0, abs(ly1 - ly0))
    f.box(f"{tag}_glass", "roofglass", lx - 6.0, (ly0 + ly1) / 2.0, ztop + 12.0, ztop + 105.0, 4.0, abs(ly1 - ly0))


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
            f.box(f"{tag}_cheek", "stone", lx, s * 172.0, z_lo, top + 42.0, run, 12.0)
            f.box(f"{tag}_cheekcap", "limestone", lx, s * 172.0, top + 42.0, top + 50.0, run, 16.0)


def pergola(f, tag, cx, cy, w, d, ztop, rng=None, vine=False):
    """Four dark posts, perimeter beams and open slats over a w x d area at (cx, cy); a warm bulb strip
    under the front (+lx) beam. With vine, irregular leaf clusters drape the slat tops and front edge."""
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
    f.box(f"{tag}_strip", "bulb", cx + w / 2.0, cy, ztop + 273.0, ztop + 280.0, 6.0, d - 40.0)
    if vine and rng is not None:
        for k in range(16):
            lx = cx + rng.uniform(-w / 2.0 + 30.0, w / 2.0 - 30.0)
            ly = cy + rng.uniform(-d / 2.0 + 30.0, d / 2.0 - 30.0)
            mk = ("leaf", "leafb")[rng.randrange(2)]
            rx, ry, rz = rng.uniform(34.0, 58.0), rng.uniform(34.0, 58.0), rng.uniform(22.0, 36.0)
            f.ell(f"{tag}_vineleaf", mk, lx, ly, ztop + 304.0 + rz * 0.55, rx, ry, rz)
        for k in range(7):
            ly = cy - d / 2.0 + (k + 0.5) * d / 7.0
            rz = rng.uniform(24.0, 36.0)
            mk = ("leaf", "leafb")[rng.randrange(2)]
            f.ell(f"{tag}_vinehang", mk, cx + w / 2.0 + 4.0, ly, ztop + 280.0 - rz * 0.4,
                  rng.uniform(26.0, 42.0), rng.uniform(30.0, 46.0), rz)
        bump("pergola vines")


def bottle(f, tag, lx, ly, z0):
    """A dark wine bottle standing on z0: body and neck in bottle glass."""
    f.cyl(f"{tag}_body", "bottle", lx, ly, z0, z0 + 24.0, 5.5)
    f.cyl(f"{tag}_neck", "bottle", lx, ly, z0 + 24.0, z0 + 34.0, 2.0)
    bump("bottles")


def wine_glass(f, tag, lx, ly, z0):
    """A wine glass standing on z0: stem and cup in clear glass."""
    f.cyl(f"{tag}_stem", "glass", lx, ly, z0, z0 + 7.0, 1.4)
    f.cyl(f"{tag}_cup", "glass", lx, ly, z0 + 7.0, z0 + 16.0, 3.4)
    bump("glasses")


def barrel(f, tag, lx, ly, z0, as_table=False):
    """An upright barrel: a bulging dark stave drum in five segments (narrow ends, wide middle),
    four steel hoops standing proud of the stave segments, and a dark lid with a bung.
    As a table it carries a stone top disc instead."""
    for (za, zb, r) in ((0.0, 17.0, 24.0), (17.0, 34.0, 30.0), (34.0, 51.0, 33.0),
                        (51.0, 68.0, 30.0), (68.0, 85.0, 24.0)):
        f.cyl(f"{tag}_stave", "darkmetal", lx, ly, z0 + za, z0 + zb, r)
    # Hoops sit wholly inside one stave segment each, 1.5 cm proud of its radius, never across a joint.
    f.cyl(f"{tag}_hoop_a", "steel", lx, ly, z0 + 3.0, z0 + 9.0, 25.5)
    f.cyl(f"{tag}_hoop_b", "steel", lx, ly, z0 + 20.0, z0 + 26.0, 31.5)
    f.cyl(f"{tag}_hoop_c", "steel", lx, ly, z0 + 54.0, z0 + 60.0, 31.5)
    f.cyl(f"{tag}_hoop_d", "steel", lx, ly, z0 + 71.0, z0 + 77.0, 25.5)
    if as_table:
        f.cyl(f"{tag}_tabletop", "stonelight", lx, ly, z0 + 85.0, z0 + 92.0, 48.0)
    else:
        f.cyl(f"{tag}_lid", "blackmetal", lx, ly, z0 + 85.0, z0 + 90.0, 24.0)
        f.cyl(f"{tag}_bung", "blackmetal", lx + 10.0, ly, z0 + 90.0, z0 + 95.0, 4.0)
    bump("barrels")


def communal_table(f, tag, lx, ly, ztop):
    """A long communal wine table along the contour (ly) with a navy runner, plate settings,
    bottles and glasses, and benches with navy pads on both sides."""
    f.box(f"{tag}_top", "stonelight", lx, ly, ztop + 72.0, ztop + 80.0, 95.0, 560.0)
    f.box(f"{tag}_runner", "navy", lx, ly, ztop + 80.0, ztop + 82.0, 30.0, 500.0)
    for sx in (-32.0, 32.0):
        for sy in (-220.0, 220.0):
            f.box(f"{tag}_leg", "blackmetal", lx + sx, ly + sy, ztop, ztop + 72.0, 6.0, 6.0)
    for s in (1.0, -1.0):
        bx = lx + s * 85.0
        f.box(f"{tag}_bench", "cream", bx, ly, ztop + 44.0, ztop + 52.0, 42.0, 480.0)
        f.box(f"{tag}_benchpad", "navy", bx, ly, ztop + 52.0, ztop + 58.0, 36.0, 460.0)
        for sy in (-190.0, 190.0):
            f.box(f"{tag}_bleg", "blackmetal", bx, ly + sy, ztop, ztop + 44.0, 34.0, 8.0)
    for sx in (-28.0, 28.0):
        for sy in (-190.0, -64.0, 64.0, 190.0):
            f.cyl(f"{tag}_plate", "white", lx + sx, ly + sy, ztop + 80.0, ztop + 82.5, 11.0)
    bottle(f, tag + "_bottle", lx, ly - 110.0, ztop + 82.0)
    bottle(f, tag + "_bottle", lx, ly + 110.0, ztop + 82.0)
    wine_glass(f, tag + "_glass", lx - 28.0, ly - 150.0, ztop + 80.0)
    wine_glass(f, tag + "_glass", lx + 28.0, ly + 150.0, ztop + 80.0)
    wine_glass(f, tag + "_glass", lx - 28.0, ly + 40.0, ztop + 80.0)
    wine_glass(f, tag + "_glass", lx + 28.0, ly - 40.0, ztop + 80.0)
    bump("long tables")


def round_parasol_table(f, tag, lx, ly, ztop, mk):
    """A round stone table with four chairs facing it and a cone-canopy parasol."""
    f.cyl(f"{tag}_top", "stonelight", lx, ly, ztop + 70.0, ztop + 76.0, 58.0)
    f.cyl(f"{tag}_ped", "blackmetal", lx, ly, ztop, ztop + 70.0, 7.0)
    f.cyl(f"{tag}_foot", "blackmetal", lx, ly, ztop, ztop + 6.0, 30.0)
    for a in (0.0, 90.0, 180.0, 270.0):
        g = f.sub(lx, ly, a)
        g.box(f"{tag}_seat", "cream", 105.0, 0.0, ztop + 42.0, ztop + 50.0, 46.0, 46.0)
        g.box(f"{tag}_backr", "blackmetal", 126.0, 0.0, ztop + 50.0, ztop + 96.0, 6.0, 46.0)
        g.box(f"{tag}_backpad", "navy", 121.5, 0.0, ztop + 56.0, ztop + 88.0, 4.0, 38.0)
        for sx in (88.0, 122.0):
            for sy in (-17.0, 17.0):
                g.box(f"{tag}_cleg", "blackmetal", sx, sy, ztop, ztop + 42.0, 4.0, 4.0)
    bottle(f, tag + "_bottle", lx + 14.0, ly + 14.0, ztop + 76.0)
    wine_glass(f, tag + "_glass", lx - 20.0, ly - 10.0, ztop + 76.0)
    f.cyl(f"{tag}_pole", "blackmetal", lx, ly, ztop + 76.0, ztop + 232.0, 3.5)
    f.cone(f"{tag}_canopy", mk, lx, ly, ztop + 210.0, ztop + 256.0, 170.0)
    f.cyl(f"{tag}_finial", "steel", lx, ly, ztop + 256.0, ztop + 270.0, 4.0)
    bump("round tables")


def lounger(f, tag, lx, ly, ztop, yaw=0.0):
    """A sun lounger: cream cushion on a black metal frame, backrest raised toward -lx."""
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
            sag = 45.0 * 4.0 * t * (1.0 - t)
            p = (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t, ztop + 300.0 - sag)
            if prev is not None:
                mx, my, mz = (prev[0] + p[0]) / 2.0, (prev[1] + p[1]) / 2.0, (prev[2] + p[2]) / 2.0
                ln = math.hypot(p[0] - prev[0], p[1] - prev[1])
                ang = math.degrees(math.atan2(p[1] - prev[1], p[0] - prev[0]))
                f.box(f"{tag}_wire", "blackmetal", mx, my, mz - 1.5, mz + 1.5, ln + 4.0, 2.0, yaw=ang)
            if 0 < i < n and i % 2 == 0:
                f.box(f"{tag}_bulb", "bulb", p[0], p[1], p[2] - 12.0, p[2] - 4.0, 7.0, 7.0)
            prev = p


def vine_row(f, tag, lx, z0, rng):
    """One trellis row along the contour (site ly) on a soil strip at site lx, standing on z0
    (the soil top). A gap is left at the central stair path (|ly| < 380) so the aisle stays walkable.
    The row runs ly -1250..1250 in the site frame."""
    g = f.sub(lx, 0.0, 90.0)            # sub-frame +x runs along the site's ly (the contour)
    length = 2500.0
    for k in range(9):
        px = -length / 2.0 + k * 312.5
        if abs(px) < 380.0:
            continue
        g.box(f"{tag}_post", "blackmetal", px, 0.0, z0, z0 + 190.0, 10.0, 10.0)
    for s in (1.0, -1.0):               # gate posts carry the wire ends at the path gap
        g.box(f"{tag}_post", "blackmetal", s * 395.0, 0.0, z0, z0 + 190.0, 10.0, 10.0)
    for s in (1.0, -1.0):               # two wire lines, butted into the gate posts at the path gap
        seg_c = s * (395.0 + (length / 2.0 - 395.0) / 2.0)
        seg_l = length / 2.0 - 395.0
        g.rod(f"{tag}_wire", "darkmetal", seg_c, 0.0, z0 + 150.0, seg_l, 1.6, pitch=90.0)
        g.rod(f"{tag}_wire", "darkmetal", seg_c, 0.0, z0 + 185.0, seg_l, 1.6, pitch=90.0)
    for k in range(9):                  # vine trunks, offset from the posts
        px = -length / 2.0 + 140.0 + k * 312.5
        if px > length / 2.0 or abs(px) < 380.0:
            continue
        g.cyl(f"{tag}_trunk", "bark", px, 0.0, z0, z0 + 70.0, 4.0)
    m = int(length / 90.0)
    for k in range(m):
        px = -length / 2.0 + (k + 0.5) * (length / m)
        if abs(px) < 380.0:
            continue
        mk = ("leafb", "leaf", "leafb")[rng.randrange(3)]
        jx, jy = rng.uniform(-18.0, 18.0), rng.uniform(-30.0, 30.0)
        rx, ry, rz = rng.uniform(36.0, 58.0), rng.uniform(30.0, 50.0), rng.uniform(34.0, 52.0)
        zc = z0 + rng.uniform(90.0, 185.0)
        g.ell(f"{tag}_leaf", mk, px + jx, jy, zc, rx, ry, rz)
        if rng.randrange(2):            # a second, smaller cluster: irregular canopy, no single blob
            g.ell(f"{tag}_leaf2", mk, px + jx + rng.uniform(-40.0, 40.0), jy + rng.uniform(-45.0, 45.0),
                  zc + rng.uniform(-15.0, 35.0), rx * 0.6, ry * 0.6, rz * 0.6)
    for k in range(0, m, 4):            # a navy grape bunch hangs from the lower wire every fourth bay
        px = -length / 2.0 + (k + 0.5) * (length / m)
        if abs(px) < 480.0:
            continue
        for (bx, bz, br) in ((0.0, 140.0, 6.5), (7.0, 132.0, 5.5), (-6.0, 131.0, 5.0)):
            g.ell(f"{tag}_grape", "navy", px + bx, 0.0, z0 + bz, br, br, br * 1.35)
    bump("vine rows")


# ------------------------------------------------------------------ shell and tiers
def build_shell(f, tag, plan):
    """Foundations, the three stepped slabs and paver decks, riser walls with granite base courses,
    stairs, glass rails (stepped at the tier boundaries, with single corner posts) and the back parapet."""
    za, zm, zf = plan["za"], plan["zm"], plan["zf"]
    decks = (za, zm, zf)
    f.box(f"{tag}_found_front", "stone", LX1, 0.0, plan["band_min"][2] - FOUND_BELOW, zf - 5.0, 120.0, 2 * LYH + 240.0)
    f.box(f"{tag}_found_back", "stone", LX0, 0.0, plan["band_min"][0] - FOUND_BELOW, za - 5.0, 120.0, 2 * LYH + 240.0)
    side_runs = ((-1340.0, -500.0), (-500.0, 500.0), (500.0, 1340.0))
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
                mk = "granite" if (i * 3 + j * 5) % 7 == 0 else "stonelight"
                f.boxc(f"{tag}_paver", mk, lx0 + (i + 0.5) * (lx1 - lx0) / nx,
                       -LYH + (j + 0.5) * 2 * LYH / ny, deck - 2.5,
                       (lx1 - lx0) / nx - 2.0, 2 * LYH / ny - 2.0, 5.0)
    # Riser walls between tiers, stopped at the central stair aisle, with a granite base course
    # butted against the foot of each riser on the lower tier.
    for (boundary, z_hi, z_lo) in ((-500.0, za, zm), (500.0, zm, zf)):
        for s in (1.0, -1.0):
            lo = AISLE if s > 0 else -LYH
            hi = LYH if s > 0 else -AISLE
            f.box(f"{tag}_riser", "stone", boundary - 10.0, (lo + hi) / 2.0, z_lo, z_hi - 5.0, 20.0, hi - lo)
            f.box(f"{tag}_riserbase", "granite", boundary + 17.0, (lo + hi) / 2.0, z_lo, z_lo + 22.0, 34.0, hi - lo)
    stairs(f, tag + "_st_ab", -500.0, za, zm)
    stairs(f, tag + "_st_bc", 500.0, zm, zf)
    # Glass rails: front edge full width, side edges per tier with gaps at the steps closed by
    # single corner posts spanning from the lower deck to the upper rail top (no shared posts).
    glass_rail_along_y(f, tag + "_rail_front", LX1 - 12.0, -LYH + 16.0, LYH - 16.0, zf)
    for s in (1.0, -1.0):
        f.box(f"{tag}_rail_corner", "steel", LX1 - 16.0, s * (LYH - 12.0), zf, zf + 108.0, 8.0, 8.0)
    side_rail_runs = ((-1368.0, -520.0), (-480.0, 480.0), (520.0, 1374.0))
    for k, (lx0, lx1) in enumerate(side_rail_runs):
        for s in (1.0, -1.0):
            glass_rail_along_x(f, f"{tag}_rail_side{k}", lx0, lx1, s * (LYH - 12.0), decks[k], inward=-s)
    for (boundary, z_hi, z_lo) in ((-500.0, za, zm), (500.0, zm, zf)):
        for s in (1.0, -1.0):
            f.box(f"{tag}_rail_step", "steel", boundary, s * (LYH - 12.0), z_lo, z_hi + 108.0, 8.0, 8.0)
    # Back parapet with a gate gap at the aisle; lit piers butt its inner face (never fill its space).
    for s in (1.0, -1.0):
        ly0, ly1 = (AISLE, LYH - 14.0) if s > 0 else (-(LYH - 14.0), -AISLE)
        f.box(f"{tag}_par_back", "white", LX0 + 12.0, (ly0 + ly1) / 2.0, za, za + 55.0, 24.0, ly1 - ly0)
        f.box(f"{tag}_parcap_back", "limestone", LX0 + 12.0, (ly0 + ly1) / 2.0, za + 55.0, za + 63.0, 32.0, ly1 - ly0)
        f.box(f"{tag}_pier", "stone", LX0 + 54.0, s * 250.0, za, za + 190.0, 60.0, 60.0)
        f.box(f"{tag}_piercap", "bulb", LX0 + 54.0, s * 250.0, za + 190.0, za + 200.0, 66.0, 66.0)


def build_back_tier(f, tag, za, name, rng):
    """Top tier: the tasting bar under its vine pergola (left of the aisle), barrels and loungers right."""
    cy = -780.0
    f.box(f"{tag}_backwall", "stone", -1310.0, cy, za, za + 270.0, 24.0, 1240.0)
    f.box(f"{tag}_backcap", "limestone", -1310.0, cy, za + 270.0, za + 282.0, 36.0, 1260.0)
    f.text(f"{tag}_sign", name, -1290.0, cy, za + 240.0, 38.0, (255, 214, 160))
    # Back-bar unit against the wall front face (lx -1298): panel between the posts, shelves butted to it.
    for sly in (cy + 210.0, cy - 210.0):
        f.box(f"{tag}_bb_post", "blackmetal", -1265.0, sly, za, za + 210.0, 12.0, 12.0)
    f.box(f"{tag}_bb_panel", "darkstone", -1277.0, cy, za, za + 210.0, 8.0, 408.0)
    for z in (za + 70.0, za + 120.0, za + 170.0):
        f.box(f"{tag}_bb_shelf", "stonelight", -1250.0, cy, z, z + 5.0, 44.0, 360.0)
        f.box(f"{tag}_bb_glow", "glow", -1234.0, cy, z - 6.0, z, 6.0, 320.0)
        for j in range(7):
            f.cyl(f"{tag}_bb_bottle", "bottle", -1250.0, cy - 150.0 + j * 50.0, z + 5.0, z + 32.0, 5.0)
    f.box(f"{tag}_bb_topglow", "glow", -1277.0, cy, za + 210.0, za + 218.0, 10.0, 432.0)
    # Pergola over the bar: front posts stand clear of the counter front, back posts 11 cm off the wall face.
    pergola(f, tag + "_barpg", -1065.0, cy, 430.0, 600.0, za, rng=rng, vine=True)
    f.box(f"{tag}_counter", "blackmetal", -1020.0, cy, za, za + 104.0, 80.0, 640.0)
    f.box(f"{tag}_ctop", "stonelight", -1020.0, cy, za + 104.0, za + 112.0, 96.0, 656.0)
    f.box(f"{tag}_cstrip", "bulb", -977.0, cy, za + 20.0, za + 26.0, 6.0, 520.0)
    f.rod(f"{tag}_footrail", "steel", -950.0, cy, za + 28.0, 600.0, 3.0, roll=90.0)
    for ly in (cy - 250.0, cy, cy + 250.0):   # brackets butt the counter front face and meet the rail
        f.box(f"{tag}_footbracket", "steel", -965.0, ly, za + 24.0, za + 32.0, 30.0, 6.0)
    for ly in (-1020.0, -860.0, -700.0, -540.0):
        f.cyl(f"{tag}_stool_seat", "cream", -920.0, ly, za + 72.0, za + 80.0, 21.0)
        f.cyl(f"{tag}_stool_post", "blackmetal", -920.0, ly, za + 8.0, za + 72.0, 3.5)
        f.cyl(f"{tag}_stool_foot", "blackmetal", -920.0, ly, za, za + 8.0, 20.0)
    for ly in (-950.0, -750.0):
        bottle(f, tag + "_cbottle", -1030.0, ly, za + 112.0)
    for ly in (-850.0, -650.0, -550.0):
        wine_glass(f, tag + "_cglass", -1000.0, ly, za + 112.0)
    # Barrels and loungers on the right apron, clear of the stair aisle.
    for (bx, by) in ((-1200.0, 650.0), (-1020.0, 980.0), (-1220.0, 1150.0)):
        barrel(f, f"{tag}_barrel", bx, by, za)
    barrel(f, f"{tag}_btable", -850.0, 1050.0, za, as_table=True)
    bottle(f, tag + "_btbottle", -835.0, 1035.0, za + 92.0)
    wine_glass(f, tag + "_btglass", -870.0, 1080.0, za + 92.0)
    lounger(f, tag + "_lg_a", -720.0, 620.0, za)
    lounger(f, tag + "_lg_b", -720.0, 920.0, za)
    planter_shrub(f, tag + "_pb", -1250.0, 1450.0, za, big=True)
    palm_planter(f, tag + "_palm", -1250.0, -1450.0, za)
    bump("tasting bars")


def build_mid_tier(f, tag, zm, rng, site_idx):
    """Middle tier: two communal tables under vine pergolas, round parasol tables at the back corners."""
    for s in (1.0, -1.0):
        cy = s * 850.0
        side = "a" if s > 0 else "b"
        pergola(f, f"{tag}_dinepg_{side}", 0.0, cy, 520.0, 760.0, zm, rng=rng, vine=True)
        communal_table(f, f"{tag}_long_{side}", 0.0, cy, zm)
    round_parasol_table(f, tag + "_round_a", -300.0, 1380.0, zm, "cream" if site_idx % 2 == 0 else "umbnavy")
    round_parasol_table(f, tag + "_round_b", -300.0, -1380.0, zm, "umbnavy" if site_idx % 2 == 0 else "cream")
    planter_shrub(f, tag + "_pm_l", 350.0, -1450.0, zm)
    planter_shrub(f, tag + "_pm_r", 350.0, 1450.0, zm)


def build_front_tier(f, tag, zf, rng):
    """Front tier: two vine rows on soil strips broken at the aisle, barrel tables at the corners,
    a telescope at the rail, planters and festoon lights over the rows."""
    for row_lx in (780.0, 1120.0):
        for s in (1.0, -1.0):
            f.box(f"{tag}_soil", "soil", row_lx, s * 815.0, zf, zf + 8.0, 240.0, 870.0)
        vine_row(f, f"{tag}_vine{row_lx:.0f}", row_lx, zf + 8.0, rng)
    for s in (1.0, -1.0):
        side = "a" if s > 0 else "b"
        barrel(f, f"{tag}_fbtable_{side}", 1250.0, s * 1380.0, zf, as_table=True)
        bottle(f, f"{tag}_fbtbottle_{side}", 1235.0, s * 1365.0, zf + 92.0)
        wine_glass(f, f"{tag}_fbtglass_{side}", 1270.0, s * 1410.0, zf + 92.0)
        planter_shrub(f, f"{tag}_pf_{side}", 650.0, s * 1450.0, zf)
    telescope(f, tag + "_scope", 1320.0, -650.0, zf)
    festoon(f, tag + "_fest", [(560.0, -1500.0), (560.0, 1500.0), (1300.0, 1500.0), (1300.0, -1500.0)], zf)


def build_site(b, tag, plan, name, site_idx):
    """Queue one whole cliff wine terrace (shell, tasting bar, dining pergolas and vine rows)."""
    f = Frame(b, plan["x"], plan["y"], plan["yaw"])
    za, zm, zf = plan["za"], plan["zm"], plan["zf"]
    rng = random.Random(948000 + site_idx * 1000)
    build_shell(f, tag, plan)
    build_back_tier(f, tag, za, name, rng)
    build_mid_tier(f, tag, zm, rng, site_idx)
    build_front_tier(f, tag, zf, rng)
    f.light(f"{tag}_bar_light", -1000.0, -780.0, za + 250.0, 1600.0, 2600.0)
    f.light(f"{tag}_dine_light", 0.0, 0.0, zm + 320.0, 1400.0, 3000.0)
    f.light(f"{tag}_front_light", 950.0, 0.0, zf + 260.0, 1000.0, 2400.0)
    bump("sites")


# ------------------------------------------------------------------ run
def main():
    load_materials()
    # The whole reach sits inside city_clear's bay-water rectangle, so allow_water=True (the
    # par_cliff_bars / par_olive_terraces precedent). Sites still need dry traced ground at every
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
                    f"{MIN_SPACING:.0f} cm of a cliff wine terrace already built this run")
                return
        tag = f"t{built:02d}_"
        name = NAMES[built % len(NAMES)]
        corners = [rel(plan["x"], plan["y"], plan["yaw"], lx, ly)
                   for lx in (LX0, LX1) for ly in (-LYH, LYH)]
        x0 = min(c[0] for c in corners)
        x1 = max(c[0] for c in corners)
        y0 = min(c[1] for c in corners)
        y1 = max(c[1] for c in corners)
        z0 = plan["zlo"]
        z1 = plan["za"] + 900.0
        if not clear.is_clear(x0, x1, y0, y1, z0, z1, 50.0, what=f"{tag} {name} cliff wine terrace ({cand[3]})"):
            return
        build_site(b, tag, plan, name, built)
        clear.claim(x0, x1, y0, y1, z0, z1)
        centres.append((plan["x"], plan["y"]))
        built += 1
        bump("terraces")
        log(f"built {name} at ({plan['x']:.0f}, {plan['y']:.0f}) facing {plan['yaw']:.0f} deg "
            f"({cand[3]}; decks back/mid/front {plan['za']:.0f}/{plan['zm']:.0f}/{plan['zf']:.0f}, "
            f"{plan['zf'] - WATER_Z:.0f} cm over the water, {plan['drops']}/3 cliff lines)")

    ci = 0
    while ci < len(chan) and built < MAX_CHANNEL_FIRST:
        attempt(chan[ci])
        ci += 1
    log(f"ship-channel phase: {built} terrace(s) built, {ci} candidates tried")
    bi = 0
    while bi < len(bay) and built < MAXB:
        attempt(bay[bi])
        bi += 1
    log(f"bay phase: {built} terrace(s) built, {bi} candidates tried")
    while ci < len(chan) and built < MAXB:
        attempt(chan[ci])
        ci += 1
    log(f"channel fill phase: {built} terrace(s) built, {ci}/{len(chan)} channel candidates tried")

    b.flush()
    log(f"done: {built} cliff wine terraces, {COUNT}")
    if not built:
        log("WARNING: no cliff site passed every check this run; nothing was built")


try:
    main()
except Exception:
    log("ERROR")
    log(traceback.format_exc())
with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w") as fh:
    fh.write("\n".join(LOG) + "\n")
print("PAR_CLIFF_WINE_TERRACES DONE")
