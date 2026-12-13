"""par_plaza_fountains_dance (label prefix ppfdx_, folder City/Paradise/DanceFountains).

SWARM.md job row 785, Ryan's request word for word:
    "| 785 | `par_plaza_fountains_dance` | Dancing fountain plazas downtown: jet fountains
    in a stone plaza with cafes around the edge and benches | `ppfdx_` |
    `City/Paradise/DanceFountains` |  | open |"

Governing text: the City build-out rules (RULES.md + SWARM.md "City build-out (Dec 11):
jobs 24-33") and Ryan's Dec 13 utopia rule ("tons of places to hang out ... just add
that stuff in everywhere", add-only). In substance: additions only, never touch what is
built; every spot checked with city_clear.Clearance, stand on clear.ground(x, y), skip
and log where that finds nothing usable; the modern Dubai-downtown look (whites, light
greys, glass, dark metal, no browns, no wood tones on furniture); invented names, no
people, no real brands; never build on Ryan's tower, never hide or remove anything that
is not this job's own. Every RULES.md pass holds (bug pass, cleanup pass, photoreal
bar, cross-check by a different AI family). No final pass.

What it builds and where (runtime-checked, nothing guessed in advance): up to three
dancing-fountain plazas in downtown block interiors (job row: "plazas", plural), trying
the roomiest blocks first (midrise D-N1/D-S1, growth pads D-N2/D-S3, then midrise
B-S3/C-S3 and core blocks last; never the Paseo blocks, the enterable towers, the
landmark or the conference-centre block). Each plaza is one clear, flat, dry site about
48 x 34 m, at least 5 m inside the block line, checked with Clearance, clear of the
River Walk keep-out. A district block with no room is logged and the next is tried; a
plaza that cannot be built is skipped whole, never half.

Each plaza: a pale-stone paved pad with a kerb ring and a darker border band; a round
raised stone fountain basin (dark floor, still water, wide coping ring you can sit on)
with a tiered centre pedestal throwing a tall crown jet, a ring of vertical shooters at
varied heights, outward-leaning arc jets and flush deck jets in the paving ring round
the basin, foam collars and submerged uplight lenses on the jets, cool light pooled on
the water; six stone benches facing the water; two cafe corners with bistro sets under
cream umbrellas plus one glass cafe kiosk (counter, stools, bottle shelves, menu board
with an invented name, warm light) on the plaza edge; palms in round stone planters,
shade trees, shrub beds with flower dots, corner lamp posts, bollard path lights,
festoon wires over the seating, and two entry pylons carrying the plaza name. Jets
stand still; the PC animates later. Repeated parts are instanced (one ISM actor per
part, engine shapes plus the real kit meshes named below); existing materials only
(verified under unreal/Content/ on this branch, re-checked at run time before any of
this job's old actors are destroyed, so a missing asset stops the run before anything
is destroyed).

Safety: the ONLY actors ever destroyed are ppfdx_* from a previous run of this script;
nothing existing is moved, hidden, re-materialled or deleted, and nothing is hidden.

Run in the live editor (PC session only, after the downtown districts it sits between):
    py "Scripts/par_plaza_fountains_dance.py"
Log: par_plaza_fountains_dance.txt next to this script. Never saves. Safe to re-run.
Units are cm, z is up.
Model: Muse Spark 1.3.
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

P = "ppfdx_"
FOLDER = "City/Paradise/DanceFountains"

PD = "/Game/Bay/ParkDetail/"
PLZ = "/Game/City/Plazas/"
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
# Existing materials only, first choice first. All paths verified under unreal/Content/.
MATS = {
    "pave": [PD + "MI_ParkX_Pave"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "soil": [PLZ + "M_PLZ_Soil", LX + "M_Lifex_Soil"],
    "stone": [PLZ + "M_PLZ_Stone"],
    "white": [PLZ + "M_PLZ_White"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "black": [LX + "M_Lifex_Black"],
    "darkmetal": [PLZ + "M_PLZ_DarkMetal"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass"],
    "water": [PLZ + "M_PLZ_Water"],
    "jet": [PLZ + "M_PLZ_Jet"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "glow_warm": [SG + "M_SGN_GlowWarm"],
    "cream": [LX + "M_Lifex_UmbCream"],
    "navy": [LX + "M_Lifex_UmbNavy"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "tabletop": [LX + "M_Lifex_TableTop"],
    "trunk": [PLZ + "M_PLZ_Trunk"],
    "leaf": [PD + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": [PD + "MI_ParkX_Leaf_lime"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_a", PLZ + "M_PLZ_Shrub"],
    "bloom": [PD + "M_ParkX_Bloom"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
    "benchslat": [PD + "M_ParkX_BenchSlat"],
    "line": [SG + "M_SGN_ReflWhite"],
    "counterglow": [LX + "M_Lifex_CounterGlow"],
    "bottle": [SF + "M_SF_Bottle", SF + "M_SF_Glass"],
    "candle": [LX + "M_Lifex_Candle", LX + "M_Lifex_BulbWarm"],
}
# Real kit meshes (optional): loaded before anything is destroyed; the built piece stays
# as the fallback when a mesh is missing, so a missing mesh never stops the run.
MESH_PATHS = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",
    "planter": LX + "SM_Lifex_RoundPlanter",
    "chair": "/Game/FurnitureHQ/bsl_floor9/SM_f9_side_chair",
    "stool": "/Game/FurnitureHQ/bsl_floor9/SM_f9_stool_back",
    "bottle_wine": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_bottle_wine",
}
REAL = {}  # mesh key -> StaticMesh, only the ones that exist
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

PLAZA_NAMES = ["WALTZ PLAZA", "TANGO COURT", "SAMBA GARDENS"]
CAFE_NAMES = ["ARIA CAFE", "CADENZA BAR", "RONDO CAFE"]
# Roomiest downtown blocks first; never the Paseo (A-*), enterable (B-N1/B-S1),
# landmark (C-N1) or conference-centre (D-S2) blocks.
CANDIDATES = ["D-N1", "D-S1", "D-N2", "D-S3", "B-S3", "C-S3",
              "B-N2", "B-S2", "C-N2", "C-S2"]
SITE_W, SITE_D = 4800.0, 3400.0   # one plaza's pad, 48 x 34 m
FLAT_TOL = 250.0                   # max traced ground spread under a site (cm)
WATER_TOL = 5.0
MAX_PLAZAS = 3
MAX_LIGHTS = 24

LOG = []
COUNT = {}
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


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials (and optional kit meshes) only. A missing material stops the
    run before anything is destroyed (RULES.md checklist item 8); a missing mesh only
    falls back to the built piece."""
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
    for key, path in MESH_PATHS.items():
        if not eal.does_asset_exist(path):
            log(f"  note: real mesh {key} missing ({path}): built piece used instead")
            continue
        sm = unreal.load_asset(path)
        if sm is None:
            log(f"  note: real mesh {key} did not load ({path}): built piece used instead")
            continue
        REAL[key] = sm
    if not eal.does_asset_exist(TEXT_MAT):
        raise RuntimeError(f"required text material missing: {TEXT_MAT}")
    log(f"materials: {len(M)} existing materials loaded, none created; "
        f"real meshes: {len(REAL)} of {len(MESH_PATHS)} loaded")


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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM, or PIE aborts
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


