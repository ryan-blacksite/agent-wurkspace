"""par_wine_bar_courtyards: Wine bar courtyards with barrel tables, a tasting bar and string lights (SWARM.md job 1032).

SWARM.md job table, row 1032, word for word:
"| 1032 | `par_wine_bar_courtyards` | Wine bar courtyards: vine-covered courtyards with barrel tables, a tasting bar and string lights | `pwbcx_` | `City/Paradise/WineCourtyards` |  | open |"

Governing text (SWARM.md, the paradise-layer rules that govern the 1015-1043 layer, and the
city build-out rules in RULES.md, word for word where they bind):
- "Additions only. Never replace, move, hide or delete anything already built... The only actors
  you destroy are your own prefix's, at the start of your run."
- "Import `unreal/Scripts/city_clear.py`, make one `Clearance(own_prefix=P, log=log)` at the
  start, and call `is_clear(...)` before you place each piece (or each group)... After you place
  something big, `claim(...)` its box. Stand things on `clear.ground(x, y)`, never on a guessed
  height." "Stay in your job's places."
- Paradise layer (same rules as 550-569): "your own prefix and folder, `city_clear.Clearance`
  before every piece, stand on `clear.ground(x, y)`, skip and log where that finds nothing,
  invented names, no people, no real brands, no browns on furniture, never Ryan's tower, clear
  of every earlier job's pieces."
- Utopia rule (SWARM.md top): places to hang out and talk, added on top of what is built.

What it builds (label prefix pwbcx_, folder City/Paradise/WineCourtyards; engine shapes and
existing materials only, no new assets and no shared material edited, nothing hidden, nothing
removed except its own prefix):
- Up to three vine-covered wine-bar courtyards in Old Town (the ring-2-south blocks A-D x S7-S8,
  `district_plan.theme_blocks("oldtown")` -- the district whose job 113 theme is wine-bar rows
  and bistro courts), at most one per block, tried in `outskirts_plan.seed(block)` order. Each
  is a 30 x 22 m walled courtyard whose walls stay at least 20 m inside its block line (never on
  a street, sidewalk or crossing), on dry traced land varying at most 300 cm, checked whole
  with `Clearance.is_clear` before anything is built and claimed after, so an earlier job's
  pieces (the pcjzx_ jazz gardens included) are never touched. A site that fails while building
  is skipped whole, never half-built; a block with no clear interior spot is logged and passed.
- Each courtyard: pale-stone perimeter walls with a dark cap course and a south gate (pillars,
  lanterns, a hanging lit name sign); a stone-slab floor with a dark central walkway cross;
  vine pergolas along the north and south edges (dark-metal posts and beams, cross rafters,
  leaf clusters draped over them and navy grape bunches hanging under the rafters) and a vine
  trellis against the west wall; six barrel tables (dark stave drums with steel hoops and stone
  tops, bottles and glasses on top, three stools each facing its table) standing under the
  pergola shade; an upright barrel cluster by the trellis; a tasting bar against the east wall
  (stone counter with a pale top and brass footrail, four stools, an awning canopy on posts, a
  lit invented bar name on the fascia, pendants, and a back cabinet with glass shelves, warm
  glow strips and rows of bottles); flower beds, stone benches, gate bollard lanterns and wall
  lanterns; festoon string lights sagging in four spans across the court; and three capped warm
  point lights with no shadows. Repeated parts are instanced (one ISM actor per part). No
  people, no real brands, no browns anywhere (barrels are the dark-drum-and-steel-hoops shape
  the wine-terrace precedent sets, not brown wood).

Run in the live editor (PC session only, after jobs 113 Old Town and its life):
    py "Scripts/par_wine_bar_courtyards.py"
Log: par_wine_bar_courtyards.txt next to this script. Safe to re-run: every reused material path
is loaded first (a missing asset stops the run before anything is destroyed), then every pwbcx_
actor is destroyed and the same courtyards are rebuilt on the same blocks.
Model: Muse Ember 1.1 Free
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

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "pwbcx_"
FOLDER = "City/Paradise/WineCourtyards"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
PL = "/Game/City/Plazas/"
PD = "/Game/Bay/ParkDetail/"
SG = "/Game/City/Signage/"
EXISTING = "/Game/City/RealBuildings/"
# Existing materials only, first choice first. Every path is one already used by the finished
# scripts par_courtyard_jazz.py and par_wine_terraces.py; each is re-checked at run time and a
# missing set stops the run before anything is destroyed (RULES.md checklist item 8).
MATS = {
    "stone": [SF + "MI_SF_Stone", PL + "M_PLZ_Stone"],
    "stonelight": [SF + "MI_SF_StoneLight", PL + "M_PLZ_White"],
    "palestone": [SF + "MI_SF_PaleStone", PL + "M_PLZ_White"],
    "stonedark": [PL + "M_PLZ_StoneDark"],
    "black": [LX + "M_Lifex_Black"],
    "darkmetal": [SF + "MI_SF_BlackMetal", PL + "M_PLZ_DarkMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel"],
    "brass": [SF + "MI_SF_BrassGold"],
    "glass": [SF + "MI_SF_Glass"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "soil": [LX + "M_Lifex_Soil", PL + "M_PLZ_Soil"],
    "leaf": [PD + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_a", PD + "MI_ParkX_Leaf_shrub_b"],
    "flowerwhite": [LX + "M_Lifex_FlowerWhite"],
    "flowerred": [LX + "M_Lifex_FlowerRed"],
    "bulb": [LX + "M_Lifex_BulbWarm"],
    "lantern": [EXISTING + "M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "shelfglow": [LX + "M_Lifex_ShelfGlow", SG + "M_SGN_GlowWarm"],
    "bottle": [SF + "MI_SF_Bottle", SF + "MI_SF_Glass"],
    "wire": [LX + "M_Lifex_Wire"],
    "navy": ["/Game/City/Storefronts/M_SF_PlasterNavy"],
    "awning": [SF + "MI_SF_AwningCream"],
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

COURT_NAMES = ["VIGNA ROSSA COURT", "THE BARREL COURT", "UVA NERA COURT"]
BAR_NAMES = ["CANTINA VITE", "IL BARILE", "PODERE VINO"]
SITE_W, SITE_D = 3000.0, 2200.0     # one courtyard, 30 x 22 m (local x by y at yaw 0)
MARGIN = 400.0                      # extra clear box round the walls (checked and claimed)
BLOCK_KEEP = 1700.0                 # keep the claimed box this far inside the block line
FLAT_TOL = 300.0                    # max traced ground spread under a site (cm)
WATER_TOL = 5.0
MAX_COURTS = 3
MAX_LIGHTS = 9
WALL_H = 240.0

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
CONE = "/Engine/BasicShapes/Cone"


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
    if not eal.does_asset_exist(TEXT_MAT):
        raise RuntimeError(f"required text material missing: {TEXT_MAT}")
    for mesh in (CUBE, CYL, SPHERE):
        if unreal.load_asset(mesh) is None:
            raise RuntimeError(f"required engine mesh missing: {mesh}")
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
    a.set_actor_label(P + label)   # first: a failure below still leaves a pwbcx_ actor to clean up next run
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
    for _m in comp.get_materials():
        if _m is None:
            continue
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
    return a


NO_SHADOW = ("glow", "bulb", "glass", "lantern", "shelfglow", "wire")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A courtyard builds into its own Batch, merged
    into the run batch only when the whole courtyard succeeds.

    NOTE: box/cyl/ell take centre positions and full sizes (engine-centred shapes:
    cube 100 cm, cylinder 100 cm tall and across, sphere 100 cm), while Frame.box takes
    bottom/top heights above the frame. They must not be mixed up.
    """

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

    def seg(self, label, mk, p1, p2, thick=2.2):
        """A thin straight bar between two world points (string-light wire runs).
        Positive pitch raises local +x, as the fix notes for the city scripts record."""
        dx, dy, dz = p2[0] - p1[0], p2[1] - p1[1], p2[2] - p1[2]
        length = math.sqrt(dx * dx + dy * dy + dz * dz)
        if length < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
        self.box(label, mk, (p1[0] + p2[0]) / 2.0, (p1[1] + p2[1]) / 2.0, (p1[2] + p2[2]) / 2.0,
                 length, thick, thick, yaw, pitch, 0.0)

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


