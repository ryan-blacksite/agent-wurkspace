"""par_aquarium_bars: aquarium lounges on the waterfront (job 631 of the office swarm).

SWARM.md job table, row 631, word for word:
"| 631 | `par_aquarium_bars` | Aquarium lounges on the waterfront: a floor-to-ceiling "
"glass tank wall with fish and coral, blue-lit booths, a curved bar, a terrace on "
"the water | `paqbx_` | `City/Paradise/AquariumBars` |  | open |"

SWARM.md, "Passes on 550-592 and paradise layer 3 (593-649, Dec 13)", word for word:
"630-649 are new add-only hangouts for every family. Same rules as 550-569 and 573-592:
your own prefix and folder, `city_clear.Clearance` before every piece, stand on
`clear.ground(x, y)`, skip and log where that finds nothing usable, invented names,
no people, no real brands, no browns on furniture, never Ryan's tower, clear of every
earlier job's pieces."

SWARM.md, "Utopia nights out (550-569, Dec 13): add-only", word for word: 'Ryan
(Dec 13): "Tons of places to hang out like clubs, bars, pubs, lounges rooftop views
(like Athens!) ... just add that stuff in everywhere." Same rules as 418-423:
additions only, your own prefix and folder, `city_clear.Clearance` before every piece,
stand on `clear.ground(x, y)`, skip and log where that finds nothing usable. Invented
names, no people, no real brands, no browns on furniture, never Ryan's tower, never
inside another job's footprint, and keep clear of every earlier paradise and hangout
job's pieces (read their prefixes at run time).'

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia.
Tons of places to hang out like clubs, bars, pubs, lounges rooftop views (like
Athens!)."

What it builds (label prefix paqbx_, folder City/Paradise/AquariumBars; existing
materials and meshes only, no new assets, nothing hidden, nothing removed except its
own prefix):
- THE BLUE ABYSS, a single-storey glass aquarium lounge on shore paving with a view
  over the water (nothing extends over the water, the seawall or another job's deck):
  about 20 x 15 m of lounge plus an 8 m deep terrace toward the water.
- A floor-to-ceiling tank wall along the north side (glass shell, water, sand bed,
  rocks, kelp and coral fans, glossy fish, waterline strip, glow uplights).
- Two blue-lit booth rows facing the tank (horseshoe booth benches, tables, blue glow
  strips under the seats and over the backs).
- A curved bar in the middle (9 arc segments with closed joints, stone top, brass
  foot rail, stools, a back shelf with lit bottles, pendant glows).
- A terrace toward the water: paver deck, glass rail on three sides, tables with
  umbrellas, planters, festoon strings, a blade sign and bollard lights.
- Forecourt: entry canopy, blade sign, planters, benches, bollards.

Where (runtime-checked, nothing guessed in advance): the first fully clear site in
the preference list below (plaza east strips, then a south-shore lot), each needing
land (not water) at all nine sample points with under 2 m of spread, no River Walk
keep-out point, and a clear 3D box up to 10 m over the lowest ground. Another job's
pieces (including par_aquarium's paqx_ aquarium) block a candidate through Clearance,
so the lounges never land inside another footprint. The terrace's "on the water" is
an open view over the bay from a shore deck, never a structure over the water.

Run in the live editor (PC session only):
    py "Scripts/par_aquarium_bars.py"
Log: par_aquarium_bars.txt next to this script. Safe to re-run: it destroys every
paqbx_ actor first.
Model: Muse Spark 1.3 (Qwen-local builder).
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

P = "paqbx_"
FOLDER = "City/Paradise/AquariumBars"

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
    "coral": [LX + "M_Lifex_UmbCream", SG + "M_SGN_GlowWarm"],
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

NAME = "THE BLUE ABYSS"
BAR_NAME = "ABYSS BAR"
TERRACE_NAME = "TIDE TERRACE"

WATER_TOL = 5.0
MAX_LIGHTS = 6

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
    COUNT[key] = COUNT.get(key, n) + n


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
    root = so.k_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,
                                                            new_class=unreal.InstancedStaticMeshComponent,
                                                            blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", shadow)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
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

    def light(self, label, x, y, z, intensity, radius, rgb=(150, 200, 255)):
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
    """A small cool point light, no shadows (Map Check: no shadows a light doesn't need)."""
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

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(150, 200, 255)):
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
    """A slim black bollard with a cool glowing globe under a cap (emissive, never a
    real light). The pole buries 190 cm, so it stands on plaza paving or bare ground alike."""
    b.cyl("bol_pole", "black", x, y, z - 60.0, 260.0, 4.5)
    b.ell("bol_globe", "glowcool", x, y, z + 78.0, r, r, r + 2.0)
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
    """A low bench: two dark legs, pale slats, butted not coplanar."""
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
    f.cyl("umb_glow", "glowcool", lx, ly, 249.0, 252.0, 112.0)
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


