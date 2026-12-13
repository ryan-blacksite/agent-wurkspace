"""par_dance_pavilions: Open-air dance pavilions (job 422 of the office swarm).

SWARM.md job row 422, word for word:
"| 422 | `par_dance_pavilions` | Open-air dance pavilions: a polished floor under a light canopy,
a DJ booth, a bar, lounge seating around the edge | `pdvx_` | `City/Paradise/DancePavilions`
|  | open |"

Governing text (SWARM.md, "Audits and more hangouts (416-423, Dec 13): add-only"),
word for word: "**418-423** follow the hangout rules: additions only, your own prefix and
folder, `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip
and log where that finds nothing usable. Invented names, no people, no real brands, no
browns on furniture, never Ryan's tower, never inside another job's footprint. 418 sits
on sand only and never cuts a beach built by 318-323. 419, 420 and 422 read blocks from
`outskirts_plan.py` and stay off asphalt. 421 keeps clear of the lookouts (373), cliff
bars (383), hot springs (395) and olive terraces (413). 423 goes in the big parks, clear
of the trails (370), the dome (380), the canopy walks (381) and the tea gardens (410).
Every RULES.md pass holds (bug pass, cleanup pass, photoreal bar, cross-check by
another AI family)."

What it builds (label prefix pdvx_, folder City/Paradise/DancePavilions; existing
materials and engine shapes only, no new assets, nothing hidden, nothing removed
except its own prefix):
- Up to three open-air dance pavilions, at most one per district, on the first block
  centre that fits a clear 56 x 42 m site (plus a 3 m grass apron, all at least 5 m
  inside the block line, flat traced dry ground with at most 250 cm of spread, clear
  of every existing building with `city_clear.Clearance`, clear of the River Walk
  keep-out). Ring 2 districts tried first, then ring 3: gardens, wellness, oldtown,
  sports, techpark, hillside, campus, lakeside, market, music, cinema, resort. Only
  block interiors from `outskirts_plan.py` are tried, so nothing ever lands on
  asphalt. A district with no fitting block is logged and the next is tried; a
  pavilion that cannot be built is skipped whole, never half.
- Each pavilion: a grass apron, paved pad and kerb ring with a gated south entrance
  and a lit pavilion-name sign; a polished dance floor (pale stone tiles with lit
  grout seams, dark edge with an LED nosing strip, a step up the south side) under a
  light canopy (black steel posts, beams and slats, pendant bulbs, festoon strings,
  one warm light); a DJ booth on a deck at the north end (counter with a lit front
  panel, two platters and a mixer, back glow wall with a lit invented-name sign,
  speaker stacks angled in at both front corners); a bar hut on the east side (stone
  deck, counter with stools and brass rail, back bar with lit bottles and taps, menu
  board, a roof on posts with brass collars, lit invented-name fascia); lounge seating round the edge
  (sofa clusters with coffee tables, lounge chairs facing the floor, a fire-pit
  seating circle south of the floor under festoon lights); benches, bollard path
  lights, planter beds, corner trees and entrance palms. Repeated parts are instanced
  (one ISM actor per part); point lights cast no shadows and are capped, the rest of
  the night glow is emissive. No people, no real brands.

Run in the live editor (PC session only, after the ring 2 and ring 3 districts it
sits between):
    py "Scripts/par_dance_pavilions.py"
Log: par_dance_pavilions.txt next to this script. Safe to re-run: it destroys every
pdvx_ actor first (after every reused asset path has been loaded, so a missing asset
stops the run before anything is destroyed) and then rebuilds the same pavilions on
the same blocks.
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

P = "pdvx_"
FOLDER = "City/Paradise/DancePavilions"

PD = "/Game/Bay/ParkDetail/"
BAY = "/Game/Bay/"
PLZ = "/Game/City/Plazas/"
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
# Existing materials only, first choice first. All paths verified under
# unreal/Content/ on this branch.
MATS = {
    "grass": [PD + "MI_ParkX_Grass"],
    "turf": [RB + "M_RBT_Lawn", PD + "MI_ParkX_Grass"],
    "pave": [PD + "MI_ParkX_Pave"],
    "field": [LX + "M_Lifex_PaverField", PD + "MI_ParkX_Pave"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "mulch": [PD + "MI_ParkX_Mulch"],
    "soil": [LX + "M_Lifex_Soil"],
    "stone": [PLZ + "M_PLZ_Stone", RB + "M_RB_PathGranite"],
    "stonewhite": [PLZ + "M_PLZ_White", RB + "M_RBT_Render"],
    "white": [PLZ + "M_PLZ_White"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "darkmetal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass"],
    "line": [SG + "M_SGN_ReflWhite", PLZ + "M_PLZ_White"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "glow_warm": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_LampGlow"],
    "glow_white": [SG + "M_SGN_GlowWhite"],
    "litwarm": [RB + "M_RB_LitWarm"],
    "bottle": [SF + "M_SF_Bottle", SF + "M_SF_Glass"],
    "fabric_cream": [LX + "M_Lifex_UmbCream"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy"],
    "fabric_sage": [LX + "M_Lifex_UmbSage"],
    "fabric_teal": [LX + "M_Lifex_AwningTeal"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "trunk": [PLZ + "M_PLZ_Trunk"],
    "leaf": [PD + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": [PD + "MI_ParkX_Leaf_lime"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_a", PLZ + "M_PLZ_Shrub"],
    "bloom": [PD + "M_ParkX_Bloom"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
}
MESHES = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

PAVILION_NAMES = ["THE SPARK FLOOR", "MOONSTEP PAVILION", "THE NEON REEL"]
DJ_NAMES = ["DJ LUMEN", "DJ VELVET HOUR", "DJ PALM STATIC"]
BAR_NAMES = ["THE OFFBEAT BAR", "HI-HAT & TONIC", "THE ENCORE POUR"]
DISTRICT_ORDER = ["gardens", "wellness", "oldtown", "sports", "techpark",
                  "hillside", "campus", "lakeside", "market", "music",
                  "cinema", "resort"]
SITE_W, SITE_D = 5600.0, 4200.0   # one pavilion's pad, 56 x 42 m
FLAT_TOL = 250.0                   # max traced ground spread under a site (cm)
WATER_TOL = 5.0
MAX_PAVILIONS = 3
MAX_LIGHTS = 24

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
    """Existing materials and meshes only. A key with nothing loadable stops the run
    before anything is destroyed (RULES.md checklist item 8)."""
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
    if not eal.does_asset_exist(TEXT_MAT):
        raise RuntimeError(f"required text material missing: {TEXT_MAT}")
    log(f"materials: {len(M)} existing materials and {len(MESHES)} existing meshes loaded, none created")


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an
    InstancedStaticMeshComponent)."""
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


