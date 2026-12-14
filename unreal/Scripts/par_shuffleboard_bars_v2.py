"""par_shuffleboard_bars_v2: Shuffleboard bars (requeued) (job 1090 of the office swarm).

SWARM.md job row 1090, word for word:
"| 1090 | `par_shuffleboard_bars_v2` | Shuffleboard bars (requeued): long shuffleboard tables,
booths and a rooftop deck | `psb2x_` | `City/Paradise/ShuffleboardBars2` |  | open |"

Governing text: unreal/Jobs/RULES.md ("Two rules, then build", Dec 14) and the city build-out
rules in the same file, plus Ryan's utopia rule (Dec 13): additions only, new hangout places,
never tear out, move or hide anything already built. Own label prefix and folder only, made-up
materials are never edited (existing materials and engine shapes only, no new assets),
`city_clear.Clearance` before every site, stand on `clear.ground(x, y)`, skip and log any spot
that is not clear, clear of the River Walk keep-out, never on Ryan's tower or inside another
job's footprint, keep out of the tower and office folders named in RULES.md. Invented names,
no people, no real brands, no browns on furniture. No save, delete or shell calls in this
script; the only actors destroyed are its own psb2x_ prefix, at the start of the run.

What it builds (label prefix psb2x_, folder City/Paradise/ShuffleboardBars2; repeated parts are
instanced, one ISM actor per part; point lights cast no shadows and are capped, the rest of the
night glow is emissive):
- Up to two shuffleboard bars, one in ring 2 and one in ring 3, each on the first fitting block
  found at run time (district order below). A site is 52 x 64 m, tried flat and rotated, at the
  block centre and a few offsets inside the block line (at least 5 m in), on dry traced land
  with at most 250 cm of ground spread. A district with no fitting block is logged and the next
  is tried; a bar that cannot be built is skipped whole, never half.
  Ring 2 districts tried: sports, gardens, wellness, techpark, oldtown, hillside.
  Ring 3: resort, lakeside, campus, market, music, cinema, fashion, estates.
- Each bar: a paved forecourt and gated entrance sign with a lit invented name; an open-sided
  hall pavilion (stone floor, black columns, glass front with doors, slatted back wall, deep
  roof slab with beams, pendants and a lit fascia sign) holding three long shuffleboard tables
  (cabinet bases, pale playing surfaces with dark gutters and brass rail trim, a tapered
  scoring end, puck piles in red and navy, abacus scorers with beads, leaning cues and a
  suspended lamp bar over each table), booth rows along both side walls (high banquettes with
  dividers, tables and opposite chairs), and a long bar along the back wall (stone counter with
  brass foot rail, lit back bar with bottle shelves, six stools);
- an external stair up the east side to a proper rooftop deck on the hall roof: stone deck,
  low parapet with a glass rail and steel handrail, a pergola with lounge sofas and a fire
  bowl under festoon lights, a rooftop bar counter, cafe tables with parasols, one more long
  shuffleboard table under a shade sail, and planter palms;
- a south patio terrace (cafe tables and parasols, lounge sofas, a fire bowl, festoon lights),
  bollard path lights, lanterns, flag poles, a pylon sign, planter beds, palms, shrubs and
  flowers on the grass margins. No people, no real brands.

Run in the live editor (PC session only):
    py "Scripts/par_shuffleboard_bars_v2.py"
Log: par_shuffleboard_bars_v2.txt next to this script. Safe to re-run: it destroys every psb2x_
actor first (after every reused asset path has been loaded, so a missing asset stops the run
before anything is destroyed) and then rebuilds the same bars on the same blocks.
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

P = "psb2x_"
FOLDER = "City/Paradise/ShuffleboardBars2"

PD = "/Game/Bay/ParkDetail/"
BAY = "/Game/Bay/"
PLZ = "/Game/City/Plazas/"
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
# Existing materials only, first choice first. Every path checked under unreal/Content/.
MATS = {
    "grass": [PD + "MI_ParkX_Grass"],
    "soil": [PLZ + "M_PLZ_Soil", LX + "M_Lifex_Soil"],
    "mulch": [PD + "MI_ParkX_Mulch"],
    "pave": [PD + "MI_ParkX_Pave"],
    "court": [LX + "M_Lifex_PaverField", PD + "MI_ParkX_Pave"],
    "line": [SG + "M_SGN_ReflWhite"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "white": [PLZ + "M_PLZ_White"],
    "stonedark": [PLZ + "M_PLZ_StoneDark"],
    "stone": [PLZ + "M_PLZ_Stone"],
    "stonewhite": [BAY + "MI_Bay_StoneWhite", PLZ + "M_PLZ_White"],
    "black": [LX + "M_Lifex_Black"],
    "darkmetal": [PLZ + "M_PLZ_DarkMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass"],
    "bottle": [SF + "M_SF_Bottle"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "glow_warm": [SG + "M_SGN_GlowWarm"],
    "glow_white": [SG + "M_SGN_GlowWhite"],
    "glow_cool": [SG + "M_SGN_GlowCool"],
    "wire": [LX + "M_Lifex_Wire"],
    "fabric_cream": [LX + "M_Lifex_UmbCream"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy"],
    "fabric_sage": [LX + "M_Lifex_UmbSage"],
    "fabric_teal": [LX + "M_Lifex_AwningTeal"],
    "fabric_red": [SF + "M_SF_AwningRed"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "bloom": [PD + "M_ParkX_Bloom"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
    "rock": [BAY + "MI_Bay_Rock"],
    "neon_cyan": [SF + "M_SF_NeonCyan"],
}
MESHES = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

SITE_NAMES = ["THE LONG SLIDE", "DECK AND DISC", "SHUFFLE HOUSE"]
CLUB_NAMES = ["PUCK AND POUR", "THE TEN ZONE", "GUTTER CLUB"]
ACCENTS = ["fabric_teal", "fabric_red", "fabric_navy"]
RING2_ORDER = ["sports", "gardens", "wellness", "techpark", "oldtown", "hillside"]
RING3_ORDER = ["resort", "lakeside", "campus", "market", "music", "cinema", "fashion", "estates"]

SITE_HW, SITE_HD = 2600.0, 3200.0       # half extents of one site (52 x 64 m)
FLAT_TOL = 250.0                       # max traced ground spread under a site (cm)
WATER_TOL = 5.0
PLAZA_H = 8.0                          # hardscape top above the ground (cm)
HALL_CX, HALL_CY = 0.0, 500.0          # hall centre, local
HALL_W, HALL_D = 3600.0, 2600.0        # hall footprint (x by y)
WALL_H = 480.0                         # hall wall height above its floor
ROOF_Z = WALL_H + 40.0                 # top of the roof slab, above hall floor
MAX_SITES = 2
MAX_LIGHTS = 16
MAX_BLOCKS = 12                        # blocks tried per district before moving on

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
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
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
    return a


NO_SHADOW = ("glow", "bulb", "glass", "wire", "line", "bloom", "flower", "neon")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A bar builds into its own Batch, merged only
    when the whole bar succeeds."""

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

    def mesh(self, label, key, x, y, z, yaw, scale):
        self._put(label, MESHES[key], None, xform(x, y, z, yaw, 0.0, 0.0, scale, scale, scale))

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

    def tube(self, label, mk, a, b, r):
        """A round tube from local point a to b (each (lx, ly, lz))."""
        dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 0.5 or r < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(math.hypot(dx, dy), dz))
        x, y = self.world((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0)
        self.b.cyl(label, mk, x, y, self.oz + (a[2] + b[2]) / 2.0, ln, r,
                   self.yaw + yaw, pitch, 0.0)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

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


# ------------------------------------------------------------------ planting and furniture
def shrub_at(f, rng, lx, ly, z0, scale=0.8):
    f.mesh("shrub", "shrub", lx, ly, z0, rng.uniform(0.0, 360.0), scale * rng.uniform(0.9, 1.15))
    bump("shrubs")


def flower_dot(f, rng, lx, ly, z0):
    mk = rng.choice(("bloom", "flower_white", "flower_red", "flower_gold"))
    f.ell("flower", mk, lx, ly, z0 + 7.0, 9.0, 9.0, 7.0)
    bump("flower dots")


def palm_at(f, rng, lx, ly, z0, scale=None):
    """A palm in a low round stone planter ring, with a shrub at its foot."""
    s = scale or rng.uniform(0.95, 1.35)
    f.cyl("palm_ring", "planter", lx, ly, z0, z0 + 16.0, 78.0)
    f.cyl("palm_soil", "soil", lx, ly, z0 + 16.0, z0 + 20.0, 66.0)
    f.mesh("palm", "palm", lx, ly, z0 + 18.0, rng.uniform(0.0, 360.0), s)
    f.mesh("shrub", "shrub", lx + 140.0, ly + 60.0, z0, rng.uniform(0.0, 360.0), rng.uniform(0.55, 0.75))
    bump("palms")


def planter_box(f, rng, lx, ly, z0, yaw=0.0):
    """A stone planter with soil and three shrubs."""
    pf = f.sub(lx, ly, yaw, z0)
    pf.box("plant_body", "planter", 0.0, 0.0, 0.0, 40.0, 64.0, 180.0)
    pf.box("plant_soil", "soil", 0.0, 0.0, 40.0, 44.0, 52.0, 168.0)
    for v in (-55.0, 0.0, 55.0):
        pf.mesh("shrub", "shrub", 0.0, v, 44.0, rng.uniform(0.0, 360.0), rng.uniform(1.1, 1.35))
    bump("planters")


def bench(f, lx, ly, z0, yaw=0.0):
    """A stone bench: pale slats on steel end frames, backrest on the -ly side."""
    bf = f.sub(lx, ly, yaw, z0)
    for sy in (-24.0, 0.0, 24.0):
        bf.box("bench_seat", "concrete", 0.0, sy, 44.0, 49.0, 200.0, 18.0)
    for z0b, z1b in ((68.0, 76.0), (92.0, 100.0)):
        bf.box("bench_back", "concrete", 0.0, -36.0, z0b, z1b, 200.0, 6.0)
    for sx in (-88.0, 88.0):
        bf.box("bench_leg", "darkmetal", sx, 0.0, 0.0, 44.0, 8.0, 62.0)
        bf.box("bench_backpost", "darkmetal", sx, -42.0, 44.0, 100.0, 4.0, 2.0)
    bump("benches")


def parasol(f, lx, ly, z0, mk="fabric_cream"):
    """A market parasol: a black pole, four sloped fabric panels and a brass finial."""
    f.cyl("par_pole", "black", lx, ly, z0, z0 + 240.0, 2.5)
    for k in range(4):
        a = k * 90.0
        cx, cy = rel(lx, ly, a, 70.0, 0.0)
        f.boxc("par_panel", mk, cx, cy, z0 + 232.0 + k * 0.12, 150.0, 200.0, 2.0, yaw=a, pitch=-12.0)
    f.cyl("par_finial", "brass", lx, ly, z0 + 240.0, z0 + 254.0, 3.0)
    bump("parasols")


def cafe_table(f, lx, ly, z0, mk, para=True):
    """A round cafe table with two stools and (optionally) a parasol."""
    f.cyl("cafe_base", "black", lx, ly, z0, z0 + 3.0, 24.0)
    f.cyl("cafe_post", "black", lx, ly, z0 + 3.0, z0 + 72.0, 3.0)
    f.cyl("cafe_top", "stonewhite", lx, ly, z0 + 72.0, z0 + 76.0, 38.0)
    for sgn, dyaw in ((1.0, 180.0), (-1.0, 0.0)):
        cf = f.sub(lx + sgn * 78.0, ly, dyaw, z0)
        cf.box("stool_seat", mk, 0.0, 0.0, 62.0, 70.0, 44.0, 44.0)
        cf.cyl("stool_post", "steel", 0.0, 0.0, 4.0, 62.0, 3.5)
        cf.cyl("stool_foot", "steel", 0.0, 0.0, 0.0, 4.0, 16.0)
    if para:
        parasol(f, lx, ly, z0 + 76.0, mk)
    for a in (0.0, 120.0, 240.0):
        cx, cy = rel(lx, ly, a, 30.0, 0.0)
        f.cyl("cafe_glass", "glass", cx, cy, z0 + 76.0, z0 + 88.0, 3.4)
    bump("cafe tables")


def lounge_sofa(f, lx, ly, z0, yaw=0.0, mk="fabric_cream"):
    """A low outdoor sofa: dark base, cushioned seat, back and arms."""
    sf = f.sub(lx, ly, yaw, z0)
    sf.box("sofa_base", "darkmetal", 0.0, 0.0, 8.0, 26.0, 220.0, 84.0)
    sf.box("sofa_seat", mk, 0.0, 10.0, 26.0, 42.0, 206.0, 64.0)
    sf.box("sofa_back", mk, -88.0, 10.0, 42.0, 82.0, 24.0, 64.0)
    for sy in (-60.0, 60.0):
        sf.box("sofa_arm", mk, 0.0, sy, 26.0, 58.0, 200.0, 18.0)
    for sx in (-90.0, 90.0):
        for sy in (-28.0, 28.0):
            sf.box("sofa_leg", "black", sx, sy, 0.0, 8.0, 8.0, 8.0)
    bump("lounge sofas")


def fire_bowl(f, lx, ly, z0):
    """A black fire bowl with an ember glow and low flame tongues."""
    f.cyl("fire_base", "stonedark", lx, ly, z0, z0 + 10.0, 50.0)
    f.cyl("fire_bowl", "black", lx, ly, z0 + 10.0, z0 + 40.0, 44.0)
    f.ell("fire_glow", "bulb_amber", lx, ly, z0 + 44.0, 36.0, 36.0, 8.0)
    for i in range(5):
        px, py = rel(lx, ly, i * 72.0, 28.0, 0.0)
        f.ell("fire_flame", "bulb_amber", px, py, z0 + 54.0, 5.0, 5.0, 12.0)
    bump("fire bowls")


def festoon(b, x0, y0, z0, x1, y1, z1, sag=45.0, step=260.0):
    """A sagging wire with warm bulbs between two points."""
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
        b.ell("fest_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 7.0, 3.6, 3.6, 5.0)
    bump("festoon spans")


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
    f.cyl("lant_cap", "black", lx, ly, z0 + 194.0, z0 + 207.0, 15.0)
    bump("lanterns")


def trash_bin(f, lx, ly, z0):
    f.cyl("bin_body", "darkmetal", lx, ly, z0, z0 + 90.0, 22.0)
    f.cyl("bin_band", "steel", lx, ly, z0 + 40.0, z0 + 44.0, 23.0)
    f.cyl("bin_lid", "black", lx, ly, z0 + 90.0, z0 + 98.0, 24.0)
    bump("trash bins")


def flag_pole(f, lx, ly, z0, mk):
    f.cyl("flag_base", "concrete", lx, ly, z0, z0 + 12.0, 18.0)
    f.cyl("flag_pole", "steel", lx, ly, z0 + 12.0, z0 + 520.0, 4.0)
    f.ell("flag_finial", "brass", lx, ly, z0 + 524.0, 5.0, 5.0, 5.0)
    f.box("flag", mk, lx + 50.0, ly, z0 + 470.0, z0 + 510.0, 100.0, 2.0)
    bump("flag poles")


# ------------------------------------------------------------------ the shuffleboard pieces
def shuffle_table(f, lx, ly, z0, accent="fabric_red", roof=False):
    """One long shuffleboard table, long axis along ly: cabinet base, pale playing surface
    with dark gutters and brass rail trim, a tapered scoring end, red and navy pucks, an
    abacus scorer over the far end, two leaning cues and a suspended lamp bar."""
    tf = f.sub(lx, ly, 0.0, z0)
    L, W = 1150.0, 230.0                # overall length/width; surface runs most of it
    surf_top = 92.0
    # cabinet body and feet
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            tf.box("sht_foot", "black", sx * (W / 2.0 - 22.0), sy * (L / 2.0 - 90.0), 0.0, 10.0, 16.0, 16.0)
    tf.box("sht_cabinet", "darkmetal", 0.0, 0.0, 10.0, 62.0, W - 30.0, L - 70.0)
    for sy in (-1.0, 1.0):
        tf.box("sht_panel", "stonedark", 0.0, sy * (L / 2.0 - 36.0), 62.0, 76.0, W - 14.0, 4.0)
    # gutters (lower, dark) either side of the playing surface
    for sx in (-1.0, 1.0):
        tf.box("sht_gutter", "black", sx * (W / 2.0 - 18.0), 0.0, 62.0, 78.0, 36.0, L - 40.0)
    # playing surface, and its tapered scoring end (two angled shoulders)
    tf.box("sht_surface", "stonewhite", 0.0, -40.0, 78.0, surf_top, 150.0, L - 260.0)
    for sx in (-1.0, 1.0):
        tf.boxc("sht_taper", "stonewhite", sx * 52.0, L / 2.0 - 115.0, (78.0 + surf_top) / 2.0,
                90.0, 190.0, surf_top - 78.0, yaw=sx * 24.0)
    tf.box("sht_scorezone", "court", 0.0, L / 2.0 - 60.0, 80.0, surf_top, 110.0, 110.0)
    # brass rail trim proud of the surface edges (never coplanar with it)
    for sx in (-1.0, 1.0):
        tf.box("sht_rail", "brass", sx * (W / 2.0 - 3.0), 0.0, surf_top - 4.0, surf_top + 2.0, 6.0, L - 30.0)
    tf.box("sht_rail_end", "brass", 0.0, -L / 2.0 + 12.0, surf_top - 4.0, surf_top + 2.0, W - 10.0, 6.0)
    # foul and scoring lines laid 0.8 cm above the surface
    for ly_line in (-L / 2.0 + 120.0, L / 2.0 - 230.0):
        tf.box("sht_line", "line", 0.0, ly_line, surf_top, surf_top + 0.8, 150.0, 4.0)
    for sx in (-1.0, 1.0):
        tf.box("sht_line", "line", sx * 74.0, -40.0, surf_top, surf_top + 0.8, 3.0, L - 260.0)
    # pucks: a settled pile at the near end, a few in play, two in the scoring zone
    for i, (px, py) in enumerate(((-42.0, -L / 2.0 + 70.0), (0.0, -L / 2.0 + 70.0), (42.0, -L / 2.0 + 70.0),
                                  (-30.0, -120.0), (28.0, 140.0), (-18.0, L / 2.0 - 120.0), (20.0, L / 2.0 - 70.0))):
        mk = "fabric_red" if i % 2 == 0 else "fabric_navy"
        tf.cyl("sht_puck", mk, px, py, surf_top + 0.8, surf_top + 3.6, 8.5)
        tf.cyl("sht_puck_top", "white" if mk == "fabric_red" else "brass",
               px, py, surf_top + 3.6, surf_top + 4.4, 4.0)
    # abacus scorer over the far end: two posts, a rod, sliding beads
    for sx in (-1.0, 1.0):
        tf.cyl("sht_abacus_post", "darkmetal", sx * (W / 2.0 + 6.0), L / 2.0 - 30.0,
               surf_top, surf_top + 46.0, 3.5)
    tf.tube("sht_abacus_rod", "steel", (-W / 2.0, L / 2.0 - 30.0, surf_top + 40.0),
            (W / 2.0, L / 2.0 - 30.0, surf_top + 40.0), 2.0)
    for k in range(10):
        bx = -W / 2.0 + 22.0 + k * 22.0 + (30.0 if k >= 5 else 0.0)
        tf.ell("sht_bead", "fabric_red" if k % 2 else "fabric_navy", bx, L / 2.0 - 30.0,
               surf_top + 40.0, 6.0, 6.0, 6.0)
    # cues leaning on the near end
    for dx in (-30.0, 34.0):
        tf.tube("sht_cue", "steel", (dx, -L / 2.0 - 26.0, 2.0), (dx, -L / 2.0 + 18.0, surf_top + 34.0), 1.8)
    # suspended lamp bar over the middle of the table (rods run up to the hall ceiling,
    # or just under the roof shade sail on the deck)
    lamp_z = 235.0 if not roof else 195.0
    rod_top = 478.0 if not roof else 316.0
    for sy in (-1.0, 1.0):
        tf.cyl("sht_lamp_rod", "black", 0.0, sy * (L / 2.0 - 120.0), lamp_z, rod_top, 1.6)
    tf.box("sht_lamp_bar", "black", 0.0, 0.0, lamp_z - 8.0, lamp_z, 46.0, L - 180.0)
    tf.box("sht_lamp_strip", "glow_warm", 0.0, 0.0, lamp_z - 10.0, lamp_z - 8.0, 30.0, L - 220.0)
    bump("shuffleboard tables")


def booth(f, lx, ly, z0, yaw, mk="fabric_teal"):
    """One booth against a wall: high banquette with end dividers, a table with glasses,
    and two chairs opposite, facing the banquette."""
    bf = f.sub(lx, ly, yaw, z0)
    # banquette back is at -lx, seat in front of it; the table sits forward of the seat
    bf.box("booth_back", mk, -52.0, 0.0, 44.0, 150.0, 16.0, 210.0)
    bf.box("booth_backcap", "brass", -52.0, 0.0, 150.0, 154.0, 20.0, 214.0)
    bf.box("booth_seat", mk, -18.0, 0.0, 40.0, 56.0, 56.0, 200.0)
    bf.box("booth_plinth", "darkmetal", -30.0, 0.0, 0.0, 40.0, 30.0, 196.0)
    for sy in (-1.0, 1.0):
        bf.box("booth_divider", "black", -20.0, sy * 104.0, 0.0, 118.0, 118.0, 6.0)
    # table on a centre pedestal, clear of the seat edge
    bf.box("booth_tbl_base", "black", 58.0, 0.0, 0.0, 4.0, 44.0, 44.0)
    bf.cyl("booth_tbl_post", "steel", 58.0, 0.0, 4.0, 70.0, 3.5)
    bf.box("booth_tbl_top", "stonewhite", 58.0, 0.0, 70.0, 74.0, 96.0, 120.0)
    for sy in (-28.0, 28.0):
        bf.cyl("booth_glass", "glass", 58.0, sy, 74.0, 86.0, 3.2)
    # two chairs on the far side, facing back toward the banquette (-lx)
    for sy in (-52.0, 52.0):
        cf = bf.sub(150.0, sy, 180.0, 0.0)
        cf.box("booth_chair_seat", "fabric_cream", 0.0, 0.0, 44.0, 50.0, 46.0, 44.0)
        cf.box("booth_chair_back", "fabric_cream", -20.0, 0.0, 50.0, 92.0, 6.0, 44.0)
        for sx in (-1.0, 1.0):
            for sy2 in (-1.0, 1.0):
                cf.box("booth_chair_leg", "black", sx * 18.0, sy2 * 17.0, 0.0, 44.0, 4.0, 4.0)
    bump("booths")


def gate(f, lx, ly, z0, name):
    """A lit entrance gate across a north-south path: stone posts, beam, double-faced sign."""
    gf = f.sub(lx, ly, 0.0, z0)
    for sgn in (-1.0, 1.0):
        gf.box("gate_post", "stone", sgn * 190.0, 0.0, 0.0, 240.0, 36.0, 36.0)
        gf.box("gate_post_base", "stonedark", sgn * 190.0, 0.0, 0.0, 12.0, 48.0, 48.0)
        gf.box("gate_post_cap", "stonedark", sgn * 190.0, 0.0, 240.0, 252.0, 44.0, 44.0)
    gf.box("gate_beam", "black", 0.0, 0.0, 252.0, 276.0, 420.0, 18.0)
    gf.box("gate_sign", "black", 0.0, -4.0, 276.0, 328.0, 360.0, 10.0)
    gf.box("gate_glow", "glow_warm", 0.0, -10.0, 280.0, 284.0, 340.0, 1.0)
    gf.text("gate_name", name, 0.0, -11.0, 302.0, 20.0, (255, 236, 205), yaw=270.0)
    gf.text("gate_name_b", name, 0.0, 2.0, 302.0, 20.0, (255, 236, 205), yaw=90.0)
    gf.boxc("gate_lamp", "bulb_warm", 0.0, 0.0, 245.0, 30.0, 12.0, 14.0)
    gf.light("gate_light", 0.0, 0.0, 240.0, 30.0, 600.0)
    bump("gates")


def pylon(f, lx, ly, z0, club_name):
    """A lit pylon sign at the street corner: a stone plinth, two posts and a
    brass-trimmed glow-faced board with the bar's invented name."""
    sf = f.sub(lx, ly, 0.0, z0)
    sf.box("py_base", "stone", 0.0, 0.0, -2.0, 10.0, 300.0, 340.0)
    for sy in (-140.0, 140.0):
        sf.box("py_post", "black", 0.0, sy, 8.0, 300.0, 12.0, 12.0)
        sf.box("py_post_cap", "brass", 0.0, sy, 296.0, 304.0, 16.0, 16.0)
    sf.box("py_frame", "black", 0.0, 0.0, 296.0, 394.0, 10.0, 320.0)
    sf.box("py_frame_top", "brass", 0.0, 0.0, 394.0, 400.0, 14.0, 324.0)
    sf.box("py_face", "glow_warm", 5.5, 0.0, 306.0, 390.0, 1.0, 300.0)
    sf.text("py_name", club_name, 7.5, 0.0, 348.0, 20.0, (60, 38, 14), yaw=0.0)
    bump("pylon signs")


def bar_counter(f, lx, ly, z0, yaw=0.0, length=2400.0, bottles=True):
    """A long bar: stone counter with a brass foot rail, stools in front, and (inside the hall)
    a lit back bar with bottle shelves behind it."""
    bf = f.sub(lx, ly, yaw, z0)
    bf.box("bar_body", "stone", 0.0, 0.0, 8.0, 105.0, 110.0, length)
    bf.box("bar_top", "stonewhite", 0.0, 0.0, 105.0, 113.0, 150.0, length + 60.0)
    bf.box("bar_rail", "brass", 78.0, 0.0, 18.0, 22.0, 5.0, length - 40.0)
    bf.box("bar_kick", "darkmetal", 52.0, 0.0, 8.0, 20.0, 6.0, length)
    n_stool = max(3, int(length / 380.0))
    for i in range(n_stool):
        sy = -length / 2.0 + 180.0 + i * (length - 360.0) / max(1, n_stool - 1)
        bf.cyl("bar_stool_seat", "fabric_red", 125.0, sy, 62.0, 70.0, 20.0)
        bf.cyl("bar_stool_post", "steel", 125.0, sy, 12.0, 62.0, 3.5)
        bf.cyl("bar_stool_foot", "steel", 125.0, sy, 8.0, 12.0, 14.0)
        bf.cyl("bar_glass", "glass", 30.0, sy, 113.0, 125.0, 3.4)
    if bottles:
        bf.box("backbar", "stonedark", -190.0, 0.0, 8.0, 300.0, 25.0, length - 300.0)
        for zi in (120.0, 170.0, 220.0, 270.0):
            bf.box("bar_shelf", "darkmetal", -170.0, 0.0, zi, zi + 5.0, 24.0, length - 420.0)
            for i in range(9):
                by = -length / 2.0 + 300.0 + i * (length - 600.0) / 8.0
                mk = "bottle" if (i + int(zi)) % 3 else "glass"
                bf.cyl("bar_bottle", mk, -170.0, by, zi + 5.0, zi + 34.0, 4.6)
        bf.box("bar_glow", "bulb_warm", -158.0, 0.0, 266.0, 271.0, 3.0, length - 420.0)
    bump("bars")


# ------------------------------------------------------------------ hall, roof deck and patio
def hall(f, name, club, accent, rng):
    """The open-sided hall: stone floor, columns, glass front, slatted back wall, roof slab
    with beams and pendants, three long shuffleboard tables, booth rows and the back bar."""
    hf = f.sub(HALL_CX, HALL_CY, 0.0, PLAZA_H)
    W, D = HALL_W, HALL_D
    hw, hd = W / 2.0, D / 2.0
    flr = 4.0
    # floor: stone slab edge, concrete bed, stone field with a dark border band
    hf.box("hall_slab", "stone", 0.0, 0.0, 0.0, 1.0, W + 120.0, D + 120.0)
    hf.box("hall_bed", "concrete", 0.0, 0.0, 1.0, flr, W, D)
    hf.box("hall_floor", "stonedark", 0.0, 0.0, flr, flr + 2.0, W - 40.0, D - 40.0)
    for (bx, by, sx, sy) in ((0.0, hd - 70.0, W - 80.0, 60.0), (0.0, -hd + 70.0, W - 80.0, 60.0),
                             (-hw + 70.0, 0.0, 60.0, D - 280.0), (hw - 70.0, 0.0, 60.0, D - 280.0)):
        hf.box("hall_floor_band", "stone", bx, by, flr + 2.0, flr + 2.6, sx, sy)
    floor_top = flr + 2.0
    # columns at the four corners and mid-spans of the open sides
    for (cx, cy) in ((-hw + 40.0, -hd + 40.0), (hw - 40.0, -hd + 40.0),
                     (-hw + 40.0, hd - 40.0), (hw - 40.0, hd - 40.0),
                     (-hw + 40.0, 0.0), (hw - 40.0, 0.0)):
        hf.box("hall_column", "black", cx, cy, floor_top, WALL_H, 26.0, 26.0)
        hf.box("hall_column_base", "stone", cx, cy, floor_top, floor_top + 14.0, 44.0, 44.0)
    # glass front (south, -y) with a centre door opening; glass runs down to the floor slab
    for x0, x1 in ((-hw + 30.0, -80.0), (80.0, hw - 30.0)):
        hf.box("hall_glass", "glass", (x0 + x1) / 2.0, -hd + 12.0, floor_top, 320.0, x1 - x0, 4.0)
        n = max(2, int((x1 - x0) / 220.0))
        for i in range(1, n):
            mx = x0 + (x1 - x0) * i / n
            hf.box("hall_mullion", "darkmetal", mx, -hd + 7.0, floor_top, 320.0, 6.0, 6.0)
    hf.box("hall_beam_front", "darkmetal", 0.0, -hd + 12.0, 320.0, 344.0, W - 40.0, 14.0)
    hf.box("hall_transom_glass", "glass", 0.0, -hd + 12.0, 344.0, WALL_H, W - 40.0, 4.0)
    for sx in (-75.0, 75.0):
        hf.box("hall_door_post", "darkmetal", sx, -hd + 7.0, floor_top, 320.0, 10.0, 6.0)
        hf.cyl("hall_door_pull", "brass", sx + (5.0 if sx < 0 else -5.0), -hd + 2.0, 110.0, 200.0, 2.0)
    hf.box("hall_threshold", "stone", 0.0, -hd - 30.0, floor_top - 2.0, floor_top + 2.0, 220.0, 80.0)
    # back wall (north, +y): dark stone wainscot, brass cap, vertical slats, two art panels
    hf.box("hall_back", "stonedark", 0.0, hd - 12.0, floor_top, WALL_H, W - 40.0, 22.0)
    hf.box("hall_back_base", "stone", 0.0, hd - 26.0, floor_top, 96.0, W - 120.0, 4.0)
    hf.box("hall_back_cap", "brass", 0.0, hd - 26.0, 96.0, 100.0, W - 120.0, 6.0)
    for i in range(17):
        sx = -hw + 160.0 + i * (W - 320.0) / 16.0
        hf.box("hall_slat", "black", sx, hd - 30.0, 120.0, 330.0, 10.0, 6.0)
    hf.box("hall_back_glow", "glow_warm", 0.0, hd - 34.0, 330.0, 336.0, W - 200.0, 2.0)
    # side walls: low stone with a glass band above (hall reads open, not a box)
    for sx in (-1.0, 1.0):
        hf.box("hall_side_low", "stone", sx * (hw - 12.0), 0.0, floor_top, 110.0, 22.0, D - 60.0)
        hf.box("hall_side_glass", "glass", sx * (hw - 8.0), 0.0, 150.0, 300.0, 4.0, D - 60.0)
        hf.box("hall_side_rail", "darkmetal", sx * (hw - 8.0), 0.0, 300.0, 322.0, 8.0, D - 60.0)
    # roof: beams under a deep slab with a black edge and brass cap, lit name fascia on the front
    for bx in (-1200.0, 0.0, 1200.0):
        hf.box("hall_beam", "darkmetal", bx, 0.0, WALL_H - 26.0, WALL_H, 18.0, D - 40.0)
    hf.box("hall_roof", "concrete", 0.0, 0.0, WALL_H, ROOF_Z, W + 160.0, D + 160.0)
    hf.box("hall_roof_edge", "black", 0.0, 0.0, WALL_H - 30.0, WALL_H, W + 164.0, D + 164.0)
    hf.box("hall_fascia", "black", 0.0, -hd - 86.0, 392.0, 452.0, 1500.0, 14.0)
    hf.box("hall_fascia_glow", "glow_warm", 0.0, -hd - 94.0, 398.0, 402.0, 1440.0, 1.5)
    hf.text("hall_name", name, 0.0, -hd - 96.0, 422.0, 34.0, (255, 236, 205), yaw=270.0)
    hf.box("hall_ceiling", "glow_warm", 0.0, 0.0, WALL_H - 8.0, WALL_H - 6.0, W - 200.0, D - 200.0)
    # pendants over the tables and the bar
    for tx in (-1100.0, 0.0, 1100.0):
        hf.cyl("hall_pendant_cord", "black", tx, 250.0, 300.0, WALL_H - 8.0, 1.4)
        hf.ell("hall_pendant_globe", "bulb_warm", tx, 250.0, 292.0, 11.0, 11.0, 13.0)
    # the three long tables, running north-south between the booth rows
    for tx in (-1100.0, 0.0, 1100.0):
        shuffle_table(hf, tx, 120.0, floor_top, accent)
    # booth rows along both side walls, banquettes to the wall, chairs facing in
    for k, by in enumerate((-620.0, 60.0, 740.0)):
        booth(hf, -hw + 250.0, by, floor_top, 0.0, mk=accent)
        booth(hf, hw - 250.0, by, floor_top, 180.0, mk="fabric_sage" if k % 2 else accent)
    # the bar along the back wall, stools facing south into the hall
    bar_counter(hf, -500.0, hd - 430.0, floor_top, yaw=180.0, length=2600.0)
    hf.light("hall_light", -900.0, 300.0, 360.0, 55.0, 1500.0)
    hf.light("hall_light", 900.0, 300.0, 360.0, 55.0, 1500.0)
    hf.light("hall_light", 0.0, hd - 500.0, 340.0, 40.0, 1100.0)
    bump("halls")


def roof_stair(f, z0):
    """An external straight stair up the east side from the forecourt to the roof deck:
    solid stone steps, a landing at the roof edge and tube handrails both sides."""
    top = PLAZA_H + ROOF_Z
    rise_total = top - z0
    n_steps = 18
    tread = 32.0
    x_c = HALL_CX + HALL_W / 2.0 + 260.0
    y_bot = HALL_CY - 950.0
    sf = f.sub(x_c, y_bot, 0.0, z0)
    for i in range(n_steps):
        zt = rise_total * (i + 1) / n_steps
        sf.box("stair_step", "stone", 0.0, i * tread, 0.0, zt, 180.0, tread + 2.0)
        sf.box("stair_nosing", "brass", 0.0, i * tread + tread / 2.0 - 3.0, zt - 4.0, zt, 182.0, 5.0)
    y_top = (n_steps - 1) * tread
    # side stringer walls and handrails following the slope
    for sx in (-1.0, 1.0):
        sf.tube("stair_rail", "steel", (sx * 96.0, -30.0, 96.0), (sx * 96.0, y_top + 40.0, rise_total + 96.0), 3.0)
        for i in (0, 6, 12, 17):
            zt = rise_total * (i + 1) / n_steps
            sf.cyl("stair_rail_post", "darkmetal", sx * 96.0, i * tread, zt, zt + 96.0, 2.5)
    sf.box("stair_landing", "stone", 0.0, y_top + 90.0, 0.0, rise_total, 220.0, 190.0)
    bump("roof stairs")


def roof_deck(f, name, accent, rng):
    """The rooftop deck on the hall roof: stone deck, parapet with a glass rail (gap at the
    stair landing), a pergola lounge, a rooftop bar, cafe tables, one long shuffleboard
    table under a shade sail and planter palms."""
    rf = f.sub(HALL_CX, HALL_CY, 0.0, PLAZA_H + ROOF_Z)
    W, D = HALL_W + 120.0, HALL_D + 120.0
    hw, hd = W / 2.0, D / 2.0
    deck = 6.0
    rf.box("roof_deck", "stone", 0.0, 0.0, 0.0, deck, W, D)
    for bx in range(-4, 5):
        rf.box("roof_deck_band", "stonedark", bx * 400.0, 0.0, deck, deck + 0.6, 24.0, D - 40.0)
    # parapet and glass rail all round; the east run breaks at the stair landing (south-east)
    def rail_run(x0, y0, x1, y1):
        ln = math.hypot(x1 - x0, y1 - y0)
        yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
        midx, midy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        rf.boxc("roof_parapet", "stone", midx, midy, deck + 50.0, ln, 20.0, 100.0, yaw=yaw)
        rf.boxc("roof_rail_glass", "glass", midx, midy, deck + 140.0, ln, 3.0, 80.0, yaw=yaw)
        rf.tube("roof_rail_top", "steel", (x0, y0, deck + 184.0), (x1, y1, deck + 184.0), 3.0)
        n = max(2, int(ln / 300.0))
        for i in range(n + 1):
            t = i / n
            rf.cyl("roof_rail_post", "darkmetal", x0 + (x1 - x0) * t, y0 + (y1 - y0) * t,
                   deck + 100.0, deck + 184.0, 2.5)
    inset = 30.0
    rail_run(-hw + inset, -hd + inset, hw - inset, -hd + inset)          # south
    rail_run(-hw + inset, hd - inset, hw - inset, hd - inset)            # north
    rail_run(-hw + inset, -hd + inset, -hw + inset, hd - inset)          # west
    rail_run(hw - inset, 250.0, hw - inset, hd - inset)                  # east, north of landing
    rail_run(hw - inset, -hd + inset, hw - inset, -430.0)                # east, south of landing
    # landing plate where the stair arrives
    rf.box("roof_landing", "stonedark", hw - 140.0, -90.0, deck, deck + 3.0, 220.0, 660.0)
    # pergola lounge at the west end: posts, beams, slats, sofas round a fire bowl
    pg = rf.sub(-hw + 520.0, 0.0, 0.0, deck)
    for (px, py) in ((-420.0, -520.0), (420.0, -520.0), (-420.0, 520.0), (420.0, 520.0)):
        pg.cyl("perg_post", "black", px, py, 0.0, 300.0, 6.0)
        pg.box("perg_foot", "stone", px, py, 0.0, 6.0, 30.0, 30.0)
    for py in (-520.0, 520.0):
        pg.box("perg_beam", "darkmetal", 0.0, py, 300.0, 318.0, 980.0, 12.0)
    for i in range(11):
        pg.box("perg_slat", "fabric_cream", -450.0 + i * 90.0, 0.0, 318.0, 324.0, 40.0, 1180.0)
    lounge_sofa(pg, -260.0, -320.0, 0.0, yaw=90.0, mk="fabric_cream")
    lounge_sofa(pg, 260.0, -320.0, 0.0, yaw=270.0, mk="fabric_cream")
    lounge_sofa(pg, 0.0, 380.0, 0.0, yaw=180.0, mk="fabric_sage")
    pg.box("perg_table", "stonedark", 0.0, -200.0, 0.0, 30.0, 220.0, 90.0)
    fire_bowl(pg, 0.0, 60.0, 0.0)
    wx0, wy0 = pg.world(-420.0, -520.0)
    wx1, wy1 = pg.world(420.0, -520.0)
    festoon(rf.b, wx0, wy0, rf.oz + deck + 296.0, wx1, wy1, rf.oz + deck + 296.0)
    # rooftop bar along the north edge with stools facing south over the city
    bar_counter(rf, 350.0, hd - 360.0, deck, yaw=180.0, length=2000.0, bottles=False)
    rf.box("roof_bar_shelf", "darkmetal", 350.0, hd - 320.0, deck + 150.0, deck + 156.0, 30.0, 1800.0)
    for i in range(8):
        rf.cyl("roof_bar_bottle", "bottle", 350.0, hd - 320.0 - 700.0 + i * 200.0,
               deck + 156.0, deck + 186.0, 4.6)
    # one long shuffleboard table on the deck's east half under a shade sail
    shuffle_table(rf, hw - 620.0, 420.0, deck, accent, roof=True)
    sail = rf.sub(hw - 620.0, 420.0, 0.0, deck)
    for (px, py) in ((-260.0, -700.0), (260.0, -700.0), (-260.0, 700.0), (260.0, 700.0)):
        sail.cyl("sail_post", "steel", px, py, 0.0, 320.0, 3.5)
    sail.boxc("shade_sail", accent, 0.0, 0.0, 322.0, 620.0, 1520.0, 3.0, pitch=4.0)
    # cafe tables with parasols along the south edge, planters at the corners
    for tx in (-900.0, -300.0, 350.0, 950.0):
        cafe_table(rf, tx, -hd + 420.0, deck, "fabric_cream", para=True)
    for (px, py) in ((-hw + 220.0, -hd + 220.0), (hw - 220.0, -hd + 220.0),
                     (-hw + 220.0, hd - 220.0), (hw - 220.0, hd - 220.0)):
        palm_at(rf, rng, px, py, deck, scale=0.8)
    for (px, py) in ((-300.0, -hd + 300.0), (1150.0, hd - 300.0)):
        planter_box(rf, rng, px, py, deck, yaw=0.0)
    rf.light("roof_light", -hw + 520.0, 0.0, deck + 280.0, 45.0, 1200.0)
    rf.light("roof_light", 350.0, hd - 600.0, deck + 260.0, 40.0, 1100.0)
    bump("rooftop decks")


def patio(f, accent, rng):
    """The south terrace in front of the hall: cafe tables and parasols, lounge sofas,
    a fire bowl and festoon lights between two posts."""
    pf = f.sub(0.0, -2050.0, 0.0, PLAZA_H)
    for tx in (-1200.0, -400.0, 400.0, 1200.0):
        cafe_table(pf, tx, 150.0, 0.0, "fabric_cream", para=True)
    lounge_sofa(pf, -1150.0, -260.0, 0.0, yaw=0.0)
    lounge_sofa(pf, 1150.0, -260.0, 0.0, yaw=180.0)
    pf.box("pat_table", "stonedark", 0.0, -260.0, 0.0, 30.0, 220.0, 90.0)
    fire_bowl(pf, 0.0, 120.0, 0.0)
    for px in (-1700.0, 1700.0):
        pf.cyl("pat_post", "black", px, 260.0, 0.0, 380.0, 4.0)
        pf.cyl("pat_post_foot", "black", px, 260.0, 0.0, 5.0, 10.0)
    wx0, wy0 = pf.world(-1700.0, 260.0)
    wx1, wy1 = pf.world(1700.0, 260.0)
    festoon(f.b, wx0, wy0, pf.oz + 376.0, wx1, wy1, pf.oz + 376.0)
    pf.light("patio_light", 0.0, 0.0, 320.0, 40.0, 1000.0)
    bump("patios")


def plant_bed(f, rng, lx, ly, sx, sy, z0, palms=0, shrubs=4, flowers=4, lanterns=0):
    """A mulch bed with palms, shrubs, flower dots and lanterns spread evenly along it,
    held by a low stone edge proud of the mulch."""
    f.box("bed_mulch", "mulch", lx, ly, z0, z0 + 4.0, sx, sy)
    f.box("bed_edge", "stone", lx, ly + sy / 2.0 + 6.0, z0, z0 + 10.0, sx + 24.0, 12.0)
    f.box("bed_edge", "stone", lx, ly - sy / 2.0 - 6.0, z0, z0 + 10.0, sx + 24.0, 12.0)
    f.box("bed_edge", "stone", lx + sx / 2.0 + 6.0, ly, z0, z0 + 10.0, 12.0, sy)
    f.box("bed_edge", "stone", lx - sx / 2.0 - 6.0, ly, z0, z0 + 10.0, 12.0, sy)
    long_x = sx >= sy
    ln = sx if long_x else sy
    short = sy if long_x else sx

    def spot(t, across):
        if long_x:
            return lx - sx / 2.0 + sx * t, ly + across
        return lx + across, ly - sy / 2.0 + sy * t

    def spread(n, across_lim):
        for i in range(n):
            t = min(0.98, max(0.02, (i + 0.5) / n + rng.uniform(-0.25, 0.25) / n))
            yield spot(t, rng.uniform(-across_lim, across_lim) if across_lim > 0 else 0.0)

    for (px, py) in spread(min(palms, int(ln / 500.0)), short / 2.0 - 90.0):
        palm_at(f, rng, px, py, z0 + 4.0, scale=rng.uniform(0.9, 1.25))
    for (px, py) in spread(min(shrubs, int(ln / 220.0)), short / 2.0 - 45.0):
        shrub_at(f, rng, px, py, z0 + 4.0, scale=rng.uniform(0.6, 1.0))
    for (px, py) in spread(min(flowers, int(ln / 180.0)), short / 2.0 - 15.0):
        flower_dot(f, rng, px, py, z0 + 4.0)
    for (px, py) in spread(lanterns, short / 3.0):
        lantern(f, px, py, z0 + 4.0)
    bump("planting beds")


# ------------------------------------------------------------------ one whole bar
def build_bar(b, cx, cy, gz, foot, name, club, variant, rng, rot):
    """The whole shuffleboard bar on one frame (site centre cx, cy; ground top gz)."""
    f = Frame(b, cx, cy, gz, 90.0 if rot else 0.0)
    accent = ACCENTS[variant % len(ACCENTS)]
    hw, hd = SITE_HW, SITE_HD
    f.box("site_soil", "soil", 0.0, 0.0, foot - gz, -6.0, 2 * hw, 2 * hd)
    f.box("site_grass", "grass", 0.0, 0.0, -6.0, 0.0, 2 * hw, 2 * hd)
    # forecourt paving south of the hall, a path to the gate, and paving east to the stair foot
    f.box("forecourt", "pave", 0.0, -1900.0, 0.0, PLAZA_H, 4800.0, 2400.0)
    f.box("entry_path", "pave", 0.0, -2750.0, 0.0, PLAZA_H, 340.0, 1200.0)
    f.box("stair_pave", "pave", HALL_CX + HALL_W / 2.0 + 260.0, HALL_CY - 700.0, 0.0, PLAZA_H, 520.0, 1400.0)
    f.box("north_pave", "pave", 0.0, 2100.0, 0.0, PLAZA_H, 4200.0, 900.0)
    for (bx, by, sx, sy) in ((0.0, -3080.0, 4760.0, 20.0), (-2380.0, -1900.0, 20.0, 2400.0),
                             (2380.0, -1900.0, 20.0, 2400.0)):
        f.box("forecourt_band", "stonedark", bx, by, PLAZA_H, PLAZA_H + 0.6, sx, sy)
    # hall (with its three tables, booths and bar), rooftop deck and its stair, patio
    hall(f, name, club, accent, rng)
    roof_stair(f, PLAZA_H)
    roof_deck(f, name, accent, rng)
    patio(f, accent, rng)
    # entrance gate, pylon sign, flags and path furniture
    gate(f, 0.0, -2950.0, PLAZA_H, name)
    pylon(f, -1950.0, -2950.0, PLAZA_H, club)
    flag_pole(f, -1500.0, -2850.0, PLAZA_H, accent)
    flag_pole(f, 1500.0, -2850.0, PLAZA_H, "fabric_cream")
    flag_pole(f, 2100.0, -1800.0, PLAZA_H, "fabric_navy")
    for py in (-2700.0, -2250.0):
        for px in (-260.0, 260.0):
            bollard(f, px, py, PLAZA_H)
    bench(f, -900.0, -2750.0, PLAZA_H, yaw=90.0)
    bench(f, 900.0, -2750.0, PLAZA_H, yaw=-90.0)
    trash_bin(f, 420.0, -2500.0, PLAZA_H)
    trash_bin(f, -1850.0, -1200.0, PLAZA_H)
    lantern(f, -1700.0, -800.0, PLAZA_H)
    lantern(f, 1700.0, -800.0, PLAZA_H)
    for (px, py) in ((-2050.0, -1500.0), (2050.0, -1500.0), (-2050.0, 1500.0), (2050.0, 1500.0)):
        planter_box(f, rng, px, py, PLAZA_H, yaw=0.0)
    planter_box(f, rng, -600.0, -2950.0, PLAZA_H, yaw=90.0)
    planter_box(f, rng, 600.0, -2950.0, PLAZA_H, yaw=90.0)
    # planting on the grass margins, never on the paving
    plant_bed(f, rng, 0.0, 2900.0, 4600.0, 260.0, 0.0, palms=5, shrubs=10, flowers=8)
    plant_bed(f, rng, -2250.0, 300.0, 260.0, 3400.0, 0.0, palms=3, shrubs=8, flowers=6)
    plant_bed(f, rng, 2250.0, 300.0, 260.0, 3400.0, 0.0, palms=3, shrubs=8, flowers=6, lanterns=2)
    plant_bed(f, rng, -1400.0, -3050.0, 900.0, 140.0, 0.0, palms=0, shrubs=3, flowers=6, lanterns=2)
    plant_bed(f, rng, 1400.0, -3050.0, 900.0, 140.0, 0.0, palms=0, shrubs=3, flowers=6)
    for (px, py) in ((-2350.0, 2400.0), (2350.0, -2400.0), (-2350.0, -2600.0)):
        f.ell("boulder", "rock", px, py, 30.0, 80.0, 60.0, 46.0, yaw=rng.uniform(0.0, 180.0))
        bump("boulders")


# ------------------------------------------------------------------ site search
def sample_ground(clear, cx, cy, ex, ey):
    """Ground heights on a 4 x 4 grid over the site, or (None, why) when it does not fit."""
    zs = []
    for fx in (-1.0, -0.33, 0.33, 1.0):
        for fy in (-1.0, -0.33, 0.33, 1.0):
            x, y = cx + fx * ex, cy + fy * ey
            z = land(clear, x, y)
            if z is None:
                return None, f"no land at ({x:.0f}, {y:.0f}) (water or nothing)"
            zs.append(z)
    if max(zs) - min(zs) > FLAT_TOL:
        return None, f"ground varies {max(zs) - min(zs):.0f} cm over limit {FLAT_TOL:.0f}"
    return zs, None


def try_site(b, clear, block, district, cx, cy, ex, ey, rot, name, club, variant):
    """Check one candidate site and build the bar there if it fits. Returns (cx, cy) or None."""
    for qx, qy in ((cx - ex, cy - ey), (cx + ex, cy - ey), (cx - ex, cy + ey),
                    (cx + ex, cy + ey), (cx, cy)):
        if keepout(qx, qy):
            log(f"skip {block} ({district}) at ({cx:.0f}, {cy:.0f}): inside the River Walk keep-out")
            return None
    zs, why = sample_ground(clear, cx, cy, ex, ey)
    if zs is None:
        log(f"skip {block} ({district}) at ({cx:.0f}, {cy:.0f}): {why}")
        return None
    gz = max(zs)
    foot = min(zs) - 100.0
    top = gz + PLAZA_H + ROOF_Z + 420.0    # hall roof, deck rail and pergola headroom
    if not clear.is_clear(cx - ex, cx + ex, cy - ey, cy + ey, foot, top,
                           what=f"shuffleboard bar {block} ({district})"):
        return None
    rng = random.Random(OP.seed(f"psb2x-{block}-{int(cx)}-{int(cy)}-{int(rot)}"))
    local = Batch()
    snap = dict(COUNT)
    seq = dict(SEQ)
    try:
        build_bar(local, cx, cy, gz, foot, name, club, variant, rng, rot)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        SEQ.clear()
        SEQ.update(seq)
        log(f"bar FAILED on {block} ({district}), nothing from it kept: {e}\n"
            f"{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - ex, cx + ex, cy - ey, cy + ey, foot, top)
    b.merge(local)
    log(f"built {name} on {block} ({district}) at ({cx:.0f}, {cy:.0f}, ground {gz:.0f})"
        f"{' rotated' if rot else ''}")
    return (cx, cy)


def try_block(b, clear, block, district, name, club, variant):
    """Try one block, flat then rotated, at the centre and a few offsets inside the block line."""
    x0, x1, y0, y1 = OP.block(block)
    bx, by = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    for rot in (False, True):
        ex, ey = (SITE_HD, SITE_HW) if rot else (SITE_HW, SITE_HD)
        if x1 - x0 < 2 * ex + 1000.0 or y1 - y0 < 2 * ey + 1000.0:
            continue
        ox_max = (x1 - x0) / 2.0 - ex - 500.0
        oy_max = (y1 - y0) / 2.0 - ey - 500.0
        offs = [(0.0, 0.0)]
        for dx, dy in ((1400.0, 0.0), (-1400.0, 0.0), (0.0, 500.0), (0.0, -500.0)):
            offs.append((max(-ox_max, min(ox_max, dx)), max(-oy_max, min(oy_max, dy))))
        for ox, oy in offs:
            at = try_site(b, clear, block, district, bx + ox, by + oy, ex, ey, rot, name, club, variant)
            if at is not None:
                return at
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
    built = []                  # (ring, district, block, cx, cy)

    for ring, order in (("ring 2", RING2_ORDER), ("ring 3", RING3_ORDER)):
        if len(built) >= MAX_SITES:
            break
        for district in order:
            if len(built) >= MAX_SITES or any(s[0] == ring for s in built):
                break
            try:
                blocks = OP.district_blocks(district)
            except Exception as e:  # noqa: BLE001
                log(f"skip district {district}: {e}")
                SKIPPED.append(f"{district} (no blocks)")
                continue
            placed = False
            for block in sorted(blocks, key=OP.seed)[:MAX_BLOCKS]:
                name = SITE_NAMES[len(built) % len(SITE_NAMES)]
                club = CLUB_NAMES[len(built) % len(CLUB_NAMES)]
                at = try_block(batch, clear, block, district, name, club, len(built))
                if at is not None:
                    built.append((ring, district, block, at[0], at[1]))
                    placed = True
                    break
            if placed:
                log(f"{district} ({ring}): bar placed ({len(built)}/{MAX_SITES})")
            else:
                SKIPPED.append(f"{district} (nothing fitted)")
                log(f"{district}: no block had room for the shuffleboard bar")

    batch.flush()
    log(f"bars built: {len(built)}/{MAX_SITES} " +
        (", ".join(f"{SITE_NAMES[i % len(SITE_NAMES)]} ({r} {d} {blk})"
                   for i, (r, d, blk, _, _) in enumerate(built)) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    rings = {r for r, _, _, _, _ in built}
    if not built:
        log("ERROR: no shuffleboard bar could be built; job 1090 asks for long shuffleboard "
            "tables, booths and a rooftop deck (every district was tried; see the skip lines above)")
    elif rings != {"ring 2", "ring 3"}:
        log(f"NOTE: bars only in {sorted(rings)}; the other ring had no fitting block "
            "(every district there was tried; see the skip lines above)")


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
