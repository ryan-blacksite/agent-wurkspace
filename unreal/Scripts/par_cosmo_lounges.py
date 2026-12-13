"""par_cosmo_lounges: Space-themed cocktail lounges in the Neon District (job 701).

SWARM.md job row 701, word for word:
"| 701 | `par_cosmo_lounges` | Space-themed cocktail lounges in the Neon District: domed ceilings
with star lights, curved white booths, a glowing bar, a telescope window | `pcsmx_` |
`City/Paradise/CosmoLounges` |  | open |"

Governing text (SWARM.md "Paradise layer 5 (697-716, Dec 13)" with the rules of 650-669,
plus "City build-out", "Outside cleanup" and RULES.md "City build-out rules"): additions only,
your own prefix and folder, `city_clear.Clearance` before every piece, stand on
`clear.ground(x, y)` (and where that finds nothing usable, skip the spot and log it), invented
names, no people, no real brands, no browns on furniture, never Ryan's tower, clear of every
earlier job's pieces. Every RULES.md pass holds (bug pass, cleanup pass, photoreal bar,
cross-check by another AI family). No final pass.

What it builds (label prefix pcsmx_, folder City/Paradise/CosmoLounges; engine shapes and
existing materials only, instanced one actor per part, no new assets, nothing hidden, nothing
removed except its own prefix):
- Up to three cosmo lounge pavilions, one per Neon District block interior (SW, SE, NW from
  job 42's bayx_east_blocks.json; the NE globe block is job 69's and is never touched). Each
  lounge is a 26 m stargazer pavilion: a stepped dome over the main room with star lights under
  every step, two curved white booth arcs with tables, a glowing cocktail bar with a lit back
  bar, and a glass telescope bay with a brass telescope pointed at the sky.
- Placement is found at run time: candidate centres on a grid inside each block (well inside
  the block line, clear of the canal promenades, the waterfront walks and Lumen Avenue), each
  with a 3 x 3 ground sample (spread limit for the flat slab, never water) and a Clearance
  check over the whole deck footprint up to 9 m; blocked or ungrounded candidates are skipped
  and logged (with the blocking job where known), and the first clear one per block is built
  and claimed. A block with no clear stretch is skipped and logged.

Run in the live editor (PC session only, after jobs 42-44 and 69):
    py "Scripts/par_cosmo_lounges.py"
Log: par_cosmo_lounges.txt next to this script. Safe to re-run: it destroys every pcsmx_ actor first.
"""

import json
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

P = "pcsmx_"
FOLDER = "City/Paradise/CosmoLounges"
BLOCKS_JSON = os.path.join(HERE, "bayx_east_blocks.json")
SWARM_MD = os.path.join(HERE, "..", "Jobs", "SWARM.md")
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"
ROUND_PLANTER = "/Game/City/StreetLife/SM_Lifex_RoundPlanter"

