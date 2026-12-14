"""par_surf_shacks (SWARM.md job 646; photoreal pass job 685, pass_par_surf_shacks; label prefix
psrfx_, folder City/Paradise/SurfShacks): Surf rental shacks on the beaches: a timber shack
with boards in racks, a wetsuit rail, a shower post, a juice window, a shade deck.

Ryan (Dec 13, utopia rule, word for word): "We need to remember this needs to be utopia. Tons of
places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!). Dubai + Vegas +
Miami + bougie Chicago + Rodeo drive + Hawaii paradise ... all loaded with places to hang out and
enjoy the ambiance of that place while talking to others. This is a virtual world!"
Ryan (Dec 13, beaches, word for word): "Get some nice beaches with all kinds of nice beach side
pools with bars in the pools and seating area's and gazebos and cabanas and that nice shit on
the beaches."
Job row, word for word: "Surf rental shacks on the beaches: a timber shack with boards in racks,
a wetsuit rail, a shower post, a juice window, a shade deck | psrfx_ |
City/Paradise/SurfShacks |  | open"

Governing rules (SWARM.md "City build-out", "Outside cleanup", "Wave 2 (Dec 12 night)", the
beach/hangout layers 265-289, 318-323 and the Dec 13 pass layer 670-716): the Wave 2 model rule
with the second-pass self-review in RULES.md, and the Detail and props pass rule (jobs 94-111):
edit the existing script in place (same prefix, same folder): real meshes instead of engine
cubes, real thickness and materials, lit glass, no browns, no people. Keep what it places where
it places it unless something is plainly wrong; log any move. The look for all of them: modern
Dubai-style downtown, whites, light and mid greys, glass, brushed and dark metal, dark greys and
blacks, no browns. Additions only, never move/replace/hide/delete anything built, every spot
checked with Scripts/city_clear.py, scripts only, no big files. Each place is somewhere people
gather and talk: seating, a bar (the juice window) with lit bottles, warm light (festoon bulbs,
a few shadowless point lights per site), shade (sail + roof), planting (shrub pots), a lit
invented-name sign. No people, no real brands. Every RULES.md pass holds (bug pass, cleanup
pass, photoreal bar, cross-check by another AI family).

What it builds: up to four surf rental shacks (each a whole site or nothing) on the bay
boardwalk decks where jobs 271 (hang_beach_club.py) and 318 (beach_bayfront.py) built the bay
beaches. Each site:
  - a whitewashed-board rental shack (corner posts, slatted back and side walls, open front, mono-
    pitch slatted roof with rafters and fascia, warm LED strip under the front edge, lit
    invented-name fascia sign, interior shelf with towels, wax blocks and a first-aid box);
  - a juice window on the shack front (serving counter, lit glass menu, fruit crates,
    blender jars, real kit stools);
  - a board rack with six surfboards (real chamfered hulls, deck pads, fins) standing
    between rails;
  - a wetsuit rail with four hanging wetsuits;
  - a rinse shower post (arm, head, valve, pull chain, drain grate, RINSE sign);
  - a shade deck on the site platform (four poles, hemmed shade sail, two cushioned
    daybeds with pillows and rolled towels, side table, festoon lights, real shrub
    planters, a potted palm, bollard lamp).
Repeated parts are instanced (one ISM actor per part); signs are TextRender actors; point
lights cast no shadows and are capped, the rest of the glow is emissive. Existing materials
and kit meshes only, first choice first, every path checked under unreal/Content/ on this
branch; a missing one stops the run before anything is destroyed.

Photoreal pass (job 685, Dec 13; base script by Muse Spark 1.3): same prefix, folder and
placements. What changed:
- Real kit meshes instead of engine cubes where the project has one: the surfboards are
  SM_Hbcx_Board (chamfered hull) with a rounded nose, the daybed pads and pillows
  SM_Hbcx_Cushion / CushionSq, the fascia sign and menu glass SM_Hbcx_SignPanel /
  GlassPanel, the festoon bulbs SM_Hbcx_Bulb, the juice stools SM_Pskx_StoolMetal /
  StoolSeat / StoolBack, the shrub pots SM_Pskx_PlanterStone / Cope / Soil with real
  SM_ext_shrub plants and a potted SM_ext_palm, and the juice bottles SM_Pskx_Bottle.
  Every kit mesh gets an existing kit material where it needs one (no empty slots);
  the shrub and palm keep their own.
- Bugs: the ISM component was taken from its SubobjectData without get_object(), so the
  first piece would fail; floor traces started at z 60000 and hit the beach canopies and
  string lights above the boardwalk (now DECK_TRACE_TOP, just above the deck); the roof
  slats and rafters rolled the wrong way (up toward the front, against the plates); the
  juice jars stood inside the fruit crates; the bollard glow was buried in its base; the
  daybed towel rolled through the pad; the shower drain hung 45 cm off the platform; the
  hut roof overhung the site; the board-rack rails ran through the boards; the wetsuit
  hangers ran along the rail, not across it; the platform boards left a hole at one edge;
  the side table overlapped both daybeds; the sail poles poked through the sail. Fixed
  each (the moves are listed in the run log).
- Look: no browns (grey composite deck, charcoal trim, no rattan), lit glass on the
  fascia sign and the juice menu, real cushioned daybeds, a real palm, and a hemmed
  shade sail cut to its poles.

Where (found at run time, nothing guessed in advance): the land-side strips of the bay
boardwalk decks (deck paving top about z -3698.6, the hang_beach_club.py / beach_bayfront.py
strips), tried in preference order:
  - west deck: x 5650..6100, y -9000..6000, yaw 90 (front faces east over the water);
  - south deck: y -9850..-9400, x 7000..23500, yaw 180 (front faces north over the water);
  - north deck: y 5650..6100, x -2000..5100, yaw 180 (front faces north over the water).
The paved walkways past each strip (and the railings, lamps and piers) stay completely clear:
every site box is a hard rectangle inside its strip. The south strip sits inside city_clear's
coarse WATER rectangle, so the water rule is waived (allow_water=True, the beach_bayfront.py
recipe) only after every grid trace proves dry deck under the whole site; the River Walk
keep-out (rw_keepout.py), the piers and every real obstacle box still block. A system that
finds nothing is logged and skipped, and the run ends cleanly with what fit.

Safety: the only actors ever destroyed are psrfx_* from a previous run of this script
(destroyed after every material and kit mesh has loaded, so a missing asset leaves the old
build intact). Nothing existing is moved, hidden, re-materialled or deleted; nothing is
hidden by this job.

Run in the live editor (PC session only, after jobs 271 and 318):
    py "Scripts/par_surf_shacks.py"
Log: par_surf_shacks.txt next to this script. Safe to re-run (destroys only psrfx_* first).
Model: SubQ Savant 1.4 Free (photoreal pass 685; base script by Muse Spark 1.3)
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
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "psrfx_"
FOLDER = "City/Paradise/SurfShacks"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
RB = "/Game/City/RealBuildings/"
PL = "/Game/City/Plazas/"
SG = "/Game/City/Signage/"
TR = "/Game/City/Traffic/"
FU = "/Game/City/Furniture/"
EX = "/Game/Materials/Exterior/"
SK = "/Game/City/Paradise/SkyPools/"

TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

# Existing materials only, first choice first. A key with nothing loadable stops the run
# before anything is destroyed (RULES checklist item 8). Every path below was verified
# under unreal/Content/ on this branch. No browns: the deck is grey composite pavers, the
# trim charcoal metal, the boards whitewashed, and there is no rattan or warm wood.
MATS = {
    "timber": [PL + "M_PLZ_White", FU + "M_Furn_White"],
    "timber_dark": [RB + "M_RBT_TrimDark", LX + "M_Lifex_Black", EX + "M_Ext_Black"],
    "deck": [RB + "M_RB_Pavers", PL + "M_PLZ_Stone", SF + "MI_SF_Concrete"],
    "pale": [PL + "M_PLZ_White", FU + "M_Furn_White"],
    "stone": [PL + "M_PLZ_Stone", SF + "MI_SF_Concrete"],
    "black": [LX + "M_Lifex_Black", EX + "M_Ext_Black"],
    "darkmetal": [FU + "M_Furn_DarkMetal", SF + "MI_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "glass": [RB + "M_RB_Glass", SF + "MI_SF_Glass"],
    "board_navy": [TR + "M_Traf_Paint_navy", LX + "M_Lifex_UmbNavy"],
    "board_red": [TR + "M_Traf_Paint_red", TR + "M_Traf_Paint_rosso"],
    "board_blue": [TR + "M_Traf_Paint_blue", SF + "MI_SF_PaintNavy"],
    "board_green": [TR + "M_Traf_Paint_green", TR + "M_Traf_Paint_verde"],
    "board_teal": [LX + "M_Lifex_AwningTeal", TR + "M_Traf_Paint_blue"],
    "board_cream": [TR + "M_Traf_Paint_perla", TR + "M_Traf_Paint_argento"],
    "sail": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "sail_navy": [LX + "M_Lifex_UmbNavy", TR + "M_Traf_Paint_navy"],
    "suit": [FU + "M_Furn_DarkMetal", LX + "M_Lifex_Black"],
    "towel_teal": [LX + "M_Lifex_AwningTeal", LX + "M_Lifex_UmbNavy"],
    "towel_red": [LX + "M_Lifex_AwningRed", LX + "M_Lifex_FruitRed"],
    "counter_glow": [LX + "M_Lifex_CounterGlow", SG + "M_SGN_GlowWarm"],
    "glow_warm": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_LampGlow"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm", LX + "M_Lifex_LampGlow"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber", LX + "M_Lifex_BulbWarm"],
    "menu": [SG + "M_SGN_PanelWhite", PL + "M_PLZ_White"],
    "fruit_green": [LX + "M_Lifex_FruitGreen"],
    "fruit_red": [LX + "M_Lifex_FruitRed"],
    "fruit_yellow": [LX + "M_Lifex_FruitYellow"],
    "fruit_orange": [LX + "M_Lifex_FruitOrange"],
    "white": [FU + "M_Furn_White", PL + "M_PLZ_White"],
    "cushion": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    # SkyPools kit materials for the real kit meshes below.
    "steelkit": [SK + "M_Pskx_Steel"],
    "fabrickit": [SK + "M_Pskx_Fabric"],
    "darkkit": [SK + "M_Pskx_DarkMetal"],
    "stonekit": [SK + "M_Pskx_WhiteStone"],
    "planterkit": [SK + "M_Pskx_PlanterStone"],
    "soilkit": [SK + "M_Pskx_Soil"],
    "bottleblue": [SK + "M_Pskx_BottleBlue"],
    "bottlegreen": [SK + "M_Pskx_BottleGreen"],
}

# Real project kit meshes (existing assets only). Each gets one of the materials above on
# slot 0 (SM_ext_shrub and SM_ext_palm keep their own). Sizes come from the scripts that
# generate them (hang_beach_club.py, par_stargazing_decks.py). All paths checked under
# unreal/Content/ on this branch.
MESH = {
    "board": "/Game/City/Hangout/BeachClub/SM_Hbcx_Board",             # 8 x 56 x 300, centred
    "cushion": "/Game/City/Hangout/BeachClub/SM_Hbcx_Cushion",         # 180 x 84 x 22, centred
    "cushion_sq": "/Game/City/Hangout/BeachClub/SM_Hbcx_CushionSq",    # 60 x 60 x 20, centred
    "glass_panel": "/Game/City/Hangout/BeachClub/SM_Hbcx_GlassPanel",  # 3 x 100 x 80, centred
    "sign_panel": "/Game/City/Hangout/BeachClub/SM_Hbcx_SignPanel",    # 8 x 1000 x 70, centred
    "bulb": "/Game/City/Hangout/BeachClub/SM_Hbcx_Bulb",               # 7 x 12, centred
    "stool_metal": SK + "SM_Pskx_StoolMetal",
    "stool_seat": SK + "SM_Pskx_StoolSeat",
    "stool_back": SK + "SM_Pskx_StoolBack",
    "planter_stone": SK + "SM_Pskx_PlanterStone",
    "planter_cope": SK + "SM_Pskx_PlanterCope",
    "planter_soil": SK + "SM_Pskx_PlanterSoil",
    "bottle": SK + "SM_Pskx_Bottle",
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",
    "palm": "/Game/Exterior/Props/SM_ext_palm",                         # 470 cm tall at scale 1
}

NAMES = ["SALT & BOARD", "WAX & WAVE", "DUNE SUPPLY", "OFFSHORE"]

LOG = []
COUNT = {}
SKIPPED = []
M = {}
MS = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

RIM = 40.0              # traces run this far past the shack footprint on every side (cm)
PAD_OVER = 6.0          # platform tops sit this far over the highest traced ground (cm)
PLINTH_BELOW = 120.0    # timber sills start this far under the lowest ground, so nothing floats (cm)
GRID = 150.0            # ground-scan grid pitch under a footprint (cm)
MARGIN = 40.0           # clearance margin round a site (cm): the walkway lamps stand 80 cm
                        # past the strip edge, so the margin stays inside the strip
SITE_H = 750.0          # build height claimed over a site (roof signs top it)
MIN_DRY_Z = -3742.0     # bay water is z -3750; every trace under a site must clear this
MAX_RANGE = 25.0        # max traced-ground spread under a deck site (cm): the decks are flat
DECK_TRACE_TOP = -3600.0  # ground traces start ~1 m above the boardwalk paving (about -3698.6), never
                         # from the sky: a trace from z 60000 hits the umbrellas, string lights and
                         # canopies above the deck instead of the deck (beach_bayfront.py recipe)
DECK_TRACE_BOT = -4300.0  # below the water surface and every boardwalk structure

# Site layout in the local frame (origin at the site centre, water toward local -ly):
# the shack stands at the back (+ly), the shade deck in front of it (-ly side is the water).
SITE_LX0, SITE_LX1 = -550.0, 550.0
SITE_LY0, SITE_LY1 = -225.0, 225.0

# Deck strips (centre line, scan range, scan axis, frame yaw). Front (-ly) faces the water.
# along_x True means the x coordinate varies along the strip (fixed is the y centre line).
STRIPS = (
    ("west deck", 5875.0, -9000.0, 6000.0, False, 90.0),
    ("south deck", -9625.0, 7000.0, 23500.0, True, 180.0),
    ("north deck", 5875.0, -2000.0, 5100.0, True, 180.0),
)

# Hard exclusions (x0, x1, y0, y1): the two bay piers east of the west deck.
EXCL_RECTS = [
    ("bay pier 1", 6300.0, 10900.0, 1200.0, 2200.0),
    ("bay pier 2", 6300.0, 10200.0, -4800.0, -3800.0),
]


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only, first choice first. A key with nothing loadable stops the run
    before anything is destroyed (RULES checklist item 8)."""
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
    if not eal.does_asset_exist(TEXT_MAT):
        raise RuntimeError(f"required asset missing: {TEXT_MAT}")
    log(f"materials: {len(M)} existing assets loaded, none created; text material present")


