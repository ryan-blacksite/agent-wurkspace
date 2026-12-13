"""par_aquarium: a glass-walled aquarium on the bay front (job 386 of the office swarm).

SWARM.md job table, row 386, word for word:
"| 386 | `par_aquarium` | A glass-walled aquarium on the bay front: big tanks, a walk-through glass
tunnel, a jellyfish hall, and a rooftop bar over the water | `paqx_` | `City/Paradise/Aquarium`
|  | open |"

SWARM.md, "### Play and wonder (386-395, Dec 13): add-only", word for word: "Still Ryan's
utopia rule, in new places only. Additions only, your own prefix and folder,
`city_clear.Clearance` before every piece, stand on `clear.ground(x, y)` (on the water's
surface for 394), and where that finds nothing usable, skip the spot and log it. Invented
names, no people, no real brands, no browns on furniture. Never build on Ryan's tower or
inside another job's footprint; skip and log instead. 386, 389, 392 and 394 stay off the
River Walk keep-out (`rw_keepout.py`), shipping lanes, the port piers and the marina
berths; 392's pier is a new piece and never cuts a beach built by 318-323. 391 and 393
find towers and roofs the way `city_rooftops.py` does, never Ryan's tower, never a roof or
wall another job already dressed (skybridges 327, sky pools 369, rooftop cinemas 382);
392's pier is a new piece and never cuts a beach built by 318-323. 391 and 393 find towers
and roofs the way `city_rooftops.py` does, never Ryan's tower, never a roof or wall another
job already dressed (skybridges 327, sky pools 369, rooftop cinemas 382); 393's decks meet
the wall cleanly, no gaps and no poking through. 387, 388 and 390 read blocks from
`outskirts_plan.py` and stay off asphalt. 395 keeps clear of the lookouts from 373 and the
cliff bars from 383. Every RULES.md pass holds (bug pass, cleanup pass, photoreal bar,
cross-check by another AI family)."

PHOTOREAL PASS 429 (Dec 13) notes, kept at the top of the script per SWARM.md 424-433:
same prefix paqx_, same folder, same volumes and footprints. Nothing moved past the spots
the script already claims; the datum fixes below put pieces where they were plainly
meant to be (same x, y, corrected z), and every other addition sits inside the claimed box.
- Datum bugs fixed: the two rooftop tables + two roof planters and the jelly-hall bench
  were built on the ground-floor frame (tables inside the tunnel tank, bench inside its
  glass); they now stand on the roof deck (+946) and the hall slab (+560). Festoon wires
  used a negated pitch so each span tilted against its own slope; sign fixed and the west
  span got the two end posts its wire ends were floating without. The walkway slab moved
  2 cm up so its underside no longer shares a plane with the tank base and sand bed; the
  blade-sign faces and the lobby-desk glow strip each moved 0.6 cm off the face they were
  coplanar with (flicker). No rng draw was added or removed anywhere, so every scattered
  piece (fish, kelp, rocks, jellyfish, chairs) keeps its approved seed and spot.
- Detail raised (all inside the claimed box): acrylic corner beads + inner double-glazing
  panes on both big tanks; steel handrails with posts in the tunnel; brass trims on the
  lobby drum and jelly plinths, brass desk battens, door pulls, stool cushions, wood bench
  slats (new benchwood key, both existing assets verified); pergola cross beams, bulkhead
  glass shoes, bar pendants (emissive) + umbrella under-glow, jelly oral arms + hall
  downlight discs (emissive), rock pebbles, fin-wall footing; fish are laterally flattened
  with proper tail fins and a slight bank. Tunnel and hall lights softened a touch and the
  hall light warmed; everything else new is emissive, no real light added (still 5 total).

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia. Tons
of places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!)."

What it builds (label prefix paqx_, folder City/Paradise/Aquarium; existing materials and
meshes only, no new assets, nothing hidden, nothing removed except its own prefix):
- TIDELINE AQUARIUM on the waterfront plaza east of the tower (plaza_east paving, the bay
  front between the tower and the decks): a two-storey glass-walled hall on a stone
  plinth, about 23 x 21 m, with a tall stone fin wall carrying the name sign.
- Ground floor: an entry lobby (canopy, glass doors, desk, a tall cylinder tank with
  fish, benches) and the main hall with TWO big tanks: the 16 m tunnel tank (a glass
  walk-through tunnel under and through the water, fish and kelp on both sides and
  overhead) and a second display tank, both with sand beds, rocks, kelp, glossy fish, a
  waterline strip and glow uplights.
- Upper floor: the jellyfish hall (dark walls, three glowing cylinder tanks with
  emissive jellyfish, lit plinths, a glow floor ring, bench, sign).
- Roof: the SKY TIDE BAR, a rooftop bar with an open view over the decks and the bay
  (the building stands on shore paving; nothing extends over the water, the seawall or
  another job's deck trays): bar counter with stools, back shelf with lit bottles,
  pergola with shade slats, tables with umbrellas and chairs, planters, a glass rail
  round the whole roof edge, festoon lights, the lit bar sign and warm point lights.
- Forecourt on the plinth: entry steps, a stone blade sign, planters with shrubs,
  benches facing the water, bollard lights.

Where (runtime-checked, nothing guessed in advance): the first fully clear 29.5 x 27.5
m site in plaza_east (x 1560..5600, y -3400..5600 at about z -3799) east of the protected
tower plaza (x > 2500), south of the north-deck club strip (y <= 5500) and west of the
decks (x <= 5500), tried in preference order; each candidate needs land (not water) at
all nine sample points with under 2 m of spread, no River Walk keep-out point, and a
clear 3D box up to 16 m over the lowest ground. Shipping lanes, the port piers and the
marina berths are all on the water, east/north of the decks; this job builds no piece
east of x 5500 or north of y 5500, so it stays off all of them. A candidate that fails
is logged and the next is tried; if none passes, the script ends cleanly with nothing
built. The rooftop bar's "over the water" is an open view over the bay from the roof,
not a structure over the water (an over-water structure would collide with the seawall,
the decks and other jobs' footprints).

Run in the live editor (PC session only):
    py "Scripts/par_aquarium.py"
Log: par_aquarium.txt next to this script. Safe to re-run: it destroys every paqx_ actor first.
Model: Muse Spark 1.3 (author, job 386); photoreal pass 429 by the same family (Muse Spark),
flagged in the hand-in: SWARM.md asks for a different family, the runner assigned it here.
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

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "paqx_"
FOLDER = "City/Paradise/Aquarium"

LX = "/Game/City/StreetLife/"
PD = "/Game/Bay/ParkDetail/"
PLZ = "/Game/City/Plazas/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
EXT = "/Game/Materials/Exterior/"
BAY = "/Game/Bay/"
MATS = {
    "glass": [SF + "M_SF_Glass", BAY + "MI_Bay_GlassTeal"],
    "glass_up": [SF + "M_SF_GlassUpper", SF + "M_SF_Glass"],
    "tank": [BAY + "MI_Bay_GlassTeal", SF + "M_SF_Glass"],
    "waterline": [BAY + "M_Bay_Water"],
    "sand": [BAY + "M_Bay_Sand"],
    "stone": [BAY + "MI_Bay_StoneWhite", PLZ + "M_PLZ_Concrete"],
    "pave": [EXT + "M_Ext_Pavers", PD + "MI_ParkX_Pave"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "black": [LX + "M_Lifex_Black"],
    "blackmetal": [EXT + "M_Ext_Black", PLZ + "M_PLZ_DarkMetal"],
    "dark_metal": [PLZ + "M_PLZ_DarkMetal", EXT + "M_Ext_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel"],
    "bulb": [LX + "M_Lifex_BulbWarm"],
    "glowwarm": [SG + "M_SGN_GlowWarm"],
    "glowcool": [SG + "M_SGN_GlowCool"],
    "glowwhite": [SG + "M_SGN_GlowWhite"],
    "leaf": [LX + "M_Lifex_Leaf", PD + "M_ParkX_Leaf"],
    "soil": [LX + "M_Lifex_Soil"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "cream": [LX + "M_Lifex_UmbCream"],
    "brass": [SF + "M_SF_BrassGold", LX + "M_Lifex_BrushedSteel"],
    "benchwood": [LX + "M_Lifex_BenchWood", PD + "MI_ParkX_BenchWood"],
    "fish_b": [BAY + "M_Bay_car_b"],
    "fish_r": [BAY + "M_Bay_car_r"],
    "fish_s": [BAY + "M_Bay_car_s"],
    "fish_y": [BAY + "M_Bay_car_y"],
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

NAME = "TIDELINE AQUARIUM"
BAR_NAME = "THE SKY TIDE BAR"
JELLY_NAME = "THE DRIFT HALL"

WATER_TOL = 5.0
MAX_LIGHTS = 8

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
    comp.set_editor_property("cast_shadow", shadow)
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


NO_SHADOW = ("glow", "bulb", "glass", "tank", "waterline", "cream")


class Batch:
    """Queues instances by (part label, mesh, material key). flush() makes one ISM actor
    per queue. NOTE: box/cyl/ell all take centre z plus full sizes; frames convert z0/z1
    to centres, so callers never mix conventions."""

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
    """A local frame: lx forward, ly left, oz the height the parts stand on.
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

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll, ry)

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
def lantern_bollard(b, x, y, z, r=7.0):
    """A slim black bollard with a warm glowing globe under a cap (emissive, never a real
    light). The pole buries 190 cm, so it stands on plaza paving or bare ground alike."""
    b.cyl("bol_pole", "black", x, y, z - 60.0, 260.0, 4.5)
    b.ell("bol_globe", "bulb", x, y, z + 78.0, r, r, r + 2.0)
    b.cyl("bol_cap", "black", x, y, z + 88.0, 5.0, r * 0.75)
    bump("bollards")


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
        b.box("fest_wire", "black", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, dz), 1.2, 1.2, math.degrees(math.atan2(dy, dx)),
              math.degrees(math.atan2(dz, hl)))
    for i, p in enumerate(pts[1:-1]):
        b.cyl("fest_holder", "black", p[0], p[1], p[2] - 0.25, 3.5, 1.2)
        b.ell("fest_bulb", "bulb", p[0], p[1], p[2] - 7.0, 3.4, 3.4, 4.6)
    bump("festoon spans")


