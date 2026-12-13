"""par_pickleball: Pickleball courts in ring 2 and ring 3 (job 419 of the office swarm).

SWARM.md job row 419, word for word:
"| 419 | `par_pickleball` | Pickleball courts in ring 2 and ring 3: three or four lit courts,
a clubhouse bar with a terrace, bleachers | `pplx_` | `City/Paradise/Pickleball` |  | open |"

Governing text: the City build-out rules in RULES.md and the ring 2 / ring 3 district notes
in SWARM.md, plus Ryan's utopia rule (Dec 13): new hangout places only, never tear out or
move anything built. Additions only, own prefix and folder, `city_clear.Clearance` before
every piece, stand on `clear.ground(x, y)`, and where that finds nothing usable, skip the
spot and log it. Invented names, no people, no real brands, no browns. Blocks come from
`outskirts_plan.py`, so nothing lands on asphalt. Never build on Ryan's tower or another
job's footprint: skip and log instead. Every RULES.md pass holds (bug pass, cleanup pass,
photoreal bar, cross-check by another AI family).

What it builds (label prefix pplx_, folder City/Paradise/Pickleball; existing materials
and engine shapes only, no new assets, nothing hidden, nothing removed except its own
prefix):
- Up to two complexes, one in ring 2 and one in ring 3, each on the first fitting block
  found at run time (district order below). A site is 47 x 69 m, tried flat and rotated,
  at the block centre and a few offsets inside the block line (at least 5 m in), on dry
  traced land with at most 250 cm of ground spread, clear of every existing building with
  `city_clear.Clearance`, clear of the River Walk keep-out. A district with no fitting
  block is logged and the next is tried; a complex that cannot be built is skipped whole,
  never half.
- Ring 2 districts tried: gardens, wellness, sports, techpark, oldtown, hillside.
  Ring 3: resort, lakeside, campus, market, music, cinema, fashion, estates.
- Each complex: a paved plaza with a fenced bank of four lit courts (painted playing
  surface, full pickleball lines, net and padded posts, per-court bench with paddle and
  balls), four floodlight masts, three-tier bleachers with a shade canopy, a clubhouse bar
  (glass front, counter with stools, back bar with lit bottles, high tables) with a
  furnished terrace (cafe tables and parasols, lounge sofas, fire bowl, festoon lights),
  a lit scoreboard, a water station, a ball cart, a gated lit entrance sign, flag poles,
  benches, bollards, lanterns, planter beds, palms and flowers. Point lights cast no
  shadows and are capped; the rest of the night glow is emissive. No people, no brands.

Photoreal pass (pass_par_pickleball, Dec 13, by a different family from the author):
same complexes on the same blocks, same footprints, same prefix and folder. Only the
plainly-wrong bits were fixed or moved (logged at run time): the plaza border bands
were 0.4 cm thick so Batch.box dropped every one (now 0.6); the scoreboard face sat
1 cm inside its solid frame (now proud of the frame with a top visor); the clubhouse
front glass and door posts floated 4 cm above the slab (now run down to the slab);
the clubhouse threshold overhung the slab by 50 cm (now ends flush with the slab
edge). Photoreal upgrades, same centrelines: low concrete curb under each fence run
(posts and panels anchored in it, gap kept at the gate); round stainless tube for the
bleacher back rail; seat nosing strips and canopy post foot plates; lit ceiling panel
and brass door pulls in the clubhouse; base plates under light masts and gate posts;
stone edging round the planting beds; net side tapes and a centre-strap foot.
No browns on facades, no people, no new footprints.

Run in the live editor (PC session only):
    py "Scripts/par_pickleball.py"
Log: par_pickleball.txt next to this script. Safe to re-run: it destroys every pplx_
actor first (after every reused asset path has been loaded, so a missing asset stops the
run before anything is destroyed) and then rebuilds the same complexes on the same blocks.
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

P = "pplx_"
FOLDER = "City/Paradise/Pickleball"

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
    "court": [SF + "M_SF_PlasterNavy"],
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
    "planter": [LX + "M_Lifex_PlanterStone"],
    "bloom": [PD + "M_ParkX_Bloom"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
    "ball": [LX + "M_Lifex_FruitYellow"],
    "rock": [BAY + "MI_Bay_Rock"],
    "neon_cyan": [SF + "M_SF_NeonCyan"],
}
MESHES = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

SITE_NAMES = ["PARADISE PICKLEBALL", "BAYSHORE PICKLE", "SUNSET PICKLE CLUB"]
CLUB_NAMES = ["DINK HOUSE", "THE KITCHEN", "PADDLE & POUR"]
ACCENTS = ["fabric_teal", "fabric_navy", "fabric_sage"]
RING2_ORDER = ["gardens", "wellness", "sports", "techpark", "oldtown", "hillside"]
RING3_ORDER = ["resort", "lakeside", "campus", "market", "music", "cinema", "fashion", "estates"]

SITE_HW, SITE_HD = 2350.0, 3450.0      # half extents of one site (47 x 69 m)
FLAT_TOL = 250.0                      # max traced ground spread under a site (cm)
WATER_TOL = 5.0
PLAZA_H = 8.0                         # hardscape top above the ground (cm)

BANK_CX, BANK_CY = 0.0, 750.0          # the court bank centre, local
MOD_W, MOD_D = 1000.0, 1950.0          # one court module (court + runoff)
MOD_GX, MOD_GY = 250.0, 300.0          # gaps between modules
FENCE_OFF, FENCE_H = 200.0, 300.0
CH_X, CH_Y = -1000.0, -2750.0          # clubhouse centre (1600 x 800)
TER_Y = -2075.0                       # terrace centre (1600 x 450)
MAX_SITES = 2
MAX_LIGHTS = 12
MAX_BLOCKS = 12                       # blocks tried per district before moving on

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


NO_SHADOW = ("glow", "bulb", "glass", "wire", "line", "bloom", "flower", "neon")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A complex builds into its own Batch, merged only
    when the whole complex succeeds."""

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
        """A round tube from local point a to b (each (lx, ly, lz)): rails read as real
        stainless tube instead of square bars. Same centreline the square rail used."""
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


