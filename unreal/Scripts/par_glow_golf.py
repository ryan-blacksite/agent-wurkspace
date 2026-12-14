"""par_glow_golf: Glow-in-the-dark mini golf halls in the Neon District (job 657).

SWARM.md job row 657, word for word:
"| 657 | `par_glow_golf` | Glow-in-the-dark mini golf halls in the Neon District: black-lit holes
with neon props, a lounge bar, arcade corner | `pgldx_` | `City/Paradise/GlowGolf` |  | open |"

Governing text (SWARM.md, the Dec 13 utopia rule, "City build-out" Dec 11 and "Outside
cleanup" Dec 12, plus RULES.md "City build-out rules"): additions only, never move, hide or
delete anything already built; the only actors destroyed are this job's own `pgldx_` prefix at
the start of the run; every spot is checked first with `city_clear.Clearance` and stands on
`clear.ground(x, y)`, never a guessed height; skip and log anything not clear. Nothing is
hidden on this job. Look: a real high-end blacklight golf hall (matte black panels, glass,
steel, neon tubes in cyan/pink/violet/amber), whites/greys/glass/dark metal outside, no
browns, invented names, no people, no real brands. This adds hangout places (golf + bar +
arcade) in the Neon nightlife district without touching what stands.

What it builds (label prefix pgldx_, folder City/Paradise/GlowGolf; existing materials and
the project's real kit meshes only, no new assets, nothing hidden):
- Up to two freestanding glow-golf halls, one per Neon District block interior that fits a
  clear 42 x 38 m site (blocks from bayx_east_blocks.json, the globe block NE left out; flat
  traced ground, never bay water -- the pad sits in city_clear's bay-water rect, so its
  Clearance passes allow_water=True and the ground trace itself rejects water, as jobs
  42/43/643 do). Blocks are tried in seeded order; a block with no fitting spot is logged
  and skipped whole, never half-built.
- Each hall (36 x 32 m, 6.2 m walls, flat roof with a lit name band, a glowing parapet
  strip and rooftop plant) is a glass-fronted hall, entrance south:
  - lobby: twin glass doors under a canopy, host stand, a putter rack, a ball dispenser,
    a SCORES board, pendants, and an arcade corner along the east wall (three cabinets
    with lit screens, marquees, joysticks and buttons);
  - golf floor: nine black-lit holes in three rows of three on dark carpet -- dark turf
    lanes with glowing edges, neon cup rings, flagsticks, numbered tee signs, and one
    neon obstacle per hole (tube arches, a ring tunnel, a planet with its ring, glowing
    mushrooms, a bridge deck, crystal cones), blacklight tube tracks under the ceiling,
    neon wall strips and disc murals, a starfield ceiling;
  - lounge bar along the north wall: a real kit counter, stools and a foot rail, a mirror
    back bar with three lit bottle shelves, pendants, and two sofas with a coffee table
    at its east end.
  Repeated parts are instanced (one ISM actor per part); point lights cast no shadows and
  are capped, the rest of the glow is emissive. No people, no real brands.

Photoreal pass (job 694, pass_par_glow_golf): same prefix, folder and placements.
What changed:
- Real kit meshes where the project has one: the facade, door and mullion glass is
  SM_Pskx_Pane (real 3 cm panes, scaled along the run and height only) on
  SM_Pskx_Mullion mullions, the lounge counter is SM_Pskx_BarBody / BarTop, the stools
  are SM_Pskx_StoolMetal / StoolSeat / StoolBack, the back-bar bottles SM_Pskx_Bottle,
  and the planter planting SM_ext_shrub. Each kit mesh keeps its kit material unless a
  hall material is named.
- Gate fix: the old script flipped the ISM usage flag on shared base materials
  (MaterialEditingLibrary.set_base_material_usage). That edits shared assets, so it is
  gone; nothing is created or changed outside this job's own actors.
- Plainly-wrong fix: the south facade left two 4 m gaps between the corner piers and
  the side walls; dark metal returns close them in the same wall plane.
- Moves (logged at run time): the putter rack sits against the west wall (x -1756, was
  -1690, 73 cm off it); the bar pendants hang about a metre over the counter (z 227,
  was 390, up at the ceiling). Nothing else moved.
- Look: interior wall panel seams with a steel base course, an LED wash inside the
  glass, steel and neon gold instead of brass (no browns), a real entry mat, and the
  bar glasses, taps and ice stand on the kit top's real 111 cm surface.

Run in the live editor (PC session only, after jobs 42-44 on the east pad):
    py "Scripts/par_glow_golf.py"
Log: par_glow_golf.txt next to this script. Safe to re-run: it destroys every pgldx_ actor
first (after every material and mesh path has been loaded, so a missing asset stops the
run before anything is destroyed) and then rebuilds the same halls on the same blocks.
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

P = "pgldx_"
FOLDER = "City/Paradise/GlowGolf"

PD = "/Game/Bay/ParkDetail/"
LX = "/Game/City/StreetLife/"
PLZ = "/Game/City/Plazas/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
NX = "/Game/Bay/East/Infill/"
SKY = "/Game/City/Paradise/SkyPools/"
EXT = "/Game/Exterior/Props/"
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
    "glass": [SF + "M_SF_Glass"],
    "lobbyglass": [RB + "M_RB_LobbyGlass", SF + "M_SF_Glass"],
    "carpet": [SF + "M_SF_IntDark", PLZ + "M_PLZ_StoneDark"],
    "turf": [RB + "M_RBT_Lawn", PD + "MI_ParkX_Grass"],
    "neon_cyan": [SF + "M_SF_NeonCyan"],
    "neon_pink": [SF + "M_SF_NeonPink"],
    "neon_amber": [SF + "M_SF_NeonAmber"],
    "neon_teal": [NX + "M_Neix_NeonTeal"],
    "neon_violet": [NX + "M_Neix_NeonViolet"],
    "neon_ice": [NX + "M_Neix_NeonIce"],
    "neon_gold": [NX + "M_Neix_NeonGold"],
    "glow_cool": [SG + "M_SGN_GlowCool"],
    "glow_white": [SG + "M_SGN_GlowWhite"],
    "glow_green": [SG + "M_SGN_GlowGreen"],
    "glow_warm": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_LampGlow"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "counter_glow": [LX + "M_Lifex_CounterGlow", SG + "M_SGN_GlowWarm"],
    "mirror": [NX + "M_Neix_Mirror", SF + "M_SF_Glass"],
    "bottle_green": [SKY + "M_Pskx_BottleGreen", SF + "M_SF_Glass"],
    "bottle_blue": [SKY + "M_Pskx_BottleBlue", SF + "M_SF_Glass"],
    "fabric_cream": [LX + "M_Lifex_UmbCream"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy"],
    "fabric_sage": [LX + "M_Lifex_UmbSage"],
    "bloom": [PD + "M_ParkX_Bloom"],
}

# The project's real furniture and fixtures (real size at scale 1; pivots as noted).
MESHES = {
    "pane": SKY + "SM_Pskx_Pane",                 # glass 100 long x 3 thick x 100 tall, centred
    "mullion": SKY + "SM_Pskx_Mullion",           # 10 x 8 cm section, 100 tall, centred
    "bar_body": SKY + "SM_Pskx_BarBody",          # 70 x 500 x 104 counter along y, faces +x, base z 0
    "bar_top": SKY + "SM_Pskx_BarTop",            # 92 x 512 x 7 top at z 104, pivot at 0
    "stool_metal": SKY + "SM_Pskx_StoolMetal",    # seat at z 76-84, sitter faces +x
    "stool_seat": SKY + "SM_Pskx_StoolSeat",
    "stool_back": SKY + "SM_Pskx_StoolBack",
    "bottle": SKY + "SM_Pskx_Bottle",             # 32 tall lathed bottle, base at z 0
    "shrub": EXT + "SM_ext_shrub",                # ~1 m strap-leaf shrub, pivot at the soil
}

HALL_NAMES = ["NEON LINKS", "ULTRAVIOLET PUTT", "BLACKLIGHT ALLEY", "VOID GOLF CLUB",
              "AFTERGLOW PUTT", "GLOWZONE LINKS"]
HALL_STEMS = ["Neon", "Ultraviolet", "Blacklight", "Void", "Afterglow", "Glowzone",
              "Prism", "Midnight", "Lumen", "Spectrum"]
HALL_TAILS = ["Links", "Putt Club", "Golf Club", "Alley", "Greens", "Putt"]
# (accent material key, pale text tint) per hall, in build order.
HALL_ACCENTS = [("neon_cyan", (190, 245, 255)), ("neon_pink", (255, 200, 225)),
                ("neon_violet", (225, 205, 255)), ("neon_amber", (255, 230, 190))]
HOLE_ACCENTS = ["neon_cyan", "neon_pink", "neon_violet", "glow_green", "neon_amber",
                "neon_teal", "neon_ice", "neon_gold", "neon_pink"]

SITE_HX, SITE_HY = 2100.0, 1900.0    # paved site half extents: 42 x 38 m
FLAT_TOL = 250.0                     # the east pad is a flat slab
WATER_TOL = 5.0
MAX_HALLS = 2
MAX_LIGHTS = 16

# Hall plan (local frame: centre of the pad, +lx east, +ly north, entrance south).
BW_X = 1800.0        # building half width (36 m)
BW_Y = 1600.0        # building half depth (32 m)
WALL_H = 620.0
CEIL_Z = 560.0
FLOOR = 12.0         # hall carpet top above the pad
PART_Y = -1050.0     # lobby / golf-floor partition line
GOLF_TOP = 15.0      # golf carpet top (3 cm step over the hall floor)
PLOT_TOP = 23.0      # plot slab top
TURF_TOP = 31.0      # putting surface top

LOG = []
COUNT = {}
SKIPPED = []
SEQ = {"text": 0, "light": 0}
M = {}
MESH = {}
_capped = [False]
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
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


def load_meshes():
    """Real kit meshes (existing only). A missing one stops the run before anything is
    destroyed (RULES.md checklist item 8)."""
    for key, path in MESHES.items():
        if not eal.does_asset_exist(path):
            raise RuntimeError(f"required kit mesh missing: {path}")
        sm = unreal.load_asset(path)
        if sm is None:
            raise RuntimeError(f"required kit mesh failed to load: {path}")
        MESH[key] = sm
    log(f"meshes: {len(MESH)} real kit meshes loaded, none created")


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
            n = f"The {self.rng.choice(self.stems)} {self.rng.choice(HALL_TAILS)}"
            if n not in self.used:
                self.used.add(n)
                return n
        raise RuntimeError("no free name")


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent).
    mat None keeps the mesh's own material slots (used by the real kit meshes)."""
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
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("glow", "bulb", "glass", "neon", "counter", "wire")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A hall builds into its own Batch, merged only
    when the whole hall succeeds."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is not None and mk not in MATS:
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

    def cone(self, label, mk, x, y, z, r, h, yaw=0.0, pitch=0.0, roll=0.0):
        if r < 0.3 or h < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, r / 50.0, h / 100.0))

    def mesh(self, label, mk, key, x, y, z, yaw=0.0, pitch=0.0, roll=0.0,
             s=1.0, sx=None, sy=None, sz=None):
        """One instance of a real kit mesh (key into MESHES) at real size: s scales all
        axes, sx/sy/sz override single axes so a pane can grow along its run only."""
        if key not in MESH:
            raise KeyError(f"mesh key {key!r} is not loaded")
        self._put(label, MESHES[key], mk,
                  xform(x, y, z, yaw, pitch, roll,
                        s if sx is None else sx, s if sy is None else sy, s if sz is None else sz))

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
        for (label, mesh, mk), ts in sorted(self.q.items(),
                                           key=lambda kv: (kv[0][0], kv[0][1], kv[0][2] or "")):
            shadow = mk is None or not any(w in mk for w in NO_SHADOW)
            ism_actor(f"{label}_{mk or 'kit'}_{mesh.rsplit('/', 1)[-1]}", mesh, M.get(mk), ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (0 faces +x,
    90 faces +y, -90 faces -y, 180 faces -x)."""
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
    frame yaw (every hall here is built at yaw 0, so in practice axis-aligned)."""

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

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw, pitch, roll)

    def cone(self, label, mk, lx, ly, zc, r, h, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + zc, r, h, self.yaw + yaw, pitch, roll)

    def mesh(self, label, mk, key, lx, ly, z, yaw=0.0, pitch=0.0, roll=0.0,
             s=1.0, sx=None, sy=None, sz=None):
        """A real kit mesh (key into MESHES) at local (lx, ly, z); z is the mesh pivot."""
        x, y = self.world(lx, ly)
        self.b.mesh(label, mk, key, x, y, self.oz + z, self.yaw + yaw, pitch, roll, s, sx, sy, sz)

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
def bollard(f, lx, ly, z0, mk):
    """A slim black path bollard with a glowing neon head under a cap."""
    f.box("boll_base", "black", lx, ly, z0 - 1.0, z0 + 2.0, 18.0, 18.0)
    f.cyl("boll_pole", "black", lx, ly, z0, z0 + 66.0, 5.5)
    f.cyl("boll_band", "steel", lx, ly, z0 + 62.0, z0 + 68.0, 6.5)
    f.cyl("boll_glass", mk, lx, ly, z0 + 67.5, z0 + 84.0, 5.0)
    f.cyl("boll_cap", "black", lx, ly, z0 + 83.5, z0 + 90.0, 7.0)
    bump("bollards")


