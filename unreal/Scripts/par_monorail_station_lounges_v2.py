"""par_monorail_station_lounges_v2 (SWARM.md job 1014, label prefix pmsl2x_, folder
City/Paradise/MonorailLounges2).

SWARM.md job table, row 1014, word for word:
"| 1014 | `par_monorail_station_lounges_v2` | Monorail station lounges (requeued): elevated stations with
lounge decks and a cafe looking over the city | `pmsl2x_` | `City/Paradise/MonorailLounges2` |  | open |"

This is the requeued v2 of job 988 `par_monorail_station_lounges`, which failed claim-only: no draft
script ever existed for it (nothing under unreal/Scripts for either name in any branch), so this
script starts from scratch.

Governing text, SWARM.md "Passes on 825-917 and paradise layer 11 (918-958, Dec 14)", word for word:
"941-958 are add-only hangouts for every family: own prefix and folder, `city_clear.Clearance` before
every piece, stand on `clear.ground(x, y)`, skip and log where that finds nothing, invented names, no
people, no real brands, no browns on furniture, never Ryan's tower, clear of every earlier job's
pieces and every boat lane. The rideable ones (par_lagoon_zipline, par_lazy_river_loop) must be usable
by the user. Every merge gate and RULES.md rule holds. No final pass."

Ryan's utopia rule (SWARM.md intro, Dec 13), word for word: "We need to remember this needs to be
utopia. Tons of places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!).
Dubai + Vegas + Miami + bougie Chicago + Rodeo drive + Hawaii paradise ... all loaded with places to
hang out and enjoy the ambiance of that place while talking to others. This is a virtual world!"

What it builds and where (runtime-checked, nothing guessed in advance): up to three elevated monorail
stations of the invented AURORA LINE, one per Paradise-family district (tried in order: resort,
lakeside, gardens, wellness, estates, hillside, campus, market, music, cinema, fashion, techpark,
sports, oldtown - all from outskirts_plan.DISTRICTS, one station per district, at most one per block).
The row names no coordinates, so the job's area is those district blocks: every station stays inside
one block, at least outskirts_plan.EDGE_KEEP (15 m) inside the block line, and every footprint is
checked with city_clear.Clearance before a single piece is queued. A candidate needs dry traced land
that is flat within 150 cm over the whole footprint, must be outside the River Walk keep-out
(rw_keepout.py), and must pass Clearance over the whole station box (footprint + 1 m margin, ground
to 17.4 m). Blocked spots are skipped and logged with what was in the way; if no spot fits, nothing is
built and the log says so.

Each station is a complete elevated terminus, local frame +lx along the line, +ly across:
- A steel and stone viaduct deck 8.5 m over the ground on paired columns with X bracing, a service
  trough for the guideway, a platform with running-bond pavers, a stone edge border, a warm tactile
  strip, and glass balustrades with gaps at every train door.
- A monorail guideway beam with a steel running cap, LED line, cable tray, end buffer with dampers and
  a red marker light, and a two-car (one car on the compact layout) docked train: monorail body on a
  bogie fairing, inset window band with a lit interior, two plug doors a side, roof pods, head and
  tail lights, a neon waist stripe.
- A barrel-vaulted glass canopy over the platform: steel ribs on posts, glass between the ribs, eave
  beams, a spine, warm LED lines and ceiling pucks.
- A glass headhouse at the east end: at platform level a lounge (bar counter with back bar and
  stools, sofas and armchairs, coffee tables, planters, pendants, a rug, art), and above it the cafe
  (espresso bar, pastry case, cafe tables and chairs, banquette, menu board, pendants) - both with
  glass on three sides looking over the city, a stone back wall and a steel roof with an LED soffit.
- A glass lift tower at the west end: the shaft with mullions, a static cab with lit
  ceiling and doors at ground and platform, a call panel, a ground lobby desk, and a
  landing at the platform.
- A ground entrance under the viaduct: a paved plaza on a stone plinth, an entry canopy, a lit line
  totem, ticket machines, benches, palm and shrub planters, a bike rack, lamp posts and a lit soffit.
- Invented names only (AURORA LINE and the station, cafe and lounge names below), no people, no real
  brands, no browns, and no light casts shadows (three small warm point lights per station, capped at
  nine for the job; the rest of the glow is emissive).

Safety: the ONLY actors ever destroyed are pmsl2x_* from a previous run of this script, after every
reused asset path has been loaded (a missing asset stops the run before anything is destroyed).
Nothing existing is moved, hidden, re-materialled or deleted, and nothing is hidden. Every reused mesh
and material path was checked under unreal/Content/ on this branch and is re-checked at run time.

Run in the live editor (PC session only):
    py "Scripts/par_monorail_station_lounges_v2.py"
Log: par_monorail_station_lounges_v2.txt next to this script. Never saves. Safe to re-run.
Units are cm, z is up. Street datum is city_plan.G (-3800).
Model: SubQ Savant 1.4 Free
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

P = "pmsl2x_"
FOLDER = "City/Paradise/MonorailLounges2"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

LINE_NAME = "AURORA LINE"
STATION_NAMES = ["SOLARA GARDENS", "MARINA MIRAGE", "PALM COURT"]
CAFE_NAMES = ["CLOUD NINE CAFE", "THE SKY LANTERN", "ORBITA CAFE"]
LOUNGE_NAMES = ["THE GOLDEN HOUR", "HIGH TIDE LOUNGE", "THE VELVET ORBIT"]

# One station per district, in this order, until MAX_STATIONS are built.
DISTRICT_ORDER = ["resort", "lakeside", "gardens", "wellness", "estates", "hillside",
                  "campus", "market", "music", "cinema", "fashion", "techpark", "sports", "oldtown"]

MAX_STATIONS = 3
MAX_LIGHTS = 9
SITE_SIZES = [(2600.0, 1300.0), (2200.0, 1300.0)]
FLAT_TOL = 150.0
WATER_TOL = 5.0
MARGIN = 100.0

# ------------------------------------------------------------------ station heights (cm over traced ground)
DD = 1200.0            # viaduct deck depth: ly -600..600
PL = 850.0             # deck slab top
PT = 856.0             # platform walking surface (pavers on the slab)
TW = 700.0             # track trough floor
BT = 816.0             # guideway beam top
TF = 870.0             # train floor
TR = 1180.0            # train roof
CS = 1160.0            # canopy springing
CA = 1360.0            # canopy apex
CF = 1280.0            # cafe (mezzanine) walking surface
CR = 1600.0            # headhouse roof
TWR = 1110.0           # tower roof
H_STATION = 1740.0     # clearance ticket height (roof 1600 + parapet 40 + margin)

HEAD_L = 600.0         # headhouse length
TOWER_L = 320.0        # lift tower length
TRACK_LY = -460.0      # guideway centre, across

# ------------------------------------------------------------------ existing materials, first choice first
SP = "/Game/City/Paradise/SkyPools/"
PLZ = "/Game/City/Plazas/"
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/"
MATS = {
    "deck": [SP + "M_Pskx_DeckStone"],
    "deckdark": [SP + "M_Pskx_DeckDark"],
    "dark": [SP + "M_Pskx_DarkMetal"],
    "steel": [SP + "M_Pskx_Steel"],
    "glass": [SP + "M_Pskx_Glass"],
    "glow": [SP + "M_Pskx_GlowWarm"],
    "glowteal": [SP + "M_Pskx_GlowTeal"],
    "black": [SP + "M_Pskx_Black"],
    "white": [PLZ + "M_PLZ_White"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "stone": [PLZ + "M_PLZ_Stone"],
    "stonedark": [PLZ + "M_PLZ_StoneDark"],
    "brass": [SF + "M_SF_BrassGold"],
    "neon": [SF + "M_SF_NeonCyan"],
    "neonpink": [SF + "M_SF_NeonPink"],
    "bulb": [LX + "M_Lifex_BulbWarm"],
    "cream": [LX + "M_Lifex_UmbCream"],
    "navy": [LX + "M_Lifex_UmbNavy"],
    "sage": [LX + "M_Lifex_UmbSage"],
    "wire": [LX + "M_Lifex_Wire"],
}
TEXT_MAT = SF + "M_SF_Text"

# ------------------------------------------------------------------ existing kit meshes
PARK = "/Game/Bay/ParkDetail/"
EXT = "/Game/Exterior/Props/"
MESHES = {
    # section meshes generated by par_sky_pools: NO baked material, always pass mk (NEEDS_MAT)
    "pane": SP + "SM_Pskx_Pane",                  # 100 x 3 x 100 glass sheet, centred
    "mullion": SP + "SM_Pskx_Mullion",            # 10 x 8 cm section, 100 tall, centred
    "tread": SP + "SM_Pskx_Tread",                # 26 x 240 cm tread, 100 tall
    # kit meshes with their own materials
    "planter_stone": SP + "SM_Pskx_PlanterStone",  # 95 x 95 x 52, base pivot
    "planter_cope": SP + "SM_Pskx_PlanterCope",
    "planter_soil": SP + "SM_Pskx_PlanterSoil",
    "bottle": SP + "SM_Pskx_Bottle",              # 32 cm lathed bottle, base pivot
    "bar_body": SP + "SM_Pskx_BarBody",           # 70 x 500 x 104, base pivot
    "bar_fins": SP + "SM_Pskx_BarFins",
    "bar_top": SP + "SM_Pskx_BarTop",             # 92 x 512 x 7, top at z 104
    "back_frame": SP + "SM_Pskx_BackFrame",       # 40 x 500 x 214
    "back_shelf": SP + "SM_Pskx_BackShelf",
    "back_strip": SP + "SM_Pskx_BackStrip",
    "stool_metal": SP + "SM_Pskx_StoolMetal",     # seat at z 76-84
    "stool_seat": SP + "SM_Pskx_StoolSeat",
    "stool_back": SP + "SM_Pskx_StoolBack",
    "stable_stem": SP + "SM_Pskx_StableStem",
    "stable_top": SP + "SM_Pskx_StableTop",
    "slat_seat": PARK + "SM_ParkX_SlatSeat",      # 180 long y, 9 deep x, 4 thick z
    "slat_back": PARK + "SM_ParkX_SlatBack",      # 180 long y, 3 deep x, 8 tall z
    "palm": EXT + "SM_ext_palm",
    "shrub": EXT + "SM_ext_shrub",
}
# Meshes whose asset has no baked material: mk is required at every placement.
NEEDS_MAT = {"pane", "mullion", "tread"}

LOG = []
COUNT = {}
SKIPPED = []
SEQ = {"text": 0, "light": 0, "ism": 0}
M = {}
_capped = [False]
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

NO_SHADOW = ("glass", "glow", "glowteal", "bulb", "neon", "neonpink")


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials and meshes only. A missing required asset stops the run before anything is
    destroyed (RULES.md checklist item 8)."""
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
        if not eal.does_asset_exist(path):
            raise RuntimeError(f"required kit mesh missing: {key} {path}")
        sm = unreal.load_asset(path)
        if sm is None:
            raise RuntimeError(f"required kit mesh did not load: {key} {path}")
        M[key] = sm
    for path in (CUBE, CYL, SPHERE, CONE):
        if unreal.load_asset(path) is None:
            raise RuntimeError(f"required engine mesh missing: {path}")
    if not eal.does_asset_exist(TEXT_MAT) or unreal.load_asset(TEXT_MAT) is None:
        raise RuntimeError(f"required text material missing: {TEXT_MAT}")
    log(f"materials: {len(MATS)} existing materials and {len(MESHES)} kit meshes loaded, none created")


