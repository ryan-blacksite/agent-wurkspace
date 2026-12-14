"""par_whiskey_lounges: Whiskey and cocktail lounges in Old Town and the bougie districts (job 647).

SWARM.md job row 647, word for word:
"| 647 | `par_whiskey_lounges` | Whiskey and cocktail lounges in Old Town and the bougie districts: "
"a back-lit bottle wall, leather club chairs, a long bar, low lamps, a fireplace | `pwkx_` | "
"`City/Paradise/WhiskeyLounges` |  | open |"

Governing text (SWARM.md, "Passes on 550-592 and paradise layer 3 (593-649, Dec 13)" and the utopia rule):
Ryan's utopia rule, in new places only. Additions only, your own prefix and folder,
`city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log where that
finds nothing usable. Invented names, no people, no real brands, no browns on furniture. Never build
on Ryan's tower or inside another job's footprint; skip and log instead. Clear of every earlier
job's pieces, off the River Walk keep-out, off shipping lanes and the port, never cutting a beach
from 318-323. Every RULES.md pass holds (bug pass, cleanup pass, photoreal bar, cross-check by
another AI family). No final pass.

What it builds (label prefix pwkx_, folder City/Paradise/WhiskeyLounges; existing materials and
meshes only, no new assets, nothing hidden, nothing removed except its own prefix):
- Up to three whiskey lounges, one per district (tried in order: Old Town, Uptown, the Estates,
  Fashion Row), on the first block whose centre fits a clear 48 x 32 m site (traced land, clear of
  buildings, clear of the River Walk keep-out, never in bay water).
- Each lounge: a paved terrace pad with a grass apron and a kerb ring; a low lounge hall (dark stone
  end walls, full-height glass fronts with slim black mullions, deep roof slab with a lit name band)
  holding a long bar with a back-lit bottle wall (glowing amber backing, glass shelves, rows of
  bottles), club chairs in facing pairs round low tables, low table lamps with warm shades, booths
  on the back wall, and a stone fireplace with an ember bed and brass mantel; an outdoor terrace
  with club chairs, a fire pit, planters and string lights; and a lit entry canopy with a blade
  sign carrying the lounge's invented name. Repeated parts are instanced (one ISM actor per part);
  lights cast no shadows. No people, no real brands, no browns.

Photoreal pass (job 686 `pass_par_whiskey_lounges`; edits this script in place, same pwkx_ prefix,
same folder and the same lounge-site search (district order and block centres) as the 647 run). The
author was Muse Spark (Meta family); this pass is by SubQ Savant, a different family. The pass rule
(SWARM.md, "Detail and props (94-111)"): "real meshes instead of engine cubes, real thickness and
materials, lit glass, no browns, no people. Keep what it places where it places it unless something
is plainly wrong; log any move." What changed:
  1. P1 (bugs): the hall's bar and fireplace point lights stood 150 cm off the hall frame origin
     (they used the pad centre instead of the hall's own centre), so they lit the wall, not the
     bar/fire; the bottle wall's glow backing was built with its width and depth swapped (a 1.5 cm
     sliver running 6 m into the room instead of a 6 m glowing wall); the blade sign faced along
     the entry walk (edge on to a guest walking up it) and its lettering floated 2 cm off the
     board; the text on every sign was a dark brown, unreadable on its own lit band.
  2. P1: the pad could float. Its body went down from the highest traced corner only 40 cm, but a
     site is accepted with up to 300 cm of fall across it: the pad is now built down from the
     lowest traced corner (and the grass and kerb with it).
  3. P1: the grass apron ran under the paving and the kerb overlapped the pad edge, all in the same
     volume; the apron is now a ring outside the kerb, and the kerb butts the paving edge.
  4. P2: real Content meshes replace the engine-shape stand-ins where the kit has them: the
     hangout kit's lounge chairs, coffee tables, bar stools, fire bowl/rim/coal/flame, the stone
     planters (pot, cope, soil) and the whiskey bottles. Their sizes are read from each mesh's
     bounds at run time (fit to a wanted height or radius) so nothing floats or sinks; every kit
     piece keeps a tightened engine-shape fallback if the mesh is ever missing.
  5. P2: lit glass: the hall glass is layered with a warm interior valance, sill and head trim,
     capped mullions and a lit name band on both faces; the bottle wall gets a real glowing
     backing, brass pilasters, shelf-edge light lines and bottles standing on their shelves.
  6. P2: the hall's front doors were only on the terrace side, so the entry walk led to a sealed
     glass wall; a matching double door with frame, pulls and threshold is added on the walk side.
  7. P2: exact-coplanar butts bedded 1-2 cm (hall glass into its end walls, fascia under the roof
     edge, name band off the fascia, door glass into its frame, bottle-wall shelves into their
     backing, bar panel into the counter, pendant caps into their shades), the bar gets a fluted
     front, a bull-nosed stone top, a brass foot rail on real brackets, and the terrace chairs now
     stand on the terrace stone (they stood 3 cm above it).
  8. P2: the roof is a real roof: an edge cap with a drip, a fascia band, a black ceiling with
     beams and recessed downlight discs; the fireplace gets a stepped hearth and mantel, a brass
     fire screen, a mirror over the mantel and a chimney that rises past the roof line.
No lounge moved: the pad, hall, terrace, bar, bottle wall, fireplace, entry canopy and blade
sign stand at the 647 centres; the fixes above are offsets inside their own parts, and the
chair-pair spacing (and the bar-stool seat height) is measured from the real kit bounds and
logged in the run log when it changes. No new materials or meshes are made: every path is an
existing asset under Content.

Run in the live editor (PC session only, after the districts it sits between):
    py "Scripts/par_whiskey_lounges.py"
Log: par_whiskey_lounges.txt next to this script. Safe to re-run: it destroys every pwkx_ actor first.
Model: SubQ Savant 1.4 Free (job 686 photoreal pass; job 647 original by Muse Spark)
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

P = "pwkx_"
FOLDER = "City/Paradise/WhiskeyLounges"

LX = "/Game/City/StreetLife/"
PD = "/Game/Bay/ParkDetail/"
PLZ = "/Game/City/Plazas/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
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
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "dark_metal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass", SF + "M_SF_GlassUpper"],
    "amber": [SF + "M_SF_Amber"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "glow_warm": [SG + "M_SGN_GlowWarm", SF + "M_SF_DrumGlow"],
    "glow_white": [SG + "M_SGN_GlowWhite"],
    "shelf_glow": [LX + "M_Lifex_ShelfGlow", LX + "M_Lifex_CounterGlow"],
    "wire": [LX + "M_Lifex_Black"],
    "fabric_cream": [LX + "M_Lifex_UmbCream"],
    "fabric_sage": [LX + "M_Lifex_UmbSage"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy"],
    "leaf": [PD + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": [PD + "MI_ParkX_Leaf_lime"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_a", PLZ + "M_PLZ_Shrub"],
    "bloom": [PD + "M_ParkX_Bloom"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "candle": [LX + "M_Lifex_Candle"],
    "counter_glow": [LX + "M_Lifex_CounterGlow", SG + "M_SGN_GlowWarm"],
    # the hangout furniture kit's own materials (City/Hangout/Downtown), all on main
    "ht_steel": [HT + "M_Hrtx_Steel"],
    "ht_black": [HT + "M_Hrtx_BlackMetal"],
    "ht_brass": [HT + "M_Hrtx_Brass"],
    "ht_stone": [HT + "M_Hrtx_StoneMid"],
    "ht_stone_pale": [HT + "M_Hrtx_StonePale"],
    "ht_dark": [HT + "M_Hrtx_DarkStone"],
    "ht_white": [HT + "M_Hrtx_White"],
    "ht_soil": [HT + "M_Hrtx_Soil"],
    "ht_glow": [HT + "M_Hrtx_GlowWarm"],
    "ht_flame": [HT + "M_Hrtx_Flame"],
    "ht_coal": [HT + "M_Hrtx_Coal"],
    "fabric_slate": [HT + "M_Hrtx_FabricSlate"],
    "fabric_light": [HT + "M_Hrtx_FabricLight"],
    "fabric_white": [HT + "M_Hrtx_FabricWhite"],
    "bottle_amber": [HT + "M_Hrtx_BottleAmber"],
    "bottle_clear": [HT + "M_Hrtx_BottleClear"],
    "bottle_green": [HT + "M_Hrtx_BottleGreen"],
}

# Real Content meshes from the hangout kit (pivots at the floor, centred). Where a piece is
# fitted (planters, stools, bottles, table spacing) its size is read from the mesh's own bounds
# at run time, so nothing is guessed and nothing floats.
MESHES = {
    "chair_frame": HT + "SM_Hrtx_LoungeFrame",
    "chair_fabric": HT + "SM_Hrtx_LoungeFabric",
    "ctable_frame": HT + "SM_Hrtx_CtableFrame",
    "ctable_top": HT + "SM_Hrtx_CtableTop",
    "stool_metal": HT + "SM_Hrtx_StoolMetal",
    "stool_seat": HT + "SM_Hrtx_StoolSeat",
    "planter": HT + "SM_Hrtx_PlanterStone",
    "planter_cope": HT + "SM_Hrtx_PlanterCope",
    "planter_soil": HT + "SM_Hrtx_PlanterSoil",
    "fire_bowl": HT + "SM_Hrtx_FireBowl",
    "fire_rim": HT + "SM_Hrtx_FireRim",
    "fire_coal": HT + "SM_Hrtx_FireCoal",
    "fire_flame": HT + "SM_Hrtx_FireFlame",
    "fire_logs": HT + "SM_Hrtx_FireLogs",
    "bottle": HT + "SM_Hrtx_Bottle",
}
MESH_OK = {}
MESH_BB = {}

CLUB_NAMES = ["The Copper Still", "Rye & Reverie", "Ash & Amber",
              "The Peated Malt", "Smoked Honey", "The Nightcap Room"]
CLUB_STEMS = ["Copper", "Rye", "Amber", "Malt", "Ember", "Vellum",
              "Juniper", "Wren", "Sable", "Marlowe"]
CLUB_TAILS = ["Still Room", "Lounge", "House", "Club", "Cellar"]

DISTRICT_ORDER = ["oldtown", "north", "estates", "fashion"]
SITE_W, SITE_D = 4800.0, 3200.0
FLAT_TOL = 300.0
WATER_TOL = 5.0
MAX_LOUNGES = 3
MAX_LIGHTS = 30
_pair_d = [None]
_stool = [False]

LOG = []
COUNT = {}
SKIPPED = []
MOVED = []
SEQ = {"text": 0, "light": 0}
M = {}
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


def moved(msg):
    MOVED.append(str(msg))
    log("MOVED: " + str(msg))


def load_materials():
    """Existing materials and meshes only, first choice first. A missing material stops the run
    before anything is destroyed (RULES.md checklist item 8); a missing optional mesh is logged
    and its engine-shape fallback is used."""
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

    def __init__(self, pool, stems, tag):
        self.pool = list(pool)
        random.Random(OP.seed(tag + "-names")).shuffle(self.pool)
        self.stems = list(stems)
        self.rng = random.Random(OP.seed(tag + "-more"))
        self.used = set()

    def pop(self):
        while self.pool:
            n = self.pool.pop()
            if n not in self.used:
                self.used.add(n)
                return n
        for _ in range(1000):
            n = f"The {self.rng.choice(self.stems)} {self.rng.choice(CLUB_TAILS)}"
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
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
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


NO_SHADOW = ("glow", "bulb", "glass", "wire", "bloom", "flower", "candle", "counter", "shelf", "amber",
             "flame", "bottle")


class Batch:
    """Queues instances by (part label, mesh, material key, shadow), plus text signs and lights.
    flush() makes one ISM actor per queue. A lounge builds into its own Batch, merged only
    when the whole lounge succeeds."""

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
                  shadow=not any(w in mk for w in NO_SHADOW))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0),
                  shadow=not any(w in mk for w in NO_SHADOW))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0),
                  shadow=not any(w in mk for w in NO_SHADOW))

    def mesh(self, label, key, mk, x, y, z, yaw=0.0, s=1.0, sz=None, shadow=True):
        """One instance of a real Content mesh (mk None keeps the mesh's own material)."""
        if not MESH_OK.get(key):
            return False
        self._put(label, MESHES[key], mk, xform(x, y, z, yaw, 0.0, 0.0, s, s, s if sz is None else sz),
                  shadow=shadow)
        return True

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 195, 130)):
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
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (0 = +x, 90 = +y)."""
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

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 195, 130)):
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
def planter(f, rng, lx, ly, z0):
    """A stone planter with soil, a clipped shrub and a ring of flowers (real kit meshes when
    present, a tightened engine-shape pot otherwise)."""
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
        b.cyl("fest_socket", "black", p[0], p[1], p[2] - 3.0, p[2], 1.6)
        b.ell("fest_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 8.0, 3.6, 3.6, 5.0)
    bump("festoon spans")


def club_chair(f, lx, ly, z0, yaw=0.0):
    """Engine-shape fallback: a leather-look club chair in near-black with brass feet."""
    cf = f.sub(lx, ly, yaw, z0)
    cf.box("chair_seat", "black", 0.0, 0.0, 38.0, 52.0, 76.0, 72.0)
    cf.box("chair_cushion", "dark_metal", 0.0, 2.0, 52.0, 60.0, 64.0, 60.0)
    cf.box("chair_back", "black", 0.0, -36.0, 52.0, 116.0, 76.0, 14.0, pitch=-8.0)
    cf.box("chair_back_pad", "dark_metal", 0.0, -29.0, 62.0, 106.0, 60.0, 9.0, pitch=-8.0)
    for sx in (-1.0, 1.0):
        cf.box("chair_arm", "black", sx * 41.0, 2.0, 52.0, 82.0, 12.0, 72.0)
        cf.box("chair_arm_top", "dark_metal", sx * 41.0, 2.0, 82.0, 88.0, 14.0, 74.0)
        for sy in (-26.0, 28.0):
            cf.cyl("chair_foot", "brass", sx * 34.0, sy, -2.0, 6.0, 3.0)
    for i in range(5):
        cf.ell("chair_stud", "brass", -24.0 + i * 12.0, -43.0, 108.0, 1.6, 1.6, 1.6)
    bump("club chairs")


def lounge_chair(f, lx, ly, z0, yaw=0.0):
    """A real kit lounge chair (frame + upholstery) when the Content mesh is there; the mesh
    faces +x, the script's chairs face +y at yaw 0, so the mesh gets yaw + 90."""
    if MESH_OK.get("chair_frame") and MESH_OK.get("chair_fabric"):
        f.mesh("chair_frame", "chair_frame", "ht_steel", lx, ly, z0, yaw=yaw + 90.0)
        f.mesh("chair_fabric", "chair_fabric", "fabric_slate", lx, ly, z0, yaw=yaw + 90.0)
        bump("club chairs")
    else:
        club_chair(f, lx, ly, z0, yaw)