SF = "/Game/City/Storefronts/"
SFM = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
NX = "/Game/Bay/East/Infill/"
# Existing materials only, first choice first. Every path was checked against unreal/Content on
# this branch. A key with no loadable path stops the run before anything is destroyed (RULES.md item 8).
MATS = {
    "glass": [SF + "M_SF_Glass"],
    "glass_dark": [NX + "M_Neix_GlassDark", SF + "M_SF_GlassUpper"],
    "black": [SFM + "MI_SF_BlackMetal", SF + "M_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel"],
    "chrome": ["/Game/City/Traffic/M_Traf_Chrome"],
    "brass": [SF + "M_SF_BrassGold"],
    "bottle": [SF + "M_SF_Bottle"],
    "warmstrip": [SF + "M_SF_WarmStrip"],
    "bulb": [LX + "M_Lifex_BulbWarm"],
    "star": ["/Game/City/Signage/M_SGN_GlowCool", LX + "M_Lifex_BulbWarm"],
    "wire": [LX + "M_Lifex_Wire"],
    "pave": [LX + "M_Lifex_PaverField"],
    "inlay": [LX + "M_Lifex_PaverBorder"],
    "stone": ["/Game/City/Plazas/M_PLZ_Stone"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "soil": [LX + "M_Lifex_Soil"],
    "white": [NX + "M_Neix_Porcelain", "/Game/City/Plazas/M_PLZ_White"],
    "fabric_a": [LX + "M_Lifex_UmbCream"],
    "fabric_b": [LX + "M_Lifex_UmbNavy"],
    "neon_cyan": [SF + "M_SF_NeonCyan"],
    "neon_pink": [SF + "M_SF_NeonPink"],
    "neon_amber": [SF + "M_SF_NeonAmber"],
    "neon_violet": [NX + "M_Neix_NeonViolet"],
}
TEXT_NEON = "/Game/City/Storefronts/M_SF_TextNeon"
TEXT_PLAIN = "/Game/City/Storefronts/M_SF_Text"

# One lounge per block at most (block key, invented name, neon key). Names are invented and
# collide with no Neon, hangout or paradise name on main.
LOUNGES = [
    ("SW", "LUNAR TIDE", "neon_cyan"),
    ("SE", "NEBULA ROOM", "neon_violet"),
    ("NW", "ORBITAL", "neon_pink"),
]

BLDG_L, BLDG_D = 2600.0, 1400.0   # pavilion: 26 m along x, 14 m deep
DECK_L = 3200.0                    # deck length along x
DECK_BACK = 500.0                  # deck behind the pavilion back wall
DECK_FRONT = 700.0                 # forecourt depth past the glass front
DOME_R = 640.0                     # dome base radius (stays inside the 14 m-deep shell)
DOME_Z0 = 380.0                    # dome springs from this height above the deck
CLEAR_TOP = 950.0                  # footprint checked from the ground up to this height
FLAT_TOL = 80.0                    # max ground spread under a deck (flat slab)
WATER_TOL = 5.0
EDGE_KEEP = 800.0                  # footprint stays this far inside the block line
GRID_STEP = 400.0                  # candidate grid spacing
MAX_LIGHTS = 12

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
    for path in (SHRUB, ROUND_PLANTER, CUBE, CYL, SPHERE):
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
                if prefix and prefix != P and prefix != "none":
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


NO_SHADOW = ("neon_", "glass_", "warmstrip_", "bulb_", "star_", "wire_", "menu_", "bottle_")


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

    def mesh(self, label, mk, path, x, y, z, yaw=0.0, s=1.0, shadow=True):
        self._put(label, path, mk, xform(x, y, z, yaw, 0.0, 0.0, s, s, s), shadow)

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
    """A small point light, no shadows (Map Check: no shadows a light doesn't need)."""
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
    """A local frame: lx along the block frontage, ly across it (front is +ly), z up from oz (deck top)."""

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
def deck(f, min_under, neon):
    """The lounge's own stone deck: a skirt from under the lowest traced ground to 1.5 cm
    under the paver top, pavers inset 60, a darker inlay before the glass, a kerb ring on
    the front and both ends (the back sits near the block interior), neon toe strips on both
    long faces, and a shallow entry ramp at the front centre."""
    depth = DECK_BACK + BLDG_D + DECK_FRONT
    cy = (DECK_FRONT - DECK_BACK) / 2.0
    f.box("deck_base", "stone", 0.0, cy, min_under, -1.5, DECK_L, depth)
    f.box("deck_pave", "pave", 0.0, cy, -1.5, 0.0, DECK_L - 120.0, depth - 120.0)
    f.box("deck_inlay", "inlay", 0.0, BLDG_D / 2.0 - 100.0, 0.0, 1.2, BLDG_L - 240.0, 44.0,
          shadow=False)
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
    front with mullion fins and double doors, a marquee band with neon trim, and a roof ring
    the dome springs from, with a neon strip under the eave."""
    back, front = -BLDG_D / 2.0, BLDG_D / 2.0
    # back wall: dark panels on a brass skirt, brass coping on top
    f.box("wall_back", "black", 0.0, back, 0.0, 380.0, BLDG_L, 10.0)
    f.box("wall_skirt", "brass", 0.0, back + 6.0, 0.0, 26.0, BLDG_L, 14.0)
    f.box("wall_cope", "brass", 0.0, back, 380.0, 388.0, BLDG_L, 14.0)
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
    for px in (-1165.0, -975.0, -675.0, -375.0, -185.0, 185.0, 375.0, 675.0, 975.0, 1165.0):
        w = 80.0 if abs(px) in (185.0, 1165.0) else 300.0
        f.box("glass_front", "glass", px, front, 26.0, 290.0, w, 4.0, shadow=False)
    for mx in list(range(-1200, 1201, 300)) + [-150.0, 150.0]:
        f.box("mullion", "black", float(mx), front, 0.0, 300.0, 12.0, 10.0)
        f.box("mullion_cap", "brass", float(mx), front, 300.0, 308.0, 14.0, 16.0)
    # corner columns close the front to the side walls
    for ex in (-1.0, 1.0):
        f.box("corner_post", "black", ex * 1253.0, front, 0.0, 300.0, 94.0, 10.0)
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
    f.box("marquee", "black", 0.0, front + 8.0, 310.0, 380.0, BLDG_L + 120.0, 24.0)
    f.box("neon_marquee_top", neon, 0.0, front + 20.0, 380.0, 383.0, BLDG_L + 120.0, 3.0,
          shadow=False)
    f.box("neon_marquee_low", neon, 0.0, front + 20.0, 310.0, 313.0, BLDG_L + 120.0, 3.0,
          shadow=False)
    bump("shells")


def sign_blade(f, name, neon):
    """The name blade over the marquee: two posts from the roof ring, a dark panel, a neon
    underline, and the name lit on both faces (each text 5.5 cm off its face)."""
    front = BLDG_D / 2.0
    for lx in (-500.0, 500.0):
        f.box("sign_post", "black", lx, front + 8.0, 372.0, 500.0, 10.0, 10.0)
    f.box("sign_blade", "black", 0.0, front + 8.0, 424.0, 500.0, 1500.0, 8.0)
    f.box("sign_underline", neon, 0.0, front + 8.0, 421.0, 424.0, 1500.0, 3.0,
          shadow=False)
    # lit back panels proud of both blade faces (a panel buried in the blade would not show)
    for sy in (-1.0, 1.0):
        f.box("warmstrip_backglow", "warmstrip", 0.0, front + 8.0 + sy * 4.5, 430.0,
              494.0, 1420.0, 1.0, shadow=False)
    size = min(46.0, 1300.0 / max(1, len(name)))
    for sy, yaw in ((5.5, 90.0), (-5.5, 270.0)):
        f.text("sign_name", name, 0.0, front + 8.0 + sy, 462.0, size, (255, 244, 225),
               yaw=yaw)
    bump("sign blades")


def dome(f, rng, neon):
    """The stepped stargazer dome over the main room: open polygonal rings (12 segments
    each) shrinking from the roof ring up to an oculus, so the room sees up through the
    dome to the sky; brass ribs on every ring, a neon ring under the eave, and star lights
    tucked under each ring's inner ledge."""
    cx, cy = 0.0, 0.0
    rings = 8
    r_top = 120.0
    step = (DOME_R - r_top) / rings
    band = 320.0 / rings  # 40 cm bands up to z 700
    widths = []
    for i in range(rings):
        r_out = DOME_R - i * step
        r_in = r_out - (step + 10.0)
        widths.append((r_out, r_in))
        z0 = DOME_Z0 + i * (band + 2.0)  # 2 cm shadow gap between rings, never coplanar
        r_mid = (r_out + r_in) / 2.0
        chord = 2.0 * r_mid * math.sin(math.pi / 12.0) + 4.0
        for k in range(12):
            a = math.radians(k * 30.0 + i * 7.5)
            px, py = cx + r_mid * math.cos(a), cy + r_mid * math.sin(a)
            f.boxc("dome_ring", "black", px, py, z0 + band / 2.0, chord, step + 10.0, band,
                   yaw=math.degrees(a) + 90.0)  # long axis along the ring tangent
        # brass ribs: 8 short radial fins per ring, standing proud of the ring faces
        for k in range(8):
            a = math.radians(22.5 + k * 45.0 + i * 11.0)
            rx, ry = cx + (r_out + 4.0) * math.cos(a), cy + (r_out + 4.0) * math.sin(a)
            f.boxc("dome_rib", "brass", rx, ry, z0 + band / 2.0, 10.0, 10.0, band + 6.0,
                   yaw=-math.degrees(a))
    top_z = DOME_Z0 + rings * (band + 2.0) - 2.0
    # cap disc, brass rim, and a glass oculus with a neon halo
    f.cyl("dome_cap", "black", cx, cy, top_z, top_z + 24.0, r_top)
    f.cyl("dome_oculus", "glass", cx, cy, top_z + 24.0, top_z + 32.0, r_top - 30.0)
    f.cyl("dome_finial", "brass", cx, cy, top_z + 32.0, top_z + 90.0, 8.0)
    f.ell("dome_beacon", "star", cx, cy, top_z + 98.0, 12.0, 12.0, 12.0, shadow=False)
    f.cyl("dome_halo", neon, cx, cy, top_z - 4.0, top_z + 2.0, r_top + 12.0, shadow=False)
    # neon ring under the eave where the dome meets the roof ring
    f.cyl("dome_eave_neon", neon, cx, cy, DOME_Z0 - 8.0, DOME_Z0 - 4.0, DOME_R + 18.0,
          shadow=False)
    # star lights: small emissive orbs hanging from short drop rods under each ring's
    # inner ledge, in the open air of the dome (never inside a ring segment)
    for i, (r_out, r_in) in enumerate(widths):
        z0 = DOME_Z0 + i * (band + 2.0)
        n = 10 if i < 4 else 7
        for k in range(n):
            a = rng.uniform(0.0, 2.0 * math.pi) + i * 0.7
            rr = rng.uniform(r_in + 8.0, r_out - 8.0)
            sx, sy = cx + rr * math.cos(a), cy + rr * math.sin(a)
            sr = rng.uniform(2.5, 4.5)
            f.cyl("star_drop", "black", sx, sy, z0 - 14.0, z0, 1.0, shadow=False)
            f.ell("star_light", "star", sx, sy, z0 - 14.0 - sr - 1.0, sr, sr, sr,
                  shadow=False)
    bump("domes")
    bump("star lights", sum(10 if i < 4 else 7 for i in range(rings)))


def booth_arc(f, cx, cy, yaw_deg, fabric):
    """One curved white booth: a 7-segment arc (radius 260) of white seat blocks with
    backrests, cream cushions, brass foot rail, a round stone table in the middle and a
    warm pendant over it."""
    a0 = math.radians(yaw_deg)
    segs = 7
    span = math.pi
    for k in range(segs):
        a = a0 - span / 2.0 + span * k / (segs - 1)
        px, py = cx + 260.0 * math.cos(a), cy + 260.0 * math.sin(a)
        seg_yaw = math.degrees(a) + 90.0  # long axis along the arc tangent
        # seat block, backrest behind it (away from the arc centre), cushion on top
        bx, by = px - 46.0 * math.cos(a), py - 46.0 * math.sin(a)
        f.boxc("booth_seat", "white", px, py, 45.0, 150.0, 90.0, 45.0, yaw=seg_yaw)
        f.boxc("booth_back", "white", bx, by, 95.0, 150.0, 30.0, 100.0, yaw=seg_yaw)
        f.boxc("booth_cushion", fabric, px, py, 70.0, 132.0, 76.0, 10.0, yaw=seg_yaw)
    # brass foot rail following the arc at the seat fronts: short straight boxes between
    # the segment joints (plan rotations only, never a pitched cylinder), on low posts
    joints = []
    for k in range(segs + 1):
        a = a0 - span / 2.0 + span * k / segs
        joints.append((cx + 200.0 * math.cos(a), cy + 200.0 * math.sin(a)))
    for jx, jy in joints:
        f.boxc("booth_rail_post", "brass", jx, jy, 7.0, 4.0, 4.0, 14.0)
    for (ax, ay), (bx2, by2) in zip(joints, joints[1:]):
        mx, my = (ax + bx2) / 2.0, (ay + by2) / 2.0
        ln = math.hypot(bx2 - ax, by2 - ay) + 4.0
        f.boxc("booth_rail", "brass", mx, my, 15.0, ln, 4.0, 4.0,
               yaw=math.degrees(math.atan2(by2 - ay, bx2 - ax)))
    # round stone table on a steel pedestal in the arc's middle
    f.cyl("booth_tabletop", "stone", cx, cy, 72.0, 76.0, 110.0)
    f.cyl("booth_pedestal", "black", cx, cy, 0.0, 72.0, 10.0)
    f.cyl("booth_candle", "bulb", cx, cy, 76.0, 90.0, 3.5, shadow=False)
    # pendant over the table: rod up into the dome's second ring and a glowing disc
    f.cyl("booth_pend_rod", "black", cx, cy, 340.0, DOME_Z0 + 46.0, 1.6)
    f.cyl("booth_pend_disc", "bulb", cx, cy, 328.0, 340.0, 16.0, shadow=False)
    bump("booth arcs")


def bar(f, cx, neon):
    """The glowing cocktail bar on the back wall: counter with a stone top and kick, a neon
    glow strip on its customer face, a back bar with two lit shelves of bottles, a glowing
    menu panel, a neon top strip, and four stools."""
    back = -BLDG_D / 2.0 + 5.0
    f.box("bar_counter", "black", cx, back + 330.0, 0.0, 110.0, 640.0, 60.0)
    f.box("bar_top", "stone", cx, back + 330.0, 110.0, 114.0, 660.0, 80.0)
    f.box("bar_kick", "black", cx, back + 303.0, 0.0, 12.0, 632.0, 4.0)
    # glowing menu panel on the counter's customer face, clear of the back-bar shelves
    f.box("menu_panel", "warmstrip", cx, back + 360.75, 40.0, 110.0, 1.5, 260.0, shadow=False)
    # neon glow strip flush on the counter front face (proud 0.5 cm, never floating)
    f.box("bar_glow", neon, cx, back + 363.5, 88.0, 96.0, 630.0, 3.0, shadow=False)
    f.box("bar_backbar", "black", cx, back + 8.0, 0.0, 240.0, 640.0, 14.0)
    f.box("warmstrip_backbar", "warmstrip", cx, back + 16.0, 12.0, 232.0, 620.0, 1.5,
          shadow=False)
    for i, sz in enumerate((80.0, 160.0)):  # shelves stand 5 mm off the back bar and cross
        # the backglow strip the way real bar shelves cross their LED strips
        f.box("bar_shelf", "steel", cx, back + 27.5, sz, sz + 3.0, 600.0, 24.0)
        for k in range(12):
            h = 14.0 + ((i * 5 + k * 3) % 9)
            f.cyl("bottle_row", "bottle", cx - 264.0 + k * 48.0, back + 27.5, sz + 3.0,
                  sz + 3.0 + h, 3.0, shadow=False)
    f.box("neon_bartop", neon, cx, back + 8.0, 240.0, 243.0, 640.0, 16.0, shadow=False)
    for i, sx in enumerate((-210.0, -70.0, 70.0, 210.0)):
        f.cyl("stool_leg", "black", cx + sx, back + 440.0, 0.0, 72.0, 2.5)
        f.cyl("stool_seat", ("fabric_a", "fabric_b", "fabric_b", "fabric_a")[i], cx + sx,
              back + 440.0, 72.0, 78.0, 20.0)
        f.cyl("stool_ring", "steel", cx + sx, back + 440.0, 24.0, 26.0, 9.0)
    bump("bars")


def telescope_bay(f, neon):
    """The telescope window: a glass bay bumped out of the east wall with a brass
    zenith telescope on a pier mount aimed straight up through the open roof slot."""
    ex = BLDG_L / 2.0
    cy = -100.0
    # glass bump-out: floor tray, three glass walls, flat roof ring (open slot over the scope)
    f.box("scope_tray", "black", ex + 130.0, cy, 0.0, 12.0, 260.0, 420.0)
    for sy in (-1.0, 1.0):
        f.box("scope_glass_side", "glass", ex + 130.0, cy + sy * 205.0, 12.0, 300.0, 260.0, 4.0,
              shadow=False)
    f.box("scope_glass_end", "glass", ex + 260.0, cy, 12.0, 300.0, 4.0, 420.0, shadow=False)
    for sy in (-1.0, 1.0):  # roof halves leave a 120 cm slot open to the sky over the scope
        f.box("scope_roof", "black", ex + 130.0, cy + sy * 150.0, 300.0, 312.0, 280.0, 110.0)
    f.box("scope_sill", "brass", ex + 260.0, cy, 300.0, 308.0, 8.0, 424.0)
    f.box("scope_neon", neon, ex + 130.0, cy, 12.0, 15.0, 264.0, 424.0, shadow=False)
    # zenith telescope on a pier mount: three splayed feet on the lit tray, a brass
    # column, and a vertical tube aimed straight up through the roof slot, glowing lens
    # on top
    tx, ty = ex + 130.0, cy
    for k in range(3):
        a = math.radians(90.0 + k * 120.0)
        f.boxc("scope_foot", "brass", tx + 42.0 * math.cos(a), ty + 42.0 * math.sin(a), 16.0,
               60.0, 12.0, 8.0, yaw=math.degrees(a))
    f.cyl("scope_column", "brass", tx, ty, 8.0, 100.0, 6.0)
    f.ell("scope_mount", "black", tx, ty, 108.0, 12.0, 12.0, 10.0)
    f.cyl("scope_tube", "brass", tx, ty, 115.0, 265.0, 11.0)
    f.cyl("scope_collar", "black", tx, ty, 250.0, 258.0, 12.5)
    f.cyl("star_lens", "star", tx, ty, 265.0, 269.0, 9.5, shadow=False)
    f.cyl("scope_eyepiece", "black", tx, ty, 92.0, 112.0, 4.0)
    bump("telescope bays")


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
    """Light posts with a string run across the forecourt past the glass, lantern posts
    flanking the doors, and round planters with shrubs on the deck corners."""
    front = BLDG_D / 2.0
    post_ly = front + DECK_FRONT - 180.0
    for ex in (-1.0, 1.0):
        px = ex * (DECK_L / 2.0 - 200.0)
        f.box("light_base", "black", px, post_ly, 0.0, 6.0, 18.0, 18.0)
        f.cyl("light_post", "black", px, post_ly, 6.0, 320.0, 3.0)
        f.ell("bulb_post_head", "bulb", px, post_ly, 328.0, 6.0, 6.0, 7.0, shadow=False)
    string_run(b, f, oz, -DECK_L / 2.0 + 200.0, DECK_L / 2.0 - 200.0, post_ly, 318.0)
    lantern_ly = front + 130.0
    for sx in (-1.0, 1.0):
        f.box("entry_base", "black", sx * 260.0, lantern_ly, 0.0, 6.0, 16.0, 16.0)
        f.cyl("entry_pole", "black", sx * 260.0, lantern_ly, 6.0, 170.0, 3.0)
        f.cyl("bulb_entry_head", "bulb", sx * 260.0, lantern_ly, 170.0, 184.0, 7.0,
              shadow=False)
        f.cyl("entry_cap", "black", sx * 260.0, lantern_ly, 184.0, 190.0, 9.0)
    for px, py in ((-DECK_L / 2.0 + 120.0, front + DECK_FRONT - 110.0),
                   (DECK_L / 2.0 - 120.0, front + DECK_FRONT - 110.0),
                   (-DECK_L / 2.0 + 120.0, -BLDG_D / 2.0 - DECK_BACK + 110.0),
                   (DECK_L / 2.0 - 120.0, -BLDG_D / 2.0 - DECK_BACK + 110.0)):
        f.mesh("planter_pot", None, ROUND_PLANTER, px, py, 0.0, yaw=15.0, s=1.0)
        f.cyl("planter_soil", "soil", px, py, 38.0, 42.0, 44.0)
        f.mesh("planter_shrub", None, SHRUB, px, py, 42.0, yaw=40.0, s=1.1)
    bump("planters", 4)
    bump("forecourt lights")


# ------------------------------------------------------------------ siting
def read_blocks():
    """The Neon District block rectangles from job 42's json, minus the NE globe block
    (job 69's globe plaza owns it)."""
    with open(BLOCKS_JSON, encoding="utf-8") as fh:
        data = json.load(fh)
    rects = {}
    for blk in data.get("blocks", []):
        if blk.get("name") == "NE":
            continue
        rects[blk["name"]] = (float(blk["x0"]), float(blk["x1"]),
                              float(blk["y0"]), float(blk["y1"]))
    if not rects:
        raise RuntimeError("bayx_east_blocks.json has no non-globe blocks")
    log(f"blocks: {sorted(rects)} read from bayx_east_blocks.json (NE globe block left out)")
    return rects


def try_site(clear, rect, cx, cy, yaw, flat_tol, what):
    """(ok, reason, info). info is (pz, min_under, claim box) when the site fits, is inside
    the block keep, and is clear."""
    x0, x1 = cx - DECK_L / 2.0, cx + DECK_L / 2.0
    if yaw == 180.0:  # the frame is turned round: the forecourt lies toward world -y
        y0, y1 = cy - BLDG_D / 2.0 - DECK_FRONT, cy + BLDG_D / 2.0 + DECK_BACK
    else:
        y0, y1 = cy - BLDG_D / 2.0 - DECK_BACK, cy + BLDG_D / 2.0 + DECK_FRONT
    rx0, rx1, ry0, ry1 = rect
    if (x0 - 60.0 < rx0 + EDGE_KEEP or x1 + 60.0 > rx1 - EDGE_KEEP
            or y0 - 60.0 < ry0 + EDGE_KEEP or y1 + 150.0 > ry1 - EDGE_KEEP):
        return False, "outside the block keep", None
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


def build_lounge(b, cx, cy, yaw, pz, min_under, name, neon, rng):
    """The whole lounge on its deck frame (deck top pz)."""
    f = Frame(b, cx, cy, pz, yaw)
    deck(f, min_under, neon)
    shell(f, neon)
    sign_blade(f, name, neon)
    dome(f, rng, neon)
    booth_arc(f, -520.0, -120.0, 90.0, "fabric_a")
    booth_arc(f, 520.0, -120.0, 270.0, "fabric_b")
    bar(f, 0.0, neon)
    telescope_bay(f, neon)
    forecourt(b, f, pz)
    f.light(f"{name}_in", 0.0, 0.0, 320.0, 150.0, 1400.0)
    f.light(f"{name}_court", 0.0, BLDG_D / 2.0 + 300.0, 260.0,
            100.0, 900.0, rgb=(190, 210, 255))


# ------------------------------------------------------------------ run
def run():
    load_materials()  # before anything is destroyed: a missing material stops the run
    read_prefix_jobs()
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    rects = read_blocks()
    # allow_water=True: the whole Neon pad sits inside city_clear's bay-water rect, yet it
    # is a built slab with streets (as jobs 42/43 do). try_site still rejects real water.
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    batch = Batch()
    built = []

    for key, name, neon in LOUNGES:
        rect = rects.get(key)
        if rect is None:
            SKIPPED.append(f"{name} (block {key} missing)")
            log(f"skip {name}: block {key} not in bayx_east_blocks.json")
            continue
        rx0, rx1, ry0, ry1 = rect
        # face the canal: south blocks face north (+ly, yaw 0), the north block faces south
        yaw = 0.0 if key in ("SW", "SE") else 180.0
        rng = random.Random(7000 + ord(key[0]) + ord(key[1]))
        cands = []
        # sweep the block interior on a grid; the footprint (checked in try_site) stays
        # EDGE_KEEP inside the block line, off the promenades, walks and Lumen Avenue
        gx = rx0 + EDGE_KEEP + DECK_L / 2.0
        while gx <= rx1 - EDGE_KEEP - DECK_L / 2.0 + 1.0:
            gy = ry0 + EDGE_KEEP + BLDG_D / 2.0 + DECK_BACK
            while gy <= ry1 - EDGE_KEEP - (BLDG_D / 2.0 + DECK_FRONT) + 1.0:
                cands.append((gx, gy))
                gy += GRID_STEP
            gx += GRID_STEP
        # try the most central candidate first so re-runs pick the same spot
        cands.sort(key=lambda c: (abs(c[0] - (rx0 + rx1) / 2.0) + abs(c[1] - (ry0 + ry1) / 2.0)))
        log(f"{name} (block {key}): {len(cands)} candidates, yaw {yaw:.0f}")
        placed = False
        for cxx, cyy in cands:
            what = f"lounge {name} at ({cxx:.0f},{cyy:.0f})"
            ok, reason, info = try_site(clear, rect, cxx, cyy, yaw, FLAT_TOL, what)
            if not ok:
                log(f"  candidate ({cxx:.0f},{cyy:.0f}): {reason}")
                continue
            pz, min_under, claim_box = info
            local = Batch()
            snap = dict(COUNT)
            try:
                build_lounge(local, cxx, cyy, yaw, pz, min_under, name, neon, rng)
            except Exception as e:  # noqa: BLE001
                COUNT.clear()
                COUNT.update(snap)
                log(f"{name} FAILED at ({cxx:.0f},{cyy:.0f}), nothing from it kept: {e}\n"
                    f"{traceback.format_exc()[-1200:]}")
                continue
            clear.claim(*claim_box)
            batch.merge(local)
            built.append((name, cxx, cyy, pz))
            log(f"built {name} on block {key} at ({cxx:.0f},{cyy:.0f}, deck {pz:.0f})")
            placed = True
            break
        if not placed:
            SKIPPED.append(f"{name} (block {key}: nothing fitted)")
            log(f"skip {name}: no candidate fitted on block {key}")

    batch.flush()
    log(f"lounges built: {len(built)}/{len(LOUNGES)} " + (", ".join(f"{n} ({x:.0f},{y:.0f})" for n, x, y, _ in built)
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
