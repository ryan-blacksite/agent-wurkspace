"""par_tea_gardens: Japanese-style tea gardens in ring 2 and ring 3 parks (SWARM.md job 410 of the office swarm).

SWARM.md job table, row 410, word for word:
"| 410 | `par_tea_gardens` | Japanese-style tea gardens in ring 2 and ring 3 parks: raked gravel, a koi
pond, a stone bridge, a glass tea pavilion with a bar | `ptgx_` | `City/Paradise/TeaGardens` |  | open |"

SWARM.md, "Island evenings (406-415, Dec 13): add-only", the intro that governs this job, word for word:
"Still Ryan's utopia rule, in new places only. Additions only, your own prefix and folder, `city_clear.Clearance`
before every piece, stand on `clear.ground(x, y)`, and where that finds nothing usable, skip the spot and log it.
Invented names, no people, no real brands, no browns on furniture. Never build on Ryan's tower or inside another
job's footprint; skip and log instead. 406, 407, 408, 411 and 415 stay off the River Walk keep-out
(`rw_keepout.py`), shipping lanes, the port piers and the marina berths, and never cut a beach built by 318-323 or
a pier from 392. 409, 410 and 414 read blocks from `outskirts_plan.py` and stay off asphalt; 410 and 414 go in
parks, clear of the trails (370), the dome (380) and the canopy walks (381). 412 stays on open ground, 30 m or
more from any building. 413 keeps clear of the lookouts (373), the cliff bars (383) and the hot springs (395).
Every RULES.md pass holds (bug pass, cleanup pass, photoreal bar, cross-check by another AI family)."

What it builds (label prefix ptgx_, folder City/Paradise/TeaGardens; existing materials and
engine shapes only, no new assets, nothing hidden, nothing removed except its own prefix):
- Up to three Japanese tea gardens on empty flat block centres in ring 2 and ring 3 park districts, one per
  district at most, tried in order: gardens, wellness, campus, lakeside, oldtown, resort, estates, sports.
  A site is a 70 x 50 m walled garden, at least 5 m inside the block line (so never on asphalt), on dry
  traced land varying at most 250 cm, fully clear of every existing actor (which includes the trail / dome /
  canopy-walk jobs 370/380/381 wherever they stand), and clear of the River Walk keep-out. A district with
  no fitting block is logged and the next is tried; a garden that cannot be built is skipped whole, never
  half-built. Only block interiors from `outskirts_plan.py` are tried.
- Each garden: a pale stone perimeter wall with a gate and lit entry sign; a raked gravel
  field with parallel rake lines, feature boulders and moss; an elliptical koi pond (two-course stone rim,
  dark floor, still water, koi, lily pads, a lit stone lantern, a small cascade with a falling sheet and
  foam); a stone-banked stream running from the pond under an arched stone slab bridge with stone rails; a
  glass tea pavilion (stone platform, black posts, full glass walls with slim mullion bars, deep overhanging
  roof, bar counter with stools, back bar with lit bottle shelves, low tea tables with floor cushions,
  hanging paper lanterns, lit invented-name fascia); cloud-pruned pines, maples, bamboo screens, moss
  mounds, ferns, stone benches facing the water, stepping-stone paths, and warm lantern light. Repeated
  parts are instanced (one ISM actor per part); point lights cast no shadows and are capped, the rest of
  the night glow is emissive. No people, no real brands.

Run in the live editor (PC session only, after the ring 2 / ring 3 districts it sits between):
    py "Scripts/par_tea_gardens.py"
Log: par_tea_gardens.txt next to this script. Safe to re-run: it destroys every ptgx_ actor first (after
every reused asset path has been loaded, so a missing asset stops the run before anything is destroyed)
and then rebuilds the same gardens on the same blocks.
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

P = "ptgx_"
FOLDER = "City/Paradise/TeaGardens"

PD = "/Game/Bay/ParkDetail/"
BAY = "/Game/Bay/"
PLZ = "/Game/City/Plazas/"
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
# Existing materials only, first choice first. All paths verified under unreal/Content/.
MATS = {
    "grass": [RB + "M_RBT_Lawn", PD + "MI_ParkX_Grass"],
    "gravel": [BAY + "M_Bay_Sand"],
    "rakeline": [SF + "M_SF_Concrete"],
    "pave": [PD + "MI_ParkX_Pave"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "stone": [PLZ + "M_PLZ_Stone", RB + "M_RB_PathGranite"],
    "stonedark": [PLZ + "M_PLZ_StoneDark", PLZ + "M_PLZ_Black"],
    "palestone": [SF + "M_SF_PaleStone", PLZ + "M_PLZ_White"],
    "white": [PLZ + "M_PLZ_White"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "darkmetal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass", RB + "M_RB_Glass"],
    "water": [PLZ + "M_PLZ_Water", BAY + "M_Bay_Water"],
    "jet": [PLZ + "M_PLZ_Jet", PLZ + "M_PLZ_Glow"],
    "foam": [PLZ + "M_PLZ_White"],
    "glowsend": [SG + "M_SGN_GlowWarm"],
    "bulb": [LX + "M_Lifex_BulbWarm"],
    "lantern": [RB + "M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "shelfglow": [LX + "M_Lifex_ShelfGlow", SG + "M_SGN_GlowWarm"],
    "bottle": [SF + "M_SF_Bottle", SF + "M_SF_Glass"],
    "counterglow": [LX + "M_Lifex_CounterGlow", LX + "M_Lifex_BulbWarm"],
    "glow": [SG + "M_SGN_GlowWarm"],
    "soil": [PLZ + "M_PLZ_Soil", LX + "M_Lifex_Soil"],
    "moss": [PD + "MI_ParkX_Grass"],
    "leaf": [PD + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": [PD + "MI_ParkX_Leaf_lime"],
    "pine": [PD + "MI_ParkX_Leaf_shrub_a", PLZ + "M_PLZ_Shrub"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_b", PD + "MI_ParkX_Leaf_shrub_c"],
    "maple": [LX + "M_Lifex_FlowerRed", PD + "M_ParkX_Bloom"],
    "maplegold": [LX + "M_Lifex_FlowerGold", LX + "M_Lifex_Bloom"],
    "bloom": [PD + "M_ParkX_Bloom"],
    "flowerwhite": [LX + "M_Lifex_FlowerWhite"],
    "bark": [PD + "M_ParkX_Bark", PLZ + "M_PLZ_Trunk"],
    "bamboo": [PD + "MI_ParkX_Leaf_lime", PD + "MI_ParkX_Leaf_plane"],
    "planter": [SF + "M_SF_Planter", LX + "M_Lifex_PlanterStone"],
    "cushion_sage": [LX + "M_Lifex_UmbSage"],
    "cushion_navy": [LX + "M_Lifex_UmbNavy"],
    "cushion_cream": [LX + "M_Lifex_UmbCream"],
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

GARDEN_NAMES = ["STILL POND GARDEN", "MOSS AND MOON GARDEN", "THE QUIET PINE"]
PAVILION_NAMES = ["MIZU TEA BAR", "KOYO PAVILION", "STONE LANTERN TEA HOUSE"]
DISTRICT_ORDER = ["gardens", "wellness", "campus", "lakeside", "oldtown", "resort", "estates", "sports"]
SITE_W, SITE_D = 7000.0, 5000.0     # one garden's walled site, 70 x 50 m
FLAT_TOL = 250.0                    # max traced ground spread under a site (cm)
WATER_TOL = 5.0
MAX_GARDENS = 3
MAX_LIGHTS = 12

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


NO_SHADOW = ("glow", "bulb", "glass", "jet", "foam", "line", "bloom", "flower", "maple", "counter")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A garden builds into its own Batch, merged only
    when the whole garden succeeds.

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


# ------------------------------------------------------------------ garden layout (local cm, site 7000 x 5000)
POND_CX, POND_CY, POND_RX, POND_RY = -1400.0, 200.0, 650.0, 420.0
STREAM_Y, STREAM_HW = 200.0, 60.0          # stream centreline y and half width
STREAM_X0, STREAM_X1 = -850.0, 1500.0      # from inside the pond's east edge eastward
BRIDGE_X = 400.0
GRAVEL_X0, GRAVEL_X1 = 300.0, 3000.0
GRAVEL_YN0, GRAVEL_YN1 = 280.0, 1200.0     # north gravel panel (clear of the stream)
GRAVEL_YS0, GRAVEL_YS1 = -1200.0, 120.0    # south gravel panel
PAV_CX, PAV_CY = -300.0, 1700.0            # tea pavilion centre
PAV_W, PAV_D = 1000.0, 600.0


# ------------------------------------------------------------------ small parts
def boulder(f, rng, lx, ly, z0, s):
    """A half-buried irregular rock."""
    f.ell("boulder", rng.choice(("stone", "stonedark", "stone")), lx, ly, z0 + s * 0.28,
          s * rng.uniform(0.85, 1.2), s * rng.uniform(0.7, 1.05), s * rng.uniform(0.42, 0.62),
          yaw=rng.uniform(0.0, 360.0))
    bump("boulders")


def stone_lantern(f, rng, lx, ly, z0, s=1.0, lit=True):
    """A Japanese stone lantern (toro): base, stem, firebox with warm panes, cap and jewel."""
    f.cyl("toro_base", "stone", lx, ly, z0, z0 + 22.0 * s, 30.0 * s)
    f.cyl("toro_stem", "stone", lx, ly, z0 + 20.0 * s, z0 + 92.0 * s, 12.0 * s)
    f.box("toro_box", "stone", lx, ly, z0 + 92.0 * s, z0 + 132.0 * s, 44.0 * s, 44.0 * s)
    if lit:
        for dx, dy in ((22.5 * s, 0.0), (-22.5 * s, 0.0), (0.0, 22.5 * s), (0.0, -22.5 * s)):
            if dx:
                f.box("toro_pane", "lantern", lx + dx, ly + dy, z0 + 100.0 * s, z0 + 124.0 * s,
                      3.0, 20.0 * s)
            else:
                f.box("toro_pane", "lantern", lx + dx, ly + dy, z0 + 100.0 * s, z0 + 124.0 * s,
                      20.0 * s, 3.0)
            # NOTE: panes sit just proud of the firebox faces (box is 44 wide, panes at +-22.5).
        f.ell("toro_glow", "bulb", lx, ly, z0 + 112.0 * s, 8.0 * s, 8.0 * s, 8.0 * s)
    f.box("toro_cap", "stonedark", lx, ly, z0 + 132.0 * s, z0 + 150.0 * s, 64.0 * s, 64.0 * s)
    f.ell("toro_jewel", "stone", lx, ly, z0 + 158.0 * s, 8.0 * s, 8.0 * s, 10.0 * s)
    bump("stone lanterns")


def niwaki(f, rng, lx, ly, z0, s=1.0):
    """A cloud-pruned black pine: leaning trunk with bark plates and layered foliage pads."""
    lean = rng.uniform(0.0, 360.0)
    tx, ty = rel(0.0, 0.0, lean, 26.0 * s, 0.0)
    f.cyl("pine_trunk", "bark", lx, ly, z0 - 6.0, z0 + 150.0 * s, 16.0 * s)
    f.cyl("pine_limb", "bark", lx + tx, ly + ty, z0 + 130.0 * s, z0 + 210.0 * s, 9.0 * s)
    pads = [(0.0, 0.0, 215.0, 95.0, 80.0), (55.0, 30.0, 175.0, 70.0, 60.0), (-50.0, -25.0, 180.0, 62.0, 55.0)]
    for i, (dx, dy, hz, rx, ry) in enumerate(pads):
        px, py = rel(0.0, 0.0, lean, dx * s, 0.0)
        qx, qy = lx + tx * (0.4 + 0.2 * i) + px, ly + ty * (0.4 + 0.2 * i) + dy * s
        f.ell("pine_pad", "pine", qx, qy, z0 + hz * s, rx * s, ry * s, 16.0 * s,
              yaw=rng.uniform(0.0, 360.0))
        f.ell("pine_pad_top", "leaf2", qx, qy, z0 + (hz + 10.0) * s, rx * 0.7 * s, ry * 0.7 * s,
              10.0 * s, yaw=rng.uniform(0.0, 360.0))
    bump("pines")


def maple(f, rng, lx, ly, z0, s=1.0):
    """A Japanese maple: slim dark trunk and autumn foliage in red, gold and bloom."""
    f.cyl("maple_trunk", "bark", lx, ly, z0 - 4.0, z0 + 190.0 * s, 10.0 * s)
    f.cyl("maple_limb_a", "bark", lx, ly, z0 + 150.0 * s, z0 + 240.0 * s, 6.0 * s)
    blobs = [(0.0, 0.0, 260.0, 110.0), (70.0, 40.0, 220.0, 70.0), (-65.0, -30.0, 225.0, 66.0),
             (10.0, -60.0, 205.0, 55.0)]
    for dx, dy, hz, r in blobs:
        f.ell("maple_leaf", rng.choice(("maple", "maple", "maplegold", "bloom")),
              lx + dx * s, ly + dy * s, z0 + hz * s, r * s, r * 0.85 * s, r * 0.55 * s,
              yaw=rng.uniform(0.0, 360.0))
    for _ in range(10):      # fallen leaves on the moss below
        a = rng.uniform(0.0, 360.0)
        f.ell("fallen_leaf", rng.choice(("maple", "maplegold")), lx + math.cos(math.radians(a)) * rng.uniform(60.0, 190.0) * s,
              ly + math.sin(math.radians(a)) * rng.uniform(60.0, 190.0) * s, z0 + 3.0,
              rng.uniform(5.0, 9.0), rng.uniform(5.0, 9.0), 1.6)
    bump("maples")


def bamboo_clump(f, rng, lx, ly, z0, s=1.0, n=7):
    """A bamboo clump: thin green canes with small leaf tops."""
    for _ in range(n):
        a = rng.uniform(0.0, 360.0)
        dx, dy = rel(0.0, 0.0, a, rng.uniform(0.0, 40.0) * s, 0.0)
        h = rng.uniform(220.0, 380.0) * s
        f.cyl("bamboo_cane", "bamboo", lx + dx, ly + dy, z0 - 3.0, z0 + h, rng.uniform(2.2, 3.4))
        f.ell("bamboo_top", "bamboo", lx + dx, ly + dy, z0 + h - 12.0, rng.uniform(18.0, 28.0),
              rng.uniform(18.0, 28.0), rng.uniform(12.0, 18.0), yaw=a)
    bump("bamboo clumps")


def moss_mound(f, rng, lx, ly, z0, s=1.0):
    f.ell("moss", "moss", lx, ly, z0 + 2.0, rng.uniform(40.0, 80.0) * s,
          rng.uniform(35.0, 70.0) * s, rng.uniform(7.0, 13.0) * s, yaw=rng.uniform(0.0, 360.0))
    bump("moss mounds")


def fern_clump(f, rng, lx, ly, z0, s=1.0):
    for _ in range(4):
        a = rng.uniform(0.0, 360.0)
        dx, dy = rel(0.0, 0.0, a, rng.uniform(0.0, 20.0) * s, 0.0)
        f.ell("fern", rng.choice(("leaf", "leaf2", "pine")), lx + dx, ly + dy,
              z0 + rng.uniform(10.0, 22.0) * s, rng.uniform(16.0, 26.0) * s,
              rng.uniform(16.0, 26.0) * s, rng.uniform(8.0, 13.0) * s, yaw=a)
    bump("ferns")


def stone_bench(f, lx, ly, z0, yaw):
    """A stone garden bench facing local +x of its turn: two supports and a slab seat."""
    bf = f.sub(lx, ly, yaw, 0.0)
    for sy in (-70.0, 70.0):
        bf.box("bench_leg", "stonedark", 0.0, sy, z0, z0 + 42.0, 40.0, 30.0)
    bf.box("bench_seat", "palestone", 0.0, 0.0, z0 + 42.0, z0 + 54.0, 60.0, 190.0)
    bump("benches")


# ------------------------------------------------------------------ garden pieces
def build_platform(f, cx, cy, pz, foot, hw, hd):
    """The garden's stone-edged terrace: a body from below grade and a grass skin on top."""
    f.b.box("terrace_body", "stone", cx, cy, (foot + pz - 1.0) / 2.0, 2 * hw, 2 * hd, pz - 1.0 - foot)
    f.b.box("terrace_grass", "grass", cx, cy, pz + 1.0, 2 * hw, 2 * hd, 2.0)
    pz_top = pz + 2.0
    # stone kerb ring on the terrace edge (the south run leaves the gate gap x -250..250)
    for (lx, ly, sx, sy) in ((0.0, hd - 15.0, 2 * hw, 30.0),
                             (-hw + 15.0, 0.0, 30.0, 2 * hd),
                             (hw - 15.0, 0.0, 30.0, 2 * hd)):
        f.b.box("kerb", "kerb", cx + lx, cy + ly, pz_top + 11.0, sx, sy, 22.0)
    f.b.box("kerb_s_w", "kerb", cx + (-hw - 250.0) / 2.0, cy - hd + 15.0, pz_top + 11.0,
            hw - 250.0, 30.0, 22.0)
    f.b.box("kerb_s_e", "kerb", cx + (250.0 + hw) / 2.0, cy - hd + 15.0, pz_top + 11.0,
            hw - 250.0, 30.0, 22.0)
    return pz_top


