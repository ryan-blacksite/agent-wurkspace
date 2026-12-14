"""par_street_art_alleys: street-art alleys in the Arts District and Old Town (SWARM.md job 662).

SWARM.md job table, row 662, word for word:
"| 662 | `par_street_art_alleys` | Street-art alleys in the Arts District and Old Town: murals on walls,
festoon lights over the lane, cafe tables, planters, a small gallery | `pstrx_` |
`City/Paradise/StreetArtAlleys` |  | open |"

Governing text (SWARM.md, "Paradise layer 4 (650-669, Dec 13): add-only" -- same rules as
630-649): your own prefix and folder, `city_clear.Clearance` before every piece, stand on
`clear.ground(x, y)`, skip and log where that finds nothing, invented names, no people, no
real brands, no browns on furniture, never Ryan's tower, clear of every earlier job's pieces.
Plus the city build-out rules (RULES.md): additions only, whites/greys/glass/dark metal, real
proportions. No final pass.

What it builds (label prefix pstrx_, folder City/Paradise/StreetArtAlleys; existing materials,
engine shapes and existing project meshes only, instanced one actor per part, no new assets,
nothing hidden, nothing removed except its own prefix):
- Arts District (outskirts_plan "west": 15 blocks) and Old Town (DISTRICTS_RING2 "oldtown":
  8 blocks): one alley per block where it fits, on a stone lane slab that buries the traced
  ground variation: two freestanding double-sided mural walls facing each other across the lane
  (moulded plinth, black steel posts, framed invented-art canvases on linen mats both faces,
  cap, uplight housings and lenses, a lit title plaque), festoon light spans across the lane on
  black steel posts (sagging wires, warm bulb lenses on drops), cafe tables with chairs and one
  umbrella, stone planters with soil and real shrub meshes at the lane entries, and on alternate
  blocks a small open gallery at the lane end (corner posts, back wall with framed art, glass
  sides in a stone sill, roof slab with a lit fascia sign carrying an invented gallery name,
  display plinths, one warm shadowless light).
- Every alley stays at least 800 cm inside its block line (never on asphalt: the block interior
  plus an explicit check against every plan carriageway rectangle and the River Walk keep-out),
  is checked with Clearance.is_clear over its whole footprint and height and claimed before the
  next piece, and stands on traced ground (spots with no ground, water, or too much variation
  are skipped and logged).

Photoreal pass (job 717, `pass_par_street_art_alleys`, edits this script in place, same `pstrx_`
prefix and `City/Paradise/StreetArtAlleys` folder). Every alley keeps its block and its spot; the
pieces that would not pass for a photo up close are rebuilt:
- Real project meshes instead of engine-shape furniture, from the Old Town hangout kit
  (`/Game/City/Hangout/OldTown/SM_Hotx_*`, authored at real scale with its pivot on the floor and
  facing +x): the bistro chair frame and pad, the round stone dining table (top and turned
  pedestal), the market umbrella (weighted base, ribs and canopy), the square stone planter with
  its soil and clipped shrub, the festoon post, bulb and holder, the gallery's steel top rail and
  lit name board with its brass edge, the warm glow strip, and the table dressing (plate, goblet,
  candle and dish). Every mesh is optional: a missing one is logged and that piece falls back to
  its built shape, so the script still runs on any checkout. Kit meshes get existing project
  materials (dark metal, brushed steel, glass, cream fabric, pale stone, warm bulb), never brown.
- The lane slab is a structural stone base under a field of real chamfered stone flags (the kit's
  96 cm flag, laid at a 100 cm pitch so the joints are hairlines) with the dark inlay border
  above it, instead of one flat stone top.
- Festoon spans: real turned posts scaled to the old wire height (logged), a holder and a hanging
  glass bulb per drop, and the wire in the wire material; the sag is 20 segments now (12 before).
- Cafe sets: three real bistro chairs facing the table, the table dressed with a plate, a goblet
  and a candle, and the umbrella's ribs under the canopy (the old ribs ran inside the canopy
  slab, so they never showed).
- Planters: the kit square planter on the same spot; the built fallback's floating coping ring
  (6 cm above the wall top, unsupported) is now a supported four-piece rim with the soil set
  inside it, and the shrubs vary in turn and size instead of two identical squashed spheres.
- Gallery: the glass sides sit in a stone sill with a shoe, posts, mullions and a top rail; the
  fascia carries the real lit name board with its brass edge; warm glow strips wash the soffit
  and light the display plinths from under their tops; the plinth objects stand under glass
  vitrines. The art panels butt their frames instead of running 3 cm into the back wall.
No piece moves to a new block or a new spot. Nothing is hidden, and nothing outside `pstrx_` is
touched.

Run in the live editor (PC session only, after the Arts District and Old Town districts):
    py "Scripts/par_street_art_alleys.py"
Log: par_street_art_alleys.txt next to this script. Safe to re-run: it destroys every pstrx_
actor first.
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
import outskirts_plan as OP  # noqa: E402

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "pstrx_"
FOLDER = "City/Paradise/StreetArtAlleys"

LX = "/Game/City/StreetLife/"
PD = "/Game/Bay/ParkDetail/"
PLZ = "/Game/City/Plazas/"
SFMI = "/Game/City/Storefronts/MI/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
SHOP = "/Game/City/Shops/"
ART = "/Game/Art/Gallery/Materials/"
EXT = "/Game/Materials/Exterior/"
OT = "/Game/City/Hangout/OldTown/"
# Existing materials only, first choice first. A key with no loadable path stops the run
# before anything is destroyed (RULES.md checklist item 8).
MATS = {
    "stone": [PLZ + "M_PLZ_Stone", RB + "M_RB_PathGranite"],
    "stone_dark": [PLZ + "M_PLZ_StoneDark", SFMI + "MI_SF_BlackStone"],
    "white": [PLZ + "M_PLZ_White", SFMI + "MI_SF_PaleStone"],
    "black": [LX + "M_Lifex_Black"],
    "dark_metal": [SFMI + "MI_SF_BlackMetal", PLZ + "M_PLZ_DarkMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "glass": [SFMI + "MI_SF_Glass"],
    "warmglass": [SHOP + "M_SHOP_WarmGlass", SFMI + "MI_SF_Glass"],
    "glow_warm": [SG + "M_SGN_GlowWarm"],
    "glow_white": [SG + "M_SGN_GlowWhite"],
    "lens": [LX + "M_Lifex_UplightLens", SG + "M_SGN_GlowWarm"],
    "bulb": [LX + "M_Lifex_BulbWarm", SG + "M_SGN_GlowWarm"],
    "warmstrip": [EXT + "M_Ext_WarmStrip", SG + "M_SGN_GlowWarm"],
    "shelfglow": [LX + "M_Lifex_ShelfGlow", SG + "M_SGN_GlowWarm"],
    "panel": [SG + "M_SGN_Panel", SG + "M_SGN_Black"],
    "soil": [LX + "M_Lifex_Soil", SHOP + "M_SHOP_Soil"],
    "shrub": [PLZ + "M_PLZ_Shrub", PD + "MI_ParkX_Leaf_shrub_a"],
    "umb": [LX + "M_Lifex_UmbCream", PLZ + "M_PLZ_White"],
    "frame": [ART + "MI_Art_FrameBlack", SFMI + "MI_SF_BlackMetal"],
    "art1": [ART + "MI_Art_canvas_field", SFMI + "MI_SF_ArtA"],
    "art2": [ART + "MI_Art_canvas_forms", SFMI + "MI_SF_ArtB"],
    "art3": [ART + "MI_Art_canvas_gesture", SFMI + "MI_SF_ArtC"],
    "art4": [ART + "MI_Art_line_arcs", SFMI + "MI_SF_ArtA"],
    "art5": [ART + "MI_Art_line_contour", SFMI + "MI_SF_ArtB"],
    "art6": [ART + "MI_Art_photo_ridges", SFMI + "MI_SF_ArtC"],
    "art7": [ART + "MI_Art_photo_sea_dusk", SFMI + "MI_SF_ArtB"],
    "art8": [ART + "MI_Art_photo_sea_dawn", SFMI + "MI_SF_ArtA"],
    "linen": [ART + "MI_Linen_chalk", SFMI + "MI_SF_PaleStone"],
    "artback": [ART + "MI_Art_Back", SFMI + "MI_SF_IntDark"],
    "artglass": [ART + "MI_Art_Glass", SFMI + "MI_SF_Glass"],
    "table_top": [LX + "M_Lifex_TableTop", PLZ + "M_PLZ_White"],
    "planter": [LX + "M_Lifex_PlanterStone", PLZ + "M_PLZ_Stone"],
    "brass": [SFMI + "MI_SF_BrassGold", PLZ + "M_PLZ_Steel"],
    "wire": [LX + "M_Lifex_Wire", LX + "M_Lifex_Black"],
    "pavers": [LX + "M_Lifex_PaverField", PLZ + "M_PLZ_Stone"],
    "fabric": [LX + "M_Lifex_UmbCream", PLZ + "M_PLZ_White"],
    "lamp": [LX + "M_Lifex_BulbWarm", SG + "M_SGN_GlowWarm"],
}
ART_KEYS = ["art1", "art2", "art3", "art4", "art5", "art6", "art7", "art8"]

# Existing project mesh (a real strap-leaf shrub, pivot at the soil), instanced like the boxes.
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"
MESHES = (SHRUB,)

# Real project meshes from the Old Town hangout kit (built by hang_oldtown.py; pivot on the floor,
# +x is the way each piece faces, sizes in its docstring). Every one is optional: a missing mesh is
# logged and that piece keeps its built shape. Materials are the existing ones above, never brown.
KIT = {
    "chair_frame": OT + "SM_Hotx_chair_frame",      # 44 x 42, seat 44..48, back to 89
    "chair_pad": OT + "SM_Hotx_chair_pad",
    "table_top": OT + "SM_Hotx_dining_top",          # stone disc r 58, top z 73
    "table_base": OT + "SM_Hotx_dining_base",
    "umb_pole": OT + "SM_Hotx_umb_pole",             # base r 34, pole 252, ribs under the canopy
    "umb_canopy": OT + "SM_Hotx_umb_canopy_cream",   # r 158 at z 226, r 3 at 254
    "planter": OT + "SM_Hotx_planter_sq_stone",      # 100 x 100, 60 tall
    "planter_soil": OT + "SM_Hotx_planter_sq_soil",  # z 52..57
    "planter_shrub": OT + "SM_Hotx_planter_sq_shrub",
    "fest_post": OT + "SM_Hotx_festoon_post",        # 416 tall, finial on top
    "bulb": OT + "SM_Hotx_bulb",                     # hangs below its origin, z -17..0
    "bulb_holder": OT + "SM_Hotx_bulb_holder",       # z -4..2
    "rail_top": OT + "SM_Hotx_rail_top",             # 280 along y, z 104..112
    "sign400_board": OT + "SM_Hotx_sign400_board",   # 400 along y, 56 tall, 8 thick
    "sign400_brass": OT + "SM_Hotx_sign400_brass",
    "strip_glow": OT + "SM_Hotx_strip_glow",         # 100 long, 4 wide; scale along its length
    "flag": OT + "SM_Hotx_flag",                     # 96 x 96 stone flag, 3 thick, pivot at its top
    "plate": OT + "SM_Hotx_plate",
    "goblet": OT + "SM_Hotx_goblet",
    "candle": OT + "SM_Hotx_candle",
    "candle_dish": OT + "SM_Hotx_candle_dish",
}
KM = {}      # kit key -> loaded mesh asset
KD = {}      # kit key -> (size x, size y, size z, top z) from the mesh's own bounds
KS = {}      # kit key -> scale where a piece has to fit an old footprint

# Invented names only (never a real gallery or artwork title).
MURAL_TITLES = ["CHROMATIC DRIFT", "HARBOUR STATIC", "GARDEN OF SIGNALS", "SLOW PARADE",
                "TIDAL ALPHABET", "VELVET GRID", "OPAL HOURS", "COMMON ORCHARD"]
GALLERY_NAMES = ["THE QUIET WALL", "HALCYON GALLERY", "MERIDIAN ART KIOSK", "OPAL FRAME GALLERY",
                 "PAPER HARBOUR GALLERY", "STUDIO LUMEN", "CINDER & CO. GALLERY", "THE VELLUM ROOM"]

DISTRICTS = ["west", "oldtown"]
BLOCK_MARGIN = 800.0       # every footprint stays this far inside the block line (off street)
ROAD_PAD = 100.0           # footprints must also clear every carriageway rectangle by this
MAX_LIGHTS = 12

LOG = []
COUNT = {}
BUILT_BLOCKS = []
SKIPPED_BLOCKS = []
SEQ = {"text": 0, "light": 0}
GAL_SEQ = [0]
M = {}
_capped = [False]
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

# Every carriageway rectangle in the plan (downtown, outskirts, ring 2, ring 3): an alley
# must not overlap any of them, grown by ROAD_PAD. Belt and braces on top of staying inside
# a block (blocks already exclude streets and sidewalks).
ROADS = (list(CP.AVENUES) + list(CP.CROSS_STREETS) + [CP.PASEO_ROAD, OP.PASEO_NORTH]
         + list(OP.NEW_AVENUES) + list(OP.NEW_CROSS_STREETS)
         + list(OP.RING2_AVENUES) + list(OP.RING2_CROSS_STREETS)
         + list(OP.RING3_AVENUES) + list(OP.RING3_CROSS_STREETS))

# Alley candidates, block-local (block centre 0,0; +/-4500 is the block line): centre spots
# with the lane along local y (yaw 0) or along local x (yaw 90), tried in shuffled order.
ALLEY_SPOTS = [(0.0, 0.0, 0.0), (0.0, 0.0, 90.0),
               (-1400.0, -1400.0, 0.0), (1400.0, 1400.0, 0.0),
               (-1400.0, 1400.0, 90.0), (1400.0, -1400.0, 90.0),
               (1400.0, 0.0, 0.0), (-1400.0, 0.0, 90.0)]

# Alley dimensions (local frame: lane along local y, gallery at the +y end on gallery blocks).
LANE_W = 760.0             # lane slab width (x)
LANE_HALF = 1300.0         # lane slab half length without a gallery (y)
GAL_DEPTH = 850.0          # extra slab length when a gallery is built at the +y end
WALL_X = 300.0             # mural wall centres, either side of the lane
TABLE_YS = (-650.0, 650.0)
FEST_Y = (-1150.0, -450.0, 450.0, 1150.0)


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


_NOTED = set()


def note_once(key, msg):
    """Log a layout change once, however many alleys hit it."""
    if key not in _NOTED:
        _NOTED.add(key)
        log(msg)


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only, first choice first. A missing key stops the run before
    anything is destroyed (RULES.md checklist item 8)."""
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
    for path in MESHES:
        if not eal.does_asset_exist(path):
            raise RuntimeError(f"required mesh missing: {path}")
    log(f"materials: {len(M)} existing assets loaded, none created; {len(MESHES)} project meshes present")


