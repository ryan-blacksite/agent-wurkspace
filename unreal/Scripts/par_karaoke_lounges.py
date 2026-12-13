"""par_karaoke_lounges: Karaoke and party lounges on the Strip and in the Neon District (job 558).

SWARM.md job row 558, word for word:
"| 558 | `par_karaoke_lounges` | Karaoke and party lounges on the Strip and in the Neon District:
neon fronts, private booth rooms seen through glass, a small stage, a cocktail bar | `pkrx_` |
`City/Paradise/KaraokeLounges` |  | open |"

Governing text (SWARM.md, "Utopia nights out (550-569, Dec 13): add-only"): additions only, your
own prefix and folder, `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`
(and where that finds nothing usable, skip the spot and log it), invented names, no people, no
real brands, no browns on furniture, never Ryan's tower, never inside another job's footprint,
and keep clear of every earlier paradise and hangout job's pieces (their prefixes are read from
SWARM.md at run time and any blocker is logged against its job). Every RULES.md pass holds (bug
pass, cleanup pass, photoreal bar, cross-check by another AI family). No final pass.

What it builds (label prefix pkrx_, folder City/Paradise/KaraokeLounges; engine shapes and
existing materials only, instanced one actor per part, no new assets, nothing hidden, nothing
removed except its own prefix):
- Up to four karaoke lounge pavilions of one chain design (different invented name and neon
  colour each): two on the Strip's boulevard frontages (one on the S4/north side facing the
  boulevard, one on the S5/south side), two on the Neon District's canal promenades (one per
  bank, facing the canal). Each lounge is a 24 m glass-fronted pavilion: a neon-trimmed
  marquee band with a lit name blade, full-height glass front with mullions and double doors,
  two private booth rooms with sofas, tables and glowing wall screens seen through the glass,
  a small stage with backdrop, mic stands and spot cans, and a cocktail bar with back bar,
  lit shelves, bottles and stools. A stone deck with kerbs, neon toe strips, an entry ramp,
  a rope queue (Strip forecourts), string lights on two posts, stone planters with shrubs,
  entry lanterns, and two warm shadowless point lights.
- Placement is found at run time: candidate centres swept along each frontage/promenade,
  each with a 3 x 3 ground sample (spread limits per district, never water) and a Clearance
  check over the whole deck footprint up to 6 m; blocked or ungrounded candidates are
  skipped and logged (with the blocking job where known), and the first clear one per group
  is built and claimed. A group with no clear stretch is skipped and logged.

Run in the live editor (PC session only, after jobs 36, 42-44, 69 and 88 strip_life):
    py "Scripts/par_karaoke_lounges.py"
Log: par_karaoke_lounges.txt next to this script. Safe to re-run: it destroys every pkrx_ actor first.
"""

import math
import os
import sys
import json
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import district_plan as DP  # noqa: E402

P = "pkrx_"
FOLDER = "City/Paradise/KaraokeLounges"
BLOCKS_JSON = os.path.join(HERE, "bayx_east_blocks.json")
SWARM_MD = os.path.join(HERE, "..", "Jobs", "SWARM.md")
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"

SF = "/Game/City/Storefronts/"
SFM = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
# Existing materials only, first choice first. Every path was checked against unreal/Content on
# this branch. A key with no loadable path stops the run before anything is destroyed (RULES.md item 8).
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
    "neon_violet": ["/Game/Bay/East/Infill/M_Neix_NeonViolet"],
}
TEXT_NEON = "/Game/City/Storefronts/M_SF_TextNeon"
TEXT_PLAIN = "/Game/City/Storefronts/M_SF_Text"

# One lounge per group at most (name, neon key, sofa fabric). Names are invented and collide
# with no Strip, Neon, hangout or paradise name on main (checked against out_south NAMES,
# bayx_east_towers clubs, hang_strip NAMES, hang_neon SITES and par_neon_arcades names).
LOUNGES = [
    ("strip_n", "ENCORE ROOMS", "neon_pink", "fabric_b"),
    ("strip_s", "STATIC BLOOM", "neon_amber", "fabric_a"),
    ("neon_s", "PRISM PLAYBACK", "neon_teal", "fabric_c"),
    ("neon_n", "GLASS REFRAIN", "neon_violet", "fabric_a"),
]