def build_wall_gate(f, cx, cy, pz, hw, hd, name, rng):
    """The pale stone garden wall with a dark cap, and the entry gate with sign and lanterns."""
    wx0, wx1, wy0, wy1 = cx - hw + 60.0, cx + hw - 60.0, cy - hd + 60.0, cy + hd - 60.0
    for (x0, y0, x1, y1) in ((wx0, wy1 - 40.0, wx1, wy1), (wx0, wy0, wx1, wy0 + 40.0),
                             (wx0, wy0, wx0 + 40.0, wy1), (wx1 - 40.0, wy0, wx1, wy1)):
        mx, my = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        if y0 == wy0 and x1 - x0 > 500.0:
            # south wall in two runs, leaving the gate gap x -250..250
            for gx0, gx1 in ((wx0, cx - 250.0), (cx + 250.0, wx1)):
                gx = (gx0 + gx1) / 2.0
                f.b.box("wall", "palestone", gx, my, pz + 65.0, gx1 - gx0, 40.0, 130.0)
                f.b.box("wall_cap", "stonedark", gx, my, pz + 137.0, gx1 - gx0 + 8.0, 52.0, 14.0)
        else:
            if y1 - y0 < x1 - x0:
                capx, capy = (x1 - x0) + 8.0, y1 - y0
            else:
                capx, capy = x1 - x0, (y1 - y0) + 8.0
            f.b.box("wall", "palestone", mx, my, pz + 65.0, x1 - x0, y1 - y0, 130.0)
            f.b.box("wall_cap", "stonedark", mx, my, pz + 137.0, capx, capy, 14.0)
    # gate pillars and beam over the gap, sign facing the arriving visitor
    for gx in (cx - 250.0, cx + 250.0):
        f.b.box("gate_pillar", "stone", gx, wy0 + 20.0, pz + 130.0, 56.0, 56.0, 260.0)
        f.b.box("gate_cap", "stonedark", gx, wy0 + 20.0, pz + 269.0, 76.0, 76.0, 18.0)
        stone_lantern(f, rng, gx, wy0 + 130.0, pz, 0.8)
    f.b.box("gate_beam", "darkmetal", cx, wy0 + 20.0, pz + 268.0, 560.0, 20.0, 20.0)
    f.b.box("gate_sign", "black", cx, wy0 + 20.0, pz + 201.0, 300.0, 10.0, 50.0)
    f.b.text("gate_name", name, cx, wy0 + 13.0, pz + 201.0, -90.0, 26.0, (255, 244, 224))
    f.b.box("gate_step", "stone", cx, wy0 + 20.0, pz + 0.5, 500.0, 120.0, 5.0)
    bump("gates")