def load_kit():
    """Load the real kit meshes and read their own sizes. A missing mesh is logged and its built
    fallback is used; it never stops the run."""
    for key, path in KIT.items():
        if not eal.does_asset_exist(path):
            log(f"kit mesh {key}: {path} missing; the built fallback is used")
            continue
        mesh = unreal.load_asset(path)
        if mesh is None:
            log(f"kit mesh {key}: {path} did not load; the built fallback is used")
            continue
        KM[key] = mesh
        try:
            bb = mesh.get_bounding_box()
            KD[key] = (bb.max.x - bb.min.x, bb.max.y - bb.min.y, bb.max.z - bb.min.z, bb.max.z)
        except Exception as e:  # noqa: BLE001
            log(f"kit mesh {key}: bounds not read ({e}); placed at scale 1")
    if "fest_post" in KD and KD["fest_post"][2] > 0.0:
        KS["fest_post"] = (430.0 / KD["fest_post"][2])   # the old wire height above the slab
    log("kit meshes: " + (", ".join(sorted(KM)) or "none") +
        ("; festoon post scale %.3f" % KS["fest_post"] if "fest_post" in KS else ""))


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
    if mat is not None:                     # a real project mesh keeps its own material
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM
    for _m in comp.get_materials():                                   # Map Check: ISM use flagged, or it warns
        if _m is None:
            continue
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