def planter_box(f, lx, ly, z0):
    """A low stone forecourt planter: stone body, soil, real clipped shrubs and white blooms."""
    f.box("planter_body", "stone", lx, ly, z0, z0 + 52.0, 260.0, 100.0)
    f.box("planter_cap", "stonewhite", lx, ly, z0 + 52.0, z0 + 58.0, 272.0, 112.0)
    f.box("planter_soil", "soil", lx, ly, z0 + 58.0, z0 + 63.0, 232.0, 76.0)
    for i, dx in enumerate((-78.0, 0.0, 78.0)):
        f.mesh("planter_shrub", None, "shrub", lx + dx, ly, z0 + 63.0, yaw=i * 67.0, s=0.55)
    for dx in (-40.0, 40.0):
        f.ell("planter_bloom", "bloom", lx + dx, ly + 18.0, z0 + 72.0, 9.0, 9.0, 7.0)
    bump("planters")


def sofa(f, lx, ly, z0, yaw):
    """A two-seat lounge sofa facing local +y of its own frame (back on the -y side):
    navy upholstery on steel feet, cream seat cushions, navy throw pillows."""
    sf = f.sub(lx, ly, yaw, z0)
    for sx in (-92.0, 92.0):
        for sy in (-30.0, 30.0):
            sf.box("sofa_foot", "black", sx, sy, 0.0, 12.0, 8.0, 8.0)
    sf.box("sofa_base", "fabric_navy", 0.0, 0.0, 12.0, 38.0, 210.0, 84.0)
    sf.box("sofa_back", "fabric_navy", 0.0, -36.0, 38.0, 104.0, 210.0, 12.0)
    for sx in (-101.0, 101.0):
        sf.box("sofa_arm", "fabric_navy", sx, 0.0, 38.0, 72.0, 14.0, 84.0)
    for sx in (-49.0, 49.0):
        sf.box("sofa_cushion", "fabric_cream", sx, 5.0, 38.0, 58.0, 92.0, 66.0)
        sf.box("sofa_pillow", "fabric_navy", sx - 24.0, -20.0, 58.0, 98.0, 40.0, 12.0)
    bump("sofas")