def build_gravel(f, rng, cx, cy, pz):
    """The raked gravel field in two panels round the stream, with rake lines and boulders."""
    for (gy0, gy1) in ((GRAVEL_YN0, GRAVEL_YN1), (GRAVEL_YS0, GRAVEL_YS1)):
        gx, gw = (GRAVEL_X0 + GRAVEL_X1) / 2.0, GRAVEL_X1 - GRAVEL_X0
        gy, gd = (gy0 + gy1) / 2.0, gy1 - gy0
        f.b.box("gravel_bed", "gravel", cx + gx, cy + gy, pz + 4.0, gw, gd, 8.0)
        gt = pz + 8.0
        y = gy0 + 20.0
        while y <= gy1 - 10.0:      # rake lines along x, 3 cm wide, tops 1.2 cm proud
            f.b.box("rake_line", "rakeline", cx + gx, cy + y, gt + 0.6, gw - 60.0, 3.0, 1.2)
            y += 30.0
            bump("rake lines")
        # edging stones along the panel's outer rim
        n = max(3, int(gw / 220.0))
        for i in range(n):
            ex = GRAVEL_X0 + 60.0 + (gw - 120.0) * i / max(1, n - 1)
            for ey in (gy0 + 24.0, gy1 - 24.0):
                f.b.ell("gravel_edge", "stone", cx + ex, cy + ey, gt + 2.0,
                        rng.uniform(14.0, 22.0), rng.uniform(12.0, 20.0), rng.uniform(5.0, 8.0),
                        yaw=rng.uniform(0.0, 360.0))
    # three feature boulders on the gravel with moss at their feet
    for (bx, by, s) in ((900.0, 800.0, 70.0), (2200.0, -600.0, 95.0), (1500.0, -300.0, 55.0)):
        boulder(f, rng, cx + bx, cy + by, pz + 8.0, s)
        moss_mound(f, rng, cx + bx + s * 0.9, cy + by + s * 0.4, pz + 8.0, 0.9)