def low_table(f, lx, ly, z0, rng):
    """A low cocktail table with a candle and two glasses (real kit table when present)."""
    if MESH_OK.get("ctable_frame") and MESH_OK.get("ctable_top"):
        f.mesh("lot_frame", "ctable_frame", "ht_black", lx, ly, z0)
        f.mesh("lot_top", "ctable_top", "ht_stone_pale", lx, ly, z0)
        top = z0 + mesh_top("ctable_top")
        f.cyl("lot_candle", "candle", lx + 12.0, ly - 6.0, top, top + 12.0, 2.8)
        f.ell("lot_flame", "bulb_warm", lx + 12.0, ly - 6.0, top + 15.0, 1.8, 1.8, 2.8)
        for i in range(2):
            a = 140.0 + i * 80.0
            gx, gy = rel(lx, ly, a, 24.0, 0.0)
            f.cyl("lot_glass", "glass", gx, gy, top, top + 10.0, 3.0)
            f.cyl("lot_pour", "amber", gx, gy, top, top + 5.0, 2.2)
    else:
        tf = f.sub(lx, ly, 0.0, z0)
        tf.cyl("lot_foot", "black", 0.0, 0.0, -2.0, 2.0, 30.0)
        tf.cyl("lot_stem", "black", 0.0, 0.0, 2.0, 44.0, 4.0)
        tf.cyl("lot_top", "stone", 0.0, 0.0, 44.0, 50.0, 52.0)
        tf.cyl("lot_rim", "brass", 0.0, 0.0, 42.0, 45.0, 53.0)
        tf.cyl("lot_candle", "candle", 12.0, -6.0, 50.0, 62.0, 2.8)
        tf.ell("lot_flame", "bulb_warm", 12.0, -6.0, 65.0, 1.8, 1.8, 2.8)
        for i in range(2):
            a = 140.0 + i * 80.0
            gx, gy = rel(0.0, 0.0, a, 26.0, 0.0)
            tf.cyl("lot_glass", "glass", gx, gy, 50.0, 60.0, 3.0)
            tf.cyl("lot_pour", "amber", gx, gy, 50.0, 55.0, 2.2)
    bump("low tables")


