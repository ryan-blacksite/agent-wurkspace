"""747. par_mirror_mazes (label prefix pmmzx_, folder City/Paradise/MirrorMazes).

SWARM.md job table, row 747, word for word:
    "| 747 | `par_mirror_mazes` | Mirror maze pavilions by the boardwalk: glass and mirror pavilions
    with a neon entrance and a cafe | `pmmzx_` | `City/Paradise/MirrorMazes` |  | open |"

Governing section "### Passes on 662-711 and paradise layer 6 (717-758, Dec 13)", word for word:
    "717-738 are photoreal passes on the done 662-711 scripts, all written by Muse models, so SubQ
    Savant or Quinn take them, never a Muse worker. 739-758 are add-only hangouts for every family,
    with the same rules as 697-716: own prefix and folder, `city_clear.Clearance` before every piece,
    stand on `clear.ground(x, y)`, skip and log where that finds nothing, invented names, no people,
    no real brands, no browns on furniture, never Ryan's tower, clear of every earlier job's pieces.
    The rideable ones (742 mermaid lagoons, 743 cliff slides, 752 luge track) must be usable: water
    the user can swim in, a slide with a walkable launch, a continuous track. Anything in the bay
    stays clear of every boat lane. Every RULES.md pass holds. No final pass."

Ryan's utopia rule (Dec 13), word for word: "We need to remember this needs to be utopia. Tons of
places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!). Dubai + Vegas +
Miami + bougie Chicago + Rodeo drive + Hawaii paradise ... all loaded with places to hang out and
enjoy the ambiance of that place while talking to others. This is a virtual world!"

What it builds and where (runtime-checked, nothing guessed in advance): up to two mirror maze
pavilions on the open sand just west of the bayfront boardwalk deck (the deck of tower_city_bay.py
/ out_promenade.py, x 5600..6500, whose pier par_boardwalk.py extends east over the water), on the
same shore the beach-club jobs (271 hbcx_, 318 bchbx_) build on, land side. Each site is a
38 x 34 m terrace at run-time-traced sand level, fully west of x 5500 so it never touches the deck,
the beach trays, the pier or the bay water (protected by city_clear's WATER rect in any case).
Candidate centres run along the shore (a 3600 column, then a 2800 fallback column, several y north
and south of the boardwalk root); a site is built only when every sample traces land (never water), the sand varies at most 150 cm
across the terrace, the River Walk keep-out is clear of it, and the whole box is clear of every
existing actor (which keeps it off beach trays, piers, palms, planting and other jobs' pieces).
The first site that passes every check wins its half of the shore; a second site must stand at
least 3500 cm further along the shore. If no candidate passes, nothing is built.

Pieces per pavilion (all inside the checked box):
  - paver terrace on a sunk soil skirt with a dark edge band, never coplanar with the sand.
  - a glass pavilion (24 x 14 m, 3.2 m walls): dark base channel, dark mullions every 2 m,
    clear glass panels butted between them, one 3.8 m entry gap on the east face, a top rail,
    a dark fascia ring, a white roof slab and two framed glass skylights.
  - a mirror maze inside on a dark stone floor: silver-glass mirror panels in dark frames
    (bottom and top rails, posts every ~1.5 m) forming three staggered baffles plus a
    mirrored centre column with a glow cap, so there is one winding route from the entry
    gap to the centre; thin cyan glow strips lie 0.6 cm proud of the floor along the route.
  - a neon entrance portal on the east face (toward the boardwalk): two dark pylons with
    pink neon edge strips and uplights, a beam across the top, a black sign panel with the
    pavilion's invented name in neon text, and a cyan neon outline. Names: PRISM HALL,
    THE MIRAGE.
  - a cafe annex on the south side under a white canopy with a terracotta fascia: a black
    stone counter with a pale top and a brass foot rail, a back shelf with lit bottles, a
    menu board with an invented cafe name, three stools, two round tables with chairs and
    cream umbrellas, and one warm light.
  - dressing: two planter beds with shrubs flanking the portal, two stone benches facing
    the water, four bollard path lights along the east edge. Repeated parts are instanced
    (one ISM actor per part); point lights cast no shadows and are capped, the rest of the
    night glow is emissive. No people, no real brands, no browns.
Safety: the ONLY actors ever destroyed are pmmzx_* from a previous run of this script (after
every reused asset path has been verified, so a missing asset stops the run before anything is
destroyed); nothing existing is moved, hidden, re-materialled or deleted, and nothing is hidden.

Run in the live editor (PC session only):
    py "Scripts/par_mirror_mazes.py"
Log: par_mirror_mazes.txt next to this script. Never saves. Safe to re-run.
Units are cm, z is up. Bay water z -3750 (city_plan.WATER_Z).
Model: Muse Spark 1.3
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

P = "pmmzx_"
FOLDER = "City/Paradise/MirrorMazes"

PD = "/Game/Bay/ParkDetail/"
BAY = "/Game/Bay/"
PLZ = "/Game/City/Plazas/"
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
# Existing materials only, first choice first. All paths verified under unreal/Content/.
MATS = {
    "pave": [PD + "MI_ParkX_Pave"],
    "soil": [PLZ + "M_PLZ_Soil", LX + "M_Lifex_Soil"],
    "stone": [PLZ + "M_PLZ_Stone", SF + "M_SF_PaleStone"],
    "stonedark": [PLZ + "M_PLZ_StoneDark", SF + "M_SF_BlackStone"],
    "whitetop": [SF + "M_SF_PaleStone", PLZ + "M_PLZ_White"],
    "white": [PLZ + "M_PLZ_White"],
    "black": [PLZ + "M_PLZ_Black", SF + "M_SF_Black"],
    "darkmetal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "steel": [PLZ + "M_PLZ_Steel", LX + "M_Lifex_BrushedSteel"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass"],
    "mirrorglass": [BAY + "MI_Bay_GlassSilver"],
    "glassblue": [BAY + "MI_Bay_GlassBlue"],
    "neoncyan": [SF + "M_SF_NeonCyan"],
    "neonpink": [SF + "M_SF_NeonPink"],
    "glowwarm": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "bulb": [LX + "M_Lifex_BulbWarm"],
    "shelfglow": [LX + "M_Lifex_ShelfGlow", LX + "M_Lifex_CounterGlow"],
    "bottle": [SF + "M_SF_Bottle"],
    "awning": [SF + "M_SF_AwningTerra"],
    "umbrellacream": [LX + "M_Lifex_UmbCream"],
    "planter": [SF + "M_SF_Planter", LX + "M_Lifex_PlanterStone"],
    "leaf": [PLZ + "M_PLZ_LeafA", PD + "MI_ParkX_Leaf_shrub_a"],
    "leaf2": [PLZ + "M_PLZ_LeafB", PD + "MI_ParkX_Leaf_shrub_b"],
    "menu": [SF + "M_SF_Black"],
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"
NEON_TEXT_MAT = "/Game/City/Storefronts/M_SF_TextNeon"

SITE_NAMES = ["PRISM HALL", "THE MIRAGE"]
CAFE_NAMES = ["PRISM CAFE", "MIRAGE CAFE"]
SITE_HX, SITE_HY = 1900.0, 1700.0   # claim half-extents: 38 x 34 m
# (cx, cy) shore candidates: the 3600 column first, then the 2800 fallback column
SITE_SPOTS = [(3600.0, 4600.0), (3600.0, -4600.0),
              (2800.0, 4600.0), (2800.0, -4600.0),
              (3600.0, 5600.0), (3600.0, -5600.0),
              (2800.0, 5600.0), (2800.0, -5600.0),
              (3600.0, 6100.0), (3600.0, -6100.0)]
SITE_GAP = 3500.0       # second pavilion must stand this far along the shore from the first
MAX_SITES = 2
FLAT_TOL = 150.0        # max traced ground spread under one terrace (cm)
WATER_TOL = 5.0
MAX_LIGHTS = 12
MAZE_H = 240.0

LOG = []
COUNT = {}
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
    """Existing materials only. A key with nothing loadable stops the run before anything is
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
    for path in (TEXT_MAT, NEON_TEXT_MAT):
        if not eal.does_asset_exist(path):
            raise RuntimeError(f"required text material missing: {path}")
    log(f"materials: {len(M)} existing materials loaded, none created")


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
    if sm is None:
        log(f"mesh {mesh} did not load: {label} skipped")
        return None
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
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for _m in comp.get_materials():
        if _m is not None:
            try:
                base = _m.get_base_material()
            except Exception:  # noqa: BLE001
                continue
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