NO_SHADOW = ("glow", "bulb", "glass", "line", "bloom", "flower", "jet", "water", "counter")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A plaza builds into its own Batch, merged only
    when the whole plaza succeeds.

    NOTE: box/cyl/ell/cone take centre positions and full sizes (engine-centred 100 cm
    shapes), while Frame.box takes bottom/top heights then width/depth. They must not be
    mixed up: passing z0/z1 to Batch.box silently drops the piece (negative size guard).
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

    def cone(self, label, mk, x, y, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, zc, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, zc, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, label, path, mk, x, y, z, yaw, sx=1.0, sy=None, sz=None):
        sy = sx if sy is None else sy
        sz = sx if sz is None else sz
        if min(sx, sy, sz) < 0.01:
            return
        self._put(label, path, mk, xform(x, y, z, yaw, 0.0, 0.0, sx, sy, sz))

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

    def cone(self, label, mk, lx, ly, z0, z1, r, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw + yaw, pitch, roll)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw, pitch, roll)

    def mesh(self, label, key, lx, ly, z, yaw=0.0, sx=1.0, sy=None, sz=None):
        x, y = self.world(lx, ly)
        self.b.mesh(label, MESH_PATHS[key], key if key in REAL else None,
                    x, y, self.oz + z, self.yaw + yaw, sx, sy or sx, sz or sx)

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
    z = clear.ground(x, y, 20000.0)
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
    """A slim black path bollard with a brass band and a warm glowing head under a cap."""
    f.box("boll_base", "black", lx, ly, z0 - 1.0, z0 + 2.0, 18.0, 18.0)
    f.cyl("boll_pole", "black", lx, ly, z0, z0 + 66.0, 5.5)
    f.cyl("boll_band", "brass", lx, ly, z0 + 62.0, z0 + 68.0, 6.5)
    f.cyl("boll_glass", "bulb_warm", lx, ly, z0 + 67.5, z0 + 84.0, 5.0)
    f.cyl("boll_cap", "black", lx, ly, z0 + 83.5, z0 + 90.0, 7.0)
    bump("bollard lights")