def low_planter(f, rng, lx, ly, z0):
    """A low stone bowl with soil and three flower dots (terrace edges, no tall shrubs)."""
    f.cyl("low_planter", "planter", lx, ly, z0, z0 + 28.0, 34.0)
    f.cyl("low_soil", "soil", lx, ly, z0 + 28.0, z0 + 31.0, 28.0)
    for a in (0.0, 120.0, 240.0):
        px, py = rel(lx, ly, a, 14.0, 0.0)
        flower_dot(f, rng, px, py, z0 + 31.0)
    bump("low planters")


def lounge_sofa(f, lx, ly, z0, yaw=0.0):
    """A low outdoor sofa: dark base, cushioned seat, back and arms."""
    sf = f.sub(lx, ly, yaw, z0)
    sf.box("sofa_base", "darkmetal", 0.0, 0.0, 8.0, 26.0, 220.0, 84.0)
    sf.box("sofa_seat", "fabric_cream", 0.0, 10.0, 26.0, 42.0, 206.0, 64.0)
    sf.box("sofa_back", "fabric_cream", -88.0, 10.0, 42.0, 82.0, 24.0, 64.0)
    for sy in (-60.0, 60.0):
        sf.box("sofa_arm", "fabric_cream", 0.0, sy, 26.0, 58.0, 200.0, 18.0)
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


def water_station(f, lx, ly, z0):
    """A drinking fountain: steel post, stone basin, tap and stacked cups."""
    f.box("ws_pad", "concrete", lx, ly, z0, z0 + 4.0, 90.0, 60.0)
    f.cyl("ws_post", "steel", lx, ly, z0 + 4.0, z0 + 100.0, 4.0)
    f.box("ws_body", "stonewhite", lx, ly, z0 + 60.0, z0 + 110.0, 54.0, 34.0)
    f.box("ws_tap", "steel", lx, ly + 20.0, z0 + 82.0, z0 + 86.0, 8.0, 10.0)
    f.ell("ws_basin", "steel", lx, ly + 10.0, z0 + 62.0, 26.0, 16.0, 4.0)
    for i in range(3):
        f.cyl("ws_cup", "white", lx - 14.0 + i * 14.0, ly - 22.0, z0 + 110.0, z0 + 122.0, 4.0)
    bump("water stations")


def ball_cart(f, lx, ly, z0):
    """A mesh ball cart on castors with a handle and a basket of balls on top."""
    f.box("cart_bin", "steel", lx, ly, z0 + 10.0, z0 + 80.0, 60.0, 45.0)
    f.box("cart_rim", "darkmetal", lx, ly, z0 + 80.0, z0 + 84.0, 64.0, 49.0)
    for sx in (-22.0, 22.0):
        f.ell("cart_wheel", "black", lx + sx, ly - 18.0, z0 + 8.0, 8.0, 8.0, 8.0)
    f.cyl("cart_handle", "darkmetal", lx, ly - 30.0, z0 + 70.0, z0 + 110.0, 3.0)
    for i in range(5):
        f.ell("cart_ball", "ball", lx - 20.0 + i * 10.0, ly + 5.0, z0 + 88.0, 4.0, 4.0, 4.0)
    bump("ball carts")