NO_SHADOW = ("glow", "bulb", "glass", "jet", "leaf", "neon", "water", "shelf")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is not None and mk not in MATS:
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

    def ell(self, label, mk, x, y, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, zc, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def text(self, label, text, x, y, z, yaw, size, rgb, neon=False):
        self.texts.append((label, text, x, y, z, yaw, size, rgb, neon))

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
            shadow = not (mk and any(w in mk for w in NO_SHADOW))
            ism_actor(f"{label}_{mk or 'mesh'}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      M[mk] if mk else None, ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


_text_mats = {}


def text_now(label, text, x, y, z, yaw, size, rgb, neon=False):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (0 faces +x)."""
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
    mat_path = NEON_TEXT_MAT if neon else TEXT_MAT
    if mat_path not in _text_mats:
        _text_mats[mat_path] = unreal.load_asset(mat_path) if eal.does_asset_exist(mat_path) else None
    if _text_mats[mat_path] is not None:
        try:
            c.set_editor_property("text_material", _text_mats[mat_path])
        except Exception:  # noqa: BLE001
            pass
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
    """A local frame: lx forward (+x at yaw 0), ly left (+y at yaw 0), z up from oz."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0,
                   self.yaw + yaw, pitch, roll)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw, pitch, roll)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0, neon=False):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb, neon)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


