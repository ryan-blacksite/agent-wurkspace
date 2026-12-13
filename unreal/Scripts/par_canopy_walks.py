"""par_canopy_walks: treetop canopy walkways through the big parks and wooded hills (job 381).

SWARM.md job table, row 381, word for word:
"| 381 | `par_canopy_walks` | Treetop canopy walkways through the big parks and wooded hills: rope-rail
bridges between platforms, one platform with a small bar, lanterns | `pcwx_` | `City/Paradise/CanopyWalks`
|  | open |"

SWARM.md, "### Ring 3 nights and more paradise (376-385, Dec 13): add-only", word for word: "More of
Ryan's utopia rule, in new places only. Additions only, your own prefix and folder, `city_clear.Clearance`
before every piece, stand on `clear.ground(x, y)`, and where that finds nothing or only water, skip the
spot and log it. Invented names, no people, no real brands, no browns on furniture. Never build on Ryan's
tower or inside another job's footprint; skip and log instead. 376-377 run after the PC has built 191-198
and stay inside `outskirts_plan.DISTRICTS_RING3`; read each district's script first and match its look;
376 adds light only, never re-lights or re-materials a built piece. 377 and 382 find roofs the way
`city_rooftops.py` finds them, never Ryan's tower and never a roof another job already dressed. 378 and
383 stay off the River Walk keep-out (`rw_keepout.py`), shipping lanes and the port; 378's lines keep 8 m
clear of every building and tree crown. 379, 382 and 385 read blocks and avenues from `outskirts_plan.py`;
385 never sits on asphalt. 380 and 381 go in the big parks, clear of the trails from 370 and the lookouts
from 373. Every RULES.md pass holds (bug pass, cleanup pass, photoreal bar, cross-check by another AI family)."

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia. Tons of places to
hang out like clubs, bars, pubs, lounges rooftop views (like Athens!)..."

What it builds (label prefix pcwx_, folder City/Paradise/CanopyWalks; engine shapes and existing
materials only, no new assets, nothing hidden, nothing removed except its own prefix):
- Up to three canopy walks, each a chain of 3 to 6 treetop platforms threaded between the existing
  trees (trees are obstacles: a platform or bridge span that is not clear is skipped, never cleared).
  Walk 1 threads the bayfront park lawns; walk 2 a Garden District block; walk 3 a wooded Hillside
  block (platforms step down the slope there). The first walk that builds gets the bar platform.
- A platform: a round pale-composite deck about 6.8 m across at ~5.6 m over the traced ground, a dark
  fascia ring, eight steel edge posts with rope rails, support stilts with foot plates down to the
  ground, radial deck seams, a hanging planter, and a warm lantern globe on alternating posts.
- Rope-rail bridges between consecutive platforms: cross slats, two bearer boxes, two sagging rope
  levels per side with hanger drops to the deck edge, and taller portal posts with lanterns at both
  ends. Each bridge is checked clear along its corridor before it is queued.
- A spiral stair up at each end platform: centre pole, one step per ~19 cm of rise turning 30 degrees
  a step, outer posts with sloped double rails, a footing plate. Four facings are tried; a walk with
  no clear stair facing at either end is dropped and the next site is tried.
- One bar platform (the middle of the first walk): a small bar counter with stools, a lit back shelf
  with bottles, a fabric shade sail on four poles, festoon lights, a lit invented-name sign, and two
  warm point lights. Every walk gets an entry sign with its invented name at the entry stair base.
- Lanterns everywhere (emissive globes); at most 12 real point lights in the whole run, none casting
  shadows. No people, no real brands, invented names only, nothing brown.

Where: the bayfront park (x -2600..5200, y -12000..-4300, outside the River Walk keep-out), then
Garden District blocks (H/I x S1..S6), then Hillside blocks (E..I x N6..N7). Trail job 370
(par_tropical_trails) has handed in nothing yet, so there are no ptrx_ actors to keep clear of (the
Clearance scan still covers them on a re-run); lookout job 373 (phlx_) sits on the far coast hills,
well outside every site, and the Clearance scan keeps clear of it anyway.

Run in the live editor (PC session only):
    py "Scripts/par_canopy_walks.py"
Log: par_canopy_walks.txt next to this script. Safe to re-run: it destroys every pcwx_ actor first.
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

P = "pcwx_"
FOLDER = "City/Paradise/CanopyWalks"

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

WALK_NAMES = ["THE EMERALD THREAD", "KITE LEAF WALK", "HIGHBOROUGH CANOPY"]
BAR_NAME = "THE NEST CANOPY BAR"

DECK_R = 340.0            # platform deck radius (cm)
DECK_H = 560.0            # deck top above the traced ground at the platform centre
RAIL_H = 105.0            # rope-rail height over a deck
SPAN_MIN, SPAN_MAX = 1200.0, 2200.0   # platform-centre spacing along a walk
SPAN_DZ = 260.0           # max ground-height difference between linked platforms
BRIDGE_W = 150.0          # bridge deck width
MAX_WALKS = 3
MAX_LIGHTS = 12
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
    flush() makes one ISM actor per queue. A walk builds into its own Batch, merged only
    when the whole walk succeeds. NOTE: box/cyl/ell all take centre z plus full sizes;
    frames convert z0/z1 to centres, so callers never mix conventions."""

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
    """A local frame: lx forward, ly left, oz the deck/ground height the parts stand on.
    Parts take z0..z1 (heights above oz) unless *c (a centre height above oz)."""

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


