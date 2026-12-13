"""par_dune_buggy_park: Rideable dune park on the desert edge (job 834 of the office swarm).

SWARM.md job row 834, word for word:
"| 834 | `par_dune_buggy_park` | Rideable dune park on the desert edge: a sand track loop for
dune buggies, a lookout bar, shade sails (rideable) | `pdbpx_` |
`City/Paradise/DuneBuggyPark` |  | open |"

Governing section (SWARM.md, "Passes on 752-789 and paradise layer 8 (797-837, Dec 13)"),
word for word (the part that binds this job): "818-837 are add-only hangouts for every
family, with the same rules as 739-758: own prefix and folder, `city_clear.Clearance`
before every piece, stand on `clear.ground(x, y)`, skip and log where that finds nothing,
invented names, no people, no real brands, no browns on furniture, never Ryan's tower,
clear of every earlier job's pieces. The rideable ones (819 wave rider park, 821 sky trams,
826 resort river rapids, 834 dune buggy park) must be usable by the user. Anything in the
bay stays clear of every boat lane. Every RULES.md pass holds. No final pass."

Ryan's utopia rule (top of SWARM.md): the city is a utopia loaded with places to hang out
("tons of places to hang out like clubs, bars, pubs, lounges rooftop views ... cafes,
plazas with seating" ... "just add that stuff in everywhere"). The lookout bar deck and
the spectator court are that hangout layer on this job.

What it builds (label prefix pdbpx_, folder City/Paradise/DuneBuggyPark; existing materials
and engine shapes only, no new assets, nothing hidden, nothing removed except its own
prefix):
- One dune buggy park on the first fitting outer-edge ring 3 block tried in order
  (A-S10, E-S10, D-S9, C-S9, B-S9, A-S9, K-S9, J-S9, I-S10, H-S10, J-S10, D-S10, K-S10,
  K-N9: the dry southern and western edges of the city, the desert edge). A 74 x 62 m
  site centred in its 90 m block (the sand apron stops 4 m inside the block line, so by
  construction off the avenues and cross streets, which run between blocks), traced dry
  ground everywhere under it (spread at most 300 cm), clear of every existing building
  with `city_clear.Clearance`, and clear of the River Walk keep-out. A block with no
  land, water under it, or too much slope is logged and the next is tried. Nothing is
  built if no block clears.
- A sand loop (about 144 m a lap): two straights joined by two banked berm caps, a darker
  worn riding line, a whoops section on the north straight, a tabletop jump on the south
  straight, tyre-stack course markers and pennant flags, a chequered start line and a
  start arch signed "DUNE RUNNER PARK". The loop is continuous end to end over its own
  sand pad, wide enough (6.4 m) to drive: that is the rideable handover for this job --
  a vehicle loop the user drives, not a slide centreline for job 290's ride system (the
  go-kart precedent, job 388, hands over the same way). Eight parked buggies: one on the
  start line, one on the north straight, one in the pit lane and five in the marked
  staging row. No driver (no people).
- A pit lane south of the home straight with angled entry and exit tapers, a low pit
  wall with gaps at the tapers, painted staging bays, and an open-front rental hut
  ("BUGGY RENTAL") with a counter, tool board, fuel drums and spare tyre stacks.
- The lookout bar ("OVERLOOK BAR") north of the track: a raised stone deck on piers
  overlooking the whole loop, glass rails, a back bar with lit bottles and stools,
  lounge sofas, dining tables, two butterfly shade sails, palms in planters and a
  stair down its east side to a paved landing.
- A spectator court south-east with benches facing the track under a shade sail, an
  info board and a bin; a perimeter fence with a south gate (lit pylon name), a ticket
  kiosk, walkways, four floodlight poles, dune mounds in the infield, sparse desert
  planting (palms in planters, dry shrubs). Warm night light capped, the rest emissive.
  No people, no real brands, invented names only. Sand and soil are the track ground
  itself (the bike-park precedent); every built structure is white, grey, black, glass
  or a bright vehicle paint.

Safety: the ONLY actors ever destroyed are pdbpx_ from a previous run of this script,
and that happens only after every reused asset path has loaded (a missing asset stops
the run first). Nothing existing is moved, hidden, re-materialled or deleted; nothing
is hidden by this job. Every spot passes `city_clear.Clearance.is_clear` before it is
built, and the whole claimed site is claimed after building.

Run in the live editor (PC session only):
    py "Scripts/par_dune_buggy_park.py"
Log: par_dune_buggy_park.txt next to this script. Never saves. Safe to re-run
(destroys only pdbpx_* first). Units are centimetres, z is up.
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

P = "pdbpx_"
FOLDER = "City/Paradise/DuneBuggyPark"

PD = "/Game/Bay/ParkDetail/"
BAY = "/Game/Bay/"
PLZ = "/Game/City/Plazas/"
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
GD = "/Game/City/Grid/"
TR = "/Game/City/Traffic/"
# Existing materials only, first choice first. All paths verified in unreal/Content.
MATS = {
    "sand": [BAY + "M_Bay_Sand", SF + "MI/MI_SF_Sand"],
    "sand_track": [LX + "M_Lifex_Soil", GD + "MI_Grid_Soil"],
    "soil": [PLZ + "M_PLZ_Soil", GD + "MI_Grid_Soil"],
    "pave": [PD + "MI_ParkX_Pave"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "stone": [PLZ + "M_PLZ_Stone"],
    "stonewhite": [BAY + "MI_Bay_StoneWhite", PLZ + "M_PLZ_White"],
    "white": [PLZ + "M_PLZ_White"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "black": [LX + "M_Lifex_Black"],
    "darkmetal": [PLZ + "M_PLZ_DarkMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel"],
    "chrome": [TR + "M_Traf_Chrome"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass"],
    "bottle": [SF + "M_SF_Bottle"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "glow_warm": [SG + "M_SGN_GlowWarm"],
    "glow_white": [SG + "M_SGN_GlowWhite"],
    "paint": [GD + "MI_Grid_PaintWhite"],
    "fabric_cream": [LX + "M_Lifex_UmbCream"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy"],
    "fabric_sage": [LX + "M_Lifex_UmbSage"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "bloom": [PD + "M_ParkX_Bloom"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
    "buggy_blue": [TR + "M_Traf_Paint_blue"],
    "buggy_red": [TR + "M_Traf_Paint_red"],
    "buggy_green": [TR + "M_Traf_Paint_green"],
    "buggy_orange": [TR + "M_Traf_Paint_arancio"],
    "buggy_white": [TR + "M_Traf_Paint_white"],
    "buggy_graphite": [TR + "M_Traf_Paint_graphite"],
    "buggy_navy": [TR + "M_Traf_Paint_navy"],
    "tyre": [TR + "M_Traf_Paint_black"],
    "hub": [TR + "M_Traf_Chrome", TR + "M_Traf_Paint_argento"],
}
MESHES = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

TRACK_NAME = "DUNE RUNNER PARK"
BAR_NAME = "OVERLOOK BAR"
EDGE_BLOCKS = ["A-S10", "E-S10", "D-S9", "C-S9", "B-S9", "A-S9", "K-S9", "J-S9",
               "I-S10", "H-S10", "J-S10", "D-S10", "K-S10", "K-N9"]

SITE_W, SITE_D = 7400.0, 6200.0   # the park site, 74 x 62 m
FLAT_TOL = 300.0                   # max traced ground spread under a site (cm)
WATER_TOL = 5.0
MAX_LIGHTS = 16

# Track geometry (local frame, centre 0,0): stadium loop, straights along x. Travel is
# +x along the south (home) straight and -x along the north straight.
SL = 3600.0        # straight centreline length
TRACK_R = 1150.0   # end-cap centreline radius
TW = 640.0         # track width
TRACK_TOP = 10.0   # track slab top above the pad top
PIT_Y = -1900.0    # pit lane centreline y
PIT_W = 460.0
DECK_TOP = 375.0   # lookout deck surface above the pad top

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
    """Existing materials and meshes only. A key with nothing loadable stops the run
    before anything is destroyed (RULES.md checklist item 8)."""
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


NO_SHADOW = ("glow", "bulb", "glass", "paint", "bloom", "flower", "fabric")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue."""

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

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, 0.0, 0.0, r / 50.0, ry / 50.0, length / 100.0))

    def wheel(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=90.0):
        """A cylinder with an arbitrary orientation: roll 90 lays its axis along local
        y (buggy wheels), pitch 90 along local x (steering wheels, exhausts)."""
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, r / 50.0,
                                        length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, label, key, x, y, z, yaw, scale):
        self._put(label, MESHES[key], None,
                  xform(x, y, z, yaw, 0.0, 0.0, scale, scale, scale))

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
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, ry)

    def wheel(self, label, mk, lx, ly, zc, length, r, pitch=0.0, roll=90.0):
        x, y = self.world(lx, ly)
        self.b.wheel(label, mk, x, y, self.oz + zc, length, r, self.yaw, pitch, roll)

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


