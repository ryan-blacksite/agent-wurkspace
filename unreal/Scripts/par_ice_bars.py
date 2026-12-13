"""par_ice_bars: Ice bars in the Neon District and Uptown (job 643 of the office swarm).

SWARM.md job row 643, word for word:
"| 643 | `par_ice_bars` | Ice bars in the Neon District and Uptown: a cold room with ice-block walls,
an ice bar counter, blue lighting, fur-throw benches, a warm lobby | `picbx_` |
`City/Paradise/IceBars` |  | open |"

Governing text (SWARM.md, "City build-out" Dec 11, "Outside cleanup" Dec 12 and the Dec 13
utopia rule, plus RULES.md "City build-out rules"): additions only, never move, hide or delete
anything already built; the only actors destroyed are this job's own `picbx_` prefix at the
start of the run; every spot is checked first with `city_clear.Clearance` and stands on
`clear.ground(x, y)`, never a guessed height; skip and log anything not clear. Nothing is
hidden on this job. Look: modern Dubai style, whites/greys/glass/dark metal, no browns,
invented names, no people, no real brands. Flights of the utopia rule: this adds hangout
places (bars) in two nightlife districts without touching what stands.

What it builds (label prefix picbx_, folder City/Paradise/IceBars; existing materials and
engine shapes only, no new assets, nothing hidden):
- Up to two freestanding ice-bar pavilions, one in the Neon District (east pad blocks from
  bayx_east_blocks.json, the globe block NE left out) and one in Uptown (outskirts_plan
  "north" blocks), each on the first block interior that fits a clear 38 x 34 m paved site
  (flat traced ground, never bay water, clear of every existing building; the Neon pad
  stands in the bay rect so its Clearance passes allow_water=True and the ground trace
  itself rejects water). Districts are tried Neon first, then Uptown; a district with no
  fitting block is logged and skipped whole, never half-built.
- Each pavilion (~28 x 18 m, 6.2 m walls, flat roof with a lit name band) is a warm lobby
  in front (south) and a cold room behind a glass partition with open glass doors:
  - warm lobby: full-height glass front, brass-handled doors under a canopy, stone floor
    with a rug, two sofas and a coffee table round candles, a linear hearth in the west
    wall, a parka rail with fur parkas and a coat cabinet by the east wall, warm pendants;
  - cold room: individual ice blocks (staggered courses, seams showing a blue backing
    panel) lining the east, west and north walls and cladding the street piers; a long
    ice-block bar counter with a polished ice top, a blue glow strip flush under the top
    and a steel foot rail; six ice stools with fur throws draped over their seats; an
    ice back bar with three glass shelves of bottles and blue strips under the shelves;
    fur-throw benches against both side walls; ice-block sculptures, an ice sphere and
    ice pillars with uplights; blue ceiling strips flush under the ceiling and blue
    disc pendants over the counter; back-bar sign.
  - forecourt: paved path, planters with clipped shrubs, path bollards, entrance canopy
    with downlights, facade name sign and a perpendicular blade sign (cyan in the Neon
    District, warm white in Uptown). Repeated parts are instanced (one ISM actor per
    part); point lights cast no shadows and are capped, the rest is emissive. No people.

Run in the live editor (PC session only, after the Neon District and Uptown districts):
    py "Scripts/par_ice_bars.py"
Log: par_ice_bars.txt next to this script. Safe to re-run: it destroys every picbx_ actor
first (after every material path has been loaded, so a missing material stops the run
before anything is destroyed) and then rebuilds the same bars on the same blocks.
"""

import json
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

P = "picbx_"
FOLDER = "City/Paradise/IceBars"

