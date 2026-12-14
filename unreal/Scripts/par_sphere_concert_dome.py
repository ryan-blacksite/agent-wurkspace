"""par_sphere_concert_dome: Vegas-style sphere venue (job 1097 of the office swarm).

SWARM.md job row 1097, word for word:
"| 1097 | `par_sphere_concert_dome` | Vegas-style sphere venue: a giant glowing LED sphere
concert hall with a plaza bar ring around it | `pscdx_` | `City/Paradise/SphereVenue` |  |
open |"

Governing text: the Paradise hangout layer (Dec 13, Ryan: utopia, tons of places to hang out
like clubs and bars) — same add-only rules as jobs 630-669: this job's own `pscdx_` prefix and
folder, `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log
where that finds nothing, invented names, no people, no real brands, never Ryan's tower, clear
of every earlier job's pieces. Plus the City build-out rules (additions only, never move/hide/
delete anything built; destroy only this job's own `pscdx_` prefix at the start) and the Dec 13
utopia rule (a place to gather: the concert hall plus the plaza bar ring round it). Nothing is
hidden on this job.

What it builds (label prefix pscdx_, folder City/Paradise/SphereVenue; existing materials and
engine shapes only, no new assets, nothing hidden, nothing removed except its own prefix):
- ONE sphere venue ("NOVA ORB") on the first south-district (Strip) block that fits: an 80 x
  80 m stone pad centred in its 90 m block (so by construction off every street), on traced
  ground spreading at most 450 cm, checked clear with `city_clear.Clearance` over the whole
  pad up to the sphere top. A block that is built on, wet or too steep is logged and the next
  is tried; a venue that cannot be built is skipped whole, never half.
- A 32 m glowing LED sphere on a 26 m glass entrance drum: emissive sphere shell with three
  glowing LED bands, dark meridian ribs, a glass drum with mullions and a top ring beam, four
  glass entry doors under a steel-and-glass canopy, queue rails, ticket kiosks and a lit
  NOVA ORB sign on the drum.
- A plaza bar ring round the sphere: eight open bar pavilions on a round inlaid disc, each
  with a counter, stools, a back bar of lit bottles, a pergola roof with pendant bulbs and a
  name sign; cocktail tables with canopy discs between the bars; festoon light poles strung
  with glowing bulbs round the ring; planters, bollards, palms and corner lamps on the pad.
- Repeated parts are instanced (one ISM actor per part); point lights cast no shadows and are
  capped, the rest is emissive. No people, no real brands.

Run in the live editor (PC session only, after the Strip districts):
    py "Scripts/par_sphere_concert_dome.py"
Log: par_sphere_concert_dome.txt next to this script. Safe to re-run: it destroys every
pscdx_ actor first (after every reused asset path has been loaded, so a missing asset stops
the run before anything is destroyed) and then rebuilds the same venue on the same block.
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

P = "pscdx_"
FOLDER = "City/Paradise/SphereVenue"

PD = "/Game/Bay/ParkDetail/"
BAY = "/Game/Bay/"
PLZ = "/Game/City/Plazas/"
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
# Existing materials only, first choice first. All paths match the merged paradise scripts.
MATS = {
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
    "orb": [SG + "M_SGN_GlowCool"],
    "band_warm": [SG + "M_SGN_GlowWarm"],
    "band_white": [SG + "M_SGN_GlowWhite"],
    "band_red": [LX + "M_Lifex_AwningRed"],
    "band_blue": [BAY + "MI_Bay_GlassBlue"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "bottle": [SF + "M_SF_Bottle", SF + "M_SF_Glass"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy"],
    "fabric_cream": [LX + "M_Lifex_UmbCream"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
}
MESHES = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

VENUE_NAME = "NOVA ORB"
SITE_W, SITE_D = 8000.0, 8000.0   # paved pad, 80 x 80 m, centred in the 90 m block
FLAT_TOL = 450.0                  # max traced ground spread under the pad (cm)
WATER_TOL = 5.0
MAX_LIGHTS = 14

# The venue, local to the pad frame (origin at pad centre, oz = pad top).
R_ORB = 1600.0                    # LED sphere radius (32 m across)
DRUM_R = 1300.0                   # entrance drum radius
DRUM_H = 700.0                    # entrance drum height; sphere centre sits on top of it
ORB_ZC = DRUM_H + R_ORB           # sphere centre height above the pad
BAND_DZ = (-800.0, 0.0, 800.0)    # LED band heights relative to the sphere centre
RING_R = 2900.0                   # bar ring radius (bar fronts face the sphere)
N_BARS = 8
DISC_R = 3450.0                   # round inlaid plaza disc radius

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


NO_SHADOW = ("orb", "band_", "bulb", "glass", "bottle")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A venue builds into its own Batch, merged only
    when the whole venue succeeds.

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
    """Centre, yaw and pitch aiming a box's local +x from world point p0 to p1, plus its length."""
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
    bump("bollard lights")