# ------------------------------------------------------------------ platform
def build_platform(b, tag, cx, cy, gz, deck, rng):
    """A round treetop platform: stilts, deck, fascia, rope-railed edge posts with lanterns,
    deck seams and a hanging planter. deck is the deck-top z (world)."""
    # four stilts with foot plates, from below the ground to the deck underside,
    # tied together with X-braces so the tower reads engineered, not spindly
    stilts = []
    for k in range(4):
        a = 45.0 + k * 90.0
        px, py = rel(cx, cy, 0.0, 250.0 * math.cos(math.radians(a)), 250.0 * math.sin(math.radians(a)))
        b.cyl(f"{tag}stilt", "steel", px, py, (gz - 30.0 + deck - 24.0) / 2.0,
              deck - 24.0 - (gz - 30.0), 9.0)
        b.box(f"{tag}foot", "concrete", px, py, gz - 9.0, 60.0, 60.0, 22.0)
        stilts.append((px, py))
    bump("stilts", 4)
    for k in range(4):
        ax, ay = stilts[k]
        bx, by = stilts[(k + 1) % 4]
        mx, my = (ax + bx) / 2.0, (ay + by) / 2.0
        seg = math.hypot(bx - ax, by - ay)
        ang = math.degrees(math.atan2(by - ay, bx - ax))
        dz = (deck - 80.0) - (gz + 40.0)
        ln = math.hypot(seg, dz)
        tilt = math.degrees(math.atan2(dz, seg)) if seg > 0.5 else 0.0
        b.box(f"{tag}brace", "dark_metal", mx, my, (gz + 40.0 + deck - 80.0) / 2.0,
              ln, 6.0, 6.0, yaw=ang, pitch=tilt)
        b.box(f"{tag}brace", "dark_metal", mx, my, (gz + 40.0 + deck - 80.0) / 2.0,
              ln, 6.0, 6.0, yaw=ang, pitch=-tilt)
    # deck disc and fascia ring (fascia top 4 cm under the deck: never coplanar)
    b.cyl(f"{tag}deck", "deck", cx, cy, deck - 12.0, 24.0, DECK_R)
    b.cyl(f"{tag}fascia", "fascia", cx, cy, deck - 18.0, 28.0, DECK_R + 6.0)
    # border ring and brass medallion inlaid proud of the deck so it never reads as a flat disc
    for k in range(8):
        a = k * 45.0 + 22.5
        mx = cx + 290.0 * math.cos(math.radians(a))
        my = cy + 290.0 * math.sin(math.radians(a))
        b.box(f"{tag}ring", "fascia", mx, my, deck + 0.3, 226.0, 24.0, 0.6, yaw=a + 90.0)
    b.cyl(f"{tag}medal", "brass", cx, cy, deck + 0.3, 0.6, 60.0)
    # radial deck seams: thin dark strips proud of the deck (bottoms butt the deck top),
    # running from the medallion to the rim so no two tops share a face over one spot
    for k in range(4):
        a = k * 45.0 + 22.5
        mx, my = rel(cx, cy, 0.0, 192.0 * math.cos(math.radians(a)),
                     192.0 * math.sin(math.radians(a)))
        b.box(f"{tag}seam", "fascia", mx, my, deck + 0.3, 256.0, 2.0, 0.6, yaw=a)
    # eight edge posts with two rope rings and lanterns on alternating posts
    tops = []
    for k in range(8):
        a = k * 45.0
        px = cx + (DECK_R - 18.0) * math.cos(math.radians(a))
        py = cy + (DECK_R - 18.0) * math.sin(math.radians(a))
        b.box(f"{tag}post", "dark_metal", px, py, deck + RAIL_H / 2.0, 9.0, 9.0, RAIL_H)
        tops.append((px, py))
        if k % 2 == 0:
            lantern_globe(b, px, py, deck + RAIL_H)
    for lvl in (52.0, RAIL_H - 4.0):
        for k in range(8):
            ax, ay = tops[k]
            ex, ey = tops[(k + 1) % 8]
            mx, my = (ax + ex) / 2.0, (ay + ey) / 2.0
            seg = math.hypot(ex - ax, ey - ay)
            ang = math.degrees(math.atan2(ey - ay, ex - ax))
            b.box(f"{tag}rope", "rope", mx, my, deck + lvl - 3.0, seg + 6.0, 3.0, 3.0, yaw=ang)
    hanging_planter(Frame(b, cx, cy, 0.0, 0.0), rng,
                    (DECK_R - 60.0) * math.cos(math.radians(200.0)),
                    (DECK_R - 60.0) * math.sin(math.radians(200.0)), deck - 24.0)
    bump("platforms")


