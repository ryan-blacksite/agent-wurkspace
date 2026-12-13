"""par_cocktail_terraces_bay: cocktail terraces over the bay (SWARM.md job 902).

SWARM.md job table, row 902, word for word:
"| 902 | `par_cocktail_terraces_bay` | Cocktail terraces over the bay: stepped glass-railed terraces with low sofas, fire tables and a long bar | `pctbx_` | `City/Paradise/BayCocktailTerraces` |  | open |"

Governing text read in full: RULES.md (incl. the City build-out rules), the top-of-SWARM utopia
notes ("tons of places to hang out like clubs, bars, pubs, lounges rooftop views... all loaded
with places to hang out"), "City build-out" (Dec 11) and "Outside cleanup" (Dec 12): additions
only, never replace/move/hide/delete anything built, every spot checked with
`city_clear.Clearance` before placing and claimed after, stand on traced ground only
(`clear.ground`), stay in your job's places, scripts only. The look: whites, greys, glass,
brushed and dark metal, no browns, real proportions, invented names only, no people, no real
brands. No final pass. This job's row lists no "Removes" and no hide-not-delete actors, so this
script hides nothing and destroys only its own `pctbx_` actors.

What it builds (label prefix pctbx_, folder City/Paradise/BayCocktailTerraces; engine shapes and
existing materials only, no new assets, one ISM actor per part+material shared across terraces):
up to 3 cocktail terraces on steel piles just off the bayfront boardwalk coping, over open bay
water, stepping down toward the water in three tiers (25 m out, 30 m along the shore):
  - a flat root landing at the traced promenade level, butting the coping face, with a lit
    entrance sign naming the terrace (both faces) and warm step lights on the entry riser;
  - a raised back tier (105 cm over the landing, reached by six central treads) holding the LONG
    BAR: a 22 m dark-stone counter with a pale stone top, brass footrail on brackets, a glow strip
    under the lip, seven stools facing it, a back bar with three lit bottle shelves at the back
    of the tier, and a slatted pergola with a warm underglow strip and the terrace name hanging
    over the counter;
  - a middle tier (35 cm down, one central tread) with two fire-table lounges: a low stone fire
    table with steel rim, glowing ember bed and dark logs, a low sofa facing it from the shore
    side and two armchairs facing back across it, plus palm and shrub planters;
  - a front tier (35 cm further down, about 85 cm over the water surface) with three low sofas
    facing the water along the glass rail, coffee tables, two more fire tables between them,
    corner planters with palms, globe lamps and a festoon loop in the corners.
Glass balustrades (steel posts, shoe and panel) run round the front edge and both sides of every
tier, stepped with the decks, and along the entry riser outside the stair aisle. Stone paver decks
with real joints on concrete substrates, dark fascia, beams and piles down to the traced seabed.
Warm shadowless point lights, capped at 12 for the whole job; the rest of the night glow is
emissive strips. No people, no real brands, no browns (logs are charred dark stone, deck pavers
are pale grey stone).

Where (found at run time, nothing guessed in advance): pile decks starting at the coping's water
face on the west deck (x 6500, facing east over the bay), the same shore the
par_art_deco_lounges (padx_) and par_boardwalk (pbwx_) jobs build off. West deck only: on the
south deck a 30 m wide terrace cannot fit between the River Walk inlet keep-out (x 7500..9100 at
the coping line y -9000) and the SOLSTICE CAY island rect (x from 11950), so no south candidate
is tried. Candidates sit in the three gaps the bay piers leave along the west deck -- south of
pier 2, between pier 2 and the port's mainland ferry pier, and north of pier 1 -- tried in a
fixed order (up to 3 built, one per gap; built footprint rectangles keep 4 m clear of each
other). Every candidate must pass, in order:
  - River Walk keep-out at the centre and all footprint corners (rw_keepout.py) and outside the
    north-east ship-channel wedge;
  - hard exclusion rectangles for the two old bay piers, the marina berths, the port search water,
    the mainland ferry pier (port_entry.py's MAIN_PIER rect), the three day-club islands and the
    four party barges (the par_art_deco_lounges / par_boardwalk rects, named in the log);
  - flat traced promenade paving in the deck band (-3701..-3696, the boardwalk recipe) at dense
    samples just landward of the coping across the whole terrace width, so a promenade lamp base,
    planter or beach tray there refuses the site;
  - open bay water (-3765..-3735) under every deck sample out to the front edge, so an existing
    deck, island, barge or swim platform refuses it;
  - city_clear.Clearance (allow_water=True, the over-water jobs' precedent: the whole reach sits
    inside the coarse bay-water plan rectangle) on a root rect at the coping (margin 0) and an
    inset footprint rect (50 cm margin), from below the seabed to 10 m over the landing.
A site that fails while building is skipped whole (each terrace queues into its own Batch and is
merged only on success), never half-built. The existing promenade rail still crosses each root
landing exactly as it crosses the par_art_deco_lounges step-ons; this script touches nothing
existing -- the PC opens a rail gate there as it does for those jobs.

Safety: the ONLY actors ever destroyed are pctbx_* from a previous run of this script, and that
happens only after every reused material/mesh path has been loaded and checked, so a missing
asset stops the run with a previous build intact. Nothing existing is moved, hidden,
re-materialled or deleted; nothing is hidden. Pile bottoms come from traces that ignore the
water-surface actors and start just under the water surface, never from a guessed depth.

Run in the live editor (PC session only):
    py "Scripts/par_cocktail_terraces_bay.py"
Log: par_cocktail_terraces_bay.txt next to this script. Safe to re-run.
Units are cm, z is up. Bay water z -3750, promenade deck top about z -3699 (both traced per site,
never assumed). Model: Muse Ember 1.1 Free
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

P = "pctbx_"
FOLDER = "City/Paradise/BayCocktailTerraces"

# Existing materials only. Every path below was checked under unreal/Content/ on this branch.
# A key with no loadable path stops the run before anything is destroyed (RULES checklist 8).
MATS = {
    "white": ["/Game/City/Plazas/M_PLZ_White"],
    "stone": ["/Game/City/Plazas/M_PLZ_Stone"],
    "stonelight": ["/Game/City/Storefronts/M_SF_StoneLight"],
    "baystone": ["/Game/Bay/MI_Bay_StoneWhite"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete"],
    "darkstone": ["/Game/City/RealBuildings/M_RB_DarkStone"],
    "blackmetal": ["/Game/City/Storefronts/M_SF_BlackMetal"],
    "darkmetal": ["/Game/City/Plazas/M_PLZ_DarkMetal"],
    "steel": ["/Game/City/StreetLife/M_Lifex_BrushedSteel"],
    "brass": ["/Game/City/Storefronts/M_SF_BrassGold"],
    "black": ["/Game/Materials/Exterior/M_Ext_Black"],
    "glass": ["/Game/City/Storefronts/M_SF_Glass"],
    "roofglass": ["/Game/City/Rooftops/M_Roof_Glass"],
    "bottle": ["/Game/Bay/MI_Bay_GlassTeal"],
    "warmglass": ["/Game/City/Shops/M_SHOP_WarmGlass"],
    "cream": ["/Game/City/StreetLife/M_Lifex_UmbCream"],
    "navy": ["/Game/City/StreetLife/M_Lifex_UmbNavy"],
    "leaf": ["/Game/City/StreetLife/M_Lifex_Leaf"],
    "leafb": ["/Game/City/StreetLife/M_Lifex_LeafA"],
    "soil": ["/Game/City/StreetLife/M_Lifex_Soil"],
    "planter": ["/Game/City/StreetLife/M_Lifex_PlanterStone"],
    "bulb": ["/Game/City/StreetLife/M_Lifex_BulbWarm"],
    "glowwarm": ["/Game/City/Signage/M_SGN_GlowWarm"],
}

PALM = "/Game/Exterior/Props/SM_ext_palm"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

LX_FRONT = 2500.0              # front deck edge, cm out from the coping face
LYH = 1500.0                   # half width along the shore (30 m terrace)
ROOT_LX1 = 240.0               # root landing runs lx 0..240 at promenade level
BACK_LX0, BACK_LX1 = 408.0, 1080.0     # back (bar) tier top surface, lx; entry treads fill 240..408
MID_LX0, MID_LX1 = 1136.0, 1780.0      # middle tier; one tread at 1080..1136
FRONT_LX0 = 1836.0             # front tier; one tread at 1780..1836
BACK_RISE, TIER_DROP = 105.0, 35.0     # landing->bar tier rise; drop per tier toward the water
AISLE = 180.0                  # half width of the clear central stair aisle (ly)
DECK_LO, DECK_HI = -3701.0, -3696.0    # traced boardwalk paving top band (par_art_deco_lounges)
WATER_LO, WATER_HI = -3765.0, -3735.0  # open bay water surface band
WATER_Z = -3750.0
TRACE_TOP = -3400.0            # samples trace from just above the boardwalk, never from the sky
MAXB = 3
MAX_LIGHTS = 12
BUILT_GAP = 400.0              # cm kept clear between built footprint rectangles

NAMES = ["AZURA BAY TERRACE", "THE VESPER TERRACE", "CALA LUNA BAR"]

WEST_X = 6500.0                # coping east face on the west deck

# Candidates in try-order: (origin x, origin y, yaw facing the water, label). Centres sit in the
# three gaps the bay piers leave (south of pier 2: y -7500..-6300; between pier 2 and the ferry
# pier: y -2300..-1300; north of pier 1: y 3700..3900), with fallbacks in the same gaps if a
# preferred spot is blocked on the day. The exclusion and keep-out tests below still refuse any
# candidate that overlaps a built piece, whatever the list says.
CANDIDATES = [
    (WEST_X, -7200.0, 0.0, "west shore y-7200"),
    (WEST_X, -1800.0, 0.0, "west shore y-1800"),
    (WEST_X, 3800.0, 0.0, "west shore y3800"),
    (WEST_X, -6600.0, 0.0, "west shore y-6600"),
    (WEST_X, -2100.0, 0.0, "west shore y-2100"),
    (WEST_X, -1500.0, 0.0, "west shore y-1500"),
]

# Hard exclusion rectangles (x0, x1, y0, y1): the two old bay piers, the marina berths, the port
# search water and mainland ferry pier, the three day-club islands and four party barges (the
# par_art_deco_lounges / par_boardwalk set, verified against those scripts on this branch).
EXCL_RECTS = [
    ("bay pier 1 deck", 6300.0, 10900.0, 1200.0, 2200.0),
    ("bay pier 2 deck", 6300.0, 10200.0, -4800.0, -3800.0),
    ("marina berths", 6200.0, 17700.0, 5400.0, 12100.0),
    ("port search water", 11700.0, 22300.0, 13700.0, 30300.0),
    ("main ferry pier", 6500.0, 9500.0, 200.0, 800.0),
    ("SOLSTICE CAY island", 11950.0, 18050.0, -7800.0, -3200.0),
    ("PALMIRA CAY island", 16950.0, 23050.0, -3800.0, 800.0),
    ("CORALINE CAY island", 18450.0, 24550.0, 1200.0, 5800.0),
    ("NEON TIDE barge", 19900.0, 24100.0, 1300.0, 3700.0),
    ("VELVET CURRENT barge", 18400.0, 22600.0, -4700.0, -2300.0),
    ("GOLDEN WAKE barge", 19900.0, 24100.0, -8700.0, -6300.0),
    ("HARBOUR LIGHT barge", 18400.0, 22600.0, 4300.0, 6700.0),
]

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
    for path in (PALM, TEXT_MAT, CUBE, CYL, SPHERE):
        if not eal.does_asset_exist(path) or unreal.load_asset(path) is None:
            raise RuntimeError(f"required asset missing: {path}")
    log(f"materials: {len(M)} existing assets loaded, none created; palm, text material and engine shapes present")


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
        raise RuntimeError(f"mesh did not load for {label}: {mesh}")
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves a pctbx_ actor to clean up next run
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


NO_SHADOW = ("glow", "bulb", "glass", "warmglass")


class Batch:
    """Queues instances by (part label, mesh, material key). flush() makes one ISM actor per queue.
    One terrace builds into its own Batch and is merged only when the whole terrace succeeds."""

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

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights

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


_text_mat = [None, False]   # (asset, tried): loaded once, then reused for every sign


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (0 faces +x)."""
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
    a.set_actor_label(P + f"{label}_{SEQ['text']:02d}")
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
    a.set_actor_label(P + f"{label}_{SEQ['light']:02d}")
    SEQ["light"] += 1
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx toward the water, ly along the shore) on an object at (ox, oy) turned yaw."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx from the coping toward the water, ly along the shore, z absolute.
    box()/cyl() take bottom/top absolute heights; boxc()/ell() take a centre height."""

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

    def palm(self, label, lx, ly, z, s=0.7):
        x, y = self.world(lx, ly)
        self.b._put(label, PALM, None, xform(x, y, z, self.yaw, 0.0, 0.0, s, s, s))
        bump("palms")

    def sub(self, lx, ly, yaw=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.yaw + yaw)


# ------------------------------------------------------------------ seabed (piles)
WORLD = [None]
WATER_IGNORE = []
SEABED_CACHE = {}


def _trace_floor(x, y):
    """Seabed height with the water surface actors ignored (the par_art_deco_lounges recipe)."""
    r = unreal.SystemLibrary.line_trace_single(
        WORLD[0], unreal.Vector(x, y, WATER_Z - 10.0), unreal.Vector(x, y, -20000.0),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, WATER_IGNORE,
        unreal.DrawDebugTrace.NONE, True)
    h = CC.hit_of(r)
    if h is None:
        return None
    t = h.to_tuple()
    if not t[0]:
        return None
    return t[5].z


def seabed_at(x, y):
    """Traced seabed under a pile, cached per metre; falls back deep (and logs) off the bay floor."""
    key = (int(round(x / 100.0)), int(round(y / 100.0)))
    if key not in SEABED_CACHE:
        z = _trace_floor(x, y)
        if z is None or z > WATER_LO - 20.0:
            bump("seabed_fallback")
            z = WATER_LO - 800.0
        SEABED_CACHE[key] = z
    return SEABED_CACHE[key]


# ------------------------------------------------------------------ site search
def rects_overlap(a, b):
    return a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]


def grown(r, m):
    return (r[0] - m, r[1] + m, r[2] - m, r[3] + m)


def in_channel_wedge(x, y):
    """True inside the north-east ship-channel wedge (city_ocean.py heading 40 deg)."""
    if math.hypot(x, y) < 36000.0:
        return False
    return abs((math.degrees(math.atan2(y, x)) - 40.0 + 180.0) % 360.0 - 180.0) <= 32.0


def footprint_rects(x, y, yaw):
    """Full, inset and root rectangles in world coords (yaw is 0 or 90 for every candidate)."""
    def w(lx, ly):
        return rel(x, y, yaw, lx, ly)

    def rect(lx0, lx1, ly0, ly1):
        pts = [w(lx, ly) for lx in (lx0, lx1) for ly in (ly0, ly1)]
        return (min(p[0] for p in pts), max(p[0] for p in pts),
                min(p[1] for p in pts), max(p[1] for p in pts))

    full = rect(0.0, LX_FRONT, -LYH, LYH)
    inset = rect(60.0, LX_FRONT - 60.0, -LYH + 60.0, LYH - 60.0)
    root = rect(0.0, 80.0, -160.0, 160.0)
    return full, inset, root


def root_samples(cy):
    """Promenade samples just landward of the west-deck coping face (x 6500), across the whole
    terrace width."""
    pts = []
    for off in range(-1400, 1401, 140):
        pts.append((6420.0, cy + off))
    for off in range(-1300, 1301, 260):
        pts.append((6350.0, cy + off))
    return pts


def evaluate(clear, cand):
    """Full site test for one candidate. Returns a plan dict, or None (the skip reason is logged)."""
    x, y, yaw, label = cand
    full, inset, root = footprint_rects(x, y, yaw)
    corners = [rel(x, y, yaw, lx, ly) for lx in (0.0, LX_FRONT) for ly in (-LYH, LYH)]
    for (cx, cy) in [(x, y)] + corners:
        if RWK.rw_keepout(cx, cy):
            log(f"skip {label}: inside the River Walk keep-out at ({cx:.0f}, {cy:.0f})")
            return None
        if in_channel_wedge(cx, cy):
            log(f"skip {label}: inside the ship-channel wedge at ({cx:.0f}, {cy:.0f})")
            return None
    for (name, x0, x1, y0, y1) in EXCL_RECTS:
        if rects_overlap(full, (x0, x1, y0, y1)):
            log(f"skip {label}: deck footprint touches {name}")
            return None
    # Root: flat traced promenade paving just inland of the coping (the deck band, never a
    # guessed height). Dense samples across the whole width: a lamp base, planter pot or beach
    # tray top anywhere in the landing strip refuses the site.
    deck_zs = []
    for (sx, sy) in root_samples(y):
        z = clear.ground(sx, sy, TRACE_TOP)
        if z is None or not (DECK_LO <= z <= DECK_HI):
            log(f"skip {label}: root ground {z} at ({sx:.0f}, {sy:.0f}) is not flat promenade paving")
            return None
        deck_zs.append(z)
    if max(deck_zs) - min(deck_zs) > 4.0:
        log(f"skip {label}: root deck varies {max(deck_zs) - min(deck_zs):.1f} cm, not flat")
        return None
    # Water: open bay surface under every deck sample out to the front edge (the water band, so
    # a beach tray, island, barge, swim platform or another job's deck refuses the site).
    for lx in (200.0, 600.0, 1200.0, 1800.0, 2200.0, LX_FRONT - 50.0):
        for ly in (-1300.0, -650.0, 0.0, 650.0, 1300.0):
            sx, sy = rel(x, y, yaw, lx, ly)
            z = clear.ground(sx, sy, TRACE_TOP)
            if z is None or not (WATER_LO <= z <= WATER_HI):
                log(f"skip {label}: water sample {z} at ({sx:.0f}, {sy:.0f}) is not open water")
                return None
    return {"x": x, "y": y, "yaw": yaw, "label": label, "base": max(deck_zs),
            "full": full, "inset": inset, "root": root}


# ------------------------------------------------------------------ deck shell
def deck_rect(f, lx0, lx1, ly0, ly1, top, sub_lx1=None):
    """One deck surface: concrete substrate (top 5 cm under the surface, front stopped short
    where a riser wall carries the paver edge) with stone pavers on top, 2 cm joints showing
    the substrate. Pavers butt edge to edge between neighbouring rects, never overlap."""
    s1 = lx1 if sub_lx1 is None else sub_lx1
    if s1 > lx0:
        f.box("substrate", "concrete", (lx0 + s1) / 2.0, (ly0 + ly1) / 2.0, top - 39.0, top - 5.0,
              s1 - lx0, ly1 - ly0)
    nx = max(1, int(round((lx1 - lx0) / 114.0)))
    ny = max(1, int(round((ly1 - ly0) / 112.0)))
    for i in range(nx):
        for j in range(ny):
            mk = "stone" if (i * 7 + j * 13) % 11 < 2 else "stonelight"
            f.boxc("paver", mk, lx0 + (i + 0.5) * (lx1 - lx0) / nx, ly0 + (j + 0.5) * (ly1 - ly0) / ny,
                   top - 2.5, (lx1 - lx0) / nx - 2.0, (ly1 - ly0) / ny - 2.0, 5.0)
    bump("paver tiles", nx * ny)


def pile(f, lx, ly, top):
    """One steel pile from 60 cm under the traced seabed up to a beam underside at `top`."""
    wx, wy = f.world(lx, ly)
    zb = seabed_at(wx, wy)
    f.b.cyl("pile", "steel", wx, wy, (zb - 60.0 + top) / 2.0, top - (zb - 60.0), 24.0)
    bump("piles")


def beams_and_piles(f, lx0, lx1, top, beam_lxs):
    """Transverse beams under a tier with piles, plus edge beams along both sides. Transverse
    beams butt the edge beams' inner faces (no corner overlap); edge piles keep 150 cm apart,
    which drops the middle positions on the narrow root landing instead of stacking piles."""
    for lx in beam_lxs:
        f.box("beam", "darkmetal", lx, 0.0, top - 115.0, top - 39.0, 50.0, 2 * LYH - 300.0)
        for ly in (-1200.0, 0.0, 1200.0):
            pile(f, lx, ly, top - 115.0)
    for s in (1.0, -1.0):
        f.box("beam_edge", "darkmetal", (lx0 + lx1) / 2.0, s * (LYH - 125.0), top - 115.0, top - 39.0,
              lx1 - lx0, 50.0)
        pts = []
        for lx in (lx0 + 100.0, (lx0 + lx1) / 2.0, lx1 - 100.0):
            if all(abs(lx - p) >= 150.0 for p in pts):
                pts.append(lx)
        for lx in pts:
            pile(f, lx, s * (LYH - 125.0), top - 115.0)


def glass_rail_along_x(f, lx0, lx1, ly, ztop, step=200.0):
    """Frameless glass balustrade along local x at ly: steel posts, shoe and glass panel."""
    n = max(1, int(round((lx1 - lx0) / step)))
    for i in range(n + 1):
        f.boxc("rail_post", "steel", lx0 + (lx1 - lx0) * i / n, ly, ztop + 54.0, 8.0, 8.0, 108.0)
    f.box("rail_shoe", "steel", (lx0 + lx1) / 2.0, ly, ztop, ztop + 12.0, abs(lx1 - lx0), 10.0)
    f.box("rail_glass", "roofglass", (lx0 + lx1) / 2.0, ly, ztop + 12.0, ztop + 105.0, abs(lx1 - lx0), 4.0)


def glass_rail_along_y(f, lx, ly0, ly1, ztop, step=200.0):
    """Frameless glass balustrade along local y at lx: steel posts, shoe and glass panel."""
    n = max(1, int(round((ly1 - ly0) / step)))
    for i in range(n + 1):
        f.boxc("rail_post", "steel", lx, ly0 + (ly1 - ly0) * i / n, ztop + 54.0, 8.0, 8.0, 108.0)
    f.box("rail_shoe", "steel", lx, (ly0 + ly1) / 2.0, ztop, ztop + 12.0, 10.0, abs(ly1 - ly0))
    f.box("rail_glass", "roofglass", lx, (ly0 + ly1) / 2.0, ztop + 12.0, ztop + 105.0, 4.0, abs(ly1 - ly0))


def riser_glow(f, lx_face, z_face_top, z_face_bot):
    """Small warm step lights on a riser face that looks toward +lx, outside the stair aisle.
    Each light is centred on the face plane: bedded 2 cm into the wall, 2 cm proud of it."""
    zc = (z_face_top + z_face_bot) / 2.0
    for (ly0, ly1) in ((-LYH + 100.0, -AISLE - 60.0), (AISLE + 60.0, LYH - 100.0)):
        n = max(1, int((ly1 - ly0) // 600))
        for i in range(n):
            ly = ly0 + (i + 0.5) * (ly1 - ly0) / n
            f.boxc("step_glow", "glowwarm", lx_face, ly, zc, 4.0, 300.0, 8.0)


def build_shell(f, base):
    """Root landing, entry treads, three stepped tier decks with risers and step lights,
    central stair treads between tiers, fascia, beams, piles to the seabed, glass rails."""
    back, mid, front = base + BACK_RISE, base + BACK_RISE - TIER_DROP, base + BACK_RISE - 2 * TIER_DROP
    inner = LYH - 8.0
    # Deck surfaces (substrates stop 20 cm short of the back/mid front edges at the risers).
    deck_rect(f, 0.0, ROOT_LX1, -inner, inner, base)
    deck_rect(f, BACK_LX0, BACK_LX1, -inner, inner, back, sub_lx1=BACK_LX1 - 20.0)
    for s in (1.0, -1.0):
        ly0, ly1 = (AISLE, inner) if s > 0 else (-inner, -AISLE)
        deck_rect(f, ROOT_LX1, BACK_LX0, ly0, ly1, back)                    # entry side strips (bar level)
        deck_rect(f, BACK_LX1, MID_LX0, ly0, ly1, mid)                      # drop-zone side strips (mid level)
        deck_rect(f, MID_LX1, FRONT_LX0, ly0, ly1, front)                   # drop-zone side strips (front level)
    deck_rect(f, MID_LX0, MID_LX1, -inner, inner, mid, sub_lx1=MID_LX1 - 20.0)
    deck_rect(f, FRONT_LX0, LX_FRONT - 8.0, -inner, inner, front)          # substrate stops at the fascia
    # Solid stone walls under the entry side strips, from the landing substrate top up to the
    # strip substrate bottoms: without them the bar-level strips float 71 cm over the landing
    # at the stair sides. Their front faces are flush with the strip faces above (stacked
    # masonry, never overlapping boxes).
    for s in (1.0, -1.0):
        ly0, ly1 = (AISLE, inner) if s > 0 else (-inner, -AISLE)
        f.box("entry_wall", "stone", (ROOT_LX1 + BACK_LX0) / 2.0, (ly0 + ly1) / 2.0, base - 5.0, back - 39.0,
              BACK_LX0 - ROOT_LX1, ly1 - ly0)
    # Entry treads in the aisle: six solid treads up from the landing to the bar tier.
    n_entry = 6
    run = (BACK_LX0 - ROOT_LX1) / n_entry
    for i in range(n_entry):
        top = base + (i + 1) * BACK_RISE / n_entry
        f.boxc("entry_tread", "stone", ROOT_LX1 + (i + 0.5) * run, 0.0, (base - 39.0 + top) / 2.0,
               run, 2 * AISLE, top - (base - 39.0))
    # One intermediate tread at each tier drop, in the aisle only.
    f.boxc("drop_tread", "stone", (BACK_LX1 + MID_LX0) / 2.0, 0.0, (mid - 39.0 + back - TIER_DROP / 2.0) / 2.0,
           MID_LX0 - BACK_LX1, 2 * AISLE, (back - TIER_DROP / 2.0) - (mid - 39.0))
    f.boxc("drop_tread", "stone", (MID_LX1 + FRONT_LX0) / 2.0, 0.0, (front - 39.0 + mid - TIER_DROP / 2.0) / 2.0,
           FRONT_LX0 - MID_LX1, 2 * AISLE, (mid - TIER_DROP / 2.0) - (front - 39.0))
    # Riser walls carrying the upper paver edges, front faces 1 cm recessed behind the lower
    # deck faces so no two faces are coplanar; step lights bedded into the faces.
    for (lx0, lx1, ztop, zbot) in ((BACK_LX1 - 20.0, BACK_LX1 - 1.0, back - 5.0, mid - 5.0),
                                   (MID_LX1 - 20.0, MID_LX1 - 1.0, mid - 5.0, front - 5.0)):
        for s in (1.0, -1.0):
            ly0, ly1 = (AISLE, inner) if s > 0 else (-inner, -AISLE)
            f.box("riser", "stone", (lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0, zbot, ztop, lx1 - lx0, ly1 - ly0)
    riser_glow(f, BACK_LX1 - 1.0, back - 12.0, mid + 4.0)
    riser_glow(f, MID_LX1 - 1.0, mid - 12.0, front + 4.0)
    # Entry riser step lights on the bar-level face at lx ROOT_LX1, looking back over the landing.
    for s in (1.0, -1.0):
        for ly in (s * 700.0, s * 1200.0):
            f.boxc("step_glow", "glowwarm", ROOT_LX1 - 1.0, ly, base + 10.0, 4.0, 300.0, 8.0)
    # Fascia: front edge of the front tier and side edges of every tier run, stepped with decks.
    f.box("fascia_front", "blackmetal", LX_FRONT - 4.0, 0.0, front - 39.0, front - 5.0, 8.0, 2 * LYH)
    for s in (1.0, -1.0):
        for (lx0, lx1, top) in ((0.0, ROOT_LX1, base), (ROOT_LX1, BACK_LX1, back),
                                (BACK_LX1, MID_LX1, mid), (MID_LX1, LX_FRONT - 8.0, front)):
            f.box("fascia_side", "blackmetal", (lx0 + lx1) / 2.0, s * (LYH - 4.0), top - 39.0, top - 5.0,
                  lx1 - lx0, 8.0)
    # Beams and piles under each tier.
    beams_and_piles(f, 0.0, ROOT_LX1, base, (120.0,))
    beams_and_piles(f, BACK_LX0, BACK_LX1, back, (620.0, 920.0))
    beams_and_piles(f, MID_LX0, MID_LX1, mid, (1450.0,))
    beams_and_piles(f, FRONT_LX0, LX_FRONT, front, (2100.0, 2380.0))
    # Glass rails: root sides, entry riser (outside the aisle), tier sides stepped, front edge.
    for s in (1.0, -1.0):
        glass_rail_along_x(f, 16.0, ROOT_LX1 - 12.0, s * (LYH - 12.0), base)
        glass_rail_along_x(f, ROOT_LX1 + 12.0, BACK_LX1 - 12.0, s * (LYH - 12.0), back)
        glass_rail_along_x(f, BACK_LX1 + 12.0, MID_LX1 - 12.0, s * (LYH - 12.0), mid)
        glass_rail_along_x(f, MID_LX1 + 12.0, LX_FRONT - 12.0, s * (LYH - 12.0), front)
        glass_rail_along_y(f, ROOT_LX1 + 12.0, (AISLE + 16.0) * s if s > 0 else (-(LYH - 16.0)),
                           (LYH - 16.0) if s > 0 else (-(AISLE + 16.0)), back)
    glass_rail_along_y(f, LX_FRONT - 12.0, -LYH + 16.0, LYH - 16.0, front)
    bump("tier decks")


# ------------------------------------------------------------------ furniture and small parts
def sofa(f, lx, ly, ztop, yaw=0.0, width=210.0):
    """A low lounge sofa facing local +x of its turn (cream seats, navy pillow), legs on ztop."""
    g = f.sub(lx, ly, yaw)
    g.box("sofa_base", "darkmetal", 0.0, 0.0, ztop + 14.0, ztop + 38.0, 84.0, width)   # legs stand clear of the deck
    g.box("sofa_back", "darkmetal", -37.0, 0.0, ztop + 38.0, ztop + 85.0, 14.0, width)
    for ey in (-1.0, 1.0):
        g.box("sofa_arm", "darkmetal", 0.0, ey * (width / 2.0 - 7.0), ztop + 38.0, ztop + 62.0, 84.0, 14.0)
        g.box("sofa_cushion", "cream", 2.0, ey * width * 0.25, ztop + 38.0, ztop + 52.0, 76.0, width * 0.46)
    g.box("sofa_pillow", "cream", -26.0, -width * 0.25, ztop + 42.0, ztop + 78.0, 12.0, 88.0, pitch=-10.0)
    g.box("sofa_pillow", "navy", -26.0, width * 0.25, ztop + 42.0, ztop + 78.0, 12.0, 88.0, pitch=-10.0)
    for sx in (-34.0, 34.0):
        for sy in (-width / 2.0 + 12.0, width / 2.0 - 12.0):
            g.box("sofa_leg", "black", sx, sy, ztop, ztop + 14.0, 6.0, 6.0)
    bump("sofas")


def armchair(f, lx, ly, ztop, yaw=0.0):
    """A lounge armchair facing local +x of its turn, standing on ztop."""
    g = f.sub(lx, ly, yaw)
    g.box("chair_seat", "cream", 0.0, 0.0, ztop + 42.0, ztop + 54.0, 52.0, 58.0)
    g.box("chair_frame", "darkmetal", 0.0, 0.0, ztop + 34.0, ztop + 42.0, 48.0, 54.0)
    g.box("chair_back", "darkmetal", -24.0, 0.0, ztop + 42.0, ztop + 92.0, 10.0, 58.0)
    g.box("chair_cushion", "cream", -17.0, 0.0, ztop + 48.0, ztop + 88.0, 6.0, 50.0)
    for sx in (-20.0, 20.0):
        for sy in (-23.0, 23.0):
            g.box("chair_leg", "black", sx, sy, ztop, ztop + 34.0, 5.0, 5.0)
    bump("armchairs")


def coffee_table(f, lx, ly, ztop):
    f.box("ctable_top", "baystone", lx, ly, ztop + 38.0, ztop + 44.0, 60.0, 110.0)
    for sx in (-22.0, 22.0):
        for sy in (-45.0, 45.0):
            f.box("ctable_leg", "blackmetal", lx + sx, ly + sy, ztop, ztop + 38.0, 5.0, 5.0)
    bump("coffee tables")


def side_table(f, lx, ly, ztop):
    f.cyl("stable_top", "baystone", lx, ly, ztop + 52.0, ztop + 58.0, 30.0)
    f.cyl("stable_ped", "blackmetal", lx, ly, ztop + 4.0, ztop + 54.0, 4.0)   # bedded into foot and top
    f.cyl("stable_foot", "blackmetal", lx, ly, ztop, ztop + 6.0, 19.0)
    bump("side tables")


def fire_table(f, lx, ly, ztop):
    """A low stone fire table: steel rim, glowing ember bed bedded under the rim, charred logs."""
    f.box("fire_base", "darkstone", lx, ly, ztop, ztop + 52.0, 95.0, 170.0)
    f.box("fire_rim_f", "steel", lx + 44.0, ly, ztop + 52.0, ztop + 60.0, 8.0, 176.0)
    f.box("fire_rim_b", "steel", lx - 44.0, ly, ztop + 52.0, ztop + 60.0, 8.0, 176.0)
    f.box("fire_rim_l", "steel", lx, ly + 84.0, ztop + 52.0, ztop + 60.0, 80.0, 8.0)
    f.box("fire_rim_r", "steel", lx, ly - 84.0, ztop + 52.0, ztop + 60.0, 80.0, 8.0)
    f.box("fire_embers", "bulb", lx, ly, ztop + 50.0, ztop + 56.0, 72.0, 148.0)
    for k in (-1.0, 0.0, 1.0):
        f.rod("fire_log", "darkstone", lx + k * 14.0, ly, ztop + 60.0, 120.0, 6.0, roll=90.0)
    f.rod("fire_log_x", "darkstone", lx, ly, ztop + 67.0, 64.0, 5.0, pitch=90.0)
    bump("fire tables")


def planter_shrub(f, lx, ly, ztop, big=False):
    """A stone planter with soil and an irregular multi-cluster shrub (never one smooth ball)."""
    r = 85.0 if big else 58.0
    f.cyl("pot", "planter", lx, ly, ztop, ztop + 55.0, r)
    f.cyl("soil", "soil", lx, ly, ztop + 50.0, ztop + 56.0, r - 8.0)
    f.ell("bush", "leaf", lx, ly, ztop + 102.0, r * 0.72, r * 0.72, 46.0)
    f.ell("bush", "leafb", lx + r * 0.42, ly - r * 0.3, ztop + 84.0, r * 0.46, r * 0.46, 32.0)
    f.ell("bush", "leaf", lx - r * 0.38, ly + r * 0.34, ztop + 88.0, r * 0.42, r * 0.42, 30.0)
    f.ell("bush", "leafb", lx + r * 0.1, ly - r * 0.44, ztop + 112.0, r * 0.34, r * 0.34, 26.0)
    bump("planters")


def planter_palm(f, lx, ly, ztop, s=0.65):
    f.cyl("pot", "planter", lx, ly, ztop, ztop + 62.0, 95.0)
    f.cyl("soil", "soil", lx, ly, ztop + 57.0, ztop + 63.0, 87.0)
    f.palm("palm", lx, ly, ztop + 58.0, s)   # trunk roots 5 cm into the soil
    bump("palm planters")


def rail_lamp(f, lx, ly, ztop):
    f.cyl("lamp_base", "darkmetal", lx, ly, ztop, ztop + 14.0, 17.0)
    f.cyl("lamp_post", "black", lx, ly, ztop + 12.0, ztop + 282.0, 6.0)   # bedded into base and globe
    f.ell("lamp_globe", "bulb", lx, ly, ztop + 296.0, 17.0, 17.0, 19.0)
    f.cyl("lamp_cap", "darkmetal", lx, ly, ztop + 312.0, ztop + 318.0, 23.0)
    bump("globe lamps")


def festoon(f, corners, ztop):
    """Dark poles at corners with sagging lit wires between consecutive pairs (a closed loop).
    Bulbs hang from steel sockets under the wire, never floating below it."""
    for (lx, ly) in corners:
        f.cyl("fest_pole", "blackmetal", lx, ly, ztop, ztop + 300.0, 4.5)
        f.box("fest_cap", "bulb", lx, ly, ztop + 298.0, ztop + 308.0, 10.0, 10.0)   # bedded into the pole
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
                ln = math.hypot(p[0] - prev[0], p[1] - prev[1], (p[2] - prev[2]))
                ang = math.degrees(math.atan2(p[1] - prev[1], p[0] - prev[0]))
                g = f.sub(mx, my, ang)
                g.box("fest_wire", "black", 0.0, 0.0, mz - 1.5, mz + 1.5, ln + 4.0, 2.0)
            if 0 < i < n and i % 2 == 0:
                f.cyl("fest_socket", "darkmetal", p[0], p[1], p[2] - 6.0, p[2] - 1.0, 1.8)
                f.box("fest_bulb", "bulb", p[0], p[1], p[2] - 13.0, p[2] - 5.0, 7.0, 7.0)
            prev = p
    bump("festoon loops")


def bar_stool(f, lx, ly, ztop):
    """A bar stool with a low back on the water side (the sitter faces the counter, -lx)."""
    f.cyl("stool_foot", "darkmetal", lx, ly, ztop, ztop + 8.0, 20.0)
    f.cyl("stool_post", "blackmetal", lx, ly, ztop + 6.0, ztop + 74.0, 3.5)   # bedded into foot and seat
    f.cyl("stool_seat", "cream", lx, ly, ztop + 72.0, ztop + 80.0, 21.0)
    f.box("stool_back", "darkmetal", lx + 20.0, ly, ztop + 80.0, ztop + 104.0, 6.0, 40.0)
    bump("bar stools")


# ------------------------------------------------------------------ terrace tiers
def build_bar_tier(f, base, name):
    """Back tier: the long bar under its pergola, back-bar with lit bottles, stools, planters."""
    top = base + BACK_RISE
    # Back bar against the entry riser: dark panel, three lit shelves with bottles, end posts.
    f.box("bb_back", "darkstone", 446.0, 0.0, top, top + 230.0, 12.0, 2100.0)
    for s in (1.0, -1.0):
        f.box("bb_post", "blackmetal", 446.0, s * 1050.0, top, top + 230.0, 20.0, 20.0)
    for si, sz in enumerate((top + 70.0, top + 120.0, top + 170.0)):
        f.box("bb_shelf", "baystone", 469.0, 0.0, sz, sz + 5.0, 37.0, 2000.0)   # back edge bedded 1 cm into the panel
        for j in range(18):
            by = -935.0 + j * 110.0 + ((j * 37 + si * 11) % 23) - 11.0
            bh = 24.0 + (j * 7 + si * 5) % 8
            mk = ("bottle", "warmglass", "bottle")[(j + si) % 3]
            f.cyl("bottle", mk, 470.0, by, sz + 4.0, sz + 4.0 + bh, 4.4)   # bedded 1 cm into the shelf top
    f.box("bb_glow", "glowwarm", 453.0, 0.0, top + 216.0, top + 222.0, 4.0, 2000.0)   # bedded 1 cm, stands 3 cm proud
    # Counter: dark-stone body, pale top overhanging both faces (bedded 2 cm into the body),
    # glow strip under the front lip, brass footrail on brackets on the customer side.
    f.box("bar_body", "darkstone", 665.0, 0.0, top, top + 104.0, 90.0, 2200.0)
    for j in range(23):     # pale stone battens on the dark front face, heads butt the glow strip
        f.box("bar_batten", "stone", 710.5, -990.0 + j * 90.0, top + 14.0, top + 92.0, 3.0, 44.0)
    f.box("bar_top", "baystone", 665.0, 0.0, top + 102.0, top + 114.0, 120.0, 2240.0)
    f.box("bar_glow", "glowwarm", 711.0, 0.0, top + 92.0, top + 100.0, 4.0, 2000.0)
    for j in range(18):
        f.cyl("counter_glass", "warmglass" if j % 2 else "glass", 665.0, -935.0 + j * 110.0,
              top + 114.0, top + 126.0, 4.0)
    for ly in (-800.0, 0.0, 800.0):
        f.box("rail_bracket", "steel", 727.0, ly, top + 25.0, top + 31.0, 35.0, 6.0)
    f.rod("footrail", "brass", 745.0, 0.0, top + 28.0, 2100.0, 3.5, roll=90.0)
    for j in range(7):
        bar_stool(f, 795.0, -900.0 + j * 300.0, top)
    # Pergola over the bar: four posts clear of the counter and back bar, beams, slats, glow.
    for px in (500.0, 760.0):
        for py in (-1080.0, 1080.0):
            f.cyl("pg_post", "blackmetal", px, py, top, top + 300.0, 7.0)
    for px in (500.0, 760.0):
        f.box("pg_beam", "blackmetal", px, 0.0, top + 300.0, top + 316.0, 12.0, 2172.0)
    for py in (-1080.0, 1080.0):
        f.box("pg_beam_side", "blackmetal", 630.0, py, top + 300.0, top + 316.0, 248.0, 12.0)
    x = 512.0
    while x <= 752.0:
        f.box("pg_slat", "darkmetal", x, 0.0, top + 316.0, top + 324.0, 9.0, 2184.0)
        x += 42.0
    f.box("pg_glow", "glowwarm", 760.0, 0.0, top + 292.0, top + 300.0, 6.0, 2000.0)
    # Name sign hanging under the front beam over the counter, lettering off its water face.
    f.box("bar_sign", "black", 763.0, 0.0, top + 232.0, top + 292.0, 6.0, 900.0)
    for ly in (-300.0, 300.0):
        f.box("bar_sign_rod", "blackmetal", 760.0, ly, top + 290.0, top + 302.0, 4.0, 4.0)
    size = min(38.0, 800.0 / max(1.0, 0.62 * len(name)))
    f.text("bar_name", name, 771.0, 0.0, top + 262.0, size, (255, 224, 170))
    planter_shrub(f, 950.0, -1300.0, top, big=True)
    planter_shrub(f, 950.0, 1300.0, top, big=True)
    f.light("bar_light", 650.0, 0.0, top + 260.0, 900.0, 2400.0, (255, 205, 150))
    bump("long bars")


def build_mid_tier(f, base):
    """Middle tier: two fire-table lounges facing each other across the aisle, planters."""
    top = base + BACK_RISE - TIER_DROP
    for ly_c in (-780.0, 780.0):
        fire_table(f, 1458.0, ly_c, top)
        sofa(f, 1200.0, ly_c, top, yaw=0.0)                 # faces the fire and the water
        armchair(f, 1718.0, ly_c - 62.0, top, yaw=180.0)    # faces back across the fire
        armchair(f, 1718.0, ly_c + 62.0, top, yaw=180.0)
    side_table(f, 1458.0, 0.0, top)
    planter_palm(f, 1250.0, -1300.0, top)
    planter_palm(f, 1250.0, 1300.0, top)
    planter_shrub(f, 1650.0, -1300.0, top)
    planter_shrub(f, 1650.0, 1300.0, top)
    f.light("lounge_light", 1458.0, 0.0, top + 220.0, 600.0, 2000.0, (255, 195, 130))
    bump("mid lounges")


def build_front_tier(f, base):
    """Front tier: three sofas facing the water, coffee and fire tables, lamps, festoon."""
    top = base + BACK_RISE - 2 * TIER_DROP
    for ly in (-950.0, 0.0, 950.0):
        sofa(f, 2050.0, ly, top, yaw=0.0)
        coffee_table(f, 2250.0, ly, top)
    for ly in (-475.0, 475.0):
        fire_table(f, 2250.0, ly, top)
    planter_palm(f, 2000.0, -1300.0, top)
    planter_palm(f, 2000.0, 1300.0, top)
    planter_shrub(f, 2350.0, -1300.0, top)
    planter_shrub(f, 2350.0, 1300.0, top)
    rail_lamp(f, 2400.0, -1000.0, top)
    rail_lamp(f, 2400.0, 1000.0, top)
    festoon(f, [(1900.0, -1400.0), (1900.0, 1400.0), (2420.0, 1400.0), (2420.0, -1400.0)], top)
    f.light("front_light", 2200.0, 0.0, top + 200.0, 550.0, 1800.0, (255, 195, 135))
    bump("front lounges")


def build_entry_sign(f, base, name):
    """Lit entrance sign at the root landing: posts outside the lettering, name on both faces,
    lettering just off each panel face (arrivals read the shore face, the bay reads the other)."""
    for s in (1.0, -1.0):
        f.cyl("sign_base", "darkmetal", 60.0, s * 205.0, base, base + 12.0, 20.0)
        f.cyl("sign_post", "white", 60.0, s * 205.0, base + 10.0, base + 390.0, 9.0)   # bedded into the base
    f.box("sign_panel", "black", 60.0, 0.0, base + 295.0, base + 390.0, 8.0, 450.0)
    f.box("sign_trim", "white", 60.0, 0.0, base + 388.0, base + 396.0, 12.0, 450.0)
    size = min(32.0, 340.0 / max(1.0, 0.62 * len(name)))
    f.text("entry_name", name, 52.0, 0.0, base + 342.0, size, (255, 224, 170), yaw=180.0)
    f.text("entry_name", name, 68.0, 0.0, base + 342.0, size, (255, 224, 170))
    bump("entry signs")


def build_terrace(b, plan, name):
    """Queue one whole terrace for a passed plan. Nothing is spawned until Batch.flush()."""
    f = Frame(b, plan["x"], plan["y"], plan["yaw"])
    base = plan["base"]
    build_shell(f, base)
    build_entry_sign(f, base, name)
    planter_shrub(f, 120.0, -1300.0, base)   # greeting planting flanking the root landing
    planter_shrub(f, 120.0, 1300.0, base)
    build_bar_tier(f, base, name)
    build_mid_tier(f, base)
    build_front_tier(f, base)


# ------------------------------------------------------------------ run
def main():
    load_materials()
    # The whole reach sits inside city_clear's bay-water plan rectangle, so allow_water=True
    # (the par_art_deco_lounges / par_boardwalk precedent). Open water under every deck sample
    # is still verified by the water-band traces in evaluate(); real obstacles still block.
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    WORLD[0] = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    WATER_IGNORE.extend(a for a in ea.get_all_level_actors() if "water" in a.get_actor_label().lower())
    log(f"water actors ignored for seabed traces: {len(WATER_IGNORE)}")

    removed = 0
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
            removed += 1
    log(f"removed {removed} actors with prefix {P}")

    b = Batch()
    built = 0
    built_rects = []
    for cand in CANDIDATES:
        if built >= MAXB:
            break
        plan = evaluate(clear, cand)
        if plan is None:
            continue
        if any(rects_overlap(grown(plan["full"], BUILT_GAP), r) for r in built_rects):
            log(f"skip {cand[3]}: footprint within {BUILT_GAP:.0f} cm of a terrace already built this run")
            continue
        tag = f"b{built:02d}_"
        name = NAMES[built % len(NAMES)]
        full, inset, root = plan["full"], plan["inset"], plan["root"]
        z0, z1 = plan["base"] - 1400.0, plan["base"] + 1000.0
        if not clear.is_clear(root[0], root[1], root[2], root[3], z0, z1, 0.0,
                              what=f"{tag} {name} root ({cand[3]})"):
            continue
        if not clear.is_clear(inset[0], inset[1], inset[2], inset[3], z0, z1, 50.0,
                              what=f"{tag} {name} deck ({cand[3]})"):
            continue
        local = Batch()
        snap = dict(COUNT)
        try:
            build_terrace(local, plan, name)
        except Exception as e:  # noqa: BLE001 -- a failed terrace is skipped whole, never half-built
            COUNT.clear()
            COUNT.update(snap)
            log(f"skip {tag} {name} ({cand[3]}): build failed, terrace dropped whole ({e})")
            continue
        b.merge(local)
        clear.claim(full[0], full[1], full[2], full[3], z0, z1)
        built_rects.append(full)
        built += 1
        bump("terraces")
        log(f"built {name} at ({plan['x']:.0f}, {plan['y']:.0f}) facing {plan['yaw']:.0f} deg "
            f"({cand[3]}; landing top {plan['base']:.1f}, front tier {plan['base'] + BACK_RISE - 2 * TIER_DROP:.0f}, "
            f"{plan['base'] + BACK_RISE - 2 * TIER_DROP - WATER_Z:.0f} cm over the water)")

    b.flush()
    log(f"done: {built} cocktail terraces built, {COUNT}")
    if not built:
        log("WARNING: no terrace site passed every check this run; nothing was built")


try:
    main()
except Exception:
    log("ERROR")
    log(traceback.format_exc())
with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w") as fh:
    fh.write("\n".join(LOG) + "\n")
print("PAR_COCKTAIL_TERRACES_BAY DONE")