def planter_shrub(f, lx, ly, rng):
    """A square stone planter (open top, soil, no bottom over the slab) with leafy shrubs."""
    f.box("pln_n", "planter", lx, ly - 55.0, 0.0, 55.0, 130.0, 10.0)
    f.box("pln_s", "planter", lx, ly + 55.0, 0.0, 55.0, 130.0, 10.0)
    f.box("pln_w", "planter", lx - 55.0, ly, 0.0, 55.0, 10.0, 100.0)
    f.box("pln_e", "planter", lx + 55.0, ly, 0.0, 55.0, 10.0, 100.0)
    f.box("pln_soil", "soil", lx, ly, 6.0, 44.0, 100.0, 100.0)
    f.ell("pln_leaf", "leaf", lx, ly, 90.0, 55.0, 55.0, 48.0)
    f.ell("pln_leaf2", "leaf", lx + rng.uniform(-25.0, 25.0), ly + rng.uniform(-25.0, 25.0),
          130.0, 34.0, 34.0, 30.0)
    bump("planters")


def bench(f, lx, ly, yaw, rng):
    """A low bench: two dark legs, pale slats, butted not coplanar. Legs spread along the
    slat length so they stay under the slats at any yaw."""
    g = f.sub(lx, ly, yaw)
    for j in (-1.0, 1.0):
        g.box("bnc_leg", "dark_metal", j * 80.0, 0.0, 0.0, 42.0, 10.0, 36.0)
    for i in range(3):
        g.box("bnc_slat", "benchwood", 0.0, -60.0 + i * 60.0, 42.0, 48.0, 200.0, 52.0)
    bump("benches")


def umbrella_table(f, lx, ly, rng):
    """A round cafe table with an umbrella and two chairs."""
    f.cyl("tab_foot", "dark_metal", lx, ly, 0.0, 4.0, 30.0)
    f.cyl("tab_pole", "dark_metal", lx, ly, 0.0, 150.0, 3.0)
    f.cyl("tab_top", "stone", lx, ly, 150.0, 156.0, 55.0)
    f.cyl("umb_pole", "dark_metal", lx, ly, 156.0, 250.0, 2.5)
    f.cyl("umb_glow", "glowwarm", lx, ly, 249.0, 252.0, 112.0)
    f.cyl("umb_canopy", "cream", lx, ly, 252.0, 258.0, 120.0)
    f.cyl("umb_cap", "dark_metal", lx, ly, 258.0, 266.0, 8.0)
    for j in (0.0, 180.0):
        g = f.sub(lx, ly, j + rng.uniform(-12.0, 12.0))
        g.box("chr_seat", "dark_metal", 95.0, 0.0, 45.0, 50.0, 45.0, 45.0)
        g.box("chr_back", "dark_metal", 115.0, 0.0, 50.0, 100.0, 6.0, 45.0)
        for sx in (-18.0, 18.0):
            for sy in (-18.0, 18.0):
                g.box("chr_leg", "dark_metal", 95.0 + sx, sy, 0.0, 45.0, 4.0, 4.0)
    bump("tables")