def flag_pole(f, lx, ly, z0, mk):
    f.cyl("flag_base", "concrete", lx, ly, z0, z0 + 12.0, 18.0)
    f.cyl("flag_pole", "steel", lx, ly, z0 + 12.0, z0 + 520.0, 4.0)
    f.ell("flag_finial", "brass", lx, ly, z0 + 524.0, 5.0, 5.0, 5.0)
    f.box("flag", mk, lx + 50.0, ly, z0 + 470.0, z0 + 510.0, 100.0, 2.0)
    bump("flag poles")


def paddle(f, lx, ly, z0, mk="fabric_teal", yaw=0.0):
    """A pickleball paddle lying on a bench: grip and a flat oval head."""
    pf = f.sub(lx, ly, yaw, z0)
    pf.box("paddle_grip", "black", -16.0, 0.0, 6.0, 10.0, 18.0, 4.0)
    pf.ell("paddle_head", mk, 6.0, 0.0, 8.0, 14.0, 10.0, 1.6)
    bump("paddles")


# ------------------------------------------------------------------ the courts
def court(f, cx, cy, pz):
    """One pickleball court: painted surface, full lines, net with padded posts, a bench
    with a paddle, and balls."""
    cf = f.sub(cx, cy, 0.0, pz)
    cf.box("court_paint", "court", 0.0, 0.0, 0.0, 1.0, 610.0, 1341.0)
    # lines 0.6 cm above the paint so nothing is coplanar
    for sy in (-671.0, 671.0):
        cf.box("court_line", "line", 0.0, sy, 1.0, 1.6, 618.0, 5.0)
    for sx in (-306.0, 306.0):
        cf.box("court_line", "line", sx, 0.0, 1.0, 1.6, 5.0, 1352.0)
    for sy in (-213.0, 213.0):
        cf.box("court_line", "line", 0.0, sy, 1.0, 1.6, 610.0, 5.0)
    for y0, y1 in ((-671.0, -213.0), (213.0, 671.0)):
        cf.box("court_line", "line", 0.0, (y0 + y1) / 2.0, 1.0, 1.6, 5.0, y1 - y0)
    # net at y 0: posts, padded bases, tape, mesh, centre strap
    for sx in (-330.0, 330.0):
        cf.cyl("net_post_base", "black", sx, 0.0, 1.0, 5.0, 14.0)
        cf.cyl("net_post", "darkmetal", sx, 0.0, 5.0, 93.0, 4.5)
        cf.cyl("net_post_cap", "black", sx, 0.0, 93.0, 99.0, 5.5)
    cf.box("net_top", "white", 0.0, 0.0, 85.0, 91.0, 650.0, 1.6)
    cf.box("net_mesh", "wire", 0.0, 0.0, 12.0, 85.0, 650.0, 1.0)
    cf.box("net_bottom", "white", 0.0, 0.0, 10.0, 12.0, 650.0, 1.6)
    cf.box("net_strap", "white", 0.0, 0.0, 12.0, 91.0, 5.0, 1.8)
    for sx in (-325.0, 325.0):
        cf.box("net_side_tape", "white", sx, 0.0, 12.0, 91.0, 6.0, 1.8)
    cf.box("net_strap_foot", "stonedark", 0.0, 0.0, 1.0, 10.0, 30.0, 12.0)
    # bench behind the south baseline, paddle on it, balls on the court
    bench(cf, 0.0, -850.0, 1.0, yaw=0.0)
    paddle(cf, 60.0, -850.0, 50.0, "fabric_teal", yaw=0.0)
    for bx, by in ((-150.0, -250.0), (120.0, 320.0)):
        cf.ell("ball", "ball", bx, by, 5.0, 4.0, 4.0, 4.0)
    bump("courts")