def lamp_post(f, lx, ly, z0):
    """A tall square lantern post: stone foot, black post, brass collar, glowing lantern."""
    f.box("lamp_foot", "stone", lx, ly, z0 - 2.0, z0 + 30.0, 46.0, 46.0)
    f.box("lamp_post", "black", lx, ly, z0 + 30.0, z0 + 400.0, 12.0, 12.0)
    f.box("lamp_collar", "brass", lx, ly, z0 + 396.0, z0 + 404.0, 20.0, 20.0)
    f.box("lamp_glass", "bulb_warm", lx, ly, z0 + 404.0, z0 + 448.0, 26.0, 26.0)
    f.box("lamp_cap", "black", lx, ly, z0 + 448.0, z0 + 462.0, 36.0, 36.0)
    f.cyl("lamp_finial", "brass", lx, ly, z0 + 462.0, z0 + 476.0, 3.0)
    bump("lamp posts")


def leaf_tree(f, rng, lx, ly, z0, scale=None):
    """A small leafy shade tree in a round dark grate: trunk, limbs, leaf crown."""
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
    if "planter" in REAL:
        f.mesh("palm_planter", "planter", lx, ly, z0, yaw=0.0, sx=1.64, sy=1.64, sz=1.64)
        wx, wy = f.world(lx, ly)   # soil disc at the planter's assumed top (as in
        f.b.cyl("palm_soil", "soil", wx, wy, f.oz + z0 + 80.0, 4.0, 92.0)  # par_fountain_show.py)
        f.mesh("palm", "palm", lx, ly, z0 + 83.0, rng.uniform(0.0, 360.0), s)
    else:
        f.cyl("palm_ring", "planter", lx, ly, z0, z0 + 16.0, 78.0)
        f.cyl("palm_soil", "soil", lx, ly, z0 + 16.0, z0 + 20.0, 66.0)
        tf = f.sub(lx, ly, 0.0, z0 + 20.0)
        tf.cyl("palm_trunk", "trunk", 0.0, 0.0, 0.0, 260.0 * s, 11.0 * s)
        for k in range(8):
            a = k * 45.0 + rng.uniform(-8.0, 8.0)
            tf.rod("palm_frond", "leaf", 130.0 * s, 0.0, 265.0 * s, 260.0 * s, 16.0 * s,
                   yaw=a, pitch=25.0)
        tf.ell("palm_crown", "leaf2", 0.0, 0.0, 270.0 * s, 40.0 * s, 40.0 * s, 30.0 * s)
    if "shrub" in REAL:
        f.mesh("shrub", "shrub", lx + 130.0, ly + 55.0, z0, rng.uniform(0.0, 360.0),
               rng.uniform(0.55, 0.75))
    else:
        f.ell("shrub", "shrub", lx + 130.0, ly + 55.0, z0 + 30.0, 45.0, 45.0, 30.0)
    bump("palms")


def shrub_at(f, rng, lx, ly, z0, scale=0.8):
    if "shrub" in REAL:
        f.mesh("shrub", "shrub", lx, ly, z0, rng.uniform(0.0, 360.0), scale * rng.uniform(0.9, 1.15))
    else:
        f.ell("shrub", "shrub", lx, ly, z0 + 30.0 * scale, 45.0 * scale, 45.0 * scale, 30.0 * scale)
    bump("shrubs")


def flower_dot(f, rng, lx, ly, z0):
    mk = rng.choice(("bloom", "flower_white", "flower_red", "flower_gold"))
    f.ell("flower", mk, lx, ly, z0 + 7.0, 9.0, 9.0, 7.0)
    bump("flower dots")


def planter_bed(f, rng, lx, ly, z0, sx, sy):
    """A low stone planter with soil, shrubs and flower dots (no two surfaces coplanar)."""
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
    """A stone bench facing local +ly of its own frame: pale slats on steel frames."""
    bf = f.sub(lx, ly, yaw, z0)
    for sy in (-24.0, 0.0, 24.0):
        bf.box("bench_seat", "benchslat", 0.0, sy, 44.0, 49.0, 220.0, 18.0)
    for z0b, z1b in ((68.0, 76.0), (92.0, 100.0)):
        bf.box("bench_back", "benchslat", 0.0, -36.0, z0b, z1b, 220.0, 6.0)
    for sx in (-98.0, 98.0):
        bf.box("bench_leg", "darkmetal", sx, 0.0, -2.0, 44.0, 8.0, 62.0)
        bf.box("bench_backpost", "darkmetal", sx, -36.0, 44.0, 100.0, 6.0, 6.0)
    bump("benches")


def chair_at(f, lx, ly, z0, yaw):
    """A dining chair facing local +x of its own frame (the real f9 chair, else boxes)."""
    if "chair" in REAL:
        f.mesh("chair", "chair", lx, ly, z0, yaw=yaw)
    else:
        cf = f.sub(lx, ly, yaw, z0)
        cf.box("chair_seat", "cream", 0.0, 0.0, 45.0, 50.0, 46.0, 44.0)
        cf.box("chair_back", "cream", -21.0, 0.0, 50.0, 92.0, 5.0, 44.0)
        for sx in (-18.0, 18.0):
            for sy in (-18.0, 18.0):
                cf.cyl("chair_leg", "darkmetal", sx, sy, -2.0, 45.0, 2.2)
    bump("chairs")