def land(clear, x, y):
    """Top z of the sand at x, y: clear.ground, but None over water (or no ground)."""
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


# ------------------------------------------------------------------ mirror walls
def mirror_seg(f, x0, y0, x1, y1, z0):
    """One mirrored maze wall from (x0, y0) to (x1, y1): a dark bottom rail sunk into the
    floor, silver-glass mirror panels in ~1.5 m bays between dark posts, and a dark top rail.
    Posts stand on the rails (never floating); panel joints always land on a post."""
    dx, dy = x1 - x0, y1 - y0
    ln = math.hypot(dx, dy)
    if ln < 30.0:
        return
    yaw = math.degrees(math.atan2(dy, dx))
    n = max(1, int(round(ln / 150.0)))
    bay = ln / n
    # full-length rails first: bottom rail bears on the floor, top rail bears on the posts
    mx, my = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    f.b.box("mir_rail_b", "darkmetal", mx, my, z0, z0 + 12.0, ln, 14.0, yaw=yaw)
    f.b.box("mir_rail_t", "darkmetal", mx, my, z0 + MAZE_H - 12.0, z0 + MAZE_H, ln, 14.0, yaw=yaw)
    for i in range(n):
        cx = x0 + dx * (i + 0.5) / n
        cy = y0 + dy * (i + 0.5) / n
        pw = bay - 12.0
        f.b.box("mir_panel", "mirrorglass", cx, cy, z0 + 12.0, z0 + MAZE_H - 12.0, pw, 6.0, yaw=yaw)
        # a faint vertical seam strip so panels read as separate mirrors, not one sheet
        f.b.box("mir_seam", "darkmetal", cx - pw / 2.0 + 3.0, cy, z0 + 12.0, z0 + MAZE_H - 12.0,
                6.0, 7.0, yaw=yaw)
    for i in range(n + 1):
        px = x0 + dx * i / n
        py = y0 + dy * i / n
        f.b.box("mir_post", "darkmetal", px, py, z0 + 12.0, z0 + MAZE_H, 12.0, 12.0, yaw=yaw)
        f.b.box("mir_post_cap", "steel", px, py, z0 + MAZE_H, z0 + MAZE_H + 6.0, 16.0, 16.0, yaw=yaw)
    bump("mirror segs", n)


def maze_baffles(f, fz):
    """Three staggered mirror baffles plus a mirrored centre column: entering through the
    east gap, visitors wind west round the first baffle, back east round the second, and
    reach the column at the middle. Gaps never line up, so it reads as a real maze."""
    mirror_seg(f, -900.0, 250.0, 300.0, 250.0, fz)     # north baffle, gap on the east
    mirror_seg(f, -300.0, -250.0, 900.0, -250.0, fz)   # south baffle, gap on the west
    mirror_seg(f, -1050.0, -450.0, -1050.0, 450.0, fz)  # west baffle, gaps top and bottom
    # centre column: four mirrored faces round a dark core, a dark cap and a cyan glow cube
    f.b.box("mir_core", "darkmetal", 0.0, 0.0, fz, fz + MAZE_H + 60.0, 110.0, 110.0)
    f.b.box("mir_core_face", "mirrorglass", 0.0, 0.0, fz, fz + MAZE_H + 40.0, 118.0, 6.0, yaw=0.0)
    f.b.box("mir_core_face", "mirrorglass", 0.0, 0.0, fz, fz + MAZE_H + 40.0, 118.0, 6.0, yaw=90.0)
    f.b.box("mir_core_cap", "darkmetal", 0.0, 0.0, fz + MAZE_H + 60.0, fz + MAZE_H + 72.0,
            140.0, 140.0)
    f.b.box("mir_core_glow", "neoncyan", 0.0, 0.0, fz + MAZE_H + 72.0, fz + MAZE_H + 96.0,
            60.0, 60.0)
    # cyan guide strips on the floor along the winding route, 0.6 cm proud (never coplanar)
    strips = [((1050.0, 0.0), (450.0, 0.0)), ((450.0, 0.0), (450.0, 480.0)),
              ((-450.0, -480.0), (-450.0, 0.0)), ((-450.0, 0.0), (-150.0, 0.0)),
              ((150.0, 0.0), (150.0, -200.0))]
    for (ax, ay), (bx, by) in strips:
        ln = math.hypot(bx - ax, by - ay)
        if ln < 10.0:
            continue
        yaw = math.degrees(math.atan2(by - ay, bx - ax))
        f.b.box("mir_guide", "neoncyan", (ax + bx) / 2.0, (ay + by) / 2.0,
                fz + 0.6, fz + 3.0, ln, 8.0, yaw=yaw)
    bump("maze centres")