# ------------------------------------------------------------------ small parts
def bollard(f, lx, ly, z0):
    """A slim black path bollard with a brass band and a warm glowing head under a cap."""
    f.box("boll_base", "black", lx, ly, z0 - 1.0, z0 + 2.0, 18.0, 18.0)
    f.cyl("boll_pole", "black", lx, ly, z0, z0 + 66.0, 5.5)
    f.cyl("boll_band", "brass", lx, ly, z0 + 62.0, z0 + 68.0, 6.5)
    f.cyl("boll_glass", "bulb_warm", lx, ly, z0 + 67.5, z0 + 84.0, 5.0)
    f.cyl("boll_cap", "black", lx, ly, z0 + 83.5, z0 + 90.0, 7.0)
    bump("bollard lights")


def palm_at(f, rng, lx, ly, z0, scale=None):
    """A palm in a low round stone planter ring, with a shrub at its foot."""
    s = scale or rng.uniform(0.95, 1.35)
    f.cyl("palm_ring", "planter", lx, ly, z0, z0 + 16.0, 78.0)
    f.cyl("palm_soil", "soil", lx, ly, z0 + 16.0, z0 + 20.0, 66.0)
    f.mesh("palm", "palm", lx, ly, z0 + 18.0, rng.uniform(0.0, 360.0), s)
    f.mesh("shrub", "shrub", lx + 105.0, ly + 40.0, z0, rng.uniform(0.0, 360.0),
           rng.uniform(0.55, 0.75))
    bump("palms")


def shrub_at(f, rng, lx, ly, z0, scale=0.8):
    f.mesh("shrub", "shrub", lx, ly, z0, rng.uniform(0.0, 360.0), scale * rng.uniform(0.9, 1.15))
    bump("shrubs")


def bench(f, lx, ly, z0, yaw=0.0):
    """A stone bench: pale slats on steel end frames, backrest on the -ly side (faces +ly)."""
    bf = f.sub(lx, ly, yaw, z0)
    for sy in (-24.0, 0.0, 24.0):
        bf.box("bench_seat", "concrete", 0.0, sy, 44.0, 49.0, 200.0, 18.0)
    for z0b, z1b in ((68.0, 76.0), (92.0, 100.0)):
        bf.box("bench_back", "concrete", 0.0, -36.0, z0b, z1b, 200.0, 6.0)
    for sx in (-88.0, 88.0):
        bf.box("bench_leg", "darkmetal", sx, 0.0, -2.0, 44.0, 8.0, 62.0)
        bf.box("bench_backpost", "darkmetal", sx, -36.0, 44.0, 100.0, 6.0, 6.0)
    bump("benches")


def waste_bin(f, lx, ly, z0):
    """A dark-metal litter bin with a lid."""
    f.cyl("bin_body", "darkmetal", lx, ly, z0, z0 + 84.0, 26.0)
    f.cyl("bin_lid", "black", lx, ly, z0 + 84.0, z0 + 96.0, 30.0)
    f.cyl("bin_rim", "steel", lx, ly, z0 + 80.0, z0 + 86.0, 27.5)
    bump("bins")


def festoon(b, x0, y0, z0, x1, y1, z1, sag=70.0, step=260.0):
    """A sagging wire with warm bulbs between two points (above head height)."""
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
    for i, pt in enumerate(pts[1:-1]):
        b.cyl("fest_holder", "black", pt[0], pt[1], pt[2] - 0.25, 3.5, 1.2)
        b.ell("fest_bulb", "bulb_warm" if i % 3 else "bulb_amber", pt[0], pt[1], pt[2] - 7.0,
              3.6, 3.6, 5.0)
    bump("festoon spans")


def tyre_stack(f, lx, ly, z0, high=2):
    """A stack of buggy tyres: dark rings with a light hub cap on top."""
    for k in range(high):
        f.cyl("tyre_ring", "tyre", lx, ly, z0 + k * 26.0, z0 + (k + 1) * 26.0, 34.0)
    f.cyl("tyre_cap", "hub", lx, ly, z0 + high * 26.0, z0 + high * 26.0 + 3.0, 20.0)
    bump("tyre stacks")


def flag_at(f, lx, ly, yaw, mk):
    """A course-marker flag: a slim post with a pennant streamed along its yaw."""
    ff = f.sub(lx, ly, yaw, 0.0)
    ff.cyl("flag_post", "darkmetal", 0.0, 0.0, -2.0, 150.0, 3.0)
    ff.box("flag_pennant", mk, 34.0, 0.0, 116.0, 148.0, 62.0, 2.0)
    ff.ell("flag_ball", "hub", 0.0, 0.0, 154.0, 5.0, 5.0, 5.0)
    bump("flags")