def load_meshes():
    """Real kit meshes, existing only. A missing mesh stops the run before anything is
    destroyed (RULES checklist item 8), the same as a missing material."""
    missing = [f"{key} {path}" for key, path in MESH.items() if not eal.does_asset_exist(path)]
    if missing:
        raise RuntimeError(f"required kit mesh missing: {', '.join(missing)}")
    for key, path in MESH.items():
        sm = unreal.load_asset(path)
        if sm is None:
            raise RuntimeError(f"kit mesh did not load: {key} {path}")
        MS[key] = sm
    log(f"meshes: {len(MS)} existing kit meshes loaded, none created")


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent).
    mesh is a loaded StaticMesh (or a path); mat None keeps the mesh's own material slots."""
    sm = unreal.load_asset(mesh) if isinstance(mesh, str) else mesh
    if sm is None:
        raise RuntimeError(f"mesh for {label} did not load")
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves a psrfx_ actor to clean up
    a.set_folder_path(FOLDER)
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,
                                                             new_class=unreal.InstancedStaticMeshComponent,
                                                             blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    # k2_find_subobject_data_from_handle returns SubobjectData, not the component: get_object first.
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM, or PIE aborts
    for m_ in comp.get_materials():                                  # Map Check: ISM use flagged on every base material
        base = m_.get_base_material() if m_ is not None and hasattr(m_, "get_base_material") else None
        if base is None or base.get_path_name() in _flagged:
            continue
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(transforms, False, True)
    return a