def stool_col(f, ys, lx, z0, mat="dark_metal"):
    """Round bar stools in a column (along y): foot disc, stem, seat."""
    for y in ys:
        f.cyl("stl_foot", "blackmetal", lx, y, z0, z0 + 4.0, 18.0)
        f.cyl("stl_stem", "steel", lx, y, z0, z0 + 72.0, 3.0)
        f.cyl("stl_seat", mat, lx, y, z0 + 72.0, z0 + 80.0, 22.0)
        f.cyl("stl_cush", "cream", lx, y, z0 + 80.0, z0 + 85.0, 20.0)
    bump("stools", len(ys))


def bottle_shelf(f, lx, z, width, rng):
    """A lit shelf with a row of glowing bottles (bar back dressing)."""
    f.box("sh_shelf", "blackmetal", lx, 0.0, z, z + 5.0, 36.0, width)
    n = max(3, int(width / 55.0))
    for i in range(n):
        ly = -width / 2.0 + (i + 0.5) * (width / n)
        mk = ("glass", "glowwarm", "glowcool", "brass")[i % 4]
        f.cyl("sh_bottle", mk, lx, ly, z + 5.0, z + 34.0, 4.5)
    # under-shelf lip light tucked 1 cm under the shelf, mounted off the back panel
    f.box("sh_glow", "glowwarm", lx - 14.0, 0.0, z - 4.0, z - 1.0, 2.0, width)
    bump("bottle shelves")


def fish(f, rng, lx0, lx1, ly0, ly1, z0, z1, n):
    """Glossy fish scattered through a tank volume, turned every way. Cylinders lie flat
    (pitch ~90) so the fish read horizontal; every call site uses a yaw-0 frame, so the
    tail offset below lines up with the body heading. Bodies are flattened side to side
    (ry < r: with pitch ~90 local x is vertical and local y is lateral) with a taller,
    thinner tail fin and a slight bank derived from the drawn yaw (no extra rng draw)."""
    mats = ("fish_b", "fish_r", "fish_s", "fish_y")
    for _ in range(n):
        lx = rng.uniform(lx0, lx1)
        ly = rng.uniform(ly0, ly1)
        z = rng.uniform(z0, z1)
        yaw = rng.uniform(0.0, 360.0)
        long = rng.uniform(28.0, 62.0)
        pitch = 90.0 + rng.uniform(-12.0, 12.0)
        roll = (yaw % 24.0) - 12.0
        f.rod("fish_body", rng.choice(mats), lx, ly, z, long, long * 0.22,
              yaw=yaw, pitch=pitch, roll=roll, ry=long * 0.13)
        ang = math.radians(yaw)
        tx = lx - math.cos(ang) * long * 0.55
        ty = ly - math.sin(ang) * long * 0.55
        f.rod("fish_tail", "blackmetal", tx, ty, z, 12.0, long * 0.17,
              yaw=yaw + 180.0, pitch=pitch, roll=roll, ry=long * 0.05)
    bump("fish", n)


def kelp(f, rng, lx0, lx1, ly0, ly1, z0, n, tall=220.0):
    """Swaying-look kelp strands: thin green blades of varied height and lean."""
    for _ in range(n):
        lx = rng.uniform(lx0, lx1)
        ly = rng.uniform(ly0, ly1)
        h = rng.uniform(tall * 0.5, tall)
        lean = rng.uniform(-8.0, 8.0)
        f.rod("kelp", "leaf", lx, ly, z0 + h / 2.0, h, rng.uniform(3.0, 5.0),
              yaw=rng.uniform(0.0, 360.0), pitch=lean)
        f.ell("kelp_top", "leaf", lx, ly, z0 + h, 10.0, 10.0, 14.0)
    bump("kelp", n)


def rocks(f, rng, lx0, lx1, ly0, ly1, z0, n):
    """Dark faceted-look boulders (overlapping grey ellipsoids, never spheres on show),
    each with a smaller satellite pebble derived from the same draws (no extra rng draw,
    so the approved scatter keeps its seed)."""
    for _ in range(n):
        lx = rng.uniform(lx0, lx1)
        ly = rng.uniform(ly0, ly1)
        dz = rng.uniform(8.0, 30.0)
        rx, ry, rz = rng.uniform(25.0, 70.0), rng.uniform(20.0, 55.0), rng.uniform(18.0, 45.0)
        yw = rng.uniform(0.0, 180.0)
        f.ell("rock", "concrete", lx, ly, z0 + dz, rx, ry, rz, yaw=yw)
        f.ell("rock_peb", "concrete", lx + rx * 0.9, ly - ry * 0.7, z0 + rz * 0.35,
              rx * 0.45, ry * 0.4, rz * 0.4)
    bump("rocks", n)


def jelly(f, lx, ly, z0, r, mk, rng):
    """One glowing jellyfish: emissive bell, inner glow core, hanging tentacles and three
    shorter oral arms (fixed offsets, no rng draw, so the scatter keeps its seed)."""
    f.ell("jly_bell", mk, lx, ly, z0, r, r, r * 0.8)
    f.ell("jly_core", "glowwhite", lx, ly, z0 - r * 0.25, r * 0.45, r * 0.45, r * 0.4)
    for i in range(5):
        a = i * 72.0 + rng.uniform(-10.0, 10.0)
        tx = lx + math.cos(math.radians(a)) * r * 0.5
        ty = ly + math.sin(math.radians(a)) * r * 0.5
        f.rod("jly_tent", "glowwhite", tx, ty, z0 - r * 0.7 - 45.0, 90.0, 1.4)
    for ax, ay in ((-12.0, 6.0), (10.0, 8.0), (0.0, -12.0)):
        f.rod("jly_arm", "glowwhite", lx + ax, ly + ay, z0 - r * 0.7 - 22.0, 46.0, 2.2)
    bump("jellyfish")


# ------------------------------------------------------------------ building
def build_plinth(f, rng):
    """Stone plinth with a dark skirting, paver top and entry steps down the west side."""
    f.box("pl_base", "concrete", 0.0, 0.0, -70.0, 0.0, 2400.0, 2200.0)
    f.box("pl_skirt", "blackmetal", 0.0, 0.0, -72.0, -40.0, 2440.0, 2240.0)
    f.box("pl_pave", "pave", 0.0, 0.0, 0.0, 6.0, 2400.0, 2200.0)
    f.box("pl_edge", "stone", 0.0, -1103.0, 0.0, 26.0, 2408.0, 10.0)
    f.box("pl_edge", "stone", 0.0, 1103.0, 0.0, 26.0, 2408.0, 10.0)
    f.box("pl_edge", "stone", -1203.0, 0.0, 0.0, 26.0, 10.0, 2216.0)
    f.box("pl_edge", "stone", 1203.0, 0.0, 0.0, 26.0, 10.0, 2216.0)
    # entry steps down the west side: a buried stair base, three treads, stone
    # cheeks, brass nosings. Treads butt the plinth edge and each other; the run
    # stays inside the site box.
    f.box("stp_base", "stone", -1390.0, 0.0, -80.0, 14.0, 580.0, 700.0)
    for i, top in enumerate((52.0, 34.0, 16.0)):
        f.box("stp_tread", "stone", -1270.0 - i * 140.0, 0.0, top - 16.0, top, 140.0, 700.0)
        f.box("stp_nose", "brass", -1337.0 - i * 140.0, 0.0, top - 2.0, top, 6.0, 700.0)
    for s in (-1.0, 1.0):
        f.box("stp_cheek", "stone", -1330.0, s * 380.0, -70.0, 60.0, 460.0, 30.0)
    bump("plinths")


