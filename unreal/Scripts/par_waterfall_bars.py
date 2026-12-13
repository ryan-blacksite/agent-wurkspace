"""par_waterfall_bars: bars tucked beside man-made waterfalls in the big parks (SWARM.md job 423).

SWARM.md job table, row 423, word for word:
"Bars tucked beside man-made waterfalls in the big parks: rock falls into a pool, a bar deck
behind a glass rail, lanterns" | `pwbx_` | `City/Paradise/WaterfallBars` | open.

SWARM.md, "Audits and more hangouts (416-423, Dec 13)", the intro that governs this job:
"418-423 follow the hangout rules: additions only, your own prefix and folder,
`city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log where
that finds nothing usable. Invented names, no people, no real brands, no browns on furniture,
never Ryan's tower, never inside another job's footprint. 418 sits on sand only and never cuts
a beach built by 318-323. 419, 420 and 422 read blocks from `outskirts_plan.py` and stay off
asphalt. 421 keeps clear of the lookouts (373), cliff bars (383), hot springs (395) and olive
terraces (413). 423 goes in the big parks, clear of the trails (370), the dome (380), the
canopy walks (381) and the tea gardens (410). Every RULES.md pass holds (bug pass, cleanup
pass, photoreal bar, cross-check by another AI family)."

Photoreal pass (job 540 `pass_par_waterfall_bars`, edits this script in place, same pwbx_ prefix
and folder; every placement kept unless listed here): the boulders (falls mound, cascade basin
stacks, lawn scatter) are the real faceted SM_Terrx_Rock1/2 and SM_Wallx_Stone0-5 rock meshes at
the same sizes and spots instead of smooth stone ellipsoids; the fern clumps are SM_ParkX_LeafA/B
leaf-card clusters over a low dark heart instead of flattened leaf ellipsoids; the park benches
are the real eased-edge SM_ParkX_SlatSeat / SM_ParkX_SlatBack slats on SM_ParkX_Bar steel frames
in M_ParkX_BenchSlat pale grey (the out_park.py bench precedent, no engine cubes); the three
deck-corner planters are the lathe-turned SM_Lifex_RoundPlanter with a visible soil disc and a
fern clump instead of square box planters. Bug fixes found in the pass: the pool-side glass rail
panels stopped 10 cm below the top rail (they now meet it), the lit name panel reached into the
pergola beam (its top drops from 286 to 274, glow and lettering with it, and the panel now butts
the back wall instead of floating 3 cm off it), the hanging-lantern cords stopped 4 cm under the
rafters (they now reach them), and the lounge table top was a glowing counter-glow drum (it is a
pale stone top with a small lantern candle now). The bar stools gain a blackmetal foot ring;
unused material keys (bark, the three umbrella-cushion tints, lawn, concrete, darkmetal,
counterglow) are dropped so no unused browns are loaded. No browns added, no people, no moves of
anything that stands where it should; nothing hidden, nothing removed except this prefix.

City build-out / Outside cleanup / Wave 2 rules, as they apply here: additions only
(destroy only your own prefix's actors at the start; Removes: nothing), every spot checked
with Scripts/city_clear.py, stay in your job's places ("the big parks"), scripts only, no
big files. Look: modern Dubai-style downtown extended into the parks: whites, light and mid
greys, glass, brushed and dark metal, dark greys and blacks; no browns; real-looking, real
proportions, nothing cartoonish. Model rule: bulk city work runs on Haiku, Luna, OpenCode Go
free, Muse Spark and the local Qwen.

What it builds (label prefix pwbx_, folder City/Paradise/WaterfallBars; engine shapes and
existing project meshes and materials only, no new assets, nothing hidden, nothing removed
except its own prefix):
- Waterfall bars in the city's big parks, found at run time: the bayfront park (job 9's
  parkx_ ground) and each landmark park job 92 built in the outskirts (clusters of oprk_
  actors). Up to 3 bars in the bayfront park and up to 2 in each landmark park, 6 total.
  A park with no clear ground is logged and skipped; a bar that cannot be placed whole is
  skipped whole, never half-built. Clearance already treats the trails (370, ptrx_), the
  botanic dome (380, pbdx_), the canopy walks (381, pcwx_) and the tea gardens (410, ptgx_)
  as obstacles wherever they stand, so every bar stays clear of them; the River Walk
  keep-out is skipped too.
- Each bar is one designed composition on flat traced lawn (ground spread at most 150 cm):
  - a rock waterfall: a two-tier mound of stacked boulders with a dark body behind, a pale
    spillway lip, a falling water sheet with a brighter inner streak, two side trickles,
    two cascade ledge basins with mini-sheets, foam, spray and mist at the base;
  - an elliptical pool the falls pour into: two-course stone rim (open at the inlet), dark
    floor, still water, foam drifting off the falls, submerged entry steps, koi and lilies;
  - a bar deck beside the pool behind a glass rail: paver deck with a granite edge, a
    stone counter with a pale top, brass foot rail and taps, a back bar with a foliage wall
    and lit bottle shelves, stools, a vine-covered pergola, festoon lights, hanging
    lanterns, a lounge with sofas, a table and a fire bowl, planters, a hedge screen and a
    lit invented fascia name;
  - park dressing round it: palms, shrubs, ferns, flower clumps, moss, boulders, a stone
    lantern, tiki torches, lantern posts, benches facing the falls, and a stepping-stone
    path in from the park.
- Repeated parts are instanced (one ISM actor per part); point lights cast no shadows and
  are capped, the rest of the night glow is emissive. No people, no real brands.

Run in the live editor (PC session only, after the parks it sits between):
    py "Scripts/par_waterfall_bars.py"
Log: par_waterfall_bars.txt next to this script. Safe to re-run: it destroys every pwbx_
actor first (after every reused asset path has loaded, so a missing asset stops the run
before anything is destroyed).
Model: Qwen4-35B-A3B-oQ4e-mtp (job 540 photoreal pass)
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

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "pwbx_"
FOLDER = "City/Paradise/WaterfallBars"

PD = "/Game/Bay/ParkDetail/"
BAY = "/Game/Bay/"
PLZ = "/Game/City/Plazas/"
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
# Existing materials only, first choice first. All paths verified under unreal/Content/.
MATS = {
    "granite": [RB + "M_RB_PathGranite", PLZ + "M_PLZ_StoneDark"],
    "pavers": [LX + "M_Lifex_PaverField", PD + "MI_ParkX_Pave"],
    "stone": [PLZ + "M_PLZ_Stone", RB + "M_RB_PathGranite"],
    "stonedark": [PLZ + "M_PLZ_StoneDark", PLZ + "M_PLZ_Black"],
    "palestone": [SF + "M_SF_PaleStone", PLZ + "M_PLZ_White"],
    "white": [PLZ + "M_PLZ_White"],
    "water": [PLZ + "M_PLZ_Water", BAY + "M_Bay_Water"],
    "jet": [PLZ + "M_PLZ_Jet", PLZ + "M_PLZ_Glow"],
    "glow": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "black": [SF + "M_SF_Black", LX + "M_Lifex_Black"],
    "blackmetal": [SF + "M_SF_BlackMetal", PLZ + "M_PLZ_DarkMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SF + "M_SF_BrassGold", LX + "M_Lifex_Bronze"],
    "glass": [SF + "M_SF_Glass", RB + "M_RB_Glass"],
    "foliage": [SF + "M_SF_Foliage", LX + "M_Lifex_LeafA"],
    "slat": [PD + "M_ParkX_BenchSlat"],
    "bottle": [SF + "M_SF_Bottle", SF + "M_SF_Glass"],
    "bulb": [LX + "M_Lifex_BulbWarm"],
    "lantern": [RB + "M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "shelfglow": [LX + "M_Lifex_ShelfGlow", SG + "M_SGN_GlowWarm"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "leaf": [PD + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": [PD + "MI_ParkX_Leaf_lime", PD + "MI_ParkX_Leaf_plane"],
    "leaf3": [PD + "MI_ParkX_Leaf_oak", PD + "MI_ParkX_Leaf_orn"],
    "fern": [PD + "MI_ParkX_Leaf_shrub_a", PLZ + "M_PLZ_LeafA"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_b", PD + "MI_ParkX_Leaf_shrub_c"],
    "hedge": [PD + "M_ParkX_HedgeCore", PD + "MI_ParkX_Leaf_shrub_b"],
    "bloom": [PD + "M_ParkX_Bloom", LX + "M_Lifex_Bloom"],
    "flowerwhite": [LX + "M_Lifex_FlowerWhite", PD + "M_ParkX_Bloom"],
    "flowerred": [LX + "M_Lifex_FlowerRed", PD + "M_ParkX_Bloom"],
    "flowergold": [LX + "M_Lifex_FlowerGold", LX + "M_Lifex_Bloom"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "M_SF_Planter"],
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

BAR_NAMES = ["FALLS HOUSE", "MIST & MALT", "THE CASCADE ROOM",
             "FERN FALLS BAR", "WHITEWATER LOUNGE", "THE SPILLWAY"]
SITE_HX, SITE_HY = 1500.0, 1100.0   # half extents of one bar site, 30 x 22 m
FLAT_TOL = 150.0                    # max traced ground spread under a site (cm)
WATER_TOL = 5.0
MAX_BARS = 6
MAX_LIGHTS = 18

POOL_CX, POOL_CY, POOL_RX, POOL_RY = -350.0, -250.0, 460.0, 320.0
FALLS_CX, FALLS_CY = -950.0, -250.0
DECK_CX, DECK_CY, DECK_W, DECK_D = 100.0, 550.0, 1000.0, 700.0

LOG = []
COUNT = {}
SKIPPED = []
SEQ = {"text": 0, "light": 0}
M = {}
_capped = [False]
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"
LEAF_MESH_A = "/Game/Bay/ParkDetail/SM_ParkX_LeafA"
LEAF_MESH_B = "/Game/Bay/ParkDetail/SM_ParkX_LeafB"
PALM_MESH = "/Game/Exterior/Props/SM_ext_palm"
SHRUB_MESH = "/Game/Exterior/Props/SM_ext_shrub"
# Photoreal pass (job 540): real meshes for the pieces that were engine shapes.
ROUND_PLANTER = "/Game/City/StreetLife/SM_Lifex_RoundPlanter"  # foot z 0, rim top z 50, r 61 at scale 1
SLAT_SEAT = "/Game/Bay/ParkDetail/SM_ParkX_SlatSeat"   # 180 long, 9 deep, 4 thick, centred, eased edges
SLAT_BACK = "/Game/Bay/ParkDetail/SM_ParkX_SlatBack"   # 180 long, 3 deep, 8 thick, centred
BENCH_BAR = "/Game/Bay/ParkDetail/SM_ParkX_Bar"        # 100 cm chamfered steel bar, centred
TERRX_ROCKS = ("/Game/Bay/TerrainDetail/SM_Terrx_Rock1", "/Game/Bay/TerrainDetail/SM_Terrx_Rock2")
WALLX_STONES = tuple("/Game/Bay/SeawallDetail/SM_Wallx_Stone%d" % i for i in range(6))
ROCK_MESHES = TERRX_ROCKS + WALLX_STONES


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only. A key with nothing loadable stops the run before anything is
    destroyed (RULES.md checklist item 8)."""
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
        raise RuntimeError(f"required text material missing: {TEXT_MAT}")
    for mesh_path in (LEAF_MESH_A, LEAF_MESH_B, PALM_MESH, SHRUB_MESH, ROUND_PLANTER,
                      SLAT_SEAT, SLAT_BACK, BENCH_BAR) + ROCK_MESHES:
        if not eal.does_asset_exist(mesh_path):
            raise RuntimeError(f"required mesh missing: {mesh_path}")
    log(f"materials: {len(M)} existing materials loaded, none created")


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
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


