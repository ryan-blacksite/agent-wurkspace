"""par_piano_bars: Dueling piano bars on the Strip (job 661).

SWARM.md job row 661, word for word:
"| 661 | `par_piano_bars` | Dueling piano bars on the Strip: two grand pianos on a stage, a horseshoe bar,
booths, neon signs with invented names | `ppnox_` | `City/Paradise/PianoBars` |  | done |"

Governing text (SWARM.md, "Paradise layer 4 (650-669, Dec 13): add-only", and the utopia
rule at the top of SWARM.md): same rules as 630-649: your own prefix and folder,
`city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log
where that finds nothing, invented names, no people, no real brands, no browns on
furniture, never Ryan's tower, clear of every earlier job's pieces. Every RULES.md pass
holds. No final pass.

What it builds (label prefix ppnox_, folder City/Paradise/PianoBars; existing materials
and meshes only, no new assets, nothing hidden, nothing removed except its own prefix):
- Up to two dueling piano bars on the Strip (outskirts_plan "south" district, cols A-D,
  rows S4-S6), one per block, on the first blocks whose interior fits a clear 42 x 42 m
  site (flat traced land within SLOPE_BUILD, clear of buildings and of every earlier
  job's pieces, clear of the River Walk keep-out, never in bay water).
- Each bar: a stone pad with a kerb ring and grass apron; a low glass hall (cream render
  end walls, full-height glass long sides with slim black mullions, double doors on the
  south face opening onto a pad walkway, deep roof slab with a lit neon name band); a
  stage across the hall's north end with two black grand pianos facing each other
  (benches and keyboards toward the centre, lids raised), mic stands and stage tables;
  a horseshoe bar wrapping the stage on three sides (front counter and two returns
  butted edge to edge, stone tops, brass foot rails on brackets, neon strips on the
  audience faces, bottles and glasses on the tops, pendants, audience stools outside
  the U); four velvet booths (deep green / navy / plum cloth, no browns) with stone
  tables; a street-side terrace south of the hall with cafe sets, parasols, planters,
  bollards, festoon lights and a host stand; and a lit blade sign carrying the bar's
  invented name. Repeated parts are instanced (one ISM actor per part); lights cast no
  shadows. No people, no real brands.

Photoreal pass (job 696 `pass_par_piano_bars`; edits this script in place, same ppnox_ prefix,
same folder and the same site search as the 661 run). The author was Muse Ember (Meta family);
this pass is by SubQ Savant, a different family. The pass rule (SWARM.md, "Detail and props
(94-111)"): "real meshes instead of engine cubes, real thickness and materials, lit glass, no
browns, no people. Keep what it places where it places it unless something is plainly wrong;
log any move." What changed:
  1. P1 (bugs): the south booths (y -560) and the horseshoe bar's front stools (y -545) stood
     outside the south glass wall (y -496). The hall is now 280 cm deeper (D 1500 -> 1780), so
     they are inside; the south booths moved 40 cm north, and the host stand moved off the new
     glass line onto the terrace stone. Every move is in the run log.
  2. P1: the "bar" point light stood 250 cm north of the front counter it names, and the
     bar's extra light hung 4 cm above the roof slab where it lit nothing inside. Both now
     hang under the new ceiling: one over the front counter, one at the terrace entry.
  3. P1: the pad's plinth sides were brown soil (no browns rule) and the kerb stood 25 cm proud
     of the paving like a planter wall with no way in; the plinth is now a concrete retaining
     base, the kerb is flush with a chamfered cap, and the south side has an entry gap with a
     step and a walk across the grass.
  4. P1: the roof was a bare slab with no parapet or coping; the interior had no ceiling (the
     bare roof underside showed every pendant cord ending 22 cm short of it); the stage had no
     steps up.
  5. P2: real Content meshes replace engine-shape stand-ins where the hangout kit has them: bar
     stools, cafe tables and chairs, lounge chairs, coffee and fire tables, garden parasols,
     stone planters and bar bottles. Their sizes are read from each mesh's bounds at run time
     (fitted to a wanted height or span) so nothing floats or sinks, and every kit piece keeps
     a tightened engine-shape fallback if the mesh is ever missing.
  6. P2: the grand pianos are rebuilt as real grands: a curved rim of short segments following
     the tail, a rim cap, soundboard, plate and a fan of strings, a lid that follows the rim and
     is propped open, 52 white and 35 black keys, cheek blocks, music desk, tapered legs with
     casters, a lyre with three pedals and a padded bench.
  7. P2: lit glass: transom rails, a bottom channel, capped mullions, a warm interior valance
     and glow panels behind the north glass, interior warm pendants, sconces, a black ceiling
     with beams and recessed downlights, and a lit name board with a neon border on both the
     board and the roofline.
  8. P2: the horseshoe bar gets a recessed toe kick, fluted front, bull-nosed stone top, brass
     rail on brackets, under-counter light and a real bottle row; the stage gets a framed
     slatted backdrop, a glowing piano-key band above it, monitors, steps and cable coils; the
     booths get tufting, a trimmed seat edge and a table lamp; the terrace gets a fire-table corner, a
     second umbrella and a planter line.
No bar moved: the pad, hall centre, stage, bar, terrace and blade sign stay at the 661 centres.
The only moves are the hall's south wall (out, so nothing stands outside it), the two south
booths (40 cm north), the host stand (onto the terrace) and the entry bollards (clear of
the new walk). No new assets: every mesh and material is an existing asset under Content.

Run in the live editor (PC session only, after the Strip district is built):
    py "Scripts/par_piano_bars.py"
Log: par_piano_bars.txt next to this script. Safe to re-run: it destroys every ppnox_ actor first.
Model: SubQ Savant 1.4 Free (job 696 photoreal pass; job 661 original by Muse Ember)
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

P = "ppnox_"
FOLDER = "City/Paradise/PianoBars"

LX = "/Game/City/StreetLife/"
PD = "/Game/Bay/ParkDetail/"
PLZ = "/Game/City/Plazas/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
SH = "/Game/City/Shops/"
HT = "/Game/City/Hangout/Downtown/"
MATS = {
    "grass": [PD + "MI_ParkX_Grass"],
    "pave": [PD + "MI_ParkX_Pave"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "field": [LX + "M_Lifex_PaverField", PD + "MI_ParkX_Pave"],
    "stone": [PLZ + "M_PLZ_Stone", RB + "M_RB_PathGranite"],
    "stone_dark": [PLZ + "M_PLZ_StoneDark", PLZ + "M_PLZ_Stone"],
    "stone_white": [PLZ + "M_PLZ_White"],
    "concrete": [PLZ + "M_PLZ_Concrete", SF + "M_SF_Concrete"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "dark_metal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass", SF + "M_SF_GlassUpper"],
    "warm_glass": [SH + "M_SHOP_WarmGlass", SF + "M_SF_GlassUpper"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "glow_warm": [SG + "M_SGN_GlowWarm", SF + "M_SF_DrumGlow"],
    "glow_white": [SG + "M_SGN_GlowWhite", SG + "M_SGN_GlowWarm"],
    "shelf_glow": [LX + "M_Lifex_ShelfGlow", LX + "M_Lifex_CounterGlow"],
    "neon_pink": [SF + "MI/MI_SF_NeonPink", SF + "M_SF_NeonPink", SG + "M_SGN_GlowWarm"],
    "neon_cyan": [SF + "MI/MI_SF_NeonCyan", SF + "M_SF_NeonCyan", SG + "M_SGN_GlowCool"],
    "wire": [LX + "M_Lifex_Black", LX + "M_Lifex_Wire"],
    "fabric_cream": [LX + "M_Lifex_UmbCream"],
    "fabric_sage": [LX + "M_Lifex_UmbSage"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy"],
    "velvet_green": [SF + "M_SF_ClothC", SF + "M_SF_PlasterSage"],
    "velvet_navy": [SF + "M_SF_PlasterNavy", SF + "M_SF_ClothA"],
    "velvet_plum": [SF + "M_SF_ClothB"],
    "leaf": [PD + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_a", PLZ + "M_PLZ_Shrub"],
    "bloom": [PD + "M_ParkX_Bloom"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "bottle": [SF + "M_SF_Bottle", SF + "M_SF_Glass"],
    "candle": [LX + "M_Lifex_Candle"],
    "counter_glow": [LX + "M_Lifex_CounterGlow", SG + "M_SGN_GlowWarm"],
    # the hangout furniture kit's own materials (City/Hangout/Downtown), all on main
    "ht_steel": [HT + "M_Hrtx_Steel"],
    "ht_black": [HT + "M_Hrtx_BlackMetal"],
    "ht_stone": [HT + "M_Hrtx_StoneMid"],
    "ht_stone_pale": [HT + "M_Hrtx_StonePale"],
    "ht_dark": [HT + "M_Hrtx_DarkStone"],
    "ht_soil": [HT + "M_Hrtx_Soil"],
    "ht_glow": [HT + "M_Hrtx_GlowWarm"],
    "fabric_slate": [HT + "M_Hrtx_FabricSlate"],
    "fabric_light": [HT + "M_Hrtx_FabricLight"],
    "bottle_amber": [HT + "M_Hrtx_BottleAmber"],
    "bottle_clear": [HT + "M_Hrtx_BottleClear"],
    "bottle_green": [HT + "M_Hrtx_BottleGreen"],
}

# Real Content meshes from the hangout kit (pivots at the floor, centred). Where a piece is
# fitted (stools, planters, bottles, parasols, tables) its size is read from the mesh's own
# bounds at run time, so nothing is guessed and nothing floats.
MESHES = {
    "stool_metal": HT + "SM_Hrtx_StoolMetal",
    "stool_seat": HT + "SM_Hrtx_StoolSeat",
    "chair_frame": HT + "SM_Hrtx_LoungeFrame",
    "chair_fabric": HT + "SM_Hrtx_LoungeFabric",
    "ctable_frame": HT + "SM_Hrtx_CtableFrame",
    "ctable_top": HT + "SM_Hrtx_CtableTop",
    "dtable_ped": HT + "SM_Hrtx_DtablePed",
    "dtable_top": HT + "SM_Hrtx_DtableTop",
    "dchair_steel": HT + "SM_Hrtx_DchairSteel",
    "dchair_fabric": HT + "SM_Hrtx_DchairFabric",
    "planter": HT + "SM_Hrtx_PlanterStone",
    "planter_cope": HT + "SM_Hrtx_PlanterCope",
    "planter_soil": HT + "SM_Hrtx_PlanterSoil",
    "bottle": HT + "SM_Hrtx_Bottle",
    "umb_pole": HT + "SM_Hrtx_UmbPole",
    "umb_canopy": HT + "SM_Hrtx_UmbCanopy",       # r 176 at z 230, apex 270 at scale 1
    "fire_bowl": HT + "SM_Hrtx_FireBowl",
    "fire_rim": HT + "SM_Hrtx_FireRim",
    "fire_coal": HT + "SM_Hrtx_FireCoal",
    "fire_flame": HT + "SM_Hrtx_FireFlame",
}
MESH_OK = {}
MESH_BB = {}

BAR_NAMES = ["THE IVORY DUEL", "DUELING KEYS", "TWIN GRANDS", "IVORY VS IVORY",
             "THE DUELING OCTAVES", "KEYS AT HIGH NOON"]
BAR_STEMS = ["Ivory", "Twin Key", "Ebony", "Dueling", "Grand", "Midnight", "Crescent", "Velvet"]
BAR_TAILS = ["Duel", "Keys Club", "Octave Club", "Piano Duel", "Grand Duel", "Key Room"]

SITE_HALF = 2100.0
FLAT_TOL = OP.SLOPE_BUILD
WATER_TOL = 5.0
MAX_BARS = 2
MAX_LIGHTS = 12
HALL_D = 1780.0        # was 1500: the south booths and bar stools stood outside it
BOOTH_S_Y = -520.0     # was -560: 40 cm north, clear of the glass
HOST_Y = -880.0       # was -640: off the new glass line, onto the terrace stone

LOG = []
COUNT = {}
SKIPPED = []
MOVED = []
SEQ = {"text": 0, "light": 0}
M = {}
_capped = [False]
_stool = [False]
_desk = [False]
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


def moved(msg):
    MOVED.append(str(msg))
    log("MOVED: " + str(msg))


def load_materials():
    """Existing materials and meshes only, first choice first. A missing material stops the run
    before anything is destroyed (RULES.md checklist item 8); a missing kit mesh is logged and
    its engine-shape fallback is used."""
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
    for key, path in MESHES.items():
        MESH_OK[key] = bool(eal.does_asset_exist(path))
    missing = sorted(k for k, ok in MESH_OK.items() if not ok)
    log(f"materials: {len(M)} existing assets loaded, none created; kit meshes "
        f"{len(MESHES) - len(missing)}/{len(MESHES)} present"
        + (f" (missing: {', '.join(missing)}: engine-shape fallbacks)" if missing else ""))


def mesh_bb(key):
    """(min_x, max_x, min_y, max_y, min_z, max_z) of a kit mesh, cached."""
    if key not in MESH_BB:
        sm = unreal.load_asset(MESHES[key])
        bb = sm.get_bounding_box()
        MESH_BB[key] = (float(bb.min.x), float(bb.max.x), float(bb.min.y), float(bb.max.y),
                        float(bb.min.z), float(bb.max.z))
    return MESH_BB[key]


def mesh_top(key, s=1.0):
    return mesh_bb(key)[5] * s


def mesh_span(key):
    b = mesh_bb(key)
    return max(1.0, b[1] - b[0], b[3] - b[2])


class Names:
    """Invented names that never run dry and never repeat (seeded, so a re-run matches)."""

    def __init__(self, pool, stems, tails, tag):
        self.pool = list(pool)
        random.Random(OP.seed(tag + "-names")).shuffle(self.pool)
        self.stems = list(stems)
        self.tails = list(tails)
        self.rng = random.Random(OP.seed(tag + "-more"))
        self.used = set()

    def pop(self):
        while self.pool:
            n = self.pool.pop()
            if n not in self.used:
                self.used.add(n)
                return n
        for _ in range(1000):
            n = f"The {self.rng.choice(self.stems)} {self.rng.choice(self.tails)}"
            if n not in self.used:
                self.used.add(n)
                return n
        raise RuntimeError("no free name")


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent).
    mat None keeps the mesh's own materials."""
    sm = unreal.load_asset(mesh)
    if sm is None:
        raise RuntimeError(f"mesh for {label} did not load: {mesh}")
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
    for m_ in comp.get_materials():
        if m_ is None or not hasattr(m_, "get_base_material"):
            continue
        base = m_.get_base_material()
        if base is None or base.get_path_name() in _flagged:
            continue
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