# ------------------------------------------------------------------ small parts
def bollard(f, lx, ly, z0):
    f.cyl("bol_foot", "stone", lx, ly, z0 - 2.0, z0 + 0.8, 13.0)
    f.box("bol_base", "black", lx, ly, z0 - 1.0, z0 + 2.0, 18.0, 18.0)
    f.cyl("bol_pole", "black", lx, ly, z0, z0 + 66.0, 5.5)
    f.cyl("bol_band", "brass", lx, ly, z0 + 62.0, z0 + 68.0, 6.5)
    f.cyl("bol_glass", "bulb", lx, ly, z0 + 67.5, z0 + 84.0, 5.0)
    f.cyl("bol_collar", "darkmetal", lx, ly, z0 + 83.0, z0 + 85.5, 7.4)
    f.cyl("bol_cap", "black", lx, ly, z0 + 85.0, z0 + 90.0, 7.0)
    f.ell("bol_dome", "black", lx, ly, z0 + 90.0, 7.0, 7.0, 3.0)
    bump("bollard lights")


def stone_bench(f, lx, ly, z0, yaw=0.0):
    bf = f.sub(lx, ly, yaw, 0.0)
    for sy in (-70.0, 70.0):
        bf.box("bench_leg", "stonedark", 0.0, sy, z0, z0 + 42.0, 40.0, 30.0)
    bf.box("bench_seat", "white", 0.0, 0.0, z0 + 42.0, z0 + 54.0, 60.0, 190.0)
    bf.box("bench_back", "white", 0.0, -92.0, z0 + 54.0, z0 + 100.0, 12.0, 190.0)
    for sx in (-80.0, 80.0):
        bf.box("bench_post", "stonedark", sx, -92.0, z0 + 42.0, z0 + 100.0, 8.0, 8.0)
    bump("benches")


def planter_bed(f, rng, lx, ly, z0, sx, sy):
    f.box("plant_wall", "planter", lx, ly, z0, z0 + 42.0, sx, sy)
    f.box("plant_cap", "white", lx, ly, z0 + 42.0, z0 + 47.0, sx, sy)
    f.box("plant_soil", "soil", lx, ly, z0 + 42.0, z0 + 48.0, sx - 24.0, sy - 24.0)
    n = max(1, int(sx / 160.0))
    for i in range(n):
        px = lx - sx / 2.0 + (i + 0.5) * (sx / n)
        f.ell("plant_shrub", rng.choice(("leaf", "leaf2")), px, ly, z0 + 62.0,
              rng.uniform(28.0, 42.0), rng.uniform(24.0, 36.0), rng.uniform(16.0, 26.0))
    bump("planter beds")


def cafe_stool(f, lx, ly, z0):
    f.cyl("cafe_stool_base", "darkmetal", lx, ly, z0, z0 + 4.0, 20.0)
    f.cyl("cafe_stool_post", "darkmetal", lx, ly, z0 + 4.0, z0 + 62.0, 4.0)
    f.cyl("cafe_stool_seat", "black", lx, ly, z0 + 62.0, z0 + 72.0, 22.0)
    bump("stools")


def cafe_chair(f, lx, ly, z0, yaw):
    cf = f.sub(lx, ly, yaw, 0.0)
    cf.cyl("cafe_chair_post", "darkmetal", 0.0, 0.0, z0, z0 + 44.0, 4.0)
    cf.cyl("cafe_chair_base", "darkmetal", 0.0, 0.0, z0, z0 + 3.0, 18.0)
    cf.box("cafe_chair_seat", "black", 0.0, 0.0, z0 + 44.0, z0 + 50.0, 44.0, 44.0)
    cf.box("cafe_chair_back", "black", 0.0, -21.0, z0 + 50.0, z0 + 92.0, 44.0, 6.0)
    bump("chairs")


