"""par_secret_gardens: Secret walled gardens downtown (SWARM.md job 754 of the office swarm).

SWARM.md job table, row 754, word for word:
"| 754 | `par_secret_gardens` | Secret walled gardens downtown: walled courtyards with fountains, climbing flowers, benches, a small tea bar | `psgwx_` | `City/Paradise/SecretGardens` |  | open |"

Governing text (SWARM.md, "City build-out" and "Wonders and night lights (327-338, Dec 13): add-only",
plus the utopia rule at the top of SWARM.md): additions only, your own prefix and folder,
`city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, and where that finds
nothing usable, skip the spot and log it. Invented names, no people, no real brands, no browns
(cream stone, pale render, grey and black metal, glass, leafy greens, flower colours only). Never
on Ryan's tower or inside another job's footprint; clear of every earlier hangout and paradise
job's pieces (Clearance already sees them, so a spot that is not clear is skipped and logged).
Every RULES.md pass holds (bug pass, cleanup pass, photoreal bar, cross-check by another family).
No final pass.

What it builds (label prefix psgwx_, folder City/Paradise/SecretGardens; existing materials and
engine shapes only, instanced one actor per part, no new assets, nothing hidden, nothing removed
except its own prefix):
- Up to four secret walled gardens downtown, at most one per block, tried in seed order over the
  downtown grid blocks (city_plan: core, midrise, paseo and enterable blocks; the landmark supertall
  block and the growth pads are never tried). Each garden is a 32 x 24 m walled courtyard that stays
  at least 20 m inside the block line (so never on a street, sidewalk or crossing), on dry traced
  land varying at most 300 cm, fully clear of every existing actor, and clear of the River Walk
  keep-out. A district with no fitting block logs that and moves on; a site that fails while building
  is skipped whole, never half-built.
- Each garden: pale stone perimeter walls with a dark cap and a south gate (pillars, beam, hanging
  lit name sign, flanking lanterns); a gravel court with a cross of pale paver paths with joints and
  dark borders; a round stone fountain at the crossing (two-course rim, dark floor, still water,
  centre jet column, foam, cool glow light); trellis panels on the inner wall faces carrying climbing
  leaves and red/white/gold flowers; corner leafy trees and flower beds along the walls; stone
  benches facing the fountain; a small open tea bar on the north side (black posts, flat overhanging
  roof, stone counter with stools, back bar with two lit bottle shelves, hanging lanterns, lit
  invented-name fascia); string lights overhead, lantern path lights, and two capped warm point lights.
  Repeated parts are instanced (one ISM actor per part). No people, no real brands, no browns.

Run in the live editor (PC session only, after the downtown districts it sits between):
    py "Scripts/par_secret_gardens.py"
Log: par_secret_gardens.txt next to this script. Safe to re-run: it destroys every psgwx_ actor first
(after every reused asset path has been loaded, so a missing asset stops the run before anything is
destroyed) and then rebuilds the same gardens on the same blocks.
Model: Muse Spark 1.3 Contributor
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

P = "psgwx_"
FOLDER = "City/Paradise/SecretGardens"

PD = "/Game/Bay/ParkDetail/"
BAY = "/Game/Bay/"
PLZ = "/Game/City/Plazas/"
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
# Existing materials only, first choice first. All paths verified under unreal/Content/.
MATS = {
    "gravel": [BAY + "M_Bay_Sand"],
    "pave": [PD + "MI_ParkX_Pave", LX + "M_Lifex_PaverField"],
    "paverborder": [LX + "M_Lifex_PaverBorder", PD + "MI_ParkX_Border"],
    "joint": [PLZ + "M_PLZ_StoneDark"],
    "stone": [PLZ + "M_PLZ_Stone", RB + "M_RB_PathGranite"],
    "stonedark": [PLZ + "M_PLZ_StoneDark"],
    "palestone": [SF + "M_SF_PaleStone", PLZ + "M_PLZ_White"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "darkmetal": [SF + "M_SF_BlackMetal", PLZ + "M_PLZ_DarkMetal"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass", RB + "M_RB_Glass"],
    "water": [PLZ + "M_PLZ_Water", BAY + "M_Bay_Water"],
    "jet": [PLZ + "M_PLZ_Jet"],
    "foam": [PLZ + "M_PLZ_White"],
    "glow": [SG + "M_SGN_GlowWarm"],
    "bulb": [LX + "M_Lifex_BulbWarm"],
    "lantern": [RB + "M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "shelfglow": [LX + "M_Lifex_ShelfGlow", SG + "M_SGN_GlowWarm"],
    "bottle": [SF + "M_SF_Bottle", SF + "M_SF_Glass"],
    "planter": [SF + "M_SF_Planter", LX + "M_Lifex_PlanterStone"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "leaf": [PD + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": [PD + "MI_ParkX_Leaf_lime"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_b", PD + "MI_ParkX_Leaf_shrub_c"],
    "bloom": [PD + "M_ParkX_Bloom"],
    "flowerwhite": [LX + "M_Lifex_FlowerWhite"],
    "flowerred": [LX + "M_Lifex_FlowerRed"],
    "flowergold": [LX + "M_Lifex_FlowerGold"],
    "bark": [PD + "M_ParkX_Bark", PLZ + "M_PLZ_Trunk"],
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

GARDEN_NAMES = ["THE WALLED ROSE", "MOONFLOWER COURT", "THE IVY GATE", "NIGHT JASMINE GARDEN"]
BAR_NAMES = ["PETAL & STEAM", "THE QUIET CUP", "JASMINE HOUSE", "ROSEWATER TEA BAR"]
# Downtown blocks tried, in seed order below (landmark and growth blocks never tried).
BLOCKS = ["B-N2", "B-S2", "C-S1", "C-S2", "C-N2", "B-S3", "C-S3", "D-N1", "D-S1",
          "A-N1", "A-S1", "A-N2", "A-S2", "A-S3", "B-N1", "B-S1"]
SITE_W, SITE_D = 3200.0, 2400.0   # one walled garden, 32 x 24 m
MARGIN = 500.0                    # extra clear box round the walls (claim only)
FLAT_TOL = 300.0                  # max traced ground spread under a site (cm)
WATER_TOL = 5.0
MAX_GARDENS = 4
MAX_LIGHTS = 8
WALL_H = 280.0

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
    COUNT[key] = COUNT.get(key, n=0) + n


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
    for mesh in (CUBE, CYL, SPHERE):
        if unreal.load_asset(mesh) is None:
            raise RuntimeError(f"required engine mesh missing: {mesh}")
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


NO_SHADOW = ("glow", "bulb", "glass", "jet", "foam", "lantern", "water", "bloom", "flower")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A garden builds into its own Batch, merged
    into the run batch only when the whole garden succeeds.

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
def garden_tree(f, rng, lx, ly, z0, s=1.0):
    """A small leafy garden tree: a slim bark trunk and layered leaf blobs with bloom accents."""
    f.cyl("tree_trunk", "bark", lx, ly, z0 - 4.0, z0 + 300.0 * s, 11.0 * s)
    f.cyl("tree_limb", "bark", lx, ly, z0 + 240.0 * s, z0 + 330.0 * s, 6.0 * s)
    blobs = [(0.0, 0.0, 360.0, 130.0), (80.0, 40.0, 310.0, 80.0), (-75.0, -35.0, 315.0, 75.0)]
    for dx, dy, hz, r in blobs:
        f.ell("tree_leaf", "leaf", lx + dx * s, ly + dy * s, z0 + hz * s,
              r * s, r * 0.85 * s, r * 0.55 * s, yaw=rng.uniform(0.0, 360.0))
    f.ell("tree_bloom", rng.choice(("flowerwhite", "flowerred", "flowergold", "bloom")),
          lx + 40.0 * s, ly - 20.0 * s, z0 + 380.0 * s, 34.0 * s, 28.0 * s, 20.0 * s)
    bump("garden trees")


def flower_bed(f, rng, lx, ly, z0, length, width):
    """A low stone bed with shrubs and flower edges."""
    f.box("bed_wall", "planter", lx, ly, z0 - 2.0, z0 + 42.0, length, width)
    f.box("bed_soil", "soil", lx, ly, z0 + 37.0, z0 + 41.0, length - 16.0, width - 16.0)
    n = max(2, int(length / 70.0))
    for i in range(n):
        x = lx - length / 2.0 + 35.0 + (length - 70.0) * i / max(1, n - 1)
        f.ell("bed_shrub", "shrub", x, ly + rng.uniform(-8.0, 8.0), z0 + 66.0, 34.0, width * 0.32, 30.0)
        f.ell("bed_flower", rng.choice(("flowerwhite", "flowerred", "flowergold")),
              x + (18.0 if i % 2 == 0 else -18.0), ly + (width * 0.30 if i % 2 else -width * 0.30),
              z0 + 47.0, 12.0, 10.0, 7.0)
    bump("flower beds")


def stone_bench(f, lx, ly, z0, yaw):
    """A stone garden bench: two supports and a slab seat, facing local +x of its turn."""
    bf = f.sub(lx, ly, yaw, 0.0)
    for sy in (-70.0, 70.0):
        bf.box("bench_leg", "stonedark", 0.0, sy, z0, z0 + 42.0, 40.0, 30.0)
    bf.box("bench_seat", "palestone", 0.0, 0.0, z0 + 42.0, z0 + 54.0, 60.0, 190.0)
    bump("benches")


def trellis_run(f, rng, lx, ly, z0, length, yaw, flowers=True):
    """A dark-metal trellis panel on a wall face with climbing leaves and flowers."""
    tf = f.sub(lx, ly, yaw, 0.0)
    half = length / 2.0
    for px in (-half + 20.0, 0.0, half - 20.0):
        tf.box("trellis_post", "darkmetal", px, 0.0, z0 - 2.0, z0 + 200.0, 5.0, 5.0)
    for hz in (60.0, 120.0, 180.0):
        # rails run across the panel: length along local x, thin in local y
        tf.box("trellis_rail", "darkmetal", 0.0, 0.0, z0 + hz - 2.5, z0 + hz + 2.5, length, 5.0)
    n = max(6, int(length / 90.0))
    for i in range(n):
        px = -half + 30.0 + (length - 60.0) * i / max(1, n - 1)
        py = rng.uniform(6.0, 26.0)
        hz = rng.uniform(50.0, 200.0)
        tf.ell("climb_leaf", rng.choice(("leaf", "leaf", "leaf2", "shrub")),
               px, py, z0 + hz, rng.uniform(16.0, 30.0), 10.0, rng.uniform(14.0, 26.0),
               yaw=rng.uniform(0.0, 360.0))
        if flowers and i % 2 == 0:
            tf.ell("climb_flower", rng.choice(("flowerred", "flowerwhite", "flowergold", "bloom")),
                   px + rng.uniform(-14.0, 14.0), py + rng.uniform(4.0, 12.0), z0 + hz + rng.uniform(-16.0, 16.0),
                   rng.uniform(8.0, 13.0), 7.0, rng.uniform(7.0, 11.0))
    bump("trellis runs")


# ------------------------------------------------------------------ garden pieces
def build_platform(f, cx, cy, pz, foot, hw, hd):
    """The garden's stone-edged terrace: a body from below grade and a gravel skin on top."""
    f.b.box("terrace_body", "stone", cx, cy, (foot + pz - 1.0) / 2.0, 2 * hw, 2 * hd, pz - 1.0 - foot)
    f.b.box("terrace_gravel", "gravel", cx, cy, pz + 1.0, 2 * hw, 2 * hd, 4.0)
    return pz + 3.0


