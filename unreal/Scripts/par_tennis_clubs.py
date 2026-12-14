"""par_tennis_clubs: Tennis clubs in the estates and ring 3 (job 586 of the office swarm).

SWARM.md job row 586, word for word:
"| 586 | `par_tennis_clubs` | Tennis clubs in the estates and ring 3: lit hard and clay courts,
a white clubhouse with a terrace bar, seating along the courts | `ptcx_` |
`City/Paradise/TennisClubs` |  | open |"

Governing text: the "More utopia (573-592, Dec 13): add-only" section of SWARM.md plus
Ryan's utopia rule (Dec 13) and the City build-out rules in RULES.md. Additions only,
own prefix and folder, `city_clear.Clearance` before every piece, stand on
`clear.ground(x, y)`, and where that finds nothing usable, skip the spot and log it.
Invented names, no people, no real brands, no browns on facades or furniture (the clay
court surface itself is a real clay colour, as the job asks for clay courts; everything
built round it stays white, grey, glass, steel and cream). Never on Ryan's tower, never
inside another job's footprint, clear of every earlier hangout and paradise job's
pieces. Blocks come from `outskirts_plan.py`, so nothing lands on asphalt. Every
RULES.md pass holds (bug pass, cleanup pass, photoreal bar, cross-check by another AI
family). No final pass.

What it builds (label prefix ptcx_, folder City/Paradise/TennisClubs; existing
materials and engine shapes only, no new assets, nothing hidden, nothing removed except
its own prefix):
- Up to two clubs: the first on the first fitting block in the Estates (ring 3), the
  second on the first fitting block in another ring 3 district (lakeside, campus,
  resort, market, music, cinema, fashion). A site is 68 x 80 m, tried flat and
  rotated, at the block centre and a few offsets inside the block line, on dry traced
  land with at most 250 cm of ground spread, clear of every existing building with
  `city_clear.Clearance`, clear of the River Walk keep-out. A district with no fitting
  block is logged and the next is tried; a club that cannot be built is skipped whole,
  never half.
- Each club: a fenced bank of two lit courts (one blue hard court with a green
  surround, one clay court, full tennis lines, nets with padded posts, centre straps
  and side tapes), four floodlight masts, a tall umpire chair per court, benches with
  rackets and balls, ball carts, a water station, two lit scoreboards, a three-tier
  shaded grandstand with towels, a white clubhouse (glass front, bar and back bar
  with lit bottles, stools, high tables) with a furnished terrace bar (outdoor bar
  counter under a pergola, cafe tables and parasols, lounge sofas, fire bowl, festoon
  lights), a lit entrance gate and sign, flag poles, bollards, lanterns, planter beds,
  palms and flowers. Point lights cast no shadows and are capped; the rest of the
  night glow is emissive. No people, no brands.

Photoreal pass (job 623, pass_par_tennis_clubs; model SubQ Savant 1.4 Free): same
prefix, folder and placements except one logged move. What changed:
- Courts: the net hangs from its posts with the real sag (107 cm at the posts, 91.4 cm
  at the centre strap) as 24 mesh and tape segments instead of one flat sheet, with a
  padded post base, cap, crank and knob per post; the side tapes sit just inside the
  posts (on the post axis they were completely hidden by them). The line groups each
  have their own top, so crossing lines no longer share a top face and flicker.
- Umpire chairs rebuilt: four braced legs, a ladder with side rails (the steps floated
  with nothing holding them), armrests, a footrest and a writing shelf on brackets (both
  floated off the frame), and a canopy on posts that stand on the seat (they were 15 cm
  outside it).
- Rackets: an oval frame of real segments with a string bed in the opening; the old head
  was a solid oval with the strings buried inside it, invisible.
- Parasols: eight sloped panels meeting at the rim with a hanging valance instead of
  four oversized rectangles, each panel offset so no two tops are coplanar.
- Furniture: the sofa arms sat 9 cm off the seat with nothing under them (now on the
  base edge); the terrace stool feet were 4 cm into the plaza (now on it); the bench back
  posts were 2 cm behind the backrest (now on it); the pergola festoon is two spans so no
  bulb hangs inside the middle post; the festoon wire pitch was inverted, so every wire
  sloped the opposite way to its bulbs (now it follows them).
- Clubhouse: glass and mullions start on the floor top (they were 4 cm into the slab);
  glass door leaves with rails, and the pulls moved onto them; a lit interior cove under
  the header; the roof fascia wraps all four sides; the threshold no longer shares the
  floor top; the terrace moved 250 north (logged in the run) because its bar's back bar
  covered the clubhouse door.
- Flicker and dupes: the plaza border corners no longer overlap (they shared a top); the
  grandstand nosing stands 4 mm proud of the seat (it shared its top); the fence curbs
  stop short of the posts with a per-run height difference at the corners; the fence
  windscreens get a white top hem; the court gate has two framed open leaves; the
  scoreboards are double-faced (the back read blank from the terrace); the floodlight
  masts get a control cabinet, conduit and winch; the side planting beds moved 100 out
  (their palm rings clipped the plaza edge), logged in the run.
- Lights: the cap goes from 12 to 16 so both clubs get their full eight. No light casts
  shadows.

Run in the live editor (PC session only):
    py "Scripts/par_tennis_clubs.py"
Log: par_tennis_clubs.txt next to this script. Safe to re-run: it destroys every ptcx_
actor first (after every reused asset path has been loaded, so a missing asset stops the
run before anything is destroyed) and then rebuilds the same clubs on the same blocks.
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

P = "ptcx_"
FOLDER = "City/Paradise/TennisClubs"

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
    "hard_play": [SF + "M_SF_PlasterNavy"],
    "hard_outer": [LX + "M_Lifex_UmbSage"],
    "clay": [PLZ + "M_PLZ_Soil", LX + "M_Lifex_Soil"],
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

SITE_NAMES = ["ESTATE TENNIS CLUB", "GOLDEN SET TENNIS", "TOPSPIN HOUSE"]
BAR_NAMES = ["THE BASELINE", "DEUCE HOUSE", "LOVE-ALL BAR"]
ACCENTS = ["fabric_teal", "fabric_navy", "fabric_sage"]
ESTATES_DISTRICT = "estates"
RING3_REST = ["lakeside", "campus", "resort", "market", "music", "cinema", "fashion"]

SITE_HW, SITE_HD = 3400.0, 4000.0      # half extents of one site (68 x 80 m)
FLAT_TOL = 250.0                       # max traced ground spread under a site (cm)
WATER_TOL = 5.0
PLAZA_H = 8.0                          # hardscape top above the ground (cm)

BANK_CX, BANK_CY = 0.0, 800.0          # the court bank centre, local
MOD_CX = (-1150.0, 1150.0)             # hard court (west), clay court (east)
CT_W, CT_L = 1097.0, 2377.0            # doubles court, real size (cm)
MOD_W, MOD_D = 2000.0, 3800.0          # one court module (court + runoff)
FENCE_OFF, FENCE_H = 250.0, 360.0
CH_X, CH_Y = -1200.0, -2900.0          # clubhouse centre (1700 x 850)
TER_X, TER_Y = -1200.0, -1750.0        # terrace centre (1700 x 950); was -2000, see build_club
PATH_X = 60.0                          # entry path centre, 240 wide
GATE_X, GATE_W = 60.0, 240.0           # fence gate on the south run
MAX_SITES = 2
MAX_LIGHTS = 16                        # 8 per club: 4 floods, gate, 2 clubhouse, terrace
MAX_BLOCKS = 8                         # blocks tried per district before moving on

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
    flush() makes one ISM actor per queue. A club builds into its own Batch, merged only
    when the whole club succeeds."""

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
        stainless tube instead of square bars."""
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
        bf.box("bench_backpost", "darkmetal", sx, -39.0, 44.0, 98.0, 4.0, 6.0)
    bump("benches")


def parasol(f, lx, ly, z0, mk="fabric_cream"):
    """A market parasol: a black pole, eight sloped fabric panels meeting at the rim,
    a hanging valance and a brass finial. Each panel sits a quarter cm above the last so
    no two panel tops are coplanar where they overlap near the pole (they would flicker)."""
    f.cyl("par_pole", "black", lx, ly, z0, z0 + 240.0, 2.5)
    for k in range(8):
        a = k * 45.0
        cx, cy = rel(lx, ly, a, 80.0, 0.0)
        f.boxc("par_panel", mk, cx, cy, z0 + 221.0 + k * 0.25, 170.0, 126.0, 1.6, yaw=a, pitch=-8.0)
        vx, vy = rel(lx, ly, a, 158.0, 0.0)
        f.boxc("par_valance", mk, vx, vy, z0 + 204.5 + k * 0.25, 3.0, 132.0, 7.0, yaw=a)
    f.cyl("par_finial", "brass", lx, ly, z0 + 238.0, z0 + 254.0, 3.0)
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
    sf.box("sofa_seat", "fabric_cream", 0.0, 0.0, 26.0, 42.0, 206.0, 64.0)
    sf.box("sofa_back", "fabric_cream", -88.0, 0.0, 42.0, 82.0, 24.0, 64.0)
    for sy in (-33.0, 33.0):
        # the arms stood at +-60, 9 cm off the seat with nothing under them; on the base
        # edge they sit on the base and against the cushion
        sf.box("sofa_arm", "fabric_cream", 0.0, sy, 26.0, 58.0, 200.0, 18.0)
        sf.box("sofa_arm_cap", "darkmetal", 0.0, sy, 58.0, 60.0, 202.0, 20.0)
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
        # pitch is the angle up from the horizontal: the old minus sign made every wire
        # slope the opposite way from the bulbs hanging on it
        b.box("fest_wire", "black", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, dz), 1.0, 1.0, math.degrees(math.atan2(dy, dx)),
              math.degrees(math.atan2(dz, hl)))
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


def racket(f, lx, ly, z0, mk="fabric_teal", yaw=0.0):
    """A tennis racket lying on a bench: grip with a band, shaft, throat, an oval frame
    and a string bed. The old head was a solid oval with the string bed buried inside it
    (invisible); the frame is now a ring of segments with strings crossing in the opening."""
    rf = f.sub(lx, ly, yaw, z0)
    rf.box("racket_grip", "black", -34.0, 0.0, 6.0, 10.0, 34.0, 4.5)
    rf.box("racket_grip_band", "white", -18.0, 0.0, 6.0, 10.0, 2.5, 4.8)
    rf.box("racket_shaft", "darkmetal", -9.0, 0.0, 6.4, 9.6, 18.0, 3.0)
    for sy in (-1.0, 1.0):
        rf.tube("racket_throat", "darkmetal", (-2.0, sy * 3.0, 8.0), (7.0, sy * 8.0, 7.1), 1.2)
    cx, cy, rx, ry, hz = 20.0, 0.0, 19.0, 14.0, 7.1
    n = 16
    prev = None
    for i in range(n + 1):
        a = 2.0 * math.pi * i / n
        p = (cx + rx * math.cos(a), cy + ry * math.sin(a), hz)
        if prev is not None:
            rf.tube("racket_frame", mk, prev, p, 1.1)
        prev = p
    for k in range(-3, 4):
        yy = k * (ry / 3.5)
        hx = rx * math.sqrt(max(0.0, 1.0 - (yy / ry) ** 2))
        rf.box("racket_string", "wire", cx, yy, hz, hz + 0.4, 2.0 * hx, 0.6)
    for k in range(-3, 4):
        xx = k * (rx / 3.5)
        hy = ry * math.sqrt(max(0.0, 1.0 - (xx / rx) ** 2))
        rf.box("racket_string", "wire", cx + xx, 0.0, hz + 0.2, hz + 0.6, 0.6, 2.0 * hy)
    bump("rackets")


# ------------------------------------------------------------------ the courts
def tennis_court(f, cx, cy, pz, hard):
    """One tennis court at (cx, cy): painted surface, full lines, a net hung from its
    posts with the real sag (107 cm at the posts, 91.4 cm at the centre strap), padded
    posts with cranks, side tapes, centre strap and balls. hard True is blue-on-green
    hard court, else clay."""
    cf = f.sub(cx, cy, 0.0, pz)
    if hard:
        cf.box("court_outer", "hard_outer", 0.0, 0.0, 0.0, 1.0, MOD_W, MOD_D)
        cf.box("court_play", "hard_play", 0.0, 0.0, 1.0, 1.6, 1500.0, 2800.0)
        lz0 = 1.6
    else:
        cf.box("court_clay", "clay", 0.0, 0.0, 0.0, 1.0, MOD_W, MOD_D)
        lz0 = 1.0
    hw, hl = CT_W / 2.0, CT_L / 2.0
    surf_top = lz0   # paint top: balls rest on it, not on the line tops
    # baselines (10 cm) and sidelines, service lines, centre service line, centre marks.
    # Each group has its own top (0.06 apart): where lines cross, two tops at one height
    # would flicker.
    for sy in (-hl, hl):
        cf.box("court_line", "line", 0.0, sy, lz0, lz0 + 0.60, CT_W + 10.0, 10.0)
    for sx in (-hw, hw):
        cf.box("court_line", "line", sx, 0.0, lz0, lz0 + 0.54, 5.0, CT_L + 10.0)
    for sy in (-640.0, 640.0):
        cf.box("court_line", "line", 0.0, sy, lz0, lz0 + 0.48, CT_W, 5.0)
    cf.box("court_line", "line", 0.0, 0.0, lz0, lz0 + 0.42, 5.0, 1280.0)
    for sy in (-hl, hl):
        cf.box("court_line", "line", 0.0, sy + (-7.5 if sy > 0 else 7.5), lz0, lz0 + 0.36,
               5.0, 15.0)
    # net at y 0: padded posts just outside the doubles sidelines, a mesh that follows
    # the sagging top line, a white top tape, side tapes, the centre strap and its foot
    half = hw + 92.0
    n_seg = 24
    for i in range(n_seg):
        u0 = -half + 2.0 * half * i / n_seg
        u1 = -half + 2.0 * half * (i + 1) / n_seg
        um = (u0 + u1) / 2.0
        t = abs(um) / half
        top = surf_top + 91.4 + (107.0 - 91.4) * t * t
        wid = (u1 - u0) + 0.4
        # the white headband is the top 5 cm of the net, so the mesh stops under it
        # (mesh plus tape above it put the net 5 cm over the posts)
        cf.box("net_mesh", "wire", um, 0.0, surf_top + 1.0, top - 5.0, wid, 1.0)
        cf.box("net_tape", "white", um, 0.0, top - 5.0, top, wid, 1.6)
    for sx in (-half, half):
        cf.cyl("net_post_base", "black", sx, 0.0, surf_top, surf_top + 4.0, 14.0)
        cf.cyl("net_post", "darkmetal", sx, 0.0, surf_top + 4.0, surf_top + 104.0, 4.5)
        cf.cyl("net_post_cap", "black", sx, 0.0, surf_top + 104.0, surf_top + 110.0, 5.5)
        # the side tape binds the net edge just inside the post (on the post axis it
        # was completely hidden by the post)
        cf.box("net_side_tape", "white", sx - (6.0 if sx > 0 else -6.0), 0.0,
               surf_top + 1.0, surf_top + 107.0, 6.0, 1.8)
        sgn = 1.0 if sx < 0 else -1.0
        cf.tube("net_crank", "steel", (sx, 0.0, surf_top + 55.0),
                (sx + sgn * 9.0, 0.0, surf_top + 55.0), 1.2)
        cf.cyl("net_crank_knob", "black", sx + sgn * 9.0, 0.0, surf_top + 52.0,
               surf_top + 58.0, 2.2)
    cf.box("net_strap", "white", 0.0, 0.0, surf_top + 1.0, surf_top + 92.0, 5.0, 1.8)
    cf.box("net_strap_foot", "stonedark", 0.0, 0.0, surf_top, surf_top + 9.0, 30.0, 12.0)
    for bx, by in ((-300.0, -800.0), (250.0, 700.0)):
        cf.ell("ball", "ball", bx, by, surf_top + 3.4, 3.4, 3.4, 3.4)
    bump("courts")


def umpire_chair(f, lx, ly, z0, yaw=0.0):
    """A tall umpire chair: four braced legs, a ladder with rails up the back, a seat
    with backrest and armrests, a footrest and a writing shelf carried on brackets,
    and a canopy on posts that stand on the seat. Faces +lx."""
    uf = f.sub(lx, ly, yaw, z0)
    for sy in (-40.0, 40.0):
        uf.box("ump_leg", "darkmetal", 32.0, sy, 0.0, 195.0, 8.0, 8.0)
        uf.box("ump_leg", "darkmetal", -50.0, sy, 0.0, 195.0, 8.0, 8.0)
        uf.tube("ump_brace", "steel", (32.0, sy, 66.0), (-50.0, sy, 150.0), 2.0)
        uf.tube("ump_brace", "steel", (-50.0, sy, 66.0), (32.0, sy, 150.0), 2.0)
    uf.box("ump_leg_rail", "darkmetal", -9.0, 0.0, 190.0, 196.0, 90.0, 90.0)
    uf.box("ump_seat", "fabric_navy", 0.0, 0.0, 196.0, 204.0, 76.0, 76.0)
    uf.box("ump_back", "fabric_navy", -34.0, 0.0, 204.0, 252.0, 8.0, 76.0)
    uf.box("ump_back_top", "darkmetal", -34.0, 0.0, 252.0, 256.0, 10.0, 80.0)
    for sy in (-34.0, 34.0):
        uf.box("ump_arm", "darkmetal", 16.0, sy, 218.0, 222.0, 44.0, 5.0)
        uf.cyl("ump_arm_post", "steel", 36.0, sy, 204.0, 218.0, 2.5)
        uf.cyl("ump_arm_post", "steel", -4.0, sy, 204.0, 218.0, 2.5)
    uf.box("ump_foot", "steel", 50.0, 0.0, 140.0, 144.0, 30.0, 50.0)
    for sy in (-22.0, 22.0):
        uf.tube("ump_foot_brace", "steel", (34.0, sy, 118.0), (50.0, sy, 140.0), 1.5)
    uf.box("ump_shelf", "stonewhite", 48.0, 0.0, 210.0, 214.0, 34.0, 60.0)
    for sy in (-24.0, 24.0):
        uf.tube("ump_shelf_brace", "steel", (34.0, sy, 196.0), (48.0, sy, 210.0), 1.5)
    for sy in (-28.0, 28.0):
        uf.tube("ump_ladder_rail", "steel", (-78.0, sy, 0.0), (-24.0, sy, 196.0), 2.0)
    for i in range(5):
        z = 30.0 + i * 36.0
        uf.box("ump_step", "steel", -78.0 + 54.0 * z / 196.0, 0.0, z, z + 4.0, 10.0, 56.0)
    for px in (-20.0, 24.0):
        for sy in (-32.0, 32.0):
            uf.cyl("ump_canopy_post", "steel", px, sy, 204.0, 280.0, 2.5)
    uf.box("ump_canopy_frame", "darkmetal", 2.0, 0.0, 278.0, 282.0, 76.0, 72.0)
    uf.box("ump_canopy", "fabric_cream", 2.0, 0.0, 282.0, 290.0, 120.0, 110.0)
    uf.box("ump_canopy_edge", "fabric_navy", 2.0, 0.0, 277.7, 280.7, 122.0, 112.0)
    bump("umpire chairs")


def fence_line(f, ax, ay, bx, by, z0, gap=None, height=FENCE_H, first_post=True, last_post=True,
               screen=False, lift=0.0):
    """One straight fence run with posts every ~3 m, wire panels, a top rail and a low
    concrete curb. gap is (t0, t1) along the run in cm where the gate opening is (no
    panel, rail or curb). first_post / last_post False skip the post at (ax, ay) /
    (bx, by), which another run already placed at that corner. screen True adds a navy
    windscreen band on the lower half of every panel."""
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
        # curbs stop short of the post so runs meet with an expansion joint instead of
        # two coplanar curb tops (lift keeps the four runs' tops apart at the corners)
        f.box("fen_curb", "concrete", mx, my, z0, z0 + 8.0 + lift, seg - 2.0, 24.0, yaw=yaw)
        if screen:
            f.box("fen_screen", "fabric_navy", mx, my, z0 + 10.0, z0 + 160.0, seg, 1.2, yaw=yaw)
            f.box("fen_screen_hem", "white", mx, my, z0 + 158.0, z0 + 161.5, seg, 1.6, yaw=yaw)
        bump("fence panels")


def fence_ring(f, hw, hd, z0, gate_x, gate_w):
    """The court enclosure fence, with a gate opening on the south run at gate_x.
    Windscreens on the north, east and west runs; the south run stays open so the
    clubhouse terrace looks onto the courts."""
    cx, cy = BANK_CX, BANK_CY
    x0, x1 = cx - hw, cx + hw
    y0, y1 = cy - hd, cy + hd
    g0 = gate_x - gate_w / 2.0 - x0
    fence_line(f, x0, y0, x1, y0, z0, gap=(g0, g0 + gate_w))              # south, with the gate
    fence_line(f, x0, y1, x1, y1, z0, first_post=False, screen=True, lift=0.5)     # north
    fence_line(f, x0, y0, x0, y1, z0, first_post=False, screen=True, lift=1.0)     # west
    fence_line(f, x1, y0, x1, y1, z0, first_post=False, last_post=False, screen=True,
               lift=1.5)                                                       # east
    # the entrance gate stands open into the court: two framed leaves swung back
    for hx in (gate_x - gate_w / 2.0, gate_x + gate_w / 2.0):
        lf = f.sub(hx, y0, 90.0, z0)
        ll = gate_w / 2.0 - 2.0
        for lx0, lx1 in ((0.0, 6.0), (ll - 6.0, ll)):
            lf.box("gate_stile", "darkmetal", (lx0 + lx1) / 2.0, 0.0, 0.0, 160.0, 6.0, 4.0)
        for zz0, zz1 in ((0.0, 6.0), (153.0, 159.0)):
            lf.box("gate_rail", "darkmetal", ll / 2.0, 0.0, zz0, zz1, ll, 4.0)
        lf.box("gate_mesh", "wire", ll / 2.0, 0.0, 6.0, 154.0, ll - 6.0, 1.0)
        lf.box("gate_handle", "brass", ll - 10.0, 5.0, 90.0, 96.0, 4.0, 8.0)
    bump("gate leaves", 2)
    bump("court enclosures")


def light_pole(f, lx, ly, z0, banner=None):
    """A floodlight mast: concrete footing, steel pole, cross arm, three aimed heads and a
    club banner."""
    f.cyl("lp_base", "concrete", lx, ly, z0, z0 + 24.0, 22.0)
    f.box("lp_base_plate", "darkmetal", lx, ly, z0 + 24.0, z0 + 27.0, 30.0, 30.0)
    f.cyl("lp_pole", "steel", lx, ly, z0 + 24.0, z0 + 900.0, 8.0)
    # a mast is more than a pole: control cabinet, conduit up the pole, winch
    f.box("lp_cabinet", "darkmetal", lx + 21.0, ly, z0 + 27.0, z0 + 107.0, 36.0, 30.0)
    f.box("lp_cab_door", "steel", lx + 39.5, ly, z0 + 34.0, z0 + 100.0, 1.0, 24.0)
    f.cyl("lp_cab_handle", "brass", lx + 40.5, ly + 7.0, z0 + 58.0, z0 + 72.0, 1.2)
    f.ell("lp_cab_led", "glow_cool", lx + 40.3, ly - 8.0, z0 + 92.0, 1.2, 1.2, 1.2)
    f.box("lp_conduit", "steel", lx + 9.0, ly, z0 + 107.0, z0 + 872.0, 2.0, 2.0)
    f.tube("lp_winch", "darkmetal", (lx, ly - 13.0, z0 + 150.0), (lx, ly + 13.0, z0 + 150.0), 3.0)
    f.tube("lp_winch_crank", "steel", (lx, ly + 13.0, z0 + 150.0), (lx, ly + 26.0, z0 + 138.0), 1.2)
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
        bf.box("bl_nosing", "darkmetal", back + 16.5, 0.0, z + 2.0, z + 8.4, 4.0, length)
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
    """A lit tennis scoreboard on two posts, face toward +ly."""
    sf = f.sub(lx, ly, 0.0, z0)
    for sx in (-110.0, 110.0):
        sf.cyl("sb_foot", "concrete", sx, 0.0, 0.0, 8.0, 12.0)
        sf.cyl("sb_post", "steel", sx, 0.0, 8.0, 250.0, 5.0)
    sf.box("sb_frame", "black", 0.0, 0.0, 250.0, 420.0, 320.0, 16.0)
    sf.box("sb_face", "glow_cool", 0.0, 10.0, 262.0, 408.0, 290.0, 4.0)
    sf.box("sb_visor", "black", 0.0, 14.0, 408.0, 414.0, 310.0, 20.0)
    sf.text("sb_title", title, 0.0, 13.0, 382.0, 18.0, (8, 26, 36), yaw=90.0)
    sf.text("sb_home", "6  4  6", 0.0, 13.0, 330.0, 30.0, (8, 26, 36), yaw=90.0)
    sf.text("sb_away", "4  6  3", 0.0, 13.0, 282.0, 24.0, (8, 26, 36), yaw=90.0)
    # the back is a face too: one-sided, the board read blank from the terrace side
    sf.box("sb_face_b", "glow_cool", 0.0, -10.0, 262.0, 408.0, 290.0, 4.0)
    sf.box("sb_visor_b", "black", 0.0, -14.0, 408.0, 414.0, 310.0, 20.0)
    sf.text("sb_title_b", title, 0.0, -13.0, 382.0, 18.0, (8, 26, 36), yaw=270.0)
    sf.text("sb_home_b", "6  4  6", 0.0, -13.0, 330.0, 30.0, (8, 26, 36), yaw=270.0)
    sf.text("sb_away_b", "4  6  3", 0.0, -13.0, 282.0, 24.0, (8, 26, 36), yaw=270.0)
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
    """The white clubhouse: glass-fronted pavilion, bar and back bar, stools, high tables."""
    cf = f.sub(lx, ly, 0.0, z0)
    W, D = 1700.0, 850.0
    hw, hd = W / 2.0, D / 2.0
    cf.box("ch_slab", "concrete", 0.0, 0.0, 0.0, 4.0, W, D + 40.0)
    cf.box("ch_floor", "stonedark", 0.0, 0.0, 4.0, 8.0, W - 40.0, D - 40.0)
    cf.box("ch_wall", "white", 0.0, -hd + 10.0, 8.0, 338.0, W - 40.0, 20.0)
    cf.box("ch_wall", "white", -hw + 10.0, 0.0, 8.0, 338.0, 20.0, D)
    cf.box("ch_wall", "white", hw - 10.0, 0.0, 8.0, 338.0, 20.0, D)
    for x0, x1 in ((-hw + 30.0, -75.0), (75.0, hw - 30.0)):
        # glass starts on the floor top (it was set 4 cm into the floor slab)
        cf.box("ch_glass", "glass", (x0 + x1) / 2.0, hd - 12.0, 8.0, 320.0, x1 - x0, 4.0)
        n = max(2, int((x1 - x0) / 150.0))
        for i in range(1, n):
            mx = x0 + (x1 - x0) * i / n
            cf.box("ch_mullion", "darkmetal", mx, hd - 7.0, 8.0, 320.0, 6.0, 6.0)
    cf.box("ch_beam", "darkmetal", 0.0, hd - 12.0, 320.0, 338.0, W - 40.0, 14.0)
    # the warm interior cove under the header, just inside the glass: the front reads lit
    cf.box("ch_glass_cove", "glow_warm", 0.0, hd - 20.0, 316.0, 320.0, W - 160.0, 2.0)
    for sx in (-70.0, 70.0):
        cf.box("ch_door_post", "darkmetal", sx, hd - 7.0, 8.0, 320.0, 10.0, 6.0)
        cf.cyl("ch_door_pull", "brass", sx * 0.17, hd - 13.5, 120.0, 200.0, 2.0)
    cf.box("ch_door_head", "darkmetal", 0.0, hd - 7.0, 300.0, 320.0, 130.0, 6.0)
    for dx in (-35.0, 35.0):
        cf.box("ch_door_glass", "glass", dx, hd - 12.0, 8.4, 295.0, 66.0, 2.0)
        cf.box("ch_door_rail", "darkmetal", dx, hd - 12.0, 8.4, 12.4, 70.0, 3.0)
        cf.box("ch_door_rail", "darkmetal", dx, hd - 12.0, 292.0, 296.0, 70.0, 3.0)
    cf.box("ch_threshold", "stone", 0.0, hd - 12.0, 4.0, 8.8, 200.0, 40.0)
    cf.box("ch_door_mat", "black", 0.0, hd - 65.0, 8.0, 9.2, 170.0, 60.0)
    cf.box("ch_roof", "concrete", 0.0, 0.0, 338.0, 366.0, W + 120.0, D + 120.0)
    cf.box("ch_fascia", "black", 0.0, hd + 55.0, 290.0, 338.0, W + 120.0, 14.0)
    for sx in (-1.0, 1.0):
        cf.box("ch_fascia_side", "black", sx * (hw + 55.0), 0.0, 290.0, 338.0, 14.0, D + 96.0)
    cf.box("ch_fascia_back", "black", 0.0, -hd - 55.0, 290.0, 338.0, W + 120.0, 14.0)
    cf.box("ch_ceiling", "glow_warm", 0.0, 0.0, 332.0, 334.0, W - 80.0, D - 80.0)
    cf.cyl("ch_rose", "darkmetal", 0.0, -60.0, 334.0, 338.0, 8.0)
    cf.box("ch_sign", "black", 0.0, hd + 65.0, 294.0, 330.0, 700.0, 6.0)
    cf.box("ch_sign_glow", "glow_warm", 0.0, hd + 63.5, 288.0, 294.0, 680.0, 3.0)
    cf.text("ch_name", name, 0.0, hd + 70.0, 312.0, 24.0, (255, 236, 205), yaw=90.0)
    # interior: bar along the south wall, back bar above it, stools, high tables
    cf.box("bar_body", "stone", 0.0, -hd + 200.0, 8.0, 105.0, 900.0, 110.0)
    cf.box("bar_top", "stonewhite", 0.0, -hd + 200.0, 105.0, 113.0, 960.0, 150.0)
    cf.box("bar_rail", "brass", 0.0, -hd + 277.0, 100.0, 104.0, 900.0, 4.0)
    for sx in (-300.0, 0.0, 300.0):
        cf.box("bar_rail_brace", "darkmetal", sx, -hd + 267.0, 99.0, 103.0, 6.0, 24.0)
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
    cf.cyl("ch_pendant", "brass", 0.0, -60.0, 290.0, 336.0, 2.0)
    cf.ell("ch_pendant_bulb", "bulb_warm", 0.0, -60.0, 286.0, 10.0, 10.0, 8.0)
    cf.light("ch_light", 0.0, -150.0, 320.0, 40.0, 800.0)
    cf.light("ch_light", 0.0, 250.0, 320.0, 35.0, 700.0)
    bump("clubhouses")


def terrace_bar(f, lx, ly, z0, rng, bar_name):
    """The terrace bar: an outdoor bar counter under a pergola, cafe tables with
    parasols, lounge sofas, a fire bowl, low planters and festoon lights."""
    tf = f.sub(lx, ly, 0.0, z0)
    # bar counter against the clubhouse side, back shelf with bottles under the pergola
    tf.box("tbar_body", "stone", 0.0, -330.0, 0.0, 105.0, 640.0, 110.0)
    tf.box("tbar_top", "stonewhite", 0.0, -330.0, 105.0, 113.0, 700.0, 150.0)
    tf.box("tbar_rail", "brass", 0.0, -253.0, 100.0, 104.0, 640.0, 4.0)
    for sx in (-220.0, 0.0, 220.0):
        tf.box("tbar_rail_brace", "darkmetal", sx, -264.0, 99.0, 103.0, 6.0, 24.0)
    tf.box("tbar_kick", "darkmetal", 0.0, -272.0, 0.0, 12.0, 640.0, 6.0)
    tf.box("tbar_back", "stonedark", 0.0, -420.0, 0.0, 240.0, 560.0, 25.0)
    for zi in (110.0, 160.0, 210.0):
        tf.box("tbar_shelf", "darkmetal", 0.0, -395.0, zi, zi + 5.0, 520.0, 24.0)
        for i in range(7):
            bx = -240.0 + i * 80.0
            mk = "bottle" if (i + int(zi)) % 3 else "glass"
            tf.cyl("tbar_bottle", mk, bx, -395.0, zi + 5.0, zi + 34.0, 4.6)
    tf.box("tbar_glow", "bulb_warm", 0.0, -379.0, 206.0, 211.0, 520.0, 3.0)
    for i in range(4):
        sx = -270.0 + i * 180.0
        tf.cyl("tbar_stool_seat", "fabric_navy", sx, -210.0, 60.0, 68.0, 20.0)
        tf.cyl("tbar_stool_post", "steel", sx, -210.0, 0.0, 60.0, 3.5)
        tf.cyl("tbar_stool_foot", "steel", sx, -210.0, 0.0, 4.0, 14.0)
    tf.text("tbar_name", bar_name, 0.0, -406.0, 258.0, 20.0, (255, 236, 205), yaw=90.0)
    # pergola over the bar: six posts, beams and slats
    for px in (-360.0, 0.0, 360.0):
        for py in (-450.0, -150.0):
            tf.cyl("perg_post", "darkmetal", px, py, 0.0, 260.0, 5.0)
            tf.box("perg_foot", "darkmetal", px, py, 0.0, 6.0, 22.0, 22.0)
    for py in (-450.0, -150.0):
        tf.box("perg_beam", "darkmetal", 0.0, py, 260.0, 272.0, 800.0, 10.0)
    for i in range(9):
        tf.box("perg_slat", "darkmetal", -360.0 + i * 90.0, -300.0, 272.0, 280.0, 8.0, 320.0)
    # lounge zone north of the bar
    for tx, para in ((-560.0, True), (560.0, True)):
        cafe_table(tf, tx, 180.0, 0.0, "fabric_cream", para=para)
    lounge_sofa(tf, -470.0, -40.0, 0.0, 0.0)
    lounge_sofa(tf, 470.0, -40.0, 0.0, 180.0)
    tf.box("ter_table", "stonedark", 0.0, -40.0, 0.0, 30.0, 220.0, 90.0)
    fire_bowl(tf, 0.0, 260.0, 0.0)
    low_planter(tf, rng, -700.0, 300.0, 0.0)
    low_planter(tf, rng, 700.0, 300.0, 0.0)
    # two spans meeting at the middle pergola post: one span put a bulb inside the post
    wx0, wy0 = tf.world(-360.0, -450.0)
    wxm, wym = tf.world(0.0, -450.0)
    wx1, wy1 = tf.world(360.0, -450.0)
    festoon(f.b, wx0, wy0, z0 + 256.0, wxm, wym, z0 + 256.0)
    festoon(f.b, wxm, wym, z0 + 256.0, wx1, wy1, z0 + 256.0)
    tf.light("ter_light", 0.0, -300.0, 250.0, 40.0, 900.0)
    bump("terrace bars")


# ------------------------------------------------------------------ one whole club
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


def build_club(b, cx, cy, gz, foot, name, bar, variant, rng, rot):
    """The whole tennis club on one frame (site centre cx, cy; ground top gz)."""
    f = Frame(b, cx, cy, gz, 90.0 if rot else 0.0)
    accent = ACCENTS[variant % len(ACCENTS)]
    hw, hd = SITE_HW, SITE_HD
    bank_hw = MOD_CX[1] + MOD_W / 2.0 + FENCE_OFF
    bank_hd = MOD_D / 2.0 + FENCE_OFF
    # ground pad and hardscape (local z: grass top 0, plaza/path/pad top PLAZA_H)
    f.box("site_soil", "soil", 0.0, 0.0, foot - gz, -6.0, 2 * hw, 2 * hd)
    f.box("site_grass", "grass", 0.0, 0.0, -6.0, 0.0, 2 * hw, 2 * hd)
    f.box("plaza", "pave", BANK_CX, BANK_CY, 0.0, PLAZA_H, 2 * bank_hw + 400.0, 2 * bank_hd + 400.0)
    f.box("entry_path", "pave", PATH_X, -2750.0, 0.0, PLAZA_H, 240.0, 2400.0)
    for sx in (-126.0, 126.0):
        f.box("path_kerb", "stone", PATH_X + sx, -2750.0, 0.0, PLAZA_H + 2.0, 12.0, 2400.0)
    f.box("club_pave", "pave", CH_X - 25.0, -2475.0, 0.0, PLAZA_H, 1850.0, 1850.0)
    # a darker paving border round the plaza so it reads as a designed deck, not a slab
    px0, px1 = BANK_CX - bank_hw - 200.0, BANK_CX + bank_hw + 200.0
    py0, py1 = BANK_CY - bank_hd - 200.0, BANK_CY + bank_hd + 200.0
    # the side bands stop at the end bands: full-length bands made a coplanar top
    # square at each of the four corners
    for (bx, by, sx, sy) in ((BANK_CX, py0, px1 - px0, 20.0), (BANK_CX, py1, px1 - px0, 20.0),
                             (px0, BANK_CY, 20.0, py1 - py0 - 20.0),
                             (px1, BANK_CY, 20.0, py1 - py0 - 20.0)):
        f.box("plaza_band", "stonedark", bx, by, PLAZA_H, PLAZA_H + 0.6, sx, sy)
    # the clubhouse and its terrace bar
    # the clubhouse sign carries the club name (it was handed the bar name, so the
    # gate, the scoreboards and the clubhouse disagreed)
    clubhouse(f, CH_X, CH_Y, PLAZA_H, name)
    log("terrace moved 250 north (y -2000 -> -1750): the terrace bar's back bar covered "
        "the clubhouse door")
    terrace_bar(f, TER_X, TER_Y, PLAZA_H, rng, bar)
    # entrance gate on the path (stone plinths under the posts, which stand off the path)
    gate(f, PATH_X, -3600.0, PLAZA_H, name)
    for sgn in (-1.0, 1.0):
        f.box("gate_plinth", "stone", PATH_X + sgn * 190.0, -3600.0, 0.0, PLAZA_H + 4.0, 56.0, 56.0)
    # the two courts: hard west, clay east
    tennis_court(f, MOD_CX[0], BANK_CY, PLAZA_H, True)
    tennis_court(f, MOD_CX[1], BANK_CY, PLAZA_H, False)
    fence_ring(f, bank_hw, bank_hd, PLAZA_H, GATE_X, GATE_W)
    # hanging number plates on the south fence so players find their court
    for pcx, num in ((MOD_CX[0], "COURT 1"), (MOD_CX[1], "COURT 2")):
        f.box("court_plate", "black", pcx, BANK_CY - bank_hd, PLAZA_H + 280.0, PLAZA_H + 340.0,
              120.0, 2.0)
        f.text("court_num", num, pcx, BANK_CY - bank_hd - 2.0, PLAZA_H + 310.0, 16.0,
               (255, 255, 255), yaw=270.0)
        f.text("court_num_b", num, pcx, BANK_CY - bank_hd + 2.0, PLAZA_H + 310.0, 16.0,
               (255, 255, 255), yaw=90.0)
    # umpire chairs beside each net post, facing the court
    umpire_chair(f, MOD_CX[0] - 780.0, BANK_CY, PLAZA_H, yaw=0.0)
    umpire_chair(f, MOD_CX[1] + 780.0, BANK_CY, PLAZA_H, yaw=180.0)
    # shaded grandstand east of the fence on the lawn, facing the clay court
    bleacher(f, 2950.0, BANK_CY, 0.0, 1600.0, 3, facing_yaw=180.0, canopy=True)
    # floodlight masts at the four corners of the bank
    for (px, py) in ((-2250.0, -1200.0), (2250.0, -1200.0), (-2250.0, 2800.0), (2250.0, 2800.0)):
        light_pole(f, px, py, PLAZA_H, banner=accent)
    scoreboard(f, MOD_CX[0], -1200.0, PLAZA_H, name)
    scoreboard(f, MOD_CX[1], -1200.0, PLAZA_H, name)
    # seating along the courts: benches in the middle corridor and at the north end
    bench(f, 0.0, BANK_CY - 300.0, PLAZA_H, yaw=90.0)
    bench(f, 0.0, BANK_CY + 300.0, PLAZA_H, yaw=-90.0)
    bench(f, 0.0, 2830.0, PLAZA_H, yaw=90.0)
    racket(f, 0.0, BANK_CY - 300.0, PLAZA_H + 43.0, "fabric_teal", yaw=0.0)
    racket(f, 0.0, BANK_CY + 300.0, PLAZA_H + 43.0, "fabric_navy", yaw=180.0)
    # service bits round the courts (plaza pieces stand on PLAZA_H, grass pieces on 0)
    water_station(f, 420.0, -1200.0, PLAZA_H)
    ball_cart(f, -420.0, -1200.0, PLAZA_H)
    trash_bin(f, 700.0, -1200.0, PLAZA_H)
    trash_bin(f, -2500.0, -1100.0, PLAZA_H)
    for py in (-3800.0, -3150.0, -2500.0, -1850.0):
        for px in (PATH_X - 240.0, PATH_X + 240.0):
            bollard(f, px, py, 0.0)
    flag_pole(f, PATH_X - 420.0, -3500.0, 0.0, accent)
    flag_pole(f, PATH_X + 420.0, -3500.0, 0.0, "fabric_cream")
    lantern(f, PATH_X - 200.0, -1500.0, PLAZA_H)
    lantern(f, PATH_X + 200.0, -1500.0, PLAZA_H)
    for (px, py) in ((2500.0, 1700.0), (-2500.0, 1700.0), (2500.0, -700.0), (-2500.0, -700.0)):
        planter_box(f, rng, px, py, PLAZA_H, yaw=0.0)
    # planting: beds on the grass margins, not on the plaza
    plant_bed(f, rng, 0.0, 3600.0, 6200.0, 200.0, 0.0, palms=5, shrubs=10, flowers=8)
    # 100 out from the old +-2900: the palm rings in those beds clipped the plaza edge
    log("side planting beds moved 100 out (x +-2900 -> +-3000): their palms clipped the plaza edge")
    plant_bed(f, rng, -3000.0, -2900.0, 700.0, 900.0, 0.0, palms=3, shrubs=8, flowers=6)
    plant_bed(f, rng, 3000.0, -1400.0, 700.0, 900.0, 0.0, palms=3, shrubs=8, flowers=6)
    plant_bed(f, rng, -3000.0, -500.0, 700.0, 1200.0, 0.0, palms=2, shrubs=6, flowers=6, lanterns=2)
    plant_bed(f, rng, -1500.0, -3850.0, 1600.0, 100.0, 0.0, palms=0, shrubs=0, flowers=10, lanterns=3)
    for (px, py) in ((-3200.0, 3300.0), (3200.0, 3300.0), (3200.0, -3600.0)):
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


def try_site(b, clear, block, district, cx, cy, ex, ey, rot, name, bar, variant):
    """Check one candidate site and build the club there if it fits. Returns (cx, cy) or None."""
    for qx, qy in ((cx - ex, cy - ey), (cx + ex, cy - ey), (cx - ex, cy + ey),
                   (cx + ex, cy + ey), (cx, cy), (cx - ex, cy), (cx + ex, cy),
                   (cx, cy - ey), (cx, cy + ey)):
        if keepout(qx, qy):
            log(f"skip {block} ({district}) at ({cx:.0f}, {cy:.0f}): inside the River Walk keep-out")
            return None
    zs, why = sample_ground(clear, cx, cy, ex, ey)
    if zs is None:
        log(f"skip {block} ({district}) at ({cx:.0f}, {cy:.0f}): {why}")
        return None
    gz = max(zs)
    foot = min(zs) - 100.0
    if not clear.is_clear(cx - ex, cx + ex, cy - ey, cy + ey, foot, gz + 1200.0,
                           what=f"tennis {block} ({district})"):
        return None
    rng = random.Random(OP.seed(f"ptcx-{block}-{int(cx)}-{int(cy)}-{int(rot)}"))
    local = Batch()
    snap = dict(COUNT)
    seq = dict(SEQ)
    try:
        build_club(local, cx, cy, gz, foot, name, bar, variant, rng, rot)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        SEQ.clear()
        SEQ.update(seq)
        log(f"club FAILED on {block} ({district}), nothing from it kept: {e}\n"
            f"{traceback.format_exc()[-1200:]}")
        return None
    if not clear.claim(cx - ex, cx + ex, cy - ey, cy + ey, foot, gz + 1200.0):
        COUNT.clear()
        COUNT.update(snap)
        SEQ.clear()
        SEQ.update(seq)
        log(f"skip {block} ({district}) at ({cx:.0f}, {cy:.0f}): claim could not clear the spot")
        return None
    b.merge(local)
    log(f"built {name} on {block} ({district}) at ({cx:.0f}, {cy:.0f}, ground {gz:.0f})"
        f"{' rotated' if rot else ''}")
    return (cx, cy)


def try_block(b, clear, block, district, name, bar, variant):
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
        for dx, dy in ((600.0, 0.0), (-600.0, 0.0), (0.0, 400.0), (0.0, -400.0)):
            offs.append((max(-ox_max, min(ox_max, dx)), max(-oy_max, min(oy_max, dy))))
        for ox, oy in offs:
            at = try_site(b, clear, block, district, bx + ox, by + oy, ex, ey, rot, name, bar, variant)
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
    built = []                  # (district, block, cx, cy)

    # Site 1: the Estates, as the job asks. Every estates block is tried.
    try:
        estates_blocks = OP.district_blocks(ESTATES_DISTRICT)
    except Exception as e:  # noqa: BLE001
        estates_blocks = []
        log(f"skip district {ESTATES_DISTRICT}: {e}")
    for block in sorted(estates_blocks, key=OP.seed)[:MAX_BLOCKS]:
        at = try_block(batch, clear, block, ESTATES_DISTRICT,
                       SITE_NAMES[0], BAR_NAMES[0], 0)
        if at is not None:
            built.append((ESTATES_DISTRICT, block, at[0], at[1]))
            break
    if not built:
        log("ERROR: no estates block had room for the tennis club (job 586 asks for clubs "
            "in the estates and ring 3; every estates block was tried; see the skip lines above)")
        SKIPPED.append(f"{ESTATES_DISTRICT} (nothing fitted)")

    # Site 2: one more club in another ring 3 district, first fit wins.
    if len(built) < MAX_SITES:
        for district in RING3_REST:
            if len(built) >= MAX_SITES:
                break
            try:
                blocks = OP.district_blocks(district)
            except Exception as e:  # noqa: BLE001
                log(f"skip district {district}: {e}")
                SKIPPED.append(f"{district} (no blocks)")
                continue
            placed = False
            for block in sorted(blocks, key=OP.seed)[:MAX_BLOCKS]:
                at = try_block(batch, clear, block, district,
                               SITE_NAMES[len(built) % len(SITE_NAMES)],
                               BAR_NAMES[len(built) % len(BAR_NAMES)], len(built))
                if at is not None:
                    built.append((district, block, at[0], at[1]))
                    placed = True
                    break
            if placed:
                log(f"{district} (ring 3): club placed ({len(built)}/{MAX_SITES})")
            else:
                SKIPPED.append(f"{district} (nothing fitted)")
                log(f"{district}: no block had room for the tennis club")

    batch.flush()
    log(f"clubs built: {len(built)}/{MAX_SITES} " +
        (", ".join(f"{SITE_NAMES[i % len(SITE_NAMES)]} ({d} {blk})"
                   for i, (d, blk, _, _) in enumerate(built)) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    if not built:
        log("ERROR: no tennis club could be built; job 586 asks for clubs in the estates "
            "and ring 3 (every district was tried; see the skip lines above)")
    elif len(built) < MAX_SITES:
        log(f"NOTE: only {len(built)} club placed; the other ring 3 districts had no fitting "
            "block (every district there was tried; see the skip lines above)")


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