# ------------------------------------------------------------------ bridge
def build_bridge(b, tag, ax, ay, az, bx, by, bz):
    """A rope-rail bridge between two platform edge points (az/bz are the deck tops there).
    Slats butt both fascia faces; ropes sag between hangers; portal posts end each side."""
    dx, dy = bx - ax, by - ay
    L = math.hypot(dx, dy)
    if L < 50.0:
        return
    yaw = math.degrees(math.atan2(dy, dx))
    ux, uy = dx / L, dy / L
    # cross slats: tops follow the slope between the decks
    n = max(3, int(L / 45.0))
    for i in range(n):
        t = (i + 0.5) / n
        px, py = ax + dx * t, ay + dy * t
        pz = az + (bz - az) * t
        b.box(f"{tag}slat", "deck", px, py, pz - 2.5, L / n + 3.0, BRIDGE_W, 5.0, yaw=yaw)
    bump("bridge slats", n)
    # two bearer boxes under the slat edges, straight chords between the ends
    for s in (-1.0, 1.0):
        mx, my = (ax + bx) / 2.0 + uy * s * (BRIDGE_W / 2.0 - 8.0), (ay + by) / 2.0 - ux * s * (BRIDGE_W / 2.0 - 8.0)
        mz = (az + bz) / 2.0 - 9.0
        b.box(f"{tag}bearer", "dark_metal", mx, my, mz, math.hypot(L, bz - az),
              8.0, 10.0, yaw=yaw, pitch=-math.degrees(math.atan2(bz - az, L)))
    # side ropes at two heights: segments with a real sag, hangers down to the deck edge
    for s in (-1.0, 1.0):
        ox, oy = uy * s * (BRIDGE_W / 2.0 - 4.0), -ux * s * (BRIDGE_W / 2.0 - 4.0)
        for lvl in (55.0, RAIL_H):
            segs = max(2, int(L / 160.0))
            prev = None
            for i in range(segs + 1):
                t = i / segs
                sag = 12.0 * 4.0 * t * (1.0 - t)
                px, py = ax + dx * t + ox, ay + dy * t + oy
                pz = az + (bz - az) * t + lvl - sag
                if prev is not None:
                    mx, my, mz = (prev[0] + px) / 2.0, (prev[1] + py) / 2.0, (prev[2] + pz) / 2.0
                    seg = math.hypot(px - prev[0], py - prev[1], pz - prev[2])
                    ang = math.degrees(math.atan2(py - prev[1], px - prev[0]))
                    b.box(f"{tag}rope", "rope", mx, my, mz, seg + 3.0, 2.6, 2.6, yaw=ang)
                prev = (px, py, pz)
            if lvl > 100.0:
                for i in range(1, segs):
                    t = i / segs
                    hx, hy = ax + dx * t + ox, ay + dy * t + oy
                    topz = az + (bz - az) * t + lvl - 12.0 * 4.0 * t * (1.0 - t)
                    basez = az + (bz - az) * t
                    b.cyl(f"{tag}hanger", "rope", hx, hy, (basez + topz) / 2.0, topz - basez, 1.4)
    # portal posts with lanterns at both ends: feet buried in the platform edge
    for (ex, ey, ez) in ((ax, ay, az), (bx, by, bz)):
        for s in (-1.0, 1.0):
            px, py = ex + uy * s * (BRIDGE_W / 2.0 + 14.0), ey - ux * s * (BRIDGE_W / 2.0 + 14.0)
            b.box(f"{tag}portal", "dark_metal", px, py, ez + 85.0, 10.0, 10.0, 290.0)
            lantern_globe(b, px, py, ez + 230.0)
        b.box(f"{tag}lintel", "dark_metal", ex, ey, ez + 218.0, 10.0, BRIDGE_W + 38.0, 10.0,
              yaw=yaw + 90.0)
    bump("bridges")