def build_paths(f, cx, cy, pz, hw, hd):
    """A cross of pale paver paths with dark borders and joint lines over the gravel.
    The north-south path rides 0.6 cm proud of the east-west one so their tops never flicker."""
    pw = 260.0
    # east-west path (base top pz + 5)
    f.b.box("path_base", "pave", cx, cy, pz + 2.5, 2 * hw, pw, 5.0)
    for by in (cy - pw / 2.0, cy + pw / 2.0):
        f.b.box("path_border", "paverborder", cx, by, pz + 2.5, 2 * hw, 14.0, 6.0)
    x = cx - hw + 150.0
    while x <= cx + hw - 60.0:  # joint lines across the path (never under the fountain)
        if abs(x - cx) > 420.0:
            f.b.box("path_joint", "joint", x, cy, pz + 4.6, 3.0, pw - 28.0, 1.2)
        x += 150.0
    # north-south path (base top pz + 5.6)
    f.b.box("path_base", "pave", cx, cy, pz + 3.1, pw, 2 * hd, 5.0)
    for bx in (cx - pw / 2.0, cx + pw / 2.0):
        f.b.box("path_border", "paverborder", bx, cy, pz + 3.1, 14.0, 2 * hd, 6.0)
    y = cy - hd + 150.0
    while y <= cy + hd - 60.0:
        if abs(y - cy) > 420.0:
            f.b.box("path_joint", "joint", cx, y, pz + 5.2, pw - 28.0, 3.0, 1.2)
        y += 150.0
    bump("paths")