def planter_shrubs(f, rng, lx, ly, z0, sx, sy, yaw=0.0):
    """A stone planter with soil and two clipped shrubs."""
    pf = f.sub(lx, ly, yaw, z0)
    pf.box("plant_wall", "planter", 0.0, 0.0, 0.0, 46.0, sx, sy)
    pf.box("plant_soil", "soil", 0.0, 0.0, 46.0, 52.0, sx - 24.0, sy - 24.0)
    for ox in (-sx / 4.0, sx / 4.0):
        wx, wy = pf.world(ox, rng.uniform(-20.0, 20.0))
        pf.b.mesh("plant_shrub", "shrub", wx, wy, pf.oz + 50.0 - 10.0, rng.uniform(0.0, 360.0),
                  rng.uniform(0.75, 0.9), mk=None)
    bump("planters")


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


def stool(f, lx, ly, z0, yaw=0.0):
    """A round bar stool: foot disc, pole and a padded-look seat."""
    f.cyl("stool_foot", "darkmetal", lx, ly, z0, z0 + 6.0, 20.0)
    f.cyl("stool_pole", "steel", lx, ly, z0, z0 + 72.0, 3.5)
    f.cyl("stool_seat", "black", lx, ly, z0 + 72.0, z0 + 84.0, 22.0)
    bump("stools")


def cocktail_table(f, rng, lx, ly, z0):
    """A tall round cocktail table with a glowing canopy disc over it."""
    f.cyl("ctable_foot", "darkmetal", lx, ly, z0, z0 + 5.0, 26.0)
    f.cyl("ctable_pole", "steel", lx, ly, z0, z0 + 105.0, 3.0)
    f.cyl("ctable_top", "stonewhite", lx, ly, z0 + 105.0, z0 + 111.0, 42.0)
    f.cyl("ctable_drink", "bottle", lx + rng.uniform(-18.0, 18.0), ly + rng.uniform(-18.0, 18.0),
          z0 + 111.0, z0 + 126.0, 4.5)
    # canopy disc on a taller pole behind the table edge
    f.cyl("ctable_mast", "darkmetal", lx, ly, z0, z0 + 250.0, 3.5)
    f.cyl("ctable_canopy", "fabric_navy", lx, ly, z0 + 244.0, z0 + 252.0, 110.0)
    f.cyl("ctable_canopy_glow", "bulb_warm", lx, ly, z0 + 236.0, z0 + 242.0, 100.0)
    bump("cocktail tables")


