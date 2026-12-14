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
materials and the project's real kit meshes only, no new assets, nothing hidden,
nothing removed except its own prefix):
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

Photoreal pass (job 671, pass_par_aquarium_bars): same prefix, folder and placements.
What changed:
- Real kit meshes where the project has one: the curved bar and the terrace service
  counter are SM_Pskx_BarBody / BarFins / BarTop segments (the fins carry the steel
  foot rail), the back bar is SM_Pskx_BackFrame / BackShelf / BackStrip, the stools
  SM_Pskx_StoolMetal / StoolSeat / StoolBack, the bottles SM_Pskx_Bottle, the planters
  SM_Pskx_PlanterStone / PlanterCope / PlanterSoil with real SM_ext_shrub plants, the
  curtain-wall, tank, door and rail glass SM_Pskx_Pane (real 3 cm panes, scaled along
  their run and height only) on SM_Pskx_Mullion mullions, the terrace tables and chairs
  SM_Hrtx_DtableTop / DtablePed / DchairFabric / DchairSteel, the umbrellas
  SM_Hrtx_UmbBase / UmbPole / UmbCanopy, the tank boulders SM_Terrx_Rock1 / Rock2 and
  every festoon and pendant bulb SM_Hbcx_Bulb. Each kit mesh gets its kit material.
- Moves (logged at run time): the third terrace table stood with its pole and chairs in
  the east-door walkway and moved to (1350, -350); the two east terrace planters moved
  out from under the umbrella canopies; the bar stools moved from 115 cm off the
  counter to tucked under the top's overhang.
- Look: the brown bench slats are pale stone now (no browns); the brass foot rail gave
  way to the kit counter's steel rail; the back-bar pelmet gave way to the kit back
  bar's warm strip and its name sign came down onto the kit frame; the glass is real
  3 cm kit panes everywhere instead of 4-5 cm engine slabs.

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
SKY = "/Game/City/Paradise/SkyPools/"
DT = "/Game/City/Hangout/Downtown/"
BC = "/Game/City/Hangout/BeachClub/"
TERRAIN = "/Game/Bay/TerrainDetail/"
PROPS = "/Game/Exterior/Props/"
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
    "cream": [LX + "M_Lifex_UmbCream"],
    "brass": [SF + "M_SF_BrassGold", LX + "M_Lifex_BrushedSteel"],
    "steelkit": [SKY + "M_Pskx_Steel"],
    "fabrickit": [SKY + "M_Pskx_Fabric"],
    "darkkit": [SKY + "M_Pskx_DarkMetal"],
    "stonekit": [SKY + "M_Pskx_WhiteStone"],
    "planterkit": [SKY + "M_Pskx_PlanterStone"],
    "soilkit": [SKY + "M_Pskx_Soil"],
    "glowkit": [SKY + "M_Pskx_GlowWarm"],
    "bottleblue": [SKY + "M_Pskx_BottleBlue"],
    "bottlegreen": [SKY + "M_Pskx_BottleGreen"],
    "bottleclear": [SKY + "M_Pskx_BottleClear"],
    "marble": ["/Game/Materials/Lobby/M_Lobby_FloorMarble"],
    "slate": [DT + "M_Hrtx_FabricSlate"],
    "white": [DT + "M_Hrtx_FabricWhite"],
    "hrtxsteel": [DT + "M_Hrtx_Steel"],
    "hrtxblack": [DT + "M_Hrtx_BlackMetal"],
    "hrtxdark": [DT + "M_Hrtx_DarkStone"],
    "rock": [BAY + "MI_Bay_Rock", PLZ + "M_PLZ_Concrete"],
    "fish_b": [BAY + "M_Bay_car_b"],
    "fish_r": [BAY + "M_Bay_car_r"],
    "fish_s": [BAY + "M_Bay_car_s"],
    "fish_y": [BAY + "M_Bay_car_y"],
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