def stool_at(f, lx, ly, z0, yaw):
    """A counter stool (the real f9 high-back stool, else a round seat on legs)."""
    if "stool" in REAL:
        f.mesh("stool", "stool", lx, ly, z0, yaw=yaw)
    else:
        sf = f.sub(lx, ly, yaw, z0)
        sf.cyl("stool_seat", "navy", 0.0, 0.0, 62.0, 70.0, 22.0)
        sf.cyl("stool_post", "darkmetal", 0.0, 0.0, 8.0, 62.0, 3.0)
        sf.cyl("stool_foot", "darkmetal", 0.0, 0.0, 6.0, 10.0, 20.0)
    bump("stools")


def bistro_set(f, rng, lx, ly, z0, yaw=0.0):
    """A round stone cafe table with three chairs facing it and a cream umbrella over it."""
    sf = f.sub(lx, ly, yaw, z0)
    sf.cyl("cafe_top", "tabletop", 0.0, 0.0, 72.0, 75.0, 42.0)
    sf.cyl("cafe_stem", "black", 0.0, 0.0, 0.0, 72.0, 3.0)
    sf.cyl("cafe_foot", "black", 0.0, 0.0, -1.0, 2.0, 26.0)
    sf.cyl("cafe_saucer", "tabletop", 15.0, -12.0, 75.0, 76.0, 6.5)
    sf.cyl("cafe_cup", "cream", 15.0, -12.0, 76.0, 81.0, 4.0)
    sf.cyl("cafe_saucer", "tabletop", -16.0, 11.0, 75.0, 76.0, 6.5)
    sf.cyl("cafe_cup", "cream", -16.0, 11.0, 76.0, 81.0, 4.0)
    sf.cyl("cafe_candle", "candle", 9.0, 15.0, 75.0, 83.0, 3.2)
    for k in range(3):
        a = k * 120.0 + rng.uniform(-10.0, 10.0)
        cx, cy = rel(0.0, 0.0, a, 78.0, 0.0)
        chair_at(sf, cx, cy, 0.0, a + 180.0)   # each chair faces the table
    sf.cyl("umb_pole", "black", 0.0, 0.0, 75.0, 255.0, 2.5)
    for k in range(4):
        a = k * 90.0 + 45.0
        cx, cy = rel(0.0, 0.0, a, 78.0, 0.0)
        sf.boxc("umb_panel", "cream", cx, cy, 238.0, 165.0, 185.0, 2.0, yaw=a, pitch=-14.0)
    sf.cone("umb_hub", "cream", 0.0, 0.0, 248.0, 266.0, 16.0)
    bump("cafe tables")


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
              math.hypot(hl, dz), 1.6, 1.6, math.degrees(math.atan2(dy, dx)),
              -math.degrees(math.atan2(dz, hl)))
    for i, p in enumerate(pts[1:-1]):
        b.cyl("fest_holder", "black", p[0], p[1], p[2] - 0.25, 3.5, 1.2)
        b.ell("fest_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 7.0,
              3.6, 3.6, 5.0)
    bump("festoon spans")


# ------------------------------------------------------------------ the fountain
BASIN_R = 700.0        # basin outer wall radius
BASIN_TOP = 60.0       # basin wall top above the pad
WATER_TOP = 44.0       # water sheet top above the pad


def jet_spray(f, lx, ly, z_base, h, r=4.5):
    """One vertical show jet rising from the basin: dark nozzle, foam collar at the
    waterline, a tapering white column in three joined segments, spray puff on top."""
    f.cyl("jet_nozzle", "darkmetal", lx, ly, z_base - 16.0, z_base + 4.0, 7.0)
    f.cyl("jet_collar", "black", lx, ly, z_base - 6.0, z_base + 2.0, 9.5)
    f.ell("jet_foam", "jet", lx, ly, z_base + 2.0, 26.0, 26.0, 7.0)
    f.cyl("jet_col", "jet", lx, ly, z_base, z_base + 0.48 * h, r)
    f.cyl("jet_col", "jet", lx, ly, z_base + 0.44 * h, z_base + 0.80 * h, r * 0.72)
    f.cone("jet_col", "jet", lx, ly, z_base + 0.72 * h, z_base + 1.08 * h, r * 1.1)
    f.ell("jet_spray", "jet", lx, ly, z_base + 1.08 * h, r * 2.6, r * 2.6, r * 1.5)
    bump("fountain jets")