def coffee_table(f, lx, ly, z0):
    """A low stone coffee table on four steel legs with a small vase."""
    tf = f.sub(lx, ly, 0.0, z0)
    tf.box("ctab_top", "stonewhite", 0.0, 0.0, 40.0, 46.0, 140.0, 70.0)
    for sx in (-56.0, 56.0):
        for sy in (-24.0, 24.0):
            tf.box("ctab_leg", "black", sx, sy, 0.0, 40.0, 6.0, 6.0)
    tf.cyl("ctab_vase", "glass", 20.0, 0.0, 46.0, 62.0, 7.0)
    tf.ell("ctab_bloom", "bloom", 20.0, 0.0, 68.0, 13.0, 13.0, 10.0)
    tf.box("ctab_book", "fabric_sage", -34.0, 0.0, 46.0, 50.0, 28.0, 20.0)
    bump("coffee tables")


def pendant(f, lx, ly, ztop, zdrop, r, mk):
    """A hanging disc pendant: a slim rod from the ceiling and a glowing disc."""
    f.cyl("pend_rod", "black", lx, ly, zdrop, ztop, 1.6)
    f.cyl("pend_disc", mk, lx, ly, zdrop - 5.0, zdrop, r)
    f.cyl("pend_rim", "steel", lx, ly, zdrop - 8.0, zdrop - 4.0, r + 1.5)
    bump("pendants")


def host_stand(f, lx, ly, z0):
    """A host's podium by the lobby door with a tilted card."""
    f.box("host_body", "darkmetal", lx, ly, z0, z0 + 108.0, 66.0, 46.0)
    f.box("host_top", "stonewhite", lx, ly, z0 + 108.0, z0 + 115.0, 76.0, 56.0)
    f.boxc("host_card", "stonewhite", lx - 10.0, ly - 12.0, z0 + 128.0, 40.0, 3.0, 28.0, pitch=-18.0)
    f.boxc("host_card_face", "counter_glow", lx - 12.5, ly - 12.0, z0 + 128.0, 34.0, 2.0, 22.0, pitch=-18.0)
    bump("host stands")


def putter_rack(f, lx, ly, z0, n=5):
    """A putter stand against the lobby west wall: end frames, a top bar along y, and
    putters hanging vertical from it (shafts and heads)."""
    f.box("rack_base", "black", lx, ly, z0, z0 + 6.0, 44.0, 340.0)
    for dy in (-150.0, 150.0):
        f.box("rack_end", "darkmetal", lx, ly + dy, z0, z0 + 158.0, 36.0, 10.0)
    f.rod("rack_bar", "steel", lx, ly, z0 + 152.0, 320.0, 2.4, yaw=90.0, pitch=90.0)
    for k in range(n):
        py = ly - 120.0 + k * 60.0
        f.cyl("putter_shaft", "steel", lx, py, z0 + 44.0, z0 + 150.0, 1.5)
        f.box("putter_grip", "black", lx, py, z0 + 150.0, z0 + 162.0, 5.0, 5.0)
        f.box("putter_head", "darkmetal", lx, py, z0 + 36.0, z0 + 44.0, 10.0, 16.0)
        f.ell("putter_ball", "glow_white", lx + 14.0, py, z0 + 5.0, 3.2, 3.2, 3.2)
    bump("putter racks")


def ball_dispenser(f, lx, ly, z0, accent_mk):
    """A ball dispenser by the arcade corner: dark cabinet, glass front with glowing
    balls inside, a dispense slot and a lit header."""
    f.box("dispenser_body", "darkmetal", lx, ly, z0, z0 + 150.0, 56.0, 90.0)
    f.box("dispenser_top", "black", lx, ly, z0 + 150.0, z0 + 158.0, 64.0, 98.0)
    f.box("dispenser_header", accent_mk, lx - 30.0, ly, z0 + 128.0, z0 + 146.0, 4.0, 76.0)
    f.box("dispenser_recess", "black", lx - 29.5, ly, z0 + 58.0, z0 + 122.0, 3.0, 64.0)
    f.box("dispenser_glass", "glass", lx - 39.0, ly, z0 + 58.0, z0 + 122.0, 2.0, 68.0)
    for dy in (-21.0, 0.0, 21.0):
        for dz in (76.0, 98.0):
            f.ell("dispenser_ball", "glow_white", lx - 32.0, ly + dy, z0 + dz, 6.5, 6.5, 6.5)
    f.box("dispenser_slot", "black", lx - 30.0, ly, z0 + 24.0, z0 + 36.0, 4.0, 40.0)
    f.box("dispenser_tray", "steel", lx - 36.0, ly, z0 + 18.0, z0 + 24.0, 16.0, 48.0)
    bump("ball dispensers")


def arcade_cabinet(f, lx, ly, z0, screen_mk, accent_mk):
    """One arcade cabinet against the lobby east wall, facing west (-x): dark body, a
    lit screen and marquee, a control deck with a joystick and buttons, neon side trim."""
    f.box("cab_body", "darkmetal", lx, ly, z0, z0 + 178.0, 84.0, 72.0)
    f.box("cab_kick", "black", lx, ly, z0, z0 + 14.0, 88.0, 76.0)
    f.box("cab_side_strip", accent_mk, lx - 43.0, ly - 37.0, z0 + 30.0, z0 + 150.0, 2.0, 3.0)
    f.box("cab_side_strip_b", accent_mk, lx - 43.0, ly + 37.0, z0 + 30.0, z0 + 150.0, 2.0, 3.0)
    f.box("cab_bezel", "black", lx - 39.0, ly, z0 + 92.0, z0 + 158.0, 8.0, 60.0)
    f.box("cab_screen", screen_mk, lx - 44.5, ly, z0 + 98.0, z0 + 152.0, 3.0, 52.0)
    f.box("cab_marquee", accent_mk, lx - 43.0, ly, z0 + 162.0, z0 + 176.0, 5.0, 64.0)
    f.box("cab_deck", "black", lx - 52.0, ly, z0 + 84.0, z0 + 92.0, 34.0, 64.0)
    f.cyl("cab_joy_stem", "steel", lx - 62.0, ly - 16.0, z0 + 92.0, z0 + 104.0, 1.4)
    f.ell("cab_joy_ball", "neon_pink", lx - 62.0, ly - 16.0, z0 + 108.0, 4.5, 4.5, 4.5)
    for dy in (-4.0, 10.0, 24.0):
        f.cyl("cab_button", "glow_white", lx - 62.0, ly + dy, z0 + 92.0, z0 + 96.0, 3.2)
    bump("arcade cabinets")


