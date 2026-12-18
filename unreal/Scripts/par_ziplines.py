"""fix_par_ziplines: par_ziplines.py (SWARM job 378) as `cable` rides (SWARM row 1193).

SWARM.md job table, row 1193, word for word:
"Script-fix rows so every cable car, gondola and zipline is a `cable` ride: `wonder_cablecar` (329),
`par_gondola_sky_line` (1060), `par_ziplines` (378 and 651), and any other zip or cable line the scripts
build: route points along the cable, cabins or harness seats as ride cars, a station at each end."

This is a copy of par_ziplines.py (job 378; the row's 651 `par_ziplines` has no script on main yet, so
there is nothing of it to fix) with ONLY the ride contract changed (SWARM.md, "Everything works: the
Dec 17 attractions and making the city usable"): the same prefix, folder, runs, towers, decks, cable and
dressing, nothing moved and no new footprints. For each run:
- a `WurkRideStation` box on the launch deck and one on the landing deck, tagged `type:cable`;
- a chain of route point actors along the sagged cable, labelled `pzlx_trk_<ride>_<0000>` and tagged
  `WurkRidePoint`, `i:<n>` and `ride:<id>`, one every 4 m or closer (the contract's 2-5 m), yaw along the
  cable and pitch its slope;
- the harness seat as the ride car: an actor at the launch trolley tagged `WurkRideCar`, `car:1`,
  `seat:62` (the seat hangs 62 cm under the trolley wheels) and the ride id, which starts with the prefix.
The original script follows.

SWARM.md job table, row 378, word for word:
"| 378 | `par_ziplines` | Two or three ziplines from the coast hills down toward the beaches or the bay front: launch towers with a lounge bar at the top, landing decks with a beach bar | `pzlx_` | `City/Paradise/Ziplines` |  | open |"

SWARM.md "Ring 3 nights and more paradise (376-385, Dec 13): add-only", word for word:
"More of Ryan's utopia rule, in new places only. Additions only, your own prefix and folder,
`city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, and where that finds
nothing or only water, skip the spot and log it. Invented names, no people, no real brands,
no browns on furniture. Never build on Ryan's tower or inside another job's footprint; skip and
log instead. 376-377 run after the PC has built 191-198 and stay inside `outskirts_plan.DISTRICTS_RING3`;
read each district's script first and match its look; 376 adds light only, never re-lights or
re-materials a built piece. 377 and 382 find roofs the way `city_rooftops.py` does, never Ryan's
tower and never a roof another job already dressed. 378 and 383 stay off the River Walk keep-out
(`rw_keepout.py`), shipping lanes and the port; 378's lines keep 8 m clear of every building and
tree crown. 379, 382 and 385 read blocks and avenues from `outskirts_plan.py`; 385 never sits on
asphalt. 380 and 381 go in the big parks, clear of the trails from 370 and the lookouts from 373.
Every RULES.md pass holds (bug pass, cleanup pass, photoreal bar, cross-check by another AI family)."

Photoreal pass (pass_par_ziplines, job 427; SWARM.md row word for word:
"| 427 | `pass_par_ziplines` | Photoreal pass on par_ziplines.py (job 378) by a different AI family
from its author, edits that script | `pzlx_` | `City/Paradise/Ziplines` |  | open |";
Wave 2 rule word for word: "3. **Detail and props (94-111):** photoreal passes on scripts
built before the bar. These edit the named script in place (same prefix, same folder): real
meshes instead of engine cubes, real thickness and materials, lit glass, no browns, no people.
Keep what it places where it places it unless something is plainly wrong; log any move."):
same three runs in the same spots (same siting, same clearance, same boxes claimed); what changed
is the finish. Trolley wheels are real Traffic-kit pulley wheels now (SM_Traf_Tyre_std +
SM_Traf_Rim_std, 20 cm discs rolling along the cable in a side-plate frame, tangent to the wire)
instead of steel boxes. The cable is a thin 4 cm steel wire rope instead of an 8 cm black bar, on
the same centreline. Deck planters are street_life's real lathe-turned round planter mesh with soil
instead of stone boxes, same centres, smaller footprint. Every deck planter and ground palm gets a
small uplight body with an emissive lens (lit detail, no new light actors). Beach umbrellas get a
steel finial. Two things were plainly wrong and moved (logged at build time): the landing-deck
umbrella pole stood at lx 100 straight through the daybed (lx -50..190), so pole and canopy move to
lx -80, shading the lounger; the launch queue rails ran at y +/-320 from lx -800 through the bar
counter (x -555..-445, z 0..105), so the rails and their posts now start at lx -420/-400, guiding
guests from in front of the bar to the launch head. No browns, no people, no new assets.

What it builds (label prefix pzlx_, folder City/Paradise/Ziplines, additions only, engine shapes,
five reused meshes and existing materials only, no new assets): up to three zipline runs on the
ship-channel slopes (city_ocean.py heading HC 40 deg), each from a hill launch terrace down toward
a beach-channel cove:
  A SKYFALL RUN   (SE bank, u 58000, off 30 deg -> 17 deg, above SOLACE BEACH CLUB cove_se2)
  B KEA SKY RIDE  (NW bank, u 52000, off 30 deg -> 17 deg, above KEA BEACH CLUB cove_nw1)
  C MARISOL FLYER (SE bank, u 68000, off 30 deg -> 17 deg, above MARISOL BEACH CLUB cove_se3)
Each run: a steel launch tower (legs traced to the ground, X braces, stairs) with a lounge bar on
the top deck (counter, back bar with lit bottles, stools, pergola, glass rails, planters with palms,
festoon lights, lit invented-name sign, warm night light); one steel cable with a parabolic sag to
the landing deck (trolleys parked at the top, one waiting at the catch); a landing deck on posts
with stairs and a beach bar (counter, stools, back shelf with bottles, umbrella tables, daybeds,
palms, sign, warm light). Every launch pad, landing pad and cable sample is checked: off the River
Walk keep-out (rw_keepout.py), off the port search water, on the same bank as its plan (never
crossing the channel cut, so never in a shipping lane), 8 m clear of every building and tree crown,
and the cable at least 5 m over the traced ground. Blocked candidates fall back to nearby offsets;
what cannot be placed is skipped and logged.

Run in the live editor (PC session only):
    py "Scripts/fix_par_ziplines.py"
Log: fix_par_ziplines.txt next to this script. Safe to re-run (destroys only pzlx_ actors first).
"""

import math
import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import rw_keepout as RWK  # noqa: E402

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary

P = "pzlx_"
FOLDER = "City/Paradise/Ziplines"
LOG = os.path.splitext(__file__)[0] + ".txt"

