"""par_sports_bars_big_screens: sports bars with huge screen walls, stadium-style booths and open patios
(job 969 of the office swarm).

SWARM.md job row 969, word for word:
"| 969 | `par_sports_bars_big_screens` | Sports bars: huge screen walls, stadium-style booths and an open
patio | `psbbsx_` | `City/Paradise/SportsBarsBigScreens` |  | open |"

Governing text (SWARM.md's paradise layers, e.g. "Passes on 825-917 and paradise layer 11 (918-958,
Dec 14)" and every layer above it; the rules that bind every paradise hangout):
add-only; own prefix and folder; `city_clear.Clearance` before every piece; stand on
`clear.ground(x, y)`; skip and log where that finds nothing; invented names; no people; no real
brands; no browns on furniture; never Ryan's tower; clear of every earlier job's pieces. Every
RULES.md rule holds. No final pass.

Ryan (Dec 13, top of SWARM.md): "We need to remember this needs to be utopia. Tons of places to hang
out like clubs, bars, pubs, lounges rooftop views (like Athens!) ... all loaded with places to hang
out and enjoy the ambiance of that place while talking to others. This is a virtual world!"

What it builds (label prefix psbbsx_, folder City/Paradise/SportsBarsBigScreens):
Four sports bars, one per district - the Sports Quarter (ring 2), the Strip, the Lagoon Resort
(ring 3) and Uptown - each found at run time with `Clearance` and skipped (logged) when its district
has no clear, flat, dry spot. Each bar is a 24 m x 16 m paver deck carrying:
- a glass-fronted sports hall at the back: dark walls with brass trims, a full-height glass front
  with mullions and double doors, a lit marquee band, a lit name blade on the roof, roof plant,
  flag poles and a warm roof-line glow;
- inside: a back bar with lit shelves and bottle rows, three wall screens, a long stone bar with
  stools and pendant lamps, two high tables;
- a huge 9 m x 5.6 m screen wall on the patio (dark bezel, lit face, warm top strip, speaker pods);
- three stadium-style booth rows on stepped tiers facing the screen (padded benches, dividers,
  stone suite tables, drinks, brass nosings, side stairs and a back rail);
- a patio service counter with stools and a lit menu board, two round dining tables with umbrellas
  and chairs, a lounge set, a fire pit with chairs, round planters, festoon poles with sagging
  spans, a lit name sign and warm shadowless point lights.
Every piece is an engine basic shape with an existing project material, instanced (one actor per
part); no asset is created, changed or deleted, and nothing outside the psbbsx_ prefix is touched.
Placement is clearance-driven: candidate centres are swept through each district's blocks, the
first clear flat dry spot per district is built and claimed, and a district with no room logs
that and ends cleanly.

Run in the live editor (PC session only):
    py "Scripts/par_sports_bars_big_screens.py"
Log: par_sports_bars_big_screens.txt next to this script. Safe to re-run: it destroys every
psbbsx_ actor first, then builds again.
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
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

P = "psbbsx_"
FOLDER = "City/Paradise/SportsBarsBigScreens"
SWARM_MD = os.path.join(HERE, "..", "Jobs", "SWARM.md")
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"

SF = "/Game/City/Storefronts/"
SFM = SF + "MI/"
LX = "/Game/City/StreetLife/"
SG = "/Game/City/Signage/"

# Existing materials only, first choice first. Every path was checked against unreal/Content on this
# branch. A key with no loadable path stops the run before anything is destroyed (RULES.md item 8).
MATS = {
    "pave": [LX + "M_Lifex_PaverField"],
    "inlay": [LX + "M_Lifex_PaverBorder"],
    "stone": [SFM + "MI_SF_Stone"],
    "pale": [SFM + "MI_SF_PaleStone"],
    "black": [SFM + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel"],
    "brass": [SFM + "MI_SF_BrassGold", SF + "M_SF_BrassGold"],
    "glass": [SFM + "MI_SF_Glass", SF + "M_SF_Glass"],
    "screen": [SG + "M_SGN_GlowCool"],
    "warm": [SG + "M_SGN_GlowWarm"],
    "bulb": [LX + "M_Lifex_BulbWarm"],
    "amber": [LX + "M_Lifex_BulbAmber"],
    "wire": [LX + "M_Lifex_Wire"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "soil": [LX + "M_Lifex_Soil"],
    "fabric": ["/Game/Materials/Lobby/M_Lobby_SofaGrey"],
    "fabric2": ["/Game/Floors89/V2/M_F89V2_FabricGrey"],
    "cream": [LX + "M_Lifex_UmbCream"],
    "navy": [LX + "M_Lifex_UmbNavy"],
    "table": [LX + "M_Lifex_TableTop"],
    "lantern": ["/Game/City/RealBuildings/M_RB_Lantern"],
    "bottle": [SFM + "MI_SF_Bottle", SF + "M_SF_Bottle"],
    "flower_w": [LX + "M_Lifex_FlowerWhite"],
    "flower_r": [LX + "M_Lifex_FlowerRed"],
}
TEXT_NEON = SF + "M_SF_TextNeon"
TEXT_PLAIN = SF + "M_SF_Text"

# One bar per district, in the order they are tried. The row names no spot, so the bar is a
# paradise hangout that goes where each district has room (clearance decides, never a guess).
ZONES = [
    ("sports", "THE FINAL WHISTLE", "the Sports Quarter"),
    ("strip", "ODDS & ENDS", "the Strip"),
    ("resort", "THE SANDBAR", "the Lagoon Resort"),
    ("uptown", "CHUKKER & CHALK", "Uptown"),
]

# Venue measurements (cm). Local frame: lx forward (the way the bar faces), ly left, z up from the deck top.
DECK_W, DECK_D = 2400.0, 1600.0      # 24 m x 16 m deck
CLEAR_TOP = 850.0                    # clearance volume above the deck top (name blade 620, flags 780)
FLAT_TOL = 30.0                      # max ground height spread under one deck
BLD_X0 = -1200.0                    # the sports hall's back wall
BLD_Y = 750.0                       # hall half width
MAX_LIGHTS = 12

LOG = []
COUNT = {}
SKIPPED = []
PLACES = []
M = {}
PREFIX_JOB = {}     # other jobs' label prefixes -> job id, read from SWARM.md at run time
SEQ = {"text": 0, "light": 0}
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only. A key with nothing loadable stops the run before anything is destroyed."""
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
    for path in (SHRUB, CUBE, CYL, SPHERE):
        if unreal.load_asset(path) is None:
            raise RuntimeError(f"missing mesh (should be on main): {path}")
    log(f"materials: {len(M)} existing assets loaded, none created")