def bar_stool(f, lx, ly, z0):
    """A real SkyPools bar stool: steel frame, padded seat and low back, turned to face
    the bar (+y)."""
    f.mesh("stool_metal", "steel", "stool_metal", lx, ly, z0, yaw=90.0)
    f.mesh("stool_seat", "fabric_navy", "stool_seat", lx, ly, z0, yaw=90.0)
    f.mesh("stool_back", "fabric_navy", "stool_back", lx, ly, z0, yaw=90.0)
    bump("bar stools")


# ------------------------------------------------------------------ hole obstacles
def tube_arch(f, xc, accent_mk, radius=105.0, tube_r=11.0, levels=21):
    """A neon tube arch across the lane: overlapping glowing spheres along a semicircle
    in the y-z plane, on dark plinths at the lane edges. The ball putts under it."""
    for s in (-1.0, 1.0):
        f.cyl("arch_plinth", "darkmetal", xc, s * radius, 0.0, 8.0, 17.0)
    for i in range(levels):
        ang = math.radians(8.0 + 164.0 * i / (levels - 1))
        y = -radius * math.cos(ang)
        z = radius * math.sin(ang) + tube_r * 0.4
        f.ell("arch_tube", accent_mk, xc, y, z, tube_r, tube_r, tube_r)
    bump("neon arches")


def ring_tunnel(f, xc, accent_mk, radius=62.0, tube_r=10.0, centre_z=66.0, levels=26):
    """A full neon ring standing on the lane (tube spheres round a circle in the y-z
    plane); the ball putts through its centre."""
    for i in range(levels):
        ang = 2.0 * math.pi * i / levels
        y = radius * math.cos(ang)
        z = centre_z + radius * math.sin(ang)
        f.ell("ring_tube", accent_mk, xc, y, z, tube_r, tube_r, tube_r)
    for s in (-1.0, 1.0):
        f.box("ring_plinth", "darkmetal", xc, s * (radius + tube_r), 0.0, 10.0, 30.0, 24.0)
    bump("ring tunnels")


def planet(f, xc, accent_mk, body_mk):
    """A glowing planet standing in the lane: a sunk orb with a flat ring disc at its
    equator (the ball rolls under the disc, round the orb) and a small moon beside it."""
    f.ell("planet_orb", body_mk, xc, 0.0, 38.0, 42.0, 42.0, 42.0)
    f.cyl("planet_ring", accent_mk, xc, 0.0, 35.0, 40.0, 78.0)
    f.cyl("planet_ring_rim", "darkmetal", xc, 0.0, 40.0, 42.0, 80.0)
    f.ell("planet_moon", accent_mk, xc + 135.0, 52.0, 18.0, 16.0, 16.0, 16.0)
    f.cyl("planet_moon_base", "darkmetal", xc + 135.0, 52.0, 0.0, 6.0, 12.0)
    bump("planets")


def mushrooms(f, xc, accent_mk):
    """Two glowing mushrooms staggered across the lane (serpentine putt): dark stems,
    neon caps with a lit underside."""
    for dx, dy in ((-120.0, -50.0), (120.0, 50.0)):
        f.cyl("mush_stem", "darkmetal", xc + dx, dy, 0.0, 52.0, 10.0, ry=13.0)
        f.cyl("mush_base", "black", xc + dx, dy, 0.0, 7.0, 17.0)
        f.ell("mush_cap", accent_mk, xc + dx, dy, 62.0, 36.0, 36.0, 21.0)
        f.cyl("mush_under", "glow_white", xc + dx, dy, 42.0, 47.0, 30.0)
    bump("mushroom pairs")


def bridge(f, xc, accent_mk):
    """A bridge deck across the lane on side pillars, with a neon tube under the deck;
    the ball putts under it."""
    for s in (-1.0, 1.0):
        f.box("bridge_pillar", "darkmetal", xc, s * 108.0, 0.0, 96.0, 34.0, 30.0)
        f.box("bridge_pillar_cap", "black", xc, s * 108.0, 96.0, 102.0, 40.0, 36.0)
    f.box("bridge_deck", "darkmetal", xc, 0.0, 102.0, 115.0, 130.0, 260.0)
    f.box("bridge_deck_strip", accent_mk, xc, 0.0, 115.0, 117.5, 22.0, 250.0)
    f.rod("bridge_tube", accent_mk, xc, 0.0, 97.0, 150.0, 5.0, pitch=90.0)
    bump("lane bridges")


def crystals(f, xc, accent_mk):
    """A cluster of neon crystal cones at the lane's south edge, on a dark plinth; the
    putt runs north of them."""
    f.cyl("crystal_plinth", "darkmetal", xc, -48.0, 0.0, 9.0, 52.0, ry=34.0)
    f.cone("crystal_big", accent_mk, xc - 16.0, -48.0, 9.0 + 48.0, 30.0, 96.0)
    f.cone("crystal_mid", accent_mk, xc + 26.0, -38.0, 9.0 + 33.0, 21.0, 66.0)
    f.cone("crystal_small", accent_mk, xc + 4.0, -66.0, 9.0 + 23.0, 15.0, 46.0)
    f.ell("crystal_tip", "glow_white", xc - 16.0, -48.0, 9.0 + 99.0, 5.0, 5.0, 6.0)
    bump("crystal clusters")


