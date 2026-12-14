"""par_esports_lounges: Esports lounges (job 965 of the office swarm).

SWARM.md job row 965, word for word:
"| 965 | `par_esports_lounges` | Esports lounges: neon gaming halls with screen walls,
gamer chairs, a bar and a stage | `pelx_` | `City/Paradise/EsportsLounges` |  | open |"

Governing text (SWARM.md, "Passes on 825-917 and paradise layer 11 (918-958, Dec 14)"
and the paradise add-only sections it builds on): add-only hangouts for every family:
own prefix and folder, `city_clear.Clearance` before every piece, stand on
`clear.ground(x, y)`, skip and log where that finds nothing, invented names, no
people, no real brands, no browns on furniture, never Ryan's tower, clear of every
earlier job's pieces and every boat lane. Every merge gate and RULES.md rule holds.
No final pass.

What it builds (label prefix pelx_, folder City/Paradise/EsportsLounges; existing
materials and meshes only, no new assets, nothing hidden, nothing removed except
its own prefix):
- Up to two open-front esports lounge pavilions on the first empty outskirts blocks
  that fit a clear 64 x 46 m site (block interior only, never asphalt, flat traced
  ground, clear of every existing building with `city_clear.Clearance`, clear of the
  River Walk keep-out, never in bay water). Districts tried in this order: sports
  (ring 2), south (the Strip, ring 1), techpark (ring 2). A lounge that cannot be
  built whole is skipped, never half.
- Each lounge: a paved pad with a south entrance walk, stone pylons and a lit
  invented-name sign ("VOIDPOINT ARENA", "PULSEPOINT LOUNGE"); a walk-in hall with
  a full glass front (open centre doorway), glass side walls on steel pillars, a
  back wall, a flat dark roof with parapet, neon fascia strip and set-back roof
  plant, and a lit name panel over the glass.
- Inside, facing the front glass so the hall reads from outside: a raised stage at
  the back with centre steps, a big segmented screen wall (black bezels, glowing
  cyan/pink/violet panels) and two angled side screens; two rows of five PC gaming
  stations (desk, glowing monitor, keyboard, mouse, lit PC tower) with detailed
  gamer chairs (tall winged back, headrest, armrests, gas lift, five-spoke base on
  casters) facing the stage screen; a bar along the west wall (stone-top counter,
  finned front, back-lit bottle shelves, stools, pendants, lit sign); a lounge
  corner to the east (sofas facing into the hall, coffee tables); two tiered viewer
  bench rows flanking the centre aisle; ceiling LED strips and acoustic baffles.
- Dressing: neon light poles at the pad corners, planters with shrubs flanking the
  hall, palm planters by the entrance, bollard lights along the walk. Repeated
  parts are instanced (one ISM actor per part+material); point lights cast no
  shadows and are capped, the rest of the night glow is emissive. No people, no
  real brands, no browns.

Run in the live editor (PC session only, after the districts it sits between):
    py "Scripts/par_esports_lounges.py"
Log: par_esports_lounges.txt next to this script. Safe to re-run: every reused
asset path is loaded first (a missing asset stops the run before anything is
destroyed), then every pelx_ actor is destroyed and the same lounges are rebuilt
on the same blocks.
Model: Muse Ember 1.1 Free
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

P = "pelx_"
FOLDER = "City/Paradise/EsportsLounges"

PD = "/Game/Bay/ParkDetail/"
PLZ = "/Game/City/Plazas/"
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
HN = "/Game/City/Hangout/Neon/"
RB = "/Game/City/RealBuildings/"
# Existing materials only. Every path verified under unreal/Content/ on this branch.
MATS = {
    "grass": PD + "MI_ParkX_Grass",
    "pave": PD + "MI_ParkX_Pave",
    "field": LX + "M_Lifex_PaverField",
    "kerb": PD + "MI_ParkX_Kerb",
    "soil": LX + "M_Lifex_Soil",
    "stone": PLZ + "M_PLZ_Stone",
    "white": PLZ + "M_PLZ_White",
    "concrete": PLZ + "M_PLZ_Concrete",
    "black": LX + "M_Lifex_Black",
    "darkmetal": PLZ + "M_PLZ_DarkMetal",
    "steel": LX + "M_Lifex_BrushedSteel",
    "glass": SF + "M_SF_Glass",
    "screen_blue": "/Game/Bay/MI_Bay_GlassBlue",
    "neon_pink": SF + "M_SF_NeonPink",
    "neon_cyan": SF + "M_SF_NeonCyan",
    "neon_violet": HN + "M_Hnex_NeonViolet",
    "glow_white": SG + "M_SGN_GlowWhite",
    "litwarm": RB + "M_RB_LitWarm",
    "bottle": SF + "M_SF_Bottle",
    "bulb_warm": LX + "M_Lifex_BulbWarm",
    "fabric_cream": LX + "M_Lifex_UmbCream",
    "fabric_navy": LX + "M_Lifex_UmbNavy",
    "fabric_black": "/Game/City/Furniture/M_Furn_Black",
    "planter": LX + "M_Lifex_PlanterStone",
}
MESHES = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",
}
TEXT_MATS = ["/Game/City/Storefronts/M_SF_TextNeon", "/Game/City/Storefronts/M_SF_Text"]

LOUNGE_NAMES = ["VOIDPOINT ARENA", "PULSEPOINT LOUNGE"]
NEON_PAIRS = [("neon_cyan", "neon_pink"), ("neon_violet", "neon_cyan")]
DISTRICT_ORDER = ["sports", "south", "techpark"]
SITE_W, SITE_D = 6400.0, 4600.0     # one lounge site, 64 x 46 m
FLAT_TOL = 250.0                     # max traced ground spread under a site (cm)
WATER_TOL = 5.0
MAX_LOUNGES = 2
MAX_LIGHTS = 16
CHECK_H = 900.0                      # clearance height over the site ground

# Hall geometry (local to the pad frame: +lx east, +ly north, front faces south).
HALL_X = 2300.0                      # hall half width (46 m wide)
HALL_FRONT_Y = -1300.0               # glass front line
HALL_BACK_Y = 1600.0                 # back wall line
HALL_TOP = 520.0                     # wall top over the pad top
FLOOR_TOP = 18.0                     # hall floor top over the pad top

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
    """Existing materials and meshes only. A missing one stops the run before
    anything is destroyed (RULES.md checklist item 8)."""
    for key, path in MATS.items():
        if not eal.does_asset_exist(path):
            raise RuntimeError(f"material {key} missing: {path}")
        mat = unreal.load_asset(path)
        if mat is None:
            raise RuntimeError(f"material {key} did not load: {path}")
        M[key] = mat
    for key, path in MESHES.items():
        if not eal.does_asset_exist(path) or unreal.load_asset(path) is None:
            raise RuntimeError(f"required mesh missing: {key} {path}")
    if not any(eal.does_asset_exist(p) for p in TEXT_MATS):
        raise RuntimeError(f"no text material found (tried {', '.join(TEXT_MATS)})")
    log(f"materials: {len(M)} existing materials and {len(MESHES)} meshes loaded, none created")


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an ISM component)."""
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


