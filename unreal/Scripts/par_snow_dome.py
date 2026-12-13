"""par_snow_dome: An indoor snow dome on the Strip (rideable) (job 659 of the office swarm).

SWARM.md job row 659, word for word:
"| 659 | `par_snow_dome` | An indoor snow dome on the Strip (rideable): a huge glazed shed with a
ski slope, a chair lift, a snow park, a lodge bar at the bottom | `psnox_` |
`City/Paradise/SnowDome` |  | open |"

Governing text (SWARM.md, "Paradise layer 4 (650-669, Dec 13): add-only"): "Same rules as
630-649: your own prefix and folder, `city_clear.Clearance` before every piece, stand on
`clear.ground(x, y)`, skip and log where that finds nothing, invented names, no people, no
real brands, no browns on furniture, never Ryan's tower, clear of every earlier job's pieces.
659 and 660 must be rideable: a continuous track or slope the user can follow, with a walkable
start." Plus the City build-out rules (additions only, never move/hide/delete anything built;
destroy only this job's own `psnox_` prefix at the start) and the Dec 13 utopia rule (a place
to hang out: the lodge bar at the bottom of the slope). Nothing is hidden on this job.

What it builds (label prefix psnox_, folder City/Paradise/SnowDome; existing materials and
engine shapes only, no new assets, nothing hidden, nothing removed except its own prefix):
- ONE indoor snow dome ("GLACIER DOME") on the first Strip block that fits: the south
  district's blocks from `outskirts_plan` (columns A-D, rows S4-S6), minus the arena blocks
  D-S4/D-S5 and the theatre block B-S5 (`district_plan`), tried in seed order. The site is an
  88 x 64 m paved pad centred in its 90 m block (so by construction off every street), on
  traced ground spreading at most 450 cm, checked clear with `city_clear.Clearance` over the
  whole pad up to ridge height. A block that is built on, wet or too steep is logged and the
  next is tried; a dome that cannot be built is skipped whole, never half.
- The shed: 74 x 46 m, eaves 9 m, ridge 27.5 m. Dark-steel portal frames every ~6.2 m follow a
  faceted vault profile (ridge to shoulder to eave), glass roof panes bay by bay over purlins
  and a ridge beam, full-height glass side walls with mid rails, and glazed gable ends of
  slope-topped vertical strips on steel mullions. The east gable has the entrance doors under
  a steel-and-glass canopy; lit name signs on the south wall band and the east gable.
- Inside, a continuous rideable slope (the walkable start is the top platform, reached by the
  chairlift's top annex or the stair along the slope's south edge): a snow surface in profile
  segments (flat summit deck, a 25-degree pitch, a gentler main run, a flattening runout)
  23 m wide with corduroy stripes, edge marker poles, side skirts and snowmaking cannons.
- A chairlift along the north side: a summit bullwheel hung from a transfer tie under the
  vault with an operator hut on the annex deck, a canopied base station with a loading deck
  and queue rails, three towers with crossarms and ladders, two cables and 16 chairs with
  hangers, seats, backs, safety bars and footrests.
- A snow park on the flat north-east snow: a kicker with landing, a tabletop, two jib rails
  and a quarter pipe against the east wall, with a lit SNOW PARK sign.
- The lodge bar ("RUNOUT LODGE") on a raised deck in the south-east corner: stone and glass
  walls, a bar counter with stools, foot rail and a back bar of lit bottles, a stone fireplace
  with flames, sofas, dining tables, pendant lights and a fire-pit terrace with a glass rail
  looking over the runout. Ski lockers and a ski rack along the walls.
- Outside: HVAC units with ducts on the north side, a ticket kiosk and entrance palms on the
  east forecourt, path bollards, planters with snow-capped shrubs, corner lamp posts and a
  snow groomer parked by the east wall. Repeated parts are instanced (one ISM actor per part);
  point lights cast no shadows and are capped, the rest is emissive. No people, no real brands.
  The slope is continuous from the summit deck to the runout, so the PC ride system (job 290)
  can carry a player down it later.

Run in the live editor (PC session only, after the Strip districts):
    py "Scripts/par_snow_dome.py"
Log: par_snow_dome.txt next to this script. Safe to re-run: it destroys every psnox_ actor
first (after every reused asset path has been loaded, so a missing asset stops the run before
anything is destroyed) and then rebuilds the same dome on the same block.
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
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "psnox_"
FOLDER = "City/Paradise/SnowDome"

PD = "/Game/Bay/ParkDetail/"
BAY = "/Game/Bay/"
PLZ = "/Game/City/Plazas/"
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
# Existing materials only, first choice first. All paths verified under unreal/Content/.
MATS = {
    "snow": [SG + "M_SGN_ReflWhite", PLZ + "M_PLZ_White"],
    "pave": [PD + "MI_ParkX_Pave"],
    "stone": [PLZ + "M_PLZ_Stone"],
    "stonewhite": [PLZ + "M_PLZ_White", BAY + "MI_Bay_StoneWhite"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "darkmetal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass"],
    "lobbyglass": [RB + "M_RB_LobbyGlass", SF + "M_SF_Glass"],
    "line_blue": [BAY + "MI_Bay_GlassBlue"],
    "line_red": [LX + "M_Lifex_AwningRed"],
    "glow_cool": [SG + "M_SGN_GlowCool"],
    "glow_white": [SG + "M_SGN_GlowWhite"],
    "glow_warm": [SG + "M_SGN_GlowWarm"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "fabric_cream": [LX + "M_Lifex_UmbCream"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy"],
    "bottle": [SF + "M_SF_Bottle", SF + "M_SF_Glass"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
}
MESHES = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

DOME_NAME = "GLACIER DOME"
LODGE_NAME = "RUNOUT LODGE"
SITE_W, SITE_D = 8800.0, 6400.0     # paved pad, 88 x 64 m, centred in the 90 m block
FLAT_TOL = 450.0                    # max traced ground spread under the pad (cm)
WATER_TOL = 5.0
MAX_LIGHTS = 14

# The shed (local to the pad frame, origin at pad centre, oz = pad top). The vault profile is
# half of it: (y from centre, z) ridge -> shoulder -> low shoulder -> eave, then a vertical
# glass wall below the eave. HL/HW are the shed's half length (x) and half width (y).
HL, HW = 3700.0, 2300.0
PROFILE = [(0.0, 2750.0), (851.0, 2600.0), (1702.0, 1900.0), (2300.0, 900.0)]
EAVE_Z = 900.0
N_BAYS = 12

# The ski slope surface in profile (x, z) from the summit deck (west) to the runout (east).
SLOPE_PTS = [(-3550.0, 1450.0), (-2900.0, 1450.0), (-1700.0, 890.0), (-400.0, 430.0),
             (900.0, 190.0), (2100.0, 55.0), (2950.0, 35.0)]
SLOPE_HW = 1150.0                   # slope half width (23 m wide)
FLOOR_TOP = 18.0                    # top of the interior snow floor slab

# Chairlift line (north side, ly = LIFT_Y): cable height falls linearly in x.
LIFT_Y = 1650.0
CABLE_TOP = (-3300.0, 1850.0)       # (x, cable z) at the summit bullwheel
CABLE_BOT = (2550.0, 590.0)         # (x, cable z) at the base bullwheel (chairs hang 370 below it)
TOWER_XS = (-1800.0, 200.0, 1800.0)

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
    if not eal.does_asset_exist(TEXT_MAT):
        raise RuntimeError(f"required text material missing: {TEXT_MAT}")
    log(f"materials: {len(M)} existing materials and {len(MESHES)} required meshes loaded, none created")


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


NO_SHADOW = ("glow", "bulb", "glass", "line_")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A dome builds into its own Batch, merged only
    when the whole dome succeeds.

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
    """A point light, no shadows (Map Check: no shadows a light doesn't need)."""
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


def aim(p0, p1):
    """Centre, yaw and pitch aiming a box's local +x from world point p0 to p1, plus its length
    (the festoon-wire convention of the merged scripts: pitch = atan2(-dz, horizontal))."""
    dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
    hl = math.hypot(dx, dy)
    return ((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0,
            math.degrees(math.atan2(dy, dx)) if hl > 1e-6 else 0.0,
            math.degrees(math.atan2(-dz, hl)) if hl > 1e-6 else 0.0,
            math.sqrt(hl * hl + dz * dz))


class Frame:
    """A local frame: lx forward (+x at yaw 0), ly left (+y at yaw 0), z up from oz.
    box() takes bottom/top heights above the frame; boxc() takes a centre height.
    beam() takes local 3D points (lx, ly, lz) and aims a bar of section w x h between them."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def pt(self, lx, ly, lz):
        x, y = self.world(lx, ly)
        return (x, y, self.oz + lz)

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

    def beam(self, label, mk, a, bb, w, h, extra=0.0):
        """A straight bar of w x h section from local point a to local point b (both (lx, ly, lz))."""
        cx, cy, cz, yaw, pitch, ln = aim(self.pt(*a), self.pt(*bb))
        self.b.box(label, mk, cx, cy, cz, ln + extra, w, h, yaw, pitch)

    def panel_xz(self, label, mk, x0, z0, x1, z1, lyc, width, thick, depth=0.0, lift=0.0):
        """A panel whose top edge runs along the local (x, z) profile from (x0, z0) to (x1, z1)
        at ly = lyc, `width` across (local y) and `thick` thick. With depth > 0 the panel extends
        `depth` down from that edge instead (a skirt under a surface). Centre is offset from the
        edge midpoint along the profile's up-normal, so the top face sits exactly on the profile
        (lift raises the whole panel that far along the normal, for stripes glued proud on top)."""
        p0, p1 = self.pt(x0, lyc, z0), self.pt(x1, lyc, z1)
        cx, cy, cz, yaw, pitch, ln = aim(p0, p1)
        # up-normal in world: cross(along, local +y direction)
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        sy = (-math.sin(math.radians(self.yaw)), math.cos(math.radians(self.yaw)), 0.0)
        nx, ny, nz = dy * sy[2] - dz * sy[1], dz * sy[0] - dx * sy[2], dx * sy[1] - dy * sy[0]
        nl = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
        nx, ny, nz = nx / nl, ny / nl, nz / nl
        if nz < 0.0:
            nx, ny, nz = -nx, -ny, -nz
        off = (depth if depth > 0.0 else thick) / 2.0 - lift
        sz = depth if depth > 0.0 else thick
        self.b.box(label, mk, cx - nx * off, cy - ny * off, cz - nz * off,
                   ln + 24.0, width, sz, yaw, pitch)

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


def prof_z(y):
    """Roof profile height (z above the pad) at |y| from the shed centreline."""
    y = abs(y)
    for (y0, z0), (y1, z1) in zip(PROFILE, PROFILE[1:]):
        if y <= y1:
            return z0 + (z1 - z0) * (y - y0) / (y1 - y0)
    return PROFILE[-1][1]


def slope_z(x):
    """Ski slope surface height (above the pad) at local x, from SLOPE_PTS."""
    if x <= SLOPE_PTS[0][0]:
        return SLOPE_PTS[0][1]
    if x >= SLOPE_PTS[-1][0]:
        return SLOPE_PTS[-1][1]
    for (x0, z0), (x1, z1) in zip(SLOPE_PTS, SLOPE_PTS[1:]):
        if x <= x1:
            return z0 + (z1 - z0) * (x - x0) / (x1 - x0)
    return SLOPE_PTS[-1][1]


def cable_z(x):
    """Chairlift cable height (above the pad) at local x."""
    (x0, z0), (x1, z1) = CABLE_TOP, CABLE_BOT
    return z0 + (z1 - z0) * (x - x0) / (x1 - x0)


# ------------------------------------------------------------------ small parts
def bollard(f, lx, ly, z0):
    """A slim black path bollard with a brass band and a warm glowing head under a cap."""
    f.box("boll_base", "black", lx, ly, z0 - 1.0, z0 + 2.0, 18.0, 18.0)
    f.cyl("boll_pole", "black", lx, ly, z0, z0 + 66.0, 5.5)
    f.cyl("boll_band", "brass", lx, ly, z0 + 62.0, z0 + 68.0, 6.5)
    f.cyl("boll_glass", "bulb_warm", lx, ly, z0 + 67.5, z0 + 84.0, 5.0)
    f.cyl("boll_cap", "black", lx, ly, z0 + 83.5, z0 + 90.0, 7.0)
    bump("bollard lights")


def snowbank(f, rng, lx, ly, z0, rx, ry, rz):
    """A soft snowdrift: a squashed snow ellipsoid half-buried in the floor."""
    f.ell("snowbank", "snow", lx, ly, z0 + rz * 0.25, rx, ry, rz, yaw=rng.uniform(0.0, 180.0))
    bump("snowbanks")


def planter_shrubs(f, rng, lx, ly, z0, sx, sy, yaw=0.0):
    """A stone planter with soil, two clipped shrubs and a snow cap on each (the dome's own
    greenery, dusted: it is a snow park entrance in a hot city)."""
    pf = f.sub(lx, ly, yaw, z0)
    pf.box("plant_wall", "planter", 0.0, 0.0, 0.0, 46.0, sx, sy)
    pf.box("plant_soil", "soil", 0.0, 0.0, 46.0, 52.0, sx - 24.0, sy - 24.0)
    for ox in (-sx / 4.0, sx / 4.0):
        wx, wy = pf.world(ox, rng.uniform(-20.0, 20.0))
        pf.b.mesh("plant_shrub", "shrub", wx, wy, pf.oz + 50.0 - 10.0, rng.uniform(0.0, 360.0),
                  rng.uniform(0.75, 0.9), mk=None)
        pf.ell("plant_snowcap", "snow", ox, 0.0, 46.0 + rng.uniform(52.0, 64.0), 72.0, 66.0, 20.0,
               yaw=rng.uniform(0.0, 180.0))
    bump("planters")


def palm_planter(f, rng, lx, ly, z0):
    """A palm in a round stone ring planter with soil, flanking the entrance."""
    f.cyl("palm_ring", "planter", lx, ly, z0, z0 + 34.0, 150.0)
    f.cyl("palm_soil", "soil", lx, ly, z0 + 34.0, z0 + 42.0, 132.0)
    f.b.mesh("palm", "palm", lx, ly, f.oz + z0 + 38.0, rng.uniform(0.0, 360.0),
             rng.uniform(1.05, 1.3), mk=None)
    bump("entrance palms")


def rail_run(f, a, b, zbase, posts_every=250.0):
    """A two-rail steel balustrade from local point a to b (lx, ly), standing on height zbase
    (a callable giving the standing height at (lx, ly), or a number)."""
    ax, ay, bx, by = a[0], a[1], b[0], b[1]
    ln = math.hypot(bx - ax, by - ay)
    n = max(1, int(math.ceil(ln / posts_every)))
    tops = []
    for k in range(n + 1):
        t = k / n
        px, py = ax + (bx - ax) * t, ay + (by - ay) * t
        zb = zbase(px, py) if callable(zbase) else zbase
        f.cyl("rail_post", "steel", px, py, zb, zb + 108.0, 4.0)
        tops.append((px, py, zb))
    for h in (108.0, 58.0):
        for p, q in zip(tops, tops[1:]):
            f.beam("rail_bar", "steel", (p[0], p[1], p[2] + h), (q[0], q[1], q[2] + h), 6.0, 6.0)
    bump("rail runs")


# ------------------------------------------------------------------ the pad and shell
def build_pad(f, foot):
    """The stone plinth pad the dome stands on: body from below the lowest traced ground to a
    pale paver top (the frame origin), with a proud white coping edge. foot is the foundation
    depth relative to the pad top (negative: lowest traced ground minus 120 cm, less the pad)."""
    f.box("pad_body", "stone", 0.0, 0.0, foot, -14.0, SITE_W, SITE_D)   # foot is below the pad top
    f.box("pad_top", "pave", 0.0, 0.0, -14.0, 0.0, SITE_W - 40.0, SITE_D - 40.0)
    # coping strips proud of the paver top (>= 0.5 cm clear of every surface they touch)
    f.box("pad_coping", "stonewhite", 0.0, SITE_D / 2.0 - 55.0, 0.0, 12.0, SITE_W - 40.0, 70.0)
    f.box("pad_coping", "stonewhite", 0.0, -SITE_D / 2.0 + 55.0, 0.0, 12.0, SITE_W - 40.0, 70.0)
    f.box("pad_coping", "stonewhite", SITE_W / 2.0 - 55.0, 0.0, 0.0, 12.0, 70.0, SITE_D - 180.0)
    f.box("pad_coping", "stonewhite", -SITE_W / 2.0 + 55.0, 0.0, 0.0, 12.0, 70.0, SITE_D - 180.0)
    bump("pad tiers", 6)


def build_shell(f, rng):
    """The glazed shed: portal frames, roof panes, side walls, gable ends, beams and signs."""
    bay = 2.0 * HL / N_BAYS
    # portal frames: posts and rafters following the vault profile
    for i in range(N_BAYS + 1):
        x = -HL + i * bay
        for s in (1.0, -1.0):
            f.box("frame_post", "darkmetal", x, s * HW, 0.0, EAVE_Z, 32.0, 32.0)
            for (y0, z0), (y1, z1) in zip(PROFILE, PROFILE[1:]):
                f.beam("frame_rafter", "darkmetal", (x, s * y0, z0 - 4.0), (x, s * y1, z1 - 4.0),
                       30.0, 16.0)
    bump("portal frames", N_BAYS + 1)
    # ridge beam, eave beams and purlins under the glass
    f.box("ridge_beam", "darkmetal", 0.0, 0.0, 2700.0, 2740.0, 2.0 * HL, 40.0)
    for s in (1.0, -1.0):
        f.box("eave_beam", "darkmetal", 0.0, s * HW, EAVE_Z - 30.0, EAVE_Z + 14.0, 2.0 * HL + 40.0, 38.0)
        for (py, pz) in PROFILE[1:]:
            f.box("purlin", "steel", 0.0, s * py, pz - 18.0, pz - 6.0, 2.0 * HL, 18.0)
    bump("longitudinal beams")
    # roof glass panes, bay by bay, segment by segment, pushed 8 cm out past the rafters
    for s in (1.0, -1.0):
        for (y0, z0), (y1, z1) in zip(PROFILE, PROFILE[1:]):
            dy, dz = s * (y1 - y0), z1 - z0
            ln = math.hypot(dy, dz)
            ny, nz = -s * dz / ln, s * dy / ln          # outward normal in (y, z)
            for i in range(N_BAYS):
                xc = -HL + (i + 0.5) * bay
                pa = f.pt(xc, s * y0 + ny * 8.0, z0 + nz * 8.0)
                pb = f.pt(xc, s * y1 + ny * 8.0, z1 + nz * 8.0)
                cx, cy, cz, yaw, pitch, slant = aim(pa, pb)
                f.b.box("roof_glass", "glass", cx, cy, cz, slant + 6.0, bay - 12.0, 3.0, yaw, pitch)
    bump("roof glass panes", 2 * (len(PROFILE) - 1) * N_BAYS)
    # side walls: glass per bay, a mid rail and a base beam proud of the glass
    for s in (1.0, -1.0):
        for i in range(N_BAYS):
            xc = -HL + (i + 0.5) * bay
            f.boxc("wall_glass", "glass", xc, s * (HW + 4.0), EAVE_Z / 2.0, bay - 14.0, 4.0, EAVE_Z - 16.0)
        f.box("wall_midrail", "darkmetal", 0.0, s * (HW + 8.0), 442.0, 458.0, 2.0 * HL + 20.0, 16.0)
        f.box("wall_basebeam", "darkmetal", 0.0, s * (HW + 10.0), 0.0, 64.0, 2.0 * HL + 20.0, 44.0)
        f.box("gutter", "steel", 0.0, s * (HW + 34.0), EAVE_Z - 6.0, EAVE_Z + 10.0, 2.0 * HL + 20.0, 26.0)
    bump("side wall bays", 2 * N_BAYS)
    # gable ends: vertical glass strips whose tops follow the profile, on steel mullions.
    # Strip boundaries sit on the profile joints (and at the door width either side of the
    # centre), so every strip top edge is one straight profile segment, never a chord across
    # a kink. The east gable's centre strips stop at the door head; doors close the opening.
    bounds = [-HW, -1702.0, -851.0, -220.0, 0.0, 220.0, 851.0, 1702.0, HW]
    nstrip = len(bounds) - 1
    for end_x, is_east in ((-HL, False), (HL, True)):
        for k in range(nstrip):
            y0, y1 = bounds[k], bounds[k + 1]
            s = 1.0 if (y0 + y1) / 2.0 >= 0.0 else -1.0
            zc = prof_z((y0 + y1) / 2.0)
            pa = f.pt(end_x, y0, prof_z(y0))
            pb = f.pt(end_x, y1, prof_z(y1))
            # outward normal of the strip's top edge in the local (y, z) plane
            ey, ez = (y1 - y0), (prof_z(y1) - prof_z(y0))
            el = math.hypot(ey, ez) or 1.0
            ey, ez = ey / el, ez / el
            ny, nz = -s * ez, s * ey               # up-and-out normal in (y, z)
            if nz < 0.2:
                ny, nz = -s * ez, abs(s * ey)
            zbot = 430.0 if (is_east and y0 >= -220.0 and y1 <= 220.0) else -120.0
            t = max(60.0, (zc - zbot) / max(nz, 0.3))
            # centre: top-edge midpoint moved half the depth along -normal (local y in world
            # is (-sin yaw, cos yaw); this job's frame yaw is 0, but keep it general)
            top_mid = f.pt(end_x, (y0 + y1) / 2.0, zc)
            ly_dir = (-math.sin(math.radians(f.yaw)), math.cos(math.radians(f.yaw)))
            cx = top_mid[0] - ly_dir[0] * ny * t / 2.0
            cy = top_mid[1] - ly_dir[1] * ny * t / 2.0
            cz = top_mid[2] - nz * t / 2.0
            _, _, _, yaw, pitch, slant = aim(pa, pb)
            f.b.box("gable_glass", "glass", cx, cy, cz, slant + 26.0, 4.0, t, yaw, pitch)
        # mullions at strip boundaries, base beam and a horizontal rail at the eave line
        for yb in bounds:
            f.box("gable_mullion", "darkmetal", end_x, yb, 0.0, prof_z(yb) - 8.0, 22.0, 20.0)
        f.box("gable_basebeam", "darkmetal", end_x, 0.0, 0.0, 64.0, 40.0, 2.0 * HW + 20.0)
        f.box("gable_rail", "darkmetal", end_x, 0.0, EAVE_Z - 10.0, EAVE_Z + 8.0, 18.0, 2.0 * HW)
    bump("gable strips", 2 * nstrip)
    # east entrance doors: two framed glass leaves with pull handles, in the centre opening
    for s in (1.0, -1.0):
        f.box("door_leaf", "glass", HL, s * 108.0, 6.0, 424.0, 5.0, 214.0)
        f.box("door_frame_t", "darkmetal", HL, s * 108.0, 404.0, 430.0, 12.0, 216.0)
        f.box("door_frame_b", "darkmetal", HL, s * 108.0, 0.0, 26.0, 12.0, 216.0)
        f.cyl("door_handle", "steel", HL + 14.0, s * 26.0, 190.0, 360.0, 3.5)
    f.box("door_head", "darkmetal", HL, 0.0, 424.0, 452.0, 20.0, 440.0)
    bump("entrance doors", 2)
    # lit name signs: a band on the south wall and one over the east canopy
    f.box("sign_band_s", "darkmetal", 0.0, -(HW + 18.0), 640.0, 880.0, 2.0 * HL, 26.0)
    f.text("sign_s", DOME_NAME, 0.0, -(HW + 42.0), 760.0, 190.0, (214, 232, 255), yaw=-90.0)
    f.box("sign_band_e", "darkmetal", HL + 14.0, 0.0, 1060.0, 1290.0, 26.0, 3400.0)
    f.text("sign_e", DOME_NAME, HL + 42.0, 0.0, 1175.0, 175.0, (214, 232, 255), yaw=0.0)
    bump("sign bands", 2)


# ------------------------------------------------------------------ inside: slope
def build_slope(f, rng):
    """The rideable snow slope: surface panels in profile, corduroy stripes, skirts, marker
    poles and snowmaking cannons. Continuous from the summit deck (west) to the runout (east)."""
    # interior snow floor the slope and park stand on
    f.box("snow_floor", "snow", 0.0, 0.0, 0.0, FLOOR_TOP, 2.0 * HL - 120.0, 2.0 * HW - 120.0)
    for (x0, z0), (x1, z1) in zip(SLOPE_PTS, SLOPE_PTS[1:]):
        f.panel_xz("slope_surf", "snow", x0, z0, x1, z1, 0.0, 2.0 * SLOPE_HW, 0.0, 50.0)
        for ly in (-SLOPE_HW + 60.0, -SLOPE_HW / 2.0, 0.0, SLOPE_HW / 2.0, SLOPE_HW - 60.0):
            f.panel_xz("corduroy", "line_blue", x0, z0, x1, z1, ly, 10.0, 2.0, lift=1.2)
    for s in (1.0, -1.0):
        for (x0, z0), (x1, z1) in zip(SLOPE_PTS, SLOPE_PTS[1:]):
            zm = (z0 + z1) / 2.0
            f.panel_xz("slope_skirt", "concrete", x0, z0, x1, z1, s * (SLOPE_HW + 24.0), 36.0, 0.0,
                       depth=zm + 260.0)
    bump("slope panels", len(SLOPE_PTS) - 1)
    # lane marker poles along both edges
    x = -2700.0
    k = 0
    while x <= 2700.0:
        zs = slope_z(x)
        for s in (1.0, -1.0):
            f.cyl("marker_pole", "darkmetal", x, s * (SLOPE_HW - 40.0), zs - 6.0, zs + 132.0, 4.0)
            f.ell("marker_top", "line_red" if (k + (s > 0)) % 2 else "line_blue",
                  x, s * (SLOPE_HW - 40.0), zs + 140.0, 10.0, 10.0, 10.0)
        x += 800.0
        k += 1
    bump("marker poles", 2 * k)
    # snowmaking cannons on the slope edges, barrels aimed up-slope
    for (cx0, s) in ((-1400.0, 1.0), (-1400.0, -1.0), (700.0, 1.0), (700.0, -1.0)):
        zs = slope_z(cx0)
        ly = s * (SLOPE_HW - 320.0)
        f.box("cannon_body", "darkmetal", cx0, ly, zs + 30.0, zs + 130.0, 120.0, 100.0)
        f.beam("cannon_barrel", "steel", (cx0, ly, zs + 110.0), (cx0 - 300.0, ly - s * 130.0, zs + 300.0),
               52.0, 52.0)
        f.beam("cannon_leg", "darkmetal", (cx0, ly, zs + 60.0), (cx0 + 85.0, ly + 80.0, zs - 4.0), 12.0, 12.0)
        f.beam("cannon_leg", "darkmetal", (cx0, ly, zs + 60.0), (cx0 - 85.0, ly + 80.0, zs - 4.0), 12.0, 12.0)
        f.beam("cannon_leg", "darkmetal", (cx0, ly, zs + 60.0), (cx0, ly - s * 110.0, zs - 4.0), 12.0, 12.0)
    bump("snowmaking cannons", 4)
    # snowbanks along the side walls, clear of the lockers and lodge (south) and of the
    # snow park features and lift towers (north)
    for s in (1.0, -1.0):
        bx = -3200.0
        while bx <= 3300.0:
            if s < 0 and bx > 1100.0:
                bx += 700.0
                continue                    # lockers, then the lodge deck, stand here
            if s > 0 and 1000.0 < bx < 3350.0:
                bx += 700.0
                continue                    # snow park and lift towers stand here
            snowbank(f, rng, bx + rng.uniform(-80.0, 80.0), s * (HW - 260.0), FLOOR_TOP,
                     rng.uniform(300.0, 430.0), rng.uniform(150.0, 210.0), rng.uniform(90.0, 140.0))
            bx += rng.uniform(750.0, 1050.0)


def build_top(f, rng):
    """The summit deck and lift annex at the west end (the walkable start of the ride), plus
    the stair that climbs the slope's south edge to reach it."""
    # summit deck: snow surface (slope's flat first section, z 1450) lies on it, 6 cm proud
    f.box("summit_deck", "concrete", -3225.0, 0.0, 1414.0, 1444.0, 700.0, 2.0 * SLOPE_HW)
    f.box("summit_fascia", "darkmetal", -3225.0, 0.0, 1360.0, 1414.0, 724.0, 2.0 * SLOPE_HW + 24.0)
    for cx0 in (-3520.0, -2930.0):
        for cy0 in (-SLOPE_HW + 90.0, SLOPE_HW - 90.0):
            f.box("summit_col", "steel", cx0, cy0, FLOOR_TOP, 1360.0, 34.0, 34.0)
    f.beam("summit_brace", "darkmetal", (-3520.0, -SLOPE_HW + 90.0, 180.0), (-3520.0, SLOPE_HW - 90.0, 1200.0),
           16.0, 16.0)
    f.beam("summit_brace", "darkmetal", (-3520.0, SLOPE_HW - 90.0, 180.0), (-3520.0, -SLOPE_HW + 90.0, 1200.0),
           16.0, 16.0)
    # lift loading annex deck beside the top station, 6 cm below the summit deck. It is
    # notched around the chair path (chairs sweep ly 1510-1790 east of x -3220 with their
    # footrests below deck level): a west deck under the bullwheel and a south strip.
    f.box("annex_deck", "concrete", -3410.0, (SLOPE_HW + 1820.0) / 2.0, 1400.0, 1444.0, 380.0, 1820.0 - SLOPE_HW)
    f.box("annex_deck_s", "concrete", -3060.0, (SLOPE_HW + 1500.0) / 2.0, 1400.0, 1444.0, 320.0, 1500.0 - SLOPE_HW)
    f.box("annex_col", "steel", -3520.0, 1740.0, FLOOR_TOP, 1400.0, 34.0, 34.0)
    f.box("annex_col", "steel", -3060.0, 1400.0, FLOOR_TOP, 1400.0, 34.0, 34.0)
    # rails: west edge of the summit deck, north edges, with gates to annex and stair landing
    rail_run(f, (-3545.0, -SLOPE_HW), (-3545.0, SLOPE_HW), 1444.0)
    rail_run(f, (-3545.0, SLOPE_HW), (-3200.0, SLOPE_HW), 1444.0)          # gate gap east of this
    rail_run(f, (-3545.0, -SLOPE_HW), (-3350.0, -SLOPE_HW), 1444.0)        # gate gap at the stair landing
    rail_run(f, (-3545.0, 1820.0), (-3245.0, 1820.0), 1444.0)
    rail_run(f, (-3545.0, SLOPE_HW), (-3545.0, 1820.0), 1444.0)
    rail_run(f, (-3220.0, 1500.0), (-2900.0, 1500.0), 1444.0)              # guard rail along the chair slot
    # stair landing joining the stair top to the summit deck's south gate
    f.box("stair_landing", "concrete", -3225.0, -(SLOPE_HW + 130.0), 1406.0, 1442.0, 700.0, 300.0)
    bump("summit structures")
    # the stair: treads following the slope profile along its south edge, handrail outside
    sx = 2150.0
    tops = []
    while sx >= -3050.0:
        zs = slope_z(sx)
        f.boxc("stair_tread", "steel", sx, -(SLOPE_HW + 170.0), zs - 9.0, 30.0, 340.0, 18.0)
        if int(abs(sx)) % 400 < 30:
            tops.append((sx, zs))
        sx -= 30.0
    chain = ([(2180.0, slope_z(2180.0))]
             + [p for p in reversed(SLOPE_PTS) if p[0] > -3050.0]
             + [(-3050.0, 1450.0)])
    for (ax0, az0), (ax1, az1) in zip(chain, chain[1:]):
        f.beam("stair_stringer", "darkmetal", (ax0, -(SLOPE_HW + 320.0), az0 - 30.0),
               (ax1, -(SLOPE_HW + 320.0), az1 - 30.0), 14.0, 30.0)
    for (px, pz) in tops:
        f.cyl("stair_railpost", "steel", px, -(SLOPE_HW + 330.0), pz, pz + 102.0, 4.0)
    for p, q in zip(tops, tops[1:]):
        f.beam("stair_rail", "steel", (p[0], -(SLOPE_HW + 330.0), p[1] + 102.0),
               (q[0], -(SLOPE_HW + 330.0), q[1] + 102.0), 6.0, 6.0)
    # stair support posts where the flight stands clear of the snow floor
    for px in (-2600.0, -1400.0, -200.0, 1000.0, 2000.0):
        f.box("stair_post", "darkmetal", px, -(SLOPE_HW + 170.0), FLOOR_TOP, slope_z(px) - 16.0, 22.0, 22.0)
    bump("stair treads")
    f.text("sign_summit", "SUMMIT", -3225.0, -(SLOPE_HW + 32.0), 1390.0, 52.0, (214, 232, 255), yaw=-90.0)


# ------------------------------------------------------------------ inside: chairlift
def build_lift(f, rng):
    """The chairlift: stations with bullwheels, three towers, two cables, chairs."""
    # cables (square bars at this scale; they pass over every tower crossarm)
    for dy in (-45.0, 45.0):
        f.beam("lift_cable", "darkmetal", (CABLE_TOP[0], LIFT_Y + dy, CABLE_TOP[1]),
               (CABLE_BOT[0], LIFT_Y + dy, CABLE_BOT[1]), 5.0, 5.0)
    bump("lift cables", 2)
    # towers
    for tx in TOWER_XS:
        tz = cable_z(tx)
        f.box("tower_base", "concrete", tx, LIFT_Y, FLOOR_TOP, FLOOR_TOP + 70.0, 240.0, 240.0)
        f.cyl("tower_pole", "darkmetal", tx, LIFT_Y, FLOOR_TOP + 60.0, tz - 26.0, 26.0)
        f.box("tower_arm", "darkmetal", tx, LIFT_Y, tz - 42.0, tz - 16.0, 40.0, 460.0)
        for s in (1.0, -1.0):
            f.beam("tower_strut", "steel", (tx, LIFT_Y + s * 30.0, tz - 320.0), (tx, LIFT_Y + s * 205.0, tz - 40.0),
                   12.0, 12.0)
            f.cyl("tower_sheave", "black", tx, LIFT_Y + s * 45.0, tz - 16.0, tz - 4.0, 17.0)
        # ladder up the south face
        lz = FLOOR_TOP + 90.0
        while lz < tz - 120.0:
            f.boxc("tower_rung", "steel", tx, LIFT_Y - 29.0, lz, 36.0, 6.0, 6.0)
            lz += 48.0
    bump("lift towers", len(TOWER_XS))
    # summit station: the bullwheel hangs from a transfer tie under the vault (the profile at
    # the lift line is only ~90 cm above the cable, so there is no room for a station roof);
    # the operator hut stands on the annex deck beside it
    sx, sz = CABLE_TOP
    for s in (1.0, -1.0):
        for (y0, z0), (y1, z1) in zip(PROFILE, PROFILE[1:]):
            f.beam("station_rafter", "darkmetal", (sx, s * y0, z0 - 4.0), (sx, s * y1, z1 - 4.0), 30.0, 16.0)
        f.cyl("station_hanger", "steel", sx, s * 851.0, 1884.0, 2592.0, 6.0)
    f.box("station_tie", "darkmetal", sx, 0.0, 1848.0, 1884.0, 38.0, 3420.0)
    f.cyl("bullwheel_top", "darkmetal", sx, LIFT_Y, sz - 12.0, sz + 12.0, 115.0)
    f.cyl("bullwheel_hub", "brass", sx, LIFT_Y, sz - 26.0, sz + 26.0, 30.0)
    f.box("bullwheel_hanger", "darkmetal", sx, LIFT_Y, sz + 12.0, 1884.0, 34.0, 34.0)
    f.box("summit_hut_base", "darkmetal", -3380.0, 1330.0, 1444.0, 1499.0, 310.0, 210.0)
    f.box("summit_hut", "glass", -3380.0, 1330.0, 1499.0, 1714.0, 300.0, 200.0)
    f.box("summit_hut_roof", "darkmetal", -3380.0, 1330.0, 1714.0, 1740.0, 340.0, 240.0)
    f.box("summit_signband", "darkmetal", -3380.0, 1224.0, 1630.0, 1700.0, 300.0, 10.0)
    f.text("sign_lift_top", "SUMMIT LIFT", -3380.0, 1214.0, 1665.0, 44.0, (255, 205, 150), yaw=-90.0)
    bump("top station")
    # base station: housing over a loading deck, operator hut to the south
    bx, bz = CABLE_BOT
    f.box("base_deck", "concrete", bx, LIFT_Y, FLOOR_TOP, FLOOR_TOP + 180.0, 560.0, 620.0)
    for px in (bx - 210.0, bx + 210.0):
        for py in (LIFT_Y - 260.0, LIFT_Y + 260.0):
            f.box("station_post", "darkmetal", px, py, FLOOR_TOP, bz + 180.0, 26.0, 26.0)
    f.box("station_roof", "darkmetal", bx, LIFT_Y, bz + 180.0, bz + 252.0, 520.0, 620.0)
    f.box("station_glow", "glow_white", bx, LIFT_Y - 315.0, bz + 158.0, bz + 174.0, 490.0, 8.0)
    f.cyl("bullwheel_bot", "darkmetal", bx, LIFT_Y, bz - 12.0, bz + 12.0, 115.0)
    f.cyl("bullwheel_hub", "brass", bx, LIFT_Y, bz - 26.0, bz + 26.0, 30.0)
    f.box("bullwheel_hanger", "darkmetal", bx, LIFT_Y, bz + 12.0, bz + 180.0, 34.0, 34.0)
    f.box("operator_hut_base", "darkmetal", bx - 700.0, LIFT_Y - 330.0, FLOOR_TOP, FLOOR_TOP + 55.0, 250.0, 230.0)
    f.box("operator_hut", "glass", bx - 700.0, LIFT_Y - 330.0, FLOOR_TOP + 55.0, FLOOR_TOP + 270.0, 240.0, 220.0)
    f.box("operator_roof", "darkmetal", bx - 700.0, LIFT_Y - 330.0, FLOOR_TOP + 270.0, FLOOR_TOP + 296.0,
          280.0, 260.0)
    f.text("sign_lift_bot", "GLACIER LIFT", bx, LIFT_Y - 330.0, bz + 216.0, 62.0, (255, 205, 150), yaw=-90.0)
    bump("base station")
    # queue switchback south of the base station, running up onto its loading deck
    deck_w = bx - 280.0
    rail_run(f, (bx - 550.0, LIFT_Y - 420.0), (deck_w, LIFT_Y - 420.0), FLOOR_TOP)
    rail_run(f, (bx - 550.0, LIFT_Y - 230.0), (deck_w, LIFT_Y - 230.0), FLOOR_TOP)
    rail_run(f, (deck_w, LIFT_Y - 420.0), (deck_w, LIFT_Y - 230.0), FLOOR_TOP)
    # chairs: up side (ly-45) faces uphill (-x), down side faces downhill (+x)
    def chair(cx0, cy0, facing):
        cz = cable_z(cx0)
        cf = f.sub(cx0, cy0, facing, cz)
        cf.box("chair_grip", "black", 0.0, 0.0, -34.0, -4.0, 64.0, 28.0)
        cf.cyl("chair_hanger", "steel", 0.0, 0.0, -192.0, -30.0, 4.5)
        for s in (1.0, -1.0):
            cf.box("chair_side", "darkmetal", 0.0, s * 88.0, -242.0, -100.0, 10.0, 8.0)
            cf.box("chair_foot_hang", "steel", 40.0, s * 72.0, -372.0, -238.0, 6.0, 6.0)
        cf.box("chair_seat", "darkmetal", 0.0, 0.0, -252.0, -212.0, 58.0, 188.0)
        cf.box("chair_cushion", "fabric_navy", 2.0, 0.0, -212.0, -202.0, 52.0, 178.0)
        cf.box("chair_back", "darkmetal", -33.0, 0.0, -256.0, -92.0, 14.0, 188.0)
        cf.box("chair_backpad", "fabric_navy", -24.0, 0.0, -242.0, -118.0, 8.0, 172.0)
        cf.box("chair_safetybar", "steel", 32.0, 0.0, -178.0, -170.0, 8.0, 176.0)
        cf.box("chair_footrest", "steel", 40.0, 0.0, -380.0, -372.0, 8.0, 172.0)

    n_chairs = 0
    for cy0, facing, xstart in ((LIFT_Y - 45.0, 180.0, -2980.0), (LIFT_Y + 45.0, 0.0, -2670.0)):
        cx0 = xstart
        while cx0 <= 2350.0:
            if all(abs(cx0 - tx) > 180.0 for tx in TOWER_XS):
                chair(cx0, cy0, facing)
                n_chairs += 1
            cx0 += 620.0
    bump("lift chairs", n_chairs)


# ------------------------------------------------------------------ inside: snow park and lodge
def build_park(f, rng):
    """Snow park features on the flat north-east snow, clear of the lift line (chairs sweep
    ly 1510-1790), its towers and the base station box (x 2270-2830, ly 1140-1760): a kicker
    and a tabletop along the north wall, two jib rails east of the base station, and a
    quarter pipe at the east wall."""
    # kicker (jump lip at lx 2350-2580, landing east of it), ly 2035
    kpts = [(2050.0, FLOOR_TOP), (2350.0, 120.0), (2580.0, 185.0), (2950.0, 60.0), (3250.0, FLOOR_TOP)]
    for (x0, z0), (x1, z1) in zip(kpts, kpts[1:]):
        f.panel_xz("kicker_surf", "snow", x0, z0, x1, z1, 2035.0, 430.0, 0.0, 40.0)
    for s in (1.0, -1.0):
        for (x0, z0), (x1, z1) in zip(kpts, kpts[1:]):
            f.panel_xz("kicker_skirt", "concrete", x0, z0, x1, z1, 2035.0 + s * 229.0, 28.0, 0.0,
                       depth=(z0 + z1) / 2.0 + 140.0)
    # tabletop west of the kicker on the same north row, ly 2025 (clear of the tower at 1800)
    tpts = [(1150.0, FLOOR_TOP), (1400.0, 150.0), (1650.0, 150.0), (1900.0, FLOOR_TOP)]
    for (x0, z0), (x1, z1) in zip(tpts, tpts[1:]):
        f.panel_xz("table_surf", "snow", x0, z0, x1, z1, 2025.0, 350.0, 0.0, 40.0)
    for s in (1.0, -1.0):
        for (x0, z0), (x1, z1) in zip(tpts, tpts[1:]):
            f.panel_xz("table_skirt", "concrete", x0, z0, x1, z1, 2025.0 + s * 189.0, 28.0, 0.0,
                       depth=(z0 + z1) / 2.0 + 140.0)
    bump("park jumps", 2)
    # jib rails east of the base station
    for (rx, ry, top) in ((3020.0, 1380.0, 128.0), (3020.0, 1620.0, 168.0)):
        f.box("jib_rail", "steel", rx, ry, FLOOR_TOP + top - 10.0, FLOOR_TOP + top, 320.0, 16.0)
        for px in (rx - 130.0, rx + 130.0):
            f.cyl("jib_post", "darkmetal", px, ry, FLOOR_TOP, FLOOR_TOP + top - 8.0, 7.0)
    bump("jib rails", 2)
    # quarter pipe against the east wall, ly 1350..2250, facing west
    for k in range(6):
        a0 = math.radians(k * 80.0 / 6.0)
        a1 = math.radians((k + 1) * 80.0 / 6.0)
        x0, z0 = 3320.0 + 330.0 * math.sin(a0), FLOOR_TOP + 330.0 - 330.0 * math.cos(a0)
        x1, z1 = 3320.0 + 330.0 * math.sin(a1), FLOOR_TOP + 330.0 - 330.0 * math.cos(a1)
        f.panel_xz("quarter_surf", "snow", x0, z0, x1, z1, 1800.0, 900.0, 0.0, 40.0)
        for s in (1.0, -1.0):
            f.panel_xz("quarter_skirt", "concrete", x0, z0, x1, z1, 1800.0 + s * 479.0, 58.0, 0.0,
                       depth=(z0 + z1) / 2.0 + 200.0)
    f.box("quarter_coping", "steel", 3648.0, 1800.0, FLOOR_TOP + 302.0, FLOOR_TOP + 316.0, 14.0, 900.0)
    bump("quarter pipe")
    # park sign at its west entrance
    for py in (1260.0, 1640.0):
        f.cyl("park_sign_post", "darkmetal", 1500.0, py, FLOOR_TOP, FLOOR_TOP + 300.0, 6.0)
    f.box("park_sign_board", "darkmetal", 1500.0, 1450.0, FLOOR_TOP + 190.0, FLOOR_TOP + 320.0, 16.0, 520.0)
    f.text("sign_park", "SNOW PARK", 1482.0, 1450.0, FLOOR_TOP + 255.0, 66.0, (214, 232, 255), yaw=180.0)
    # landing snow mounds in the open corners and marker flags by the features
    for (mx, my) in ((1200.0, 1250.0), (3300.0, 1180.0)):
        snowbank(f, rng, mx, my, FLOOR_TOP, 260.0, 200.0, 70.0)
    for (mx, my) in ((1980.0, 1780.0), (2920.0, 1750.0), (3300.0, 1200.0)):
        f.cyl("park_flag", "steel", mx, my, FLOOR_TOP, FLOOR_TOP + 150.0, 3.5)
        f.box("park_flag_top", "line_red", mx + 22.0, my, FLOOR_TOP + 128.0, FLOOR_TOP + 150.0, 46.0, 4.0)
    bump("park dressing")


def sofa(f, lx, ly, z0, yaw):
    """A low lounge sofa on black steel feet: base, back, arms, two cushions and pillows."""
    sf = f.sub(lx, ly, yaw, z0)
    for sx in (-92.0, 92.0):
        for sy in (-30.0, 30.0):
            sf.box("sofa_foot", "darkmetal", sx, sy, -1.0, 12.0, 8.0, 8.0)
    sf.box("sofa_base", "concrete", 0.0, 0.0, 12.0, 38.0, 220.0, 84.0)
    sf.box("sofa_back", "concrete", 0.0, -36.0, 38.0, 108.0, 192.0, 12.0)
    for sx in (-103.0, 103.0):
        sf.box("sofa_arm", "concrete", sx, 0.0, 38.0, 72.0, 14.0, 84.0)
    for sx in (-49.0, 49.0):
        sf.box("sofa_cushion", "fabric_cream", sx, 4.0, 38.0, 58.0, 92.0, 68.0)
    sf.box("sofa_pillow", "fabric_navy", -56.0, -23.0, 58.0, 100.0, 44.0, 14.0)
    sf.box("sofa_pillow_b", "fabric_navy", 56.0, -23.0, 58.0, 100.0, 44.0, 14.0)
    bump("lodge sofas")


def dining_chair(f, lx, ly, z0, yaw):
    """A dining chair facing local +x of its own frame: pale seat and back on a black frame."""
    cf = f.sub(lx, ly, yaw, z0)
    for sx in (-18.0, 18.0):
        for sy in (-17.0, 17.0):
            cf.cyl("dchair_leg", "darkmetal", sx, sy, -2.0, 44.0, 2.4)
    cf.box("dchair_seat", "fabric_cream", 0.0, 0.0, 44.0, 52.0, 44.0, 42.0)
    cf.box("dchair_backframe", "darkmetal", -23.0, 0.0, 44.0, 104.0, 5.0, 42.0)
    cf.box("dchair_back", "fabric_cream", -18.0, 0.0, 58.0, 100.0, 6.0, 36.0)
    bump("dining chairs")


def dining_table(f, lx, ly, z0, chairs=(180.0, 0.0)):
    f.cyl("dtab_top", "stonewhite", lx, ly, z0 + 72.0, z0 + 78.0, 62.0)
    f.cyl("dtab_post", "darkmetal", lx, ly, z0, z0 + 72.0, 5.0)
    f.cyl("dtab_foot", "darkmetal", lx, ly, z0, z0 + 6.0, 30.0)
    f.cyl("dtab_candle", "bulb_warm", lx, ly, z0 + 78.0, z0 + 92.0, 3.0)
    for a in chairs:
        cx, cy = rel(lx, ly, a, 108.0, 0.0)
        dining_chair(f, cx, cy, z0, a + 180.0)
    bump("dining tables")


def build_lodge(f, rng):
    """The lodge bar on its raised deck in the south-east corner, looking over the runout."""
    deck_top = FLOOR_TOP + 48.0                       # 66
    # deck and paved top
    f.box("lodge_deck", "stone", 3100.0, -1830.0, FLOOR_TOP, deck_top - 6.0, 1100.0, 900.0)
    f.box("lodge_decktop", "pave", 3100.0, -1830.0, deck_top - 6.0, deck_top, 1060.0, 860.0)
    # shell: south/east/west walls, glass north front with a centre door, overhanging roof
    wall_top = deck_top + 330.0
    f.box("lodge_wall_s", "concrete", 3160.0, -2265.0, deck_top, wall_top, 880.0, 30.0)
    f.box("lodge_wall_e", "concrete", 3585.0, -2030.0, deck_top, wall_top, 30.0, 500.0)
    f.box("lodge_wall_w", "concrete", 2735.0, -2030.0, deck_top, wall_top, 30.0, 500.0)
    for xc in (2885.0, 3435.0):
        f.box("lodge_glass", "lobbyglass", xc, -1796.0, deck_top + 6.0, wall_top - 30.0, 330.0, 4.0)
    for mx in (2726.0, 3056.0, 3264.0, 3594.0):
        f.box("lodge_mullion", "darkmetal", mx, -1798.0, deck_top, wall_top, 18.0, 18.0)
    f.box("lodge_kick", "darkmetal", 3160.0, -1798.0, deck_top, deck_top + 30.0, 880.0, 14.0)
    for s in (1.0, -1.0):                              # glass doors, closed, at the centre opening
        f.box("lodge_door", "glass", 3160.0 + s * 104.0, -1796.0, deck_top + 4.0, deck_top + 292.0, 196.0, 4.0)
        f.cyl("lodge_handle", "steel", 3160.0 + s * 22.0, -1790.0, deck_top + 150.0, deck_top + 250.0, 3.0)
    f.box("lodge_roof", "darkmetal", 3160.0, -2030.0, wall_top, wall_top + 70.0, 980.0, 600.0)
    f.box("lodge_roof_glow", "glow_warm", 3160.0, -1742.0, wall_top - 10.0, wall_top, 900.0, 8.0)
    f.text("sign_lodge", LODGE_NAME, 3160.0, -1722.0, wall_top + 35.0, 60.0, (255, 205, 150), yaw=90.0)
    bump("lodge shell")
    # interior: rug, bar with stools, back bar of bottles, pendants
    f.box("lodge_rug", "fabric_navy", 3160.0, -2050.0, deck_top, deck_top + 4.0, 700.0, 380.0)
    f.box("bar_body", "black", 3180.0, -2195.0, deck_top, deck_top + 110.0, 760.0, 70.0)
    f.box("bar_top", "stonewhite", 3180.0, -2195.0, deck_top + 110.0, deck_top + 120.0, 800.0, 96.0)
    f.box("bar_footrail", "steel", 3180.0, -2156.0, deck_top + 88.0, deck_top + 96.0, 760.0, 8.0)
    f.box("bar_glow", "glow_warm", 3180.0, -2149.0, deck_top + 112.0, deck_top + 118.0, 760.0, 4.0)
    for k in range(5):
        sx0 = 2960.0 + k * 110.0
        f.cyl("stool_base", "darkmetal", sx0, -2080.0, deck_top, deck_top + 8.0, 26.0)
        f.cyl("stool_post", "darkmetal", sx0, -2080.0, deck_top + 6.0, deck_top + 96.0, 6.0)
        f.cyl("stool_seat", "fabric_cream", sx0, -2080.0, deck_top + 96.0, deck_top + 112.0, 34.0)
    for shz in (deck_top + 214.0, deck_top + 286.0):   # back-bar shelves with bottles
        f.box("backbar_shelf", "darkmetal", 3180.0, -2236.0, shz, shz + 8.0, 760.0, 34.0)
        for k in range(9):
            bx0 = 2840.0 + k * 85.0 + (30.0 if shz > deck_top + 250.0 else 0.0)
            f.cyl("bottle", "bottle", bx0, -2236.0, shz + 8.0, shz + 76.0, 15.0)
    f.box("backbar_glow", "glow_warm", 3180.0, -2224.0, deck_top + 280.0, deck_top + 286.0, 760.0, 4.0)
    for px in (2980.0, 3180.0, 3380.0):
        f.cyl("pendant_rod", "black", px, -2150.0, deck_top + 262.0, wall_top, 2.5)
        f.cyl("pendant_shade", "bulb_warm", px, -2150.0, deck_top + 238.0, deck_top + 264.0, 26.0)
    bump("bar pieces")
    # fireplace in the west wall: stone breast, dark opening, logs and flames
    f.box("fire_breast", "stone", 2780.0, -2030.0, deck_top, deck_top + 224.0, 60.0, 300.0)
    f.box("fire_mantel", "stonewhite", 2786.0, -2030.0, deck_top + 224.0, deck_top + 238.0, 84.0, 340.0)
    f.box("fire_opening", "black", 2806.0, -2030.0, deck_top + 10.0, deck_top + 128.0, 14.0, 180.0)
    for s in (1.0, -1.0):
        f.boxc("fire_log", "darkmetal", 2812.0, -2030.0 + s * 18.0, deck_top + 26.0, 26.0, 130.0, 20.0,
               yaw=s * 24.0)
    for (fy, fh, fr, mk) in ((-38.0, 84.0, 26.0, "bulb_amber"), (0.0, 110.0, 32.0, "bulb_warm"),
                             (38.0, 66.0, 22.0, "bulb_amber")):
        f.ell("fire_flame", mk, 2820.0, -2030.0 + fy, deck_top + 40.0 + fh / 2.0, fr, fr, fh / 2.0)
    f.light("fire_light", 2920.0, -2030.0, deck_top + 170.0, 40.0, 800.0, (255, 150, 80))
    bump("fireplace")
    # seating groups: a sofa facing the glass, a dining table, a coffee table
    sofa(f, 2950.0, -1980.0, deck_top, 0.0)
    f.box("ctab_top", "stonewhite", 2950.0, -1850.0, deck_top + 36.0, deck_top + 42.0, 130.0, 65.0)
    for sx in (-52.0, 52.0):
        for sy in (-22.0, 22.0):
            f.box("ctab_leg", "darkmetal", 2950.0 + sx, -1850.0 + sy, deck_top, deck_top + 36.0, 6.0, 6.0)
    dining_table(f, 3450.0, -1920.0, deck_top, chairs=(270.0, 90.0))
    f.light("lodge_light", 3160.0, -2030.0, deck_top + 260.0, 55.0, 1500.0, (255, 205, 150))
    # terrace (north of the front): tables with parasols, a fire pit, a glass-edge rail
    dining_table(f, 2820.0, -1560.0, deck_top, chairs=(180.0, 0.0))
    for (px, py) in ((2820.0, -1560.0), (3220.0, -1540.0)):
        f.cyl("parasol_pole", "darkmetal", px, py, deck_top, deck_top + 240.0, 4.0)
        f.ell("parasol_top", "fabric_cream", px, py, deck_top + 248.0, 165.0, 165.0, 42.0)
    dining_table(f, 3220.0, -1540.0, deck_top, chairs=(180.0, 0.0))
    # fire pit at the terrace's east end
    f.cyl("terrace_pit", "stone", 3500.0, -1520.0, deck_top, deck_top + 38.0, 105.0)
    f.cyl("terrace_bowl", "black", 3500.0, -1520.0, deck_top + 30.0, deck_top + 48.0, 88.0)
    for k in range(3):
        fx, fy = rel(3500.0, -1520.0, 30.0 + k * 120.0, 24.0, 0.0)
        f.ell("terrace_flame", "bulb_amber" if k < 2 else "bulb_warm", fx, fy,
              deck_top + 66.0, 20.0, 20.0, 30.0)
    f.light("terrace_fire", 3500.0, -1520.0, deck_top + 180.0, 30.0, 700.0, (255, 150, 80))
    rail_run(f, (2580.0, -1410.0), (3630.0, -1410.0), deck_top)
    bump("lodge terrace")


def build_lockers(f, rng):
    """Ski lockers and a bench along the south wall, and skis racked by the east door inside."""
    n = 10
    for k in range(n):
        lx = 1380.0 + k * 96.0
        f.box("locker", "darkmetal", lx, -2190.0, FLOOR_TOP, FLOOR_TOP + 205.0, 86.0, 48.0)
        f.box("locker_doorline", "steel", lx, -2164.0, FLOOR_TOP + 30.0, FLOOR_TOP + 175.0, 4.0, 4.0)
    f.box("locker_bench", "stonewhite", 1812.0, -2040.0, FLOOR_TOP + 38.0, FLOOR_TOP + 48.0, 900.0, 60.0)
    for px in (1420.0, 1812.0, 2204.0):
        f.box("locker_benchleg", "darkmetal", px, -2040.0, FLOOR_TOP, FLOOR_TOP + 38.0, 12.0, 50.0)
    bump("lockers", n)
    for k in range(4):
        ly = 700.0 + k * 110.0
        for s in (1.0, -1.0):
            f.beam("ski_pair", "line_blue" if s < 0 else "line_red",
                   (3590.0, ly + s * 22.0, FLOOR_TOP + 4.0), (3680.0, ly + s * 22.0, FLOOR_TOP + 176.0),
                   12.0, 4.0)
    bump("ski pairs", 8)


# ------------------------------------------------------------------ outside
def build_exterior(f, rng):
    """Canopy, forecourt, kiosk, HVAC, groomer, planters and pad lamps around the shed."""
    # entrance canopy on the east gable, posts on the pad
    f.box("canopy_slab", "darkmetal", 4025.0, 0.0, 472.0, 502.0, 760.0, 1900.0)
    f.box("canopy_glass", "glass", 4025.0, 0.0, 502.0, 508.0, 700.0, 1820.0)
    f.box("canopy_glow", "glow_warm", 4388.0, 0.0, 456.0, 468.0, 16.0, 1820.0)
    for py in (-820.0, 820.0):
        f.cyl("canopy_post", "darkmetal", 4320.0, py, 0.0, 472.0, 10.0)
        f.cyl("canopy_foot", "steel", 4320.0, py, 0.0, 14.0, 26.0)
    f.light("canopy_light", 4050.0, 0.0, 420.0, 45.0, 1400.0, (255, 205, 150))
    bump("entrance canopy")
    # entrance walk and bollards
    f.box("entrance_walk", "stonewhite", 4050.0, 0.0, 0.0, 6.0, 720.0, 640.0)
    for bx in (3820.0, 4050.0, 4280.0):
        for s in (1.0, -1.0):
            bollard(f, bx, s * 430.0, 0.0)
    palm_planter(f, rng, 4220.0, 1250.0, 0.0)
    palm_planter(f, rng, 4220.0, -1250.0, 0.0)
    # ticket kiosk on the forecourt's south side
    kf = f.sub(4120.0, -1750.0, 0.0)
    kf.box("kiosk_base", "concrete", 0.0, 0.0, 0.0, 108.0, 250.0, 250.0)
    kf.box("kiosk_glass", "lobbyglass", 0.0, 0.0, 108.0, 300.0, 230.0, 230.0)
    for mx in (-115.0, 115.0):
        for my in (-115.0, 115.0):
            kf.box("kiosk_post", "darkmetal", mx, my, 108.0, 312.0, 14.0, 14.0)
    kf.box("kiosk_roof", "darkmetal", 0.0, 0.0, 312.0, 372.0, 320.0, 320.0)
    kf.box("kiosk_counter", "stonewhite", 132.0, 0.0, 100.0, 112.0, 36.0, 230.0)
    kf.text("sign_tickets", "TICKETS", 168.0, 0.0, 342.0, 52.0, (255, 205, 150), yaw=0.0)
    bump("ticket kiosk")
    # HVAC units with louvres and square ducts to the north wall
    for ux in (-2000.0, 0.0, 2000.0):
        f.box("hvac_body", "concrete", ux, HW + 330.0, 0.0, 230.0, 440.0, 210.0)
        f.box("hvac_cap", "darkmetal", ux, HW + 330.0, 230.0, 246.0, 460.0, 230.0)
        f.cyl("hvac_fan", "black", ux, HW + 330.0, 246.0, 268.0, 72.0)
        for k in range(5):
            f.box("hvac_louvre", "darkmetal", ux, HW + 436.0, 30.0 + k * 38.0, 44.0 + k * 38.0, 360.0, 6.0)
        f.box("hvac_duct", "steel", ux, HW + 105.0, 120.0, 180.0, 90.0, 240.0)
    bump("hvac units", 3)
    # snow groomer parked by the east wall
    gf = f.sub(3980.0, -2550.0, -18.0)
    for s in (1.0, -1.0):
        gf.box("groomer_track", "black", 0.0, s * 135.0, 0.0, 92.0, 430.0, 78.0)
        gf.box("groomer_wheel", "darkmetal", -140.0, s * 176.0, 18.0, 74.0, 26.0, 6.0)
        gf.box("groomer_wheel", "darkmetal", 0.0, s * 176.0, 18.0, 74.0, 26.0, 6.0)
        gf.box("groomer_wheel", "darkmetal", 140.0, s * 176.0, 18.0, 74.0, 26.0, 6.0)
    gf.box("groomer_hull", "stonewhite", -10.0, 0.0, 92.0, 196.0, 400.0, 330.0)
    gf.box("groomer_stripe", "line_blue", -10.0, 166.0, 140.0, 164.0, 380.0, 4.0)
    gf.box("groomer_stripe", "line_blue", -10.0, -166.0, 140.0, 164.0, 380.0, 4.0)
    gf.box("groomer_cab", "glass", 120.0, 0.0, 196.0, 330.0, 170.0, 280.0)
    gf.box("groomer_cabframe", "darkmetal", 120.0, 0.0, 330.0, 348.0, 190.0, 300.0)
    for s in (1.0, -1.0):
        gf.box("groomer_light", "glow_white", 208.0, s * 90.0, 150.0, 176.0, 6.0, 44.0)
    gf.cyl("groomer_beacon", "bulb_amber", 60.0, 0.0, 348.0, 376.0, 14.0)
    gf.cyl("groomer_exhaust", "darkmetal", -170.0, -110.0, 196.0, 320.0, 11.0)
    for s in (1.0, -1.0):
        gf.beam("groomer_pusharm", "darkmetal", (185.0, s * 120.0, 70.0), (252.0, s * 120.0, 58.0), 14.0, 14.0)
    blade = gf.sub(258.0, 0.0, 0.0)
    blade.boxc("groomer_blade", "line_blue", 0.0, 0.0, 46.0, 16.0, 470.0, 92.0, pitch=18.0)
    bump("snow groomer")
    # planters with snow-capped shrubs along the south wall and pad corners
    for px in (-2000.0, 0.0, 2000.0):
        planter_shrubs(f, rng, px, -(HW + 420.0), 0.0, 980.0, 460.0)
    planter_shrubs(f, rng, -4100.0, HW + 420.0, 0.0, 980.0, 460.0)
    planter_shrubs(f, rng, -4100.0, -(HW + 420.0), 0.0, 980.0, 460.0)
    # pad corner lamp posts (emissive heads; no light actors spent here)
    for (px, py) in ((-4200.0, 2950.0), (4200.0, 2950.0), (-4200.0, -2950.0), (4200.0, -2950.0)):
        f.box("padlamp_base", "concrete", px, py, -2.0, 30.0, 90.0, 90.0)
        f.cyl("padlamp_pole", "darkmetal", px, py, 28.0, 880.0, 15.0)
        f.box("padlamp_arm", "darkmetal", px, py + (120.0 if py < 0 else -120.0), 856.0, 880.0, 20.0, 260.0)
        f.box("padlamp_head", "glow_white", px, py + (235.0 if py < 0 else -235.0), 838.0, 856.0, 44.0, 110.0)
    bump("pad lamps", 4)


def build_dome(b, cx, cy, gz, foot, rng):
    """Everything, in one frame at the pad centre (oz = pad top)."""
    f = Frame(b, cx, cy, gz, 0.0)
    build_pad(f, foot)
    build_shell(f, rng)
    build_slope(f, rng)
    build_top(f, rng)
    build_lift(f, rng)
    build_park(f, rng)
    build_lodge(f, rng)
    build_lockers(f, rng)
    build_exterior(f, rng)
    # cool interior light under the ridge (emissive strip plus a few shadowless points)
    for lx in (-2800.0, -1400.0, 0.0, 1400.0, 2800.0):
        f.box("ridge_strip", "glow_cool", lx, 0.0, 2620.0, 2632.0, 900.0, 30.0)
        f.cyl("ridge_rod", "darkmetal", lx, 0.0, 2632.0, 2740.0, 3.0)
    for lx in (-2100.0, 0.0, 2100.0):
        f.light("dome_light", lx, 0.0, 2400.0, 110.0, 4200.0, (208, 226, 255))
    bump("ridge light strips", 5)


def try_block(b, clear, block, rng):
    """Try the block's centre as the snow dome site. Returns the pad centre or None."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    gx, gd = hw + 100.0, hd + 100.0    # clearance box: the pad plus 1 m, still inside the block
    if (cx - gx < x0 or cx + gx > x1 or cy - gd < y0 or cy + gd > y1):
        log(f"skip {block}: an 88 x 64 m pad does not fit inside the block with its margin")
        return None
    for qx, qy in ((cx - gx, cy - gd), (cx + gx, cy - gd), (cx - gx, cy + gd),
                   (cx + gx, cy + gd), (cx, cy)):
        if keepout(qx, qy):
            log(f"skip {block}: inside the River Walk keep-out")
            return None
    pts = [(cx - hw, cy - hd), (cx + hw, cy - hd), (cx - hw, cy + hd), (cx + hw, cy + hd),
           (cx, cy), (cx - hw, cy), (cx + hw, cy), (cx, cy - hd), (cx, cy + hd),
           (cx - hw / 2.0, cy - hd / 2.0), (cx + hw / 2.0, cy - hd / 2.0),
           (cx - hw / 2.0, cy + hd / 2.0), (cx + hw / 2.0, cy + hd / 2.0)]
    zs = []
    for (qx, qy) in pts:
        z = land(clear, qx, qy)
        if z is None:
            log(f"skip {block}: no land (water or nothing under it)")
            return None
        zs.append(z)
    if max(zs) - min(zs) > FLAT_TOL:
        log(f"skip {block}: ground varies {max(zs) - min(zs):.0f} cm over limit {FLAT_TOL:.0f}")
        return None
    gz = max(zs)                       # pad top: the highest traced ground, so nothing pokes through
    foot = min(zs) - 120.0             # plinth foundation below the lowest traced ground
    # Block interiors only: streets (asphalt) sit outside OP.block rects, so the pad stays off them.
    if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 2900.0,
                           what=f"snow dome {block} (Strip)"):
        return None
    local = Batch()
    snap = dict(COUNT)
    try:
        build_dome(local, cx, cy, gz, foot - gz, rng)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"snow dome FAILED on {block}, nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 2900.0)
    b.merge(local)
    log(f"built {DOME_NAME} on {block} (Strip) at ({cx:.0f}, {cy:.0f}, pad {gz:.0f})")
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
    built = None

    keep_out = set(DP.STRIP_ARENA_BLOCKS + [DP.STRIP_THEATER_BLOCK])
    try:
        blocks = [b for b in OP.district_blocks("south") if b not in keep_out]
    except Exception as e:  # noqa: BLE001
        log(f"skip Strip blocks: {e}")
        blocks = []
        SKIPPED.append("south (no blocks)")
    for block in sorted(blocks, key=OP.seed):
        rng = random.Random(OP.seed("psnox-" + block))
        at = try_block(batch, clear, block, rng)
        if at is not None:
            built = (block, at[0], at[1])
            break
        SKIPPED.append(f"{block} (no room)")
    if built is None:
        SKIPPED.append("Strip (nothing fitted)")

    batch.flush()
    if built is not None:
        log(f"snow dome built: 1 ({DOME_NAME} on {built[0]} at {built[1]:.0f}, {built[2]:.0f})")
    else:
        log("ERROR: no snow dome built; job 659 asks for one on the Strip "
            "(every Strip block was tried; see the skip lines above)")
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