# ------------------------------------------------------------------ one hole
def build_hole(f, number, px, py, play_dir, accent_mk, text_rgb):
    """One numbered hole on its plot: dark slab, turf lane with glowing edges, tee mat
    and numbered sign, neon cup ring and flag, and its obstacle mid-lane."""
    pf = f.sub(px, py, 0.0, GOLF_TOP)
    pf.box("plot_slab", "black", 0.0, 0.0, 0.0, PLOT_TOP - GOLF_TOP, 880.0, 480.0)
    for cxk in (-420.0, 420.0):
        for cyk in (-220.0, 220.0):
            pf.ell("plot_corner", accent_mk, cxk, cyk, PLOT_TOP - GOLF_TOP + 4.0, 5.0, 5.0, 4.0)
    pf.box("lane_turf", "turf", 0.0, 0.0, PLOT_TOP - GOLF_TOP, TURF_TOP - GOLF_TOP, 760.0, 150.0)
    for s in (-1.0, 1.0):
        pf.box("lane_glow_edge", accent_mk, 0.0, s * 78.0, TURF_TOP - GOLF_TOP,
               TURF_TOP - GOLF_TOP + 3.0, 760.0, 6.0)
    if play_dir > 0:
        tee_x, cup_x = -300.0, 325.0
    else:
        tee_x, cup_x = 300.0, -325.0
    tf = pf.sub(0.0, 0.0, 0.0, TURF_TOP - GOLF_TOP)
    tf.box("tee_mat", "black", tee_x, 0.0, 0.0, 2.5, 150.0, 130.0)
    for s in (-1.0, 1.0):
        tf.ell("tee_marker", accent_mk, tee_x - play_dir * 70.0, s * 62.0, 3.0, 5.0, 5.0, 4.0)
    # cup: neon ring, dark hole, flagstick with a neon flag streaming downwind (+x play)
    tf.cyl("cup_ring", accent_mk, cup_x, 0.0, 0.0, 1.6, 16.0)
    tf.cyl("cup_hole", "black", cup_x, 0.0, 1.6, 2.6, 11.0)
    tf.cyl("flag_pole", "steel", cup_x, 0.0, 2.6, 158.0, 1.9)
    tf.ell("flag_ball", "neon_gold", cup_x, 0.0, 162.0, 3.5, 3.5, 4.0)
    tf.boxc("flag_cloth", accent_mk, cup_x + play_dir * 29.0, 0.0, 142.0, 58.0, 2.0, 30.0)
    # numbered tee sign on the plot's north side, facing back toward the player
    sign_x, sign_y = tee_x, 188.0
    pf.cyl("tee_post", "black", sign_x, sign_y, 0.0, 70.0, 3.2)
    pf.cyl("tee_post_cap", "neon_gold", sign_x, sign_y, 70.0, 74.0, 4.0)
    pf.box("tee_plate", "black", sign_x, sign_y, 74.0, 106.0, 4.0, 48.0)
    if play_dir > 0:
        pf.text("tee_num", str(number), sign_x - 4.0, sign_y, 90.0, 17.0, text_rgb, yaw=180.0)
    else:
        pf.text("tee_num", str(number), sign_x + 4.0, sign_y, 90.0, 17.0, text_rgb, yaw=0.0)
    # obstacle, one kind per hole so all nine read differently
    kind = (number - 1) % 9
    if kind == 0:
        tube_arch(tf, 0.0, accent_mk, radius=105.0)
    elif kind == 1:
        planet(tf, 0.0, accent_mk, "glow_white")
    elif kind == 2:
        mushrooms(tf, 0.0, accent_mk)
    elif kind == 3:
        ring_tunnel(tf, 0.0, accent_mk)
    elif kind == 4:
        bridge(tf, 0.0, accent_mk)
    elif kind == 5:
        crystals(tf, 0.0, accent_mk)
    elif kind == 6:
        tube_arch(tf, -150.0, accent_mk, radius=88.0, levels=17)
        tube_arch(tf, 150.0, accent_mk, radius=88.0, levels=17)
    elif kind == 7:
        planet(tf, -60.0, accent_mk, accent_mk)
    else:
        mushrooms(tf, 0.0, accent_mk)
    bump("holes")


# ------------------------------------------------------------------ lounge bar
def lounge_bar(f, rng, accent_mk, text_rgb):
    """The north-wall lounge bar: real kit counter facing the golf floor, stools, a foot
    rail, and a mirror back bar with three lit bottle shelves. The bartender's aisle
    between counter and back bar is walkable."""
    bar_y = 1330.0
    # real SkyPools counter: four 475 cm segments keep the old 19 m run, front facing south
    seg = 475.0
    for k in range(4):
        bx = -1300.0 + seg * (k + 0.5)
        f.mesh("bar_body", "darkmetal", "bar_body", bx, bar_y, FLOOR, yaw=-90.0, sy=seg / 500.0)
        f.mesh("bar_top", "stonewhite", "bar_top", bx, bar_y, FLOOR, yaw=-90.0, sy=seg / 512.0)
    f.box("bar_led", accent_mk, -350.0, bar_y - 38.0, FLOOR + 98.0, FLOOR + 103.0, 1900.0, 3.0)
    f.rod("bar_footrail", "steel", -350.0, bar_y - 72.0, FLOOR + 26.0, 1840.0, 3.2, pitch=90.0)
    for bx in (-1150.0, -750.0, -350.0, 50.0, 450.0):
        f.box("bar_bracket", "steel", bx, bar_y - 56.0, FLOOR + 22.0, FLOOR + 30.0, 6.0, 36.0)
    for i in range(6):
        bar_stool(f, -1200.0 + i * 340.0, bar_y - 118.0, FLOOR)
    # glassware, a tap tower and an ice bucket stand on the kit top's 111 cm surface
    for i in range(6):
        f.cyl("bar_glass", "glass", -1080.0 + i * 90.0, bar_y - 16.0, FLOOR + 111.0,
              FLOOR + 125.0, 4.2)
    f.cyl("tap_base", "steel", -820.0, bar_y - 34.0, FLOOR + 111.0, FLOOR + 119.0, 10.0)
    f.cyl("tap_tower", "steel", -820.0, bar_y - 34.0, FLOOR + 119.0, FLOOR + 167.0, 4.0)
    for i in range(3):
        f.box("tap_handle", "black", -820.0 + (i - 1) * 17.0, bar_y - 46.0, FLOOR + 157.0,
              FLOOR + 167.0, 6.0, 24.0)
    f.cyl("ice_bucket", "steel", -420.0, bar_y - 20.0, FLOOR + 111.0, FLOOR + 129.0, 13.0)
    f.ell("bucket_bottle", "bottle_green", -420.0, bar_y - 20.0, FLOOR + 139.0, 5.0, 5.0, 12.0)
    bump("bar counters")
    # back bar against the north wall (panel butted to the wall, shelves butted to the panel)
    by = 1520.0
    f.box("backbar_panel", "darkmetal", -350.0, BW_Y - 19.0, FLOOR, FLOOR + 240.0, 1960.0, 8.0)
    f.box("backbar_mirror", "mirror", -350.0, BW_Y - 24.0, FLOOR + 120.0, FLOOR + 212.0, 1500.0, 2.0)
    for mz in (FLOOR + 118.0, FLOOR + 212.0):
        f.box("backbar_mirror_frame", "steel", -350.0, BW_Y - 26.0, mz, mz + 2.0, 1510.0, 3.0)
    for mx in (-1105.0, 405.0):
        f.box("backbar_mirror_frame_v", "steel", mx, BW_Y - 26.0, FLOOR + 118.0, FLOOR + 214.0, 3.0, 3.0)
    f.box("backbar_worktop", "darkmetal", -350.0, by - 34.0, FLOOR, FLOOR + 96.0, 1960.0, 60.0)
    f.box("backbar_worktop_top", "stonewhite", -350.0, by - 34.0, FLOOR + 96.0, FLOOR + 104.0, 1980.0, 68.0)
    f.box("backbar_sign_band", "black", -350.0, BW_Y - 20.0, FLOOR + 452.0, FLOOR + 500.0, 1500.0, 10.0)
    f.text("bar_name", "GLOW BAR", -350.0, BW_Y - 29.0, FLOOR + 476.0, 34.0, text_rgb, yaw=-90.0)
    for row, sz in enumerate((150.0, 270.0, 390.0)):
        f.box("shelf_glass", "glass", -350.0, by + 28.0, FLOOR + sz, FLOOR + sz + 4.0, 1840.0, 56.0)
        f.box("shelf_glow", accent_mk, -350.0, by + 2.0, FLOOR + sz - 6.0, FLOOR + sz, 1840.0, 3.0)
        x = -1220.0 + (row % 2) * 22.0
        while x < 520.0:
            f.mesh("bottle", rng.choice(("bottle_green", "bottle_blue")), "bottle",
                   x, by + 28.0, FLOOR + sz + 4.0, yaw=rng.uniform(0.0, 360.0))
            x += rng.uniform(42.0, 56.0)
    bump("back bars")
    # pendants over the counter (about a metre over the top, not up at the ceiling)
    for px in (-950.0, -350.0, 250.0):
        pendant(f, px, bar_y - 10.0, CEIL_Z, FLOOR + 215.0, 20.0, accent_mk)
    f.light("bar_light", -350.0, bar_y - 160.0, FLOOR + 330.0, 90.0, 1400.0, (255, 195, 145))
    bump("bars")