BLDG_L, BLDG_D = 2400.0, 560.0    # pavilion: 24 m along the frontage, 5.6 m deep
DECK_L = 2700.0                    # deck length along the frontage
DECK_BACK = 300.0                  # deck behind the pavilion back wall
DECK_FRONT_STRIP = 820.0           # deep forecourt on the Strip (rope queue, lanterns, planting)
DECK_FRONT_NEON = 380.0            # tight to the canal promenade (doors, lanterns and planters only)
CLEAR_TOP = 600.0                  # footprint checked from the ground up to this height
STRIP_FLAT = 80.0                  # max ground spread under a Strip deck (plinth lots)
NEON_FLAT = 25.0                   # max ground spread under a Neon deck (paved promenade)
WATER_TOL = 5.0
END_INSET = 600.0                  # candidates stay this far off each promenade end (job 42's rule)
JUNCTION_KEEP = 2200.0             # candidates keep this clear of the Strip's avenue junctions
MAX_LIGHTS = 12

# Strip avenue bands (city_plan avenues carried south across S4/S5): candidates keep
# JUNCTION_KEEP clear of each in x.
AVENUES_X = [(-19330.0, -16330.0), (-31330.0, -28330.0), (-43330.0, -40330.0),
             (-55330.0, -52330.0)]
# Strip sweep ranges in x: arena D blocks and theater B-S5 excluded, avenue junctions
# (AVENUES_X, JUNCTION_KEEP edge-to-edge from the 2700 cm deck) and the grid edge cut out.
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


NO_SHADOW = ("neon_", "glass_", "warmstrip_", "bulb_", "wire_", "menu_", "bottle_")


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
            log(f"  light cap reached ({MAX_LIGHTS}): the rest of the lounges are emissive only")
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


# ------------------------------------------------------------------ small parts
def deck(f, min_under, neon, deck_front):
    """The lounge's own stone deck: a skirt from under the lowest traced ground to 1.5 cm
    under the paver top, pavers inset 60, a darker inlay before the glass, a kerb ring on
    the front and both ends (the back sits near the block line or promenade edge), neon toe
    strips on both long faces, and a shallow entry ramp at the front centre."""
    depth = DECK_BACK + deck_front
    cy = (deck_front - DECK_BACK) / 2.0
    f.box("deck_base", "stone", 0.0, cy, min_under, -1.5, DECK_L, depth)
    f.box("deck_pave", "pave", 0.0, cy, -1.5, 0.0, DECK_L - 120.0, depth - 120.0)
    f.box("deck_inlay", "inlay", 0.0, BLDG_D / 2.0 + 70.0, 0.0, 1.2, BLDG_L - 240.0, 44.0, shadow=False)
    f.box("deck_kerb", "stone", 0.0, cy + depth / 2.0 - 30.0, -1.5, 0.0, DECK_L, 60.0)
    for ex in (-1.0, 1.0):
        f.box("deck_kerb", "stone", ex * (DECK_L / 2.0 - 30.0), cy, -1.5, 0.0, 60.0, depth)
    for sy in (-1.0, 1.0):  # neon toe strips proud of both long faces
        f.box("neon_toe", neon, 0.0, cy + sy * (depth / 2.0 + 0.5), -6.0, -4.5,
              DECK_L - 240.0, 3.0, shadow=False)
    # entry ramp from the deck edge down to the ground (it starts outside the kerb line,
    # never piercing it): 8 cm of rise over 110 cm of run
    edge = cy + depth / 2.0
    ang = -math.degrees(math.atan2(8.0, 110.0))
    f.boxc("deck_ramp", "stone", 0.0, edge + 55.0, -4.0, 250.0, 110.0, 5.0,
           yaw=0.0, pitch=ang)
    bump("decks")