def stool_row(f, xs, ly, z0, mat="dark_metal"):
    """Round bar stools in a row (along x): foot disc, stem, seat, cushion."""
    for x in xs:
        f.cyl("stl_foot", "blackmetal", x, ly, z0, z0 + 4.0, 18.0)
        f.cyl("stl_stem", "steel", x, ly, z0, z0 + 72.0, 3.0)
        f.cyl("stl_seat", mat, x, ly, z0 + 72.0, z0 + 80.0, 22.0)
        f.cyl("stl_cush", "cream", x, ly, z0 + 80.0, z0 + 85.0, 20.0)
    bump("stools", len(xs))


def bottle_shelf(f, lx, ly0, z, width, rng):
    """A lit shelf with a row of glowing bottles (bar back dressing), centred at
    (lx, ly0) and running along y so it sits against a back panel."""
    f.box("sh_shelf", "blackmetal", lx, ly0, z, z + 5.0, 36.0, width)
    n = max(3, int(width / 55.0))
    for i in range(n):
        ly = ly0 - width / 2.0 + (i + 0.5) * (width / n)
        mk = ("glass", "glowwarm", "glowcool", "brass")[i % 4]
        f.cyl("sh_bottle", mk, lx, ly, z + 5.0, z + 34.0, 4.5)
    f.box("sh_glow", "glowwarm", lx - 14.0, ly0, z - 4.0, z - 1.0, 2.0, width)
    bump("bottle shelves")


def fish(f, rng, lx0, lx1, ly0, ly1, z0, z1, n):
    """Glossy fish scattered through a tank volume, turned every way. Cylinders lie flat
    (pitch ~90) so the fish read horizontal. Bodies are flattened side to side with a
    taller, thinner tail fin and a slight bank derived from the drawn yaw."""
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


def kelp(f, rng, lx0, lx1, ly0, ly1, z0, n, tall=200.0):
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


def coral(f, rng, lx0, lx1, ly0, ly1, z0, n):
    """Branching-look coral fans: pale layered shells on short dark stems."""
    for _ in range(n):
        lx = rng.uniform(lx0, lx1)
        ly = rng.uniform(ly0, ly1)
        h = rng.uniform(40.0, 110.0)
        f.cyl("cor_stem", "blackmetal", lx, ly, z0, z0 + h * 0.4, 3.5)
        f.ell("cor_fan", "coral", lx, ly, z0 + h, rng.uniform(22.0, 45.0),
              rng.uniform(8.0, 14.0), rng.uniform(30.0, 55.0), yaw=rng.uniform(0.0, 180.0))
        f.ell("cor_knob", "glowwarm", lx, ly, z0 + h * 0.55, 9.0, 9.0, 12.0)
    bump("coral", n)


def rocks(f, rng, lx0, lx1, ly0, ly1, z0, n):
    """Dark boulders (overlapping ellipsoids, never spheres on show), each with a
    smaller satellite pebble from the same draws (no extra rng draw)."""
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