# ------------------------------------------------------------------ the hall
def build_hall(b, cx, cy, pz, name, accent_mk, text_rgb, rng):
    """One glow-golf hall at (cx, cy) standing on pad top pz. Frame origin is the pad
    centre; the entrance faces south (-y)."""
    f = Frame(b, cx, cy, pz, 0.0)

    # ---- shell: floor, walls, ceiling, roof
    f.box("floor", "carpet", 0.0, 0.0, 0.0, FLOOR, 3600.0, 3200.0)
    for sx in (-BW_X, BW_X):
        f.box("wall_side", "darkmetal", sx, 0.0, 0.0, WALL_H, 30.0, 3230.0)
        # exterior panel reveal proud of the side wall, so the long walls read as built panels
        f.box("wall_reveal", "black", sx + (17.0 if sx > 0 else -17.0), 0.0, 296.0, 304.0, 4.0, 3200.0)
    f.box("wall_north", "darkmetal", 0.0, BW_Y, 0.0, WALL_H, 3630.0, 30.0)
    # interior wall finish: black panel seams and a steel base course (proud of the wall face)
    for sx in (-1.0, 1.0):
        f.box("wall_base", "black", sx * (BW_X - 16.5), 0.0, FLOOR, FLOOR + 108.0, 3.0, 3160.0)
        f.box("wall_base_trim", "steel", sx * (BW_X - 17.0), 0.0, FLOOR + 108.0, FLOOR + 112.0, 4.0, 3160.0)
        for sy in range(-1400, 1401, 200):
            f.box("wall_seam", "black", sx * (BW_X - 15.5), float(sy),
                  FLOOR + 112.0, CEIL_Z - 10.0, 1.0, 3.0)
    for sx in range(-1700, 1701, 200):
        f.box("wall_seam_n", "black", float(sx), BW_Y - 15.5,
              FLOOR + 112.0, CEIL_Z - 10.0, 3.0, 1.0)
    f.box("ceiling", "black", 0.0, 0.0, CEIL_Z, WALL_H, 3570.0, 3170.0)
    f.box("roof_slab", "darkmetal", 0.0, 0.0, WALL_H, WALL_H + 80.0, 3720.0, 3320.0)
    f.box("roof_top", "concrete", 0.0, 0.0, WALL_H + 80.0, WALL_H + 88.0, 3520.0, 3120.0)
    # glowing strip along the south parapet and rooftop plant
    f.box("parapet_glow", accent_mk, 0.0, -1662.0, WALL_H + 34.0, WALL_H + 44.0, 3400.0, 4.0)
    for rx, rw, rd in ((-1050.0, 320.0, 190.0), (150.0, 240.0, 160.0), (1050.0, 300.0, 180.0)):
        f.box("roof_plant", "darkmetal", rx, 850.0, WALL_H + 88.0, WALL_H + 178.0, rw, rd)
        for k in range(4):
            f.box("roof_vent", "black", rx, 850.0 - rd / 2.0 - 1.0,
                  WALL_H + 108.0 + k * 16.0, WALL_H + 116.0 + k * 16.0, rw - 40.0, 2.0)
    f.cyl("roof_exhaust", "steel", -1050.0, 850.0, WALL_H + 178.0, WALL_H + 228.0, 26.0)
    bump("roof plant", 3)

    # ---- south facade: neon-clad corner piers, glass front, doors, sign band
    for sx in (-1300.0, 1300.0):
        f.box("pier_core", "black", sx, -BW_Y, 0.0, WALL_H, 200.0, 40.0)
        f.box("pier_glow", accent_mk, sx, -BW_Y - 22.0, 30.0, WALL_H - 30.0, 14.0, 4.0)
    # the facade was 4 m short of each side wall: close the two returns in the same plane
    for sx in (-1592.5, 1592.5):
        f.box("facade_return", "darkmetal", sx, -BW_Y, 0.0, WALL_H, 385.0, 30.0)
    f.box("facade_sill", "black", 0.0, -BW_Y + 8.0, 0.0, 24.0, 2400.0, 36.0)
    f.box("facade_head", "darkmetal", 0.0, -BW_Y + 5.0, 520.0, WALL_H, 2400.0, 30.0)
    for gx in (-680.0, 680.0):
        f.mesh("facade_glass", "lobbyglass", "pane", gx, -BW_Y, 272.0, sx=10.6, sz=4.96)
        f.box("facade_glow", accent_mk, gx, -BW_Y + 11.0, 25.0, 29.0, 1040.0, 3.0)
    for mx in (-1200.0, -950.0, -700.0, -450.0, -200.0, -140.0, 140.0, 200.0, 450.0, 700.0, 950.0, 1200.0):
        f.mesh("facade_mullion", "darkmetal", "mullion", mx, -BW_Y, 266.0, sz=5.08)
    for gx in (-680.0, 680.0):
        f.box("facade_transom", "darkmetal", gx, -BW_Y, 296.0, 304.0, 1060.0, 10.0)
    for dx in (-69.0, 69.0):
        f.mesh("door_glass", "lobbyglass", "pane", dx, -BW_Y, 259.0, sx=1.26, sz=4.5)
        f.box("door_frame_t", "darkmetal", dx, -BW_Y, 484.0, 494.0, 134.0, 8.0)
        f.box("door_frame_b", "darkmetal", dx, -BW_Y, FLOOR + 12.0, FLOOR + 22.0, 134.0, 8.0)
    for mx in (-134.0, -4.0, 4.0, 134.0):
        f.box("door_stile", "darkmetal", mx, -BW_Y, FLOOR, 494.0, 8.0, 8.0)
    for hx in (-20.0, 20.0):
        f.cyl("door_handle", "steel", hx, -BW_Y - 14.0, 180.0, 270.0, 2.2)
        for hz in (188.0, 262.0):
            f.box("door_handle_arm", "steel", hx, -BW_Y - 6.0, hz, hz + 4.0, 4.0, 15.0)
    # one 12 cm entrance step from the pad up to the hall floor, with a steel nosing
    f.box("entry_step", "concrete", 0.0, -BW_Y - 25.0, 0.0, FLOOR, 340.0, 50.0)
    f.box("entry_step_nose", "steel", 0.0, -BW_Y - 48.0, FLOOR - 2.0, FLOOR, 342.0, 4.0)
    bump("facade doors", 2)
    f.box("sign_band", "black", 0.0, -BW_Y - 16.0, 528.0, 606.0, 2200.0, 12.0)
    f.text("sign_name", name, 0.0, -BW_Y - 25.0, 567.0, 56.0, text_rgb, yaw=-90.0)
    f.box("sign_strip", accent_mk, 0.0, -BW_Y - 11.0, 520.0, 527.0, 2400.0, 3.0)
    f.box("blade_arm", "darkmetal", 560.0, -BW_Y - 50.0, 452.0, 462.0, 10.0, 110.0)
    f.box("blade_sign", "black", 560.0, -BW_Y - 165.0, 400.0, 464.0, 12.0, 230.0)
    f.text("blade_name", "GLOW GOLF", 570.0, -BW_Y - 165.0, 432.0, 27.0, text_rgb, yaw=0.0)
    f.text("blade_name_b", "GLOW GOLF", 550.0, -BW_Y - 165.0, 432.0, 27.0, text_rgb, yaw=180.0)

    # ---- entrance canopy, forecourt path, planters and bollards
    f.box("canopy", "darkmetal", 0.0, -BW_Y - 140.0, 322.0, 332.0, 720.0, 280.0)
    f.box("canopy_top", "stonewhite", 0.0, -BW_Y - 140.0, 332.0, 338.0, 680.0, 240.0)
    f.box("canopy_strip", accent_mk, 0.0, -BW_Y - 282.0, 310.0, 322.0, 720.0, 4.0)
    for px in (-320.0, 320.0):
        f.box("canopy_post", "darkmetal", px, -BW_Y - 260.0, 0.0, 322.0, 10.0, 10.0)
        f.cyl("canopy_down", "bulb_warm", px * 0.55, -BW_Y - 140.0, 314.0, 322.0, 9.0)
    f.light("entry_light", 0.0, -BW_Y - 180.0, 290.0, 70.0, 1100.0, (255, 205, 150))
    bump("canopies")
    f.box("fore_path", "field", 0.0, -1750.0, 0.0, 2.0, 320.0, 300.0)
    planter_box(f, -720.0, -1750.0, 0.0)
    planter_box(f, 720.0, -1750.0, 0.0)
    for bx in (-230.0, 230.0):
        for by in (-1680.0, -1840.0):
            bollard(f, bx, by, 0.0, accent_mk)
    bump("forecourts")

    # ---- lobby (ly -1600..-1050): host stand, putter rack, dispenser, arcade corner
    # threshold strip at the doors and a steel-edged entry mat inside them
    f.box("threshold", "steel", 0.0, -BW_Y + 13.0, FLOOR, FLOOR + 3.0, 300.0, 26.0)
    f.box("entry_mat", "fabric_navy", 0.0, -BW_Y + 280.0, FLOOR, FLOOR + 2.0, 340.0, 180.0)
    for ex, ey, esx, esy in ((0.0, 94.0, 344.0, 4.0), (0.0, -94.0, 344.0, 4.0),
                             (174.0, 0.0, 4.0, 184.0), (-174.0, 0.0, 4.0, 184.0)):
        f.box("entry_mat_edge", "steel", ex, -BW_Y + 280.0 + ey, FLOOR, FLOOR + 2.2, esx, esy)
    host_stand(f, -460.0, -BW_Y + 190.0, FLOOR)
    # moved from x -1690 (73 cm off the wall) to sit against the west wall, as its note says
    log("photoreal pass: putter rack moved to the west wall (x -1756, was -1690)")
    putter_rack(f, -1756.0, -1325.0, FLOOR)
    ball_dispenser(f, 1580.0, -BW_Y + 120.0, FLOOR, accent_mk)
    # arcade corner: three cabinets against the east wall, facing west
    cab_screens = [accent_mk, "neon_pink", "neon_ice"]
    for k, cy_k in enumerate((-1480.0, -1330.0, -1180.0)):
        arcade_cabinet(f, BW_X - 60.0, cy_k, FLOOR, cab_screens[k % 3], accent_mk)
    f.text("arcade_name", "ARCADE", BW_X - 26.0, -1330.0, FLOOR + 238.0, 30.0, text_rgb, yaw=180.0)
    f.box("arcade_strip", accent_mk, BW_X - 20.0, -1330.0, FLOOR + 262.0, FLOOR + 266.0, 4.0, 480.0)
    pendant(f, -750.0, -1325.0, CEIL_Z, 320.0, 18.0, "bulb_warm")
    pendant(f, 250.0, -1325.0, CEIL_Z, 320.0, 18.0, "bulb_warm")
    f.light("lobby_light", -300.0, -1325.0, FLOOR + 300.0, 80.0, 1500.0, (255, 200, 140))
    f.light("facade_light", 0.0, -BW_Y + 150.0, 260.0, 60.0, 900.0, (190, 220, 255))
    bump("lobbies")

    # ---- partition between lobby and golf floor: half walls, a neon portal, a scoreboard
    for px0, px1 in ((-1770.0, -300.0), (300.0, 1770.0)):
        pcx = (px0 + px1) / 2.0
        pw = px1 - px0
        f.box("part_wall", "darkmetal", pcx, PART_Y, FLOOR, FLOOR + 210.0, pw, 24.0)
        f.box("part_top", accent_mk, pcx, PART_Y, FLOOR + 210.0, FLOOR + 216.0, pw, 28.0)
    for px in (-300.0, 300.0):
        f.box("portal_pillar", "black", px, PART_Y, FLOOR, FLOOR + 318.0, 26.0, 26.0)
        f.box("portal_pillar_glow", accent_mk, px, PART_Y - 14.0, FLOOR + 30.0,
              FLOOR + 290.0, 8.0, 3.0)
    f.box("portal_beam", "darkmetal", 0.0, PART_Y, FLOOR + 288.0, FLOOR + 336.0, 652.0, 30.0)
    f.box("portal_strip", accent_mk, 0.0, PART_Y - 17.0, FLOOR + 288.0, FLOOR + 294.0, 652.0, 3.0)
    f.text("portal_name", "PUTT IN THE DARK", 0.0, PART_Y - 20.0, FLOOR + 312.0, 30.0, text_rgb, yaw=-90.0)
    f.box("score_panel", "black", -950.0, PART_Y - 15.0, FLOOR + 108.0, FLOOR + 188.0, 520.0, 6.0)
    f.box("score_frame", accent_mk, -950.0, PART_Y - 15.0, FLOOR + 188.0, FLOOR + 192.0, 528.0, 8.0)
    f.text("score_name", "SCORES", -950.0, PART_Y - 23.0, FLOOR + 148.0, 27.0, text_rgb, yaw=-90.0)
    bump("partitions")

    # ---- golf floor: carpet platform, neon border, nine holes
    f.box("golf_carpet", "carpet", 0.0, 0.0, FLOOR, GOLF_TOP, 3540.0, 2100.0)
    f.box("golf_edge_s", accent_mk, 0.0, -1046.0, GOLF_TOP, GOLF_TOP + 2.0, 3540.0, 6.0)
    f.box("golf_edge_n", accent_mk, 0.0, 1046.0, GOLF_TOP, GOLF_TOP + 2.0, 3540.0, 6.0)
    for sx in (-1766.0, 1766.0):
        f.box("golf_edge_side", accent_mk, sx, 0.0, GOLF_TOP, GOLF_TOP + 2.0, 6.0, 2100.0)
    number = 0
    for row, py in enumerate((-640.0, 0.0, 640.0)):
        play_dir = 1 if row % 2 == 0 else -1
        cols = (-1080.0, 0.0, 1080.0) if play_dir > 0 else (1080.0, 0.0, -1080.0)
        for px in cols:
            number += 1
            build_hole(f, number, px, py, play_dir, HOLE_ACCENTS[(number - 1) % 9], text_rgb)
    bump("golf floors")

    # ---- blacklight tracks, wall strips, murals, starfield
    for ty in (-640.0, 0.0, 640.0):
        f.box("beam", "darkmetal", 0.0, ty, CEIL_Z - 60.0, CEIL_Z, 3540.0, 40.0)
        f.box("uv_housing", "black", 0.0, ty, CEIL_Z - 130.0, CEIL_Z - 118.0, 3000.0, 34.0)
        f.rod("uv_tube", "neon_violet", 0.0, ty, CEIL_Z - 133.0, 2900.0, 4.5, pitch=90.0)
        for hx in (-1200.0, 0.0, 1200.0):
            f.cyl("uv_hanger", "steel", hx, ty, CEIL_Z - 118.0, CEIL_Z - 60.0, 2.0)
    f.light("uv_light", 0.0, 0.0, 400.0, 120.0, 1900.0, (170, 120, 255))
    bump("uv tracks", 3)
    for sx, mk in ((-1.0, accent_mk), (1.0, "neon_violet")):
        f.box("wall_strip", mk, sx * (BW_X - 18.0), 0.0, 292.0, 300.0, 6.0, 3000.0)
    accent2 = "neon_pink" if accent_mk != "neon_pink" else "neon_cyan"
    f.rod("mural_disc_w", "neon_pink", -BW_X + 20.0, 250.0, 300.0, 10.0, 115.0, pitch=90.0)
    f.rod("mural_disc_w2", accent_mk, -BW_X + 20.0, 250.0, 300.0, 12.0, 62.0, pitch=90.0)
    f.rod("mural_disc_e", "neon_cyan", BW_X - 20.0, 250.0, 300.0, 10.0, 115.0, pitch=90.0)
    f.rod("mural_disc_e2", accent2, BW_X - 20.0, 250.0, 300.0, 12.0, 62.0, pitch=90.0)
    bump("wall murals", 2)
    for _ in range(70):
        sx = rng.uniform(-1600.0, 1600.0)
        sy = rng.uniform(-1450.0, 1450.0)
        sr = rng.uniform(3.0, 5.0)
        f.ell("star", rng.choice(("glow_white", "neon_violet", accent_mk)),
              sx, sy, CEIL_Z - 3.0, sr, sr, sr)
    bump("ceiling stars", 70)

    # ---- lounge bar and its sofas at the east end of the bar strip
    lounge_bar(f, rng, accent_mk, text_rgb)
    f.box("lounge_rug", "fabric_navy", 1080.0, 1300.0, FLOOR, FLOOR + 2.0, 620.0, 520.0)
    sofa(f, 1080.0, 1465.0, FLOOR, 180.0)       # faces south, toward the golf floor
    sofa(f, 1080.0, 1135.0, FLOOR, 0.0)         # faces north, toward the other sofa
    coffee_table(f, 1080.0, 1300.0, FLOOR + 2.0)
    bump("lounge groups")