def table_lamp(f, lx, ly, z0):
    """A low table lamp: brass stem, glowing drum shade, warm bulb inside."""
    f.cyl("lamp_base", "brass", lx, ly, z0, z0 + 4.0, 10.0)
    f.cyl("lamp_stem", "brass", lx, ly, z0 + 4.0, z0 + 34.0, 1.8)
    f.cyl("lamp_shade", "glow_warm", lx, ly, z0 + 34.0, z0 + 52.0, 13.0)
    f.cyl("lamp_cap", "black", lx, ly, z0 + 51.0, z0 + 55.0, 13.5)
    f.ell("lamp_bulb", "bulb_warm", lx, ly, z0 + 42.0, 3.0, 3.0, 4.0)
    bump("table lamps")


def side_table_with_lamp(f, lx, ly, z0):
    """A small side table between two chairs with a low lamp on top."""
    f.box("side_top", "stone", lx, ly, z0 + 44.0, z0 + 49.0, 44.0, 44.0)
    f.box("side_body", "black", lx, ly, z0 - 2.0, z0 + 44.0, 30.0, 30.0)
    f.box("side_trim", "brass", lx, ly, z0 + 40.0, z0 + 44.0, 32.0, 32.0)
    table_lamp(f, lx, ly, z0 + 49.0)
    bump("side tables")


def chandelier(f, lx, ly, z0, ceil):
    """A linear brass chandelier over the lounge seating: two cords, a brass bar, five warm
    globes on short stems (emissive, no shadow)."""
    f.box("chand_bar", "brass", lx, ly, z0, z0 + 4.0, 300.0, 6.0)
    f.box("chand_bar_top", "black", lx, ly, z0 + 4.0, z0 + 6.0, 304.0, 8.0)
    for sx in (-140.0, 140.0):
        f.cyl("chand_cord", "black", lx + sx, ly, z0 + 6.0, ceil, 1.0)
    for i in range(5):
        bx = -120.0 + i * 60.0
        f.cyl("chand_stem", "brass", lx + bx, ly, z0 - 10.0, z0, 1.2)
        f.ell("chand_globe", "bulb_warm", lx + bx, ly, z0 - 16.0, 5.0, 5.0, 6.0)
    bump("chandeliers")


def chair_pair(f, lx, ly, z0, yaw, rng):
    """Two club chairs facing each other across a low table, with a lamp side table. The chair
    spacing is measured from the real table and chair bounds so their fronts never overlap."""
    pf = f.sub(lx, ly, yaw, 0.0)
    if _pair_d[0] is None:
        d = 95.0
        if MESH_OK.get("ctable_top") and MESH_OK.get("chair_frame"):
            tb = mesh_bb("ctable_top")
            cb = mesh_bb("chair_frame")
            d = max(95.0, (tb[3] - tb[2]) / 2.0 + 10.0 + (cb[1] - cb[0]) / 2.0)
        _pair_d[0] = d
        if abs(d - 95.0) > 0.5:
            moved(f"chair pairs: chairs at +-95 -> +-{d:.0f} cm so the kit table and the chair "
                  f"fronts keep a 10 cm gap")
    d = _pair_d[0]
    lounge_chair(pf, 0.0, -d, z0, yaw=0.0)
    lounge_chair(pf, 0.0, d, z0, yaw=180.0)
    low_table(pf, 0.0, 0.0, z0, rng)
    side_table_with_lamp(pf, 95.0, 0.0, z0)
    bump("chair pairs")