# ------------------------------------------------------------------ building
def build_plinth_and_terrace(f, rng):
    """Stone plinth under the lounge, paver top, and the terrace deck toward the water
    (east): a buried stair-safe slab, paver finish, stone edge band. The terrace stands
    on the same shore ground as the lounge, never over the water."""
    f.box("pl_base", "concrete", -150.0, 0.0, -70.0, 0.0, 2700.0, 2000.0)
    f.box("pl_skirt", "blackmetal", -150.0, 0.0, -72.0, -40.0, 2740.0, 2040.0)
    f.box("pl_pave", "pave", -150.0, 0.0, 0.0, 6.0, 2700.0, 2000.0)
    f.box("tr_base", "concrete", 1575.0, 0.0, -70.0, 0.0, 750.0, 1400.0)
    f.box("tr_pave", "pave", 1575.0, 0.0, 0.0, 6.0, 750.0, 1400.0)
    f.box("tr_edge", "stone", 1953.0, 0.0, 0.0, 26.0, 10.0, 1410.0)
    f.box("tr_edge", "stone", 1575.0, -703.0, 0.0, 26.0, 760.0, 10.0)
    f.box("tr_edge", "stone", 1575.0, 703.0, 0.0, 26.0, 760.0, 10.0)
    bump("plinths")


def glass_wall(f, x0, x1, y0, y1, z0, z1, prefix):
    """A full-height glass curtain wall between (x0,y0)-(x1,y1): glass skin, dark
    mullions every 150 cm, a mid transom and a head/sill channel. All bars stand proud
    of the glass so no two faces are coplanar."""
    if x0 == x1:  # wall runs along y at fixed x
        length = y1 - y0
        mx, my = x0, (y0 + y1) / 2.0
        f.boxc(prefix + "skin", "glass", mx, my, (z0 + z1) / 2.0, 4.0, length, z1 - z0)
        n = max(2, int(round(length / 150.0)) + 1)
        for i in range(n):
            ly = y0 + i * (length / (n - 1))
            f.box(prefix + "mull", "blackmetal", x0, ly, z0, z1, 10.0, 8.0)
        for zz in (z0 + 4.0, (z0 + z1) / 2.0, z1 - 4.0):
            f.box(prefix + "rail", "blackmetal", x0, my, zz - 4.0, zz + 4.0, 12.0, length)
    else:  # wall runs along x at fixed y
        length = x1 - x0
        mx, my = (x0 + x1) / 2.0, y0
        f.boxc(prefix + "skin", "glass", mx, my, (z0 + z1) / 2.0, length, 4.0, z1 - z0)
        n = max(2, int(round(length / 150.0)) + 1)
        for i in range(n):
            lx = x0 + i * (length / (n - 1))
            f.box(prefix + "mull", "blackmetal", lx, my, z0, z1, 8.0, 10.0)
        for zz in (z0 + 4.0, (z0 + z1) / 2.0, z1 - 4.0):
            f.box(prefix + "rail", "blackmetal", mx, my, zz - 4.0, zz + 4.0, length, 12.0)
    bump("curtain walls")