def build_walls_gate(f, cx, cy, pz, hw, hd, name):
    """Pale stone walls with a dark cap; the south wall leaves a gate gap with the lit name."""
    wt = 40.0
    for (mx, my, sx, sy) in ((cx - hw + wt / 2.0, cy, wt, 2 * hd),
                             (cx + hw - wt / 2.0, cy, wt, 2 * hd)):
        f.b.box("wall", "palestone", mx, my, pz + WALL_H / 2.0, sx, sy, WALL_H)
        f.b.box("wall_cap", "stonedark", mx, my, pz + WALL_H + 4.0, sx + 8.0, sy + 8.0, 8.0)
    for gx0, gx1 in ((cx - hw + 40.0, cx - 250.0), (cx + 250.0, cx + hw - 40.0)):
        gx = (gx0 + gx1) / 2.0
        f.b.box("wall", "palestone", gx, cy - hd + wt / 2.0, pz + WALL_H / 2.0, gx1 - gx0, wt, WALL_H)
        f.b.box("wall_cap", "stonedark", gx, cy - hd + wt / 2.0, pz + WALL_H + 4.0, gx1 - gx0 + 8.0, wt + 8.0, 8.0)
    # north wall runs full between the side walls (the tea bar stands against it inside)
    f.b.box("wall", "palestone", cx, cy + hd - wt / 2.0, pz + WALL_H / 2.0, 2 * hw - 80.0, wt, WALL_H)
    f.b.box("wall_cap", "stonedark", cx, cy + hd - wt / 2.0, pz + WALL_H + 4.0, 2 * hw - 72.0, wt + 8.0, 8.0)
    for gx in (cx - 250.0, cx + 250.0):
        f.b.box("gate_pillar", "stone", gx, cy - hd + wt / 2.0, pz + WALL_H / 2.0 + 30.0, 60.0, 60.0, WALL_H + 60.0)
        f.b.box("gate_cap", "stonedark", gx, cy - hd + wt / 2.0, pz + WALL_H + 64.0, 76.0, 76.0, 12.0)
        f.b.box("gate_lantern", "lantern", gx, cy - hd + wt / 2.0, pz + WALL_H + 79.0, 15.0, 15.0, 24.0)
        f.b.box("gate_lantern_cap", "darkmetal", gx, cy - hd + wt / 2.0, pz + WALL_H + 93.0, 19.0, 19.0, 4.0)
    f.b.box("gate_beam", "darkmetal", cx, cy - hd + wt / 2.0, pz + WALL_H + 44.0, 540.0, 22.0, 22.0)
    f.b.box("gate_sign", "black", cx, cy - hd + wt / 2.0, pz + WALL_H - 30.0, 380.0, 12.0, 54.0)
    for hx in (cx - 150.0, cx + 150.0):
        f.b.box("gate_hanger", "darkmetal", hx, cy - hd + wt / 2.0, pz + WALL_H + 6.0, 4.0, 4.0, 60.0)
    f.b.text("garden_name", name, cx, cy - hd + wt / 2.0 - 8.0, pz + WALL_H - 30.0, -90.0, 25.0, (255, 244, 224))
    f.b.box("gate_step", "palestone", cx, cy - hd - 60.0, pz + 2.0, 500.0, 120.0, 6.0)
    bump("gates")