def read_prefix_jobs():
    """Other jobs' label prefixes from SWARM.md's job table, so a blocked spot logs which job is in
    the way. Never fails the run: an empty map just means plainer skip logs."""
    try:
        with open(SWARM_MD, encoding="utf-8") as fh:
            for line in fh:
                parts = [c.strip() for c in line.strip().split("|")]
                if len(parts) < 6 or not parts[1].strip().isdigit():
                    continue
                job_id, prefix = parts[2].strip("`"), parts[4].strip("`")
                if prefix and prefix not in (P, "none"):
                    PREFIX_JOB[prefix] = job_id
        log(f"prefix map: {len(PREFIX_JOB)} other job prefixes read from SWARM.md")
    except Exception as e:  # noqa: BLE001
        log(f"prefix map unread ({e}); skip logs will name blockers without job ids")


def job_of(label):
    """The owning job id for a blocking actor label, if its prefix is in the map."""
    for prefix, job_id in PREFIX_JOB.items():
        if label.startswith(prefix):
            return job_id
    return ""


# ------------------------------------------------------------------ instancing
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mats, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent)."""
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
    for i, m_ in enumerate(mats):
        if m_ is not None:
            comp.set_material(i, m_)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM
    for _m in comp.get_materials():   # flag ISM use on the base material, or Map Check warns
        if _m is not None:
            base = _m.get_base_material() if hasattr(_m, "get_base_material") else None
            if base is not None and base.get_path_name() not in _flagged:
                _flagged.add(base.get_path_name())
                try:
                    mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
                except Exception as e:  # noqa: BLE001
                    log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)   # one actor per (part, material): the label carries both
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("glow_", "bulb_", "glass_", "screen_", "neon_", "wire_", "candle_", "coals_",
             "bottle_", "goblet_", "flower_", "menu_", "lamp_")


class Batch:
    """Queues instances by (part label, mesh, material key or None, shadow); flush makes one ISM
    actor per queue. A None material keeps the mesh's own materials (e.g. the shrub). Sizes in cm."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t, shadow):
        if mk is not None and mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk, shadow), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0),
                  shadow and not label.startswith(NO_SHADOW))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None, shadow=True):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0),
                  shadow and not label.startswith(NO_SHADOW))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, shadow=True):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0),
                  shadow and not label.startswith(NO_SHADOW))

    def mesh(self, label, mk, path, x, y, z, yaw=0.0, s=1.0, sz=None, shadow=True):
        self._put(label, path, mk, xform(x, y, z, yaw, 0.0, 0.0, s, s, s if sz is None else sz), shadow)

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
        for (label, mesh, mk, shadow), ts in sorted(self.q.items(), key=lambda kv: (kv[0][0], kv[0][1])):
            ism_actor(f"{label}_{mk or 'own'}_{mesh.rsplit('/', 1)[-1]}", mesh, [M[mk]] if mk else [], ts,
                      shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


_text_mat = [None]


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (its front is local +x)."""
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
    if _text_mat[0] is None:
        _text_mat[0] = unreal.load_asset(TEXT_NEON) or unreal.load_asset(TEXT_PLAIN)
        if _text_mat[0] is None:
            log("  text materials missing: signs use the default text material")
    if _text_mat[0] is not None:
        c.set_editor_property("text_material", _text_mat[0])
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    SEQ["text"] += 1
    a.set_actor_label(P + f"{label}_{SEQ['text']}")
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if COUNT.get("lights", 0) >= MAX_LIGHTS:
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
    SEQ["light"] += 1
    a.set_actor_label(P + f"{label}_{SEQ['light']}")
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward, ly left, z up from oz (the deck top)."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        """A frame at a local spot, turned yaw degrees more."""
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll,
                   shadow)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None, shadow=True):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry, shadow)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0, shadow=True):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw, shadow)

    def mesh(self, label, mk, path, lx, ly, zc, yaw=0.0, s=1.0, shadow=True):
        x, y = self.world(lx, ly)
        self.b.mesh(label, mk, path, x, y, self.oz + zc, self.yaw + yaw, s, shadow=shadow)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)


# ------------------------------------------------------------------ kit: seating
def chair_set(f, lx, ly, yaw):
    """A dining chair on four legs with a padded back, facing its own +x after yaw."""
    cf = f.sub(lx, ly, yaw)
    cf.box("chair_seat", "fabric2", 0, 0, 44, 49, 42, 42)
    cf.box("chair_seat_edge", "black", 0, 0, 42, 45, 46, 46)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            cf.box("chair_leg", "black", sx * 18, sy * 18, 0, 44, 3, 3)
    for sy in (-1.0, 1.0):
        cf.box("chair_backpost", "black", -20, sy * 17, 44, 92, 4, 4)
    cf.box("chair_back", "fabric2", -21, 0, 54, 88, 3, 34)
    cf.box("chair_backrail", "black", -22, 0, 90, 94, 6, 40)
    bump("chairs")


def stool_set(f, lx, ly, fabric="fabric", h=74.0):
    """A backless bar stool: round padded seat, slim leg, foot disc."""
    f.cyl("stool_seat", fabric, lx, ly, h - 8.0, h, 19.0)
    f.cyl("stool_leg", "black", lx, ly, 2.0, h - 8.0, 2.5)
    f.cyl("stool_foot", "black", lx, ly, 0.0, 4.0, 14.0)
    bump("stools")


def table_set(f, lx, ly, yaw, rng, umbrella=None):
    """A round stone dining table with a candle, a bottle and goblets, four chairs facing it, and
    (optionally) a market umbrella through its centre."""
    tf = f.sub(lx, ly, yaw)
    tf.cyl("dining_top", "table", 0, 0, 72, 77, 55)
    tf.cyl("dining_top_edge", "black", 0, 0, 69, 72, 52)
    tf.cyl("dining_pedestal", "black", 0, 0, 2, 73, 8)
    tf.cyl("dining_foot", "black", 0, 0, 0, 4, 28)
    tf.cyl("candle_dish", "black", 16, 12, 77, 79, 6)
    tf.cyl("candle", "amber", 16, 12, 79, 86, 3.2)
    tf.cyl("bottle_body", "bottle", -16, -14, 77, 98, 4.2)
    tf.cyl("bottle_neck", "bottle", -16, -14, 98, 104, 1.6)
    tf.cyl("goblet", "glass", 8, -26, 77, 88, 3.4)
    tf.cyl("goblet", "glass", -4, 26, 77, 88, 3.4)
    tf.box("menu_stand", "black", -8, 6, 77, 79, 12, 9)
    tf.box("menu_card", "cream", -8, 6, 79, 88, 11, 7, pitch=-9.0)
    for a in (45.0, 135.0, 225.0, 315.0):
        aa = a + rng.uniform(-6, 6)
        cx, cy = rel(0, 0, aa, 96, 0)
        chair_set(tf, cx, cy, aa + 180.0)
    if umbrella:
        tf.cyl("umb_pole", "black", 0, 0, 77, 262, 2.6)
        tf.ell("umb_canopy", umbrella, 0, 0, 238, 150, 150, 26)
        tf.cyl("umb_finial", "brass", 0, 0, 260, 272, 2.2)
    bump("dining tables")


def sofa_set(f, lx, ly, yaw, arm=False):
    """A lounge sofa (or armchair) facing +x: base, cushions, back, arms, top roll and legs."""
    sf = f.sub(lx, ly, yaw)
    hw = 52.0 if arm else 100.0
    sf.box("sofa_base", "fabric", 0, 0, 10, 42, 80, hw * 2)
    sf.box("sofa_cushion", "fabric2", 0, 0, 42, 52, 76, hw * 2 - 10)
    sf.box("sofa_back", "fabric", -46, 0, 10, 96, 18, hw * 2)
    sf.box("sofa_backcushion", "fabric2", -33, 0, 52, 88, 14, hw * 2 - 16, pitch=-8.0)
    for sy in (-1.0, 1.0):
        sf.box("sofa_arm", "fabric", 0, sy * (hw - 4), 10, 68, 76, 8)
    sf.box("sofa_toproll", "fabric", -46, 0, 96, 104, 22, hw * 2)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            sf.cyl("sofa_leg", "black", sx * 30, sy * (hw - 14), 0, 10, 4)
    bump("armchairs" if arm else "sofas")


def coffee_set(f, lx, ly, yaw):
    tf = f.sub(lx, ly, yaw)
    tf.box("coffee_top", "table", 0, 0, 38, 43, 120, 70)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            tf.box("coffee_leg", "black", sx * 52, sy * 28, 0, 38, 3, 3)
    tf.box("coffee_shelf", "black", 0, 0, 12, 15, 108, 58)
    tf.cyl("goblet", "glass", 20, 12, 43, 54, 3.4)
    bump("coffee tables")


def lounge_set(f, lx, ly, yaw):
    """A sofa facing +x, a coffee table in front, and two armchairs turned in at the table."""
    lf = f.sub(lx, ly, yaw)
    sofa_set(lf, 0, 0, 0)
    coffee_set(lf, 118, 0, 0)
    sofa_set(lf, 118, 145, -90.0, arm=True)
    sofa_set(lf, 118, -145, 90.0, arm=True)
    bump("lounge sets")


# ------------------------------------------------------------------ kit: bar and screens
def screen_wall(f, lx, ly, yaw, W, H, z0=0.0):
    """A freestanding big-screen wall: dark posts on feet, black back box, stepped bezel frame,
    lit face with video-wall seams, warm top strip, a lit ticker and two speaker pods. Local +x is
    the viewing side; z0 lifts it (the entrance walks under it)."""
    sf = f.sub(lx, ly, yaw)
    zt = z0 + H
    for sy in (-(W / 2 - 40), W / 2 - 40):
        sf.box("screen_post", "black", 0, sy, -2, zt + 10, 32, 32)
        sf.cyl("screen_foot", "black", 0, sy, 0, 5, 30)
    sf.box("screen_back", "black", -7, 0, z0 - 14, zt + 14, 14, W + 28)
    sf.box("screen_bezel_l", "black", 6, -(W / 2 - 6), z0 - 8, zt - 2, 12, 12)
    sf.box("screen_bezel_r", "black", 6, W / 2 - 6, z0 - 8, zt - 2, 12, 12)
    sf.box("screen_bezel_b", "black", 6, 0, z0 - 8, z0 + 2, 12, W - 12)
    sf.box("screen_bezel_t", "black", 6, 0, zt - 2, zt + 8, 12, W - 12)
    sf.box("screen_face", "screen", 10.25, 0, z0 + 2, zt - 2, 2.5, W - 24, shadow=False)
    for gy in range(-3, 4):       # video-wall panel joints, just proud of the lit face
        sf.box("screen_seam", "black", 12.0, gy * (W - 24) / 7.0, z0 + 2, zt - 2, 1.0, 1.5)
    for gz in (1, 2):
        zz = z0 + 2 + gz * (H - 4) / 3.0
        sf.box("screen_seam_h", "black", 12.0, 0, zz, zz + 1.5, 1.0, W - 24)
    sf.box("glow_screen_top", "warm", 12.5, 0, zt + 9, zt + 13, 3, W - 40, shadow=False)
    sf.box("screen_ticker", "black", 2, 0, zt + 10, zt + 30, 10, W - 40)
    sf.box("glow_ticker", "warm", 7.5, 0, zt + 15, zt + 25, 1.0, W - 60, shadow=False)
    for sy in (-1.0, 1.0):
        sf.box("screen_speaker", "black", -2, sy * (W / 2 + 14), z0 + 300, zt - 40, 22, 28)
        sf.box("screen_speaker_grill", "steel", 10, sy * (W / 2 + 14), z0 + 310, zt - 50, 1.5, 22)
    bump("big screens")


def back_bar(f):
    """Inside the hall: the back bar on the back wall, lit shelves, bottle rows, three wall screens."""
    f.box("backbar_panel", "black", -1184, 0, 2, 252, 12, 1240)
    f.box("glow_backbar", "warm", -1177, 0, 12, 246, 2, 1200, shadow=False)
    for sz in (60.0, 120.0, 180.0):
        f.box("backbar_shelf", "steel", -1164, 0, sz, sz + 4, 24, 1200)
        for i in range(20):
            by = -570.0 + i * 60.0
            h = 12.0 + (i % 5) * 3.0
            f.cyl("bottle_row", "bottle", -1160, by, sz + 4, sz + 4 + h, 3.2, shadow=False)
    for cy in (-400.0, 0.0, 400.0):
        f.box("screen_bezel", "black", -1173, cy, 200, 330, 6, 220)
        f.box("screen_face_small", "screen", -1169.5, cy, 210, 320, 1.5, 200, shadow=False)
    for jy in (-250.0, 250.0):
        f.box("jersey_frame", "brass", -1188, jy, 345, 455, 2, 150)
        f.box("jersey_cloth", "navy" if jy > 0 else "cream", -1186.5, jy, 352, 448, 1, 136, shadow=False)
    # dartboard on the back wall between the screens
    f.box("dart_surround", "black", -1189, -600, 265, 335, 2, 70)
    f.ell("dart_ring", "brass", -1186.5, -600, 300, 1.5, 33, 33, shadow=False)
    f.ell("dart_board", "black", -1185.8, -600, 300, 1.2, 30, 30, shadow=False)
    f.ell("dart_centre", "flower_r", -1184.9, -600, 300, 0.8, 3.5, 3.5, shadow=False)
    bump("back bars")


def hall_bar(f):
    """Inside the hall: the long stone bar, its top and brass kick, seven stools and pendant lamps."""
    f.box("bar_counter", "black", -1025, 0, 2, 104, 70, 1040)
    f.box("bar_top", "pale", -1025, 0, 104, 112, 90, 1070)
    f.box("bar_kick", "brass", -988, 0, 2, 14, 5, 1020)
    f.box("bar_glow", "warm", -988, 0, 90, 93, 2, 1000, shadow=False)
    for i in range(7):
        stool_set(f, -962, -420 + i * 140, ("fabric", "fabric2", "cream")[i % 3])
    for py in (-300.0, 0.0, 300.0):
        f.cyl("pendant_rod", "black", -1025, py, 250, 470, 1.0)
        f.cyl("pendant_shade", "black", -1025, py, 236, 250, 16)
        f.ell("bulb_pendant", "bulb", -1025, py, 230, 5, 5, 5, shadow=False)
    for sy in (-1.0, 1.0):
        f.cyl("hightable_top", "table", -850, sy * 450, 100, 105, 38)
        f.cyl("hightable_leg", "black", -850, sy * 450, 2, 100, 6)
        for dy in (-1.0, 1.0):
            stool_set(f, -850, sy * 450 + dy * 68, "fabric2", h=66)
    bump("hall bars")


def service_counter(f):
    """On the patio against the hall front: a stone serving counter, three stools, a lit menu board."""
    f.box("serve_body", "stone", -580, -470, 0, 102, 60, 300)
    f.box("serve_top", "pale", -580, -470, 102, 110, 80, 330)
    f.box("serve_panel", "black", -547, -470, 30, 94, 3, 280)
    f.box("serve_rail", "brass", -545, -470, 22, 26, 5, 260)
    for sy in (-1.0, 1.0):
        f.box("serve_bracket", "brass", -548, -470 + sy * 90, 23, 25, 8, 3)
    for i in range(3):
        stool_set(f, -515, -560 + i * 90, "fabric2", h=78)
    for sy in (-1.0, 1.0):
        f.box("menu_post", "black", -550, -470 + sy * 120, 110, 380, 4, 4)
    f.box("menu_board", "black", -547, -470, 270, 370, 4, 260)
    f.box("menu_face", "warm", -544.5, -470, 276, 364, 0.5, 248, shadow=False)
    f.text("menu_title", "GAME DAY MENU", -542, -470, 320, 8, (255, 240, 210))
    # beer tap tower on the counter top
    f.box("tap_base", "brass", -580, -470, 110, 114, 20, 180)
    for i in range(4):
        ty = -530.0 + i * 40.0
        f.cyl("tap_body", "steel", -580, ty, 114, 132, 2.5)
        f.box("tap_handle", "black", -580, ty, 132, 144, 8, 3)
        f.box("tap_spout", "steel", -577, ty, 118, 121, 8, 2)
    bump("service counters")


def stadium_row(f, bx, base_z, fabric):
    """One stadium-style booth row facing -x (the big screen): padded bench, dividers, a stone suite
    table with drinks, a brass foot rail and an under-seat glow."""
    f.box("bench_base", "black", bx, 0, base_z - 1, base_z + 40, 60, 860)
    for (y0, y1) in ((-428.0, -148.0), (-144.0, 144.0), (148.0, 428.0)):
        f.box("bench_cushion", fabric, bx, (y0 + y1) / 2.0, base_z + 40, base_z + 50, 60, y1 - y0)
    f.box("bench_back", "fabric", bx + 38, 0, base_z + 40, base_z + 120, 16, 860)
    f.box("bench_backcap", "brass", bx + 38, 0, base_z + 118, base_z + 124, 20, 864)
    f.box("bench_glow", "warm", bx + 30.5, 0, base_z + 6, base_z + 9, 1.0, 830, shadow=False)
    for py in (-430.0, -146.0, 146.0, 430.0):
        f.box("booth_divider", "black", bx - 5, py, base_z + 40, base_z + 140, 86, 6)
        f.box("booth_divider_cap", "brass", bx - 5, py, base_z + 138, base_z + 142, 90, 8)
    f.box("suite_table", "pale", bx - 70, 0, base_z + 66, base_z + 72, 60, 840)
    for py in (-300.0, 0.0, 300.0):
        f.cyl("suite_leg", "black", bx - 70, py, base_z - 1, base_z + 66, 6)
    f.box("suite_footrail", "brass", bx - 45, 0, base_z + 18, base_z + 22, 3, 840)
    for py in (-360.0, -240.0, -120.0, 120.0, 240.0, 360.0):
        f.cyl("goblet_suite", "glass", bx - 66, py, base_z + 72, base_z + 83, 3.2, shadow=False)
    for py in (-300.0, 300.0):
        f.cyl("candle_suite", "amber", bx - 74, py, base_z + 72, base_z + 79, 3.0, shadow=False)
    bump("stadium booth rows")


def tier(f, x0, x1, top_z):
    """A stepped tier platform with a brass nosing and a warm LED strip under its front lip."""
    f.box("tier_platform", "stone", (x0 + x1) / 2.0, 0, -1, top_z, x1 - x0, 940)
    f.box("tier_nosing", "brass", x0 + 1.5, 0, top_z - 1, top_z + 2, 5, 940)
    f.box("tier_glow", "warm", x0 - 2, 0, top_z - 8, top_z - 5, 1.5, 900, shadow=False)
    bump("tiers")


def tiers(f):
    """Three stadium rows on stepped tiers facing the big screen, with side stairs and a back rail."""
    row_x = (40.0, 240.0, 440.0)
    row_z = (0.0, 45.0, 90.0)
    tier(f, 140.0, 340.0, 45.0)
    tier(f, 340.0, 540.0, 90.0)
    for i, (bx, bz) in enumerate(zip(row_x, row_z)):
        stadium_row(f, bx, bz, ("fabric", "fabric2", "navy")[i % 3])
    for sy in (-1.0, 1.0):
        for i in range(4):
            f.box("tier_step", "stone", 165.0 + i * 50.0, sy * 540.0, -1, 22.5 * (i + 1), 50, 120)
    for py in (-470.0, 0.0, 470.0):
        f.box("back_rail_post", "black", 535.0, py, 90.0, 194.0, 6, 6)
    f.box("back_rail", "brass", 535.0, 0, 194.0, 200.0, 5, 940)
    f.box("back_rail_glass", "glass", 535.0, 0, 130.0, 194.0, 1.0, 920, shadow=False)
    bump("stadium tiers")


# ------------------------------------------------------------------ kit: dressing
def planter_set(f, lx, ly, rng, kind="square"):
    """A round stone planter with a hollow lip, soil, a clipped shrub and flowers."""
    pf = f.sub(lx, ly, 0.0)
    if kind == "square":
        pf.box("planter_body", "planter", 0, 0, -1, 52, 90, 90)
        pf.box("planter_rim_n", "planter", 0, 43, 50, 58, 104, 10)
        pf.box("planter_rim_s", "planter", 0, -43, 50, 58, 104, 10)
        pf.box("planter_rim_e", "planter", 43, 0, 50, 58, 10, 76)
        pf.box("planter_rim_w", "planter", -43, 0, 50, 58, 10, 76)
        pf.box("planter_soil", "soil", 0, 0, 50, 56, 78, 78)
        pf.mesh("planter_shrub", None, SHRUB, 0, 0, 54, yaw=rng.uniform(0, 360), s=1.0)
        for (sx, sy, sz) in ((24, 20, 92), (-20, 14, 96), (6, -26, 94)):
            pf.ell("flower_w", "flower_w", sx, sy, sz, 7, 7, 6, shadow=False)
        for (sx, sy, sz) in ((-24, -16, 90), (20, -14, 96)):
            pf.ell("flower_r", "flower_r", sx, sy, sz, 7, 7, 6, shadow=False)
    else:
        pf.box("planter_body", "planter", 0, 0, -1, 48, 70, 240)
        pf.box("planter_rim_n", "planter", 0, 115, 46, 54, 84, 10)
        pf.box("planter_rim_s", "planter", 0, -115, 46, 54, 84, 10)
        pf.box("planter_rim_e", "planter", 37, 0, 46, 54, 10, 220)
        pf.box("planter_rim_w", "planter", -37, 0, 46, 54, 10, 220)
        pf.box("planter_soil", "soil", 0, 0, 46, 52, 58, 214)
        for yy in (-80.0, -26.0, 28.0, 82.0):
            pf.mesh("planter_shrub", None, SHRUB, 0, yy, 50, yaw=rng.uniform(0, 360), s=0.8)
    bump("planters")


def fire_pit(f, lx, ly):
    """A stone fire pit with ash, glowing coals, a grate and four chairs facing it."""
    pf = f.sub(lx, ly, 0.0)
    pf.cyl("firepit_wall", "stone", 0, 0, 0, 42, 58)
    pf.cyl("firepit_ash", "black", 0, 0, 32, 42.6, 46)
    for (x, y, z) in ((0, 0, 44), (16, 10, 43), (-14, 12, 43), (10, -16, 44), (-16, -10, 44)):
        pf.ell("coals_glow", "amber", x, y, z, 11, 8, 4, shadow=False)
    for yy in (-22.0, 0.0, 22.0):
        pf.box("firepit_grate", "black", 0, yy, 47, 50, 84, 3)
    for a in (0.0, 90.0, 180.0, 270.0):
        cx, cy = rel(0, 0, a, 128, 0)
        chair_set(pf, cx, cy, a + 180.0)
    bump("fire pits")


def festoon_post(f, lx, ly):
    """A slim dark pole with a glowing finial bulb; returns its top as (lx, ly, z)."""
    f.cyl("festoon_pole", "black", lx, ly, 0, 360, 4.5)
    f.cyl("festoon_collar", "brass", lx, ly, 356, 364, 6.0)
    f.ell("bulb_finial", "bulb", lx, ly, 370, 6, 6, 7, shadow=False)
    bump("festoon posts")
    return lx, ly, 366.0


def festoon(b, f, a, c, sag=80.0, step=110.0):
    """A sagging festoon span between two local points (lx, ly, z): wire segments and warm bulbs."""
    ln = math.hypot(c[0] - a[0], c[1] - a[1])
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / float(n)
        pts.append((a[0] + (c[0] - a[0]) * t, a[1] + (c[1] - a[1]) * t,
                    a[2] + (c[2] - a[2]) * t - sag * 4.0 * t * (1.0 - t)))
    for p0, p1 in zip(pts, pts[1:]):
        wx0, wy0 = f.world(p0[0], p0[1])
        wx1, wy1 = f.world(p1[0], p1[1])
        dx, dy, dz = wx1 - wx0, wy1 - wy0, p1[2] - p0[2]
        hz = math.hypot(dx, dy)
        if hz < 1e-6:
            continue
        b.box("wire_span", "wire", (wx0 + wx1) / 2.0, (wy0 + wy1) / 2.0, f.oz + (p0[2] + p1[2]) / 2.0,
              math.hypot(hz, dz), 1.2, 1.2, yaw=math.degrees(math.atan2(dy, dx)),
              pitch=-math.degrees(math.atan2(dz, hz)), shadow=False)
    for p in pts[1:-1]:
        wx, wy = f.world(p[0], p[1])
        b.cyl("bulb_holder", "black", wx, wy, f.oz + p[2] - 6.0, f.oz + p[2], 1.2, shadow=False)
        b.ell("bulb_globe", "bulb", wx, wy, f.oz + p[2] - 14.0, 4.0, 4.0, 5.5, shadow=False)
    bump("festoon spans")


def name_sign(f, lx, ly, yaw, name):
    """A freestanding lit name sign: two dark posts, a black board with a brass edge and warm text."""
    sf = f.sub(lx, ly, yaw)
    for sy in (-1.0, 1.0):
        sf.box("signpost_post", "black", -4, sy * 140, 0, 148, 8, 8)
        sf.cyl("signpost_foot", "black", -4, sy * 140, 0, 4, 12)
    sf.box("signpost_crossbar", "black", -4, 0, 140, 150, 8, 288)
    sf.box("sign_board", "black", 0, 0, 148, 204, 8, 400)
    sf.box("sign_brass", "brass", 5.0, 0, 148, 155, 2, 400)
    sf.text("sign_name", name, 7.0, 0, 176, 16, (255, 232, 196))
    bump("name signs")


# ------------------------------------------------------------------ the sports bar
def deck(f, min_under, entry_drop):
    """The venue's own paver deck: a stone base from under the lowest ground, an inset paver field,
    a kerb ring with an entry gap, and entry steps down to the ground."""
    f.box("deck_base", "stone", 0, 0, min_under, -1.5, DECK_W, DECK_D)
    f.box("deck_pave", "pave", 0, 345.0, -1.5, 0.0, DECK_W - 120.0, 790.0)
    f.box("deck_pave", "pave", 0, -345.0, -1.5, 0.0, DECK_W - 120.0, 790.0)
    f.box("deck_inlay", "inlay", 0, 0, -1.5, 0.0, DECK_W - 120.0, 100.0, shadow=False)
    f.box("deck_kerb", "stone", 0, DECK_D / 2.0 - 30.0, -1.5, 0.0, DECK_W, 60.0)
    f.box("deck_kerb", "stone", 0, -(DECK_D / 2.0 - 30.0), -1.5, 0.0, DECK_W, 60.0)
    f.box("deck_kerb", "stone", -(DECK_W / 2.0 - 30.0), 0, -1.5, 0.0, 60.0, DECK_D - 120.0)
    for sy in (-1.0, 1.0):
        f.box("deck_kerb", "stone", DECK_W / 2.0 - 30.0, sy * 510.0, -1.5, 0.0, 60.0, 580.0)
    if entry_drop > 4.0:
        n = max(1, min(3, int(math.ceil(entry_drop / 16.0))))
        rise = entry_drop / (n + 1.0)
        for i in range(1, n + 1):
            f.box("entry_step", "stone", DECK_W / 2.0 + (i - 0.5) * 45.0, 0, -entry_drop - 2.0,
                  -i * rise, 45.0, 360.0)
    bump("decks")


def hall(f, name):
    """The glass-fronted sports hall: walls, glass front split round the doors, the marquee band
    with the lit name, roof with fascia, parapet, roof plant, flag poles and the roof name blade."""
    f.box("hall_back", "black", BLD_X0 + 5, 0, -2, 470, 10, 2 * BLD_Y)
    for sy in (-1.0, 1.0):
        f.box("hall_side", "black", -905, sy * (BLD_Y - 5), -2, 470, 570, 10)
    f.box("hall_floor", "pave", -908, 0, -2, 2, 564, 2 * BLD_Y - 20)
    f.box("hall_kick", "brass", -626.5, 0, 0, 26, 5, 2 * BLD_Y - 20)
    # glass front, split round the double doors (no glass shares the doors' volume)
    f.box("hall_glass", "glass", -628, 425, 26, 382, 4, 630, shadow=False)
    f.box("hall_glass", "glass", -628, -425, 26, 382, 4, 630, shadow=False)
    f.box("hall_glass", "glass", -628, 0, 250, 382, 4, 220, shadow=False)
    for my in range(-675, 676, 150):
        if abs(my) < 130:
            continue
        f.box("hall_mullion", "black", -628, float(my), 0, 380, 12, 10)
        f.box("hall_mullion_cap", "brass", -628, float(my), 380, 388, 14, 14)
    f.box("hall_header", "black", -628, 0, 388, 400, 12, 2 * BLD_Y)
    for sy in (-1.0, 1.0):
        f.box("door_leaf", "glass", -628, sy * 54, 0, 250, 4, 100, shadow=False)
        f.box("door_frame", "black", -628, sy * 110, 0, 258, 10, 8)
        f.box("door_rail", "brass", -622, sy * 54, 96, 112, 5, 90)
        f.cyl("door_pull", "steel", -618.5, sy * 32, 90, 150, 1.8)
    f.box("door_sill", "stone", -605, 0, -2, 3, 30, 260)
    # marquee band under the roof overhang, its glow strips and name just proud of its face
    f.box("marquee", "black", -620, 0, 400, 470, 20, 2 * BLD_Y - 20)
    f.box("glow_marquee_t", "warm", -607, 0, 460, 464, 2, 2 * BLD_Y - 20, shadow=False)
    f.box("glow_marquee_b", "warm", -607, 0, 404, 408, 2, 2 * BLD_Y - 20, shadow=False)
    f.text("hall_name", name, -605, 0, 434, 26, (255, 238, 210))
    # roof
    f.box("hall_roof", "black", -910, 0, 470, 486, 610, 2 * BLD_Y + 30)
    f.box("hall_fascia", "brass", -605, 0, 470, 490, 6, 2 * BLD_Y + 30)
    for sy in (-1.0, 1.0):
        f.box("roof_parapet", "black", -910, sy * 760, 486, 512, 610, 10)
    f.box("roof_parapet", "black", -1210, 0, 486, 512, 10, 2 * BLD_Y - 10)
    for (ax, ay) in ((-1100.0, -450.0), (-950.0, 480.0)):
        f.box("roof_ac", "steel", ax, ay, 486, 530, 140, 90)
        f.cyl("roof_fan", "black", ax, ay, 530, 534, 25)
    f.box("roof_hatch", "black", -1150, 300, 486, 516, 80, 80)
    for sy in (-1.0, 1.0):
        f.cyl("flag_pole", "steel", -680, sy * 730, 486, 780, 3)
        f.box("flag_cloth", "navy" if sy > 0 else "cream", -677, sy * 730, 720, 776, 60, 3)
    # name blade
    for sy in (-1.0, 1.0):
        f.cyl("blade_post", "black", -655, sy * 500, 486, 548, 4)
    f.box("name_blade", "black", -655, 0, 540, 620, 10, 1400)
    f.box("glow_blade_under", "warm", -649, 0, 542, 546, 2, 1380, shadow=False)
    f.box("glow_blade_front", "warm", -648.5, 0, 552, 612, 1.0, 1360, shadow=False)
    f.box("glow_blade_back", "warm", -661.5, 0, 552, 612, 1.0, 1360, shadow=False)
    f.text("blade_name_f", name, -646, 0, 582, 30, (255, 244, 225))
    f.text("blade_name_b", name, -664, 0, 582, 30, (255, 244, 225), yaw=180.0)
    bump("sports halls")


def roof_light(f):
    """A thin warm strip washing the marquee from the roof fascia (emissive, no light cost)."""
    f.box("glow_eave", "warm", -602, 0, 466, 470, 1.5, 2 * BLD_Y - 40, shadow=False)


def patio(f, name, rng):
    """The open patio east of the tiers: dining tables with umbrellas, a lounge set, a fire pit,
    planters, festoon poles and spans, and the freestanding name sign."""
    table_set(f, 780, 420, 8.0, rng, umbrella="cream")
    table_set(f, 780, -60, -6.0, rng, umbrella="navy")
    lounge_set(f, 1080, 300, 180.0)
    fire_pit(f, 1000, -420)
    for (px, py) in ((1150.0, 700.0), (1150.0, -720.0), (600.0, 700.0), (600.0, -700.0)):
        planter_set(f, px, py, rng, "square")
    planter_set(f, -560, 680, rng, "long")
    planter_set(f, -560, -680, rng, "long")
    name_sign(f, 1170, -480, 0.0, name)
    posts = [festoon_post(f, 1140, 780), festoon_post(f, 1140, -780),
             festoon_post(f, 560, 780), festoon_post(f, 560, -780)]
    festoon(f.b, f, posts[0], posts[1], sag=80)
    festoon(f.b, f, posts[2], posts[3], sag=80)
    festoon(f.b, f, posts[2], posts[0], sag=60)
    festoon(f.b, f, posts[1], posts[3], sag=60)
    festoon(f.b, f, posts[0], (-600.0, 700.0, 488.0), sag=110)
    festoon(f.b, f, posts[1], (-600.0, -700.0, 488.0), sag=110)
    for (lx, ly) in ((1180.0, 260.0), (1180.0, -120.0)):
        f.cyl("lantern_pole", "black", lx, ly, 0, 300, 4.0)
        f.cyl("lantern_glass", "lantern", lx, ly, 300, 344, 12.0)
        f.cyl("lantern_cap", "black", lx, ly, 344, 352, 15.0)
        f.ell("bulb_lantern", "bulb", lx, ly, 322, 6, 6, 6, shadow=False)
    bump("patios")


def build_bar(f, name, rng):
    """The whole sports bar on its deck frame (deck top at f.oz)."""
    hall(f, name)
    roof_light(f)
    back_bar(f)
    hall_bar(f)
    service_counter(f)
    screen_wall(f, -480, 0, 0.0, 900, 560, z0=220.0)
    tiers(f)
    patio(f, name, rng)
    f.light("hall_warm", -900, 0, 280, 220, 900)
    f.light("tiers_spot", -260, 0, 340, 200, 1000, rgb=(235, 240, 255))
    f.light("patio_warm", 780, 120, 300, 220, 1100)
    bump("sports bars")


# ------------------------------------------------------------------ siting
def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def front_yaw(cx, cy, tx, ty):
    """The way a venue at (cx, cy) faces the district centre: 0 east, 90 north, 180 west, -90 south."""
    dx, dy = tx - cx, ty - cy
    if abs(dx) >= abs(dy):
        return 0.0 if dx > 0 else 180.0
    return 90.0 if dy > 0 else -90.0


def in_block(x0, x1, y0, y1, block, keep=40.0):
    bx0, bx1, by0, by1 = OP.block(block)
    return x0 >= bx0 + keep and x1 <= bx1 - keep and y0 >= by0 + keep and y1 <= by1 - keep


def district_bounds(blocks):
    rs = [OP.block(bl) for bl in blocks]
    return (min(r[0] for r in rs), max(r[1] for r in rs), min(r[2] for r in rs), max(r[3] for r in rs))


def try_site(b, clear, wx, wy, yaw, block, what, name, rng):
    """One venue at (wx, wy) turned yaw when its ground is dry and flat enough, the footprint sits
    inside its block, and Clearance says the whole footprint plus the entry is clear. Returns True
    when placed. The deck top is the highest sampled ground + 2 cm; the base closes the low side."""
    zs = []
    entry = None
    for ox, oy in ((0.0, 0.0), (-(DECK_W / 2 - 200), -(DECK_D / 2 - 200)),
                   (DECK_W / 2 - 200, -(DECK_D / 2 - 200)), (DECK_W / 2 - 200, DECK_D / 2 - 200),
                   (-(DECK_W / 2 - 200), DECK_D / 2 - 200), (DECK_W / 2 + 100, 0.0)):
        x, y = rel(wx, wy, yaw, ox, oy)
        z = clear.ground(x, y)
        if z is None:
            log(f"skip {what}: no ground at ({x:.0f},{y:.0f})")
            SKIPPED.append(what)
            return False
        if abs(z - DP.WATER_Z) <= 5.0:
            log(f"skip {what}: water under ({x:.0f},{y:.0f})")
            SKIPPED.append(what)
            return False
        if ox == DECK_W / 2 + 100 and oy == 0.0:
            entry = z
        zs.append(z)
    span = max(zs) - min(zs)
    if span > FLAT_TOL:
        log(f"skip {what}: ground varies {span:.0f} cm over {FLAT_TOL:.0f}")
        SKIPPED.append(what)
        return False
    zt = max(zs) + 2.0
    if entry is None:      # the entry sample is the last one; this only guards a future reorder
        entry = min(zs)
    x0, x1, y0, y1 = rect_bounds(wx, wy, DECK_W + 320.0, DECK_D + 320.0, yaw)
    if not in_block(*rect_bounds(wx, wy, DECK_W, DECK_D, yaw), block):
        log(f"skip {what}: footprint leaves block {block}")
        SKIPPED.append(what)
        return False
    if not clear.is_clear(x0, x1, y0, y1, min(zs) - 10.0, zt + CLEAR_TOP, margin=0.0, what=what):
        SKIPPED.append(what)
        return False
    local = Batch()
    snap = dict(COUNT)
    try:
        f = Frame(local, wx, wy, zt, yaw)
        deck(f, min(zs) - 4.0 - zt, zt - entry)
        build_bar(f, name, rng)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"FAILED building {what}, nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        SKIPPED.append(what)
        return False
    clear.claim(x0, x1, y0, y1, min(zs) - 10.0, zt + CLEAR_TOP)
    b.merge(local)
    PLACES.append(f"'{name}' on {block} at ({wx:.0f}, {wy:.0f}) yaw {yaw:.0f} deck z {zt:.0f}")
    log(f"placed '{name}' on {block} at ({wx:.0f}, {wy:.0f}) yaw {yaw:.0f}, ground {min(zs):.0f}..{zt - 2:.0f}")
    bump("places")
    return True


def candidates(block):
    """Fixed candidate centres in a block, in the order they are tried (centre first, then rings)."""
    bx0, bx1, by0, by1 = OP.block(block)
    cx, cy = (bx0 + bx1) / 2.0, (by0 + by1) / 2.0
    offs = [(0.0, 0.0), (1800.0, 0.0), (-1800.0, 0.0), (0.0, 1800.0), (0.0, -1800.0),
            (1800.0, 1800.0), (-1800.0, -1800.0), (1800.0, -1800.0), (-1800.0, 1800.0),
            (2400.0, 0.0), (-2400.0, 0.0), (0.0, 2400.0), (0.0, -2400.0)]
    return [(cx + ox, cy + oy) for ox, oy in offs]


# ------------------------------------------------------------------ run
def run():
    load_materials()   # before anything is destroyed: a missing material stops the run with the old build intact
    read_prefix_jobs()
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    for key, name, where in ZONES:
        blocks = DP.theme_blocks(key)
        x0, x1, y0, y1 = district_bounds(blocks)
        tx, ty = DP.DISTRICTS[key]["centre"]
        log(f"{where}: {len(blocks)} blocks, bounds ({x0:.0f},{x1:.0f},{y0:.0f},{y1:.0f}), centre ({tx:.0f},{ty:.0f})")
        placed = False
        for block in sorted(blocks, key=OP.seed):
            if placed:
                break
            rng = random.Random(OP.seed(block) + 969)
            for wx, wy in candidates(block):
                yaw = front_yaw(wx, wy, tx, ty)
                if try_site(batch, clear, wx, wy, yaw, block, f"sports bar '{name}' on {block} at ({wx:.0f},{wy:.0f})",
                            name, rng):
                    placed = True
                    break
        if not placed:
            SKIPPED.append(f"{name} ({where}: nothing fitted)")
            log(f"skip '{name}': no clear flat spot in {where}; that district is left as built")
    batch.flush()
    log("places: " + ("; ".join(PLACES) if PLACES else "none"))
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())) or "nothing"))
    log("skipped: " + ("; ".join(SKIPPED[:40]) or "none") + f" ({len(SKIPPED)} total)")
    log(f"clearance: {clear.skipped} spots not clear")


def write_log():
    with open(LOG_PATH, "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-2000:]}")
try:
    write_log()
except Exception:  # noqa: BLE001
    pass