def build_tank_wall(f, rng):
    """The floor-to-ceiling tank wall along the north side: glass shell, water, sand,
    rocks, kelp and coral, fish, waterline strip, base glow and uplights."""
    # base cabinet and sand bed: glow sits 2 cm off the base faces, never coplanar
    f.box("tw_base", "blackmetal", -150.0, 620.0, 6.0, 100.0, 2100.0, 300.0)
    f.box("tw_baseglow", "glowcool", -150.0, 620.0, 96.0, 102.0, 2110.0, 310.0)
    f.box("tw_sand", "sand", -150.0, 620.0, 100.0, 125.0, 2040.0, 250.0)
    g = f.sub(-150.0, 620.0)
    rocks(g, rng, -950.0, 950.0, -120.0, 120.0, 125.0, 8)
    kelp(g, rng, -950.0, 950.0, -120.0, 120.0, 125.0, 10, tall=230.0)
    coral(g, rng, -950.0, 950.0, -120.0, 120.0, 125.0, 12)
    # glass shell: front/back panes into the room, end panes, rim on top.
    # The shell north pane (760) stands 40 cm inside the lounge glass (800).
    f.box("tw_glass_s", "tank", -150.0, 480.0, 100.0, 420.0, 2060.0, 5.0)
    f.box("tw_glass_n", "tank", -150.0, 760.0, 100.0, 420.0, 2060.0, 5.0)
    f.box("tw_glass_w", "tank", -1180.0, 620.0, 100.0, 420.0, 5.0, 285.0)
    f.box("tw_glass_e", "tank", 880.0, 620.0, 100.0, 420.0, 5.0, 285.0)
    f.box("tw_rim", "blackmetal", -150.0, 620.0, 420.0, 434.0, 2100.0, 310.0)
    for sxn in (-1.0, 1.0):
        for syn in (-1.0, 1.0):
            f.box("tw_bead", "steel", -150.0 + sxn * 1030.0, 620.0 + syn * 140.0,
                  100.0, 420.0, 8.0, 8.0)
    # water and waterline between the panes, clear of the glass by centimetres
    f.box("tw_water", "tank", -150.0, 620.0, 125.0, 404.0, 2050.0, 270.0)
    f.box("tw_waterline", "waterline", -150.0, 620.0, 404.0, 418.0, 2040.0, 260.0)
    fish(g, rng, -950.0, 950.0, -120.0, 120.0, 180.0, 380.0, 22)
    # uplight discs along the base front (emissive only) plus one cool room light
    for i in range(7):
        f.cyl("tw_up", "glowcool", -1050.0 + i * 300.0, 445.0, 102.0, 108.0, 8.0)
    f.light("tw_light", -150.0, 300.0, 400.0, 700.0, 1400.0, (150, 200, 255))
    bump("tank walls")


def build_booths(f, rng):
    """Two blue-lit booth rows facing the tank: horseshoe benches, tables, blue glow
    strips under the seats and over the backs, brass trims."""
    for row, lx in (("booth_a", -650.0), ("booth_b", 350.0)):
        for j in (-1.0, 0.0, 1.0):
            ly = j * 300.0
            g = f.sub(lx, ly)
            # horseshoe: back bench plus two side benches, table in the middle
            g.box("bt_back", "blackmetal", -110.0, 0.0, 6.0, 60.0, 40.0, 260.0)
            g.box("bt_backcush", "cream", -88.0, 0.0, 60.0, 110.0, 10.0, 240.0)
            g.box("bt_backglow", "glowcool", -86.0, 0.0, 112.0, 118.0, 4.0, 240.0)
            for s in (-1.0, 1.0):
                g.box("bt_side", "blackmetal", -20.0, s * 110.0, 6.0, 60.0, 140.0, 40.0)
                g.box("bt_sidecush", "cream", -20.0, s * 100.0, 60.0, 66.0, 130.0, 24.0)
                g.box("bt_sideglow", "glowcool", -20.0, s * 100.0, 2.0, 6.0, 130.0, 24.0)
            g.box("bt_table", "blackmetal", 10.0, 0.0, 66.0, 72.0, 90.0, 130.0)
            g.box("bt_ttop", "stone", 10.0, 0.0, 72.0, 78.0, 100.0, 140.0)
            g.box("bt_trim", "brass", -131.0, 0.0, 6.0, 60.0, 3.0, 260.0)
            g.box("bt_pendant", "glowcool", 10.0, 0.0, 300.0, 306.0, 60.0, 60.0)
            g.box("bt_cord", "black", 10.0, 0.0, 306.0, 470.0, 2.0, 2.0)
            bump("booths")
    # one low partition fin between the booth columns, ending 10 cm short of the
    # back-bar panel so the two never meet
    f.box("bt_fin", "blackmetal", -150.0, 75.0, 6.0, 260.0, 12.0, 550.0)
    f.box("bt_finglow", "glowcool", -142.0, 75.0, 100.0, 200.0, 2.0, 530.0)
    bump("booth rows")