def build_fountain(f, rng, cx, cy, pz):
    """A round stone court fountain: two-course rim, dark floor, still water, jet column, foam."""
    r = 330.0
    ff = Frame(f.b, cx, cy, pz, 0.0)
    n = 24
    for k in range(n):
        a = k * 360.0 / n
        bx = math.cos(math.radians(a)) * r
        by = math.sin(math.radians(a)) * r
        seg = 2 * math.pi * r / n
        ff.boxc("basin_wall", "stone", bx, by, 30.0, seg + 4.0, 60.0, 60.0, yaw=a + 90.0)
        ff.boxc("basin_cap", "palestone", bx, by, 63.0, seg + 4.0, 68.0, 10.0, yaw=a + 90.0)
    ff.cyl("basin_floor", "stonedark", 0.0, 0.0, 1.0, 7.0, r - 30.0)
    ff.cyl("basin_water", "water", 0.0, 0.0, 9.0, 15.0, r - 40.0)
    ff.cyl("fount_column", "stone", 0.0, 0.0, 16.0, 130.0, 40.0)
    ff.cyl("fount_bowl", "palestone", 0.0, 0.0, 130.0, 146.0, 130.0)
    ff.cyl("fount_bowl_water", "water", 0.0, 0.0, 146.0, 150.0, 112.0)
    ff.cyl("fount_sheet", "water", 0.0, 0.0, 20.0, 130.0, 120.0)
    ff.box("fount_streak", "jet", 55.0, 0.0, 60.0, 130.0, 3.0, 55.0)
    ff.box("fount_streak", "jet", -55.0, 0.0, 60.0, 130.0, 3.0, 55.0)
    for k in range(5):
        a = k * 360.0 / 5 + 18.0
        jx = math.cos(math.radians(a)) * (r - 100.0)
        jy = math.sin(math.radians(a)) * (r - 100.0)
        ff.cyl("fount_jet", "jet", jx, jy, 16.0, 70.0, 5.0)
        ff.ell("fount_foam", "foam", jx, jy, 22.0, 15.0, 15.0, 5.0, yaw=a)
    for _ in range(8):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(60.0, r - 80.0)
        ff.ell("basin_foam", "foam", math.cos(a) * rr, math.sin(a) * rr, 18.0,
               rng.uniform(7.0, 14.0), rng.uniform(7.0, 12.0), 3.0, yaw=a)
    ff.light("fountain_glow", 0.0, 0.0, 200.0, 260.0, 900.0, (190, 225, 255))
    bump("fountains")