def shell(f, neon):
    """Pavilion shell: dark back and side walls with brass skirting, a full-height glass
    front with mullion fins and double doors, a marquee band with neon trim, and a roof slab
    with brass fascia and a neon edge."""
    back, front = -BLDG_D / 2.0, BLDG_D / 2.0
    # back wall: dark panels on a brass skirt, brass coping on top
    f.box("wall_back", "black", 0.0, back, 0.0, 390.0, BLDG_L, 10.0)
    f.box("wall_skirt", "brass", 0.0, back + 6.0, 0.0, 26.0, BLDG_L, 14.0)
    f.box("wall_cope", "brass", 0.0, back, 390.0, 398.0, BLDG_L, 14.0)
    # side walls with a high ribbon of glass under the coping
    for ex in (-1.0, 1.0):
        f.box("wall_side", "black", ex * BLDG_L / 2.0, 0.0, 0.0, 300.0, 10.0, BLDG_D)
        f.box("glass_side", "glass", ex * BLDG_L / 2.0, 0.0, 300.0, 360.0, 6.0, BLDG_D - 40.0,
              shadow=False)
        f.box("wall_sidecope", "brass", ex * BLDG_L / 2.0, 0.0, 360.0, 368.0, 12.0, BLDG_D)
        # neon corner strips surface-mounted just off the side walls (never buried in them)
        f.box("neon_corner", neon, ex * (BLDG_L / 2.0 + 8.0), front - 40.0, 20.0, 368.0, 3.0,
              3.0, shadow=False)
    # glass front: panes butted edge to edge between the mullion joints; the entry bay keeps
    # only the double doors (its pane is left out, the mullions close the sides)
    for px in (-900.0, -600.0, -300.0, 300.0, 600.0, 900.0):
        f.box("glass_front", "glass", px, front, 26.0, 290.0, 300.0, 4.0, shadow=False)
    for mx in range(-1050, 1051, 300):
        f.box("mullion", "black", float(mx), front, 0.0, 300.0, 12.0, 10.0)
        f.box("mullion_cap", "brass", float(mx), front, 300.0, 308.0, 14.0, 16.0)
    f.box("front_kick", "brass", -BLDG_L / 2.0 + 150.0, front + 3.0, 0.0, 26.0,
          BLDG_L - 300.0, 6.0)
    f.box("front_header", "black", 0.0, front, 290.0, 310.0, BLDG_L, 12.0)
    # entry: double glass doors with brass rails, standoff pulls, and a stone threshold
    for sx in (-1.0, 1.0):
        f.box("glass_door", "glass", sx * 75.0, front, 0.0, 250.0, 140.0, 4.0, shadow=False)
        f.box("door_rail", "brass", sx * 75.0, front + 1.0, 96.0, 112.0, 140.0, 5.0)
        f.cyl("door_pull", "steel", sx * 22.0, front + 6.0, 90.0, 150.0, 1.8)
        for mz in (100.0, 140.0):  # standoff mounts from the door face to the pull
            f.box("door_mount", "steel", sx * 22.0, front + 4.0, mz - 2.0, mz + 2.0, 4.0, 4.0)
    f.box("door_step", "stone", 0.0, front + 20.0, 0.0, 3.0, 340.0, 40.0)
    # marquee band across the front with neon trim top and bottom
    f.box("marquee", "black", 0.0, front + 8.0, 310.0, 390.0, BLDG_L + 120.0, 24.0)
    f.box("neon_marquee_top", neon, 0.0, front + 20.0, 390.0, 393.0, BLDG_L + 120.0, 3.0,
          shadow=False)
    f.box("neon_marquee_low", neon, 0.0, front + 20.0, 310.0, 313.0, BLDG_L + 120.0, 3.0,
          shadow=False)
    # roof slab with overhang, a brass fascia on its edge face, and a neon strip under it
    f.box("roof_slab", "black", 0.0, 0.0, 398.0, 414.0, BLDG_L + 160.0, BLDG_D + 120.0)
    f.box("roof_fascia", "brass", 0.0, 341.0, 398.0, 414.0, BLDG_L + 156.0, 6.0)
    f.box("neon_eave", neon, 0.0, 344.0, 400.0, 403.0, BLDG_L + 120.0, 2.0, shadow=False)
    bump("shells")


def sign_blade(f, name, neon):
    """The name blade over the marquee: two posts from the roof, a dark panel, a neon
    underline, and the name lit on both faces (each text 5.5 cm off its face)."""
    for lx in (-500.0, 500.0):
        f.box("sign_post", "black", lx, BLDG_D / 2.0 + 8.0, 414.0, 500.0, 10.0, 10.0)
    f.box("sign_blade", "black", 0.0, BLDG_D / 2.0 + 8.0, 424.0, 500.0, 1500.0, 8.0)
    f.box("sign_underline", neon, 0.0, BLDG_D / 2.0 + 8.0, 418.0, 421.0, 1500.0, 3.0,
          shadow=False)
    # lit back panels proud of both blade faces (a panel buried in the blade would not show)
    for sy in (-1.0, 1.0):
        f.box("warmstrip_backglow", "warmstrip", 0.0, BLDG_D / 2.0 + 8.0 + sy * 4.5, 430.0,
              494.0, 1420.0, 1.0, shadow=False)
    size = min(46.0, 1300.0 / max(1, len(name)))
    for sy, yaw in ((5.5, 90.0), (-5.5, 270.0)):
        f.text("sign_name", name, 0.0, BLDG_D / 2.0 + 8.0 + sy, 462.0, size, (255, 244, 225),
               yaw=yaw)
    bump("sign blades")