NO_SHADOW = ("glow", "led", "bulb", "sign", "menu", "fruit", "jar", "bottle", "wire", "cord",
             "glass", "sand", "paint", "line")


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights.
    flush() makes one ISM actor per queue. A site builds into its own Batch, merged only if
    its spot checks out, so a failed site leaves nothing behind."""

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

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, label, key, mk, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, s=1.0, sy=None, sz=None):
        """A real kit mesh (MS[key]) at (x, y, z), its pivot at the mesh's own origin. mk None keeps
        the mesh's own materials."""
        sy = s if sy is None else sy
        sz = s if sz is None else sz
        if min(s, sy, sz) < 0.01:
            return
        self._put(label, MS[key], mk, xform(x, y, z, yaw, pitch, roll, s, sy, sz))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights

    def count(self):
        return sum(len(ts) for ts in self.q.values())

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items(), key=lambda kv: (kv[0][0],
                                                                          str(kv[0][1]), kv[0][2] or "")):
            shadow = mk is None or not any(w in mk for w in NO_SHADOW)
            mname = mesh.rsplit('/', 1)[-1] if isinstance(mesh, str) else mesh.get_name()
            ism_actor(uniq(f"{label}_{mk or 'own'}_{mname}"), mesh,
                      M[mk] if mk is not None else None, ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


_USED_LABELS = set()


def uniq(label):
    """A label that is unique in the run (a re-run destroys all psrfx_ actors first, so per-run is enough)."""
    n, k = label, 2
    while n in _USED_LABELS:
        n = f"{label}_{k}"
        k += 1
    _USED_LABELS.add(n)
    return n


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (the outward normal)."""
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
    a.set_actor_label(P + uniq(label))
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
    a.set_actor_label(P + uniq(label))
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward, ly left, z up from oz.
    box() takes lx, ly, z0 (bottom), z1 (top), sx (along x), sy (along y)."""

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
        """A cylinder centred at (lx, ly, zc); pitch 90 lays it along local x, roll 90 along local y."""
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def mesh(self, label, key, mk, lx, ly, z, yaw=0.0, pitch=0.0, roll=0.0, s=1.0, sy=None, sz=None):
        x, y = self.world(lx, ly)
        self.b.mesh(label, key, mk, x, y, self.oz + z, self.yaw + yaw, pitch, roll, s, sy, sz)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        """A frame at a local spot, turned yaw degrees more."""
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


# ------------------------------------------------------------------ ground scan and spot search
def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


GROUND_WORDS = ("deck", "pav", "prom", "plank", "boardwalk", "walk", "plaza", "path", "stone",
                "concrete", "pave", "slab", "floor", "sand", "lawn", "grass", "soil")
BLOCK_WORDS = ("water", "pool", "lagoon", "lake", "roof", "podium", "glass", "umb", "cabana",
               "canopy", "pergola", "sail", "wall", "rail", "sign", "house", "hut", "shack",
               "sofa", "chair", "lounger", "daybed", "sunbed", "table", "bench", "stool",
               "bar", "counter", "shop", "kiosk", "fire", "fountain", "lamp", "lantern",
               "palm", "frond", "tree", "leaf", "shrub", "hedge", "bush", "flower", "topiary",
               "planter", "towel", "cushion", "surf", "wetsuit", "vest",
               "road", "street", "avenue", "asphalt", "kerb", "curb", "lane", "junction",
               "crossing", "tram", "car_", "veh_", "bus", "pier", "dock", "boat", "ship",
               "bchbx_", "hbcx_", "bchfx_", "bchnx_", "bchex_", "bchrx_", "bchcx_", P)


def is_dry(label):
    """True when a traced hit names a surface a shack may stand on (deck paving, never water,
    a road, a roof, furniture or another beach job's sand and fittings)."""
    if label == "landscape":
        return True
    low = label.lower()
    if any(w in low for w in BLOCK_WORDS):
        return False
    return any(w in low for w in GROUND_WORDS)


_world = [None]


def trace_at(x, y, z_top, z_bot, ignore):
    """(z, actor label) of the first hit straight down at (x, y) between z_top and z_bot,
    past HLOD stand-ins; (None, '') on no hit. z_top is just above the floor, never the sky."""
    if _world[0] is None:
        _world[0] = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    for _ in range(8):
        r = unreal.SystemLibrary.line_trace_single(
            _world[0],
            unreal.Vector(x, y, z_top), unreal.Vector(x, y, z_bot),
            unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore,
            unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return None, ""
        t = h.to_tuple()
        if not t[0]:
            return None, ""
        actor = t[9] if len(t) > 9 and isinstance(t[9], unreal.Actor) else next(
            (v for v in t if isinstance(v, unreal.Actor)), None)
        if actor is not None and ("HLOD" in actor.get_actor_label()
                                  or "HLOD" in actor.get_class().get_name()):
            ignore.append(actor)
            continue
        if actor is not None and actor.get_class().get_name().startswith("Landscape"):
            return t[5].z, "landscape"
        return t[5].z, (actor.get_actor_label() if actor is not None else "")
    return None, ""


def rects_overlap(a, b):
    return a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]


def excluded(x0, x1, y0, y1):
    """Named hard exclusion (the bay piers), or None."""
    for name, ex0, ex1, ey0, ey1 in EXCL_RECTS:
        if rects_overlap((x0, x1, y0, y1), (ex0, ex1, ey0, ey1)):
            return name
    return None


def keepout_hit(cx, cy, yaw):
    """True when any probe point of the site lies in the River Walk keep-out."""
    if RWK is None:
        return False
    for dx, dy in ((0.0, 0.0), (SITE_LX0, SITE_LY0), (SITE_LX1, SITE_LY0),
                   (SITE_LX0, SITE_LY1), (SITE_LX1, SITE_LY1)):
        wx, wy = rel(cx, cy, yaw, dx, dy)
        try:
            if RWK.rw_keepout(wx, wy):
                return True
        except Exception:  # noqa: BLE001
            return True
    return False


def world_rect(cx, cy, yaw, lx, ly, w, d):
    """Axis-aligned bounds of a w x d local rectangle centred at local (lx, ly)."""
    wx, wy = rel(cx, cy, yaw, lx, ly)
    return rect_bounds(wx, wy, w, d, yaw)


def try_spot(clear, cx, cy, yaw, what):
    """A spot check in two stages: 5 quick traces first, then the full grid over the site,
    then Clearance.is_clear over the site, then a cross-check against city_clear's own ground
    trace. The site must be dry and level. Returns (mn, mx, aabb) or (None, reason)."""
    if keepout_hit(cx, cy, yaw):
        return None, "inside the River Walk keep-out"
    pcx = (SITE_LX0 + SITE_LX1) / 2.0
    pcy = (SITE_LY0 + SITE_LY1) / 2.0
    # traces cover the site and its rim (dryness and level for the platform skirt);
    # the clearance box is the site alone: the walkway lamps stand 80 cm past the strip
    # edge, so RIM plus a wide margin would fail every site against them.
    pw = (SITE_LX1 - SITE_LX0) + 2 * RIM
    pd = (SITE_LY1 - SITE_LY0) + 2 * RIM
    x0, x1, y0, y1 = world_rect(cx, cy, yaw, pcx, pcy, pw, pd)
    cw = SITE_LX1 - SITE_LX0
    cd = SITE_LY1 - SITE_LY0
    c0, c1, d0, d1 = world_rect(cx, cy, yaw, pcx, pcy, cw, cd)
    hit = excluded(x0, x1, y0, y1)
    if hit is not None:
        return None, f"inside {hit}"
    # stage 1: site centre and inset corners must all be dry deck (cheap reject first)
    quick = [(pcx, pcy), (SITE_LX0 + 100.0, SITE_LY0 + 100.0), (SITE_LX1 - 100.0, SITE_LY0 + 100.0),
             (SITE_LX0 + 100.0, SITE_LY1 - 100.0), (SITE_LX1 - 100.0, SITE_LY1 - 100.0)]
    qz = []
    for dx, dy in quick:
        wx, wy = rel(cx, cy, yaw, dx, dy)
        z, label = trace_at(wx, wy, DECK_TRACE_TOP, DECK_TRACE_BOT, [])
        if z is None:
            return None, "no ground under the site"
        if z <= MIN_DRY_Z:
            return None, f"at/below bay water under the site ({label} z {z:.0f})"
        if not is_dry(label):
            return None, f"water, road, roof or furniture under the site ({label})"
        qz.append(z)
    if max(qz) - min(qz) > MAX_RANGE + 15.0:
        return None, "ground varies too much for a deck site"
    # stage 2: the full grid over the site and its rim
    zs = []
    nx = max(3, int(round(pw / GRID)))
    ny = max(3, int(round(pd / GRID)))
    for i in range(nx + 1):
        for j in range(ny + 1):
            dx = pcx - pw / 2.0 + pw * i / nx
            dy = pcy - pd / 2.0 + pd * j / ny
            wx, wy = rel(cx, cy, yaw, dx, dy)
            z, label = trace_at(wx, wy, DECK_TRACE_TOP, DECK_TRACE_BOT, [])
            if z is None:
                return None, "no ground under the site"
            if z <= MIN_DRY_Z:
                return None, f"at/below bay water under the site ({label} z {z:.0f})"
            if not is_dry(label):
                return None, f"water, road, roof or furniture under the site ({label})"
            zs.append(z)
    mn, mx = min(zs), max(zs)
    if mx - mn > MAX_RANGE:
        return None, "ground varies too much for a deck site"
    if not clear.is_clear(c0, c1, d0, d1, mn - PLINTH_BELOW - 20.0, mx + PAD_OVER + SITE_H,
                           margin=MARGIN):
        return None, "blocked (see Clearance log)"
    for dx, dy in quick:                       # stand on clear.ground, never on a guessed height
        wx, wy = rel(cx, cy, yaw, dx, dy)
        gz = clear.ground(wx, wy, DECK_TRACE_TOP)
        if gz is None or gz < mn - 80.0 or gz > mx + 80.0:
            return None, "city_clear ground disagrees with the scan"
    return (mn, mx, (x0, x1, y0, y1)), None


def find_spots(clear, want, tally):
    """The first `want` accepted spots over the three deck strips, west first, each at least
    25 m from the last so the shacks spread along the beaches."""
    found = []
    for name, fixed, lo, hi, along_x, yaw in STRIPS:
        t = lo
        while t <= hi:
            cx, cy = (t, fixed) if along_x else (fixed, t)
            if any(math.hypot(cx - s["cx"], cy - s["cy"]) < 2500.0 for s in found):
                t += 400.0
                continue
            got, reason = try_spot(clear, cx, cy, yaw, name)
            if got is None:
                tally[f"{name}: {reason}"] = tally.get(f"{name}: {reason}", 0) + 1
                t += 400.0
                continue
            mn, mx, aabb = got
            found.append({"cx": cx, "cy": cy, "yaw": yaw, "mn": mn, "mx": mx,
                          "aabb": aabb, "where": name})
            if len(found) >= want:
                return found
            t += 400.0
    return found


# ------------------------------------------------------------------ small dressing builders
def festoon(f, p0, p1, sag=45.0):
    """One sagging festoon wire between two frame points (lx, ly, z): wire segments and warm bulbs."""
    w0 = f.world(p0[0], p0[1])
    w1 = f.world(p1[0], p1[1])
    z0, z1 = f.oz + p0[2], f.oz + p1[2]
    span = math.hypot(w1[0] - w0[0], w1[1] - w0[1])
    sag = min(sag, span * 0.08)
    n = max(4, int(math.ceil(span / 260.0)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((w0[0] + (w1[0] - w0[0]) * t, w0[1] + (w1[1] - w0[1]) * t,
                    z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        hl = math.hypot(dx, dy)
        if hl < 0.5:
            continue
        f.b.box("festoon_wire", "black", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
                math.hypot(hl, dz), 1.0, 1.0, math.degrees(math.atan2(dy, dx)),
                -math.degrees(math.atan2(dz, hl)))
        bump("festoon spans")
    for i, p in enumerate(pts[1:-1]):
        f.b.cyl("festoon_holder", "black", p[0], p[1], p[2] - 2.75, 4.5, 1.5)
        f.b.mesh("festoon_bulb", "bulb", "bulb_warm" if i % 3 else "bulb_amber",
                 p[0], p[1], p[2] - 10.6, s=1.1)
        bump("festoon bulbs")


def bollard(f, lx, ly, light=False):
    """A low stone bollard path light with a glowing cap."""
    f.cyl("bollard_base", "stone", lx, ly, 0.0, 48.0, 16.0)
    f.cyl("bollard_glow", "glow_warm", lx, ly, 48.0, 55.0, 13.0)
    f.cyl("bollard_cap", "darkmetal", lx, ly, 55.0, 63.0, 17.0)
    if light:
        f.light("bollard_light", lx, ly, 66.0, 250.0, 600.0, (255, 210, 160))
    bump("bollards")


def shrub_pot(f, lx, ly):
    """A real SkyPools stone planter (coping and soil) with a real strap-leaf shrub."""
    s = 0.7
    f.mesh("pot_stone", "planter_stone", "planterkit", lx, ly, 0.0, s=s)
    f.mesh("pot_cope", "planter_cope", "stonekit", lx, ly, 0.0, s=s)
    f.mesh("pot_soil", "planter_soil", "soilkit", lx, ly, 0.0, s=s)
    f.mesh("pot_shrub", "shrub", None, lx, ly, 54.0 * s, s=0.9)
    bump("shrub pots")


def potted_palm(f, lx, ly):
    """A tall real palm in a SkyPools stone planter at the back of the shade deck."""
    s = 1.15
    f.mesh("palm_pot", "planter_stone", "planterkit", lx, ly, 0.0, s=s)
    f.mesh("palm_cope", "planter_cope", "stonekit", lx, ly, 0.0, s=s)
    f.mesh("palm_soil", "planter_soil", "soilkit", lx, ly, 0.0, s=s)
    f.mesh("palm", "palm", None, lx, ly, 54.0 * s - 3.0, s=0.62, sz=0.65)
    bump("palms")


def stool(f, lx, ly, yaw=0.0):
    """A real SkyPools bar stool: steel frame, fabric seat, dark back."""
    f.mesh("stool_metal", "stool_metal", "steelkit", lx, ly, 0.0, yaw=yaw)
    f.mesh("stool_seat", "stool_seat", "fabrickit", lx, ly, 0.0, yaw=yaw)
    f.mesh("stool_back", "stool_back", "darkkit", lx, ly, 0.0, yaw=yaw)
    bump("stools")


def daybed(f, lx, ly, yaw, mat_mk, towel_mk):
    """A low daybed 190 x 85 facing `yaw`: slatted base, real chamfered cushion and pillows,
    rolled towel resting on the pad."""
    d = f.sub(lx, ly, yaw=yaw)
    for fx in (-80.0, 80.0):
        for fy in (-35.0, 35.0):
            d.box("daybed_leg", "black", fx, fy, 0.0, 8.0, 6.0, 6.0)
    for sy in (-38.0, 38.0):                  # an open frame, not a solid slab
        d.box("daybed_rail", "timber_dark", 0.0, sy, 8.0, 30.0, 190.0, 9.0)
    for k in range(6):                        # slats show at the foot end past the mattress
        d.box("daybed_slat", "timber", -80.0 + 32.0 * k, 0.0, 30.0, 34.0, 24.0, 76.0)
    d.mesh("daybed_pad", "cushion", mat_mk, 10.0, 0.0, 40.0, s=0.94, sy=0.95, sz=0.55)
    d.mesh("daybed_pillow", "cushion_sq", "white", -62.0, 0.0, 52.0, s=0.50, sy=0.93, sz=0.60)
    d.mesh("daybed_pillow2", "cushion_sq", "white", -62.0, 0.0, 61.0, s=0.43, sy=0.80, sz=0.30)
    d.rod("daybed_towel", towel_mk, 55.0, 0.0, 57.0, 60.0, 11.0, roll=90.0)
    bump("daybeds")


# ------------------------------------------------------------------ the shack builders
def surfboard(f, lx, ly, z0, yaw, hull_mk):
    """A surfboard standing upright in the rack: bright hull, cream deck pad, black fin,
    rounded nose. Vertical boards need no lean sign, so the nose always sits on the hull."""
    d = f.sub(lx, ly, yaw=yaw)
    ln = 230.0
    # real chamfered board mesh (8 x 56 x 300 centred): 210 tall, its wide face along local x
    d.mesh("board_hull", "board", hull_mk, 0.0, 0.0, z0 + 105.0, yaw=90.0,
           s=1.1, sy=1.0, sz=0.70)
    d.ell("board_nose", hull_mk, 0.0, 0.0, z0 + ln - 20.0, 28.0, 4.4, 20.0)
    d.box("board_pad", "black", 0.0, 5.0, z0 + 30.0, z0 + 110.0, 40.0, 2.0)
    d.box("board_fin", "black", 0.0, -8.0, z0 + 8.0, z0 + 30.0, 3.0, 22.0)
    bump("surfboards")


def build_hut(f, name):
    """The rental shack at local (-260, 45), front facing the water (-ly): corner posts,
    slatted back and side walls, open front, mono-pitch slatted roof with fascia, LED strip,
    lit glass name sign, interior shelf with towels, wax and first aid."""
    h = f.sub(-260.0, 45.0)
    # corner posts on steel feet (the foot is a plate, the post starts on top of it)
    for sx in (-210.0, 210.0):
        for sy in (-145.0, 145.0):
            h.box("hut_foot", "darkmetal", sx, sy, 0.0, 3.0, 24.0, 24.0)
            h.box("hut_post", "timber", sx, sy, 3.0, 270.0, 16.0, 16.0)
    # sills run between the posts and butt each other, never filling the same corner twice
    h.box("hut_sill", "timber_dark", 0.0, 145.0, 0.0, 8.0, 404.0, 20.0)
    for sgn in (-1.0, 1.0):
        h.box("hut_sill", "timber_dark", sgn * 210.0, 0.0, 0.0, 8.0, 20.0, 270.0)
    # slatted back wall (vertical pale boards with shadow gaps, spread evenly between posts)
    for k in range(16):
        h.box("hut_slat_back", "timber", -202.0 + (k + 0.5) * (404.0 / 16.0), 145.0,
              10.0, 258.0, 22.0, 8.0)
        bump("hut slats")
    # slatted side walls (leave the front 120 cm open each side for air)
    for sgn in (-1.0, 1.0):
        for k in range(6):
            h.box("hut_slat_side", "timber", sgn * 210.0, -20.0 + (k + 0.5) * 25.0,
                  10.0, 258.0, 8.0, 22.0)
            bump("hut slats")
    # wall plates between the posts, and rafters running front to back
    h.box("hut_plate_back", "timber_dark", 0.0, 145.0, 258.0, 268.0, 404.0, 14.0)
    h.box("hut_plate_front", "timber_dark", 0.0, -145.0, 238.0, 248.0, 404.0, 14.0)
    for i in range(5):
        rx = -176.0 + 88.0 * i
        # roll +3.5: z = y*sin(roll), so the roof is high at the back (+y) and low at the front
        h.box("hut_rafter", "timber_dark", rx, 0.0, 243.0, 275.0, 10.0, 330.0, roll=3.5)
        bump("hut rafters")
    # mono-pitch slatted roof (high at the back, low at the front) with overhang:
    # solid butted boards, so no sky stripes show through from below
    sx = -230.0
    while sx <= 230.0:
        h.box("hut_roof_slat", "timber", sx, 5.0, 268.0, 276.0, 46.0, 340.0, roll=3.5)
        bump("hut roof slats")
        sx += 46.0
    h.box("hut_ridge", "timber_dark", 0.0, 176.0, 288.0, 294.0, 480.0, 8.0)
    # fascia boards round the roof edge hide the slab ends; the side boards roll with the roof
    h.box("hut_fascia_front", "pale", 0.0, -170.0, 248.0, 268.0, 480.0, 8.0)
    h.box("hut_fascia_back", "pale", 0.0, 176.0, 268.0, 288.0, 480.0, 8.0)
    for sgn in (-1.0, 1.0):
        h.box("hut_fascia_side", "pale", sgn * 257.0, 5.0, 248.0, 284.0, 8.0, 340.0, roll=3.5)
    # warm LED strip under the front fascia, proud of its face
    h.box("hut_led", "glow_warm", 0.0, -176.0, 240.0, 244.0, 440.0, 3.0)
    h.light("hut_light", 0.0, 0.0, 230.0, 450.0, 1300.0)
    # backlit glass fascia sign with the invented name, facing the water
    plen = min(420.0, max(260.0, len(name) * 30.0 * 0.72 + 80.0))
    h.mesh("hut_sign_panel", "sign_panel", "black", 0.0, -178.0, 229.0, yaw=90.0,
           s=0.75, sy=plen / 1000.0, sz=0.543)
    h.mesh("hut_sign_glass", "glass_panel", "glass", 0.0, -182.5, 229.0, yaw=90.0,
           s=1.0, sy=plen / 100.0, sz=0.425)
    h.box("hut_sign_trim", "glow_warm", 0.0, -181.0, 206.0, 210.0, plen - 20.0, 2.0)
    h.text("hut_sign", name, 0.0, -186.0, 229.0, 26.0, (255, 226, 180), yaw=-90.0)
    # interior back shelf: folded towels, wax blocks, first-aid box
    h.box("hut_shelf", "timber", 0.0, 120.0, 120.0, 126.0, 380.0, 26.0)
    h.box("hut_shelf", "timber", 0.0, 120.0, 180.0, 186.0, 380.0, 26.0)
    for k, tm in enumerate(("cushion", "towel_teal", "towel_red", "cushion", "towel_teal")):
        h.box("hut_towel", tm, -150.0 + 75.0 * k, 120.0, 126.0, 142.0, 60.0, 22.0)
        bump("hut towels")
    for k, wm in enumerate(("fruit_yellow", "fruit_orange", "fruit_red", "fruit_green")):
        h.box("hut_wax", wm, -120.0 + 80.0 * k, 120.0, 186.0, 198.0, 40.0, 20.0)
        bump("wax blocks")
    h.box("hut_aid", "white", 150.0, 120.0, 126.0, 160.0, 44.0, 24.0)
    h.box("hut_aid_cross1", "towel_red", 150.0, 107.0, 138.0, 148.0, 24.0, 2.0)
    h.box("hut_aid_cross2", "towel_red", 150.0, 107.0, 132.0, 154.0, 8.0, 2.0)
    bump("rental shacks")
    bump("hut signs")


def build_juice_window(f):
    """The juice window on the shack front: serving counter on the open face, fruit crates
    and blender jars on top, real kit stools in front, a lit glass menu on the hut post."""
    j = f.sub(-260.0, -75.0)
    # serving counter across the open front: a recessed toe kick, a fluted body and a thick
    # stone top with a warm cove under its overhang
    j.box("juice_kick", "black", 0.0, -24.0, 0.0, 10.0, 360.0, 8.0)
    j.box("juice_counter", "timber_dark", 0.0, 0.0, 10.0, 96.0, 380.0, 56.0)
    for k in range(16):
        j.box("juice_flute", "timber", -190.0 + (k + 0.5) * (380.0 / 16.0), -29.0,
              10.0, 96.0, 380.0 / 16.0 - 2.0, 2.0)
    j.box("juice_counter_top", "stone", 0.0, 0.0, 96.0, 107.0, 400.0, 90.0)
    j.box("juice_glow", "counter_glow", 0.0, -38.0, 78.0, 96.0, 400.0, 2.0)
    j.rod("juice_rail", "steel", 0.0, -52.0, 30.0, 370.0, 3.0, pitch=90.0)
    # fruit crates on the top; blender jars stand on the counter in front of them
    for k, fm in enumerate(("fruit_green", "fruit_orange", "fruit_yellow", "fruit_red")):
        cx = -135.0 + 90.0 * k
        j.box("juice_crate", "timber_dark", cx, 10.0, 107.0, 135.0, 60.0, 44.0)
        for m in range(4):
            j.ell("juice_fruit", fm, cx - 18.0 + 36.0 * (m % 2), 0.0 + 20.0 * (m // 2),
                  143.0, 8.0, 8.0, 8.0)
            bump("juice fruit")
        j.cyl("juice_jar_base", "black", cx, -25.0, 107.0, 120.0, 9.0)
        j.cyl("juice_jar", "glass", cx, -25.0, 120.0, 150.0, 8.0)
        j.cyl("juice_blend", fm, cx, -25.0, 120.0, 133.0, 6.0)
        bump("juice jars")
    for k, x in enumerate((-178.0, 178.0)):
        j.mesh("juice_bottle", "bottle", ("bottlegreen", "bottleblue")[k], x, -22.0, 107.0, s=0.7)
        bump("juice bottles")
    for sx in (-60.0, 60.0):
        stool(j, sx, -80.0, yaw=90.0)
    # lit glass menu on the east face of the front-right hut post, facing the shade deck
    j.box("juice_menu_frame", "black", 218.0, -25.0, 118.0, 172.0, 4.0, 64.0)
    j.box("juice_menu_glow", "glow_warm", 220.0, -25.0, 122.0, 168.0, 1.5, 56.0)
    j.mesh("juice_menu_glass", "glass_panel", "glass", 222.0, -25.0, 145.0,
           s=1.0, sy=0.6, sz=0.625)
    j.text("juice_menu_text", "JUICE", 224.0, -25.0, 160.0, 13.0, (30, 30, 30), yaw=0.0)
    j.text("juice_menu_text2", "MANGO", 224.0, -25.0, 142.0, 10.0, (30, 30, 30), yaw=0.0)
    j.text("juice_menu_text3", "BERRY", 224.0, -25.0, 128.0, 10.0, (30, 30, 30), yaw=0.0)
    bump("juice windows")


def build_board_rack(f, boards):
    """A board rack east of the shack: four posts, rails on both sides of the boards,
    six surfboards standing on the platform between the rails with fins out."""
    r = f.sub(120.0, 120.0)
    for sx in (-34.0, 34.0):
        for sy in (-95.0, 95.0):
            r.box("rack_foot", "darkmetal", sx, sy, 0.0, 3.0, 22.0, 22.0)
            r.box("rack_post", "timber_dark", sx, sy, 3.0, 190.0, 14.0, 14.0)
    for rz in (60.0, 150.0):
        for sx in (-34.0, 34.0):
            r.rod("rack_rail", "timber", sx, 0.0, rz, 190.0, 5.0, roll=90.0)
    for k, bm in enumerate(boards):
        by = -70.0 + 28.0 * k
        surfboard(r, 0.0, by, 0.0, (k % 2 * 2.0 - 1.0) * 4.0, bm)
    bump("board racks")


def build_wetsuit_rail(f):
    """A wetsuit rail east of the board rack: two posts, a steel bar, four hanging suits."""
    v = f.sub(260.0, 120.0)
    for sy in (-80.0, 80.0):
        v.cyl("suit_post", "steel", 0.0, sy, 0.0, 170.0, 3.0)
    v.rod("suit_rail", "steel", 0.0, 0.0, 170.0, 160.0, 2.5, roll=90.0)
    for k in range(4):
        by = -60.0 + 40.0 * k
        v.rod("suit_hanger", "timber_dark", 0.0, by, 166.0, 34.0, 2.0, pitch=90.0)
        v.box("suit_torso", "suit", 0.0, by, 96.0, 164.0, 34.0, 8.0)
        v.ell("suit_hood", "suit", 0.0, by, 158.0, 14.0, 5.0, 8.0)
        v.box("suit_leg_l", "suit", -9.0, by, 30.0, 96.0, 14.0, 7.0)
        v.box("suit_leg_r", "suit", 9.0, by, 30.0, 96.0, 14.0, 7.0)
        bump("wetsuits")


def build_shower(f):
    """A rinse shower post at the deck corner: timber post, steel arm, head, valve, pull
    chain, slatted drain grate on the deck, RINSE sign."""
    s = f.sub(430.0, -160.0)
    s.box("shower_foot", "darkmetal", 0.0, 0.0, 0.0, 3.0, 26.0, 26.0)
    s.box("shower_post", "timber", 0.0, 0.0, 3.0, 250.0, 16.0, 16.0)
    s.rod("shower_arm", "steel", 0.0, -25.0, 250.0, 50.0, 3.0, roll=90.0)
    s.cyl("shower_head", "steel", 0.0, -50.0, 244.0, 252.0, 11.0)
    s.cyl("shower_face", "black", 0.0, -50.0, 242.0, 244.0, 9.0)
    s.cyl("shower_valve", "steel", 9.0, 0.0, 120.0, 132.0, 5.0)
    s.rod("shower_chain", "steel", -9.0, 0.0, 160.0, 60.0, 1.0)
    s.ell("shower_knob", "steel", -9.0, 0.0, 128.0, 5.0, 5.0, 7.0)
    # drain grate on the boards: dark tray with steel slats 2 cm proud, no z-fighting,
    # centred under the post so the whole tray stays on the platform
    s.box("shower_drain", "black", 0.0, 0.0, 0.0, 4.0, 120.0, 120.0)
    for k in range(5):
        s.box("shower_grate", "steel", -48.0 + 24.0 * k, 0.0, 4.0, 6.0, 12.0, 112.0)
        bump("shower grates")
    s.box("shower_sign_leg", "darkmetal", 70.0, 30.0, 0.0, 150.0, 6.0, 6.0)
    s.box("shower_sign", "menu", 70.0, 30.0, 150.0, 200.0, 70.0, 5.0)
    s.text("shower_sign_text", "RINSE", 70.0, 26.0, 185.0, 16.0, (60, 60, 60), yaw=-90.0)
    bump("showers")


def build_shade_deck(f):
    """The shade deck east of the juice window, on the site board platform: four poles,
    a tilted shade sail, two daybeds, a side table, festoon lights, shrub pots, a potted
    palm and a bollard lamp."""
    d = f.sub(280.0, -110.0)
    sail_z0, sail_t, sail_roll = 258.0, 2.5, 4.0
    # the site-wide board platform is the floor here; each pole is cut to the sail's
    # underside at its own corner (z = y*sin(roll), the par_rooftop_gardens sign), so no
    # pole pokes through the canvas. The pole runs 1 cm into the sail; the cap stops short.
    for sx in (-200.0, 200.0):
        for sy in (-90.0, 90.0):
            top = sail_z0 + sy * math.sin(math.radians(sail_roll))
            d.box("sail_foot", "darkmetal", sx, sy, 0.0, 3.0, 20.0, 20.0)
            d.cyl("sail_pole", "timber", sx, sy, 3.0, top + 1.0, 7.0)
            d.cyl("sail_cap", "darkmetal", sx, sy, top - 6.5, top - 0.5, 9.0)
    # shade sail, tilted in roll only so the slope is unambiguous
    d.box("shade_sail", "sail", 0.0, 0.0, sail_z0, sail_z0 + sail_t, 440.0, 200.0, roll=sail_roll)
    hem_z = sail_z0 + sail_t / 2.0 - 99.0 * math.sin(math.radians(sail_roll))
    d.box("sail_edge", "sail_navy", 0.0, -99.0, hem_z - 2.5, hem_z + 2.5, 440.0, 6.0, roll=sail_roll)
    d.light("deck_light", 0.0, 0.0, 240.0, 400.0, 1200.0)
    # two daybeds facing the water, spaced so the side table fits between them
    daybed(d, -130.0, -40.0, 0.0, "cushion", "towel_teal")
    daybed(d, 130.0, -40.0, 0.0, "cushion", "towel_red")
    d.cyl("deck_table_top", "stone", 0.0, -40.0, 52.0, 55.0, 34.0)
    d.cyl("deck_table_stem", "black", 0.0, -40.0, 0.0, 52.0, 3.0)
    d.cyl("deck_table_foot", "black", 0.0, -40.0, 0.0, 3.0, 22.0)
    d.box("deck_tumbler", "glass", -12.0, -40.0, 55.0, 67.0, 8.0, 8.0)
    d.box("deck_juice", "fruit_orange", -12.0, -40.0, 55.0, 62.0, 6.0, 6.0)
    d.box("deck_tumbler", "glass", 14.0, -30.0, 55.0, 67.0, 8.0, 8.0)
    d.box("deck_juice", "fruit_red", 14.0, -30.0, 55.0, 62.0, 6.0, 6.0)
    bump("deck tables")
    # planting along the deck, clear of the poles, daybeds and the bollard
    shrub_pot(d, -100.0, 90.0)
    shrub_pot(d, 140.0, 40.0)
    potted_palm(d, 150.0, 168.0)
    bollard(d, 0.0, -90.0, light=True)
    # festoons: shack roof front corners to the two front sail poles
    front_top = sail_z0 + (-90.0) * math.sin(math.radians(sail_roll)) - 8.0
    festoon(f, (-470.0, -117.0, 262.0), (80.0, -200.0, front_top), sag=45.0)
    festoon(f, (-50.0, -117.0, 262.0), (480.0, -200.0, front_top), sag=45.0)
    bump("shade decks")


def build_site(clear, rng, name, spot):
    """One full surf shack site on its own Batch: shack, juice window, racks, shower,
    shade deck, dressing. Raises on any builder error (the caller discards the whole site)."""
    b = Batch()
    f = Frame(b, spot["cx"], spot["cy"], spot["mx"] + PAD_OVER, spot["yaw"])
    mn = spot["mn"]
    # composite board platform over the whole site so every piece stands on our own deck,
    # never on a guessed height: boards with 4 cm joints spread evenly edge to edge (no
    # hole at either end), edge skirt down toward the ground
    f.box("site_subdeck", "black", 0.0, 0.0, -10.0, -8.0, SITE_LX1 - SITE_LX0, SITE_LY1 - SITE_LY0)
    pitch = (SITE_LX1 - SITE_LX0) / 26.0
    for i in range(26):
        f.box("site_board", "deck", SITE_LX0 + (i + 0.5) * pitch, 0.0, -8.0, 0.0,
              pitch - 4.0, SITE_LY1 - SITE_LY0)
        bump("site boards")
    skirt_bot = (mn - 40.0) - f.oz
    if -8.0 - skirt_bot >= 10.0:
        w, d = SITE_LX1 - SITE_LX0, SITE_LY1 - SITE_LY0
        f.box("site_skirt", "timber_dark", 0.0, SITE_LY0 + 10.0, skirt_bot, -8.0, w, 20.0)
        f.box("site_skirt", "timber_dark", 0.0, SITE_LY1 - 10.0, skirt_bot, -8.0, w, 20.0)
        f.box("site_skirt", "timber_dark", SITE_LX0 + 10.0, 0.0, skirt_bot, -8.0, 20.0, d - 40.0)
        f.box("site_skirt", "timber_dark", SITE_LX1 - 10.0, 0.0, skirt_bot, -8.0, 20.0, d - 40.0)
    build_hut(f, name)
    build_juice_window(f)
    boards = ["board_navy", "board_red", "board_blue", "board_green", "board_teal", "board_cream"]
    rng.shuffle(boards)
    build_board_rack(f, boards)
    build_wetsuit_rail(f)
    build_shower(f)
    build_shade_deck(f)
    bump("surf shacks")
    return b


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    load_materials()            # before anything is destroyed: a missing asset stops the run intact
    load_meshes()
    removed = 0
    for a in list(ea.get_all_level_actors()):
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
            removed += 1
    log(f"destroyed {removed} previous {P}* actors (this run only)")
    log("pass 685 moves: hut 10 cm toward the water (roof overhang); daybeds -110/+110 -> "
        "-130/+130 (side table); bollard to (0,-90); second shrub pot to (140,40); juice menu "
        "to the hut post; shower drain centred on its post")
    # allow_water: the south strip sits inside city_clear's coarse WATER plan rectangle, and the
    # shacks belong on its dry deck; the dry traces, the level check and MIN_DRY_Z in try_spot
    # keep every piece on dry deck (beach_bayfront.py precedent).
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    master = Batch()
    built = []
    tally = {}

    spots = find_spots(clear, len(NAMES), tally)
    log(f"spots found: {len(spots)} of {len(NAMES)} wanted")
    for name, spot in zip(NAMES, spots):
        # re-check the exact spot now (earlier sites' claims included) before building
        got, reason = try_spot(clear, spot["cx"], spot["cy"], spot["yaw"], name)
        if got is None:
            log(f"skip {name}: spot no longer clear ({reason})")
            SKIPPED.append(name)
            continue
        rng = random.Random(6460 + len(built))
        try:
            site_batch = build_site(clear, rng, name, spot)
        except Exception:
            log(f"builder failed for {name} (site discarded, nothing merged)\n{traceback.format_exc()}")
            SKIPPED.append(name)
            continue
        master.merge(site_batch)
        x0, x1, y0, y1 = spot["aabb"]
        clear.claim(x0, x1, y0, y1, spot["mn"] - PLINTH_BELOW - 20.0, spot["mx"] + PAD_OVER + SITE_H)
        built.append((name, spot))
        log(f"built {name} at ({spot['cx']:.0f}, {spot['cy']:.0f}) yaw {spot['yaw']:.0f}, {spot['where']}, "
            f"ground {spot['mn']:.0f}..{spot['mx']:.0f}")
    master.flush()
    log(f"surf shacks built: {len(built)} ({', '.join(n for n, _ in built) or 'none'})")
    log(f"skipped: {len(SKIPPED)} ({', '.join(SKIPPED) or 'none'})")
    if tally:
        log("skip reasons: " + "; ".join(f"{k} ({v})" for k, v in sorted(tally.items())))
    for key in ("surf shacks", "site boards", "shade decks", "rental shacks", "hut signs", "hut slats",
                "hut roof slats", "hut rafters", "hut towels", "wax blocks", "juice windows",
                "juice fruit", "juice jars", "board racks", "surfboards", "wetsuits",
                "showers", "shower grates", "daybeds", "deck tables",
                "shrub pots", "palms", "stools", "bollards", "festoon spans", "festoon bulbs",
                "juice bottles", "signs", "lights"):
        if COUNT.get(key):
            log(f"  {key}: {COUNT[key]}")


LOG_PATH = os.path.splitext(__file__)[0] + ".txt"
try:
    run()
except Exception:
    LOG.append("FATAL\n" + traceback.format_exc())
    print("FATAL\n" + traceback.format_exc())
with open(LOG_PATH, "w") as fh:
    fh.write("\n".join(LOG) + "\n")
print(f"wrote {LOG_PATH}")