def build_tea_bar(f, rng, cx, cy, pz, hd, bar_name):
    """A small open tea bar against the north wall: black posts, flat roof, stone counter with
    stools, back bar with two lit bottle shelves, hanging lanterns, lit fascia name."""
    bw, bd = 900.0, 420.0
    bx, by = cx, cy + hd - bd / 2.0 - 60.0
    bf = Frame(f.b, bx, by, pz, 0.0)
    for (px, py) in ((-bw / 2.0 + 30.0, -bd / 2.0 + 30.0), (bw / 2.0 - 30.0, -bd / 2.0 + 30.0),
                     (-bw / 2.0 + 30.0, bd / 2.0 - 30.0), (bw / 2.0 - 30.0, bd / 2.0 - 30.0)):
        bf.box("bar_post", "black", px, py, 0.0, 250.0, 14.0, 14.0)
    bf.box("bar_roof", "darkmetal", 0.0, 0.0, 250.0, 266.0, bw + 80.0, bd + 80.0, 16.0)
    bf.box("bar_fascia", "black", 0.0, -bd / 2.0 - 32.0, 192.0, 254.0, bw + 60.0, 12.0, 54.0)
    bf.text("bar_name", bar_name, 0.0, -bd / 2.0 - 40.0, 223.0, -90.0, 24.0, (255, 244, 224))
    # counter facing the court (south face), clear of the posts
    bf.box("bar_body", "stone", 0.0, -bd / 2.0 + 130.0, 0.0, 105.0, bw - 120.0, 80.0)
    bf.box("bar_top", "palestone", 0.0, -bd / 2.0 + 130.0, 105.0, 113.0, bw - 80.0, 100.0, 8.0)
    bf.box("bar_rail", "brass", 0.0, -bd / 2.0 + 75.0, 30.0, 36.0, bw - 160.0, 6.0, 6.0)
    for sx in (-250.0, 0.0, 250.0):  # counter stools facing the bar
        bf.cyl("bar_stool_seat", "darkmetal", sx, -bd / 2.0 + 20.0, 62.0, 70.0, 22.0)
        bf.cyl("bar_stool_pole", "black", sx, -bd / 2.0 + 20.0, 6.0, 58.0, 3.0)
        bf.cyl("bar_stool_base", "black", sx, -bd / 2.0 + 20.0, 4.0, 8.0, 20.0)
    # back bar along the north edge: cabinet with two lit shelves of bottles
    bf.box("bar_cabinet", "black", 0.0, bd / 2.0 - 60.0, 0.0, 170.0, bw - 120.0, 50.0)
    for k in range(2):
        sz = 70.0 + k * 55.0
        bf.box("bar_shelf", "glass", 0.0, bd / 2.0 - 88.0, sz - 2.0, sz + 2.0, bw - 160.0, 28.0)
        bf.box("bar_glow", "shelfglow", 0.0, bd / 2.0 - 88.0, sz + 3.5, sz + 6.5, bw - 170.0, 20.0)
        for j in range(10):
            botx = -((bw - 200.0) / 2.0) + j * ((bw - 200.0) / 9.0) + rng.uniform(-6.0, 6.0)
            bh = rng.uniform(18.0, 28.0)
            bf.cyl("bar_bottle", rng.choice(("bottle", "bottle", "glass", "glow")),
                   botx, bd / 2.0 - 88.0, sz + 2.0, sz + 2.0 + bh, rng.uniform(3.2, 4.4))
    for lx in (-280.0, 280.0):  # hanging lanterns under the roof
        bf.box("bar_pendant_wire", "darkmetal", lx, -40.0, 200.0, 250.0, 2.0, 2.0)
        bf.box("bar_pendant", "lantern", lx, -40.0, 178.0, 200.0, 16.0, 16.0, 22.0)
    bf.light("bar_light", 0.0, -60.0, 230.0, 300.0, 1000.0, (255, 205, 150))
    bump("tea bars")