NO_SHADOW = ("glow", "bulb", "glass", "wire", "screen", "neon", "litwarm", "bottle")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    box/cyl/ell take centre positions and full sizes (engine-centred 100 cm shapes)."""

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

    def mesh(self, label, key, x, y, z, yaw, scale, mk=None):
        path = MESHES.get(key)
        if path is None:
            log(f"mesh {key} did not load: {label} skipped")
            return
        if scale < 0.01:
            return
        self._put(label, path, mk, xform(x, y, z, yaw, 0.0, 0.0, scale, scale, scale))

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


_text_mat = [None, False]


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces
    (0 faces +x, 90 faces +y, 270 faces -y)."""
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
        for path in TEXT_MATS:
            if eal.does_asset_exist(path):
                _text_mat[0] = unreal.load_asset(path)
                break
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
    """A small shadowless point light, capped for the whole run."""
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

    def mesh(self, label, key, lx, ly, z, yaw, scale, mk=None):
        x, y = self.world(lx, ly)
        self.b.mesh(label, key, x, y, self.oz + z, self.yaw + yaw, scale, mk=mk)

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
    """A slim black path bollard with a glowing warm head under a cap."""
    f.box("boll_base", "black", lx, ly, z0 - 1.0, z0 + 2.0, 18.0, 18.0)
    f.cyl("boll_pole", "black", lx, ly, z0, z0 + 62.0, 5.5)
    f.cyl("boll_glass", "bulb_warm", lx, ly, z0 + 62.0, z0 + 80.0, 5.0)
    f.cyl("boll_cap", "black", lx, ly, z0 + 80.0, z0 + 87.0, 7.0)
    bump("bollard lights")


def gamer_chair(f, lx, ly, z0, yaw, mk_accent):
    """A gaming chair in its own frame (forward +x): tall winged back with headrest
    cushion, seat cushion, armrests, gas lift and a five-spoke caster base.
    The sitter faces +x in the chair frame."""
    cf = f.sub(lx, ly, yaw, z0)
    # caster base: five spokes at floor level, each ending in a caster wheel
    for k in range(5):
        a = math.radians(k * 72.0 + 18.0)
        sx, sy = 17.0 * math.cos(a), 17.0 * math.sin(a)
        cf.boxc("chair_spoke", "darkmetal", sx, sy, 9.0, 34.0, 5.0, 4.0, yaw=math.degrees(a))
        cf.ell("chair_caster", "black", 32.0 * math.cos(a), 32.0 * math.sin(a), 5.0, 5.0, 3.0, 5.0)
    cf.cyl("chair_lift", "steel", -4.0, 0.0, 11.0, 44.0, 4.0)
    cf.box("chair_mech", "darkmetal", -4.0, 0.0, 42.0, 50.0, 30.0, 26.0)
    # seat cushion and its accent piping strip on the front edge
    cf.box("chair_seat", "fabric_black", 4.0, 0.0, 50.0, 62.0, 56.0, 54.0)
    cf.boxc("chair_seat_trim", mk_accent, 29.0, 0.0, 58.0, 3.0, 50.0, 4.0)
    # tall back: main shell leaning back slightly, lumbar cushion, side wings, headrest
    cf.boxc("chair_back", "fabric_black", -26.0, 0.0, 112.0, 13.0, 56.0, 104.0, pitch=-8.0)
    cf.boxc("chair_lumbar", mk_accent, -18.0, 0.0, 86.0, 6.0, 34.0, 30.0, pitch=-8.0)
    for s in (-1.0, 1.0):
        cf.boxc("chair_wing", "fabric_black", -8.0, s * 26.0, 126.0, 26.0, 9.0, 62.0, pitch=-8.0)
        cf.boxc("chair_wing_trim", mk_accent, -8.0, s * 31.0, 126.0, 24.0, 2.0, 58.0, pitch=-8.0)
    cf.boxc("chair_headrest", "fabric_black", -30.0, 0.0, 168.0, 12.0, 34.0, 22.0, pitch=-8.0)
    cf.boxc("chair_head_trim", mk_accent, -23.5, 0.0, 168.0, 2.0, 30.0, 18.0, pitch=-8.0)
    # armrests on posts, pads at sitting height
    for s in (-1.0, 1.0):
        cf.box("chair_arm_post", "darkmetal", 2.0, s * 31.0, 50.0, 66.0, 5.0, 5.0)
        cf.box("chair_arm_pad", "fabric_black", 6.0, s * 31.0, 66.0, 73.0, 34.0, 9.0)
    bump("gamer chairs")


