"""par_rope_courses: rope courses in the canopy parks (job 784).

SWARM.md job table, row 784, word for word:
"| 784 | `par_rope_courses` | Rope courses in the canopy parks: high rope bridges, nets,
platforms, a ground cafe (rideable: walkable course) | `prpcx_` | `City/Paradise/RopeCourses`
|  | open |"

SWARM.md, "### Passes on 712-751 and paradise layer 7 (759-796, Dec 13)", word for word:
"759-776 are photoreal passes on done scripts, all written by Muse models, so SubQ Savant or
Quinn take them, never a Muse worker. 777-796 are add-only hangouts for every family, with the
same rules as 739-758: own prefix and folder, `city_clear.Clearance` before every piece, stand
on `clear.ground(x, y)`, skip and log where that finds nothing, invented names, no people, no
real brands, no browns on furniture, never Ryan's tower, clear of every earlier job's pieces.
The rideable ones (778 lazy canal tubes, 779 bioluminescent bay, 784 rope courses, 790 harbor
swim baths, 792 rooftop mini golf) must be usable by the user. Anything in the bay stays clear
of every boat lane. Every RULES.md pass holds. No final pass."

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia. Tons of places
to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!)..."

What it builds (label prefix prpcx_, folder City/Paradise/RopeCourses; engine shapes and existing
materials only, no new assets, nothing hidden, nothing removed except its own prefix):
- Up to two walkable rope courses, each a chain of 4 to 5 high platforms threaded between the
  existing trees (trees are obstacles: a platform or span that is not clear is skipped, never
  cleared). Course 1 goes in a Garden District park block; course 2 in a Hillside wood or the
  bayfront park lawns, whichever yields a clear chain first.
- A platform: a square pale-composite deck about 5.2 m across at ~3.6 m over the traced ground,
  a dark fascia frame, four steel A-frame legs with foot plates and cross ties, eight edge posts
  with crossed rope rails and a top rail, a hanging planter, and a lantern on one corner post.
- Four link types cycled round the course, every one suspended between two platforms (nothing
  else touches the ground) with a knotted safety net slung underneath:
  wobble bridge (slats on sagging bearer ropes), cargo-net span (a walkable rope grid on a
  shallow incline), balance beam (a single beam with rope hand lines), and stepping discs (round
  tread plates hung from overhead ropes). Tall anchor posts with lanterns end each span.
- A straight stair flight up to the first platform: stringers, treads, a landing tread
  butting the fascia, double rails, a footing pad, and the same again as an exit stair
  down from the last platform (with a small TRAIL EXIT sign) so the course walks end to
  end. A ground cafe beside the entry stair base: counter with stools, a lit back shelf
  with bottles, two umbrella tables, a helmet rack (helmets only, no people), a fabric
  shade sail, festoons, a lit invented-name sign, and two warm point lights.
- An entry sign with the course's invented name at the entry stair base. Lantern globes (emissive)
  mark every anchor post; at most 8 real point lights in the whole run, none casting shadows.
  No people, no real brands, invented names only, nothing brown.

Where: Garden District blocks (H/I x S1..S6) first, then Hillside blocks (E..I x N6..N7), then
the bayfront park (x -2600..5200, y -12000..-4300, outside the River Walk keep-out). Canopy-walk
job 381 (pcwx_) threads the same parks, and the Clearance scan keeps every course clear of it.

Run in the live editor (PC session only):
    py "Scripts/par_rope_courses.py"
Log: par_rope_courses.txt next to this script. Safe to re-run: it destroys every prpcx_ actor first.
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

P = "prpcx_"
FOLDER = "City/Paradise/RopeCourses"

LX = "/Game/City/StreetLife/"
PD = "/Game/Bay/ParkDetail/"
PLZ = "/Game/City/Plazas/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
MATS = {
    "deck": [PLZ + "M_PLZ_Stone", RB + "M_RB_PathGranite"],
    "fascia": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "dark_metal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "rope": [LX + "M_Lifex_Black"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "leaf": [LX + "M_Lifex_Leaf", LX + "M_Lifex_LeafA"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_a", PLZ + "M_PLZ_Shrub"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "bulb": [LX + "M_Lifex_BulbWarm", SG + "M_SGN_GlowWarm"],
    "glow": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "glass": [SF + "M_SF_Glass", SF + "M_SF_GlassUpper"],
    "brass": [SF + "M_SF_BrassGold"],
    "cream": [LX + "M_Lifex_UmbCream"],
    "navy": [LX + "M_Lifex_UmbNavy"],
    "sage": [LX + "M_Lifex_UmbSage"],
    "signface": [SG + "M_SGN_GlowWhite"],
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

COURSE_NAMES = ["CANOPY CROSSING", "THE GIBBON RUN"]
CAFE_NAME = "THE HIGH NEST CAFE"

DECK_HALF = 260.0           # half the square deck side (cm)
DECK_H = 360.0              # deck top above the traced ground at the platform centre
RAIL_H = 105.0              # rope-rail height over a deck
SPAN_MIN, SPAN_MAX = 900.0, 1800.0    # platform-centre spacing along a course
SPAN_DZ = 200.0             # max ground-height difference between linked platforms
LINK_W = 150.0              # link walkway width
NET_W = 260.0               # safety-net width under a span
MAX_COURSES = 2
MAX_LIGHTS = 8
WATER_TOL = 5.0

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
    """Existing materials only, first choice first. A missing key stops the run before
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
    if not eal.does_asset_exist(TEXT_MAT):
        raise RuntimeError(f"required asset missing: {TEXT_MAT}")
    log(f"materials: {len(M)} existing assets loaded, none created; sign text material present")


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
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
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM, or PIE aborts
    base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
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