# The project's real furniture and fixtures (real size at scale 1; pivots at the floor
# unless noted). Pskx kit from the sky pools, Hrtx cafe kit from the downtown hangout,
# the festoon bulb, the shrubs and the boulders from the terrain detail kit.
MESHES = {
    "pane": SKY + "SM_Pskx_Pane",               # glass 100 long x 3 thick x 100 tall, centred
    "mullion": SKY + "SM_Pskx_Mullion",         # 10 x 8 cm section, 100 tall, centred
    "bar_body": SKY + "SM_Pskx_BarBody",        # 5 m counter along y, faces +x, pivot at floor
    "bar_fins": SKY + "SM_Pskx_BarFins",        # vertical fins and the steel foot rail
    "bar_top": SKY + "SM_Pskx_BarTop",          # stone top, 92 deep, overhangs both faces
    "back_frame": SKY + "SM_Pskx_BackFrame",    # 5 m back bar along y, shelves face +x
    "back_shelf": SKY + "SM_Pskx_BackShelf",
    "back_strip": SKY + "SM_Pskx_BackStrip",
    "stool_metal": SKY + "SM_Pskx_StoolMetal",  # seat 76..84, back on -x: the sitter faces +x
    "stool_seat": SKY + "SM_Pskx_StoolSeat",
    "stool_back": SKY + "SM_Pskx_StoolBack",
    "bottle": SKY + "SM_Pskx_Bottle",           # 32 cm lathed bottle, pivot at the base
    "planter_stone": SKY + "SM_Pskx_PlanterStone",  # 95 cm square, 52 tall, at s 1
    "planter_cope": SKY + "SM_Pskx_PlanterCope",
    "planter_soil": SKY + "SM_Pskx_PlanterSoil",
    "table_top": DT + "SM_Hrtx_DtableTop",      # cafe table and chairs: pivot at floor, centred
    "table_ped": DT + "SM_Hrtx_DtablePed",
    "chair_fabric": DT + "SM_Hrtx_DchairFabric",
    "chair_steel": DT + "SM_Hrtx_DchairSteel",  # the chairs face +x
    "umb_base": DT + "SM_Hrtx_UmbBase",
    "umb_pole": DT + "SM_Hrtx_UmbPole",
    "umb_canopy": DT + "SM_Hrtx_UmbCanopy",
    "bulb": BC + "SM_Hbcx_Bulb",                # festoon bulb, about 10 cm
    "shrub": PROPS + "SM_ext_shrub",            # ~1 m strap-leaf shrub, pivot at the soil
    "rock1": TERRAIN + "SM_Terrx_Rock1",        # ~1 m lumpy boulder, centred
    "rock2": TERRAIN + "SM_Terrx_Rock2",
}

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


def load_meshes():
    """Every kit mesh must exist and load before anything is destroyed (RULES.md
    checklist item 8). Kit meshes are used at real size: scale 1 is the mesh's
    natural dimensions, and a run/height scale keeps every thickness real."""
    for key, path in MESHES.items():
        if not eal.does_asset_exist(path):
            raise RuntimeError(f"required kit mesh missing: {path}")
        if unreal.load_asset(path) is None:
            raise RuntimeError(f"required kit mesh failed to load: {path}")
    log(f"meshes: {len(MESHES)} kit meshes loaded, none created")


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

    def mesh(self, label, mk, key, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, s=1.0, sy=None, sz=None):
        """One instance of a kit mesh (key into MESHES) at real size: s scales all axes,
        sy/sz override the y/z scale so a pane or counter can grow along its run only."""
        self._put(label, MESHES[key], mk,
                  xform(x, y, z, yaw, pitch, roll, s, s if sy is None else sy, s if sz is None else sz))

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

    def mesh(self, label, mk, key, lx, ly, z, yaw=0.0, pitch=0.0, roll=0.0, s=1.0, sy=None, sz=None):
        """A kit mesh at (lx, ly), standing at height z above the frame origin."""
        x, y = self.world(lx, ly)
        self.b.mesh(label, mk, key, x, y, self.oz + z, self.yaw + yaw, pitch, roll, s, sy, sz)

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
        b.mesh("fest_bulb", "bulb", "bulb", p[0], p[1], p[2] - 9.0, s=1.1)
    bump("festoon spans")