def arc_jet(f, lx, ly, z_base, h, ang, lean=12.0, r=4.0):
    """One jet leaning outward from the basin centre: the pitch leans the top toward the
    jet's own direction (yaw = ang), segments centred on the jet axis so joints overlap."""
    p = math.radians(lean)
    dx, dy = math.cos(math.radians(ang)) * math.sin(p), math.sin(math.radians(ang)) * math.sin(p)
    cz = math.cos(p)
    f.cyl("jet_nozzle", "darkmetal", lx, ly, z_base - 16.0, z_base + 4.0, 7.0)
    f.cyl("jet_collar", "black", lx, ly, z_base - 6.0, z_base + 2.0, 9.5)
    f.ell("jet_foam", "jet", lx, ly, z_base + 2.0, 26.0, 26.0, 7.0)
    segs = ((0.0, 0.48, 1.0), (0.44, 0.80, 0.72), (0.72, 1.08, 1.1))
    for t0, t1, rs in segs:
        tm = (t0 + t1) / 2.0
        cx, cy = lx + dx * h * tm, ly + dy * h * tm
        f.b.cyl("jet_col", "jet", *f.world(cx, cy), f.oz + z_base + cz * h * tm,
                (t1 - t0) * h, r * rs, yaw=f.yaw + ang, pitch=lean)
    f.ell("jet_spray", "jet", lx + dx * h, ly + dy * h, z_base + cz * h,
          r * 2.6, r * 2.6, r * 1.5)
    bump("fountain jets")


def basin_uplight(f, lx, ly):
    """A submerged uplight by a jet: dark housing up through the water, lens just proud
    of the sheet (lenses under an opaque sheet never show)."""
    f.cyl("jet_uplight", "darkmetal", lx, ly, WATER_TOP - 10.0, WATER_TOP, 13.0)
    f.cyl("jet_lens", "counterglow", lx, ly, WATER_TOP, WATER_TOP + 1.5, 11.0)


def build_basin(f, rng):
    """The round raised basin: stone wall, dark floor, still water, wide coping ring,
    tiered centre pedestal with the crown jet, shooter and arc rings, deck jets."""
    # basin wall: a ring of 24 arc boxes (inner r 670, outer r 730); never a solid
    # disc (a capped cylinder's top face would bury the water and floor inside it)
    nw = 24
    for i in range(nw):
        wa = i * 360.0 / nw
        cx, cy = rel(0.0, 0.0, wa, BASIN_R, 0.0)
        f.b.box("basin_wall", "stone", *f.world(cx, cy), f.oz + (BASIN_TOP - 6.0) / 2.0,
                200.0, 60.0, BASIN_TOP + 6.0, yaw=wa + 90.0)
    f.cyl("basin_floor", "black", 0.0, 0.0, 34.0, 38.0, BASIN_R - 32.0)
    f.cyl("basin_water", "water", 0.0, 0.0, 40.0, WATER_TOP, BASIN_R - 36.0)
    # coping ring of 24 arc boxes on the wall top (55..105), inner face clear of the
    # water, outer face overhanging the wall: no shared planes with wall or water
    n = 24
    for i in range(n):
        a = i * 360.0 / n
        cx, cy = rel(0.0, 0.0, a, BASIN_R + 35.0, 0.0)
        f.b.box("basin_coping", "stone", *f.world(cx, cy), f.oz + 80.0,
                200.0, 140.0, 50.0, yaw=a + 90.0)
    # tiered centre pedestal: foot, shaft, two bowls, crown jet
    f.cyl("basin_ped_foot", "stone", 0.0, 0.0, WATER_TOP, WATER_TOP + 60.0, 150.0)
    f.cyl("basin_ped_shaft", "stone", 0.0, 0.0, WATER_TOP + 60.0, WATER_TOP + 300.0, 70.0)
    f.cyl("basin_bowl_lo", "white", 0.0, 0.0, WATER_TOP + 300.0, WATER_TOP + 330.0, 260.0)
    f.cyl("basin_bowl_lo_rim", "stone", 0.0, 0.0, WATER_TOP + 330.0, WATER_TOP + 352.0, 272.0)
    f.cyl("basin_ped_mid", "stone", 0.0, 0.0, WATER_TOP + 352.0, WATER_TOP + 520.0, 55.0)
    f.cyl("basin_bowl_hi", "white", 0.0, 0.0, WATER_TOP + 520.0, WATER_TOP + 544.0, 150.0)
    f.cyl("basin_bowl_hi_rim", "stone", 0.0, 0.0, WATER_TOP + 544.0, WATER_TOP + 562.0, 160.0)
    f.cyl("basin_crown", "stone", 0.0, 0.0, WATER_TOP + 562.0, WATER_TOP + 660.0, 40.0)
    jet_spray(f, 0.0, 0.0, WATER_TOP + 660.0, 950.0, r=5.5)
    # shooter ring: eight verticals at varied heights (the "dance")
    for i in range(8):
        a = i * 45.0 + 22.5
        lx, ly = rel(0.0, 0.0, a, 420.0, 0.0)
        jet_spray(f, lx, ly, WATER_TOP, 520.0 + 130.0 * ((i * 5) % 3), r=4.0)
        if i % 2 == 0:
            basin_uplight(f, lx + 60.0, ly)
    # arc ring: eight jets leaning outward, edges of the curtain
    for i in range(8):
        a = i * 45.0
        lx, ly = rel(0.0, 0.0, a, 560.0, 0.0)
        arc_jet(f, lx, ly, WATER_TOP, 640.0, a, lean=12.0, r=4.0)
    # flush deck jets in the paving ring round the basin: nozzles with short cones
    for i in range(12):
        a = i * 30.0 + 15.0
        lx, ly = rel(0.0, 0.0, a, 1000.0, 0.0)
        f.cyl("deck_nozzle", "darkmetal", lx, ly, 14.0, 18.0, 9.0)
        f.cone("deck_jet", "jet", lx, ly, 18.0, 168.0, 12.0)
        f.ell("deck_spray", "jet", lx, ly, 172.0, 26.0, 26.0, 14.0)
    bump("fountain basins")
    f.light("basin_light_a", 0.0, 0.0, WATER_TOP + 260.0, 900.0, 2200.0, (200, 225, 255))
    f.light("basin_light_b", 0.0, 0.0, WATER_TOP + 800.0, 700.0, 2000.0, (215, 230, 255))