NO_SHADOW = ("glow", "bulb", "glass", "line", "wire", "bloom", "flower", "ball_")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and
    lights. flush() makes one ISM actor per queue. A pavilion builds into its own
    Batch, merged only when the whole pavilion succeeds.

    NOTE: box/cyl/ell take centre positions and full sizes (engine-centred 100 cm
    shapes), while Frame.box/boxc take bottom/top heights above the frame. They must
    not be mixed up: passing z0/z1 to Batch.box silently drops the piece (negative
    size guard).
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

    def mesh(self, label, key, x, y, z, yaw, scale):
        self._put(label, MESHES[key], None,
                  xform(x, y, z, yaw, 0.0, 0.0, scale, scale, scale))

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
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (0 faces
    +x, 90 faces +y, 180 faces -x, 270 faces -y)."""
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
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't
    need)."""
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
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw
    degrees."""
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

    def mesh(self, label, key, lx, ly, z, yaw, scale):
        x, y = self.world(lx, ly)
        self.b.mesh(label, key, x, y, self.oz + z, self.yaw + yaw, scale)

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
def bollard(f, lx, ly, z0):
    """A slim black path bollard with a brass band and a warm glowing head under a
    cap."""
    f.box("boll_base", "black", lx, ly, z0 - 1.0, z0 + 2.0, 18.0, 18.0)
    f.cyl("boll_pole", "black", lx, ly, z0, z0 + 66.0, 5.5)
    f.cyl("boll_band", "brass", lx, ly, z0 + 62.0, z0 + 68.0, 6.5)
    f.cyl("boll_glass", "bulb_warm", lx, ly, z0 + 67.5, z0 + 84.0, 5.0)
    f.cyl("boll_cap", "black", lx, ly, z0 + 83.5, z0 + 90.0, 7.0)
    bump("bollard lights")


def leaf_tree(f, rng, lx, ly, z0, scale=None):
    """A small leafy tree in a round stone grate: trunk, limbs and a crown of leaf
    clusters."""
    s = scale or rng.uniform(0.9, 1.25)
    f.cyl("tree_grate", "darkmetal", lx, ly, z0, z0 + 8.0, 78.0)
    f.cyl("tree_soil", "soil", lx, ly, z0 + 8.0, z0 + 12.0, 66.0)
    f.cyl("tree_trunk", "trunk", lx, ly, z0 + 12.0, z0 + 190.0 * s, 11.0 * s)
    for a in (30.0, 150.0, 270.0):
        bx, by = rel(lx, ly, a, 55.0 * s, 0.0)
        f.b.box("tree_limb", "trunk", f.ox + bx, f.oy + by,
                f.oz + z0 + 150.0 * s, 7.0 * s, 7.0 * s, 90.0 * s, yaw=a, pitch=28.0)
    for k in range(6):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(30.0, 95.0) * s
        cx, cy = rel(lx, ly, a, rr, rng.uniform(-30.0, 30.0))
        mk = "leaf" if k % 2 == 0 else "leaf2"
        f.b.ell("tree_crown", mk, f.ox + cx, f.oy + cy,
                f.oz + z0 + rng.uniform(210.0, 300.0) * s,
                rng.uniform(55.0, 85.0) * s, rng.uniform(50.0, 75.0) * s,
                rng.uniform(45.0, 65.0) * s, yaw=rng.uniform(0.0, 180.0))
    bump("trees")


def palm_at(f, rng, lx, ly, z0, scale=None):
    """A palm in a low round stone planter ring, with a shrub at its foot."""
    s = scale or rng.uniform(0.95, 1.25)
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


def planter_bed(f, rng, lx, ly, z0, sx, sy):
    """A low stone planter with soil, shrubs and flower dots (no two surfaces
    coplanar). Shrubs run along the longer side."""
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
    """A stone bench: pale slats on steel end frames, backrest on the -ly side, so
    it faces local +ly of its own frame."""
    bf = f.sub(lx, ly, yaw, z0)
    for sy in (-24.0, 0.0, 24.0):
        bf.box("bench_seat", "concrete", 0.0, sy, 44.0, 49.0, 220.0, 18.0)
    for z0b, z1b in ((68.0, 76.0), (92.0, 100.0)):
        bf.box("bench_back", "concrete", 0.0, -36.0, z0b, z1b, 220.0, 6.0)
    for sx in (-98.0, 98.0):
        bf.box("bench_leg", "darkmetal", sx, 0.0, -2.0, 44.0, 8.0, 62.0)
        bf.box("bench_backpost", "darkmetal", sx, -36.0, 44.0, 100.0, 6.0, 6.0)
    bump("benches")


def sofa(f, lx, ly, z0, yaw):
    """A low lounge sofa: concrete base, pale cushion, navy and cream pillows (no
    browns)."""
    sf = f.sub(lx, ly, yaw, z0)
    sf.box("sofa_base", "concrete", 0.0, 0.0, 0.0, 45.0, 220.0, 84.0)
    sf.box("sofa_back", "concrete", 0.0, -33.0, 45.0, 105.0, 220.0, 18.0)
    sf.box("sofa_cushion", "fabric_cream", 0.0, 4.0, 45.0, 63.0, 200.0, 72.0)
    sf.box("sofa_pillow", "fabric_navy", -52.0, -12.0, 63.0, 88.0, 84.0, 30.0)
    sf.box("sofa_pillow_b", "fabric_cream", 52.0, -12.0, 63.0, 88.0, 84.0, 30.0)
    bump("sofas")


def coffee_table(f, lx, ly, z0):
    f.box("ctab_top", "stonewhite", lx, ly, z0 + 36.0, z0 + 42.0, 130.0, 65.0)
    for sx in (-52.0, 52.0):
        for sy in (-22.0, 22.0):
            f.box("ctab_leg", "darkmetal", lx + sx, ly + sy, z0, z0 + 36.0, 6.0, 6.0)
    f.cyl("ctab_vase", "glass", lx, ly, z0 + 42.0, z0 + 58.0, 7.0)
    f.ell("ctab_bloom", "bloom", lx, ly, z0 + 62.0, 12.0, 12.0, 9.0)
    bump("coffee tables")


def lounge_chair(f, lx, ly, z0, yaw):
    """A sun lounger: steel frame, slung seat, a stepped backrest rising at the -lx
    (head) end, a cream cushion pad and a navy head pillow. Its foot points along
    +lx."""
    lf = f.sub(lx, ly, yaw, z0)
    for sx in (-72.0, 72.0):
        for sy in (-26.0, 26.0):
            lf.box("loung_leg", "darkmetal", sx, sy, 0.0, 30.0, 6.0, 6.0)
    for sy in (-26.0, 26.0):
        lf.box("loung_rail", "steel", 0.0, sy, 28.0, 34.0, 178.0, 5.0)
    lf.box("loung_deck", "concrete", 18.0, 0.0, 32.0, 38.0, 150.0, 58.0)
    lf.box("loung_pad", "fabric_cream", 22.0, 0.0, 38.0, 45.0, 142.0, 52.0)
    # stepped backrest rising toward -lx: three slats on posts (no pitched panel,
    # so the slope can never come out backwards)
    for sx, sz in ((-62.0, 48.0), (-84.0, 62.0), (-106.0, 76.0)):
        for sy in (-26.0, 26.0):
            lf.box("loung_backpost", "steel", sx, sy, 30.0, sz + 5.0, 5.0, 5.0)
        lf.box("loung_backslat", "concrete", sx, 0.0, sz, sz + 5.0, 30.0, 52.0)
        lf.box("loung_backpad", "fabric_cream", sx, 0.0, sz + 5.0, sz + 8.0, 26.0, 46.0)
    lf.box("loung_pillow", "fabric_navy", -106.0, 0.0, 84.0, 96.0, 26.0, 44.0)
    for sy in (-26.0, 26.0):
        lf.box("loung_arm", "darkmetal", 30.0, sy * 1.35, 52.0, 57.0, 110.0, 5.0)
        lf.box("loung_arm_post", "darkmetal", 70.0, sy * 1.35, 30.0, 52.0, 5.0, 5.0)
        lf.box("loung_arm_post", "darkmetal", -20.0, sy * 1.35, 30.0, 52.0, 5.0, 5.0)
    bump("lounge chairs")


def firepit(f, lx, ly, z0, light_it=True):
    for k in range(10):
        a = 360.0 * k / 10.0
        cx, cy = rel(lx, ly, a, 140.0, 0.0)
        f.boxc("fire_stone", "stone", cx, cy, z0 + 16.0, 56.0, 30.0, 32.0, yaw=a + 90.0)
    f.cyl("fire_bowl", "black", lx, ly, z0, z0 + 26.0, 130.0)
    f.cyl("fire_coal", "black", lx, ly, z0 + 26.0, z0 + 32.0, 100.0)
    f.box("fire_flame", "bulb_amber", lx, ly, z0 + 32.0, z0 + 72.0, 24.0, 24.0)
    f.boxc("fire_flame_hi", "bulb_warm", lx, ly, z0 + 84.0, 14.0, 14.0, 26.0)
    bump("fire pits")
    if light_it:
        f.light("fire_light", lx, ly, z0 + 150.0, 45.0, 750.0, (255, 150, 80))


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
              -math.degrees(math.atan2(dz, hl)))
    for i, p in enumerate(pts[1:-1]):
        b.cyl("fest_holder", "black", p[0], p[1], p[2] - 0.25, 3.5, 1.2)
        b.ell("fest_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 7.0,
              3.6, 3.6, 5.0)
    bump("festoon spans")


# ------------------------------------------------------------------ dance floor
def dance_floor(f, lx, ly):
    """The polished dance floor: dark plinth, pale stone tiles with lit grout seams,
    a raised dark edge with an LED nosing strip, and a step up the south side."""
    df = f.sub(lx, ly, 0.0)
    W, D = 2000.0, 1400.0
    df.box("dfl_plinth", "darkmetal", 0.0, 0.0, -6.0, 14.0, W + 80.0, D + 80.0)
    # tiles: 10 x 7 pale squares with 4 cm gaps; tile top 16, plinth top 14
    for i in range(10):
        for j in range(7):
            tx = -W / 2.0 + (i + 0.5) * (W / 10.0)
            ty = -D / 2.0 + (j + 0.5) * (D / 7.0)
            df.box("dfl_tile", "stonewhite", tx, ty, 14.0, 16.0, W / 10.0 - 4.0, D / 7.0 - 4.0)
    # lit grout seams sitting 0.6 proud of the tiles (they read as light lines)
    for i in range(1, 10):
        df.box("dfl_seam_v", "bulb_warm", -W / 2.0 + i * (W / 10.0), 0.0, 14.0, 16.6, 2.0, D)
    for j in range(1, 7):
        df.box("dfl_seam_h", "bulb_warm", 0.0, -D / 2.0 + j * (D / 7.0), 14.0, 16.6, W, 2.0)
    # raised dark edge round the floor, butted corner to corner (no overlaps)
    df.box("dfl_edge_n", "black", 0.0, D / 2.0 + 20.0, -6.0, 18.0, W + 80.0, 40.0)
    df.box("dfl_edge_s", "black", 0.0, -D / 2.0 - 20.0, -6.0, 18.0, W + 80.0, 40.0)
    df.box("dfl_edge_e", "black", W / 2.0 + 20.0, 0.0, -6.0, 18.0, 40.0, D)
    df.box("dfl_edge_w", "black", -W / 2.0 - 20.0, 0.0, -6.0, 18.0, 40.0, D)
    # LED nosing on the outer face of each edge (emissive strips, 0.6 off the face)
    df.box("dfl_nose_n", "glow_warm", 0.0, D / 2.0 + 40.6, 8.0, 12.0, W + 80.0, 1.2)
    df.box("dfl_nose_s", "glow_warm", 0.0, -D / 2.0 - 40.6, 8.0, 12.0, W + 80.0, 1.2)
    df.box("dfl_nose_e", "glow_warm", W / 2.0 + 40.6, 0.0, 8.0, 12.0, 1.2, D)
    df.box("dfl_nose_w", "glow_warm", -W / 2.0 - 40.6, 0.0, 8.0, 12.0, 1.2, D)
    # one step up the south side, clear of the edge strip
    df.box("dfl_step", "stone", 0.0, -D / 2.0 - 110.0, 0.0, 9.0, W - 200.0, 80.0)
    bump("dance floors")


def canopy(f, lx, ly):
    """The light canopy over the dance floor: nine black steel posts, perimeter
    beams, slatted roof boards, pendant bulbs and festoon strings, one warm light."""
    cf = f.sub(lx, ly, 0.0)
    # nine posts: the outer rows stand on the pad, the centre row lands on the
    # dance floor (middle, tile top 16) and the DJ deck (north, deck top 10), so
    # no beam spans more than half the roof
    for px in (-1150.0, 0.0, 1150.0):
        for py in (-850.0, 0.0, 850.0):
            base = 0.0
            if px == 0.0 and py == 0.0:
                base = 16.0
            elif px == 0.0 and py == 850.0:
                base = 10.0
            cf.box("can_post", "black", px, py, base, 420.0, 18.0, 18.0)
            cf.box("can_foot", "darkmetal", px, py, base, base + 14.0, 44.0, 44.0)
            cf.box("can_collar", "brass", px, py, 400.0, 412.0, 24.0, 24.0)
    for py in (-850.0, 0.0, 850.0):
        cf.box("can_beam", "black", 0.0, py, 420.0, 438.0, 2320.0, 18.0)
    for i in range(8):   # slats sitting on the beams, gapped so daylight filters
        cf.box("can_slat", "darkmetal", 0.0, -800.0 + i * 228.0, 438.0, 446.0, 2300.0, 120.0)
    # pendant bulbs hanging from the slats (emissive only; the middle one is
    # left out for the centre post)
    for px in (-700.0, 0.0, 700.0):
        for py in (-570.0, 0.0, 570.0):
            if px == 0.0 and py == 0.0:
                continue
            cf.cyl("can_drop", "black", px, py, 380.0, 438.0, 1.6)
            cf.ell("can_bulb", "bulb_warm", px, py, 372.0, 8.0, 8.0, 11.0)
    # festoon strings between the outer post rows, sagging under the slats (the
    # middle row is left clear of the pendant grid)
    for py in (-850.0, 850.0):
        wx0, wy0 = cf.world(-1150.0, py)
        wx1, wy1 = cf.world(1150.0, py)
        festoon(cf.b, wx0, wy0, cf.oz + 400.0, wx1, wy1, cf.oz + 400.0)
    cf.light("can_light", 0.0, 0.0, 380.0, 55.0, 1300.0)
    bump("dance canopies")


def speaker_stack(f, lx, ly, yaw):
    """A speaker stack angled to face the dance floor: dark cabinet, three cone
    discs on its front face, a glowing status strip. yaw turns the front toward
    the floor."""
    sf = f.sub(lx, ly, yaw, 0.0)
    sf.box("spk_cab", "black", 0.0, 0.0, 0.0, 210.0, 130.0, 110.0)
    sf.box("spk_plinth", "darkmetal", 0.0, 0.0, -4.0, 0.0, 150.0, 130.0)
    for zi in (60.0, 115.0, 165.0):
        sf.rod("spk_cone", "darkmetal", 0.0, -58.0, zi, 10.0, 30.0, roll=90.0)
        sf.rod("spk_dust", "black", 0.0, -62.0, zi, 4.0, 12.0, roll=90.0)
    sf.box("spk_strip", "glow_warm", 0.0, -56.0, 190.0, 198.0, 100.0, 3.0)
    bump("speaker stacks")


def dj_booth(f, lx, ly, dj_name):
    """The DJ booth on its deck at the north end: counter with a lit front panel,
    two platters and a mixer, back glow wall with the DJ's lit name, speaker
    stacks at both front corners."""
    jf = f.sub(lx, ly, 0.0)
    jf.box("dj_deck", "stone", 0.0, 0.0, 0.0, 10.0, 2200.0, 900.0)
    # counter, service face to the south (toward the floor)
    jf.box("dj_base", "black", 0.0, -180.0, 10.0, 110.0, 1400.0, 80.0)
    jf.box("dj_top", "stonewhite", 0.0, -180.0, 110.0, 120.0, 1500.0, 110.0)
    jf.box("dj_front", "glow_warm", 0.0, -222.0, 40.0, 90.0, 1300.0, 4.0)
    # platters and mixer on the counter top (real club-gear scale)
    for sx in (-320.0, 320.0):
        jf.cyl("dj_platter", "darkmetal", sx, -180.0, 120.0, 128.0, 17.0)
        jf.cyl("dj_label", "bulb_amber", sx, -180.0, 128.0, 131.0, 5.5)
    jf.box("dj_mixer", "darkmetal", 0.0, -180.0, 120.0, 140.0, 100.0, 80.0)
    for i in range(4):
        jf.cyl("dj_knob", "brass", -30.0 + i * 20.0, -180.0, 140.0, 147.0, 2.5)
    # back glow wall with the lit name facing the floor (south, yaw 270)
    for px in (-950.0, 950.0):
        jf.box("dj_wall_post", "black", px, 380.0, 10.0, 330.0, 14.0, 14.0)
    jf.box("dj_wall", "black", 0.0, 386.0, 10.0, 330.0, 2000.0, 12.0)
    jf.box("dj_glow", "litwarm", 0.0, 378.0, 60.0, 300.0, 1900.0, 4.0)
    jf.text("dj_name", dj_name, 0.0, 370.0, 200.0, 34.0, (255, 236, 205), yaw=270.0)
    jf.box("dj_wall_cap", "brass", 0.0, 386.0, 330.0, 340.0, 2000.0, 20.0)
    jf.light("dj_light", 0.0, -100.0, 300.0, 50.0, 1000.0)
    speaker_stack(jf, -1250.0, -250.0, 55.0)
    speaker_stack(jf, 1250.0, -250.0, 305.0)
    # stools tucked behind the counter (posts stand on the deck top, 10 cm up)
    for sx in (-500.0, 500.0):
        jf.cyl("dj_stool_seat", "fabric_navy", sx, -20.0, 78.0, 88.0, 24.0)
        jf.cyl("dj_stool_post", "steel", sx, -20.0, 10.0, 78.0, 3.5)
        jf.cyl("dj_stool_foot", "steel", sx, -20.0, 10.0, 16.0, 16.0)
    bump("DJ booths")


def bar_hut(f, lx, ly, bar_name):
    """The bar hut on the east side, long axis along y: stone deck, counter with
    stools and brass rail facing the floor (west), back bar with lit bottles and
    taps, a menu board, a roof on posts with brass collars, and a lit fascia
    facing the dancers."""
    bf = f.sub(lx, ly, 0.0)
    bf.box("bar_deck", "stone", 0.0, 0.0, 0.0, 8.0, 1300.0, 1900.0)
    for px in (-550.0, 550.0):
        for py in (-850.0, 850.0):
            bf.box("bar_post", "black", px, py, 8.0, 320.0, 16.0, 16.0)
            bf.box("bar_collar", "brass", px, py, 300.0, 312.0, 22.0, 22.0)
    bf.box("bar_roof", "darkmetal", 0.0, 0.0, 320.0, 336.0, 1400.0, 2000.0)
    # counter along the west side, service face to the west
    bf.box("bar_base", "darkmetal", -450.0, 0.0, 8.0, 112.0, 80.0, 1400.0)
    bf.box("bar_top", "stonewhite", -450.0, 0.0, 112.0, 122.0, 110.0, 1500.0)
    bf.box("bar_led", "bulb_warm", -495.0, 0.0, 100.0, 106.0, 8.0, 1400.0)
    bf.rod("bar_rail", "brass", -540.0, 0.0, 100.0, 1400.0, 3.0, roll=90.0)
    # stools west of the counter (posts stand on the deck top, 8 cm up)
    for i in range(5):
        sy = -560.0 + i * 280.0
        bf.cyl("bar_stool_seat", "fabric_teal", -620.0, sy, 78.0, 88.0, 24.0)
        bf.cyl("bar_stool_post", "steel", -620.0, sy, 8.0, 78.0, 3.5)
        bf.cyl("bar_stool_foot", "steel", -620.0, sy, 8.0, 14.0, 16.0)
    # back bar on the east side: shelves of bottles against a warm glow panel
    bf.box("back_glow", "litwarm", 630.0, 0.0, 60.0, 260.0, 6.0, 1400.0)
    for zi in (130.0, 195.0):
        bf.box("back_shelf", "darkmetal", 600.0, 0.0, zi, zi + 6.0, 60.0, 1400.0)
        for i in range(9):
            sy = -600.0 + i * 150.0 + (20.0 if int(zi) % 2 else 0.0)
            mk = "bottle" if (i + int(zi)) % 3 else "glass"
            bf.cyl("back_bottle", mk, 600.0, sy, zi + 6.0, zi + 34.0, 4.6)
    bf.box("back_led", "bulb_warm", 625.0, 0.0, 250.0, 255.0, 4.0, 1400.0)
    # taps on the counter and a menu board on its own legs, facing south
    for i in range(3):
        sy = -200.0 + i * 200.0
        bf.cyl("bar_tap", "brass", -450.0, sy, 122.0, 150.0, 2.4)
        bf.boxc("bar_tap_head", "black", -450.0, sy, 154.0, 10.0, 10.0, 12.0)
    for mx in (0.0, 200.0):
        bf.box("bar_menu_leg", "darkmetal", mx, 860.0, 8.0, 150.0, 10.0, 10.0)
    bf.box("bar_menu", "black", 100.0, 860.0, 150.0, 260.0, 400.0, 8.0)
    bf.text("bar_menu_t", "BEER WINE SPRITZ", 100.0, 854.0, 205.0, 16.0, (255, 236, 205), yaw=270.0)
    # lit fascia under the west roof lip, facing the floor (west, yaw 180)
    bf.box("bar_fascia", "black", -703.0, 0.0, 250.0, 320.0, 10.0, 1500.0)
    bf.text("bar_name", bar_name, -710.0, 0.0, 285.0, 26.0, (255, 236, 205), yaw=180.0)
    # pendants under the roof
    for sx in (-300.0, 300.0):
        for sy in (-500.0, 0.0, 500.0):
            bf.cyl("bar_pendant_rod", "black", sx, sy, 280.0, 320.0, 1.8)
            bf.ell("bar_pendant", "bulb_warm", sx, sy, 274.0, 9.0, 9.0, 12.0)
    bf.light("bar_light", -200.0, 0.0, 270.0, 50.0, 1000.0)
    bump("bar huts")


# ------------------------------------------------------------------ one pavilion
def build_pad(b, cx, cy, gz, foot, hw, hd):
    """The pavilion ground: soil and grass apron, paved pad, kerb ring with a south
    entrance gap (local x -350..350). Built through a Frame so z0/z1 stay honest
    (Batch.box takes centre z, never z0/z1). Returns the pad top z."""
    tmp = Batch()
    apron = Frame(tmp, cx, cy, 0.0, 0.0)
    gx, gd = hw + 300.0, hd + 300.0
    apron.box("apron_soil", "soil", 0.0, 0.0, foot, gz + 5.0, 2 * gx, 2 * gd)
    apron.box("apron_grass", "grass", 0.0, 0.0, gz + 5.0, gz + 11.0, 2 * gx, 2 * gd)
    apron.box("pad_body", "soil", 0.0, 0.0, foot, gz + 12.0, 2 * hw, 2 * hd)
    apron.box("pad_pave", "pave", 0.0, 0.0, gz + 12.0, gz + 14.0, 2 * hw, 2 * hd)
    pz = gz + 14.0
    for (lx, ly, sx, sy) in ((0.0, hd - 15.0, 2 * hw, 30.0),
                             (-hw + 15.0, 0.0, 30.0, 2 * hd - 60.0),
                             (hw - 15.0, 0.0, 30.0, 2 * hd - 60.0)):
        apron.box("kerb", "kerb", lx, ly, foot, pz + 25.0, sx, sy)
    apron.box("kerb_s_w", "kerb", (-hw - 350.0) / 2.0, -hd + 15.0, foot, pz + 25.0, hw - 350.0, 30.0)
    apron.box("kerb_s_e", "kerb", (hw + 350.0) / 2.0, -hd + 15.0, foot, pz + 25.0, hw - 350.0, 30.0)
    b.merge(tmp)
    bump("pavilion pads", 1)
    return pz


def build_pavilion(b, cx, cy, gz, foot, name, dj_name, bar_name, rng):
    """The whole pavilion on its pad: floor, canopy, DJ booth, bar, lounges and
    planting."""
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    pz = build_pad(b, cx, cy, gz, foot, hw, hd)
    f = Frame(b, cx, cy, pz, 0.0)

    dance_floor(f, 0.0, 400.0)
    canopy(f, 0.0, 400.0)
    dj_booth(f, 0.0, 1500.0, dj_name)
    bar_hut(f, 2050.0, -350.0, bar_name)

    # paved bands: entrance walk from the south gate, east-west band by the floor
    # (the band stops at x 800, clear of the bar deck)
    f.box("walk_in", "field", 0.0, -1700.0, 0.0, 4.0, 700.0, 800.0)
    f.box("walk_in_band", "stone", 0.0, -1700.0, 4.6, 5.6, 200.0, 800.0)
    f.box("walk_cross", "field", -1000.0, -650.0, 0.0, 4.0, 3600.0, 260.0)

    # entrance gate: stone pylons, steel beam, lit name sign facing south
    for gx in (-350.0, 350.0):
        f.box("gate_pylon", "stone", gx, -hd + 60.0, 0.0, 260.0, 60.0, 60.0)
        f.box("gate_cap", "black", gx, -hd + 60.0, 260.0, 276.0, 76.0, 76.0)
        f.boxc("gate_lamp", "bulb_warm", gx, -hd + 28.0, 250.0, 30.0, 4.0, 14.0)
    f.box("gate_beam", "black", 0.0, -hd + 60.0, 260.0, 282.0, 760.0, 20.0)
    f.box("gate_sign", "black", 0.0, -hd + 48.0, 282.0, 340.0, 680.0, 10.0)
    f.text("gate_name", name, 0.0, -hd + 41.0, 311.0, 34.0, (255, 236, 205), yaw=270.0)
    f.light("gate_light", 0.0, -hd + 60.0, 300.0, 40.0, 900.0)
    palm_at(f, rng, -650.0, -hd + 260.0, 0.0, scale=1.1)
    palm_at(f, rng, 650.0, -hd + 260.0, 0.0, scale=1.0)
    bump("entrance gates", 1)

    # fire-pit seating circle south of the floor, at the end of the entrance walk
    firepit(f, 0.0, -1050.0, 0.0)
    sofa(f, -330.0, -1050.0, 0.0, 270.0)
    sofa(f, 330.0, -1050.0, 0.0, 90.0)
    bench(f, 0.0, -710.0, 0.0, yaw=180.0)
    bench(f, 0.0, -1390.0, 0.0, yaw=0.0)
    for (px, py) in ((-350.0, -1400.0), (350.0, -1400.0), (-350.0, -700.0), (350.0, -700.0)):
        f.cyl("fest_post", "black", px, py, -2.0, 340.0, 3.5)
        f.cyl("fest_cap", "brass", px, py, 336.0, 342.0, 5.0)
    bump("festoon posts", 4)
    for (ax, ay, bx, by) in ((-350.0, -1400.0, 350.0, -1400.0), (-350.0, -700.0, 350.0, -700.0),
                             (-350.0, -1400.0, -350.0, -700.0), (350.0, -1400.0, 350.0, -700.0)):
        wx0, wy0 = f.world(ax, ay)
        wx1, wy1 = f.world(bx, by)
        festoon(b, wx0, wy0, pz + 332.0, wx1, wy1, pz + 332.0)

    # lounge cluster west of the floor: sofas facing in, coffee table between
    sofa(f, -1900.0, 650.0, 0.0, 90.0)
    sofa(f, -1900.0, 150.0, 0.0, 90.0)
    coffee_table(f, -1680.0, 400.0, 0.0)
    # lounge chairs facing the dance floor along the west edge
    for ly in (150.0, 650.0):
        lounge_chair(f, -1300.0, ly, 0.0, 0.0)
    # second nook north-west: sofa pair and a coffee table facing the DJ deck
    # (clear of the west speaker stack beside the deck)
    sofa(f, -2100.0, 1350.0, 0.0, 0.0)
    sofa(f, -1600.0, 1350.0, 0.0, 180.0)
    coffee_table(f, -1850.0, 1350.0, 0.0)
    # benches on the pad facing the floor (they stand on the pad top, z0 0)
    bench(f, -400.0, -350.0, 0.0, yaw=0.0)
    bench(f, 700.0, -350.0, 0.0, yaw=0.0)
    # benches east of the floor facing it (west, yaw 90), clear of the bar deck
    bench(f, 1250.0, 800.0, 0.0, yaw=90.0)
    bench(f, 1250.0, -100.0, 0.0, yaw=90.0)

    # planting: corner trees, edge planter beds, bollards along the walks
    leaf_tree(f, rng, -2650.0, 1950.0, 0.0)
    leaf_tree(f, rng, 2650.0, 1950.0, 0.0)
    leaf_tree(f, rng, 2650.0, -1950.0, 0.0)
    leaf_tree(f, rng, -2650.0, -1950.0, 0.0)
    planter_bed(f, rng, -1500.0, 1950.0, 0.0, 800.0, 120.0)
    planter_bed(f, rng, 1500.0, 1950.0, 0.0, 800.0, 120.0)
    planter_bed(f, rng, 1500.0, -1930.0, 0.0, 800.0, 120.0)
    planter_bed(f, rng, -2650.0, -800.0, 0.0, 120.0, 800.0)
    for (bx, by) in ((-280.0, -1900.0), (280.0, -1900.0), (-280.0, -1500.0), (280.0, -1500.0),
                     (-2600.0, -650.0), (950.0, -800.0), (950.0, -300.0)):
        bollard(f, bx, by, 0.0)
    return f


def try_block(b, clear, block, district, name, dj_name, bar_name, rng):
    """Try the block's centre as a pavilion site. Returns the pavilion centre or
    None."""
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
    pts = [(cx - hw, cy - hd), (cx + hw, cy - hd), (cx - hw, cy + hd), (cx + hw, cy + hd),
           (cx, cy), (cx - hw, cy), (cx + hw, cy), (cx, cy - hd), (cx, cy + hd)]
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
    # Block interiors only: streets (asphalt) sit outside OP.block rects, so the
    # site stays off them.
    if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 1200.0,
                           what=f"dance pavilion {block} ({district})"):
        return None
    local = Batch()
    snap = dict(COUNT)
    try:
        build_pavilion(local, cx, cy, gz, foot, name, dj_name, bar_name, rng)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"pavilion FAILED on {block} ({district}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 1200.0)
    b.merge(local)
    log(f"built {name} on {block} ({district}) at ({cx:.0f}, {cy:.0f}, pad {gz + 14.0:.0f})")
    return (cx, cy)


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing asset stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    built = []                  # (district, block, cx, cy)

    for district in DISTRICT_ORDER:
        if len(built) >= MAX_PAVILIONS:
            break
        try:
            blocks = OP.district_blocks(district)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            SKIPPED.append(f"{district} (no blocks)")
            continue
        placed_here = False
        for block in sorted(blocks, key=OP.seed):
            rng = random.Random(OP.seed("pdvx-" + block))
            idx = len(built)
            at = try_block(batch, clear, block, district, PAVILION_NAMES[idx],
                           DJ_NAMES[idx], BAR_NAMES[idx], rng)
            if at is not None:
                built.append((district, block, at[0], at[1]))
                placed_here = True
                break
        if not placed_here:
            SKIPPED.append(f"{district} (nothing fitted)")
            log(f"{district}: no block had room for a pavilion")
        else:
            log(f"{district}: pavilion placed ({len(built)}/{MAX_PAVILIONS})")

    batch.flush()
    log(f"pavilions built: {len(built)}/{MAX_PAVILIONS} " +
        (", ".join(f"{PAVILION_NAMES[i]} ({d} {blk})" for i, (d, blk, _, _) in enumerate(built)) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    if len(built) < MAX_PAVILIONS:
        log("ERROR: fewer than 3 pavilions built; job 422 asks for open-air dance "
            "pavilions across ring 2 and ring 3 (every district was tried; see the skip lines above)")
    if not built:
        log("ERROR: no pavilion built at all")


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