def booth(f, lx, ly, z0, yaw=0.0):
    """A leather-look booth: a charcoal banquette U round a stone table, with a pendant above."""
    bf = f.sub(lx, ly, yaw, z0)
    W, D = 260.0, 150.0
    bf.box("booth_base", "black", 0.0, -20.0, -2.0, 12.0, W - 8.0, 110.0)
    bf.box("booth_back", "black", 0.0, -D / 2.0, 12.0, 110.0, W, 24.0)
    bf.box("booth_back_top", "dark_metal", 0.0, -D / 2.0, 110.0, 118.0, W, 28.0)
    for sx in (-1.0, 1.0):
        bf.box("booth_side", "black", sx * (W / 2.0 - 12.0), 20.0, 12.0, 100.0, 24.0, D - 24.0)
        bf.box("booth_side_top", "dark_metal", sx * (W / 2.0 - 12.0), 20.0, 100.0, 106.0, 26.0, D - 20.0)
    bf.box("booth_seat", "dark_metal", 0.0, -10.0, 40.0, 52.0, W - 48.0, D - 60.0)
    bf.box("booth_seat_front", "black", 0.0, 34.0, 12.0, 52.0, W - 48.0, 4.0)
    for i in range(5):
        bf.ell("booth_tuft", "black", -96.0 + i * 48.0, -D / 2.0 + 12.5, 76.0, 2.2, 1.2, 2.2)
    bf.box("booth_table", "stone", 0.0, 45.0, 70.0, 75.0, 150.0, 70.0)
    bf.box("booth_ped", "black", 0.0, 45.0, -2.0, 70.0, 10.0, 10.0)
    bf.box("booth_ped_foot", "brass", 0.0, 45.0, -2.0, 0.0, 40.0, 40.0)
    bf.cyl("booth_candle", "candle", -30.0, 45.0, 75.0, 88.0, 3.0)
    bf.ell("booth_flame", "bulb_warm", -30.0, 45.0, 91.0, 2.0, 2.0, 3.0)
    bf.cyl("booth_glass", "glass", 30.0, 45.0, 75.0, 86.0, 3.2)
    bf.cyl("booth_cord", "black", 0.0, 10.0, 296.0, 424.0, 1.2)
    bf.cyl("booth_shade", "brass", 0.0, 10.0, 272.0, 301.0, 22.0)
    bf.cyl("booth_shade_cap", "black", 0.0, 10.0, 300.0, 304.0, 20.0)
    bf.ell("booth_bulb", "bulb_warm", 0.0, 10.0, 266.0, 4.0, 4.0, 6.0)
    bump("booths")


def bottle_wall(f, lx, ly, z0, yaw=0.0, width=700.0):
    """The back-lit bottle wall: black panel, amber glow backing, brass pilasters, glass
    shelves with light lines, and bottle rows (real bottle mesh when present)."""
    bf = f.sub(lx, ly, yaw, z0)
    bf.box("bw_panel", "black", 0.0, -14.0, -2.0, 280.0, width, 28.0)
    bf.box("bw_back_glow", "counter_glow", 0.0, 0.5, 30.0, 250.0, width - 60.0, 1.5)
    for sx in (-1.0, 1.0):
        bf.box("bw_pilaster", "brass", sx * (width / 2.0 - 8.0), -1.0, 0.0, 252.0, 16.0, 5.0)
    rng_b = random.Random(47)
    for sz in (86.0, 156.0, 226.0):
        bf.box("bw_shelf", "glass", 0.0, 7.0, sz, sz + 3.0, width - 80.0, 16.0)
        bf.box("bw_shelf_light", "shelf_glow", 0.0, 6.0, sz - 4.0, sz - 2.0, width - 84.0, 2.0)
        n = 12
        for i in range(n):
            bx = -width / 2.0 + 70.0 + i * ((width - 140.0) / (n - 1))
            tall = rng_b.random() < 0.3
            h = (30.0 if tall else 20.0) + rng_b.choice((0.0, 3.0, 6.0))
            mk = rng_b.choice(("bottle_amber", "bottle_clear", "bottle_green"))
            if MESH_OK.get("bottle"):
                s = max(0.3, min(2.0, h / max(1.0, mesh_top("bottle"))))
                bf.mesh("bw_bottle", "bottle", mk, bx, 8.0, sz + 3.0, s=s, shadow=False)
            else:
                bf.cyl("bw_bottle", mk, bx, 8.0, sz + 3.0, sz + 3.0 + h, 4.2)
                bf.cyl("bw_neck", mk, bx, 8.0, sz + 3.0 + h, sz + 7.0 + h, 1.6)
    bf.box("bw_frame_top", "brass", 0.0, 0.0, 252.0, 260.0, width - 40.0, 6.0)
    bump("bottle walls")


def bar_stool(f, lx, ly, z0):
    """A bar stool with its seat at a real bar height (76 cm), not the old 64."""
    if MESH_OK.get("stool_seat") and MESH_OK.get("stool_metal"):
        s = max(0.5, min(1.6, 76.0 / max(1.0, mesh_top("stool_seat"))))
        if not _stool[0]:
            _stool[0] = True
            log(f"bar stools: kit meshes fitted to a 76 cm seat top (was 64), scale {s:.2f}")
        f.mesh("bar_stool", "stool_metal", "ht_black", lx, ly, z0, s=s)
        f.mesh("bar_stool_seat", "stool_seat", "fabric_slate", lx, ly, z0, s=s)
    else:
        f.cyl("bar_stool", "dark_metal", lx, ly, z0 + 70.0, z0 + 76.0, 17.0)
        f.cyl("bar_stool_stem", "black", lx, ly, z0 - 2.0, z0 + 70.0, 2.6)
        f.cyl("bar_stool_foot", "brass", lx, ly, z0 + 12.0, z0 + 15.0, 14.0)
    bump("bar stools")


def lounge_bar(f, lx, ly, z0, yaw=0.0):
    """The long bar: a fluted counter with a bull-nosed stone top and brass foot rail, stools,
    the back-lit bottle wall behind it, and two warm pendants."""
    bf = f.sub(lx, ly, yaw, z0)
    W = 700.0
    bf.box("bar_front", "stone_dark", 0.0, 0.0, -2.0, 108.0, W, 60.0)
    bf.box("bar_face_panel", "black", 0.0, 30.5, 10.0, 96.0, W - 40.0, 2.0)
    bf.box("bar_face_trim", "brass", 0.0, 31.0, 92.0, 96.0, W - 40.0, 2.5)
    for i in range(13):
        rx = -W / 2.0 + 30.0 + i * ((W - 60.0) / 12.0)
        bf.box("bar_reed", "brass", rx, 32.0, 10.0, 92.0, 4.0, 2.0)
    bf.box("bar_top", "stone", 0.0, 0.0, 108.0, 114.0, W + 20.0, 90.0)
    bf.rod("bar_nose", "stone", 0.0, 45.0, 111.0, W + 20.0, 3.0, pitch=90.0)
    bf.rod("bar_rail", "brass", 0.0, 36.0, 21.0, W - 20.0, 2.0, pitch=90.0)
    for rx in (-W / 2.0 + 80.0, 0.0, W / 2.0 - 80.0):
        bf.box("bar_rail_arm", "brass", rx, 33.0, 19.0, 23.0, 4.0, 8.0)
    bottle_wall(bf, 0.0, -190.0, 0.0, yaw=0.0, width=W)
    for i in range(5):
        sx = -W / 2.0 + 90.0 + i * ((W - 180.0) / 4.0)
        bar_stool(bf, sx, 110.0, 0.0)
    for i in range(3):
        gx = -200.0 + i * 200.0
        bf.cyl("bar_glass", "glass", gx, 10.0, 114.0, 124.0, 3.2)
        bf.cyl("bar_pour", "amber", gx, 10.0, 114.0, 119.0, 2.2)
    for sx in (-180.0, 180.0):
        bf.cyl("bar_cord", "black", sx, 0.0, 296.0, 400.0, 1.2)
        bf.cyl("bar_shade", "brass", sx, 0.0, 272.0, 301.0, 26.0)
        bf.cyl("bar_shade_cap", "black", sx, 0.0, 300.0, 304.0, 22.0)
        bf.ell("bar_bulb", "bulb_warm", sx, 0.0, 268.0, 4.5, 4.5, 6.5)
    bump("bars")