def build_pond(f, rng, cx, cy, pz):
    """The koi pond: two-course elliptical stone rim, dark floor, still water, koi, lilies,
    a lit stone lantern and a small cascade at the west end."""
    px, py = cx + POND_CX, cy + POND_CY
    pf = Frame(f.b, px, py, pz, 0.0)
    n = 28
    ring = [(math.cos(math.radians(k * 360.0 / n)) * POND_RX,
             math.sin(math.radians(k * 360.0 / n)) * POND_RY) for k in range(n)]
    def outlet(mx, my):
        """True when a rim segment midpoint is at the stream outlet (due east): the rim stays
        open there so the pond visibly feeds the stream."""
        return abs(math.atan2(my / POND_RY, mx / POND_RX)) < 0.17

    for k in range(n):
        x0, y0 = ring[k]
        x1, y1 = ring[(k + 1) % n]
        x, y = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        if outlet(x, y):
            continue
        yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
        seg = math.hypot(x1 - x0, y1 - y0)
        pf.boxc("pond_rim", "stone", x, y, 4.0, seg + 6.0, 60.0, 34.0, yaw=yaw)
    for k in range(n):      # cap course, half a segment round so joints do not line up
        x0, y0 = ring[k]
        x1, y1 = ring[(k + 1) % n]
        x, y = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        if outlet(x, y):
            continue
        yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
        seg = math.hypot(x1 - x0, y1 - y0)
        pf.boxc("pond_cap", "palestone", x, y, 24.0, seg + 6.0, 72.0, 12.0, yaw=yaw)
    # outlet stones flanking the stream mouth
    boulder(pf, rng, POND_RX - 60.0, 105.0, 0.0, 42.0)
    boulder(pf, rng, POND_RX - 60.0, -105.0, 0.0, 38.0)
    pf.ell("pond_floor", "stonedark", 0.0, 0.0, 2.0, POND_RX - 30.0, POND_RY - 30.0, 4.0)
    pf.ell("pond_water", "water", 0.0, 0.0, 14.0, POND_RX - 40.0, POND_RY - 40.0, 2.5)
    for _ in range(10):     # koi in white, red and gold
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(0.15, 0.62)
        kx = math.cos(a) * (POND_RX - 110.0) * rr
        ky = math.sin(a) * (POND_RY - 90.0) * rr
        mk = rng.choice(("flowerwhite", "maple", "maplegold"))
        pf.ell("koi", mk, kx, ky, 17.0, rng.uniform(11.0, 15.0), rng.uniform(4.0, 5.5), 2.0, yaw=a)
        tx, ty = rel(kx, ky, a + 180.0, 11.0, 0.0)
        pf.ell("koi_tail", mk, tx, ty, 17.0, 6.0, 3.0, 1.5, yaw=a)
    for _ in range(7):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(0.25, 0.7)
        lx = math.cos(a) * (POND_RX - 100.0) * rr
        ly = math.sin(a) * (POND_RY - 80.0) * rr
        pf.cyl("lily", "leaf2", lx, ly, 17.0, 19.0, rng.uniform(10.0, 20.0))
        if rng.random() < 0.4:
            pf.ell("lotus", "flowerwhite", lx + 4.0, ly + 2.0, 22.0, 5.0, 5.0, 4.0)
    # cascade at the west end: stacked stones, a falling sheet and foam
    for (bx, by, bz, s) in ((-POND_RX - 40.0, -60.0, 0.0, 70.0), (-POND_RX - 70.0, 40.0, 30.0, 60.0),
                            (-POND_RX - 50.0, 0.0, 70.0, 55.0)):
        boulder(pf, rng, bx, by, bz, s)
    pf.box("fall_sheet", "water", -POND_RX + 30.0, 0.0, 16.0, 96.0, 3.0, 46.0)
    pf.box("fall_streak", "jet", -POND_RX + 33.0, 0.0, 24.0, 88.0, 2.0, 14.0)
    for _ in range(6):
        pf.ell("foam", "foam", -POND_RX + rng.uniform(25.0, 60.0), rng.uniform(-28.0, 28.0),
               19.0 + rng.uniform(0.0, 3.0), rng.uniform(6.0, 13.0), rng.uniform(6.0, 11.0), 2.8)
    stone_lantern(pf, rng, POND_RX * 0.45, -POND_RY - 70.0, 0.0, 1.0)
    pf.light("pond_glow", 0.0, 0.0, 60.0, 260.0, 900.0, (190, 225, 255))
    bump("koi ponds")


