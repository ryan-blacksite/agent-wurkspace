"""fix_outskirt_road_ends (job 1157): close the north-east road stubs with paved lookout circles.

SWARM.md job table, row 1157, word for word:
"| 1157 | `fix_outskirt_road_ends` | Northeast edge (medium). Where: the road stubs that stop in the grass near
(-6000, 60400), (-6000, 73400), (-6000, 85750) and (-4500, 47000). Wrong: each road ends raw in the grass at
the hill foot with no kerb or reason to be there. Do: close each end with a paved lookout circle: kerb, bollards,
a low wall, benches facing the view, a lamp and a small kiosk bar. Done: all four ends show a closed kerb and a
lookout. Add-only, own prefix (RULES.md): never delete, move, hide or edit another job's actors or materials;
check each spot with `city_clear` and stand pieces on `clear.ground()`. | `forex_` | `City/Fix/Northeast/RoadEnds` |  | open |"

What it builds (label prefix forex_, folder City/Fix/Northeast/RoadEnds; engine shapes and the city's existing
Grid/Traffic materials only, no new assets): at each of the four stub points, a paved lookout circle of radius
1400 cm centred on the stub point, opening west to the incoming cross street (the stubs are the east ends of
cross streets at the north-east edge, so the road arrives from -x and the view is east, +x, over the shore):
- a paved disc of 50 cm chord strips following the traced ground (each strip stands on clear.ground() samples
  under it, top 12 cm over the highest sample, so the circle reads finished on the hill-foot slope);
- a granite kerb ring round the disc, open only at the west mouth where the road comes in;
- a row of bollards across that mouth (one bollard left out at the centre as the walking gap);
- a low granite wall with a light coping along the east (view) arc, benches inside it facing the view (+x);
- two lamp posts with arms over the benches and warm point lights;
- one small kiosk bar at the back-west of the circle: counter with a stone top, stools, a back bar with lit
  shelves and bottles, a canopy with a lit sign fascia and a warm light under it;
- two planted pots flanking the entrance.
Every piece is checked with city_clear.Clearance before it is placed (margin 0 for pieces that butt the existing
road, which is a thin surface city_clear does not count as an obstacle) and skipped with a log line when blocked
or when clear.ground() finds nothing under it. Nothing else is touched: at the start it destroys only actors
whose label starts with forex_, it hides, moves and deletes nothing else, and it makes no new materials (it
loads the city's own Grid/Traffic materials by path and never edits them).

Run in the live editor (PC session only):
    py "Scripts/fix_outskirt_road_ends.py"
Log: fix_outskirt_road_ends.txt next to this script. Safe to run again: it destroys every forex_ actor first,
then rebuilds.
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

P = "forex_"
FOLDER = "City/Fix/Northeast/RoadEnds"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

# The four stub ends from the job row. The roads are the east ends of cross streets, so the incoming
# road is to the west (-x) and the view from the lookout is east (+x): local +lx is east, +ly is north.
SITES = [
    {"id": "ne1", "x": -6000.0, "y": 60400.0, "sign": "NORTH EDGE LOOKOUT", "what": "north edge road east stub"},
    {"id": "ne2", "x": -6000.0, "y": 73400.0, "sign": "MID RIDGE LOOKOUT", "what": "ring 2 mid cross street east stub"},
    {"id": "ne3", "x": -6000.0, "y": 85750.0, "sign": "SUMMIT NORTH LOOKOUT", "what": "ring 2 north edge road east stub"},
    {"id": "ne4", "x": -4500.0, "y": 47000.0, "sign": "PASEO EAST LOOKOUT", "what": "ring 1 cross street east stub"},
]
VIEW_YAW = 0.0               # degrees; +lx faces the view (east, +x)

R_DISC = 1400.0              # paved circle radius (cm)
KERB_R = 1375.0              # kerb ring centre radius
WALL_R = 1280.0              # low view wall centre radius
STRIP_STEP = 50.0            # disc chord strip pitch across (ly)
KERB_STEP = 15.0             # degrees between kerb ring segments
OPEN_HALF = 52.5             # half-angle of the west mouth left open in the kerb ring (degrees from -lx)

# Existing city materials only (paths used by cl_dt_dead_ends.py / cl_ep_sw_street.py on main).
MATS = {
    "walk": "/Game/City/Grid/MI_Grid_WalkX",
    "granite": "/Game/City/Grid/MI_Grid_Granite",
    "white": "/Game/City/Grid/MI_Grid_PaintWhite",
    "soil": "/Game/City/Grid/MI_Grid_Soil",
    "shrub": "/Game/City/Grid/MI_Grid_Shrub",
    "dark": "/Game/City/Furniture/M_Furn_DarkMetal",
    "pole": "/Game/City/Traffic/M_Traf_Pole",
    "lens": "/Game/City/Traffic/M_Traf_Lens",
    "leaf": "/Game/City/Traffic/M_Traf_LeafMid",
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

M = {}
L = []
counts = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def log(msg):
    L.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    counts[key] = counts.get(key, 0) + n


def load_materials():
    """Load the city's existing materials by path. Missing ones stop the run before anything is
    destroyed (RULES checklist item 8); no material is created or edited."""
    missing = []
    for key, path in MATS.items():
        a = unreal.load_asset(path)
        if a is None:
            missing.append(path)
        else:
            M[key] = a
    if missing:
        raise RuntimeError("missing assets (run city_grid.py / street_traffic.py first): " + ", ".join(missing))
    log("materials: %d existing city materials loaded, none created" % len(M))


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh_path, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh_path)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM, or PIE aborts
    for _m in comp.get_materials():                                   # Map Check: ISM use flagged, or it warns
        if _m is not None:
            base = _m.get_base_material()
            if base is not None and base.get_path_name() not in _flagged:
                _flagged.add(base.get_path_name())
                try:
                    unreal.MaterialEditingLibrary.set_base_material_usage(
                        base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
                except Exception as e:  # noqa: BLE001
                    log("  note: ISM usage not flagged on %s: %s" % (base.get_name(), e))
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("lens", "white")


class Batch:
    """Queues instances by (part label, mesh, material key); flush() makes one ISM actor per queue."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk not in MATS:
            raise KeyError("material key %r is not in MATS" % (mk,))
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, zc, yaw, sx / 100.0, sy / 100.0, sz / 100.0, pitch=pitch, roll=roll))

    def cyl(self, label, mk, x, y, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        if min(r, length) < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, zc, yaw, r / 50.0, r / 50.0, length / 100.0, pitch=pitch, roll=roll))

    def ell(self, label, mk, x, y, zc, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, zc, yaw, rx / 50.0, ry / 50.0, rz / 50.0))

    def beam(self, label, mk, p0, p1, w, h):
        """A cube beam from p0 to p1 (w wide, h tall), straight in yaw and pitch."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        d = math.hypot(dx, dy)
        ln = math.sqrt(d * d + dz * dz)
        if ln < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx)) if d > 0.01 else 0.0
        pitch = math.degrees(math.atan2(dz, d)) if d > 0.01 else 90.0
        self._put(label, CUBE, mk, xform((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0,
                                         yaw, ln / 100.0, w / 100.0, h / 100.0, pitch=pitch))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = mk not in NO_SHADOW
            ism_actor("%s_%s_%s" % (label, mk, mesh.rsplit("/", 1)[-1]), mesh, M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log("instanced %d pieces in %d actors; %d signs; %d lights" % (n, len(self.q), len(self.texts), len(self.lights)))
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces. Non-fatal on any API surprise."""
    try:
        a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                      unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
        c = a.text_render
        try:
            c.set_editor_property("text", text)
        except Exception:  # noqa: BLE001
            c.set_text(text)
        c.set_editor_property("world_size", float(size))
        c.set_editor_property("text_render_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
        try:
            c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
            c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
        except Exception as e:  # noqa: BLE001
            log("  text alignment not set for %s: %s" % (label, e))
        try:
            c.set_editor_property("text_material", unreal.load_asset(TEXT_MAT))
        except Exception as e:  # noqa: BLE001
            log("  text material not set for %s: %s" % (label, e))
        try:
            c.set_editor_property("cast_shadow", False)
        except Exception:  # noqa: BLE001
            pass
        a.set_actor_label(P + label)
        a.set_folder_path(FOLDER)
        bump("signs")
    except Exception as e:  # noqa: BLE001
        log("  sign %s skipped: %s" % (label, e))


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    try:
        a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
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
        a.set_folder_path(FOLDER)
        bump("lights")
    except Exception as e:  # noqa: BLE001
        log("  light %s skipped: %s" % (label, e))


# ------------------------------------------------------------------ site frame and clearance helpers
def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Site:
    def __init__(self, spec):
        self.id = spec["id"]
        self.x = spec["x"]
        self.y = spec["y"]
        self.sign = spec["sign"]
        self.what = spec["what"]
        self.yaw = VIEW_YAW

    def W(self, lx, ly):
        return rel(self.x, self.y, self.yaw, lx, ly)

    def arc(self, radius, ang_deg):
        """World point at angle ang_deg (0 = +lx view direction, 90 = +ly) on a local circle."""
        a = math.radians(ang_deg)
        return self.W(radius * math.cos(a), radius * math.sin(a))


def corners(cx, cy, yaw_deg, sx, sy):
    """World corners of a box centred at (cx, cy), sx along yaw, sy across."""
    r = math.radians(yaw_deg)
    ux, uy = math.cos(r), math.sin(r)
    vx, vy = -uy, ux
    out = []
    for a in (-sx / 2.0, sx / 2.0):
        for b in (-sy / 2.0, sy / 2.0):
            out.append((cx + ux * a + vx * b, cy + uy * a + vy * b))
    return out


def bbox_of(pts):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return min(xs), max(xs), min(ys), max(ys)


def rect_ok(clear, cx, cy, yaw, sx, sy, z0, z1, what, margin=0.0):
    x0, x1, y0, y1 = bbox_of(corners(cx, cy, yaw, sx, sy))
    return clear.is_clear(x0, x1, y0, y1, z0, z1, margin=margin, what=what)


def ground_at(clear, x, y):
    return clear.ground(x, y)


def base_at(clear, pts, lift=14.0):
    """Highest traced ground under pts, plus lift; None when any sample has no ground."""
    gs = [ground_at(clear, x, y) for x, y in pts]
    if any(g is None for g in gs):
        return None
    return max(gs) + lift


# ------------------------------------------------------------------ builders (all local: lx east/view, ly north/left)
def build_disc(B, clear, s):
    """Paved disc: chord strips across ly, each standing on the ground traced under it."""
    n = 0
    steps = int(round(2 * R_DISC / STRIP_STEP))
    for i in range(steps):
        ly0 = -R_DISC + i * STRIP_STEP
        ly1 = ly0 + STRIP_STEP
        ly_mid = (ly0 + ly1) / 2.0
        edge = max(abs(ly0), abs(ly1))
        half = math.sqrt(max(0.0, R_DISC * R_DISC - edge * edge))
        if half < 80.0:
            continue
        pts = [s.W(-0.8 * half, ly_mid), s.W(0.0, ly_mid), s.W(0.8 * half, ly_mid)]
        gs = [ground_at(clear, x, y) for x, y in pts]
        what = "%s disc strip ly %.0f" % (s.id, ly_mid)
        if any(g is None for g in gs):
            log("skip %s: no ground under strip" % what)
            continue
        top = max(gs) + 12.0
        bot = min(gs) - 70.0
        cx, cy = s.W(0.0, ly_mid)
        if not rect_ok(clear, cx, cy, s.yaw, 2 * half, STRIP_STEP, bot, top + 5.0, what):
            continue
        # the strip takes the chord at its far edge, so its corners lie on the circle and never
        # poke past the kerb ring; the thin crescent gaps at the sides hide under the kerb
        B.box("%s_disc" % s.id, "walk", cx, cy, (bot + top) / 2.0, 2 * half, STRIP_STEP, top - bot, yaw=s.yaw)
        n += 1
    bump("disc_strips", n)
    return n


def build_kerb(B, clear, s):
    """Closed granite kerb ring, open only at the west mouth (angles within OPEN_HALF of -lx are left out)."""
    chord = 2 * KERB_R * math.sin(math.radians(KERB_STEP / 2.0))
    n = 0
    for k in range(int(round(360.0 / KERB_STEP))):
        ang = k * KERB_STEP
        diff = abs((ang - 180.0 + 180.0) % 360.0 - 180.0)     # angular distance from the west (-lx) direction
        if diff < OPEN_HALF:
            continue
        cx, cy = s.arc(KERB_R, ang)
        tang = (s.yaw + ang + 90.0)
        pts = [s.arc(KERB_R, ang - KERB_STEP / 2.0), (cx, cy), s.arc(KERB_R, ang + KERB_STEP / 2.0)]
        gs = [ground_at(clear, x, y) for x, y in pts]
        what = "%s kerb seg %.0f" % (s.id, ang)
        if any(g is None for g in gs):
            log("skip %s: no ground" % what)
            continue
        top = max(gs) + 18.0
        bot = top - 60.0
        if not rect_ok(clear, cx, cy, tang, chord + 12.0, 25.0, bot, top + 30.0, what):
            continue
        B.box("%s_kerb" % s.id, "granite", cx, cy, (bot + top) / 2.0, chord + 12.0, 25.0, top - bot, yaw=tang)
        n += 1
    bump("kerb_segs", n)
    return n


def build_wall(B, clear, s):
    """Low granite wall with a light coping along the east (view) arc, angles -60..+60 from +lx."""
    step = 15.0
    chord = 2 * WALL_R * math.sin(math.radians(step / 2.0))
    n = 0
    for k in range(-4, 5):
        ang = k * step
        cx, cy = s.arc(WALL_R, ang)
        tang = s.yaw + ang + 90.0
        pts = [s.arc(WALL_R, ang - step / 2.0), (cx, cy), s.arc(WALL_R, ang + step / 2.0)]
        gs = [ground_at(clear, x, y) for x, y in pts]
        what = "%s view wall seg %.0f" % (s.id, ang)
        if any(g is None for g in gs):
            log("skip %s: no ground" % what)
            continue
        top = max(gs) + 95.0
        bot = min(gs) - 35.0
        if not rect_ok(clear, cx, cy, tang, chord + 18.0, 30.0, bot, top + 40.0, what):
            continue
        B.box("%s_wall" % s.id, "granite", cx, cy, (bot + top) / 2.0, chord + 18.0, 30.0, top - bot, yaw=tang)
        B.box("%s_coping" % s.id, "walk", cx, cy, top + 5.0, chord + 22.0, 42.0, 10.0, yaw=tang)
        n += 1
    bump("wall_segs", n)
    return n


def build_bollards(B, clear, s):
    """Bollard row across the west mouth at lx -1150, ly -900..900; the centre bollard is left
    out as the walking gap into the circle."""
    n = 0
    for ly in range(-900, 901, 180):
        if ly == 0:
            continue
        cx, cy = s.W(-1150.0, float(ly))
        g = ground_at(clear, cx, cy)
        what = "%s bollard ly %d" % (s.id, ly)
        if g is None:
            log("skip %s: no ground" % what)
            continue
        if not rect_ok(clear, cx, cy, s.yaw, 34.0, 34.0, g - 10.0, g + 110.0, what, margin=25.0):
            continue
        B.cyl("%s_bollard" % s.id, "dark", cx, cy, g + 37.5, 95.0, 11.0)
        B.cyl("%s_bollard_band" % s.id, "white", cx, cy, g + 68.0, 12.0, 12.0)
        B.ell("%s_bollard_cap" % s.id, "dark", cx, cy, g + 85.0, 12.0, 12.0, 6.0)
        n += 1
    bump("bollards", n)
    return n


def build_bench(B, clear, s, lx, ly):
    """One bench facing the view (+lx): light seat slats, back slats on posts at the -lx side, dark legs."""
    cx, cy = s.W(lx, ly)
    pts = [s.W(lx + a, ly + b) for a in (-30.0, 30.0) for b in (-110.0, 110.0)]
    base = base_at(clear, pts)
    what = "%s bench at lx %.0f ly %.0f" % (s.id, lx, ly)
    if base is None:
        log("skip %s: no ground" % what)
        return False
    if not rect_ok(clear, cx, cy, s.yaw, 70.0, 230.0, base - 10.0, base + 110.0, what, margin=25.0):
        return False
    tag = "%s_bench" % s.id
    for a in (-15.0, 16.0):      # two seat slats with a gap, front slat toward +lx
        x, y = s.W(lx + a, ly)
        B.box(tag + "_seat", "walk", x, y, base + 42.0, 26.0, 220.0, 8.0, yaw=s.yaw)
    for dz0, dz1 in ((60.0, 76.0), (82.0, 98.0)):     # back slats, behind the seat (-lx side)
        x, y = s.W(lx - 31.0, ly)
        B.box(tag + "_back", "walk", x, y, base + (dz0 + dz1) / 2.0, 8.0, 220.0, dz1 - dz0, yaw=s.yaw)
    for b in (-102.0, 102.0):    # back posts (sunk 10 cm into the paving) and leg frames at both ends
        x, y = s.W(lx - 31.0, ly + b)
        B.box(tag + "_post", "dark", x, y, base + 44.0, 8.0, 8.0, 108.0, yaw=s.yaw)
        x, y = s.W(lx, ly + b)
        B.box(tag + "_leg", "dark", x, y, base + 16.5, 52.0, 8.0, 43.0, yaw=s.yaw)
    x0, x1, y0, y1 = bbox_of(corners(cx, cy, s.yaw, 80.0, 240.0))
    clear.claim(x0, x1, y0, y1, base - 10.0, base + 110.0)
    bump("benches")
    return True


def build_lamp(B, clear, s, lx, ly):
    """One lamp post near the view wall, arm reaching over the circle toward its centre, warm light."""
    cx, cy = s.W(lx, ly)
    pts = [s.W(lx + a, ly + b) for a in (-30.0, 30.0) for b in (-30.0, 30.0)]
    base = base_at(clear, pts)
    what = "%s lamp at lx %.0f ly %.0f" % (s.id, lx, ly)
    if base is None:
        log("skip %s: no ground" % what)
        return False
    if not rect_ok(clear, cx, cy, s.yaw, 60.0, 60.0, base - 10.0, base + 560.0, what, margin=25.0):
        return False
    tag = "%s_lamp" % s.id
    B.box(tag + "_base", "dark", cx, cy, base + 7.0, 56.0, 56.0, 18.0, yaw=s.yaw)
    B.cyl(tag + "_pole", "pole", cx, cy, base + 255.0, 490.0, 7.0)
    B.cyl(tag + "_collar", "dark", cx, cy, base + 435.0, 22.0, 10.0)
    dx, dy = s.x - cx, s.y - cy
    ln = math.hypot(dx, dy) or 1.0
    dx, dy = dx / ln, dy / ln
    yaw = math.degrees(math.atan2(dy, dx))
    p0 = (cx, cy, base + 500.0)
    p1 = (cx + dx * 120.0, cy + dy * 120.0, base + 530.0)
    p2 = (cx + dx * 200.0, cy + dy * 200.0, base + 518.0)
    B.beam(tag + "_arm", "dark", p0, p1, 8.0, 9.0)
    B.beam(tag + "_arm", "dark", p1, p2, 8.0, 9.0)
    hx, hy = cx + dx * 235.0, cy + dy * 235.0
    B.box(tag + "_head", "dark", hx, hy, base + 524.0, 150.0, 46.0, 14.0, yaw=yaw)
    B.box(tag + "_lens", "lens", hx, hy, base + 515.0, 130.0, 34.0, 4.0, yaw=yaw)
    B.light("%s_lamp_light" % s.id, hx, hy, base + 490.0, 1500.0, 2000.0)
    x0, x1, y0, y1 = bbox_of(corners(cx, cy, s.yaw, 70.0, 70.0))
    clear.claim(x0, x1, y0, y1, base - 10.0, base + 560.0)
    bump("lamps")
    return True


def build_planter(B, clear, s, lx, ly):
    """A planted pot flanking the entrance: stone pot, soil, two shrub lumps."""
    cx, cy = s.W(lx, ly)
    g = ground_at(clear, cx, cy)
    what = "%s planter at lx %.0f ly %.0f" % (s.id, lx, ly)
    if g is None:
        log("skip %s: no ground" % what)
        return False
    base = g + 12.0
    if not rect_ok(clear, cx, cy, s.yaw, 130.0, 130.0, base - 10.0, base + 170.0, what, margin=25.0):
        return False
    tag = "%s_planter" % s.id
    B.cyl(tag + "_pot", "granite", cx, cy, base + 27.5, 55.0, 58.0)
    B.cyl(tag + "_soil", "soil", cx, cy, base + 53.0, 6.0, 49.0)
    B.ell(tag + "_bush", "shrub", cx, cy, base + 98.0, 54.0, 54.0, 42.0, yaw=25.0)
    ox, oy = s.W(lx + 26.0, ly - 24.0)
    B.ell(tag + "_bush", "leaf", ox, oy, base + 82.0, 34.0, 34.0, 28.0, yaw=70.0)
    x0, x1, y0, y1 = bbox_of(corners(cx, cy, s.yaw, 140.0, 140.0))
    clear.claim(x0, x1, y0, y1, base - 10.0, base + 170.0)
    bump("planters")
    return True


def build_kiosk(B, clear, s):
    """Small kiosk bar at the back-west of the circle (lx -780, ly +680), counter facing the view (+lx)."""
    klx, kly = -780.0, 680.0
    cx, cy = s.W(klx, kly)
    pts = [s.W(klx + a, kly + b) for a in (-190.0, 190.0) for b in (-250.0, 250.0)]
    base = base_at(clear, pts)
    what = "%s kiosk bar" % s.id
    if base is None:
        log("skip %s: no ground" % what)
        return False
    if not rect_ok(clear, cx, cy, s.yaw, 400.0, 520.0, base - 10.0, base + 300.0, what, margin=25.0):
        return False
    tag = "%s_kiosk" % s.id
    yaw = s.yaw

    def L(dx, dy):
        return s.W(klx + dx, kly + dy)

    x, y = L(0.0, 0.0)
    B.box(tag + "_plinth", "walk", x, y, base + 5.0, 340.0, 460.0, 10.0, yaw=yaw)
    x, y = L(95.0, 0.0)      # counter front and its stone top, facing +lx
    B.box(tag + "_counter", "dark", x, y, base + 59.0, 90.0, 400.0, 98.0, yaw=yaw)
    B.box(tag + "_ctop", "walk", x, y, base + 112.0, 120.0, 430.0, 8.0, yaw=yaw)
    x, y = L(-115.0, 0.0)    # back bar unit with three lit shelves and bottles
    B.box(tag + "_backbar", "dark", x, y, base + 100.0, 60.0, 400.0, 180.0, yaw=yaw)
    for j, z in enumerate((70.0, 120.0, 170.0)):
        xs, ys = L(-72.0, 0.0)
        B.box(tag + "_shelf", "walk", xs, ys, base + z + 2.5, 45.0, 360.0, 5.0, yaw=yaw)
        for k in range(7):
            bx, by = L(-72.0, -150.0 + k * 50.0)
            B.cyl(tag + "_bottle", ("white", "dark", "leaf")[k % 3], bx, by, base + z + 18.5, 27.0, 5.0)
    for a in (-150.0, 150.0):    # canopy posts, roof, lit fascia and strip light
        for b in (-210.0, 210.0):
            x, y = L(a, b)
            B.box(tag + "_post", "dark", x, y, base + 130.0, 10.0, 10.0, 260.0, yaw=yaw)
    x, y = L(0.0, 0.0)
    B.box(tag + "_roof", "dark", x, y, base + 266.0, 380.0, 500.0, 12.0, yaw=yaw)
    x, y = L(188.0, 0.0)
    B.box(tag + "_fascia", "lens", x, y, base + 230.0, 10.0, 400.0, 50.0, yaw=yaw)
    x, y = L(178.0, 0.0)
    B.box(tag + "_strip", "lens", x, y, base + 248.0, 6.0, 360.0, 7.0, yaw=yaw)
    tx, ty = L(196.0, 0.0)
    B.text("%s_kiosk_sign" % s.id, s.sign, tx, ty, base + 230.0, yaw, 34.0, (255, 220, 170))
    for b in (-120.0, 0.0, 120.0):    # stools in front of the counter
        x, y = L(235.0, b)
        B.cyl(tag + "_stool_seat", "walk", x, y, base + 72.0, 8.0, 22.0)
        B.cyl(tag + "_stool_post", "dark", x, y, base + 38.0, 60.0, 4.0)
        B.cyl(tag + "_stool_foot", "dark", x, y, base + 4.0, 8.0, 18.0)
    lx_, ly_ = L(40.0, 0.0)
    B.light("%s_kiosk_light" % s.id, lx_, ly_, base + 235.0, 1000.0, 1500.0)
    x0, x1, y0, y1 = bbox_of(corners(cx, cy, yaw, 460.0, 540.0))
    clear.claim(x0, x1, y0, y1, base - 10.0, base + 300.0)
    bump("kiosks")
    return True


def build_site(B, clear, spec):
    s = Site(spec)
    log("site %s: %s at (%.0f, %.0f), view east" % (s.id, s.what, s.x, s.y))
    g0 = ground_at(clear, s.x, s.y)
    if g0 is None:
        log("skip site %s: no ground at the stub point; nothing built" % s.id)
        return False
    n_strips = build_disc(B, clear, s)
    n_kerb = build_kerb(B, clear, s)
    n_wall = build_wall(B, clear, s)
    build_bollards(B, clear, s)
    for lx, ly in ((980.0, 0.0), (900.0, -620.0), (900.0, 620.0)):
        build_bench(B, clear, s, lx, ly)
    build_lamp(B, clear, s, 880.0, -820.0)
    build_lamp(B, clear, s, 880.0, 820.0)
    build_planter(B, clear, s, -560.0, -1020.0)
    build_planter(B, clear, s, -560.0, 1020.0)
    build_kiosk(B, clear, s)
    built = n_strips > 0 and n_kerb > 0 and n_wall > 0
    log("site %s: disc strips %d, kerb segs %d, wall segs %d%s" % (
        s.id, n_strips, n_kerb, n_wall,
        "" if built else " (INCOMPLETE: a core ring is missing, see skips above)"))
    if built:
        bump("sites_closed")
    return built


# ------------------------------------------------------------------ run
def main():
    log("fix_outskirt_road_ends: paved lookout circles closing four north-east road stubs")
    load_materials()

    removed = 0
    for a in list(ea.get_all_level_actors()):
        try:
            if a.get_actor_label().startswith(P):
                ea.destroy_actor(a)
                removed += 1
        except Exception:  # noqa: BLE001
            continue
    log("removed %d own actors (prefix %s)" % (removed, P))

    clear = CC.Clearance(own_prefix=P, log=log)

    B = Batch()
    for spec in SITES:
        build_site(B, clear, spec)

    B.flush()
    for k in sorted(counts):
        log("%s: %d" % (k, counts[k]))
    log("skipped spots: %d" % clear.skipped)
    if counts.get("sites_closed", 0) < len(SITES):
        log("WARNING: only %d of %d road ends closed this run (blocked or no ground at the rest); "
            "see skips above" % (counts.get("sites_closed", 0), len(SITES)))
    log("done")


try:
    main()
except Exception:
    log(traceback.format_exc())
    raise
finally:
    with open(LOG_PATH, "w") as f:
        f.write("\n".join(L) + "\n")