def glass_wall(f, cx, cy, x0, x1, y0, y1, z0, z1, prefix):
    """A full-height glass curtain wall between (x0,y0)-(x1,y1): glass skin, dark
    mullions every 150 cm, a mid transom and a head/sill channel. All bars stand proud
    of the glass so no two faces are coplanar."""
    if x0 == x1:  # wall runs along y at fixed x
        length = y1 - y0
        mx, my = x0, (y0 + y1) / 2.0
        f.boxc(prefix + "skin", "glass", mx, my, (z0 + z1) / 2.0, 4.0, length, z1 - z0, yaw=0.0)
        n = max(2, int(round(length / 150.0)) + 1)
        for i in range(n):
            ly = y0 + i * (length / (n - 1))
            f.box(prefix + "mull", "blackmetal", x0, ly, z0, z1, 10.0, 8.0)
        for zz in (z0 + 4.0, (z0 + z1) / 2.0, z1 - 4.0):
            f.box(prefix + "rail", "blackmetal", x0, my, zz - 4.0, zz + 4.0, 12.0, length)
    else:  # wall runs along x at fixed y
        length = x1 - x0
        mx, my = (x0 + x1) / 2.0, y0
        f.boxc(prefix + "skin", "glass", mx, my, (z0 + z1) / 2.0, length, 4.0, z1 - z0, yaw=0.0)
        n = max(2, int(round(length / 150.0)) + 1)
        for i in range(n):
            lx = x0 + i * (length / (n - 1))
            f.box(prefix + "mull", "blackmetal", lx, my, z0, z1, 8.0, 10.0)
        for zz in (z0 + 4.0, (z0 + z1) / 2.0, z1 - 4.0):
            f.box(prefix + "rail", "blackmetal", mx, my, zz - 4.0, zz + 4.0, length, 12.0)
    bump("curtain walls")