def build_curved_bar(f, rng):
    """The ABYSS BAR: a curved counter of 9 arc segments with closed joints, stone
    top, brass foot rail, stools on the outer arc, a back shelf with lit bottles,
    pendant glows, and the bar sign."""
    cx, cy, rad = -150.0, -250.0, 420.0
    arc0, arc1, n = -60.0, 60.0, 9
    seg_ang = (arc1 - arc0) / n
    chord = 2.0 * rad * math.sin(math.radians(seg_ang / 2.0))
    # each segment overlaps its neighbours by 6 cm along the arc so joints stay closed.
    # The glow strip and foot rail ride 1-2 cm off the customer-side face, never
    # buried in the counter solid.
    for i in range(n):
        a = math.radians(arc0 + (i + 0.5) * seg_ang)
        lx = cx + math.cos(a) * rad
        ly = cy + math.sin(a) * rad
        yaw = math.degrees(a) + 90.0
        depth = 90.0
        f.box("bar_seg", "blackmetal", lx, ly, 6.0, 106.0, chord + 6.0, depth, yaw=yaw)
        f.box("bar_top", "stone", lx, ly, 106.0, 114.0, chord + 10.0, depth + 14.0, yaw=yaw)
    for i in range(n):
        a = math.radians(arc0 + (i + 0.5) * seg_ang)
        ca, sa = math.cos(a), math.sin(a)
        yaw = math.degrees(a) + 90.0
        f.box("bar_strip", "glowcool", cx + ca * 373.0, cy + sa * 373.0,
              40.0, 46.0, chord + 4.0, 2.0, yaw=yaw)
    # brass foot rail follows the same arc, mounted just off the counter face
    for i in range(n):
        a = math.radians(arc0 + (i + 0.5) * seg_ang)
        lx = cx + math.cos(a) * 370.0
        ly = cy + math.sin(a) * 370.0
        yaw = math.degrees(a) + 90.0
        f.box("bar_rail", "brass", lx, ly, 24.0, 30.0, chord + 6.0, 5.0, yaw=yaw)
    # stools on the outer arc, facing the counter
    for i in range(5):
        a = math.radians(arc0 + (i + 1.0) * (arc1 - arc0) / 6.0)
        lx = cx + math.cos(a) * (rad - 150.0)
        ly = cy + math.sin(a) * (rad - 150.0)
        stool_row(f.sub(lx, ly, math.degrees(a) + 90.0), (0.0,), 0.0, 6.0)
    # back bar: a dark panel inside the south wall, two lit bottle shelves on its
    # east face, a glow pelmet, pendant bulbs, and the bar name facing the room
    f.box("bb_panel", "blackmetal", -150.0, -490.0, 6.0, 300.0, 10.0, 560.0)
    bottle_shelf(f, -125.0, -490.0, 140.0, 520.0, rng)
    bottle_shelf(f, -125.0, -490.0, 220.0, 520.0, rng)
    f.box("bb_pelmet", "glowwarm", -125.0, -490.0, 300.0, 308.0, 60.0, 540.0)
    for i in range(4):
        ly = -700.0 + i * 140.0
        f.box("bb_cord", "black", -125.0, ly, 320.0, 470.0, 2.0, 2.0)
        f.ell("bb_pbulb", "bulb", -125.0, ly, 314.0, 5.0, 5.0, 6.0)
    f.box("bb_signback", "blackmetal", -141.0, -490.0, 320.0, 400.0, 4.0, 400.0)
    f.text("bb_sign", BAR_NAME, -137.6, -490.0, 360.0, 20.0, (150, 200, 255), yaw=0.0)
    f.light("bb_light", -150.0, -250.0, 380.0, 800.0, 1500.0, (150, 200, 255))
    bump("curved bars")