def pc_station(f, lx, ly, z0, mk_a, mk_b):
    """One gaming station on a desk row: the chair south of the desk faces north
    (+y in the hall frame) toward the stage screen; the monitor glow faces the chair."""
    # desk: stone top, dark modesty panel, steel legs
    f.box("desk_top", "stone", lx, ly, z0 + 68.0, z0 + 75.0, 240.0, 80.0)
    f.box("desk_modesty", "darkmetal", lx, ly + 34.0, z0 + 14.0, z0 + 68.0, 220.0, 4.0)
    for sx in (-110.0, 110.0):
        f.box("desk_leg", "steel", lx + sx, ly, z0, z0 + 68.0, 6.0, 60.0)
    # monitor: black bezel on a stand, glowing screen proud of its south face,
    # tilted back a touch; keyboard and a glowing mouse pad in front of it
    f.box("mon_foot", "black", lx, ly + 18.0, z0 + 75.0, z0 + 79.0, 34.0, 20.0)
    f.boxc("mon_neck", "black", lx, ly + 22.0, z0 + 95.0, 8.0, 6.0, 34.0, pitch=-6.0)
    f.boxc("mon_bezel", "black", lx, ly + 24.0, z0 + 122.0, 118.0, 5.0, 72.0, pitch=-6.0)
    f.boxc("mon_screen", mk_b, lx, ly + 20.5, z0 + 122.0, 108.0, 2.0, 62.0, pitch=-6.0)
    f.boxc("mon_screen_bar", mk_a, lx, ly + 18.8, z0 + 103.0, 100.0, 1.4, 7.0, pitch=-6.0)
    f.box("keyboard", "black", lx, ly - 14.0, z0 + 75.0, z0 + 79.0, 62.0, 20.0)
    f.boxc("keyboard_glow", mk_a, lx, ly - 14.0, z0 + 79.6, 56.0, 14.0, 1.2)
    f.box("mousepad", "fabric_navy", lx + 62.0, ly - 14.0, z0 + 75.0, z0 + 76.4, 26.0, 22.0)
    f.ell("mouse", "black", lx + 62.0, ly - 14.0, z0 + 79.5, 5.0, 7.0, 3.2)
    # PC tower under the desk's east end, neon strip on its south face
    f.box("pc_tower", "black", lx + 92.0, ly + 12.0, z0 + 4.0, z0 + 52.0, 26.0, 52.0)
    f.boxc("pc_tower_glow", mk_a, lx + 92.0, ly - 14.6, z0 + 30.0, 18.0, 1.6, 34.0)
    # headset stand with a headset band at the desk's west end
    f.cyl("headset_post", "steel", lx - 98.0, ly + 10.0, z0 + 75.0, z0 + 98.0, 2.0)
    f.boxc("headset_band", "black", lx - 98.0, ly + 10.0, z0 + 100.0, 4.0, 22.0, 5.0)
    # the gamer chair, facing the desk and the stage screen (+y)
    gamer_chair(f, lx, ly - 88.0, z0, 90.0, mk_a)
    bump("pc stations")


def bar_stool(f, lx, ly, z0):
    f.cyl("stool_seat", "fabric_navy", lx, ly, z0 + 76.0, z0 + 88.0, 23.0)
    f.cyl("stool_post", "steel", lx, ly, z0 + 18.0, z0 + 76.0, 3.5)
    f.cyl("stool_footring", "steel", lx, ly, z0 + 26.0, z0 + 29.0, 17.0)
    f.cyl("stool_base", "darkmetal", lx, ly, z0, z0 + 4.0, 19.0)
    bump("bar stools")


def sofa(f, lx, ly, z0, yaw, mk_a):
    """A low lounge sofa facing +x in its own frame: base, back, arms, two cushions,
    two throw pillows and a neon piping strip along the back top."""
    sf = f.sub(lx, ly, yaw, z0)
    for sx in (-12.0, 30.0):
        for sy in (-78.0, 78.0):
            sf.box("sofa_foot", "darkmetal", sx, sy, -1.0, 12.0, 8.0, 8.0)
    sf.box("sofa_base", "fabric_black", 10.0, 0.0, 12.0, 38.0, 84.0, 200.0)
    sf.box("sofa_back", "fabric_black", -26.0, 0.0, 38.0, 104.0, 13.0, 176.0)
    sf.boxc("sofa_piping", mk_a, -26.0, 0.0, 104.0, 14.0, 176.0, 3.0)
    for sy in (-93.0, 93.0):
        sf.box("sofa_arm", "fabric_black", 8.0, sy, 38.0, 72.0, 80.0, 14.0)
    for sy in (-49.0, 49.0):
        sf.box("sofa_cushion", "fabric_navy", 14.0, sy, 38.0, 56.0, 68.0, 88.0)
    sf.boxc("sofa_pillow", "fabric_cream", -12.0, -52.0, 74.0, 16.0, 40.0, 36.0, pitch=-14.0)
    sf.boxc("sofa_pillow_b", mk_a, -12.0, 52.0, 74.0, 16.0, 40.0, 36.0, pitch=-14.0)
    bump("sofas")