def fence_line(f, ax, ay, bx, by, z0, gap=None, height=FENCE_H, first_post=True, last_post=True):
    """One straight fence run with posts every ~3 m, wire panels and a top rail.
    gap is (t0, t1) along the run in cm where the gate opening is (no panel or rail).
    first_post / last_post False skip the post at (ax, ay) / (bx, by), which another run
    already placed at that corner."""
    ln = math.hypot(bx - ax, by - ay)
    if ln < 1.0:
        return
    n = max(1, int(round(ln / 300.0)))
    ux, uy = (bx - ax) / ln, (by - ay) / ln
    yaw = math.degrees(math.atan2(by - ay, bx - ax))
    for i in range(n + 1):
        if i == 0 and not first_post:
            continue
        if i == n and not last_post:
            continue
        t = i * ln / n
        px, py = ax + ux * t, ay + uy * t
        f.cyl("fen_post", "darkmetal", px, py, z0, z0 + height + 10.0, 4.0)
        f.cyl("fen_post_cap", "black", px, py, z0 + height + 10.0, z0 + height + 16.0, 5.0)
        bump("fence posts")
    for i in range(n):
        t0, t1 = i * ln / n, (i + 1) * ln / n
        tm = (t0 + t1) / 2.0
        if gap and gap[0] <= tm <= gap[1]:
            continue
        mx, my = ax + ux * tm, ay + uy * tm
        seg = ln / n - 9.0
        f.box("fen_panel", "wire", mx, my, z0 + 2.0, z0 + height, seg, 1.0, yaw=yaw)
        f.box("fen_rail", "darkmetal", mx, my, z0 + height, z0 + height + 6.0, seg, 3.0, yaw=yaw)
        f.box("fen_curb", "concrete", mx, my, z0, z0 + 8.0, seg + 8.0, 24.0, yaw=yaw)
        bump("fence panels")


def fence_ring(f, hw, hd, z0, gate_x, gate_w):
    """The court enclosure fence, with a gate opening on the south run at gate_x."""
    cx, cy = BANK_CX, BANK_CY
    x0, x1 = cx - hw, cx + hw
    y0, y1 = cy - hd, cy + hd
    g0 = gate_x - gate_w / 2.0 - x0
    fence_line(f, x0, y0, x1, y0, z0, gap=(g0, g0 + gate_w))     # south, with the gate
    fence_line(f, x0, y1, x1, y1, z0, first_post=False)           # north
    fence_line(f, x0, y0, x0, y1, z0, first_post=False)           # west
    fence_line(f, x1, y0, x1, y1, z0, first_post=False, last_post=False)   # east
    bump("court enclosures")


def light_pole(f, lx, ly, z0, banner=None):
    """A floodlight mast: concrete footing, steel pole, cross arm, three aimed heads and a
    club banner."""
    f.cyl("lp_base", "concrete", lx, ly, z0, z0 + 24.0, 22.0)
    f.box("lp_base_plate", "darkmetal", lx, ly, z0 + 24.0, z0 + 27.0, 30.0, 30.0)
    f.cyl("lp_pole", "steel", lx, ly, z0 + 24.0, z0 + 900.0, 8.0)
    f.box("lp_arm", "steel", lx, ly, z0 + 876.0, z0 + 892.0, 300.0, 12.0)
    for dx in (-100.0, 0.0, 100.0):
        f.box("lp_yoke", "darkmetal", lx + dx, ly, z0 + 892.0, z0 + 898.0, 6.0, 36.0)
        f.boxc("lp_head", "darkmetal", lx + dx, ly, z0 + 904.0, 54.0, 34.0, 16.0, pitch=-28.0)
        f.boxc("lp_lens", "glow_white", lx + dx, ly, z0 + 894.0, 44.0, 28.0, 4.0, pitch=-28.0)
    if banner:
        f.box("lp_banner_bar", "steel", lx + 9.0, ly, z0 + 762.0, z0 + 766.0, 3.0, 50.0)
        f.box("lp_banner", banner, lx + 9.0, ly, z0 + 620.0, z0 + 762.0, 2.0, 44.0)
        f.box("lp_banner_hem", "white", lx + 9.0, ly, z0 + 616.0, z0 + 620.0, 2.4, 44.0)
    f.light("court_flood", lx, ly, z0 + 880.0, 70.0, 1800.0, (255, 250, 238))
    bump("light poles")