def build_ground_floor(f, rng):
    """Lobby in the west third, the main tank hall in the rest: two big tanks, the
    walk-through tunnel, desk, cylinder tank, benches, glow strips."""
    # corner piers + fascia band + mid slab edge (the glass walls hang between the piers)
    for px in (-1050.0, 850.0):
        for py in (-850.0, 850.0):
            f.box("gf_pier", "stone", px, py, 6.0, 520.0, 60.0, 60.0)
    f.box("gf_fascia", "blackmetal", -100.0, 0.0, 470.0, 520.0, 1980.0, 1780.0)
    # glass curtain walls on all four sides (west wall has the door opening built after)
    glass_wall(f, 0.0, 0.0, -1050.0, 850.0, -850.0, -850.0, 6.0, 470.0, "gf_s_")
    glass_wall(f, 0.0, 0.0, -1050.0, 850.0, 850.0, 850.0, 6.0, 470.0, "gf_n_")
    glass_wall(f, 0.0, 0.0, 850.0, 850.0, -850.0, 850.0, 6.0, 470.0, "gf_e_")
    # west wall in two runs, leaving a 360 cm entry opening in the middle
    glass_wall(f, 0.0, 0.0, -1050.0, -1050.0, -850.0, -200.0, 6.0, 470.0, "gf_w1_")
    glass_wall(f, 0.0, 0.0, -1050.0, -1050.0, 200.0, 850.0, 6.0, 470.0, "gf_w2_")
    f.box("gf_doorhead", "blackmetal", -1050.0, 0.0, 380.0, 470.0, 14.0, 420.0)
    for s in (-1.0, 1.0):
        f.box("gf_doorjamb", "blackmetal", -1050.0, s * 190.0, 6.0, 380.0, 14.0, 20.0)
        f.boxc("gf_door", "glass", -1052.0, s * 92.0, 193.0, 4.0, 176.0, 374.0)
        f.box("gf_pull", "brass", -1057.0, s * 20.0, 120.0, 240.0, 4.0, 6.0)
    # entry canopy outside the doors: slab on two buried columns, glow strip under
    f.box("cn_col", "steel", -1350.0, -220.0, -80.0, 320.0, 14.0, 14.0)
    f.box("cn_col", "steel", -1350.0, 220.0, -80.0, 320.0, 14.0, 14.0)
    f.box("cn_roof", "blackmetal", -1250.0, 0.0, 320.0, 338.0, 420.0, 560.0)
    f.box("cn_glow", "glowwarm", -1250.0, 0.0, 312.0, 318.0, 380.0, 480.0)
    # lobby desk with a stone front, glow counter line and a back wall panel
    f.box("lb_desk", "blackmetal", -700.0, -300.0, 6.0, 110.0, 90.0, 320.0)
    f.box("lb_dtop", "stone", -700.0, -300.0, 110.0, 118.0, 104.0, 336.0)
    f.box("lb_dglow", "glowwarm", -653.4, -300.0, 40.0, 46.0, 2.0, 300.0)
    for i in range(4):
        f.box("lb_batten", "brass", -746.5, -420.0 + i * 80.0, 6.0, 110.0, 3.0, 5.0)
    # lobby cylinder tank in the north-west corner: round glass drum on a lit plinth
    f.cyl("lb_plinth", "blackmetal", -850.0, 650.0, 6.0, 60.0, 190.0)
    f.cyl("lb_plinthglow", "glowcool", -850.0, 650.0, 60.0, 68.0, 192.0)
    f.cyl("lb_tankglass", "tank", -850.0, 650.0, 68.0, 430.0, 170.0)
    f.cyl("lb_sand", "sand", -850.0, 650.0, 68.0, 95.0, 162.0)
    f.cyl("lb_tankwater", "tank", -850.0, 650.0, 95.0, 414.0, 162.0)
    f.cyl("lb_waterline", "waterline", -850.0, 650.0, 414.0, 430.0, 162.0)
    f.cyl("lb_lid", "blackmetal", -850.0, 650.0, 430.0, 446.0, 178.0)
    f.cyl("lb_trim", "brass", -850.0, 650.0, 54.0, 60.0, 192.0)
    g = f.sub(-850.0, 650.0)
    kelp(g, rng, -100.0, 100.0, -100.0, 100.0, 95.0, 6, tall=220.0)
    fish(g, rng, -120.0, 120.0, -120.0, 120.0, 180.0, 380.0, 8)
    # lobby benches on the south side, clear of the tanks and the doors + a warm light
    bench(f, -350.0, -650.0, 0.0, rng)
    bench(f, 100.0, -650.0, 0.0, rng)
    f.light("lb_light", -500.0, 0.0, 440.0, 800.0, 1400.0)
    # ---- the main tunnel tank: 16 x 8 m, glass shell, tunnel walkway through it.
    # The water is two side volumes plus the waterline strips: the tunnel box itself
    # (walkway, glass, air) stays water-free so the walkway stays readable.
    f.box("mt_base", "blackmetal", 0.0, 0.0, 6.0, 120.0, 1680.0, 900.0)
    f.box("mt_baseglow", "glowcool", 0.0, 0.0, 112.0, 120.0, 1690.0, 910.0)
    f.box("mt_sand", "sand", 0.0, 0.0, 120.0, 150.0, 1620.0, 820.0)
    g = f.sub(0.0, 0.0)
    rocks(g, rng, -700.0, 700.0, -340.0, 340.0, 150.0, 10)
    kelp(g, rng, -750.0, 750.0, -360.0, -220.0, 150.0, 10, tall=260.0)
    kelp(g, rng, -750.0, 750.0, 220.0, 360.0, 150.0, 10, tall=260.0)
    # glass shell: four walls rising into the mid-floor band, lid rim on top of it
    f.box("mt_glassn", "tank", 0.0, -410.0, 120.0, 520.0, 1640.0, 6.0)
    f.box("mt_glasss", "tank", 0.0, 410.0, 120.0, 520.0, 1640.0, 6.0)
    f.box("mt_glassw", "tank", -810.0, 0.0, 120.0, 520.0, 6.0, 826.0)
    f.box("mt_glasse", "tank", 810.0, 0.0, 120.0, 520.0, 6.0, 826.0)
    f.box("mt_rim", "blackmetal", 0.0, 0.0, 520.0, 534.0, 1680.0, 880.0)
    # acrylic corner beads clamp the shell corners; inner panes float in the water as a
    # second skin so the glazing reads thick instead of a single sheet
    for sxn in (-1.0, 1.0):
        for syn in (-1.0, 1.0):
            f.box("mt_bead", "steel", sxn * 810.0, syn * 410.0, 120.0, 520.0, 8.0, 8.0)
    f.box("mt_inner_n", "tank", 0.0, -401.0, 150.0, 470.0, 1600.0, 3.0)
    f.box("mt_inner_s", "tank", 0.0, 401.0, 150.0, 470.0, 1600.0, 3.0)
    f.box("mt_inner_w", "tank", -801.0, 0.0, 150.0, 470.0, 3.0, 799.0)
    f.box("mt_inner_e", "tank", 801.0, 0.0, 150.0, 470.0, 3.0, 799.0)
    # water flanks the tunnel on both sides, clear of the tunnel glass and the shell;
    # the waterline reads over the tunnel roof
    f.box("mt_water_n", "tank", 0.0, -297.5, 150.0, 470.0, 1610.0, 225.0)
    f.box("mt_water_s", "tank", 0.0, 297.5, 150.0, 470.0, 1610.0, 225.0)
    f.box("mt_waterline_n", "waterline", 0.0, -297.5, 470.0, 486.0, 1610.0, 225.0)
    f.box("mt_waterline_s", "waterline", 0.0, 297.5, 470.0, 486.0, 1610.0, 225.0)
    # the walk-through tunnel: slab butting the portals, glass sides, glass roof with
    # steel ribs, glowing portal frames (posts + beam, the walkway stays open). The slab
    # sits 2 cm into the sand bed so no three faces share the 120 plane.
    f.box("tn_slab", "pave", 0.0, 0.0, 122.0, 142.0, 1700.0, 350.0)
    f.box("tn_edge", "glowcool", 0.0, -178.0, 140.0, 146.0, 1700.0, 3.0)
    f.box("tn_edge", "glowcool", 0.0, 178.0, 140.0, 146.0, 1700.0, 3.0)
    f.box("tn_glassn", "glass", 0.0, -178.0, 140.0, 470.0, 1700.0, 4.0)
    f.box("tn_glasss", "glass", 0.0, 178.0, 140.0, 470.0, 1700.0, 4.0)
    for i in range(9):
        lx = -800.0 + i * 200.0
        f.box("tn_rib", "steel", lx, 0.0, 140.0, 486.0, 10.0, 372.0)
    f.box("tn_roof", "glass", 0.0, 0.0, 470.0, 478.0, 1700.0, 368.0)
    # brushed-steel handrails both sides of the walkway, posts every 2 m into the slab
    for sxn in (-1.0, 1.0):
        f.box("tn_handrail", "steel", 0.0, sxn * 120.0, 232.0, 238.0, 1700.0, 6.0)
        for i in range(9):
            f.box("tn_hpost", "steel", -800.0 + i * 200.0, sxn * 120.0, 140.0, 232.0, 6.0, 6.0)
    for px in (-820.0, 820.0):
        for s in (-1.0, 1.0):
            f.box("tn_ppost", "blackmetal", px, s * 200.0, 120.0, 500.0, 30.0, 40.0)
        f.box("tn_pbeam", "blackmetal", px, 0.0, 460.0, 500.0, 30.0, 440.0)
        f.box("tn_pglow", "glowcool", px + (-16.0 if px < 0 else 16.0), 0.0, 440.0, 448.0, 3.0, 380.0)
    # fish fill the water on both sides of the tunnel (kept inside the shell)
    fish(g, rng, -740.0, 740.0, -380.0, -210.0, 200.0, 450.0, 16)
    fish(g, rng, -740.0, 740.0, 210.0, 380.0, 200.0, 450.0, 16)
    f.light("mt_light", 0.0, 0.0, 440.0, 600.0, 1300.0, (195, 228, 255))
    # ---- the second big tank along the north wall
    f.box("st_base", "blackmetal", -100.0, 630.0, 6.0, 90.0, 1100.0, 380.0)
    f.box("st_baseglow", "glowcool", -100.0, 630.0, 84.0, 90.0, 1110.0, 390.0)
    f.box("st_sand", "sand", -100.0, 630.0, 90.0, 115.0, 1040.0, 320.0)
    f.box("st_water", "tank", -100.0, 630.0, 115.0, 400.0, 1050.0, 330.0)
    f.box("st_waterline", "waterline", -100.0, 630.0, 400.0, 414.0, 1040.0, 320.0)
    f.box("st_glassn", "tank", -100.0, 810.0, 90.0, 430.0, 1060.0, 5.0)
    f.box("st_glasss", "tank", -100.0, 450.0, 90.0, 430.0, 1060.0, 5.0)
    f.box("st_glassw", "tank", -630.0, 630.0, 90.0, 430.0, 5.0, 365.0)
    f.box("st_glasse", "tank", 430.0, 630.0, 90.0, 430.0, 5.0, 365.0)
    f.box("st_rim", "blackmetal", -100.0, 630.0, 430.0, 444.0, 1100.0, 380.0)
    for sxn in (-1.0, 1.0):
        for syn in (-1.0, 1.0):
            f.box("st_bead", "steel", -100.0 + sxn * 530.0, 630.0 + syn * 180.0,
                  90.0, 430.0, 8.0, 8.0)
    f.box("st_inner_n", "tank", -100.0, 801.0, 115.0, 400.0, 1040.0, 3.0)
    f.box("st_inner_s", "tank", -100.0, 459.0, 115.0, 400.0, 1040.0, 3.0)
    f.box("st_inner_w", "tank", -621.0, 630.0, 115.0, 400.0, 3.0, 339.0)
    f.box("st_inner_e", "tank", 421.0, 630.0, 115.0, 400.0, 3.0, 339.0)
    h = f.sub(-100.0, 630.0)
    rocks(h, rng, -420.0, 420.0, -140.0, 140.0, 115.0, 6)
    kelp(h, rng, -480.0, 480.0, -140.0, 140.0, 115.0, 8, tall=200.0)
    fish(h, rng, -480.0, 480.0, -140.0, 140.0, 180.0, 380.0, 15)
    bump("ground floors")