def coffee_table(f, lx, ly, z0):
    tf = f.sub(lx, ly, 0.0, z0)
    tf.box("ctab_top", "stone", 0.0, 0.0, 36.0, 42.0, 120.0, 60.0)
    for sx in (-48.0, 48.0):
        for sy in (-20.0, 20.0):
            tf.box("ctab_leg", "darkmetal", sx, sy, 0.0, 36.0, 6.0, 6.0)
    tf.cyl("ctab_glass", "glass", -24.0, 0.0, 42.0, 54.0, 6.0)
    tf.cyl("ctab_bottle", "bottle", 24.0, 0.0, 42.0, 66.0, 4.2)
    bump("coffee tables")


def planter_bed(f, rng, lx, ly, z0, sx, sy):
    """A low stone planter with soil and shrubs (no two surfaces coplanar)."""
    f.box("plant_wall", "planter", lx, ly, z0, z0 + 42.0, sx, sy)
    f.box("plant_soil", "soil", lx, ly, z0 + 42.0, z0 + 48.0, sx - 24.0, sy - 24.0)
    if sy > sx:      # long axis is y: step the shrubs along it
        ny = max(1, int(sy / 240.0))
        for i in range(ny):
            py = ly - sy / 2.0 + (i + 0.5) * (sy / ny)
            f.mesh("shrub", "shrub", lx, py, z0 + 48.0, rng.uniform(0.0, 360.0),
                   rng.uniform(0.7, 0.95))
    else:
        nx = max(1, int(sx / 240.0))
        for i in range(nx):
            px = lx - sx / 2.0 + (i + 0.5) * (sx / nx)
            f.mesh("shrub", "shrub", px, ly, z0 + 48.0, rng.uniform(0.0, 360.0),
                   rng.uniform(0.7, 0.95))
    bump("planter beds")


def neon_pole(f, lx, ly, z0, mk, rgb):
    """A 5.4 m neon light pole: concrete base, tapered dark pole, glowing head band."""
    f.box("neonpole_base", "concrete", lx, ly, z0 - 2.0, z0 + 26.0, 64.0, 64.0)
    f.cyl("neonpole_pole", "darkmetal", lx, ly, z0 + 26.0, z0 + 500.0, 9.0)
    f.box("neonpole_head", "black", lx, ly, z0 + 480.0, z0 + 528.0, 44.0, 44.0)
    f.box("neonpole_band", mk, lx, ly, z0 + 492.0, z0 + 504.0, 48.0, 48.0)
    f.box("neonpole_lens", "glow_white", lx, ly, z0 + 468.0, z0 + 480.0, 32.0, 32.0)
    f.light("neonpole_light", lx, ly, z0 + 460.0, 55.0, 2000.0, rgb)
    bump("neon poles")