def build_stream_bridge(f, rng, cx, cy, pz):
    """The stone-banked stream from the pond eastward, crossed by an arched slab bridge."""
    mx = cx + (STREAM_X0 + STREAM_X1) / 2.0
    my = cy + STREAM_Y
    slen = STREAM_X1 - STREAM_X0
    f.b.box("stream_bed", "stonedark", mx, my, pz - 7.0, slen, 150.0, 14.0)
    f.b.box("stream_water", "water", mx, my, pz + 1.75, slen, 120.0, 3.5)
    n = max(4, int(slen / 160.0))
    for i in range(n):
        bx = STREAM_X0 + 80.0 + (slen - 160.0) * i / max(1, n - 1)
        for sy in (-1.0, 1.0):
            f.b.ell("stream_bank", "stone", cx + bx, my + sy * 88.0, pz + 2.0,
                    rng.uniform(20.0, 34.0), rng.uniform(16.0, 26.0), rng.uniform(7.0, 12.0),
                    yaw=rng.uniform(0.0, 360.0))
    # arched bridge at BRIDGE_X: seven slabs rising 26 cm, stone rails both sides.
    # Slabs run along x and slope along y, so the arc tilt is a roll (about x), not a yaw.
    bx = cx + BRIDGE_X
    for k in range(7):
        t = k / 6.0
        py = my - 105.0 + t * 210.0
        rise = 26.0 * math.sin(math.pi * t)
        slab_roll = math.degrees(math.atan2(26.0 * math.pi * math.cos(math.pi * t), 210.0))
        f.b.box("bridge_slab", "palestone", bx, py, pz + 13.0 + rise, 170.0, 36.0, 10.0,
                yaw=0.0, pitch=0.0, roll=slab_roll)
    for sy in (-1.0, 1.0):
        ry = my + sy * 78.0      # rails stand on the slab edges, never in the water
        for k in range(4):
            t = k / 3.0
            py = my - 105.0 + t * 210.0
            rise = 26.0 * math.sin(math.pi * t)
            f.b.box("bridge_post", "stonedark", bx, ry, pz + 48.0 + rise, 10.0, 10.0, 60.0)
        for k in range(3):
            ta, tb = k / 3.0, (k + 1) / 3.0
            ay = my - 105.0 + ta * 210.0
            byy = my - 105.0 + tb * 210.0
            az = pz + 80.0 + 26.0 * math.sin(math.pi * ta)
            bz = pz + 80.0 + 26.0 * math.sin(math.pi * tb)
            seg = math.hypot(byy - ay, bz - az) or 1.0
            # the rail runs along y and slopes in z: that tilt is a roll (about x)
            rail_roll = math.degrees(math.atan2(bz - az, byy - ay))
            f.b.box("bridge_rail", "stonedark", bx, ry, (az + bz) / 2.0, 8.0, seg, 8.0,
                    yaw=0.0, pitch=0.0, roll=rail_roll)
    for sy in (-1.0, 1.0):
        f.b.box("bridge_abut", "stone", bx, my + sy * 130.0, pz + 3.0, 200.0, 60.0, 14.0)
    bump("bridges")