# ------------------------------------------------------------------ cafe kiosk
def bottle_row(f, lx, ly, z0, n, rng):
    """Bottles standing on a shelf: the real CEO bottle mesh when it loads, else body
    and neck in dark bottle glass."""
    for k in range(n):
        by = ly - (n - 1) * 55.0 + k * 110.0
        if "bottle_wine" in REAL:
            f.mesh("kiosk_bottle", "bottle_wine", lx, by, z0, yaw=rng.uniform(0.0, 360.0),
                   sx=1.0, sy=1.0, sz=1.0)
        else:
            f.cyl("kiosk_bottle", "bottle", lx, by, z0, z0 + 21.0, 3.6)
            f.cyl("kiosk_bottle", "bottle", lx, by, z0 + 21.0, z0 + 29.0, 1.3)
        bump("kiosk bottles")


def build_kiosk(f, rng, lx, ly, name, yaw=0.0):
    """One glass cafe kiosk on the plaza edge: stone pad, glass walls with a serving
    opening toward the fountain, counter with stools, bottle shelves, menu board, roof
    slab with a glowing name band, warm light."""
    kf = f.sub(lx, ly, yaw, 0.0)
    kf.box("kiosk_pad", "stone", 0.0, 0.0, -2.0, 12.0, 700.0, 500.0)
    kf.box("kiosk_floor", "concrete", 0.0, 0.0, 12.0, 20.0, 640.0, 440.0)
    # corner posts and roof
    for sx in (-300.0, 300.0):
        for sy in (-200.0, 200.0):
            kf.box("kiosk_post", "darkmetal", sx, sy, 20.0, 300.0, 16.0, 16.0)
    kf.box("kiosk_roof", "white", 0.0, 0.0, 300.0, 336.0, 700.0, 500.0)
    kf.box("kiosk_band", "glow_warm", 0.0, 252.0, 306.0, 330.0, 660.0, 4.0)
    kf.box("kiosk_band", "glow_warm", 0.0, -252.0, 306.0, 330.0, 660.0, 4.0)
    kf.box("kiosk_band", "glow_warm", 352.0, 0.0, 306.0, 330.0, 4.0, 460.0)
    kf.box("kiosk_band", "glow_warm", -352.0, 0.0, 306.0, 330.0, 4.0, 460.0)
    # glass walls: full on three sides, serving opening on the fountain side (-lx)
    kf.box("kiosk_glass_n", "glass", 0.0, 200.0, 20.0, 300.0, 600.0, 4.0)
    kf.box("kiosk_glass_s", "glass", 0.0, -200.0, 20.0, 300.0, 600.0, 4.0)
    kf.box("kiosk_glass_e", "glass", 300.0, 0.0, 20.0, 300.0, 4.0, 400.0)
    kf.box("kiosk_glass_w_a", "glass", -300.0, 130.0, 20.0, 300.0, 4.0, 140.0)
    kf.box("kiosk_glass_w_b", "glass", -300.0, -130.0, 20.0, 300.0, 4.0, 140.0)
    kf.box("kiosk_counter_top", "tabletop", -240.0, 0.0, 102.0, 110.0, 90.0, 380.0)
    kf.box("kiosk_counter", "black", -240.0, 0.0, 20.0, 102.0, 70.0, 360.0)
    for k in range(-1, 2):
        stool_at(kf, -150.0, k * 120.0, 20.0, yaw=180.0)
    # back bar with bottle shelves and a lit strip
    kf.box("kiosk_backbar", "black", 240.0, 0.0, 20.0, 280.0, 40.0, 440.0)
    for sz in (120.0, 190.0, 260.0):
        kf.box("kiosk_shelf", "darkmetal", 218.0, 0.0, sz - 4.0, sz, 24.0, 400.0)
        kf.box("kiosk_shelf_strip", "counterglow", 202.0, 0.0, sz - 7.0, sz - 4.0, 10.0, 390.0)
        bottle_row(kf, 218.0, 0.0, sz, 4, rng)
    kf.box("kiosk_menu", "black", -304.0, 150.0, 150.0, 260.0, 6.0, 140.0)
    kf.text("kiosk_name", name, -308.0, 150.0, 205.0, 44.0, (255, 214, 170), yaw=180.0)
    kf.light("kiosk_light", 0.0, 0.0, 280.0, 60.0, 900.0, (255, 205, 150))
    bump("cafe kiosks")