# ------------------------------------------------------------------ the lounge
def build_hall_shell(f, mk_a, mk_b, name, rgb_a):
    """Floor, glass front, glass side walls, back wall, roof and the lit signs."""
    # hall floor slab on the pad, dark border inlay strips
    f.box("hall_floor", "field", 0.0, 150.0, 0.0, FLOOR_TOP, 2 * HALL_X, HALL_BACK_Y - HALL_FRONT_Y)
    f.box("floor_inlay_n", mk_a, 0.0, HALL_BACK_Y - 120.0, FLOOR_TOP, FLOOR_TOP + 2.5, 2 * HALL_X - 400.0, 10.0)
    f.box("floor_inlay_s", mk_a, 0.0, HALL_FRONT_Y + 120.0, FLOOR_TOP, FLOOR_TOP + 2.5, 2 * HALL_X - 400.0, 10.0)
    # back wall (north): white render with a dark wainscot band and a neon cove strip
    f.box("back_wall", "white", 0.0, HALL_BACK_Y + 60.0, FLOOR_TOP, HALL_TOP, 2 * HALL_X + 120.0, 120.0)
    f.box("back_wainscot", "darkmetal", 0.0, HALL_BACK_Y - 4.0, FLOOR_TOP, FLOOR_TOP + 90.0, 2 * HALL_X, 8.0)
    f.box("back_cove", mk_a, 0.0, HALL_BACK_Y - 4.0, HALL_TOP - 26.0, HALL_TOP - 18.0, 2 * HALL_X, 8.0)
    # side walls: steel pillars between glass panes, kicked at the base, banded at the top
    for s in (-1.0, 1.0):
        wx = s * (HALL_X + 10.0)
        f.box("side_kick", "darkmetal", wx, 150.0, FLOOR_TOP, FLOOR_TOP + 70.0,
              22.0, HALL_BACK_Y - HALL_FRONT_Y + 120.0)
        f.box("side_band", "white", wx, 150.0, HALL_TOP - 90.0, HALL_TOP,
              22.0, HALL_BACK_Y - HALL_FRONT_Y + 120.0)
        nseg = 6
        seg_d = (HALL_BACK_Y - HALL_FRONT_Y) / nseg
        for k in range(nseg + 1):
            py = HALL_FRONT_Y + k * seg_d
            f.box("side_pillar", "darkmetal", wx, py, FLOOR_TOP + 70.0, HALL_TOP - 90.0, 18.0, 16.0)
        for k in range(nseg):
            py = HALL_FRONT_Y + (k + 0.5) * seg_d
            f.box("side_glass", "glass", wx, py, FLOOR_TOP + 70.0, HALL_TOP - 90.0, 3.0, seg_d - 18.0)
        f.box("side_neon", mk_b, s * (HALL_X + 22.0), 150.0, FLOOR_TOP + 42.0, FLOOR_TOP + 50.0,
              3.0, HALL_BACK_Y - HALL_FRONT_Y - 200.0)
    # glass front (south): kick panels, panes on dark mullions, header band,
    # open centre doorway 720 wide with steel jambs and a header over the opening
    f.box("front_kick_l", "darkmetal", -(360.0 + (HALL_X - 360.0) / 2.0), HALL_FRONT_Y - 10.0,
          FLOOR_TOP, FLOOR_TOP + 70.0, HALL_X - 360.0, 24.0)
    f.box("front_kick_r", "darkmetal", (360.0 + (HALL_X - 360.0) / 2.0), HALL_FRONT_Y - 10.0,
          FLOOR_TOP, FLOOR_TOP + 70.0, HALL_X - 360.0, 24.0)
    f.box("front_header", "white", 0.0, HALL_FRONT_Y - 10.0, 330.0, HALL_TOP, 2 * HALL_X, 24.0)
    for s in (-1.0, 1.0):
        for k in range(5):
            px = s * (360.0 + k * ((HALL_X - 360.0) / 5.0))
            f.box("front_mullion", "darkmetal", px, HALL_FRONT_Y - 10.0,
                  FLOOR_TOP + 70.0, 330.0, 14.0, 20.0)
        midx = s * (360.0 + (HALL_X - 360.0) / 2.0)
        f.box("front_glass", "glass", midx, HALL_FRONT_Y - 10.0, FLOOR_TOP + 70.0, 330.0,
              HALL_X - 360.0 - 14.0, 3.0)
        f.box("door_jamb", "steel", s * 366.0, HALL_FRONT_Y - 10.0, FLOOR_TOP, 330.0, 12.0, 26.0)
    f.box("door_sill", "steel", 0.0, HALL_FRONT_Y - 10.0, FLOOR_TOP, FLOOR_TOP + 3.0, 720.0, 26.0)
    f.box("front_neon", mk_a, 0.0, HALL_FRONT_Y - 24.0, 318.0, 326.0, 2 * HALL_X - 200.0, 3.0)
    # corner columns and the flat roof: dark slab, parapet, neon fascia, roof plant
    for sx in (-1.0, 1.0):
        for sy in (HALL_FRONT_Y, HALL_BACK_Y):
            f.box("corner_col", "steel", sx * HALL_X, sy + 40.0, FLOOR_TOP, HALL_TOP + 40.0, 22.0, 22.0)
    f.box("roof_slab", "darkmetal", 0.0, 150.0, HALL_TOP, HALL_TOP + 34.0,
          2 * HALL_X + 300.0, HALL_BACK_Y - HALL_FRONT_Y + 300.0)
    f.box("roof_fascia_n", "black", 0.0, HALL_BACK_Y + 140.0, HALL_TOP - 30.0, HALL_TOP + 34.0,
          2 * HALL_X + 300.0, 12.0)
    f.box("roof_fascia_s", "black", 0.0, HALL_FRONT_Y - 140.0, HALL_TOP - 30.0, HALL_TOP + 34.0,
          2 * HALL_X + 300.0, 12.0)
    for s in (-1.0, 1.0):
        f.box("roof_fascia_side", "black", s * (HALL_X + 144.0), 150.0, HALL_TOP - 30.0, HALL_TOP + 34.0,
              12.0, HALL_BACK_Y - HALL_FRONT_Y + 300.0)
    f.box("roof_neon_s", mk_a, 0.0, HALL_FRONT_Y - 148.0, HALL_TOP - 22.0, HALL_TOP - 14.0,
          2 * HALL_X + 100.0, 3.0)
    f.box("roof_parapet_n", "darkmetal", 0.0, HALL_BACK_Y + 120.0, HALL_TOP + 34.0, HALL_TOP + 84.0,
          2 * HALL_X + 200.0, 16.0)
    f.box("aircon_a", "steel", -1200.0, 900.0, HALL_TOP + 34.0, HALL_TOP + 110.0, 320.0, 200.0)
    f.box("aircon_b", "steel", 1100.0, 950.0, HALL_TOP + 34.0, HALL_TOP + 96.0, 260.0, 180.0)
    f.cyl("roof_vent", "darkmetal", 300.0, 1200.0, HALL_TOP + 34.0, HALL_TOP + 130.0, 34.0)
    # lit name panel on the south fascia, text just in front of its south face
    f.box("fascia_panel", "black", 0.0, HALL_FRONT_Y - 148.0, HALL_TOP - 26.0, HALL_TOP + 30.0, 1500.0, 6.0)
    f.text("fascia_name", name, 0.0, HALL_FRONT_Y - 157.0, HALL_TOP + 2.0, 44.0, rgb_a, yaw=270.0)
    # ceiling: dark acoustic baffle blades hanging from the roof slab, LED strips
    # flush under the slab over the desk rows
    for k in range(7):
        by = HALL_FRONT_Y + 400.0 + k * 380.0
        f.box("ceiling_baffle", "black", 0.0, by, HALL_TOP - 70.0, HALL_TOP, 2 * HALL_X - 300.0, 26.0)
    for ry in (500.0, 50.0):
        for s in (-1.0, 1.0):
            f.box("ceiling_led", mk_a if ry > 200.0 else mk_b, s * 1050.0, ry,
                  HALL_TOP - 6.0, HALL_TOP, 1800.0, 10.0)
    bump("hall shells")