def build_string_lights(f, cx, cy, pz, hw, hd):
    """Two string-light runs across the court: a thin dark wire and warm bulbs sagging below it."""
    for ly in (-hd / 2.0, hd / 2.0):
        y = cy + ly
        f.b.box("wire", "darkmetal", cx, y, pz + 400.0, 2 * hw - 60.0, 2.0, 2.0)
        x = cx - hw + 30.0
        while x <= cx + hw - 30.0:
            sag = 24.0 * math.sin(math.pi * (x - (cx - hw + 30.0)) / (2 * hw - 60.0))
            f.b.ell("string_bulb", "bulb", x, y, pz + 394.0 - sag, 4.5, 4.5, 6.0)
            bump("string bulbs")
            x += 95.0
    bump("string runs", 2)


def build_garden(b, rng, cx, cy, pz, garden_name, bar_name):
    """Queue one full secret garden into local Batch b. Raises on any internal error."""
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    f = Frame(b, 0.0, 0.0, 0.0)
    pz_top = build_platform(f, cx, cy, pz, FOOT[0], hw, hd)
    build_paths(f, cx, cy, pz_top, hw, hd)
    build_walls_gate(f, cx, cy, pz_top, hw, hd, garden_name)
    build_fountain(f, rng, cx, cy, pz_top)
    build_tea_bar(f, rng, cx, cy, pz_top, hd, bar_name)
    # climbing flowers on the inner faces of the east and west walls
    trellis_run(f, rng, cx - hw + 60.0, cy, pz_top, 2 * hd - 700.0, 90.0)
    trellis_run(f, rng, cx + hw - 60.0, cy, pz_top, 2 * hd - 700.0, -90.0)
    # corner trees, flower beds along the side walls, benches facing the fountain
    for (tx, ty) in ((-hw + 420.0, -hd + 420.0), (hw - 420.0, -hd + 420.0),
                     (-hw + 420.0, hd - 420.0), (hw - 420.0, hd - 420.0)):
        garden_tree(f, rng, cx + tx, cy + ty, pz_top, rng.uniform(0.85, 1.1))
    flower_bed(f, rng, cx - hw + 480.0, cy, pz_top, 170.0, 1300.0)
    flower_bed(f, rng, cx + hw - 480.0, cy, pz_top, 170.0, 1300.0)
    stone_bench(f, cx - 700.0, cy - 350.0, pz_top, 0.0)
    stone_bench(f, cx + 700.0, cy - 350.0, pz_top, 180.0)
    build_string_lights(f, cx, cy, pz_top, hw, hd)
    for lx in (-hw + 500.0, hw - 500.0):  # lanterns on the north wall's court face
        f.b.box("wall_lantern", "lantern", cx + lx, cy + hd - 44.0, pz_top + 190.0, 14.0, 14.0, 24.0)
        f.b.box("wall_lantern_cap", "darkmetal", cx + lx, cy + hd - 44.0, pz_top + 204.0, 18.0, 18.0, 4.0)