# Ship-channel frame (city_ocean.py): heading HC 40 deg, cut half width HW 12 deg.
HC = 40.0
_DIR = (math.cos(math.radians(HC)), math.sin(math.radians(HC)))
_PERP = (-math.sin(math.radians(HC)), math.cos(math.radians(HC)))
WATER_Z = -3750.0
CUT_KEEP = 13.0            # cable samples stay this far (deg) off the channel centre
CORRIDOR_HALF = 800.0       # 8 m clear of every building and tree crown, each side and above/below
CABLE_OVER_GROUND = 500.0   # cable stays this far over the traced ground
PORT_EXCL = (9000.0, 25000.0, 11000.0, 33000.0)  # port search water + 3 m (par_island_clubs.py)

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
PALM = "/Game/Exterior/Props/SM_ext_palm"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"
TYRE = "/Game/City/Traffic/SM_Traf_Tyre_std"
RIM = "/Game/City/Traffic/SM_Traf_Rim_std"
ROUND = "/Game/City/StreetLife/SM_Lifex_RoundPlanter"

# Existing materials only; every path was checked under unreal/Content/ on this branch.
MATS = {
    "limestone": ["/Game/City/RealBuildings/M_RBT_Limestone"],
    "stone": ["/Game/City/Plazas/M_PLZ_Stone"],
    "stonew": ["/Game/Bay/MI_Bay_StoneWhite"],
    "glass": ["/Game/City/Storefronts/M_SF_Glass"],
    "warm": ["/Game/City/Shops/M_SHOP_WarmGlass"],
    "black": ["/Game/Materials/Exterior/M_Ext_Black"],
    "blackmetal": ["/Game/City/Storefronts/M_SF_BlackMetal"],
    "steel": ["/Game/City/StreetLife/M_Lifex_BrushedSteel"],
    "brass": ["/Game/City/Storefronts/M_SF_BrassGold"],
    "bulb": ["/Game/City/StreetLife/M_Lifex_BulbWarm"],
    "leaf": ["/Game/City/StreetLife/M_Lifex_Leaf"],
    "soil": ["/Game/City/StreetLife/M_Lifex_Soil"],
    "planter": ["/Game/City/StreetLife/M_Lifex_PlanterStone"],
    "cream": ["/Game/City/StreetLife/M_Lifex_UmbCream"],
    "sand": ["/Game/Bay/M_Bay_Sand"],
    "sign": ["/Game/City/RealBuildings/M_RBT_PavilionGlow"],
    "tyre": ["/Game/City/Traffic/M_Traf_Tyre"],
    "rim": ["/Game/City/Traffic/M_Traf_Rim_std"],
    "lens": ["/Game/City/StreetLife/M_Lifex_UplightLens"],
}

M = {}
L = []
COUNT = {}

CLEAR = None
B = None


def log(msg):
    L.append(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    for key, paths in MATS.items():
        for i, path in enumerate(paths):
            if not eal.does_asset_exist(path):
                continue
            mat = unreal.load_asset(path)
            if mat is not None:
                M[key] = mat
                if i:
                    log("material %s: first choice missing, using %s" % (key, path))
                break
        else:
            raise RuntimeError("no existing material for '%s' (tried %s)" % (key, ", ".join(paths)))
    for path in (PALM, SHRUB, TYRE, RIM, ROUND):
        if not eal.does_asset_exist(path):
            raise RuntimeError("required mesh missing: %s" % path)
    log("materials: %d existing assets loaded, none created; palm, shrub, tyre, rim and round-planter meshes present" % len(M))


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(float(x), float(y), float(z)),
                            unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)),
                            unreal.Vector(float(sx), float(sy), float(sz)))


def beam_t(p, q, w, h=None):
    """Transform for a box whose local +x runs p -> q, section w (y) x h (z)."""
    h = w if h is None else h
    dx, dy, dz = q[0] - p[0], q[1] - p[1], q[2] - p[2]
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    if ln < 1e-3:
        return None
    yaw = math.degrees(math.atan2(dy, dx))
    pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
    return xform((p[0] + q[0]) / 2.0, (p[1] + q[1]) / 2.0, (p[2] + q[2]) / 2.0,
                 yaw=yaw, pitch=pitch, sx=ln / 100.0, sy=w / 100.0, sz=h / 100.0)


class Batch:
    """Queues instances by part key (one mesh + one material per key) and flushes to ISM actors."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def put(self, key, mesh, mat, t, shadow=True):
        if t is None:
            return
        e = self.q.setdefault(key, [mesh, mat, [], True])
        if not shadow:
            e[3] = False
        e[2].append(t)

    def box(self, key, mat, x0, x1, y0, y1, z0, z1, yaw=0.0, shadow=True):
        x0, x1 = sorted((x0, x1))
        y0, y1 = sorted((y0, y1))
        z0, z1 = sorted((z0, z1))
        if x1 - x0 < 0.05 or y1 - y0 < 0.05 or z1 - z0 < 0.05:
            return
        self.put(key, CUBE, mat,
                 xform((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0, yaw,
                       (x1 - x0) / 100.0, (y1 - y0) / 100.0, (z1 - z0) / 100.0), shadow)

    def obox(self, key, mat, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        if min(sx, sy, sz) < 0.05:
            return
        self.put(key, CUBE, mat, xform(x, y, z, yaw, sx / 100.0, sy / 100.0, sz / 100.0,
                                       pitch=pitch, roll=roll), shadow)

    def cyl(self, key, mat, x, y, z0, z1, r, shadow=True):
        if r < 0.3 or abs(z1 - z0) < 0.3:
            return
        self.put(key, CYL, mat,
                 xform(x, y, (z0 + z1) / 2.0, 0.0, r / 50.0, r / 50.0, abs(z1 - z0) / 100.0), shadow)

    def ell(self, key, mat, x, y, z, rx, ry, rz, shadow=True):
        if min(rx, ry, rz) < 0.3:
            return
        self.put(key, SPHERE, mat, xform(x, y, z, 0.0, rx / 50.0, ry / 50.0, rz / 50.0), shadow)

    def beam(self, key, mat, p, q, w, h=None, shadow=True):
        self.put(key, CUBE, mat, beam_t(p, q, w, h), shadow)

    def mesh(self, key, path, mat, x, y, z, yaw=0.0, s=1.0, sy=None, sz=None, shadow=True):
        # Traffic-kit meshes are a 100 cm box at scale 1, so per-axis scales size
        # real parts (a 20 cm wheel 5 cm wide is s=0.20, sy=0.05, sz=0.20).
        self.put(key, path, mat, xform(x, y, z, yaw, s,
                                       s if sy is None else sy, s if sz is None else sz), shadow)

    def text(self, label, txt, x, y, z, yaw, size):
        self.texts.append((label, txt, x, y, z, yaw, size))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def flush(self):
        so = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
        n = 0
        for key, (mesh, mat, ts, shadow) in sorted(self.q.items(),
                                                  key=lambda kv: kv[0]):
            sm = unreal.load_asset(mesh)
            if sm is None:
                log("mesh %s did not load: %s skipped" % (mesh, key))
                continue
            a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
            root = so.k2_gather_subobject_data_for_instance(a)[0]
            res = so.add_new_subobject(unreal.AddNewSubobjectParams(
                parent_handle=root, new_class=unreal.InstancedStaticMeshComponent,
                blueprint_context=None))
            handle = res[0] if isinstance(res, tuple) else res
            comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(
                so.k2_find_subobject_data_from_handle(handle))
            comp.set_static_mesh(sm)
            if mat is not None:
                comp.set_material(0, M[mat])
            # Emissive trims never cast shadows (Map Check: no shadows a light doesn't need).
            if mat in ("bulb", "warm", "sign", "lens"):
                shadow = False
            comp.set_editor_property("cast_shadow", bool(shadow))
            a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
            for m_ in comp.get_materials():
                if m_ is not None:
                    mel.set_base_material_usage(m_.get_base_material(),
                                                unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
            comp.set_mobility(unreal.ComponentMobility.STATIC)
            comp.add_instances(list(ts), False, True)
            a.set_actor_label(P + key)
            a.set_folder_path(FOLDER)
            n += len(ts)
        log("flushed %d instances in %d actors" % (n, len(self.q)))
        bump("instances", n)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, txt, x, y, z, yaw, size):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces."""
    a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                   unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", txt)
    except Exception:  # noqa: BLE001
        c.set_text(txt)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color", unreal.Color(r=255, g=240, b=210, a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as ex:  # noqa: BLE001
        log("text alignment not set for %s: %s" % (label, ex))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    a = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