def planter_shrub(f, lx, ly, rng, s=1.3, shrub=1.05):
    """A square stone planter -- the real kit stone, coping and soil, s scales the whole
    plan (the 95 cm planter at s 1.3 is 124 cm square) -- with a real strap-leaf shrub
    sunk a few cm into the soil."""
    yw = rng.uniform(0.0, 360.0)
    f.mesh("pln_stone", "planterkit", "planter_stone", lx, ly, 0.0, yaw=yw, s=s)
    f.mesh("pln_cope", "stonekit", "planter_cope", lx, ly, 0.0, yaw=yw, s=s)
    f.mesh("pln_soil", "soilkit", "planter_soil", lx, ly, 0.0, yaw=yw, s=s)
    f.mesh("pln_shrub", "leaf", "shrub", lx, ly, 54.0 * s - 4.0, yaw=yw + 20.0, s=shrub)
    bump("planters")


def bench(f, lx, ly, yaw, rng):
    """A low bench: two dark legs, pale stone slats (no browns), butted not coplanar."""
    g = f.sub(lx, ly, yaw)
    for j in (-1.0, 1.0):
        g.box("bnc_leg", "dark_metal", j * 80.0, 0.0, 0.0, 42.0, 10.0, 36.0)
    for i in range(3):
        g.box("bnc_slat", "stonekit", 0.0, -60.0 + i * 60.0, 42.0, 48.0, 200.0, 52.0)
    bump("benches")


def umbrella_table(f, lx, ly, rng):
    """A real pedestal cafe table (kit marble top on a kit pedestal with a collar) with
    two kit dining chairs facing it across the top and the real kit market umbrella
    beside it, so its pole never runs through the top."""
    f.mesh("tab_top", "marble", "table_top", lx, ly, 0.0)
    f.mesh("tab_ped", "hrtxblack", "table_ped", lx, ly, 0.0)
    f.cyl("tab_collar", "hrtxblack", lx, ly, 68.0, 73.0, 12.0)
    for sgn in (1.0, -1.0):          # two chairs facing the table across it
        fy = ly + sgn * 105.0
        face_yaw = (-90.0 if sgn > 0 else 90.0) + rng.uniform(-8.0, 8.0)
        f.mesh("chr_fabric", "slate", "chair_fabric", lx, fy, 0.0, yaw=face_yaw)
        f.mesh("chr_steel", "hrtxsteel", "chair_steel", lx, fy, 0.0, yaw=face_yaw)
    ux = lx + 110.0
    f.mesh("umb_base", "hrtxdark", "umb_base", ux, ly, 0.0)
    f.mesh("umb_pole", "hrtxsteel", "umb_pole", ux, ly, 0.0)
    f.mesh("umb_canopy", "white", "umb_canopy", ux, ly, 0.0)
    bump("tables")


def stool_row(f, xs, ly, z0):
    """Bar stools in a row (along the frame's x), each the real kit stool (steel base
    and stem with a foot ring, a padded seat, a low back on -x) facing the frame's +x."""
    for x in xs:
        f.mesh("stl_metal", "steelkit", "stool_metal", x, ly, z0)
        f.mesh("stl_seat", "fabrickit", "stool_seat", x, ly, z0)
        f.mesh("stl_back", "darkkit", "stool_back", x, ly, z0)
    bump("stools", len(xs))