def cafe_table(f, rng, lx, ly, z0):
    f.cyl("cafe_table_base", "darkmetal", lx, ly, z0, z0 + 4.0, 26.0)
    f.cyl("cafe_table_post", "steel", lx, ly, z0 + 4.0, z0 + 72.0, 4.5)
    f.cyl("cafe_table_top", "whitetop", lx, ly, z0 + 72.0, z0 + 77.0, 46.0)
    f.cyl("cafe_cup", "white", lx + 14.0, ly + 8.0, z0 + 77.0, z0 + 88.0, 4.5)
    f.cyl("cafe_cup_b", "white", lx - 12.0, ly - 10.0, z0 + 77.0, z0 + 87.0, 4.0)
    # cream umbrella on its own post, clear above head height
    f.cyl("cafe_umb_post", "darkmetal", lx, ly, z0, z0 + 250.0, 3.5)
    f.cyl("cafe_umb_top", "umbrellacream", lx, ly, z0 + 250.0, z0 + 262.0, 130.0)
    f.cyl("cafe_umb_tip", "darkmetal", lx, ly, z0 + 262.0, z0 + 274.0, 3.0)
    a = rng.uniform(0.0, 360.0)
    cafe_chair(f, lx + math.cos(math.radians(a)) * 95.0, ly + math.sin(math.radians(a)) * 95.0,
               z0, yaw=a + 90.0)
    cafe_chair(f, lx - math.cos(math.radians(a)) * 95.0, ly - math.sin(math.radians(a)) * 95.0,
               z0, yaw=a + 270.0)
    bump("tables")


# ------------------------------------------------------------------ pavilion
def build_pavilion(f):
    """Glass pavilion shell on the terrace: dark base channel, mullions every 2 m, clear glass
    panels butted between them, an entry gap on the east face, a top rail, a fascia ring, a
    white roof slab and two framed skylights. Nothing coplanar with the terrace below."""
    HWX, HWY = 1200.0, 700.0
    W0, W1 = 26.0, 346.0          # wall glass band above the floor
    # base channel ring (bears on the floor slab) and corner posts
    for (cx, cy, sx, sy) in ((0.0, HWY, 2 * HWX + 24.0, 24.0), (0.0, -HWY, 2 * HWX + 24.0, 24.0),
                             (HWX, 0.0, 24.0, 2 * HWY - 24.0), (-HWX, 0.0, 24.0, 2 * HWY - 24.0)):
        f.box("pav_base", "darkmetal", cx, cy, 10.0, W0, sx, sy)
    for sx in (-HWX, HWX):
        for sy in (-HWY, HWY):
            f.box("pav_corner", "darkmetal", sx, sy, W0, W1, 22.0, 22.0)
            f.box("pav_corner_cap", "steel", sx, sy, W1, W1 + 6.0, 26.0, 26.0)
    # mullions + glass, bay by bay; the east wall leaves a 300 cm entry gap at the centre
    for side, fixed, horizontal in (("N", HWY, True), ("S", -HWY, True),
                                   ("E", HWX, False), ("W", -HWX, False)):
        length = 2 * HWX if horizontal else 2 * HWY
        n = max(1, int(round(length / 200.0)))
        bay = length / n
        for i in range(n + 1):
            off = -length / 2.0 + i * bay
            if side == "E" and abs(off) < 160.0:
                continue    # entry gap posts are built below, flanking the opening
            lx, ly = (off, fixed) if horizontal else (fixed, off)
            f.box("pav_mullion", "darkmetal", lx, ly, W0, W1, 12.0, 12.0)
        for i in range(n):
            off = -length / 2.0 + (i + 0.5) * bay
            if side == "E" and abs(off) < 200.0:
                continue    # the entry opening: no glass across it
            lx, ly = (off, fixed) if horizontal else (fixed, off)
            w = bay - 12.0
            sx, sy = (w, 5.0) if horizontal else (5.0, w)
            f.box("pav_glass", "glass", lx, ly, W0, W1, sx, sy)
    # entry jambs + header round the east opening (380 cm clear between the jambs)
    for sy in (-200.0, 200.0):
        f.box("pav_jamb", "darkmetal", HWX, sy, W0, W1, 20.0, 20.0)
    f.box("pav_header", "darkmetal", HWX, 0.0, 300.0, W1, 20.0, 440.0)
    f.box("pav_header_glow", "neoncyan", HWX - 14.0, 0.0, 306.0, 314.0, 6.0, 380.0)
    # top rail ring, fascia ring above it, roof slab inset, skylights on top
    for (cx, cy, sx, sy) in ((0.0, HWY, 2 * HWX + 30.0, 12.0), (0.0, -HWY, 2 * HWX + 30.0, 12.0),
                             (HWX, 0.0, 12.0, 2 * HWY + 6.0), (-HWX, 0.0, 12.0, 2 * HWY + 6.0)):
        f.box("pav_toprail", "darkmetal", cx, cy, W1, W1 + 14.0, sx, sy)
    for (cx, cy, sx, sy) in ((0.0, HWY + 4.0, 2 * HWX + 56.0, 16.0),
                             (0.0, -HWY - 4.0, 2 * HWX + 56.0, 16.0),
                             (HWX + 4.0, 0.0, 16.0, 2 * HWY + 24.0),
                             (-HWX - 4.0, 0.0, 16.0, 2 * HWY + 24.0)):
        f.box("pav_fascia", "darkmetal", cx, cy, W1 + 14.0, W1 + 38.0, sx, sy)
    # cyan neon under the fascia lip on all four faces
    f.box("pav_neon_n", "neoncyan", 0.0, HWY + 13.0, W1 + 16.0, W1 + 22.0, 2 * HWX + 40.0, 3.0)
    f.box("pav_neon_s", "neoncyan", 0.0, -HWY - 13.0, W1 + 16.0, W1 + 22.0, 2 * HWX + 40.0, 3.0)
    f.box("pav_neon_e", "neoncyan", HWX + 13.0, 0.0, W1 + 16.0, W1 + 22.0, 3.0, 2 * HWY + 8.0)
    f.box("pav_neon_w", "neoncyan", -HWX - 13.0, 0.0, W1 + 16.0, W1 + 22.0, 3.0, 2 * HWY + 8.0)
    f.box("pav_roof", "white", 0.0, 0.0, W1 + 38.0, W1 + 54.0, 2 * HWX - 60.0, 2 * HWY - 60.0)
    f.box("pav_roof_edge", "stonedark", 0.0, 0.0, W1 + 54.0, W1 + 58.0, 2 * HWX - 52.0, 2 * HWY - 52.0)
    for sx in (-550.0, 550.0):
        f.box("pav_skylight_frame", "darkmetal", sx, 0.0, 400.0, 408.0, 420.0, 300.0)
        f.box("pav_skylight", "glassblue", sx, 0.0, 408.0, 414.0, 396.0, 276.0)
    bump("pavilions")