# ------------------------------------------------------------------ the plaza
def build_plaza(b, cx, cy, gz, foot, name, cafe_name, rng):
    """One full fountain plaza on its pad: paving, basin, benches, cafes, planting,
    lamps, festoons, entry pylons. All in the plaza frame (pad top = z 14)."""
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    f = Frame(b, cx, cy, gz, 0.0)
    # pad: stone slab with a darker border band and a pale inlay cross (tops staggered
    # 0.6 cm so overlapping slabs never share a plane and flicker)
    f.box("pad_base", "stone", 0.0, 0.0, -40.0, 12.0, SITE_W, SITE_D)
    nx, ny = 12, 8
    for i in range(nx):
        for j in range(ny):
            lx = -hw + (i + 0.5) * SITE_W / nx
            ly = -hd + (j + 0.5) * SITE_D / ny
            off = 0.6 if (i + j) % 2 else 0.0
            edge = (i == 0 or j == 0 or i == nx - 1 or j == ny - 1)
            mk = "stone" if edge else "pave"
            f.box("pad_tile", mk, lx, ly, 12.0, 14.0 + off,
                  SITE_W / nx + 4.0, SITE_D / ny + 4.0)
    f.box("pad_line_n", "line", 0.0, hd - 260.0, 14.8, 15.4, SITE_W - 1200.0, 30.0)
    f.box("pad_line_s", "line", 0.0, -hd + 260.0, 14.8, 15.4, SITE_W - 1200.0, 30.0)
    # kerb ring round the pad
    for sx in (-1.0, 1.0):
        f.box("pad_kerb", "kerb", sx * (hw - 15.0), 0.0, -6.0, 26.0, 30.0, SITE_D)
    for sy in (-1.0, 1.0):
        f.box("pad_kerb", "kerb", 0.0, sy * (hd - 15.0), -6.0, 26.0, SITE_W - 60.0, 30.0)
    bump("plaza pads")

    build_basin(f, rng)

    # six benches facing the water (backs out), just outside the deck-jet ring
    for i in range(6):
        a = i * 60.0 + 30.0
        lx, ly = rel(0.0, 0.0, a, 1450.0, 0.0)
        bench(f, lx, ly, 14.0, yaw=a + 90.0)
    # two cafe corners: bistro sets under umbrellas, east and west edges
    for sx in (-1.0, 1.0):
        bistro_set(f, rng, sx * 1900.0, 950.0, 14.0, yaw=sx * 90.0)
        bistro_set(f, rng, sx * 1900.0, -150.0, 14.0, yaw=sx * 90.0 + 20.0)
    # the cafe kiosk on the north edge, serving opening toward the fountain
    build_kiosk(f, rng, 0.0, hd - 680.0, cafe_name, yaw=90.0)

    # planting: palms at the pad corners, shade trees mid-edges, shrub beds south
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            palm_at(f, rng, sx * (hw - 350.0), sy * (hd - 330.0), 14.0)
    leaf_tree(f, rng, -(hw - 350.0), 0.0, 14.0)
    leaf_tree(f, rng, hw - 350.0, 0.0, 14.0)
    planter_bed(f, rng, -900.0, -hd + 420.0, 14.0, 900.0, 130.0)
    planter_bed(f, rng, 900.0, -hd + 420.0, 14.0, 900.0, 130.0)

    # lamps at the corners inside the kerb, bollards along the walks
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            lamp_post(f, sx * (hw - 150.0), sy * (hd - 150.0), 14.0)
    for bx in (-1600.0, -800.0, 0.0, 800.0, 1600.0):
        bollard(f, bx, hd - 700.0, 14.0)
        bollard(f, bx, -hd + 700.0, 14.0)

    # festoon poles and spans over the seating (poles clear of palms and benches)
    pole_xy = [(-1500.0, 700.0), (1500.0, 700.0), (-1500.0, -700.0), (1500.0, -700.0)]
    for (px, py) in pole_xy:
        f.cyl("fest_pole", "darkmetal", px, py, 14.0, 564.0, 7.0)
        f.cyl("fest_pole_cap", "brass", px, py, 560.0, 570.0, 9.0)
    wx = [f.world(px, py) for (px, py) in pole_xy]
    wz = gz + 556.0
    festoon(b, wx[0][0], wx[0][1], wz, wx[1][0], wx[1][1], wz)
    festoon(b, wx[2][0], wx[2][1], wz, wx[3][0], wx[3][1], wz)
    festoon(b, wx[0][0], wx[0][1], wz, wx[2][0], wx[2][1], wz)
    festoon(b, wx[1][0], wx[1][1], wz, wx[3][0], wx[3][1], wz)
    f.light("fest_light", 0.0, 0.0, 520.0, 50.0, 1400.0, (255, 205, 150))

    # entry pylons with the plaza name, south walk
    for sx in (-1.0, 1.0):
        f.box("entry_pylon", "stone", sx * 350.0, -hd + 120.0, 14.0, 314.0, 90.0, 90.0)
        f.box("entry_band", "glow_warm", sx * 350.0, -hd + 120.0, 270.0, 290.0, 94.0, 94.0)
        f.box("entry_cap", "darkmetal", sx * 350.0, -hd + 120.0, 314.0, 328.0, 100.0, 100.0)
    f.text("entry_name", name, 0.0, -hd + 120.0, 200.0, 54.0, (255, 236, 200), yaw=270.0)
    bump("plazas")
    return f