def booth(f, cx, fabric):
    """One private booth room behind the glass: back bench with backrest, pedestal table,
    a glowing wall screen on the back wall, and a warm ceiling strip."""
    back = -BLDG_D / 2.0 + 5.0
    f.box("booth_base", fabric, cx, back + 90.0, 0.0, 45.0, 520.0, 150.0)
    f.box("booth_back", fabric, cx, back + 22.0, 45.0, 140.0, 520.0, 40.0)
    for sx in (-1.0, 1.0):
        f.box("booth_arm", fabric, cx + sx * 250.0, back + 90.0, 45.0, 75.0, 24.0, 150.0)
        f.box("booth_cushion", "fabric_a", cx + sx * 125.0, back + 90.0, 45.0, 55.0, 220.0, 130.0)
    f.box("booth_tabletop", "stone", cx, back + 260.0, 72.0, 76.0, 380.0, 180.0)
    f.cyl("booth_pedestal", "black", cx, back + 260.0, 0.0, 72.0, 14.0)
    f.cyl("booth_foot", "black", cx, back + 260.0, 0.0, 4.0, 30.0)
    # glowing wall screen (the karaoke screen) with a dark bezel, on the back wall
    f.box("screen_bezel", "black", cx, back + 3.0, 150.0, 360.0, 440.0, 6.0)
    f.box("warmstrip_screen", "warmstrip", cx, back + 7.0, 160.0, 350.0, 420.0, 2.0,
          shadow=False)
    f.box("warmstrip_booth", "warmstrip", cx, back + 200.0, 372.0, 376.0, 480.0, 10.0,
          shadow=False)
    for sx in (-200.0, 200.0):  # drop rods hanging the strip from the roof slab
        f.rod("booth_drop", "black", cx + sx, back + 200.0, 387.0, 22.0, 1.5)
    bump("booths")


def divider(f, lx):
    """A divider fin between rooms: dark panel with a brass top rail."""
    f.box("room_divider", "black", lx, 0.0, 0.0, 260.0, 8.0, BLDG_D - 20.0)
    f.box("divider_rail", "brass", lx, 0.0, 260.0, 268.0, 10.0, BLDG_D - 20.0)
    bump("dividers")


def stage(f, cx, neon):
    """The small stage at the east end: a low platform, a backdrop panel with a neon
    outline on the back wall, two mic stands and two spot cans aimed at the platform."""
    back = -BLDG_D / 2.0 + 5.0
    f.box("stage_platform", "black", cx, back + 250.0, 0.0, 30.0, 440.0, 440.0)
    f.box("stage_edge", "brass", cx, back + 465.0, 0.0, 30.0, 440.0, 6.0)
    f.box("stage_step", "stone", cx, back + 490.0, 0.0, 15.0, 120.0, 40.0)
    f.box("stage_backdrop", "black", cx, back + 12.0, 30.0, 310.0, 440.0, 16.0)
    for lx, z0, z1, horizontal in ((0.0, 300.0, 304.0, True), (-216.0, 40.0, 300.0, False),
                                   (216.0, 40.0, 300.0, False)):
        if horizontal:
            f.box("neon_stage", neon, cx + lx, back + 22.0, z0, z1, 440.0, 3.0, shadow=False)
        else:
            f.box("neon_stage", neon, cx + lx, back + 22.0, z0, z1, 3.0, 3.0, shadow=False)
    for sx in (-120.0, 120.0):  # mic stands: disc base, pole, head
        f.cyl("mic_base", "black", cx + sx, back + 330.0, 30.0, 33.0, 12.0)
        f.cyl("mic_pole", "black", cx + sx, back + 330.0, 33.0, 183.0, 1.8)
        f.ell("mic_head", "black", cx + sx, back + 330.0, 190.0, 6.0, 6.0, 7.0)
    for sx in (-160.0, 160.0):  # spot cans on yoke posts, tilted up at the platform
        f.cyl("spot_post", "black", cx + sx, back + 420.0, 30.0, 130.0, 3.0)
        f.cyl("spot_can", "black", cx + sx, back + 420.0, 130.0, 165.0, 9.0,
              yaw=0.0, pitch=-35.0)
        f.cyl("bulb_spot_lens", "bulb", cx + sx * 0.97, back + 408.0, 158.0, 162.0, 7.5,
              yaw=0.0, pitch=-35.0, shadow=False)
    bump("stages")


