"""par_art_deco_lounges: Miami art deco lounge pavilions on the bay front (job 411).

SWARM.md job table row 411, word for word:
"| 411 | `par_art_deco_lounges` | Miami art deco lounge pavilions on the bay front: pastel curved walls, neon trim (invented names), terraces with loungers and a bar | `padx_` | `City/Paradise/ArtDecoLounges` |  | open |"

SWARM.md, "### Island evenings (406-415, Dec 13): add-only", word for word (the part that
governs this job): "Still Ryan's utopia rule, in new places only. Additions only, your own
prefix and folder, `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`,
and where that finds nothing usable, skip the spot and log it. Invented names, no people, no
real brands, no browns on furniture. Never build on Ryan's tower or inside another job's
footprint; skip and log instead. 406, 407, 408, 411 and 415 stay off the River Walk keep-out
(`rw_keepout.py`), shipping lanes, the port piers and the marina berths, and never cut a beach
built by 318-323 or a pier from 392. ... Every RULES.md pass holds (bug pass, cleanup pass,
photoreal bar, cross-check by another AI family)."

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia. Tons of
places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!). Dubai + Vegas
+ Miami + bougie Chicago + Rodeo Drive + Hawaii paradise ... all loaded with places to hang out
and enjoy the ambiance of that place while talking to others. This is a virtual world!"

What it builds (label prefix padx_, folder City/Paradise/ArtDecoLounges; engine shapes and
existing materials plus four flat pastel materials made in this job's folder at run time, no
new assets): up to 4 Miami art deco lounge pavilions on pile decks just off the bayfront
boardwalk (tower_city_bay.py / out_promenade.py) over open bay water: two or three off the
west deck (facing east) and one or two off the south deck (facing north). Each pavilion is a
plank deck on steel piles (piles down to the traced seabed) with a half-round pastel back wall
(12 straight segments with closed joints, porthole windows, streamline bands, neon crown trim,
deco crown fins), a round-canopy bar with stools and a lit back-bar, four loungers with a side
table and two umbrellas, corner planters with palms and shrubs, festoon lights, a lit
invented-name sign and warm shadowless night lights.

Photoreal pass (job 507, pass_par_art_deco_lounges): edits this script in place, same prefix
padx_, same folder City/Paradise/ArtDecoLounges. The author was Muse Spark (Meta family); this
pass is by Qwen4 (a different family), per the SWARM row. Spots, candidates and every placement
stay where the 411 author put them, except the one plainly-wrong find below (the wall across
the step-on). The Content kit has no lounger, umbrella or bar mesh to reuse (the same situation
pass_night_marina found for its props), so those stay turned assemblies of the engine shapes at
real proportions; the one kit mesh that fits, the lathe-turned SM_Lifex_RoundPlanter, replaces
the engine-cylinder pots. What changed:
  1. P1 (bug): the curved back wall ran straight across the step-on root (the arc's crown sits
     at local lx 0; the root rect is lx 0..80, ly +-160), so every pavilion was sealed and no
     guest could ever walk in. The two crown segments are now skipped, leaving a ~186 cm door
     opening: dark jambs frame it, a pastel header closes over it, a neon lintel runs under the
     header and a neon crown piece keeps the trim line unbroken over the door. The 180 deg deco
     fin stays (it reads as the crest over the door, now bedded 2 cm into the header). The
     invented-name sign moved from the wall's water face (where the door now is) to the
     header's shore face, so it greets arrivals off the promenade instead of hanging over water.
  2. P2: planters are the real lathe-turned SM_Lifex_RoundPlanter mesh (r 61, top z 50 at scale
     1, the street_life kit mesh used by city_shops/par_fountain_show/amen_music_r) scaled to
     r 95 (palm planters) and r 85/58 (shrub planters) in M_Lifex_PlanterStone, with the soil
     showing below the rim and the palm/shrub rooted through it; the engine-cylinder pot stays
     as the logged fallback if the mesh is ever missing.
  3. P2: lit portholes: a warm emissive disc inside every porthole behind the glass disc.
  4. P2: the bar counter gets a fluted deco front (8 steel reeds); its glow strip moved from
     mid-front (where it crossed nothing and lit nothing) to under the top lip; the back-bar
     shelves and glow strip are bedded into the back panel (they used to float 3-21 cm off it)
     and the bottles bedded 1 cm into the shelves; the foot rail hangs on two steel arms out of
     the counter (it floated).
  5. P2: loungers get a rolled bolster pillow at the head, peach/aqua to match each side's
     umbrella. Festoon bulbs now hang from steel sockets under the wire (they floated 2.5 cm
     below it) and the pole caps are bedded 2 cm into the poles.
  6. P2: exact-coplanar butts bedded 1-5 cm instead of touching face to face (canopy hub into
     the canopy, stool post into foot and seat, table pedestal into foot and top, counter into
     the top, rail lamp post into base and globe, festoon cap into pole); every wall segment
     now stands on a dark base plinth proud of the wall, so the pastel meets the deck on a
     shadow line.

Where (found at run time, nothing guessed in advance): deck rectangles starting at the
coping's water face (west: x 6500..7900; south: y -9000..-7600), 22 m along the shore, with a
step-on root butted edge-on at the coping. Every candidate must pass, in order: River Walk
keep-out at centre and all footprint corners (rw_keepout.py), the north-east ship-channel
wedge test, hard exclusion rects (the two old bay piers, the port island water and mainland
ferry pier, the marina berths, the three day-club islands and four party barges, the 392 pier
search ground), flat traced deck paving at dense root samples on the promenade (the deck band,
so a lamp base, planter, sand or other build refuses the site), open water under every deck
sample (the water band, so a beach tray, island, barge or another deck refuses it), and
city_clear.Clearance (allow_water=True, the hang_beach_club / boardwalk precedent: the whole
reach sits inside the coarse bay-water plan rectangle) before anything is queued, claimed
afterwards. Built centres keep 60 m apart. Anything failing is skipped and logged. The 392
pier starts at the same deck edge and searches the same shore, so whichever script runs second
refuses the first one's boxes; the log names every refusal. The step-on crosses the coping
and the existing bay rail without touching either (edge-on root, margin 0); the PC opens the
rail gate the way it does for the 392 pier.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with padx_, and
  nothing else. It never moves, hides, re-materials or deletes anything it did not make. Its
  "Removes" is nothing; it hides nothing. Materials are all loaded (or made in its own
  folder) and checked before anything is destroyed.
- Every footprint is checked with city_clear.Clearance.is_clear before anything is placed for
  that site and claimed afterwards. Pile bottoms come from traces that ignore the water
  surface actors (the boardwalk recipe), never a guessed depth. Repeated parts share one
  InstancedStaticMeshComponent actor across all pavilions (one queue per part and material).
- Units are centimetres, z is up. No people, no real brands, invented names only, no browns.
  Point lights cast no shadows.

Run in the live editor (PC session only):
    py "Scripts/par_art_deco_lounges.py"
Log: par_art_deco_lounges.txt next to this script.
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

P = "padx_"
FOLDER = "City/Paradise/ArtDecoLounges"
GAME = "/Game/City/Paradise/ArtDecoLounges"

# Existing materials only. Every path below was checked under unreal/Content on this branch.
# A key with no loadable path stops the run before anything is destroyed (RULES checklist 8).
MATS = {
    "white": ["/Game/City/Plazas/M_PLZ_White"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete"],
    "stone": ["/Game/City/Plazas/M_PLZ_Stone"],
    "darkmetal": ["/Game/City/Furniture/M_Furn_DarkMetal"],
    "steel": ["/Game/City/StreetLife/M_Lifex_BrushedSteel"],
    "black": ["/Game/Materials/Exterior/M_Ext_Black"],
    "baystone": ["/Game/Bay/MI_Bay_StoneWhite"],
    "glass": ["/Game/Bay/MI_Bay_GlassTeal"],
    "cream": ["/Game/City/StreetLife/M_Lifex_UmbCream"],
    "planter": ["/Game/City/StreetLife/M_Lifex_PlanterStone"],
    "soil": ["/Game/City/StreetLife/M_Lifex_Soil"],
    "leaf": ["/Game/City/StreetLife/M_Lifex_Leaf"],
    "leafb": ["/Game/City/StreetLife/M_Lifex_LeafA"],
    "bulb": ["/Game/City/StreetLife/M_Lifex_BulbWarm"],
    "glowwarm": ["/Game/City/Signage/M_SGN_GlowWarm"],
    "neonpink": ["/Game/City/Storefronts/M_SF_NeonPink"],
    "neoncyan": ["/Game/City/Storefronts/M_SF_NeonCyan"],
}

PALM = "/Game/Exterior/Props/SM_ext_palm"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"
# The lathe-turned street-life kit planter (foot z 0, top z 50, r 61 at scale 1; the same mesh
# city_shops, par_fountain_show and amen_music_r use). Optional: the cylinder pot is the fallback.
ROUND_PLANTER = "/Game/City/StreetLife/SM_Lifex_RoundPlanter"
RP = [False]   # whether ROUND_PLANTER loaded at run time

M = {}
LOG = []
COUNT = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

NAMES = ["CORAL COURT", "PALMIRA LOUNGE", "MIRAMAR DECO", "AZURE REEF"]

DECK_LO, DECK_HI = -3701.0, -3696.0   # traced boardwalk paving top (beach_bayfront / out_promenade)
WATER_LO, WATER_HI = -3765.0, -3735.0  # open bay water surface (piles go through it to the seabed)
MAXB = 4
MIN_SPACING = 6000.0                   # cm between built pavilion centres

# Local frame: lx from the shore (0) toward the water (1400), ly along the shore (half 1100).
LX1 = 1400.0
LYH = 1100.0
ROOT_D = 80.0                          # root rect depth off the coping face (checked edge-on, margin 0)
INSET = 60.0                           # near-miss rect inset (checked with the usual 50 cm margin)

# Hard exclusion rects (x0, x1, y0, y1): the two old bay piers, the port island water and
# mainland ferry pier (district_plan.PORT_SEARCH / PORT_FERRY_MAINLAND), the marina berths,
# the three day-club islands and four party barges (par_boardwalk.py rects).
EXCL_RECTS = [
    ("bay pier 1 deck", 6300.0, 10900.0, 1200.0, 2200.0),
    ("bay pier 2 deck", 6300.0, 10200.0, -4800.0, -3800.0),
    ("port search water", 11700.0, 22300.0, 13700.0, 30300.0),
    ("port mainland ferry pier", 6000.0, 10000.0, 1000.0, 3000.0),
    ("marina berths", 6200.0, 17700.0, 5400.0, 12100.0),
    ("SOLSTICE CAY island", 11950.0, 18050.0, -7800.0, -3200.0),
    ("PALMIRA CAY island", 16950.0, 23050.0, -3800.0, 800.0),
    ("CORALINE CAY island", 18450.0, 24550.0, 1200.0, 5800.0),
    ("NEON TIDE barge", 19900.0, 24100.0, 1300.0, 3700.0),
    ("VELVET CURRENT barge", 18400.0, 22600.0, -4700.0, -2300.0),
    ("GOLDEN WAKE barge", 19900.0, 24100.0, -8700.0, -6300.0),
    ("HARBOUR LIGHT barge", 18400.0, 22600.0, 4300.0, 6700.0),
]

# Candidates: (shore x or y fixed at the coping face, tries along the shore, yaw facing water).
WEST_X = 6500.0                        # coping's east face on the west deck
WEST_CYS = (-7500.0, -6000.0, -3000.0, -1500.0, -500.0)
SOUTH_Y = -9000.0                      # coping's north face on the south deck
SOUTH_CXS = (10500.0, 10700.0)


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
    for path in (PALM, SHRUB, TEXT_MAT):
        if not eal.does_asset_exist(path):
            raise RuntimeError(f"required asset missing: {path}")
    RP[0] = eal.does_asset_exist(ROUND_PLANTER)
    log(f"materials: {len(M)} existing assets loaded, none created yet; palm, shrub and text present; "
        f"round planter mesh {'present' if RP[0] else 'MISSING - cylinder pots instead'}")


def _node(mat, cls):
    return mel.create_material_expression(mat, cls, -400, -200)


def _const3(mat, rgb):
    e = _node(mat, unreal.MaterialExpressionConstant3Vector)
    e.set_editor_property("constant", unreal.LinearColor(float(rgb[0]), float(rgb[1]), float(rgb[2]), 1.0))
    return e


def _const(mat, value):
    e = _node(mat, unreal.MaterialExpressionConstant)
    e.set_editor_property("r", float(value))
    return e


def make_mat(name, rgb, rough=0.65, metal=0.0, emit=0.0):
    """A flat pastel material in this job's folder, loaded if a previous run made it."""
    path = f"{GAME}/{name}"
    m = unreal.load_asset(path) if eal.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, GAME, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as ex:  # noqa: BLE001
        log(f"material {name}: used_with_instanced_static_meshes not set ({ex})")
    mel.connect_material_property(_const3(m, rgb), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(_const(m, rough), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(_const(m, metal), "", MP.MP_METALLIC)
    if emit:
        mel.connect_material_property(_const3(m, (rgb[0] * emit, rgb[1] * emit, rgb[2] * emit)), "",
                                      MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def build_materials():
    M["pink"] = make_mat("M_Padx_Pink", (0.93, 0.62, 0.68))
    M["mint"] = make_mat("M_Padx_Mint", (0.62, 0.85, 0.76))
    M["peach"] = make_mat("M_Padx_Peach", (0.96, 0.78, 0.62))
    M["aqua"] = make_mat("M_Padx_Aqua", (0.55, 0.82, 0.83))
    log(f"pastels made in {GAME}: pink, mint, peach, aqua (+ {len(M) - 4} reused)")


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
    a.set_actor_label(P + label)   # first: a failure below still leaves a padx_ actor to clean up next run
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


NO_SHADOW = ("bulb", "glowwarm", "neonpink", "neoncyan")


class Batch:
    """Queues instances by (part label, mesh, material key). flush() makes one ISM actor per queue,
    shared across all pavilions, so repeated parts stay on one actor."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is not None and mk not in M:
            raise KeyError(f"material key {mk!r} is not loaded")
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

    def cone(self, label, mk, x, y, z, r, h, yaw=0.0):
        if r < 0.5 or h < 0.5:
            return
        self._put(label, CONE, mk, xform(x, y, z, yaw, 0.0, 0.0, 2.0 * r / 100.0, 2.0 * r / 100.0, h / 100.0))

    def mesh(self, label, mesh_path, x, y, z, yaw=0.0, s=1.0, mk=None):
        self._put(label, mesh_path, mk, xform(x, y, z, yaw, 0.0, 0.0, s, s, s))
        bump("props")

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
    """A local offset (lx from the shore toward the water, ly along the shore) at (ox, oy), in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx from the shore toward the water, ly along the shore, z absolute."""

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

    def cone(self, label, mk, lx, ly, zc, r, h):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, zc, r, h, self.yaw)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, zc, intensity, radius, rgb)

    def palm(self, label, lx, ly, z, s=0.75):
        x, y = self.world(lx, ly)
        self.b.mesh(label, PALM, x, y, z, self.yaw, s)
        bump("palms")

    def shrub(self, label, lx, ly, z, s=1.0):
        x, y = self.world(lx, ly)
        self.b.mesh(label, SHRUB, x, y, z, self.yaw, s)
        bump("shrubs")

    def sub(self, lx, ly, yaw=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.yaw + yaw)


# ------------------------------------------------------------------ site search
WORLD = [None]
WATER_IGNORE = []


def _trace_floor(x, y):
    """Seabed height with the water surface actors ignored (the par_boardwalk.py recipe)."""
    r = unreal.SystemLibrary.line_trace_single(
        WORLD[0], unreal.Vector(x, y, -3760.0), unreal.Vector(x, y, -20000.0),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, WATER_IGNORE,
        unreal.DrawDebugTrace.NONE, True)
    h = CC.hit_of(r)
    if h is None:
        return None
    t = h.to_tuple()
    if not t[0]:
        return None
    return t[5].z


SEABED_CACHE = {}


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


def rects_overlap(a, b):
    return a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]


def in_channel_wedge(x, y):
    """True inside the north-east ship-channel wedge (city_ocean.py heading 40 deg)."""
    if math.hypot(x, y) < 36000.0:
        return False
    return abs((math.degrees(math.atan2(y, x)) - 40.0 + 180.0) % 360.0 - 180.0) <= 32.0


def candidates():
    """(shore x or y at the coping face, along-shore centre, yaw facing the water, label)."""
    out = []
    for cy in WEST_CYS:
        out.append((WEST_X, cy, 0.0, f"west shore y{cy:.0f}"))
    for cx in SOUTH_CXS:
        out.append((cx, SOUTH_Y, 90.0, f"south shore x{cx:.0f}"))
    return out


def footprint_rects(x, y, yaw):
    """Full, inset and root rects in world coords."""
    c = math.cos(math.radians(yaw))
    s = math.sin(math.radians(yaw))

    def w(lx, ly):
        return (x + c * lx - s * ly, y + s * lx + c * ly)

    pts = [w(lx, ly) for lx in (0.0, LX1) for ly in (-LYH, LYH)]
    full = (min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts))
    pts = [w(lx, ly) for lx in (ROOT_D, LX1 - INSET) for ly in (-LYH + INSET, LYH - INSET)]
    inset = (min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts))
    pts = [w(lx, ly) for lx in (0.0, ROOT_D) for ly in (-160.0, 160.0)]
    root = (min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts))
    return full, inset, root


def evaluate(clear, cand):
    """Full site test for one candidate. Returns a plan dict, or None (the skip reason is logged)."""
    x, y, yaw, label = cand
    full, inset, root = footprint_rects(x, y, yaw)
    corners = [rel(x, y, yaw, lx, ly) for lx in (0.0, LX1) for ly in (-LYH, LYH)]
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
    # Root: flat traced deck paving just inland of the coping (the deck band, never a guessed
    # height). A dense row of samples: a lamp base, planter pot or beach tray top anywhere in
    # the step-on landing refuses the site. The coping and rail are crossed without touching
    # them (edge-on root rect below, margin 0); the PC opens the rail gate as it does for 392.
    if yaw == 0.0:
        roots = [(6380.0, y + off) for off in range(-150, 151, 30)]
        roots += [(6410.0, y + off) for off in (-120, 0, 120)]
    else:
        roots = [(x + off, -9120.0) for off in range(-150, 151, 30)]
        roots += [(x + off, -9150.0) for off in (-120, 0, 120)]
    deck_zs = []
    for (sx, sy) in roots:
        z = clear.ground(sx, sy, -3400.0)   # trace from just above the deck, never from the sky
        if z is None or not (DECK_LO <= z <= DECK_HI):
            log(f"skip {label}: root ground {z} at ({sx:.0f}, {sy:.0f}) is not flat deck paving")
            return None
        deck_zs.append(z)
    if max(deck_zs) - min(deck_zs) > 4.0:
        log(f"skip {label}: root deck varies {max(deck_zs) - min(deck_zs):.1f} cm, not flat")
        return None
    # Water: open bay surface under every deck sample (the water band, so a beach tray, an
    # island, a barge or another deck refuses the site).
    for lx in (200.0, 600.0, 1000.0, 1300.0):
        for ly in (-1000.0, -500.0, 0.0, 500.0, 1000.0):
            sx, sy = rel(x, y, yaw, lx, ly)
            z = clear.ground(sx, sy, -3400.0)
            if z is None or not (WATER_LO <= z <= WATER_HI):
                log(f"skip {label}: water sample {z} at ({sx:.0f}, {sy:.0f}) is not open water")
                return None
    return {"x": x, "y": y, "yaw": yaw, "label": label, "deck": max(deck_zs),
            "full": full, "inset": inset, "root": root}


# ------------------------------------------------------------------ builders
def build_deck(f, t):
    """Plank deck on a dark substrate with fascia, beams and steel piles to the traced seabed."""
    f.box("substrate", "concrete", LX1 / 2.0, 0.0, t - 34.0, t - 9.0, LX1, 2 * LYH - 16.0)
    n = max(1, int(round(2 * LYH / 30.0)))
    step = 2 * LYH / n
    segs = []
    lx = 0.0
    while lx < LX1 - 1.0:
        segs.append((lx, min(LX1, lx + 700.0)))
        lx += 700.0
    for (sx0, sx1) in segs:
        for i in range(n):
            y0 = -LYH + i * step + 1.0
            key = "plank_b" if i % 5 == 3 else "plank_a"
            f.box(key, "white" if key == "plank_a" else "cream",
                  (sx0 + sx1) / 2.0, y0 + (step - 2.0) / 2.0, t - 9.0, t, sx1 - sx0 - 2.0, step - 2.0)
            bump("planks")
    f.box("fascia_e", "darkmetal", LX1 - 4.0, 0.0, t - 34.0, t - 9.0, 8.0, 2 * LYH)
    for s in (1.0, -1.0):
        f.box("fascia_s", "darkmetal", LX1 / 2.0, s * (LYH - 4.0), t - 34.0, t - 9.0, LX1, 8.0)
    for lx in (150.0, 500.0, 850.0, 1200.0):
        f.box("beam", "darkmetal", lx, 0.0, t - 115.0, t - 34.0, 50.0, 2 * LYH - 100.0)
        for ly in (-950.0, 0.0, 950.0):
            wx, wy = f.world(lx, ly)
            zb = seabed_at(wx, wy)
            f.b.cyl("pile", "steel", wx, wy, (zb - 60.0 + t - 34.0) / 2.0, t - 34.0 - (zb - 60.0), 24.0)
            bump("piles")


def glass_rail(f, lx0, lx1, ly0, ly1, ztop, step=200.0):
    """Posts, a steel shoe and a glass panel along a straight run (axis-aligned in frame)."""
    if lx0 == lx1:
        n = max(1, int(round((ly1 - ly0) / step)))
        for i in range(n + 1):
            ly = ly0 + (ly1 - ly0) * i / n
            f.box("rail_post", "steel", lx0, ly, ztop, ztop + 108.0, 8.0, 8.0)
        f.box("rail_shoe", "steel", lx0, (ly0 + ly1) / 2.0, ztop, ztop + 12.0, 10.0, abs(ly1 - ly0))
        f.box("rail_glass", "glass", lx0, (ly0 + ly1) / 2.0, ztop + 12.0, ztop + 105.0, 4.0, abs(ly1 - ly0))
    else:
        n = max(1, int(round((lx1 - lx0) / step)))
        for i in range(n + 1):
            lx = lx0 + (lx1 - lx0) * i / n
            f.box("rail_post", "steel", lx, ly0, ztop, ztop + 108.0, 8.0, 8.0)
        f.box("rail_shoe", "steel", (lx0 + lx1) / 2.0, ly0, ztop, ztop + 12.0, abs(lx1 - lx0), 10.0)
        f.box("rail_glass", "glass", (lx0 + lx1) / 2.0, ly0, ztop + 12.0, ztop + 105.0, abs(lx1 - lx0), 4.0)


def build_rails(f, t):
    """Glass rails round the water edges; the shore edge stays open as the step-on."""
    glass_rail(f, LX1 - 12.0, LX1 - 12.0, -LYH + 16.0, LYH - 16.0, t)
    for s in (1.0, -1.0):
        glass_rail(f, 0.0, LX1 - 12.0, s * (LYH - 12.0), s * (LYH - 12.0), t)


def rail_lamp(f, lx, ly, t):
    f.cyl("lamp_base", "darkmetal", lx, ly, t, t + 14.0, 17.0)
    f.cyl("lamp_post", "black", lx, ly, t + 12.0, t + 282.0, 6.0)   # bedded 2 cm into base and globe
    f.ell("lamp_globe", "bulb", lx, ly, t + 296.0, 17.0, 17.0, 19.0)
    f.cyl("lamp_cap", "darkmetal", lx, ly, t + 312.0, t + 318.0, 23.0)
    bump("lamps")


# Curved back wall: a half-round arc (concave stage facing the water), 12 straight segments
# with closed joints, centre at local (600, 0), radius 600, spanning 125..235 degrees.
ARC_CX, ARC_R = 600.0, 600.0
ARC_A0, ARC_A1, ARC_N = 125.0, 235.0, 12


def arc_segments():
    """(lx, ly, yaw) per wall segment: centre, half-chord length, tangent yaw."""
    segs = []
    step = (ARC_A1 - ARC_A0) / ARC_N
    for k in range(ARC_N):
        a = math.radians(ARC_A0 + (k + 0.5) * step)
        lx, ly = ARC_CX + ARC_R * math.cos(a), ARC_R * math.sin(a)
        half = ARC_R * math.sin(math.radians(step) / 2.0) + 3.0   # +3 cm so neighbours butt closed
        segs.append((lx, ly, math.degrees(a) + 90.0, half))
    return segs


# The two crown wall segments (centres at ly +-49) are skipped for the door; the kept neighbours'
# butt ends land at ly +-93, so the opening is ~186 cm wide and the step-on (ly +-160) reaches it.
DOOR_SKIP_LY = 100.0


def build_wall(f, tag, t, pastel, neon, name):
    """Pastel half-round wall with portholes, streamline bands, neon crown trim, a door at the
    crown (the step-on lands there) and the name sign over the door on the shore face."""
    for (lx, ly, yaw, half) in arc_segments():
        if abs(ly) < DOOR_SKIP_LY:
            continue
        g = f.sub(lx, ly, yaw)
        g.box("wall_base", "darkmetal", 0.0, 0.0, t, t + 14.0, half * 2.0 + 2.0, 34.0)
        g.box("wall", pastel, 0.0, 0.0, t + 12.0, t + 330.0, half * 2.0, 30.0)
        g.box("band_lo", "cream", 0.0, 16.0, t + 90.0, t + 102.0, half * 2.0, 3.0)
        g.box("band_hi", "cream", 0.0, 16.0, t + 250.0, t + 262.0, half * 2.0, 3.0)
        # Porthole: dark rim ring through the wall (axis along local y, the wall normal) with
        # the glass disc proud of the rim on both faces so the glazing reads, and a warm emissive
        # disc inside it so the port reads lit from the terrace at night.
        g.rod("port_ring", "darkmetal", 0.0, 0.0, t + 175.0, 36.0, 52.0, roll=90.0)
        g.rod("port_glass", "glass", 0.0, 0.0, t + 175.0, 40.0, 44.0, roll=90.0)
        g.rod("port_glow", "bulb", 0.0, 0.0, t + 175.0, 32.0, 30.0, roll=90.0)
        g.box("neon", neon, 0.0, 0.0, t + 326.0, t + 334.0, half * 2.0, 34.0)
        g.box("glow", neon, 0.0, 16.5, t + 222.0, t + 228.0, half * 2.0, 3.0)
    # Door at the crown, where the step-on root lands: dark jambs framing the opening, a pastel
    # header over it, a neon lintel under the header and a neon crown piece keeping the trim line
    # unbroken. Jambs and header stand proud of the wall faces (36-44 cm deep vs the wall's 30),
    # so no face is coplanar with a neighbour's; every joint is bedded 1-2 cm, never exact.
    for s in (1.0, -1.0):
        f.box("door_jamb", "darkmetal", 2.0, s * 100.0, t, t + 242.0, 36.0, 26.0)
    f.box("door_header", pastel, 2.0, 0.0, t + 240.0, t + 328.0, 40.0, 230.0)
    f.box("door_lintel", neon, 2.0, 0.0, t + 231.0, t + 238.0, 44.0, 236.0)
    f.box("door_crown", neon, 2.0, 0.0, t + 326.0, t + 334.0, 36.0, 192.0)
    # Deco crown fins sit on the wall top / header top (never floating: their bases overlap).
    for a_deg in (150.0, 180.0, 210.0):
        a = math.radians(a_deg)
        lx, ly = ARC_CX + ARC_R * math.cos(a), ARC_R * math.sin(a)
        f.box("fin", pastel, lx, ly, t + 326.0, t + 430.0, 90.0, 26.0, yaw=a_deg + 90.0)
        f.box("fin_neon", neon, lx, ly, t + 428.0, t + 438.0, 94.0, 30.0, yaw=a_deg + 90.0)
    # Name sign: lit letters on the header's shore face over the door, so it greets arrivals
    # off the promenade (the water face used to be where the door now is).
    f.text(f"{tag}_sign", name, -23.0, 0.0, t + 284.0, 52.0, (255, 240, 220), yaw=180.0)


def build_bar(f, t, pastel, neon):
    """Round-canopy bar: disc canopy on posts with a neon rim, counter, stools, lit back-bar."""
    for (px, py) in ((300.0, -300.0), (300.0, 300.0), (800.0, -300.0), (800.0, 300.0)):
        f.cyl("can_post", "steel", px, py, t, t + 292.0, 7.0)   # bedded 2 cm into the canopy
    f.cyl("canopy", "white", 550.0, 0.0, t + 290.0, t + 308.0, 450.0)
    f.cyl("canopy_rim", neon, 550.0, 0.0, t + 282.0, t + 290.0, 458.0)
    f.cyl("canopy_hub", "steel", 550.0, 0.0, t + 270.0, t + 294.0, 30.0)   # bedded 4 cm into the canopy
    f.box("counter", pastel, 550.0, 0.0, t, t + 107.0, 110.0, 560.0)       # bedded 2 cm into the top
    f.box("ctop", "baystone", 550.0, 0.0, t + 105.0, t + 115.0, 126.0, 580.0)
    # Fluted deco front: 8 steel reeds standing half-proud of the counter's water face, heads
    # 3 cm under the glow strip (no two surfaces meet exactly).
    for ly in (-210.0, -150.0, -90.0, -30.0, 30.0, 90.0, 150.0, 210.0):
        f.cyl("c_flute", "steel", 607.0, ly, t + 12.0, t + 96.0, 3.5)
    # Glow strip under the top lip (it used to float mid-front at t+50), 1 cm proud of the
    # counter face and bedded 1 cm into the top's underside.
    f.box("cstrip", "glowwarm", 609.0, 0.0, t + 99.0, t + 106.0, 6.0, 480.0)
    f.rod("footrail", "steel", 630.0, 0.0, t + 58.0, 520.0, 4.0, roll=90.0)
    for ly in (-180.0, 180.0):   # the rail hangs on two arms out of the counter (it floated)
        f.rod("footrail_arm", "steel", 618.0, ly, t + 58.0, 32.0, 3.0, pitch=90.0)
    for ly in (-195.0, -65.0, 65.0, 195.0):
        f.cyl("stool_seat", "cream", 700.0, ly, t + 72.0, t + 80.0, 21.0)
        f.cyl("stool_post", "darkmetal", 700.0, ly, t + 7.0, t + 74.0, 3.5)   # bedded into foot and seat
        f.cyl("stool_foot", "darkmetal", 700.0, ly, t, t + 8.0, 20.0)
    # Back-bar shelf behind the counter with lit bottles and a glow strip, all bedded into the
    # back panel (the shelves and strip used to float 3-21 cm off it).
    f.box("bb_back", "black", 300.0, 0.0, t, t + 230.0, 10.0, 440.0)
    for z in (t + 130.0, t + 180.0):
        f.box("bb_shelf", "baystone", 325.0, 0.0, z, z + 5.0, 44.0, 380.0)   # 2 cm into the panel
        for j in range(7):
            mk = ("bulb", "glass", "glowwarm")[j % 3]
            f.cyl("bottle", mk, 330.0, -150.0 + j * 50.0, z + 4.0, z + 33.0, 5.0)   # bedded 1 cm in
    f.box("bb_glow", "glowwarm", 307.0, 0.0, t + 218.0, t + 224.0, 6.0, 380.0)   # 1 cm into the panel


def lounger(f, lx, ly, ztop, yaw=0.0, canvas="cream"):
    """A sun lounger facing +lx (the water): cushion on a dark frame, backrest raised at the
    back and a rolled bolster pillow at the head in the side's umbrella canvas."""
    g = f.sub(lx, ly, yaw)
    g.box("lg_bed", "cream", 0.0, 0.0, ztop + 30.0, ztop + 44.0, 185.0, 70.0)
    g.box("lg_frame", "darkmetal", 0.0, 0.0, ztop + 21.0, ztop + 30.0, 178.0, 62.0)
    for sx in (-80.0, 80.0):
        for sy in (-26.0, 26.0):
            g.box("lg_leg", "darkmetal", sx, sy, ztop, ztop + 21.0, 6.0, 6.0)
    g.box("lg_rest", "peach", -72.0, 0.0, ztop + 44.0, ztop + 80.0, 60.0, 70.0, pitch=-28.0)
    g.rod("lg_bolster", canvas, -40.0, 0.0, ztop + 50.0, 56.0, 7.0, roll=90.0)   # bedded 1 cm into the bed


def umbrella(f, lx, ly, ztop, canvas):
    """A shade umbrella: pole, cone canopy with a valance ring, glowing finial."""
    f.cyl("um_pole", "steel", lx, ly, ztop, ztop + 260.0, 5.0)
    f.cone("um_canopy", canvas, lx, ly, ztop + 300.0, 150.0, 90.0)
    f.cyl("um_valance", canvas, lx, ly, ztop + 252.0, ztop + 266.0, 152.0)
    f.ell("um_finial", "bulb", lx, ly, ztop + 352.0, 9.0, 9.0, 11.0)


def _planter_pot(f, lx, ly, ztop, r):
    """The pot under a planter: the lathe-turned SM_Lifex_RoundPlanter (r 61, top z 50 at scale
    1) scaled to r when the kit mesh is there, else the engine-cylinder pot. Returns the soil
    top z (above ztop) so the planting roots through it. Soil shows below the rim."""
    if RP[0]:
        sc = r / 61.0
        x, y = f.world(lx, ly)
        f.b.mesh("pot", ROUND_PLANTER, x, y, ztop, f.yaw, sc, mk="planter")
        rim = 50.0 * sc
        f.cyl("soil", "soil", lx, ly, ztop + rim - 8.0, ztop + rim - 1.0, r - 9.0)
        return rim - 1.0
    f.cyl("pot", "planter", lx, ly, ztop, ztop + 55.0 + r * 0.08, r)
    f.cyl("soil", "soil", lx, ly, ztop + 50.0 + r * 0.06, ztop + 56.0 + r * 0.08, r - 8.0)
    return 56.0 + r * 0.08


def planter_palm(f, lx, ly, ztop, s=0.75):
    soil_top = _planter_pot(f, lx, ly, ztop, 95.0)
    x, y = f.world(lx, ly)
    f.b.mesh("palm", PALM, x, y, ztop + soil_top - 5.0, f.yaw, s)   # trunk roots 5 cm into the soil
    bump("palms")


def planter_shrub(f, lx, ly, ztop, big=False):
    r = 85.0 if big else 58.0
    soil_top = _planter_pot(f, lx, ly, ztop, r)
    f.ell("bush_a", "leaf", lx, ly, ztop + soil_top + 46.0, r * 0.72, r * 0.72, 46.0)
    f.ell("bush_b", "leafb", lx + r * 0.42, ly - r * 0.3, ztop + soil_top + 28.0, r * 0.46, r * 0.46, 32.0)
    f.ell("bush_c", "leaf", lx - r * 0.38, ly + r * 0.34, ztop + soil_top + 32.0, r * 0.42, r * 0.42, 30.0)


def festoon(f, corners, ztop):
    """Dark poles at corners with sagging lit wires between consecutive pairs (a closed loop)."""
    for (lx, ly) in corners:
        f.cyl("fest_pole", "darkmetal", lx, ly, ztop, ztop + 300.0, 4.5)
        f.box("fest_cap", "bulb", lx, ly, ztop + 298.0, ztop + 308.0, 10.0, 10.0)   # bedded 2 cm into the pole
    for k in range(len(corners)):
        p0, p1 = corners[k], corners[(k + 1) % len(corners)]
        span = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        n = max(4, int(span / 90.0))
        prev = None
        for i in range(n + 1):
            tt = i / float(n)
            sag = 60.0 * 4.0 * tt * (1.0 - tt)
            p = (p0[0] + (p1[0] - p0[0]) * tt, p0[1] + (p1[1] - p0[1]) * tt, ztop + 300.0 - sag)
            if prev is not None:
                mx, my, mz = (prev[0] + p[0]) / 2.0, (prev[1] + p[1]) / 2.0, (prev[2] + p[2]) / 2.0
                ln = math.hypot(p[0] - prev[0], p[1] - prev[1])
                ang = math.degrees(math.atan2(p[1] - prev[1], p[0] - prev[0]))
                g = f.sub(mx, my, ang)
                g.box("fest_wire", "black", 0.0, 0.0, mz - 1.5, mz + 1.5, ln + 4.0, 2.0)
            if 0 < i < n and i % 2 == 0:
                f.b.cyl("fest_socket", "darkmetal", p[0], p[1], p[2] - 3.5, 5.0, 1.8)   # wire to bulb
                f.box("fest_bulb", "bulb", p[0], p[1], p[2] - 13.0, p[2] - 5.0, 7.0, 7.0)
            prev = p


def build_pavilion(b, tag, plan, name, pastel, neon):
    """Queue one whole art deco lounge pavilion for a passed candidate."""
    f = Frame(b, plan["x"], plan["y"], plan["yaw"])
    t = plan["deck"]   # deck top: level with the traced promenade paving at the step-on root
    build_deck(f, t)
    build_rails(f, t)
    rail_lamp(f, 700.0, -960.0, t)
    rail_lamp(f, 700.0, 960.0, t)
    build_wall(f, tag, t, pastel, neon, name)
    build_bar(f, t, pastel, neon)
    for ly in (-750.0, -250.0, 250.0, 750.0):
        lounger(f, 1050.0, ly, t, canvas=("peach" if ly < 0.0 else "aqua"))   # bolster matches the umbrella
    f.cyl("table_top", "baystone", 1050.0, 0.0, t + 52.0, t + 58.0, 30.0)
    f.cyl("table_ped", "darkmetal", 1050.0, 0.0, t + 5.0, t + 54.0, 4.0)   # bedded into foot and top
    f.cyl("table_foot", "darkmetal", 1050.0, 0.0, t, t + 6.0, 18.0)
    umbrella(f, 1050.0, -500.0, t, "peach")
    umbrella(f, 1050.0, 500.0, t, "aqua")
    planter_palm(f, 150.0, -950.0, t, 0.7)
    planter_palm(f, 150.0, 950.0, t, 0.8)
    planter_shrub(f, 1250.0, -950.0, t, big=True)
    planter_shrub(f, 1250.0, 950.0, t, big=True)
    festoon(f, [(60.0, -1030.0), (60.0, 1030.0), (1340.0, 1030.0), (1340.0, -1030.0)], t)
    f.light(f"{tag}_bar_light", 550.0, 0.0, t + 250.0, 1800.0, 2600.0)
    f.light(f"{tag}_lounge_light", 1050.0, 0.0, t + 230.0, 1200.0, 2200.0)
    f.light(f"{tag}_wall_light", 100.0, 0.0, t + 390.0, 900.0, 1800.0, (255, 190, 220))


# ------------------------------------------------------------------ run
def main():
    load_materials()
    build_materials()
    # The whole reach sits inside city_clear's bay-water plan rectangle, so allow_water=True
    # (the hang_beach_club / par_boardwalk.py precedent). Open water is still verified by the
    # water-band traces in evaluate(); real obstacles still block.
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

    pastels = ["pink", "mint", "peach", "aqua"]
    neons = ["neonpink", "neoncyan", "neonpink", "neoncyan"]
    b = Batch()
    built = 0
    centres = []
    for cand in candidates():
        if built >= MAXB:
            break
        plan = evaluate(clear, cand)
        if plan is None:
            continue
        if any(math.hypot(plan["x"] - bx, plan["y"] - by) < MIN_SPACING for (bx, by) in centres):
            log(f"skip {cand[3]}: within {MIN_SPACING:.0f} cm of a lounge already built this run")
            continue
        tag = f"b{built:02d}_"
        name = NAMES[built % len(NAMES)]
        full, inset, root = plan["full"], plan["inset"], plan["root"]
        z0, z1 = plan["deck"] - 1200.0, plan["deck"] + 900.0
        if not clear.is_clear(root[0], root[1], root[2], root[3], z0, z1, 0.0,
                              what=f"{tag} {name} root ({cand[3]})"):
            continue
        if not clear.is_clear(inset[0], inset[1], inset[2], inset[3], z0, z1, 50.0,
                              what=f"{tag} {name} deck ({cand[3]})"):
            continue
        build_pavilion(b, tag, plan, name, pastels[built % len(pastels)], neons[built % len(neons)])
        clear.claim(full[0], full[1], full[2], full[3], z0, z1)
        centres.append((plan["x"], plan["y"]))
        built += 1
        bump("pavilions")
        log(f"built {name} at ({plan['x']:.0f}, {plan['y']:.0f}) facing {plan['yaw']:.0f} deg "
            f"({cand[3]}; deck top {plan['deck']:.1f})")

    b.flush()
    log(f"done: {built} art deco lounges, {COUNT}")
    if not built:
        log("WARNING: no lounge site passed every check this run; nothing was built")


try:
    main()
except Exception:
    log("ERROR")
    log(traceback.format_exc())
with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w") as fh:
    fh.write("\n".join(LOG) + "\n")
print("PAR_ART_DECO_LOUNGES DONE")