def bottle_shelf(f, lx, ly0, z, width, rng):
    """A steel shelf with a row of real kit bottles (bar back dressing), centred at
    (lx, ly0) and running along y so it sits against a back panel, with a warm glow
    strip under its front edge."""
    f.box("sh_shelf", "steelkit", lx, ly0, z, z + 4.0, 34.0, width)
    n = max(3, int(width / 30.0))
    for i in range(n):
        ly = ly0 - width / 2.0 + (i + 0.5) * (width / n)
        mk = ("bottleblue", "bottlegreen", "bottleclear")[i % 3]
        f.mesh("sh_bottle", mk, "bottle", lx, ly, z + 4.0, yaw=rng.uniform(0.0, 360.0),
               s=rng.uniform(0.9, 1.05))
    f.box("sh_glow", "glowwarm", lx - 15.0, ly0, z - 3.0, z, 2.0, width)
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
    """Real lumpy SM_Terrx_Rock boulders on the tank bed (centred, sunk a little into
    the sand, tilted a few degrees), each with a smaller satellite pebble from the same
    mesh."""
    for _ in range(n):
        lx = rng.uniform(lx0, lx1)
        ly = rng.uniform(ly0, ly1)
        h = rng.uniform(45.0, 95.0)
        key = "rock1" if rng.random() < 0.5 else "rock2"
        sx, sy = rng.uniform(0.6, 1.2), rng.uniform(0.5, 1.0)
        yw = rng.uniform(0.0, 360.0)
        tilt = rng.uniform(-8.0, 8.0)
        f.mesh("rock", "rock", key, lx, ly, z0 + h * 0.42, yaw=yw, pitch=tilt, roll=tilt,
               sx=sx, sy=sy, sz=h / 100.0)
        f.mesh("rock_peb", "rock", key, lx + sx * 60.0, ly - sy * 45.0, z0 + h * 0.12,
               yaw=yw + 70.0, pitch=-tilt, roll=tilt,
               sx=sx * 0.4, sy=sy * 0.4, sz=h * 0.0035)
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
    """A full-height glass curtain wall between (x0,y0)-(x1,y1): real 3 cm kit glass
    panes, kit mullions (10 x 8 cm section) every 150 cm, a mid transom and a
    head/sill channel. The channels stand proud of the glass so no two faces are
    coplanar."""
    zc = (z0 + z1) / 2.0
    shz = (z1 - z0) / 100.0
    if x0 == x1:  # wall runs along y at fixed x
        length = y1 - y0
        my = (y0 + y1) / 2.0
        f.mesh(prefix + "skin", "glass", "pane", x0, my, zc, yaw=90.0, sx=length / 100.0, sz=shz)
        n = max(2, int(round(length / 150.0)) + 1)
        for i in range(n):
            ly = y0 + i * (length / (n - 1))
            f.mesh(prefix + "mull", "blackmetal", "mullion", x0, ly, zc, yaw=90.0, sz=shz)
        for zz in (z0 + 4.0, (z0 + z1) / 2.0, z1 - 4.0):
            f.box(prefix + "rail", "blackmetal", x0, my, zz - 4.0, zz + 4.0, 12.0, length)
    else:  # wall runs along x at fixed y
        length = x1 - x0
        mx = (x0 + x1) / 2.0
        f.mesh(prefix + "skin", "glass", "pane", mx, y0, zc, sx=length / 100.0, sz=shz)
        n = max(2, int(round(length / 150.0)) + 1)
        for i in range(n):
            lx = x0 + i * (length / (n - 1))
            f.mesh(prefix + "mull", "blackmetal", "mullion", lx, y0, zc, sz=shz)
        for zz in (z0 + 4.0, (z0 + z1) / 2.0, z1 - 4.0):
            f.box(prefix + "rail", "blackmetal", mx, y0, zz - 4.0, zz + 4.0, length, 12.0)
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
    # glass shell: real 3 cm kit panes into the room and at the ends, rim on top.
    # The shell north pane (760) stands 40 cm inside the lounge glass (800).
    f.mesh("tw_glass_s", "tank", "pane", -150.0, 480.0, 260.0, sx=20.6, sz=3.2)
    f.mesh("tw_glass_n", "tank", "pane", -150.0, 760.0, 260.0, sx=20.6, sz=3.2)
    f.mesh("tw_glass_w", "tank", "pane", -1180.0, 620.0, 260.0, yaw=90.0, sx=2.85, sz=3.2)
    f.mesh("tw_glass_e", "tank", "pane", 880.0, 620.0, 260.0, yaw=90.0, sx=2.85, sz=3.2)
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
    """The ABYSS BAR: a curved counter of 9 arc segments built from the real kit
    counter (dark body on a recessed kick, steel fins carrying the foot rail, a stone
    top), joints closed, a cool glow strip on the customer face, kit stools tucked
    under the top's overhang, a kit back bar with lit bottles, pendant bulbs, and the
    bar sign."""
    cx, cy, rad = -150.0, -250.0, 420.0
    arc0, arc1, n = -60.0, 60.0, 9
    seg_ang = (arc1 - arc0) / n
    chord = 2.0 * rad * math.sin(math.radians(seg_ang / 2.0))
    # Each segment overlaps its neighbour by 6 cm along the arc so the joints stay
    # closed. The kit counter runs 5 m along y and faces +x, so each segment is scaled
    # along its length only (every thickness stays real) and turned to face the arc
    # centre; the kick stands on the plinth paving at 6.
    seg_sy = (chord + 6.0) / 500.0
    for i in range(n):
        a = math.radians(arc0 + (i + 0.5) * seg_ang)
        lx = cx + math.cos(a) * rad
        ly = cy + math.sin(a) * rad
        yaw = math.degrees(a) + 180.0
        f.mesh("bar_seg", "darkkit", "bar_body", lx, ly, 6.0, yaw=yaw, sy=seg_sy)
        f.mesh("bar_seg_fins", "steelkit", "bar_fins", lx, ly, 6.0, yaw=yaw, sy=seg_sy)
        f.mesh("bar_top", "stonekit", "bar_top", lx, ly, 6.0, yaw=yaw, sy=seg_sy)
    # cool glow strip riding 1 cm off the fin tips on the customer side (the fins reach
    # rad-40), never buried in the counter solid
    for i in range(n):
        a = math.radians(arc0 + (i + 0.5) * seg_ang)
        lx = cx + math.cos(a) * (rad - 42.0)
        ly = cy + math.sin(a) * (rad - 42.0)
        yaw = math.degrees(a) + 90.0
        f.box("bar_strip", "glowcool", lx, ly, 40.0, 46.0, chord + 4.0, 2.0, yaw=yaw)
        # a continuous steel foot rail through the fin groups: the kit rail stops 4 cm
        # short of each segment end, so this rod carries the arc across the joints
        f.rod("bar_rail", "steelkit", cx + math.cos(a) * (rad - 41.0),
              cy + math.sin(a) * (rad - 41.0), 24.5, chord + 6.0, 2.5, yaw=yaw, pitch=90.0)
    # kit stools on the inner arc at rad 345: the foot ring clears the counter's foot
    # rail and the seat edge tucks under the top's overhang, all facing the counter
    for i in range(5):
        a = math.radians(arc0 + (i + 1.0) * (arc1 - arc0) / 6.0)
        lx = cx + math.cos(a) * (rad - 75.0)
        ly = cy + math.sin(a) * (rad - 75.0)
        stool_row(f.sub(lx, ly, math.degrees(a)), (0.0,), 0.0, 6.0)
    # back bar: the real kit frame, three steel shelves and a warm strip under the top,
    # inside the south wall facing the room; kit bottles stand on the three shelves
    f.mesh("bb_frame", "darkkit", "back_frame", -150.0, -490.0, 6.0, sy=1.12)
    f.mesh("bb_shelf", "steelkit", "back_shelf", -150.0, -490.0, 6.0, sy=1.12)
    f.mesh("bb_strip", "glowkit", "back_strip", -150.0, -490.0, 6.0, sy=1.12)
    for si, sz in enumerate((62.0, 112.0, 162.0)):
        for j in range(9):
            mk = ("bottleblue", "bottlegreen", "bottleclear")[(j + si) % 3]
            f.mesh("bb_bottle", mk, "bottle", -150.0, -710.0 + j * 55.0, 6.0 + sz, s=0.95)
    for i in range(4):
        ly = -700.0 + i * 140.0
        f.box("bb_cord", "black", -125.0, ly, 320.0, 470.0, 2.0, 2.0)
        f.mesh("bb_pbulb", "bulb", "bulb", -125.0, ly, 311.0, s=1.2)
    # the bar name on a dark blade just above the kit back bar's top (220), facing the room
    f.box("bb_signback", "blackmetal", -141.0, -490.0, 226.0, 306.0, 4.0, 400.0)
    f.text("bb_sign", BAR_NAME, -137.6, -490.0, 266.0, 20.0, (150, 200, 255), yaw=0.0)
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
        f.mesh("sh_door", "glass", "pane", -1202.0, s * 92.0, 168.0, yaw=90.0, sx=1.76, sz=3.24)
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
    """The TIDE TERRACE toward the water: real glass panes on a steel rail frame, kit
    cafe tables with umbrellas, kit-stone planters with shrubs, festoon strings on
    posts, a kit service bar, sign."""
    # glass balustrade: real 3 cm kit panes between steel posts, the steel handrail
    # proud of the panes
    for x0, x1, y in ((1150.0, 1950.0, -700.0), (1150.0, 1950.0, 700.0)):
        mx = (x0 + x1) / 2.0
        f.mesh("tc_panel", "tank", "pane", mx, y, 58.0, sx=(x1 - x0) / 100.0, sz=1.04)
        f.box("tc_rail", "steel", mx, y, 110.0, 118.0, x1 - x0, 8.0)
        n = max(2, int((x1 - x0) / 220.0) + 1)
        for i in range(n):
            f.box("tc_post", "steel", x0 + i * ((x1 - x0) / (n - 1)), y, 6.0, 114.0, 6.0, 6.0)
    f.mesh("tc_panel", "tank", "pane", 1950.0, 0.0, 58.0, yaw=90.0, sx=14.0, sz=1.04)
    f.box("tc_rail", "steel", 1950.0, 0.0, 110.0, 118.0, 8.0, 1400.0)
    for i in range(8):
        f.box("tc_post", "steel", 1950.0, -700.0 + i * 200.0, 6.0, 114.0, 6.0, 6.0)
    # kit cafe tables with umbrellas down the terrace, planters between them; the
    # walkway from the east doors (y -150..150) stays open from the lounge to the east
    # rail. The third table moved from (1750, 0): its pole and chairs stood in that
    # walkway. The two east planters moved out from under the umbrella canopies.
    log("moved: terrace table 3 from (1750, 0) to (1350, -350) -- its pole and chairs "
        "blocked the east-door walkway; east planters from (1830, +-450) to (1870, +-520) "
        "-- clear of the umbrella canopies")
    r = f.sub(0.0, 0.0)
    umbrella_table(r, 1600.0, -350.0, rng)
    umbrella_table(r, 1600.0, 350.0, rng)
    umbrella_table(r, 1350.0, -350.0, rng)
    planter_shrub(r, 1200.0, -450.0, rng, shrub=0.9)
    planter_shrub(r, 1870.0, -520.0, rng, shrub=0.9)
    planter_shrub(r, 1870.0, 520.0, rng, shrub=0.9)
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
    # small service bar on the north half, off the door walkway: the real kit counter
    # turned to face its stools (the fins carry the steel foot rail), a glow strip off
    # the customer face, kit stools, a bottle shelf behind it, and the terrace name
    # board on posts by the rail
    f.mesh("tc_counter", "darkkit", "bar_body", 1300.0, 480.0, 6.0, yaw=180.0, sy=0.6)
    f.mesh("tc_counter_fins", "steelkit", "bar_fins", 1300.0, 480.0, 6.0, yaw=180.0, sy=0.6)
    f.mesh("tc_ctop", "stonekit", "bar_top", 1300.0, 480.0, 6.0, yaw=180.0, sy=0.6)
    f.box("tc_cstrip", "glowcool", 1258.0, 480.0, 40.0, 46.0, 2.0, 280.0)
    f.rod("tc_crail", "steelkit", 1259.0, 480.0, 24.5, 300.0, 2.5, yaw=90.0, pitch=90.0)
    stool_row(f.sub(1210.0, 480.0, 0.0), (-100.0, 0.0, 100.0), 0.0, 6.0)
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
    load_meshes()               # ... and so does a missing kit mesh (RULES.md item 8)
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