# ------------------------------------------------------------------ the pad and the sphere
def build_pad(f, foot):
    """The stone plinth pad the venue stands on: body from below the lowest traced ground to a
    pale paver top (the frame origin), with a proud white coping edge and a round inlaid disc
    for the bar ring (its top 14 cm above the pad so the two faces never flicker)."""
    f.box("pad_body", "stone", 0.0, 0.0, foot, -14.0, SITE_W, SITE_D)
    f.box("pad_top", "pave", 0.0, 0.0, -14.0, 0.0, SITE_W - 40.0, SITE_D - 40.0)
    f.box("pad_coping", "stonewhite", 0.0, 0.0, 0.0, 10.0, SITE_W, SITE_D)
    f.box("pad_coping_in", "pave", 0.0, 0.0, 10.0, 12.0, SITE_W - 60.0, SITE_D - 60.0)
    f.cyl("disc_body", "concrete", 0.0, 0.0, 0.0, 14.0, DISC_R)
    f.cyl("disc_ring", "band_warm", 0.0, 0.0, 14.0, 18.0, DISC_R)
    f.cyl("disc_ring_gap", "concrete", 0.0, 0.0, 18.0, 20.0, DISC_R - 120.0)
    f.cyl("disc_centre", "stonewhite", 0.0, 0.0, 20.0, 22.0, DRUM_R + 260.0)
    bump("pad and disc")


def band_radius(dz):
    """Sphere cross-section radius at dz above the sphere centre."""
    return math.sqrt(max(R_ORB * R_ORB - dz * dz, 0.0))


def build_sphere(f, rng):
    """The glowing LED sphere on its entrance drum: emissive shell, three LED bands, dark
    meridian ribs, glass drum with mullions, top ring beam and a glowing base slot."""
    # drum: dark plinth slot, glass wall, mullions, top ring beam the sphere sits in
    f.cyl("drum_slot", "band_blue", 0.0, 0.0, 14.0, 60.0, DRUM_R + 60.0)
    f.cyl("drum_glass", "lobbyglass", 0.0, 0.0, 60.0, DRUM_H, DRUM_R)
    n_mull = 20
    for k in range(n_mull):
        a = 360.0 * k / n_mull
        r = math.radians(a)
        f.box("drum_mull", "darkmetal", math.cos(r) * DRUM_R, math.sin(r) * DRUM_R,
              60.0, DRUM_H, 18.0, 18.0, yaw=-a)
    f.cyl("drum_ring", "darkmetal", 0.0, 0.0, DRUM_H - 40.0, DRUM_H + 30.0, DRUM_R + 40.0)
    f.cyl("drum_ring_glow", "band_warm", 0.0, 0.0, DRUM_H + 30.0, DRUM_H + 52.0, DRUM_R + 44.0)
    # the sphere shell itself
    f.ell("orb_shell", "orb", 0.0, 0.0, ORB_ZC, R_ORB, R_ORB, R_ORB)
    # LED bands: flat glowing discs slightly proud of the shell at three heights
    band_mats = ("band_warm", "band_white", "band_blue")
    for dz, mk in zip(BAND_DZ, band_mats):
        rb = band_radius(dz) + 26.0
        f.cyl("orb_band", mk, 0.0, 0.0, ORB_ZC + dz - 35.0, ORB_ZC + dz + 35.0, rb)
    # meridian ribs: 12 arcs of short dark bars over the shell from base to crown
    n_ribs, n_seg = 12, 12
    for k in range(n_ribs):
        a = math.radians(360.0 * k / n_ribs + rng.uniform(-2.0, 2.0))
        pts = []
        for s in range(n_seg + 1):
            t = math.pi * (0.06 + 0.88 * s / n_seg)   # stay clear of the drum seat and the crown
            rr = (R_ORB + 30.0) * math.sin(t)
            pts.append((rr * math.cos(a), rr * math.sin(a), ORB_ZC + (R_ORB + 30.0) * math.cos(t)))
        for p, q in zip(pts, pts[1:]):
            wx0, wy0, wz0, yaw0, pitch0, ln0 = aim(f.pt(*p), f.pt(*q))
            f.b.box("orb_rib", "darkmetal", wx0, wy0, wz0, ln0 + 8.0, 22.0, 22.0, yaw0, pitch0)
    # crown cap and beacon
    f.ell("orb_crown", "darkmetal", 0.0, 0.0, ORB_ZC + R_ORB - 40.0, 220.0, 220.0, 130.0)
    f.cyl("orb_beacon", "band_red", 0.0, 0.0, ORB_ZC + R_ORB + 60.0, ORB_ZC + R_ORB + 150.0, 26.0)
    bump("sphere and drum")