NO_SHADOW = ("glow", "lens", "glass", "strip", "wire", "bulb", "lamp")   # emissive and thin pieces cast no shadow


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A piece builds into its own Batch, merged only
    when the whole piece succeeds."""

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

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A cylinder centred on x, y, z, its axis along local z before the turn."""
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, label, mesh_path, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, s=1.0, sy=None, sz=None, mk=None):
        """An instance of an existing project mesh, scaled from its native size. mk overrides its
        material (many saved meshes only carry a stand-in slot); None keeps the mesh's own."""
        if mesh_path is None:
            return
        sy = s if sy is None else sy
        sz = s if sz is None else sz
        if min(s, sy, sz) <= 0.0:
            return
        self._put(label, mesh_path, mk, xform(x, y, z, yaw, pitch, roll, s, sy, sz))

    def bar(self, label, mk, p0, p1, w, h=None):
        """A straight square-section bar from world point p0 to p1 (positive pitch raises local +x)."""
        h = w if h is None else h
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 0.5 or min(w, h) < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
        self._put(label, CUBE, mk, xform((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2, yaw,
                                         pitch, 0.0, ln / 100.0, w / 100.0, h / 100.0))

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
        for (label, mesh, mk), ts in sorted(self.q.items(), key=lambda kv: (kv[0][0], kv[0][1], kv[0][2] or "")):
            shadow = not any(w in (mk or "") for w in NO_SHADOW)
            ism_actor(f"{label}_{mk or 'own'}_{mesh.rsplit('/', 1)[-1]}", mesh, M.get(mk), ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces."""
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


def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


class Frame:
    """A local frame: lx forward, ly left, z up from oz. Parts take z0..z1 (bottom and top)."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw)

    def cyl(self, label, mk, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def mesh(self, label, mesh_path, lx, ly, zc, yaw=0.0, pitch=0.0, roll=0.0, s=1.0, sy=None, sz=None, mk=None):
        x, y = self.world(lx, ly)
        self.b.mesh(label, mesh_path, x, y, self.oz + zc, self.yaw + yaw, pitch, roll, s, sy, sz, mk)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


# ------------------------------------------------------------------ spot gates
def land(clear, x, y):
    """Top z of the land at x, y: clear.ground, but None over water (or no ground)."""
    z = clear.ground(x, y)
    if z is None or abs(z - CP.WATER_Z) <= 5.0:
        return None
    return z


def keepout(x, y):
    """True when x, y is inside the River Walk keep-out (never build there)."""
    if RWK is None:
        return False
    try:
        return bool(RWK.rw_keepout(x, y))
    except Exception:  # noqa: BLE001
        return False


def on_road(x0, x1, y0, y1):
    """True when the rect (grown by ROAD_PAD) overlaps any plan carriageway rectangle."""
    for (rx0, rx1, ry0, ry1) in ROADS:
        if x0 - ROAD_PAD < rx1 and rx0 - ROAD_PAD < x1 and y0 - ROAD_PAD < ry1 and ry0 - ROAD_PAD < y1:
            return True
    return False


def spot_gate(brect, x0, x1, y0, y1, what):
    """Cheapest rejects first: footprint inside its block by BLOCK_MARGIN, clear of every road
    rectangle, and clear of the River Walk keep-out at its corners, edge midpoints and centre."""
    if x0 < brect[0] + BLOCK_MARGIN or x1 > brect[1] - BLOCK_MARGIN \
            or y0 < brect[2] + BLOCK_MARGIN or y1 > brect[3] - BLOCK_MARGIN:
        log(f"skip {what}: footprint outside its block margin")
        return False
    if on_road(x0, x1, y0, y1):
        log(f"skip {what}: footprint overlaps a road rectangle")
        return False
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    for (px, py) in ((x0, y0), (x0, y1), (x1, y0), (x1, y1), (cx, cy),
                     (cx, y0), (cx, y1), (x0, cy), (x1, cy)):
        if keepout(px, py):
            log(f"skip {what}: inside the River Walk keep-out")
            return False
    return True


# ------------------------------------------------------------------ small parts
def build_mural_wall(b, cx, cy, oz, yaw, panel_keys, title, face_yaw):
    """A freestanding double-sided mural wall: long axis local ly, faces +/-local lx. Moulded
    three-course plinth, black steel posts and rails with a black backing panel, framed canvas
    panels with linen mats 4 cm proud of the frame faces, uplight housings with lenses, a title
    plaque on the lane face, and a moulded cap with a drip edge."""
    w = len(panel_keys) * 200.0 + 60.0
    mf = Frame(b, cx, cy, oz, yaw)
    mf.box("wall_foot", "stone_dark", 0.0, 0.0, 0.0, 8.0, 116.0, w + 30.0)
    mf.box("wall_base", "stone", 0.0, 0.0, 8.0, 52.0, 122.0, w + 34.0)
    mf.box("wall_basecap", "white", 0.0, 0.0, 52.0, 62.0, 128.0, w + 40.0)
    mf.box("wall_back", "black", 0.0, 0.0, 74.0, 330.0, 10.0, w - 80.0)
    for s in (-1.0, 1.0):
        mf.box("wall_post", "black", 0.0, s * (w / 2.0 - 17.0), 62.0, 350.0, 60.0, 34.0)
    mf.box("wall_rail", "black", 0.0, 0.0, 62.0, 74.0, 44.0, w - 20.0)
    mf.box("wall_rail", "black", 0.0, 0.0, 330.0, 350.0, 44.0, w - 20.0)
    mf.box("wall_trim", "black", 0.0, 0.0, 342.0, 350.0, 50.0, w - 12.0)
    mf.box("wall_cap_under", "stone_dark", 0.0, 0.0, 350.0, 356.0, 70.0, w + 10.0)
    mf.box("wall_cap", "stone", 0.0, 0.0, 356.0, 364.0, 78.0, w + 18.0)
    mf.box("wall_cap_top", "white", 0.0, 0.0, 364.0, 366.0, 72.0, w + 12.0)
    for i, art in enumerate(panel_keys):
        y = -((len(panel_keys) - 1) * 200.0) / 2.0 + i * 200.0
        mf.box("wall_frame", "frame", 0.0, y, 74.0, 330.0, 26.0, 190.0)
        for s in (-1.0, 1.0):
            mf.box("wall_mat", "linen", s * 13.5, y, 77.0, 327.0, 1.0, 186.0)
            mf.box("wall_canvas", art, s * 15.5, y, 80.0, 324.0, 3.0, 178.0)
            mf.box("wall_uplight_housing", "black", s * 40.0, y, 62.0, 65.0, 34.0, 48.0)
            mf.box("wall_uplight", "lens", s * 40.0, y, 65.0, 67.0, 26.0, 40.0)
    # title plaque on the lane face (local +lx when face_yaw says so, else -lx)
    s = 1.0 if face_yaw else -1.0
    mf.box("wall_plaque", "panel", s * 62.0, 0.0, 18.0, 50.0, 4.0, 200.0)
    mf.box("wall_plaqueface", "white", s * 64.0, 0.0, 20.0, 48.0, 1.0, 190.0)
    if title:
        mf.text("wall_title", title, s * 65.5, 0.0, 33.0, 16.0, (30, 30, 32),
                yaw=0.0 if s > 0.0 else 180.0)
    bump("mural walls")


def build_festoon(b, cx, cy, oz, yaw, top):
    """Four festoon spans across the lane at FEST_Y: turned steel posts inside the slab edges,
    a sagging wire per span, warm glass bulbs on holders every ~80 cm. The real kit post is scaled
    to the old wire height (logged); without it the built post stays."""
    for fy in FEST_Y:
        for s in (-1.0, 1.0):
            px, py = rel(cx, cy, yaw, s * (LANE_W / 2.0 - 80.0), fy)
            if "fest_post" in KM:
                b.mesh("fest_post", KM["fest_post"], px, py, oz, yaw=yaw,
                       sz=KS.get("fest_post", 1.0))
                b.box("fest_post_base", "stone_dark", px, py, oz - 3.0, 46.0, 46.0, 6.0, yaw)
            else:
                b.box("fest_post_base", "stone_dark", px, py, oz - 2.0, 40.0, 40.0, 8.0, yaw)
                b.cyl("fest_post", "black", px, py, (oz + 2.0 + top) / 2.0, top - oz - 2.0, 6.0, yaw)
                b.cyl("fest_collar", "steel", px, py, top - 24.0, 12.0, 8.0, yaw)
                b.box("fest_cap", "black", px, py, top + 4.0, 16.0, 16.0, 8.0, yaw)
    for fy in FEST_Y:
        x0, y0 = rel(cx, cy, yaw, -(LANE_W / 2.0 - 80.0), fy)
        x1, y1 = rel(cx, cy, yaw, (LANE_W / 2.0 - 80.0), fy)
        span = math.hypot(x1 - x0, y1 - y0)
        nseg = 20
        sag = 70.0
        pts = []
        for k in range(nseg + 1):
            t = k / nseg
            px = x0 + (x1 - x0) * t
            py = y0 + (y1 - y0) * t
            pz = top - sag * 4.0 * t * (1.0 - t)
            pts.append((px, py, pz))
        for k in range(nseg):
            b.bar("fest_wire", "wire", pts[k], pts[k + 1], 1.2)
        nbulb = max(2, int(span / 80.0))
        for i in range(1, nbulb):
            t = i / nbulb
            px = x0 + (x1 - x0) * t
            py = y0 + (y1 - y0) * t
            pz = top - sag * 4.0 * t * (1.0 - t)
            if "bulb" in KM and "bulb_holder" in KM:
                b.mesh("fest_holder", KM["bulb_holder"], px, py, pz, yaw=yaw, mk="dark_metal")
                b.mesh("fest_bulb", KM["bulb"], px, py, pz - 4.0, yaw=yaw, mk="bulb")
            else:
                b.bar("fest_drop", "black", (px, py, pz), (px, py, pz - 16.0), 1.0)
                b.box("fest_bulb", "bulb", px, py, pz - 21.0, 7.0, 7.0, 10.0)
    bump("festoon spans", 4)


def build_cafe_set(b, cx, cy, oz, yaw, with_umbrella):
    """A round cafe table with three bistro chairs on the lane slab (oz is the slab top). Real kit
    table, chairs, umbrella and dressing where they load; the built shapes stay as fallbacks."""
    cf = Frame(b, cx, cy, oz, yaw)
    top_z = 77.0
    if "table_top" in KM and "table_base" in KM:
        b.mesh("cafe_top", KM["table_top"], cx, cy, oz, yaw=yaw, mk="table_top")
        b.mesh("cafe_base", KM["table_base"], cx, cy, oz, yaw=yaw, mk="dark_metal")
        top_z = KD.get("table_top", (0.0, 0.0, 0.0, 73.0))[3]
        note_once("chair_ring", "cafe chairs: ring radius 92 cm around the kit table (was 85 round the "
                                "built 90 cm top); the table centre did not move")
    else:
        cf.cyl("cafe_base", "dark_metal", 0.0, 0.0, 0.0, 5.0, 30.0)
        cf.cyl("cafe_ped", "dark_metal", 0.0, 0.0, 5.0, 72.0, 4.5)
        cf.cyl("cafe_top", "white", 0.0, 0.0, 72.0, 77.0, 45.0)
    # table dressing: a plate, a goblet and a candle on its dish
    dx, dy = rel(cx, cy, yaw, 8.0, -20.0)
    px, py = rel(cx, cy, yaw, -18.0, -8.0)
    gx, gy = rel(cx, cy, yaw, 16.0, 14.0)
    b.mesh("cafe_plate", KM.get("plate"), px, py, oz + top_z - 2.0, yaw=yaw, mk="white")
    b.mesh("cafe_goblet", KM.get("goblet"), gx, gy, oz + top_z, yaw=yaw, mk="glass")
    b.mesh("cafe_dish", KM.get("candle_dish"), dx, dy, oz + top_z, yaw=yaw, mk="dark_metal")
    b.mesh("cafe_candle", KM.get("candle"), dx, dy, oz + top_z, yaw=yaw, mk="lamp")
    for k in range(3):
        a = yaw + 90.0 + k * 120.0
        r = math.radians(a)
        # chair faces the table: seat front edge toward the table centre
        sx, sy = cx + math.cos(r) * 92.0, cy + math.sin(r) * 92.0
        fa = math.degrees(math.atan2(-math.sin(r), -math.cos(r)))
        if "chair_frame" in KM:
            b.mesh("cafe_chair", KM["chair_frame"], sx, sy, oz, yaw=fa, mk="dark_metal")
            b.mesh("cafe_pad", KM.get("chair_pad"), sx, sy, oz, yaw=fa, mk="fabric")
        else:
            b.box("cafe_seat", "white", sx, sy, oz + 44.0, 45.0, 45.0, 5.0, fa)
            bx = sx + math.cos(math.radians(fa + 180.0)) * 20.0
            by = sy + math.sin(math.radians(fa + 180.0)) * 20.0
            b.box("cafe_back", "black", bx, by, oz + 49.0, 5.0, 45.0, 45.0, fa)
            for (ox, oy) in ((-18.0, -18.0), (18.0, -18.0), (-18.0, 18.0), (18.0, 18.0)):
                lx = math.cos(math.radians(fa)) * ox - math.sin(math.radians(fa)) * oy
                ly = math.sin(math.radians(fa)) * ox + math.cos(math.radians(fa)) * oy
                b.box("cafe_leg", "black", sx + lx, sy + ly, oz + 22.0, 5.0, 5.0, 44.0, fa)
    if with_umbrella:
        if "umb_pole" in KM and "umb_canopy" in KM:
            b.mesh("cafe_umb_pole", KM["umb_pole"], cx, cy, oz, yaw=yaw, mk="dark_metal")
            b.mesh("cafe_umb_canopy", KM["umb_canopy"], cx, cy, oz, yaw=yaw, mk="umb")
        else:
            cf.cyl("cafe_umb_pole", "dark_metal", 0.0, 0.0, 0.0, 250.0, 3.0)
            cf.cyl("cafe_umb_canopy", "umb", 0.0, 0.0, 240.0, 248.0, 115.0)
            for k in range(8):                       # canopy ribs under the fabric, closed joints
                ra = math.radians(k * 45.0)
                ex, ey = math.cos(ra) * 108.0, math.sin(ra) * 108.0
                wx0, wy0 = cf.world(0.0, 0.0)
                wx1, wy1 = cf.world(ex, ey)
                b.bar("cafe_umb_rib", "dark_metal", (wx0, wy0, oz + 238.0), (wx1, wy1, oz + 232.0), 2.0)
            cf.cyl("cafe_umb_finial", "dark_metal", 0.0, 0.0, 248.0, 258.0, 2.5)
            cf.ell("cafe_umb_tip", "dark_metal", 0.0, 0.0, 260.0, 5.0, 5.0, 5.0)
    bump("cafe sets")


def build_planter(b, cx, cy, gz, yaw):
    """A stone planter standing on traced ground gz: the kit's square stone planter with its soil
    and clipped shrub where it loads; else walls with a supported coping rim, soil set inside the
    walls, and varied real shrub meshes (pivot at the soil), not squashed spheres."""
    if "planter" in KM:
        b.mesh("planter_stone", KM["planter"], cx, cy, gz, yaw=yaw, mk="planter")
        b.mesh("planter_soil", KM.get("planter_soil"), cx, cy, gz, yaw=yaw, mk="soil")
        b.mesh("planter_shrub", KM.get("planter_shrub"), cx, cy, gz, yaw=yaw, mk="shrub")
        bump("planters")
        return
    f = Frame(b, cx, cy, gz - 6.0, yaw)
    f.box("planter_wall", "stone", 0.0, 0.0, 0.0, 46.0, 120.0, 60.0)
    for sx in (-1.0, 1.0):
        f.box("planter_cap", "stone_dark", sx * 61.5, 0.0, 46.0, 52.0, 5.0, 68.0)
    for sy in (-1.0, 1.0):
        f.box("planter_cap", "stone_dark", 0.0, sy * 31.5, 46.0, 52.0, 118.0, 5.0)
    f.box("planter_soil", "soil", 0.0, 0.0, 40.0, 47.0, 108.0, 48.0)
    for i, (dy, s) in enumerate(((-14.0, 0.55), (14.0, 0.42))):
        f.mesh("planter_shrub", SHRUB, 0.0, dy, 47.0, yaw=20.0 * i - 10.0, s=s)
    bump("planters")


def build_gallery(b, cx, cy, oz, yaw, name, panel_keys):
    """A small open gallery at the lane end (oz is the slab top), front facing local -ly
    toward the lane: corner posts, a back wall with framed art on linen mats, glass sides set
    in a stone sill with a dark shoe, mullions and a steel top rail, a roof slab with a lit
    fascia sign carrying the invented gallery name, two glass display vitrines, warm glow
    strips under the soffit, and one warm shadowless light."""
    gf = Frame(b, cx, cy, oz, yaw)
    for lx_ in (210.0, -210.0):
        for ly_ in (170.0, -170.0):
            gf.box("gal_foot", "stone_dark", lx_, ly_, 0.0, 16.0, 36.0, 36.0)
            gf.box("gal_post", "black", lx_, ly_, 16.0, 300.0, 14.0, 14.0)
    # back wall (+ly side): art panel between the posts, wainscot and rail butted to it
    gf.box("gal_back", "artback", 0.0, 160.0, 14.0, 300.0, 406.0, 6.0)
    gf.box("gal_backlow", "white", 0.0, 150.0, 0.0, 104.0, 406.0, 14.0)
    gf.box("gal_backrail", "black", 0.0, 147.0, 104.0, 114.0, 406.0, 20.0)
    for i, art in enumerate(panel_keys):
        lx_ = -105.0 + i * 210.0
        gf.box("gal_frame", "frame", lx_, 147.0, 114.0, 272.0, 130.0, 20.0)
        gf.box("gal_mat", "linen", lx_, 136.5, 120.0, 266.0, 122.0, 1.0)
        gf.box("gal_canvas", art, lx_, 134.5, 122.0, 264.0, 118.0, 3.0)
        gf.box("gal_label", "white", lx_, 136.5, 106.0, 110.0, 26.0, 1.0)
    # glass sides: stone sill between the feet, a dark shoe, glass between the posts, mullions,
    # and a steel top rail (the kit's, scaled to the opening)
    for s in (-1.0, 1.0):
        gf.box("gal_sill", "stone", s * 210.0, 0.0, 0.0, 14.0, 10.0, 304.0)
        gf.box("gal_shoe", "dark_metal", s * 210.0, 0.0, 14.0, 18.0, 8.0, 304.0)
        gf.box("gal_glass", "artglass", s * 210.0, 0.0, 18.0, 250.0, 2.0, 326.0)
        for my in (-100.0, 0.0, 100.0):
            gf.box("gal_mullion", "black", s * 210.0, my, 18.0, 250.0, 8.0, 6.0)
        if "rail_top" in KM and KD.get("rail_top", (0.0, 0.0, 0.0, 0.0))[1] > 0.0:
            gf.mesh("gal_toprail", KM["rail_top"], s * 210.0, 0.0, 146.0, yaw=0.0,
                    sy=326.0 / KD["rail_top"][1], mk="steel")
        else:
            gf.box("gal_glassrail", "black", s * 210.0, 0.0, 250.0, 258.0, 10.0, 326.0)
    # roof: pale slab over a black fascia band with under-strips and the lit name sign
    gf.box("gal_soffit", "white", 0.0, 0.0, 296.0, 298.0, 460.0, 380.0)
    gf.box("gal_roof", "white", 0.0, 0.0, 300.0, 312.0, 480.0, 400.0)
    gf.box("gal_roofcap", "stone", 0.0, 0.0, 312.0, 314.0, 472.0, 392.0)
    for s in (-1.0, 1.0):
        gf.box("gal_fascia", "black", s * 235.0, 0.0, 278.0, 300.0, 10.0, 400.0)
    gf.box("gal_fascia", "black", 0.0, -195.0, 278.0, 300.0, 460.0, 10.0)
    gf.box("gal_fascia", "black", 0.0, 195.0, 278.0, 300.0, 460.0, 10.0)
    gf.box("gal_strip", "glow_warm", 0.0, -196.0, 274.0, 278.0, 340.0, 6.0)
    sign_y = -202.0
    if "sign400_board" in KM and KD.get("sign400_board", (0.0, 0.0, 0.0, 0.0))[2] > 0.0:
        ss = 18.0 / KD["sign400_board"][2]
        gf.mesh("gal_signboard", KM["sign400_board"], 0.0, sign_y, 289.0, yaw=-90.0, sz=ss, mk="black")
        gf.mesh("gal_signbrass", KM.get("sign400_brass"), 0.0, sign_y, 289.0, yaw=-90.0, sz=ss, mk="brass")
    else:
        gf.box("gal_signface", "glow_white", 0.0, -200.5, 280.0, 298.0, 300.0, 3.0)
    gf.text("gal_name", name, 0.0, sign_y - 4.5, 289.0, 13.0, (255, 236, 205), yaw=-90.0)
    gf.mesh("gal_wallglow", KM.get("strip_glow"), 0.0, 156.0, 290.0, s=3.8, mk="glow_warm")
    # warm soffit wash strips (front and both sides, recessed under the soffit)
    for (lx_, ly_, ln_, yy) in ((0.0, -160.0, 380.0, 0.0), (-195.0, 0.0, 340.0, 90.0),
                                (195.0, 0.0, 340.0, 90.0)):
        gf.mesh("gal_soffitglow", KM.get("strip_glow"), lx_, ly_, 295.0, yaw=yy,
                s=ln_ / 100.0, mk="glow_warm")
    # display plinths facing the back-wall art, each object under a glass vitrine
    for lx_, kind in ((-110.0, 0), (110.0, 1)):
        pf = gf.sub(lx_, -40.0)
        pf.box("gal_plinth", "white", 0.0, 0.0, 0.0, 92.0, 60.0, 60.0)
        pf.box("gal_plinth_top", "stone_dark", 0.0, 0.0, 92.0, 98.0, 72.0, 72.0)
        pf.mesh("gal_plinthglow", KM.get("strip_glow"), 0.0, -31.0, 91.0, yaw=0.0,
                s=0.6, mk="glow_warm")
        if kind == 0:
            pf.box("gal_object", "steel", 0.0, 0.0, 98.0, 140.0, 8.0, 30.0, yaw=20.0)
        else:
            pf.cyl("gal_stem", "steel", 0.0, 0.0, 98.0, 112.0, 6.0)
            pf.ell("gal_orb", "glow_warm", 0.0, 0.0, 126.0, 14.0, 14.0, 14.0)
        for sx in (-1.0, 1.0):
            pf.box("gal_vitrine", "glass", sx * 31.0, 0.0, 98.0, 150.0, 1.0, 62.0)
        for sy in (-1.0, 1.0):
            pf.box("gal_vitrine", "glass", 0.0, sy * 31.0, 98.0, 150.0, 62.0, 1.0)
        pf.box("gal_vitrine_top", "glass", 0.0, 0.0, 150.0, 151.0, 63.0, 63.0)
        pf.box("gal_vitrine_cap", "dark_metal", 0.0, 0.0, 151.0, 154.0, 66.0, 66.0)
    gf.light("gal_light", 0.0, -40.0, 272.0, 180.0, 900.0)
    bump("galleries")


# ------------------------------------------------------------------ alley attempt
def attempt_alley(bt, clear, block, brect, cx, cy, yaw, rng, idx):
    """Try one alley at block-local... (cx, cy world) turned yaw. The whole footprint (lane
    slab plus gallery when this block gets one) is checked and claimed as one box, then built
    into a sub-batch. Returns the piece list, or None when the spot fails."""
    with_gallery = (idx % 2 == 0)
    lane_d = 2 * LANE_HALF + (GAL_DEPTH if with_gallery else 0.0)
    lane_cy = (GAL_DEPTH / 2.0) if with_gallery else 0.0
    # world-space footprint of the slab plus a 100 cm claim rim
    x0, x1, y0, y1 = rect_bounds(cx, cy, LANE_W + 200.0, lane_d + 200.0, yaw)
    tag = f"{block} alley"
    if not spot_gate(brect, x0, x1, y0, y1, tag):
        return None
    # ground over the slab: 5 samples across, 5-7 along (frame-local y runs -LANE_HALF
    # to LANE_HALF + GAL_DEPTH, since the slab centre sits at local lane_cy)
    sample_lys = [-LANE_HALF, -LANE_HALF / 2.0, 0.0, LANE_HALF / 2.0, LANE_HALF]
    if with_gallery:
        sample_lys += [LANE_HALF + GAL_DEPTH / 2.0, LANE_HALF + GAL_DEPTH - 100.0]
    zs = []
    for lx in (-LANE_W / 2.0, -LANE_W / 4.0, 0.0, LANE_W / 4.0, LANE_W / 2.0):
        for ly in sample_lys:
            wx, wy = rel(cx, cy, yaw, lx, ly)
            z = land(clear, wx, wy)
            if z is None:
                log(f"skip {tag}: no land under the slab")
                return None
            zs.append(z)
    if max(zs) - min(zs) > 80.0:
        log(f"skip {tag}: ground varies {max(zs) - min(zs):.0f} cm over the slab (limit 80)")
        return None
    base, slab_top = min(zs) - 16.0, max(zs) + 6.0
    fest_top = slab_top + 430.0
    gal_top = slab_top + 322.0 if with_gallery else fest_top
    claim_top = max(gal_top, fest_top + 20.0) + 60.0
    if not clear.is_clear(x0, x1, y0, y1, base, claim_top, what=tag):
        return None
    clear.claim(x0, x1, y0, y1, base, claim_top)
    sub = Batch()
    snap = dict(COUNT)
    try:
        af = Frame(sub, cx, cy, slab_top, yaw)
        # lane slab, a flag field on it and the darker inlay border (each on its own height:
        # no shared faces) - the field butts the border's inner edge
        af.box("alley_slab", "stone", 0.0, lane_cy, base - slab_top, 0.0, LANE_W, lane_d)
        if "flag" in KM and KD.get("flag", (0.0, 0.0, 0.0, 0.0))[0] > 1.0:
            fw = KD["flag"][0]
            fs = 100.0 / fw                                  # 100 cm pitch: hairline joints
            nx = 6
            ny = max(1, int((lane_d - 60.0) // 100.0))
            for ix in range(nx):
                for iy in range(ny):
                    af.mesh("alley_flag", KM["flag"], (ix - (nx - 1) / 2.0) * 100.0,
                            lane_cy + (iy - (ny - 1) / 2.0) * 100.0, 0.6, s=fs, mk="pavers")
        else:
            af.box("alley_pavers", "pavers", 0.0, lane_cy, 0.0, 0.6, LANE_W - 100.0, lane_d - 40.0)
        for s in (-1.0, 1.0):
            af.box("alley_inlay", "stone_dark", s * (LANE_W / 2.0 - 55.0), lane_cy,
                   0.0, 2.0, 50.0, lane_d - 20.0)
        note_once("inlay", "lane inlay border moved 25 cm inboard (300..350) so it butts the flag field")
        # mural walls facing each other across the lane
        for s, face in ((-1.0, True), (1.0, False)):
            wx, wy = rel(cx, cy, yaw, s * WALL_X, 0.0)
            build_mural_wall(sub, wx, wy, slab_top - 16.0, yaw,
                             rng.sample(ART_KEYS, 2), MURAL_TITLES[idx % len(MURAL_TITLES)], face)
        # festoon spans over the lane
        build_festoon(sub, cx, cy, slab_top, yaw, fest_top)
        # cafe tables along the lane (umbrella on the first), standing on the slab
        for k, ty in enumerate(TABLE_YS):
            wx, wy = rel(cx, cy, yaw, 0.0, ty)
            build_cafe_set(sub, wx, wy, slab_top, yaw + k * 40.0, k == 0)
        # planters flanking both lane entries, feet embedded in the slab
        for sx in (-1.0, 1.0):
            for sy in (-1.0, 1.0):
                wx, wy = rel(cx, cy, yaw, sx * (LANE_W / 2.0 - 160.0), sy * (LANE_HALF - 60.0))
                build_planter(sub, wx, wy, slab_top, yaw)
        # small gallery at the +y end on alternate blocks, front facing the lane
        if with_gallery:
            wx, wy = rel(cx, cy, yaw, 0.0, LANE_HALF + GAL_DEPTH / 2.0 - 60.0)
            name = GALLERY_NAMES[GAL_SEQ[0] % len(GALLERY_NAMES)]
            build_gallery(sub, wx, wy, slab_top, yaw, name, rng.sample(ART_KEYS, 2))
            GAL_SEQ[0] += 1
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"skip {tag}: builder failed ({e}); its pieces were dropped")
        return None
    bt.merge(sub)
    pieces = ["lane slab", "2 mural walls", "festoon spans", "2 cafe sets", "4 planters"]
    if with_gallery:
        pieces.append("gallery")
    return pieces


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run
    load_kit()                  # optional real meshes; a missing one only drops its piece to its built shape
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    alley_idx = 0
    for district in DISTRICTS:
        try:
            blocks = OP.district_blocks(district)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            SKIPPED_BLOCKS.append(f"{district} (no blocks)")
            continue
        log(f"district {district}: {len(blocks)} blocks ({', '.join(blocks)})")
        for block in blocks:
            brect = OP.block(block)
            rng = random.Random(OP.seed(block))
            pieces = None
            try:
                spots = list(ALLEY_SPOTS)
                rng.shuffle(spots)
                bcx, bcy = (brect[0] + brect[1]) / 2.0, (brect[2] + brect[3]) / 2.0
                for (lx, ly, yaw) in spots:
                    pieces = attempt_alley(batch, clear, block, brect, bcx + lx, bcy + ly,
                                           yaw, rng, alley_idx)
                    if pieces is not None:
                        break
            except Exception as e:  # noqa: BLE001
                log(f"ERROR on {block} ({district}): {e}\n{traceback.format_exc()[-1500:]}")
                pieces = None
            alley_idx += 1
            if pieces:
                BUILT_BLOCKS.append(block)
                log(f"{block} ({district}): built {', '.join(pieces)}")
            else:
                SKIPPED_BLOCKS.append(block)
                log(f"{block} ({district}): nothing fitted, block left empty")
    batch.flush()
    log(f"blocks built: {len(BUILT_BLOCKS)}; blocks with nothing fitted: "
        + (", ".join(SKIPPED_BLOCKS) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log(f"spots not clear: {clear.skipped}")
    log("nothing hidden, nothing moved, nothing removed except %s actors from the previous run" % P)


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