def build_pavilion(f, rng, cx, cy, pz, pav_name):
    """The glass tea pavilion with a bar: stone platform, black posts, full glass walls with slim
    mullion bars (perimeter bars, never solid panels over the glass), overhanging roof, bar counter
    with stools, back bar with lit bottle shelves, tea tables with cushions, paper lanterns."""
    px, py = cx + PAV_CX, cy + PAV_CY
    hw, hd = PAV_W / 2.0, PAV_D / 2.0
    pf = Frame(f.b, px, py, pz, 0.0)
    pf.box("pav_platform", "stone", 0.0, 0.0, -30.0, 6.0, PAV_W + 120.0, PAV_D + 120.0)
    pf.box("pav_floor", "palestone", 0.0, 0.0, 6.0, 10.0, PAV_W + 40.0, PAV_D + 40.0)
    ft = 10.0
    # deck to the south with two stone stools facing the pond
    pf.box("pav_deck", "pave", 0.0, -(hd + 130.0), -4.0, 4.0, PAV_W - 100.0, 200.0)
    for sx in (-160.0, 160.0):
        pf.box("pav_deck_stool", "stonedark", sx, -(hd + 130.0), 2.0, 44.0, 46.0, 46.0)
    # posts: corners and mid-spans, glass between them
    for gx in (-hw, -hw / 2.0, 0.0, hw / 2.0, hw):
        for gy in (-hd, hd):
            pf.box("pav_post", "black", gx, gy, ft, ft + 260.0, 14.0, 14.0)
    for gy in (-hd, hd):
        pf.box("pav_sill", "darkmetal", 0.0, gy, ft, ft + 10.0, PAV_W, 8.0)
        pf.box("pav_head", "darkmetal", 0.0, gy, ft + 250.0, ft + 260.0, PAV_W, 8.0)
        x = -hw + 62.5
        while x < hw - 30.0:      # slim vertical mullions, glass set 2 cm inside the bars
            pf.box("pav_mullion", "darkmetal", x, gy, ft + 10.0, ft + 250.0, 6.0, 6.0)
            x += 125.0
        if gy < 0:
            # the south centre bay is the open entry: glass in two runs, never over the door
            for gx0, gx1 in ((-hw + 4.0, -65.0), (65.0, hw - 4.0)):
                pf.box("pav_glass_s", "glass", (gx0 + gx1) / 2.0, gy + 2.0, ft + 10.0, ft + 250.0,
                       gx1 - gx0, 2.0)
        else:
            pf.box("pav_glass_n", "glass", 0.0, gy - 2.0, ft + 10.0, ft + 250.0, PAV_W - 8.0, 2.0)
    for gx in (-hw, hw):
        pf.box("pav_sill_e", "darkmetal", gx, 0.0, ft, ft + 10.0, 8.0, PAV_D)
        pf.box("pav_head_e", "darkmetal", gx, 0.0, ft + 250.0, ft + 260.0, 8.0, PAV_D)
        pf.box("pav_glass_e", "glass", gx + (2.0 if gx < 0 else -2.0), 0.0, ft + 10.0, ft + 250.0,
               2.0, PAV_D - 8.0)
    # the south face centre bay is the open entry (no glass there)
    pf.box("pav_entry_open", "glass", 0.0, -hd - 2.0, ft + 200.0, ft + 250.0, 125.0, 2.0)
    # roof: thin slab with a deep overhang, dark fascia, warm underglow strips
    pf.box("pav_roof", "concrete", 0.0, 0.0, ft + 260.0, ft + 278.0, PAV_W + 220.0, PAV_D + 220.0)
    pf.box("pav_fascia", "black", 0.0, 0.0, ft + 244.0, ft + 260.0, PAV_W + 200.0, PAV_D + 200.0)
    f.b.box("pav_glowstrip_n", "glow", px, py - hd + 4.0, pz + ft + 242.0, PAV_W - 60.0, 3.0, 4.0)
    f.b.box("pav_glowstrip_s", "glow", px, py + hd - 4.0, pz + ft + 242.0, PAV_W - 60.0, 3.0, 4.0)
    # bar counter along the north wall
    pf.box("bar_body", "stonedark", 0.0, hd - 90.0, ft, ft + 96.0, 420.0, 60.0)
    pf.box("bar_top", "palestone", 0.0, hd - 90.0, ft + 96.0, ft + 104.0, 440.0, 76.0)
    pf.box("bar_rail", "brass", 0.0, hd - 52.0, ft + 20.0, ft + 26.0, 400.0, 5.0)
    for k in range(3):
        sx = -120.0 + k * 120.0
        pf.cyl("bar_tap", "brass", -60.0 + k * 60.0, hd - 90.0, ft + 104.0, ft + 142.0, 2.6)
        pf.cyl("bar_seat", "darkmetal", sx, hd - 200.0, ft + 44.0, ft + 52.0, 19.0)
        pf.cyl("bar_pole", "black", sx, hd - 200.0, ft, ft + 46.0, 3.0)
        pf.cyl("bar_base", "black", sx, hd - 200.0, ft, ft + 4.0, 20.0)
    pf.cyl("bar_candle", "lantern", 120.0, hd - 90.0, ft + 104.0, ft + 116.0, 4.0)
    # back bar: dark panel, foliage backing, two glass shelves with lit bottles and a glow strip
    pf.box("back_panel", "black", 0.0, hd - 28.0, ft, ft + 220.0, 440.0, 10.0)
    pf.box("back_green", "leaf", 0.0, hd - 22.0, ft + 30.0, ft + 210.0, 420.0, 3.0)
    for k in range(2):
        sz = ft + 80.0 + k * 60.0
        pf.box("back_shelf", "glass", 0.0, hd - 48.0, sz, sz + 4.0, 400.0, 30.0)
        pf.box("back_glow", "shelfglow", 0.0, hd - 40.0, sz + 4.5, sz + 6.0, 390.0, 20.0)
        for j in range(7):
            bx = -165.0 + j * 55.0 + rng.uniform(-5.0, 5.0)
            bh = rng.uniform(16.0, 26.0)
            pf.cyl("bottle", rng.choice(("bottle", "glass", "glow", "maplegold")), bx, hd - 48.0,
                   sz + 4.0, sz + 4.0 + bh, rng.uniform(3.0, 4.2))
    # tea tables with floor cushions
    for (tx, ty) in ((-230.0, -60.0), (230.0, -40.0)):
        pf.box("tea_table", "stonedark", tx, ty, ft, ft + 34.0, 130.0, 80.0)
        pf.box("tea_top", "palestone", tx, ty, ft + 34.0, ft + 38.0, 140.0, 90.0)
        pf.cyl("tea_pot", "black", tx - 20.0, ty, ft + 38.0, ft + 52.0, 7.0)
        pf.cyl("tea_cup_a", "cushion_cream", tx + 25.0, ty - 12.0, ft + 38.0, ft + 44.0, 4.0)
        pf.cyl("tea_cup_b", "cushion_cream", tx + 25.0, ty + 14.0, ft + 38.0, ft + 44.0, 4.0)
        for i, (ox, oy) in enumerate(((-95.0, 0.0), (95.0, 0.0), (0.0, -70.0), (0.0, 70.0))):
            pf.box("cushion", ("cushion_sage", "cushion_navy", "cushion_cream")[i % 3],
                   tx + ox, ty + oy, ft, ft + 12.0, 52.0, 52.0)
    # paper lanterns hanging from the roof
    for lx in (-260.0, 0.0, 260.0):
        pf.cyl("paper_cord", "black", lx, 0.0, ft + 200.0, ft + 260.0, 1.0)
        pf.cyl("paper_cap", "black", lx, 0.0, ft + 190.0, ft + 200.0, 9.0)
        pf.ell("paper_lantern", "lantern", lx, 0.0, ft + 176.0, 12.0, 12.0, 15.0)
        pf.cyl("paper_base", "black", lx, 0.0, ft + 158.0, ft + 162.0, 7.0)
    # lit fascia name over the entry, facing out over the deck
    pf.box("pav_sign_panel", "black", 0.0, -hd - 6.0, ft + 196.0, ft + 244.0, 420.0, 8.0)
    pf.text("pav_name", pav_name, 0.0, -hd - 12.0, ft + 220.0, 24.0, (255, 244, 224), yaw=-90.0)
    pf.light("pav_light", 0.0, 0.0, ft + 190.0, 420.0, 1000.0, (255, 205, 150))
    bump("tea pavilions")


