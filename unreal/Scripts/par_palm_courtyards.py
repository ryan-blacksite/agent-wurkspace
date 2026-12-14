"""par_palm_courtyards: Miami-style palm courtyards inside the Strip and Uptown blocks (SWARM.md job 579).
Photoreal pass (job 616, Dec 13): same ppcx_ prefix, same City/Paradise/PalmCourtyards folder, edits this
script in place.

SWARM.md job table, row 579, word for word:
"| 579 | `par_palm_courtyards` | Miami-style palm courtyards inside the Strip and Uptown blocks: a tiled
fountain, palms in planters, bistro tables, a cocktail window, pastel walls | `ppcx_`
| `City/Paradise/PalmCourtyards` |  | open |"

SWARM.md job table, row 616 (this pass), word for word:
"| 616 | `pass_par_palm_courtyards` | Photoreal pass on par_palm_courtyards.py (job 579) by a different AI
family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits
that script | `ppcx_` | `City/Paradise/PalmCourtyards` |  | open |"

The pass rule that binds this job (SWARM.md, "Detail and props (94-111)"):
"These edit the named script in place (same prefix, same folder): real meshes instead of engine cubes, real
thickness and materials, lit glass, no browns, no people. Keep what it places where it places it unless
something is plainly wrong; log any move."

SWARM.md, "More utopia (573-592, Dec 13): add-only", the intro that governs this job, word for word:
"Ryan (Dec 13): "Apartments can't be normal apartments... absurd amenities like lagunas/wave pools with beaches
and water parks (that the user can actually go on)... And everything beautiful!" Same rules as 550-569:
additions only, your own prefix and folder, `city_clear.Clearance` before every piece, stand on
`clear.ground(x, y)`, skip and log where that finds nothing usable. Invented names, no people, no real brands,
no browns on furniture, never Ryan's tower, never inside another job's footprint, clear of every earlier
hangout and paradise job's pieces. 573, 574 and 583 join the apartment pool decks from the amenity jobs and
553's lazy rivers without moving them; slides must be rideable (a continuous tube with a walkable launch). 584
builds on the boulevards' pavements only, never the road. 581 goes on the lagoon side of the bay clear of every
boat lane (bay_boats, water taxis 394). 588 goes on sand only. Every RULES.md pass holds. No final pass."

What it builds (label prefix ppcx_, folder City/Paradise/PalmCourtyards; existing materials and project
meshes only, no new assets, nothing hidden, nothing removed except its own prefix):
- Up to six walled palm courtyards, three in the Strip (district_plan.theme_blocks("strip")) and three in
  Uptown (theme_blocks("uptown")), at most one per block, on the first block interiors with room. Each
  courtyard is fully checked with city_clear.Clearance (which already sees every hangout and paradise job's
  pieces, Ryan's tower protection and the bay water, so a spot that is not clear is skipped and logged).
- A courtyard is a 36 x 26 m pastel-walled court: a paved terrace, sage walls with white caps and a south
  entry gate with a lit invented-name sign, a round tiled fountain (white rim, navy tile band, still water,
  jets and foam), four palms in square stone planters at the corners, four bistro table sets (round stone
  tops, cafe chairs facing their table, cream umbrellas), a cocktail window in the north wall with a
  stone counter, brass rail, lit bottle shelves and a lit bar name, flower beds along the side walls, string
  lights overhead, warm lanterns and two capped point lights. Repeated parts are instanced (one ISM actor
  per part). No people, no real brands, no brown furniture.

Dec 13 photoreal pass (job 616). What changed:
- Real project meshes instead of the hand-stacked engine shapes, every path verified under
  unreal/Content/ on this branch: the palms (SM_ext_palm), the bed shrubs (SM_ext_shrub), leaf-card clumps
  (SM_Lifex_LeafA/B) and old-town flowers (SM_Hotx_flower_w/r); the Downtown hangout kit's square planters,
  bistro tables and pedestals, cafe chairs, market umbrellas, counter stools and bottles; the Wellness
  hangout kit's lathed fountain (basin, rim, water, column, bowl, jet) and lantern.
- Real construction: the terrace is a running-bond field of stone flags with 2 cm joints over the
  stone base, ringed by a dark border course; the walls get a stone base course, a sage body, a white
  band and a chunky coping, with the navy tile wainscot capped in white; the gate piers get base,
  shaft, neck and cap, and their lanterns are the real kit lanterns; the fountain is a smooth lathed
  basin with real water surfaces instead of 24 flat box segments and a solid cylinder of "falling
  water".
- Lit glass: the cocktail window's bottles stand on glass shelves over a warm glow strip, behind a framed
  glass display front; the wall lanterns are glass boxes with a glow inside; the bar sign and court sign are
  lit.
- String lights are anchored to the side walls again (they hung in mid-air, 60 cm short of the walls) with a
  real catenary sag, wire segments following the curve, and bulbs hanging from the wire. Once the wire was
  brought down to the wall, the single run at y = cy crossed the fountain's jet, so it is now two runs at
  y = cy +/- 300 (logged move); the two outer runs stay.
- Bugs fixed: the palm uplight was placed at the frame's z 0, buried under the terrace (now at the planter's
  soil); the cafe table feet and the bar stool bases floated 4 cm above the terrace; the bar candle was half
  sunk in the counter top; the fountain water floated 2 cm above the basin floor; the string-light bulbs
  hung 32 cm below their wire at mid-span; the terrace slab and its paver skin were coplanar; the planter
  soil was sealed inside the solid planter lip, and the bed soil inside the solid bed; the bar glow strip
  sat inside the bottle bases.
- The umbrella was four flat panels pinned in a pinwheel round the pole; it is the real kit canopy now.
- No browns: the wood-toned table-top material is gone (white stone tops), and the palm's own bark material
  is the city's standard palm.

Run in the live editor (PC session only, after the Strip and Uptown districts 35/36 it sits between):
    py "Scripts/par_palm_courtyards.py"
Log: par_palm_courtyards.txt next to this script. Safe to re-run: it destroys every ppcx_ actor first
(after every reused asset path has been loaded, so a missing asset stops the run before anything is
destroyed) and then rebuilds the same courtyards on the same blocks.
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
import city_plan as CP  # noqa: E402
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

P = "ppcx_"
FOLDER = "City/Paradise/PalmCourtyards"

SF = "/Game/City/Storefronts/"
LX = "/Game/City/StreetLife/"
PD = "/Game/Bay/ParkDetail/"
PLZ = "/Game/City/Plazas/"
SG = "/Game/City/Signage/"
# Existing materials only, first choice first. All paths verified under unreal/Content/.
MATS = {
    "pave": [PD + "MI_ParkX_Pave"],
    "stone": [PLZ + "M_PLZ_Stone"],
    "stonedark": [PLZ + "M_PLZ_StoneDark"],
    "white": [PLZ + "M_PLZ_White"],
    "sage": [SF + "M_SF_PlasterSage"],
    "navy": [SF + "M_SF_PlasterNavy"],
    "palestone": [SF + "M_SF_PaleStone", PLZ + "M_PLZ_White"],
    "black": [LX + "M_Lifex_Black", SF + "M_SF_Black"],
    "darkmetal": [SF + "M_SF_BlackMetal", PLZ + "M_PLZ_DarkMetal"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass"],
    "water": [PLZ + "M_PLZ_Water"],
    "jet": [PLZ + "M_PLZ_Jet"],
    "foam": [PLZ + "M_PLZ_White"],
    "glow": [SG + "M_SGN_GlowWarm"],
    "bulb": [LX + "M_Lifex_BulbWarm"],
    "lantern": [LX + "M_Lifex_Candle", LX + "M_Lifex_BulbWarm"],
    "shelfglow": [LX + "M_Lifex_ShelfGlow", SG + "M_SGN_GlowWarm"],
    "bottle": [SF + "M_SF_Bottle", SF + "M_SF_Glass"],
    "umbrella": [LX + "M_Lifex_UmbCream"],
    "planter": [SF + "M_SF_Planter", LX + "M_Lifex_PlanterStone"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "leaf": [LX + "M_Lifex_LeafA"],
    "leafb": [LX + "M_Lifex_LeafB"],
    "flowerwhite": [LX + "M_Lifex_FlowerWhite"],
    "flowerred": [LX + "M_Lifex_FlowerRed"],
    "uplight": [LX + "M_Lifex_UplightLens", SG + "M_SGN_GlowWarm"],
    "wire": [LX + "M_Lifex_Wire", PLZ + "M_PLZ_DarkMetal"],
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

# Real project meshes for the pass, all verified under unreal/Content/ on this branch. The kit
# meshes (SM_Hrtx_*, SM_Hwlx_*) carry a DefaultMaterial slot: each is placed with an explicit
# material key. The imported assets (palm, shrub, leaf cards) keep their own materials.
MESHES = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",                      # 470 cm tall at scale 1, pivot at the base
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",                    # ~1 m strap-leaf shrub, pivot at the soil
    "leaf_a": "/Game/City/StreetLife/SM_Lifex_LeafA",                # crossed leaf cards, ~100 cm across
    "leaf_b": "/Game/City/StreetLife/SM_Lifex_LeafB",
    "flower_w": "/Game/City/Hangout/OldTown/SM_Hotx_flower_w",
    "flower_r": "/Game/City/Hangout/OldTown/SM_Hotx_flower_r",
    "pbox": "/Game/City/Hangout/Downtown/SM_Hrtx_PboxStone",         # 95 cm square planter, 52 tall
    "pcope": "/Game/City/Hangout/Downtown/SM_Hrtx_PboxCope",
    "psoil": "/Game/City/Hangout/Downtown/SM_Hrtx_PboxSoil",
    "table": "/Game/City/Hangout/Downtown/SM_Hrtx_DtableTop",       # round top r 58, top at z 78
    "tped": "/Game/City/Hangout/Downtown/SM_Hrtx_DtablePed",
    "chair": "/Game/City/Hangout/Downtown/SM_Hrtx_DchairFabric",    # base z 0, seat faces +x
    "chair_steel": "/Game/City/Hangout/Downtown/SM_Hrtx_DchairSteel",
    "umb_pole": "/Game/City/Hangout/Downtown/SM_Hrtx_UmbPole",
    "umb_canopy": "/Game/City/Hangout/Downtown/SM_Hrtx_UmbCanopy",  # r 176 at z 230, apex 270
    "stool_metal": "/Game/City/Hangout/Downtown/SM_Hrtx_StoolMetal",
    "stool_seat": "/Game/City/Hangout/Downtown/SM_Hrtx_StoolSeat",
    "stool_back": "/Game/City/Hangout/Downtown/SM_Hrtx_StoolBack",
    "bottle": "/Game/City/Hangout/Downtown/SM_Hrtx_Bottle",         # 32 tall, r 4.2
    "bulb": "/Game/City/Hangout/Downtown/SM_Hrtx_Bulb",             # festoon bulb, 13 tall from its origin
    "f_outer": "/Game/City/Hangout/Wellness/SM_Hwlx_FountainOuter",  # basin r 180, wall top 40
    "f_inner": "/Game/City/Hangout/Wellness/SM_Hwlx_FountainInner",
    "f_rim": "/Game/City/Hangout/Wellness/SM_Hwlx_FountainRim",
    "f_water": "/Game/City/Hangout/Wellness/SM_Hwlx_FountainWater",  # water disc at z 26, r 136
    "f_col": "/Game/City/Hangout/Wellness/SM_Hwlx_FountainCol",      # column z 20..88
    "f_bowl": "/Game/City/Hangout/Wellness/SM_Hwlx_FountainBowl",    # bowl z 88..102
    "f_bowlwater": "/Game/City/Hangout/Wellness/SM_Hwlx_FountainBowlWater",
    "f_jet": "/Game/City/Hangout/Wellness/SM_Hwlx_FountainJet",      # jet z 100..152
    "lamp_base": "/Game/City/Hangout/Wellness/SM_Hwlx_LanternBase",
    "lamp_post": "/Game/City/Hangout/Wellness/SM_Hwlx_LanternPost",
    "lamp_glow": "/Game/City/Hangout/Wellness/SM_Hwlx_LanternGlow",
    "lamp_frame": "/Game/City/Hangout/Wellness/SM_Hwlx_LanternFrame",
}

COURT_NAMES = ["PALM COURT", "THE PINK PATIO", "CORAL COURT", "BISCAYNE COURT",
               "THE PALM ROOM", "SOUTH BEACH COURT"]
BAR_NAMES = ["PALM & LIME", "THE CORAL BAR", "BISCAYNE SOCIAL", "LITTLE HAVANA",
             "THE FLAMINGO", "CASA PALMA"]
SITE_W, SITE_D = 3600.0, 2600.0   # one walled courtyard, 36 x 26 m
MARGIN = 500.0                    # extra clear box round the walls (claim only)
FLAT_TOL = 300.0                  # max traced ground spread under a site (cm)
WATER_TOL = 5.0
MAX_COURTS = 6
MAX_LIGHTS = 12
WALL_T = 40.0                     # wall thickness (the wall top is at 300 above the terrace)
GATE_HALF = 250.0                 # gate opening half width
BAR_GAP = 780.0                   # cocktail-window opening in the north wall (cm)
FOUNTAIN_S = 2.05                 # the Wellness fountain kit scaled to the old 380 cm basin radius
PALM_H = 470.0                    # SM_ext_palm height at scale 1
PLANTER_S = 170.0 / 95.0           # the 95 cm kit planter scaled to the old 170 cm planter

LOG = []
COUNT = {}
SKIPPED = []
SEQ = {"text": 0, "light": 0}
M = {}
MS = {}
_capped = [False]
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def _resolve(path):
    """Full /Game paths load as-is; bare names resolve under StreetLife."""
    if path.startswith("/Game/"):
        return path
    return LX + path


def load_materials():
    """Existing materials only. A key with nothing loadable stops the run before anything is
    destroyed (RULES.md checklist item 8)."""
    for key, paths in MATS.items():
        for i, raw in enumerate(paths):
            path = _resolve(raw)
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
    if not eal.does_asset_exist(TEXT_MAT):
        raise RuntimeError(f"required text material missing: {TEXT_MAT}")
    log(f"materials: {len(M)} existing materials loaded, none created")


def load_meshes():
    """The real project meshes for the pass. All are required: a missing one stops the run
    before anything is destroyed, like a missing material (RULES.md checklist item 8)."""
    for key, path in MESHES.items():
        if not eal.does_asset_exist(path):
            raise RuntimeError(f"required mesh missing: {key} {path}")
        sm = unreal.load_asset(path)
        if sm is None:
            raise RuntimeError(f"required mesh did not load: {key} {path}")
        MS[key] = sm
    log(f"meshes: {len(MS)} existing project meshes loaded, none created")


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent).
    mesh is a content path or an already-loaded mesh object; mat None keeps the mesh's own materials."""
    sm = unreal.load_asset(mesh) if isinstance(mesh, str) else mesh
    if sm is None:
        log(f"mesh {mesh} did not load: {label} skipped")
        return None
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for _m in comp.get_materials():
        if _m is not None:
            try:
                base = _m.get_base_material()
            except Exception:  # noqa: BLE001
                continue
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