def fireplace(f, lx, ly, z0, yaw=0.0):
    """A stone fireplace: stepped hearth, piers, lintel with a brass mantel, ember bed, a brass
    fire screen, a mirror over the mantel and a chimney breast rising past the roof line."""
    ff = f.sub(lx, ly, yaw, z0)
    W = 420.0
    ff.box("fp_hearth_lo", "stone", 0.0, 55.0, -2.0, 8.0, W + 80.0, 190.0)
    ff.box("fp_hearth_hi", "stone_white", 0.0, 40.0, 8.0, 14.0, W + 40.0, 130.0)
    ff.box("fp_hearth_edge", "brass", 0.0, 40.0, 14.0, 16.0, W + 44.0, 134.0)
    for sx in (-1.0, 1.0):
        ff.box("fp_pier", "stone_dark", sx * (W / 2.0 - 30.0), 0.0, 14.0, 190.0, 60.0, 90.0)
        ff.box("fp_pier_face", "stone", sx * (W / 2.0 - 30.0), 46.0, 20.0, 184.0, 44.0, 4.0)
    ff.box("fp_lintel", "stone_dark", 0.0, 0.0, 190.0, 230.0, W, 90.0)
    ff.box("fp_mantel", "brass", 0.0, 0.0, 230.0, 236.0, W + 20.0, 100.0)
    ff.box("fp_mantel_top", "stone_white", 0.0, 0.0, 236.0, 242.0, W + 12.0, 96.0)
    ff.box("fp_back", "black", 0.0, -60.0, 14.0, 190.0, W - 120.0, 20.0)
    ff.box("fp_floor", "black", 0.0, -10.0, 14.0, 18.0, W - 120.0, 100.0)
    ff.box("fp_logs", "black", 0.0, -10.0, 18.0, 32.0, 120.0, 40.0)
    ff.cyl("fp_embers", "counter_glow", 0.0, -10.0, 32.0, 37.0, 70.0)
    for k in range(5):
        fx = -56.0 + k * 28.0
        ff.ell("fp_flame", "bulb_amber", fx, -10.0, 50.0, 6.0, 6.0, 16.0)
    ff.box("fp_screen", "glass", 0.0, 55.0, 16.0, 180.0, W - 130.0, 1.2)
    for sx in (-1.0, 1.0):
        ff.box("fp_screen_frame", "brass", sx * (W / 2.0 - 64.0), 55.0, 16.0, 180.0, 4.0, 2.0)
    ff.box("fp_screen_top", "brass", 0.0, 55.0, 176.0, 180.0, W - 126.0, 2.0)
    # mirror over the mantel, on the chimney breast's face
    ff.box("fp_mirror", "glass", 0.0, -8.8, 260.0, 372.0, W - 120.0, 1.5)
    ff.box("fp_mirror_frame", "brass", 0.0, -7.5, 256.0, 262.0, W - 110.0, 3.0)
    ff.box("fp_mirror_frame2", "brass", 0.0, -7.5, 370.0, 376.0, W - 110.0, 3.0)
    for sx in (-1.0, 1.0):
        ff.box("fp_mirror_side", "brass", sx * (W / 2.0 - 62.0), -7.5, 256.0, 376.0, 3.0, 3.0)
    ff.box("fp_pic_light", "brass", 0.0, -5.0, 382.0, 386.0, 240.0, 6.0)
    ff.box("fp_pic_glow", "bulb_warm", 0.0, -3.5, 378.0, 382.0, 220.0, 2.0)
    # chimney breast rises through the roof line into a capped stack
    ff.box("fp_breast", "stone_dark", 0.0, -40.0, 242.0, 470.0, 200.0, 60.0)
    ff.box("fp_breast_cap", "brass", 0.0, -40.0, 470.0, 480.0, 210.0, 70.0)
    ff.box("fp_chimney_pot", "black", 0.0, -40.0, 480.0, 520.0, 60.0, 40.0)
    for sx in (-60.0, 60.0):
        ff.cyl("fp_dog", "brass", sx, 20.0, 14.0, 48.0, 2.5)
    ff.box("fp_basket", "black", W / 2.0 + 80.0, 0.0, -2.0, 40.0, 70.0, 70.0)
    for i in range(3):
        ff.rod("fp_log", "black", W / 2.0 + 80.0, 0.0, 46.0 + i * 10.0, 60.0, 5.0, yaw=i * 30.0, pitch=90.0)
    bump("fireplaces")


def fire_pit(f, lx, ly, z0):
    """A round fire pit with a stone seat ring (real kit bowl/rim/coal/flame when present)."""
    if (MESH_OK.get("fire_bowl") and MESH_OK.get("fire_rim") and MESH_OK.get("fire_coal")
            and MESH_OK.get("fire_flame")):
        s = max(0.4, min(1.6, 160.0 / mesh_span("fire_bowl")))
        f.mesh("fire_bowl", "fire_bowl", "ht_dark", lx, ly, z0 - 4.0, s=s)
        f.mesh("fire_rim", "fire_rim", "ht_stone", lx, ly, z0 - 4.0, s=s)
        f.mesh("fire_coal", "fire_coal", "ht_coal", lx, ly, z0 - 4.0, s=s)
        f.mesh("fire_flame", "fire_flame", "ht_flame", lx, ly, z0 - 4.0, s=s, shadow=False)
        if MESH_OK.get("fire_logs"):
            f.mesh("fire_logs", "fire_logs", "ht_coal", lx, ly, z0 - 4.0, s=s)
    else:
        f.cyl("fire_base", "stone", lx, ly, z0 - 4.0, z0 + 6.0, 130.0)
        f.cyl("fire_wall", "stone_dark", lx, ly, z0 + 6.0, z0 + 52.0, 120.0)
        f.cyl("fire_coals", "black", lx, ly, z0 + 52.0, z0 + 58.0, 96.0)
        f.cyl("fire_embit", "counter_glow", lx, ly, z0 + 58.0, z0 + 62.0, 70.0)
        for k in range(5):
            a = k * 72.0
            fx, fy = rel(lx, ly, a, 34.0, 0.0)
            f.ell("fire_flame", "bulb_amber", fx, fy, z0 + 72.0, 7.0, 7.0, 14.0)
    for k in range(6):
        a = k * 60.0
        bx, by = rel(lx, ly, a, 210.0, 0.0)
        f.boxc("fire_seat", "dark_metal", bx, by, z0 + 45.0, 60.0, 60.0, 6.0, yaw=a)
        for sx in (-22.0, 22.0):
            ex, ey = rel(bx, by, a, 0.0, sx)
            f.box("fire_seat_leg", "black", ex, ey, z0 - 2.0, z0 + 45.0, 5.0, 5.0)
    bump("fire pits")