class Frame:
    """Local frame at (ox, oy) turned by yaw: lx forward, ly across, z0 up from."""

    def __init__(self, ox, oy, yaw, z0=0.0):
        self.ox, self.oy, self.yaw, self.z0 = ox, oy, yaw, z0
        a = math.radians(yaw)
        self.c, self.s = math.cos(a), math.sin(a)

    def world(self, lx, ly):
        return (self.ox + self.c * lx - self.s * ly,
                self.oy + self.s * lx + self.c * ly)

    def box(self, key, mat, lx0, lx1, ly0, ly1, z0, z1):
        (x0, y0), (x1, y1) = self.world(lx0, ly0), self.world(lx1, ly1)
        B.box(key, mat, x0, x1, y0, y1, self.z0 + z0, self.z0 + z1, self.yaw)

    def cyl(self, key, mat, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        B.cyl(key, mat, x, y, self.z0 + z0, self.z0 + z1, r)

    def beam(self, key, mat, p, q, w, h=None):
        w0 = self.world(p[0], p[1])
        w1 = self.world(q[0], q[1])
        B.beam(key, mat, (w0[0], w0[1], self.z0 + p[2]), (w1[0], w1[1], self.z0 + q[2]), w, h)

    def mesh(self, key, path, mat, lx, ly, z, s=1.0, sy=None, sz=None, dyaw=0.0):
        x, y = self.world(lx, ly)
        B.mesh(key, path, mat, x, y, self.z0 + z, self.yaw + dyaw, s, sy, sz)

    def text(self, label, txt, lx, ly, z, size, dyaw=0.0):
        x, y = self.world(lx, ly)
        B.text(label, txt, x, y, self.z0 + z, self.yaw + dyaw, size)

    def light(self, label, lx, ly, z, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        B.light(label, x, y, self.z0 + z, intensity, radius, rgb)

    def aabb(self, lx0, lx1, ly0, ly1):
        pts = [self.world(lx, ly) for lx in (lx0, lx1) for ly in (ly0, ly1)]
        return (min(p[0] for p in pts), max(p[0] for p in pts),
                min(p[1] for p in pts), max(p[1] for p in pts))


# ------------------------------------------------------------------ siting
def chan_xy(u, off_deg, side):
    """World x, y for channel coords: u along, off_deg across on `side` (-1 SE, +1 NW)."""
    v = side * u * math.tan(math.radians(off_deg))
    return (u * _DIR[0] + v * _PERP[0], u * _DIR[1] + v * _PERP[1])


def chan_off(x, y):
    """Angular distance (deg) of x, y off the channel centre line."""
    u = x * _DIR[0] + y * _DIR[1]
    v = x * _PERP[0] + y * _PERP[1]
    if abs(u) < 1.0:
        return 90.0
    return abs(math.degrees(math.atan2(v, u)))


def in_port(x, y):
    return PORT_EXCL[0] <= x <= PORT_EXCL[1] and PORT_EXCL[2] <= y <= PORT_EXCL[3]


PLANS = [
    # (key, side, u, run name, bar name)
    ("skyfall", -1.0, 58000.0, "SKYFALL RUN", "AER BAR"),
    ("kea", 1.0, 52000.0, "KEA SKY RIDE", "NUBE LOUNGE"),
    ("marisol", -1.0, 68000.0, "MARISOL FLYER", "VIENTO BAR"),
]
OFF_LAUNCH = (30.0, 27.0, 33.0, 26.0, 34.0)
OFF_LAND = (17.0, 15.0, 19.0)
DU_TRY = (0.0, -4000.0, 4000.0, -8000.0, 8000.0)

LX_HALF_L = 1500.0   # launch site half extents along the run (front)
LX_BACK_L = 6000.0    # launch site extent back (stairs run down the hill behind the tower)
LY_HALF_L = 1100.0   # launch site half extents across
LX_HALF_E = 1300.0
LX_BACK_E = 2600.0
LY_HALF_E = 1000.0
DECK_H_L = 1400.0    # launch deck over launch ground
DECK_H_E = 450.0     # landing deck over landing ground


def site_corners(cx, cy, yaw, hx, hy):
    f = Frame(cx, cy, yaw)
    return [f.world(qx, qy) for qx in (-hx, 0.0, hx) for qy in (-hy, 0.0, hy)]


def check_candidate(key, side, u, off_l, off_e):
    """Full pre-check for one launch/landing pair. Returns a build dict or (None, why)."""
    ax, ay = chan_xy(u, off_l, side)
    ex, ey = chan_xy(u, off_e, side)
    dx, dy = ex - ax, ey - ay
    run = math.hypot(dx, dy)
    if run < 6000.0:
        return None, "run only %.0f cm" % run
    yaw_l = math.degrees(math.atan2(dy, dx))
    yaw_e = yaw_l + 180.0
    if yaw_e > 180.0:
        yaw_e -= 360.0
    for (x, y, what) in ((ax, ay, "launch"), (ex, ey, "landing")):
        if RWK.rw_keepout(x, y):
            return None, "%s inside the River Walk keep-out" % what
        if in_port(x, y):
            return None, "%s inside the port search water" % what
    gl = CLEAR.ground(ax, ay)
    ge = CLEAR.ground(ex, ey)
    if gl is None:
        return None, "launch: no ground traced"
    if ge is None:
        return None, "landing: no ground traced"
    if gl <= WATER_Z + 50.0:
        return None, "launch traced %.0f at the water line" % gl
    if ge <= WATER_Z + 50.0:
        return None, "landing traced %.0f at the water line" % ge
    # Slope under each pad: corners stay within what the legs and stairs can step into.
    for (cx, cy, yaw, hx, hy, what, allow) in (
            (ax, ay, yaw_l, LX_HALF_L, LY_HALF_L, "launch", 700.0),
            (ex, ey, yaw_e, LX_HALF_E, LY_HALF_E, "landing", 400.0)):
        zs = []
        for (wx, wy) in site_corners(cx, cy, yaw, hx, hy):
            z = CLEAR.ground(wx, wy)
            if z is None or z <= WATER_Z + 50.0:
                return None, "%s: no dry ground at a pad corner" % what
            zs.append(z)
        if max(zs) - min(zs) > allow:
            return None, "%s: pad ground range %.0f too steep" % (what, max(zs) - min(zs))
    # Cable endpoints (at the head frames) and sag.
    deck_l = gl + DECK_H_L
    deck_e = ge + DECK_H_E
    ca, sa = math.cos(math.radians(yaw_l)), math.sin(math.radians(yaw_l))
    cb, sb = math.cos(math.radians(yaw_e)), math.sin(math.radians(yaw_e))
    s = (ax + ca * 395.0, ay + sa * 395.0, deck_l + 350.0)
    e = (ex + cb * 292.0, ey + sb * 292.0, deck_e + 300.0)
    span = math.hypot(e[0] - s[0], e[1] - s[1])
    sag = min(0.02 * span, 450.0)

    def cable_z(t):
        return s[2] + (e[2] - s[2]) * t - sag * 4.0 * t * (1.0 - t)

    # Corridor: same bank (never crosses the cut, so never in a shipping lane), off the
    # keep-out and the port water, 8 m clear of buildings and crowns, cable over ground.
    n = max(4, int(span / 800.0))
    for i in range(1, n):
        t = i / n
        x = s[0] + (e[0] - s[0]) * t
        y = s[1] + (e[1] - s[1]) * t
        cz = cable_z(t)
        if RWK.rw_keepout(x, y):
            return None, "corridor sample %d inside the River Walk keep-out" % i
        if chan_off(x, y) < CUT_KEEP:
            return None, "corridor sample %d inside the channel cut" % i
        if in_port(x, y):
            return None, "corridor sample %d inside the port search water" % i
        gz = CLEAR.ground(x, y)
        if gz is None or gz <= WATER_Z + 50.0:
            return None, "corridor sample %d: no dry ground under the cable" % i
        if cz - gz < CABLE_OVER_GROUND:
            return None, "corridor sample %d: cable only %.0f over ground" % (i, cz - gz)
        why = CLEAR.blocked_by(x - CORRIDOR_HALF, x + CORRIDOR_HALF,
                               y - CORRIDOR_HALF, y + CORRIDOR_HALF,
                               cz - CORRIDOR_HALF, cz + CORRIDOR_HALF, margin=0.0)
        if why is not None:
            return None, "corridor sample %d blocked by %s" % (i, why)
    fl = Frame(ax, ay, yaw_l)
    fe = Frame(ex, ey, yaw_e)
    # Stair feet: the stairs run down the back (-lx) to the ground; the site boxes
    # reach back far enough to include the whole stair mass and its foot.
    foot_lx_l = -900.0 - 900.0
    fg = CLEAR.ground(*fl.world(foot_lx_l, 0.0))
    if fg is None or fg <= WATER_Z + 50.0:
        fg = gl
    if fg < deck_l - 100.0:
        foot_lx_l = -900.0 - ((deck_l - fg) * 1.6 + 200.0) - 300.0
        fg2 = CLEAR.ground(*fl.world(foot_lx_l, 0.0))
        if fg2 is not None and fg2 > WATER_Z + 50.0:
            fg = fg2
    foot_lx_e = -700.0 - 700.0
    hg = CLEAR.ground(*fe.world(foot_lx_e, 0.0))
    if hg is None or hg <= WATER_Z + 50.0:
        hg = ge
    if hg < deck_e - 100.0:
        foot_lx_e = -700.0 - ((deck_e - hg) * 1.6 + 200.0) - 300.0
        hg2 = CLEAR.ground(*fe.world(foot_lx_e, 0.0))
        if hg2 is not None and hg2 > WATER_Z + 50.0:
            hg = hg2
    x0, x1, y0, y1 = fl.aabb(min(foot_lx_l, -LX_BACK_L), LX_HALF_L, -LY_HALF_L, LY_HALF_L)
    a0, a1, b0, b1 = fe.aabb(min(foot_lx_e, -LX_BACK_E), LX_HALF_E, -LY_HALF_E, LY_HALF_E)
    lb = (x0, x1, y0, y1, gl - 200.0, deck_l + 900.0)
    eb = (a0, a1, b0, b1, ge - 200.0, deck_e + 900.0)
    # Stair mass boxes: the pad check above already covers the decks; the stairs run
    # past it, so check their own corridor too.
    for (f, lx0, lx1, base, top, what) in (
            (fl, foot_lx_l, -900.0, min(gl, fg) - 100.0, deck_l + 150.0, "launch stairs"),
            (fe, foot_lx_e, -700.0, min(ge, hg) - 100.0, deck_e + 150.0, "landing stairs")):
        sx0, sx1, sy0, sy1 = f.aabb(lx0, lx1, -150.0, 150.0)
        why = CLEAR.blocked_by(sx0, sx1, sy0, sy1, base, top, margin=50.0)
        if why is not None:
            return None, "%s blocked by %s" % (what, why)
    for (qx0, qx1, qy0, qy1, qz0, qz1, what) in (lb + ("launch pad",), eb + ("landing pad",)):
        why = CLEAR.blocked_by(qx0, qx1, qy0, qy1, qz0, qz1, margin=50.0)
        if why is not None:
            return None, "%s blocked by %s" % (what, why)
    return {"key": key, "side": side, "u": u, "off_l": off_l, "off_e": off_e,
            "ax": ax, "ay": ay, "ex": ex, "ey": ey, "yaw_l": yaw_l, "yaw_e": yaw_e,
            "gl": gl, "ge": ge, "deck_l": deck_l, "deck_e": deck_e,
            "s": s, "e": e, "span": span, "sag": sag, "cable_z": cable_z,
            "launch_box": lb, "land_box": eb,
            "foot_lx_l": foot_lx_l, "foot_g_l": fg,
            "foot_lx_e": foot_lx_e, "foot_g_e": hg}, ""


def find_site(key, side, u):
    for du in DU_TRY:
        for off_l in OFF_LAUNCH:
            for off_e in OFF_LAND:
                if off_l <= off_e + 4.0:
                    continue
                spec, why = check_candidate(key, side, u + du, off_l, off_e)
                if spec is not None:
                    if du or off_l != OFF_LAUNCH[0] or off_e != OFF_LAND[0]:
                        log("%s: preferred spot blocked, using u %d off %.0f->%.0f" %
                            (key, u + du, off_l, off_e))
                    return spec
                log("%s: candidate u %d off %.0f->%.0f skipped: %s" % (key, u + du, off_l, off_e, why))
    return None


# ------------------------------------------------------------------ builders
def build_stairs(f, tag, lx0, direction, width, top_z, foot_z, base_z):
    """Solid stepped stone stair mass from deck edge lx0 down to the ground.

    All heights are relative to the frame (f.z0 is the deck). Returns True when the
    stairs were built, False when the foot ground is at or above the deck (caller
    then keeps the rail closed and logs it)."""
    if top_z <= foot_z + 100.0:
        return False
    steps = max(3, int((top_z - foot_z) / 22.0))
    total = abs(top_z - foot_z) * 1.6 + 200.0
    tread = total / steps
    for i in range(steps):
        zt = top_z - (top_z - foot_z) * (i + 1) / steps
        a0 = lx0 + direction * (i * tread)
        a1 = lx0 + direction * ((i + 1) * tread + 20.0)
        lo, hi = (a0, a1) if direction > 0 else (a1, a0)
        f.box(tag + "_stair", "stone", lo, hi, -width / 2.0, width / 2.0, base_z, zt)
    p0 = (lx0, -width / 2.0 - 15.0, top_z + 20.0)
    p1 = (lx0 + direction * (total + 20.0), -width / 2.0 - 15.0, foot_z + 20.0)
    f.beam(tag + "_cheek_l", "stonew", p0, p1, 30.0, 90.0)
    p0 = (lx0, width / 2.0 + 15.0, top_z + 20.0)
    p1 = (lx0 + direction * (total + 20.0), width / 2.0 + 15.0, foot_z + 20.0)
    f.beam(tag + "_cheek_r", "stonew", p0, p1, 30.0, 90.0)
    for sxn in (-1.0, 1.0):
        p0 = (lx0, sxn * (width / 2.0 + 15.0), top_z + 110.0)
        p1 = (lx0 + direction * (total + 20.0), sxn * (width / 2.0 + 15.0), foot_z + 110.0)
        f.beam(tag + "_rail", "steel", p0, p1, 8.0, 8.0)
    # Rail posts down to the treads so the handrail never floats.
    npost = max(2, steps // 6)
    for k in range(npost + 1):
        lx = lx0 + direction * (total * k / npost)
        zt = top_z - (top_z - foot_z) * k / npost
        for sxn in (-1.0, 1.0):
            f.box(tag + "_rail_post", "steel", lx - 4.0, lx + 4.0,
                  sxn * (width / 2.0 + 15.0) - 4.0, sxn * (width / 2.0 + 15.0) + 4.0,
                  zt, zt + 110.0)
    return True


def build_glass_rail(f, tag, lx0, lx1, ly0, ly1, z, back_gap=0.0):
    """Glass view rail with a steel top rail; the back side leaves a stair gap."""
    h = 110.0
    f.box(tag + "_rail_f", "glass", lx1 - 4.0, lx1, ly0, ly1, z, z + h)
    if back_gap > 0.0:
        f.box(tag + "_rail_b1", "glass", lx0, lx0 + 4.0, ly0, -back_gap / 2.0, z, z + h)
        f.box(tag + "_rail_b2", "glass", lx0, lx0 + 4.0, back_gap / 2.0, ly1, z, z + h)
    else:
        f.box(tag + "_rail_b", "glass", lx0, lx0 + 4.0, ly0, ly1, z, z + h)
    f.box(tag + "_rail_l", "glass", lx0, lx1, ly0, ly0 + 4.0, z, z + h)
    f.box(tag + "_rail_r", "glass", lx0, lx1, ly1 - 4.0, ly1, z, z + h)
    f.box(tag + "_rail_t", "steel", lx0, lx1, ly0, ly0 + 8.0, z + h, z + h + 8.0)
    f.box(tag + "_rail_t2", "steel", lx0, lx1, ly1 - 8.0, ly1, z + h, z + h + 8.0)
    f.box(tag + "_rail_t3", "steel", lx0, lx0 + 8.0, ly0, ly1, z + h, z + h + 8.0)
    f.box(tag + "_rail_t4", "steel", lx1 - 8.0, lx1, ly0, ly1, z + h, z + h + 8.0)


def build_bar(f, tag, cx, back):
    """Bar counter along ly at lx cx, barkeep side toward back."""
    f.box(tag + "_counter", "limestone", cx - 55.0, cx + 55.0, -330.0, 330.0, 0.0, 105.0)
    f.box(tag + "_counter_top", "stonew", cx - 65.0, cx + 65.0, -340.0, 340.0, 105.0, 111.0)
    f.box(tag + "_counter_glow", "bulb", cx + 55.0, cx + 59.0, -325.0, 325.0, 8.0, 24.0)
    f.box(tag + "_backwall", "black", back - 20.0, back + 20.0, -330.0, 330.0, 0.0, 260.0)
    f.box(tag + "_backshelf", "warm", back - 45.0, back + 5.0, -330.0, 330.0, 120.0, 126.0)
    f.box(tag + "_backshelf2", "warm", back - 45.0, back + 5.0, -330.0, 330.0, 190.0, 196.0)
    for i in range(11):
        f.cyl(tag + "_bottle", "bulb", back - 32.0, -300.0 + i * 60.0, 126.0, 150.0, 5.0)
    for i in range(9):
        f.cyl(tag + "_bottle2", "warm", back - 32.0, -240.0 + i * 60.0, 196.0, 222.0, 5.5)
    for i in range(5):
        ly = -240.0 + i * 120.0
        f.cyl(tag + "_stool_seat", "blackmetal", cx + 130.0, ly, 62.0, 70.0, 24.0)
        f.cyl(tag + "_stool_leg", "steel", cx + 130.0, ly, 0.0, 62.0, 4.0)


def build_pergola(f, tag, lx0, lx1, ly0, ly1, z, slats=9):
    for lx in (lx0, lx1):
        for ly in (ly0, ly1):
            f.box(tag + "_post", "blackmetal", lx - 12.0, lx + 12.0, ly - 12.0, ly + 12.0, z - 300.0, z)
    for i in range(slats):
        lx = lx0 + (lx1 - lx0) * (i + 0.5) / slats
        f.box(tag + "_slat", "steel", lx - 5.0, lx + 5.0, ly0 - 20.0, ly1 + 20.0, z, z + 10.0)


def build_festoon(f, tag, corners, z, pole_h=340.0, step=160.0):
    """Festoon poles at the loop corners and bulb strings sagging between them."""
    for (lx, ly) in corners:
        f.box(tag + "_fest_pole", "blackmetal", lx - 6.0, lx + 6.0, ly - 6.0, ly + 6.0, 0.0, pole_h)
    pts = []
    loop = corners + corners[:1]
    for k in range(len(corners)):
        ax, ay = f.world(*loop[k])
        bx, by = f.world(*loop[k + 1])
        seg = math.hypot(bx - ax, by - ay)
        npt = max(2, int(seg / step))
        for i in range(npt):
            t = i / npt
            sag = 60.0 * 4.0 * t * (1.0 - t)
            pts.append((ax + (bx - ax) * t, ay + (by - ay) * t, f.z0 + z - sag))
    if pts:
        p0 = pts[0]
        for p1 in pts[1:] + pts[:1]:
            B.beam(tag + "_wire", "black", p0, p1, 2.0, 2.0)
            p0 = p1
    for (x, y, zc) in pts:
        B.ell(tag + "_bulb", "bulb", x, y, zc - 10.0, 6.0, 6.0, 8.0)


def build_planter_palm(f, tag, lx, ly, z, s=0.85, shrub_only=False):
    # Real lathe-turned round planter (street_life's mesh, ~110 cm across at s=0.9)
    # instead of an engine box, with soil and a shrub or palm on top.
    f.mesh(tag + "_planter", ROUND, "planter", lx, ly, z, s=0.9)
    f.cyl(tag + "_soil", "soil", lx, ly, z + 40.0, z + 47.0, 46.0)
    if shrub_only:
        x, y = f.world(lx, ly)
        B.mesh(tag + "_shrub", SHRUB, "leaf", x, y, f.z0 + z + 46.0, f.yaw, 1.1)
    else:
        f.mesh(tag + "_palm", PALM, None, lx, ly, z + 46.0, s=s)
    bump("planters")


def build_uplight(f, tag, lx, ly, z):
    """A small uplight body with an emissive lens beside a planter (lit detail, no light actor)."""
    f.cyl(tag + "_uplight_body", "black", lx, ly, z, z + 2.0, 8.0)
    f.cyl(tag + "_uplight_lens", "lens", lx, ly, z + 2.0, z + 3.5, 5.5)


def build_launch(spec, names):
    key, yaw_l = spec["key"], spec["yaw_l"]
    gl, deck_l = spec["gl"], spec["deck_l"]
    tag = "launch_%s" % key
    f = Frame(spec["ax"], spec["ay"], yaw_l, z0=deck_l)
    pad = Frame(spec["ax"], spec["ay"], yaw_l, z0=gl)
    pad.box(tag + "_pad", "stone", -900.0, 900.0, -800.0, 800.0, -120.0, 12.0)
    pad.box(tag + "_pad_edge", "stonew", -920.0, 920.0, -820.0, 820.0, -120.0, -96.0)
    for lx in (-700.0, 700.0):
        for ly in (-600.0, 600.0):
            wx, wy = f.world(lx, ly)
            gz = CLEAR.ground(wx, wy)
            if gz is None:
                gz = gl - 100.0
            bottom = gz - 100.0
            B.box(tag + "_leg", "steel", wx - 15.0, wx + 15.0, wy - 15.0, wy + 15.0,
                  bottom, deck_l - 20.0, yaw_l)
            bump("legs")
    f.box(tag + "_deck", "stone", -900.0, 900.0, -800.0, 800.0, -20.0, 0.0)
    f.box(tag + "_deck_inlay", "stonew", -840.0, 840.0, -740.0, 740.0, 0.0, 3.0)
    for syn in (-1.0, 1.0):
        f.beam(tag + "_brace", "blackmetal",
               (-700.0, syn * 600.0, -800.0), (700.0, syn * 600.0, -20.0), 14.0, 14.0)
        f.beam(tag + "_brace2", "blackmetal",
               (700.0, syn * 600.0, -800.0), (-700.0, syn * 600.0, -20.0), 14.0, 14.0)
        f.beam(tag + "_brace_s", "blackmetal",
               (syn * 700.0, -600.0, -800.0), (syn * 700.0, 600.0, -20.0), 14.0, 14.0)
    # Stairs down the back of the tower; the back rail leaves a gap for them.
    stairs = build_stairs(f, tag, -900.0, -1.0, 170.0, 0.0,
                           spec["foot_g_l"] - deck_l,
                           min(gl, spec["foot_g_l"]) - 100.0 - deck_l)
    back_gap = 260.0 if stairs else 0.0
    if not stairs:
        log("%s: launch stairs skipped, foot ground at/above the deck" % key)
    # Cable head frame at the front of the deck + queue rails on posts.
    f.box(tag + "_head_l", "blackmetal", 380.0, 410.0, -90.0, -60.0, 0.0, 350.0)
    f.box(tag + "_head_r", "blackmetal", 380.0, 410.0, 60.0, 90.0, 0.0, 350.0)
    f.box(tag + "_head_top", "blackmetal", 360.0, 430.0, -110.0, 110.0, 330.0, 360.0)
    # Queue rails on posts in front of the bar (they stop short of the counter so the
    # steel never runs through the stone) guiding guests to the launch head.
    for syn in (-1.0, 1.0):
        f.box(tag + "_queue", "steel", -420.0, 300.0, syn * 320.0 - 4.0, syn * 320.0 + 4.0, 95.0, 103.0)
        for qx in (-400.0, -100.0, 200.0):
            f.box(tag + "_queue_post", "steel", qx - 4.0, qx + 4.0,
                  syn * 320.0 - 4.0, syn * 320.0 + 4.0, 0.0, 95.0)
    # Lounge bar at the back of the deck, facing the view (+lx, downhill).
    build_bar(f, tag + "_bar", -500.0, -780.0)
    build_pergola(f, tag + "_perg", -850.0, -150.0, -400.0, 400.0, 300.0)
    for syn in (-1.0, 1.0):
        f.box(tag + "_sofa", "black", -700.0, -500.0, syn * 380.0 - 45.0, syn * 380.0 + 45.0, 3.0, 45.0)
        f.box(tag + "_sofa_back", "black", -700.0, -680.0, syn * 380.0 - 45.0, syn * 380.0 + 45.0, 45.0, 110.0)
        f.box(tag + "_sofa_seat", "cream", -680.0, -520.0, syn * 380.0 - 40.0, syn * 380.0 + 40.0, 45.0, 58.0)
        f.cyl(tag + "_hightable", "steel", -300.0, syn * 250.0, 3.0, 105.0, 5.0)
        f.cyl(tag + "_hightop", "stonew", -300.0, syn * 250.0, 105.0, 111.0, 45.0)
    build_glass_rail(f, tag, -900.0, 900.0, -800.0, 800.0, 3.0, back_gap=back_gap)
    for (lx, ly) in ((-800.0, -700.0), (-800.0, 700.0), (800.0, -700.0), (800.0, 700.0)):
        build_planter_palm(f, tag, lx, ly, 3.0, shrub_only=True)
        build_uplight(f, tag, lx - (85.0 if lx > 0.0 else -85.0),
                      ly - (85.0 if ly > 0.0 else -85.0), 3.0)
    build_festoon(f, tag, [(-850.0, -750.0), (850.0, -750.0), (850.0, 750.0), (-850.0, 750.0)], 320.0)
    # Sign panel rides on the bar back wall, lit name facing the guests (+lx),
    # tucked under the pergola slats.
    f.box(tag + "_sign_back", "sign", -762.0, -750.0, -250.0, 250.0, 240.0, 294.0)
    f.text(tag + "_sign", names[0], -746.0, 0.0, 267.0, 45.0)
    f.light(tag + "_light", -500.0, 0.0, 280.0, 600.0, 1500.0)
    log("%s: launch tower at (%.0f, %.0f) deck %.0f, bar, pergola, sign '%s'" %
        (key, spec["ax"], spec["ay"], deck_l, names[0]))
    log("%s: queue rails start at lx -420, clear of the bar counter" % key)
    bump("launch")


def build_landing(spec, names):
    key, yaw_e = spec["key"], spec["yaw_e"]
    ge, deck_e = spec["ge"], spec["deck_e"]
    tag = "land_%s" % key
    f = Frame(spec["ex"], spec["ey"], yaw_e, z0=deck_e)
    for lx in (-550.0, 550.0):
        for ly in (-450.0, 450.0):
            wx, wy = f.world(lx, ly)
            gz = CLEAR.ground(wx, wy)
            if gz is None:
                gz = ge - 100.0
            bottom = gz - 100.0
            B.box(tag + "_post", "steel", wx - 12.0, wx + 12.0, wy - 12.0, wy + 12.0,
                  bottom, deck_e - 15.0, yaw_e)
            bump("posts")
    f.box(tag + "_deck", "stonew", -700.0, 700.0, -600.0, 600.0, -15.0, 0.0)
    f.box(tag + "_sand", "sand", -650.0, -100.0, -550.0, 550.0, 0.0, 4.0)
    stairs = build_stairs(f, tag, -700.0, -1.0, 150.0, 0.0,
                           spec["foot_g_e"] - deck_e,
                           min(ge, spec["foot_g_e"]) - 80.0 - deck_e)
    back_gap = 230.0 if stairs else 0.0
    if not stairs:
        log("%s: landing stairs skipped, foot ground at/above the deck" % key)
    f.box(tag + "_catch_l", "blackmetal", 280.0, 305.0, -80.0, -55.0, 0.0, 300.0)
    f.box(tag + "_catch_r", "blackmetal", 280.0, 305.0, 55.0, 80.0, 0.0, 300.0)
    f.box(tag + "_catch_top", "blackmetal", 260.0, 325.0, -95.0, 95.0, 280.0, 305.0)
    f.box(tag + "_brake", "brass", 180.0, 240.0, -40.0, 40.0, 240.0, 280.0)
    build_bar(f, tag + "_bar", -350.0, -560.0)
    for syn in (-1.0, 1.0):
        # Umbrella pole stands behind the daybed (lx -80) so it never pierces the
        # lounger; the canopy shades the daybed.
        f.cyl(tag + "_umb_pole", "steel", -80.0, syn * 350.0, 0.0, 260.0, 5.0)
        x, y = f.world(-80.0, syn * 350.0)
        B.ell(tag + "_umb", "cream", x, y, deck_e + 262.0, 150.0, 150.0, 45.0)
        B.cyl(tag + "_umb_finial", "steel", x, y, deck_e + 300.0, deck_e + 322.0, 4.0)
        f.box(tag + "_daybed", "black", -50.0, 190.0, syn * 350.0 - 55.0, syn * 350.0 + 55.0, 0.0, 40.0)
        f.box(tag + "_daybed_top", "cream", -40.0, 180.0, syn * 350.0 - 48.0, syn * 350.0 + 48.0, 40.0, 55.0)
        f.box(tag + "_sidetable", "steel", 220.0, 260.0, syn * 350.0 - 20.0, syn * 350.0 + 20.0, 0.0, 50.0)
        build_planter_palm(f, tag + "_palm%d" % (1 if syn < 0 else 2), -600.0, syn * 480.0, 0.0,
                           shrub_only=True)
        build_uplight(f, tag, -515.0, syn * 395.0, 0.0)
    # Ground palms framing the deck front, in stone planters traced to the ground.
    gf = Frame(spec["ex"], spec["ey"], yaw_e, z0=0.0)
    for (plx, ply) in ((1000.0, -700.0), (1000.0, 700.0)):
        wx, wy = gf.world(plx, ply)
        gz = CLEAR.ground(wx, wy)
        if gz is None or gz <= WATER_Z + 50.0:
            log("%s: ground palm at (%.0f, %.0f) skipped, no dry ground" % (key, wx, wy))
            continue
        B.box(tag + "_gplanter", "planter", wx - 90.0, wx + 90.0, wy - 90.0, wy + 90.0,
              gz - 60.0, gz + 80.0, yaw_e)
        B.box(tag + "_gsoil", "soil", wx - 75.0, wx + 75.0, wy - 75.0, wy + 75.0,
              gz + 60.0, gz + 80.0, yaw_e)
        B.mesh(tag + "_gpalm", PALM, None, wx, wy, gz + 80.0, yaw_e, 0.85)
        bump("planters")
        ux, uy = gf.world(plx - 130.0, ply - (130.0 if ply > 0.0 else -130.0))
        ug = CLEAR.ground(ux, uy)
        if ug is None or ug <= WATER_Z + 50.0:
            log("%s: ground uplight at (%.0f, %.0f) skipped, no dry ground" % (key, ux, uy))
        else:
            B.cyl(tag + "_guplight_body", "black", ux, uy, ug, ug + 2.0, 8.0)
            B.cyl(tag + "_guplight_lens", "lens", ux, uy, ug + 2.0, ug + 3.5, 5.5)
    build_glass_rail(f, tag, -700.0, 700.0, -600.0, 600.0, 0.0, back_gap=back_gap)
    build_festoon(f, tag, [(-650.0, -550.0), (650.0, -550.0), (650.0, 550.0), (-650.0, 550.0)], 300.0)
    # Sign panel rides on the beach bar back wall, lit name facing the guests (+lx).
    f.box(tag + "_sign_back", "sign", -542.0, -530.0, -200.0, 200.0, 258.0, 312.0)
    f.text(tag + "_sign", names[1], -526.0, 0.0, 285.0, 45.0)
    f.light(tag + "_light", -350.0, 0.0, 260.0, 500.0, 1300.0)
    log("%s: landing deck at (%.0f, %.0f) deck %.0f, beach bar, sign '%s'" %
        (key, spec["ex"], spec["ey"], deck_e, names[1]))
    log("%s: umbrella poles/canopies at lx -80, clear of the daybeds" % key)
    bump("landing")


def build_cable(spec):
    key = spec["key"]
    tag = "cable_%s" % key
    s, e, sag = spec["s"], spec["e"], spec["sag"]
    yaw = math.degrees(math.atan2(e[1] - s[1], e[0] - s[0]))

    def pt(t):
        return (s[0] + (e[0] - s[0]) * t,
                s[1] + (e[1] - s[1]) * t,
                s[2] + (e[2] - s[2]) * t - sag * 4.0 * t * (1.0 - t))

    span = math.hypot(e[0] - s[0], e[1] - s[1])
    n = max(8, int(span / 400.0))
    prev = pt(0.0)
    for i in range(1, n + 1):
        cur = pt(i / n)
        # Thin steel cable (4 cm reads as wire rope at distance), same centreline.
        B.beam(tag + "_span", "steel", prev, cur, 4.0, 4.0)
        prev = cur
    # Trolleys: three parked at the launch head, one waiting at the landing catch.
    for t in (0.004, 0.012, 0.020):
        build_trolley(tag, pt(t), yaw)
    build_trolley(tag + "_e", pt(0.985), yaw)
    log("%s: cable %.0f cm span, sag %.0f, 4 trolleys" % (key, span, sag))
    bump("cables")


# ------------------------------------------------------------------ ride contract (SWARM row 1193)
def ride_actor(label, x, y, z, yaw, tags, pitch=0.0):
    """One ride-contract actor (a station box, a route point or the harness seat) with its tags."""
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(x, y, z),
                                   unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw))
    a.set_actor_label(label)
    a.set_folder_path(FOLDER + "/Rides")
    a.set_editor_property("tags", [unreal.Name(t) for t in tags])
    bump("ride marks")


def ride_contract(spec):
    """One `cable` ride per run: a station box at each end, route points along the cable, a harness seat."""
    key = spec["key"]
    ride = P + "zip_" + key
    s, e, sag = spec["s"], spec["e"], spec["sag"]
    yaw = math.degrees(math.atan2(e[1] - s[1], e[0] - s[0]))
    fl = Frame(spec["ax"], spec["ay"], spec["yaw_l"], z0=spec["deck_l"])
    fe = Frame(spec["ex"], spec["ey"], spec["yaw_e"], z0=spec["deck_e"])
    for (f, tag) in ((fl, "launch"), (fe, "landing")):
        p = f.world(0.0, 0.0)
        ride_actor(f"{P}station_{key}_{tag}", p[0], p[1], f.z0, f.yaw,
                   ("WurkRideStation", "type:cable", "ride:" + ride))
    ride_actor(f"{P}car_{key}_1", s[0], s[1], s[2], yaw,
               ("WurkRideCar", "ride:" + ride, "car:1", "seat:62"))
    span = math.hypot(e[0] - s[0], e[1] - s[1])
    n = max(2, int(math.ceil(span / 400.0)))
    for i in range(n + 1):
        t = i / float(n)
        x = s[0] + (e[0] - s[0]) * t
        y = s[1] + (e[1] - s[1]) * t
        z = s[2] + (e[2] - s[2]) * t - sag * 4.0 * t * (1.0 - t)
        t2 = min(1.0, t + 0.01)
        z2 = s[2] + (e[2] - s[2]) * t2 - sag * 4.0 * t2 * (1.0 - t2)
        hx = (e[0] - s[0]) * (t2 - t)
        hy = (e[1] - s[1]) * (t2 - t)
        pitch = math.degrees(math.atan2(z2 - z, math.hypot(hx, hy))) if t < 1.0 else 0.0
        ride_actor(f"{P}trk_{ride}_{i:04d}", x, y, z, yaw,
                   ("WurkRidePoint", "i:%d" % i, "ride:" + ride), pitch=pitch)
    log("%s: ride %s, 2 stations, %d route points, 1 harness seat" % (key, ride, n + 1))


def build_trolley(tag, pos, yaw):
    """A zipline trolley: two real pulley wheels (Traffic-kit tyre + rim meshes,
    20 cm discs rolling along the cable) in a blackmetal side-plate frame, with the
    hanger strap and seat below. Same footprint as before."""
    x, y, z = pos
    ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    for dx in (-10.0, 10.0):
        wx, wy = x + ca * dx, y + sa * dx
        B.mesh(tag + "_tyre", TYRE, "tyre", wx, wy, z + 12.0, yaw, s=0.20, sy=0.05, sz=0.20)
        B.mesh(tag + "_rim", RIM, "rim", wx, wy, z + 12.0, yaw, s=0.20, sy=0.05, sz=0.20)
    for syn in (-1.0, 1.0):
        B.obox(tag + "_plate", "blackmetal", x - sa * syn * 4.0, y + ca * syn * 4.0,
               z + 12.0, 34.0, 3.0, 20.0, yaw=yaw)
    B.box(tag + "_strap", "black", x - 3.0, x + 3.0, y - 3.0, y + 3.0, z - 60.0, z + 2.0, yaw)
    B.box(tag + "_seat", "black", x - 25.0, x + 25.0, y - 20.0, y + 20.0, z - 90.0, z - 60.0, yaw)


# ------------------------------------------------------------------ run
def rects_overlap(a, b):
    return a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]


