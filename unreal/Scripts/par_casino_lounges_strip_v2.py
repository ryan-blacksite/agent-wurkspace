"""par_casino_lounges_strip_v2 (job 1067): Strip casino lounges on the boulevard frontages.

SWARM.md job table row 1067, word for word:
"| 1067 | `par_casino_lounges_strip_v2` | Strip casino lounges (requeued): glittering casino halls with tables,
a center bar and chandeliers (Vegas) | `pcls2x_` | `City/Paradise/CasinoLoungesStrip2` |  | open |"

The governing text (RULES.md and SWARM.md, Dec 11-14; quoted where it binds):
- RULES.md, "City build-out rules (Dec 11, jobs 24-33)": "Additions only. Never replace, move, hide or delete anything
  already built..." "The only actors you destroy are your own prefix's, at the start of your run." "Check every spot
  first. Import `unreal/Scripts/city_clear.py`, make one `Clearance(own_prefix=P, log=log)` at the start, and call
  `is_clear(...)` before you place each piece (or each group). If it isn't clear, skip it and log what was in the way.
  After you place something big, `claim(...)` its box. Stand things on `clear.ground(x, y)`, never on a guessed height."
  "Stay in your job's places..." "Scripts only, one shared checkout... Don't add big files... build from engine shapes
  and the existing materials."
- RULES.md, "Two rules, then build" (Ryan, Dec 14): "we don't need very much in terms of guardrails for the city. We
  just want to build the motherfucker out." Rule 1: never delete or rename a file. Rule 2: never change or destroy
  anything that isn't yours; spawn and change only actors whose label starts with your job's prefix.
- SWARM.md top (Dec 13, Ryan): "We need to remember this needs to be utopia. Tons of places to hang out like clubs,
  bars, pubs, lounges..." So this job adds glittering places to gather and talk; it never tears anything out.
- SWARM.md, "Wave 2" layer rules: additions only, never save, destroy only your own prefix, `Clearance(own_prefix=...)`,
  no people, no real brands, invented names.

Where it builds: the Strip's boulevard frontages from `out_south.py` (job 36), the same bands
`par_karaoke_lounges.py` (job 558) builds on: S4/north side facing the boulevard and S5/south side facing it,
clear of the avenue junctions. Up to three casino halls: two on the north frontage (one swept west to east,
one east to west so they land apart) and one on the south frontage. `Clearance` keeps every hall off other
jobs' pieces (including the karaoke lounges); a group with no clear stretch is skipped and logged.

What it builds (label prefix pcls2x_, folder City/Paradise/CasinoLoungesStrip2; engine shapes and existing
materials only, no new assets, nothing hidden, nothing removed except its own prefix):
- Up to three casino hall pavilions of one chain design (different invented name and neon colour each):
  GILT HORIZON, VELVET COMET (north frontage), LUCKY MERIDIAN (south frontage).
- Each hall is a 30 m glass-fronted pavilion on a stone deck with a kerb ring, gold inlay, an entry ramp,
  a rope queue, string lights, lantern posts and planted corners.
- Shell: dark walls with brass pilasters and sconce glow strips, full-height glass front with mullion fins
  and double doors, a gold marquee band with neon trim, a roof slab with a brass fascia and a lit name blade.
- Inside: four felt gaming tables with brass rims, chip stacks, cards and stools; a roulette wheel; a row of
  slot cabinets with glowing screens along the back wall; a freestanding center bar with a bottle tower,
  a hanging glow ring and stools all round; a cashier cage with a brass grille at the east end; navy carpet
  runners with brass borders; beamed ceiling with downlight dots; three crystal chandeliers (brass rods,
  glowing drums, bulb drops).
- Every text is an invented name or a generic word (CASHIER, BAR): no real brand, no person.
- Repeated parts are instanced: one InstancedStaticMeshComponent actor per part, mesh and material. The few
  real point lights cast no shadows; bulbs, glow strips, screens and window panels are emissive materials.

Run in the live editor (PC session only, after job 36 out_south):
    py "Scripts/par_casino_lounges_strip_v2.py"
Log: par_casino_lounges_strip_v2.txt next to this script. Safe to re-run: it destroys every pcls2x_ actor first.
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
import district_plan as DP  # noqa: E402

P = "pcls2x_"
FOLDER = "City/Paradise/CasinoLoungesStrip2"
SWARM_MD = os.path.join(HERE, "..", "Jobs", "SWARM.md")
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"

SF = "/Game/City/Storefronts/"
SFM = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
# Existing materials only, first choice first. Every path mirrors par_karaoke_lounges.py (job 558),
# proven on main. A key with no loadable path stops the run before anything is destroyed
# (RULES.md checklist item 8).
MATS = {
    "glass": [SF + "M_SF_Glass"],
    "black": [SFM + "MI_SF_BlackMetal", SF + "M_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel"],
    "brass": [SF + "M_SF_BrassGold"],
    "bottle": [SF + "M_SF_Bottle"],
    "warmstrip": [SF + "M_SF_WarmStrip"],
    "bulb": [LX + "M_Lifex_BulbWarm"],
    "wire": [LX + "M_Lifex_Wire"],
    "pave": [LX + "M_Lifex_PaverField"],
    "inlay": [LX + "M_Lifex_PaverBorder"],
    "stone": ["/Game/City/Plazas/M_PLZ_Stone"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "soil": [LX + "M_Lifex_Soil"],
    "fabric_a": [LX + "M_Lifex_UmbCream"],
    "fabric_b": [LX + "M_Lifex_UmbNavy"],
    "fabric_c": [LX + "M_Lifex_UmbSage"],
    "neon_teal": [SF + "M_SF_NeonCyan"],
    "neon_pink": [SF + "M_SF_NeonPink"],
    "neon_amber": [SF + "M_SF_NeonAmber"],
}
TEXT_NEON = "/Game/City/Storefronts/M_SF_TextNeon"
TEXT_PLAIN = "/Game/City/Storefronts/M_SF_Text"

# One hall per group at most (name, neon key, table felt). Names are invented and collide
# with no Strip, karaoke, hangout or paradise name on main.
LOUNGES = [
    ("strip_n_w", "GILT HORIZON", "neon_amber", "fabric_c"),
    ("strip_n_e", "VELVET COMET", "neon_pink", "fabric_b"),
    ("strip_s", "LUCKY MERIDIAN", "neon_teal", "fabric_c"),
]

BLDG_L, BLDG_D = 3000.0, 1200.0   # hall: 30 m along the frontage, 12 m deep
DECK_L = 3400.0                    # deck length along the frontage
DECK_BACK = 400.0                  # deck behind the hall back wall
DECK_FRONT = 900.0                 # deep forecourt (rope queue, lanterns, planting)
CLEAR_TOP = 700.0                  # footprint checked from the ground up to this height
STRIP_FLAT = 80.0                  # max ground spread under a deck (plinth lots)
WATER_TOL = 5.0
JUNCTION_KEEP = 2200.0             # halls keep this clear of the Strip's avenue junctions
MAX_LIGHTS = 12

# Strip avenue bands (city_plan avenues carried south across S4/S5): halls keep
# JUNCTION_KEEP clear of each in x.
AVENUES_X = [(-19330.0, -16330.0), (-31330.0, -28330.0), (-43330.0, -40330.0),
             (-55330.0, -52330.0)]
# Strip sweep ranges in x: arena D blocks and theater B-S5 excluded, avenue junctions
# (AVENUES_X, JUNCTION_KEEP edge-to-edge from the 3400 cm deck) and the grid edge cut out.
STRIP_N_RANGES = [(-12780.0, -8740.0), (-24780.0, -22880.0), (-36780.0, -34880.0)]
STRIP_S_RANGES = [(-12780.0, -8740.0), (-36780.0, -34880.0)]
STRIP_N_Y, STRIP_S_Y = -45800.0, -50200.0   # forecourt bands inside the block lines

LOG = []
COUNT = {}
SKIPPED = []
SEQ = {"text": 0, "light": 0}
M = {}
PREFIX_JOB = {}    # other jobs' label prefixes -> job id, read from SWARM.md at run time
_capped = [False]
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary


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
    for path in (SHRUB, CUBE, CYL, SPHERE):
        if unreal.load_asset(path) is None:
            raise RuntimeError(f"missing mesh (should be on main): {path}")
    log(f"materials: {len(M)} existing assets loaded, none created")


def read_prefix_jobs():
    """Other jobs' label prefixes from SWARM.md's job table, so a blocked spot logs which
    job is in the way. Never fails the run: an empty map just means plainer skip logs."""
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns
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
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("neon_", "glass_", "warmstrip_", "bulb_", "wire_", "menu_", "screen_")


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
            ism_actor(f"{label}_{mesh.rsplit('/', 1)[-1]}", mesh, [M[mk]] if mk else [], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


_text_mat = [None]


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
    a.set_actor_label(P + f"{label}_{SEQ['text']}")
    SEQ["text"] += 1
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if COUNT.get("lights", 0) >= MAX_LIGHTS:
        if not _capped[0]:
            _capped[0] = True
            log(f"  light cap reached ({MAX_LIGHTS}): the rest of the halls are emissive only")
        return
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
    a.set_actor_label(P + f"{label}_{SEQ['light']}")
    SEQ["light"] += 1
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx along the frontage, ly across it (front is +ly), z up from oz (deck top)."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll,
                   shadow)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + zc, sx, sy, sz, self.yaw + yaw, pitch, roll, shadow)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None, shadow=True):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry, shadow)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll, shadow=shadow)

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


# ------------------------------------------------------------------ shell
def deck(f, min_under, neon):
    """The hall's own stone deck: a skirt from under the lowest traced ground to 1.5 cm
    under the paver top, pavers inset 60, a gold inlay before the glass, a kerb ring on
    the front and both ends, neon toe strips on both long faces, and a shallow entry
    ramp at the front centre."""
    depth = DECK_BACK + DECK_FRONT
    cy = (DECK_FRONT - DECK_BACK) / 2.0
    f.box("deck_base", "stone", 0.0, cy, min_under, -1.5, DECK_L, depth)
    f.box("deck_pave", "pave", 0.0, cy, -1.5, 0.0, DECK_L - 120.0, depth - 120.0)
    f.box("deck_inlay", "brass", 0.0, BLDG_D / 2.0 + 70.0, 0.0, 1.2, BLDG_L - 240.0, 44.0, shadow=False)
    f.box("deck_kerb", "stone", 0.0, cy + depth / 2.0 - 30.0, -1.5, 0.0, DECK_L, 60.0)
    for ex in (-1.0, 1.0):
        f.box("deck_kerb", "stone", ex * (DECK_L / 2.0 - 30.0), cy, -1.5, 0.0, 60.0, depth)
    for sy in (-1.0, 1.0):  # neon toe strips proud of both long faces
        f.box("neon_toe", neon, 0.0, cy + sy * (depth / 2.0 + 0.5), -6.0, -4.5,
              DECK_L - 240.0, 3.0, shadow=False)
    edge = cy + depth / 2.0
    ang = -math.degrees(math.atan2(8.0, 110.0))
    f.boxc("deck_ramp", "stone", 0.0, edge + 55.0, -4.0, 250.0, 110.0, 5.0,
           yaw=0.0, pitch=ang)
    bump("decks")


def shell(f, neon):
    """Hall shell: dark back wall with brass pilasters and sconce glow strips, dark side
    walls with a high glass ribbon, a full-height glass front with mullion fins and double
    doors, a gold marquee band with neon trim, and a roof slab with brass fascia."""
    back, front = -BLDG_D / 2.0, BLDG_D / 2.0
    f.box("wall_back", "black", 0.0, back, 0.0, 420.0, BLDG_L, 10.0)
    f.box("wall_skirt", "brass", 0.0, back + 6.0, 0.0, 26.0, BLDG_L, 14.0)
    f.box("wall_cope", "brass", 0.0, back, 420.0, 428.0, BLDG_L, 14.0)
    for px in range(-1250, 1251, 250):  # pilasters stand 5 cm proud of the back wall
        f.box("wall_pilaster", "brass", float(px), back + 8.0, 26.0, 420.0, 10.0, 6.0)
    for px in range(-1125, 1126, 250):  # sconce glow strips between the pilasters
        f.box("warmstrip_sconce", "warmstrip", float(px), back + 12.0, 200.0, 280.0, 60.0, 2.0,
              shadow=False)
    for ex in (-1.0, 1.0):
        f.box("wall_side", "black", ex * BLDG_L / 2.0, 0.0, 0.0, 320.0, 10.0, BLDG_D)
        f.box("glass_side", "glass", ex * BLDG_L / 2.0, 0.0, 320.0, 390.0, 6.0, BLDG_D - 40.0,
              shadow=False)
        f.box("wall_sidecope", "brass", ex * BLDG_L / 2.0, 0.0, 390.0, 398.0, 12.0, BLDG_D)
        f.box("neon_corner", neon, ex * (BLDG_L / 2.0 + 8.0), front - 40.0, 20.0, 398.0, 3.0,
              3.0, shadow=False)
    for px in (-1200.0, -900.0, -600.0, -300.0, 300.0, 600.0, 900.0, 1200.0):
        f.box("glass_front", "glass", px, front, 26.0, 320.0, 300.0, 4.0, shadow=False)
    for mx in range(-1350, 1351, 300):
        f.box("mullion", "black", float(mx), front, 0.0, 330.0, 12.0, 10.0)
        f.box("mullion_cap", "brass", float(mx), front, 330.0, 338.0, 14.0, 16.0)
    f.box("front_kick", "brass", -BLDG_L / 2.0 + 150.0, front + 3.0, 0.0, 26.0,
          BLDG_L - 300.0, 6.0)
    f.box("front_header", "black", 0.0, front, 320.0, 340.0, BLDG_L, 12.0)
    for sx in (-1.0, 1.0):
        f.box("glass_door", "glass", sx * 75.0, front, 0.0, 270.0, 140.0, 4.0, shadow=False)
        f.box("door_rail", "brass", sx * 75.0, front + 1.0, 100.0, 116.0, 140.0, 5.0)
        f.cyl("door_pull", "steel", sx * 22.0, front + 6.0, 90.0, 160.0, 1.8)
        for mz in (105.0, 145.0):
            f.box("door_mount", "steel", sx * 22.0, front + 4.0, mz - 2.0, mz + 2.0, 4.0, 4.0)
    f.box("door_step", "stone", 0.0, front + 20.0, 0.0, 3.0, 340.0, 40.0)
    f.box("marquee", "black", 0.0, front + 8.0, 340.0, 420.0, BLDG_L + 120.0, 24.0)
    f.box("marquee_gold", "brass", 0.0, front + 20.0, 352.0, 408.0, BLDG_L + 120.0, 2.0)
    f.box("neon_marquee_top", neon, 0.0, front + 20.0, 420.0, 423.0, BLDG_L + 120.0, 3.0,
          shadow=False)
    f.box("neon_marquee_low", neon, 0.0, front + 20.0, 340.0, 343.0, BLDG_L + 120.0, 3.0,
          shadow=False)
    f.box("roof_slab", "black", 0.0, 0.0, 428.0, 444.0, BLDG_L + 160.0, BLDG_D + 120.0)
    f.box("roof_fascia", "brass", 0.0, 661.0, 428.0, 444.0, BLDG_L + 156.0, 6.0)
    f.box("neon_eave", neon, 0.0, 664.0, 430.0, 433.0, BLDG_L + 120.0, 2.0, shadow=False)
    for bx in range(-1250, 1251, 500):  # ceiling beams under the slab, downlight dots between
        f.box("ceiling_beam", "black", float(bx), 0.0, 404.0, 420.0, 16.0, BLDG_D - 20.0)
    for bx in range(-1000, 1001, 500):
        for by in (-300.0, 0.0, 300.0):
            f.ell("bulb_downlight", "bulb", float(bx), by, 402.0, 4.0, 4.0, 3.0, shadow=False)
    bump("shells")


def sign_blade(f, name, neon):
    """The name blade over the marquee: two posts from the roof, a dark panel, a neon
    underline, and the name lit on both faces (each text 5.5 cm off its face)."""
    for lx in (-600.0, 600.0):
        f.box("sign_post", "black", lx, BLDG_D / 2.0 + 8.0, 444.0, 540.0, 10.0, 10.0)
    f.box("sign_blade", "black", 0.0, BLDG_D / 2.0 + 8.0, 454.0, 540.0, 1900.0, 8.0)
    f.box("sign_underline", neon, 0.0, BLDG_D / 2.0 + 8.0, 448.0, 451.0, 1900.0, 3.0,
          shadow=False)
    for sy in (-1.0, 1.0):
        f.box("warmstrip_backglow", "warmstrip", 0.0, BLDG_D / 2.0 + 8.0 + sy * 4.5, 460.0,
              534.0, 1820.0, 1.0, shadow=False)
    size = min(46.0, 1700.0 / max(1, len(name)))
    for sy, yaw in ((5.5, 90.0), (-5.5, 270.0)):
        f.text("sign_name", name, 0.0, BLDG_D / 2.0 + 8.0 + sy, 497.0, size, (255, 244, 225),
               yaw=yaw)
    bump("sign blades")


# ------------------------------------------------------------------ gaming floor
def gaming_table(f, cx, cy, felt, yaw=0.0):
    """One gaming table: dark pedestal base, brass rim, felt top, chip stacks, cards,
    and three stools on the player side."""
    f.box("table_base", "black", cx, cy, 0.0, 70.0, 300.0, 140.0, yaw=yaw)
    f.box("table_rim", "brass", cx, cy, 70.0, 76.0, 450.0, 250.0, yaw=yaw)
    f.box("table_felt", felt, cx, cy, 76.0, 84.0, 430.0, 230.0, yaw=yaw)
    for i, ox in enumerate((-120.0, 0.0, 120.0)):  # chip stacks on the felt
        chip = ("brass", "fabric_a", "fabric_b")[i % 3]
        f.cyl("chip_stack", chip, cx + ox, cy - 40.0, 84.0, 84.0 + 6.0 + i * 2.0, 9.0, shadow=False)
    for ox in (-60.0, 60.0):  # dealt cards: thin pale slips on the felt
        f.box("table_cards", "fabric_a", cx + ox, cy + 50.0, 84.0, 85.0, 22.0, 30.0, yaw=yaw,
              shadow=False)
    for i, ox in enumerate((-140.0, 0.0, 140.0)):  # player stools on the near side
        f.cyl("stool_leg", "black", cx + ox, cy + 220.0, 0.0, 62.0, 2.5)
        f.cyl("stool_seat", felt, cx + ox, cy + 220.0, 62.0, 68.0, 20.0)
        f.cyl("stool_ring", "steel", cx + ox, cy + 220.0, 20.0, 22.0, 9.0)
    bump("gaming tables")


def roulette(f, cx, cy):
    """A roulette wheel: dark drum, brass trim ring, sage bowl, spindle and ball."""
    f.cyl("roulette_base", "black", cx, cy, 0.0, 66.0, 105.0)
    f.cyl("roulette_trim", "brass", cx, cy, 66.0, 71.0, 122.0)
    f.cyl("roulette_bowl", "fabric_c", cx, cy, 71.0, 79.0, 112.0)
    f.cyl("roulette_spindle", "brass", cx, cy, 79.0, 100.0, 3.0, shadow=False)
    f.ell("roulette_ball", "bulb", cx + 40.0, cy, 84.0, 4.0, 4.0, 4.0, shadow=False)
    for i, ang in enumerate((45.0, 135.0, 225.0, 315.0)):
        r = math.radians(ang)
        f.cyl("stool_leg", "black", cx + 190.0 * math.cos(r), cy + 190.0 * math.sin(r),
              0.0, 62.0, 2.5)
        f.cyl("stool_seat", "fabric_b", cx + 190.0 * math.cos(r), cy + 190.0 * math.sin(r),
              62.0, 68.0, 20.0)
    bump("roulette wheels")


def slot_row(f, x0, n, neon):
    """A row of slot cabinets against the back wall: dark bodies, glowing screens with
    brass bezels, pull handles and stools."""
    back = -BLDG_D / 2.0 + 5.0
    for i in range(n):
        cx = x0 + i * 120.0
        f.box("slot_body", "black", cx, back + 65.0, 0.0, 190.0, 90.0, 120.0)
        f.box("slot_bezel", "brass", cx, back + 127.0, 110.0, 170.0, 70.0, 4.0)
        f.box("screen_slot", "warmstrip", cx, back + 130.0, 115.0, 165.0, 60.0, 2.0,
              shadow=False)
        f.box("neon_slot_top", neon, cx, back + 60.0, 190.0, 194.0, 90.0, 8.0, shadow=False)
        f.cyl("slot_handle", "steel", cx + 50.0, back + 60.0, 120.0, 170.0, 2.0)
        f.ell("slot_knob", "brass", cx + 50.0, back + 60.0, 172.0, 5.0, 5.0, 5.0, shadow=False)
        f.cyl("stool_leg", "black", cx, back + 220.0, 0.0, 62.0, 2.5)
        f.cyl("stool_seat", "fabric_a", cx, back + 220.0, 62.0, 68.0, 20.0)
    bump("slot cabinets", n)


def center_bar(f, neon):
    """The freestanding center bar: dark island with a stone top and brass foot rail, a
    bottle tower with lit shelves in the middle, stools all round, and a hanging glow
    ring on drop rods."""
    cx, cy = 0.0, -50.0
    f.box("bar_island", "black", cx, cy, 0.0, 108.0, 760.0, 300.0)
    f.box("bar_top", "stone", cx, cy, 108.0, 112.0, 800.0, 340.0)
    for sy in (-1.0, 1.0):  # brass foot rails proud of both long faces
        f.box("bar_rail", "brass", cx, cy + sy * 158.0, 22.0, 26.0, 740.0, 4.0)
    for ex in (-1.0, 1.0):
        f.box("bar_rail_end", "brass", cx + ex * 388.0, cy, 22.0, 26.0, 4.0, 300.0)
    f.box("bar_tower", "black", cx, cy, 112.0, 300.0, 130.0, 130.0)
    f.box("warmstrip_tower", "warmstrip", cx, cy + 66.0, 130.0, 290.0, 110.0, 1.5,
          shadow=False)
    for i, sz in enumerate((150.0, 220.0)):  # bottle shelves stand 5 mm off the tower face
        f.box("bar_shelf", "steel", cx, cy + 79.0, sz, sz + 3.0, 110.0, 24.0)
        for k in range(5):
            h = 14.0 + ((i * 4 + k * 3) % 8)
            f.cyl("bottle_row", "bottle", cx - 44.0 + k * 22.0, cy + 79.0, sz + 3.0,
                  sz + 3.0 + h, 3.0, shadow=False)
    f.box("neon_bartop", neon, cx, cy, 300.0, 303.0, 130.0, 130.0, shadow=False)
    for i, sx in enumerate(range(-300, 301, 150)):  # stools on both long sides
        for sy in (-1.0, 1.0):
            f.cyl("stool_leg", "black", cx + float(sx), cy + sy * 270.0, 0.0, 72.0, 2.5)
            f.cyl("stool_seat", ("fabric_a", "fabric_b", "fabric_c")[(i + (0 if sy > 0 else 1)) % 3],
                  cx + float(sx), cy + sy * 270.0, 72.0, 78.0, 20.0)
            f.cyl("stool_ring", "steel", cx + float(sx), cy + sy * 270.0, 24.0, 26.0, 9.0)
    for sx, sy in ((-260.0, -200.0), (260.0, -200.0), (-260.0, 200.0), (260.0, 200.0)):
        f.rod("ring_drop", "black", cx + sx, cy + sy, 366.0, 38.0, 1.5)
    for i in range(8):  # octagon glow ring hung over the bar
        a0 = math.radians(i * 45.0)
        a1 = math.radians((i + 1) * 45.0)
        mx, my = cx + 230.0 * (math.cos(a0) + math.cos(a1)) / 2.0, cy + 230.0 * (math.sin(a0) + math.sin(a1)) / 2.0
        ln = 2.0 * 230.0 * math.sin(math.pi / 8.0)
        f.b.box("warmstrip_ring", "warmstrip", *f.world(mx, my), f.oz + 364.0, ln, 6.0, 6.0,
                f.yaw + math.degrees(math.atan2(math.sin(a1) - math.sin(a0),
                                                math.cos(a1) - math.cos(a0))), shadow=False)
    bump("center bars")


def chandelier(f, lx, ly, big=False):
    """A crystal chandelier: brass rod from a ceiling canopy, a glowing drum, a ring of
    bulb drops and a center drop. The bar chandelier is the big one."""
    r = 85.0 if big else 60.0
    drum_h = 36.0 if big else 26.0
    drum_z = 340.0 if big else 310.0
    f.cyl("chand_canopy", "brass", lx, ly, 412.0, 428.0, 12.0)
    f.rod("chand_rod", "brass", lx, ly, (drum_z + drum_h + 428.0) / 2.0,
          428.0 - drum_z - drum_h, 2.5)
    f.cyl("chand_drum", "warmstrip", lx, ly, drum_z, drum_z + drum_h, r, shadow=False)
    f.cyl("chand_rim", "brass", lx, ly, drum_z - 4.0, drum_z, r + 4.0)
    n = 12 if big else 8
    for i in range(n):
        a = math.radians(360.0 * i / n)
        f.ell("bulb_chand", "bulb", lx + (r - 8.0) * math.cos(a), ly + (r - 8.0) * math.sin(a),
              drum_z - 12.0, 5.0, 5.0, 6.5, shadow=False)
    f.ell("bulb_chand", "bulb", lx, ly, drum_z - 18.0, 9.0, 9.0, 11.0, shadow=False)
    bump("chandeliers")


def cashier(f):
    """The cashier cage at the east end: counter, brass grille bars with a top rail,
    a glowing CASHIER sign and a warm back panel."""
    cx, cy = 1180.0, -250.0
    f.box("cage_counter", "black", cx, cy, 0.0, 110.0, 480.0, 70.0)
    f.box("cage_top", "stone", cx, cy, 110.0, 114.0, 500.0, 90.0)
    for i in range(9):  # grille bars stand on the counter top, never inside it
        f.cyl("cage_bar", "brass", cx - 224.0 + i * 56.0, cy, 114.0, 200.0, 2.0, shadow=False)
    f.box("cage_rail", "brass", cx, cy, 200.0, 206.0, 480.0, 6.0)
    f.box("warmstrip_cage", "warmstrip", cx, cy - 200.0, 130.0, 230.0, 420.0, 1.5,
          shadow=False)
    f.text("cage_sign", "CASHIER", cx, cy - 197.0, 250.0, 30.0, (255, 230, 180), yaw=90.0)
    bump("cashier cages")


def carpet(f):
    """Two navy carpet runners with brass borders along the gaming aisles, 1 cm proud
    of the hall floor so no face is coplanar with it."""
    for ly in (-280.0, 180.0):
        f.box("carpet_run", "fabric_b", 0.0, ly, 0.0, 1.0, 2600.0, 130.0, shadow=False)
        for sy in (-1.0, 1.0):
            f.box("carpet_edge", "brass", 0.0, ly + sy * 66.0, 0.0, 1.0, 2600.0, 3.0,
                  shadow=False)
    bump("carpets")


# ------------------------------------------------------------------ forecourt
def rope_queue(f):
    """A brass-post rope queue on the forecourt guiding to the doors."""
    for lx, ly in ((-260.0, 560.0), (260.0, 560.0), (-260.0, 780.0), (260.0, 780.0)):
        f.cyl("rope_base", "black", lx, ly, 0.0, 4.0, 14.0)
        f.cyl("rope_post", "brass", lx, ly, 4.0, 100.0, 3.0)
        f.ell("rope_knob", "brass", lx, ly, 102.0, 4.5, 4.5, 4.5)
    for (ax, ay), (bx, by) in (((-260.0, 560.0), (260.0, 560.0)),
                               ((-260.0, 560.0), (-260.0, 780.0)),
                               ((260.0, 560.0), (260.0, 780.0))):
        n = 6
        for i in range(n):
            t0, t1 = float(i) / n, float(i + 1) / n
            sag = lambda t: 96.0 - 10.0 * math.sin(math.pi * t)
            mx0, my0 = ax + (bx - ax) * t0, ay + (by - ay) * t0
            mx1, my1 = ax + (bx - ax) * t1, ay + (by - ay) * t1
            ln = math.hypot(mx1 - mx0, my1 - my0)
            wx0, wy0 = f.world((mx0 + mx1) / 2.0, (my0 + my1) / 2.0)
            f.b.cyl("rope_sag", "black", wx0, wy0, f.oz + (sag(t0) + sag(t1)) / 2.0, ln, 1.8,
                    f.yaw + math.degrees(math.atan2(my1 - my0, mx1 - mx0)), shadow=False)
    bump("rope queues")


def string_run(b, f, oz, lx0, lx1, ly, h):
    """One warm bulb run between two posts: a sagging wire with a bulb every 60 cm."""
    pts = []
    n = max(2, int(round((lx1 - lx0) / 60.0)))
    for i in range(n + 1):
        lx = lx0 + (lx1 - lx0) * i / n
        pts.append((lx, ly, h - 18.0 * math.sin(math.pi * i / n)))
    for a, c in zip(pts, pts[1:]):
        mx, my = (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0
        ln = math.hypot(c[0] - a[0], c[1] - a[1])
        wx, wy = f.world(mx, my)
        b.box("wire_run", "wire", wx, wy, oz + (a[2] + c[2]) / 2.0, ln, 1.2, 1.2,
              f.yaw + math.degrees(math.atan2(c[1] - a[1], c[0] - a[0])), shadow=False)
    for p in pts[1:-1]:
        wx, wy = f.world(p[0], p[1])
        b.cyl("bulb_holder", "black", wx, wy, oz + p[2] - 4.0, oz + p[2], 1.0, shadow=False)
        b.ell("bulb_globe", "bulb", wx, wy, oz + p[2] - 16.0, 4.0, 4.0, 5.5, shadow=False)
    bump("string bulbs", n - 1)


def forecourt(b, f, oz):
    """Two light posts with a string run across the front, lantern posts flanking the
    doors, planters on the deck corners, and the rope queue."""
    for ex in (-1.0, 1.0):
        px = ex * (DECK_L / 2.0 - 200.0)
        f.box("light_base", "black", px, DECK_FRONT - 80.0, 0.0, 6.0, 18.0, 18.0)
        f.cyl("light_post", "black", px, DECK_FRONT - 80.0, 6.0, 320.0, 3.0)
        f.ell("bulb_post_head", "bulb", px, DECK_FRONT - 80.0, 328.0, 6.0, 6.0, 7.0, shadow=False)
    string_run(b, f, oz, -DECK_L / 2.0 + 200.0, DECK_L / 2.0 - 200.0, DECK_FRONT - 80.0, 318.0)
    for sx in (-1.0, 1.0):
        f.box("entry_base", "black", sx * 340.0, BLDG_D / 2.0 + 130.0, 0.0, 6.0, 16.0, 16.0)
        f.cyl("entry_pole", "black", sx * 340.0, BLDG_D / 2.0 + 130.0, 6.0, 170.0, 3.0)
        f.cyl("bulb_entry_head", "bulb", sx * 340.0, BLDG_D / 2.0 + 130.0, 170.0, 184.0, 7.0,
              shadow=False)
        f.cyl("entry_cap", "black", sx * 340.0, BLDG_D / 2.0 + 130.0, 184.0, 190.0, 9.0)
    for px, py in ((-DECK_L / 2.0 + 90.0, DECK_FRONT - 90.0),
                   (DECK_L / 2.0 - 90.0, DECK_FRONT - 90.0),
                   (-DECK_L / 2.0 + 90.0, -DECK_BACK + 90.0),
                   (DECK_L / 2.0 + 90.0, -DECK_BACK + 90.0)):
        f.cyl("planter_body", "planter", px, py, 0.0, 54.0, 30.0)
        f.cyl("planter_lip", "planter", px, py, 54.0, 60.0, 33.0)
        f.cyl("planter_soil", "soil", px, py, 60.0, 62.0, 26.0)
        f.mesh("planter_shrub", None, SHRUB, px, py, 62.0, yaw=15.0, s=1.0)
    bump("planters", 4)
    bump("forecourt lights")
    rope_queue(f)


# ------------------------------------------------------------------ siting
def clear_of_junctions(cx):
    """True when cx keeps JUNCTION_KEEP clear of every Strip avenue band."""
    for ax0, ax1 in AVENUES_X:
        if cx + DECK_L / 2.0 + JUNCTION_KEEP > ax0 and ax1 > cx - DECK_L / 2.0 - JUNCTION_KEEP:
            return False
    return True


def try_site(clear, cx, cy, yaw, what):
    """(ok, reason, info). info is (pz, min_under, claim box) when the site fits and is clear."""
    x0, x1 = cx - DECK_L / 2.0, cx + DECK_L / 2.0
    y0, y1 = cy - DECK_BACK, cy + DECK_FRONT
    zs = []
    for gx in (x0, cx, x1):
        for gy in (y0, (y0 + y1) / 2.0, y1):
            z = clear.ground(gx, gy)
            if z is None:
                return False, f"no ground at ({gx:.0f},{gy:.0f})", None
            if abs(z - DP.WATER_Z) <= WATER_TOL:
                return False, f"water under ({gx:.0f},{gy:.0f})", None
            zs.append(z)
    if max(zs) - min(zs) > STRIP_FLAT:
        return False, f"ground varies {max(zs) - min(zs):.0f} cm over limit {STRIP_FLAT:.0f}", None
    pz = max(zs) + 8.0
    if not clear.is_clear(x0 - 60.0, x1 + 60.0, y0 - 60.0, y1 + 150.0, min(zs) - 10.0,
                          pz + CLEAR_TOP, margin=100.0, what=what):
        why = clear.blocked_by(x0 - 60.0, x1 + 60.0, y0 - 60.0, y1 + 150.0, min(zs) - 10.0,
                               pz + CLEAR_TOP, margin=100.0) or "blocked"
        job = job_of(why)
        return False, f"blocked by {why}" + (f" (job {job})" if job else ""), None
    return True, "", (pz, min(zs) - 4.0 - pz,
                      (x0 - 60.0, x1 + 60.0, y0 - 60.0, y1 + 150.0, min(zs) - 10.0, pz + CLEAR_TOP))


def build_hall(b, cx, cy, yaw, pz, min_under, name, neon, felt):
    """The whole casino hall on its deck frame (deck top pz)."""
    f = Frame(b, cx, cy, pz, yaw)
    deck(f, min_under, neon)
    shell(f, neon)
    sign_blade(f, name, neon)
    carpet(f)
    gaming_table(f, -950.0, -130.0, felt)
    gaming_table(f, 950.0, -130.0, felt)
    gaming_table(f, -950.0, 320.0, felt)
    roulette(f, 950.0, 380.0)
    slot_row(f, -1450.0, 4, neon)
    center_bar(f, neon)
    chandelier(f, 0.0, -50.0, big=True)
    chandelier(f, -750.0, -50.0)
    chandelier(f, 750.0, -50.0)
    cashier(f)
    forecourt(b, f, pz)
    f.light(f"{name}_in", 0.0, -50.0, 340.0, 150.0, 1400.0)
    f.light(f"{name}_court", 0.0, BLDG_D / 2.0 + 300.0, 260.0, 100.0, 900.0,
            rgb=(255, 190, 170))


# ------------------------------------------------------------------ run
def run():
    load_materials()  # before anything is destroyed: a missing material stops the run
    read_prefix_jobs()
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    batch = Batch()
    built = []

    groups = []
    # Strip north frontage (S4 blocks face the boulevard): sweep west to east, then
    # east to west, so the two north halls land apart.
    cands = []
    for rx0, rx1 in STRIP_N_RANGES:
        x = rx0
        while x <= rx1 + 1.0:
            if clear_of_junctions(x):
                cands.append((x, STRIP_N_Y, 180.0))
            x += 400.0
    groups.append(("strip_n_w", cands))
    cands = []
    for rx0, rx1 in STRIP_N_RANGES:
        x = rx1
        while x >= rx0 - 1.0:
            if clear_of_junctions(x):
                cands.append((x, STRIP_N_Y, 180.0))
            x -= 400.0
    groups.append(("strip_n_e", cands))
    # Strip south frontage (S5 blocks face the boulevard): sweep west to east.
    cands = []
    for rx0, rx1 in STRIP_S_RANGES:
        x = rx0
        while x <= rx1 + 1.0:
            if clear_of_junctions(x):
                cands.append((x, STRIP_S_Y, 0.0))
            x += 400.0
    groups.append(("strip_s", cands))

    for (key, name, neon, felt), (gkey, cands) in zip(LOUNGES, groups):
        assert key == gkey, f"lounge/group order slipped: {key} vs {gkey}"
        log(f"{name} ({key}): {len(cands)} candidates")
        placed = False
        for cx, cy, yaw in cands:
            what = f"casino hall {name} at ({cx:.0f},{cy:.0f})"
            ok, reason, info = try_site(clear, cx, cy, yaw, what)
            if not ok:
                log(f"  candidate x {cx:.0f}: {reason}")
                continue
            pz, min_under, claim_box = info
            local = Batch()
            snap = dict(COUNT)
            try:
                build_hall(local, cx, cy, yaw, pz, min_under, name, neon, felt)
            except Exception as e:  # noqa: BLE001
                COUNT.clear()
                COUNT.update(snap)
                log(f"{name} FAILED at x {cx:.0f}, nothing from it kept: {e}\n"
                    f"{traceback.format_exc()[-1200:]}")
                continue
            clear.claim(*claim_box)
            batch.merge(local)
            built.append((name, cx, cy, pz))
            log(f"built {name} on {key} at ({cx:.0f},{cy:.0f}, deck {pz:.0f})")
            placed = True
            break
        if not placed:
            SKIPPED.append(f"{name} ({key}: nothing fitted)")
            log(f"skip {name}: no candidate fitted on {key}")

    batch.flush()
    log(f"halls built: {len(built)}/3 " + (", ".join(f"{n} ({x:.0f},{y:.0f})" for n, x, y, _ in built)
                                          or "none"))
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())) or "nothing"))
    log("skipped: " + ("; ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")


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