def build_shell_and_roof(f, rng):
    """Glass shell round the lounge (door opening west), roof slab, fascia and sign."""
    # corner piers + fascia band at the wall head
    for px in (-1200.0, 900.0):
        for py in (-800.0, 800.0):
            f.box("sh_pier", "stone", px, py, 6.0, 470.0, 60.0, 60.0)
    f.box("sh_fascia", "blackmetal", -150.0, 0.0, 420.0, 470.0, 2180.0, 1680.0)
    glass_wall(f, -1200.0, 900.0, -800.0, -800.0, 6.0, 420.0, "sh_s_")
    # east wall in two runs, leaving a 300 cm opening onto the terrace in the middle
    glass_wall(f, 900.0, 900.0, -800.0, -150.0, 6.0, 420.0, "sh_e1_")
    glass_wall(f, 900.0, 900.0, 150.0, 800.0, 6.0, 420.0, "sh_e2_")
    f.box("sh_doorhead_e", "blackmetal", 900.0, 0.0, 330.0, 420.0, 14.0, 340.0)
    for s in (-1.0, 1.0):
        f.box("sh_doorjamb_e", "blackmetal", 900.0, s * 160.0, 6.0, 330.0, 14.0, 20.0)
    # west wall in two runs, leaving a 360 cm entry opening in the middle
    glass_wall(f, -1200.0, -1200.0, -800.0, -200.0, 6.0, 420.0, "sh_w1_")
    glass_wall(f, -1200.0, -1200.0, 200.0, 800.0, 6.0, 420.0, "sh_w2_")
    f.box("sh_doorhead", "blackmetal", -1200.0, 0.0, 330.0, 420.0, 14.0, 420.0)
    for s in (-1.0, 1.0):
        f.box("sh_doorjamb", "blackmetal", -1200.0, s * 190.0, 6.0, 330.0, 14.0, 20.0)
        f.boxc("sh_door", "glass", -1202.0, s * 92.0, 168.0, 4.0, 176.0, 324.0)
        f.box("sh_pull", "brass", -1207.0, s * 20.0, 100.0, 210.0, 4.0, 6.0)
    # entry canopy outside the west doors: slab on two buried columns, glow under.
    # The slab tucks past the glass line so it reads attached, clear of the sign.
    f.box("cn_col", "steel", -1520.0, -220.0, -80.0, 300.0, 14.0, 14.0)
    f.box("cn_col", "steel", -1520.0, 220.0, -80.0, 300.0, 14.0, 14.0)
    f.box("cn_roof", "blackmetal", -1350.0, 0.0, 300.0, 318.0, 420.0, 560.0)
    f.box("cn_glow", "glowcool", -1350.0, 0.0, 292.0, 298.0, 380.0, 480.0)
    # roof slab with paver finish and a dark fascia band 2 cm off its faces
    f.box("rf_slab", "concrete", -150.0, 0.0, 470.0, 510.0, 2180.0, 1680.0)
    f.box("rf_pave", "pave", -150.0, 0.0, 510.0, 516.0, 2180.0, 1680.0)
    f.box("rf_fascia", "blackmetal", -150.0, 0.0, 468.0, 508.0, 2200.0, 1700.0)
    # rooftop name board on posts, readable from the promenade and the water
    for s in (-1.0, 1.0):
        f.box("rf_post", "dark_metal", -150.0, s * 300.0, 516.0, 760.0, 12.0, 12.0)
    f.box("rf_board", "blackmetal", -150.0, 0.0, 600.0, 760.0, 10.0, 700.0)
    f.box("rf_face", "glowwhite", -143.4, 0.0, 620.0, 740.0, 2.0, 660.0)
    f.box("rf_face", "glowwhite", -156.6, 0.0, 620.0, 740.0, 2.0, 660.0)
    f.text("rf_sign", NAME, -141.4, 0.0, 680.0, 34.0, (40, 50, 64), yaw=0.0)
    f.text("rf_sign", NAME, -158.6, 0.0, 680.0, 34.0, (40, 50, 64), yaw=180.0)
    bump("shells")