PD = "/Game/Bay/ParkDetail/"
LX = "/Game/City/StreetLife/"
PLZ = "/Game/City/Plazas/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
BAY = "/Game/Bay/"
NEIX = "/Game/Bay/East/Infill/"
# Existing materials only, first choice first. All paths verified under unreal/Content/.
MATS = {
    "pave": [PD + "MI_ParkX_Pave"],
    "field": [LX + "M_Lifex_PaverField", PD + "MI_ParkX_Pave"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "stone": [PLZ + "M_PLZ_Stone"],
    "stonewhite": [PLZ + "M_PLZ_White"],
    "concrete": [PLZ + "M_PLZ_Concrete", SF + "M_SF_Concrete"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "darkmetal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass"],
    "lobbyglass": [RB + "M_RB_LobbyGlass", SF + "M_SF_Glass"],
    "ice": [SG + "M_SGN_ReflWhite", PLZ + "M_PLZ_White", BAY + "MI_Bay_StoneWhite"],
    "ice_back": [BAY + "MI_Bay_GlassBlue", SG + "M_SGN_ReflWhite"],
    "glow_blue": [NEIX + "M_Neix_NeonIce", SG + "M_SGN_GlowCool"],
    "glow_cool": [SG + "M_SGN_GlowCool"],
    "glow_warm": [SG + "M_SGN_GlowWarm", SF + "M_SF_DrumGlow"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "counter_glow": [LX + "M_Lifex_CounterGlow", SG + "M_SGN_GlowWarm"],
    "fur": [LX + "M_Lifex_UmbCream", SF + "M_SF_ClothC"],
    "fur_grey": [SF + "M_SF_ClothA", LX + "M_Lifex_UmbCream"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy"],
    "bottle": [SF + "M_SF_Bottle", SF + "M_SF_Glass"],
    "candle": [LX + "M_Lifex_Candle"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_a", PLZ + "M_PLZ_Shrub"],
    "bloom": [PD + "M_ParkX_Bloom"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
}

BAR_NAMES = ["THE FROST VAULT", "GLACIER CLUB", "SUBZERO", "THE COLD VAULT",
             "FROSTLINE", "AURORA ICE"]
BAR_STEMS = ["Frost", "Glacier", "Subzero", "Aurora", "Polar", "Whiteout",
             "Permafrost", "Snowline", "Iceberg", "Northlight"]
BAR_TAILS = ["Ice Bar", "Frost Room", "Glacier Club", "Subzero Bar", "Cold Vault", "Ice Lounge"]

SITE_HX, SITE_HY = 1900.0, 1700.0    # paved site half extents: 38 x 34 m
FLAT_TOL_NEON = 250.0                # the east pad is a flat slab
FLAT_TOL_UPTOWN = 350.0              # outskirts blocks are ungraded land (pad is thick)
WATER_TOL = 5.0
MAX_BARS = 2
MAX_LIGHTS = 16

# Pavilion plan (local frame: centre of the pad, +lx east, +ly north, entrance south).
BW_X = 1400.0        # building half width (28 m)
BW_Y = 900.0         # building half depth (18 m)
WALL_H = 620.0
CEIL_Z = 560.0
PART_Y = -100.0      # lobby / cold-room partition line
FLOOR_L = 10.0       # lobby floor top above the pad
FLOOR_C = 13.0       # cold-room ice floor top above the pad (3 cm step at the doors)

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
    """Existing materials only, first choice first. A key with nothing loadable stops the
    run before anything is destroyed (RULES.md checklist item 8)."""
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
    log(f"materials: {len(M)} existing materials loaded, none created")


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
            n = f"The {self.rng.choice(self.stems)} {self.rng.choice(BAR_TAILS)}"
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
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    try:
        base = mat.get_base_material()
    except Exception:  # noqa: BLE001
        base = None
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


NO_SHADOW = ("glow", "bulb", "glass", "wire", "bloom", "flower", "candle", "counter")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A bar builds into its own Batch, merged only
    when the whole bar succeeds."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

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
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor(f"{label}_{mk}_{mesh.rsplit('/', 1)[-1]}", mesh, M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (0 faces +x)."""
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
    """A local frame: lx forward, ly left, z up from oz. box() takes bottom/top heights
    above the frame; boxc() takes a centre height. World pieces are axis-aligned to the
    frame yaw (every bar here is built at yaw 0, so in practice axis-aligned)."""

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
    """A slim black path bollard with a brass band and a warm glowing head under a cap."""
    f.box("boll_base", "black", lx, ly, z0 - 1.0, z0 + 2.0, 18.0, 18.0)
    f.cyl("boll_pole", "black", lx, ly, z0, z0 + 66.0, 5.5)
    f.cyl("boll_band", "brass", lx, ly, z0 + 62.0, z0 + 68.0, 6.5)
    f.cyl("boll_glass", "bulb_warm", lx, ly, z0 + 67.5, z0 + 84.0, 5.0)
    f.cyl("boll_cap", "black", lx, ly, z0 + 83.5, z0 + 90.0, 7.0)
    bump("bollards")


def planter_box(f, lx, ly, z0):
    """A low stone forecourt planter: stone body, soil, clipped shrubs and white blooms."""
    f.box("planter_body", "stone", lx, ly, z0, z0 + 52.0, 260.0, 100.0)
    f.box("planter_cap", "stonewhite", lx, ly, z0 + 52.0, z0 + 58.0, 272.0, 112.0)
    f.box("planter_soil", "soil", lx, ly, z0 + 58.0, z0 + 63.0, 232.0, 76.0)
    for dx in (-78.0, 0.0, 78.0):
        f.ell("planter_shrub", "shrub", lx + dx, ly, z0 + 88.0, 42.0, 34.0, 26.0)
    for dx in (-40.0, 40.0):
        f.ell("planter_bloom", "flower_white", lx + dx, ly + 18.0, z0 + 72.0, 9.0, 9.0, 7.0)
    bump("planters")


def sofa(f, lx, ly, z0, yaw):
    """A two-seat lobby sofa facing local +y of its own frame (back on the -y side), 210 cm
    long: navy upholstery on steel feet, two cream fur seat cushions, a navy throw pillow
    on each seat."""
    sf = f.sub(lx, ly, yaw, z0)
    for sx in (-92.0, 92.0):
        for sy in (-30.0, 30.0):
            sf.box("sofa_foot", "black", sx, sy, 0.0, 12.0, 8.0, 8.0)
    sf.box("sofa_base", "fabric_navy", 0.0, 0.0, 12.0, 38.0, 210.0, 84.0)
    sf.box("sofa_back", "fabric_navy", 0.0, -36.0, 38.0, 104.0, 210.0, 12.0)
    for sx in (-101.0, 101.0):
        sf.box("sofa_arm", "fabric_navy", sx, 0.0, 38.0, 72.0, 14.0, 84.0)
    for sx in (-49.0, 49.0):
        sf.box("sofa_cushion", "fur", sx, 5.0, 38.0, 58.0, 92.0, 66.0)
        sf.box("sofa_pillow", "fabric_navy", sx - 24.0, -20.0, 58.0, 98.0, 40.0, 12.0)
    bump("sofas")


def coffee_table(f, lx, ly, z0):
    """A low stone coffee table on four steel legs with a candle and a small vase."""
    tf = f.sub(lx, ly, 0.0, z0)
    tf.box("ctab_top", "stonewhite", 0.0, 0.0, 40.0, 46.0, 140.0, 70.0)
    for sx in (-56.0, 56.0):
        for sy in (-24.0, 24.0):
            tf.box("ctab_leg", "black", sx, sy, 0.0, 40.0, 6.0, 6.0)
    tf.cyl("ctab_candle", "candle", -30.0, 0.0, 46.0, 62.0, 4.0)
    tf.cyl("ctab_vase", "glass", 34.0, 6.0, 46.0, 64.0, 7.0)
    tf.ell("ctab_bloom", "bloom", 34.0, 6.0, 70.0, 13.0, 13.0, 10.0)
    bump("coffee tables")


def side_table(f, lx, ly, z0):
    """A round stone side table with a candle, beside a sofa."""
    f.cyl("stab_top", "stonewhite", lx, ly, z0 + 52.0, z0 + 58.0, 30.0)
    f.cyl("stab_post", "black", lx, ly, z0, z0 + 52.0, 4.0)
    f.cyl("stab_foot", "black", lx, ly, z0, z0 + 6.0, 20.0)
    f.cyl("stab_candle", "candle", lx, ly, z0 + 58.0, z0 + 72.0, 3.5)
    bump("side tables")


def hearth(f, lx, ly, z0):
    """A modern linear hearth on the lobby west wall: stone surround proud of the wall
    panel, a black firebox, an amber glow strip and three flame tongues, a stone mantel."""
    f.box("hearth_surround", "stone", lx, ly, z0, z0 + 150.0, 84.0, 360.0)
    f.box("hearth_hearth", "stonewhite", lx + 30.0, ly, z0, z0 + 8.0, 150.0, 380.0)
    f.box("hearth_box", "black", lx + 44.0, ly, z0 + 28.0, z0 + 102.0, 8.0, 220.0)
    f.box("hearth_glow", "bulb_amber", lx + 47.0, ly, z0 + 34.0, z0 + 44.0, 4.0, 190.0)
    for k, dy in enumerate((-60.0, 0.0, 60.0)):
        fh = (58.0, 78.0, 50.0)[k]
        f.ell("hearth_flame", "bulb_amber" if k == 1 else "bulb_warm",
              lx + 52.0, ly + dy, z0 + 44.0 + fh / 2.0, 13.0, 13.0, fh / 2.0)
    f.box("hearth_mantel", "stonewhite", lx + 6.0, ly, z0 + 150.0, z0 + 162.0, 104.0, 400.0)
    bump("hearths")
    f.light("hearth_light", lx + 110.0, ly, z0 + 130.0, 40.0, 700.0, (255, 160, 90))


def parka_rail(f, rng, cx, cy, z0):
    """The lobby coat check: a low stone cabinet along the east wall, a steel rail on
    brackets, and fur parkas hanging from it (cream and grey, varied lengths)."""
    f.box("coat_cabinet", "stonewhite", cx + 80.0, cy, z0, z0 + 92.0, 110.0, 520.0)
    f.box("coat_cabinet_top", "black", cx + 80.0, cy, z0 + 92.0, z0 + 99.0, 122.0, 532.0)
    for dy in (-220.0, 220.0):
        f.box("rail_post", "steel", cx + 55.0, cy + dy, z0 + 99.0, z0 + 185.0, 8.0, 8.0)
        f.box("rail_arm", "steel", cx + 27.0, cy + dy, z0 + 182.0, z0 + 188.0, 62.0, 8.0)
    f.rod("coat_rail", "steel", cx, cy, z0 + 188.0, 500.0, 3.0, yaw=90.0, pitch=90.0)
    for k in range(4):
        ly = cy - 180.0 + k * 120.0
        mk = "fur" if k % 2 == 0 else "fur_grey"
        ln = rng.uniform(100.0, 118.0)
        f.box("parka_body", mk, cx, ly, z0 + 186.0 - ln, z0 + 182.0, 30.0, 54.0)
        f.box("parka_sleeve", mk, cx, ly - 33.0, z0 + 186.0 - ln + 12.0, z0 + 178.0, 26.0, 12.0)
        f.box("parka_sleeve", mk, cx, ly + 33.0, z0 + 186.0 - ln + 12.0, z0 + 178.0, 26.0, 12.0)
        f.ell("parka_hood", mk, cx - 4.0, ly, z0 + 176.0, 17.0, 24.0, 13.0)
    bump("parka rails")


def host_stand(f, lx, ly, z0):
    """A host's podium by the lobby door with a tilted menu card."""
    f.box("host_body", "darkmetal", lx, ly, z0, z0 + 108.0, 66.0, 46.0)
    f.box("host_top", "stonewhite", lx, ly, z0 + 108.0, z0 + 115.0, 76.0, 56.0)
    f.boxc("host_card", "stonewhite", lx - 10.0, ly - 12.0, z0 + 128.0, 40.0, 3.0, 28.0, pitch=-18.0)
    f.boxc("host_card_face", "counter_glow", lx - 12.5, ly - 12.0, z0 + 128.0, 34.0, 2.0, 22.0, pitch=-18.0)
    bump("host stands")


def pendant(f, lx, ly, ztop, zdrop, r, mk):
    """A hanging disc pendant: a slim rod from the ceiling and a glowing disc."""
    f.cyl("pend_rod", "black", lx, ly, zdrop, ztop, 1.6)
    f.cyl("pend_disc", mk, lx, ly, zdrop - 5.0, zdrop, r)
    f.cyl("pend_rim", "brass", lx, ly, zdrop - 8.0, zdrop - 4.0, r + 1.5)
    bump("pendants")


# ------------------------------------------------------------------ ice pieces
def _course_widths(length, course, pitch=118.0):
    """Block widths across `length` for one course: even courses are equal blocks, odd
    courses are staggered half a block (half blocks at both ends), so the joints step."""
    n = max(1, int(round(length / pitch)))
    full = length / n
    if course % 2 == 0 or n == 1:
        return [full] * n
    return [full / 2.0] + [full] * (n - 1) + [full / 2.0]


def ice_wall(f, cx, cy, along, length, z0, courses, blk_h=27.0, gap=3.0, thick=38.0,
             back_dir=1.0, backing=True, mk="ice", label="ice_blk"):
    """A wall of individual ice blocks with seams: staggered courses from z0 up, backed
    (unless backing=False) by a blue glass panel 5 cm behind the blocks so the seams
    read. along='x' runs east-west at fixed cy; back_dir is +1/-1 on the other axis
    toward the backing. Returns the top height above the frame."""
    pitch = blk_h + gap
    if backing:
        bo = back_dir * (thick / 2.0 + 5.0)
        top = z0 + courses * pitch - gap
        if along == "x":
            f.box("ice_backing", "ice_back", cx, cy + bo, z0, top, length + 40.0, 10.0)
        else:
            f.box("ice_backing", "ice_back", cx + bo, cy, z0, top, 10.0, length + 40.0)
    for k in range(courses):
        zb = z0 + k * pitch
        widths = _course_widths(length, k)
        pos = -length / 2.0
        for w in widths:
            c = pos + w / 2.0
            if along == "x":
                f.box(label, mk, cx + c, cy, zb, zb + blk_h, w - gap, thick)
            else:
                f.box(label, mk, cx, cy + c, zb, zb + blk_h, thick, w - gap)
            pos += w
    bump("ice block courses", courses)
    return z0 + courses * pitch - gap


def ice_stool(f, lx, ly, z0):
    """An ice-block bar stool: two stacked ice blocks, a fur throw over the seat with a
    flap hanging down its south face (the face the room sees)."""
    f.box("stool_blk", "ice", lx, ly, z0, z0 + 27.0, 54.0, 54.0)
    f.box("stool_blk", "ice", lx, ly, z0 + 30.0, z0 + 57.0, 54.0, 54.0)
    f.box("stool_fur", "fur", lx, ly, z0 + 57.0, z0 + 64.0, 66.0, 66.0)
    f.box("stool_fur_flap", "fur", lx, ly - 34.0, z0 + 26.0, z0 + 57.0, 66.0, 4.0)
    f.box("stool_fur_flap_e", "fur", lx + 34.0, ly, z0 + 34.0, z0 + 57.0, 4.0, 66.0)
    bump("ice stools")


def ice_bench(f, lx, ly, z0, side):
    """A fur-throw bench against a cold-room side wall. side=-1 is the west wall (bench
    faces +x east), side=+1 the east wall (faces -x): ice-block backrest, ice seat slab,
    a fur throw over the seat whose tail hangs down the backrest front."""
    # backrest: three courses of ice blocks against the lining
    bx = lx + side * 27.0
    ice_wall(f, bx, ly, "y", 320.0, z0, 3, blk_h=30.0, gap=3.0, thick=24.0,
             back_dir=side, backing=False, label="bench_back_blk")
    f.box("bench_seat_blk", "ice", lx, ly, z0, z0 + 30.0, 58.0, 320.0)
    f.box("bench_seat_slab", "ice", lx, ly, z0 + 30.0, z0 + 40.0, 64.0, 332.0)
    # fur throw: over the seat, up over the backrest top and hanging down its front face
    sx = lx - side * 2.0
    f.box("bench_fur_seat", "fur", sx, ly, z0 + 40.0, z0 + 47.0, 70.0, 330.0)
    f.box("bench_fur_top", "fur", bx - side * 2.0, ly, z0 + 93.0, z0 + 100.0, 48.0, 330.0)
    f.box("bench_fur_hang", "fur", bx - side * 16.0, ly, z0 + 47.0, z0 + 99.0, 5.0, 330.0)
    f.box("bench_fur_tail", "fur", sx - side * 36.0, ly, z0 + 16.0, z0 + 41.0, 5.0, 330.0)
    bump("fur benches")


def ice_sculpture(f, lx, ly, z0):
    """A stacked-cube ice sculpture on a plinth block, each cube turned a little more."""
    f.box("sculpt_plinth", "ice", lx, ly, z0, z0 + 30.0, 110.0, 110.0)
    z = z0 + 30.0
    for k, s in enumerate((78.0, 64.0, 50.0, 38.0, 26.0)):
        f.boxc("sculpt_cube", "ice", lx, ly, z + s / 2.0, s, s, s, yaw=k * 18.0)
        z += s
    bump("ice sculptures")


def ice_counter(f, rng, z0):
    """The ice bar counter along the cold room's north side: ice-block body with a
    block-clad front face, polished ice top, a blue glow strip flush under the top and a
    steel foot rail; behind it the back bar with glass bottle shelves."""
    cy = 430.0
    f.box("counter_core", "ice", 0.0, cy, z0, z0 + 108.0, 1800.0, 64.0)
    ice_wall(f, 0.0, cy - 37.0, "x", 1800.0, z0, 3, blk_h=32.0, gap=3.0, thick=10.0,
             backing=False, label="counter_blk")
    f.box("counter_top", "ice", 0.0, cy, z0 + 108.0, z0 + 118.0, 1920.0, 84.0)
    # glow strip flush on the front face, just under the top (proud 0.5 cm, never floating)
    f.box("counter_glow", "glow_blue", 0.0, cy - 43.5, z0 + 94.0, z0 + 102.0, 1790.0, 3.0)
    # steel foot rail on brackets, 18 cm off the front face
    f.rod("counter_footrail", "steel", 0.0, cy - 60.0, z0 + 26.0, 1760.0, 3.2, pitch=90.0)
    for bx in (-800.0, -400.0, 0.0, 400.0, 800.0):
        f.box("counter_bracket", "steel", bx, cy - 45.0, z0 + 22.0, z0 + 30.0, 6.0, 34.0)
    bump("bar counters")
    # back bar: ice uprights, a worktop, three glass shelves with bottle rows, blue strips
    by = 770.0
    for bx in (-880.0, 880.0):
        ice_wall(f, bx, by, "y", 64.0, z0, 16, blk_h=27.0, gap=3.0, thick=36.0,
                 back_dir=1.0, backing=False, label="backbar_upright")
    f.box("backbar_top", "ice", 0.0, by, z0 + 474.0, z0 + 486.0, 1820.0, 64.0)
    f.box("backbar_worktop", "darkmetal", 0.0, 730.0, z0, z0 + 96.0, 1800.0, 60.0)
    f.box("backbar_worktop_ice", "ice", 0.0, 730.0, z0 + 96.0, z0 + 104.0, 1820.0, 66.0)
    for row, sz in enumerate((150.0, 270.0, 390.0)):
        f.box("shelf_glass", "glass", 0.0, by, z0 + sz, z0 + sz + 4.0, 1760.0, 30.0)
        f.box("shelf_glow", "glow_blue", 0.0, by - 16.0, z0 + sz - 6.0, z0 + sz, 1760.0, 3.0)
        x = -840.0 + (row % 2) * 20.0
        while x < 850.0:
            bh = rng.uniform(26.0, 34.0)
            f.cyl("bottle", "bottle", x, by, z0 + sz + 4.0, z0 + sz + 4.0 + bh, 5.5)
            f.cyl("bottle_neck", "bottle", x, by, z0 + sz + 4.0 + bh, z0 + sz + 10.0 + bh, 2.0)
            x += rng.uniform(40.0, 54.0)
    bump("back bars")
    f.light("cold_counter_light", 0.0, cy - 120.0, z0 + 330.0, 120.0, 1500.0, (150, 205, 255))
    f.light("cold_back_light", 0.0, by - 140.0, z0 + 380.0, 90.0, 1300.0, (150, 205, 255))


# ------------------------------------------------------------------ the pavilion
def build_bar(b, cx, cy, pz, name, accent_mk, text_rgb, rng):
    """One ice bar pavilion at (cx, cy) standing on pad top pz. Frame origin is the pad
    centre; the entrance faces south (-y)."""
    f = Frame(b, cx, cy, pz, 0.0)

    # ---- shell: floors, side and north walls, ceiling, roof
    f.box("floor_lobby", "stone", 0.0, -495.0, 0.0, FLOOR_L, 2770.0, 785.0)
    f.box("floor_cold", "ice", 0.0, 365.0, 0.0, FLOOR_C, 2678.0, 931.0)
    f.box("floor_threshold", "steel", 0.0, PART_Y, FLOOR_L, FLOOR_C + 3.0, 340.0, 26.0)
    for sx in (-BW_X, BW_X):
        f.box("wall_side", "stonewhite", sx, 0.0, 0.0, WALL_H, 30.0, 1830.0)
    f.box("wall_north", "stonewhite", 0.0, 885.0, 0.0, WALL_H, 2830.0, 30.0)
    f.box("ceiling", "stonewhite", 0.0, 0.0, CEIL_Z, WALL_H, 2770.0, 1770.0)
    f.box("roof_slab", "darkmetal", 0.0, 0.0, WALL_H, WALL_H + 80.0, 2960.0, 1960.0)
    f.box("roof_top", "concrete", 0.0, 0.0, WALL_H + 80.0, WALL_H + 88.0, 2760.0, 1760.0)
    # frosted glass slit bands on the side walls over the cold room (proud of the wall)
    for sx in (-1.0, 1.0):
        f.box("side_slit_frame", "darkmetal", sx * (BW_X + 20.0), 350.0, 360.0, 490.0, 10.0, 900.0)
        f.box("side_slit_glass", "ice_back", sx * (BW_X + 26.0), 350.0, 374.0, 476.0, 4.0, 860.0)

    # ---- south facade: ice-clad corner piers, glass lobby front, doors, sign band
    for sx in (-1300.0, 1300.0):
        f.box("pier_core", "black", sx, -880.0, 0.0, WALL_H, 200.0, 40.0)
        ice_wall(f, sx, -905.0, "x", 192.0, 0.0, 20, blk_h=28.0, gap=3.0, thick=10.0,
                 backing=False, label="pier_ice")
    f.box("facade_sill", "black", 0.0, -892.0, 0.0, 24.0, 2400.0, 36.0)
    f.box("facade_head", "darkmetal", 0.0, -895.0, 520.0, WALL_H, 2400.0, 30.0)
    for gx in (-670.0, 670.0):
        f.box("facade_glass", "lobbyglass", gx, -900.0, 24.0, 520.0, 1060.0, 4.0)
    for mx in (-1200.0, -950.0, -700.0, -450.0, -200.0, -140.0, 140.0, 200.0, 450.0, 700.0, 950.0, 1200.0):
        f.box("facade_mullion", "darkmetal", mx, -900.0, 0.0, 520.0, 8.0, 10.0)
    # twin glass entrance doors with steel frames and brass pull handles
    for dx in (-69.0, 69.0):
        f.box("door_glass", "lobbyglass", dx, -900.0, 34.0, 484.0, 126.0, 4.0)
        f.box("door_frame_t", "darkmetal", dx, -900.0, 484.0, 494.0, 134.0, 8.0)
        f.box("door_frame_b", "darkmetal", dx, -900.0, 24.0, 34.0, 134.0, 8.0)
    for mx in (-134.0, -4.0, 4.0, 134.0):
        f.box("door_stile", "darkmetal", mx, -900.0, 24.0, 494.0, 8.0, 8.0)
    for hx in (-20.0, 20.0):
        f.cyl("door_handle", "brass", hx, -914.0, 180.0, 270.0, 2.2)
        for hz in (188.0, 262.0):
            f.box("door_handle_arm", "brass", hx, -906.0, hz, hz + 4.0, 4.0, 15.0)
    bump("facade doors", 2)
    # lit name band on the header, an accent strip under it, and a blade sign by the door
    f.box("sign_band", "black", 0.0, -916.0, 528.0, 606.0, 2100.0, 12.0)
    f.text("sign_name", name, 0.0, -925.0, 567.0, 54.0, text_rgb, yaw=-90.0)
    f.box("sign_strip", accent_mk, 0.0, -911.0, 520.0, 527.0, 2400.0, 3.0)
    f.box("blade_arm", "darkmetal", 560.0, -950.0, 452.0, 462.0, 10.0, 110.0)
    f.box("blade_sign", "black", 560.0, -1065.0, 400.0, 464.0, 12.0, 230.0)
    f.text("blade_name", "ICE BAR", 570.0, -1065.0, 432.0, 27.0, text_rgb, yaw=0.0)
    f.text("blade_name_b", "ICE BAR", 550.0, -1065.0, 432.0, 27.0, text_rgb, yaw=180.0)

    # ---- entrance canopy on slim posts, with warm downlights
    f.box("canopy", "darkmetal", 0.0, -1030.0, 322.0, 332.0, 720.0, 280.0)
    f.box("canopy_top", "stonewhite", 0.0, -1030.0, 332.0, 338.0, 680.0, 240.0)
    for px in (-320.0, 320.0):
        f.box("canopy_post", "darkmetal", px, -1150.0, 0.0, 322.0, 10.0, 10.0)
        f.cyl("canopy_down", "bulb_warm", px * 0.55, -1030.0, 314.0, 322.0, 9.0)
    f.light("entry_light", 0.0, -1080.0, 290.0, 70.0, 1100.0, (255, 205, 150))
    bump("canopies")

    # ---- warm lobby (front, ly -885..-100)
    f.box("lobby_rug", "fur_grey", -750.0, -500.0, FLOOR_L, FLOOR_L + 3.0, 430.0, 560.0)
    sofa(f, -750.0, -690.0, FLOOR_L, 0.0)          # faces north, toward the other sofa
    sofa(f, -750.0, -310.0, FLOOR_L, 180.0)        # faces south
    coffee_table(f, -750.0, -500.0, FLOOR_L + 3.0)
    side_table(f, -940.0, -690.0, FLOOR_L)
    side_table(f, -560.0, -310.0, FLOOR_L)
    # warm wall panels on the lobby side walls; hearth proud of the west panel
    for sx in (-1380.0, 1380.0):
        f.box("lobby_panel", "stone", sx, -495.0, FLOOR_L, 490.0, 8.0, 785.0)
    hearth(f, -1334.0, -500.0, FLOOR_L)
    parka_rail(f, rng, 1160.0, -450.0, FLOOR_L)
    host_stand(f, 520.0, -640.0, FLOOR_L)
    for px, py in ((-750.0, -500.0), (300.0, -520.0)):
        pendant(f, px, py, CEIL_Z, 300.0, 17.0, "bulb_warm")
    f.light("lobby_light", -300.0, -500.0, 330.0, 150.0, 1600.0, (255, 200, 140))
    bump("warm lobbies")

    # ---- glass partition between lobby and cold room, doors open into the cold room
    for gx in (-772.0, 772.0):
        f.box("part_glass", "lobbyglass", gx, PART_Y, FLOOR_L, 520.0, 1224.0, 4.0)
    for mx in (-1380.0, -1100.0, -822.0, -160.0, 160.0, 822.0, 1100.0, 1380.0):
        f.box("part_mullion", "darkmetal", mx, PART_Y, FLOOR_L, 520.0, 8.0, 10.0)
    f.box("part_head", "darkmetal", 0.0, PART_Y, 520.0, CEIL_Z, 2770.0, 24.0)
    f.text("part_sign", "ICE BAR", 0.0, PART_Y - 18.0, 540.0, 30.0, (170, 220, 255), yaw=-90.0)
    for s in (-1.0, 1.0):
        door = f.sub(s * 160.0, PART_Y, -s * 38.0, FLOOR_C)
        door.box("part_door", "lobbyglass", s * -78.0, 0.0, 0.0, 500.0, 156.0, 4.0)
        door.box("part_door_edge", "darkmetal", s * -152.0, 0.0, 0.0, 500.0, 8.0, 8.0)
        door.box("part_door_kick", "darkmetal", s * -78.0, 0.0, 0.0, 26.0, 156.0, 6.0)
        door.cyl("part_door_handle", "brass", s * -140.0, -9.0, 150.0, 240.0, 2.0)
        for hz in (156.0, 234.0):
            door.box("part_door_arm", "brass", s * -140.0, -5.0, hz, hz + 4.0, 4.0, 12.0)
    bump("partition doors", 2)

    # ---- cold room (ly -100..885): ice-block linings all round
    ice_wall(f, -1358.0, 392.0, "y", 985.0, FLOOR_C, 18, back_dir=-1.0, label="west_ice")
    ice_wall(f, 1358.0, 392.0, "y", 985.0, FLOOR_C, 18, back_dir=1.0, label="east_ice")
    ice_wall(f, 0.0, 850.0, "x", 2678.0, FLOOR_C, 18, back_dir=1.0, label="north_ice")
    # corner ice columns where the linings meet
    for cxk, cyk in ((-1339.0, 831.0), (1339.0, 831.0)):
        ice_wall(f, cxk, cyk, "y", 38.0, FLOOR_C, 18, blk_h=27.0, gap=3.0, thick=38.0,
                 back_dir=0.0, backing=False, label="corner_ice")
    bump("cold rooms")

    # ice bar counter and back bar
    ice_counter(f, rng, FLOOR_C)
    for sx in range(6):
        ice_stool(f, -750.0 + sx * 300.0, 300.0, FLOOR_C)

    # fur benches against both side walls, facing the room centre
    ice_bench(f, -1287.0, 180.0, FLOOR_C, -1.0)
    ice_bench(f, 1287.0, 180.0, FLOOR_C, 1.0)

    # sculptures and pillars
    ice_sculpture(f, -1050.0, 620.0, FLOOR_C)
    f.box("sphere_plinth", "ice", 1020.0, 120.0, FLOOR_C, FLOOR_C + 72.0, 96.0, 96.0)
    f.ell("ice_sphere", "ice", 1020.0, 120.0, FLOOR_C + 72.0 + 52.0, 54.0, 54.0, 54.0)
    f.cyl("sphere_uplight", "glow_blue", 1020.0, 120.0, FLOOR_C + 72.0, FLOOR_C + 79.0, 42.0)
    bump("side sculptures")
    for px in (-1080.0, 1080.0):
        f.cyl("pillar_uplight", "glow_blue", px, 730.0, FLOOR_C, FLOOR_C + 8.0, 36.0)
        f.cyl("ice_pillar", "ice", px, 730.0, FLOOR_C + 8.0, FLOOR_C + 488.0, 26.0)
        f.cyl("pillar_cap", "darkmetal", px, 730.0, FLOOR_C + 488.0, FLOOR_C + 500.0, 32.0)
    bump("ice pillars", 2)

    # blue ceiling strips flush under the cold-room ceiling and pendants over the counter
    for sy in (150.0, 450.0, 750.0):
        f.box("ceil_strip", "glow_blue", 0.0, sy, CEIL_Z - 6.0, CEIL_Z, 2200.0, 18.0)
    for px in (-600.0, 0.0, 600.0):
        pendant(f, px, 430.0, CEIL_Z, 390.0, 19.0, "glow_blue")
    f.light("cold_room_light", 0.0, 150.0, 420.0, 110.0, 1600.0, (150, 205, 255))
    bump("cold room lights")

    # ---- forecourt: path, planters, bollards
    f.box("fore_path", "field", 0.0, -1300.0, 0.0, 2.0, 320.0, 800.0)
    planter_box(f, -720.0, -1250.0, 0.0)
    planter_box(f, 720.0, -1250.0, 0.0)
    for bx in (-230.0, 230.0):
        for by in (-1080.0, -1520.0):
            bollard(f, bx, by, 0.0)
    bump("forecourts")


# ------------------------------------------------------------------ site finding
def pad(b, cx, cy, minz, maxz, hw, hd):
    """The bar's ground: a soil apron, a paved apron, a concrete pad with a kerb ring.
    The pad top (returned) is the level the bar stands on; bodies run down to 60 cm
    below the lowest traced ground so nothing floats on a slope."""
    gx, gd = hw + 300.0, hd + 300.0
    b.box("apron_soil", "soil", cx, cy, (minz - 60.0 + maxz + 6.0) / 2.0, 2 * gx, 2 * gd, maxz + 66.0 - minz)
    b.box("apron_top", "pave", cx, cy, maxz + 9.0, 2 * gx, 2 * gd, 6.0)
    b.box("pad_body", "concrete", cx, cy, (minz - 60.0 + maxz + 12.0) / 2.0, 2 * hw, 2 * hd, maxz + 72.0 - minz)
    b.box("pad_top", "pave", cx, cy, maxz + 15.0, 2 * hw, 2 * hd, 6.0)
    kz = (minz - 60.0 + maxz + 41.0) / 2.0
    kh = maxz + 101.0 - minz
    b.box("kerb_n", "kerb", cx, cy + hd - 15.0, kz, 2 * hw, 30.0, kh)
    b.box("kerb_s", "kerb", cx, cy - hd + 15.0, kz, 2 * hw, 30.0, kh)
    b.box("kerb_e", "kerb", cx + hw - 15.0, cy, kz, 30.0, 2 * hd, kh)
    b.box("kerb_w", "kerb", cx - hw + 15.0, cy, kz, 30.0, 2 * hd, kh)
    return maxz + 18.0


CANDIDATE_OFFSETS = [(0.0, 0.0)]
for _d in (900.0, 1800.0):
    CANDIDATE_OFFSETS += [(-_d, 0.0), (_d, 0.0), (0.0, -_d), (0.0, _d),
                          (-_d, -_d), (_d, -_d), (-_d, _d), (_d, _d)]


def try_site(batch, clear, rect, inset, district, bar_name, rng, accent_mk, text_rgb, flat_tol):
    """Try candidate sites inside one block rectangle. Returns the centre or None."""
    x0, x1, y0, y1 = rect
    bx, by = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    hw, hd = SITE_HX, SITE_HY
    tag = bar_name.split()[0].lower()
    for dx, dy in CANDIDATE_OFFSETS:
        cx, cy = bx + dx, by + dy
        if (cx - hw < x0 + inset or cx + hw > x1 - inset
                or cy - hd < y0 + inset or cy + hd > y1 - inset):
            continue
        if keepout(cx, cy):
            continue
        pts = [(cx - hw, cy - hd), (cx + hw, cy - hd), (cx - hw, cy + hd),
               (cx + hw, cy + hd), (cx, cy - hd), (cx, cy + hd), (cx - hw, cy), (cx + hw, cy)]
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
        if max(zs) - min(zs) > flat_tol:
            log(f"skip {district} site ({cx:.0f}, {cy:.0f}): ground varies "
                f"{max(zs) - min(zs):.0f} cm under the site")
            continue
        foot = min(zs) - 80.0
        top = max(zs) + WALL_H + 500.0
        gx = hw + 300.0
        if not clear.is_clear(cx - gx, cx + gx, cy - hd - 300.0, cy + hd + 300.0,
                              foot, top, what=f"ice bar {district} ({tag})"):
            continue
        local = Batch()
        snap = dict(COUNT)
        try:
            pz = pad(local, cx, cy, min(zs), max(zs), hw, hd)
            build_bar(local, cx, cy, pz, bar_name, accent_mk, text_rgb, rng)
        except Exception as e:  # noqa: BLE001
            COUNT.clear()
            COUNT.update(snap)
            log(f"ice bar FAILED in {district} ({tag}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
            return None
        clear.claim(cx - gx, cx + gx, cy - hd - 300.0, cy + hd + 300.0, foot, top)
        batch.merge(local)
        bump("ice bars")
        log(f"built {bar_name} in {district} at ({cx:.0f}, {cy:.0f}, pad {pz:.0f})")
        return (cx, cy)
    return None


def neon_rects():
    """The Neon District block rectangles from bayx_east_blocks.json (job 42 writes it),
    globe block NE left out (job 69's globe plaza owns it). None when the file is absent."""
    path = os.path.join(HERE, "bayx_east_blocks.json")
    if not os.path.exists(path):
        log(f"neon blocks file missing ({path}): the Neon District ice bar is skipped")
        return None
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        rects = []
        for blk in data.get("blocks", []):
            if blk.get("name") == "NE":
                continue
            rects.append((blk["name"], (float(blk["x0"]), float(blk["x1"]),
                                        float(blk["y0"]), float(blk["y1"]))))
        return rects or None
    except Exception as e:  # noqa: BLE001
        log(f"neon blocks file unreadable ({e}): the Neon District ice bar is skipped")
        return None


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    # allow_water=True: the whole Neon pad sits inside city_clear's bay-water rect, yet it
    # is a built slab with streets (as jobs 42/43 do). land() still rejects real water.
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    batch = Batch()
    names = Names(BAR_NAMES, BAR_STEMS, "picbx-bar")
    built = []                  # (district, block, name, cx, cy)

    # 1. the Neon District ice bar (cyan accent)
    rects = neon_rects()
    placed = False
    if rects:
        order = sorted(rects, key=lambda r: OP.seed("picbx-neon-" + r[0]))
        for bname, rect in order:
            rng = random.Random(OP.seed("picbx-neon-" + bname))
            bar_name = names.pop()
            at = try_site(batch, clear, rect, 300.0, f"neon block {bname}",
                          bar_name, rng, "glow_blue", (150, 225, 255), FLAT_TOL_NEON)
            if at is not None:
                built.append(("neon", bname, bar_name, at[0], at[1]))
                placed = True
                break
    if not placed:
        SKIPPED.append("neon (nothing fitted)")
        log("neon: no block had room for an ice bar")

    # 2. the Uptown ice bar (warm white accent)
    if len(built) < MAX_BARS:
        placed = False
        try:
            blocks = OP.district_blocks("north")
        except Exception as e:  # noqa: BLE001
            log(f"skip uptown: {e}")
            blocks = []
        for block in sorted(blocks, key=OP.seed):
            rng = random.Random(OP.seed("picbx-uptown-" + block))
            bar_name = names.pop()
            at = try_site(batch, clear, OP.block(block), OP.EDGE_KEEP, f"uptown block {block}",
                          bar_name, rng, "glow_warm", (255, 226, 180), FLAT_TOL_UPTOWN)
            if at is not None:
                built.append(("uptown", block, bar_name, at[0], at[1]))
                placed = True
                break
        if not placed:
            SKIPPED.append("uptown (nothing fitted)")
            log("uptown: no block had room for an ice bar")

    batch.flush()
    log(f"ice bars built: {len(built)}/{MAX_BARS} " +
        (", ".join(f"{n} ({d} {b} @ {x:.0f},{y:.0f})" for d, b, n, x, y in built) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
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