def bar(f, cx, neon):
    """The cocktail bar at the west end: counter with a stone top and kick, a back bar on
    the back wall with two lit shelves of bottles, a glowing menu panel, a neon top strip,
    and three stools."""
    back = -BLDG_D / 2.0 + 5.0
    f.box("bar_counter", "black", cx, back + 330.0, 0.0, 110.0, 440.0, 60.0)
    f.box("bar_top", "stone", cx, back + 330.0, 110.0, 114.0, 460.0, 80.0)
    f.box("bar_kick", "black", cx, back + 303.0, 0.0, 12.0, 432.0, 4.0)
    # glowing menu panel on the counter's customer face, clear of the back-bar shelves
    f.box("menu_panel", "warmstrip", cx, back + 360.75, 40.0, 110.0, 1.5, 200.0, shadow=False)
    f.box("bar_backbar", "black", cx, back + 8.0, 0.0, 240.0, 440.0, 14.0)
    f.box("warmstrip_backbar", "warmstrip", cx, back + 16.0, 12.0, 232.0, 420.0, 1.5,
          shadow=False)
    for i, sz in enumerate((80.0, 160.0)):        # shelves stand 5 mm off the back bar (tight mount, never a coplanar face) and cross
        # the backglow strip the way real bar shelves cross their LED strips
        f.box("bar_shelf", "steel", cx, back + 27.5, sz, sz + 3.0, 400.0, 24.0)
        for k in range(9):
            h = 14.0 + ((i * 5 + k * 3) % 9)
            f.cyl("bottle_row", "bottle", cx - 176.0 + k * 44.0, back + 27.5, sz + 3.0,
                  sz + 3.0 + h, 3.0, shadow=False)
    f.box("neon_bartop", neon, cx, back + 8.0, 240.0, 243.0, 440.0, 16.0, shadow=False)
    for i, sx in enumerate((-140.0, 0.0, 140.0)):
        f.cyl("stool_leg", "black", cx + sx, back + 440.0, 0.0, 72.0, 2.5)
        f.cyl("stool_seat", ("fabric_a", "fabric_b", "fabric_c")[i % 3], cx + sx,
              back + 440.0, 72.0, 78.0, 20.0)
        f.cyl("stool_ring", "steel", cx + sx, back + 440.0, 24.0, 26.0, 9.0)
    bump("bars")


def rope_queue(f, deck_front):
    """A brass-post rope queue on the forecourt guiding to the doors (Strip decks only:
    the Neon decks are too tight to the promenade walk for a queue)."""
    for lx, ly in ((-260.0, 480.0), (260.0, 480.0), (-260.0, 700.0), (260.0, 700.0)):
        if ly > deck_front - 60.0:
            continue
        f.cyl("rope_base", "black", lx, ly, 0.0, 4.0, 14.0)
        f.cyl("rope_post", "brass", lx, ly, 4.0, 100.0, 3.0)
        f.ell("rope_knob", "brass", lx, ly, 102.0, 4.5, 4.5, 4.5)
    for (ax, ay), (bx, by) in (((-260.0, 480.0), (260.0, 480.0)),
                               ((-260.0, 480.0), (-260.0, 700.0)),
                               ((260.0, 480.0), (260.0, 700.0))):
        if ay > deck_front - 60.0 or by > deck_front - 60.0:
            continue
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