FOOT = [0.0]  # terrace footing z, set per site (module-level so build_garden stays small)


# ------------------------------------------------------------------ one garden on one block
def try_block(b, clear, block, garden_name, bar_name, rng):
    """Try block interiors as a garden site. Returns the centre or None."""
    x0, x1, y0, y1 = CP.block(block)
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    gx, gd = hw + MARGIN, hd + MARGIN
    cands = [((x0 + x1) / 2.0, (y0 + y1) / 2.0)]
    for ox in (-1400.0, 1400.0):
        for oy in (-1100.0, 1100.0):
            cands.append(((x0 + x1) / 2.0 + ox, (y0 + y1) / 2.0 + oy))
    for (cx, cy) in cands:
        if not (x0 + 2000.0 <= cx - gx and cx + gx <= x1 - 2000.0
                and y0 + 2000.0 <= cy - gd and cy + gd <= y1 - 2000.0):
            continue  # keep 20 m to the block line: streets, sidewalks and lamps stay clear
        if keepout(cx - hw, cy - hd) or keepout(cx + hw, cy + hd) or keepout(cx, cy):
            continue
        pts = [(cx - hw, cy - hd), (cx + hw, cy - hd), (cx - hw, cy + hd), (cx + hw, cy + hd),
               (cx, cy), (cx - hw, cy), (cx + hw, cy), (cx, cy - hd), (cx, cy + hd)]
        zs = []
        for (qx, qy) in pts:
            if keepout(qx, qy):
                break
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
                              what=f"secret garden {block}"):
            continue
        local = Batch()
        snap = dict(COUNT)
        FOOT[0] = foot
        try:
            build_garden(local, rng, cx, cy, gz, garden_name, bar_name)
        except Exception as e:  # noqa: BLE001
            COUNT.clear()
            COUNT.update(snap)
            log(f"garden FAILED on {block}, nothing from it kept: {e}\n"
                f"{traceback.format_exc()[-1200:]}")
            return None
        clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 1600.0)
        b.merge(local)
        log(f"built {garden_name} on {block} at ({cx:.0f}, {cy:.0f}, terrace {gz:.0f})")
        return (cx, cy)
    log(f"skip {block}: no interior spot with room for a garden")
    return None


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

    for block in sorted(BLOCKS, key=CP.seed):
        if len(built) >= MAX_GARDENS:
            break
        rng = random.Random(CP.seed("psgwx-" + block))
        garden_name = GARDEN_NAMES[len(built) % len(GARDEN_NAMES)]
        bar_name = BAR_NAMES[len(built) % len(BAR_NAMES)]
        at = try_block(batch, clear, block, garden_name, bar_name, rng)
        if at is not None:
            built.append((block, at[0], at[1]))
    if not built:
        SKIPPED.append("downtown (nothing fitted)")
        log("downtown: no block had room for a garden")
    else:
        log(f"downtown: {len(built)} garden(s) placed")

    batch.flush()
    log(f"gardens built: {len(built)}/{MAX_GARDENS} " +
        (", ".join(f"{GARDEN_NAMES[i % len(GARDEN_NAMES)]} ({blk})"
                   for i, (blk, _, _) in enumerate(built)) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    if len(built) < 2:
        log(f"ERROR: only {len(built)} garden(s) built; job 754 asks for secret walled gardens "
            "downtown (every block was tried; see the skip lines above)")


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