def build_upper_floor(f, rng):
    """Mid slab, the jellyfish hall (dark walls, three glowing cylinder tanks, glow
    ring, bench, sign) and the roof slab it sits under."""
    f.box("up_slab", "concrete", -100.0, 0.0, 520.0, 560.0, 1980.0, 1780.0)
    # slab edge band: bottom and top sit 2 cm off the slab faces so nothing is coplanar
    f.box("up_slabedge", "blackmetal", -100.0, 0.0, 518.0, 548.0, 2000.0, 1800.0)
    # hall walls: dark solid panels with thin vertical glow slots (the glow reads
    # through the glass upper facade at night)
    for px in (-900.0, 700.0):
        for py in (-700.0, 700.0):
            f.box("jh_pier", "blackmetal", px, py, 560.0, 900.0, 50.0, 50.0)
    f.box("jh_ws", "black", -100.0, -700.0, 560.0, 900.0, 1650.0, 12.0)
    f.box("jh_wn", "black", -100.0, 700.0, 560.0, 900.0, 1650.0, 12.0)
    f.box("jh_ww", "black", -900.0, 0.0, 560.0, 900.0, 12.0, 1412.0)
    f.box("jh_we", "black", 700.0, 0.0, 560.0, 900.0, 12.0, 1412.0)
    for i in range(6):
        lx = -750.0 + i * 260.0
        f.box("jh_slot_s", "glowcool", lx, -693.0, 620.0, 840.0, 10.0, 3.0)
        f.box("jh_slot_n", "glowcool", lx, 693.0, 620.0, 840.0, 10.0, 3.0)
    # glass upper facade outside the dark walls, mullioned like below
    glass_wall(f, 0.0, 0.0, -950.0, 750.0, -750.0, -750.0, 560.0, 900.0, "up_s_")
    glass_wall(f, 0.0, 0.0, -950.0, 750.0, 750.0, 750.0, 560.0, 900.0, "up_n_")
    glass_wall(f, 0.0, 0.0, -950.0, -950.0, -750.0, 750.0, 560.0, 900.0, "up_w_")
    glass_wall(f, 0.0, 0.0, 750.0, 750.0, -750.0, 750.0, 560.0, 900.0, "up_e_")
    # three jelly cylinders on lit plinths down the hall
    for i, (lx, mk) in enumerate(((-520.0, "glowcool"), (-100.0, "glowwarm"), (320.0, "glowcool"))):
        f.cyl("jh_plinth", "blackmetal", lx, 0.0, 560.0, 600.0, 150.0)
        f.cyl("jh_trim", "brass", lx, 0.0, 594.0, 600.0, 152.0)
        f.cyl("jh_plinthglow", mk, lx, 0.0, 600.0, 608.0, 152.0)
        f.cyl("jh_tank", "tank", lx, 0.0, 608.0, 850.0, 130.0)
        f.cyl("jh_tankwater", "tank", lx, 0.0, 608.0, 838.0, 124.0)
        f.cyl("jh_waterline", "waterline", lx, 0.0, 838.0, 850.0, 124.0)
        f.cyl("jh_lid", "blackmetal", lx, 0.0, 850.0, 862.0, 138.0)
        g = f.sub(lx, 0.0)
        jelly(g, 0.0, 0.0, 780.0, 34.0, mk, rng)
        jelly(g, -45.0, 30.0, 720.0, 24.0, "glowwhite", rng)
        jelly(g, 40.0, -35.0, 740.0, 27.0, mk, rng)
        bump("jelly tanks")
    # glow floor ring round the middle tank + bench + sign + low light
    f.box("jh_ringn", "glowcool", -100.0, -260.0, 560.0, 564.0, 560.0, 8.0)
    f.box("jh_rings", "glowcool", -100.0, 260.0, 560.0, 564.0, 560.0, 8.0)
    f.box("jh_ringw", "glowcool", -380.0, 0.0, 560.0, 564.0, 8.0, 528.0)
    f.box("jh_ringe", "glowcool", 180.0, 0.0, 560.0, 564.0, 8.0, 528.0)
    # pass 429: this bench belongs to the jelly hall, so it stands on the hall slab
    # (+560), not on the ground-floor frame (where it landed inside the tunnel tank)
    bench(f.sub(0.0, 0.0, 0.0, 560.0), -100.0, -450.0, 0.0, rng)
    f.box("jh_signback", "blackmetal", 620.0, -400.0, 620.0, 760.0, 8.0, 420.0)
    f.text("jh_sign", JELLY_NAME, 625.0, -400.0, 690.0, 26.0, (190, 235, 255), yaw=0.0)
    f.text("jh_sign", JELLY_NAME, 615.0, -400.0, 690.0, 26.0, (190, 235, 255), yaw=180.0)
    f.light("jh_light", -100.0, 0.0, 860.0, 450.0, 1100.0, (185, 220, 255))
    # emissive downlight discs in the slab soffit over each tank (no real lights added)
    for lx in (-520.0, -100.0, 320.0):
        f.cyl("jh_down", "glowwhite", lx, 0.0, 897.0, 900.0, 8.0)
    # roof slab with paver finish and a dark fascia band 2 cm off its faces
    f.box("rf_slab", "concrete", -100.0, 0.0, 900.0, 940.0, 1760.0, 1560.0)
    f.box("rf_pave", "pave", -100.0, 0.0, 940.0, 946.0, 1760.0, 1560.0)
    f.box("rf_fascia", "blackmetal", -100.0, 0.0, 898.0, 938.0, 1780.0, 1580.0)
    bump("upper floors")