def bleacher(f, lx, ly, z0, length, rows, facing_yaw=0.0, canopy=False):
    """Stepped bleacher seating on a steel frame: front row at lx 0 facing +lx, rows rising
    behind (-lx), end frames, back rail, and an optional shade canopy over it."""
    bf = f.sub(lx, ly, facing_yaw, z0)
    for k in range(rows):
        z = 45.0 + k * 45.0
        back = -k * 60.0
        bf.box("bl_riser", "concrete", back, 0.0, 0.0, z, 22.0, length)
        bf.box("bl_seat", "steel", back - 5.0, 0.0, z, z + 8.0, 46.0, length)
        bf.box("bl_nosing", "darkmetal", back + 16.5, 0.0, z + 2.0, z + 8.0, 4.0, length)
    for sy in (-length / 2.0 - 6.0, length / 2.0 + 6.0):
        bf.box("bl_side", "darkmetal", -(rows - 1) * 30.0, sy, 0.0, 45.0 + rows * 45.0,
               rows * 60.0 + 20.0, 12.0)
    for tier, ly, mk in ((0, -length * 0.3, "fabric_teal"), (1, length * 0.15, "fabric_cream"),
                         (2, -length * 0.1, "fabric_navy")):
        zt = 45.0 + tier * 45.0 + 8.0
        bf.box("bl_towel", mk, -tier * 60.0 + 8.0, ly, zt, zt + 7.0, 55.0, 40.0)
    bump("bleacher towels", 3)
    rail_y = -(rows - 1) * 60.0 - 40.0
    rail_z = 45.0 + (rows - 1) * 45.0 + 8.0
    bf.tube("bl_rail", "steel", (rail_y, -length / 2.0, rail_z + 3.0),
            (rail_y, length / 2.0, rail_z + 3.0), 3.0)
    for sy in range(int(-length / 2.0 + 50.0), int(length / 2.0), 200):
        bf.box("bl_rail_post", "darkmetal", rail_y, float(sy), 0.0, rail_z, 6.0, 6.0)
    if canopy:
        for sy in (-length / 2.0 + 60.0, length / 2.0 - 60.0):
            for bx in (30.0, -(rows - 1) * 60.0 - 70.0):
                bf.cyl("cnp_post", "steel", bx, sy, 0.0, 288.0, 5.0)
                bf.box("cnp_foot", "darkmetal", bx, sy, 0.0, 6.0, 22.0, 22.0)
        bf.box("cnp_beam", "darkmetal", -(rows - 1) * 30.0, 0.0, 288.0, 300.0,
               rows * 60.0 + 160.0, length + 60.0)
        bf.box("cnp_roof", "fabric_cream", -(rows - 1) * 30.0, 0.0, 300.0, 308.0,
               rows * 60.0 + 200.0, length + 100.0)
        bump("shade canopies")
    bump("bleachers")


def scoreboard(f, lx, ly, z0, title):
    """A lit scoreboard on two posts, face toward +ly."""
    sf = f.sub(lx, ly, 0.0, z0)
    for sx in (-110.0, 110.0):
        sf.cyl("sb_foot", "concrete", sx, 0.0, 0.0, 8.0, 12.0)
        sf.cyl("sb_post", "steel", sx, 0.0, 8.0, 250.0, 5.0)
    sf.box("sb_frame", "black", 0.0, 0.0, 250.0, 420.0, 320.0, 16.0)
    sf.box("sb_face", "glow_cool", 0.0, 10.0, 262.0, 408.0, 290.0, 4.0)
    sf.box("sb_visor", "black", 0.0, 14.0, 408.0, 414.0, 310.0, 20.0)
    sf.text("sb_title", title, 0.0, 13.0, 382.0, 18.0, (8, 26, 36), yaw=90.0)
    sf.text("sb_home", "6", 0.0, 13.0, 330.0, 34.0, (8, 26, 36), yaw=90.0)
    sf.text("sb_away", "4", 0.0, 13.0, 282.0, 26.0, (8, 26, 36), yaw=90.0)
    bump("scoreboards")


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