NO_SHADOW = ("glow", "bulb", "glass", "jet", "foam", "bloom", "flower", "counter")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A bar builds into its own Batch, merged only
    when the whole bar succeeds.

    NOTE: box/cyl/ell/cone take centre positions and full sizes (engine-centred 100 cm
    shapes), while Frame.box takes bottom/top heights above the frame. They must not be
    mixed up.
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

    def cone(self, label, mk, x, y, zc, length, r, yaw=0.0):
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, zc, yaw, 0.0, 0.0, r / 50.0, r / 50.0, length / 100.0))

    def mesh(self, label, mesh, mk, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        sy = sx if sy is None else sy
        sz = sx if sz is None else sz
        self._put(label, mesh, mk, xform(x, y, z, yaw, pitch, roll, sx, sy, sz))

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
            shadow = not (mk and any(w in mk for w in NO_SHADOW))
            ism_actor(f"{label}_{mk or 'mesh'}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      M[mk] if mk else None, ts, shadow)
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
    """A small point light, no shadows (Map Check: no shadows a light doesn't need)."""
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

    def cone(self, label, mk, lx, ly, z0, z1, r, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw + yaw)

    def mesh(self, label, mesh, mk, lx, ly, zc, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        x, y = self.world(lx, ly)
        self.b.mesh(label, mesh, mk, x, y, self.oz + zc, self.yaw + yaw, pitch, roll, sx, sy, sz)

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


def keepout(x, y):
    """True when x, y is inside the River Walk keep-out (never build there)."""
    if RWK is None:
        return False
    try:
        return bool(RWK.rw_keepout(x, y))
    except Exception:  # noqa: BLE001
        return False


# ------------------------------------------------------------------ small parts
def boulder(f, rng, lx, ly, z0, s):
    """A half-buried irregular rock: a real faceted rock mesh (SM_Terrx_Rock / SM_Wallx_Stone)
    at the old ellipsoid's size and spot, never a smooth ball (photoreal pass, job 540)."""
    f.mesh("boulder", rng.choice(ROCK_MESHES), rng.choice(("stone", "stonedark", "granite")),
           lx, ly, z0 + s * 0.28, yaw=rng.uniform(0.0, 360.0),
           pitch=rng.uniform(-8.0, 8.0), roll=rng.uniform(-8.0, 8.0),
           sx=s * rng.uniform(0.85, 1.2) / 50.0, sy=s * rng.uniform(0.7, 1.05) / 50.0,
           sz=s * rng.uniform(0.42, 0.62) / 42.0)
    bump("boulders")


def stone_lantern(f, rng, lx, ly, z0, s=1.0):
    """A Japanese stone lantern (toro): base, stem, firebox with warm panes, cap and jewel."""
    f.cyl("toro_base", "stone", lx, ly, z0, z0 + 22.0 * s, 30.0 * s)
    f.cyl("toro_stem", "stone", lx, ly, z0 + 20.0 * s, z0 + 92.0 * s, 12.0 * s)
    f.box("toro_box", "stone", lx, ly, z0 + 92.0 * s, z0 + 132.0 * s, 44.0 * s, 44.0 * s)
    for dx, dy in ((22.5 * s, 0.0), (-22.5 * s, 0.0), (0.0, 22.5 * s), (0.0, -22.5 * s)):
        if dx:
            f.box("toro_pane", "lantern", lx + dx, ly + dy, z0 + 100.0 * s, z0 + 124.0 * s,
                  3.0, 20.0 * s)
        else:
            f.box("toro_pane", "lantern", lx + dx, ly + dy, z0 + 100.0 * s, z0 + 124.0 * s,
                  20.0 * s, 3.0)
    f.ell("toro_glow", "bulb", lx, ly, z0 + 112.0 * s, 8.0 * s, 8.0 * s, 8.0 * s)
    f.box("toro_cap", "stonedark", lx, ly, z0 + 132.0 * s, z0 + 150.0 * s, 64.0 * s, 64.0 * s)
    f.ell("toro_jewel", "stone", lx, ly, z0 + 158.0 * s, 8.0 * s, 8.0 * s, 10.0 * s)
    bump("stone lanterns")


def tiki(f, rng, lx, ly, z0):
    """A tiki torch: dark pole, brass collar, a black cup and a warm flame."""
    f.cyl("tiki_pole", "blackmetal", lx, ly, z0 - 5.0, z0 + 148.0, 3.2)
    f.cyl("tiki_foot", "blackmetal", lx, ly, z0 - 4.0, z0 + 6.0, 9.0)
    f.cyl("tiki_collar", "brass", lx, ly, z0 + 138.0, z0 + 150.0, 5.4)
    f.cyl("tiki_cup", "blackmetal", lx, ly, z0 + 148.0, z0 + 170.0, 6.6)
    f.ell("tiki_flame", "glow", lx, ly, z0 + 184.0, 4.6, 4.6, 13.0)
    f.ell("tiki_flame_core", "bulb", lx, ly, z0 + 182.0, 2.2, 2.2, 7.0)
    bump("tiki torches")


def lantern_post(f, rng, lx, ly, z0):
    f.cyl("lamp_base", "blackmetal", lx, ly, z0 - 2.0, z0 + 30.0, 10.0)
    f.cyl("lamp_pole", "blackmetal", lx, ly, z0 + 28.0, z0 + 208.0, 4.0)
    f.box("lamp_head", "blackmetal", lx, ly, z0 + 204.0, z0 + 212.0, 22.0, 22.0)
    f.box("lamp_glass", "lantern", lx, ly, z0 + 212.0, z0 + 246.0, 17.0, 17.0)
    f.cone("lamp_cap", "blackmetal", lx, ly, z0 + 244.0, z0 + 268.0, 16.0)
    bump("lantern posts")


def bench(f, rng, lx, ly, z0, yaw):
    """A park bench, 1.8 m: pale-grey composite slats (SM_ParkX_SlatSeat/SlatBack) on black
    steel frames (SM_ParkX_Bar), the out_park.py bench construction, no engine cubes;
    it faces local -x of its turn (photoreal pass, job 540)."""
    bf = f.sub(lx, ly, yaw, 0.0)
    for k in range(3):
        bf.mesh("bench_slat", SLAT_SEAT, "slat", -18.0 + k * 14.0, 0.0, 44.0)
    for k in range(2):
        bf.mesh("bench_back", SLAT_BACK, "slat", 22.0, 0.0, 63.0 + k * 16.0)
    for sy in (-80.0, 80.0):
        bf.mesh("bench_frame", BENCH_BAR, "blackmetal", 0.0, sy, 23.0, sx=0.46, sy=0.06, sz=0.46)
        bf.mesh("bench_frame", BENCH_BAR, "blackmetal", 24.0, sy, 65.5, sx=0.05, sy=0.06, sz=0.41)
    bump("benches")


def palm(f, rng, lx, ly, z0, h):
    """A real palm mesh at h cm tall (the mesh is ~9.5 m at scale 1, pivot at its base)."""
    s = h / 950.0
    f.mesh("palm", PALM_MESH, None, lx, ly, z0 - 2.0, yaw=rng.uniform(0.0, 360.0), sx=s,
           sy=s * rng.uniform(0.92, 1.08), sz=s)
    bump("palms")


def shrub(f, rng, lx, ly, z0, s=1.0):
    f.mesh("shrub", SHRUB_MESH, None, lx, ly, z0 - 1.0, yaw=rng.uniform(0.0, 360.0), sx=s,
           sy=s * rng.uniform(0.85, 1.15), sz=s * rng.uniform(0.8, 1.2))
    bump("shrubs")


def fern_clump(f, rng, lx, ly, z0, s=1.0):
    """A fern clump: a low dark heart under three SM_ParkX_LeafA/B leaf-card clusters,
    not flattened leaf ellipsoids that read as green discs (photoreal pass, job 540)."""
    f.ell("fern_heart", "fern", lx, ly, z0 + 6.0 * s, 22.0 * s, 22.0 * s, 6.0 * s)
    for _ in range(3):
        a = rng.uniform(0.0, 360.0)
        dx, dy = rel(0.0, 0.0, a, rng.uniform(0.0, 20.0) * s, 0.0)
        fs = rng.uniform(0.5, 0.7) * s
        f.mesh("fern", LEAF_MESH_A if rng.random() < 0.5 else LEAF_MESH_B,
               rng.choice(("fern", "leaf", "leaf2")), lx + dx, ly + dy,
               z0 + rng.uniform(12.0, 18.0) * s, yaw=a,
               sx=fs, sy=fs * rng.uniform(0.9, 1.1), sz=fs * rng.uniform(0.26, 0.34))
    bump("ferns")


def flower_clump(f, rng, lx, ly, z0):
    for _ in range(rng.randint(3, 6)):
        dx, dy = rel(0.0, 0.0, rng.uniform(0.0, 360.0), rng.uniform(0.0, 30.0), 0.0)
        f.ell("flower", rng.choice(("flowerwhite", "flowerred", "flowergold", "bloom")),
              lx + dx, ly + dy, z0 + rng.uniform(18.0, 40.0), rng.uniform(6.0, 11.0),
              rng.uniform(6.0, 11.0), rng.uniform(5.0, 8.0))
    bump("flower clumps")


# ------------------------------------------------------------------ the pool
def build_pool(f, rng):
    """The pool the falls pour into: two-course elliptical stone rim (open at the inlet on
    the -x side), dark floor, still water, foam off the falls, entry steps, koi, lilies."""
    pf = Frame(f.b, POOL_CX, POOL_CY, f.oz, f.yaw)
    n = 30
    ring = [(math.cos(math.radians(k * 360.0 / n)) * POOL_RX,
             math.sin(math.radians(k * 360.0 / n)) * POOL_RY) for k in range(n)]

    def inlet(mx, my):
        """True at the falls inlet (due -x): the rim stays open so the falls visibly feed the pool."""
        return abs(math.atan2(my / POOL_RY, mx / POOL_RX) - math.pi) < 0.16

    for k in range(n):
        x0, y0 = ring[k]
        x1, y1 = ring[(k + 1) % n]
        x, y = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        if inlet(x, y):
            continue
        yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
        seg = math.hypot(x1 - x0, y1 - y0)
        pf.boxc("pool_rim", "granite", x, y, 8.0, seg + 8.0, 60.0, 36.0, yaw=yaw)
    for k in range(n):      # cap course over the rim, wider so it covers the rim joints
        x0, y0 = ring[k]
        x1, y1 = ring[(k + 1) % n]
        x, y = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        if inlet(x, y):
            continue
        yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
        seg = math.hypot(x1 - x0, y1 - y0)
        pf.boxc("pool_cap", "palestone", x, y, 29.6, seg, 72.0, 6.0, yaw=yaw)
    pf.ell("pool_floor", "stonedark", 0.0, 0.0, 2.0, POOL_RX - 30.0, POOL_RY - 30.0, 4.0)
    pf.ell("pool_water", "water", 0.0, 0.0, 14.0, POOL_RX - 40.0, POOL_RY - 40.0, 2.5)
    # submerged entry steps on the deck (+y) side, kept inside the rim line
    for i, (tz, tw) in enumerate(((24.0, 150.0), (14.0, 110.0))):
        pf.boxc("pool_step", "palestone", 60.0, POOL_RY - 140.0 - i * 45.0, tz, 220.0, tw, 5.0)
    for _ in range(8):      # foam drifting off the falls entry
        pf.ell("foam", "white", -POOL_RX + rng.uniform(30.0, 170.0), rng.uniform(-140.0, 140.0),
               17.0 + rng.uniform(0.0, 3.0), rng.uniform(8.0, 18.0), rng.uniform(7.0, 14.0), 2.8)
    for _ in range(8):      # koi in white, red and gold
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(0.15, 0.55)
        kx = math.cos(a) * (POOL_RX - 120.0) * rr
        ky = math.sin(a) * (POOL_RY - 100.0) * rr
        mk = rng.choice(("flowerwhite", "flowerred", "flowergold"))
        pf.ell("koi", mk, kx, ky, 17.0, rng.uniform(11.0, 15.0), rng.uniform(4.0, 5.5), 2.0, yaw=a)
        tx, ty = rel(kx, ky, a + 180.0, 11.0, 0.0)
        pf.ell("koi_tail", mk, tx, ty, 17.0, 6.0, 3.0, 1.5, yaw=a)
    for _ in range(6):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(0.3, 0.7)
        lx = math.cos(a) * (POOL_RX - 110.0) * rr
        ly = math.sin(a) * (POOL_RY - 90.0) * rr
        pf.cyl("lily", "leaf2", lx, ly, 17.0, 19.0, rng.uniform(10.0, 18.0))
        if rng.random() < 0.4:
            pf.ell("lotus", "flowerwhite", lx + 4.0, ly + 2.0, 22.0, 5.0, 5.0, 4.0)
    pf.light("pool_glow", 0.0, 0.0, 60.0, 260.0, 900.0, (190, 225, 255))
    bump("pools")


# ------------------------------------------------------------------ the waterfall
def build_falls(f, rng):
    """The man-made rock falls at the pool's west end: stacked boulders round a dark body,
    a pale spillway lip, a falling sheet with a bright streak, two side trickles, two
    cascade ledge basins, foam, spray and mist."""
    ff = Frame(f.b, FALLS_CX, FALLS_CY, f.oz, f.yaw)   # local +x faces the pool
    # dark body so no daylight shows through the boulder gaps (its top stays under the lip)
    ff.box("fall_body", "stonedark", -60.0, 0.0, 0.0, 390.0, 150.0, 460.0)
    # two flanking piles of stacked boulders with an open central chute (|y| < 190 stays
    # clear of rock in front of x -40, so the falling sheet pours freely into the pool)
    for _ in range(14):
        lx = rng.uniform(-260.0, 60.0)
        ly = rng.uniform(-280.0, 280.0)
        if lx > -40.0 and abs(ly) < 190.0:
            continue
        boulder(ff, rng, lx, ly, 0.0, rng.uniform(90.0, 130.0))
    for _ in range(12):
        lx = rng.uniform(-220.0, -20.0)
        ly = rng.uniform(-220.0, 220.0)
        if lx > -40.0 and abs(ly) < 190.0:
            continue
        boulder(ff, rng, lx, ly, 140.0, rng.uniform(70.0, 105.0))
    # crest boulders flanking the spillway notch (the notch stays open at ly 0 +- 110)
    boulder(ff, rng, -60.0, 180.0, 280.0, 95.0)
    boulder(ff, rng, -60.0, -180.0, 280.0, 92.0)
    boulder(ff, rng, -140.0, 120.0, 330.0, 75.0)
    boulder(ff, rng, -140.0, -120.0, 330.0, 72.0)
    # spillway lip: pale stone slabs the water leaves from
    ff.box("spill_lip", "palestone", 115.0, 0.0, 392.0, 422.0, 150.0, 220.0)
    ff.box("spill_cheek_a", "granite", 115.0, 125.0, 396.0, 430.0, 150.0, 30.0)
    ff.box("spill_cheek_b", "granite", 115.0, -125.0, 396.0, 430.0, 150.0, 30.0)
    # the falling sheet and its brighter inner streak (bottoms run below the pool surface)
    ff.box("fall_sheet", "water", 185.0, 0.0, 14.0, 396.0, 4.0, 200.0)
    ff.box("fall_streak", "jet", 188.0, 0.0, 30.0, 388.0, 2.0, 64.0)
    # two side trickles off the flanking piles
    for sy in (190.0, -190.0):
        ff.box("trickle", "water", 40.0, sy, 130.0, 300.0, 3.0, 56.0)
        ff.box("trickle_streak", "jet", 42.0, sy, 140.0, 290.0, 2.0, 18.0)
    # two cascade ledge basins on the mound flanks with mini-sheets between them, each
    # sitting on its own stack of rock so nothing floats
    for (lx, ly, lz) in ((40.0, 235.0, 235.0), (40.0, -235.0, 125.0)):
        boulder(ff, rng, lx, ly, 40.0, 120.0)
        boulder(ff, rng, lx, ly, 150.0, 95.0)
        ff.box("ledge_basin", "granite", lx, ly, lz - 6.0, lz + 14.0, 120.0, 130.0)
        ff.box("ledge_water", "water", lx, ly, lz + 14.0, lz + 17.0, 96.0, 106.0)
        ff.box("ledge_sheet", "water", lx + 62.0, ly, lz - 90.0, lz + 14.0, 3.0, 80.0)
    # foam where the sheets land, spray above it, fine mist drifting off
    for _ in range(9):
        ff.ell("foam", "white", 150.0 + rng.uniform(0.0, 130.0), rng.uniform(-120.0, 120.0),
               20.0 + rng.uniform(0.0, 4.0), rng.uniform(8.0, 18.0), rng.uniform(7.0, 14.0), 3.0)
    for _ in range(8):
        ff.ell("spray", "jet", 140.0 + rng.uniform(0.0, 110.0), rng.uniform(-100.0, 100.0),
               60.0 + rng.uniform(0.0, 90.0), rng.uniform(3.0, 6.0), rng.uniform(3.0, 6.0),
               rng.uniform(7.0, 16.0))
    for _ in range(10):
        ff.ell("mist", "jet", 170.0 + rng.uniform(0.0, 200.0), rng.uniform(-150.0, 150.0),
               90.0 + rng.uniform(0.0, 160.0), rng.uniform(9.0, 20.0), rng.uniform(9.0, 20.0),
               rng.uniform(9.0, 20.0))
    # ferns tucked between the base boulders, lit by the pool glow
    for _ in range(5):
        fern_clump(ff, rng, rng.uniform(-120.0, 160.0), rng.choice((-1.0, 1.0)) * rng.uniform(240.0, 320.0),
                   0.0, rng.uniform(0.9, 1.3))
    bump("waterfalls")


# ------------------------------------------------------------------ the bar deck
def build_deck(f, rng, name):
    """The bar deck south-east of the pool, behind a glass rail: paver deck, counter and
    back bar, stools, pergola, festoon lights, lounge with a fire bowl, planters, hedge
    and a lit invented name."""
    df = Frame(f.b, DECK_CX, DECK_CY, f.oz, f.yaw)
    hw, hd = DECK_W / 2.0, DECK_D / 2.0
    # deck slab and granite edge (the slab foot runs below grade so nothing floats)
    df.box("deck_slab", "pavers", 0.0, 0.0, -6.0, 8.0, DECK_W, DECK_D)
    for sy in (-1.0, 1.0):
        df.box("deck_edge", "granite", 0.0, sy * (hd + 6.0), 7.6, 9.6, DECK_W + 24.0, 12.0)
        df.box("deck_edge", "granite", sy * (hw + 6.0), 0.0, 7.6, 9.6, 12.0, DECK_D)
    df.box("deck_step", "stone", hw + 35.0, 0.0, -6.0, 6.5, 70.0, 260.0)
    # glass rail on the pool sides (west and south): a steel shoe at the deck, glass
    # panels between steel posts, a top rail over the posts
    for lx in (-440.0, -220.0, 0.0, 220.0, 440.0):
        df.box("rail_post", "steel", lx, -hd + 4.0, 8.0, 118.0, 6.0, 6.0)
    df.box("rail_shoe_s", "steel", 0.0, -hd + 4.0, 8.0, 30.0, DECK_W - 30.0, 10.0)
    df.box("rail_glass_s", "glass", 0.0, -hd + 4.0, 30.0, 118.0, DECK_W - 30.0, 2.0)  # meets the top rail
    df.box("rail_top_s", "steel", 0.0, -hd + 4.0, 118.0, 124.0, DECK_W - 20.0, 8.0)
    for ly in (-330.0, -165.0, 0.0, 165.0, 330.0):
        df.box("rail_post", "steel", -hw + 4.0, ly, 8.0, 118.0, 6.0, 6.0)
    df.box("rail_shoe_w", "steel", -hw + 4.0, 0.0, 8.0, 30.0, 10.0, DECK_D - 30.0)
    df.box("rail_glass_w", "glass", -hw + 4.0, 0.0, 30.0, 118.0, 2.0, DECK_D - 30.0)  # meets the top rail
    df.box("rail_top_w", "steel", -hw + 4.0, 0.0, 118.0, 124.0, 8.0, DECK_D - 20.0)
    # counter along the north side, stools facing it
    df.box("bar_body", "stone", 0.0, 220.0, 8.0, 104.0, 380.0, 60.0)
    df.box("bar_top", "palestone", 0.0, 220.0, 103.5, 112.0, 400.0, 76.0)
    df.box("bar_foot", "brass", 0.0, 184.0, 22.0, 28.0, 360.0, 5.0)
    for k in range(3):
        tx = -120.0 + k * 120.0
        df.cyl("bar_tap", "brass", tx, 220.0, 112.0, 150.0, 3.0)
        df.box("bar_tap_head", "brass", tx, 220.0, 148.0, 156.0, 8.0, 8.0)
    for k in range(4):
        gy = 130.0 + k * 60.0
        df.cyl("bar_glass_stem", "glass", -140.0, gy, 112.0, 120.0, 1.2)
        df.cyl("bar_glass", "glass", -140.0, gy, 120.0, 134.0, 3.6)
    df.cyl("bar_candle", "lantern", 150.0, 220.0, 112.0, 122.0, 4.0)
    for k in range(4):      # stools south of the counter, facing it
        sx = -135.0 + k * 90.0
        df.cyl("stool_seat", "white", sx, 130.0, 74.0, 82.0, 17.0)
        df.cyl("stool_pole", "blackmetal", sx, 130.0, 8.0, 76.0, 3.0)
        df.cyl("stool_base", "blackmetal", sx, 130.0, 8.0, 11.0, 18.0)
        df.cyl("stool_ring", "blackmetal", sx, 130.0, 30.0, 33.0, 14.0)   # foot ring (job 540)
    bump("stools")
    # back bar against the north hedge: foliage wall, glass shelves, lit bottles, glow
    df.box("back_base", "stone", 0.0, 312.0, 8.0, 92.0, 360.0, 42.0)
    df.box("back_top", "palestone", 0.0, 312.0, 91.5, 98.0, 370.0, 50.0)
    df.box("back_wall", "foliage", 0.0, 330.0, 98.0, 262.0, 380.0, 10.0)
    for k in range(2):
        df.box("back_shelf", "glass", 0.0, 316.0, 126.0 + k * 48.0, 130.0 + k * 48.0, 330.0, 26.0)
        df.box("back_glow", "shelfglow", 0.0, 317.0, 130.0 + k * 48.0, 132.0 + k * 48.0, 322.0, 22.0)
        for j in range(7):
            bx = -132.0 + j * 44.0 + rng.uniform(-6.0, 6.0)
            bh = rng.uniform(16.0, 26.0)
            df.cyl("bottle", rng.choice(("bottle", "glass", "glow", "flowergold")), bx, 316.0,
                   132.0 + k * 48.0, 132.0 + k * 48.0 + bh, rng.uniform(3.0, 4.2))
            df.cyl("bottle_neck", "glass", bx, 316.0, 132.0 + k * 48.0 + bh,
                   132.0 + k * 48.0 + bh + 6.0, 1.6)
    # pergola over the counter and stools, vines on the rafters
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            df.box("perg_post", "blackmetal", sx * 240.0, 190.0 + sy * 130.0, 8.0, 292.0, 12.0, 12.0)
    for sy in (-1.0, 1.0):
        df.box("perg_beam", "blackmetal", 0.0, 190.0 + sy * 130.0, 278.0, 292.0, 500.0, 10.0)
    for i in range(8):
        px = -250.0 + 500.0 * i / 7.0
        df.box("perg_rafter", "blackmetal", px, 190.0, 292.0, 300.0, 6.0, 280.0)
    for _ in range(20):
        df.mesh("perg_vine", rng.choice((LEAF_MESH_A, LEAF_MESH_B)), rng.choice(("leaf", "leaf2", "fern")),
                rng.uniform(-250.0, 250.0), 190.0 + rng.uniform(-140.0, 140.0),
                rng.uniform(296.0, 312.0), yaw=rng.uniform(0.0, 360.0),
                sx=rng.uniform(0.35, 0.7), sy=rng.uniform(0.35, 0.7), sz=rng.uniform(0.2, 0.35))
    # festoon wires across the lounge half with warm bulbs
    for k in range(2):
        ax, az = -380.0 + k * 120.0, 270.0
        bx = 60.0 - k * 120.0
        ay = -300.0
        bulbs = 7
        for i in range(bulbs):
            t0, t1 = i / float(bulbs), (i + 1) / float(bulbs)
            p0 = (ax + (bx - ax) * t0, ay, az - 40.0 * 4.0 * t0 * (1.0 - t0))
            p1 = (ax + (bx - ax) * t1, ay, az - 40.0 * 4.0 * t1 * (1.0 - t1))
            seg = math.hypot(p1[0] - p0[0], p1[2] - p0[2]) or 1.0
            df.rod("festoon_wire", "blackmetal", (p0[0] + p1[0]) / 2.0, ay, (p0[2] + p1[2]) / 2.0,
                   seg, 0.6, yaw=0.0,
                   pitch=-math.degrees(math.acos(max(-1.0, min(1.0, (p1[2] - p0[2]) / seg)))))
            df.ell("festoon_bulb", "bulb", p1[0], ay, p1[2] - 4.0, 3.0, 3.0, 4.5)
    # hanging lanterns under the pergola (cords reach the rafter undersides at 292, job 540)
    for k in range(3):
        lx = -160.0 + k * 160.0
        df.cyl("hang_cord", "blackmetal", lx, 190.0, 240.0, 292.0, 0.8)
        df.cyl("hang_cap", "blackmetal", lx, 190.0, 232.0, 240.0, 9.0)
        df.ell("hang_body", "lantern", lx, 190.0, 222.0, 9.0, 9.0, 12.0)
        df.cyl("hang_base", "blackmetal", lx, 190.0, 208.0, 212.0, 6.0)
    # lounge: two sofas facing each other across a table, a fire bowl beside them
    for sy in (-1.0, 1.0):
        df.box("sofa_base", "white", -300.0, -160.0 + sy * 60.0, 8.0, 40.0, 170.0, 66.0)
        df.box("sofa_back", "white", -300.0, -160.0 + sy * 92.0, 40.0, 78.0, 170.0, 10.0)
        for ex in (-80.0, 80.0):
            df.box("sofa_arm", "white", -300.0 + ex, -160.0 + sy * 60.0, 40.0, 58.0, 10.0, 66.0)
    df.cyl("lounge_table", "palestone", -300.0, -160.0, 44.0, 50.0, 40.0)   # was a glowing top (job 540)
    df.cyl("lounge_stem", "blackmetal", -300.0, -160.0, 8.0, 44.0, 3.0)
    df.cyl("lounge_candle", "lantern", -300.0, -160.0, 50.0, 62.0, 4.0)
    df.cyl("fire_bowl", "blackmetal", -140.0, -160.0, 8.0, 34.0, 34.0)
    df.cyl("fire_glow", "glow", -140.0, -160.0, 34.0, 38.0, 28.0)
    df.ell("fire_flame", "glow", -140.0, -160.0, 52.0, 12.0, 12.0, 16.0)
    # planters at the deck corners: the lathe-turned SM_Lifex_RoundPlanter (foot z 0, rim top
    # z 50, r 61 at scale 1, scaled to r 55) with soil just under the rim and a fern clump;
    # the old square box planters read as concrete blocks (photoreal pass, job 540)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            px, py = sx * (hw - 60.0), sy * (hd - 60.0)
            if sy < 0 and sx < 0:
                continue    # leave the lounge corner planting to the hedge side
            rs = 55.0 / 61.0
            rim = 50.0 * rs
            df.mesh("deck_planter", ROUND_PLANTER, "planter", px, py, 8.0, sx=rs, sy=rs, sz=rs)
            df.cyl("deck_soil", "soil", px, py, 8.0 + rim - 6.0, 8.0 + rim - 2.0, 45.0)
            fern_clump(df, rng, px, py, 8.0 + rim - 4.0, 0.9)
    # hedge screen on the lawn behind the back bar (clear of the deck and the wall)
    for k in range(5):
        df.box("deck_hedge", "hedge", -200.0 + k * 100.0, 405.0, 0.0, 140.0, 80.0, 60.0)
        df.ell("deck_hedge_top", "hedge", -200.0 + k * 100.0, 405.0, 148.0, 42.0, 32.0, 16.0)
    # lit fascia name over the back bar, facing the deck (local -y). Job 540: the panel top
    # drops from 286 to 274 so it clears the pergola beam (278-292 at ly 320), it butts the
    # back wall (front face at 325) with a 5 mm bite so the faces never fight, and the glow
    # strip and lettering sit flush on its front face.
    df.box("bar_sign_panel", "black", 0.0, 318.0, 238.0, 274.0, 340.0, 15.0)
    df.box("bar_sign_glow", "glow", 0.0, 310.0, 242.0, 270.0, 2.0, 320.0)
    df.text("bar_name", name, 0.0, 308.0, 256.0, 26.0, (255, 244, 224), yaw=-90.0)
    df.light("bar_light", 0.0, 150.0, 220.0, 420.0, 900.0, (255, 200, 140))
    df.light("lounge_light", -220.0, -160.0, 190.0, 260.0, 700.0, (255, 190, 130))
    bump("bar decks")


# ------------------------------------------------------------------ site dressing
DECK_KEEP = (-550.0, 750.0, 100.0, 1050.0)    # site-local rect kept clear for the deck
POOL_KEEP = (-1000.0, 300.0, -700.0, 200.0)   # site-local rect kept clear for the pool
FALLS_KEEP = (-1500.0, -400.0, -600.0, 100.0)  # site-local rect kept clear for the falls


def on_lawn(x, y):
    """True when a site-local spot is lawn, clear of the pool, falls and deck footprints."""
    for (x0, x1, y0, y1) in (DECK_KEEP, POOL_KEEP, FALLS_KEEP):
        if x0 < x < x1 and y0 < y < y1:
            return False
    return True


def scatter(rng, tries=8):
    """A random lawn spot in the site, or None when every try landed in a footprint."""
    for _ in range(tries):
        x = rng.uniform(-1350.0, 1350.0)
        y = rng.uniform(-950.0, 950.0)
        if on_lawn(x, y):
            return (x, y)
    return None


def build_dressing(f, rng):
    """Palms, shrubs, ferns, flowers, boulders, a stone lantern, tikis, lantern posts,
    benches facing the falls, and a stepping-stone path in from the park's east side."""
    # corner palms and shrubs on open lawn, clear of the composition
    for (lx, ly, h) in ((-1250.0, 850.0, 420.0), (1300.0, -850.0, 480.0), (1250.0, 850.0, 380.0)):
        palm(f, rng, lx, ly, 0.0, h)
        shrub(f, rng, lx + 120.0, ly - 60.0, 0.0, rng.uniform(1.0, 1.6))
    for _ in range(6):
        at = scatter(rng)
        if at is not None:
            shrub(f, rng, at[0], at[1], 0.0, rng.uniform(0.9, 1.7))
    for _ in range(5):
        at = scatter(rng)
        if at is not None:
            fern_clump(f, rng, at[0], at[1], 0.0, rng.uniform(0.8, 1.2))
    for _ in range(4):
        at = scatter(rng)
        if at is not None:
            flower_clump(f, rng, at[0], at[1], 0.0)
    for _ in range(4):
        at = scatter(rng)
        if at is not None:
            boulder(f, rng, at[0], at[1], 0.0, rng.uniform(35.0, 70.0))
    # stone lantern by the pool's south-east rim; tikis and lantern posts flanking the
    # stepping-stone path where it meets the lawn
    stone_lantern(f, rng, 250.0, -750.0, 0.0, 1.0)
    tiki(f, rng, 760.0, 430.0, 0.0)
    tiki(f, rng, 760.0, 670.0, 0.0)
    lantern_post(f, rng, 1100.0, 430.0, 0.0)
    lantern_post(f, rng, 1100.0, 670.0, 0.0)
    # two benches on the lawn east of the pool, facing the falls (-x)
    bench(f, rng, 950.0, -350.0, 0.0, 0.0)
    bench(f, rng, 950.0, -50.0, 0.0, 0.0)
    # stepping-stone path from the park (east edge) to the deck steps
    x = 1450.0
    while x > 680.0:
        f.b.cyl("stepping", "palestone", x + rng.uniform(-10.0, 10.0), 550.0 + rng.uniform(-25.0, 25.0),
                4.0, 8.0, rng.uniform(34.0, 46.0), yaw=rng.uniform(0.0, 360.0))
        bump("stepping stones")
        x -= rng.uniform(65.0, 80.0)


# ------------------------------------------------------------------ one bar on one site
def try_site(batch, clear, cx, cy, yaw, bar_no, rng):
    """Try a waterfall bar centred at cx, cy. Returns its name or None (nothing kept on failure)."""
    for qx, qy in ((cx - SITE_HX, cy - SITE_HY), (cx + SITE_HX, cy - SITE_HY),
                   (cx - SITE_HX, cy + SITE_HY), (cx + SITE_HX, cy + SITE_HY), (cx, cy)):
        if keepout(qx, qy):
            log(f"skip site ({cx:.0f}, {cy:.0f}): inside the River Walk keep-out")
            return None
    pts = [(cx - SITE_HX, cy - SITE_HY), (cx + SITE_HX, cy - SITE_HY),
           (cx - SITE_HX, cy + SITE_HY), (cx + SITE_HX, cy + SITE_HY),
           (cx, cy), (cx - SITE_HX, cy), (cx + SITE_HX, cy),
           (cx, cy - SITE_HY), (cx, cy + SITE_HY)]
    zs = []
    for (qx, qy) in pts:
        z = land(clear, qx, qy)
        if z is None:
            log(f"skip site ({cx:.0f}, {cy:.0f}): no land (water or nothing under it)")
            return None
        zs.append(z)
    if max(zs) - min(zs) > FLAT_TOL:
        log(f"skip site ({cx:.0f}, {cy:.0f}): ground varies {max(zs) - min(zs):.0f} cm over limit {FLAT_TOL:.0f}")
        return None
    gz = max(zs)
    foot = min(zs) - 100.0
    if not clear.is_clear(cx - SITE_HX - 80.0, cx + SITE_HX + 80.0, cy - SITE_HY - 80.0,
                          cy + SITE_HY + 80.0, foot, gz + 950.0,
                          what=f"waterfall bar {bar_no}"):
        return None
    name = BAR_NAMES[bar_no % len(BAR_NAMES)]
    local = Batch()
    snap = dict(COUNT)
    try:
        f = Frame(local, cx, cy, gz, yaw)
        build_pool(f, rng)
        build_falls(f, rng)
        build_deck(f, rng, name)
        build_dressing(f, rng)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"bar {bar_no} FAILED at ({cx:.0f}, {cy:.0f}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - SITE_HX - 80.0, cx + SITE_HX + 80.0, cy - SITE_HY - 80.0,
                cy + SITE_HY + 80.0, foot, gz + 950.0)
    batch.merge(local)
    log(f"built {name} at ({cx:.0f}, {cy:.0f}, ground {gz:.0f}) facing {yaw:.0f} deg")
    return name


# ------------------------------------------------------------------ sites
BAYFRONT = (-3000.0, 5440.0, -12400.0, -3900.0)


def park_sites():
    """The big parks to build in: the bayfront park, then each landmark park of job 92
    (clusters of oprk_ actors). Returns (name, rect, max bars)."""
    sites = [("Bayfront park", BAYFRONT, 3)]
    pts = []
    for a in eas.get_all_level_actors():
        if a.get_actor_label().startswith("oprk_"):
            loc = a.get_location()
            pts.append((loc.x, loc.y))
    clusters = []
    for x, y in pts:
        for c in clusters:
            if math.hypot(x - c[0], y - c[1]) < 4000.0:
                c[2].append((x, y))
                break
        else:
            clusters.append([x, y, [(x, y)]])
    for i, c in enumerate(clusters):
        if len(c[2]) < 15:
            continue
        xs = [q[0] for q in c[2]]
        ys = [q[1] for q in c[2]]
        mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
        sites.append((f"Landmark park {i + 1}", (mx - 2600.0, mx + 2600.0, my - 2600.0, my + 2600.0), 2))
    return sites


def candidates(rect, park_i):
    """Candidate bar centres on a grid over the rect, shuffled with a fixed seed so re-runs
    give the same parks."""
    xs = []
    x = rect[0] + SITE_HX + 300.0
    while x <= rect[1] - SITE_HX - 300.0:
        xs.append(x)
        x += 1600.0
    ys = []
    y = rect[2] + SITE_HY + 300.0
    while y <= rect[3] - SITE_HY - 300.0:
        ys.append(y)
        y += 1600.0
    spots = [(x, y) for x in xs for y in ys]
    rng = random.Random(42300 + park_i)
    rng.shuffle(spots)
    return spots


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing asset stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    built = []                  # (park, name, cx, cy)

    for park_i, (name, rect, max_bars) in enumerate(park_sites()):
        if len(built) >= MAX_BARS:
            break
        made = 0
        for (sx, sy) in candidates(rect, park_i):
            if made >= max_bars or len(built) >= MAX_BARS:
                break
            rng = random.Random(42300 + len(built) * 131 + park_i)
            yaw = rng.uniform(0.0, 360.0)
            at = try_site(batch, clear, sx, sy, yaw, len(built), rng)
            if at is not None:
                made += 1
                built.append((name, at, sx, sy))
        if made == 0:
            SKIPPED.append(f"{name} (no bar fitted)")
            log(f"skip {name}: no waterfall bar fitted")
        else:
            log(f"{name}: {made} waterfall bar(s) placed")

    batch.flush()
    log("built: " + (", ".join(f"{n} ({p})" for p, n, _, _ in built) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    if len(built) < 2:
        log(f"ERROR: only {len(built)} bar(s) built; job 423 asks for bars (plural) in the big "
            "parks (every park was tried; see the skip lines above)")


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