def entry_canopy(f, lx, ly, z0, yaw, lounge_name):
    """The lit entry canopy: two slim columns, a deep roof slab with a glowing edge, a lit
    lounge-name band, and a two-sided blade sign beside the walk."""
    cf = f.sub(lx, ly, yaw, z0)
    W, D, H = 900.0, 420.0, 340.0
    for sx in (-1.0, 1.0):
        cf.cyl("ent_col", "steel", sx * (W / 2.0 - 60.0), 0.0, -2.0, H, 12.0)
        cf.cyl("ent_foot", "dark_metal", sx * (W / 2.0 - 60.0), 0.0, -2.0, 10.0, 22.0)
        cf.cyl("ent_col_cap", "brass", sx * (W / 2.0 - 60.0), 0.0, H - 8.0, H, 14.0)
    cf.box("ent_roof", "concrete", 0.0, 0.0, H, H + 36.0, W, D)
    cf.box("ent_fascia", "black", 0.0, -D / 2.0 + 6.0, H - 56.0, H - 6.0, W, 12.0)
    cf.box("ent_glow", "glow_warm", 0.0, -D / 2.0 - 2.0, H - 50.0, H - 12.0, W - 100.0, 1.5)
    cf.text("ent_name", lounge_name, 0.0, -D / 2.0 - 3.0, H - 31.0, 22.0, (255, 236, 205), yaw=-90.0)
    cf.box("ent_edge", "glow_warm", 0.0, -D / 2.0 + 2.0, H + 34.0, H + 38.0, W - 40.0, 4.0)
    # Two-sided blade sign on two posts beside the walk: board wide in x, read along the walk.
    bf = cf.sub(W / 2.0 + 260.0, D / 2.0 + 60.0)
    for sx in (-110.0, 110.0):
        bf.box("blade_post", "black", sx, 0.0, -2.0, 250.0, 10.0, 10.0)
    bf.box("blade_board", "black", 0.0, 0.0, 240.0, 320.0, 260.0, 10.0)
    for sy in (-1.0, 1.0):
        bf.box("blade_face", "glow_warm", 0.0, sy * 5.5, 248.0, 312.0, 246.0, 1.0)
        bf.text("blade_name", lounge_name, 0.0, sy * 6.2, 280.0, 18.0, (255, 236, 205), yaw=-sy * 90.0)
    bump("entry canopies")


# ------------------------------------------------------------------ one lounge
def hall(b, cx, cy, pz, lounge_name, rng):
    """The low lounge hall with its bar, bottle wall, chairs, lamps and fireplace."""
    f = Frame(b, cx, cy, pz, 0.0)
    W, D, H = 2600.0, 1300.0, 400.0
    # floor slab and inner floor; roof slab with an overhang; fascia carries the lit name band
    f.box("hall_floor", "stone", 0.0, 0.0, -6.5, 0.5, W + 120.0, D + 120.0)
    f.box("hall_floor_in", "concrete", 0.0, 0.0, 0.5, 4.5, W, D)
    f.box("hall_rug", "black", -350.0, 150.0, 4.0, 6.0, 1100.0, 700.0)
    for dx, dy, sx, sy in ((0.0, 350.0, 1100.0, 10.0), (0.0, -350.0, 1100.0, 10.0),
                          (-550.0, 0.0, 10.0, 700.0), (550.0, 0.0, 10.0, 700.0)):
        f.box("hall_rug_trim", "brass", -350.0 + dx, 150.0 + dy, 5.5, 7.0, sx, sy)
    f.box("hall_roof", "concrete", 0.0, 0.0, H, H + 36.0, W + 160.0, D + 160.0)
    f.box("hall_roof_edge", "black", 0.0, 0.0, H - 27.0, H + 1.0, W + 164.0, D + 164.0)
    f.box("hall_roof_cap", "brass", 0.0, 0.0, H + 36.0, H + 40.0, W + 150.0, D + 150.0)
    # ceiling: black plane with beams and recessed downlight discs
    f.box("hall_ceiling", "black", 0.0, 0.0, H - 3.0, H - 1.0, W - 140.0, D - 140.0)
    for bx in (-800.0, 0.0, 800.0):
        f.box("hall_beam", "dark_metal", bx, 0.0, H - 12.0, H - 2.0, 24.0, D - 140.0)
    for i in range(7):
        dx = -900.0 + i * 300.0
        for sy in (-1.0, 1.0):
            f.cyl("hall_downlight", "glow_warm", dx, sy * 420.0, H - 4.0, H - 2.5, 9.0)
    for sy in (-1.0, 1.0):
        # fascia, lit name band and the sign, on both long faces
        f.box("hall_fascia", "black", 0.0, sy * (D / 2.0 + 76.0), H - 80.0, H - 30.0, W - 200.0, 6.0)
        f.box("hall_band", "glow_warm", 0.0, sy * (D / 2.0 + 81.0), H - 68.0, H - 36.0, W - 280.0, 1.5)
        f.text("hall_name", lounge_name, 0.0, sy * (D / 2.0 + 83.0), H - 52.0, 26.0, (255, 236, 205),
               yaw=sy * 90.0)
    # dark stone end walls on black plinths; glass long sides with slim black mullions
    for sx in (-1.0, 1.0):
        f.box("hall_end_plinth", "black", sx * (W / 2.0 - 30.0), 0.0, 4.0, 16.0, 64.0, D + 2.0)
        f.box("hall_end", "stone_dark", sx * (W / 2.0 - 30.0), 0.0, 16.0, H - 28.0, 60.0, D)
        f.box("hall_end_cap", "brass", sx * (W / 2.0 - 30.0), 0.0, H - 42.0, H - 28.0, 64.0, D + 4.0)
    for sy in (-1.0, 1.0):
        f.box("hall_glass", "glass", 0.0, sy * (D / 2.0 - 4.0), 5.0, H - 28.0, W - 120.0, 3.0)
        f.box("hall_sill", "black", 0.0, sy * (D / 2.0 - 4.0), 4.0, 20.0, W - 120.0, 8.0)
        f.box("hall_head", "black", 0.0, sy * (D / 2.0 - 4.0), H - 46.0, H - 28.0, W - 120.0, 8.0)
        f.box("hall_valance", "black", 0.0, sy * (D / 2.0 - 22.0), 282.0, 300.0, W - 140.0, 12.0)
        f.box("hall_cove", "counter_glow", 0.0, sy * (D / 2.0 - 30.0), 278.0, 282.0, W - 200.0, 1.0)
        n = 11
        for i in range(n):
            # warm interior light panels, one per glass bay, so the room reads lit from outside
            bx = -W / 2.0 + 60.0 + (i + 0.5) * ((W - 120.0) / n)
            f.box("hall_glow", "counter_glow", bx, sy * (D / 2.0 - 40.0), 40.0, 280.0, 120.0, 1.5)
        for i in range(n + 1):
            mx = -W / 2.0 + 60.0 + i * ((W - 120.0) / n)
            f.box("hall_mull", "black", mx, sy * (D / 2.0 - 4.0), 19.0, H - 45.0, 10.0, 8.0)
            f.box("hall_mull_cap", "brass", mx, sy * (D / 2.0 - 3.0), 19.0, H - 45.0, 6.0, 2.0)
    # brass sconces on the end walls inside, with warm globes
    for sx in (-1.0, 1.0):
        for gy in (-360.0, 0.0, 360.0):
            f.box("sconce_plate", "brass", sx * (W / 2.0 - 32.0), gy, 214.0, 226.0, 3.0, 10.0)
            f.cyl("sconce_arm", "brass", sx * (W / 2.0 - 38.0), gy, 220.0, 222.0, 1.6)
            f.ell("sconce_globe", "bulb_warm", sx * (W / 2.0 - 44.0), gy, 220.0, 5.0, 5.0, 7.0)
    # double glass doors on both long faces (terrace side and the entry-walk side), bedded
    # 1 cm into the glass, with brass centre posts, pulls on standoffs and a dark threshold
    for sy in (-1.0, 1.0):
        dy = sy * (D / 2.0 + 0.5)
        for dx in (-46.0, 46.0):
            f.box("hall_door", "glass", dx, dy, 5.0, 290.0, 84.0, 3.0)
            px = dx - (30.0 if dx > 0 else -30.0)
            f.box("hall_pull", "brass", px, dy + sy * 4.0, 120.0, 220.0, 4.0, 4.0)
            for pz2 in (130.0, 210.0):
                f.cyl("hall_pull_post", "brass", px, dy + sy * 2.0, pz2 - 2.0, pz2 + 2.0, 1.6)
        f.box("hall_door_post", "brass", 0.0, dy, 4.0, 296.0, 8.0, 8.0)
        f.box("hall_door_thresh", "dark_metal", 0.0, dy, 0.0, 5.0, 300.0, 14.0)
    # inside: fireplace on the west wall (facing east into the room), bar with bottle wall
    # on the east, chairs between
    fireplace(f, -W / 2.0 + 190.0, -80.0, 4.5, yaw=-90.0)
    lounge_bar(f, 650.0, -280.0, 4.5, yaw=0.0)
    chair_pair(f, -550.0, 200.0, 4.5, 90.0, rng)
    chair_pair(f, 50.0, 250.0, 4.5, 90.0, rng)
    booth(f, -300.0, -480.0, 4.5, yaw=0.0)
    booth(f, -700.0, -480.0, 4.5, yaw=0.0)
    chandelier(f, -350.0, 150.0, 330.0, H - 2.0)
    # three real lights: over the bar, at the fireplace and over the seating (the rest is emissive)
    f.light("hall_light_bar", 650.0, -280.0, 330.0, 220.0, 900.0, (255, 195, 130))
    f.light("hall_light_fire", -W / 2.0 + 190.0, -80.0, 300.0, 200.0, 800.0, (255, 170, 110))
    f.light("hall_light_seat", -350.0, 150.0, 300.0, 180.0, 800.0, (255, 200, 140))
    bump("halls")


