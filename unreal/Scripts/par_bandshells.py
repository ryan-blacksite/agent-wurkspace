"""par_bandshells: Park bandshells for live music (job 414 of the office swarm).

SWARM.md job row 414, word for word:
"| 414 | `par_bandshells` | Park bandshells for live music: curved shell stages, lawn seating
with blankets and low chairs, two bars, festoon lights | `pbsx_` | `City/Paradise/Bandshells`
|  | open |"

Governing text (SWARM.md, "Island evenings (406-415, Dec 13): add-only"), word for word:
"Still Ryan's utopia rule, in new places only. Additions only, your own prefix and folder,
`city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, and where that
finds nothing usable, skip the spot and log it. Invented names, no people, no real brands,
no browns on furniture. Never build on Ryan's tower or inside another job's footprint;
skip and log instead. 406, 407, 408, 411 and 415 stay off the River Walk keep-out
(`rw_keepout.py`), shipping lanes, the port piers and the marina berths, and never cut a
beach built by 318-323 or a pier from 392. 409, 410 and 414 read blocks from
`outskirts_plan.py` and stay off asphalt; 410 and 414 go in parks, clear of the trails
(370), the dome (380) and the canopy walks (381). 412 stays on open ground, 30 m or more
from any building. 413 keeps clear of the lookouts (373), the cliff bars (383) and the hot
springs (395). Every RULES.md pass holds (bug pass, cleanup pass, photoreal bar,
cross-check by another AI family)."

What it builds (label prefix pbsx_, folder City/Paradise/Bandshells; existing materials
and engine shapes only, no new assets, nothing hidden, nothing removed except its own
prefix):
- Up to three park bandshells, at most two per ring, on the first empty block centre found
  at run time in the park-friendly districts tried in this order (ring 2: gardens,
  wellness, techpark, oldtown, sports, hillside; ring 3: campus, lakeside, resort,
  estates, music, market, cinema, fashion; ring 1: north, southwest, northwest, west,
  south), read from `outskirts_plan.py` so nothing ever lands on asphalt. A site is a
  56 x 42 m pad (plus a 3 m grass apron) centred in its 90 m block, at least 14 m inside
  the block line at the apron, with traced dry land everywhere under it (spread at most
  250 cm), clear of every existing building with `city_clear.Clearance`, clear of the
  River Walk keep-out, and clear of the footprint of the trails (ptrx_, job 370), the
  dome (pbdx_, job 380) and the canopy walks (pcwx_, job 381) - those three prefixes are
  collected from the Clearance scan and, for their flat pieces too, from a direct
  instance scan, and any block whose apron overlaps one is skipped and logged. A
  district with no fitting block is logged and the next is tried; a bandshell that
  cannot be built is skipped whole, never half.
- Each bandshell: a grass apron and kerbed turf pad with a gated south entrance and a
  lit shell-name sign; a raised stage deck (plank seams, LED nosing strip, lit name
  panel on the front fascia, front-corner steps, footlights, monitor wedges, cable
  runs); a curved shell behind the stage built as 25 butted arc segments in three
  stepped courses with a pale acoustic lining inside, a deep canopy course on steel
  ribs with a brass edge strip and a dark coping, side cheek walls with corner
  posts and globes, and a row of warm canopy lights under the canopy edge; stage gear
  (drum riser with bass drum and cymbals, keyboard and bench, three mic stands, two
  music stands, amp stacks, instrument cases, stools); speaker stacks flanking the
  stage front, angled in over the lawn; lawn seating facing the stage - four rows
  alternating low folding chairs and picnic blankets with cushions and coolers - either
  side of a central paved aisle with benches; two bars per bandshell, one on each side
  of the lawn facing in (stone hut, serving counter with stools and brass foot rail,
  back bar with lit bottles, taps, menu board, awning on posts, lit invented-name
  fascia); corner planting beds with shrubs, flower dots, leafy trees and palms;
  bollard path lights, lanterns and festoon strings over the lawn (two spans across,
  two from the shell corners to the front poles, one from each shell corner to its
  bar roof, one across the entrance). Point lights cast no shadows and are capped; the
  rest of the night glow is emissive. No people, no real brands, no browns.

Photoreal pass (job 510, pass_par_bandshells; same prefix and folder). Every bandshell stays on
the block and at the spot the base script picked; nothing outside a pbsx_ actor is touched. What the
pass fixed and added:
- the deck has one walking surface: the gear no longer floats on raised plank seams (the seams are
  grooves under the top now), so the drum riser, keyboard, mics and monitors stand on the deck;
- the drum kit and the keyboard were oversized and their back corners ran through the shell wall:
  they are real sizes now (a 150 cm stage piano, a 70 cm kick, 50/42 cm cymbals, a 36 cm snare) and
  sit inside the arc; the cymbal discs no longer cut through each other;
- the bar's long pieces (counter, serving wall, back wall) butted the end walls instead of running
  through them; the top shelf's bottles no longer poke into the roof; the fascia, sign and awning
  no longer intersect each other or share a top face; stools, rail and menu board re-checked;
- the shell is 25 butted segments (was 15) so the curve reads round up close, the acoustic lining
  sits 1 cm off the wall (no coplanar faces), and the canopy bulb clears the light bar;
- festoon wires follow their bulbs (the pitch sign was inverted);
- real meshes instead of engine ellipsoids: tree crowns are SM_ParkX_LeafA/B leaf-card clusters and
  benches are SM_ParkX_SlatSeat/SlatBack on M_ParkX_BenchSlat/M_ParkX_BlackMetal (the out_park
  recipe); extra glass and lit detail on the back bar; no brown on the furniture (the terracotta
  umbrella is out of the accent rotation).

Run in the live editor (PC session only):
    py "Scripts/par_bandshells.py"
Log: par_bandshells.txt next to this script. Safe to re-run: it destroys every pbsx_
actor first (after every reused asset path has been loaded, so a missing asset stops the
run before anything is destroyed) and then rebuilds the same bandshells on the same
blocks.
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
except Exception:  # noqa: E402
    RWK = None

P = "pbsx_"
FOLDER = "City/Paradise/Bandshells"

PD = "/Game/Bay/ParkDetail/"
BAY = "/Game/Bay/"
PLZ = "/Game/City/Plazas/"
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
# Existing materials only, first choice first, same order as the other paradise jobs.
# Every path was checked under unreal/Content/ on this branch.
MATS = {
    "grass": [PD + "MI_ParkX_Grass"],
    "turf": [RB + "M_RBT_Lawn", PD + "MI_ParkX_Grass"],
    "pave": [PD + "MI_ParkX_Pave"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "mulch": [PD + "MI_ParkX_Mulch"],
    "soil": [LX + "M_Lifex_Soil"],
    "stone": [PLZ + "M_PLZ_Stone"],
    "stonewhite": [BAY + "MI_Bay_StoneWhite", PLZ + "M_PLZ_White"],
    "white": [PLZ + "M_PLZ_White", RB + "M_RBT_Render"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "darkmetal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass"],
    "bottle": [SF + "M_SF_Bottle", SF + "M_SF_Glass"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "glow_warm": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_LampGlow"],
    "fabric_cream": [LX + "M_Lifex_UmbCream"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy"],
    "fabric_sage": [LX + "M_Lifex_UmbSage"],
    "fabric_teal": [LX + "M_Lifex_AwningTeal"],
    "bench_slat": [PD + "M_ParkX_BenchSlat", PLZ + "M_PLZ_White"],
    "bench_metal": [PD + "M_ParkX_BlackMetal", LX + "M_Lifex_Black"],
    "planter": [LX + "M_Lifex_PlanterStone", PLZ + "M_PLZ_Stone"],
    "trunk": [PLZ + "M_PLZ_Trunk"],
    "leaf": [PD + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": [PD + "MI_ParkX_Leaf_lime"],
    "bloom": [PD + "M_ParkX_Bloom"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
}
MESHES = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",
    "leaf_a": "/Game/Bay/ParkDetail/SM_ParkX_LeafA",
    "leaf_b": "/Game/Bay/ParkDetail/SM_ParkX_LeafB",
    "bench_seat": "/Game/Bay/ParkDetail/SM_ParkX_SlatSeat",
    "bench_back": "/Game/Bay/ParkDetail/SM_ParkX_SlatBack",
    "bench_bar": "/Game/Bay/ParkDetail/SM_ParkX_Bar",
}
MESH_BOUNDS = {}          # mesh key -> (bounds size, bounds centre) at scale 1, for the leaf clusters
LEAF_MESH = {"leaf": "leaf_a", "leaf2": "leaf_b"}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

SHELL_NAMES = ["LYRE LAWN SHELL", "MOON SHELL LAWN", "THE ACOUSTIC SHELL"]
BAR_NAMES = [("SHELLBACK BAR", "LYRE LAWN BAR"),
             ("MOON BAR", "SHELL LAWN BAR"),
             ("ACOUSTIC BAR", "THE BAND BAR")]
ACCENTS = ["fabric_teal", "fabric_sage", "fabric_navy", "fabric_cream"]
RING2_ORDER = ["gardens", "wellness", "techpark", "oldtown", "sports", "hillside"]
RING3_ORDER = ["campus", "lakeside", "resort", "estates", "music", "market",
               "cinema", "fashion"]
RING1_ORDER = ["north", "southwest", "northwest", "west", "south"]
# Jobs whose footprints this one must keep clear of (SWARM.md above): the trails (370),
# the dome (380) and the canopy walks (381).
FORBIDDEN_PREFIXES = ("ptrx_", "pbdx_", "pcwx_")

SITE_W, SITE_D = 5600.0, 4200.0    # one bandshell pad, 56 x 42 m (apron past it)
FLAT_TOL = 250.0                   # max traced ground spread under a site (cm)
WATER_TOL = 5.0
MAX_SHELLS = 3
MAX_PER_RING = 2
MAX_LIGHTS = 24
CLAIM_H = 1300.0                  # clearance box height over the traced ground (the tallest palm reaches ~1210)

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


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials and meshes only. A key with nothing loadable stops the run before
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
    for key, path in MESHES.items():
        if not eal.does_asset_exist(path) or unreal.load_asset(path) is None:
            raise RuntimeError(f"required mesh missing: {key} {path}")
    for key in LEAF_MESH.values():
        sm = unreal.load_asset(MESHES[key])
        try:
            bb = sm.get_bounding_box()
            MESH_BOUNDS[key] = ((bb.max.x - bb.min.x, bb.max.y - bb.min.y, bb.max.z - bb.min.z),
                                ((bb.max.x + bb.min.x) / 2.0, (bb.max.y + bb.min.y) / 2.0,
                                 (bb.max.z + bb.min.z) / 2.0))
        except Exception as e:  # noqa: BLE001
            log(f"mesh {key}: bounds not read ({e}); the ellipsoid foliage fallback is used")
    if not eal.does_asset_exist(TEXT_MAT):
        raise RuntimeError(f"required text material missing: {TEXT_MAT}")
    log(f"materials: {len(M)} existing materials and {len(MESHES)} existing meshes loaded, none created")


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


NO_SHADOW = ("glow", "bulb", "glass", "wire", "bloom", "flower", "foam")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A bandshell builds into its own Batch, merged
    only when the whole bandshell succeeds.

    NOTE: box/cyl/ell all take centre positions and full sizes (engine-centred 100 cm
    shapes), while Frame.box/cyl take bottom/top heights above the frame. They must not
    be mixed up: passing z0/z1 to Batch.box silently drops the piece (negative size
    guard), and passing a centre height to Frame.box sinks or floats it by half its
    height."""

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

    def mesh(self, label, key, x, y, z, yaw, scale, sy=None, sz=None, mk=None):
        sy = scale if sy is None else sy
        sz = scale if sz is None else sz
        self._put(label, MESHES[key], mk,
                  xform(x, y, z, yaw, 0.0, 0.0, scale, sy, sz))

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
        # sort on strings only: a (label, mesh, None) key next to the same label and mesh with a
        # material key must not raise in Python 3's tuple comparison
        for (label, mesh, mk), ts in sorted(self.q.items(),
                                           key=lambda kv: (kv[0][0], kv[0][1], kv[0][2] or "")):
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
    Parts take z0..z1 (heights above the frame) unless *c (a centre height)."""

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

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def mesh(self, label, key, lx, ly, z, yaw, scale, sy=None, sz=None, mk=None):
        x, y = self.world(lx, ly)
        self.b.mesh(label, key, x, y, self.oz + z, self.yaw + yaw, scale, sy=sy, sz=sz, mk=mk)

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


def forbidden_boxes(clear):
    """Plan boxes (x0, x1, y0, y1, label) of the trails/dome/canopy pieces to stay clear of.

    city_clear already dropped every flat piece under SURFACE_H (trail slabs, path
    stones), so on top of its obstacle boxes this scans those three prefixes directly,
    instance by instance, whatever their height. If that scan fails for any reason the
    city_clear boxes still protect the tall pieces, and the failure is logged."""
    out = []
    for box, who in clear.boxes:
        if box is None or not who.startswith(FORBIDDEN_PREFIXES):
            continue
        out.append((box[0], box[1], box[2], box[3], who))
    try:
        n0 = len(out)
        for a in eas.get_all_level_actors():
            label = a.get_actor_label()
            if not label.startswith(FORBIDDEN_PREFIXES):
                continue
            for c in a.get_components_by_class(unreal.StaticMeshComponent):
                if not c.is_visible():
                    continue
                sm = c.static_mesh
                if sm is None:
                    continue
                if isinstance(c, unreal.InstancedStaticMeshComponent):
                    bb = sm.get_bounding_box()
                    lo, hi = bb.min, bb.max
                    corners = [unreal.Vector(px, py, pz) for px in (lo.x, hi.x)
                               for py in (lo.y, hi.y) for pz in (lo.z, hi.z)]
                    for i in range(c.get_instance_count()):
                        t = c.get_instance_transform(i, True)
                        pts = [t.transform_location(q) for q in corners]
                        out.append((min(q.x for q in pts), max(q.x for q in pts),
                                    min(q.y for q in pts), max(q.y for q in pts), label))
                else:
                    o, e = unreal.SystemLibrary.get_component_bounds(c)[:2]
                    out.append((o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y, label))
        log(f"keep-clear pieces (trails/dome/canopy): {len(out)} plan boxes "
            f"({len(out) - n0} from the direct scan, {n0} already in city_clear)")
    except Exception as e:  # noqa: BLE001
        log(f"note: direct keep-clear scan failed ({e}); using {len(out)} boxes from city_clear only")
    return out


def hits_forbidden(boxes, x0, x1, y0, y1, margin=200.0):
    """The first keep-clear piece overlapping this plan rectangle (grown by margin), or None."""
    for (bx0, bx1, by0, by1, who) in boxes:
        if bx0 < x1 + margin and x0 - margin < bx1 and by0 < y1 + margin and y0 - margin < by1:
            return who
    return None


# ------------------------------------------------------------------ small parts
def bollard(f, lx, ly, z0):
    """A slim black path bollard with a brass band and a warm glowing head under a cap."""
    f.box("boll_base", "black", lx, ly, z0 - 1.0, z0 + 2.0, 18.0, 18.0)
    f.cyl("boll_pole", "black", lx, ly, z0, z0 + 66.0, 5.5)
    f.cyl("boll_band", "brass", lx, ly, z0 + 62.0, z0 + 68.0, 6.5)
    f.cyl("boll_glass", "bulb_warm", lx, ly, z0 + 67.5, z0 + 84.0, 5.0)
    f.cyl("boll_cap", "black", lx, ly, z0 + 83.5, z0 + 90.0, 7.0)
    bump("bollard lights")


def lantern(f, lx, ly, z0):
    """A garden lantern: black post, warm glass globe, cap."""
    f.cyl("lant_base", "black", lx, ly, z0, z0 + 6.0, 14.0)
    f.cyl("lant_post", "black", lx, ly, z0 + 6.0, z0 + 170.0, 3.0)
    f.ell("lant_globe", "bulb_warm", lx, ly, z0 + 182.0, 11.0, 11.0, 12.0)
    f.cyl("lant_cap", "black", lx, ly, z0 + 192.0, z0 + 205.0, 15.0)
    bump("lanterns")


def palm_at(f, rng, lx, ly, z0, scale=None):
    """A palm in a low round stone planter ring, with a shrub at its foot."""
    s = scale or rng.uniform(0.95, 1.3)
    f.cyl("palm_ring", "planter", lx, ly, z0, z0 + 16.0, 78.0)
    f.cyl("palm_soil", "soil", lx, ly, z0 + 16.0, z0 + 20.0, 66.0)
    f.mesh("palm", "palm", lx, ly, z0 + 18.0, rng.uniform(0.0, 360.0), s)
    f.mesh("shrub", "shrub", lx + 105.0, ly + 40.0, z0, rng.uniform(0.0, 360.0),
           rng.uniform(0.55, 0.75))
    bump("palms")


def shrub_at(f, rng, lx, ly, z0, scale=0.8):
    f.mesh("shrub", "shrub", lx, ly, z0, rng.uniform(0.0, 360.0), scale * rng.uniform(0.9, 1.15))
    bump("shrubs")


def flower_dot(f, rng, lx, ly, z0):
    mk = rng.choice(("bloom", "flower_white", "flower_red", "flower_gold"))
    f.ell("flower", mk, lx, ly, z0 + 7.0, 9.0, 9.0, 7.0)
    bump("flower dots")


def leaf_mass(b, label, mk, x, y, z, rx, ry, rz, yaw=0.0):
    """A foliage mass in world coords: the real ParkX leaf-card cluster (SM_ParkX_LeafA/B) scaled to
    the ellipsoid it replaces, when its mesh bounds read; otherwise the ellipsoid itself. Same
    centre and size either way."""
    key = LEAF_MESH.get(mk)
    if key is not None and key in MESH_BOUNDS:
        size, centre = MESH_BOUNDS[key]
        if min(size) > 1.0:
            sx, sy, sz = 2.0 * rx / size[0], 2.0 * ry / size[1], 2.0 * rz / size[2]
            r = math.radians(yaw)
            ox, oy = centre[0] * sx, centre[1] * sy
            b.mesh(label, key, x - (math.cos(r) * ox - math.sin(r) * oy),
                   y - (math.sin(r) * ox + math.cos(r) * oy), z - centre[2] * sz,
                   yaw, sx, sy=sy, sz=sz, mk=mk)
            return
    b.ell(label, mk, x, y, z, rx, ry, rz, yaw=yaw)


def leaf_tree(f, rng, lx, ly, z0, scale=None):
    """A small leafy tree in a round stone grate: trunk, limbs and a crown of leaf clusters."""
    s = scale or rng.uniform(0.9, 1.2)
    f.cyl("tree_grate", "darkmetal", lx, ly, z0, z0 + 8.0, 78.0)
    f.cyl("tree_soil", "soil", lx, ly, z0 + 8.0, z0 + 12.0, 66.0)
    f.cyl("tree_trunk", "trunk", lx, ly, z0 + 12.0, z0 + 190.0 * s, 11.0 * s)
    for a in (30.0, 150.0, 270.0):
        # limb centre 55 cm out along direction a, in frame-local terms (turn-safe)
        cx, cy = rel(0.0, 0.0, a, 55.0 * s, 0.0)
        wx, wy = f.world(lx + cx, ly + cy)
        f.b.box("tree_limb", "trunk", wx, wy, f.oz + z0 + 150.0 * s, 7.0 * s, 7.0 * s,
                90.0 * s, yaw=f.yaw + a, pitch=-28.0)
    for k in range(6):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(30.0, 95.0) * s
        cx, cy = rel(0.0, 0.0, a, rr, rng.uniform(-30.0, 30.0))
        wx, wy = f.world(lx + cx, ly + cy)
        leaf_mass(f.b, "tree_crown", "leaf" if k % 2 == 0 else "leaf2", wx, wy,
                  f.oz + z0 + rng.uniform(210.0, 300.0) * s,
                  rng.uniform(55.0, 85.0) * s, rng.uniform(50.0, 75.0) * s,
                  rng.uniform(45.0, 65.0) * s, yaw=rng.uniform(0.0, 180.0))
    bump("trees")


def planter_bed(f, rng, lx, ly, z0, sx, sy):
    """A low stone planter with soil, shrubs and flower dots (no two surfaces coplanar).
    Shrubs run along the longer side."""
    f.box("plant_wall", "planter", lx, ly, z0, z0 + 42.0, sx, sy)
    f.box("plant_soil", "soil", lx, ly, z0 + 42.0, z0 + 48.0, sx - 24.0, sy - 24.0)
    if sx >= sy:
        n = max(1, int(sx / 220.0))
        for i in range(n):
            px = lx - sx / 2.0 + (i + 0.5) * (sx / n)
            shrub_at(f, rng, px, ly, z0 + 48.0, scale=rng.uniform(0.7, 0.95))
            if (i + int(abs(ly))) % 2 == 0:
                flower_dot(f, rng, px + 70.0, ly + 20.0, z0 + 48.0)
    else:
        n = max(1, int(sy / 220.0))
        for i in range(n):
            py = ly - sy / 2.0 + (i + 0.5) * (sy / n)
            shrub_at(f, rng, lx, py, z0 + 48.0, scale=rng.uniform(0.7, 0.95))
            if (i + int(abs(lx))) % 2 == 0:
                flower_dot(f, rng, lx + 20.0, py + 70.0, z0 + 48.0)
    bump("planter beds")


def bench(f, lx, ly, z0, yaw=0.0):
    """A park bench on real meshes (the out_park recipe): five composite seat slats, two back
    slats and chamfered black bar frames. Backrest on the -ly side, so it faces local +ly of
    its own frame; 220 cm long (the 180 cm slats stretched to match the bench it replaces)."""
    bf = f.sub(lx, ly, yaw, z0)
    for k in range(5):
        bf.mesh("bench_seat", "bench_seat", 0.0, -20.0 + k * 10.5, 46.0, 90.0, 1.0,
                sy=1.2222, mk="bench_slat")
    for k in range(2):
        bf.mesh("bench_back", "bench_back", 0.0, -26.0, 64.0 + k * 11.0, 90.0, 1.0,
                sy=1.2222, mk="bench_slat")
    for sg in (-1.0, 1.0):
        bf.mesh("bench_leg", "bench_bar", sg * 98.0, 22.0, 22.0, 0.0, 0.06,
                sy=0.05, sz=0.44, mk="bench_metal")
        bf.mesh("bench_leg", "bench_bar", sg * 98.0, -26.0, 39.0, 0.0, 0.06,
                sy=0.05, sz=0.78, mk="bench_metal")
        bf.mesh("bench_rail", "bench_bar", sg * 98.0, -2.0, 42.0, 0.0, 0.04,
                sy=0.52, sz=0.04, mk="bench_metal")
    bf.mesh("bench_backrail", "bench_bar", 0.0, -30.0, 76.0, 0.0, 2.0,
            sy=0.035, sz=0.04, mk="bench_metal")
    bump("benches")


def stool(f, lx, ly, z0, mk):
    """A bar/stage stool: round fabric seat, steel post, disc foot."""
    f.cyl("stool_seat", mk, lx, ly, z0 + 62.0, z0 + 70.0, 24.0)
    f.cyl("stool_post", "steel", lx, ly, z0 + 4.0, z0 + 62.0, 3.5)
    f.cyl("stool_foot", "steel", lx, ly, z0, z0 + 4.0, 16.0)
    bump("stools")


def low_chair(f, lx, ly, z0, yaw, mk):
    """A low folding lawn chair facing local +x of its own frame (seat sling, upright
    slatted back on the -x side, side rails and armrests). Stepped, never pitched, so
    the back can never come out leaning the wrong way."""
    cf = f.sub(lx, ly, yaw, z0)
    for sy in (-27.0, 27.0):
        cf.box("lchair_rail", "steel", 0.0, sy, 26.0, 32.0, 92.0, 5.0)
        cf.box("lchair_arm", "steel", 8.0, sy * 1.12, 52.0, 57.0, 78.0, 5.0)
        cf.box("lchair_armpost", "steel", 42.0, sy * 1.12, 30.0, 52.0, 5.0, 5.0)
        cf.box("lchair_backpost", "steel", -40.0, sy, 30.0, 88.0, 5.0, 5.0)
    for sx in (-38.0, 38.0):
        for sy in (-27.0, 27.0):
            cf.box("lchair_leg", "darkmetal", sx, sy, -1.0, 28.0, 5.0, 5.0)
    cf.box("lchair_seat", mk, 6.0, 0.0, 30.0, 36.0, 72.0, 54.0)
    for z0b, z1b in ((52.0, 62.0), (66.0, 76.0), (80.0, 90.0)):
        cf.box("lchair_back", mk, -40.0, 0.0, z0b, z1b, 6.0, 54.0)
    bump("low chairs")


def blanket(f, lx, ly, z0, yaw, mk):
    """A picnic blanket on the turf: two-tone cloth layers (each top clear of the last),
    two cushions, a white cooler and a small book."""
    bf = f.sub(lx, ly, yaw, z0)
    bf.box("blanket", mk, 0.0, 0.0, 0.4, 2.0, 240.0, 170.0)
    bf.box("blanket_top", "fabric_cream", 0.0, 0.0, 2.0, 2.7, 200.0, 132.0)
    bf.ell("blanket_cush", "fabric_navy", -62.0, -34.0, 13.7, 42.0, 40.0, 11.0)
    bf.ell("blanket_cush_b", "fabric_sage", 58.0, 36.0, 12.7, 38.0, 36.0, 10.0)
    bf.box("cooler", "white", 78.0, -52.0, 2.7, 32.7, 48.0, 34.0)
    bf.box("cooler_lid", "steel", 78.0, -52.0, 32.7, 37.7, 52.0, 38.0)
    bf.box("book", "fabric_navy", -30.0, 44.0, 2.7, 6.2, 30.0, 22.0, yaw=18.0)
    bump("blankets")


def festoon(b, x0, y0, z0, x1, y1, z1, sag=70.0, step=260.0):
    """A sagging wire with warm bulbs between two points (above head height)."""
    ln = math.hypot(x1 - x0, y1 - y0)
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t,
                    z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        hl = math.hypot(dx, dy)
        if hl < 0.5:
            continue
        b.box("fest_wire", "black", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, dz), 1.0, 1.0, math.degrees(math.atan2(dy, dx)),
              math.degrees(math.atan2(dz, hl)))
    for i, p in enumerate(pts[1:-1]):
        b.cyl("fest_holder", "black", p[0], p[1], p[2] - 0.25, 3.5, 1.2)
        b.ell("fest_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 7.0,
              3.6, 3.6, 5.0)
    bump("festoon spans")


# ------------------------------------------------------------------ bars
def bar_unit(f, lx, ly, yaw, rng, name, accent):
    """One lawn bar facing local +x of its own frame (customers stand on the +x side):
    stone hut, counter with stools and a brass foot rail, back bar with a glass-backed
    shelf wall of lit bottles, taps and glasses, a menu board, a flat awning on posts, a
    lit name fascia, and planters at both ends. bf is a frame whose origin is the bar
    centre on the turf."""
    bf = f.sub(lx, ly, yaw, 0.0)
    # hut walls: ends, back, low serving wall. The long pieces are 640 (y +-320) and butt
    # the end walls' inner faces at +-320 instead of running through them.
    for sgn in (-1.0, 1.0):
        bf.box("bar_end", "stone", 0.0, sgn * 332.0, 0.0, 255.0, 460.0, 24.0)
    bf.box("bar_back", "stone", -218.0, 0.0, 0.0, 255.0, 24.0, 640.0)
    bf.box("bar_serve", "stone", 190.0, 0.0, 0.0, 100.0, 40.0, 640.0)
    bf.box("bar_counter", "stonewhite", 205.0, 0.0, 100.0, 110.0, 110.0, 640.0)
    bf.box("bar_led", "bulb_warm", 212.0, 0.0, 88.0, 94.0, 6.0, 620.0)
    # brass foot rail on four arms from the serving wall
    bf.boxc("bar_rail", "brass", 285.0, 0.0, 45.0, 5.0, 620.0, 5.0)
    for ry in (-240.0, -80.0, 80.0, 240.0):
        bf.box("bar_railarm", "brass", 245.0, ry, 42.0, 48.0, 80.0, 6.0)
    # roof slab, the fascia hanging under its front edge, the lit name panel on the fascia,
    # and the awning butted to both above the sign (no crossing or shared faces)
    bf.box("bar_roof", "concrete", -10.0, 0.0, 255.0, 282.0, 560.0, 700.0)
    bf.box("bar_fascia", "black", 262.0, 0.0, 226.0, 255.0, 16.0, 700.0)
    bf.box("bar_sign", "black", 274.0, 0.0, 196.0, 246.0, 8.0, 520.0)
    bf.text("bar_name", name, 279.0, 0.0, 221.0, 30.0, (255, 236, 205))
    bf.box("bar_awning", accent, 350.0, 0.0, 246.0, 254.0, 160.0, 680.0)
    for sgn in (-1.0, 1.0):
        bf.cyl("bar_awning_post", "steel", 410.0, sgn * 280.0, 0.0, 246.0, 3.5)
        bf.cyl("bar_awning_foot", "steel", 410.0, sgn * 280.0, 0.0, 4.0, 15.0)
    # stools along the counter under the awning
    for sy in (-240.0, -80.0, 80.0, 240.0):
        stool(bf, 330.0, sy, 0.0, accent)
    # back bar: work cabinet, glass back panel, three shelves with bottles, a glow strip
    # under the roof, taps and glasses
    bf.box("bar_cabinet", "darkmetal", -180.0, 0.0, 0.0, 85.0, 70.0, 600.0)
    bf.box("bar_worktop", "stonewhite", -180.0, 0.0, 85.0, 95.0, 90.0, 620.0)
    bf.box("bar_glassback", "glass", -203.0, 0.0, 96.0, 240.0, 2.0, 600.0)
    for zi in (105.0, 160.0, 215.0):
        bf.box("bar_shelf", "darkmetal", -185.0, 0.0, zi, zi + 6.0, 30.0, 560.0)
        for i in range(7):
            by = -240.0 + i * 80.0 + (12.0 if int(zi) % 2 else 0.0)
            mk = "bottle" if (i + int(zi)) % 3 else "glass"
            bf.cyl("bar_bottle", mk, -185.0, by, zi + 6.0, zi + 31.0, 4.6)
    bf.box("bar_backled", "bulb_warm", -190.0, 0.0, 248.0, 253.0, 26.0, 600.0)
    for ty in (-120.0, 0.0, 120.0):
        bf.cyl("bar_tap", "brass", 175.0, ty, 110.0, 132.0, 3.0)
        bf.box("bar_taphandle", "black", 175.0, ty, 132.0, 144.0, 6.0, 6.0)
    for gy in (-200.0, -60.0, 60.0, 200.0):
        bf.cyl("bar_glass", "glass", 215.0, gy, 110.0, 122.0, 3.4)
    # menu board beside the serving hatch, on the front side at the bar's south end
    mf = bf.sub(330.0, -400.0, 0.0)
    for sgn in (-1.0, 1.0):
        mf.box("bar_menupost", "black", 0.0, sgn * 62.0, 0.0, 170.0, 8.0, 8.0)
    mf.box("bar_menu", "glow_warm", 0.0, 0.0, 60.0, 170.0, 6.0, 150.0)
    mf.text("bar_menu_text", "DRINKS & SNACKS", 5.0, 0.0, 115.0, 13.0, (60, 38, 20))
    # planters closing both ends of the bar
    planter_bed(bf, rng, 0.0, -430.0, 0.0, 420.0, 110.0)
    planter_bed(bf, rng, 0.0, 430.0, 0.0, 420.0, 110.0)
    bf.light("bar_light", 350.0, 0.0, 235.0, 55.0, 950.0)
    bump("bars")


# ------------------------------------------------------------------ stage gear
def mic_stand(df, lx, ly):
    """A straight mic stand on the deck: three feet, slim pole, black mic head."""
    df.cyl("mic_pole", "steel", lx, ly, 0.0, 165.0, 1.8)
    for a in (20.0, 140.0, 260.0):
        cx, cy = rel(lx, ly, a, 26.0, 0.0)
        df.box("mic_foot", "black", cx, cy, 0.0, 3.0, 52.0, 6.0, yaw=a)
    df.ell("mic_head", "black", lx, ly, 172.0, 6.0, 6.0, 9.0)
    bump("mic stands")


def music_stand(df, lx, ly, yaw):
    """A music stand: pole, tripod feet and a stepped desk panel facing local +x."""
    mf = df.sub(lx, ly, yaw, 0.0)
    mf.cyl("mus_pole", "black", 0.0, 0.0, 0.0, 108.0, 1.8)
    for a in (0.0, 120.0, 240.0):
        cx, cy = rel(0.0, 0.0, a, 24.0, 0.0)
        mf.box("mus_foot", "black", cx, cy, 0.0, 3.0, 48.0, 6.0, yaw=a)
    mf.box("mus_desk", "black", 0.0, 0.0, 108.0, 146.0, 4.0, 48.0)
    # sheet and lip on the musician's side (-lx of this frame): the audience sees the black back
    mf.box("mus_lip", "black", -8.0, 0.0, 106.0, 112.0, 16.0, 48.0)
    mf.box("mus_sheet", "white", -3.0, 0.0, 112.0, 142.0, 2.0, 38.0)
    bump("music stands")


def drum_kit(df, lx, ly):
    """A drum riser at the back of the stage: a 70 cm kick with a white front head facing
    the lawn (-ly), two cymbals on stands and a snare on the corner, all real sizes."""
    df.box("riser", "darkmetal", lx, ly, 0.0, 24.0, 340.0, 250.0)
    df.box("riser_top", "black", lx, ly, 24.0, 27.0, 320.0, 230.0)
    wx, wy = df.world(lx, ly - 20.0)
    hx, hy = df.world(lx, ly - 44.5)
    df.b.cyl("bassdrum", "black", wx, wy, df.oz + 62.0, 45.0, 35.0, df.yaw, 0.0, 90.0)
    df.b.cyl("basshead", "white", hx, hy, df.oz + 62.0, 4.0, 30.0, df.yaw, 0.0, 90.0)
    for sx in (-150.0, 150.0):
        df.cyl("cym_stand", "steel", lx + sx, ly - 110.0, 27.0, 150.0, 2.2)
        df.cyl("cym_disc", "brass", lx + sx, ly - 110.0, 148.0, 151.0, 25.0)
        df.cyl("cym_disc_b", "brass", lx + sx, ly - 110.0, 151.0, 154.0, 21.0)
    df.cyl("snare_stand", "steel", lx + 130.0, ly - 100.0, 27.0, 70.0, 2.2)
    df.cyl("snare", "steel", lx + 130.0, ly - 100.0, 70.0, 88.0, 18.0)
    df.cyl("snare_top", "white", lx + 130.0, ly - 100.0, 88.0, 91.0, 18.0)
    bump("drum kits")


def keyboard(df, lx, ly, accent):
    """A 150 cm stage piano on a two-frame stand, music rest up, bench in front."""
    df.box("keys_top", "black", lx, ly, 92.0, 104.0, 150.0, 95.0)
    df.box("keys_rail", "steel", lx, ly - 50.0, 86.0, 92.0, 150.0, 6.0)
    df.box("keys_rest", "black", lx, ly + 42.0, 104.0, 140.0, 110.0, 6.0)
    for sx in (-60.0, 60.0):
        df.box("keys_leg", "darkmetal", lx + sx, ly, 4.0, 92.0, 8.0, 76.0)
        df.box("keys_foot", "darkmetal", lx + sx, ly, 0.0, 4.0, 10.0, 110.0)
    df.box("keys_bench_top", accent, lx, ly - 150.0, 58.0, 66.0, 120.0, 80.0)
    for sx in (-45.0, 45.0):
        for sy in (-28.0, 28.0):
            df.box("keys_bench_leg", "darkmetal", lx + sx, ly - 150.0 + sy, 0.0, 58.0, 6.0, 6.0)
    bump("keyboards")


def speaker_stack(f, lx, ly, yaw):
    """A three-cabinet speaker stack on the turf, front facing local +x of its frame,
    with a pale grille panel and a small horn box on top."""
    sf = f.sub(lx, ly, yaw, 0.0)
    for k in range(3):
        sf.box("spk_cab", "black", 0.0, 0.0, k * 55.0, k * 55.0 + 55.0, 70.0, 85.0)
        sf.box("spk_grille", "darkmetal", 36.0, 0.0, k * 55.0 + 8.0, k * 55.0 + 47.0, 3.0, 62.0)
        sf.ell("spk_cone", "concrete", 38.0, 0.0, k * 55.0 + 27.0, 2.0, 20.0, 16.0)
    sf.box("spk_horn", "black", 0.0, 0.0, 165.0, 205.0, 55.0, 55.0)
    sf.box("spk_horn_face", "steel", 28.0, 0.0, 172.0, 196.0, 3.0, 36.0)
    bump("speaker stacks")


# ------------------------------------------------------------------ the stage and shell
def build_stage(f, name, accent):
    """The raised deck, curved shell and stage gear. f is the site frame (oz = turf
    top pz); the deck top is 110 cm over the turf. The stage faces -ly (the lawn is
    south, at negative ly); the shell arcs behind it on the +ly side."""
    # deck body and plank-seamed top: one walking surface at 110, the seams dark grooves
    # set into it (gear stands on the surface, never on raised strips)
    f.box("deck_body", "concrete", 0.0, 1100.0, 0.0, 92.0, 2300.0, 1700.0)
    f.box("deck_top", "black", 0.0, 1100.0, 92.0, 110.0, 2300.0, 1700.0)
    for i in range(8):
        sy = 250.0 + 106.0 + i * 212.0
        f.box("deck_seam", "darkmetal", 0.0, sy, 109.2, 109.6, 2290.0, 6.0)
    # LED strip under the front nosing and the lit name panel on the front fascia
    f.box("deck_led", "bulb_warm", 0.0, 244.0, 92.0, 98.0, 2200.0, 12.0)
    f.box("deck_sign", "black", 0.0, 244.0, 28.0, 92.0, 950.0, 12.0)
    f.text("shell_name", name, 0.0, 236.0, 60.0, 34.0, (255, 236, 205), yaw=270.0)
    # front-corner steps down to the lawn (top step 74, bottom step 37, deck 110)
    for sgn in (-1.0, 1.0):
        f.box("stage_step_a", "stone", sgn * 950.0, 212.5, 0.0, 74.0, 360.0, 75.0)
        f.box("stage_step_b", "stone", sgn * 950.0, 137.5, 0.0, 37.0, 360.0, 75.0)
    df = f.sub(0.0, 0.0, 0.0, 110.0)   # deck-top frame (z 0 = deck top, site ly coords)

    # ---- curved shell: 25 butted segments on a semicircle behind the stage ----
    # Each course is a 40 cm thick masonry wall stepping in 18 cm, so every course
    # bears on the outer strip of the course below it (never a floating ring).
    scy = 820.0                       # shell arc centre (site ly), deck spans 250..1950
    nseg = 25
    courses = [(110.0, 410.0, 1050.0), (410.0, 620.0, 1032.0), (620.0, 800.0, 1014.0)]
    for ci, (z0, z1, radius) in enumerate(courses):
        chord = 2.0 * radius * math.sin(math.radians(180.0 / nseg) / 2.0)
        for k in range(nseg):
            th = math.radians(180.0 - (k + 0.5) * (180.0 / nseg))
            px, py = radius * math.cos(th), scy + radius * math.sin(th)
            yaw = math.degrees(th) - 90.0
            f.box("shell_course", "stonewhite", px, py, z0, z1, chord + 6.0, 40.0, yaw=yaw)
            if ci < 2:   # pale acoustic lining flat against the inside face, joints showing
                lr = radius - 24.0
                lchord = 2.0 * lr * math.sin(math.radians(180.0 / nseg) / 2.0)
                lx2, ly2 = lr * math.cos(th), scy + lr * math.sin(th)
                f.box("shell_lining", "concrete", lx2, ly2, z0 + 15.0, z1 - 10.0,
                      lchord - 24.0, 6.0, yaw=yaw)
        bump("shell segments", nseg)
    # canopy: two deep radial slab layers (740..1100) bearing on the top course
    # (radius 994..1034 under that span). Straight boxes on an arc must overlap at
    # their inner corners or gap at their outer corners, and coplanar overlapping
    # tops flicker - so each layer is sized to butt at its inner radius and the
    # dark lower layer is staggered half a segment, covering the upper layer's
    # outer joints (and reading as the canopy soffit from the lawn). Ribs under
    # the lower layer reach back into the top course; a light bar hangs on them.
    cr = 920.0
    clen = 2.0 * 740.0 * math.sin(math.radians(180.0 / nseg) / 2.0) + 4.0
    for k in range(nseg):
        th = math.radians(180.0 - (k + 0.5) * (180.0 / nseg))
        yaw = math.degrees(th) - 90.0
        px, py = cr * math.cos(th), scy + cr * math.sin(th)
        f.box("shell_canopy", "stonewhite", px, py, 800.0, 880.0, clen, 360.0, yaw=yaw)
        th2 = th + math.radians(180.0 / nseg) / 2.0
        yaw2 = math.degrees(th2) - 90.0
        qx, qy = cr * math.cos(th2), scy + cr * math.sin(th2)
        f.box("shell_canopy_low", "darkmetal", qx, qy, 768.0, 800.0, clen, 360.0, yaw=yaw2)
        rx, ry = 850.0 * math.cos(th), scy + 850.0 * math.sin(th)
        f.box("shell_rib", "darkmetal", rx, ry, 726.0, 768.0, 14.0, 400.0, yaw=yaw)
        ox, oy = 1060.0 * math.cos(th), scy + 1060.0 * math.sin(th)
        ochord = 2.0 * 1020.0 * math.sin(math.radians(180.0 / nseg) / 2.0)
        f.box("shell_coping", "darkmetal", ox, oy, 880.0, 902.0, ochord + 3.0, 80.0, yaw=yaw)
        bx, by = 733.0 * math.cos(th), scy + 733.0 * math.sin(th)
        bchord = 2.0 * 733.0 * math.sin(math.radians(180.0 / nseg) / 2.0)
        f.box("shell_edge", "brass", bx, by, 850.0, 875.0, bchord + 3.0, 14.0, yaw=yaw)
        wx, wy = 720.0 * math.cos(th), scy + 720.0 * math.sin(th)
        wchord = 2.0 * 720.0 * math.sin(math.radians(180.0 / nseg) / 2.0)
        f.box("shell_lightbar", "darkmetal", wx, wy, 703.0, 726.0, wchord * 0.72, 16.0, yaw=yaw)
        f.ell("shell_canopy_light", "bulb_warm", wx, wy, 690.0, 9.0, 9.0, 8.0, yaw=yaw)
    bump("shell canopies", 2 * nseg)
    f.light("canopy_light", 0.0, 1400.0, 700.0, 55.0, 1300.0)
    # side cheek walls running forward from the arc ends in the same two stepped
    # courses as the shell, capped, with a corner post and warm globe at each front end
    for sgn in (-1.0, 1.0):
        f.box("shell_cheek_a", "stonewhite", sgn * 1050.0, 620.0, 110.0, 410.0, 460.0, 36.0, yaw=90.0)
        f.box("shell_cheek_b", "stonewhite", sgn * 1032.0, 620.0, 410.0, 620.0, 460.0, 36.0, yaw=90.0)
        f.box("shell_cheek_cap", "darkmetal", sgn * 1032.0, 620.0, 620.0, 642.0, 470.0, 50.0, yaw=90.0)
        f.cyl("shell_post", "darkmetal", sgn * 1045.0, 385.0, 110.0, 650.0, 13.0)
        f.ell("shell_post_globe", "bulb_warm", sgn * 1045.0, 385.0, 660.0, 11.0, 11.0, 11.0)
    bump("shell cheeks", 2)

    # ---- stage gear on the deck (df z 0 = deck top) ----
    drum_kit(df, -400.0, 1390.0)
    keyboard(df, 650.0, 1400.0, accent)
    for mx in (-500.0, 0.0, 500.0):
        mic_stand(df, mx, 1050.0)
    music_stand(df, -300.0, 1150.0, -90.0)
    music_stand(df, 300.0, 1150.0, -90.0)
    stool(df, -350.0, 1220.0, 0.0, accent)
    stool(df, 350.0, 1250.0, 0.0, "fabric_navy")
    # monitor wedges along the deck front edge, grille strips on top
    for mx in (-600.0, 0.0, 600.0):
        df.box("monitor", "black", mx, 350.0, 0.0, 28.0, 90.0, 70.0)
        df.box("monitor_top", "concrete", mx, 350.0, 28.0, 35.0, 70.0, 50.0)
    bump("monitors", 3)
    # footlights along the front lip
    for i in range(7):
        fx = -900.0 + i * 300.0
        df.box("footlight", "black", fx, 285.0, 0.0, 14.0, 30.0, 24.0)
        df.ell("footlight_glow", "bulb_amber", fx, 285.0, 18.0, 9.0, 9.0, 6.0)
    bump("footlights", 7)
    # cable runs on the deck from the mic stands to the stage-right snake box
    for mx in (-500.0, 0.0, 500.0):
        df.box("deck_cable", "black", mx, 875.0, 0.0, 2.0, 7.0, 350.0)
    df.box("deck_cable_main", "black", 240.0, 700.0, 0.0, 2.0, 1480.0, 7.0)
    df.box("snake_box", "black", 980.0, 700.0, 0.0, 45.0, 60.0, 200.0)
    for cy2 in (640.0, 700.0, 760.0):
        df.cyl("snake_conn", "steel", 980.0, cy2, 45.0, 53.0, 4.0)
    # amp stacks inside the shell at both sides, instrument cases beside them
    # (both frames stay unturned, so their grille/latch faces at local -ly face the lawn)
    for sgn in (-1.0, 1.0):
        af = df.sub(sgn * 820.0, 1250.0, 0.0, 0.0)
        af.box("amp", "black", 0.0, 0.0, 0.0, 62.0, 120.0, 80.0)
        af.box("amp_top", "black", 0.0, 0.0, 62.0, 116.0, 100.0, 66.0)
        af.box("amp_grille", "concrete", 0.0, -41.0, 8.0, 52.0, 96.0, 3.0)
        af.ell("amp_pilot", "bulb_amber", 30.0, -35.0, 108.0, 4.0, 4.0, 4.0)
        cf2 = df.sub(sgn * 900.0, 950.0, 0.0, 0.0)
        for k in range(2):
            cf2.box("case", "black", 0.0, 0.0, k * 38.0, k * 38.0 + 38.0, 140.0, 55.0)
            cf2.box("case_latch", "steel", 0.0, -29.0, k * 38.0 + 10.0, k * 38.0 + 20.0, 60.0, 3.0)
        bump("amp stacks", 1)
        bump("instrument cases", 2)
    df.light("stage_light", 0.0, 350.0, 520.0, 90.0, 1700.0, (190, 215, 255))
    # speaker stacks flanking the stage on the turf (f z 0 = turf), angled in over the lawn
    speaker_stack(f, -1450.0, 180.0, -75.0)
    speaker_stack(f, 1450.0, 180.0, -105.0)


# ------------------------------------------------------------------ one bandshell site
def build_bandshell(b, cx, cy, pz, name, variant, rng):
    """The whole bandshell on its frame (axis-aligned, centre cx, cy, turf top pz).
    The stage is at the north (+ly) end; the lawn audience sits south of it facing +ly."""
    f = Frame(b, cx, cy, pz, 0.0)
    accent = ACCENTS[variant % len(ACCENTS)]
    build_stage(f, name, accent)
    # central paved aisle from the south gate to the stage steps, benches flanking it
    f.box("aisle_path", "pave", 0.0, -980.0, 0.0, 3.0, 500.0, 2160.0)
    bench(f, -430.0, -850.0, 0.0, yaw=0.0)
    bench(f, 430.0, -850.0, 0.0, yaw=0.0)
    # lawn seating: rows of low chairs facing the stage (+ly) alternating with blankets.
    # The chairs are venue hire furniture, so they all wear the site accent; blankets
    # are the audience's own, so those stay assorted.
    chair_xs = (-1900.0, -1450.0, -1000.0, -550.0, 550.0, 1000.0, 1450.0, 1900.0)
    blanket_mks = ("fabric_sage", "fabric_navy", "fabric_teal", "fabric_cream")
    for row, ly in enumerate((-120.0, -620.0, -1120.0, -1620.0)):
        if row % 2 == 0:
            for mx in chair_xs:
                jit_x = mx + rng.uniform(-35.0, 35.0)
                jit_y = ly + rng.uniform(-25.0, 25.0)
                low_chair(f, jit_x, jit_y, 0.0, 90.0 + rng.uniform(-6.0, 6.0), accent)
        else:
            for j, mx in enumerate((-1500.0, -500.0, 500.0, 1500.0)):
                blanket(f, mx + rng.uniform(-30.0, 30.0), ly + rng.uniform(-20.0, 20.0),
                        0.0, rng.uniform(-8.0, 8.0), blanket_mks[(j + row) % len(blanket_mks)])
    # the two bars, one each side of the lawn, fronts facing in over the seats
    bar_w, bar_e = BAR_NAMES[variant % len(BAR_NAMES)]
    bar_unit(f, -2450.0, -350.0, 0.0, rng, bar_w, accent)
    bar_unit(f, 2450.0, -350.0, 180.0, rng, bar_e, "fabric_navy" if accent != "fabric_navy" else "fabric_cream")
    # festoon poles over the lawn and at the entrance, strings span to span
    for (px, py) in ((-1850.0, -1750.0), (1850.0, -1750.0), (-1850.0, -950.0), (1850.0, -950.0),
                     (-1850.0, -150.0), (1850.0, -150.0), (-500.0, -1850.0), (500.0, -1850.0)):
        f.cyl("fest_pole", "black", px, py, 0.0, 340.0, 4.0)
        f.cyl("fest_foot", "black", px, py, 0.0, 5.0, 12.0)

    def span(a, bb, za, zb, sag=70.0):
        ax, ay = f.world(a[0], a[1])
        bx, by = f.world(bb[0], bb[1])
        festoon(f.b, ax, ay, f.oz + za, bx, by, f.oz + zb, sag=sag)

    span((-1850.0, -950.0), (1850.0, -950.0), 334.0, 334.0)
    span((-1850.0, -1750.0), (1850.0, -1750.0), 334.0, 334.0)
    span((-500.0, -1850.0), (500.0, -1850.0), 334.0, 334.0, sag=45.0)
    span((-1045.0, 385.0), (-1850.0, -150.0), 640.0, 334.0, sag=90.0)
    span((1045.0, 385.0), (1850.0, -150.0), 640.0, 334.0, sag=90.0)
    span((-1045.0, 385.0), (-2180.0, 0.0), 640.0, 282.0, sag=80.0)
    span((1045.0, 385.0), (2180.0, 0.0), 640.0, 282.0, sag=80.0)
    # north corner beds with palms, south corner beds with leafy trees
    for sgn in (-1.0, 1.0):
        f.box("bed_mulch_n", "mulch", sgn * 2000.0, 1750.0, 0.0, 4.0, 1200.0, 500.0)
        for sx in (-400.0, 0.0, 400.0):
            shrub_at(f, rng, sgn * 2000.0 + sx, 1650.0, 4.0, scale=rng.uniform(0.7, 1.0))
        palm_at(f, rng, sgn * 2450.0, 1850.0, 4.0, scale=rng.uniform(1.0, 1.25))
        f.box("bed_mulch_s", "mulch", sgn * 2100.0, -1750.0, 0.0, 4.0, 1100.0, 450.0)
        for sx in (-350.0, 0.0, 350.0):
            shrub_at(f, rng, sgn * 2100.0 + sx, -1650.0, 4.0, scale=rng.uniform(0.7, 1.0))
            if abs(sx) > 1.0:
                flower_dot(f, rng, sgn * 2100.0 + sx + 80.0, -1580.0, 4.0)
        leaf_tree(f, rng, sgn * 2450.0, -1850.0, 4.0, scale=rng.uniform(1.05, 1.3))
    lantern(f, -1300.0, 1200.0, 0.0)
    lantern(f, 1300.0, 1200.0, 0.0)
    # bollards along the aisle (on the turf) and on the apron path by the gate
    for (bx, by, bz) in ((-380.0, -1400.0, 0.0), (380.0, -1400.0, 0.0),
                         (-380.0, -2150.0, -3.0), (380.0, -2150.0, -3.0)):
        bollard(f, bx, by, bz)
    # flower dots marching down both edges of the aisle path (path is x -250..250)
    for fy in (-1800.0, -1500.0, -1200.0, -900.0, -600.0, -300.0):
        flower_dot(f, rng, -300.0, fy, 0.0)
        flower_dot(f, rng, 300.0, fy + 120.0, 0.0)
    # entrance: paved path on the apron, a step up through the kerb gap, a lit gate sign
    f.box("path_gate", "pave", 0.0, -2245.0, -3.0, 1.0, 560.0, 290.0)
    f.box("gate_step", "stone", 0.0, -2085.0, -3.0, 9.0, 560.0, 50.0)
    gf = f.sub(0.0, -2070.0, 0.0, 0.0)
    for sgn in (-1.0, 1.0):
        gf.box("gate_post", "stone", sgn * 153.0, 0.0, 0.0, 210.0, 34.0, 34.0)
    gf.box("gate_beam", "black", 0.0, 0.0, 210.0, 232.0, 340.0, 16.0)
    gf.box("gate_sign", "black", 0.0, -6.0, 232.0, 282.0, 340.0, 10.0)
    gf.text("gate_name", name, 0.0, -13.0, 257.0, 22.0, (255, 236, 205), yaw=270.0)
    gf.text("gate_name_b", name, 0.0, 2.0, 257.0, 22.0, (255, 236, 205), yaw=90.0)
    gf.boxc("gate_lamp", "bulb_warm", 0.0, 0.0, 203.0, 30.0, 12.0, 14.0)
    gf.light("gate_light", 0.0, -25.0, 250.0, 35.0, 750.0)
    bump("entrance signs", 1)
    bump("bandshells", 1)


def site_base(b, cx, cy, gz, foot, hw, hd):
    """The site ground: grass apron, pad body, turf skin, kerb ring with a south
    entrance gap. Returns the turf top the bandshell stands on. Built through a
    Frame (bottom/top heights), never Batch.box directly: Batch.box takes a centre
    height and full sizes, so z0/z1 calls there would silently drop every piece."""
    g = Frame(b, cx, cy, 0.0)
    gx, gd = hw + 300.0, hd + 300.0                      # grass apron past the kerb
    g.box("grass_soil", "soil", 0.0, 0.0, foot, gz + 5.0, 2 * gx, 2 * gd)
    g.box("grass_top", "grass", 0.0, 0.0, gz + 5.0, gz + 11.0, 2 * gx, 2 * gd)
    g.box("pad_body", "soil", 0.0, 0.0, foot, gz + 12.0, 2 * hw, 2 * hd)
    # a turf skin over the pad body (its top is pz; distinct from the apron top below it)
    g.box("pad_turf", "turf", 0.0, 0.0, gz + 12.0, gz + 14.0, 2 * hw, 2 * hd)
    pz = gz + 14.0
    # kerbs sit on the pad edge; the south kerb leaves the entrance gap (x -280..+280 local)
    for (lx, ly, sx, sy) in ((0.0, hd - 15.0, 2 * hw, 30.0),
                             (-hw + 15.0, 0.0, 30.0, 2 * hd),
                             (hw - 15.0, 0.0, 30.0, 2 * hd)):
        g.box("kerb", "kerb", lx, ly, foot, pz + 25.0, sx, sy)
    g.box("kerb_s_w", "kerb", (-hw - 280.0) / 2.0, -hd + 15.0, foot, pz + 25.0,
          hw - 280.0, 30.0)
    g.box("kerb_s_e", "kerb", (280.0 + hw) / 2.0, -hd + 15.0, foot, pz + 25.0,
          hw - 280.0, 30.0)
    return pz


def try_block(b, clear, forb, block, district, name, variant, rng):
    """Try the block's centre as a bandshell site. Returns the site centre or None."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    gx, gd = hw + 300.0, hd + 300.0
    if (cx - gx < x0 + 500.0 or cx + gx > x1 - 500.0
            or cy - gd < y0 + 500.0 or cy + gd > y1 - 500.0):
        return None
    for qx, qy in ((cx - gx, cy - gd), (cx + gx, cy - gd), (cx - gx, cy + gd),
                   (cx + gx, cy + gd), (cx, cy)):
        if keepout(qx, qy):
            log(f"skip {block} ({district}): inside the River Walk keep-out")
            return None
    who = hits_forbidden(forb, cx - gx, cx + gx, cy - gd, cy + gd)
    if who is not None:
        log(f"skip {block} ({district}): trails/dome/canopy piece {who} inside the site")
        return None
    pts = [(cx - hw, cy - hd), (cx + hw, cy - hd), (cx - hw, cy + hd), (cx + hw, cy + hd),
           (cx, cy), (cx - hw, cy), (cx + hw, cy), (cx, cy - hd), (cx, cy + hd),
           (cx - gx, cy - gd), (cx + gx, cy - gd), (cx - gx, cy + gd), (cx + gx, cy + gd)]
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
    foot = min(zs) - 100.0
    if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + CLAIM_H,
                           what=f"bandshell {block} ({district})"):
        return None
    local = Batch()
    snap = dict(COUNT)
    try:
        pz = site_base(local, cx, cy, gz, foot, hw, hd)
        build_bandshell(local, cx, cy, pz, name, variant, rng)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"bandshell FAILED on {block} ({district}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + CLAIM_H)
    b.merge(local)
    log(f"built {name} on {block} ({district}) at ({cx:.0f}, {cy:.0f}, turf {pz:.0f})")
    return (cx, cy)


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing asset stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    forb = forbidden_boxes(clear)
    batch = Batch()
    built = []                  # (district, block, cx, cy)

    for order in (RING2_ORDER, RING3_ORDER, RING1_ORDER):
        have = sum(1 for d, _, _, _ in built if d in order)
        for district in order:
            if have >= MAX_PER_RING or len(built) >= MAX_SHELLS:
                break
            try:
                blocks = OP.district_blocks(district)
            except Exception as e:  # noqa: BLE001
                log(f"skip district {district}: {e}")
                SKIPPED.append(f"{district} (no blocks)")
                continue
            placed_here = False
            for block in sorted(blocks, key=OP.seed):
                rng = random.Random(OP.seed("pbsx-" + block))
                name = SHELL_NAMES[len(built) % len(SHELL_NAMES)]
                at = try_block(batch, clear, forb, block, district, name, len(built), rng)
                if at is not None:
                    built.append((district, block, at[0], at[1]))
                    have += 1
                    placed_here = True
                    break
            if not placed_here:
                SKIPPED.append(f"{district} (nothing fitted)")
                log(f"{district}: no block had room for a bandshell")
            else:
                log(f"{district}: bandshell placed ({len(built)}/{MAX_SHELLS})")

    batch.flush()
    log(f"bandshells built: {len(built)}/{MAX_SHELLS} " +
        (", ".join(f"{SHELL_NAMES[i % len(SHELL_NAMES)]} ({d} {blk})"
                   for i, (d, blk, _, _) in enumerate(built)) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    rings = set()
    for d, _, _, _ in built:
        rings.add("ring 2" if d in RING2_ORDER else "ring 3" if d in RING3_ORDER else "ring 1")
    if len(built) < 2:
        log(f"ERROR: only {len(built)} bandshell(s) built; job 414 asks for park bandshells "
            "(every district was tried; see the skip lines above)")
    elif rings != {"ring 2", "ring 3", "ring 1"}:
        log(f"NOTE: bandshells only in {sorted(rings)}; a ring had no fitting block "
            "(every district was tried; see the skip lines above)")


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