def clubhouse(f, lx, ly, z0, name):
    """The clubhouse bar: glass-fronted pavilion, bar and back bar, stools, high tables."""
    cf = f.sub(lx, ly, 0.0, z0)
    W, D = 1600.0, 800.0
    hw, hd = W / 2.0, D / 2.0
    cf.box("ch_slab", "concrete", 0.0, 0.0, 0.0, 4.0, W, D + 40.0)
    cf.box("ch_floor", "stonedark", 0.0, 0.0, 4.0, 8.0, W - 40.0, D - 40.0)
    cf.box("ch_wall", "white", 0.0, -hd + 10.0, 8.0, 338.0, W - 40.0, 20.0)
    cf.box("ch_wall", "white", -hw + 10.0, 0.0, 8.0, 338.0, 20.0, D)
    cf.box("ch_wall", "white", hw - 10.0, 0.0, 8.0, 338.0, 20.0, D)
    for x0, x1 in ((-hw + 30.0, -75.0), (75.0, hw - 30.0)):
        cf.box("ch_glass", "glass", (x0 + x1) / 2.0, hd - 12.0, 4.0, 320.0, x1 - x0, 4.0)
        n = max(2, int((x1 - x0) / 150.0))
        for i in range(1, n):
            mx = x0 + (x1 - x0) * i / n
            cf.box("ch_mullion", "darkmetal", mx, hd - 7.0, 4.0, 320.0, 6.0, 6.0)
    cf.box("ch_beam", "darkmetal", 0.0, hd - 12.0, 320.0, 338.0, W - 40.0, 14.0)
    for sx in (-70.0, 70.0):
        cf.box("ch_door_post", "darkmetal", sx, hd - 7.0, 4.0, 320.0, 10.0, 6.0)
        cf.cyl("ch_door_pull", "brass", sx + (5.0 if sx < 0 else -5.0), hd - 2.0,
               120.0, 200.0, 2.0)
    cf.box("ch_door_head", "darkmetal", 0.0, hd - 7.0, 300.0, 320.0, 130.0, 6.0)
    cf.box("ch_threshold", "stone", 0.0, hd - 40.0, 4.0, 8.0, 200.0, 80.0)
    cf.box("ch_roof", "concrete", 0.0, 0.0, 338.0, 366.0, W + 120.0, D + 120.0)
    cf.box("ch_fascia", "black", 0.0, hd + 55.0, 290.0, 338.0, W + 120.0, 14.0)
    cf.box("ch_ceiling", "glow_warm", 0.0, 0.0, 332.0, 334.0, W - 80.0, D - 80.0)
    cf.cyl("ch_rose", "darkmetal", 0.0, -60.0, 334.0, 338.0, 8.0)
    cf.box("ch_sign", "black", 0.0, hd + 65.0, 294.0, 330.0, 700.0, 6.0)
    cf.box("ch_sign_glow", "glow_warm", 0.0, hd + 63.5, 288.0, 294.0, 680.0, 3.0)
    cf.text("ch_name", name, 0.0, hd + 70.0, 312.0, 24.0, (255, 236, 205), yaw=90.0)
    # interior: bar along the south wall, back bar above it, stools, high tables
    cf.box("bar_body", "stone", 0.0, -hd + 200.0, 8.0, 105.0, 900.0, 110.0)
    cf.box("bar_top", "stonewhite", 0.0, -hd + 200.0, 105.0, 113.0, 960.0, 150.0)
    cf.box("bar_rail", "brass", 0.0, -hd + 277.0, 100.0, 104.0, 900.0, 4.0)
    cf.box("bar_kick", "darkmetal", 0.0, -hd + 258.0, 8.0, 20.0, 900.0, 6.0)
    cf.box("backbar", "stonedark", 0.0, -hd + 35.0, 8.0, 300.0, 760.0, 25.0)
    for zi in (120.0, 170.0, 220.0, 270.0):
        cf.box("bar_shelf", "darkmetal", 0.0, -hd + 60.0, zi, zi + 5.0, 720.0, 24.0)
        for i in range(9):
            bx = -320.0 + i * 80.0
            mk = "bottle" if (i + int(zi)) % 3 else "glass"
            cf.cyl("bar_bottle", mk, bx, -hd + 60.0, zi + 5.0, zi + 34.0, 4.6)
    cf.box("bar_glow", "bulb_warm", 0.0, -hd + 76.0, 266.0, 271.0, 720.0, 3.0)
    for i in range(5):
        sx = -360.0 + i * 180.0
        cf.cyl("bar_stool_seat", "fabric_teal", sx, -hd + 320.0, 60.0, 68.0, 20.0)
        cf.cyl("bar_stool_post", "steel", sx, -hd + 320.0, 12.0, 60.0, 3.5)
        cf.cyl("bar_stool_foot", "steel", sx, -hd + 320.0, 8.0, 12.0, 14.0)
    for tx in (-450.0, 0.0, 450.0):
        cf.cyl("ch_table_post", "black", tx, 200.0, 8.0, 72.0, 3.0)
        cf.cyl("ch_table_top", "stonewhite", tx, 200.0, 72.0, 76.0, 32.0)
        for sy in (-45.0, 45.0):
            cf.cyl("ch_chair", "fabric_sage", tx, 200.0 + sy, 46.0, 52.0, 18.0)
            cf.cyl("ch_chair_post", "steel", tx, 200.0 + sy, 8.0, 46.0, 2.5)
    cf.box("ch_neon", "neon_cyan", 0.0, -hd + 25.0, 300.0, 303.0, 500.0, 2.0)
    cf.cyl("ch_pendant", "brass", 0.0, -60.0, 290.0, 338.0, 2.0)
    cf.ell("ch_pendant_bulb", "bulb_warm", 0.0, -60.0, 286.0, 10.0, 10.0, 8.0)
    cf.light("ch_light", 0.0, -150.0, 320.0, 40.0, 800.0)
    cf.light("ch_light", 0.0, 250.0, 320.0, 35.0, 700.0)
    bump("clubhouses")