def build_terrace(f, rng):
    """The TIDE TERRACE toward the water: glass rail on three sides, tables with
    umbrellas, planters, festoon strings on posts, a small service bar, sign."""
    # glass balustrade: teal panels, steel handrail, posts; rails stand proud of panels
    for x0, x1, y in ((1150.0, 1950.0, -700.0), (1150.0, 1950.0, 700.0)):
        mx = (x0 + x1) / 2.0
        f.box("tc_panel", "tank", mx, y, 6.0, 110.0, x1 - x0, 3.0)
        f.box("tc_rail", "steel", mx, y, 110.0, 118.0, x1 - x0, 8.0)
        n = max(2, int((x1 - x0) / 220.0) + 1)
        for i in range(n):
            f.box("tc_post", "steel", x0 + i * ((x1 - x0) / (n - 1)), y, 6.0, 114.0, 6.0, 6.0)
    f.box("tc_panel", "tank", 1950.0, 0.0, 6.0, 110.0, 3.0, 1400.0)
    f.box("tc_rail", "steel", 1950.0, 0.0, 110.0, 118.0, 8.0, 1400.0)
    for i in range(8):
        f.box("tc_post", "steel", 1950.0, -700.0 + i * 200.0, 6.0, 114.0, 6.0, 6.0)
    # tables with umbrellas down the terrace, planters between them; the walkway
    # from the east doors (y -150..150) stays open from the lounge to the east rail
    r = f.sub(0.0, 0.0)
    umbrella_table(r, 1600.0, -350.0, rng)
    umbrella_table(r, 1600.0, 350.0, rng)
    umbrella_table(r, 1750.0, 0.0, rng)
    planter_shrub(r, 1200.0, -450.0, rng)
    planter_shrub(r, 1830.0, -450.0, rng)
    planter_shrub(r, 1830.0, 450.0, rng)
    # festoon posts at the terrace corners carry two sagging spans over the tables
    for px, py in ((1150.0, -700.0), (1150.0, 700.0), (1950.0, -700.0), (1950.0, 700.0)):
        f.box("tc_fpost", "dark_metal", px, py, 6.0, 340.0, 10.0, 10.0)
    b = f.b
    x0, y0 = f.world(1150.0, -700.0)
    x1, y1 = f.world(1950.0, 700.0)
    festoon(b, x0, y0, f.oz + 335.0, x1, y1, f.oz + 335.0, sag=55.0)
    x2, y2 = f.world(1150.0, 700.0)
    x3, y3 = f.world(1950.0, -700.0)
    festoon(b, x2, y2, f.oz + 335.0, x3, y3, f.oz + 335.0, sag=55.0)
    # small service bar on the north half, off the door walkway: counter, stools,
    # a bottle shelf behind it, and the terrace name board on posts by the rail
    f.box("tc_counter", "blackmetal", 1300.0, 480.0, 6.0, 106.0, 70.0, 300.0)
    f.box("tc_ctop", "stone", 1300.0, 480.0, 106.0, 114.0, 84.0, 316.0)
    f.box("tc_cstrip", "glowcool", 1263.0, 480.0, 40.0, 46.0, 2.0, 280.0)
    stool_row(f.sub(1210.0, 480.0, 90.0), (-100.0, 0.0, 100.0), 0.0, 6.0)
    bottle_shelf(f, 1370.0, 480.0, 150.0, 260.0, rng)
    for px in (1400.0, 1700.0):
        f.box("tc_signpost", "dark_metal", px, -690.0, -80.0, 250.0, 10.0, 10.0)
    f.box("tc_signback", "blackmetal", 1550.0, -690.0, 130.0, 250.0, 500.0, 8.0)
    f.text("tc_sign", TERRACE_NAME, 1550.0, -685.0, 190.0, 22.0, (150, 200, 255), yaw=0.0)
    f.text("tc_sign", TERRACE_NAME, 1550.0, -695.0, 190.0, 22.0, (150, 200, 255), yaw=180.0)
    f.light("tc_light_a", 1550.0, -200.0, 320.0, 700.0, 1300.0, (150, 200, 255))
    f.light("tc_light_b", 1550.0, 300.0, 320.0, 700.0, 1300.0, (255, 205, 150))
    bump("terraces")