def shade_sail(f, cx, cy, z0, yaw, mk, rng):
    """A butterfly shade sail standing on z0: four tall posts, two sloped fabric panels
    meeting at a raised centre ridge (heights staggered so the panels never flicker)."""
    sf = f.sub(cx, cy, yaw, z0)
    corners = [(-320.0, -260.0), (320.0, -260.0), (-320.0, 260.0), (320.0, 260.0)]
    for (px, py) in corners:
        sf.box("sail_post", "darkmetal", px, py, -2.0, 340.0, 14.0, 14.0)
        sf.box("sail_foot", "concrete", px, py, -2.0, 28.0, 60.0, 60.0)
        sf.ell("sail_cap", "brass", px, py, 344.0, 6.0, 6.0, 8.0)
    # west panel falls to the west, east panel to the east, ridge 40 cm above the eaves
    # (pitch about the frame's y axis: negative pitch raises the panel's +x edge)
    sf.boxc("sail_panel_w", mk, -162.0, 0.0, 318.0, 330.0, 540.0, 2.5, pitch=-9.0)
    sf.boxc("sail_panel_e", mk, 162.0, 0.0, 319.0, 330.0, 540.0, 2.5, pitch=9.0)
    bump("shade sails", 1)


def sofa(f, lx, ly, z0, yaw):
    """A low lounge sofa facing local +lx of its own frame: concrete base and back on
    the -lx side, pale cushion, navy pillows (no browns)."""
    sf = f.sub(lx, ly, yaw, z0)
    sf.box("sofa_base", "concrete", 0.0, 0.0, 0.0, 45.0, 84.0, 220.0)
    sf.box("sofa_back", "concrete", -33.0, 0.0, 45.0, 105.0, 18.0, 220.0)
    sf.box("sofa_cushion", "fabric_cream", 4.0, 0.0, 45.0, 63.0, 72.0, 200.0)
    sf.box("sofa_pillow", "fabric_navy", -14.0, -52.0, 63.0, 88.0, 26.0, 80.0)
    sf.box("sofa_pillow_b", "fabric_cream", -14.0, 52.0, 63.0, 88.0, 26.0, 80.0)
    bump("sofas")


def dining_table(f, lx, ly, z0, mk):
    """A round cafe table with four chairs around it and a parasol through the middle."""
    f.cyl("dtab_top", "stonewhite", lx, ly, z0 + 72.0, z0 + 78.0, 62.0)
    f.cyl("dtab_post", "darkmetal", lx, ly, z0, z0 + 72.0, 5.0)
    f.cyl("dtab_foot", "darkmetal", lx, ly, z0, z0 + 6.0, 30.0)
    f.cyl("dtab_pole", "darkmetal", lx, ly, z0 + 78.0, z0 + 250.0, 2.6)
    f.ell("dtab_canopy", mk, lx, ly, z0 + 254.0, 118.0, 118.0, 34.0)
    f.cyl("dtab_finial", "brass", lx, ly, z0 + 280.0, z0 + 292.0, 4.0)
    for a in (45.0, 135.0, 225.0, 315.0):
        cx, cy = rel(lx, ly, a, 108.0, 0.0)
        cf = f.sub(cx, cy, a + 180.0, z0)
        cf.box("dtab_chair_seat", "fabric_cream", 0.0, 0.0, 44.0, 50.0, 46.0, 44.0)
        cf.box("dtab_chair_back", "fabric_cream", -21.0, 0.0, 50.0, 92.0, 5.0, 44.0)
        for sx in (-18.0, 18.0):
            for sy in (-18.0, 18.0):
                cf.cyl("dtab_chair_leg", "darkmetal", sx, sy, -2.0, 44.0, 2.2)
    bump("dining tables")


# ------------------------------------------------------------------ track
def straight_sand(f, x0, x1, y):
    """One straight of sand loop: a compacted track slab with a darker worn riding line
    down its centre. The line floats 0.6 cm over the slab so no faces are coplanar."""
    f.box("trk_slab", "sand_track", (x0 + x1) / 2.0, y, -2.0, TRACK_TOP, abs(x1 - x0), TW)
    f.box("trk_line", "soil", (x0 + x1) / 2.0, y, TRACK_TOP + 0.6, TRACK_TOP + 2.6,
          abs(x1 - x0), 130.0)
    bump("track straights", 1)