def build_portal(f, site_name):
    """Neon entrance portal east of the pavilion, facing the boardwalk: two dark pylons with
    pink neon edge strips and uplights, a beam across the top, a black sign panel with the
    pavilion name in neon text, and a cyan outline."""
    for sy in (-220.0, 220.0):
        f.box("por_pylon", "black", 1650.0, sy, 10.0, 530.0, 60.0, 60.0)
        f.box("por_pylon_cap", "stonedark", 1650.0, sy, 530.0, 548.0, 80.0, 80.0)
        f.box("por_pylon_base", "stonedark", 1650.0, sy, 10.0, 40.0, 90.0, 90.0)
        # pink neon edge strips on the east (boardwalk) face, standing off the pylon face
        f.box("por_neon", "neonpink", 1683.0, sy, 60.0, 500.0, 4.0, 10.0)
        # uplight at the foot: dark can, lens, short glow post (emissive, no extra light actor)
        f.cyl("por_uplight", "darkmetal", 1560.0, sy, 10.0, 36.0, 9.0)
        f.ell("por_lens", "bulb", 1560.0, sy, 38.0, 7.0, 7.0, 4.0)
    f.box("por_beam", "darkmetal", 1650.0, 0.0, 500.0, 540.0, 70.0, 560.0)
    f.box("por_beam_neon", "neoncyan", 1686.0, 0.0, 512.0, 520.0, 3.0, 520.0)
    f.box("por_panel", "menu", 1650.0, 0.0, 410.0, 500.0, 12.0, 440.0)
    f.box("por_panel_trim", "brass", 1650.0, 0.0, 402.0, 410.0, 14.0, 452.0)
    f.text("por_name", site_name, 1658.0, 0.0, 455.0, 26.0, (255, 150, 225), yaw=0.0, neon=True)
    f.box("por_drop", "darkmetal", 1600.0, 0.0, 464.0, 500.0, 8.0, 8.0)
    f.light("por_light", 1600.0, 0.0, 458.0, 300.0, 1100.0, (255, 205, 170))
    bump("portals")