_text_mat = [None, False]


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (0 faces +x, 90 faces +y)."""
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
    if not _text_mat[1]:
        _text_mat[1] = True
        if eal.does_asset_exist(TEXT_MAT):
            _text_mat[0] = unreal.load_asset(TEXT_MAT)
    if _text_mat[0] is not None:
        try:
            c.set_editor_property("text_material", _text_mat[0])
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
    """A local frame: lx forward (+x at yaw 0), ly left (+y at yaw 0), z up from oz.
    box() takes bottom/top heights above the frame; boxc() takes a centre height."""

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
    if z is None or abs(z - (-3750.0)) <= WATER_TOL:
        return None
    return z


def keepout(x, y):
    """True when x, y is inside the River Walk keep-out (never build there). Old Town is far
    from it, but the check costs nothing and a moved district must stay safe."""
    if RWK is None:
        return False
    try:
        return bool(RWK.rw_keepout(x, y))
    except Exception:  # noqa: BLE001
        return False


# ------------------------------------------------------------------ small parts
def bottle(f, tag, lx, ly, z0):
    """A dark bottle standing on z0: engine-shape body and neck."""
    f.cyl(tag + "_body", "bottle", lx, ly, z0, z0 + 24.0, 5.5)
    f.cyl(tag + "_neck", "bottle", lx, ly, z0 + 24.0, z0 + 36.0, 2.0)
    bump("bottles")


def wine_glass(f, tag, lx, ly, z0):
    """A stemmed glass standing on z0: a slim stem and a cup."""
    f.cyl(tag + "_stem", "glass", lx, ly, z0, z0 + 3.0, 1.2)
    f.cyl(tag + "_cup", "glass", lx, ly, z0 + 3.0, z0 + 13.0, 3.4)
    bump("wine glasses")


def barrel(f, tag, lx, ly, z0, as_table=False):
    """An upright barrel: a bulging dark stave drum in five segments (narrow ends, wide middle),
    three steel hoops standing proud of the staves, and a dark lid. As a table it carries a
    pale stone top disc instead. No browns: dark metal staves with steel hoops (the shape and
    hoops read as barrels; the hang_sports_r and par_wine_terraces barrel tables set the
    dark-drum precedent)."""
    for (za, zb, r) in ((0.0, 17.0, 24.0), (17.0, 34.0, 30.0), (34.0, 51.0, 33.0),
                        (51.0, 68.0, 30.0), (68.0, 85.0, 24.0)):
        f.cyl(tag + "_stave", "darkmetal", lx, ly, z0 + za, z0 + zb, r)
    f.cyl(tag + "_hoop_a", "steel", lx, ly, z0 + 14.0, z0 + 20.0, 31.5)
    f.cyl(tag + "_hoop_b", "steel", lx, ly, z0 + 65.0, z0 + 71.0, 31.5)
    f.cyl(tag + "_hoop_c", "steel", lx, ly, z0 + 3.0, z0 + 9.0, 25.5)
    if as_table:
        f.cyl(tag + "_tabletop", "stonelight", lx, ly, z0 + 85.0, z0 + 92.0, 48.0)
    else:
        f.cyl(tag + "_lid", "black", lx, ly, z0 + 85.0, z0 + 90.0, 24.0)
        f.cyl(tag + "_bung", "black", lx + 10.0, ly, z0 + 90.0, z0 + 95.0, 4.0)
    bump("barrels")


def stool(f, lx, ly, z0):
    """A round bar stool standing on z0 (axially symmetric: it needs no facing)."""
    f.cyl("stool_seat", "darkmetal", lx, ly, z0 + 62.0, z0 + 70.0, 21.0)
    f.cyl("stool_pole", "black", lx, ly, z0 + 6.0, z0 + 62.0, 3.0)
    f.cyl("stool_base", "black", lx, ly, z0, z0 + 6.0, 19.0)
    bump("stools")


def barrel_table(f, rng, lx, ly, z0):
    """A barrel table with a bottle and two glasses on its stone top and three stools
    round it."""
    barrel(f, "btable", lx, ly, z0, as_table=True)
    top = z0 + 92.0
    bottle(f, "btable_bottle", lx + rng.uniform(-10.0, 10.0), ly + rng.uniform(-10.0, 10.0), top)
    for (gx, gy) in ((26.0, 8.0), (-22.0, -18.0)):
        wine_glass(f, "btable_glass", lx + gx, ly + gy, top)
    start = rng.uniform(0.0, 360.0)
    for k in range(3):
        a = math.radians(start + k * 120.0)
        stool(f, lx + 98.0 * math.cos(a), ly + 98.0 * math.sin(a), z0)
    bump("barrel tables")


def flower_bed(f, rng, lx, ly, z0, length, width):
    """A low stone bed: soil, shrubs and flower edges, long along local x."""
    f.box("bed_wall", "planter", lx, ly, z0, z0 + 42.0, length, width)
    f.box("bed_soil", "soil", lx, ly, z0 + 37.0, z0 + 44.0, length - 16.0, width - 16.0)
    n = max(2, int(length / 75.0))
    for i in range(n):
        x = lx - length / 2.0 + 38.0 + (length - 76.0) * i / max(1, n - 1)
        f.ell("bed_shrub", rng.choice(("shrub", "leaf")), x, ly + rng.uniform(-8.0, 8.0),
              z0 + 64.0, 34.0, width * 0.30, 29.0)
        f.ell("bed_flower", rng.choice(("flowerwhite", "flowerred")),
              x + (18.0 if i % 2 == 0 else -18.0), ly + (width * 0.28 if i % 2 else -width * 0.28),
              z0 + 46.0, 12.0, 10.0, 7.0)
    bump("flower beds")


def stone_bench(f, lx, ly, z0, yaw):
    """A stone bench: two supports and a slab seat, facing its local +x of turn."""
    bf = f.sub(lx, ly, yaw, 0.0)
    for sy in (-70.0, 70.0):
        bf.box("bench_leg", "stonedark", 0.0, sy, z0, z0 + 42.0, 40.0, 30.0)
    bf.box("bench_seat", "palestone", 0.0, 0.0, z0 + 42.0, z0 + 54.0, 60.0, 190.0)
    bump("benches")


# ------------------------------------------------------------------ the courtyard pieces
def string_span(f, p1_local, p2_local, pz, sag=42.0, step=95.0):
    """One sagging festoon span between two local points at height pz: segmented wire
    through points on a sine sag, with a warm bulb at each step. World points come from
    the frame, so a turned courtyard carries its wires correctly."""
    x1, y1 = f.world(p1_local[0], p1_local[1])
    x2, y2 = f.world(p2_local[0], p2_local[1])
    span = math.hypot(x2 - x1, y2 - y1)
    n = max(2, int(span / step))
    pts = []
    for i in range(n + 1):
        t = i / float(n)
        x = x1 + (x2 - x1) * t
        y = y1 + (y2 - y1) * t
        z = pz - sag * math.sin(math.pi * t)
        pts.append((x, y, z))
    for i in range(n):
        f.b.seg("string_wire", "wire", pts[i], pts[i + 1], 2.2)
    for i in range(1, n):
        x, y, z = pts[i]
        f.b.ell("string_bulb", "bulb", x, y, z - 9.0, 4.5, 4.5, 6.5)
        bump("string bulbs")
    bump("string spans")


def pergola_side(f, rng, z0, side, hw, hd):
    """One vine pergola along a long edge: posts, a beam, cross rafters to the wall,
    leaf clusters draped on the rafters and grape bunches hanging below them."""
    ly_post = side * (hd - 300.0)
    top = z0 + 250.0
    for k in range(9):
        lx = -1300.0 + k * 325.0
        f.box("pergola_post", "darkmetal", lx, ly_post, z0, top, 12.0, 12.0)
        f.box("pergola_base", "black", lx, ly_post, z0, z0 + 8.0, 20.0, 20.0)
    f.box("pergola_beam", "darkmetal", 0.0, ly_post, top, top + 14.0, 2700.0, 16.0)
    for k in range(9):
        lx = -1300.0 + k * 325.0
        f.box("pergola_rafter", "darkmetal", lx, side * 840.0, top, top + 12.0, 10.0, 440.0)
        for yo in (0.55, 1.0, 1.45):
            ly = side * (620.0 + 140.0 * yo)
            mk = rng.choice(("leaf", "leaf", "shrub"))
            f.ell("pergola_leaf", mk, lx + rng.uniform(-35.0, 35.0),
                  ly + rng.uniform(-20.0, 20.0), top + 34.0 + rng.uniform(-6.0, 10.0),
                  rng.uniform(42.0, 64.0), rng.uniform(32.0, 50.0), rng.uniform(24.0, 38.0),
                  yaw=rng.uniform(0.0, 360.0))
        if k % 2 == 0:
            for (dx, dz, br) in ((0.0, 0.0, 6.5), (7.0, -9.0, 5.5), (-6.0, -8.0, 5.0)):
                f.ell("pergola_grape", "navy", lx + dx, side * 720.0, top - 22.0 + dz,
                      br, br, br * 1.35)
    for k in range(15):
        lx = -1300.0 + k * (2600.0 / 14.0)
        f.ell("pergola_beamleaf", rng.choice(("leaf", "shrub")), lx,
              ly_post + rng.uniform(-14.0, 14.0), top + 30.0 + rng.uniform(-4.0, 8.0),
              rng.uniform(34.0, 52.0), rng.uniform(26.0, 40.0), rng.uniform(20.0, 32.0),
              yaw=rng.uniform(0.0, 360.0))
    bump("pergola sides")


def trellis_west(f, rng, z0, hw):
    """A vine trellis against the west wall: slim posts, two wire lines and leaf
    clusters in front of the wall."""
    lx = -hw + 110.0
    for ly in (-800.0, -400.0, 0.0, 400.0, 800.0):
        f.box("trellis_post", "darkmetal", lx, ly, z0, z0 + 210.0, 10.0, 10.0)
    for dz in (120.0, 170.0):
        f.box("trellis_wire", "wire", lx, 0.0, z0 + dz, z0 + dz + 3.0, 3.0, 1700.0)
    for k in range(12):
        ly = -825.0 + k * 150.0
        f.ell("trellis_leaf", rng.choice(("leaf", "leaf", "shrub")),
              lx + rng.uniform(25.0, 45.0), ly + rng.uniform(-25.0, 25.0),
              z0 + rng.uniform(90.0, 225.0),
              rng.uniform(36.0, 56.0), rng.uniform(28.0, 44.0), rng.uniform(30.0, 48.0),
              yaw=rng.uniform(0.0, 360.0))
    bump("trellis panels")


def tasting_bar(f, rng, z0, hw, bar_name):
    """The tasting bar against the east (+lx) wall, counter facing the court (-lx):
    stone counter, pale top, brass footrail, stools, awning canopy, back cabinet with
    lit bottle shelves, pendants and a warm light."""
    bw, bd = 150.0, 1050.0
    bf = f.sub(hw - 430.0, 0.0, 0.0)
    for py in (-bd / 2.0 + 40.0, bd / 2.0 - 40.0):
        bf.box("bar_post", "black", -bw / 2.0 - 60.0, py, z0, z0 + 260.0, 14.0, 14.0)
    bf.boxc("bar_canopy", "awning", -bw / 2.0 - 30.0, 0.0, z0 + 265.0, 190.0, bd + 120.0, 10.0)
    bf.boxc("bar_fascia", "navy", -bw / 2.0 - 82.0, 0.0, z0 + 225.0, 10.0, bd + 40.0, 46.0)
    bf.text("bar_name", bar_name, -bw / 2.0 - 90.0, 0.0, z0 + 225.0, 23.0, (255, 244, 224), yaw=180.0)
    bf.box("bar_body", "stone", 0.0, 0.0, z0, z0 + 105.0, bw, bd)
    bf.box("bar_top", "palestone", -6.0, 0.0, z0 + 105.0, z0 + 114.0, bw + 24.0, bd + 30.0)
    bf.boxc("bar_footrail", "brass", -bw / 2.0 - 22.0, 0.0, z0 + 31.0, 6.0, bd - 120.0, 6.0)
    for sy in (-390.0, -130.0, 130.0, 390.0):
        stool(bf, -bw / 2.0 - 85.0, sy, z0)
    top = z0 + 114.0
    for gy in (-300.0, -60.0, 180.0, 400.0):
        bottle(bf, "bar_topbottle", -bw / 2.0 + rng.uniform(-15.0, 15.0), gy, top)
        wine_glass(bf, "bar_topglass", -bw / 2.0 + 35.0, gy + 45.0, top)
    wf = f.sub(hw - 75.0, 0.0, 0.0)
    wf.box("bar_cabinet", "black", 0.0, 0.0, z0, z0 + 165.0, 55.0, bd - 140.0)
    for k in range(2):
        sz = z0 + 70.0 + k * 55.0
        wf.box("bar_shelf", "glass", -34.0, 0.0, sz - 2.0, sz + 2.0, 24.0, bd - 200.0)
        wf.box("bar_glow", "shelfglow", -34.0, 0.0, sz + 3.5, sz + 6.5, 18.0, bd - 210.0)
        for j in range(9):
            boty = -((bd - 260.0) / 2.0) + j * ((bd - 260.0) / 8.0) + rng.uniform(-6.0, 6.0)
            bh = rng.uniform(18.0, 28.0)
            wf.cyl("bar_bottle", rng.choice(("bottle", "bottle", "glass", "shelfglow")),
                   -34.0, boty, sz + 2.0, sz + 2.0 + bh, rng.uniform(3.2, 4.4))
    for py in (-260.0, 260.0):
        bf.box("bar_pendant_wire", "darkmetal", -bw / 2.0 - 30.0, py, z0 + 200.0, z0 + 260.0, 2.0, 2.0)
        bf.boxc("bar_pendant", "lantern", -bw / 2.0 - 30.0, py, z0 + 189.0, 16.0, 16.0, 22.0)
    bf.light("bar_light", -bw / 2.0 - 60.0, 0.0, z0 + 225.0, 300.0, 1000.0, (255, 205, 150))
    bump("tasting bars")


def build_courtyard_inframe(b, rng, cx, cy, ground_z, foot, court_name, bar_name, yaw):
    """Queue one full wine courtyard. Everything is placed through a single Frame at the
    courtyard centre, so yaw 0 and yaw 90 courtyards are the same code path."""
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    f = Frame(b, cx, cy, 0.0, yaw)
    # terrace body and stone-slab floor (local -hw..hw, -hd..hd), top of slab = ground_z + 2
    f.box("terrace_body", "stone", 0.0, 0.0, foot, ground_z - 2.0, 2 * hw, 2 * hd)
    f.box("terrace_slab", "stonelight", 0.0, 0.0, ground_z - 2.0, ground_z + 2.0, 2 * hw, 2 * hd)
    floor = ground_z + 2.0
    _floor_inframe(f, floor, hw, hd)
    _walls_inframe(f, floor, hw, hd, court_name)
    # vine pergolas along the north and south edges, over the barrel-table walkways
    pergola_side(f, rng, floor, 1.0, hw, hd)
    pergola_side(f, rng, floor, -1.0, hw, hd)
    trellis_west(f, rng, floor, hw)
    # upright barrel cluster by the west trellis, clear of the walkway runner
    for ly in (-550.0, -180.0, 180.0, 550.0):
        barrel(f, "cluster_barrel", -hw + 270.0, ly, floor)
    tasting_bar(f, rng, floor, hw, bar_name)
    # six barrel tables under the pergola shade, stools facing their tables
    for (tx, ty) in ((-950.0, -560.0), (-950.0, 560.0), (-250.0, -560.0),
                     (-250.0, 560.0), (450.0, -560.0), (450.0, 560.0)):
        barrel_table(f, rng, tx, ty, floor)
    # planters with shrubs and flowers along the north and south walls, east of the gate swing
    flower_bed(f, rng, 700.0, hd - 150.0, floor, 1200.0, 170.0)
    flower_bed(f, rng, -700.0, -hd + 150.0, floor, 1200.0, 170.0)
    # stone benches facing the court
    stone_bench(f, -hw + 300.0, 0.0, floor, 0.0)
    stone_bench(f, 500.0, -hd + 300.0, floor, 90.0)
    # festoon strings across the court, wall top to wall top
    top = floor + WALL_H + 8.0
    for lx in (-900.0, -300.0, 300.0, 900.0):
        string_span(f, (lx, -hd + 20.0), (lx, hd - 20.0), top, sag=46.0)
    f.light("court_glow", 0.0, 0.0, floor + 210.0, 320.0, 1200.0, (255, 205, 150))
    f.light("gate_glow", 0.0, -hd + 420.0, floor + 200.0, 260.0, 1000.0, (255, 205, 150))
    # lanterns on the north wall's court face
    for lx in (-900.0, 900.0):
        f.boxc("wall_lantern", "lantern", lx, hd - 52.0, floor + 180.0, 14.0, 14.0, 24.0)
        f.boxc("wall_lantern_cap", "darkmetal", lx, hd - 52.0, floor + 200.0, 18.0, 18.0, 4.0)


def _floor_inframe(f, floor, hw, hd):
    """Dark walkway cross on the slab (1.2 cm proud, so no coplanar flicker) and a dark
    border strip just inside the walls."""
    f.box("walkway_east", "stonedark", (-hw + 910.0) / 2.0, 0.0, floor, floor + 1.2, hw + 910.0, 300.0)
    f.box("walkway_south", "stonedark", 0.0, (-hd) / 2.0, floor + 0.6, floor + 1.8, 300.0, hd)
    for s in (1.0, -1.0):
        f.box("floor_border", "stonedark", 0.0, s * (hd - 90.0), floor, floor + 1.2, 2 * hw - 180.0, 24.0)
        f.box("floor_border", "stonedark", s * (hw - 90.0), 0.0, floor + 0.6, floor + 1.8, 24.0, 2 * hd - 420.0)
    bump("floor walkways")


def _walls_inframe(f, floor, hw, hd, name):
    wt = 40.0
    f.box("wall", "palestone", -hw + wt / 2.0, 0.0, floor, floor + WALL_H, wt, 2 * hd)
    f.box("wall_cap", "stonedark", -hw + wt / 2.0, 0.0, floor + WALL_H, floor + WALL_H + 8.0, wt + 8.0, 2 * hd + 8.0)
    f.box("wall", "palestone", hw - wt / 2.0, 0.0, floor, floor + WALL_H, wt, 2 * hd)
    f.box("wall_cap", "stonedark", hw - wt / 2.0, 0.0, floor + WALL_H, floor + WALL_H + 8.0, wt + 8.0, 2 * hd + 8.0)
    f.box("wall", "palestone", 0.0, hd - wt / 2.0, floor, floor + WALL_H, 2 * hw - 80.0, wt)
    f.box("wall_cap", "stonedark", 0.0, hd - wt / 2.0, floor + WALL_H, floor + WALL_H + 8.0, 2 * hw - 72.0, wt + 8.0)
    for gx0, gx1 in ((-hw + 40.0, -250.0), (250.0, hw - 40.0)):
        gx = (gx0 + gx1) / 2.0
        f.box("wall", "palestone", gx, -hd + wt / 2.0, floor, floor + WALL_H, gx1 - gx0, wt)
        f.box("wall_cap", "stonedark", gx, -hd + wt / 2.0, floor + WALL_H, floor + WALL_H + 8.0, gx1 - gx0 + 8.0, wt + 8.0)
    for gx in (-250.0, 250.0):
        f.box("gate_pillar", "stone", gx, -hd + wt / 2.0, floor, floor + WALL_H + 60.0, 60.0, 60.0)
        f.box("gate_cap", "stonedark", gx, -hd + wt / 2.0, floor + WALL_H + 60.0, floor + WALL_H + 72.0, 76.0, 76.0)
        f.cyl("gate_lantern_post", "darkmetal", gx, -hd + wt / 2.0, floor + WALL_H + 72.0, floor + WALL_H + 90.0, 2.0)
        f.boxc("gate_lantern", "lantern", gx, -hd + wt / 2.0, floor + WALL_H + 102.0, 15.0, 15.0, 24.0)
        f.boxc("gate_lantern_cap", "darkmetal", gx, -hd + wt / 2.0, floor + WALL_H + 116.0, 19.0, 19.0, 4.0)
    f.boxc("gate_beam", "darkmetal", 0.0, -hd + wt / 2.0, floor + WALL_H + 44.0, 560.0, 22.0, 22.0)
    f.boxc("gate_sign", "black", 0.0, -hd + wt / 2.0, floor + WALL_H - 30.0, 480.0, 12.0, 54.0)
    for hx in (-190.0, 190.0):
        f.box("gate_hanger", "darkmetal", hx, -hd + wt / 2.0, floor + WALL_H - 24.0, floor + WALL_H + 36.0, 4.0, 4.0)
    f.text("courtyard_name", name, 0.0, -hd + wt / 2.0 - 10.0, floor + WALL_H - 30.0, 24.0, (255, 244, 224), yaw=-90.0)
    f.box("gate_step", "palestone", 0.0, -hd - 70.0, floor - 30.0, floor + 4.0, 500.0, 140.0)
    # bollard lanterns flanking the entry path inside the gate
    for bx in (-190.0, 190.0):
        f.box("path_bollard", "black", bx, -hd + 180.0, floor, floor + 68.0, 12.0, 12.0)
        f.boxc("path_bollard_lantern", "lantern", bx, -hd + 180.0, floor + 78.0, 17.0, 17.0, 20.0)
        f.boxc("path_bollard_cap", "darkmetal", bx, -hd + 180.0, floor + 90.0, 21.0, 21.0, 4.0)
    bump("gates")


# ------------------------------------------------------------------ one courtyard on one block
def try_block(b, clear, block, court_name, bar_name, rng):
    """Try block interiors (two turns, a small offset grid) as a courtyard site.
    Returns the centre or None; a courtyard that fails mid-build contributes nothing."""
    x0, x1, y0, y1 = OP.block(block)
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    offsets = [(0.0, 0.0), (600.0, -450.0), (-600.0, 450.0), (600.0, 450.0),
               (-600.0, -450.0), (0.0, 800.0), (0.0, -800.0)]
    for yaw in (0.0, 90.0):
        gx, gd = (hw + MARGIN, hd + MARGIN) if yaw == 0.0 else (hd + MARGIN, hw + MARGIN)
        for (ox, oy) in offsets:
            cx, cy = (x0 + x1) / 2.0 + ox, (y0 + y1) / 2.0 + oy
            if not (x0 + BLOCK_KEEP <= cx - gx and cx + gx <= x1 - BLOCK_KEEP
                    and y0 + BLOCK_KEEP <= cy - gd and cy + gd <= y1 - BLOCK_KEEP):
                continue  # keep clear of streets, sidewalks and the block's street wall
            if keepout(cx - hw, cy - hd) or keepout(cx + hw, cy + hd) or keepout(cx, cy):
                continue
            f = Frame(b, cx, cy, 0.0, yaw)
            pts_local = [(-hw, -hd), (hw, -hd), (-hw, hd), (hw, hd), (0.0, 0.0),
                         (-hw, 0.0), (hw, 0.0), (0.0, -hd), (0.0, hd)]
            zs = []
            ok = True
            for (lx, ly) in pts_local:
                qx, qy = f.world(lx, ly)
                if keepout(qx, qy):
                    ok = False
                    break
                z = land(clear, qx, qy)
                if z is None:
                    ok = False
                    break
                zs.append(z)
            if not ok or len(zs) != len(pts_local):
                continue
            if max(zs) - min(zs) > FLAT_TOL:
                continue
            gz = max(zs)
            foot = min(zs) - 120.0
            if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 1700.0,
                                  what=f"wine courtyard {block}"):
                continue
            local = Batch()
            snap = dict(COUNT)
            try:
                build_courtyard_inframe(local, rng, cx, cy, gz, foot, court_name, bar_name, yaw)
            except Exception as e:  # noqa: BLE001
                COUNT.clear()
                COUNT.update(snap)
                log(f"courtyard FAILED on {block}, nothing from it kept: {e}\n"
                    f"{traceback.format_exc()[-1200:]}")
                return None
            clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 1700.0)
            b.merge(local)
            log(f"built {court_name} on {block} at ({cx:.0f}, {cy:.0f}, floor {gz + 2.0:.0f}, yaw {yaw:.0f})")
            return (cx, cy)
    log(f"skip {block}: no interior spot with room for a courtyard")
    return None


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing asset stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    built = []                  # (block, cx, cy)

    blocks = DP.theme_blocks("oldtown")
    for block in sorted(blocks, key=OP.seed):
        if len(built) >= MAX_COURTS:
            break
        rng = random.Random(OP.seed("pwbcx-" + block))
        court_name = COURT_NAMES[len(built) % len(COURT_NAMES)]
        bar_name = BAR_NAMES[len(built) % len(BAR_NAMES)]
        at = try_block(batch, clear, block, court_name, bar_name, rng)
        if at is not None:
            built.append((block, at[0], at[1]))
    if not built:
        SKIPPED.append("oldtown (nothing fitted)")
        log("oldtown: no block had room for a courtyard")
    else:
        log(f"oldtown: {len(built)} courtyard(s) placed")

    batch.flush()
    names = ", ".join(f"{COURT_NAMES[i % len(COURT_NAMES)]} ({blk})"
                      for i, (blk, _, _) in enumerate(built)) or "none"
    log(f"courtyards built: {len(built)}/{MAX_COURTS} " + names)
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    if len(built) < 2:
        log(f"ERROR: only {len(built)} courtyard(s) built; job 1032 asks for wine bar courtyards "
            "in the old town (every block was tried; see the skip lines above)")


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