def forecourt(b, f, oz, deck_front, with_queue):
    """Two light posts with a string run across the front, lantern posts flanking the
    doors, planters on the deck corners, and (Strip only) the rope queue."""
    for ex in (-1.0, 1.0):
        px = ex * (DECK_L / 2.0 - 200.0)
        f.box("light_base", "black", px, deck_front - 80.0, 0.0, 6.0, 18.0, 18.0)
        f.cyl("light_post", "black", px, deck_front - 80.0, 6.0, 320.0, 3.0)
        f.ell("bulb_post_head", "bulb", px, deck_front - 80.0, 328.0, 6.0, 6.0, 7.0, shadow=False)
    string_run(b, f, oz, -DECK_L / 2.0 + 200.0, DECK_L / 2.0 - 200.0, deck_front - 80.0, 318.0)
    # lanterns stay on the deck even on the tight Neon decks
    lantern_ly = min(BLDG_D / 2.0 + 130.0, deck_front - 90.0)
    for sx in (-1.0, 1.0):
        f.box("entry_base", "black", sx * 260.0, lantern_ly, 0.0, 6.0, 16.0, 16.0)
        f.cyl("entry_pole", "black", sx * 260.0, lantern_ly, 6.0, 170.0, 3.0)
        f.cyl("bulb_entry_head", "bulb", sx * 260.0, lantern_ly, 170.0, 184.0, 7.0,
              shadow=False)
        f.cyl("entry_cap", "black", sx * 260.0, lantern_ly, 184.0, 190.0, 9.0)
    for px, py in ((-DECK_L / 2.0 + 90.0, deck_front - 90.0),
                   (DECK_L / 2.0 - 90.0, deck_front - 90.0),
                   (-DECK_L / 2.0 + 90.0, -DECK_BACK + 90.0),
                   (DECK_L / 2.0 - 90.0, -DECK_BACK + 90.0)):
        f.cyl("planter_body", "planter", px, py, 0.0, 54.0, 30.0)
        f.cyl("planter_lip", "planter", px, py, 54.0, 60.0, 33.0)
        f.cyl("planter_soil", "soil", px, py, 60.0, 62.0, 26.0)
        f.mesh("planter_shrub", None, SHRUB, px, py, 62.0, yaw=15.0, s=1.0)
    bump("planters", 4)
    bump("forecourt lights")
    if with_queue:
        rope_queue(f, deck_front)


# ------------------------------------------------------------------ siting
def read_promenades():
    """The canal promenades from job 42's json: (x0, x1, band centre y)."""
    with open(BLOCKS_JSON, encoding="utf-8") as fh:
        data = json.load(fh)
    walks = [w for w in data.get("walks", []) if w.get("kind") == "canal_promenade"]
    if len(walks) < 4:
        raise RuntimeError(f"bayx_east_blocks.json has {len(walks)} canal promenades, need 4")
    out = []
    for w in walks:
        x0, x1, y0, y1 = (float(v) for v in w["rect"])
        band = 1690.0 if (y0 + y1) / 2.0 > 0 else -1690.0
        out.append((x0, x1, band))
    log(f"promenades: {len(out)} canal promenades read from bayx_east_blocks.json")
    return out


def clear_of_junctions(cx):
    """True when cx keeps JUNCTION_KEEP clear of every Strip avenue band."""
    for ax0, ax1 in AVENUES_X:
        if cx + 1350.0 + JUNCTION_KEEP > ax0 and ax1 > cx - 1350.0 - JUNCTION_KEEP:
            return False
    return True


def try_site(clear, cx, cy, yaw, deck_front, flat_tol, what):
    """(ok, reason, info). info is (pz, min_under, claim box) when the site fits and is clear."""
    x0, x1 = cx - DECK_L / 2.0, cx + DECK_L / 2.0
    y0, y1 = cy - DECK_BACK, cy + deck_front
    zs = []
    for gx in (x0, cx, x1):
        for gy in (y0, (y0 + y1) / 2.0, y1):
            z = clear.ground(gx, gy)
            if z is None:
                return False, f"no ground at ({gx:.0f},{gy:.0f})", None
            if abs(z - DP.WATER_Z) <= WATER_TOL:
                return False, f"water under ({gx:.0f},{gy:.0f})", None
            zs.append(z)
    if max(zs) - min(zs) > flat_tol:
        return False, f"ground varies {max(zs) - min(zs):.0f} cm over limit {flat_tol:.0f}", None
    pz = max(zs) + 8.0
    if not clear.is_clear(x0 - 60.0, x1 + 60.0, y0 - 60.0, y1 + 150.0, min(zs) - 10.0,
                          pz + CLEAR_TOP, margin=100.0, what=what):
        why = clear.blocked_by(x0 - 60.0, x1 + 60.0, y0 - 60.0, y1 + 150.0, min(zs) - 10.0,
                               pz + CLEAR_TOP, margin=100.0) or "blocked"
        job = job_of(why)
        return False, f"blocked by {why}" + (f" (job {job})" if job else ""), None
    return True, "", (pz, min(zs) - 4.0 - pz,
                      (x0 - 60.0, x1 + 60.0, y0 - 60.0, y1 + 150.0, min(zs) - 10.0, pz + CLEAR_TOP))