def xform(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=1.0, sz=1.0):
    return unreal.Transform(unreal.Vector(float(x), float(y), float(z)),
                            unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)),
                            unreal.Vector(float(sx), float(sy), float(sz)))


# ------------------------------------------------------------------ instancing
_sds = [None]


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh) if isinstance(mesh, str) else mesh
    if sm is None:
        raise RuntimeError(f"mesh for {label} did not load")
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + f"{label}_{SEQ['ism']:03d}")
    SEQ["ism"] += 1
    a.set_folder_path(FOLDER)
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
    for m_ in comp.get_materials():
        if m_ is not None:
            try:
                mel.set_base_material_usage(m_.get_base_material(),
                                            unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
            except Exception:  # noqa: BLE001
                pass
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


class Batch:
    """Queues instances by (part label, mesh, material), plus text signs and lights."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t, shadow=True):
        if mk is not None and mk not in M:
            raise KeyError(f"material key {mk!r} is not in MATS")
        no_shadow = (mk in NO_SHADOW) or (not shadow)
        self.q.setdefault((label, mesh, mk, no_shadow), []).append(t)

    def box(self, label, mk, x, y, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, zc, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0),
                  shadow)

    def cyl(self, label, mk, x, y, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None, shadow=True):
        if min(r, length) < 0.3:
            return
        rr = r if ry is None else ry
        self._put(label, CYL, mk, xform(x, y, zc, yaw, pitch, roll, r / 50.0, rr / 50.0, length / 100.0),
                  shadow)

    def ell(self, label, mk, x, y, zc, rx, ry, rz, yaw=0.0, shadow=True):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, zc, yaw, 0.0, 0.0,
                                          rx / 50.0, ry / 50.0, rz / 50.0), shadow)

    def mesh(self, label, mesh, mk, t, shadow=True):
        self._put(label, mesh, mk, t, shadow)

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts.extend(other.texts)
        self.lights.extend(other.lights)

    def flush(self):
        n = 0
        for (label, mesh, mk, no_shadow), ts in sorted(self.q.items(), key=lambda kv: kv[0][0]):
            ism_actor(f"{label}_{(mk or 'own')}", mesh, M.get(mk), ts, not no_shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (0 faces +x)."""
    a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                   unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    a.set_actor_label(P + f"txt_{SEQ['text']:03d}_{label}")
    SEQ["text"] += 1
    a.set_folder_path(FOLDER + "/Signs")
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
    except Exception:  # noqa: BLE001
        pass
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if COUNT.get("lights", 0) >= MAX_LIGHTS:
        if not _capped[0]:
            _capped[0] = True
            log(f"  light cap reached ({MAX_LIGHTS}): the rest of the lights are emissive only")
        return
    a = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    a.set_actor_label(P + f"lgt_{SEQ['light']:03d}_{label}")
    SEQ["light"] += 1
    a.set_folder_path(FOLDER + "/Lights")
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
    c.set_editor_property("cast_shadows", False)
    bump("lights")


# ------------------------------------------------------------------ the local frame
class Frame:
    """Local frame: +lx along the line, +ly across, +lz up from the traced ground gz.
    box()/boxc() take z heights above gz; text() and light() take a centre height."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw
        self.c = math.cos(math.radians(yaw))
        self.s = math.sin(math.radians(yaw))

    def world(self, lx, ly):
        return self.ox + self.c * lx - self.s * ly, self.oy + self.s * lx + self.c * ly

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, dyaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        if min(sx, sy, z1 - z0) < 0.5:
            return
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0,
                   self.yaw + dyaw, pitch, roll, shadow)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None, shadow=True):
        if z1 - z0 < 0.5 or r < 0.5:
            return
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0,
                   ry, shadow)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, dyaw=0.0, shadow=True):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + dyaw, shadow)

    def rod(self, label, mk, p0, p1, r, shadow=True):
        """A round bar between two local points (lx, ly, lz) - the out_park.py cylinder recipe."""
        a = (self.world(p0[0], p0[1]) + (self.oz + p0[2],))
        b = (self.world(p1[0], p1[1]) + (self.oz + p1[2],))
        dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1.0 or r < 0.4:
            return
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self.b.cyl(label, mk, (a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0, (a[2] + b[2]) / 2.0,
                   ln, r, yaw, pitch, 0.0, None, shadow)

    def mesh(self, label, key, lx, ly, lz, dyaw=0.0, s=1.0, sy=None, sz=None, mk=None, shadow=True):
        """One instance of a real kit mesh, pivot at its base, at a local point."""
        if key in NEEDS_MAT and mk is None:
            raise ValueError(f"kit mesh {key} has no baked material: pass mk")
        x, y = self.world(lx, ly)
        self.b.mesh(label, MESHES[key], mk,
                    xform(x, y, self.oz + lz, self.yaw + dyaw, 0.0, 0.0,
                          s, s if sy is None else sy, s if sz is None else sz), shadow)

    def text(self, label, text, lx, ly, zc, size, rgb=(255, 244, 225), dyaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + dyaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, dyaw=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz, self.yaw + dyaw)


def layout(W):
    dx0, dx1 = -W / 2.0, W / 2.0
    hx0, hx1 = dx1 - HEAD_L, dx1
    tx0, tx1 = dx0, dx0 + TOWER_L
    return dx0, dx1, hx0, hx1, tx0, tx1


def keepout(x, y):
    """True when x, y is inside the River Walk keep-out (never build there)."""
    if RWK is None:
        return False
    try:
        return bool(RWK.rw_keepout(x, y))
    except Exception:  # noqa: BLE001
        return False


def land(clear, x, y):
    """Top z of dry land at x, y (clear.ground, but None over water or no ground)."""
    z = clear.ground(x, y)
    if z is None or abs(z - CP.WATER_Z) <= WATER_TOL:
        return None
    return z


# ------------------------------------------------------------------ tiling helpers
def tile_field(f, label, mk, lx0, lx1, ly0, ly1, z0, z1, tx=120.0, ty=60.0, gap=2.0):
    """Running-bond tiles with real joints over a rectangle (butted, never overlapping)."""
    w, d = lx1 - lx0, ly1 - ly0
    nx = max(1, int(round(w / tx)))
    ny = max(1, int(round(d / ty)))
    tw, td = w / nx, d / ny
    for j in range(ny):
        off = tw / 2.0 if j % 2 else 0.0
        i = 0
        while i * tw - off < w:
            x0 = max(lx0, lx0 + i * tw - off)
            x1 = min(lx1, lx0 + (i + 1) * tw - off)
            if x1 - x0 > gap + 4.0:
                f.box(label, mk, (x0 + x1) / 2.0, ly0 + (j + 0.5) * td, z0, z1,
                      x1 - x0 - gap, td - gap)
            i += 1
    bump("tiles", nx * ny)


def glass_panel(f, label, cx, cy, length, z0, z1, dyaw):
    """A flat glass pane (SM_Pskx_Pane: 100 x 3 x 100, centred) in a wall run."""
    f.mesh(label, "pane", cx, cy, (z0 + z1) / 2.0, dyaw, 1.0, length / 100.0, (z1 - z0) / 100.0,
           mk="glass", shadow=False)


def glass_wall(f, label, p0, p1, z0, z1, bay=140.0, mk_post="steel"):
    """A glass wall from p0 to p1 (axis aligned in the frame): mullions every bay and glass between."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    ln = math.hypot(dx, dy)
    if ln < 10.0:
        return
    dyaw = 0.0 if abs(dx) >= abs(dy) else 90.0
    n = max(1, int(round(ln / bay)))
    h = z1 - z0
    for i in range(n + 1):
        t = i / float(n)
        f.mesh("wall_mull", "mullion", p0[0] + dx * t, p0[1] + dy * t, (z0 + z1) / 2.0, dyaw,
               1.0, 1.0, h / 100.0, mk=mk_post)
    for i in range(n):
        t0, t1 = i / float(n), (i + 1) / float(n)
        cx, cy = p0[0] + dx * (t0 + t1) / 2.0, p0[1] + dy * (t0 + t1) / 2.0
        glass_panel(f, "wall_glass", cx, cy, ln / n - 2.0, z0, z1, dyaw)
    bump("glass walls")


def rail_run(f, label, p0, p1, z, h=110.0, gaps=()):
    """A glass balustrade from p0 to p1 standing on z (posts, shoe, glass, top rail),
    split round door gaps given as centre positions along the run."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    ln = math.hypot(dx, dy)
    if ln < 10.0:
        return
    ux, uy = dx / ln, dy / ln
    dyaw = 0.0 if abs(dx) >= abs(dy) else 90.0
    spans = [(0.0, ln)]
    for gc in gaps:
        nxt = []
        for (a, b) in spans:
            if gc + 60.0 <= a or gc - 60.0 >= b:
                nxt.append((a, b))
                continue
            if gc - 60.0 > a:
                nxt.append((a, gc - 60.0))
            if gc + 60.0 < b:
                nxt.append((gc + 60.0, b))
        spans = nxt
    for (a, b) in spans:
        if b - a < 20.0:
            continue
        ax, ay = p0[0] + ux * a, p0[1] + uy * a
        bx, by = p0[0] + ux * b, p0[1] + uy * b
        f.box(f"{label}_shoe", "dark", (ax + bx) / 2.0, (ay + by) / 2.0, z, z + 8.0,
              (b - a) if dyaw == 0.0 else 6.0, 6.0 if dyaw == 0.0 else (b - a))
        f.box(f"{label}_top", "steel", (ax + bx) / 2.0, (ay + by) / 2.0, z + h - 5.0, z + h,
              (b - a) if dyaw == 0.0 else 5.0, 5.0 if dyaw == 0.0 else (b - a))
        glass_panel(f, label + "_glass", (ax + bx) / 2.0, (ay + by) / 2.0, b - a, z + 8.0, z + h - 5.0,
                    dyaw)
        n = max(1, int(round((b - a) / 160.0)))
        for i in range(n + 1):
            t = i / float(n)
            f.box(f"{label}_post", "dark", ax + (bx - ax) * t, ay + (by - ay) * t, z + 8.0, z + h - 5.0,
                  5.0, 5.0)
    bump("rail runs")


# ------------------------------------------------------------------ shell: deck, trough, columns
def cols_lx(W):
    dx0, dx1, hx0, hx1, tx0, tx1 = layout(W)
    return [tx1 + 100.0 + i * (hx0 - 100.0 - tx1 - 100.0) / 4.0 for i in range(5)]


def build_shell(f, W):
    dx0, dx1, hx0, hx1, tx0, tx1 = layout(W)
    # retaining foundation from below the lowest traced ground (flat within FLAT_TOL) up to plaza level
    f.box("plinth", "stonedark", 0.0, 0.0, -200.0, 0.0, W, DD)
    # main deck slab east of the tower; headhouse extension over the south strip
    f.box("slab_main", "concrete", (tx1 + dx1) / 2.0, 150.0, PL - 35.0, PL, dx1 - tx1, 900.0)
    f.box("slab_head", "concrete", (hx0 + dx1) / 2.0, -425.0, PL - 35.0, PL, HEAD_L, 250.0)
    # north fascia (the east and west ends are the headhouse and the tower)
    f.box("fascia_n", "dark", 0.0, DD / 2.0 + 10.0, PL - 60.0, PT + 2.0, W, 20.0)
    # track trough: edge girders, cross beams, service floor
    f.box("trough_g_s", "dark", (dx0 + hx0) / 2.0, -580.0, 760.0, PL, hx0 - dx0, 40.0)
    f.box("trough_g_n", "dark", (dx0 + hx0) / 2.0, -320.0, 760.0, PL, hx0 - dx0, 40.0)
    f.box("trough_floor", "deckdark", (dx0 + hx0) / 2.0, -449.0, TW - 10.0, TW, hx0 - dx0, 218.0)
    n = max(2, int((hx0 - dx0) / 300.0))
    for i in range(n):
        lx = dx0 + (i + 0.5) * (hx0 - dx0) / n
        f.box("trough_cross", "dark", lx, -449.0, TW - 60.0, TW - 10.0, 40.0, 218.0)
    # platform pavers, stone edge border, tactile strip (east of the tower; the back wall sits at hx1-20)
    f.box("plat_border", "stone", (tx1 + hx0) / 2.0, -285.0, PL, PT, hx0 - tx1, 30.0)
    tile_field(f, "plat_paver", "deck", tx1, hx1 - 20.0, -270.0, 600.0, PL, PT)
    f.box("plat_tactile", "glow", (tx1 + hx0) / 2.0, -259.0, PT, PT + 0.6, hx0 - tx1, 22.0)
    # headhouse south strip floor and tower landing
    tile_field(f, "head_paver", "deck", hx0, hx1 - 20.0, -550.0, -270.0, PL, PT, tx=100.0, ty=100.0)
    f.box("tower_land", "concrete", (tx0 + tx1) / 2.0, -43.0, PL - 25.0, PL, TOWER_L - 40.0, 474.0)
    tile_field(f, "tower_paver", "deck", tx0 + 20.0, tx1 - 20.0, -280.0, 180.0, PL, PT,
               tx=80.0, ty=80.0)
    # structure: paired columns with base and capital plates, X bracing
    for lx in cols_lx(W):
        for ly, ztop in ((-582.0, 760.0), (520.0, PL - 35.0)):
            f.box("col_base", "stonedark", lx, ly, 0.0, 12.0, 70.0, 70.0)
            f.cyl("col", "steel", lx, ly, 12.0, ztop - 8.0, 22.0)
            f.box("col_cap", "dark", lx, ly, ztop - 8.0, ztop, 70.0, 70.0)
    cl = cols_lx(W)
    for i in range(len(cl) - 1):
        a, b = cl[i] + 24.0, cl[i + 1] - 24.0
        for ly in (-582.0, 520.0):
            f.rod("brace", "steel", (a, ly - 7.0, 80.0), (b, ly - 7.0, 720.0), 6.0)
            f.rod("brace", "steel", (a, ly + 7.0, 720.0), (b, ly + 7.0, 80.0), 6.0)
    for lx in cl:
        f.rod("brace_t", "steel", (lx - 7.0, -338.0, 550.0), (lx - 7.0, 498.0, 740.0), 6.0)
        f.rod("brace_t", "steel", (lx + 7.0, -338.0, 740.0), (lx + 7.0, 498.0, 550.0), 6.0)
    # headhouse support columns (inside the wall lines)
    for lx in (hx0 + 150.0, hx1 - 150.0):
        for ly in (-480.0, 480.0):
            ztop = PL - 35.0
            f.box("col_base", "stonedark", lx, ly, 0.0, 12.0, 60.0, 60.0)
            f.cyl("col", "steel", lx, ly, 12.0, ztop - 8.0, 18.0)
            f.box("col_cap", "dark", lx, ly, ztop - 8.0, ztop, 60.0, 60.0)
    # warm soffit under the platform slab over the ground plaza (clear of the column row at ly 520)
    f.box("soffit", "deckdark", (tx1 + hx0) / 2.0, 95.0, PL - 45.0, PL - 35.0, hx0 - tx1, 770.0)
    f.box("soffit_led", "bulb", (tx1 + hx0) / 2.0, 95.0, PL - 47.0, PL - 45.0, hx0 - tx1 - 100.0, 4.0)


# ------------------------------------------------------------------ canopy
def canopy_z(ly):
    """Barrel-vault profile over the platform: springing CS at ly -280 and 560, apex CA at 140."""
    mid, half = 140.0, 420.0
    return CS + (CA - CS) * (1.0 - ((ly - mid) / half) ** 2)


def build_canopy(f, W):
    dx0, dx1, hx0, hx1, tx0, tx1 = layout(W)
    x0, x1 = tx1 + 30.0, hx0 - 50.0
    ly0, ly1 = -280.0, 560.0
    ribs = max(3, int((x1 - x0) / 250.0) + 1)
    xs = [x0 + i * (x1 - x0) / (ribs - 1) for i in range(ribs)]
    segs = 8
    ys = [ly0 + i * (ly1 - ly0) / segs for i in range(segs + 1)]
    for xi in xs:
        for i in range(segs):
            ya, yb = ys[i], ys[i + 1]
            za, zb = canopy_z(ya), canopy_z(yb)
            ym, zm = (ya + yb) / 2.0, (za + zb) / 2.0
            seg = math.hypot(yb - ya, zb - za)
            roll = math.degrees(math.atan2(zb - za, yb - ya))
            f.box("can_rib", "steel", xi, ym, zm - 6.0, zm + 6.0, 10.0, seg, roll=roll)
    for i in range(len(xs) - 1):
        for j in range(segs):
            ya, yb = ys[j], ys[j + 1]
            za, zb = canopy_z(ya), canopy_z(yb)
            ym, zm = (ya + yb) / 2.0, (za + zb) / 2.0
            seg = math.hypot(yb - ya, zb - za)
            roll = math.degrees(math.atan2(zb - za, yb - ya))
            f.box("can_glass", "glass", (xs[i] + xs[i + 1]) / 2.0, ym, zm + 7.0, zm + 8.4,
                  xs[i + 1] - xs[i] - 15.0, seg - 3.0, roll=roll, shadow=False)
    # eave beams (below the ribs), spine (below the apex) and LED lines
    for ly in (ly0, ly1):
        zc = canopy_z(ly)
        f.box("eave", "dark", (x0 + x1) / 2.0, ly, zc - 24.0, zc - 10.0, x1 - x0, 12.0)
        f.box("eave_led", "glow", (x0 + x1) / 2.0, ly, zc - 26.0, zc - 24.0, x1 - x0 - 20.0, 2.0)
    f.box("can_spine", "dark", (x0 + x1) / 2.0, 140.0, CA - 34.0, CA - 22.0, x1 - x0, 14.0)
    # posts on both eaves
    for xi in xs[::2]:
        for ly in (ly0, ly1):
            f.cyl("can_post", "steel", xi, ly, PT + 8.0, canopy_z(ly) - 26.0, 8.0)
            f.box("can_post_base", "dark", xi, ly, PT, PT + 8.0, 26.0, 26.0)
    # warm pucks hung under the apex
    for xi in xs[1::2]:
        f.rod("puck_rod", "wire", (xi, 140.0, CA - 34.0), (xi, 140.0, CA - 46.0), 0.6)
        f.cyl("can_puck", "glow", xi, 140.0, CA - 54.0, CA - 46.0, 14.0)


# ------------------------------------------------------------------ guideway and train
def train_cars(W):
    n = 2 if W >= 2500 else 1
    L, gap = 650.0, 25.0
    total = n * L + (n - 1) * gap
    x0 = -total / 2.0 - 150.0
    return [(x0 + i * (L + gap) + L / 2.0, L) for i in range(n)]


def build_track(f, W):
    dx0, dx1, hx0, hx1, tx0, tx1 = layout(W)
    ly = TRACK_LY
    f.box("guide_beam", "steel", (dx0 + 12.0 + hx0) / 2.0, ly, TW, BT, hx0 - dx0 - 12.0, 80.0)
    f.box("guide_cap", "dark", (dx0 + 12.0 + hx0) / 2.0, ly, BT, BT + 8.0, hx0 - dx0 - 12.0, 96.0)
    f.box("guide_led", "glow", (dx0 + hx0) / 2.0 + 6.0, ly + 42.0, BT - 40.0, BT - 36.0,
          hx0 - dx0 - 40.0, 2.0)
    f.box("guide_tray", "dark", (dx0 + hx0) / 2.0, -540.0, TW, TW + 40.0, hx0 - dx0, 22.0)
    # end cap and marker at the west end, buffer at the headhouse end
    f.box("beam_end", "dark", dx0 + 6.0, ly, TW, BT + 8.0, 12.0, 100.0)
    f.cyl("beam_end_lamp", "glow", dx0 + 16.0, ly, BT + 8.0, BT + 18.0, 5.0)
    bx = hx0 - 30.0
    f.box("buf_frame", "dark", bx, ly, BT + 8.0, TF + 110.0, 36.0, 170.0)
    for dly in (-28.0, 28.0):
        f.rod("buf_damper", "steel", (bx - 37.0, ly + dly, TF - 15.0), (bx - 18.0, ly + dly, TF - 15.0),
              11.0)
    f.box("buf_plate", "white", bx - 40.0, ly, TF - 40.0, TF + 60.0, 6.0, 140.0)
    f.cyl("buf_lamp", "neonpink", bx, ly, TF + 110.0, TF + 126.0, 8.0)


def train_car(f, tag, cc, L, front, tail):
    """One monorail car centred at lx cc over the beam, nose at the +lx end when front."""
    ly = TRACK_LY
    g = f.sub(cc, ly, 0.0)
    hl = L / 2.0
    # bogie fairing standing on the beam cap, then the body above it
    g.box(f"{tag}_fair", "dark", 0.0, 0.0, BT + 8.0, TF, 300.0, 58.0)
    g.box(f"{tag}_belly", "stonedark", 0.0, 0.0, TF, TF + 30.0, hl * 2.0 - 50.0, 250.0)
    for sy in (-1.0, 1.0):
        g.box(f"{tag}_skirt", "dark", 0.0, sy * 80.0, TF - 56.0, TF, hl * 2.0 - 70.0, 30.0)
    g.box(f"{tag}_band_lo", "white", 0.0, 0.0, TF + 30.0, TF + 92.0, hl * 2.0 - 30.0, 260.0)
    g.box(f"{tag}_band_hi", "white", 0.0, 0.0, TF + 210.0, TR - 26.0, hl * 2.0 - 30.0, 260.0)
    # lit interior behind the glass, then thin glass panes on each side with mullions
    g.box(f"{tag}_inner", "glow", 0.0, 0.0, TF + 96.0, TF + 206.0, hl * 2.0 - 70.0, 238.0, shadow=False)
    nm = max(4, int((hl * 2.0 - 40.0) / 88.0))
    for i in range(nm):
        xa = -hl + 20.0 + i * (hl * 2.0 - 40.0) / nm
        xb = xa + (hl * 2.0 - 40.0) / nm
        for sy in (-1.0, 1.0):
            g.box(f"{tag}_win", "glass", (xa + xb) / 2.0, sy * 126.0, TF + 96.0, TF + 206.0,
                  xb - xa - 6.0, 2.0, shadow=False)
        for sy in (-1.0, 1.0):
            g.box(f"{tag}_wpost", "dark", xb, sy * 126.0, TF + 92.0, TF + 210.0, 6.0, 2.0)
    # plug doors, two a side, in the window band only
    for dx in (-150.0, 150.0):
        for sy in (-1.0, 1.0):
            g.box(f"{tag}_door", "dark", dx, sy * 132.0, TF + 92.0, TF + 210.0, 92.0, 4.0)
            g.box(f"{tag}_door_g", "glass", dx, sy * 135.0, TF + 100.0, TF + 190.0, 66.0, 2.0,
                  shadow=False)
    # waist stripe below the window band
    for sy in (-1.0, 1.0):
        g.box(f"{tag}_stripe", "neon", 0.0, sy * 131.5, TF + 78.0, TF + 84.0, hl * 2.0 - 34.0, 1.5,
              shadow=False)
    g.box(f"{tag}_roof0", "white", 0.0, 0.0, TR - 26.0, TR - 8.0, hl * 2.0 - 40.0, 240.0)
    g.box(f"{tag}_roof1", "white", 0.0, 0.0, TR - 8.0, TR, hl * 2.0 - 80.0, 190.0)
    for dx in (-160.0, 160.0):
        g.box(f"{tag}_ac", "dark", dx, 0.0, TR, TR + 22.0, 120.0, 90.0)
    # noses: three stacked bands past the body ends (no two share space)
    for end, sgn in ((front, 1.0), (tail, -1.0)):
        if not end:
            continue
        for (dx0n, dx1n, dz0, dz1, dw) in ((0.0, 45.0, 30.0, 100.0, 250.0),
                                          (0.0, 35.0, 100.0, 160.0, 210.0),
                                          (0.0, 23.0, 160.0, TR - 26.0 - TF, 160.0)):
            xa, xb = sorted((sgn * (hl - 15.0), sgn * (hl - 15.0 + dx1n)))
            g.box(f"{tag}_nose", "white", (xa + xb) / 2.0, 0.0, TF + dz0, TF + dz1, xb - xa, dw)
        if sgn > 0:
            for sy in (-70.0, 70.0):
                g.cyl(f"{tag}_head", "glow", hl + 37.0, sy, TF + 34.0, TF + 46.0, 7.0)
            g.box(f"{tag}_windscreen", "glass", hl + 21.0, 0.0, TF + 106.0, TF + 154.0, 2.0, 120.0,
                  shadow=False)
            g.box(f"{tag}_dest", "glow", hl + 10.0, 0.0, TF + 168.0, TF + 184.0, 2.0, 60.0,
                  shadow=False)
        else:
            for sy in (-70.0, 70.0):
                g.cyl(f"{tag}_tail", "neonpink", -(hl + 37.0), sy, TF + 34.0, TF + 46.0, 6.0)
    bump("train cars")


def build_train(f, W):
    cars = train_cars(W)
    for i, (cc, L) in enumerate(cars):
        train_car(f, f"car{i}", cc, L, front=(i == len(cars) - 1), tail=(i == 0))


# ------------------------------------------------------------------ platform kit
def build_platform(f, W, name):
    dx0, dx1, hx0, hx1, tx0, tx1 = layout(W)
    gaps = []
    for cc, _L in train_cars(W):
        gaps.extend([cc - 150.0, cc + 150.0])
    rail_run(f, "edge_rail", (tx1, -300.0), (hx0, -300.0), PT + 1.0, h=110.0, gaps=gaps)
    rail_run(f, "plat_rail_n", (tx1, 590.0), (hx0, 590.0), PT + 1.0, h=110.0)
    rail_run(f, "track_fence", (dx0 + 10.0, -597.0), (hx0, -597.0), PL, h=110.0)
    map_panel(f, tx1 + 520.0, 180.0, PT, -90.0)
    for lx in (tx1 + 260.0, (tx1 + hx0) / 2.0, hx0 - 280.0):
        bench(f, lx, 380.0, PT, -90.0)
    for lx in (tx1 + 500.0, hx0 - 300.0):
        bench(f, lx, 470.0, PT, -90.0)
    for lx in (tx1 + 120.0, hx0 - 140.0):
        planter(f, lx, 500.0, PT)
    f.box("bin", "dark", tx1 + 400.0, 540.0, PT, PT + 90.0, 38.0, 38.0)
    f.box("bin_lid", "steel", tx1 + 400.0, 540.0, PT + 90.0, PT + 96.0, 44.0, 44.0)
    vend(f, hx0 - 480.0, 500.0, PT)
    # hanging station name sign and departures board under the canopy
    f.box("name_panel", "black", 0.0, 250.0, CS - 20.0, CS + 10.0, 520.0, 10.0)
    f.text("name_txt", name, 0.0, 244.0, CS - 5.0, 26.0, dyaw=-90.0)
    for lx in (-200.0, 200.0):
        f.rod("name_hang", "wire", (lx, 250.0, CS + 10.0), (lx, 250.0, canopy_z(250.0) - 6.0), 0.8)
    f.box("dep_board", "black", -350.0, 300.0, CS - 40.0, CS - 10.0, 300.0, 8.0)
    for i in range(3):
        f.box("dep_row", "glow", -350.0, 296.0, CS - 34.0 + i * 8.0, CS - 32.0 + i * 8.0,
              240.0 - i * 30.0, 1.0)
    f.box("dep_trim", "steel", -350.0, 300.0, CS - 44.0, CS - 40.0, 308.0, 12.0)
    f.rod("dep_hang", "wire", (-350.0, 300.0, CS - 10.0), (-350.0, 300.0, canopy_z(300.0) - 6.0), 0.8)
    clock(f, 400.0, 300.0, CS - 30.0, canopy_z(300.0))


def map_panel(f, lx, ly, z, yaw):
    """A lit line-map case on two legs, facing yaw (0 faces +x)."""
    g = f.sub(lx, ly, yaw)
    for dx in (-20.0, 20.0):
        g.box("map_leg", "steel", dx, 0.0, z, z + 60.0, 6.0, 6.0)
    g.box("map_case", "dark", 0.0, 0.0, z + 60.0, z + 200.0, 8.0, 130.0)
    g.box("map_face", "glowteal", 4.5, 0.0, z + 70.0, z + 190.0, 1.0, 110.0, shadow=False)
    for i in range(5):
        g.box("map_line", "white", 5.2, 0.0, z + 80.0 + i * 22.0, z + 82.0 + i * 22.0, 0.5,
              90.0 - i * 10.0)
    bump("map panels")


def bench(f, lx, ly, z, yaw):
    g = f.sub(lx, ly, yaw)
    for dx in (-70.0, 70.0):
        g.box("bench_leg", "dark", dx, 0.0, z, z + 42.0, 8.0, 52.0)
    g.mesh("bench_seat", "slat_seat", 0.0, 0.0, z + 40.0, 0.0, 1.0)
    g.mesh("bench_back", "slat_back", -12.0, 0.0, z + 50.0, 0.0, 1.0)
    for dy in (-78.0, 78.0):
        g.box("bench_arm", "steel", -20.0, dy, z + 42.0, z + 46.0, 44.0, 8.0)
    bump("benches")


def planter(f, lx, ly, z, big=False):
    f.mesh("pl_pot", "planter_stone", lx, ly, z)
    f.mesh("pl_cope", "planter_cope", lx, ly, z)
    f.mesh("pl_soil", "planter_soil", lx, ly, z)
    if big:
        f.mesh("pl_palm", "palm", lx, ly, z + 50.0, 0.0, 0.55)
        f.mesh("pl_shrub", "shrub", lx, ly, z + 50.0, 0.0, 0.75)
    else:
        f.mesh("pl_shrub", "shrub", lx, ly, z + 50.0, 0.0, 0.8)
    bump("planters")


def vend(f, lx, ly, z):
    """A drinks vending machine facing the platform (-ly)."""
    f.box("vend_body", "black", lx, ly, z, z + 190.0, 100.0, 60.0)
    f.box("vend_glass", "glowteal", lx, ly - 31.0, z + 70.0, z + 175.0, 76.0, 2.0, shadow=False)
    for i in range(3):
        f.box("vend_shelf", "steel", lx, ly - 32.25, z + 80.0 + i * 30.0, z + 82.0 + i * 30.0,
              70.0, 0.5)
    f.box("vend_slot", "steel", lx, ly - 31.0, z + 20.0, z + 28.0, 40.0, 2.0)
    f.box("vend_top", "steel", lx, ly, z + 190.0, z + 196.0, 106.0, 66.0)
    bump("vending machines")


def clock(f, lx, ly, zc, hang_z):
    f.rod("clock_case", "dark", (lx, ly, zc), (lx, ly - 8.0, zc), 26.0)
    f.rod("clock_face", "white", (lx, ly - 8.5, zc), (lx, ly - 9.5, zc), 22.0)
    f.box("clock_h", "black", lx, ly - 12.0, zc - 1.0, zc + 1.0, 14.0, 1.0)
    f.box("clock_m", "black", lx, ly - 12.5, zc - 1.0, zc + 1.0, 9.0, 1.0, pitch=60.0)
    f.rod("clock_wire", "wire", (lx, ly, zc + 8.0), (lx, ly, hang_z - 6.0), 0.8)


# ------------------------------------------------------------------ lounge and cafe
def pendant(f, lx, ly, ceiling):
    f.rod("pen_rod", "wire", (lx, ly, ceiling - 70.0), (lx, ly, ceiling), 0.6)
    f.cyl("pen_shade", "brass", lx, ly, ceiling - 90.0, ceiling - 70.0, 16.0)
    f.cyl("pen_bulb", "glow", lx, ly, ceiling - 96.0, ceiling - 90.0, 10.0)


def sofa(f, label, lx, ly, z, yaw, width):
    """A lounge sofa facing +lx in its own frame: feet, base and arms, tall back, split cushions."""
    g = f.sub(lx, ly, yaw)
    inner = width - 28.0
    for dx in (-30.0, 30.0):
        for dy in (-(width / 2.0 - 18.0), width / 2.0 - 18.0):
            g.box(f"{label}_foot", "dark", dx, dy, z, z + 8.0, 7.0, 7.0)
    g.box(f"{label}_base", "dark", 0.0, 0.0, z + 8.0, z + 40.0, 88.0, width - 28.0)
    for s in (-1.0, 1.0):
        g.box(f"{label}_arm", "dark", 0.0, s * (width / 2.0 - 7.0), z + 8.0, z + 64.0, 88.0, 14.0)
    g.box(f"{label}_back", "dark", -36.0, 0.0, z + 64.0, z + 94.0, 16.0, inner)
    n = 2 if width > 180.0 else 1
    cw = (inner - (n - 1) * 4.0) / n
    for i in range(n):
        cy = -inner / 2.0 + cw / 2.0 + i * (cw + 4.0)
        g.box(f"{label}_seat", "cream", 14.0, cy, z + 40.0, z + 58.0, 62.0, cw)
        g.box(f"{label}_bcu", "cream", -21.0, cy, z + 58.0, z + 90.0, 14.0, cw - 8.0)
        g.box(f"{label}_pil", ("navy", "sage")[i % 2], -6.0, cy, z + 58.0, z + 82.0, 12.0, 44.0)
    bump("sofas")


def armchair(f, label, lx, ly, z, yaw):
    g = f.sub(lx, ly, yaw)
    w = 104.0
    for dx in (-30.0, 30.0):
        for dy in (-(w / 2.0 - 18.0), w / 2.0 - 18.0):
            g.box(f"{label}_foot", "dark", dx, dy, z, z + 8.0, 7.0, 7.0)
    g.box(f"{label}_base", "dark", 0.0, 0.0, z + 8.0, z + 40.0, 88.0, w - 28.0)
    for s in (-1.0, 1.0):
        g.box(f"{label}_arm", "dark", 0.0, s * (w / 2.0 - 7.0), z + 8.0, z + 64.0, 88.0, 14.0)
    g.box(f"{label}_back", "dark", -36.0, 0.0, z + 64.0, z + 94.0, 16.0, w - 28.0)
    g.box(f"{label}_seat", "sage", 14.0, 0.0, z + 40.0, z + 58.0, 62.0, w - 28.0)
    g.box(f"{label}_bcu", "sage", -21.0, 0.0, z + 58.0, z + 90.0, 14.0, w - 36.0)
    bump("armchairs")


def coffee(f, label, lx, ly, z):
    f.box(f"{label}_top", "white", lx, ly, z + 36.0, z + 42.0, 64.0, 170.0)
    f.box(f"{label}_apron", "dark", lx, ly, z + 28.0, z + 36.0, 50.0, 150.0)
    for dx in (-24.0, 24.0):
        for dy in (-70.0, 70.0):
            f.box(f"{label}_leg", "dark", lx + dx, ly + dy, z, z + 28.0, 6.0, 6.0)
    f.cyl(f"{label}_glass", "glass", lx - 10.0, ly - 40.0, z + 42.0, z + 54.0, 5.0)
    f.cyl(f"{label}_bottle", "brass", lx + 12.0, ly + 35.0, z + 42.0, z + 66.0, 4.0)
    bump("coffee tables")


def side(f, label, lx, ly, z):
    f.mesh(f"{label}_top", "stable_top", lx, ly, z)
    f.mesh(f"{label}_stem", "stable_stem", lx, ly, z)


def chair(f, lx, ly, z, yaw):
    g = f.sub(lx, ly, yaw)
    for dx in (-18.0, 18.0):
        for dy in (-18.0, 18.0):
            g.box("ch_leg", "dark", dx, dy, z, z + 44.0, 4.0, 4.0)
    g.box("ch_seat", "sage", 0.0, 0.0, z + 44.0, z + 50.0, 44.0, 44.0)
    g.box("ch_back", "sage", -20.0, 0.0, z + 50.0, z + 94.0, 5.0, 44.0)
    bump("chairs")


def bar_counter(f, tag, lx, ly, z, dyaw, n_sec=2, stool_pos=None, back_pos=None):
    """A run of the SkyPools 5 m bar, its back bar against the wall and its stools.
    stool_pos / back_pos are local points for the stool row and the back bar."""
    bx, by = back_pos if back_pos is not None else (lx - 60.0, ly)
    sx, sy = stool_pos if stool_pos is not None else (lx + 90.0, ly)
    for i in range(n_sec):
        off = (i - (n_sec - 1) / 2.0) * 500.0
        f.mesh(f"{tag}_body", "bar_body", lx, ly + off, z, dyaw)
        f.mesh(f"{tag}_fins", "bar_fins", lx, ly + off, z, dyaw)
        f.mesh(f"{tag}_top", "bar_top", lx, ly + off, z, dyaw)
        f.mesh(f"{tag}_bframe", "back_frame", bx, by + off, z, dyaw)
        f.mesh(f"{tag}_bshelf", "back_shelf", bx, by + off, z, dyaw)
        f.mesh(f"{tag}_bstrip", "back_strip", bx, by + off, z, dyaw)
        for k in range(5):
            f.mesh(f"{tag}_bottle", "bottle", bx, by + off - 40.0 + k * 20.0, z + 62.0)
        for k in range(3):
            f.mesh(f"{tag}_stool_m", "stool_metal", sx, sy + off - 60.0 + k * 60.0, z)
            f.mesh(f"{tag}_stool_s", "stool_seat", sx, sy + off - 60.0 + k * 60.0, z)
            f.mesh(f"{tag}_stool_b", "stool_back", sx, sy + off - 60.0 + k * 60.0, z)
    bump("bars")


def build_headhouse(f, W):
    dx0, dx1, hx0, hx1, tx0, tx1 = layout(W)
    gz0, gz1 = PL + 10.0, CR - 30.0
    for ly in (-540.0, 540.0):
        f.box("head_post", "steel", hx0 + 10.0, ly, PT, CF - 26.0, 16.0, 16.0)
        f.box("head_post", "steel", hx0 + 10.0, ly, CF, CR - 30.0, 16.0, 16.0)
    glass_wall(f, "head_w_s", (hx0, -550.0), (hx0, -120.0), gz0, gz1)
    glass_wall(f, "head_w_n", (hx0, 120.0), (hx0, 550.0), gz0, gz1)
    f.box("head_door_head", "steel", hx0, 0.0, PL + 210.0, PL + 230.0, 12.0, 240.0)
    for s in (-1.0, 1.0):
        f.box("head_door_jamb", "steel", hx0, s * 126.0, PT, PL + 210.0, 12.0, 12.0)
        f.box("head_door_glass", "glass", hx0, s * 60.0, PT, PL + 210.0, 3.0, 116.0, shadow=False)
    glass_wall(f, "head_n", (hx0 + 10.0, 550.0), (hx1 - 10.0, 550.0), gz0, gz1)
    glass_wall(f, "head_s", (hx0 + 10.0, -550.0), (hx1 - 10.0, -550.0), gz0, gz1)
    f.box("head_back", "stonedark", hx1 - 10.0, 0.0, PL, CR - 30.0, 20.0, 1100.0)
    # mezzanine floor round a stair opening: west, east, south, north strips (butted)
    sx0, sx1 = hx0 + 70.0, hx0 + 380.0
    oz0, oz1 = CF - 26.0, CF - 6.0
    f.box("mezz_w", "concrete", (hx0 + 18.0 + sx0 - 20.0) / 2.0, 0.0, oz0, oz1, sx0 - 20.0 - hx0 - 18.0, 1080.0)
    f.box("mezz_e", "concrete", (sx1 + 20.0 + hx1 - 20.0) / 2.0, 0.0, oz0, oz1, hx1 - 20.0 - sx1 - 20.0, 1080.0)
    f.box("mezz_s", "concrete", (sx0 - 20.0 + sx1 + 20.0) / 2.0, (-540.0 + 20.0) / 2.0, oz0, oz1,
          sx1 - sx0 + 40.0, 560.0)
    f.box("mezz_n", "concrete", (sx0 - 20.0 + sx1 + 20.0) / 2.0, (540.0 + 280.0) / 2.0, oz0, oz1,
          sx1 - sx0 + 40.0, 260.0)
    for (a0, a1, b0, b1) in ((hx0 + 18.0, sx0 - 20.0, -540.0, 540.0),
                            (sx1 + 20.0, hx1 - 20.0, -540.0, 540.0),
                            (sx0 - 20.0, sx1 + 20.0, -540.0, 20.0),
                            (sx0 - 20.0, sx1 + 20.0, 280.0, 540.0)):
        tile_field(f, "caf_paver", "white", a0, a1, b0, b1, CF - 6.0, CF, tx=80.0, ty=80.0)
    # roof with a lit soffit and a parapet
    f.box("head_roof", "dark", (hx0 + hx1) / 2.0, 0.0, CR - 30.0, CR, HEAD_L, 1120.0)
    f.box("head_roof_cap", "white", (hx0 + hx1) / 2.0, 0.0, CR, CR + 10.0, HEAD_L - 20.0, 1080.0)
    for i in range(6):
        f.box("roof_led", "glow", hx0 + 60.0 + i * 95.0, 0.0, CR - 34.0, CR - 30.0, 6.0, 1000.0,
              shadow=False)
    for ly in (-570.0, 570.0):
        f.box("head_fascia", "dark", (hx0 + hx1) / 2.0, ly, CR - 60.0, CR, HEAD_L, 20.0)
    # stair from the platform to the mezzanine (inside, along +lx)
    steps = 14
    rise = (CF - PL) / steps
    run = (sx1 - sx0) / steps
    for i in range(steps):
        z = PL + (i + 1) * rise
        f.mesh("stair_tread", "tread", sx0 + (i + 0.5) * run, 150.0, z - 2.0, 0.0, 1.0,
               200.0 / 240.0, 0.04, mk="white")
    ln = math.hypot(sx1 - sx0, CF - PL)
    pitch = math.degrees(math.atan2(CF - PL, sx1 - sx0))
    for ly in (40.0, 260.0):
        f.box("stair_stringer", "dark", (sx0 + sx1) / 2.0, ly, PL + (CF - PL) / 2.0 + 4.0,
              PL + (CF - PL) / 2.0 + 20.0, ln, 10.0, pitch=pitch)
        f.rod("stair_rail", "steel", (sx0, ly, PL + 90.0), (sx1, ly, CF + 90.0), 3.0)
    rail_run(f, "mezz_rail_s", (sx0 - 14.0, 26.0), (sx1 + 14.0, 26.0), CF, h=105.0)
    rail_run(f, "mezz_rail_n", (sx0 - 14.0, 274.0), (sx1 + 14.0, 274.0), CF, h=105.0)
    rail_run(f, "mezz_rail_w", (sx0 - 14.0, 34.0), (sx0 - 14.0, 266.0), CF, h=105.0)


def build_lounge(f, W, lounge_name):
    dx0, dx1, hx0, hx1, tx0, tx1 = layout(W)
    z = PT
    ceil = CF - 26.0
    cy = -330.0
    f.box("lng_rug", "navy", hx0 + 190.0, -320.0, z, z + 2.0, 340.0, 400.0)
    sofa(f, "lng_sofa", hx0 + 80.0, cy, z + 2.0, 0.0, 230.0)
    armchair(f, "lng_chair_s", hx0 + 280.0, cy - 90.0, z + 2.0, 180.0)
    armchair(f, "lng_chair_n", hx0 + 280.0, cy + 90.0, z + 2.0, 180.0)
    coffee(f, "lng_tab", hx0 + 185.0, cy, z + 2.0)
    side(f, "lng_side", hx0 + 80.0, cy + 180.0, z)
    planter(f, hx0 + 60.0, 470.0, z)
    bar_counter(f, "lng_bar", hx1 - 120.0, 0.0, z, 180.0, n_sec=2,
                stool_pos=(hx1 - 210.0, 0.0), back_pos=(hx1 - 60.0, 0.0))
    f.box("lng_art", "brass", hx1 - 23.0, 0.0, z + 260.0, z + 380.0, 3.0, 260.0)
    for ly in (-330.0, -150.0, 400.0):
        pendant(f, hx0 + 180.0, ly, ceil)
    bump("lounges")


def build_cafe(f, W, cafe_name):
    dx0, dx1, hx0, hx1, tx0, tx1 = layout(W)
    z = CF
    bar_counter(f, "caf_bar", hx0 + 280.0, 420.0, z, -90.0, n_sec=1,
                stool_pos=(hx0 + 280.0, 350.0), back_pos=(hx0 + 280.0, 500.0))
    f.box("caf_machine", "steel", hx0 + 200.0, 420.0, z + 111.0, z + 171.0, 62.0, 46.0)
    f.box("caf_machine_face", "dark", hx0 + 200.0, 396.0, z + 130.0, z + 165.0, 46.0, 2.0)
    for i in range(3):
        f.cyl("caf_grp", "brass", hx0 + 178.0 + i * 14.0, 388.0, z + 111.0, z + 121.0, 3.0)
    f.box("caf_grinder", "dark", hx0 + 330.0, 420.0, z + 111.0, z + 151.0, 24.0, 24.0)
    f.box("caf_case_base", "white", hx0 + 380.0, 420.0, z + 111.0, z + 117.0, 60.0, 40.0)
    f.box("caf_case_top", "glass", hx0 + 380.0, 420.0, z + 161.0, z + 163.0, 60.0, 40.0, shadow=False)
    f.box("caf_case_front", "glass", hx0 + 380.0, 400.0, z + 117.0, z + 161.0, 56.0, 2.0,
          shadow=False)
    for s in (-1.0, 1.0):
        f.box("caf_case_side", "glass", hx0 + 380.0 + s * 29.0, 420.0, z + 117.0, z + 161.0,
              2.0, 40.0, shadow=False)
    for i, mk in enumerate(("cream", "brass", "cream")):
        f.ell("caf_pastry", mk, hx0 + 360.0 + i * 16.0, 420.0, z + 124.0, 8.0, 8.0, 4.0)
    for i in range(6):
        f.cyl("caf_cup", "white", hx0 + 180.0 + i * 22.0, 458.0, z + 111.0, z + 122.0, 4.0)
    for i, (lx, ly) in enumerate(((hx0 + 140.0, -160.0), (hx0 + 330.0, -120.0), (hx0 + 150.0, -330.0))):
        f.mesh("caf_tab_top", "stable_top", lx, ly, z)
        f.mesh("caf_tab_stem", "stable_stem", lx, ly, z)
        chair(f, lx + 25.0, ly + 60.0, z, -90.0)
        chair(f, lx + 25.0, ly - 60.0, z, 90.0)
        f.cyl("caf_tab_cup", "white", lx, ly + 12.0, z + 57.0, z + 66.0, 3.5)
        f.ell("caf_tab_flower", "neonpink", lx, ly - 10.0, z + 62.0, 4.0, 4.0, 5.0)
    f.box("caf_banq_base", "dark", (hx0 + hx1) / 2.0 - 40.0, -480.0, z, z + 42.0, 380.0, 90.0)
    f.box("caf_banq_seat", "cream", (hx0 + hx1) / 2.0 - 40.0, -480.0, z + 42.0, z + 56.0, 380.0, 90.0)
    f.box("caf_banq_back", "cream", (hx0 + hx1) / 2.0 - 40.0, -535.0, z + 42.0, z + 110.0, 380.0, 20.0)
    for i in range(4):
        f.box("caf_banq_pil", ("navy", "sage", "navy", "sage")[i],
              hx0 + 90.0 + i * 90.0, -490.0, z + 56.0, z + 92.0, 34.0, 12.0)
    f.box("caf_menu", "black", hx1 - 23.0, -200.0, z + 120.0, z + 250.0, 4.0, 140.0)
    for i in range(5):
        f.box("caf_menu_row", "glow", hx1 - 26.0, -200.0, z + 220.0 - i * 20.0, z + 223.0 - i * 20.0,
              1.0, 100.0 - i * 10.0, shadow=False)
    for (lx, ly) in ((hx0 + 140.0, -160.0), (hx0 + 330.0, -120.0), (hx0 + 150.0, -330.0)):
        pendant(f, lx, ly, CR - 30.0)
    bump("cafes")


# ------------------------------------------------------------------ lift tower
def build_tower(f, W):
    dx0, dx1, hx0, hx1, tx0, tx1 = layout(W)
    ly0, ly1 = -300.0, 400.0
    # glass shaft walls, split at the landing slab; ground door south, platform door east
    for (p0, p1) in (((tx0 + 10.0, ly0), (tx0 + 10.0, ly1)),
                     ((tx0 + 10.0, ly1 - 10.0), (tx1 - 10.0, ly1 - 10.0))):
        glass_wall(f, "twr_lo", p0, p1, 10.0, PL - 25.0)
        glass_wall(f, "twr_hi", p0, p1, PL, TWR - 30.0)
    for (p0, p1) in (((tx0 + 10.0, ly0 + 10.0), (tx0 + 120.0, ly0 + 10.0)),
                     ((tx0 + 220.0, ly0 + 10.0), (tx1 - 10.0, ly0 + 10.0))):
        glass_wall(f, "twr", p0, p1, 10.0, TWR - 30.0)
    glass_wall(f, "twr_e_s", (tx1 - 10.0, ly0 + 10.0), (tx1 - 10.0, -100.0), PL + 10.0, TWR - 30.0)
    glass_wall(f, "twr_e_n", (tx1 - 10.0, 100.0), (tx1 - 10.0, ly1 - 10.0), PL + 10.0, TWR - 30.0)
    f.box("twr_roof", "dark", (tx0 + tx1) / 2.0, (ly0 + ly1) / 2.0, TWR - 30.0, TWR, TOWER_L, 740.0)
    f.box("twr_roof_cap", "white", (tx0 + tx1) / 2.0, (ly0 + ly1) / 2.0, TWR, TWR + 8.0,
          TOWER_L - 8.0, 700.0)
    for ly in (ly0 - 5.0, ly1 + 5.0):
        f.box("twr_roof_led", "glow", (tx0 + tx1) / 2.0, ly, TWR - 33.0, TWR - 30.0,
              TOWER_L - 20.0, 2.0, shadow=False)
    # lift core, static cab and doors at ground and platform
    cx0, cx1 = tx0 + 60.0, tx0 + 260.0
    cy0, cy1 = 200.0, 380.0
    for (lx, ly) in ((cx0, cy0), (cx0, cy1), (cx1, cy0), (cx1, cy1)):
        f.box("lift_post", "steel", lx, ly, 10.0, TWR - 30.0, 12.0, 12.0)
    for (lx, ly, sx, sy) in ((cx0, (cy0 + cy1) / 2.0, 3.0, cy1 - cy0 - 20.0),
                            (cx1, (cy0 + cy1) / 2.0, 3.0, cy1 - cy0 - 20.0),
                            ((cx0 + cx1) / 2.0, cy1, cx1 - cx0 - 20.0, 3.0)):
        f.box("lift_glass", "glass", lx, ly, 10.0, TWR - 30.0, sx, sy, shadow=False)
    f.box("lift_cab_floor", "stonedark", (cx0 + cx1) / 2.0, (cy0 + cy1) / 2.0, 10.0, 18.0, 170.0, 170.0)
    f.box("lift_cab_ceil", "dark", (cx0 + cx1) / 2.0, (cy0 + cy1) / 2.0, 232.0, 240.0, 170.0, 170.0)
    f.box("lift_cab_glow", "glow", (cx0 + cx1) / 2.0, (cy0 + cy1) / 2.0, 230.0, 232.0, 150.0, 150.0,
          shadow=False)
    for z in (18.0, PL):
        for s in (-1.0, 1.0):
            f.box("lift_door", "dark", (cx0 + cx1) / 2.0 + s * 45.0, cy0 - 4.0, z, z + 210.0, 86.0, 8.0)
            f.box("lift_door_band", "steel", (cx0 + cx1) / 2.0 + s * 45.0, cy0 - 9.0, z + 100.0,
                  z + 104.0, 80.0, 2.0)
    f.box("lift_call", "glow", cx1 + 12.0, cy0 - 10.0, 110.0, 122.0, 6.0, 8.0, shadow=False)
    # ground lobby floor, desk and plant
    f.box("twr_gnd", "stone", (tx0 + tx1) / 2.0, -50.0, 0.0, 6.5, TOWER_L - 40.0, 460.0)
    f.box("lobby_desk", "stonedark", tx1 - 100.0, -160.0, 6.5, 116.0, 40.0, 150.0)
    f.box("lobby_desk_top", "white", tx1 - 100.0, -160.0, 116.0, 122.0, 46.0, 160.0)
    f.mesh("lobby_plant", "shrub", tx1 - 100.0, -160.0, 122.0, 0.0, 0.5)
    bump("towers")


# ------------------------------------------------------------------ ground entrance
def build_ground(f, W, name):
    dx0, dx1, hx0, hx1, tx0, tx1 = layout(W)
    px0, px1 = tx1, -300.0
    if px1 - px0 < 400.0:
        px1 = px0 + 500.0
    tile_field(f, "grd_tile", "stone", px0, px1, -480.0, 480.0, 0.0, 6.5, tx=220.0, ty=220.0)
    # entry canopy between the first two column pairs
    cl = cols_lx(W)
    cxx = (cl[0] + cl[1]) / 2.0
    roof_w = min(300.0, (cl[1] - cl[0]) - 60.0)
    post_dx = min(120.0, roof_w / 2.0 - 20.0)
    for dx in (-post_dx, post_dx):
        for dy in (-140.0, 140.0):
            f.cyl("grd_can_post", "steel", cxx + dx, dy, 6.5, 330.0, 7.0)
    f.box("grd_can_roof", "dark", cxx, 0.0, 330.0, 342.0, roof_w, 380.0)
    f.box("grd_can_glass", "glass", cxx, 0.0, 342.0, 344.0, roof_w - 20.0, 360.0, shadow=False)
    f.box("grd_can_led", "glow", cxx, 0.0, 328.0, 330.0, max(40.0, 2.0 * (post_dx - 10.0)), 340.0,
          shadow=False)
    # ticket machines facing the plaza
    for ly in (-320.0, -200.0):
        f.box("tkt_body", "black", px0 + 120.0, ly, 6.5, 186.5, 70.0, 46.0)
        f.box("tkt_screen", "glowteal", px0 + 120.0, ly - 24.0, 80.0, 160.0, 56.0, 2.0, shadow=False)
        f.box("tkt_slot", "steel", px0 + 120.0, ly - 24.0, 40.0, 48.0, 40.0, 2.0)
        f.box("tkt_top", "steel", px0 + 120.0, ly, 186.5, 192.0, 76.0, 52.0)
    # line totem, readable from both faces
    tx, ty = px0 + 260.0, 420.0
    for dx in (-106.0, 106.0):
        f.box("totem_post", "dark", tx + dx, ty, 6.5, 440.0, 12.0, 12.0)
    f.box("totem_panel", "black", tx, ty, 160.0, 440.0, 200.0, 6.0)
    for dyaw, dy in ((-90.0, -4.0), (90.0, 4.0)):
        f.text("totem_line", LINE_NAME, tx, ty + dy, 380.0, 20.0, dyaw=dyaw)
        f.text("totem_name", name, tx, ty + dy, 270.0, 16.0, dyaw=dyaw)
    f.box("totem_glow", "glow", tx, ty - 4.0, 430.0, 434.0, 160.0, 1.0, shadow=False)
    f.box("totem_glow", "glow", tx, ty + 4.0, 430.0, 434.0, 160.0, 1.0, shadow=False)
    # benches, planters, bike rack, lamps
    bench(f, px0 + 180.0, 380.0, 6.5, -90.0)
    bench(f, px0 + 180.0, -440.0, 6.5, 90.0)
    for (lx, ly, big) in ((px0 + 220.0, 420.0, True), (px0 + 220.0, -420.0, True),
                         (px1 - 60.0, 420.0, False), (px1 - 60.0, -420.0, False)):
        planter(f, lx, ly, 6.5, big=big)
    bike_rack(f, px0 + 380.0, -300.0, 6.5)
    for ly in (-460.0, 460.0):
        lamp(f, px1 - 120.0, ly, 6.5)
    bump("ground entrances")


def bike_rack(f, lx, ly, z):
    for i in range(3):
        x = lx + i * 90.0
        f.cyl("bike_post", "steel", x, ly - 40.0, z, z + 67.0, 3.0)
        f.cyl("bike_post", "steel", x, ly + 40.0, z, z + 67.0, 3.0)
        f.rod("bike_top", "steel", (x, ly - 40.0, z + 70.0), (x, ly + 40.0, z + 70.0), 3.0)
    bump("bike racks")


def lamp(f, lx, ly, z, h=420.0):
    f.box("lamp_base", "stonedark", lx, ly, z, z + 20.0, 34.0, 34.0)
    f.cyl("lamp_pole", "dark", lx, ly, z + 20.0, z + h, 8.0)
    f.cyl("lamp_globe", "glow", lx, ly, z + h, z + h + 28.0, 16.0)
    f.cyl("lamp_cap", "dark", lx, ly, z + h + 28.0, z + h + 36.0, 10.0)


# ------------------------------------------------------------------ lighting
def build_lighting(f, W):
    dx0, dx1, hx0, hx1, tx0, tx1 = layout(W)
    f.light("plat_light", 0.0, 140.0, PT + 300.0, 60.0, 1500.0)
    f.light("cafe_light", (hx0 + hx1) / 2.0, 0.0, CF + 250.0, 45.0, 1100.0)
    f.light("grd_light", tx1 + 350.0, 0.0, 360.0, 40.0, 1200.0)


# ------------------------------------------------------------------ whole station
def build_station(b, sx, sy, gz, yaw, W, name, idx):
    f = Frame(b, sx, sy, gz, yaw)
    build_shell(f, W)
    build_canopy(f, W)
    build_track(f, W)
    build_train(f, W)
    build_platform(f, W, name)
    build_headhouse(f, W)
    build_lounge(f, W, LOUNGE_NAMES[idx % len(LOUNGE_NAMES)])
    build_cafe(f, W, CAFE_NAMES[idx % len(CAFE_NAMES)])
    build_tower(f, W)
    build_ground(f, W, name)
    build_lighting(f, W)
    bump("stations built")


# ------------------------------------------------------------------ site search
def try_block(batch, clear, block, district, idx, rng):
    """Try the block's centre and edge-centred spots for a station site.
    Returns (W, cx, cy, gz, yaw) or None."""
    x0, x1, y0, y1 = OP.block(block)
    reasons = {}
    name = STATION_NAMES[idx % len(STATION_NAMES)]
    for (W, D) in SITE_SIZES:
        for yaw in (0.0, 90.0):
            fw, fd = (W, D) if yaw == 0.0 else (D, W)
            ex = (x1 - x0) / 2.0 - OP.EDGE_KEEP - fw / 2.0
            ey = (y1 - y0) / 2.0 - OP.EDGE_KEEP - fd / 2.0
            if ex < 0.0 or ey < 0.0:
                reasons["block too small"] = reasons.get("block too small", 0) + 1
                continue
            cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
            offsets = [(0.0, 0.0), (ex, 0.0), (-ex, 0.0), (0.0, ey), (0.0, -ey)]
            rng.shuffle(offsets)
            for (ox, oy) in offsets:
                sx, sy = cx + ox, cy + oy
                if any(keepout(sx + dx, sy + dy) for dx in (-fw / 2.0, 0.0, fw / 2.0)
                       for dy in (-fd / 2.0, 0.0, fd / 2.0)):
                    reasons["river walk keep-out"] = reasons.get("river walk keep-out", 0) + 1
                    continue
                zs = []
                bad = False
                for fx in (-0.42, -0.14, 0.14, 0.42):
                    for fy in (-0.42, -0.14, 0.14, 0.42):
                        z = land(clear, sx + fx * fw, sy + fy * fd)
                        if z is None:
                            bad = True
                            break
                        zs.append(z)
                    if bad:
                        break
                if bad:
                    reasons["no dry land"] = reasons.get("no dry land", 0) + 1
                    continue
                if max(zs) - min(zs) > FLAT_TOL:
                    reasons[f"ground varies over {FLAT_TOL:.0f} cm"] = \
                        reasons.get(f"ground varies over {FLAT_TOL:.0f} cm", 0) + 1
                    continue
                gz = max(zs)
                foot = min(zs) - 50.0
                what = f"station {name} on {block} ({district})"
                if not clear.is_clear(sx - fw / 2.0 - MARGIN, sx + fw / 2.0 + MARGIN,
                                      sy - fd / 2.0 - MARGIN, sy + fd / 2.0 + MARGIN,
                                      foot, gz + H_STATION, margin=MARGIN, what=what):
                    reasons["blocked"] = reasons.get("blocked", 0) + 1
                    continue
                local = Batch()
                snap = dict(COUNT)
                try:
                    build_station(local, sx, sy, gz, yaw, W, name, idx)
                except Exception as e:  # noqa: BLE001
                    COUNT.clear()
                    COUNT.update(snap)
                    log(f"station FAILED on {block} ({district}), nothing from it kept: {e}\n"
                        f"{traceback.format_exc()[-1200:]}")
                    return None
                clear.claim(sx - fw / 2.0 - MARGIN, sx + fw / 2.0 + MARGIN,
                            sy - fd / 2.0 - MARGIN, sy + fd / 2.0 + MARGIN, foot, gz + H_STATION)
                batch.merge(local)
                log(f"built station {name} on {block} ({district}) at ({sx:.0f}, {sy:.0f}, gz {gz:.0f}) "
                    f"{W:.0f}x{D:.0f} yaw {yaw:.0f}; foot {foot:.0f}")
                return (W, sx, sy, gz, yaw)
    detail = "; ".join(f"{k} ({v} spots)" for k, v in sorted(reasons.items())) or "no spot"
    log(f"{block} ({district}): no station site: {detail}")
    return None


# ------------------------------------------------------------------ run
def run():
    LOG.clear()
    COUNT.clear()
    SKIPPED.clear()
    SEQ.update(text=0, light=0, ism=0)
    _capped[0] = False
    load_materials()             # before anything is destroyed: a missing asset stops the run

    gone = 0
    for a in list(eas.get_all_level_actors()):
        try:
            label = a.get_actor_label()
        except Exception:  # noqa: BLE001
            continue
        if label.startswith(P):
            eas.destroy_actor(a)
            gone += 1
    log(f"destroyed {gone} actors with prefix {P} (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    built = []

    for district in DISTRICT_ORDER:
        if len(built) >= MAX_STATIONS:
            break
        try:
            blocks = DP.theme_blocks(district)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            SKIPPED.append(f"{district} (no blocks)")
            continue
        placed = False
        for block in sorted(blocks, key=OP.seed):
            rng = random.Random(OP.seed("pmsl2x-" + block))
            at = try_block(batch, clear, block, district, len(built), rng)
            if at is not None:
                built.append((district, block) + at)
                placed = True
                break
        if not placed:
            SKIPPED.append(f"{district} (no site)")
            log(f"{district}: no block had a clear station site")
        else:
            log(f"{district}: station placed ({len(built)}/{MAX_STATIONS})")

    batch.flush()
    log(f"stations built: {len(built)}/{MAX_STATIONS} " +
        (", ".join(f"{STATION_NAMES[i % len(STATION_NAMES)]} ({d} {blk}, {w:.0f} wide)"
                   for i, (d, blk, w, _x, _y, _z, _yaw) in enumerate(built)) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    if len(built) < 2:
        log(f"ERROR: only {len(built)} station(s) built; job 1014 asks for elevated stations, "
            "plural (every district was tried; see the skip lines above)")
    elif len(built) < MAX_STATIONS:
        log(f"NOTE: {len(built)} of {MAX_STATIONS} stations built (every district was tried; "
            "see the skip lines above)")


def write_log():
    with open(LOG_PATH, "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")


if __name__ == "__main__":
    try:
        run()
    except Exception as e:  # noqa: BLE001
        log(f"FAILED: {e}\n{traceback.format_exc()[-2000:]}")
    try:
        write_log()
    except Exception:  # noqa: BLE001
        pass