def build_stage(f, mk_a, mk_b, screen_mats):
    """Raised stage at the back wall with the big screen wall and angled side screens."""
    f.box("stage_deck", "darkmetal", 0.0, 1225.0, FLOOR_TOP, FLOOR_TOP + 92.0, 3600.0, 650.0)
    f.box("stage_top", "black", 0.0, 1225.0, FLOOR_TOP + 92.0, FLOOR_TOP + 100.0, 3640.0, 690.0)
    f.box("stage_neon", mk_a, 0.0, 899.0, FLOOR_TOP + 60.0, FLOOR_TOP + 68.0, 3600.0, 3.0)
    # centre steps up to the stage (two treads, on the centre axis)
    f.box("stage_step1", "concrete", 0.0, 820.0, FLOOR_TOP, FLOOR_TOP + 34.0, 520.0, 160.0)
    f.box("stage_step2", "concrete", 0.0, 880.0, FLOOR_TOP + 34.0, FLOOR_TOP + 66.0, 520.0, 120.0)
    # screen wall on the back wall face: one black bezel field, glowing panels proud
    # of its south face, in a 3 x 2 grid with a lit title bar under the middle row
    f.box("screen_field", "black", 0.0, HALL_BACK_Y - 16.0, 150.0, 452.0, 3000.0, 24.0)
    cols, rows = 3, 2
    cw, chh = 960.0, 132.0
    for c in range(cols):
        for r in range(rows):
            px = (c - (cols - 1) / 2.0) * (cw + 24.0)
            pz = 226.0 + r * (chh + 20.0)
            mk = screen_mats[(c + r * 2) % len(screen_mats)]
            f.box("screen_panel", mk, px, HALL_BACK_Y - 30.0, pz, pz + chh, cw, 4.0)
    f.box("screen_titlebar", mk_a, 0.0, HALL_BACK_Y - 30.0, 176.0, 190.0, 1800.0, 4.0)
    f.text("stage_name", "MAIN STAGE", 0.0, HALL_BACK_Y - 38.0, 183.0, 15.0, (255, 255, 255), yaw=270.0)
    # two angled side screens at the stage ends, turned 35 degrees toward the hall;
    # the glow panel sits on the hall-facing face of its frame (offset along the
    # frame's local x axis, toward the hall centre), ends clear of the back wall
    for s in (-1.0, 1.0):
        sx, sy = s * 1980.0, 1200.0
        syaw = s * -35.0
        r = math.radians(syaw)
        ox, oy = -s * 17.0 * math.cos(r), -s * 17.0 * math.sin(r)
        f.boxc("side_screen_frame", "black", sx, sy, 300.0, 30.0, 700.0, 300.0, yaw=syaw)
        f.boxc("side_screen", mk_b if s < 0 else mk_a, sx + ox, sy + oy, 300.0, 4.0, 620.0, 230.0,
               yaw=syaw)
        f.box("side_screen_leg", "darkmetal", sx, sy, FLOOR_TOP + 100.0, 210.0, 18.0, 18.0)
    bump("stages")


def build_seating(f, mk_a, mk_b):
    """Two rows of five PC stations facing the stage, tiered viewer benches flanking
    the centre aisle, and the east lounge corner."""
    for ry in (500.0, 50.0):
        for i in range(5):
            pc_station(f, -1280.0 + i * 640.0, ry, FLOOR_TOP, mk_a,
                       mk_b if i % 2 == 0 else "glow_white")
    bump("desk rows", 2)
    # tiered viewer benches: two low platforms west and east of the aisle, slat seats
    # facing the stage (+y), backs on their south edges
    for s in (-1.0, 1.0):
        cx = s * 1250.0
        f.box("view_platform", "darkmetal", cx, -950.0, FLOOR_TOP, FLOOR_TOP + 26.0, 1700.0, 520.0)
        for k in range(3):
            f.box("view_seat", "fabric_navy", cx, -1080.0 + k * 150.0, FLOOR_TOP + 26.0,
                  FLOOR_TOP + 34.0, 1600.0, 54.0)
            f.box("view_back", "fabric_black", cx, -1112.0 + k * 150.0, FLOOR_TOP + 34.0,
                  FLOOR_TOP + 78.0, 1600.0, 10.0)
        f.box("view_neon", mk_b, cx, -688.0, FLOOR_TOP + 4.0, FLOOR_TOP + 12.0, 1700.0, 3.0)
    # east lounge corner: two sofas facing west into the hall, coffee tables between
    sofa(f, 1880.0, -350.0, FLOOR_TOP, 180.0, mk_a)
    sofa(f, 1880.0, 250.0, FLOOR_TOP, 180.0, mk_a)
    coffee_table(f, 1700.0, -350.0, FLOOR_TOP)
    coffee_table(f, 1700.0, 250.0, FLOOR_TOP)
    bump("lounge corners")