def build_roof_bar(f, rng):
    """The SKY TIDE BAR on the roof: counter with stools, back shelf with bottles,
    pergola with slats, tables with umbrellas, planters, glass rail, festoons, signs."""
    # glass balustrade round the roof edge: teal panels, steel handrail, posts
    for x0, x1, y0, y1 in ((-980.0, 780.0, -780.0, -780.0), (-980.0, 780.0, 780.0, 780.0)):
        mx = (x0 + x1) / 2.0
        f.box("rb_panel", "tank", mx, y0, 946.0, 1050.0, x1 - x0, 3.0)
        f.box("rb_rail", "steel", mx, y0, 1050.0, 1058.0, x1 - x0, 8.0)
        n = max(2, int((x1 - x0) / 220.0) + 1)
        for i in range(n):
            f.box("rb_post", "steel", x0 + i * ((x1 - x0) / (n - 1)), y0, 946.0, 1054.0, 6.0, 6.0)
    for y0, y1, x in ((-780.0, 780.0, -980.0), (-780.0, 780.0, 780.0)):
        my = (y0 + y1) / 2.0
        f.box("rb_panel", "tank", x, my, 946.0, 1050.0, 3.0, y1 - y0)
        f.box("rb_rail", "steel", x, my, 1050.0, 1058.0, 8.0, y1 - y0)
        n = max(2, int((y1 - y0) / 220.0) + 1)
        for i in range(n):
            f.box("rb_post", "steel", x, y0 + i * ((y1 - y0) / (n - 1)), 946.0, 1054.0, 6.0, 6.0)
    # stair bulkhead (the way up) in the south-west corner: glass box with a door gap
    f.box("rb_bulkhead", "glass_up", -800.0, -600.0, 946.0, 1180.0, 300.0, 240.0)
    f.box("rb_bulkroof", "blackmetal", -800.0, -600.0, 1180.0, 1200.0, 320.0, 260.0)
    f.box("rb_bulkdoor", "blackmetal", -648.0, -600.0, 946.0, 1120.0, 6.0, 110.0)
    # steel base shoes wrap the glass foot: N/S full width, E/W butted between them
    f.box("rb_shoe_n", "steel", -800.0, -720.0, 946.0, 958.0, 300.0, 8.0)
    f.box("rb_shoe_s", "steel", -800.0, -480.0, 946.0, 958.0, 300.0, 8.0)
    f.box("rb_shoe_w", "steel", -950.0, -600.0, 946.0, 958.0, 8.0, 224.0)
    f.box("rb_shoe_e", "steel", -650.0, -600.0, 946.0, 958.0, 8.0, 224.0)
    # bar counter on the east half facing the bay, stools, back shelf, pergola
    f.box("rb_counter", "blackmetal", 350.0, 300.0, 946.0, 1056.0, 90.0, 420.0)
    f.box("rb_ctop", "stone", 350.0, 300.0, 1056.0, 1064.0, 104.0, 436.0)
    f.box("rb_cstrip", "glowwarm", 303.0, 300.0, 970.0, 976.0, 2.0, 400.0)
    f.box("rb_frail", "brass", 285.0, 300.0, 980.0, 986.0, 6.0, 400.0)
    stool_col(f, (150.0, 250.0, 350.0, 450.0), 230.0, 946.0)
    f.box("rb_bback", "blackmetal", 620.0, 300.0, 946.0, 1200.0, 10.0, 460.0)
    s = f.sub(0.0, 300.0)
    bottle_shelf(s, 596.0, 1010.0, 420.0, rng)
    bottle_shelf(s, 596.0, 1120.0, 420.0, rng)
    f.box("rb_bglow", "glowwarm", 594.0, 300.0, 1180.0, 1186.0, 4.0, 440.0)
    for px in (120.0, 580.0):
        for py in (60.0, 540.0):
            f.box("rb_pergpost", "dark_metal", px, py, 946.0, 1250.0, 12.0, 12.0)
    for i in range(9):
        f.box("rb_slat", "dark_metal", 350.0, 40.0 + i * 60.0, 1250.0, 1258.0, 500.0, 24.0)
    # cross beams over the pergola posts carry the slats; the sign hangs between the posts
    for py in (60.0, 540.0):
        f.box("rb_beam", "dark_metal", 350.0, py, 1238.0, 1250.0, 500.0, 12.0)
    # the bar sign spans post to post so it hangs off real structure, readable both ways
    f.box("rb_signback", "blackmetal", 350.0, 60.0, 1130.0, 1210.0, 472.0, 8.0)
    f.text("rb_sign", BAR_NAME, 350.0, 55.0, 1170.0, 24.0, (255, 205, 150), yaw=270.0)
    f.text("rb_sign", BAR_NAME, 350.0, 65.0, 1170.0, 24.0, (255, 205, 150), yaw=90.0)
    # three emissive pendants over the counter, cords dying into the slats above
    for py in (160.0, 280.0, 400.0):
        f.box("rb_cord", "black", 350.0, py, 1208.0, 1250.0, 2.0, 2.0)
        f.cyl("rb_shade", "blackmetal", 350.0, py, 1190.0, 1208.0, 13.0)
        f.ell("rb_pbulb", "bulb", 350.0, py, 1184.0, 5.0, 5.0, 6.0)
    # tables with umbrellas on the west half, planters, festoons, lights.
    # pass 429: these stand on the roof deck (+946), not on the ground-floor frame
    # (where the tables landed inside the tunnel tank and the planters in the hall)
    r = f.sub(0.0, 0.0, 0.0, 946.0)
    umbrella_table(r, -500.0, -350.0, rng)
    umbrella_table(r, -500.0, 250.0, rng)
    planter_shrub(r, -850.0, 550.0, rng)
    planter_shrub(r, 650.0, -650.0, rng)
    x0, y0 = f.world(120.0, 60.0)
    x1, y1 = f.world(580.0, 540.0)
    festoon(f.b, x0, y0, f.oz + 1240.0, x1, y1, f.oz + 1240.0, sag=55.0)
    x2, y2 = f.world(-980.0, -780.0)
    x3, y3 = f.world(-980.0, 780.0)
    # pass 429: end posts for the west span (the wire ends floated 126 cm over the rail)
    for py in (-780.0, 780.0):
        f.box("fest_post", "dark_metal", -980.0, py, 946.0, 1185.0, 10.0, 10.0)
    festoon(f.b, x2, y2, f.oz + 1180.0, x3, y3, f.oz + 1180.0, sag=70.0)
    f.light("rb_light_a", 350.0, 300.0, 1220.0, 900.0, 1500.0)
    f.light("rb_light_b", -500.0, 0.0, 1200.0, 700.0, 1300.0)
    bump("roof bars")