def build_lounge(b, cx, cy, yaw, pz, min_under, name, neon, fabric, deck_front, with_queue):
    """The whole lounge on its deck frame (deck top pz)."""
    f = Frame(b, cx, cy, pz, yaw)
    deck(f, min_under, neon, deck_front)
    shell(f, neon)
    sign_blade(f, name, neon)
    booth(f, -360.0, fabric)
    booth(f, 380.0, "fabric_a" if fabric != "fabric_a" else "fabric_b")
    divider(f, -660.0)
    divider(f, -20.0)
    divider(f, 660.0)
    stage(f, -900.0, neon)
    bar(f, 900.0, neon)
    forecourt(b, f, pz, deck_front, with_queue)
    f.light(f"{name}_in", 0.0, 0.0, 300.0, 150.0, 1200.0)
    f.light(f"{name}_court", 0.0, min(BLDG_D / 2.0 + 300.0, deck_front - 80.0), 260.0,
            100.0, 900.0, rgb=(255, 190, 170))


# ------------------------------------------------------------------ run
def run():
    load_materials()  # before anything is destroyed: a missing material stops the run
    read_prefix_jobs()
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    proms = read_promenades()
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    batch = Batch()
    built = []

    south_proms = sorted([w for w in proms if w[2] < 0], key=lambda w: w[0])
    north_proms = sorted([w for w in proms if w[2] > 0], key=lambda w: w[0])

    groups = []
    # Strip north frontage (S4 blocks face the boulevard): sweep A, B, C blocks.
    cands = []
    for rx0, rx1 in STRIP_N_RANGES:
        x = rx0
        while x <= rx1 + 1.0:
            if clear_of_junctions(x):
                cands.append((x, STRIP_N_Y, 180.0, DECK_FRONT_STRIP, STRIP_FLAT, True))
            x += 300.0
    groups.append(("strip_n", cands))
    # Strip south frontage (S5 blocks face the boulevard).
    cands = []
    for rx0, rx1 in STRIP_S_RANGES:
        x = rx0
        while x <= rx1 + 1.0:
            if clear_of_junctions(x):
                cands.append((x, STRIP_S_Y, 0.0, DECK_FRONT_STRIP, STRIP_FLAT, True))
            x += 300.0
    groups.append(("strip_s", cands))
    # Neon south bank promenades (face the canal): sweep west to east.
    cands = []
    for x0, x1, band in south_proms:
        x = x0 + END_INSET
        while x <= x1 - END_INSET + 1.0:
            cands.append((x, band, 0.0, DECK_FRONT_NEON, NEON_FLAT, False))
            x += 300.0
    groups.append(("neon_s", cands))
    # Neon north bank promenades (face the canal): sweep west to east.
    cands = []
    for x0, x1, band in north_proms:
        x = x0 + END_INSET
        while x <= x1 - END_INSET + 1.0:
            cands.append((x, band, 180.0, DECK_FRONT_NEON, NEON_FLAT, False))
            x += 300.0
    groups.append(("neon_n", cands))

    for (key, name, neon, fabric), (gkey, cands) in zip(LOUNGES, groups):
        assert key == gkey, f"lounge/group order slipped: {key} vs {gkey}"
        log(f"{name} ({key}): {len(cands)} candidates")
        placed = False
        for cx, cy, yaw, deck_front, flat_tol, with_queue in cands:
            what = f"lounge {name} at ({cx:.0f},{cy:.0f})"
            ok, reason, info = try_site(clear, cx, cy, yaw, deck_front, flat_tol, what)
            if not ok:
                log(f"  candidate x {cx:.0f}: {reason}")
                continue
            pz, min_under, claim_box = info
            local = Batch()
            snap = dict(COUNT)
            try:
                build_lounge(local, cx, cy, yaw, pz, min_under, name, neon, fabric,
                             deck_front, with_queue)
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
    log(f"lounges built: {len(built)}/4 " + (", ".join(f"{n} ({x:.0f},{y:.0f})" for n, x, y, _ in built)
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