def build_entrance(f, rng):
    """The east face of the drum: four glass doors, a canopy, queue rails, ticket kiosks and
    the venue sign."""
    e = f.sub(DRUM_R, 0.0, 0.0, 0.0)   # frame at the drum's east point, facing +x
    # dark lobby recess behind the glass with a warm glowing back wall
    e.box("lobby_recess", "black", -160.0, 0.0, 22.0, DRUM_H - 60.0, 320.0, 1500.0)
    e.box("lobby_glow", "bulb_warm", -300.0, 0.0, 30.0, DRUM_H - 120.0, 20.0, 1200.0)
    for ly in (-540.0, -180.0, 180.0, 540.0):
        e.box("door_frame", "darkmetal", 10.0, ly, 22.0, 420.0, 40.0, 300.0)
        e.box("door_glass", "glass", 10.0, ly, 32.0, 410.0, 12.0, 264.0)
        e.box("door_handle", "brass", 34.0, ly - 60.0, 150.0, 260.0, 8.0, 8.0)
    # canopy on two steel arms with a glowing front band
    for ly in (-760.0, 760.0):
        e.beam("canopy_arm", "steel", (0.0, ly, 470.0), (560.0, ly, 560.0), 14.0, 14.0)
        e.cyl("canopy_post", "steel", 560.0, ly, 14.0, 560.0, 9.0)
    e.box("canopy_roof", "darkmetal", 300.0, 0.0, 560.0, 590.0, 640.0, 1700.0)
    e.box("canopy_glow", "band_white", 300.0, 0.0, 530.0, 560.0, 600.0, 1660.0)
    e.text("sign_venue", VENUE_NAME, 30.0, 0.0, 500.0, 170.0, (140, 220, 255), yaw=0.0)
    e.text("sign_hall", "CONCERT HALL", 630.0, 0.0, 470.0, 110.0, (255, 205, 150), yaw=0.0)
    # queue rails fanning out from the doors
    for ly in (-450.0, 0.0, 450.0):
        rail_run(e, (700.0, ly - 130.0), (2100.0, ly - 130.0), 14.0)
        rail_run(e, (700.0, ly + 130.0), (2100.0, ly + 130.0), 14.0)
    # two ticket kiosks flanking the queue
    for ly in (-1150.0, 1150.0):
        k = e.sub(1500.0, ly, 0.0, 14.0)
        k.box("kiosk_body", "stonewhite", 0.0, 0.0, 0.0, 260.0, 220.0, 220.0)
        k.box("kiosk_glass", "glass", 0.0, 0.0, 130.0, 260.0, 240.0, 240.0)
        k.box("kiosk_roof", "darkmetal", 0.0, 0.0, 260.0, 286.0, 280.0, 280.0)
        k.box("kiosk_glow", "band_warm", 0.0, 0.0, 238.0, 260.0, 244.0, 244.0)
        k.text("sign_kiosk", "TICKETS", 0.0, 0.0, 330.0, 64.0, (255, 220, 170))
    bump("entrance")


# ------------------------------------------------------------------ the plaza bar ring
BAR_NAMES = ("NEON", "VELVET", "MIRAGE", "HALO", "COMET", "OPAL", "VOLT", "LUNA")