NO_SHADOW = ("glow", "bulb", "glass", "signface")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A course builds into its own Batch, merged only
    when the whole course succeeds."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk not in MATS:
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

    def ell(self, label, mk, x, y, zc, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, zc, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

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
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor(f"{label}_{mk}_{mesh.rsplit('/', 1)[-1]}", mesh, M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces."""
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
        c.set_editor_property("text_material", unreal.load_asset(TEXT_MAT))
    except Exception as e:  # noqa: BLE001
        log(f"  text material not set for {label}: {e}")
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
    """A local frame: lx forward, ly left, oz the deck/ground height the parts stand on."""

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

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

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
def lantern_globe(b, x, y, z, r=7.0):
    """A warm lantern globe on a short stem with a cap (emissive, never a real light)."""
    b.cyl("lant_stem", "black", x, y, z + 5.0, 10.0, 1.6)
    b.ell("lant_globe", "bulb", x, y, z + 17.0, r, r, r + 2.0)
    b.cyl("lant_cap", "black", x, y, z + 26.5, 5.0, r * 0.7)
    bump("lanterns")


def hanging_planter(f, rng, lx, ly, z0):
    """A small hanging planter under a deck edge: chains, a stone pot, soil, leafy greens."""
    f.rod("hp_chain", "steel", lx, ly, z0 - 22.0, 44.0, 1.2, pitch=90.0)
    f.cyl("hp_pot", "planter", lx, ly, z0 - 78.0, z0 - 42.0, 26.0)
    f.cyl("hp_lip", "planter", lx, ly, z0 - 46.0, z0 - 38.0, 29.0)
    f.cyl("hp_soil", "soil", lx, ly, z0 - 42.0, z0 - 36.0, 24.0)
    f.ell("hp_leaf", rng.choice(("leaf", "leaf", "shrub")), lx, ly, z0 - 22.0, 26.0, 26.0, 20.0)
    f.ell("hp_leaf2", "leaf", lx + 14.0, ly - 10.0, z0 - 30.0, 14.0, 14.0, 12.0)
    bump("hanging planters")


def festoon(b, x0, y0, z0, x1, y1, z1, sag=60.0, step=240.0):
    """A sagging wire with warm bulbs between two points (above head height)."""
    ln = math.hypot(x1 - x0, y1 - y0)
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        hl = math.hypot(dx, dy)
        if hl < 0.5:
            continue
        b.box("fest_wire", "rope", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, dz), 1.2, 1.2, math.degrees(math.atan2(dy, dx)),
              -math.degrees(math.atan2(dz, hl)))
    for i, p in enumerate(pts[1:-1]):
        b.cyl("fest_holder", "black", p[0], p[1], p[2] - 0.25, 3.5, 1.2)
        b.ell("fest_bulb", "bulb", p[0], p[1], p[2] - 7.0, 3.4, 3.4, 4.6)
    bump("festoon spans")


def sag_rope(b, label, x0, y0, z0, x1, y1, z1, sag, r=1.6):
    """One rope span between two points with a real sag (segments, no gaps)."""
    L = math.hypot(x1 - x0, y1 - y0, z1 - z0)
    segs = max(2, int(L / 120.0))
    prev = None
    for i in range(segs + 1):
        t = i / segs
        px = x0 + (x1 - x0) * t
        py = y0 + (y1 - y0) * t
        pz = z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)
        if prev is not None:
            mx, my, mz = (prev[0] + px) / 2.0, (prev[1] + py) / 2.0, (prev[2] + pz) / 2.0
            seg = math.hypot(px - prev[0], py - prev[1], pz - prev[2])
            ang = math.degrees(math.atan2(py - prev[1], px - prev[0]))
            hl = math.hypot(px - prev[0], py - prev[1])
            pitch = -math.degrees(math.atan2(pz - prev[2], hl)) if hl > 0.5 else 0.0
            b.box(label, "rope", mx, my, mz, seg + 2.0, r * 2.0, r * 2.0, yaw=ang, pitch=pitch)
        prev = (px, py, pz)


# ------------------------------------------------------------------ platform
def build_platform(b, tag, cx, cy, gz, deck, rng):
    """A square high platform: A-frame legs with foot plates and ties, a pale deck with a
    dark fascia frame and brass medallion, eight edge posts with crossed rope rails and a top
    rail, a hanging planter and a corner lantern."""
    # four A-frame legs from below the ground to the deck underside, with foot plates
    feet = []
    for k in range(4):
        a = 45.0 + k * 90.0
        fx = cx + 300.0 * math.cos(math.radians(a))
        fy = cy + 300.0 * math.sin(math.radians(a))
        tx = cx + 190.0 * math.cos(math.radians(a))
        ty = cy + 190.0 * math.sin(math.radians(a))
        mx, my = (fx + tx) / 2.0, (fy + ty) / 2.0
        seg = math.hypot(tx - fx, ty - fy)
        dz = (deck - 20.0) - (gz - 30.0)
        ln = math.hypot(seg, dz)
        ang = math.degrees(math.atan2(ty - fy, tx - fx))
        tilt = -math.degrees(math.atan2(dz, seg)) if seg > 0.5 else 0.0
        b.box(f"{tag}leg", "steel", mx, my, (gz - 30.0 + deck - 20.0) / 2.0,
              ln, 11.0, 11.0, yaw=ang, pitch=tilt)
        b.box(f"{tag}foot", "concrete", fx, fy, gz - 9.0, 60.0, 60.0, 22.0)
        feet.append((fx, fy))
    bump("legs", 4)
    for k in range(4):
        ax, ay = feet[k]
        bx, by = feet[(k + 1) % 4]
        mx, my = (ax + bx) / 2.0, (ay + by) / 2.0
        seg = math.hypot(bx - ax, by - ay)
        ang = math.degrees(math.atan2(by - ay, bx - ax))
        dz = (deck - 120.0) - (gz + 40.0)
        ln = math.hypot(seg, dz)
        tilt = -math.degrees(math.atan2(dz, seg)) if seg > 0.5 else 0.0
        b.box(f"{tag}tie", "dark_metal", mx, my, (gz + 40.0 + deck - 120.0) / 2.0,
              ln, 6.0, 6.0, yaw=ang, pitch=tilt)
    # deck slab and fascia frame (fascia proud of the deck edge, tops stepped: never coplanar)
    b.box(f"{tag}deck", "deck", cx, cy, deck - 10.0, DECK_HALF * 2.0, DECK_HALF * 2.0, 20.0)
    for (ox, oy, sx, sy) in ((0.0, DECK_HALF + 3.0, DECK_HALF * 2.0 + 12.0, 6.0),
                             (0.0, -DECK_HALF - 3.0, DECK_HALF * 2.0 + 12.0, 6.0),
                             (DECK_HALF + 3.0, 0.0, 6.0, DECK_HALF * 2.0 + 12.0),
                             (-DECK_HALF - 3.0, 0.0, 6.0, DECK_HALF * 2.0 + 12.0)):
        b.box(f"{tag}fascia", "fascia", cx + ox, cy + oy, deck - 11.0, sx, sy, 26.0)
    b.cyl(f"{tag}medal", "brass", cx, cy, deck + 0.3, 0.6, 60.0)
    for k in range(2):
        a = k * 90.0 + 45.0
        mx, my = rel(cx, cy, 0.0, 170.0 * math.cos(math.radians(a)),
                     170.0 * math.sin(math.radians(a)))
        b.box(f"{tag}seam", "fascia", mx, my, deck + 0.2, 180.0, 2.0, 0.5, yaw=a)
    # eight edge posts with crossed rope rails and a top rail
    tops = []
    for k in range(8):
        a = k * 45.0
        px = cx + (DECK_HALF - 14.0) * math.cos(math.radians(a))
        py = cy + (DECK_HALF - 14.0) * math.sin(math.radians(a))
        b.box(f"{tag}post", "dark_metal", px, py, deck + RAIL_H / 2.0, 9.0, 9.0, RAIL_H)
        tops.append((px, py))
    for k in range(8):
        ax, ay = tops[k]
        ex, ey = tops[(k + 1) % 8]
        mx, my = (ax + ex) / 2.0, (ay + ey) / 2.0
        seg = math.hypot(ex - ax, ey - ay)
        ang = math.degrees(math.atan2(ey - ay, ex - ax))
        dz = RAIL_H - 8.0
        ln = math.hypot(seg, dz)
        tilt = math.degrees(math.atan2(dz, seg)) if seg > 0.5 else 0.0
        b.box(f"{tag}cross_a", "rope", mx, my, deck + RAIL_H / 2.0 - 2.0,
              ln + 4.0, 2.6, 2.6, yaw=ang, pitch=tilt)
        b.box(f"{tag}cross_b", "rope", mx, my, deck + RAIL_H / 2.0 - 2.0,
              ln + 4.0, 2.6, 2.6, yaw=ang, pitch=-tilt)
        b.box(f"{tag}toprail", "dark_metal", mx, my, deck + RAIL_H - 2.0, seg + 6.0, 7.0, 5.0, yaw=ang)
    lantern_globe(b, tops[0][0], tops[0][1], deck + RAIL_H)
    hanging_planter(Frame(b, cx, cy, 0.0, 0.0), rng, -DECK_HALF + 60.0, DECK_HALF - 60.0, deck - 20.0)
    bump("platforms")


def anchor_posts(b, tag, ex, ey, ez, ux, uy):
    """Two tall anchor posts at a platform edge where a span lands, one with a lantern."""
    for s in (-1.0, 1.0):
        px = ex + uy * s * (LINK_W / 2.0 + 12.0)
        py = ey - ux * s * (LINK_W / 2.0 + 12.0)
        b.box(f"{tag}anchor", "dark_metal", px, py, ez + 110.0, 10.0, 10.0, 220.0)
        b.box(f"{tag}acap", "fascia", px, py, ez + 222.5, 15.0, 15.0, 5.0)
        if s > 0.0:
            lantern_globe(b, px, py, ez + 225.0, r=6.0)
    bump("anchor pairs")


def safety_net(b, tag, ax, ay, az, bx, by, bz):
    """A knotted safety net slung under a span: longitudinal and cross cords following the
    slope, 150 cm below the walkway."""
    dx, dy = bx - ax, by - ay
    L = math.hypot(dx, dy)
    if L < 50.0:
        return
    ux, uy = dx / L, dy / L
    nx, ny = uy, -ux
    n_long = 9
    for i in range(n_long):
        off = -NET_W / 2.0 + NET_W * i / (n_long - 1)
        x0, y0 = ax + nx * off, ay + ny * off
        x1, y1 = bx + nx * off, by + ny * off
        sag_rope(b, f"{tag}net_long", x0, y0, az - 150.0, x1, y1, bz - 150.0, 30.0, r=1.1)
    n_cross = max(3, int(L / 70.0))
    for i in range(n_cross + 1):
        t = i / n_cross
        cx, cy = ax + dx * t, ay + dy * t
        cz = az + (bz - az) * t - 150.0 - 30.0 * 4.0 * t * (1.0 - t)
        b.box(f"{tag}net_cross", "rope", cx, cy, cz, NET_W, 2.2, 2.2,
              yaw=math.degrees(math.atan2(ny, nx)))
    bump("safety nets")


def side_ropes(b, tag, ax, ay, az, bx, by, bz, levels=(60.0, 105.0)):
    """Sagging side ropes at two heights along a span, with hanger drops to the walkway."""
    dx, dy = bx - ax, by - ay
    L = math.hypot(dx, dy)
    if L < 50.0:
        return
    ux, uy = dx / L, dy / L
    for s in (-1.0, 1.0):
        ox, oy = uy * s * (LINK_W / 2.0 - 4.0), -ux * s * (LINK_W / 2.0 - 4.0)
        for lvl in levels:
            sag_rope(b, f"{tag}siderope", ax + ox, ay + oy, az + lvl,
                     bx + ox, by + oy, bz + lvl, 14.0, r=1.3)
            if lvl > 100.0:
                n = max(2, int(L / 220.0))
                for i in range(1, n):
                    t = i / n
                    hx, hy = ax + dx * t + ox, ay + dy * t + oy
                    topz = az + (bz - az) * t + lvl - 14.0 * 4.0 * t * (1.0 - t)
                    basez = az + (bz - az) * t
                    b.cyl(f"{tag}hanger", "rope", hx, hy, (basez + topz) / 2.0, topz - basez, 1.2)


def build_wobble(b, tag, ax, ay, az, bx, by, bz):
    """A wobble bridge: slats on two sagging bearer ropes, side ropes, net below."""
    dx, dy = bx - ax, by - ay
    L = math.hypot(dx, dy)
    if L < 50.0:
        return
    yaw = math.degrees(math.atan2(dy, dx))
    for s in (-1.0, 1.0):
        ox, oy = (dy / L) * s * 55.0, -(dx / L) * s * 55.0
        sag_rope(b, f"{tag}bearer", ax + ox, ay + oy, az - 24.0,
                 bx + ox, by + oy, bz - 24.0, 26.0, r=1.8)
    n = max(3, int(L / 42.0))
    for i in range(n):
        t = (i + 0.5) / n
        px, py = ax + dx * t, ay + dy * t
        pz = az + (bz - az) * t - 26.0 * 4.0 * t * (1.0 - t) - 19.7
        b.box(f"{tag}slat", "deck", px, py, pz - 2.5, L / n + 4.0, LINK_W, 5.0, yaw=yaw)
    bump("wobble slats", n)
    side_ropes(b, tag, ax, ay, az - 19.7, bx, by, bz - 19.7)
    safety_net(b, tag, ax, ay, az, bx, by, bz)
    anchor_posts(b, tag, ax, ay, az, dx / L, dy / L)
    anchor_posts(b, tag, bx, by, bz, dx / L, dy / L)
    bump("wobble bridges")


def build_netspan(b, tag, ax, ay, az, bx, by, bz):
    """A cargo-net span: a walkable rope grid on a shallow incline with border ropes."""
    dx, dy = bx - ax, by - ay
    L = math.hypot(dx, dy)
    if L < 50.0:
        return
    yaw = math.degrees(math.atan2(dy, dx))
    ux, uy = dx / L, dy / L
    nx, ny = uy, -ux
    n_long = 7
    for i in range(n_long):
        off = -LINK_W / 2.0 + LINK_W * i / (n_long - 1)
        sag_rope(b, f"{tag}grid_long", ax + nx * off, ay + ny * off, az - 6.0,
                 bx + nx * off, by + ny * off, bz - 6.0, 16.0, r=1.4)
    n_cross = max(4, int(L / 38.0))
    for i in range(n_cross + 1):
        t = i / n_cross
        cx, cy = ax + dx * t, ay + dy * t
        cz = az + (bz - az) * t - 6.0 - 16.0 * 4.0 * t * (1.0 - t)
        b.box(f"{tag}grid_cross", "rope", cx, cy, cz, LINK_W, 2.6, 2.6, yaw=yaw + 90.0)
    bump("net grid cords", n_long + n_cross + 1)
    for s in (-1.0, 1.0):
        ox, oy = nx * s * (LINK_W / 2.0 + 6.0), ny * s * (LINK_W / 2.0 + 6.0)
        sag_rope(b, f"{tag}border", ax + ox, ay + oy, az + 8.0,
                 bx + ox, by + oy, bz + 8.0, 12.0, r=1.8)
    side_ropes(b, tag, ax, ay, az, bx, by, bz, levels=(70.0, 120.0))
    safety_net(b, tag, ax, ay, az, bx, by, bz)
    anchor_posts(b, tag, ax, ay, az, ux, uy)
    anchor_posts(b, tag, bx, by, bz, ux, uy)
    bump("net spans")


def build_beam(b, tag, ax, ay, az, bx, by, bz):
    """A balance beam slung between the platforms with rope hand lines on tall masts."""
    dx, dy = bx - ax, by - ay
    L = math.hypot(dx, dy)
    if L < 50.0:
        return
    ux, uy = dx / L, dy / L
    segs = max(3, int(L / 300.0))
    prev = None
    for i in range(segs + 1):
        t = i / segs
        px, py = ax + dx * t, ay + dy * t
        pz = az + (bz - az) * t - 18.0 * 4.0 * t * (1.0 - t)
        if prev is not None:
            mx, my, mz = (prev[0] + px) / 2.0, (prev[1] + py) / 2.0, (prev[2] + pz) / 2.0 - 12.0
            seg = math.hypot(px - prev[0], py - prev[1], pz - prev[2])
            ang = math.degrees(math.atan2(py - prev[1], px - prev[0]))
            hl = math.hypot(px - prev[0], py - prev[1])
            pitch = -math.degrees(math.atan2(pz - prev[2], hl)) if hl > 0.5 else 0.0
            b.box(f"{tag}beam", "deck", mx, my, mz, seg + 4.0, 30.0, 24.0, yaw=ang, pitch=pitch)
        prev = (px, py, pz)
    bump("balance beams")
    for s in (-1.0, 1.0):
        ox, oy = uy * s * 95.0, -ux * s * 95.0
        sag_rope(b, f"{tag}handline", ax + ox, ay + oy, az + 130.0,
                 bx + ox, by + oy, bz + 130.0, 20.0, r=1.6)
        for (ex, ey, ez) in ((ax, ay, az), (bx, by, bz)):
            px, py = ex + ox, ey + oy
            b.box(f"{tag}mast", "dark_metal", px, py, ez - 10.0, 8.0, 8.0, 280.0)
    safety_net(b, tag, ax, ay, az, bx, by, bz)
    anchor_posts(b, tag, ax, ay, az, ux, uy)
    anchor_posts(b, tag, bx, by, bz, ux, uy)


def build_discs(b, tag, ax, ay, az, bx, by, bz):
    """Stepping discs hung from overhead ropes, with side ropes and a net below."""
    dx, dy = bx - ax, by - ay
    L = math.hypot(dx, dy)
    if L < 50.0:
        return
    ux, uy = dx / L, dy / L
    for s in (-1.0, 1.0):
        ox, oy = uy * s * 70.0, -ux * s * 70.0
        sag_rope(b, f"{tag}overhead", ax + ox, ay + oy, az + 210.0,
                 bx + ox, by + oy, bz + 210.0, 18.0, r=1.6)
    n = max(4, int(L / 95.0))
    for i in range(n):
        t = (i + 0.5) / n
        px, py = ax + dx * t, ay + dy * t
        pz = az + (bz - az) * t
        topz = az + (bz - az) * t + 210.0 - 18.0 * 4.0 * t * (1.0 - t)
        sway = ((i % 2) * 2 - 1) * 12.0
        qx, qy = px + uy * sway, py - ux * sway
        b.cyl(f"{tag}drop", "rope", qx, qy, (pz + 8.0 + topz) / 2.0, topz - (pz + 8.0), 1.2)
        b.cyl(f"{tag}disc", "deck", qx, qy, pz - 3.5, 8.0, 35.0)
        b.cyl(f"{tag}rim", "fascia", qx, qy, pz - 5.0, 10.0, 37.0)
    bump("stepping discs", n)
    side_ropes(b, tag, ax, ay, az, bx, by, bz, levels=(70.0, 120.0))
    safety_net(b, tag, ax, ay, az, bx, by, bz)
    anchor_posts(b, tag, ax, ay, az, ux, uy)
    anchor_posts(b, tag, bx, by, bz, ux, uy)


LINK_BUILDERS = (build_wobble, build_netspan, build_beam, build_discs)
LINK_NAMES = ("wobble", "net", "beam", "discs")


# ------------------------------------------------------------------ stair
def stair_spot(clear, cx, cy, deck, avoid_yaw):
    """A clear strip for a straight stair flight running out from a platform, facing away
    from the neighbouring platform (avoid_yaw is the direction to that neighbour)."""
    for da in (180.0, 135.0, -135.0, 90.0, -90.0, 45.0, -45.0, 0.0):
        yaw_out = avoid_yaw + da
        r = math.radians(yaw_out)
        ex = cx + math.cos(r) * (DECK_HALF + 40.0)
        ey = cy + math.sin(r) * (DECK_HALF + 40.0)
        bx = cx + math.cos(r) * (DECK_HALF + 640.0)
        by = cy + math.sin(r) * (DECK_HALF + 640.0)
        gz = land(clear, (ex + bx) / 2.0, (ey + by) / 2.0)
        if gz is None or keepout((ex + bx) / 2.0, (ey + by) / 2.0):
            continue
        if deck - gz < 260.0 or deck - gz > 480.0:
            continue
        if clear.blocked_by(min(ex, bx) - 190.0, max(ex, bx) + 190.0, min(ey, by) - 190.0,
                            max(ey, by) + 190.0, gz - 60.0, deck + 160.0) is not None:
            continue
        return (ex, ey, bx, by, gz, yaw_out)
    return None


def build_stair(b, tag, ex, ey, bx, by, gz, deck, yaw_out):
    """A straight stair flight from a footing pad at the foot (bx, by) up to a landing
    tread butting the first platform's fascia at (ex, ey): stringers, treads, double
    rails, support posts and the pad. The top of the flight meets the deck edge."""
    H = deck - gz
    n = max(12, int(math.ceil(H / 18.0)))
    rise = H / n
    L = math.hypot(ex - bx, ey - by)
    yaw = math.degrees(math.atan2(ey - by, ex - bx))
    ux, uy = (ex - bx) / L, (ey - by) / L
    for s in (-1.0, 1.0):
        ox, oy = uy * s * 65.0, -ux * s * 65.0
        mx, my = (bx + ex) / 2.0 + ox, (by + ey) / 2.0 + oy
        ln = math.hypot(L, H)
        b.box(f"{tag}stringer", "steel", mx, my, (gz + deck) / 2.0 - 14.0,
              ln, 8.0, 30.0, yaw=yaw, pitch=-math.degrees(math.atan2(H, L)))
    for i in range(n):
        t = (i + 0.5) / n
        px, py = bx + (ex - bx) * t, by + (ey - by) * t
        top = gz + (i + 1) * rise
        b.box(f"{tag}tread", "deck", px, py, top - 4.0, L / n + 6.0, 130.0, 8.0, yaw=yaw)
    # landing tread butting the fascia (top half a cm under the deck: a step, never coplanar)
    lx, ly = ex + ux * 17.0, ey + uy * 17.0
    b.box(f"{tag}landing", "deck", lx, ly, deck - 4.5, 44.0, 140.0, 8.0, yaw=yaw)
    for s in (-1.0, 1.0):
        px, py = lx + uy * s * 60.0, ly - ux * s * 60.0
        b.box(f"{tag}landpost", "steel", px, py, (gz - 20.0 + deck - 8.5) / 2.0,
              deck - 8.5 - (gz - 20.0), 8.0, 8.0)
    for s in (-1.0, 1.0):
        ox, oy = uy * s * 70.0, -ux * s * 70.0
        posts = []
        for i in range(0, n + 1, 4):
            t = min(1.0, i / n)
            px, py = bx + (ex - bx) * t + ox, by + (ey - by) * t + oy
            top = gz + i * rise
            b.box(f"{tag}railpost", "dark_metal", px, py, top + 52.0, 7.0, 7.0, 104.0)
            posts.append((px, py, top + 104.0))
        for a, c in zip(posts, posts[1:]):
            mx, my, mz = (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0
            seg = math.hypot(c[0] - a[0], c[1] - a[1], c[2] - a[2])
            ang = math.degrees(math.atan2(c[1] - a[1], c[0] - a[0]))
            hl = math.hypot(c[0] - a[0], c[1] - a[1])
            pitch = -math.degrees(math.atan2(c[2] - a[2], hl)) if hl > 0.5 else 0.0
            b.box(f"{tag}rail", "rope", mx, my, mz, seg + 4.0, 2.6, 2.6, yaw=ang, pitch=pitch)
            b.box(f"{tag}railmid", "rope", mx, my, mz - 50.0, seg + 4.0, 2.2, 2.2, yaw=ang, pitch=pitch)
    ox, oy = -ux * 60.0, -uy * 60.0
    b.box(f"{tag}pad", "concrete", bx + ox, by + oy, gz - 9.0, 260.0, 220.0, 22.0)
    b.box(f"{tag}padpost", "dark_metal", bx + ox + 90.0, by + oy - 80.0,
          gz + 59.0, 7.0, 7.0, 118.0)
    lantern_globe(b, bx + ox + 90.0, by + oy - 80.0, gz + 118.0, r=6.0)
    bump("stairs")


# ------------------------------------------------------------------ cafe
def cafe_spot(clear, sx, sy, gz, yaw_out):
    """A clear 12 x 9 m pad for the ground cafe beside the stair base."""
    r = math.radians(yaw_out + 90.0)
    cx, cy = sx + math.cos(r) * 950.0, sy + math.sin(r) * 950.0
    gz2 = land(clear, cx, cy)
    if gz2 is None or keepout(cx, cy):
        return None
    if abs(gz2 - gz) > 150.0:
        return None
    if clear.blocked_by(cx - 620.0, cx + 620.0, cy - 470.0, cy + 470.0, gz2 - 60.0, gz2 + 560.0) is not None:
        return None
    return (cx, cy, gz2)


def build_cafe(b, tag, cx, cy, gz, yaw, rng):
    """The ground cafe: counter with stools, a lit back shelf with bottles, two umbrella
    tables, a helmet rack, a shade sail on four poles, festoons, the lit name sign and lights."""
    f = Frame(b, cx, cy, gz, yaw)
    # counter with a pale top, glow strip, foot rail and three stools
    f.box(f"{tag}counter", "dark_metal", 60.0, 0.0, 0.0, 104.0, 90.0, 260.0)
    f.box(f"{tag}ctop", "deck", 60.0, 0.0, 104.0, 110.0, 104.0, 276.0)
    f.box(f"{tag}cstrip", "glow", 107.0, 0.0, 18.0, 24.0, 3.0, 220.0)
    f.box(f"{tag}frail", "brass", 120.0, 0.0, 28.0, 34.0, 6.0, 240.0)
    for j in (-80.0, 80.0):
        f.box(f"{tag}fbracket", "dark_metal", 112.0, j, 28.0, 34.0, 16.0, 5.0)
    for j in (-80.0, 0.0, 80.0):
        f.cyl(f"{tag}stool", "cream", 150.0, j, 66.0, 74.0, 20.0)
        f.cyl(f"{tag}sstem", "black", 150.0, j, 0.0, 66.0, 3.0)
        f.cyl(f"{tag}sfoot", "black", 150.0, j, 0.0, 4.0, 16.0)
    # back shelf: two posts, a dark back, two lit shelves with bottles, a glow strip
    f.box(f"{tag}bb_back", "dark_metal", -150.0, 0.0, 0.0, 230.0, 8.0, 300.0)
    for z in (70.0, 140.0):
        f.box(f"{tag}bb_shelf", "deck", -132.0, 0.0, z, z + 5.0, 40.0, 280.0)
        for j in range(7):
            ly = -120.0 + j * 40.0
            f.cyl(f"{tag}bottle", ("glass", "glow", "brass")[j % 3], -132.0, ly, z + 5.0, z + 30.0, 4.5)
    f.box(f"{tag}bb_glow", "glow", -130.0, 0.0, 218.0, 224.0, 6.0, 280.0)
    # helmet rack: a low frame with six helmets (squashed spheres, no people)
    f.box(f"{tag}rack_low", "steel", -260.0, 60.0, 40.0, 48.0, 8.0, 200.0)
    f.box(f"{tag}rack_high", "steel", -260.0, 60.0, 110.0, 118.0, 8.0, 200.0)
    for px in (-290.0, -230.0):
        f.box(f"{tag}rack_post", "steel", px, -30.0, 0.0, 118.0, 8.0, 8.0)
        f.box(f"{tag}rack_post", "steel", px, 150.0, 0.0, 118.0, 8.0, 8.0)
    for j in range(6):
        ly = -10.0 + (j % 3) * 70.0
        z = 48.0 if j < 3 else 118.0
        f.ell(f"{tag}helmet", ("cream", "navy", "sage")[j % 3], -260.0, ly, z + 12.0, 16.0, 16.0, 12.0)
    # two umbrella tables with stools
    for (tx, ty, fabric) in ((-320.0, -260.0, "navy"), (240.0, -280.0, "sage")):
        f.cyl(f"{tag}table", "deck", tx, ty, 70.0, 76.0, 70.0)
        f.cyl(f"{tag}tstem", "black", tx, ty, 0.0, 70.0, 4.0)
        f.cyl(f"{tag}tfoot", "black", tx, ty, 0.0, 5.0, 30.0)
        f.cyl(f"{tag}upole", "dark_metal", tx, ty, 76.0, 290.0, 3.5)
        f.cyl(f"{tag}ushade", fabric, tx, ty, 290.0, 306.0, 150.0)
        f.ell(f"{tag}utip", "brass", tx, ty, 306.0, 5.0, 5.0, 8.0)
        for (ox, oy) in ((-110.0, 0.0), (110.0, 0.0)):
            f.cyl(f"{tag}tstool", "cream", tx + ox, ty, 44.0, 50.0, 19.0)
            f.cyl(f"{tag}tsstem", "black", tx + ox, ty, 0.0, 44.0, 3.0)
    # shade sail over the counter: four poles and two sloped fabric panels
    for px, py in ((-190.0, -150.0), (-190.0, 150.0), (190.0, -150.0), (190.0, 150.0)):
        f.cyl(f"{tag}sailpole", "dark_metal", px, py, 0.0, 300.0, 5.0)
        lantern_globe(b, *f.world(px, py), gz + 300.0, r=6.0)
    f.boxc(f"{tag}sail_a", "cream", 0.0, -78.0, 296.0, 400.0, 150.0, 2.0, pitch=8.0)
    f.boxc(f"{tag}sail_b", "sage", 0.0, 78.0, 290.0, 400.0, 150.0, 2.0, pitch=-8.0)
    x0, y0 = f.world(-190.0, -150.0)
    x1, y1 = f.world(190.0, 150.0)
    festoon(b, x0, y0, gz + 290.0, x1, y1, gz + 290.0, sag=50.0)
    # second festoon out to a free pole pair by the tables
    f.cyl(f"{tag}fpost_a", "dark_metal", -420.0, -160.0, 0.0, 260.0, 4.0)
    f.cyl(f"{tag}fpost_b", "dark_metal", 340.0, -180.0, 0.0, 260.0, 4.0)
    xa, ya = f.world(-420.0, -160.0)
    xb, yb = f.world(340.0, -180.0)
    festoon(b, xa, ya, gz + 256.0, xb, yb, gz + 256.0, sag=55.0)
    f.box(f"{tag}signboard", "black", 60.0, -150.0, 150.0, 210.0, 8.0, 330.0)
    f.box(f"{tag}signface", "signface", 64.5, -150.0, 158.0, 202.0, 1.0, 318.0)
    f.text(f"{tag}sign", CAFE_NAME, 66.5, -150.0, 180.0, 15.0, (58, 40, 20), yaw=90.0)
    f.light(f"{tag}light_a", -60.0, 0.0, 270.0, 900.0, 1500.0)
    f.light(f"{tag}light_b", 120.0, -60.0, 250.0, 700.0, 1200.0)
    bump("rope cafes")


def build_entry_sign(b, tag, sx, sy, gz, course_name, yaw):
    """A small lit entry sign at the stair base with the course's invented name."""
    f = Frame(b, sx, sy, gz, yaw)
    for py in (-90.0, 90.0):
        f.box(f"{tag}post", "dark_metal", 0.0, py, 0.0, 230.0, 9.0, 9.0)
    f.box(f"{tag}board", "black", 0.0, 0.0, 150.0, 224.0, 8.0, 210.0)
    f.box(f"{tag}face", "signface", 4.5, 0.0, 158.0, 216.0, 1.0, 198.0)
    f.text(f"{tag}name", course_name, 6.5, 0.0, 187.0, 10.0, (58, 40, 20), yaw=0.0)
    f.box(f"{tag}lant_post", "dark_metal", 0.0, -110.0, 0.0, 114.0, 7.0, 7.0)
    lantern_globe(b, *f.world(0.0, -110.0), gz + 114.0, r=6.0)
    bump("entry signs")


# ------------------------------------------------------------------ siting
def platform_ok(clear, x, y, gz, deck):
    """True when a platform's air box is clear (trees count: thread between them)."""
    if keepout(x, y):
        return False
    return clear.blocked_by(x - 480.0, x + 480.0, y - 480.0, y + 480.0,
                            gz - 60.0, deck + 260.0) is None


def corridor_ok(clear, ax, ay, az, bx, by, bz):
    """True when a span corridor (walkway plus the net below) is clear."""
    x0, x1 = min(ax, bx) - 220.0, max(ax, bx) + 220.0
    y0, y1 = min(ay, by) - 220.0, max(ay, by) + 220.0
    return clear.blocked_by(x0, x1, y0, y1, min(az, bz) - 220.0, max(az, bz) + 260.0) is None


def edge_point(cx, cy, tx, ty):
    """The point on the platform's fascia (267 cm out) facing the target."""
    a = math.atan2(ty - cy, tx - cx)
    return cx + math.cos(a) * (DECK_HALF + 7.0), cy + math.sin(a) * (DECK_HALF + 7.0)


def find_chain(clear, x0, x1, y0, y1, step, want, label):
    """Grid-search a chain of platform spots: each grid point needs land, no keep-out and
    a clear platform box; links need 900-1800 cm spacing, under 200 cm of ground step
    and a clear corridor. Returns [(x, y, gz, deck)] or None."""
    pts = []
    nx = max(2, int((x1 - x0) / step) + 1)
    ny = max(2, int((y1 - y0) / step) + 1)
    for i in range(nx):
        for j in range(ny):
            x = x0 + (x1 - x0) * i / max(1, nx - 1)
            y = y0 + (y1 - y0) * j / max(1, ny - 1)
            gz = land(clear, x, y)
            if gz is None or keepout(x, y):
                continue
            if platform_ok(clear, x, y, gz, gz + DECK_H):
                pts.append((x, y, gz))
    log(f"site {label}: {len(pts)} clear platform spots on a {nx}x{ny} grid")
    # longest chain wins: greedy from every start, keep the longest
    best = []
    for s in pts:
        chain = [s]
        used = {s}
        while len(chain) < want:
            cx, cy, gz = chain[-1][0], chain[-1][1], chain[-1][2]
            nxt = None
            for q in sorted(pts, key=lambda q: math.hypot(q[0] - cx, q[1] - cy)):
                if q in used:
                    continue
                d = math.hypot(q[0] - cx, q[1] - cy)
                if d < SPAN_MIN or d > SPAN_MAX or abs(q[2] - gz) > SPAN_DZ:
                    continue
                ax, ay = edge_point(cx, cy, q[0], q[1])
                ex, ey = edge_point(q[0], q[1], cx, cy)
                if corridor_ok(clear, ax, ay, gz + DECK_H, ex, ey, q[2] + DECK_H):
                    nxt = q
                    break
            if nxt is None:
                break
            chain.append(nxt)
            used.add(nxt)
        if len(chain) > len(best):
            best = chain
    if len(best) < 3:
        log(f"site {label}: no chain of 3 found (best {len(best)})")
        return None
    return [(x, y, gz, gz + DECK_H) for (x, y, gz) in best[:want]]


def try_course(b, clear, chain, course_name, rng):
    """Verify every box of a chained course with is_clear, then queue it into a local Batch.
    Returns True on success, None when any check fails."""
    tag = f"c{COUNT.get('courses', 0):02d}_"
    decks = [(x, y, deck) for (x, y, gz, deck) in chain]
    avoid_in = math.degrees(math.atan2(chain[1][1] - chain[0][1], chain[1][0] - chain[0][0]))
    stair = stair_spot(clear, chain[0][0], chain[0][1], chain[0][3], avoid_in)
    if stair is None:
        return None
    ex, ey, bx, by, sgz, syaw = stair
    cafe = cafe_spot(clear, bx, by, sgz, syaw)
    if cafe is None:
        return None
    avoid_out = math.degrees(math.atan2(chain[-2][1] - chain[-1][1],
                                        chain[-2][0] - chain[-1][0]))
    exit_stair = stair_spot(clear, chain[-1][0], chain[-1][1], chain[-1][3], avoid_out)
    if exit_stair is None:
        return None
    xx, xy, wx, wy, xgz, xyaw = exit_stair
    cx, cy, cgz = cafe
    checks = []
    for (x, y, gz, deck) in chain:
        checks.append((x - 480.0, x + 480.0, y - 480.0, y + 480.0, gz - 60.0, deck + 260.0,
                       f"{tag}platform at ({x:.0f}, {y:.0f})"))
    checks.append((min(ex, bx) - 190.0, max(ex, bx) + 190.0, min(ey, by) - 190.0,
                   max(ey, by) + 190.0, sgz - 60.0, chain[0][3] + 160.0,
                   f"{tag}stair at ({ex:.0f}, {ey:.0f})"))
    checks.append((min(xx, wx) - 190.0, max(xx, wx) + 190.0, min(xy, wy) - 190.0,
                   max(xy, wy) + 190.0, xgz - 60.0, chain[-1][3] + 160.0,
                   f"{tag}exit stair at ({xx:.0f}, {xy:.0f})"))
    checks.append((cx - 620.0, cx + 620.0, cy - 470.0, cy + 470.0, cgz - 60.0, cgz + 560.0,
                   f"{tag}cafe at ({cx:.0f}, {cy:.0f})"))
    for k in range(len(decks) - 1):
        ax, ay, az = decks[k]
        qx, qy, qz = decks[k + 1]
        px, py = edge_point(ax, ay, qx, qy)
        rx, ry = edge_point(qx, qy, ax, ay)
        checks.append((min(px, rx) - 220.0, max(px, rx) + 220.0, min(py, ry) - 220.0,
                       max(py, ry) + 220.0, min(az, qz) - 220.0, max(az, qz) + 260.0,
                       f"{tag}{LINK_NAMES[k % 4]} span {k}->{k + 1}"))
    for c in checks:
        if not clear.is_clear(*c):
            return None
    local = Batch()
    snap = dict(COUNT)
    try:
        for k, (x, y, gz, deck) in enumerate(chain):
            build_platform(local, f"{tag}p{k}_", x, y, gz, deck, rng)
        for k in range(len(decks) - 1):
            ax, ay, az = decks[k]
            qx, qy, qz = decks[k + 1]
            px, py = edge_point(ax, ay, qx, qy)
            rx, ry = edge_point(qx, qy, ax, ay)
            LINK_BUILDERS[k % 4](local, f"{tag}{LINK_NAMES[k % 4]}{k}_", px, py, az, rx, ry, qz)
        build_stair(local, f"{tag}st_", ex, ey, bx, by, sgz, chain[0][3], syaw)
        build_stair(local, f"{tag}xo_", xx, xy, wx, wy, xgz, chain[-1][3], xyaw)
        build_cafe(local, f"{tag}cafe_", cx, cy, cgz, syaw + 90.0, rng)
        build_entry_sign(local, f"{tag}e_", bx, by, sgz, course_name, syaw)
        build_entry_sign(local, f"{tag}x_", wx, wy, xgz, "TRAIL EXIT", xyaw)
        local.light(f"{tag}entry", bx, by, sgz + 320.0, 700.0, 1200.0)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"course {course_name} FAILED during build, nothing from it kept: {e}")
        return None
    for c in checks:
        clear.claim(*c[:6])
    b.merge(local)
    bump("courses")
    log(f"built {course_name}: {len(chain)} platforms, {len(chain) - 1} spans, entry and "
        "exit stairs, cafe, signs")
    return True


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    built = []                  # course names in order

    # Course 1: a Garden District park block. Course 2: a wooded Hillside block, then the
    # bayfront park lawns (plaza rect kept out of the grid) as a fallback.
    sites = []
    gblocks = [b for b in OP.district_blocks("gardens")]
    hblocks = [b for b in OP.district_blocks("hillside")]
    for bname in sorted(gblocks, key=OP.seed):
        try:
            x0, x1, y0, y1 = OP.block(bname)
        except Exception:  # noqa: BLE001
            continue
        sites.append((f"gardens {bname}", x0 + 1600.0, x1 - 1600.0, y0 + 1600.0, y1 - 1600.0, 900.0, 5))
    for bname in sorted(hblocks, key=OP.seed):
        try:
            x0, x1, y0, y1 = OP.block(bname)
        except Exception:  # noqa: BLE001
            continue
        sites.append((f"hillside {bname}", x0 + 1600.0, x1 - 1600.0, y0 + 1600.0, y1 - 1600.0, 900.0, 4))
    sites.append(("bayfront west", -2600.0, 400.0, -12000.0, -4300.0, 700.0, 5))
    sites.append(("bayfront east", 2000.0, 5200.0, -12000.0, -4300.0, 700.0, 5))

    for label, x0, x1, y0, y1, step, want in sites:
        if len(built) >= MAX_COURSES:
            break
        if x0 >= x1 or y0 >= y1:
            continue
        chain = find_chain(clear, x0, x1, y0, y1, step, want, label)
        if chain is None:
            SKIPPED.append(f"{label} (no chain)")
            continue
        rng = random.Random(OP.seed("prpcx-" + label))
        name = COURSE_NAMES[len(built) % len(COURSE_NAMES)]
        ok = try_course(batch, clear, chain, name, rng)
        if ok:
            built.append(f"{name} ({label})")
        else:
            SKIPPED.append(f"{label} (checks failed: stairs, cafe or a span box)")
            log(f"{label}: chain failed its checks; trying no further chains there")

    batch.flush()
    log(f"courses built: {len(built)}/{MAX_COURSES} " + (", ".join(built) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + ("; ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    if not built:
        log("WARNING: no rope course found a clear chain of platforms this run; nothing was built")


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