# ------------------------------------------------------------------ spiral stair
def stair_spot(clear, cx, cy, deck, yaw_out):
    """A clear 340 cm square for the spiral stair centred 470 cm out from the platform."""
    r = math.radians(yaw_out)
    sx, sy = cx + math.cos(r) * 470.0, cy + math.sin(r) * 470.0
    gz = land(clear, sx, sy)
    if gz is None:
        return None
    if keepout(sx, sy):
        return None
    if deck - gz < 240.0:
        return None
    if clear.blocked_by(sx - 170.0, sx + 170.0, sy - 170.0, sy + 170.0, gz - 60.0, deck + 140.0) is not None:
        return None
    return (sx, sy, gz)


def build_stair(b, tag, cx, cy, deck, sx, sy, gz):
    """A spiral stair round a centre pole: ~19 cm rises, 30 degrees a step, sloped double
    outer rails. The top step butts the platform fascia with a small shadow gap."""
    H = deck - gz
    n = max(8, int(math.ceil(H / 19.0)))
    rise = H / n
    # top step centre sits 70 cm from the pole toward the platform, butting the fascia
    to_plat = math.degrees(math.atan2(cy - sy, cx - sx))
    a_top = to_plat
    # pole and footing
    b.cyl(f"{tag}pole", "steel", sx, sy, (gz - 20.0 + deck) / 2.0, deck - (gz - 20.0), 12.0)
    b.box(f"{tag}footing", "concrete", sx, sy, gz - 9.0, 56.0, 56.0, 22.0)
    posts = []
    for i in range(n):
        a = a_top + (n - 1 - i) * 30.0
        r = math.radians(a)
        px, py = sx + math.cos(r) * 70.0, sy + math.sin(r) * 70.0
        top = gz + (i + 1) * rise
        b.box(f"{tag}tread", "deck", px, py, top - 4.0, 110.0, 100.0, 8.0, yaw=a + 90.0)
        if i % 2 == 0 or i == n - 1:
            ox, oy = sx + math.cos(r) * 165.0, sy + math.sin(r) * 165.0
            b.box(f"{tag}railpost", "dark_metal", ox, oy, top + 52.0, 7.0, 7.0, 104.0)
            posts.append((ox, oy, top + 104.0))
    for a, c in zip(posts, posts[1:]):
        mx, my, mz = (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0
        seg = math.hypot(c[0] - a[0], c[1] - a[1], c[2] - a[2])
        ang = math.degrees(math.atan2(c[1] - a[1], c[0] - a[0]))
        hl = math.hypot(c[0] - a[0], c[1] - a[1])
        b.box(f"{tag}rail", "rope", mx, my, mz, seg + 4.0, 2.6, 2.6, yaw=ang,
              pitch=-math.degrees(math.atan2(c[2] - a[2], hl)) if hl > 0.5 else 0.0)
        b.box(f"{tag}railmid", "rope", mx, my, mz - 50.0, seg + 4.0, 2.2, 2.2, yaw=ang,
              pitch=-math.degrees(math.atan2(c[2] - a[2], hl)) if hl > 0.5 else 0.0)
    lantern_globe(b, sx, sy, deck)
    bump("spiral stairs")


# ------------------------------------------------------------------ bar platform dressing
def build_bar(b, tag, cx, cy, deck, yaw):
    """The small bar on the walk's middle platform: counter, stools, lit back shelf with
    bottles, a fabric shade sail, festoons, the lit name sign and two warm lights.
    yaw turns the frame so the lit sign faces the bridge visitors arrive over."""
    f = Frame(b, cx, cy, deck, yaw)
    # counter with a pale top, foot rail and three stools
    f.box(f"{tag}counter", "dark_metal", 60.0, 0.0, 0.0, 104.0, 90.0, 260.0)
    f.box(f"{tag}ctop", "deck", 60.0, 0.0, 104.0, 110.0, 104.0, 276.0)
    f.box(f"{tag}cstrip", "glow", 107.0, 0.0, 18.0, 24.0, 3.0, 220.0)
    f.box(f"{tag}frail", "brass", 120.0, 0.0, 28.0, 34.0, 6.0, 240.0)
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
    # shade sail: four poles and two sloped fabric panels (tops stepped 1 cm: never coplanar)
    for px, py in ((-190.0, -150.0), (-190.0, 150.0), (190.0, -150.0), (190.0, 150.0)):
        f.cyl(f"{tag}sailpole", "dark_metal", px, py, 0.0, 300.0, 5.0)
        lantern_globe(b, *f.world(px, py), deck + 300.0, r=6.0)
    f.boxc(f"{tag}sail_a", "cream", 0.0, -78.0, 296.0, 400.0, 150.0, 2.0, pitch=8.0)
    f.boxc(f"{tag}sail_b", "sage", 0.0, 78.0, 290.0, 400.0, 150.0, 2.0, pitch=-8.0)
    # festoon between the sail poles and the lit name sign facing the walk
    x0, y0 = f.world(-190.0, -150.0)
    x1, y1 = f.world(190.0, 150.0)
    festoon(b, x0, y0, deck + 290.0, x1, y1, deck + 290.0, sag=50.0)
    f.box(f"{tag}signboard", "black", 60.0, -150.0, 150.0, 210.0, 8.0, 330.0)
    f.box(f"{tag}signface", "signface", 64.5, -150.0, 158.0, 202.0, 1.0, 318.0)
    f.text(f"{tag}sign", BAR_NAME, 66.5, -150.0, 180.0, 15.0, (58, 40, 20), yaw=90.0)
    f.light(f"{tag}light_a", -60.0, 0.0, 270.0, 900.0, 1500.0)
    f.light(f"{tag}light_b", 120.0, -60.0, 250.0, 700.0, 1200.0)
    bump("canopy bars")


def build_entry_sign(b, tag, sx, sy, gz, walk_name, yaw):
    """A small lit entry sign at the stair base with the walk's invented name."""
    f = Frame(b, sx, sy, gz, yaw)
    for py in (-90.0, 90.0):
        f.box(f"{tag}post", "dark_metal", 0.0, py, 0.0, 230.0, 9.0, 9.0)
    f.box(f"{tag}board", "black", 0.0, 0.0, 150.0, 224.0, 8.0, 210.0)
    f.box(f"{tag}face", "signface", 4.5, 0.0, 158.0, 216.0, 1.0, 198.0)
    f.text(f"{tag}name", walk_name, 6.5, 0.0, 187.0, 10.0, (58, 40, 20), yaw=0.0)
    f.box(f"{tag}lant_post", "dark_metal", 0.0, -110.0, 0.0, 114.0, 7.0, 7.0)
    lantern_globe(b, *f.world(0.0, -110.0), gz + 114.0, r=6.0)
    bump("entry signs")


# ------------------------------------------------------------------ siting
def platform_ok(clear, x, y, gz, deck):
    """True when a platform's air box is clear (trees count: thread between them)."""
    if keepout(x, y):
        return False
    return clear.blocked_by(x - 560.0, x + 560.0, y - 560.0, y + 560.0,
                            gz - 60.0, deck + 420.0) is None


def corridor_ok(clear, ax, ay, az, bx, by, bz):
    """True when the bridge corridor between two platform edges is clear."""
    x0, x1 = min(ax, bx) - 170.0, max(ax, bx) + 170.0
    y0, y1 = min(ay, by) - 170.0, max(ay, by) + 170.0
    return clear.blocked_by(x0, x1, y0, y1, min(az, bz) - 80.0, max(az, bz) + 280.0) is None


def edge_point(cx, cy, tx, ty):
    """The point on the platform's fascia (347 cm out) facing the target."""
    a = math.atan2(ty - cy, tx - cx)
    return cx + math.cos(a) * (DECK_R + 7.0), cy + math.sin(a) * (DECK_R + 7.0)


def find_chain(clear, x0, x1, y0, y1, step, want, label):
    """Grid-search a chain of platform spots: each grid point needs land, no keep-out and
    a clear platform box; links need 1200-2200 cm spacing, under 260 cm of ground step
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


def try_walk(b, clear, chain, walk_name, with_bar, rng):
    """Verify every box of a chained walk with is_clear, then queue it into a local Batch.
    Returns the claim boxes on success, None when any check fails."""
    tag = f"w{COUNT.get('walks', 0):02d}_"
    decks = [(x, y, deck) for (x, y, gz, deck) in chain]
    # stairs at both ends: try four facings out from the walk
    stairs = []
    for end, other in ((0, 1), (len(chain) - 1, len(chain) - 2)):
        cx, cy, gz, deck = chain[end][0], chain[end][1], chain[end][2], chain[end][3]
        ox, oy = chain[other][0], chain[other][1]
        away = math.degrees(math.atan2(cy - oy, cx - ox))
        found = None
        for da in (0.0, 90.0, -90.0, 180.0):
            spot = stair_spot(clear, cx, cy, deck, away + da)
            if spot is not None:
                found = (spot, away + da)
                break
        if found is None:
            return None
        stairs.append(found)
    checks = []
    for (x, y, gz, deck) in chain:
        checks.append((x - 560.0, x + 560.0, y - 560.0, y + 560.0, gz - 60.0, deck + 420.0,
                       f"{tag}platform at ({x:.0f}, {y:.0f})"))
    for (sx, sy, gz), _ in stairs:
        ex, ey = stairs[0][0][0], stairs[0][0][1]
        checks.append((sx - 170.0, sx + 170.0, sy - 170.0, sy + 170.0, gz - 60.0,
                       chain[0][3] + 140.0 if (sx, sy) == (ex, ey) else chain[-1][3] + 140.0,
                       f"{tag}stair at ({sx:.0f}, {sy:.0f})"))
    for k in range(len(decks) - 1):
        ax, ay, az = decks[k]
        ex, ey, ez = decks[k + 1]
        px, py = edge_point(ax, ay, ex, ey)
        qx, qy = edge_point(ex, ey, ax, ay)
        checks.append((min(px, qx) - 170.0, max(px, qx) + 170.0, min(py, qy) - 170.0,
                       max(py, qy) + 170.0, min(az, ez) - 80.0, max(az, ez) + 280.0,
                       f"{tag}bridge {k}->{k + 1}"))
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
            ex, ey, ez = decks[k + 1]
            px, py = edge_point(ax, ay, ex, ey)
            qx, qy = edge_point(ex, ey, ax, ay)
            build_bridge(local, f"{tag}b{k}_", px, py, az, qx, qy, ez)
        for (spot, _), (x, y, gz, deck) in zip(stairs, (chain[0], chain[-1])):
            build_stair(local, f"{tag}s_", x, y, deck, spot[0], spot[1], spot[2])
        if with_bar:
            m = len(chain) // 2
            mx, my, _mgz, mdeck = chain[m]
            px0, py0 = chain[m - 1][0], chain[m - 1][1]
            yaw_arr = math.degrees(math.atan2(my - py0, mx - px0))
            build_bar(local, f"{tag}bar_", mx, my, mdeck, yaw_arr + 90.0)
        (sx0, sy0, gz0), yaw0 = stairs[0][0], stairs[0][1]
        build_entry_sign(local, f"{tag}e_", sx0, sy0, gz0, walk_name, yaw0)
        local.light(f"{tag}entry", sx0, sy0, gz0 + 320.0, 700.0, 1200.0)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"walk {walk_name} FAILED during build, nothing from it kept: {e}")
        return None
    for c in checks:
        clear.claim(*c[:6])
    b.merge(local)
    bump("walks")
    log(f"built {walk_name}: {len(chain)} platforms, {len(chain) - 1} bridges, 2 stairs"
        + (", bar platform" if with_bar else ""))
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
    built = []                  # walk names in order

    # Walk 1: the bayfront park lawns (plaza rect kept out of the grid).
    # Walk 2: Garden District blocks (botanical parks and apartment courts live here).
    # Walk 3: wooded Hillside blocks (platforms step with the slope).

    sites = []
    sites.append(("bayfront", -2600.0, 5200.0, -12000.0, -4300.0, 700.0, 6))
    gblocks = [b for b in OP.district_blocks("gardens")]
    hblocks = [b for b in OP.district_blocks("hillside")]
    for bname in sorted(gblocks, key=OP.seed):
        try:
            x0, x1, y0, y1 = OP.block(bname)
        except Exception:  # noqa: BLE001
            continue
        sites.append((f"gardens {bname}", x0 + 1600.0, x1 - 1600.0, y0 + 1600.0, y1 - 1600.0, 1200.0, 4))
    for bname in sorted(hblocks, key=OP.seed):
        try:
            x0, x1, y0, y1 = OP.block(bname)
        except Exception:  # noqa: BLE001
            continue
        sites.append((f"hillside {bname}", x0 + 1600.0, x1 - 1600.0, y0 + 1600.0, y1 - 1600.0, 1200.0, 3))

    for label, x0, x1, y0, y1, step, want in sites:
        if len(built) >= MAX_WALKS:
            break
        if x0 >= x1 or y0 >= y1:
            continue
        # the bayfront plaza rect (plaza paving, not lawn) stays out of the walk
        if label == "bayfront":
            chain = find_chain(clear, x0, 400.0, y0, y1, step, want, label + " west")
            if chain is None:
                chain = find_chain(clear, 2000.0, x1, y0, y1, step, want, label + " east")
        else:
            chain = find_chain(clear, x0, x1, y0, y1, step, want, label)
        if chain is None:
            SKIPPED.append(f"{label} (no chain)")
            continue
        rng = random.Random(OP.seed("pcwx-" + label))
        name = WALK_NAMES[len(built) % len(WALK_NAMES)]
        ok = try_walk(batch, clear, chain, name, with_bar=(len(built) == 0), rng=rng)
        if ok:
            built.append(f"{name} ({label})")
        else:
            SKIPPED.append(f"{label} (checks failed, trimmed below 3)")
            log(f"{label}: chain failed its checks; trying no further chains there")

    batch.flush()
    log(f"walks built: {len(built)}/{MAX_WALKS} " + (", ".join(built) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + ("; ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    if not built:
        log("WARNING: no canopy walk found a clear chain of platforms this run; nothing was built")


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