def build_bar(f, rng, ang, name):
    """One open bar pavilion on the ring: floor slab, counter with stools, back bar of lit
    bottles, pergola roof with pendant bulbs, a name sign and a cocktail table alongside."""
    r = math.radians(ang)
    cx, cy = math.cos(r) * RING_R, math.sin(r) * RING_R
    yaw = ang + 180.0               # bar front faces the sphere (local +x points outward)
    b = f.sub(cx, cy, yaw, 22.0)    # stand on the inlaid disc (top at 22)
    # floor slab with a glowing front edge
    b.box("bar_floor", "stone", 0.0, 0.0, 0.0, 24.0, 760.0, 520.0)
    b.box("bar_floor_glow", "band_warm", 330.0, 0.0, 0.0, 24.0, 30.0, 520.0)
    # counter with a pale top, six stools in front of it (facing the bar, backs to the orb)
    b.box("bar_counter", "darkmetal", 60.0, 0.0, 24.0, 134.0, 120.0, 460.0)
    b.box("bar_counter_top", "stonewhite", 60.0, 0.0, 134.0, 142.0, 150.0, 490.0)
    b.box("bar_counter_glow", "bulb_amber", 60.0, 0.0, 100.0, 120.0, 124.0, 440.0)
    for i in range(6):
        ly = -190.0 + i * 76.0
        stool(b, -110.0, ly, 24.0)
    # back bar: shelf wall with three rows of lit bottles
    b.box("bar_back", "black", 300.0, 0.0, 24.0, 300.0, 40.0, 460.0)
    for rz in (120.0, 180.0, 240.0):
        b.box("bar_shelf", "darkmetal", 276.0, 0.0, rz, rz + 8.0, 48.0, 440.0)
        for i in range(9):
            ly = -200.0 + i * 50.0 + rng.uniform(-6.0, 6.0)
            b.box("bar_bottle", "bottle", 276.0, ly, rz + 8.0, rz + 34.0, 12.0, 12.0)
    # pergola roof: four posts, slats, hanging pendant bulbs
    for px, py in ((-330.0, -230.0), (-330.0, 230.0), (330.0, -230.0), (330.0, 230.0)):
        b.box("bar_post", "darkmetal", px, py, 24.0, 330.0, 22.0, 22.0)
    b.box("bar_beam_f", "darkmetal", -330.0, 0.0, 330.0, 354.0, 26.0, 520.0)
    b.box("bar_beam_b", "darkmetal", 330.0, 0.0, 330.0, 354.0, 26.0, 520.0)
    for i in range(9):
        lx = -330.0 + i * 82.5
        b.box("bar_slat", "steel", lx, 0.0, 354.0, 366.0, 30.0, 520.0)
    for i in range(5):
        lx = -260.0 + i * 130.0
        b.cyl("bar_pendant_wire", "black", lx, 0.0, 300.0, 354.0, 1.5)
        b.ell("bar_pendant", "bulb_warm", lx, 0.0, 282.0, 11.0, 11.0, 14.0)
    b.text("sign_bar", name + " BAR", -345.0, 0.0, 400.0, 72.0, (255, 220, 170), yaw=0.0)
    # a cocktail table to one side of the pavilion (b already stands on the disc)
    cocktail_table(b, rng, 120.0, 420.0, 0.0)
    bump("bars")


def build_ring(f, rng):
    """The eight bars, festoon light poles strung with bulbs between them, and tables."""
    for k in range(N_BARS):
        build_bar(f, rng, 360.0 * k / N_BARS + 22.5, BAR_NAMES[k])
    # festoon poles halfway between neighbouring bars, catenary bulb strings between poles
    pole_pts = []
    for k in range(N_BARS):
        a = math.radians(360.0 * k / N_BARS + 22.5 + 360.0 / N_BARS / 2.0)
        px, py = math.cos(a) * (RING_R + 150.0), math.sin(a) * (RING_R + 150.0)
        pole_pts.append((px, py))
        f.cyl("fest_pole", "darkmetal", px, py, 22.0, 472.0, 7.0)
        f.ell("fest_pole_cap", "bulb_amber", px, py, 480.0, 12.0, 12.0, 14.0)
    for (ax, ay), (bx, by) in zip(pole_pts, pole_pts[1:] + pole_pts[:1]):
        n = 9
        for i in range(1, n):
            t = i / n
            sag = math.sin(math.pi * t) * 70.0
            f.ell("fest_bulb", "bulb_warm", ax + (bx - ax) * t, ay + (by - ay) * t,
                  472.0 - sag, 9.0, 9.0, 11.0)
    f.light("ring_light_e", RING_R, 0.0, 500.0, 60.0, 2600.0, (255, 210, 160))
    f.light("ring_light_w", -RING_R, 0.0, 500.0, 60.0, 2600.0, (255, 210, 160))
    bump("festoon ring")