NO_SHADOW = ("glow", "bulb", "glass", "jet", "foam", "lantern", "uplight", "water", "shelfglow")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A courtyard builds into its own Batch, merged
    into the run batch only when the whole courtyard succeeds.

    NOTE: box/cyl/ell take centre positions and full sizes (engine-centred 100 cm shapes),
    while Frame.box/boxc take bottom/top heights above the frame. They must not be mixed up.
    """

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
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, zc, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, zc, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, label, key, x, y, z, yaw=0.0, scale=1.0, mk=None):
        """One instance of a real project mesh (MESHES[key]); False when it didn't load."""
        if key not in MS:
            return False
        self._put(label, MS[key], mk, xform(x, y, z, yaw, 0.0, 0.0, scale, scale, scale))
        return True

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
        for (label, mesh, mk), ts in sorted(
                self.q.items(),
                key=lambda kv: (kv[0][0], kv[0][2] or "",
                                kv[0][1] if isinstance(kv[0][1], str) else kv[0][1].get_name())):
            shadow = not any(w in (mk or "") for w in NO_SHADOW)
            mname = mesh.rsplit("/", 1)[-1] if isinstance(mesh, str) else mesh.get_name()
            ism_actor(f"{label}_{mk or 'mesh'}_{mname}", mesh, M[mk] if mk else None, ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


_text_mat = [None, False]   # (asset, tried): loaded once, then reused for every sign


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (0 faces +x, 90 faces +y)."""
    a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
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
    a = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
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
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward (+x at yaw 0), ly left (+y at yaw 0), z up from oz.
    box() takes bottom/top heights above the frame; boxc() takes a centre height."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0,
                   self.yaw + yaw, pitch, roll)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw, pitch, roll)

    def mesh(self, label, key, lx, ly, z, yaw=0.0, scale=1.0, mk=None):
        x, y = self.world(lx, ly)
        return self.b.mesh(label, key, x, y, self.oz + z, self.yaw + yaw, scale, mk)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


def land(clear, x, y):
    """Top z of the land at x, y: clear.ground, but None over water (or no ground)."""
    z = clear.ground(x, y)
    if z is None or abs(z - CP.WATER_Z) <= WATER_TOL:
        return None
    return z


# ------------------------------------------------------------------ small parts
def planter_palm(f, rng, lx, ly, z0, h=800.0):
    """The kit's square stone planter (stone, coping, soil) with the real palm in it, scaled to h."""
    pf = f.sub(lx, ly, z=z0)
    pf.mesh("planter_stone", "pbox", 0.0, 0.0, 0.0, scale=PLANTER_S, mk="planter")
    pf.mesh("planter_cope", "pcope", 0.0, 0.0, 0.0, scale=PLANTER_S, mk="palestone")
    pf.mesh("planter_soil", "psoil", 0.0, 0.0, 0.0, scale=PLANTER_S, mk="soil")
    soil_top = 54.0 * PLANTER_S
    pf.mesh("planter_palm", "palm", 0.0, 0.0, soil_top, yaw=rng.uniform(0.0, 360.0), scale=h / PALM_H)
    # in-grade uplight in the soil, its lens just proud of the soil
    pf.cyl("palm_uplight", "uplight", 58.0, 0.0, soil_top - 3.0, soil_top + 1.0, 8.0)
    pf.cyl("palm_uplight_body", "darkmetal", 58.0, 0.0, soil_top - 5.0, soil_top - 3.0, 9.5)
    bump("palms")
    bump("planter palms")


def bistro_set(f, rng, lx, ly, z0, umbrella=True, chairs=3):
    """The kit's round stone cafe table and pedestal, real cafe chairs facing it, and the kit umbrella."""
    sf = f.sub(lx, ly, z=z0)
    sf.mesh("cafe_table_top", "table", 0.0, 0.0, 0.0, mk="palestone")
    sf.mesh("cafe_table_ped", "tped", 0.0, 0.0, 0.0, mk="black")
    for k in range(chairs):
        a = k * 360.0 / chairs + rng.uniform(-12.0, 12.0)
        ch = sf.sub(*rel(0.0, 0.0, a, 88.0, 0.0), yaw=a + 180.0)
        ch.mesh("cafe_chair_fabric", "chair", 0.0, 0.0, 0.0, mk="umbrella")
        ch.mesh("cafe_chair_steel", "chair_steel", 0.0, 0.0, 0.0, mk="darkmetal")
        bump("cafe chairs")
    if umbrella:
        sf.mesh("umb_pole", "umb_pole", 0.0, 0.0, 0.0, mk="darkmetal")
        sf.mesh("umb_canopy", "umb_canopy", 0.0, 0.0, 0.0, mk="umbrella")
        bump("umbrellas")
    bump("bistro sets")


def flower_bed(f, rng, lx, ly, z0, length, width):
    """A raised stone bed (kerbs, soil) planted with real shrubs, leaf cards and white/red flowers."""
    bf = f.sub(lx, ly, z=z0)
    hx, hy, t, h = length / 2.0, width / 2.0, 12.0, 42.0
    bf.box("bed_kerb", "planter", 0.0, -hy + t / 2.0, -2.0, h, length, t)
    bf.box("bed_kerb", "planter", 0.0, hy - t / 2.0, -2.0, h, length, t)
    bf.box("bed_kerb", "planter", -hx + t / 2.0, 0.0, -2.0, h, t, width - 2.0 * t)
    bf.box("bed_kerb", "planter", hx - t / 2.0, 0.0, -2.0, h, t, width - 2.0 * t)
    bf.box("bed_soil", "soil", 0.0, 0.0, -2.0, h - 4.0, length - 2.0 * t, width - 2.0 * t)
    n = max(3, int(width / 130.0))
    for i in range(n):
        y = -hy + 90.0 + (width - 180.0) * i / max(1, n - 1)
        bf.mesh("bed_shrub", "shrub", rng.uniform(-15.0, 15.0), y, h - 4.0,
                yaw=rng.uniform(0.0, 360.0), scale=rng.uniform(0.60, 0.85))
        if i % 2:
            bf.mesh("bed_flower_w", "flower_w", -18.0, y + 45.0, h - 4.0,
                    yaw=rng.uniform(0.0, 360.0), mk="flowerwhite")
        else:
            bf.mesh("bed_flower_r", "flower_r", 18.0, y - 45.0, h - 4.0,
                    yaw=rng.uniform(0.0, 360.0), mk="flowerred")
        if i % 3 == 0:
            key = "leaf_a" if i % 2 else "leaf_b"
            bf.mesh("bed_leaf", key, rng.uniform(-30.0, 30.0), y - 20.0, h + 26.0,
                    yaw=rng.uniform(0.0, 360.0), scale=rng.uniform(0.5, 0.7),
                    mk="leaf" if key == "leaf_a" else "leafb")
    bump("flower beds")


def sconce(f, x, y, z, yaw):
    """A small wall lantern: a dark bracket, a warm glass box with a frame, a base and a cap."""
    sf = f.sub(x, y, yaw=yaw, z=z)
    sf.box("sconce_plate", "darkmetal", 0.0, 0.0, -8.0, 8.0, 4.0, 14.0)
    sf.box("sconce_arm", "darkmetal", 7.0, 0.0, 3.0, 6.0, 14.0, 5.0)
    sf.box("sconce_glass", "lantern", 14.0, 0.0, 0.0, 18.0, 12.0, 12.0)
    for dx in (-6.0, 6.0):
        for dy in (-6.0, 6.0):
            sf.box("sconce_post", "darkmetal", 14.0 + dx, dy, 0.0, 18.0, 1.5, 1.5)
    sf.box("sconce_base", "darkmetal", 14.0, 0.0, -3.0, 0.0, 16.0, 16.0)
    sf.box("sconce_cap", "darkmetal", 14.0, 0.0, 18.0, 23.0, 16.0, 16.0)
    bump("wall lanterns")


def lamp_on(f, x, y, z, s=0.8):
    """The Wellness kit lantern standing on a cap (gate piers), scaled to s."""
    lf = f.sub(x, y, z=z)
    lf.mesh("lantern_base", "lamp_base", 0.0, 0.0, 0.0, scale=s, mk="darkmetal")
    lf.mesh("lantern_post", "lamp_post", 0.0, 0.0, 0.0, scale=s, mk="darkmetal")
    lf.mesh("lantern_glow", "lamp_glow", 0.0, 0.0, 0.0, scale=s, mk="lantern")
    lf.mesh("lantern_frame", "lamp_frame", 0.0, 0.0, 0.0, scale=s, mk="darkmetal")
    bump("gate lanterns")


# ------------------------------------------------------------------ courtyard pieces
def build_platform(f, cx, cy, pz, foot, hw, hd):
    """The court's paved terrace: a stone body from below grade, a running-bond field of stone
    flags with 2 cm joints over it, and a dark border course under the walls."""
    f.b.box("terrace_body", "stone", cx, cy, (foot + pz) / 2.0, 2.0 * hw, 2.0 * hd, pz - foot)
    x0, x1 = cx - hw + 100.0, cx + hw - 100.0
    y0, y1 = cy - hd + 100.0, cy + hd - 100.0
    rows = max(1, int((y1 - y0) / 100.0))
    ph = (y1 - y0) / rows
    cols = max(1, int((x1 - x0) / 200.0))
    pw = (x1 - x0) / cols
    for i in range(rows):
        yy = y0 + (i + 0.5) * ph
        x = x0 - (i % 2) * pw / 2.0
        while x < x1 - 1.0:
            pa, pb = max(x, x0), min(x + pw, x1)
            if pb - pa > 20.0:
                f.b.box("terrace_paver", "pave", (pa + pb) / 2.0, yy, pz + 2.0, pb - pa - 2.0, ph - 2.0, 8.0)
            x += pw
    for (bx, by, sx, sy) in ((cx, cy - hd + 70.0, 2.0 * hw - 80.0, 60.0),
                            (cx, cy + hd - 70.0, 2.0 * hw - 80.0, 60.0),
                            (cx - hw + 70.0, cy, 60.0, 2.0 * hd - 200.0),
                            (cx + hw - 70.0, cy, 60.0, 2.0 * hd - 200.0)):
        f.b.box("terrace_border", "stonedark", bx, by, pz + 2.0, sx, sy, 8.0)
    return pz + 6.0


def wall_run(f, x0, x1, y0, y1, pz, facing):
    """One wall run: stone base, sage body, white band and coping, and the navy tile wainscot
    with its white cap on the court face. facing is the court side: (1,0), (-1,0), (0,1), (0,-1)."""
    mx, my = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    sx, sy = x1 - x0, y1 - y0
    f.b.box("wall_base", "stonedark", mx, my, pz + 9.0, sx + 12.0, sy + 12.0, 22.0)
    f.b.box("wall_body", "sage", mx, my, pz + 146.0, sx, sy, 252.0)
    f.b.box("wall_band", "white", mx, my, pz + 276.0, sx + 6.0, sy + 6.0, 8.0)
    f.b.box("wall_cope", "white", mx, my, pz + 290.0, sx + 12.0, sy + 12.0, 20.0)
    dx, dy = facing
    if dx:
        fx = x1 if dx > 0 else x0
        f.b.box("wall_tile", "navy", fx + dx * 3.0, my, pz + 56.0, 6.0, sy, 68.0)
        f.b.box("wall_tile_cap", "white", fx + dx * 4.0, my, pz + 93.0, 8.0, sy, 6.0)
    else:
        fy = y1 if dy > 0 else y0
        f.b.box("wall_tile", "navy", mx, fy + dy * 3.0, pz + 56.0, sx, 6.0, 68.0)
        f.b.box("wall_tile_cap", "white", mx, fy + dy * 4.0, pz + 93.0, sx, 8.0, 6.0)


def build_gate(f, cx, cy, pz, hd, name):
    """The south entry gate: stone piers with base, shaft, neck and cap, a dark lintel, the lit
    court-name sign hanging from it, and a kit lantern on each pier."""
    wy = cy - hd + WALL_T / 2.0
    for gx in (cx - GATE_HALF, cx + GATE_HALF):
        f.b.box("gate_base", "stonedark", gx, wy, pz + 11.0, 84.0, 84.0, 26.0)
        f.b.box("gate_shaft", "white", gx, wy, pz + 180.0, 64.0, 64.0, 312.0)
        f.b.box("gate_neck", "white", gx, wy, pz + 344.0, 72.0, 72.0, 16.0)
        f.b.box("gate_cap", "white", gx, wy, pz + 360.0, 84.0, 84.0, 16.0)
        lamp_on(f, gx, wy, pz + 368.0, 0.8)
    f.b.box("gate_beam", "darkmetal", cx, wy, pz + 330.0, 564.0, 20.0, 20.0)
    f.b.box("gate_sign", "navy", cx, wy, pz + 278.0, 380.0, 12.0, 56.0)
    for hx in (cx - 150.0, cx + 150.0):
        f.b.box("gate_hanger", "darkmetal", hx, wy, pz + 313.0, 4.0, 4.0, 14.0)
    f.b.text("court_name", name, cx, wy - 8.0, pz + 278.0, -90.0, 26.0, (255, 244, 224))
    # threshold slab outside the gate: top 0.5 cm below the terrace, down to the footing
    step_top, step_bot = pz - 0.5, FOOT[0]
    f.b.box("gate_step", "palestone", cx, cy - hd - 60.0,
            (step_top + step_bot) / 2.0, 500.0, 120.0, step_top - step_bot)
    bump("gates")


def build_walls_gate(f, cx, cy, pz, hw, hd, name):
    """Pastel walls with white band and coping on every side; the south wall leaves the gate
    opening, the north wall the cocktail-window gap."""
    for (x0, x1, y0, y1, face) in (
            (cx - hw, cx - hw + WALL_T, cy - hd, cy + hd, (1, 0)),
            (cx + hw - WALL_T, cx + hw, cy - hd, cy + hd, (-1, 0)),
            (cx - hw, cx - GATE_HALF, cy - hd, cy - hd + WALL_T, (0, 1)),
            (cx + GATE_HALF, cx + hw, cy - hd, cy - hd + WALL_T, (0, 1)),
            (cx - hw, cx - BAR_GAP / 2.0, cy + hd - WALL_T, cy + hd, (0, -1)),
            (cx + BAR_GAP / 2.0, cx + hw, cy + hd - WALL_T, cy + hd, (0, -1))):
        wall_run(f, x0, x1, y0, y1, pz, face)
    for px in (cx - hw + WALL_T, cx + hw - WALL_T):
        for py in (cy - hd + WALL_T, cy + hd - WALL_T):
            f.b.box("wall_pilaster", "white", px, py, pz + 146.0, 44.0, 44.0, 252.0)
            f.b.box("wall_pilaster_cap", "white", px, py, pz + 287.0, 56.0, 56.0, 30.0)
    build_gate(f, cx, cy, pz, hd, name)


def build_fountain(f, rng, cx, cy, pz):
    """The tiled court fountain, lathed: basin, rim, water, column, bowl and jet from the
    Wellness kit scaled to the old basin radius, with foam where the jet lands."""
    ff = Frame(f.b, cx, cy, pz, 0.0)
    s = FOUNTAIN_S
    for key, mk in (("f_outer", "palestone"), ("f_inner", "palestone"), ("f_rim", "white"),
                    ("f_water", "water"), ("f_col", "white"), ("f_bowl", "white"),
                    ("f_bowlwater", "water"), ("f_jet", "jet")):
        ff.mesh("fountain_" + key[2:], key, 0.0, 0.0, 0.0, scale=s, mk=mk)
    for k in range(36):                   # navy tile band on the basin's outer face
        a = k * 10.0
        bx, by = math.cos(math.radians(a)) * 369.0, math.sin(math.radians(a)) * 369.0
        ff.boxc("basin_tile", "navy", bx, by, 22.0, 62.0, 6.0, 20.0, yaw=a + 90.0)
    for k in range(8):                    # foam ring where the bowl water spills onto the basin
        a = k * 45.0 + rng.uniform(-8.0, 8.0)
        rr = rng.uniform(70.0, 115.0)
        ff.ell("basin_foam", "foam", math.cos(math.radians(a)) * rr, math.sin(math.radians(a)) * rr,
               56.0, rng.uniform(10.0, 16.0), rng.uniform(8.0, 13.0), 3.0, yaw=a)
    ff.light("fountain_glow", 0.0, 0.0, 250.0, 260.0, 900.0, (190, 225, 255))
    bump("fountains")


def build_cocktail_window(f, rng, cx, cy, pz, hd, bar_name):
    """The cocktail window in the north wall's gap: navy jambs, a sage header, a stone counter
    with a brass foot rail and real stools, a back bar with glass shelves, a warm glow and
    bottles behind framed display glass, and the lit bar name."""
    wy = cy + hd - WALL_T / 2.0
    half = BAR_GAP / 2.0
    for jx in (cx - half - 30.0, cx + half + 30.0):      # jambs stand 2 cm proud of the wall faces
        f.b.box("bar_jamb", "navy", jx, wy, pz + 150.0, 60.0, 44.0, 300.0)
        f.b.box("bar_jamb_cap", "white", jx, wy, pz + 294.0, 68.0, 52.0, 16.0)
    f.b.box("bar_header", "sage", cx, wy, pz + 255.0, BAR_GAP, 44.0, 90.0)
    f.b.box("bar_header_band", "white", cx, wy - 21.0, pz + 213.0, BAR_GAP, 4.0, 6.0)
    # counter projecting from the wall face: recessed toe kick, body, brass reveal, stone top
    f.b.box("bar_kick", "black", cx, wy - 60.0, pz + 5.0, 600.0, 80.0, 10.0)
    f.b.box("bar_body", "white", cx, wy - 65.0, pz + 57.0, 640.0, 90.0, 94.0)
    f.b.box("bar_reveal", "brass", cx, wy - 109.0, pz + 101.0, 620.0, 4.0, 4.0)
    f.b.box("bar_top", "palestone", cx, wy - 70.0, pz + 108.0, 700.0, 110.0, 8.0)
    f.b.box("bar_rail", "brass", cx, wy - 114.0, pz + 30.0, 600.0, 6.0, 6.0)
    for bx in (cx - 250.0, cx, cx + 250.0):
        f.b.box("bar_rail_arm", "brass", bx, wy - 112.0, pz + 30.0, 8.0, 4.0, 4.0)
    for cxx in (cx - 240.0, cx + 240.0):                 # candles stand on the counter top (112)
        f.b.cyl("bar_candle", "lantern", cxx, wy - 65.0, pz + 118.0, 12.0, 4.0)
    # back bar filling the gap: navy cabinet, glass shelves with a warm glow, bottles
    f.b.box("bar_cabinet", "navy", cx, wy + 4.0, pz + 105.0, BAR_GAP - 20.0, 32.0, 210.0)
    for bz in (pz + 149.0, pz + 185.0):      # warm glow behind the bottles, between the shelves
        f.b.box("bar_backglow", "shelfglow", cx, wy - 13.0, bz, BAR_GAP - 60.0, 2.0, 26.0)
    for k in range(2):
        sz = pz + 132.0 + k * 36.0
        f.b.box("bar_shelf", "glass", cx, wy - 22.0, sz, 700.0, 24.0, 3.0)
        f.b.box("bar_shelf_glow", "shelfglow", cx, wy - 22.0, sz - 2.5, 690.0, 18.0, 2.0)
        for j in range(7):
            bx = cx - 240.0 + j * 80.0 + rng.uniform(-6.0, 6.0)
            f.b.mesh("bar_bottle", "bottle", bx, wy - 22.0, sz + 1.5,
                     yaw=rng.uniform(0.0, 360.0), scale=rng.uniform(0.9, 1.15),
                     mk=rng.choice(("bottle", "bottle", "glass", "glow")))
    # framed display glass over the bottles
    f.b.box("bar_display_glass", "glass", cx, wy - 36.0, pz + 163.0, 700.0, 2.0, 82.0)
    for zz in (pz + 121.0, pz + 205.0):
        f.b.box("bar_glass_rail", "brass", cx, wy - 37.0, zz, 704.0, 3.0, 3.0)
    for gx in (cx - 352.0, cx + 352.0):
        f.b.box("bar_glass_stile", "brass", gx, wy - 37.0, pz + 163.0, 3.0, 3.0, 84.0)
    # stools facing the bar (seat faces +x, so yaw 90 faces +y)
    for sx in (cx - 220.0, cx, cx + 220.0):
        st = f.sub(sx, wy - 190.0, yaw=90.0, z=pz)
        st.mesh("bar_stool_metal", "stool_metal", 0.0, 0.0, 0.0, mk="darkmetal")
        st.mesh("bar_stool_seat", "stool_seat", 0.0, 0.0, 0.0, mk="umbrella")
        st.mesh("bar_stool_back", "stool_back", 0.0, 0.0, 0.0, mk="darkmetal")
        bump("bar stools")
    # the lit bar name
    f.b.box("bar_sign", "navy", cx, wy - 25.0, pz + 252.0, 560.0, 10.0, 48.0)
    f.b.text("bar_name", bar_name, cx, wy - 31.0, pz + 252.0, -90.0, 22.0, (255, 244, 224))
    f.b.light("bar_light", cx, wy - 80.0, pz + 220.0, 300.0, 900.0, (255, 205, 150))
    bump("cocktail windows")


def build_string_lights(f, cx, cy, pz, hw, hd):
    """Four festoon runs across the court, anchored to the side walls, wire sagging, warm bulbs
    hanging from it. (Was three runs; the one at y = cy became two at y = cy +/- 300 so it clears
    the fountain jet.)"""
    x0, x1 = cx - hw + 46.0, cx + hw - 46.0     # the coping's inner face
    span = x1 - x0
    for ly in (-hd + 550.0, -300.0, 300.0, hd - 550.0):
        y = cy + ly
        z_end, sag = pz + 285.0, 12.0
        n = 24
        for k in range(n):
            xa, xb = x0 + span * k / n, x0 + span * (k + 1) / n
            za = z_end - sag * 4.0 * (xa - x0) * (x1 - xa) / (span * span)
            zb = z_end - sag * 4.0 * (xb - x0) * (x1 - xb) / (span * span)
            f.boxc("wire", "wire", (xa + xb) / 2.0, y, (za + zb) / 2.0,
                   math.hypot(xb - xa, zb - za), 1.2, 1.2,
                   pitch=math.degrees(math.atan2(zb - za, xb - xa)))
        for ax in (x0, x1):
            f.b.box("wire_anchor", "darkmetal", ax, y, pz + 285.0, 6.0, 8.0, 8.0)
        x = x0 + 60.0
        while x <= x1 - 60.0:
            wz = z_end - sag * 4.0 * (x - x0) * (x1 - x) / (span * span)
            f.mesh("string_bulb", "bulb", x, y, wz - 14.0, mk="bulb")
            f.cyl("string_holder", "darkmetal", x, y, wz - 3.0, wz, 1.2)
            bump("string bulbs")
            x += 95.0
        bump("string runs")


def build_court(b, rng, cx, cy, pz, court_name, bar_name):
    """Queue one full courtyard into local Batch b. Raises on any internal error."""
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    f = Frame(b, 0.0, 0.0, 0.0)
    pz_top = build_platform(f, cx, cy, pz, FOOT[0], hw, hd)
    build_walls_gate(f, cx, cy, pz_top, hw, hd, court_name)
    build_fountain(f, rng, cx, cy, pz_top)
    build_cocktail_window(f, rng, cx, cy, pz_top, hd, bar_name)
    for (px, py) in ((-hw + 400.0, -hd + 350.0), (hw - 400.0, -hd + 350.0),
                     (-hw + 400.0, hd - 350.0), (hw - 400.0, hd - 350.0)):
        planter_palm(f, rng, cx + px, cy + py, pz_top, rng.uniform(750.0, 880.0))
    bistro_set(f, rng, cx - 1000.0, cy - 620.0, pz_top, umbrella=True)
    bistro_set(f, rng, cx + 1000.0, cy - 620.0, pz_top, umbrella=False)
    bistro_set(f, rng, cx - 1000.0, cy + 620.0, pz_top, umbrella=False)
    bistro_set(f, rng, cx + 1000.0, cy + 620.0, pz_top, umbrella=True)
    flower_bed(f, rng, cx - hw + 220.0, cy, pz_top, 200.0, 1500.0)
    flower_bed(f, rng, cx + hw - 220.0, cy, pz_top, 200.0, 1500.0)
    build_string_lights(f, cx, cy, pz_top, hw, hd)
    for sy_ in (-600.0, 600.0):                       # wall lanterns on the side walls
        sconce(f, cx - hw + WALL_T, cy + sy_, pz_top + 210.0, 0.0)
        sconce(f, cx + hw - WALL_T, cy + sy_, pz_top + 210.0, 180.0)
    for sx_ in (-900.0, 900.0):                       # and on the north wall either side of the bar
        sconce(f, cx + sx_, cy + hd - WALL_T, pz_top + 210.0, -90.0)


FOOT = [0.0]  # terrace footing z, set per site (module-level so build_court stays small)


# ------------------------------------------------------------------ one courtyard on one block
def try_block(b, clear, block, district, court_name, bar_name, rng):
    """Try block interiors as a courtyard site. Returns the centre or None."""
    x0, x1, y0, y1 = OP.block(block)
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    gx, gd = hw + MARGIN, hd + MARGIN
    cands = [((x0 + x1) / 2.0, (y0 + y1) / 2.0)]
    for ox in (-1200.0, 1200.0):
        for oy in (-900.0, 900.0):
            cands.append(((x0 + x1) / 2.0 + ox, (y0 + y1) / 2.0 + oy))
    for (cx, cy) in cands:
        if not (x0 + 2000.0 <= cx - gx and cx + gx <= x1 - 2000.0
                and y0 + 2000.0 <= cy - gd and cy + gd <= y1 - 2000.0):
            continue  # keep 20 m to the block line: streets, sidewalks and lamps stay clear
        pts = [(cx - hw, cy - hd), (cx + hw, cy - hd), (cx - hw, cy + hd), (cx + hw, cy + hd),
               (cx, cy), (cx - hw, cy), (cx + hw, cy), (cx, cy - hd), (cx, cy + hd)]
        zs = []
        for (qx, qy) in pts:
            z = land(clear, qx, qy)
            if z is None:
                break
            zs.append(z)
        if len(zs) != len(pts):
            continue
        if max(zs) - min(zs) > FLAT_TOL:
            continue
        gz = max(zs)
        foot = min(zs) - 100.0
        if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 1600.0,
                              what=f"palm courtyard {block} ({district})"):
            continue
        local = Batch()
        snap = dict(COUNT)
        FOOT[0] = foot
        try:
            build_court(local, rng, cx, cy, gz, court_name, bar_name)
        except Exception as e:  # noqa: BLE001
            COUNT.clear()
            COUNT.update(snap)
            log(f"courtyard FAILED on {block} ({district}), nothing from it kept: {e}\n"
                f"{traceback.format_exc()[-1200:]}")
            return None
        clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 1600.0)
        b.merge(local)
        log(f"built {court_name} on {block} ({district}) at ({cx:.0f}, {cy:.0f}, terrace {gz:.0f})")
        return (cx, cy)
    log(f"skip {block} ({district}): no interior spot with room for a courtyard")
    return None


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing asset stops the run
    load_meshes()
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    built = []                  # (district, block, cx, cy)

    for district, theme in (("south", "strip"), ("north", "uptown")):
        want = MAX_COURTS // 2
        try:
            blocks = DP.theme_blocks(theme)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            SKIPPED.append(f"{district} (no blocks)")
            continue
        have = 0
        for block in sorted(blocks, key=OP.seed):
            if have >= want or len(built) >= MAX_COURTS:
                break
            rng = random.Random(OP.seed("ppcx-" + block))
            court_name = COURT_NAMES[len(built) % len(COURT_NAMES)]
            bar_name = BAR_NAMES[len(built) % len(BAR_NAMES)]
            at = try_block(batch, clear, block, district, court_name, bar_name, rng)
            if at is not None:
                built.append((district, block, at[0], at[1]))
                have += 1
        if not have:
            SKIPPED.append(f"{district} (nothing fitted)")
            log(f"{district}: no block had room for a courtyard")
        else:
            log(f"{district}: {have} courtyard(s) placed")

    batch.flush()
    log(f"courtyards built: {len(built)}/{MAX_COURTS} " +
        (", ".join(f"{COURT_NAMES[i % len(COURT_NAMES)]} ({d} {blk})"
                   for i, (d, blk, _, _) in enumerate(built)) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    if len(built) < 2:
        log(f"ERROR: only {len(built)} courtyard(s) built; job 579 asks for palm courtyards inside "
            "the Strip and Uptown blocks (every block was tried; see the skip lines above)")


def write_log():
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-2000:]}")
try:
    write_log()
except Exception:  # noqa: BLE001
    pass