def destroy_own():
    n = 0
    for a in list(eas.get_all_level_actors()):
        try:
            label = a.get_actor_label()
        except Exception:  # noqa: BLE001
            continue
        if label.startswith(P):
            eas.destroy_actor(a)
            n += 1
    log("destroyed %d actors with prefix %s" % (n, P))
    bump("destroyed", n)


def run():
    global CLEAR, B
    load_materials()
    destroy_own()
    CLEAR = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    B = Batch()
    specs = []
    for (key, side, u, _run_name, _bar_name) in PLANS:
        spec = find_site(key, side, u)
        if spec is None:
            log("%s: NO CLEAR SITE, nothing built for this run" % key)
            continue
        specs.append(spec)
    built = 0
    placed = []  # claimed site rects, so two fallback runs can never overlap each other
    for spec in specs:
        key = spec["key"]
        rects = [spec["launch_box"][:4], spec["land_box"][:4]]
        if any(rects_overlap(r, q) for r in rects for q in placed):
            log("%s: overlaps an already placed run, skipped" % key)
            continue
        if not CLEAR.claim(*spec["launch_box"]):
            log("%s: launch claim failed on vegetation, skipped" % key)
            continue
        if not CLEAR.claim(*spec["land_box"]):
            log("%s: landing claim failed on vegetation, skipped" % key)
            continue
        xs = [spec["s"][0], spec["e"][0]]
        ys = [spec["s"][1], spec["e"][1]]
        CLEAR.claim(min(xs) - CORRIDOR_HALF, max(xs) + CORRIDOR_HALF,
                    min(ys) - CORRIDOR_HALF, max(ys) + CORRIDOR_HALF,
                    min(spec["s"][2], spec["e"][2]) - CORRIDOR_HALF,
                    max(spec["s"][2], spec["e"][2]) + CORRIDOR_HALF)
        names = next((r, b) for (k, _s, _u, r, b) in PLANS if k == key)
        build_launch(spec, names)
        build_landing(spec, names)
        build_cable(spec)
        ride_contract(spec)
        placed.append(spec["launch_box"][:4])
        placed.append(spec["land_box"][:4])
        built += 1
    B.flush()
    log("built %d of %d zipline runs; counts: %s" % (built, len(PLANS), COUNT))
    log("vegetation cleared: %d, spots skipped: %d" % (CLEAR.cleared, CLEAR.skipped))
    if built == 0:
        log("WARNING: nothing built, every candidate blocked (see skips above)")
    return built


def main():
    try:
        built = run()
    except Exception:
        L.append("PAR_ZIPLINES FAILED")
        L.append(traceback.format_exc())
        built = None
    try:
        with open(LOG, "w") as fh:
            fh.write("\n".join(L) + "\n")
    except Exception as ex:  # noqa: BLE001
        unreal.log_error("par_ziplines: could not write log: %s" % ex)
    unreal.log("PZLX built %s runs" % built)


main()