def terrace(b, cx, cy, pz, lounge_name, rng):
    """The outdoor terrace north of the hall: club chairs, a fire pit, planters, a pergola
    and string lights."""
    f = Frame(b, cx, cy, pz, 0.0)
    # terrace stone sits on the pad top, kept inside the pad edge
    f.box("ter_stone", "stone", 0.0, 1205.0, -2.0, 4.0, 3000.0, 770.0)
    f.box("ter_band", "field", 0.0, 820.0, 4.0, 6.0, 3000.0, 90.0)
    lounge_chair(f, -900.0, 1250.0, 4.0, yaw=0.0)
    lounge_chair(f, -900.0, 1450.0, 4.0, yaw=180.0)
    low_table(f, -900.0, 1350.0, 4.0, rng)
    lounge_chair(f, -100.0, 1250.0, 4.0, yaw=10.0)
    lounge_chair(f, -100.0, 1450.0, 4.0, yaw=190.0)
    low_table(f, -100.0, 1350.0, 4.0, rng)
    side_table_with_lamp(f, 350.0, 1350.0, 4.0)
    fire_pit(f, 950.0, 1350.0, 4.0)
    for px, py in ((-1450.0, 900.0), (1450.0, 900.0), (-1450.0, 1500.0), (1450.0, 1500.0)):
        planter(f, rng, px, py, 4.0)
    for px in (-600.0, 0.0, 600.0):
        bollard(f, px, 1560.0, 4.0)
    posts = []
    for px, py in ((-1400.0, 880.0), (1400.0, 880.0), (-1400.0, 1560.0), (1400.0, 1560.0)):
        f.cyl("ter_post", "black", px, py, 4.0, 459.0, 3.5)
        f.cyl("ter_cap", "brass", px, py, 455.0, 461.0, 5.0)
        posts.append((cx + px, cy + py, pz + 459.0))
    # pergola beams and slats over the seating (real section, not a plane)
    for py in (880.0, 1560.0):
        f.box("ter_beam", "dark_metal", 0.0, py, 452.0, 466.0, 2840.0, 10.0)
    for px in (-1400.0, 1400.0):
        f.box("ter_beam_side", "dark_metal", px, 1220.0, 452.0, 466.0, 10.0, 690.0)
    for i in range(15):
        px = -1330.0 + i * 190.0
        f.box("ter_slat", "steel", px, 1220.0, 466.0, 472.0, 6.0, 700.0)
    bump("terrace posts", 4)
    festoon(b, posts[0][0], posts[0][1], posts[0][2] - 20.0, posts[1][0], posts[1][1], posts[1][2] - 20.0, sag=55.0)
    festoon(b, posts[2][0], posts[2][1], posts[2][2] - 20.0, posts[3][0], posts[3][1], posts[3][2] - 20.0, sag=55.0)
    f.light("ter_light", 0.0, 1350.0, 320.0, 200.0, 1100.0, (255, 195, 130))
    bump("terraces")