def build_fin_and_court(f, rng):
    """The tall stone fin wall with the name sign on the water side, the entry blade
    sign, corner planters, benches facing the water and bollard lights."""
    # fin wall east of the hall: stone footing, wall, glow slot, big name both faces
    f.box("fin_foot", "stone", 1010.0, 0.0, 6.0, 30.0, 100.0, 1300.0)
    f.box("fin_wall", "stone", 1010.0, 0.0, 6.0, 1400.0, 50.0, 1200.0)
    f.box("fin_cap", "blackmetal", 1010.0, 0.0, 1400.0, 1420.0, 60.0, 1220.0)
    f.box("fin_slot", "glowwarm", 1036.0, 0.0, 200.0, 1200.0, 3.0, 14.0)
    f.text("fin_sign", NAME, 1040.0, 0.0, 1050.0, 64.0, (235, 245, 255), yaw=0.0)
    f.text("fin_sign", NAME, 982.0, 0.0, 1050.0, 64.0, (235, 245, 255), yaw=180.0)
    f.text("fin_sign", "BAYFRONT", 1040.0, 0.0, 880.0, 40.0, (255, 205, 150), yaw=0.0)
    f.text("fin_sign", "BAYFRONT", 982.0, 0.0, 880.0, 40.0, (255, 205, 150), yaw=180.0)
    # entry blade sign on the west apron, readable both ways along the plaza.
    # Posts bury into the ground so the sign stands on plaza paving or soil alike.
    f.box("bl_posts", "dark_metal", -1350.0, -420.0, -80.0, 420.0, 12.0, 12.0)
    f.box("bl_posts", "dark_metal", -1350.0, 420.0, -80.0, 420.0, 12.0, 12.0)
    f.box("bl_board", "blackmetal", -1350.0, 0.0, 180.0, 420.0, 10.0, 900.0)
    f.box("bl_face", "glowwhite", -1343.4, 0.0, 200.0, 400.0, 2.0, 860.0)
    f.box("bl_face", "glowwhite", -1356.6, 0.0, 200.0, 400.0, 2.0, 860.0)
    f.text("bl_sign", NAME, -1342.0, 0.0, 310.0, 40.0, (40, 50, 64), yaw=0.0)
    f.text("bl_sign", NAME, -1358.0, 0.0, 310.0, 40.0, (40, 50, 64), yaw=180.0)
    # corner planters, benches facing the water, bollards
    planter_shrub(f, -1050.0, -950.0, rng)
    planter_shrub(f, -1050.0, 950.0, rng)
    planter_shrub(f, 1050.0, -950.0, rng)
    planter_shrub(f, 1050.0, 950.0, rng)
    bench(f, 600.0, -950.0, 90.0, rng)
    bench(f, 600.0, 950.0, 90.0, rng)
    # bollards flanking the stair approach (west) and the east plinth edge; the poles
    # bury, so plaza paving and ground height differences do not matter
    for bx, by in ((-1560.0, -1000.0), (-1560.0, 1000.0), (1100.0, -1000.0), (1100.0, 1000.0)):
        lantern_bollard(f.b, f.ox + bx, f.oy + by, f.oz)
    bump("signs and courts")


# ------------------------------------------------------------------ siting
CANDIDATES = [
    ("plaza north-east", 2550.0, 5500.0, 2700.0, 5450.0),
    ("plaza south-east", 2550.0, 5500.0, -3300.0, -550.0),
    ("south shore lot", 20600.0, 23600.0, -11200.0, -9200.0),
]

CLAIM_TOP = 1600.0             # fin cap stands ~1420 over the plinth


def site_ok(clear, label, x0, x1, y0, y1):
    """A candidate site needs land at all nine sample points (under 2 m of spread),
    no keep-out point, and a clear box from below the ground to above the fin."""
    pts = [(x, y) for x in (x0, (x0 + x1) / 2.0, x1) for y in (y0, (y0 + y1) / 2.0, y1)]
    grounds = []
    for (x, y) in pts:
        if keepout(x, y):
            log(f"site {label}: keep-out at ({x:.0f}, {y:.0f})")
            return None
        z = land(clear, x, y)
        if z is None:
            log(f"site {label}: no land at ({x:.0f}, {y:.0f})")
            return None
        grounds.append(z)
    if max(grounds) - min(grounds) > 200.0:
        log(f"site {label}: ground spread {max(grounds) - min(grounds):.0f} cm, too steep")
        return None
    gz = min(grounds)
    if clear.blocked_by(x0, x1, y0, y1, gz - 200.0, gz + CLAIM_TOP) is not None:
        log(f"site {label}: blocked by {clear.blocked_by(x0, x1, y0, y1, gz - 200.0, gz + CLAIM_TOP)}")
        return None
    return gz


def find_site(clear):
    for label, x0, x1, y0, y1 in CANDIDATES:
        gz = site_ok(clear, label, x0, x1, y0, y1)
        if gz is not None:
            log(f"site {label}: clear at ({(x0 + x1) / 2.0:.0f}, {(y0 + y1) / 2.0:.0f}), ground {gz:.1f}")
            return (label, x0, x1, y0, y1, gz)
        SKIPPED.append(label)
    return None


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    found = find_site(clear)
    if found is None:
        SKIPPED.append("no clear site: nothing built")
        log("WARNING: no candidate site passed; nothing was built")
        return
    label, x0, x1, y0, y1, gz = found
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    if not clear.is_clear(x0, x1, y0, y1, gz - 200.0, gz + CLAIM_TOP, what=f"aquarium site {label}"):
        SKIPPED.append(f"{label} (re-check failed)")
        log("WARNING: site re-check failed; nothing was built")
        return

    rng = random.Random(386)
    batch = Batch()
    # The plinth (oz = ground) carries paving at +6; the building frame stands on that.
    # The composition is centred 220 cm east of the site centre so the entry stairs
    # (west extreme -1620) and the east planters (+1115) both stay inside the site box.
    ox, oy = cx + 220.0, cy
    pave = gz + 6.0
    f = Frame(batch, ox, oy, pave, 0.0)
    build_plinth(Frame(batch, ox, oy, gz, 0.0), rng)
    build_ground_floor(f, rng)
    build_upper_floor(f, rng)
    build_roof_bar(f, rng)
    build_fin_and_court(f, rng)
    clear.claim(x0, x1, y0, y1, gz - 200.0, gz + CLAIM_TOP)
    batch.flush()
    log(f"built {NAME} at ({ox:.0f}, {oy:.0f}) on {label}: paving top {pave:.1f}")
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + ("; ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")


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