def build_cafe(f, rng, cafe_name):
    """Open-air cafe annex on the pavilion's south side: a white canopy on steel posts with a
    terracotta fascia, a black stone counter with a pale top and brass foot rail, a back shelf
    with lit bottles, a menu board, stools, and two umbrella tables with chairs."""
    cx, cz = 0.0, -1150.0
    # canopy posts stand on the terrace; canopy slab and fascia above head height
    for sx in (-400.0, 400.0):
        for sy in (-300.0, 300.0):
            f.box("cafe_post", "steel", cx + sx, cz + sy, 10.0, 310.0, 12.0, 12.0)
            f.box("cafe_post_foot", "darkmetal", cx + sx, cz + sy, 10.0, 24.0, 26.0, 26.0)
    f.box("cafe_canopy", "white", cx, cz, 310.0, 320.0, 900.0, 700.0)
    for (px, py, sx, sy) in ((cx, cz + 355.0, 920.0, 14.0), (cx, cz - 355.0, 920.0, 14.0),
                             (cx + 455.0, cz, 14.0, 700.0), (cx - 455.0, cz, 14.0, 700.0)):
        f.box("cafe_fascia", "awning", px, py, 296.0, 310.0, sx, sy)
    f.box("cafe_canopy_glow", "glowwarm", cx, cz, 320.0, 324.0, 700.0, 500.0)
    # counter with pale top, brass foot rail and a back shelf of lit bottles
    f.box("cafe_counter", "black", cx, cz + 120.0, 10.0, 110.0, 360.0, 80.0)
    f.box("cafe_top", "whitetop", cx, cz + 120.0, 110.0, 118.0, 384.0, 104.0)
    f.box("cafe_footrail", "brass", cx, cz + 168.0, 28.0, 32.0, 340.0, 6.0)
    for sx in (-150.0, 150.0):
        f.box("cafe_rail_post", "brass", cx + sx, cz + 168.0, 10.0, 28.0, 5.0, 5.0)
    f.box("cafe_shelf_low", "darkmetal", cx, cz - 60.0, 130.0, 138.0, 360.0, 40.0)
    f.box("cafe_shelf_high", "darkmetal", cx, cz - 60.0, 190.0, 198.0, 360.0, 40.0)
    f.box("cafe_shelf_back", "black", cx, cz - 84.0, 110.0, 230.0, 360.0, 8.0)
    for i in range(9):
        bx = cx - 150.0 + i * 37.5
        shelf = 138.0 if i % 2 == 0 else 198.0
        h = rng.uniform(22.0, 34.0)
        f.cyl("cafe_bottle", "bottle", bx, cz - 60.0, shelf, shelf + h, rng.uniform(4.0, 5.5))
    f.box("cafe_shelf_glow", "shelfglow", cx, cz - 38.0, 198.0, 204.0, 360.0, 3.0)
    # menu board on two posts south of the counter, Performance: text faces arriving guests
    for sx in (-70.0, 70.0):
        f.box("cafe_menu_post", "darkmetal", cx + sx, cz - 168.0, 10.0, 220.0, 8.0, 8.0)
    f.box("cafe_menu", "menu", cx, cz - 160.0, 140.0, 220.0, 180.0, 8.0)
    f.text("cafe_menu_name", cafe_name, cx, cz - 155.0, 200.0, 16.0, (255, 240, 210), yaw=90.0)
    f.text("cafe_menu_1", "ESPRESSO - SODAS", cx, cz - 155.0, 180.0, 11.0, (255, 240, 210), yaw=90.0)
    f.text("cafe_menu_2", "SHAVE ICE - FRUIT", cx, cz - 155.0, 164.0, 11.0, (255, 240, 210), yaw=90.0)
    for sx in (-120.0, 0.0, 120.0):
        cafe_stool(f, cx + sx, cz + 230.0, 10.0)
    cafe_table(f, rng, cx - 260.0, cz - 330.0, 10.0)
    cafe_table(f, rng, cx + 260.0, cz - 330.0, 10.0)
    f.box("cafe_drop", "darkmetal", cx, cz + 40.0, 280.0, 310.0, 8.0, 8.0)
    f.light("cafe_light", cx, cz + 40.0, 274.0, 260.0, 1000.0, (255, 205, 150))
    bump("cafes")


def build_site(f, rng, cx, cy, gz, site_idx):
    """One full mirror maze pavilion site on a terrace at (cx, cy), ground gz."""
    site_name = SITE_NAMES[site_idx % len(SITE_NAMES)]
    cafe_name = CAFE_NAMES[site_idx % len(CAFE_NAMES)]
    tz = gz + 10.0   # terrace top
    # soil skirt sunk into the sand, paver terrace on top, dark edge band
    f.b.box("ter_soil", "soil", cx, cy, gz - 110.0, gz + 2.0, 2 * SITE_HX, 2 * SITE_HY)
    f.b.box("ter_pave", "pave", cx, cy, gz + 2.0, tz, 2 * SITE_HX - 40.0, 2 * SITE_HY - 40.0)
    for (px, py, sx, sy) in ((cx, cy + SITE_HY - 30.0, 2 * SITE_HX - 40.0, 20.0),
                             (cx, cy - SITE_HY + 30.0, 2 * SITE_HX - 40.0, 20.0),
                             (cx + SITE_HX - 30.0, cy, 20.0, 2 * SITE_HY - 40.0),
                             (cx - SITE_HX + 30.0, cy, 20.0, 2 * SITE_HY - 40.0)):
        f.b.box("ter_edge", "darkmetal", px, py, gz + 2.0, tz, sx, sy)
    sf = f.sub(cx, cy, 0.0, z=gz)
    # dark maze floor slab on the terrace (top 6 cm above the pavers, butted inside the
    # pavilion base channel so no two pieces fill the same space)
    sf.box("mir_floor", "stonedark", 0.0, 0.0, 10.0, 16.0, 2370.0, 1370.0)
    fz = 16.0
    maze_baffles(sf, fz)
    build_pavilion(sf)
    for _sx in (-500.0, 500.0):
        sf.box("mir_drop", "darkmetal", _sx, 0.0, 340.0, 384.0, 8.0, 8.0)
    sf.light("mir_inner_n", -500.0, 0.0, 338.0, 220.0, 900.0, (200, 230, 255))
    sf.light("mir_inner_s", 500.0, 0.0, 338.0, 220.0, 900.0, (200, 230, 255))
    build_portal(sf, site_name)
    build_cafe(sf, rng, cafe_name)
    # dressing: planters flanking the portal, benches facing the water, bollards east
    planter_bed(sf, rng, 1420.0, 480.0, 10.0, 300.0, 120.0)
    planter_bed(sf, rng, 1420.0, -480.0, 10.0, 300.0, 120.0)
    stone_bench(sf, -1500.0, 500.0, 10.0, yaw=-90.0)
    stone_bench(sf, -1500.0, -500.0, 10.0, yaw=-90.0)
    for ly in (-750.0, -450.0, 450.0, 750.0):
        bollard(sf, 1820.0, ly, 10.0)
    bump("sites")