# ------------------------------------------------------------------ site finding
def pad(b, cx, cy, minz, maxz, hw, hd):
    """The hall's ground: a soil apron, a paved apron, a concrete pad with a kerb ring.
    The pad top (returned) is the level the hall stands on; bodies run down to 60 cm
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


def try_site(batch, clear, rect, inset, district, hall_name, rng, accent_mk, text_rgb):
    """Try candidate sites inside one block rectangle. Returns the centre or None."""
    x0, x1, y0, y1 = rect
    bx, by = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    hw, hd = SITE_HX, SITE_HY
    tag = hall_name.split()[0].lower()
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
        if max(zs) - min(zs) > FLAT_TOL:
            log(f"skip {district} site ({cx:.0f}, {cy:.0f}): ground varies "
                f"{max(zs) - min(zs):.0f} cm under the site")
            continue
        foot = min(zs) - 80.0
        top = max(zs) + WALL_H + 500.0
        gx, gd = hw + 300.0, hd + 300.0
        if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd,
                              foot, top, what=f"glow hall {district} ({tag})"):
            continue
        local = Batch()
        snap = dict(COUNT)
        try:
            pz = pad(local, cx, cy, min(zs), max(zs), hw, hd)
            build_hall(local, cx, cy, pz, hall_name, accent_mk, text_rgb, rng)
        except Exception as e:  # noqa: BLE001
            COUNT.clear()
            COUNT.update(snap)
            log(f"glow hall FAILED in {district} ({tag}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
            return None
        clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, top)
        batch.merge(local)
        bump("glow halls")
        log(f"built {hall_name} in {district} at ({cx:.0f}, {cy:.0f}, pad {pz:.0f})")
        return (cx, cy)
    return None


def neon_rects():
    """The Neon District block rectangles from bayx_east_blocks.json (job 42 writes it),
    globe block NE left out (job 69's globe plaza owns it). None when the file is absent."""
    path = os.path.join(HERE, "bayx_east_blocks.json")
    if not os.path.exists(path):
        log(f"neon blocks file missing ({path}): the Neon District glow halls are skipped")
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
        log(f"neon blocks file unreadable ({e}): the Neon District glow halls are skipped")
        return None


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run
    load_meshes()               # same for the real kit meshes
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    # allow_water=True: the whole Neon pad sits inside city_clear's bay-water rect, yet it
    # is a built slab with streets (as jobs 42/43 do). land() still rejects real water.
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    batch = Batch()
    names = Names(HALL_NAMES, HALL_STEMS, "pgldx-hall")
    built = []                  # (district, block, name, cx, cy)

    rects = neon_rects()
    if rects:
        order = sorted(rects, key=lambda r: OP.seed("pgldx-neon-" + r[0]))
        for bname, rect in order:
            if len(built) >= MAX_HALLS:
                break
            rng = random.Random(OP.seed("pgldx-neon-" + bname))
            hall_name = names.pop()
            accent_mk, text_rgb = HALL_ACCENTS[len(built) % len(HALL_ACCENTS)]
            at = try_site(batch, clear, rect, 300.0, f"neon block {bname}",
                          hall_name, rng, accent_mk, text_rgb)
            if at is not None:
                built.append(("neon", bname, hall_name, at[0], at[1]))
    if not built:
        SKIPPED.append("neon (nothing fitted)")
        log("neon: no block had room for a glow hall")

    batch.flush()
    placed = f"{len(built)}/{MAX_HALLS} " + (", ".join(
        f"{n} ({d} {b} @ {x:.0f},{y:.0f})" for d, b, n, x, y in built) or "none")
    log(f"glow halls built: {placed}")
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