def build_exterior(f, rng):
    """Pad corners and edges: palms, planters, bollards, corner lamps and two more tables."""
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            lx, ly = sx * (SITE_W / 2.0 - 700.0), sy * (SITE_D / 2.0 - 700.0)
            f.cyl("corner_ring", "planter", lx, ly, 0.0, 34.0, 260.0)
            f.cyl("corner_soil", "soil", lx, ly, 34.0, 42.0, 242.0)
            wx, wy = f.world(lx, ly)
            f.b.mesh("corner_palm", "palm", wx, wy, f.oz + 38.0, rng.uniform(0.0, 360.0),
                     rng.uniform(1.0, 1.25), mk=None)
            f.cyl("corner_pole", "darkmetal", lx + sx * 420.0, ly, 0.0, 620.0, 12.0)
            f.box("corner_head", "band_white", lx + sx * 420.0, ly, 600.0, 620.0, 40.0, 90.0)
    for lx in (-2600.0, -1300.0, 1300.0, 2600.0):
        for ly in (-1.0, 1.0):
            bollard(f, lx, ly * (SITE_D / 2.0 - 400.0), 0.0)
    for lx in (-3200.0, 0.0, 3200.0):
        planter_shrubs(f, rng, lx, SITE_D / 2.0 - 900.0, 0.0, 420.0, 180.0)
        planter_shrubs(f, rng, lx, -SITE_D / 2.0 + 900.0, 0.0, 420.0, 180.0)
    cocktail_table(f, rng, -2400.0, 2400.0, 22.0)
    cocktail_table(f, rng, 2400.0, -2400.0, 22.0)
    f.light("pad_light_n", 0.0, 2600.0, 500.0, 60.0, 2600.0, (255, 220, 180))
    f.light("pad_light_s", 0.0, -2600.0, 500.0, 60.0, 2600.0, (255, 220, 180))
    bump("exterior")


def build_venue(b, cx, cy, gz, foot, rng):
    """Everything, in one frame at the pad centre (oz = pad top)."""
    f = Frame(b, cx, cy, gz, 0.0)
    build_pad(f, foot)
    build_sphere(f, rng)
    build_entrance(f, rng)
    build_ring(f, rng)
    build_exterior(f, rng)
    # cool uplight on the sphere plus a warm wash over the entrance court
    for lx in (-900.0, 900.0):
        f.light("orb_uplight", lx, -1100.0, 120.0, 90.0, 3200.0, (150, 200, 255))
    f.light("court_light", 1900.0, 0.0, 700.0, 80.0, 2600.0, (255, 205, 150))
    bump("venue lights", 3)


def try_block(b, clear, block, rng):
    """Try the block's centre as the sphere venue site. Returns the pad centre or None."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    gx, gd = hw + 100.0, hd + 100.0    # clearance box: the pad plus 1 m, still inside the block
    if (cx - gx < x0 or cx + gx > x1 or cy - gd < y0 or cy + gd > y1):
        log(f"skip {block}: an 80 x 80 m pad does not fit inside the block with its margin")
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
    if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 4300.0,
                           what=f"sphere venue {block} (Strip)"):
        return None
    local = Batch()
    snap = dict(COUNT)
    try:
        build_venue(local, cx, cy, gz, foot - gz, rng)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"sphere venue FAILED on {block}, nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 4300.0)
    b.merge(local)
    log(f"built {VENUE_NAME} on {block} (Strip) at ({cx:.0f}, {cy:.0f}, pad {gz:.0f})")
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
        rng = random.Random(OP.seed("pscdx-" + block))
        at = try_block(batch, clear, block, rng)
        if at is not None:
            built = (block, at[0], at[1])
            break
        SKIPPED.append(f"{block} (no room)")
    if built is None:
        SKIPPED.append("Strip (nothing fitted)")

    batch.flush()
    if built is not None:
        log(f"sphere venue built: 1 ({VENUE_NAME} on {built[0]} at {built[1]:.0f}, {built[2]:.0f})")
    else:
        log("ERROR: no sphere venue built; job 1097 asks for one on the Strip "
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