def build_planting_paths(f, rng, cx, cy, pz):
    """Pines, maples, bamboo screens, moss, ferns, benches and stepping-stone paths."""
    niwaki(f, rng, cx - 2600.0, cy + 1500.0, pz, 1.1)
    niwaki(f, rng, cx + 2400.0, cy + 1650.0, pz, 0.9)
    maple(f, rng, cx - 2500.0, cy - 1500.0, pz, 1.0)
    maple(f, rng, cx + 2650.0, cy - 1100.0, pz, 0.85)
    maple(f, rng, cx + 1500.0, cy + 1750.0, pz, 0.75)
    for i in range(9):        # bamboo screen along the north wall, clear of the pavilion
        bx = cx - 2800.0 + i * 700.0 + rng.uniform(-60.0, 60.0)
        if abs(bx - (cx + PAV_CX)) < 750.0:
            continue
        bamboo_clump(f, rng, bx, cy + 2180.0, pz, 0.9)
    for i in range(5):        # bamboo along the west wall
        bamboo_clump(f, rng, cx - 3050.0, cy - 1500.0 + i * 700.0, pz, 0.85)
    for _ in range(8):
        mx, my = cx + rng.uniform(-3000.0, 3000.0), cy + rng.uniform(-1900.0, 1900.0)
        # keep moss off the pond water, the stream and the pavilion floor
        dx, dy = (mx - (cx + POND_CX)) / (POND_RX + 80.0), (my - (cy + POND_CY)) / (POND_RY + 80.0)
        if dx * dx + dy * dy < 1.0:
            continue
        if abs(mx - (cx + PAV_CX)) < PAV_W / 2.0 + 140.0 and abs(my - (cy + PAV_CY)) < PAV_D / 2.0 + 140.0:
            continue
        if STREAM_X0 - 40.0 < mx - cx < STREAM_X1 + 40.0 and abs(my - (cy + STREAM_Y)) < 150.0:
            continue
        moss_mound(f, rng, mx, my, pz, rng.uniform(0.7, 1.2))
    for (fx, fy) in ((-2200.0, -300.0), (-600.0, 900.0), (1200.0, 1500.0), (2600.0, 500.0),
                     (600.0, -1700.0), (-1800.0, -1800.0)):
        fern_clump(f, rng, cx + fx, cy + fy, pz, rng.uniform(0.8, 1.2))
    stone_bench(f, cx - 1400.0, cy - 750.0, pz, 90.0)      # facing the pond to the north
    stone_bench(f, cx + 1100.0, cy + 700.0, pz, 190.0)     # facing pond and bridge
    stone_lantern(f, rng, cx + 400.0, cy - 260.0, pz, 0.9)
    stone_lantern(f, rng, cx - 2400.0, cy + 800.0, pz, 1.0)
    f.light("garden_light_a", cx - 1400.0, cy + 200.0, pz + 120.0, 200.0, 800.0, (255, 210, 160))
    # stepping-stone runs: gate -> bridge -> pavilion deck, plus a spur round the pond's
    # west side ending at the viewpoint by the cascade. Stones every ~70 cm so they read as
    # a path; none on the bridge deck (it covers that stretch) or in the open stream water.
    def stepping_run(pts):
        for i in range(len(pts) - 1):
            ax, ay = pts[i]
            bx, by = pts[i + 1]
            seg = math.hypot(bx - ax, by - ay)
            for k in range(max(1, int(seg / 70.0))):
                t = (k + 0.5) / max(1, int(seg / 70.0))
                sx = ax + (bx - ax) * t + rng.uniform(-8.0, 8.0)
                sy = ay + (by - ay) * t + rng.uniform(-8.0, 8.0)
                if 280.0 < sx < 520.0 and 80.0 < sy < 320.0:
                    continue      # the bridge deck covers this spot
                if -860.0 < sx < 1510.0 and 130.0 < sy < 270.0:
                    continue      # open stream water, crossed by the bridge
                f.b.cyl("stepping", "palestone", cx + sx, cy + sy, pz + 4.0, 8.0,
                        rng.uniform(34.0, 46.0), yaw=rng.uniform(0.0, 360.0))
                bump("stepping stones")

    stepping_run([(0.0, -2300.0), (0.0, -1600.0), (0.0, -900.0), (200.0, -500.0), (400.0, -200.0),
                  (400.0, 340.0), (200.0, 700.0), (-100.0, 1000.0), (-300.0, 1280.0)])
    stepping_run([(0.0, -900.0), (-350.0, -550.0), (-700.0, -100.0), (-800.0, -450.0),
                  (-1400.0, -600.0), (-2000.0, -450.0), (-2250.0, -50.0)])