def try_site(b, clear, cx, cy, site_idx, rng):
    """Try the terrace centred at (cx, cy). Returns (cx, cy, gz) or None."""
    if keepout(cx, cy):
        log(f"skip y {cy:.0f}: inside the River Walk keep-out")
        return None
    pts = [(cx - SITE_HX, cy - SITE_HY), (cx + SITE_HX, cy - SITE_HY),
           (cx - SITE_HX, cy + SITE_HY), (cx + SITE_HX, cy + SITE_HY),
           (cx, cy), (cx - SITE_HX, cy), (cx + SITE_HX, cy), (cx, cy - SITE_HY), (cx, cy + SITE_HY)]
    for qx, qy in pts:
        if keepout(qx, qy):
            log(f"skip y {cy:.0f}: terrace corner inside the River Walk keep-out")
            return None
    zs = []
    for (qx, qy) in pts:
        z = land(clear, qx, qy)
        if z is None:
            log(f"skip y {cy:.0f}: no land (water or nothing under it)")
            return None
        zs.append(z)
    if max(zs) - min(zs) > FLAT_TOL:
        log(f"skip y {cy:.0f}: ground varies {max(zs) - min(zs):.0f} cm over limit {FLAT_TOL:.0f}")
        return None
    gz = max(zs)
    foot = min(zs) - 100.0
    if not clear.is_clear(cx - SITE_HX, cx + SITE_HX, cy - SITE_HY, cy + SITE_HY,
                          foot, gz + 1200.0, what=f"mirror maze site y {cy:.0f}"):
        return None
    local = Batch()
    snap = dict(COUNT)
    try:
        f = Frame(local, 0.0, 0.0, 0.0)
        build_site(f, rng, cx, cy, gz, site_idx)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"site y {cy:.0f} FAILED, nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return None
    if not clear.claim(cx - SITE_HX, cx + SITE_HX, cy - SITE_HY, cy + SITE_HY, foot, gz + 1200.0):
        COUNT.clear()
        COUNT.update(snap)
        log(f"skip y {cy:.0f}: claim failed")
        return None
    b.merge(local)
    log(f"built {SITE_NAMES[site_idx % len(SITE_NAMES)]} at ({cx:.0f}, {cy:.0f}, ground {gz:.0f})")
    return (cx, cy, gz)


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing asset stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    built = []                  # (cx, cy, gz)

    for cx, cy in SITE_SPOTS:
        if len(built) >= MAX_SITES:
            break
        if any(abs(cy - _cy) < SITE_GAP for (_cx, _cy, _gz) in built):
            log(f"skip ({cx:.0f}, y {cy:.0f}): too close to a built pavilion (shore spacing)")
            continue
        rng = random.Random(f"pmmzx-{cx:.0f}-{cy:.0f}")
        at = try_site(batch, clear, cx, cy, len(built), rng)
        if at is not None:
            built.append(at)

    batch.flush()
    log(f"pavilions built: {len(built)}/{MAX_SITES} " +
        (", ".join(f"{SITE_NAMES[i % len(SITE_NAMES)]} (y {cy:.0f})"
                   for i, (_cx, cy, _gz) in enumerate(built)) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log(f"spots not clear: {clear.skipped}")
    if not built:
        log("ERROR: no mirror maze pavilion built; every shore candidate failed (see the skip lines above)")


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
