"""par_garden_tea_houses: garden tea houses by the ponds (SWARM.md job 837).

SWARM.md job table, row 837, word for word:
"| 837 | `par_garden_tea_houses` | Garden tea houses by the ponds: glass and stone tea pavilions with
water lilies, stepping stones and benches | `pgthx_` | `City/Paradise/TeaHouses` |  | open |"

SWARM.md, "### Passes on 752-789 and paradise layer 8 (797-837, Dec 13)", the part that governs
this job, word for word (818-837): "818-837 are add-only hangouts for every family, with the same
rules as 739-758: own prefix and folder, `city_clear.Clearance` before every piece, stand on
`clear.ground(x, y)`, skip and log where that finds nothing, invented names, no people, no real
brands, no browns on furniture, never Ryan's tower, clear of every earlier job's pieces. The
rideable ones (819 wave rider park, 821 sky trams, 826 resort river rapids, 834 dune buggy park)
must be usable by the user. Anything in the bay stays clear of every boat lane. Every RULES.md
pass holds. No final pass."

Governing look (City build-out / Outside cleanup, read in full): additions only, every spot checked
with city_clear.Clearance, real proportions, whites/greys/glass/dark metal, stone, no browns on
anything new, invented names, no people. The Dec 13 utopia rule applies: this job only ADDS quiet
places to hang out (tea pavilions with benches facing the water) on top of what is built.

What it builds (label prefix pgthx_, folder City/Paradise/TeaHouses; existing materials and engine
shapes only, no new assets, nothing hidden, nothing removed except its own prefix):
- Up to three small garden tea-house sites, one per district at most, tried in order: gardens,
  wellness, lakeside, campus, estates, oldtown, resort, sports. Each site is a 46 x 36 m stone
  terrace on dry traced land (ground spread at most 250 cm, at least 5 m inside the block line so
  never on asphalt, clear of the River Walk keep-out), carrying:
  - an elliptical pond built as part of the site (two-course stone rim with a gap at the east
    inflow, dark pond floor, still water) with water lilies sitting on the water's top surface,
    lotus buds, koi just breaking the surface, a lit stone lantern on the bank and a small inflow
    of stacked stones with a falling sheet and foam at the east edge;
  - stepping stones across the pond's south water (single stone posts rising from the pond floor
    through the water, tops clear of the surface, in an arc joining the land paths on both banks),
    plus a land stepping-stone path from the south entry, past a bench facing the pond, to the
    tea-house deck;
  - a glass and stone tea house facing the pond: stone platform and floor, stone kneewalls, black
    posts and slim dark mullions, full glass on all four sides with the west centre bay open as the
    entry (glass header only over it), a deep-overhanging dark fascia and concrete roof slab with
    warm underglow strips, a lit invented-name sign over the entry facing the pond, and inside a
    back counter with stools and a brass rail, a back-bar cabinet with lit bottle shelves, two low
    tea tables with floor cushions, teapots and cups, and three hanging paper lanterns;
  - stone benches facing the water (east bank and south bank), a deck west of the house with two
    stone stools facing the pond, clipped shrubs in stone planters, a cloud pine, a maple, a bamboo
    screen along the north edge, moss mounds, ferns, a raked gravel patch with boulders in the
    south-east corner, bollard path lights and a low entry sign facing the arriving visitor.
  Repeated parts are instanced (one ISM actor per part); point lights cast no shadows and are
  capped at 9 (house interior, pond lantern and entry per site), the rest of the glow is emissive.
  No people, no real brands, no browns (pale stone, white concrete, granite-dark stone, black and
  brushed steel, brass only as small taps/rails, green planting, warm light).

Where (found at run time, nothing guessed in advance): candidate centres are each tried block's
centre and four quadrant offsets, inside `outskirts_plan.py` blocks only. A candidate must pass, in
order: inside the block line with the site margin, outside the River Walk keep-out at the centre
and site corners, dry traced ground at nine sample points (water or no ground fails), ground spread
at most 250 cm, and a real clear footprint (city_clear.Clearance, which also keeps every earlier
job's pieces untouched: the scan covers all actors whatever their prefix). A district with no
fitting spot is logged and the next is tried; a site that cannot be built whole is skipped whole,
never half-built. Nothing is built in the bay, so no boat lane is touched.

Run in the live editor (PC session only):
    py "Scripts/par_garden_tea_houses.py"
Log: par_garden_tea_houses.txt next to this script. Never saves. Safe to re-run: every existing
material path is loaded and verified first (a missing asset stops the run before anything is
destroyed), then every pgthx_ actor is destroyed and the sites are rebuilt on the same blocks.
Units are cm, z is up. Model: Muse Ember 1.1 Free.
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

P = "pgthx_"
FOLDER = "City/Paradise/TeaHouses"

PD = "/Game/Bay/ParkDetail/"
BAY = "/Game/Bay/"
PLZ = "/Game/City/Plazas/"
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
# Existing materials only, first choice first. All paths verified under unreal/Content/ on this branch.
MATS = {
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
    "glow": [SG + "M_SGN_GlowWarm"],
    "bulb": [LX + "M_Lifex_BulbWarm"],
    "lantern": [RB + "M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "shelfglow": [LX + "M_Lifex_ShelfGlow", SG + "M_SGN_GlowWarm"],
    "bottle": [SF + "M_SF_Bottle", SF + "M_SF_Glass"],
    "soil": [PLZ + "M_PLZ_Soil", LX + "M_Lifex_Soil"],
    "moss": [PD + "MI_ParkX_Grass"],
    "grass": [PD + "MI_ParkX_Grass", RB + "M_RBT_Lawn"],
    "leaf": [PD + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": [PD + "MI_ParkX_Leaf_lime"],
    "pine": [PD + "MI_ParkX_Leaf_shrub_a", PLZ + "M_PLZ_Shrub"],
    "maple": [LX + "M_Lifex_FlowerRed", PD + "M_ParkX_Bloom"],
    "maplegold": [LX + "M_Lifex_FlowerGold", LX + "M_Lifex_Bloom"],
    "flowerwhite": [LX + "M_Lifex_FlowerWhite"],
    "flowerpink": [PD + "M_ParkX_Bloom"],
    "bark": [PD + "M_ParkX_Bark", PLZ + "M_PLZ_Trunk"],
    "bamboo": [PD + "MI_ParkX_Leaf_lime", PD + "MI_ParkX_Leaf_plane"],
    "planter": [SF + "M_SF_Planter", LX + "M_Lifex_PlanterStone"],
    "cushion_sage": [LX + "M_Lifex_UmbSage"],
    "cushion_navy": [LX + "M_Lifex_UmbNavy"],
    "cushion_cream": [LX + "M_Lifex_UmbCream"],
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

HOUSE_NAMES = ["LILY POND TEA", "HERON TEA HOUSE", "MOON POND TEA"]
ENTRY_NAMES = ["THE LILY POND", "HERON POND GARDEN", "MOON POND GARDEN"]
DISTRICT_ORDER = ["gardens", "wellness", "lakeside", "campus", "estates", "oldtown", "resort", "sports"]
SITE_W, SITE_D = 4600.0, 3600.0     # one terrace, 46 x 36 m
FLAT_TOL = 250.0                    # max traced ground spread under a site (cm)
WATER_TOL = 5.0
MAX_SITES = 3
MAX_LIGHTS = 9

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


NO_SHADOW = ("glow", "bulb", "glass", "jet", "foam", "lantern", "line", "bloom", "flower",
             "maple", "counter", "shelf")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A site builds into its own Batch, merged only
    when the whole site succeeds.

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

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 160)):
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


# ------------------------------------------------------------------ site layout (local cm, site 4600 x 3600)
POND_CX, POND_CY, POND_RX, POND_RY = -1050.0, -250.0, 850.0, 560.0
WATER_TOP = 16.5                    # pond water top, cm over the terrace top (ell centre 14, rz 2.5)
HOUSE_CX, HOUSE_CY = 1250.0, 350.0  # tea house centre; its west face looks over the pond
GRAVEL_X0, GRAVEL_X1 = 850.0, 2150.0
GRAVEL_Y0, GRAVEL_Y1 = -1700.0, -750.0


def in_pond(lx, ly, grow=0.0):
    """True when local (lx, ly) is inside the pond ellipse, grown by `grow` cm."""
    dx = (lx - POND_CX) / (POND_RX + grow)
    dy = (ly - POND_CY) / (POND_RY + grow)
    return dx * dx + dy * dy < 1.0


def in_house(lx, ly, grow=0.0):
    return abs(lx - HOUSE_CX) < 340.0 + grow and abs(ly - HOUSE_CY) < 560.0 + grow


# ------------------------------------------------------------------ small parts
def boulder(f, rng, lx, ly, z0, s):
    """A half-buried irregular rock standing on z0."""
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
        f.ell("toro_glow", "bulb", lx, ly, z0 + 112.0 * s, 8.0 * s, 8.0 * s, 8.0 * s)
    f.box("toro_cap", "stonedark", lx, ly, z0 + 132.0 * s, z0 + 150.0 * s, 64.0 * s, 64.0 * s)
    f.ell("toro_jewel", "stone", lx, ly, z0 + 158.0 * s, 8.0 * s, 8.0 * s, 10.0 * s)
    bump("stone lanterns")


def niwaki(f, rng, lx, ly, z0, s=1.0):
    """A cloud-pruned pine: short trunk with bark plates and layered foliage pads."""
    lean = rng.uniform(0.0, 360.0)
    tx, ty = rel(0.0, 0.0, lean, 26.0 * s, 0.0)
    f.cyl("pine_trunk", "bark", lx, ly, z0 - 6.0, z0 + 150.0 * s, 16.0 * s)
    f.cyl("pine_limb", "bark", lx + tx, ly + ty, z0 + 130.0 * s, z0 + 210.0 * s, 9.0 * s)
    for i, (dx, dy, hz, rx, ry) in enumerate(((0.0, 0.0, 215.0, 95.0, 80.0),
                                              (55.0, 30.0, 175.0, 70.0, 60.0),
                                              (-50.0, -25.0, 180.0, 62.0, 55.0))):
        px, py = rel(0.0, 0.0, lean, dx * s, 0.0)
        qx, qy = lx + tx * (0.4 + 0.2 * i) + px, ly + ty * (0.4 + 0.2 * i) + dy * s
        f.ell("pine_pad", "pine", qx, qy, z0 + hz * s, rx * s, ry * s, 16.0 * s,
              yaw=rng.uniform(0.0, 360.0))
        f.ell("pine_pad_top", "leaf2", qx, qy, z0 + (hz + 10.0) * s, rx * 0.7 * s, ry * 0.7 * s,
              10.0 * s, yaw=rng.uniform(0.0, 360.0))
    bump("pines")


def maple(f, rng, lx, ly, z0, s=1.0):
    """A Japanese maple: slim dark trunk and red/gold foliage masses."""
    f.cyl("maple_trunk", "bark", lx, ly, z0 - 4.0, z0 + 190.0 * s, 10.0 * s)
    f.cyl("maple_limb_a", "bark", lx, ly, z0 + 150.0 * s, z0 + 240.0 * s, 6.0 * s)
    for dx, dy, hz, r in ((0.0, 0.0, 260.0, 110.0), (70.0, 40.0, 220.0, 70.0),
                          (-65.0, -30.0, 225.0, 66.0), (10.0, -60.0, 205.0, 55.0)):
        f.ell("maple_leaf", rng.choice(("maple", "maple", "maplegold")),
              lx + dx * s, ly + dy * s, z0 + hz * s, r * s, r * 0.85 * s, r * 0.55 * s,
              yaw=rng.uniform(0.0, 360.0))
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


def stone_bench(f, lx, ly, z0, facing_yaw):
    """A stone bench whose sitter faces facing_yaw (0 = +x, 180 = -x toward the pond).
    Seat slats and back slats get different batch labels so they never share a queue."""
    bf = f.sub(lx, ly, facing_yaw, 0.0)
    for sy in (-70.0, 70.0):
        bf.box("bench_leg", "stonedark", 0.0, sy, z0, z0 + 42.0, 40.0, 30.0)
    bf.box("bench_seat", "palestone", 0.0, 0.0, z0 + 42.0, z0 + 54.0, 58.0, 190.0)
    for sy in (-70.0, 70.0):
        bf.box("bench_back_post", "stonedark", -26.0, sy, z0 + 42.0, z0 + 92.0, 10.0, 12.0)
    bf.box("bench_back_slat", "palestone", -27.0, 0.0, z0 + 62.0, z0 + 86.0, 8.0, 190.0)
    bump("benches")


def planter_shrub(f, rng, lx, ly, z0, s=1.0):
    """A round stone planter with soil and a clipped shrub of offset leaf masses."""
    r = 58.0 * s
    f.cyl("planter_pot", "planter", lx, ly, z0, z0 + 52.0 * s, r)
    f.cyl("planter_soil", "soil", lx, ly, z0 + 46.0 * s, z0 + 53.0 * s, r - 8.0)
    f.ell("planter_bush", "pine", lx, ly, z0 + 100.0 * s, r * 0.82, r * 0.82, 50.0 * s,
          yaw=rng.uniform(0.0, 360.0))
    f.ell("planter_bush2", "leaf", lx + r * 0.32, ly - r * 0.22, z0 + 84.0 * s,
          r * 0.5, r * 0.5, 34.0 * s, yaw=rng.uniform(0.0, 360.0))
    bump("planter shrubs")


def bollard(f, lx, ly, z0):
    """A low path light: a dark bollard with a warm glowing cap."""
    f.cyl("bollard_post", "black", lx, ly, z0, z0 + 58.0, 5.5)
    f.cyl("bollard_collar", "steel", lx, ly, z0 + 58.0, z0 + 64.0, 7.0)
    f.box("bollard_cap", "bulb", lx, ly, z0 + 64.0, z0 + 72.0, 13.0, 13.0)
    bump("bollards")


# ------------------------------------------------------------------ site pieces
def build_platform(f, cx, cy, pz, foot, hw, hd):
    """The stone terrace: a body buried to below the lowest traced ground, a paving skin on top
    (skin bottom butt-jointed to the body top, no shared levels beyond that joint), and a low
    kerb ring with a gap at the south entry. Returns the terrace top height."""
    f.b.box("terrace_body", "stone", cx, cy, (foot + pz - 2.0) / 2.0, 2 * hw, 2 * hd, pz - 2.0 - foot)
    f.b.box("terrace_pave", "pave", cx, cy, pz - 1.0, 2 * hw, 2 * hd, 2.0)
    # north kerb runs the full width (it covers both corners); side kerbs stop short of it
    for (lx, ly, sx, sy) in ((0.0, hd - 15.0, 2 * hw, 30.0),          # north kerb
                             (-hw + 15.0, 0.0, 30.0, 2 * hd - 60.0),    # west kerb
                             (hw - 15.0, 0.0, 30.0, 2 * hd - 60.0)):    # east kerb
        f.b.box("kerb", "kerb", cx + lx, cy + ly, pz + 9.0, sx, sy, 18.0)
    for gx0, gx1 in ((-hw, -250.0), (250.0, hw)):                      # south kerb, entry gap between
        f.b.box("kerb_s", "kerb", cx + (gx0 + gx1) / 2.0, cy - hd + 15.0, pz + 9.0,
                gx1 - gx0, 30.0, 18.0)
    return pz


def build_entry(f, rng, cx, cy, pz, name):
    """Two stone piers, a dark sign panel facing the arriving visitor (south) and path lights."""
    for gx in (-250.0, 250.0):
        f.b.box("entry_pier", "stone", cx + gx, cy - 1620.0, pz + 65.0, 56.0, 56.0, 130.0)
        f.b.box("entry_pier_cap", "stonedark", cx + gx, cy - 1620.0, pz + 137.0, 76.0, 76.0, 14.0)
    f.b.box("entry_sign", "black", cx, cy - 1650.0, pz + 75.0, 380.0, 10.0, 150.0)
    f.b.text("entry_name", name, cx, cy - 1658.0, pz + 95.0, -90.0, 28.0, (255, 244, 224))
    bollard(f, cx - 330.0, cy - 1500.0, pz)
    bollard(f, cx + 330.0, cy - 1500.0, pz)
    f.light("entry_light", cx, cy - 1500.0, pz + 170.0, 180.0, 700.0)


def build_pond(f, rng, cx, cy, pz):
    """The pond: two-course elliptical stone rim (open at the east inflow), dark floor, still
    water, lilies on the water top, lotus buds, koi, inflow stones with a falling sheet and foam,
    and a lit stone lantern on the east bank."""
    px, py = cx + POND_CX, cy + POND_CY
    pf = Frame(f.b, px, py, pz, 0.0)
    n = 28
    ring = [(math.cos(math.radians(k * 360.0 / n)) * POND_RX,
             math.sin(math.radians(k * 360.0 / n)) * POND_RY) for k in range(n)]

    def inflow(mx, my):
        """Rim segments due east of the pond centre stay open for the inflow channel."""
        return abs(math.atan2(my / POND_RY, mx / POND_RX)) < 0.20

    for course_z, cap in ((4.0, False), (24.0, True)):
        for k in range(n):
            x0, y0 = ring[k]
            x1, y1 = ring[(k + 1) % n]
            x, y = (x0 + x1) / 2.0, (y0 + y1) / 2.0
            if inflow(x, y):
                continue
            yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
            seg = math.hypot(x1 - x0, y1 - y0)
            if cap:
                pf.boxc("pond_cap", "palestone", x, y, course_z, seg + 6.0, 72.0, 12.0, yaw=yaw)
            else:
                pf.boxc("pond_rim", "stone", x, y, course_z, seg + 6.0, 60.0, 34.0, yaw=yaw)
    # inflow: stacked stones east of the rim gap, a thin falling sheet into the pond, foam below
    boulder(pf, rng, POND_RX + 80.0, -70.0, 0.0, 62.0)
    boulder(pf, rng, POND_RX + 110.0, 60.0, 22.0, 54.0)
    boulder(pf, rng, POND_RX + 60.0, 0.0, 44.0, 46.0)
    pf.box("inflow_sheet", "water", POND_RX - 18.0, 0.0, 18.0, 66.0, 3.0, 52.0)
    pf.box("inflow_streak", "jet", POND_RX - 15.0, 0.0, 30.0, 48.0, 2.0, 16.0)
    for _ in range(6):
        pf.ell("inflow_foam", "foam", POND_RX - rng.uniform(10.0, 70.0), rng.uniform(-30.0, 30.0),
               WATER_TOP + 1.0, rng.uniform(6.0, 13.0), rng.uniform(6.0, 11.0), 2.8)
    pf.ell("pond_floor", "stonedark", 0.0, 0.0, 2.0, POND_RX - 30.0, POND_RY - 30.0, 4.0)
    pf.ell("pond_water", "water", 0.0, 0.0, 14.0, POND_RX - 40.0, POND_RY - 40.0, 2.5)
    for _ in range(10):     # koi just breaking the surface, white/red/gold
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(0.15, 0.6)
        kx = math.cos(a) * (POND_RX - 120.0) * rr
        ky = math.sin(a) * (POND_RY - 100.0) * rr
        mk = rng.choice(("flowerwhite", "maple", "maplegold"))
        pf.ell("koi", mk, kx, ky, WATER_TOP - 1.0, rng.uniform(11.0, 15.0),
               rng.uniform(4.0, 5.5), 2.0, yaw=a)
        tx, ty = rel(kx, ky, a + 180.0, 11.0, 0.0)
        pf.ell("koi_tail", mk, tx, ty, WATER_TOP - 1.0, 6.0, 3.0, 1.5, yaw=a)
    for _ in range(9):      # water lilies on the water top (+0.5 cm, never inside the water)
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(0.25, 0.7)
        lx = math.cos(a) * (POND_RX - 110.0) * rr
        ly = math.sin(a) * (POND_RY - 90.0) * rr
        pf.cyl("lily", "leaf2", lx, ly, WATER_TOP + 0.5, WATER_TOP + 2.5,
               rng.uniform(10.0, 20.0))
        if rng.random() < 0.45:
            pf.ell("lotus", rng.choice(("flowerwhite", "flowerpink")), lx + 4.0, ly + 2.0,
                   WATER_TOP + 5.0, 5.0, 5.0, 4.0)
    stone_lantern(pf, rng, -POND_RX - 140.0, -100.0, 0.0, 1.0)   # west bank, by the crossing
    pf.light("pond_glow", 0.0, 0.0, 90.0, 220.0, 900.0, (190, 225, 255))
    bump("ponds")
    bump("water lilies", 9)


def build_pond_crossing(f, rng, cx, cy, pz):
    """Stepping stones across the pond's south water: single stone posts from the terrace through
    the water (tops 26 cm over the terrace, about 10 cm clear of the surface), eleven of them on
    an arc inside the south rim at walkable spacing, their ends clear of the rim cap so the land
    paths meet them over the rim on both banks."""
    n = 11
    for i in range(n):
        a = math.radians(212.0 + (328.0 - 212.0) * i / float(n - 1))
        lx = POND_CX + (POND_RX - 115.0) * math.cos(a) + rng.uniform(-10.0, 10.0)
        ly = POND_CY + (POND_RY - 115.0) * math.sin(a) + rng.uniform(-10.0, 10.0)
        r = rng.uniform(36.0, 46.0)
        f.b.cyl("pond_step", "palestone", cx + lx, cy + ly, pz + 13.0, 26.0, r)
        bump("pond stepping stones")


def build_tea_house(f, rng, cx, cy, pz, house_name):
    """The glass and stone tea house facing west over the pond and its deck: stone platform,
    kneewalls, black posts and slim mullions, glass all round with the west centre bay open,
    deep overhanging roof, lit name sign facing the pond, counter, back-bar shelves, tea tables
    with floor cushions, paper lanterns."""
    px, py = cx + HOUSE_CX, cy + HOUSE_CY
    pf = Frame(f.b, px, py, pz, 0.0)
    hw, hd = 340.0, 560.0           # half depth (x) by half width (y)
    ft = 10.0                       # house floor top over the terrace
    pf.box("house_platform", "stone", 0.0, 0.0, -30.0, 6.0, 2 * hw + 120.0, 2 * hd + 120.0)
    pf.box("house_floor", "palestone", 0.0, 0.0, 6.0, ft, 2 * hw + 40.0, 2 * hd + 40.0)
    # deck to the west (pond side), butted to the platform's west face, with a step down and
    # two stone stools facing the water
    pf.box("house_deck", "pave", -(hw + 190.0), 0.0, -4.0, 4.0, 260.0, 2 * hd - 120.0)
    for sy in (-190.0, 190.0):
        pf.box("deck_stool", "stonedark", -(hw + 220.0), sy, 4.0, 48.0, 46.0, 46.0)
    pf.box("deck_step", "stone", -(hw + 335.0), 0.0, -2.0, 2.0, 30.0, 300.0)
    # stone kneewalls (east back wall and both side ends) up to ft+85, glass above; the side
    # walls run the full depth, so the east wall stops short of them (no overlapping corners)
    pf.box("house_knee_e", "stone", hw - 10.0, 0.0, ft, ft + 85.0, 20.0, 2 * hd - 40.0)
    for sy in (-hd + 10.0, hd - 10.0):
        pf.box("house_knee_side", "stone", 0.0, sy, ft, ft + 85.0, 2 * hw, 20.0)
    # posts: corners, mid-spans on the long faces, centres of the short faces
    for gx in (-hw, hw):
        for gy in (-hd, -hd / 3.0, hd / 3.0, hd):
            pf.box("house_post", "black", gx, gy, ft, ft + 270.0, 14.0, 14.0)
    for gy in (-hd, hd):
        for gx in (-hw / 3.0, hw / 3.0):
            pf.box("house_post", "black", gx, gy, ft, ft + 270.0, 14.0, 14.0)
    # sills and heads on the west/east faces, then the glass runs
    for gx, sgn in ((-hw, 1.0), (hw, -1.0)):
        pf.box("house_sill", "darkmetal", gx, 0.0, ft + 85.0, ft + 95.0, 8.0, 2 * hd)
        pf.box("house_head", "darkmetal", gx, 0.0, ft + 245.0, ft + 255.0, 8.0, 2 * hd)
        # slim vertical mullions, proud of the glass plane on both sides
        ly = -hd + 140.0
        while ly < hd - 60.0:
            pf.box("house_mullion", "darkmetal", gx, ly, ft + 95.0, ft + 245.0, 8.0, 6.0)
            ly += 140.0
        if gx < 0:
            # west front: two glass runs, centre bay open as the entry, header glass over it
            for gy0, gy1 in ((-hd + 4.0, -72.0), (72.0, hd - 4.0)):
                pf.box("house_glass_w", "glass", gx + 2.0 * sgn, (gy0 + gy1) / 2.0,
                       ft + 95.0, ft + 245.0, 3.0, gy1 - gy0)
            pf.box("house_glass_header", "glass", gx + 2.0, 0.0, ft + 200.0, ft + 245.0, 3.0, 144.0)
        else:
            pf.box("house_glass_e", "glass", gx - 2.0, 0.0, ft + 95.0, ft + 245.0, 3.0, 2 * hd - 8.0)
    for gy, sgn in ((-hd, 1.0), (hd, -1.0)):
        pf.box("house_sill_s", "darkmetal", 0.0, gy, ft + 85.0, ft + 95.0, 2 * hw, 8.0)
        pf.box("house_head_s", "darkmetal", 0.0, gy, ft + 245.0, ft + 255.0, 2 * hw, 8.0)
        lx = -hw + 140.0
        while lx < hw - 60.0:
            pf.box("house_mullion_s", "darkmetal", lx, gy, ft + 95.0, ft + 245.0, 6.0, 8.0)
            lx += 140.0
        pf.box("house_glass_side", "glass", 0.0, gy + 2.0 * sgn, ft + 95.0, ft + 245.0,
               2 * hw - 28.0, 3.0)
    # roof: dark fascia slab (its underside is the ceiling) and a concrete slab over it
    pf.box("house_fascia", "black", 0.0, 0.0, ft + 255.0, ft + 272.0, 2 * hw + 240.0, 2 * hd + 240.0)
    pf.box("house_roof", "concrete", 0.0, 0.0, ft + 272.0, ft + 290.0, 2 * hw + 300.0, 2 * hd + 300.0)
    # warm underglow strips tucked under both fascia edges, facing the pond and the garden
    pf.box("house_glow_w", "glow", -(hw + 118.0), 0.0, ft + 251.0, ft + 255.0, 4.0, 2 * hd + 120.0)
    pf.box("house_glow_e", "glow", hw + 118.0, 0.0, ft + 251.0, ft + 255.0, 4.0, 2 * hd + 120.0)
    # lit name sign butted to the west head band, facing out over the deck and pond
    pf.box("house_sign_panel", "black", -(hw + 8.0), 0.0, ft + 202.0, ft + 244.0, 8.0, 460.0)
    pf.text("house_name", house_name, -(hw + 14.0), 0.0, ft + 223.0, 24.0, (255, 244, 224), yaw=180.0)
    # back counter along the east wall, stools on its west side, brass taps and rail
    pf.box("counter_body", "stonedark", hw - 100.0, 0.0, ft, ft + 92.0, 60.0, 640.0)
    pf.box("counter_top", "palestone", hw - 100.0, 0.0, ft + 92.0, ft + 100.0, 76.0, 660.0)
    pf.box("counter_rail", "brass", hw - 138.0, 0.0, ft + 22.0, ft + 28.0, 5.0, 600.0)
    for k in range(3):
        sy = -180.0 + k * 180.0
        pf.cyl("counter_tap", "brass", hw - 100.0, -120.0 + k * 120.0, ft + 100.0, ft + 138.0, 2.6)
        pf.cyl("stool_seat", "darkmetal", hw - 190.0, sy, ft + 66.0, ft + 74.0, 19.0)
        pf.cyl("stool_pole", "black", hw - 190.0, sy, ft, ft + 68.0, 3.0)
        pf.cyl("stool_base", "black", hw - 190.0, sy, ft, ft + 4.0, 20.0)
    pf.cyl("counter_candle", "lantern", hw - 100.0, 200.0, ft + 100.0, ft + 112.0, 4.0)
    # back-bar cabinet against the east glass: dark panel, two lit shelves with bottles
    pf.box("back_panel", "black", hw - 48.0, 0.0, ft, ft + 210.0, 10.0, 600.0)
    for k in range(2):
        sz = ft + 78.0 + k * 58.0
        pf.box("back_shelf", "glass", hw - 68.0, 0.0, sz, sz + 4.0, 36.0, 540.0)
        pf.box("back_glow", "shelfglow", hw - 52.0, 0.0, sz + 4.5, sz + 6.0, 8.0, 520.0)
        for j in range(7):
            by = -225.0 + j * 75.0 + rng.uniform(-6.0, 6.0)
            bh = rng.uniform(16.0, 26.0)
            pf.cyl("bottle", rng.choice(("bottle", "glass", "glow", "maplegold")),
                   hw - 68.0, by, sz + 4.0, sz + 4.0 + bh, rng.uniform(3.0, 4.2))
    # two low tea tables with floor cushions, teapot and cups
    for (tx, ty) in ((-70.0, -270.0), (-70.0, 270.0)):
        pf.box("tea_table", "stonedark", tx, ty, ft, ft + 34.0, 150.0, 230.0)
        pf.box("tea_top", "palestone", tx, ty, ft + 34.0, ft + 38.0, 160.0, 240.0)
        pf.cyl("tea_pot", "black", tx, ty - 30.0, ft + 38.0, ft + 52.0, 8.0)
        pf.cyl("tea_cup_a", "cushion_cream", tx - 20.0, ty + 45.0, ft + 38.0, ft + 44.0, 4.0)
        pf.cyl("tea_cup_b", "cushion_cream", tx + 25.0, ty + 45.0, ft + 38.0, ft + 44.0, 4.0)
        for i, (ox, oy) in enumerate(((-135.0, 0.0), (135.0, 0.0), (0.0, -160.0), (0.0, 160.0))):
            pf.box("cushion", ("cushion_sage", "cushion_navy", "cushion_cream")[i % 3],
                   tx + ox, ty + oy, ft, ft + 12.0, 52.0, 52.0)
    # paper lanterns hanging from the ceiling over the tables
    for sy in (-280.0, 0.0, 280.0):
        pf.cyl("paper_cord", "black", -40.0, sy, ft + 196.0, ft + 255.0, 1.0)
        pf.cyl("paper_cap", "black", -40.0, sy, ft + 186.0, ft + 196.0, 9.0)
        pf.ell("paper_lantern", "lantern", -40.0, sy, ft + 172.0, 13.0, 13.0, 15.0)
        pf.cyl("paper_base", "black", -40.0, sy, ft + 154.0, ft + 158.0, 7.0)
    pf.light("house_light", -40.0, 0.0, ft + 180.0, 380.0, 950.0)
    bump("tea houses")


def build_gravel(f, rng, cx, cy, pz):
    """A raked pale-stone gravel patch in the south-east corner, with boulders and moss."""
    gx = (GRAVEL_X0 + GRAVEL_X1) / 2.0
    gy = (GRAVEL_Y0 + GRAVEL_Y1) / 2.0
    gw, gd = GRAVEL_X1 - GRAVEL_X0, GRAVEL_Y1 - GRAVEL_Y0
    f.b.box("gravel_bed", "palestone", cx + gx, cy + gy, pz + 4.0, gw, gd, 8.0)
    y = GRAVEL_Y0 + 24.0
    while y <= GRAVEL_Y1 - 14.0:      # rake lines along x, tops 1.2 cm proud of the bed
        f.b.box("rake_line", "concrete", cx + gx, cy + y, pz + 8.6, gw - 60.0, 4.0, 1.2)
        y += 34.0
        bump("rake lines")
    for (bx, by, s) in ((1150.0, -1050.0, 70.0), (1850.0, -1450.0, 55.0)):
        boulder(f, rng, cx + bx, cy + by, pz + 8.0, s)
        moss_mound(f, rng, cx + bx + s * 0.9, cy + by + s * 0.4, pz + 8.0, 0.9)


def build_planting_paths(f, rng, cx, cy, pz):
    """Pine, maple, bamboo screen, moss, ferns, planters, benches facing the pond, stone
    lanterns, bollards, and the stepping-stone paths (land paths never in the pond water;
    the pond crossing is built separately)."""
    niwaki(f, rng, cx - 1950.0, cy + 1350.0, pz, 1.05)
    maple(f, rng, cx - 1850.0, cy - 1450.0, pz, 0.95)
    for i in range(7):        # bamboo screen along the north kerb, clear of the house
        bx = cx - 1800.0 + i * 600.0 + rng.uniform(-50.0, 50.0)
        bamboo_clump(f, rng, bx, cy + 1620.0, pz, 0.9)
    planter_shrub(f, rng, cx + HOUSE_CX - 520.0, cy + HOUSE_CY + 640.0, pz, 1.1)
    planter_shrub(f, rng, cx + HOUSE_CX - 520.0, cy + HOUSE_CY - 640.0, pz, 1.1)
    planter_shrub(f, rng, cx + 420.0, cy - 1050.0, pz, 1.0)
    for _ in range(8):
        mx, my = cx + rng.uniform(-2050.0, 2050.0), cy + rng.uniform(-1500.0, 1500.0)
        lx, ly = mx - cx, my - cy
        if in_pond(lx, ly, 120.0) or in_house(lx, ly, 160.0):
            continue
        if GRAVEL_X0 - 60.0 < lx < GRAVEL_X1 + 60.0 and GRAVEL_Y0 - 60.0 < ly < GRAVEL_Y1 + 60.0:
            continue
        moss_mound(f, rng, mx, my, pz, rng.uniform(0.7, 1.2))
    for (fx, fy) in ((-2050.0, 700.0), (-300.0, -1050.0), (350.0, 1050.0), (-1700.0, -950.0)):
        fern_clump(f, rng, cx + fx, cy + fy, pz, rng.uniform(0.8, 1.2))
    # benches facing the water: east bank (faces west, 180), south bank (faces north, 90)
    stone_bench(f, cx + 90.0, cy + 520.0, pz, 180.0)
    stone_bench(f, cx - 1050.0, cy - 1050.0, pz, 90.0)
    stone_lantern(f, rng, cx + 420.0, cy + 900.0, pz, 0.9)
    stone_lantern(f, rng, cx - 600.0, cy - 1500.0, pz, 1.0)
    bollard(f, cx + 250.0, cy - 1150.0, pz)
    bollard(f, cx + 620.0, cy + 650.0, pz)      # on the deck's north edge, clear of the door line

    def stepping_run(pts):
        for i in range(len(pts) - 1):
            ax, ay = pts[i]
            bx, by = pts[i + 1]
            seg = math.hypot(bx - ax, by - ay)
            steps = max(1, int(seg / 78.0))
            for k in range(steps):
                t = (k + 0.5) / steps
                sx = ax + (bx - ax) * t + rng.uniform(-8.0, 8.0)
                sy = ay + (by - ay) * t + rng.uniform(-8.0, 8.0)
                if in_pond(sx, sy, 80.0):
                    continue      # land stones never in the water; the pond crossing covers it
                if in_house(sx, sy, 30.0):
                    continue
                f.b.cyl("stepping", "palestone", cx + sx, cy + sy, pz + 4.0, 8.0,
                        rng.uniform(34.0, 46.0), yaw=rng.uniform(0.0, 360.0))
                bump("stepping stones")

    # entry (south) -> pond's east bank bench -> house deck, with a short run east-bank down to
    # the pond crossing; the west spur runs south of the south-bank bench to the crossing's
    # west end on the west bank
    stepping_run([(0.0, -1780.0), (60.0, -1300.0), (180.0, -900.0), (220.0, -300.0),
                  (120.0, 350.0), (380.0, 330.0), (500.0, 350.0)])
    stepping_run([(180.0, -900.0), (-60.0, -760.0), (-250.0, -600.0)])
    stepping_run([(60.0, -1300.0), (-700.0, -1280.0), (-1400.0, -1150.0), (-1800.0, -850.0),
                  (-1850.0, -600.0)])


# ------------------------------------------------------------------ one site on one block
def try_spot(b, clear, cx, cy, block, district, house_name, entry_name, rng):
    """Try one site centre. Returns True when built (pieces merged, box claimed)."""
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    gx, gd = hw + 200.0, hd + 200.0
    for qx, qy in ((cx - gx, cy - gd), (cx + gx, cy - gd), (cx - gx, cy + gd),
                   (cx + gx, cy + gd), (cx, cy)):
        if keepout(qx, qy):
            log(f"skip {block} ({district}) centre ({cx:.0f},{cy:.0f}): inside the River Walk keep-out")
            return False
    pts = [(cx - hw, cy - hd), (cx + hw, cy - hd), (cx - hw, cy + hd), (cx + hw, cy + hd),
           (cx, cy), (cx - hw, cy), (cx + hw, cy), (cx, cy - hd), (cx, cy + hd)]
    zs = []
    for (qx, qy) in pts:
        z = land(clear, qx, qy)
        if z is None:
            log(f"skip {block} ({district}) centre ({cx:.0f},{cy:.0f}): no land (water or nothing under it)")
            return False
        zs.append(z)
    if max(zs) - min(zs) > FLAT_TOL:
        log(f"skip {block} ({district}) centre ({cx:.0f},{cy:.0f}): ground varies "
            f"{max(zs) - min(zs):.0f} cm over limit {FLAT_TOL:.0f}")
        return False
    gz = max(zs)
    foot = min(zs) - 100.0
    pz = gz + 12.0                  # terrace top: covers the highest traced ground by 12 cm
    if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, foot, pz + 900.0,
                          what=f"tea house site {block} ({district})"):
        return False
    local = Batch()
    snap = dict(COUNT)
    try:
        f = Frame(local, 0.0, 0.0, 0.0)
        build_platform(f, cx, cy, pz, foot, hw, hd)
        build_entry(f, rng, cx, cy, pz, entry_name)
        build_pond(f, rng, cx, cy, pz)
        build_pond_crossing(f, rng, cx, cy, pz)
        build_tea_house(f, rng, cx, cy, pz, house_name)
        build_gravel(f, rng, cx, cy, pz)
        build_planting_paths(f, rng, cx, cy, pz)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"tea house FAILED at {block} ({district}) centre ({cx:.0f},{cy:.0f}), nothing kept: {e}\n"
            f"{traceback.format_exc()[-1200:]}")
        return False
    clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, pz + 900.0)
    b.merge(local)
    log(f"built {house_name} on {block} ({district}) at ({cx:.0f}, {cy:.0f}, terrace {pz:.0f})")
    return True


def try_block(b, clear, block, district, house_name, entry_name, rng):
    """Try the block centre, then its four quadrant spots. Returns True when one fits."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    gx, gd = hw + 200.0, hd + 200.0
    for (ox, oy, tag) in ((0.0, 0.0, "centre"), (-1400.0, -1000.0, "SW"), (1400.0, -1000.0, "SE"),
                          (-1400.0, 1000.0, "NW"), (1400.0, 1000.0, "NE")):
        qx, qy = cx + ox, cy + oy
        if (qx - gx < x0 + 500.0 or qx + gx > x1 - 500.0
                or qy - gd < y0 + 500.0 or qy + gd > y1 - 500.0):
            continue
        log(f"try {block} ({district}) {tag} spot ({qx:.0f},{qy:.0f})")
        if try_spot(b, clear, qx, qy, block, district, house_name, entry_name, rng):
            return True
    return False


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing asset stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")
    bump("destroyed", len(gone))

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    built = []                  # (district, block)

    for district in DISTRICT_ORDER:
        if len(built) >= MAX_SITES:
            break
        try:
            blocks = OP.district_blocks(district)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            SKIPPED.append(f"{district} (no blocks)")
            continue
        placed_here = None
        for block in sorted(blocks, key=OP.seed):
            rng = random.Random(OP.seed("pgthx-" + block))
            house_name = HOUSE_NAMES[len(built) % len(HOUSE_NAMES)]
            entry_name = ENTRY_NAMES[len(built) % len(ENTRY_NAMES)]
            if try_block(batch, clear, block, district, house_name, entry_name, rng):
                placed_here = block
                break
        if placed_here is None:
            SKIPPED.append(f"{district} (nothing fitted)")
            log(f"{district}: no block had room for a tea house")
        else:
            built.append((district, placed_here))
            log(f"{district}: tea house placed ({len(built)}/{MAX_SITES})")

    batch.flush()
    log(f"tea houses built: {len(built)}/{MAX_SITES} " +
        (", ".join(f"{HOUSE_NAMES[i % len(HOUSE_NAMES)]} ({d} {blk})"
                   for i, (d, blk) in enumerate(built)) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    if len(built) < 2:
        log(f"ERROR: only {len(built)} tea house(s) built; job 837 asks for garden tea houses by the "
            "ponds (every park district was tried; see the skip lines above)")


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