# ------------------------------------------------------------------ one garden on one block
def try_block(b, clear, block, district, garden_name, pav_name, rng):
    """Try the block's centre as a tea garden site. Returns the centre or None."""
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
    if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 900.0,
                          what=f"tea garden {block} ({district})"):
        return None
    local = Batch()
    snap = dict(COUNT)
    try:
        f = Frame(local, 0.0, 0.0, 0.0)
        pz = build_platform(f, cx, cy, gz, foot, hw, hd)
        build_wall_gate(f, cx, cy, pz, hw, hd, garden_name, rng)
        build_gravel(f, rng, cx, cy, pz)
        build_pond(f, rng, cx, cy, pz)
        build_stream_bridge(f, rng, cx, cy, pz)
        build_pavilion(f, rng, cx, cy, pz, pav_name)
        build_planting_paths(f, rng, cx, cy, pz)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"garden FAILED on {block} ({district}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 900.0)
    b.merge(local)
    log(f"built {garden_name} on {block} ({district}) at ({cx:.0f}, {cy:.0f}, terrace {pz:.0f})")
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
        if len(built) >= MAX_GARDENS:
            break
        try:
            blocks = OP.district_blocks(district)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            SKIPPED.append(f"{district} (no blocks)")
            continue
        placed_here = False
        for block in sorted(blocks, key=OP.seed):
            rng = random.Random(OP.seed("ptgx-" + block))
            garden_name = GARDEN_NAMES[len(built) % len(GARDEN_NAMES)]
            pav_name = PAVILION_NAMES[len(built) % len(PAVILION_NAMES)]
            at = try_block(batch, clear, block, district, garden_name, pav_name, rng)
            if at is not None:
                built.append((district, block, at[0], at[1]))
                placed_here = True
                break
        if not placed_here:
            SKIPPED.append(f"{district} (nothing fitted)")
            log(f"{district}: no block had room for a garden")
        else:
            log(f"{district}: garden placed ({len(built)}/{MAX_GARDENS})")

    batch.flush()
    log(f"gardens built: {len(built)}/{MAX_GARDENS} " +
        (", ".join(f"{GARDEN_NAMES[i % len(GARDEN_NAMES)]} ({d} {blk})"
                   for i, (d, blk, _, _) in enumerate(built)) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    if len(built) < 2:
        log(f"ERROR: only {len(built)} garden(s) built; job 410 asks for tea gardens in ring 2 and ring 3 "
            "parks (every district was tried; see the skip lines above)")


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