def build_lounge(b, cx, cy, pz, lounge_name, rng):
    """The whole lounge on its pad frame (axis-aligned, centre cx, cy, pad top pz)."""
    f = Frame(b, cx, cy, pz, 0.0)
    hall(b, cx, cy - 150.0, pz, lounge_name, rng)
    terrace(b, cx, cy - 150.0, pz, lounge_name, rng)
    # entry walk south of the hall: paved walk, canopy, blade sign (walk base sits below
    # the grass apron top so the part past the pad edge never floats)
    f.box("ent_walk", "field", 0.0, -1350.0, -7.0, 3.0, 1200.0, 700.0)
    entry_canopy(f, -100.0, -1350.0, 0.0, 0.0, lounge_name)
    for px in (-720.0, 720.0):
        planter(f, rng, px, -1350.0, 0.0)
    # lawn edging and planting round the pad
    for px, py in ((-2000.0, 1300.0), (2000.0, 1300.0), (-2000.0, -1300.0), (2000.0, -1300.0)):
        planter(f, rng, px, py, 0.0)
    for px in (-700.0, -100.0, 500.0):
        bollard(f, px, -950.0, 0.0)
    f.light("lounge_light", -100.0, -1350.0, 380.0, 200.0, 1100.0, (255, 195, 130))
    bump("lounges")


def pad(b, cx, cy, gz, zbase, hw, hd):
    """The lounge's ground: a paved pad with a kerb ring and a grass apron outside it.
    gz is the highest traced ground, zbase the lowest minus a margin. pz is the pad top."""
    gx, gd = hw + 300.0, hd + 300.0
    # grass apron as a ring (never under the paving)
    for (x0, x1, y0, y1) in ((cx - gx, cx + gx, cy + hd + 30.0, cy + gd),
                            (cx - gx, cx + gx, cy - gd, cy - hd - 30.0),
                            (cx - gx, cx - hw - 30.0, cy - hd - 30.0, cy + hd + 30.0),
                            (cx + hw + 30.0, cx + gx, cy - hd - 30.0, cy + hd + 30.0)):
        mx, my = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        b.box("grass_soil", "soil", mx, my, zbase, gz + 4.0, x1 - x0, y1 - y0)
        b.box("grass_top", "grass", mx, my, gz + 4.0, gz + 10.0, x1 - x0, y1 - y0)
    # pad body down to the lowest ground, dark paving bed, then a tile field with 1 cm joints
    b.box("pad_body", "soil", cx, cy, zbase, gz + 10.0, 2 * hw, 2 * hd)
    b.box("pad_bed", "stone_dark", cx, cy, gz + 10.0, gz + 15.0, 2 * hw, 2 * hd)
    tile = 400.0
    nx = int(2 * hw // tile)
    ny = int(2 * hd // tile)
    for ix in range(nx):
        for iy in range(ny):
            tx = cx - hw + (ix + 0.5) * tile
            ty = cy - hd + (iy + 0.5) * tile
            h = (ix * 7 + iy * 13 + ix * iy) % 23
            mk = "stone_white" if h == 0 else ("field" if h in (5, 17) else "pave")
            b.box("pad_tile", mk, tx, ty, gz + 15.0, gz + 16.5, tile - 1.0, tile - 1.0)
    # kerb ring outside the paving: base plus a chamfered cap (2 cm proud of the tile top)
    for (mx, my, sx, sy) in ((cx, cy + hd + 15.0, 2 * hw + 60.0, 30.0), (cx, cy - hd - 15.0, 2 * hw + 60.0, 30.0),
                            (cx - hw - 15.0, cy, 30.0, 2 * hd), (cx + hw + 15.0, cy, 30.0, 2 * hd)):
        b.box("kerb_base", "kerb", mx, my, zbase, gz + 12.0, sx, sy)
        b.box("kerb_cap", "kerb", mx, my, gz + 12.0, gz + 18.5, sx + 4.0, sy + 4.0)
    return gz + 16.5


def try_block(b, clear, block, district, lounge_name, rng):
    """Try the block's centre as a lounge site. Returns the lounge centre or None."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    if (cx - hw < x0 + 500.0 or cx + hw > x1 - 500.0
            or cy - hd < y0 + 500.0 or cy + hd > y1 - 500.0):
        return None
    for qx, qy in ((cx - hw, cy - hd), (cx + hw, cy - hd), (cx - hw, cy + hd),
                   (cx + hw, cy + hd), (cx, cy)):
        if keepout(qx, qy):
            log(f"skip {block} ({district}): inside the River Walk keep-out")
            return None
    pts = [(cx - hw, cy - hd), (cx + hw, cy - hd), (cx - hw, cy + hd), (cx + hw, cy + hd),
           (cx, cy), (cx - hw, cy), (cx + hw, cy), (cx, cy - hd), (cx, cy + hd),
           (cx - hw - 300.0, cy - hd - 300.0), (cx + hw + 300.0, cy - hd - 300.0),
           (cx - hw - 300.0, cy + hd + 300.0), (cx + hw + 300.0, cy + hd + 300.0)]
    zs = []
    for (qx, qy) in pts:
        z = land(clear, qx, qy)
        if z is None:
            log(f"skip {block} ({district}): no land (water or nothing under it)")
            return None
        zs.append(z)
    if max(zs) - min(zs) > FLAT_TOL:
        log(f"skip {block} ({district}): ground varies {max(zs) - min(zs):.0f} cm over limit {FLAT_TOL:.0f}")
        return None
    gz = max(zs)
    zbase = min(zs) - 40.0
    gx, gd = hw + 300.0, hd + 300.0
    if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, zbase, gz + 650.0,
                          what=f"lounge {block} ({district})"):
        return None
    local = Batch()
    snap = dict(COUNT)
    try:
        pz = pad(local, cx, cy, gz, zbase, hw, hd)
        build_lounge(local, cx, cy, pz, lounge_name, rng)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"lounge FAILED on {block} ({district}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, zbase, gz + 650.0)
    b.merge(local)
    log(f"built {lounge_name} on {block} ({district}) at ({cx:.0f}, {cy:.0f}, pad {pz:.0f}, base {zbase:.0f})")
    return (cx, cy)


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    lounge_names = Names(CLUB_NAMES, CLUB_STEMS, "pwkx-lounge")
    built = []                  # (district, block, cx, cy)

    for district in DISTRICT_ORDER:
        if len(built) >= MAX_LOUNGES:
            break
        try:
            blocks = OP.district_blocks(district)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            SKIPPED.append(f"{district} (no blocks)")
            continue
        placed_here = False
        for block in sorted(blocks, key=OP.seed):
            rng = random.Random(OP.seed("pwkx-" + block))
            name = lounge_names.pop()
            at = try_block(batch, clear, block, district, name, rng)
            if at is not None:
                built.append((district, block, at[0], at[1]))
                placed_here = True
                break
        if not placed_here:
            SKIPPED.append(f"{district} (nothing fitted)")
            log(f"{district}: no block had room for a lounge")

    batch.flush()
    log(f"lounges built: {len(built)}/{MAX_LOUNGES} " +
        (", ".join(f"{b} ({d})" for d, b, _, _ in built) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("moved: " + ("; ".join(MOVED) or "none (every lounge stays on its 647 site)"))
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