def whoops(f, x0, x1, y, w, h=30.0, pitch_len=420.0):
    """A whoops section along a straight: sine-profile humps sliced into solid sand
    boxes standing on the pad (no floating, no flicker). Symmetric, so it reads the
    same in either direction of travel."""
    n = max(1, int((x1 - x0) // pitch_len))
    m = 9
    kept = 0
    for i in range(n):
        rx0 = x0 + (x1 - x0 - n * pitch_len) / 2.0 + i * pitch_len
        kept += 1
        for j in range(m):
            hj = h * math.sin(math.pi * (j + 0.5) / m)
            if hj < 4.0:
                continue
            cx = rx0 + pitch_len * (j + 0.5) / m
            f.box("whoop_body", "sand_track", cx, y, -2.0, TRACK_TOP + hj,
                  pitch_len / m + 2.0, w)
            if j == m // 2:
                f.box("whoop_crown", "soil", cx, y, TRACK_TOP + hj + 0.6,
                      TRACK_TOP + hj + 3.6, pitch_len / m + 2.0, w - 20.0)
    bump("whoops", kept)


def tabletop(f, cx, y, w, h=95.0):
    """A tabletop jump on the home straight (travel +x): solid stepped sand ramps up
    and down (each step a solid box standing on the pad, so no slab can float or slope
    the wrong way on a pitch sign), a flat top and a darker crown strip."""
    steps = 6
    run_a, run_l = 200.0, 230.0
    flat_hw = 230.0
    for i in range(steps):
        tread = run_a / steps
        top = h * (i + 1) / steps
        f.box("tbl_up", "sand_track", cx - flat_hw - run_a + (i + 0.5) * tread, y,
              -2.0, top, tread + 2.0, w)
        tread_l = run_l / steps
        topl = h * (steps - i) / steps
        f.box("tbl_down", "sand_track", cx + flat_hw + (i + 0.5) * tread_l, y,
              -2.0, topl, tread_l + 2.0, w)
    f.box("tbl_top", "sand_track", cx, y, -2.0, h, 2 * flat_hw, w)
    f.box("tbl_crown", "soil", cx, y, h + 0.6, h + 3.6, 2 * flat_hw, w - 20.0)
    bump("tabletops", 1)


def berm(f, cx, cy, r, a0, a1, rings=4, rise=45.0):
    """A banked sand corner: concentric solid step rings rising toward the outside,
    an outer skirt wall and a pale stone edge ring. Angles in degrees (0 = +x)."""
    n = max(2, int(math.ceil(abs(a1 - a0) / 12.0)))
    tw = (TW + 60.0) / rings
    for k in range(rings):
        rk = r - TW / 2.0 - 30.0 + tw * (k + 0.5)
        # +1.5 so the lowest ring's top never sits coplanar with the straight slabs it butts
        top = TRACK_TOP + 1.5 + k * rise
        seg_len = 2.0 * rk * math.tan(math.radians(abs(a1 - a0) / n / 2.0))
        for i in range(n):
            a = math.radians(a0 + (a1 - a0) * (i + 0.5) / n)
            px, py = f.world(cx + rk * math.cos(a), cy + rk * math.sin(a))
            yaw = math.degrees(a) + 90.0
            f.b.box("berm_ring", "sand_track", px, py, f.oz + (-2.0 + top) / 2.0,
                    seg_len * 1.18, tw + 30.0, top + 2.0, f.yaw + yaw)
    ro = r + TW / 2.0 + 40.0
    n2 = max(4, int(math.ceil(abs(a1 - a0) / 9.0)))
    for i in range(n2):
        a = math.radians(a0 + (a1 - a0) * (i + 0.5) / n2)
        px, py = f.world(cx + ro * math.cos(a), cy + ro * math.sin(a))
        yaw = math.degrees(a) + 90.0
        seg = 2.0 * ro * math.tan(math.radians(abs(a1 - a0) / n2 / 2.0)) * 1.15
        skirt_top = TRACK_TOP + 1.5 + (rings - 1) * rise + 12.0   # a low lip over the outer ring
        f.b.box("berm_skirt", "soil", px, py, f.oz + (-2.0 + skirt_top) / 2.0,
                seg + 4.0, 24.0, skirt_top + 2.0, f.yaw + yaw)
        gx, gy = f.world(cx + (ro + 130.0) * math.cos(a), cy + (ro + 130.0) * math.sin(a))
        f.b.box("berm_stone", "stone", gx, gy, f.oz + 3.0, seg + 4.0, 180.0, 8.0,
                f.yaw + yaw)
    bump("berms", 1)


def build_track(f, rng):
    """The loop: two sand straights, two banked berm caps, whoops north, a tabletop
    south, the chequered start line and its arch, tyre markers and flags."""
    hw = SL / 2.0
    straight_sand(f, -hw, hw, TRACK_R)
    straight_sand(f, -hw, hw, -TRACK_R)
    berm(f, hw, 0.0, TRACK_R, -90.0, 90.0, rings=4, rise=45.0)
    berm(f, -hw, 0.0, TRACK_R, 90.0, 270.0, rings=4, rise=45.0)
    whoops(f, -1250.0, 1250.0, TRACK_R, TW - 80.0, h=30.0, pitch_len=420.0)
    tabletop(f, -450.0, -TRACK_R, TW - 80.0)
    # chequered start line on the home straight (travel +x), 0.9 cm over the slab
    for k in range(8):
        mk = "black" if k % 2 == 0 else "paint"
        f.box("start_sq", mk, -1500.0, -TRACK_R - TW / 2.0 + 40.0 + k * 80.0,
              TRACK_TOP + 0.9, TRACK_TOP + 2.3, 160.0, 78.0)
    bump("start lines", 1)
    # start arch across the home straight at the line: posts off the track edges,
    # board signed on both faces (west face for approaching buggies)
    for s in (-1.0, 1.0):
        py = -TRACK_R + s * (TW / 2.0 + 110.0)
        f.box("arch_post", "darkmetal", -1500.0, py, TRACK_TOP, TRACK_TOP + 500.0, 40.0, 40.0)
        f.box("arch_foot", "concrete", -1500.0, py, -2.0, TRACK_TOP + 30.0, 130.0, 130.0)
    f.box("arch_beam", "darkmetal", -1500.0, -TRACK_R, TRACK_TOP + 460.0, TRACK_TOP + 540.0,
          60.0, TW + 340.0)
    f.box("arch_board_w", "black", -1536.0, -TRACK_R, TRACK_TOP + 440.0, TRACK_TOP + 510.0,
          12.0, 720.0)
    f.text("arch_name_w", TRACK_NAME, -1544.0, -TRACK_R, TRACK_TOP + 475.0, 32.0,
           (255, 214, 140), yaw=180.0)
    f.box("arch_board_e", "black", -1464.0, -TRACK_R, TRACK_TOP + 440.0, TRACK_TOP + 510.0,
          12.0, 720.0)
    f.text("arch_name_e", TRACK_NAME, -1456.0, -TRACK_R, TRACK_TOP + 475.0, 32.0,
           (255, 214, 140), yaw=0.0)
    f.light("arch_light", -1500.0, -TRACK_R, TRACK_TOP + 430.0, 40.0, 900.0, (255, 214, 140))
    bump("start arches", 1)
    # tyre stacks marking the course: outside both straights and inside both apexes
    for kx in (-1600.0, -800.0, 0.0, 800.0, 1600.0):
        tyre_stack(f, kx, TRACK_R + TW / 2.0 + 150.0, 0.0, high=2)
    for kx in (-2450.0, 2450.0):
        tyre_stack(f, kx, -TRACK_R - TW / 2.0 - 150.0, 0.0, high=2)
    for sx in (-1.0, 1.0):
        tyre_stack(f, sx * (hw - TRACK_R + TW / 2.0 + 160.0), 0.0, 0.0, high=3)
    # pennant flags on the berm outer edges and at the straight entries
    for ecx in (hw, -hw):
        angs = (-60.0, -20.0, 20.0, 60.0) if ecx > 0 else (120.0, 160.0, 200.0, 240.0)
        for fi, adeg in enumerate(angs):
            a = math.radians(adeg)
            rr = TRACK_R + TW / 2.0 + 320.0
            # tangent direction of travel at this point (counterclockwise loop)
            tang = math.degrees(a) + 90.0
            flag_at(f, ecx + rr * math.cos(a), rr * math.sin(a), tang,
                    "buggy_orange" if fi % 2 == 0 else "paint")
    for (fx, fy, fyaw) in ((-hw - 60.0, TRACK_R, 180.0), (hw + 60.0, -TRACK_R, 0.0)):
        flag_at(f, fx, fy, fyaw, "buggy_orange")
    bump("course markers", 1)


def dune_mound(f, lx, ly, rx, ry, h):
    """A low sculpted sand dune in the infield: two overlapping domes sunk into the pad."""
    f.ell("dune", "sand_track", lx, ly, -h * 0.35, rx, ry, h)
    f.ell("dune_b", "sand", lx + rx * 0.35, ly - ry * 0.3, -h * 0.3, rx * 0.62, ry * 0.62, h * 0.8)
    bump("dune mounds", 1)


def build_buggy(f, lx, ly, z0, yaw, paint):
    """One parked dune buggy facing local +x of its own frame: exposed chassis pan,
    sloped painted nose, roll cage with a roof panel, two seats, engine, exhaust and
    four wheels (smaller front, taller rear) touching z0. No driver (no people)."""
    bf = f.sub(lx, ly, yaw, z0)
    bf.box("bug_pan", "black", 0.0, 0.0, 22.0, 34.0, 330.0, 150.0)
    bf.box("bug_nose", paint, 128.0, 0.0, 30.0, 66.0, 120.0, 130.0, pitch=-14.0)
    bf.box("bug_noseband", "white", 158.0, 0.0, 52.0, 72.0, 26.0, 132.0, pitch=-14.0)
    for s in (-1.0, 1.0):
        bf.box("bug_pod", paint, 6.0, s * 88.0, 26.0, 54.0, 150.0, 26.0)
        bf.box("bug_seatbase", "black", -38.0, s * 40.0, 34.0, 48.0, 74.0, 52.0)
        bf.box("bug_seatback", "black", -72.0, s * 40.0, 48.0, 108.0, 14.0, 52.0, pitch=12.0)
        # roll cage: two front posts raked back, two rear posts, top rails and a roof
        bf.box("bug_cage_f", "darkmetal", 58.0, s * 62.0, 34.0, 152.0, 8.0, 8.0, pitch=18.0)
        bf.box("bug_cage_r", "darkmetal", -92.0, s * 62.0, 34.0, 152.0, 8.0, 8.0, pitch=-10.0)
        bf.box("bug_cage_top", "darkmetal", -16.0, s * 62.0, 148.0, 156.0, 168.0, 8.0)
    bf.box("bug_roof", paint, -16.0, 0.0, 152.0, 160.0, 180.0, 132.0)
    bf.box("bug_dash", "black", 66.0, 0.0, 66.0, 96.0, 16.0, 120.0)
    bf.wheel("bug_steer", "black", 48.0, -40.0, 92.0, 4.0, 21.0, pitch=55.0, roll=0.0)
    bf.box("bug_engine", "steel", -118.0, 0.0, 40.0, 88.0, 64.0, 96.0)
    bf.box("bug_engine_top", "darkmetal", -118.0, 0.0, 88.0, 98.0, 40.0, 60.0)
    bf.wheel("bug_exhaust", "chrome", -140.0, 58.0, 74.0, 90.0, 6.0, pitch=90.0, roll=0.0)
    bf.box("bug_bumper_f", "chrome", 178.0, 0.0, 34.0, 46.0, 8.0, 150.0)
    bf.box("bug_bumper_r", "darkmetal", -158.0, 0.0, 36.0, 48.0, 8.0, 150.0)
    for s in (-1.0, 1.0):
        bf.box("bug_wing_strut", "darkmetal", -155.0, s * 45.0, 88.0, 120.0, 10.0, 8.0)
    bf.box("bug_wing", paint, -170.0, 0.0, 118.0, 126.0, 44.0, 168.0, pitch=16.0)
    for (wx, wr, ww) in ((112.0, 29.0, 22.0), (-104.0, 37.0, 34.0)):
        for s in (-1.0, 1.0):
            bf.wheel("bug_tyre", "tyre", wx, s * 86.0, wr, ww, wr)
            bf.wheel("bug_hub", "hub", wx, s * 86.0, wr, ww + 1.6, wr * 0.52)
    bump("buggies", 1)


def place_buggies(f, rng):
    paints = ["buggy_blue", "buggy_red", "buggy_green", "buggy_orange", "buggy_white"]
    # one waiting at the start line (west of the chequered squares, facing +x)
    build_buggy(f, -1780.0, -TRACK_R, TRACK_TOP, 0.0, "buggy_red")
    # one rolling the north straight east of the whoops, heading -x with the loop
    build_buggy(f, 1450.0, TRACK_R, TRACK_TOP, 180.0, "buggy_blue")
    # one in the pit lane
    build_buggy(f, 300.0, PIT_Y, TRACK_TOP, 0.0, "buggy_orange")
    # the marked staging row south of the pit lane, facing +x toward the exit taper
    # (y -2250 keeps every wheel clear of the pit slab edge and the gate path paving)
    for k in range(5):
        build_buggy(f, -1400.0 + k * 750.0, -2250.0, 0.0, 0.0, paints[k % len(paints)])


def build_pit(f, rng):
    """Pit lane south of the home straight: worn sand lane, angled entry/exit tapers,
    a low pit wall with gaps at the tapers, and the marked buggy staging row."""
    f.box("pit_slab", "sand_track", 0.0, PIT_Y, -2.0, TRACK_TOP, 4000.0, PIT_W)
    f.box("pit_line", "soil", 0.0, PIT_Y, TRACK_TOP + 0.6, TRACK_TOP + 2.4, 4000.0, 120.0)
    for (ax0, ay0, ax1, ay1) in ((-2050.0, -TRACK_R - TW / 2.0, -1650.0, PIT_Y),
                                 (1650.0, PIT_Y, 2050.0, -TRACK_R - TW / 2.0)):
        mx, my = (ax0 + ax1) / 2.0, (ay0 + ay1) / 2.0
        ln = math.hypot(ax1 - ax0, ay1 - ay0)
        yaw = math.degrees(math.atan2(ay1 - ay0, ax1 - ax0))
        f.b.box("pit_taper", "sand_track", f.ox + mx, f.oy + my, f.oz + TRACK_TOP - 4.0,
                ln, 480.0, 10.0, yaw)
    bump("pit tapers", 2)
    wy = PIT_Y + PIT_W / 2.0 + 60.0
    for k in range(6):
        mx = -1125.0 + k * 450.0
        f.box("pit_wall", "white", mx, wy, TRACK_TOP, TRACK_TOP + 70.0, 444.0, 25.0)
    # staging bay outlines painted on the pad (perimeter strips, clear of the wheels)
    for k in range(5):
        bx = -1400.0 + k * 750.0
        for s in (-1.0, 1.0):
            f.box("stage_line", "paint", bx, -2250.0 + s * 135.0, 0.6, 1.8, 430.0, 9.0)
            f.box("stage_line_e", "paint", bx + s * 215.0, -2250.0, 0.6, 1.8, 9.0, 279.0)
    bump("pit lanes", 1)


def build_hut(f, rng):
    """Open-front rental hut south-west of the staging row, front facing north (+y,
    toward the pit lane): slab, white back/side walls, dark roof with a lit fascia
    name, counter, tool board, fuel drums and spare tyre stacks."""
    hx, hy = -2500.0, -2450.0
    hf = f.sub(hx, hy, 180.0, 0.0)   # local +lx -> world -x, +ly (back) -> world -y (south)
    hf.box("hut_slab", "concrete", 0.0, 0.0, -2.0, 12.0, 1100.0, 700.0)
    hf.box("hut_back", "white", 0.0, 320.0, 12.0, 272.0, 1100.0, 40.0)
    for sx in (-530.0, 530.0):
        hf.box("hut_side", "white", sx, 0.0, 12.0, 272.0, 40.0, 640.0)
    hf.box("hut_roof", "darkmetal", 0.0, -20.0, 272.0, 290.0, 1180.0, 780.0)
    # fascia stands 3 cm proud of the roof edge (no coplanar faces); its glow face is a
    # thin panel on its front, long along local x like the board itself
    hf.box("hut_fascia", "black", 0.0, -418.0, 232.0, 290.0, 1180.0, 10.0)
    hf.box("hut_face", "glow_warm", 0.0, -424.0, 240.0, 282.0, 860.0, 1.0)
    # front is local -ly; in this frame that faces world +y (north), text yaw 180+270=90
    hf.text("hut_name", "BUGGY RENTAL", 0.0, -427.0, 261.0, 26.0, (66, 40, 14), yaw=270.0)
    hf.box("hut_counter", "concrete", -180.0, 150.0, 12.0, 102.0, 520.0, 60.0)
    hf.box("hut_countertop", "steel", -180.0, 150.0, 102.0, 108.0, 540.0, 76.0)
    hf.box("hut_peg", "darkmetal", -180.0, 296.0, 130.0, 230.0, 360.0, 4.0)
    for i, (tw, th) in enumerate(((8.0, 42.0), (6.0, 58.0), (10.0, 36.0), (6.0, 50.0), (8.0, 40.0))):
        hf.box("hut_tool", "steel", -340.0 + i * 64.0, 292.0, 140.0, 140.0 + th, tw, 3.0)
    hf.cyl("hut_pump", "steel", 180.0, 210.0, 12.0, 110.0, 3.5)
    hf.box("hut_pumpbase", "black", 180.0, 210.0, 12.0, 20.0, 30.0, 16.0)
    hf.light("hut_light", 0.0, -80.0, 250.0, 45.0, 1000.0)
    # fuel drums beside the east wall and spare tyre stacks west of the hut, all on
    # open sand (clear of the hut path paving, the staging row and the SW floodlight)
    for (dx, dy) in ((-690.0, -170.0), (-690.0, -80.0)):
        hf.cyl("hut_drum", "buggy_blue", dx, dy, 0.0, 92.0, 30.0)
        hf.cyl("hut_drum_lid", "black", dx, dy, 92.0, 98.0, 32.0)
    tyre_stack(hf, 640.0, 300.0, 0.0, high=3)
    tyre_stack(hf, 700.0, 60.0, 0.0, high=2)
    bump("rental huts", 1)


def build_lookout(f, rng):
    """The lookout bar north of the track: a raised deck on piers with glass rails,
    a back bar with lit bottles against the north edge, stools, sofas, dining tables,
    two shade sails, planters and a stair down the east side to a paved landing."""
    dx0, dx1, dy0, dy1 = -1300.0, 1300.0, 1800.0, 2700.0
    dcx, dcy = (dx0 + dx1) / 2.0, (dy0 + dy1) / 2.0
    for px in (-1150.0, 0.0, 1150.0):
        for py in (dy0 + 120.0, dy1 - 120.0):
            f.box("deck_pier", "concrete", px, py, -2.0, 340.0, 150.0, 150.0)
            f.box("deck_pierfoot", "stone", px, py, -2.0, 24.0, 240.0, 240.0)
    f.box("deck_slab", "concrete", dcx, dcy, 340.0, 372.0, dx1 - dx0 + 60.0, dy1 - dy0 + 60.0)
    f.box("deck_cap", "stone", dcx, dcy, 372.0, DECK_TOP, dx1 - dx0 - 60.0, dy1 - dy0 - 60.0)
    z0 = DECK_TOP
    # back bar along the north edge: back wall panel, shelves with bottles on its south
    # face, counter in front of it, stools on the track side of the counter
    f.box("bar_backwall", "black", dcx, dy1 - 45.0, z0, z0 + 290.0, 2100.0, 24.0)
    f.box("bar_sign", "black", dcx, dy1 - 64.0, z0 + 232.0, z0 + 292.0, 900.0, 10.0)
    f.text("bar_name", BAR_NAME, dcx, dy1 - 72.0, z0 + 262.0, 34.0,
           (255, 214, 140), yaw=270.0)
    for zi in (z0 + 128.0, z0 + 188.0):
        f.box("bar_shelf", "darkmetal", dcx, dy1 - 84.0, zi, zi + 6.0, 1900.0, 34.0)
        for k in range(12):
            mk = "bottle" if (k + int(zi)) % 3 else "glass"
            bx = dcx - 860.0 + k * 156.0
            f.cyl("bar_bottle", mk, bx, dy1 - 84.0, zi + 6.0, zi + 34.0, 4.6)
            f.cyl("bar_bottle_top", mk, bx, dy1 - 84.0, zi + 34.0, zi + 44.0, 2.2)
    f.box("bar_counter", "stone", dcx, dy1 - 210.0, z0, z0 + 105.0, 2000.0, 80.0)
    f.box("bar_top", "stonewhite", dcx, dy1 - 210.0, z0 + 105.0, z0 + 113.0, 2080.0, 110.0)
    f.box("bar_led", "bulb_warm", dcx, dy1 - 254.0, z0 + 64.0, z0 + 80.0, 1900.0, 4.0)
    f.box("bar_footrail", "brass", dcx, dy1 - 258.0, z0 + 18.0, z0 + 24.0, 1900.0, 6.0)
    for k in range(6):
        sx = dcx - 800.0 + k * 320.0
        f.cyl("bar_stool_seat", "fabric_navy", sx, dy1 - 330.0, z0 + 62.0, z0 + 71.0, 24.0)
        f.cyl("bar_stool_post", "steel", sx, dy1 - 330.0, z0, z0 + 62.0, 3.5)
        f.cyl("bar_stool_ring", "steel", sx, dy1 - 330.0, z0 + 22.0, z0 + 26.0, 17.0)
    f.light("bar_light", dcx, dy1 - 200.0, z0 + 250.0, 55.0, 1100.0)
    # glass rails: south edge over the track, west edge, east edge north of the stair gap
    f.box("rail_top_s", "steel", dcx, dy0 + 6.0, z0 + 102.0, z0 + 110.0, dx1 - dx0 + 12.0, 8.0)
    f.box("rail_glass_s", "glass", dcx, dy0 + 6.0, z0 + 14.0, z0 + 100.0, dx1 - dx0 - 30.0, 3.0)
    f.box("rail_top_w", "steel", dx0 + 6.0, dcy, z0 + 102.0, z0 + 110.0, 8.0, dy1 - dy0 + 12.0)
    f.box("rail_glass_w", "glass", dx0 + 6.0, dcy, z0 + 14.0, z0 + 100.0, 3.0, dy1 - dy0 - 30.0)
    gap_y = 2250.0   # stair opening in the east rail, y 2050..2450
    for (gy0, gy1) in ((dy0, 2050.0), (2450.0, dy1)):
        gc = (gy0 + gy1) / 2.0
        f.box("rail_top_e", "steel", dx1 - 6.0, gc, z0 + 102.0, z0 + 110.0, 8.0, gy1 - gy0 + 6.0)
        f.box("rail_glass_e", "glass", dx1 - 6.0, gc, z0 + 14.0, z0 + 100.0, 3.0, gy1 - gy0 - 24.0)
    # stair on the east side: twelve solid steps down to the pad (tread tops stepping
    # from deck level to one rise over the pad), stepped parapets, a stepped handrail
    # on posts, and a paved landing at its foot
    sy_mid = gap_y
    nsteps = 12
    for i in range(nsteps):
        top = z0 - i * (z0 / nsteps)
        sx = dx1 + 45.0 + i * 90.0
        f.box("deck_stair", "concrete", sx, sy_mid, -2.0, top, 92.0, 400.0)
        for sy in (sy_mid - 206.0, sy_mid + 206.0):
            f.box("deck_cheek", "stone", sx, sy, -2.0, top + 52.0, 92.0, 16.0)
        for sy in (sy_mid - 200.0, sy_mid + 200.0):
            f.box("deck_railseg", "steel", sx, sy, top + 92.0, top + 98.0, 92.0, 6.0)
        if i % 4 == 0 or i == nsteps - 1:
            for sy in (sy_mid - 200.0, sy_mid + 200.0):
                f.box("deck_railpost", "steel", sx, sy, top, top + 95.0, 7.0, 7.0)
    run = nsteps * 90.0
    f.box("deck_landing", "pave", dx1 + run + 260.0, sy_mid, -2.0, 6.0, 520.0, 640.0)
    # lounge furniture on the deck, all facing the track to the south
    sofa(f, -820.0, dy0 + 330.0, z0, 270.0)
    sofa(f, 820.0, dy0 + 330.0, z0, 270.0)
    dining_table(f, -500.0, dy0 + 700.0, z0, "fabric_cream")
    dining_table(f, 500.0, dy0 + 700.0, z0, "fabric_sage")
    bench(f, 0.0, dy0 + 300.0, z0, yaw=180.0)
    palm_at(f, rng, dx0 + 180.0, dy1 - 180.0, z0, scale=0.85)
    palm_at(f, rng, dx1 - 180.0, dy0 + 180.0, z0, scale=0.85)
    waste_bin(f, dx1 - 260.0, dy1 - 480.0, z0)
    # shade sails over the deck (west and centre), stands on the deck surface
    shade_sail(f, -700.0, dcy + 60.0, z0, 0.0, "fabric_cream", rng)
    shade_sail(f, 700.0, dcy + 60.0, z0, 0.0, "fabric_sage", rng)
    # festoon between two posts on the deck's south corners, over the lounge seating
    for px in (dx0 + 60.0, dx1 - 60.0):
        f.cyl("deck_fest_post", "black", px, dy0 + 20.0, z0, z0 + 460.0, 3.5)
        f.ell("deck_fest_cap", "brass", px, dy0 + 20.0, z0 + 466.0, 4.0, 4.0, 6.0)
    festoon(f.b, f.ox + dx0 + 60.0, f.oy + dy0 + 20.0, f.oz + z0 + 466.0,
            f.ox + dx1 - 60.0, f.oy + dy0 + 20.0, f.oz + z0 + 466.0)
    # under-deck shade: spare tyres and fuel drums stored on the piers' pad
    tyre_stack(f, -980.0, dy0 + 420.0, 0.0, high=3)
    f.cyl("deck_drum", "buggy_red", -760.0, dy0 + 420.0, 0.0, 92.0, 30.0)
    f.cyl("deck_drum_lid", "black", -760.0, dy0 + 420.0, 92.0, 98.0, 32.0)
    f.light("deck_light", dcx, dcy, z0 + 300.0, 50.0, 1300.0)
    bump("lookout bars", 1)


def build_court(f, rng):
    """Spectator court south-east: paved court, benches facing the track, a shade
    sail, an info board and a bin."""
    f.box("court_pave", "pave", 2550.0, -2250.0, -2.0, 6.0, 1100.0, 800.0)
    f.box("court_edge", "kerb", 2005.0, -2250.0, -2.0, 8.0, 12.0, 800.0)
    bench(f, 2300.0, -2350.0, 6.0, yaw=0.0)
    bench(f, 2800.0, -2350.0, 6.0, yaw=0.0)
    waste_bin(f, 2550.0, -2500.0, 6.0)
    shade_sail(f, 2550.0, -2150.0, 6.0, 0.0, "fabric_navy", rng)
    palm_at(f, rng, 2100.0, -2600.0, 6.0, scale=1.0)
    shrub_at(f, rng, 3000.0, -2600.0, 6.0, scale=0.85)
    # info board near the gate path, facing south toward arriving visitors
    bf = f.sub(900.0, -2400.0, 270.0, 0.0)
    for side in (-90.0, 90.0):
        bf.box("info_post", "darkmetal", 0.0, side, 0.0, 220.0, 10.0, 10.0)
    bf.box("info_panel", "white", 0.0, 0.0, 90.0, 210.0, 8.0, 200.0)
    bf.box("info_loop", "sand_track", 2.5, -40.0, 130.0, 170.0, 6.0, 90.0)
    bf.box("info_loop_b", "soil", 2.5, 55.0, 130.0, 170.0, 6.0, 50.0)
    bf.box("info_roof", "darkmetal", 0.0, 0.0, 210.0, 222.0, 30.0, 230.0)
    bf.text("info_line0", "DUNE LOOP >", 8.5, 0.0, 190.0, 30.0, (40, 60, 44), yaw=0.0)
    bf.text("info_line1", "LOOKOUT BAR", 8.5, 0.0, 112.0, 20.0, (60, 90, 62), yaw=0.0)
    bump("spectator courts", 1)


def build_gate(f, rng):
    """South gate: pylons with the lit name on both faces, a ticket kiosk, the entry
    path and path bollards."""
    f.box("path_gate", "pave", 0.0, -2675.0, -2.0, 6.0, 700.0, 550.0)
    for s in (-1.0, 1.0):
        f.box("gate_pylon", "stone", s * 420.0, -2780.0, 0.0, 260.0, 60.0, 60.0)
        f.box("gate_cap", "black", s * 420.0, -2780.0, 260.0, 276.0, 76.0, 76.0)
        f.cyl("gate_lamp", "bulb_warm", s * 420.0, -2780.0, 276.0, 300.0, 12.0)
    f.box("gate_beam", "darkmetal", 0.0, -2780.0, 300.0, 330.0, 900.0, 24.0)
    f.box("gate_sign", "black", 0.0, -2780.0, 330.0, 402.0, 760.0, 10.0)
    f.text("gate_name_s", TRACK_NAME, 0.0, -2788.0, 366.0, 30.0, (255, 214, 140), yaw=270.0)
    f.text("gate_name_n", TRACK_NAME, 0.0, -2772.0, 366.0, 30.0, (255, 214, 140), yaw=90.0)
    f.light("gate_light", 0.0, -2780.0, 360.0, 35.0, 800.0, (255, 214, 140))
    f.box("kiosk_body", "white", -680.0, -2520.0, 0.0, 260.0, 260.0, 220.0)
    f.box("kiosk_glass", "glass", -680.0, -2406.0, 110.0, 220.0, 170.0, 4.0)
    f.box("kiosk_roof", "black", -680.0, -2520.0, 260.0, 284.0, 320.0, 280.0)
    f.text("kiosk_sign", "TICKETS", -680.0, -2398.0, 240.0, 20.0, (255, 236, 205), yaw=90.0)
    f.box("path_hut", "pave", -1600.0, -2520.0, -2.0, 6.0, 1400.0, 220.0)
    for bx in (-260.0, 260.0):
        bollard(f, bx, -2480.0, 6.0)
    bump("gates", 1)


def build_floodlights(f, rng):
    """Four floodlight poles inside the fence corners: dark poles, head bars, emissive
    panels angled over the loop."""
    for (px, py) in ((-3250.0, 2650.0), (3250.0, 2650.0), (-3250.0, -2650.0), (3250.0, -2650.0)):
        f.box("flood_foot", "concrete", px, py, -2.0, 40.0, 130.0, 130.0)
        f.cyl("flood_pole", "darkmetal", px, py, 0.0, 1100.0, 16.0)
        f.box("flood_bar", "darkmetal", px, py, TRACK_TOP + 1060.0, TRACK_TOP + 1100.0,
              420.0, 24.0, yaw=30.0)
        for k in range(4):
            off = -150.0 + k * 100.0
            f.box("flood_panel", "glow_white", px + off * 0.866 - 7.0, py + off * 0.5 + 12.0,
                  TRACK_TOP + 1060.0, TRACK_TOP + 1100.0, 80.0, 4.0, yaw=30.0)
    f.light("flood_light", -3250.0, 2650.0, TRACK_TOP + 1050.0, 60.0, 2600.0, (235, 242, 255))
    f.light("flood_light_b", 3250.0, -2650.0, TRACK_TOP + 1050.0, 60.0, 2600.0, (235, 242, 255))
    bump("floodlights", 4)


def build_fence(f, rng):
    """Perimeter fence posts and rails, inset from the site edge, with a south gate gap."""
    hw, hd = SITE_W / 2.0 - 150.0, SITE_D / 2.0 - 150.0
    xs = [hw * -1.0 + k * 400.0 for k in range(int(2 * hw / 400.0) + 1)]
    ys = [hd * -1.0 + k * 400.0 for k in range(int(2 * hd / 400.0) + 1)]
    for x in xs:
        if abs(x) >= 480.0:
            f.box("fence_post_s", "darkmetal", x, -hd, 0.0, 150.0, 10.0, 10.0)
        f.box("fence_post_n", "darkmetal", x, hd, 0.0, 150.0, 10.0, 10.0)
    for y in ys:
        f.box("fence_post_w", "darkmetal", -hw, y, 0.0, 150.0, 10.0, 10.0)
        f.box("fence_post_e", "darkmetal", hw, y, 0.0, 150.0, 10.0, 10.0)
    for zc in (60.0, 130.0):
        f.box("fence_rail_n", "steel", 0.0, hd, zc - 3.0, zc + 3.0, 2 * hw, 4.0)
        f.box("fence_rail_w", "steel", -hw, 0.0, zc - 3.0, zc + 3.0, 4.0, 2 * hd)
        f.box("fence_rail_e", "steel", hw, 0.0, zc - 3.0, zc + 3.0, 4.0, 2 * hd)
        f.box("fence_rail_sw", "steel", (-hw - 480.0) / 2.0, -hd, zc - 3.0, zc + 3.0,
              hw - 480.0, 4.0)
        f.box("fence_rail_se", "steel", (hw + 480.0) / 2.0, -hd, zc - 3.0, zc + 3.0,
              hw - 480.0, 4.0)
    for (qx, qy) in ((-hw, -hd), (hw, -hd), (-hw, hd), (hw, hd)):
        f.box("fence_corner", "darkmetal", qx, qy, 0.0, 150.0, 14.0, 14.0)
    bump("fence runs", 1)


def build_planting(f, rng):
    """Sparse desert planting: palms in planters at the gate, dry shrubs along the
    fence and at the outer corners."""
    palm_at(f, rng, -620.0, -2760.0, 0.0, scale=1.05)
    palm_at(f, rng, 620.0, -2760.0, 0.0, scale=1.0)
    for x in (-2950.0, -2600.0, 2600.0, 2950.0):
        shrub_at(f, rng, x, 2700.0, 0.0, scale=0.8)
    for (qx, qy) in ((-3350.0, 1500.0), (-3350.0, -1500.0), (3400.0, 1000.0)):
        shrub_at(f, rng, qx, qy, 0.0, scale=0.75)
    bump("planting beds", 1)


def pad(b, cx, cy, gz, foot, hw, hd):
    """The park ground: sand apron, pad body, sand skin. Returns the pad top."""
    gx, gd = hw + 400.0, hd + 400.0                      # sand apron past the fence
    b.box("sand_body", "soil", cx, cy, foot, gz + 5.0, 2 * gx, 2 * gd)
    b.box("sand_apron", "sand", cx, cy, gz + 5.0, gz + 11.0, 2 * gx, 2 * gd)
    b.box("pad_body", "sand_track", cx, cy, foot, gz + 12.0, 2 * hw, 2 * hd)
    # a loose-sand skin over the pad body (its top is pz; distinct from the apron top)
    b.box("pad_sand", "sand", cx, cy, gz + 12.0, gz + 14.0, 2 * hw, 2 * hd)
    return gz + 14.0


def try_block(b, clear, block, rng):
    """Try the block's centre as the park site. Returns the centre or None."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    gx, gd = hw + 400.0, hd + 400.0
    if (cx - gx < x0 + 300.0 or cx + gx > x1 - 300.0
            or cy - gd < y0 + 300.0 or cy + gd > y1 - 300.0):
        return None
    for qx, qy in ((cx - gx, cy - gd), (cx + gx, cy - gd), (cx - gx, cy + gd),
                   (cx + gx, cy + gd), (cx, cy)):
        if keepout(qx, qy):
            log(f"skip {block}: inside the River Walk keep-out")
            return None
    pts = [(cx - hw, cy - hd), (cx + hw, cy - hd), (cx - hw, cy + hd), (cx + hw, cy + hd),
           (cx, cy), (cx - hw, cy), (cx + hw, cy), (cx, cy - hd), (cx, cy + hd)]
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
    gz = max(zs)
    foot = min(zs) - 100.0
    if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 1400.0,
                          what=f"dune park {block}"):
        return None
    local = Batch()
    snap = dict(COUNT)
    try:
        pz = pad(local, cx, cy, gz, foot, hw, hd)
        f = Frame(local, cx, cy, pz, 0.0)
        build_track(f, rng)
        build_pit(f, rng)
        place_buggies(f, rng)
        build_hut(f, rng)
        build_lookout(f, rng)
        dune_mound(f, 0.0, 0.0, 560.0, 380.0, 160.0)
        dune_mound(f, -680.0, 430.0, 470.0, 290.0, 130.0)
        dune_mound(f, 680.0, -430.0, 470.0, 290.0, 130.0)
        dune_mound(f, 680.0, 430.0, 420.0, 260.0, 110.0)
        dune_mound(f, -680.0, -430.0, 420.0, 260.0, 110.0)
        build_court(f, rng)
        build_gate(f, rng)
        build_floodlights(f, rng)
        build_fence(f, rng)
        build_planting(f, rng)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"park FAILED on {block}, nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 1400.0)
    b.merge(local)
    log(f"built {TRACK_NAME} + {BAR_NAME} on {block} at ({cx:.0f}, {cy:.0f}, pad {pz:.0f})")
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

    for block in EDGE_BLOCKS:
        rng = random.Random(OP.seed("pdbpx-" + block))
        at = try_block(batch, clear, block, rng)
        if at is not None:
            built = (block, at[0], at[1])
            break
        SKIPPED.append(block)
    if built is None:
        log("ERROR: no desert-edge block had room for the dune park "
            "(every block was tried; see the skip lines above)")

    batch.flush()
    if built is not None:
        log(f"park built: 1/1 on {built[0]}")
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