def build_forecourt(f, rng):
    """Entry blade sign on the west apron, benches facing the water, bollards."""
    f.box("bl_posts", "dark_metal", -1650.0, -420.0, -80.0, 380.0, 12.0, 12.0)
    f.box("bl_posts", "dark_metal", -1650.0, 420.0, -80.0, 380.0, 12.0, 12.0)
    f.box("bl_board", "blackmetal", -1650.0, 0.0, 160.0, 380.0, 10.0, 900.0)
    f.box("bl_face", "glowwhite", -1643.4, 0.0, 180.0, 360.0, 2.0, 860.0)
    f.box("bl_face", "glowwhite", -1656.6, 0.0, 180.0, 360.0, 2.0, 860.0)
    f.text("bl_sign", NAME, -1641.4, 0.0, 270.0, 36.0, (40, 50, 64), yaw=0.0)
    f.text("bl_sign", NAME, -1658.6, 0.0, 270.0, 36.0, (40, 50, 64), yaw=180.0)
    planter_shrub(f, -1350.0, -850.0, rng)
    planter_shrub(f, -1350.0, 850.0, rng)
    planter_shrub(f, 1050.0, -880.0, rng)
    planter_shrub(f, 1050.0, 880.0, rng)
    bench(f, -1400.0, -600.0, 90.0, rng)
    bench(f, -1400.0, 600.0, 90.0, rng)
    for bx, by in ((-1600.0, -600.0), (-1600.0, 600.0), (1600.0, -600.0), (1600.0, 600.0)):
        lantern_bollard(f.b, f.ox + bx, f.oy + by, f.oz)
    bump("signs and courts")


# ------------------------------------------------------------------ siting
CANDIDATES = [
    ("plaza mid-east", 2500.0, 6300.0, 500.0, 2800.0),
    ("plaza south-east", 2500.0, 6300.0, -3300.0, -1000.0),
    ("south shore lot", 20400.0, 24200.0, -11200.0, -8900.0),
]

CLAIM_TOP = 1000.0  # rooftop board stands ~760 over the paving


def site_ok(clear, label, x0, x1, y0, y1):
    """A candidate site needs land at all nine sample points (under 2 m of spread),
    no keep-out point, and a clear box from below the ground to above the sign."""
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
    if not clear.is_clear(x0, x1, y0, y1, gz - 200.0, gz + CLAIM_TOP, what=f"aquarium bars site {label}"):
        SKIPPED.append(f"{label} (re-check failed)")
        log("WARNING: site re-check failed; nothing was built")
        return

    rng = random.Random(631)
    batch = Batch()
    # The plinth (oz = ground) carries paving at +6; the lounge frame stands on that.
    # The composition is centred 150 cm west of the site centre so the blade sign
    # (west extreme -1656) and the terrace rail (east extreme +1956) stay inside.
    ox, oy = cx - 150.0, cy
    pave = gz + 6.0
    f = Frame(batch, ox, oy, pave, 0.0)
    build_plinth_and_terrace(Frame(batch, ox, oy, gz, 0.0), rng)
    build_tank_wall(f, rng)
    build_booths(f, rng)
    build_curved_bar(f, rng)
    build_shell_and_roof(f, rng)
    build_terrace(f, rng)
    build_forecourt(f, rng)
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