def terrace(f, lx, ly, z0, rng):
    """The clubhouse terrace: cafe tables with parasols, lounge sofas, fire bowl, planters,
    festoon lights on posts."""
    tf = f.sub(lx, ly, 0.0, z0)
    for tx, para in ((-560.0, True), (0.0, False), (560.0, True)):
        cafe_table(tf, tx, 40.0, 0.0, "fabric_cream", para=para)
    lounge_sofa(tf, -470.0, -160.0, 0.0, 0.0)
    lounge_sofa(tf, 470.0, -160.0, 0.0, 180.0)
    tf.box("ter_table", "stonedark", 0.0, -160.0, 0.0, 30.0, 220.0, 90.0)
    fire_bowl(tf, 0.0, 150.0, 0.0)
    low_planter(tf, rng, -700.0, 170.0, 0.0)
    low_planter(tf, rng, 700.0, 170.0, 0.0)
    for px in (-780.0, 780.0):
        tf.cyl("ter_post", "black", px, 200.0, 0.0, 380.0, 4.0)
        tf.cyl("ter_post_foot", "black", px, 200.0, 0.0, 5.0, 10.0)
    wx0, wy0 = tf.world(-780.0, 200.0)
    wx1, wy1 = tf.world(780.0, 200.0)
    festoon(f.b, wx0, wy0, z0 + 376.0, wx1, wy1, z0 + 376.0)
    tf.light("ter_light", 0.0, 60.0, 300.0, 40.0, 900.0)
    bump("terraces")


# ------------------------------------------------------------------ one whole complex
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