def try_block(b, clear, block, name, cafe_name, rng):
    """Try the block's centre as a plaza site. Returns the plaza centre or None."""
    x0, x1, y0, y1 = CP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    gx, gd = hw + 300.0, hd + 300.0
    if (cx - gx < x0 + 500.0 or cx + gx > x1 - 500.0
            or cy - gd < y0 + 500.0 or cy + gd > y1 - 500.0):
        return None
    for qx, qy in ((cx - gx, cy - gd), (cx + gx, cy - gd), (cx - gx, cy + gd),
                   (cx + gx, cy + gd), (cx, cy)):
        if keepout(qx, qy):
            log(f"skip {block} (downtown): inside the River Walk keep-out")
            return None
    pts = [(cx - hw, cy - hd), (cx + hw, cy - hd), (cx - hw, cy + hd), (cx + hw, cy + hd),
           (cx, cy), (cx - hw, cy), (cx + hw, cy), (cx, cy - hd), (cx, cy + hd)]
    zs = []
    for (qx, qy) in pts:
        z = land(clear, qx, qy)
        if z is None:
            log(f"skip {block} (downtown): no land (water or nothing under it)")
            return None
        zs.append(z)
    if max(zs) - min(zs) > FLAT_TOL:
        log(f"skip {block} (downtown): ground varies {max(zs) - min(zs):.0f} cm over limit {FLAT_TOL:.0f}")
        return None
    gz = max(zs)
    foot = min(zs) - 100.0
    # Block interiors only: streets (asphalt) sit outside CP.block rects, so the site stays off them.
    # The box runs to gz + 1900: the crown spray tops out near pad + 1744.
    if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 1900.0,
                           what=f"fountain plaza {block} (downtown)"):
        return None
    local = Batch()
    snap = dict(COUNT)
    try:
        build_plaza(local, cx, cy, gz, foot, name, cafe_name, rng)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"plaza FAILED on {block} (downtown), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 1900.0)
    b.merge(local)
    log(f"built {name} on {block} (downtown) at ({cx:.0f}, {cy:.0f}, pad {gz + 14.0:.0f})")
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
    built = []                  # (block, cx, cy)

    for block in CANDIDATES:
        if len(built) >= MAX_PLAZAS:
            break
        try:
            CP.block(block)
        except Exception as e:  # noqa: BLE001
            log(f"skip {block}: not a downtown block ({e})")
            continue
        rng = random.Random(CP.seed("ppfdx-" + block))
        idx = len(built)
        at = try_block(batch, clear, block, PLAZA_NAMES[idx], CAFE_NAMES[idx], rng)
        if at is not None:
            built.append((block, at[0], at[1]))
            log(f"downtown: plaza placed on {block} ({len(built)}/{MAX_PLAZAS})")

    batch.flush()
    log(f"plazas built: {len(built)}/{MAX_PLAZAS} " +
        (", ".join(f"{PLAZA_NAMES[i]} ({blk})" for i, (blk, _, _) in enumerate(built)) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + f"spots not clear: {clear.skipped}")
    if not built:
        log("ERROR: no plaza built at all (every downtown block was blocked, steep or water)")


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