NO_SHADOW = ("glow", "bulb", "glass", "wire", "bloom", "flower", "candle", "counter", "neon",
             "bottle", "flame", "sign")


def _shadow(label, mk):
    return not any(w in (label + " " + str(mk or "")) for w in NO_SHADOW)


class Batch:
    """Queues instances by (part label, mesh, material key, shadow), plus text signs and lights.
    flush() makes one ISM actor per queue. A bar builds into its own Batch, merged only when
    the whole bar succeeds."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t, shadow=True):
        if mk is not None and mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk, bool(shadow)), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0),
                  shadow=_shadow(label, mk))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0),
                  shadow=_shadow(label, mk))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0),
                  shadow=_shadow(label, mk))

    def mesh(self, label, key, mk, x, y, z, yaw=0.0, s=1.0, sz=None, shadow=True):
        """One instance of a real Content mesh (mk None keeps the mesh's own material).
        Returns False when the kit mesh is missing, so the caller can draw its fallback."""
        if not MESH_OK.get(key):
            return False
        self._put(label, MESHES[key], mk, xform(x, y, z, yaw, 0.0, 0.0, s, s, s if sz is None else sz),
                  shadow=shadow and _shadow(label, mk))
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
        for (label, mesh, mk, shadow), ts in sorted(
                self.q.items(), key=lambda kv: (kv[0][0], kv[0][1], str(kv[0][2]), kv[0][3])):
            ism_actor(f"{label}_{mk or 'own'}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      M[mk] if mk else None, ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (its front is local +x)."""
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


class Frame:
    """A local frame: lx forward, ly left, z up from oz. Parts take z0..z1 (heights above
    the frame) unless *c (a centre height). World pieces are axis-aligned to the frame yaw."""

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
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def mesh(self, label, key, mk, lx, ly, z0, yaw=0.0, s=1.0, sz=None, shadow=True):
        x, y = self.world(lx, ly)
        return self.b.mesh(label, key, mk, x, y, self.oz + z0, self.yaw + yaw, s=s, sz=sz, shadow=shadow)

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
def parasol(f, lx, ly, z0, h=240.0, mk="fabric_cream"):
    """A dining parasol: the kit's pole and canopy when present (canopy apex 270 at scale 1),
    otherwise a black pole, four sloped fabric panels and a brass finial."""
    if MESH_OK.get("umb_pole") and MESH_OK.get("umb_canopy"):
        s = max(0.5, min(1.4, h / 270.0))
        f.mesh("par_pole", "umb_pole", "ht_black", lx, ly, z0, s=s)
        f.mesh("par_canopy", "umb_canopy", mk, lx, ly, z0, s=s, shadow=False)
        bump("parasols")
        return
    f.cyl("par_pole", "black", lx, ly, z0, z0 + h, 2.5)
    for k in range(4):
        a = k * 90.0
        cx, cy = rel(lx, ly, a, 70.0, 0.0)
        # each panel a hair above the last: four coplanar panels flicker at the centre
        f.boxc("par_panel", mk, cx, cy, h - 8.0 + k * 0.12, 150.0, 200.0, 2.0, yaw=a, pitch=-12.0)
    f.cyl("par_finial", "brass", lx, ly, z0 + h, z0 + h + 14.0, 3.0)
    bump("parasols")


def planter(f, rng, lx, ly, z0):
    """A stone planter with soil, a clipped shrub and a ring of flowers (the kit's pot, cope and
    soil when present, a tightened engine-shape pot otherwise)."""
    if MESH_OK.get("planter") and MESH_OK.get("planter_cope") and MESH_OK.get("planter_soil"):
        s = max(0.4, min(1.8, 88.0 / mesh_span("planter")))
        f.mesh("pl_pot", "planter", "ht_stone", lx, ly, z0, s=s)
        f.mesh("pl_cope", "planter_cope", "ht_stone_pale", lx, ly, z0, s=s)
        f.mesh("pl_soil", "planter_soil", "ht_soil", lx, ly, z0, s=s)
        rim = z0 + max(mesh_top("planter", s), mesh_top("planter_cope", s), mesh_top("planter_soil", s))
        f.ell("pl_shrub", "shrub", lx, ly, rim + 24.0, 32.0, 32.0, 26.0)
        for k in range(6):
            x, y = rel(lx, ly, k * 60.0, 26.0 * s, 0.0)
            f.ell("pl_flower", rng.choice(("flower_white", "flower_red", "flower_gold", "bloom")), x, y,
                  rim + 4.0, 7.0, 7.0, 5.0)
    else:
        f.cyl("pl_plinth", "stone", lx, ly, z0 - 2.0, z0 + 8.0, 44.0)
        f.cyl("pl_body", "planter", lx, ly, z0 + 8.0, z0 + 62.0, 38.0)
        f.cyl("pl_lip", "planter", lx, ly, z0 + 62.0, z0 + 70.0, 42.0)
        f.cyl("pl_soil", "soil", lx, ly, z0 + 70.0, z0 + 72.0, 34.0)
        f.ell("pl_shrub", "shrub", lx, ly, z0 + 100.0, 34.0, 34.0, 28.0)
        for k in range(6):
            x, y = rel(lx, ly, k * 60.0, 26.0, 0.0)
            f.ell("pl_flower", rng.choice(("flower_white", "flower_red", "flower_gold", "bloom")), x, y,
                  z0 + 75.0, 7.0, 7.0, 5.0)
    bump("planters")


def bollard(f, lx, ly, z0):
    """A slim black path bollard with a brass band and a warm glowing head under a cap."""
    f.box("boll_base", "black", lx, ly, z0 - 1.0, z0 + 2.0, 18.0, 18.0)
    f.cyl("boll_pole", "black", lx, ly, z0, z0 + 66.0, 5.5)
    f.cyl("boll_band", "brass", lx, ly, z0 + 62.0, z0 + 68.0, 6.5)
    f.cyl("boll_glass", "bulb_warm", lx, ly, z0 + 67.5, z0 + 84.0, 5.0)
    f.cyl("boll_cap", "black", lx, ly, z0 + 83.5, z0 + 90.0, 7.0)
    bump("bollards")


def festoon(b, x0, y0, z0, x1, y1, z1, sag=70.0, step=260.0):
    """A sagging wire with warm bulbs between two points (above head height)."""
    ln = math.hypot(x1 - x0, y1 - y0)
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        hl = math.hypot(dx, dy)
        if hl < 0.5:
            continue
        b.box("fest_wire", "wire", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, dz), 1.0, 1.0, math.degrees(math.atan2(dy, dx)),
              -math.degrees(math.atan2(dz, hl)))
    for i, p in enumerate(pts[1:-1]):
        b.cyl("fest_holder", "black", p[0], p[1], p[2] - 2.0, p[2] + 1.5, 1.2)
        b.ell("fest_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 7.0, 3.6, 3.6, 5.0)
    bump("festoon spans")


def cafe_set(f, lx, ly, z0, rng, yaw=0.0, umbrella=True):
    """A small cafe table with three chairs, glasses and a candle (the kit's pedestal table and
    dining chairs when present, tightened engine shapes otherwise)."""
    tf = f.sub(lx, ly, yaw, z0)
    if MESH_OK.get("dtable_top") and MESH_OK.get("dtable_ped"):
        tf.mesh("cafe_top", "dtable_top", "ht_stone_pale", 0.0, 0.0, 0.0)
        tf.mesh("cafe_ped", "dtable_ped", "ht_black", 0.0, 0.0, 0.0)
        top = mesh_top("dtable_top")
        ring = max(80.0, mesh_span("dtable_top") / 2.0 + 32.0)
    else:
        tf.cyl("cafe_base", "black", 0.0, 0.0, -2.0, 68.0, 5.0)
        tf.cyl("cafe_foot", "black", 0.0, 0.0, -2.0, 2.0, 30.0)
        tf.cyl("cafe_top", "stone_white", 0.0, 0.0, 68.0, 72.0, 48.0)
        tf.cyl("cafe_rim", "brass", 0.0, 0.0, 66.0, 69.0, 49.0)
        top = 72.0
        ring = 96.0
    for k in range(3):
        a = k * 120.0 + 30.0
        px, py = rel(0.0, 0.0, a, ring, 0.0)
        ch = tf.sub(px, py, a + 180.0, 0.0)
        if MESH_OK.get("dchair_fabric") and MESH_OK.get("dchair_steel"):
            ch.mesh("cafe_chair_fabric", "dchair_fabric", "fabric_sage", 0.0, 0.0, 0.0)
            ch.mesh("cafe_chair_steel", "dchair_steel", "ht_black", 0.0, 0.0, 0.0)
        else:
            ch.boxc("cafe_seat", "dark_metal", 0.0, 0.0, 45.0, 42.0, 42.0, 5.0)
            ch.boxc("cafe_back", "dark_metal", -19.0, 0.0, 80.0, 5.0, 42.0, 50.0)
            for sx in (-15.0, 15.0):
                ex, ey = rel(0.0, 0.0, 0.0, 0.0, sx)
                ch.box("cafe_leg", "black", ex, ey, -2.0, 45.0, 4.0, 4.0)
        bump("cafe chairs")
    tf.cyl("cafe_glass", "glass", 12.0, 6.0, top, top + 11.0, 3.2)
    tf.cyl("cafe_glass2", "glass", -14.0, -4.0, top, top + 10.0, 3.2)
    tf.cyl("cafe_candle", "candle", 0.0, 14.0, top, top + 12.0, 3.0)
    tf.ell("cafe_flame", "bulb_warm", 0.0, 14.0, top + 15.0, 2.0, 2.0, 3.0)
    if umbrella:
        parasol(tf, 0.0, 0.0, top, h=260.0, mk=rng.choice(("fabric_cream", "fabric_navy", "fabric_sage")))
    bump("cafe sets")


def booth(f, lx, ly, z0, yaw, velvet):
    """A velvet booth: a tufted cloth banquette U round a stone table, a warm table lamp and a
    pendant above."""
    bf = f.sub(lx, ly, yaw, z0)
    W, D = 260.0, 150.0
    bf.box("booth_plinth", "black", 0.0, 0.0, -1.5, 12.0, W - 8.0, D - 12.0)
    bf.box("booth_back", velvet, 0.0, -D / 2.0, 12.0, 110.0, W, 24.0)
    # back cushions split into three so the long face never reads as one flat slab
    for i in (-1.0, 0.0, 1.0):
        bf.box("booth_cushion", velvet, i * (W / 3.0), -D / 2.0 + 14.0, 30.0, 96.0, W / 3.0 - 12.0, 6.0)
    for i in range(9):
        bf.ell("booth_tuft", "black", -96.0 + i * 24.0, -D / 2.0 + 17.0, 72.0, 1.4, 1.0, 1.4)
    for i in range(8):
        bf.ell("booth_tuft", "black", -84.0 + i * 24.0, -D / 2.0 + 17.0, 52.0, 1.4, 1.0, 1.4)
    bf.box("booth_back_top", "dark_metal", 0.0, -D / 2.0, 110.0, 118.0, W, 28.0)
    for sx in (-1.0, 1.0):
        bf.box("booth_side", velvet, sx * (W / 2.0 - 12.0), 20.0, 12.0, 100.0, 24.0, D - 24.0)
        bf.box("booth_side_top", "dark_metal", sx * (W / 2.0 - 12.0), 20.0, 100.0, 106.0, 26.0, D - 20.0)
    bf.box("booth_seat", velvet, 0.0, -10.0, 40.0, 52.0, W - 48.0, D - 60.0)
    bf.box("booth_seat_front", "black", 0.0, 34.0, 12.0, 51.5, W - 48.0, 4.0)
    bf.box("booth_table", "stone_white", 0.0, 45.0, 70.0, 75.0, 150.0, 70.0)
    bf.box("booth_table_edge", "brass", 0.0, 45.0, 69.0, 70.5, 154.0, 74.0)
    bf.box("booth_ped", "black", 0.0, 45.0, -1.0, 70.0, 10.0, 10.0)
    bf.box("booth_ped_foot", "brass", 0.0, 45.0, -1.2, -0.5, 40.0, 40.0)
    bf.cyl("booth_candle", "candle", -30.0, 45.0, 75.0, 88.0, 3.0)
    bf.ell("booth_flame", "bulb_warm", -30.0, 45.0, 91.0, 2.0, 2.0, 3.0)
    bf.cyl("booth_glass", "glass", 30.0, 45.0, 75.0, 86.0, 3.2)
    bf.cyl("booth_glass2", "glass", 52.0, 30.0, 75.0, 85.0, 3.2)
    # table lamp: brass foot, stem and a warm drum shade
    bf.cyl("booth_lamp_base", "brass", 44.0, 52.0, 75.0, 78.0, 7.0)
    bf.cyl("booth_lamp_stem", "brass", 44.0, 52.0, 78.0, 96.0, 1.2)
    bf.cyl("booth_lamp_shade", "glow_warm", 44.0, 52.0, 96.0, 110.0, 10.0)
    bf.cyl("booth_lamp_cap", "black", 44.0, 52.0, 109.0, 112.0, 10.5)
    bf.cyl("booth_cord", "black", 0.0, 10.0, 296.0, 470.0, 1.2)   # up to just under the ceiling
    bf.cyl("booth_shade", "brass", 0.0, 10.0, 272.0, 300.0, 22.0)
    bf.cyl("booth_shade_cap", "black", 0.0, 10.0, 299.0, 303.0, 20.0)
    bf.ell("booth_bulb", "bulb_warm", 0.0, 10.0, 268.0, 4.0, 4.0, 6.0)
    bump("booths")


def grand_piano(f, lx, ly, z0, yaw=0.0):
    """A black grand piano: a curved rim of short segments following the tail, a rim cap,
    soundboard, plate and a fan of strings, a lid that follows the rim and is propped open,
    52 white and 35 black keys, cheek blocks, a music desk, tapered legs with casters, a
    lyre with three pedals and a padded bench. No people."""
    pf = f.sub(lx, ly, yaw, z0)
    pf.box("piano_dais", "dark_metal", 0.0, 0.0, -2.0, 4.0, 250.0, 190.0)
    pf.box("piano_dais_top", "black", 0.0, 0.0, 4.0, 5.4, 244.0, 184.0)
    pf.box("piano_dais_edge", "brass", 0.0, 0.0, 3.4, 3.9, 246.0, 186.0)
    z = 6.0                       # dais top: the piano stands on it
    CB, RT = z + 56.0, z + 88.0    # case bottom and rim top
    # rim outline: the straight bass side, the tail half-ellipse, the straight treble side
    pts = [(105.0, -75.0), (-5.0, -75.0)]
    for i in range(1, 19):
        t = math.radians(180.0 * i / 18.0)
        pts.append((-5.0 - 90.0 * math.sin(t), -75.0 * math.cos(t)))
    pts.append((105.0, 75.0))
    for a, c in zip(pts, pts[1:]):
        dx, dy = c[0] - a[0], c[1] - a[1]
        ln = math.hypot(dx, dy)
        ang = math.degrees(math.atan2(dy, dx))
        mx, my = (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0
        pf.box("piano_rim", "black", mx, my, CB, RT, ln + 2.0, 3.6, yaw=ang)
        pf.box("piano_rim_cap", "black", mx, my, RT, RT + 3.0, ln + 2.0, 5.4, yaw=ang)
    pf.box("piano_hinge", "brass", 10.0, -75.0, RT + 3.0, RT + 4.5, 170.0, 2.5)
    # soundboard, plate and strings inside the rim
    pf.box("piano_sound", "black", 0.0, 0.0, CB + 4.0, CB + 7.0, 170.0, 120.0)
    pf.ell("piano_sound_tail", "black", -70.0, 0.0, CB + 5.5, 26.0, 26.0, 1.5)
    pf.box("piano_plate", "brass", 0.0, 0.0, CB + 7.0, CB + 10.0, 120.0, 70.0)
    for i in range(5):
        pf.ell("piano_plate_hole", "black", -50.0 + i * 25.0, 0.0, CB + 10.0, 8.0, 12.0, 0.4)
    for i in range(16):
        sy = -32.0 + i * 4.3
        pf.rod("piano_string", "brass", -10.0, sy, CB + 11.0, 120.0 - abs(sy) * 0.35, 0.16, pitch=90.0)
    # hinged lid: each segment follows the rim's half width and opens toward +y at 24 deg
    tan24 = math.tan(math.radians(24.0))
    for k in range(8):
        xs = -88.0 + (k + 0.5) * 25.0
        w = 75.0 if xs >= -5.0 else 75.0 * math.sqrt(max(0.02, 1.0 - ((xs + 5.0) / 90.0) ** 2))
        zc = RT + 3.0 + w * tan24
        pf.box("piano_lid", "black", xs, 0.0, zc - 1.2, zc + 1.2, 24.0, 2.0 * w - 1.0, roll=24.0)
    # prop stick from the rim cap to the lid underside (dy 45, dz 27.5)
    pf.rod("piano_prop", "brass", 20.0, 32.5, RT + 16.75, 52.7, 1.1, yaw=-90.0, pitch=58.6)
    # keyboard case: keybed, keys, cheeks, slip, desk
    pf.box("piano_keybed", "black", 88.0, 0.0, CB + 1.5, z + 66.0, 34.0, 150.0)
    pf.box("piano_keyslip", "black", 102.0, 0.0, z + 64.0, z + 68.0, 4.0, 140.0)
    kw, kp = 2.3, 2.5
    n_w = 52
    for i in range(n_w):
        ky = (i - (n_w - 1) / 2.0) * kp
        pf.box("piano_key_w", "stone_white", 94.0, ky, z + 66.0, z + 68.0, 12.0, kw)
    for i in range(n_w - 1):
        if i % 7 in (0, 1, 3, 4, 5):
            ky = (i - (n_w - 1) / 2.0) * kp + kp / 2.0
            pf.box("piano_key_b", "black", 92.0, ky, z + 68.0, z + 69.6, 8.0, 1.4)
    for sy in (-1.0, 1.0):
        pf.box("piano_cheek", "black", 90.0, sy * 69.5, CB + 1.0, z + 72.0, 30.0, 11.0)
        pf.box("piano_cheek_cap", "brass", 90.0, sy * 69.5, z + 72.0, z + 73.0, 31.0, 12.0)
    pf.box("piano_nameboard", "black", 78.0, 0.0, z + 66.0, z + 72.0, 4.0, 128.0)
    pf.box("piano_desk", "black", 72.0, 0.0, z + 72.0, z + 90.0, 3.0, 104.0, pitch=-18.0)
    pf.box("piano_desk_lip", "brass", 74.0, 0.0, z + 88.0, z + 90.0, 3.0, 106.0, pitch=-18.0)
    # tapered legs on brass casters
    for gx, gy in ((70.0, -55.0), (70.0, 55.0), (-60.0, 0.0)):
        pf.cyl("piano_leg", "black", gx, gy, z + 10.0, z + 52.0, 4.2)
        pf.cyl("piano_leg_top", "black", gx, gy, z + 52.0, z + 56.0, 5.4)
        pf.cyl("piano_leg_cuff", "brass", gx, gy, z + 8.0, z + 12.0, 4.6)
        pf.cyl("piano_caster", "brass", gx, gy, z + 2.0, z + 8.0, 3.4)
        pf.ell("piano_caster_wheel", "brass", gx, gy, z + 2.0, 2.6, 2.6, 2.6)
    # lyre and three pedals
    for sy in (-9.0, 9.0):
        pf.cyl("piano_lyre_post", "black", 90.0, sy, z + 10.0, z + 56.0, 2.0)
    pf.box("piano_lyre_box", "black", 90.0, 0.0, z + 10.0, z + 18.0, 8.0, 26.0)
    pf.box("piano_pedal_box", "brass", 92.0, 0.0, z + 16.0, z + 19.5, 10.0, 28.0)
    for py in (-9.0, 0.0, 9.0):
        pf.box("piano_pedal", "brass", 100.0, py, z + 17.0, z + 20.0, 16.0, 6.0)
    # bench: padded top, brass trim, four legs and a stretcher (on the stage floor, not the dais)
    pf.box("piano_bench_seat", "velvet_navy", 140.0, 0.0, 42.0, 48.0, 62.0, 36.0)
    pf.box("piano_bench_trim", "brass", 140.0, 0.0, 40.0, 42.0, 64.0, 38.0)
    for sx in (-25.0, 25.0):
        for sy in (-14.0, 14.0):
            pf.cyl("piano_bench_leg", "black", 140.0 + sx, sy, 2.0, 40.0, 1.8)
            pf.cyl("piano_bench_foot", "brass", 140.0 + sx, sy, 0.0, 2.0, 2.4)
    pf.box("piano_bench_stretch", "brass", 140.0, 0.0, 14.0, 16.0, 50.0, 3.0)
    bump("grand pianos")


def mic_stand(f, lx, ly, z0):
    """A mic stand beside the piano: a weighted base, a slim pole, a boom angled out
    from the pole top and a mic on the boom's far end (head sits on the rod tip)."""
    f.cyl("mic_base", "black", lx, ly, z0 - 2.0, z0 + 2.0, 20.0)
    f.cyl("mic_base_top", "dark_metal", lx, ly, z0 + 2.0, z0 + 4.0, 16.0)
    f.cyl("mic_pole", "steel", lx, ly, z0 + 4.0, z0 + 150.0, 1.8)
    f.cyl("mic_clutch", "black", lx, ly, z0 + 146.0, z0 + 152.0, 2.6)
    # boom: a 70 cm rod pitched 55 deg from vertical, centred on the pole top, so its
    # far end is 35*sin(55) out along yaw 35 and 35*cos(55) above the centre
    f.rod("mic_boom", "steel", lx, ly, z0 + 150.0, 70.0, 1.5, yaw=35.0, pitch=55.0)
    bx, by = rel(lx, ly, 35.0, 29.0, 0.0)
    f.ell("mic_head", "black", bx, by, z0 + 172.0, 5.0, 5.0, 8.0)
    f.cyl("mic_band", "brass", bx, by, z0 + 164.0, z0 + 170.0, 5.5)
    f.box("mic_clip", "black", bx, by, z0 + 160.0, z0 + 164.0, 3.0, 3.0)
    bump("mic stands")


def bar_stool(f, lx, ly, z0):
    """A bar stool with its seat at a real bar height (76 cm): the kit's frame and seat when
    present, a tightened engine-shape stool otherwise."""
    if MESH_OK.get("stool_seat") and MESH_OK.get("stool_metal"):
        s = max(0.5, min(1.6, 76.0 / max(1.0, mesh_top("stool_seat"))))
        if not _stool[0]:
            _stool[0] = True
            log(f"bar stools: kit meshes fitted to a 76 cm seat top, scale {s:.2f}")
        f.mesh("hs_stool_metal", "stool_metal", "ht_black", lx, ly, z0, s=s)
        f.mesh("hs_stool_seat", "stool_seat", "fabric_slate", lx, ly, z0, s=s)
    else:
        f.cyl("hs_stool_seat", "dark_metal", lx, ly, z0 + 70.0, z0 + 76.0, 17.0)
        f.cyl("hs_stool_rim", "brass", lx, ly, z0 + 67.0, z0 + 70.0, 17.5)
        f.cyl("hs_stool_stem", "black", lx, ly, z0 - 2.0, z0 + 70.0, 2.6)
        f.cyl("hs_stool_foot", "steel", lx, ly, z0 + 10.0, z0 + 14.0, 14.0)
    bump("bar stools")


def host_stand(f, lx, ly, z0, yaw=0.0):
    """A small host stand at the terrace entry: a lectern, a lamp and a rope line."""
    hf = f.sub(lx, ly, yaw, z0)
    hf.box("host_body", "black", 0.0, 0.0, -2.0, 112.0, 60.0, 50.0)
    hf.box("host_body_panel", "dark_metal", 0.0, -26.0, 10.0, 96.0, 48.0, 2.0)
    hf.box("host_top", "stone_white", 0.0, 0.0, 112.0, 117.0, 66.0, 56.0)
    hf.box("host_top_edge", "brass", 0.0, 0.0, 111.0, 112.0, 68.0, 58.0)
    hf.cyl("host_lamp", "brass", 0.0, 0.0, 117.0, 150.0, 1.8)
    hf.ell("host_glow", "bulb_warm", 0.0, 0.0, 153.0, 4.0, 4.0, 5.0)
    for sx in (-120.0, 120.0):
        hf.cyl("host_post", "brass", sx, 90.0, -2.0, 96.0, 3.0)
        hf.ell("host_knob", "brass", sx, 90.0, 98.0, 4.5, 4.5, 4.5)
    # rope between the posts: a near-horizontal rod (pitch ~90 lays the cylinder axis
    # along the stand's local x, post to post), ends at the posts
    hf.rod("host_rope", "velvet_plum", 0.0, 90.0, 88.0, 240.0, 2.5, yaw=0.0, pitch=87.0)
    bump("host stands")


# ------------------------------------------------------------------ the horseshoe bar
def horseshoe_bar(f, rng):
    """The horseshoe bar round the stage: a front counter (south) and two returns
    (east/west) butted edge to edge at the corners (no overlap; the return tops sit
    0.6 cm higher where they meet the front top). Audience stools stand outside the U;
    bottles and glasses stand on the stone tops."""
    # front counter: centre (0,-420), x -765..765, y -455..-385, z 4..108
    f.box("hs_front", "black", 0.0, -420.0, 4.0, 108.0, 1530.0, 70.0)
    f.box("hs_front_kick", "black", 0.0, -444.0, 0.0, 10.0, 1450.0, 8.0)
    f.box("hs_front_panel", "dark_metal", 0.0, -456.0, 14.0, 96.0, 1490.0, 2.0)
    for i in range(25):
        f.box("hs_front_reed", "brass", -720.0 + i * 60.0, -457.5, 15.0, 95.0, 3.0, 1.6)
    f.box("hs_front_glow", "shelf_glow", 0.0, -457.0, 8.0, 12.0, 1480.0, 1.2)
    f.box("hs_front_neon", "neon_pink", 0.0, -456.0, 96.0, 104.0, 1490.0, 2.0)
    f.box("hs_front_top", "stone_white", 0.0, -425.0, 108.0, 114.0, 1570.0, 100.0)
    f.rod("hs_front_nose", "stone_white", 0.0, -475.0, 111.0, 1566.0, 3.0, pitch=90.0)
    f.box("hs_rail", "brass", 0.0, -478.0, 18.0, 24.0, 1450.0, 4.0)
    for bx in range(-600, 601, 300):
        f.box("hs_rail_br", "brass", float(bx), -466.0, 19.0, 23.0, 5.0, 24.0)
        f.box("hs_rail_post", "brass", float(bx), -470.0, 4.0, 20.0, 3.0, 3.0)
    # returns: x +-765..+-835, y -385..295 (butted to the front counter's north face line)
    for s in (-1.0, 1.0):
        f.box("hs_return", "black", s * 800.0, -45.0, 4.0, 108.0, 70.0, 680.0)
        f.box("hs_return_kick", "black", s * 831.0, -45.0, 0.0, 10.0, 8.0, 640.0)
        f.box("hs_return_panel", "dark_metal", s * 836.0, -45.0, 14.0, 96.0, 2.0, 640.0)
        for i in range(11):
            f.box("hs_return_reed", "brass", s * 837.5, -320.0 + i * 55.0, 15.0, 95.0, 1.6, 3.0)
        f.box("hs_return_glow", "counter_glow", s * 837.0, -45.0, 8.0, 12.0, 1.2, 620.0)
        f.box("hs_return_neon", "neon_cyan", s * 836.0, -45.0, 96.0, 104.0, 2.0, 640.0)
        f.box("hs_return_top", "stone_white", s * 805.0, -30.0, 108.6, 114.6, 100.0, 690.0)
        f.rod("hs_return_nose", "stone_white", s * 855.0, -30.0, 111.6, 686.0, 3.0, yaw=90.0, pitch=90.0)
        f.box("hs_rail_side", "brass", s * 858.0, -45.0, 18.0, 24.0, 4.0, 620.0)
        for by in (-300.0, -45.0, 210.0):
            f.box("hs_rail_br_side", "brass", s * 847.0, by, 19.0, 23.0, 22.0, 5.0)
    # bottles and glasses on the tops (tops at z 114 front, 114.6 returns)
    for i in range(15):
        bx = -700.0 + i * 100.0
        if MESH_OK.get("bottle"):
            s = max(0.3, min(1.8, (12.0 + rng.choice((0.0, 4.0, 8.0))) / max(1.0, mesh_top("bottle"))))
            f.mesh("hs_bottle", "bottle",
                   rng.choice(("bottle_amber", "bottle_clear", "bottle_green")), bx, -432.0, 114.0,
                   yaw=rng.uniform(0.0, 360.0), s=s, shadow=False)
        else:
            f.cyl("hs_bottle", "bottle", bx, -432.0, 114.0, 126.0 + rng.choice((0.0, 4.0, 8.0)), 4.5)
    for i in range(11):
        gx = -625.0 + i * 125.0
        f.cyl("hs_glass", "glass", gx, -408.0, 114.0, 125.0, 3.2)
    for s in (-1.0, 1.0):
        for i in range(6):
            by = -320.0 + i * 116.0
            if MESH_OK.get("bottle"):
                s2 = max(0.3, min(1.8, (12.0 + rng.choice((0.0, 4.0))) / max(1.0, mesh_top("bottle"))))
                f.mesh("hs_bottle_r", "bottle",
                       rng.choice(("bottle_amber", "bottle_clear", "bottle_green")), s * 800.0, by,
                       114.6, yaw=rng.uniform(0.0, 360.0), s=s2, shadow=False)
            else:
                f.cyl("hs_bottle_r", "bottle", s * 800.0, by, 114.6, 126.6 + rng.choice((0.0, 4.0)), 4.5)
        for i in range(4):
            gy = -260.0 + i * 150.0
            f.cyl("hs_glass_r", "glass", s * 780.0, gy, 114.6, 125.6, 3.2)
    # stools outside the U (front row leaves the two door lanes at x +-450 clear)
    fx = -650.0
    while fx <= 650.0:
        if abs(abs(fx) - 450.0) >= 115.0:
            bar_stool(f, fx, -545.0, 4.0)
        fx += 130.0
    for s in (-1.0, 1.0):
        for sy in (-300.0, -175.0, -50.0, 75.0, 200.0):
            bar_stool(f, s * 905.0, sy, 4.0)
    # pendants over the front counter and the returns
    for px in (-400.0, 0.0, 400.0):
        f.cyl("hs_cord", "black", px, -420.0, 300.0, 474.0, 1.2)   # up to just under the ceiling
        f.cyl("hs_shade", "brass", px, -420.0, 272.0, 300.0, 24.0)
        f.cyl("hs_shade_cap", "black", px, -420.0, 299.0, 302.0, 22.0)
        f.ell("hs_bulb", "bulb_warm", px, -420.0, 268.0, 4.5, 4.5, 6.5)
    for s in (-1.0, 1.0):
        for py in (-230.0, 120.0):
            f.cyl("hs_cord_r", "black", s * 800.0, py, 300.0, 474.0, 1.2)
            f.cyl("hs_shade_r", "brass", s * 800.0, py, 272.0, 300.0, 22.0)
            f.ell("hs_bulb_r", "bulb_warm", s * 800.0, py, 268.0, 4.0, 4.0, 6.0)
    bump("horseshoe bars")


def stage(f, rng):
    """The stage across the north end: platform with steps and a brass edge, a framed slatted
    backdrop with a warm glow panel and a glowing piano-key band above it, two grand pianos
    facing each other, mic stands, monitors, cable coils and side tables."""
    f.box("stage_floor", "dark_metal", 0.0, 250.0, 4.0, 48.0, 1250.0, 800.0)
    f.box("stage_edge", "brass", 0.0, -151.0, 8.0, 44.0, 1250.0, 2.0)
    f.box("stage_edge_glow", "counter_glow", 0.0, -152.5, 10.0, 14.0, 1240.0, 1.0)
    f.box("stage_top", "black", 0.0, 250.0, 48.0, 51.0, 1150.0, 700.0)
    # three steps up at the front centre (the stage is 48 cm high), the low one furthest out
    for i in range(2):
        zt = 4.0 + (i + 1) * 14.7
        yy = -211.0 + i * 30.0
        f.box("stage_step", "black", 0.0, yy, zt - 14.7, zt, 320.0, 30.0)
        f.box("stage_step_nose", "brass", 0.0, yy - 16.0, zt - 2.0, zt, 320.0, 2.0)
        f.box("stage_step_glow", "counter_glow", 0.0, yy - 15.2, zt - 6.0, zt - 4.0, 300.0, 1.0)
        for s in (-1.0, 1.0):
            f.box("stage_step_cheek", "stone_dark", s * 162.0, yy, 4.0, zt, 4.0, 30.0)
    # slatted backdrop with a frame and a warm glow behind it
    for i in range(13):
        f.box("stage_slat", "black", -600.0 + i * 100.0, 672.0, 52.0, 340.0, 14.0, 10.0)
    f.box("stage_slat_rail_top", "dark_metal", 0.0, 672.0, 340.0, 348.0, 1210.0, 12.0)
    f.box("stage_slat_rail_bot", "dark_metal", 0.0, 672.0, 48.0, 56.0, 1210.0, 12.0)
    f.box("stage_glow", "counter_glow", 0.0, 680.0, 120.0, 260.0, 1150.0, 2.0)
    # glowing piano-key band above the backdrop: white glow with black keys in groups
    f.box("key_band_glow", "glow_white", 0.0, 680.0, 360.0, 396.0, 1200.0, 2.0)
    f.box("key_band_top", "dark_metal", 0.0, 680.0, 396.0, 402.0, 1210.0, 6.0)
    f.box("key_band_bot", "dark_metal", 0.0, 680.0, 354.0, 360.0, 1210.0, 6.0)
    for i in range(34):
        if i % 7 in (0, 1, 3, 4, 5):
            f.box("key_band_black", "black", -600.0 + (i + 1) * (1200.0 / 35.0), 679.0, 366.0, 394.5, 21.0, 4.0)
    # dueling grand pianos: keyboards and benches face each other across the centre
    grand_piano(f, -270.0, 250.0, 51.0, yaw=0.0)
    grand_piano(f, 270.0, 250.0, 51.0, yaw=180.0)
    mic_stand(f, -170.0, -60.0, 51.0)
    mic_stand(f, 170.0, -60.0, 51.0)
    for s in (-1.0, 1.0):
        f.boxc("stage_monitor", "black", s * 420.0, -105.0, 61.0, 52.0, 38.0, 20.0, yaw=-s * 18.0, roll=-18.0)
        f.boxc("stage_monitor_grille", "dark_metal", s * 420.0, -85.5, 61.0, 46.0, 2.0, 16.0, yaw=-s * 18.0)
        f.cyl("stage_table_leg", "black", s * 540.0, -60.0, 48.0, 72.0, 3.0)
        f.cyl("stage_table_top", "stone_white", s * 540.0, -60.0, 69.0, 72.0, 28.0)
        f.cyl("stage_table_glass", "glass", s * 540.0 - 8.0, -52.0, 72.0, 83.0, 3.0)
        # cable coil at the stage edge
        f.ell("stage_cable", "black", s * 300.0, -30.0, 52.5, 22.0, 22.0, 2.0)
        f.ell("stage_cable2", "black", s * 300.0, -30.0, 53.0, 18.0, 18.0, 2.0)
    bump("stages")


# ------------------------------------------------------------------ one bar
DOOR_X = (450.0, -450.0)     # door pair centres on the south glass (hall local)


def hall(b, cx, cy, pz, bar_name, rng):
    """The low glass hall: stage and horseshoe bar inside, booths at the corners,
    a real ceiling, lit glass walls and a neon name board on the south roof face."""
    f = Frame(b, cx, cy, pz, 0.0)
    W, D, H = 2400.0, HALL_D, 480.0
    f.box("hall_floor", "stone", 0.0, 0.0, -6.0, 0.5, W + 120.0, D + 120.0)
    f.box("hall_floor_in", "concrete", 0.0, 0.0, 0.5, 4.5, W, D)
    f.box("hall_floor_border_n", "black", 0.0, D / 2.0 - 34.0, 4.2, 5.2, W - 60.0, 8.0)
    f.box("hall_floor_border_s", "black", 0.0, -(D / 2.0 - 34.0), 4.2, 5.2, W - 60.0, 8.0)
    f.box("hall_floor_border_e", "black", W / 2.0 - 34.0, 0.0, 4.2, 5.2, 8.0, D - 76.0)
    f.box("hall_floor_border_w", "black", -(W / 2.0 - 34.0), 0.0, 4.2, 5.2, 8.0, D - 76.0)
    f.box("hall_rug", "velvet_plum", 0.0, -520.0, 4.5, 6.0, 1700.0, 560.0)
    for dx, dy, sx, sy in ((0.0, 280.0, 1700.0, 8.0), (0.0, -280.0, 1700.0, 8.0),
                          (-850.0, 0.0, 8.0, 544.0), (850.0, 0.0, 8.0, 544.0)):
        f.box("hall_rug_trim", "brass", dx, -520.0 + dy, 5.6, 6.6, sx, sy)
    f.box("hall_roof", "concrete", 0.0, 0.0, H, H + 36.0, W + 160.0, D + 160.0)
    f.box("hall_roof_edge", "black", 0.0, 0.0, H - 26.0, H, W + 164.0, D + 164.0)
    # parapet with coping, then the roof plant and a lit roofline on the south face
    for (mx, my, sx, sy) in ((0.0, (D + 160.0) / 2.0 - 8.0, W + 160.0, 16.0),
                            (0.0, -(D + 160.0) / 2.0 + 8.0, W + 160.0, 16.0),
                            ((W + 160.0) / 2.0 - 8.0, 0.0, 16.0, D + 120.0),
                            (-(W + 160.0) / 2.0 + 8.0, 0.0, 16.0, D + 120.0)):
        f.box("roof_parapet", "concrete", mx, my, H + 36.0, H + 68.0, sx, sy)
        f.box("roof_coping", "brass", mx, my, H + 68.0, H + 72.0, sx + 4.0, sy + 4.0)
    f.box("roof_neon", "neon_pink", 0.0, -(D + 160.0) / 2.0 - 1.0, H + 42.0, H + 46.0, W - 300.0, 1.5)
    f.box("roof_plant", "dark_metal", 720.0, 480.0, H + 36.0, H + 116.0, 320.0, 210.0)
    for i in range(6):
        f.box("roof_plant_louvre", "steel", 720.0, 480.0 + 105.5, H + 44.0 + i * 12.0, H + 50.0 + i * 12.0,
              316.0, 1.5)
    f.box("roof_plant_lid", "steel", 720.0, 480.0, H + 116.0, H + 122.0, 336.0, 226.0)
    f.box("roof_plant2", "dark_metal", -520.0, -380.0, H + 36.0, H + 96.0, 200.0, 160.0)
    f.box("roof_plant2_lid", "steel", -520.0, -380.0, H + 96.0, H + 102.0, 212.0, 172.0)
    f.cyl("roof_vent", "steel", -760.0, 460.0, H + 36.0, H + 96.0, 26.0)
    f.cyl("roof_vent_cap", "dark_metal", -760.0, 460.0, H + 96.0, H + 104.0, 34.0)
    f.cyl("roof_vent2", "steel", 300.0, -500.0, H + 36.0, H + 84.0, 18.0)
    f.cyl("roof_vent2_cap", "dark_metal", 300.0, -500.0, H + 84.0, H + 90.0, 24.0)
    # ceiling: black plane with beams, a glowing cove at its edge and recessed downlight discs
    f.box("hall_ceiling", "black", 0.0, 0.0, H - 4.0, H - 1.0, W - 80.0, D - 80.0)
    f.box("hall_cove_n", "counter_glow", 0.0, D / 2.0 - 46.0, H - 5.0, H - 3.0, W - 100.0, 1.5)
    f.box("hall_cove_s", "counter_glow", 0.0, -(D / 2.0 - 46.0), H - 5.0, H - 3.0, W - 100.0, 1.5)
    for bx in (-800.0, 0.0, 800.0):
        f.box("hall_beam", "dark_metal", bx, 0.0, H - 13.0, H - 3.0, 24.0, D - 180.0)
    for i in range(7):
        dx = -900.0 + i * 300.0
        for sy in (-1.0, 1.0):
            f.cyl("hall_downlight", "glow_warm", dx, sy * 620.0, H - 5.0, H - 4.0, 9.0)
            f.cyl("hall_downlight", "glow_warm", dx, sy * 240.0, H - 5.0, H - 4.0, 9.0)
    # lit name board on the south roof face (black board, pink neon border, warm-white text)
    f.box("hall_fascia", "black", 0.0, -(D / 2.0 + 79.0), H - 78.0, H - 26.0, W - 200.0, 6.0)
    f.box("hall_board", "black", 0.0, -(D / 2.0 + 83.25), H - 70.0, H - 34.0, W - 280.0, 2.5)
    f.box("hall_neon_top", "neon_pink", 0.0, -(D / 2.0 + 85.25), H - 36.0, H - 32.0, W - 300.0, 1.5)
    f.box("hall_neon_bot", "neon_pink", 0.0, -(D / 2.0 + 85.25), H - 72.0, H - 68.0, W - 300.0, 1.5)
    f.text("hall_name", bar_name, 0.0, -(D / 2.0 + 87.0), H - 52.0, 32.0, (255, 225, 190), yaw=-90.0)
    # cream render end walls with a black plinth, fluting, a chair rail and a brass cap
    for sx in (-1.0, 1.0):
        f.box("hall_end_plinth", "black", sx * (W / 2.0 - 30.0), 0.0, 4.0, 18.0, 64.0, D + 2.0)
        f.box("hall_end", "stone_white", sx * (W / 2.0 - 30.0), 0.0, 18.0, H - 26.0, 60.0, D)
        f.box("hall_end_cap", "brass", sx * (W / 2.0 - 30.0), 0.0, H - 40.0, H - 27.0, 64.0, D + 4.0)
        f.box("hall_end_rail", "brass", sx * (W / 2.0 - 61.0), 0.0, 110.0, 114.0, 2.0, D - 20.0)
        for i in range(14):
            f.box("hall_end_flute", "stone_dark", sx * (W / 2.0 - 60.5),
                  -D / 2.0 + 80.0 + i * ((D - 160.0) / 13.0), 18.0, H - 30.0, 1.0, 3.0)
        for gy in (-360.0, 0.0, 360.0):
            f.box("sconce_plate", "brass", sx * (W / 2.0 - 62.0), gy, 214.0, 226.0, 3.0, 10.0)
            f.cyl("sconce_arm", "brass", sx * (W / 2.0 - 68.0), gy, 220.0, 222.0, 1.6)
            f.ell("sconce_globe", "bulb_warm", sx * (W / 2.0 - 74.0), gy, 220.0, 5.0, 5.0, 7.0)
    # glass long sides: bottom channel, transom, mullions with caps, head trim, valance and
    # warm interior glow panels behind the north glass
    for sy in (-1.0, 1.0):
        gy = sy * (D / 2.0 - 4.0)
        if sy > 0:
            f.box("hall_glass", "glass", 0.0, gy, 12.0, H - 44.0, W - 120.0, 3.0)
            f.box("hall_sill", "black", 0.0, gy, 4.5, 12.0, W - 120.0, 10.0)
        f.box("hall_transom", "black", 0.0, gy, 296.0, 304.0, W - 120.0, 10.0)
        f.box("hall_head", "black", 0.0, gy, H - 44.0, H - 26.0, W - 120.0, 10.0)
        f.box("hall_valance", "black", 0.0, gy - sy * 16.0, 278.0, 296.0, W - 140.0, 12.0)
        f.box("hall_cove", "counter_glow", 0.0, gy - sy * 22.0, 274.0, 278.0, W - 200.0, 1.0)
        n = 11
        for i in range(n + 1):
            mx = -W / 2.0 + 60.0 + i * ((W - 120.0) / n)
            if sy < 0 and any(abs(mx - dx) < 130.0 for dx in DOOR_X):
                continue
            f.box("hall_mull", "black", mx, gy, 13.0, H - 45.0, 10.0, 8.0)
            f.box("hall_mull_cap", "brass", mx, gy - sy * 5.0, 13.0, H - 45.0, 6.0, 2.0)
        if sy > 0:
            for i in range(n):
                bx = -W / 2.0 + 60.0 + (i + 0.5) * ((W - 120.0) / n)
                f.box("hall_glow", "warm_glass", bx, gy - 36.0, 40.0, 260.0, 120.0, 1.5)
    # south glass in three segments, with door openings at x +-450
    segs = [(-1140.0, -545.0), (-355.0, 355.0), (545.0, 1140.0)]
    for (gx0, gx1) in segs:
        gcx, gw = (gx0 + gx1) / 2.0, gx1 - gx0
        f.box("hall_glass_s", "glass", gcx, -(D / 2.0 - 4.0), 12.0, H - 44.0, gw, 3.0)
        f.box("hall_sill_s", "black", gcx, -(D / 2.0 - 4.0), 4.5, 12.0, gw, 10.0)
        # no glow plane on the south glass: the terrace looks straight in at the pianos
    # door pairs in the openings: glass leaves, brass frames, standoffs and pulls
    for dx in DOOR_X:
        for s in (-1.0, 1.0):
            f.box("hall_door", "glass", dx + s * 47.5, -(D / 2.0 - 4.0), 4.5, 300.0, 85.0, 3.0)
            f.box("hall_pull", "brass", dx + s * 14.0, -(D / 2.0 + 4.0), 120.0, 220.0, 4.0, 4.0)
            for pz2 in (130.0, 210.0):
                f.box("hall_pull_post", "brass", dx + s * 14.0, -(D / 2.0 + 1.0), pz2 - 2.0, pz2 + 2.0, 1.6, 6.0)
        f.box("hall_door_frame", "brass", dx, -(D / 2.0 - 4.0), 4.0, 306.0, 8.0, 8.0)
        f.box("hall_door_head", "brass", dx, -(D / 2.0 - 4.0), 300.0, 308.0, 190.0, 8.0)
        f.box("hall_door_thresh", "dark_metal", dx, -(D / 2.0 - 4.0), 0.0, 4.0, 190.0, 14.0)
    # the stage with the dueling pianos, and the horseshoe bar round it
    stage(f, rng)
    horseshoe_bar(f, rng)
    # booths: two along the north corners facing the stage, two along the south corners
    velvets = ["velvet_green", "velvet_navy", "velvet_plum"]
    rng.shuffle(velvets)
    booth(f, -950.0, 520.0, 4.5, yaw=180.0, velvet=velvets[0])
    booth(f, 950.0, 520.0, 4.5, yaw=180.0, velvet=velvets[1])
    booth(f, -1000.0, BOOTH_S_Y, 4.5, yaw=0.0, velvet=velvets[2])
    booth(f, 1000.0, BOOTH_S_Y, 4.5, yaw=0.0, velvet=velvets[0])
    # four real lights: stage, front bar, south booths, terrace (the rest is emissive)
    f.light("hall_light_stage", 0.0, 250.0, 410.0, 260.0, 900.0, (255, 205, 150))
    f.light("hall_light_bar", 0.0, -420.0, 390.0, 220.0, 900.0, (255, 205, 180))
    f.light("hall_light_booth", 0.0, BOOTH_S_Y, 340.0, 180.0, 800.0, (255, 200, 160))
    bump("halls")


def terrace(b, cx, cy, pz, rng):
    """The street-side terrace south of the hall: cafe sets, parasols, planters, a fire-table
    corner, festoon posts, an entry walk and a host stand by the west door lane."""
    f = Frame(b, cx, cy, pz, 0.0)
    f.box("ter_stone", "stone", 0.0, -1050.0, -2.0, 4.0, 2600.0, 700.0)
    f.box("ter_band", "field", 0.0, -1325.0, 4.0, 7.0, 2600.0, 100.0)
    f.box("ter_inlay", "brass", 0.0, -704.0, 4.0, 4.8, 2600.0, 4.0)
    cafe_set(f, -800.0, -1050.0, 4.0, rng, yaw=8.0, umbrella=True)
    cafe_set(f, 0.0, -1100.0, 4.0, rng, yaw=-6.0, umbrella=True)
    cafe_set(f, 800.0, -1050.0, 4.0, rng, yaw=5.0, umbrella=False)
    cafe_set(f, -400.0, -860.0, 4.0, rng, yaw=-90.0, umbrella=False)
    parasol(f, 1180.0, -850.0, 4.0, mk="fabric_navy")
    # fire-table corner: kit fire bowl with two lounge chairs and a low table (on the terrace stone)
    fz = 4.0
    if (MESH_OK.get("fire_bowl") and MESH_OK.get("fire_rim") and MESH_OK.get("fire_coal")
            and MESH_OK.get("fire_flame")):
        s = max(0.4, min(1.6, 150.0 / mesh_span("fire_bowl")))
        f.mesh("fire_bowl", "fire_bowl", "ht_dark", 980.0, -960.0, fz, s=s)
        f.mesh("fire_rim", "fire_rim", "ht_stone", 980.0, -960.0, fz, s=s)
        f.mesh("fire_coal", "fire_coal", "ht_dark", 980.0, -960.0, fz, s=s)
        f.mesh("fire_flame", "fire_flame", "ht_glow", 980.0, -960.0, fz, s=s, shadow=False)
    else:
        f.cyl("fire_base", "stone", 980.0, -960.0, fz - 2.0, fz + 8.0, 70.0)
        f.cyl("fire_wall", "stone_dark", 980.0, -960.0, fz + 8.0, fz + 34.0, 64.0)
        f.cyl("fire_coals", "black", 980.0, -960.0, fz + 34.0, fz + 38.0, 50.0)
        for k in range(5):
            a = k * 72.0
            fx, fy = rel(980.0, -960.0, a, 22.0, 0.0)
            f.ell("fire_flame", "bulb_amber", fx, fy, fz + 46.0, 7.0, 7.0, 14.0)
    for sy in (-1.0, 1.0):
        ch_yaw = 90.0 if sy < 0 else 270.0
        if MESH_OK.get("chair_frame") and MESH_OK.get("chair_fabric"):
            f.mesh("ter_chair_frame", "chair_frame", "ht_steel", 980.0, -960.0 + sy * 150.0, fz, yaw=ch_yaw)
            f.mesh("ter_chair_fabric", "chair_fabric", "fabric_light", 980.0, -960.0 + sy * 150.0, fz, yaw=ch_yaw)
        else:
            f.box("ter_chair", "dark_metal", 980.0, -960.0 + sy * 150.0, fz - 2.0, fz + 42.0, 70.0, 70.0)
            f.box("ter_chair_back", "dark_metal", 980.0, -960.0 + sy * 150.0, fz + 42.0, fz + 92.0, 70.0, 12.0)
    if MESH_OK.get("ctable_frame") and MESH_OK.get("ctable_top"):
        f.mesh("ter_ctable_frame", "ctable_frame", "ht_black", 1180.0, -960.0, fz)
        f.mesh("ter_ctable_top", "ctable_top", "ht_stone_pale", 1180.0, -960.0, fz)
    for px in (-1180.0, 1180.0):
        planter(f, rng, px, -1325.0, 7.0)
    for px in (-1180.0, 1180.0):
        planter(f, rng, px, -740.0, 4.0)
    host_stand(f, -760.0, HOST_Y, 4.0, yaw=-90.0)
    f.box("entry_mat", "black", 0.0, -1450.0, 0.6, 0.9, 420.0, 120.0)
    f.box("entry_mat_edge", "brass", 0.0, -1450.0, 0.5, 0.6, 428.0, 128.0)
    posts = []
    for px, py in ((-1270.0, -1370.0), (1270.0, -1370.0), (-1270.0, -730.0), (1270.0, -730.0)):
        f.cyl("ter_post", "black", px, py, 4.0, 465.0, 3.5)
        f.cyl("ter_cap", "brass", px, py, 461.0, 467.0, 5.0)
        posts.append((*f.world(px, py), pz + 465.0))
    bump("terrace posts", 4)
    festoon(b, posts[0][0], posts[0][1], posts[0][2], posts[1][0], posts[1][1], posts[1][2])
    festoon(b, posts[0][0], posts[0][1], posts[0][2], posts[2][0], posts[2][1], posts[2][2])
    festoon(b, posts[1][0], posts[1][1], posts[1][2], posts[3][0], posts[3][1], posts[3][2])
    festoon(b, posts[2][0], posts[2][1], posts[2][2], posts[3][0], posts[3][1], posts[3][2], sag=45.0)
    f.light("ter_light", 0.0, -1050.0, 320.0, 200.0, 1100.0, (255, 205, 150))
    bump("terraces")


def blade_sign(f, bar_name):
    """A lit blade sign at the terrace's south-east corner: a post, a framed black board
    running back toward the hall, a glowing face behind neon edge strips and the bar name on
    both faces."""
    f.box("blade_post", "black", 1330.0, -1380.0, -2.0, 400.0, 14.0, 14.0)
    f.box("blade_post_plinth", "stone_dark", 1330.0, -1380.0, -1.0, 6.0, 22.0, 22.0)
    f.box("blade_cap", "brass", 1330.0, -1380.0, 400.0, 410.0, 20.0, 20.0)
    f.box("blade_board", "black", 1330.0, -1260.0, 248.0, 352.0, 12.0, 240.0)   # butts the neon strips
    f.box("blade_face_e", "glow_warm", 1337.0, -1260.0, 252.0, 348.0, 0.8, 228.0)
    f.box("blade_face_w", "glow_warm", 1323.0, -1260.0, 252.0, 348.0, 0.8, 228.0)
    f.box("blade_neon_top", "neon_pink", 1330.0, -1260.0, 352.0, 360.0, 14.0, 240.0)
    f.box("blade_neon_bot", "neon_pink", 1330.0, -1260.0, 240.0, 248.0, 14.0, 240.0)
    f.box("blade_neon_end", "neon_pink", 1330.0, -1134.0, 240.0, 360.0, 14.0, 6.0)
    f.text("blade_name", bar_name, 1338.6, -1260.0, 300.0, 13.0, (255, 225, 190), yaw=0.0)
    f.text("blade_name_b", bar_name, 1321.4, -1260.0, 300.0, 13.0, (255, 225, 190), yaw=180.0)
    bump("blade signs")


def build_bar(b, cx, cy, pz, bar_name, rng):
    """The whole bar on its pad frame (axis-aligned, centre cx, cy, pad top pz).
    Hall centre at ly +250, terrace on the south side (ly -1400..-700)."""
    f = Frame(b, cx, cy, pz, 0.0)
    hall(b, cx, cy + 250.0, pz, bar_name, rng)
    terrace(b, cx, cy, pz, rng)
    blade_sign(f, bar_name)
    for px, py in ((-1650.0, 1350.0), (1650.0, 1350.0), (-1650.0, -1350.0), (1650.0, -1350.0)):
        planter(f, rng, px, py, 0.0)
    for px in (-1050.0, -700.0, 700.0, 1050.0):
        bollard(f, px, -1450.0, 0.0)
    b.light("bar_light", cx, cy - 800.0, pz + 330.0, 180.0, 1000.0, (255, 200, 170))


def pad(b, cx, cy, gz, zbase, hw, hd):
    """The bar's ground: a paved pad with a flush kerb ring and a grass apron outside it, on a
    concrete plinth from the lowest traced ground (zbase) to the pad top. The south kerb has an
    entry gap with a step and a walk across the grass. Returns the pad top."""
    gx, gd = hw + 300.0, hd + 300.0
    # grass apron as a ring outside the kerb (never under the paving)
    for (x0, x1, y0, y1) in ((cx - gx, cx + gx, cy + hd + 30.0, cy + gd),
                            (cx - gx, cx + gx, cy - gd, cy - hd - 30.0),
                            (cx - gx, cx - hw - 30.0, cy - hd - 30.0, cy + hd + 30.0),
                            (cx + hw + 30.0, cx + gx, cy - hd - 30.0, cy + hd + 30.0)):
        mx, my = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        b.box("apron_base", "concrete", mx, my, zbase, gz + 4.0, x1 - x0, y1 - y0)
        b.box("grass_top", "grass", mx, my, gz + 4.0, gz + 10.0, x1 - x0, y1 - y0)
    # pad body down to the lowest traced ground, a dark paving bed, then a tile field with joints
    b.box("pad_body", "concrete", cx, cy, zbase, gz + 10.0, 2 * hw, 2 * hd)
    b.box("pad_bed", "stone_dark", cx, cy, gz + 10.0, gz + 15.0, 2 * hw, 2 * hd)
    tile = 300.0
    nx = int(2 * hw // tile)
    ny = int(2 * hd // tile)
    for ix in range(nx):
        for iy in range(ny):
            tx = cx - hw + (ix + 0.5) * tile
            ty = cy - hd + (iy + 0.5) * tile
            h = (ix * 7 + iy * 13 + ix * iy) % 23
            mk = "stone_white" if h == 0 else ("field" if h in (5, 17) else "pave")
            b.box("pad_tile", mk, tx, ty, gz + 15.0, gz + 16.5, tile - 1.2, tile - 1.2)
    # flush kerb ring outside the paving, split on the south side for a 6 m entry gap
    kerb_x = hw + 30.0                         # the kerb line runs to +-1830
    for (mx, my, sx, sy) in ((cx, cy + hd + 15.0, 2 * hw + 60.0, 30.0),
                            (cx - (300.0 + kerb_x) / 2.0, cy - hd - 15.0, kerb_x - 300.0, 30.0),
                            (cx + (300.0 + kerb_x) / 2.0, cy - hd - 15.0, kerb_x - 300.0, 30.0),
                            (cx - hw - 15.0, cy, 30.0, 2 * hd),
                            (cx + hw + 15.0, cy, 30.0, 2 * hd)):
        b.box("kerb_base", "kerb", mx, my, zbase, gz + 12.0, sx, sy)
        b.box("kerb_cap", "kerb", mx, my, gz + 12.0, gz + 17.5, sx + 4.0, sy + 4.0)
    # entry: a step down from the pad at the gap and a paved walk across the grass
    b.box("entry_step", "stone", cx, cy - hd - 45.0, gz + 4.0, gz + 13.0, 560.0, 30.0)
    b.box("entry_step_nose", "brass", cx, cy - hd - 61.0, gz + 12.0, gz + 13.0, 560.0, 2.0)
    b.box("entry_walk", "field", cx, cy - hd - 177.0, gz + 8.0, gz + 10.5, 560.0, 234.0)
    for sy in (-1.0, 1.0):
        b.box("entry_walk_edge", "kerb", cx + sy * 290.0, cy - hd - 177.0, gz + 8.0, gz + 12.0, 20.0, 234.0)
    return gz + 16.5


CANDIDATE_OFFSETS = ((0.0, 0.0), (-600.0, 0.0), (600.0, 0.0), (0.0, -600.0), (0.0, 600.0),
                     (-600.0, -600.0), (600.0, -600.0), (-600.0, 600.0), (600.0, 600.0))


def try_block(b, clear, block, bar_name, rng):
    """Try candidate sites inside the block. Returns the bar centre or None."""
    x0, x1, y0, y1 = OP.block(block)
    bx, by = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    for dx, dy in CANDIDATE_OFFSETS:
        cx, cy = bx + dx, by + dy
        hw = hd = SITE_HALF
        if (cx - hw < x0 + OP.EDGE_KEEP or cx + hw > x1 - OP.EDGE_KEEP
                or cy - hd < y0 + OP.EDGE_KEEP or cy + hd > y1 - OP.EDGE_KEEP):
            continue
        if keepout(cx, cy):
            continue
        pts = [(cx - hw, cy - hd), (cx + hw, cy - hd), (cx - hw, cy + hd),
               (cx + hw, cy + hd), (cx, cy)]
        zs = []
        ok = True
        for (qx, qy) in pts:
            z = land(clear, qx, qy)
            if z is None:
                ok = False
                break
            zs.append(z)
        if not ok:
            continue
        if max(zs) - min(zs) > FLAT_TOL:
            continue
        gz = max(zs)
        foot = min(zs) - 40.0
        gx = hw + 300.0
        if not clear.is_clear(cx - gx, cx + gx, cy - gx, cy + gx, foot, gz + 1100.0,
                               what=f"piano bar {block} (the Strip)"):
            continue
        local = Batch()
        snap = dict(COUNT)
        try:
            pz = pad(local, cx, cy, gz, foot, 1800.0, 1500.0)
            build_bar(local, cx, cy, pz, bar_name, rng)
        except Exception as e:  # noqa: BLE001
            COUNT.clear()
            COUNT.update(snap)
            log(f"piano bar FAILED on {block} (the Strip), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
            return None
        clear.claim(cx - gx, cx + gx, cy - gx, cy + gx, foot, gz + 1100.0)
        b.merge(local)
        log(f"built {bar_name} on {block} (the Strip) at ({cx:.0f}, {cy:.0f}, pad {pz:.0f})")
        return (cx, cy)
    return None


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")
    if not _desk[0]:
        _desk[0] = True
        moved(f"hall depth 1500 -> {HALL_D:.0f} cm: the south booths and the bar's front stools "
              f"stood outside the south glass wall")
        moved(f"south booths y -560 -> {BOOTH_S_Y:.0f}; host stand y -640 -> {HOST_Y:.0f} (off the glass line, onto the terrace)")
        moved("entry bollards x -900..900 -> -1050, -700, 700, 1050 (clear of the new entry walk)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    bar_names = Names(BAR_NAMES, BAR_STEMS, BAR_TAILS, "ppnox-bar")
    built = []                  # (block, cx, cy)

    try:
        blocks = OP.district_blocks("south")      # the Strip
    except Exception as e:  # noqa: BLE001
        log(f"skip the Strip: {e}")
        SKIPPED.append("strip (no blocks)")
        blocks = []
    for block in sorted(blocks, key=OP.seed):
        if len(built) >= MAX_BARS:
            break
        rng = random.Random(OP.seed("ppnox-" + block))
        name = bar_names.pop()
        at = try_block(batch, clear, block, name, rng)
        if at is not None:
            built.append((block, at[0], at[1]))

    batch.flush()
    log(f"piano bars built: {len(built)}/{MAX_BARS} " +
        (", ".join(f"{b}" for b, _, _ in built) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("moved: " + ("; ".join(MOVED) or "none"))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")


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