def build_bar(f, mk_a, mk_b, rgb_a):
    """The bar along the west wall: counter facing east, back-lit bottle shelves,
    stools, pendants and a lit sign over the back bar. Kept north of the west
    viewer platform (its south end stops 90 cm clear of the platform)."""
    f.box("bar_counter", "darkmetal", -1980.0, 150.0, FLOOR_TOP, FLOOR_TOP + 96.0, 240.0, 1500.0)
    f.box("bar_top", "stone", -1966.0, 150.0, FLOOR_TOP + 96.0, FLOOR_TOP + 104.0, 300.0, 1580.0)
    for k in range(9):
        f.box("bar_fin", "steel", -1858.0, -480.0 + k * 170.0, FLOOR_TOP + 10.0, FLOOR_TOP + 88.0, 4.0, 10.0)
    f.box("bar_neon", mk_a, -1854.5, 150.0, FLOOR_TOP + 52.0, FLOOR_TOP + 58.0, 3.0, 1460.0)
    # back bar against the west wall with two lit shelves of bottles
    f.box("backbar", "black", -2160.0, 150.0, FLOOR_TOP, FLOOR_TOP + 210.0, 70.0, 1500.0)
    for zs in (120.0, 168.0):
        f.box("backbar_shelf", "glow_white", -2116.0, 150.0, FLOOR_TOP + zs, FLOOR_TOP + zs + 4.0, 10.0, 1360.0)
        for k in range(13):
            by = -400.0 + k * 100.0 + (20.0 if int(zs) % 2 else 0.0)
            mk = "bottle" if (k + int(zs)) % 3 else "glass"
            f.cyl("bottle", mk, -2114.0, by, FLOOR_TOP + zs + 4.0, FLOOR_TOP + zs + 30.0, 4.4)
    f.box("backbar_glow", "litwarm", -2124.0, 150.0, FLOOR_TOP + 60.0, FLOOR_TOP + 200.0, 3.0, 1360.0)
    f.box("bar_sign_panel", "black", -2122.0, 150.0, 250.0, 296.0, 6.0, 620.0)
    f.text("bar_name", "VOIDPOINT BAR", -2116.0, 150.0, 273.0, 32.0, rgb_a, yaw=0.0)
    # pendants over the counter and stools on the hall side, facing the bar (-x)
    for k in range(3):
        py = -120.0 + k * 440.0
        f.cyl("pendant_cord", "black", -1960.0, py, 300.0, HALL_TOP, 1.4)
        f.ell("pendant_globe", "glow_warm", -1960.0, py, 292.0, 13.0, 13.0, 13.0)
    for k in range(5):
        bar_stool(f, -1720.0, -360.0 + k * 260.0, FLOOR_TOP)
    f.light("bar_light", -1900.0, 150.0, 280.0, 60.0, 1100.0, (255, 205, 150))
    bump("bars")


def build_exterior(f, rng, hw, hd, mk_a, mk_b, name, rgb_a, rgb_b):
    """Entrance walk and gate sign, corner neon poles, planters, palms and bollards."""
    # entrance walk from the hall front to the pad's south edge, neon-edged
    wy0, wy1 = -hd + 40.0, HALL_FRONT_Y - 60.0
    wlen = wy1 - wy0
    f.box("walk", "field", 0.0, (wy0 + wy1) / 2.0, 0.0, 4.0, 700.0, wlen)
    f.box("walk_band", "stone", 0.0, (wy0 + wy1) / 2.0, 4.0, 6.0, 180.0, wlen)
    for s in (-1.0, 1.0):
        f.box("walk_neon", mk_a, s * 330.0, (wy0 + wy1) / 2.0, 4.0, 6.0, 8.0, wlen)
    # gate: stone pylons, steel beam, lit name panel facing south
    gy = -hd + 130.0
    for s in (-1.0, 1.0):
        f.box("gate_pylon", "stone", s * 560.0, gy, 0.0, 310.0, 70.0, 70.0)
        f.box("gate_cap", "black", s * 560.0, gy, 310.0, 326.0, 88.0, 88.0)
        f.boxc("gate_lamp", "bulb_warm", s * 560.0, gy - 40.0, 292.0, 34.0, 14.0, 14.0)
    f.box("gate_beam", "black", 0.0, gy, 310.0, 332.0, 1240.0, 22.0)
    f.box("gate_panel", "black", 0.0, gy - 12.0, 332.0, 404.0, 980.0, 10.0)
    f.box("gate_neon_top", mk_a, 0.0, gy - 18.0, 396.0, 402.0, 920.0, 3.0)
    f.box("gate_neon_bot", mk_b, 0.0, gy - 18.0, 338.0, 344.0, 920.0, 3.0)
    f.text("gate_name", name, 0.0, gy - 24.0, 368.0, 46.0, rgb_a, yaw=270.0)
    f.light("gate_light", 0.0, gy + 90.0, 340.0, 45.0, 1000.0, rgb_a)
    bump("entrance gates")
    # neon poles at the four pad corners
    for (px, py), mk, rgb in (((-hw + 260.0, -hd + 260.0), mk_a, rgb_a),
                              ((hw - 260.0, -hd + 260.0), mk_b, rgb_b),
                              ((-hw + 260.0, hd - 260.0), mk_a, rgb_a),
                              ((hw - 260.0, hd - 260.0), mk_b, rgb_b)):
        neon_pole(f, px, py, 0.0, mk, rgb)
    # planters flanking the hall and along the pad's north edge; palms by the gate
    planter_bed(f, rng, -2750.0, -600.0, 0.0, 170.0, 1500.0)
    planter_bed(f, rng, 2750.0, -600.0, 0.0, 170.0, 1500.0)
    planter_bed(f, rng, -1600.0, hd - 220.0, 0.0, 1500.0, 170.0)
    planter_bed(f, rng, 1600.0, hd - 220.0, 0.0, 1500.0, 170.0)
    for s in (-1.0, 1.0):
        f.cyl("palm_planter", "planter", s * 980.0, gy + 180.0, 0.0, 44.0, 84.0)
        f.cyl("palm_soil", "soil", s * 980.0, gy + 180.0, 44.0, 50.0, 72.0)
        f.mesh("palm", "palm", s * 980.0, gy + 180.0, 50.0, rng.uniform(0.0, 360.0),
               rng.uniform(1.0, 1.2))
    bump("palms", 2)
    for (bx, by) in ((-460.0, -1450.0), (460.0, -1450.0), (-460.0, -1850.0), (460.0, -1850.0)):
        bollard(f, bx, by, 0.0)