def build_complex(b, cx, cy, gz, foot, name, club, variant, rng, rot):
    """The whole pickleball complex on one frame (site centre cx, cy; ground top gz)."""
    f = Frame(b, cx, cy, gz, 90.0 if rot else 0.0)
    accent = ACCENTS[variant % len(ACCENTS)]
    hw, hd = SITE_HW, SITE_HD
    mod_dx = (MOD_W + MOD_GX) / 2.0
    mod_dy = (MOD_D + MOD_GY) / 2.0
    bank_hw = MOD_W + MOD_GX / 2.0
    bank_hd = MOD_D + MOD_GY / 2.0
    # ground pad and hardscape (local z: grass top 0, plaza/path/pad top PLAZA_H)
    f.box("site_soil", "soil", 0.0, 0.0, foot - gz, -6.0, 2 * hw, 2 * hd)
    f.box("site_grass", "grass", 0.0, 0.0, -6.0, 0.0, 2 * hw, 2 * hd)
    f.box("plaza", "pave", 0.0, 625.0, 0.0, PLAZA_H, 4300.0, 4950.0)
    f.box("entry_path", "pave", 450.0, -2575.0, 0.0, PLAZA_H, 300.0, 1450.0)
    f.box("club_pave", "pave", CH_X, -2525.0, 0.0, PLAZA_H, 1600.0, 1350.0)
    # a darker paving border round the plaza so it reads as a designed deck, not a slab
    for (bx, by, sx, sy) in ((0.0, -1840.0, 4260.0, 20.0), (0.0, 3090.0, 4260.0, 20.0),
                             (-2140.0, 625.0, 20.0, 4950.0), (2140.0, 625.0, 20.0, 4950.0)):
        f.box("plaza_band", "stonedark", bx, by, PLAZA_H, PLAZA_H + 0.6, sx, sy)
    # the clubhouse and its terrace
    clubhouse(f, CH_X, CH_Y, PLAZA_H, club)
    terrace(f, CH_X, TER_Y, PLAZA_H, rng)
    # entrance gate on the path
    gate(f, 450.0, -3150.0, PLAZA_H, name)
    # the four courts, 2 x 2 in the bank
    for mx in (-mod_dx, mod_dx):
        for my in (BANK_CY - mod_dy, BANK_CY + mod_dy):
            court(f, mx, my, PLAZA_H)
    fence_ring(f, bank_hw + FENCE_OFF, bank_hd + FENCE_OFF, PLAZA_H, 0.0, 240.0)
    # bleachers, one shaded grandstand west and a smaller bank east
    bleacher(f, -1900.0, 600.0, PLAZA_H, 1600.0, 3, facing_yaw=0.0, canopy=True)
    bleacher(f, 1900.0, 500.0, PLAZA_H, 1200.0, 3, facing_yaw=180.0)
    # floodlight masts at the four corners of the bank
    for (px, py) in ((-1500.0, -1700.0), (1500.0, -1700.0), (-1500.0, 3000.0), (1500.0, 3000.0)):
        light_pole(f, px, py, PLAZA_H, banner=accent)
    scoreboard(f, 1000.0, -1650.0, PLAZA_H, name)
    # service bits round the courts (plaza pieces stand on PLAZA_H, grass pieces on 0)
    water_station(f, -300.0, -1700.0, PLAZA_H)
    ball_cart(f, -700.0, -1450.0, PLAZA_H)
    bench(f, 900.0, -2450.0, 0.0, yaw=90.0)
    bench(f, 900.0, -2900.0, 0.0, yaw=90.0)
    bench(f, 100.0, -2350.0, 0.0, yaw=-90.0)
    trash_bin(f, 750.0, -1950.0, 0.0)
    trash_bin(f, -1950.0, -1300.0, PLAZA_H)
    for py in (-3250.0, -2600.0, -1950.0):
        for px in (270.0, 630.0):
            bollard(f, px, py, 0.0)
    flag_pole(f, 900.0, -3100.0, 0.0, accent)
    flag_pole(f, 1200.0, -2820.0, 0.0, "fabric_cream")
    flag_pole(f, 1600.0, -2050.0, 0.0, "fabric_navy")
    lantern(f, -1000.0, -1750.0, PLAZA_H)
    lantern(f, 1000.0, -1750.0, PLAZA_H)
    for (px, py) in ((1500.0, 1700.0), (-1500.0, 2000.0), (1500.0, -700.0), (-1500.0, -700.0)):
        planter_box(f, rng, px, py, PLAZA_H, yaw=0.0)
    # planting: beds on the grass margins, not on the plaza
    plant_bed(f, rng, 0.0, 3200.0, 4200.0, 200.0, 0.0, palms=5, shrubs=10, flowers=8)
    plant_bed(f, rng, -1000.0, -3350.0, 1700.0, 100.0, 0.0, palms=0, shrubs=0, flowers=10, lanterns=3)
    plant_bed(f, rng, 1800.0, -2700.0, 700.0, 900.0, 0.0, palms=3, shrubs=8, flowers=6)
    plant_bed(f, rng, 150.0, -2900.0, 160.0, 300.0, 0.0, palms=0, shrubs=3, flowers=3)
    for (px, py) in ((-2150.0, 2400.0), (2100.0, -1600.0), (-2100.0, -700.0)):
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
    """Check one candidate site and build the complex there if it fits. Returns (cx, cy) or None."""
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
    if not clear.is_clear(cx - ex, cx + ex, cy - ey, cy + ey, foot, gz + 1100.0,
                           what=f"pickleball {block} ({district})"):
        return None
    rng = random.Random(OP.seed(f"pplx-{block}-{int(cx)}-{int(cy)}-{int(rot)}"))
    local = Batch()
    snap = dict(COUNT)
    seq = dict(SEQ)
    try:
        build_complex(local, cx, cy, gz, foot, name, club, variant, rng, rot)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        SEQ.clear()
        SEQ.update(seq)
        log(f"complex FAILED on {block} ({district}), nothing from it kept: {e}\n"
            f"{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - ex, cx + ex, cy - ey, cy + ey, foot, gz + 1100.0)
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
    log("pass_par_pickleball: threshold ends flush with the clubhouse slab (moved 50 cm "
        "south of the old spot); front glass and door posts run down to the slab; "
        "scoreboard face sits proud of its frame; plaza bands rebuilt at 0.6 cm so they "
        "render; no complex moved otherwise")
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
                log(f"{district} ({ring}): complex placed ({len(built)}/{MAX_SITES})")
            else:
                SKIPPED.append(f"{district} (nothing fitted)")
                log(f"{district}: no block had room for the pickleball complex")

    batch.flush()
    log(f"complexes built: {len(built)}/{MAX_SITES} " +
        (", ".join(f"{SITE_NAMES[i % len(SITE_NAMES)]} ({r} {d} {blk})"
                   for i, (r, d, blk, _, _) in enumerate(built)) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    rings = {r for r, _, _, _, _ in built}
    if not built:
        log("ERROR: no pickleball complex could be built; job 419 asks for courts in ring 2 and "
            "ring 3 (every district was tried; see the skip lines above)")
    elif rings != {"ring 2", "ring 3"}:
        log(f"NOTE: complexes only in {sorted(rings)}; the other ring had no fitting block "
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