def build_lounge(b, cx, cy, gz, foot, hw, hd, rng, variant):
    """The pad and the whole lounge on it. Returns the pad-top frame."""
    name = LOUNGE_NAMES[variant % len(LOUNGE_NAMES)]
    mk_a, mk_b = NEON_PAIRS[variant % len(NEON_PAIRS)]
    rgb_a = (170, 225, 255) if mk_a == "neon_cyan" else (205, 170, 255)
    rgb_b = (255, 170, 220) if mk_b == "neon_pink" else (170, 225, 255)
    screen_mats = ("neon_cyan", "screen_blue", "neon_pink", "neon_violet", "glow_white")
    # grass apron, pad body and paved top, through a frame so z0/z1 stay honest
    apron = Frame(b, cx, cy, 0.0, 0.0)
    gx, gd = hw + 300.0, hd + 300.0
    apron.box("apron_soil", "soil", 0.0, 0.0, foot, gz + 5.0, 2 * gx, 2 * gd)
    apron.box("apron_grass", "grass", 0.0, 0.0, gz + 5.0, gz + 11.0, 2 * gx, 2 * gd)
    apron.box("pad_body", "soil", 0.0, 0.0, foot, gz + 12.0, 2 * hw, 2 * hd)
    apron.box("pad_pave", "pave", 0.0, 0.0, gz + 12.0, gz + 14.0, 2 * hw, 2 * hd)
    pz = gz + 14.0
    apron.box("border_s_w", "stone", -(350.0 + (hw - 350.0) / 2.0), -hd + 90.0, gz + 14.0, gz + 17.0,
              hw - 350.0, 120.0)
    apron.box("border_s_e", "stone", (350.0 + (hw - 350.0) / 2.0), -hd + 90.0, gz + 14.0, gz + 17.0,
              hw - 350.0, 120.0)
    apron.box("border_n", "stone", 0.0, hd - 90.0, gz + 14.0, gz + 17.0, 2 * hw - 120.0, 120.0)
    for (lx, ly, sx, sy) in ((0.0, hd - 15.0, 2 * hw, 30.0),
                             (-hw + 15.0, 0.0, 30.0, 2 * hd),
                             (hw - 15.0, 0.0, 30.0, 2 * hd)):
        apron.box("kerb", "kerb", lx, ly, foot, pz + 25.0, sx, sy)
    apron.box("kerb_s_w", "kerb", (-hw - 350.0) / 2.0, -hd + 15.0, foot, pz + 25.0, hw - 350.0, 30.0)
    apron.box("kerb_s_e", "kerb", (hw + 350.0) / 2.0, -hd + 15.0, foot, pz + 25.0, hw - 350.0, 30.0)
    bump("pads", 1)

    f = Frame(b, cx, cy, pz, 0.0)
    build_hall_shell(f, mk_a, mk_b, name, rgb_a)
    build_stage(f, mk_a, mk_b, screen_mats)
    build_seating(f, mk_a, mk_b)
    build_bar(f, mk_a, mk_b, rgb_a)
    build_exterior(f, rng, hw, hd, mk_a, mk_b, name, rgb_a, rgb_b)
    # interior light: two cool washes over the desk rows and one over the stage
    f.light("hall_light_a", -900.0, 500.0, 380.0, 70.0, 1700.0, (170, 220, 255))
    f.light("hall_light_b", 900.0, 50.0, 380.0, 70.0, 1700.0, (170, 220, 255))
    f.light("stage_light", 0.0, 1100.0, 420.0, 60.0, 1500.0, (255, 190, 220))
    bump("lounges", 1)
    return f


def try_block(b, clear, block, district, rng, variant):
    """Try the block's centre as the lounge site. Returns the site centre or None."""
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
    # Block interiors only: streets (asphalt) sit outside OP.block rects.
    if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + CHECK_H,
                          what=f"esports lounge {block} ({district})"):
        return None
    local = Batch()
    snap = dict(COUNT)
    try:
        build_lounge(local, cx, cy, gz, foot, hw, hd, rng, variant)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"lounge FAILED on {block} ({district}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + CHECK_H)
    b.merge(local)
    log(f"built {LOUNGE_NAMES[variant % len(LOUNGE_NAMES)]} on {block} ({district}) "
        f"at ({cx:.0f}, {cy:.0f}, pad {gz + 14.0:.0f})")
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
        if len(built) >= MAX_LOUNGES:
            break
        try:
            blocks = OP.district_blocks(district)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            SKIPPED.append(f"{district} (no blocks)")
            continue
        placed_here = False
        for block in sorted(blocks, key=OP.seed):
            rng = random.Random(OP.seed("pelx-" + block))
            at = try_block(batch, clear, block, district, rng, len(built))
            if at is not None:
                built.append((district, block, at[0], at[1]))
                placed_here = True
                break
        if not placed_here:
            SKIPPED.append(f"{district} (nothing fitted)")
            log(f"{district}: no block had room for a lounge")
        else:
            log(f"{district}: lounge placed ({len(built)}/{MAX_LOUNGES})")

    batch.flush()
    log(f"lounges built: {len(built)}/{MAX_LOUNGES} " +
        (", ".join(f"{LOUNGE_NAMES[i % len(LOUNGE_NAMES)]} ({d} {blk})"
                   for i, (d, blk, _, _) in enumerate(built)) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    if len(built) < MAX_LOUNGES:
        log("ERROR: fewer than two lounges built; job 965 asks for esports lounges "
            "(every district was tried; see the skip lines above)")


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
