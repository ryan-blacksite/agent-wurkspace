"""742. par_mermaid_lagoons (label prefix pmrmx_, folder City/Paradise/MermaidLagoons).

Ryan's request, word for word (SWARM.md job table row 742): "Swimmable mermaid lagoons:
clear shallow lagoons with a sandy floor, a sunken bar, glass-bottom viewing decks
(rideable: the user can swim in it)".

Governing section (SWARM.md, "Passes on 662-711 and paradise layer 6 (717-758, Dec 13)"),
word for word in substance: 739-758 are add-only hangouts with the same rules as 697-716:
own prefix and folder, city_clear.Clearance before every piece, stand on clear.ground(x, y),
skip and log where that finds nothing, invented names, no people, no real brands, no browns
on furniture, never Ryan's tower, clear of every earlier job's pieces. The rideable ones
(742 mermaid lagoons, 743 cliff slides, 752 luge track) must be usable: water the user can
swim in. Anything in the bay stays clear of every boat lane. Every RULES.md pass holds.
No final pass.

What it builds and where (found at run time, nothing guessed): up to three mermaid lagoons
on the Lagoon Resort's blocks (district_plan.theme_blocks("resort"): columns E-K, rows
S9-S10, fourteen 90 m blocks), each on flat dry ground traced at run time, 15 m inside its
block so streets stay clear. Each lagoon is one checked and claimed site (about 56 x 38 m)
with:
  - a stone plinth and paved deck;
  - a shallow open-water lagoon (sandy floor you can see under the surface, a stepped sand
    beach sloping in at the south-west, entry steps over the south wall, a swim ladder,
    wet-sand and foam at the waterline): never water hidden inside a solid deck;
  - a sunken bar island in the east end of the lagoon: a masonry counter rising just out
    of the water, a bartender platform at water level with a back-bar cabinet, lit bottle
    shelves and a warm strip, five submerged stools whose seats sit under the surface
    facing the counter, a brass foot rail in the water, and a post canopy with valance,
    hanging lanterns and a lit invented-name sign;
  - a glass-bottom viewing deck over the north-west lagoon: a raised plank deck on steel
    posts from the lagoon floor, three steel-framed glass floor panels, glass balustrades,
    a walkable stair flight and landing from the north deck, a bench, planters and a coin
    telescope; coral, fish and a turtle are built on the floor under the glass;
  - coral shapes on the lagoon floor below the water top (staghorn branches, table
    corals, sea fans, rock bommies, anemone tufts, sea grass), shells and starfish on the
    sand steps, an open pearl clam, palms, planter beds, a curtained cabana, loungers,
    a lifeguard chair, a fire-pit lounge, tiki torches, festoon lights, path lamps, an
    entry sign, and a few shadowless warm point lights (the rest of the glow is emissive).
Invented names only, no people, no real brands. Every spot passes Clearance.is_clear
first and is claimed after; a site that fits nowhere is logged and skipped. The resort
is far from the ship channel, but every site is still tested clear of the boat lane,
the River Walk keep-out and the bay water rects.

Safety: the only actors ever destroyed are pmrmx_* from a previous run of this script
(destroyed after every material and mesh has loaded, so a missing asset leaves the old
build intact). Nothing existing is moved, hidden, re-materialled or deleted; nothing is
hidden by this job. Existing materials only (no new assets are created); every path is
verified under unreal/Content/ on this branch before anything is touched.

Run in the live editor (PC session only):
    py "Scripts/par_mermaid_lagoons.py"
Log: par_mermaid_lagoons.txt next to this script. Safe to re-run (destroys only pmrmx_* first).
Units are centimetres, z is up.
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
import rw_keepout as RWK  # noqa: E402

P = "pmrmx_"
FOLDER = "City/Paradise/MermaidLagoons"

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
RB = "/Game/City/RealBuildings/"
PL = "/Game/City/Plazas/"
PB = "/Game/Bay/ParkDetail/"
SG = "/Game/City/Signage/"

# Existing materials only, first choice first. A key with nothing loadable stops the run
# before anything is destroyed (RULES checklist item 8). Every path was verified under
# unreal/Content/ on this branch.
MATS = {
    "white": [PL + "M_PLZ_White", SF + "MI_SF_PaleStone"],
    "stone": [SF + "MI_SF_Stone", PL + "M_PLZ_Stone"],
    "stone_light": [SF + "MI_SF_StoneLight", SF + "MI_SF_PaleStone"],
    "pavers": [LX + "M_Lifex_PaverField", RB + "M_RB_Pavers"],
    "pavers_dark": [RB + "M_RB_Pavers", LX + "M_Lifex_PaverField"],
    "boardwalk": ["/Game/Bay/MI_Bay_Boardwalk", RB + "M_RB_Pavers"],
    "sand": ["/Game/Bay/M_Bay_Sand", SF + "MI_SF_Sand"],
    "sand_wet": [RB + "M_RB_PathGranite", SF + "MI_SF_Paving"],
    "water": [PL + "M_PLZ_Water", "/Game/Bay/M_Bay_Water"],
    "glass": [SF + "MI_SF_Glass", "/Game/City/Storefronts/M_SF_Glass"],
    "glass_teal": ["/Game/Bay/MI_Bay_GlassTeal", SF + "MI_SF_Glass"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "dark_metal": ["/Game/City/Furniture/M_Furn_DarkMetal", LX + "M_Lifex_Black"],
    "black": [LX + "M_Lifex_Black", "/Game/Materials/Exterior/M_Ext_Black"],
    "brass": ["/Game/City/Storefronts/M_SF_BrassGold"],
    "cream": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "teal_fab": [LX + "M_Lifex_AwningTeal", SF + "MI_SF_AwningGreen"],
    "rose_fab": [LX + "M_Lifex_FlowerRed", LX + "M_Lifex_AwningRed"],
    "sun_fab": [LX + "M_Lifex_FruitYellow", LX + "M_Lifex_AwningGold"],
    "navy_fab": [LX + "M_Lifex_UmbNavy", LX + "M_Lifex_AwningTeal"],
    "gelwhite": ["/Game/Bay/BoatsDetail/M_Boatd_GelWhite", PL + "M_PLZ_White"],
    "soil": [LX + "M_Lifex_Soil", PL + "M_PLZ_Soil"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Stone"],
    "glow_warm": [SG + "M_SGN_GlowWarm", RB + "M_RB_Lantern"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "flame": ["/Game/Materials/CEO/M_CEO_Flame", SG + "M_SGN_GlowWarm"],
    "render": [RB + "M_RBT_Render", SF + "MI_SF_StoneLight"],
    "bark": [LX + "MI_Lifex_BarkDark", PB + "MI_ParkX_BarkDark"],
    "leaf": [PB + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "box_leaf": [PB + "MI_ParkX_Leaf_shrub_a", LX + "M_Lifex_LeafA"],
    # underwater life colours (existing bright mats, seen through the water and the glass)
    "coral_orange": [LX + "M_Lifex_FruitRed", LX + "M_Lifex_FlowerRed"],
    "coral_pink": [LX + "M_Lifex_FlowerRed", LX + "M_Lifex_AwningRed"],
    "coral_teal": [LX + "M_Lifex_AwningTeal", "/Game/Bay/MI_Bay_GlassTeal"],
    "coral_lime": [LX + "M_Lifex_FruitGreen", LX + "M_Lifex_AwningGold"],
    "seagrass": [LX + "M_Lifex_LeafA", PB + "MI_ParkX_Leaf_plane"],
    "rock": [SF + "MI_SF_Stone", PL + "M_PLZ_Stone"],
    "rockdark": [LX + "M_Lifex_Black", "/Game/Materials/Exterior/M_Ext_Black"],
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

# Real kit meshes (each loaded before anything is destroyed; a missing mesh is logged
# once here and its builder falls back to a built piece). Paths verified under Content/.
MESH_PATHS = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",        # pivot at the base
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",      # pivot at the soil
    "leaf": "/Game/City/StreetLife/SM_Lifex_LeafA",    # crossed leaf card for fallback crowns
}
REAL = {}
PALM_H = [950.0]   # SM_ext_palm height at scale 1 (read from its bounds when it loads)

NAMES = ["MERMAID LAGOON", "SIREN'S COVE", "PEARL LAGOON"]
BAR_NAMES = ["SIREN'S REST", "THE SUNKEN BAR", "PEARL & FIN"]

SITE_W, SITE_D = 5600.0, 3800.0   # one lagoon site, axis aligned (lx east, ly north)
EDGE_KEEP = 1500.0                 # 15 m inside the block, like the district jobs
MAX_RANGE = 150.0                  # max ground height range under a site (cm)
GRID = 800.0                       # ground-sample pitch (cm)
MAX_SITES = 3

# Lagoon basin, local to the site frame (deck top is lz 0).
LAG_LX, LAG_LY = -700.0, 0.0       # lagoon centre
LAG_W, LAG_D = 3200.0, 2200.0      # lagoon outer size
WALL_H = 170.0                     # wall top over the deck
WALL_T = 24.0                      # wall thickness
FLOOR_T = 8.0                      # lagoon floor slab top over the deck
WATER_T = 150.0                    # open-water top (142 cm of swimmable water)
VD_TOP = 240.0                     # glass-bottom viewing deck top over the deck

# city_ocean.py's ship channel (cited, not imported): heading HC deg, half width HW + falloff HF.
HC, HW, HF, R0 = 40.0, 12.0, 10.0, 40000.0

LOG = []
COUNT = {}
M = {}


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only, first choice first. A key with nothing loadable stops the run
    before anything is destroyed (RULES checklist item 8)."""
    for key, paths in MATS.items():
        for i, path in enumerate(paths):
            if not eal.does_asset_exist(path):
                continue
            mat = unreal.load_asset(path)
            if mat is not None:
                M[key] = mat
                if i:
                    log("material %s: first choice missing, using %s" % (key, path))
                break
        else:
            raise RuntimeError("no existing material for '%s' (tried %s)" % (key, ", ".join(paths)))
    log("materials: %d existing assets loaded, none created" % len(M))


def load_real_meshes():
    """The real kit meshes that exist (loaded before anything is destroyed, like the
    materials). A missing mesh is logged once and its builder uses the fallback."""
    for key, path in MESH_PATHS.items():
        sm = unreal.load_asset(path) if eal.does_asset_exist(path) else None
        if sm is None:
            log("  note: real mesh %s missing (%s): built piece used instead" % (key, path))
            continue
        REAL[key] = sm
        if key == "palm":
            try:
                bb = sm.get_bounding_box()
                PALM_H[0] = max(bb.max.z - bb.min.z, 1.0)
            except Exception as e:  # noqa: BLE001
                log("  note: palm bounds not read (%s); assuming %.0f cm" % (e, PALM_H[0]))
    log("real meshes: %d of %d loaded%s" % (len(REAL), len(MESH_PATHS),
        "; palm %.0f cm tall at scale 1" % PALM_H[0] if "palm" in REAL else ""))


def xform(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(float(x), float(y), float(z)),
                            unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)),
                            unreal.Vector(float(sx), float(sy), float(sz)))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an ISM component)."""
    sm = unreal.load_asset(mesh)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves a pmrmx_ actor to clean up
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
    if mat is not None:      # None keeps the mesh's own slot materials (the real kit meshes)
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM
    base = mat.get_base_material() if mat is not None and hasattr(mat, "get_base_material") else None
    if base is not None and base.get_path_name() not in _flagged:     # Map Check: ISM use flagged
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log("  note: ISM usage not flagged on %s: %s" % (base.get_name(), e))
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(transforms, False, True)
    return a


NO_SHADOW = ("glow", "bulb", "water", "glass", "uplight", "foam", "flame", "warm")


class Batch:
    """Queues instances by (part label, mesh, material key). flush() makes one ISM actor per queue."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is None:       # a real kit mesh keeps its own slot materials
            mk = "-"
        elif mk not in MATS:
            raise KeyError("material key %r is not in MATS" % mk)
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def cone(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, label, mesh, mk, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        sy = sx if sy is None else sy
        sz = sx if sz is None else sz
        if min(sx, sy, sz) < 0.01:
            return
        self._put(label, mesh, mk, xform(x, y, z, yaw, pitch, roll, sx, sy, sz))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights

    def snapshot(self):
        return ({k: len(v) for k, v in self.q.items()}, len(self.texts), len(self.lights))

    def rollback(self, snap):
        counts, nt, nl = snap
        for k in [k for k in self.q if k not in counts]:
            del self.q[k]
        for k, n in counts.items():
            del self.q[k][n:]
        del self.texts[nt:]
        del self.lights[nl:]

    def count(self):
        return sum(len(ts) for ts in self.q.values())

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor("%s_%s_%s" % (label, mk, mesh.rsplit("/", 1)[-1]), mesh,
                      None if mk == "-" else M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log("instanced %d pieces in %d actors; %d signs; %d lights"
            % (n, len(self.q), len(self.texts), len(self.lights)))
        self.q, self.texts, self.lights = {}, [], []


_USED_LABELS = set()


def uniq(label):
    n, k = label, 2
    while n in _USED_LABELS:
        n = "%s_%d" % (label, k)
        k += 1
    _USED_LABELS.add(n)
    return n


def text_now(label, text, x, y, z, yaw, size, rgb):
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", text)
    except Exception:  # noqa: BLE001
        c.set_text(text)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log("  text alignment not set for %s: %s" % (label, e))
    try:
        if eal.does_asset_exist(TEXT_MAT):
            c.set_editor_property("text_material", unreal.load_asset(TEXT_MAT))
    except Exception as e:  # noqa: BLE001
        log("  text material not set for %s: %s" % (label, e))
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + uniq(label))
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + uniq(label))
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx east, ly north, lz up from oz."""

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

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def bar(self, label, mk, lx0, ly0, z0, lx1, ly1, z1, thick):
        x0, y0 = self.world(lx0, ly0)
        x1, y1 = self.world(lx1, ly1)
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        hl = math.hypot(dx, dy)
        ln = math.hypot(hl, dz)
        if ln < 0.5 or thick < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        # positive pitch raises local +x (surf_lagoon precedent): the bar's top end sits at z1
        pitch = math.degrees(math.atan2(dz, hl)) if hl > 0.01 else (90.0 if dz > 0 else -90.0)
        self.b.box(label, mk, (x0 + x1) / 2.0, (y0 + y1) / 2.0, self.oz + (z0 + z1) / 2.0,
                   ln, thick, thick, yaw, pitch)

    def cone(self, label, mk, lx, ly, z0, z1, r, pitch=0.0):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, pitch)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw, pitch, roll)

    def mesh(self, label, mesh, mk, lx, ly, zc, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        x, y = self.world(lx, ly)
        self.b.mesh(label, mesh, mk, x, y, self.oz + zc, self.yaw + yaw, pitch, roll, sx, sy, sz)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


# ------------------------------------------------------------------ site search
def in_shipping_lane(x, y):
    if math.hypot(x, y) < R0:
        return False
    d = abs((math.degrees(math.atan2(y, x)) - HC + 180.0) % 360.0 - 180.0)
    return d <= HW + HF


def on_bay_water(x, y):
    return ((6500.0 <= x <= 60000.0 and -60000.0 <= y <= 60000.0)
            or (-2500.0 <= x <= 6500.0 and 6500.0 <= y <= 60000.0))


def site_samples(cx, cy):
    pts = []
    x = cx - SITE_W / 2.0
    while x <= cx + SITE_W / 2.0 + 1.0:
        y = cy - SITE_D / 2.0
        while y <= cy + SITE_D / 2.0 + 1.0:
            pts.append((x, y))
            y += GRID
        x += GRID
    return pts


def check_candidate(clear, cx, cy):
    """(True, glo, ghi, deckz) when a lagoon site centred at cx, cy fits, else (False, reason)."""
    for (x, y) in site_samples(cx, cy):
        if RWK.rw_keepout(x, y):
            return False, "inside the River Walk keep-out at (%.0f, %.0f)" % (x, y)
        if in_shipping_lane(x, y):
            return False, "inside the ship channel lane at (%.0f, %.0f)" % (x, y)
        if on_bay_water(x, y):
            return False, "over bay water at (%.0f, %.0f)" % (x, y)
    zs = []
    for (x, y) in site_samples(cx, cy):
        z = clear.ground(x, y)
        if z is None:
            return False, "no ground traced at (%.0f, %.0f)" % (x, y)
        zs.append(z)
    glo, ghi = min(zs), max(zs)
    if ghi - glo > MAX_RANGE:
        return False, "ground range %.0f over %.0f x %.0f is too steep" % (ghi - glo, SITE_W, SITE_D)
    return True, glo, ghi, ghi


# ------------------------------------------------------------------ builders (site frame: deck top is lz 0)
def build_plinth(f, w, d, mn, mx):
    f.b.box("plinth", "stone", f.ox, f.oy, (mn - 100.0 + mx + 20.0) / 2.0,
            w + 300.0, d + 300.0, mx + 20.0 - (mn - 100.0), f.yaw)
    f.b.box("plinth_cap", "pavers_dark", f.ox, f.oy, mx + 22.0, w + 308.0, d + 308.0, 6.0, f.yaw)
    f.b.box("deck", "pavers", f.ox, f.oy, mx + 27.0, w, d, 8.0, f.yaw)
    # a darker paver border inset from the deck edge (N/S and E/W runs butt at the corners)
    f.box("deck_inlay", "pavers_dark", 0.0, d / 2.0 - 330.0, 0.0, 1.5, w - 720.0, 60.0)
    f.box("deck_inlay", "pavers_dark", 0.0, -(d / 2.0 - 330.0), 0.0, 1.5, w - 720.0, 60.0)
    f.box("deck_inlay", "pavers_dark", w / 2.0 - 330.0, 0.0, 0.0, 1.5, 60.0, d - 720.0)
    f.box("deck_inlay", "pavers_dark", -(w / 2.0 - 330.0), 0.0, 0.0, 1.5, 60.0, d - 720.0)
    bump("plinths")
    return mx + 31.0


def build_lagoon(f, rng):
    """The shallow open-water lagoon: sandy floor you can see, stepped sand beach,
    walls and coping, the water slab, entry steps and a swim ladder."""
    # sandy floor with scattered darker wet patches lying on it
    f.box("lagoon_floor", "sand", LAG_LX, LAG_LY, 0.0, FLOOR_T, LAG_W, LAG_D)
    for _ in range(10):
        px = LAG_LX + rng.uniform(-LAG_W / 2.0 + 300.0, LAG_W / 2.0 - 300.0)
        py = LAG_LY + rng.uniform(-LAG_D / 2.0 + 300.0, LAG_D / 2.0 - 300.0)
        if 150.0 < px < 950.0 and -850.0 < py < 850.0:
            continue    # keep the sunken bar island clear
        f.ell("lagoon_patch", "sand_wet", px, py, FLOOR_T + 1.0,
              rng.uniform(60.0, 150.0), rng.uniform(50.0, 110.0), 3.0, yaw=rng.uniform(0.0, 180.0))
    # stone walls on all four sides (side walls full length, end walls butt between them)
    f.box("lagoon_wall", "stone", LAG_LX - LAG_W / 2.0 + WALL_T / 2.0, LAG_LY, 0.0, WALL_H, WALL_T, LAG_D)
    f.box("lagoon_wall", "stone", LAG_LX + LAG_W / 2.0 - WALL_T / 2.0, LAG_LY, 0.0, WALL_H, WALL_T, LAG_D)
    f.box("lagoon_wall", "stone", LAG_LX, LAG_LY - LAG_D / 2.0 + WALL_T / 2.0, 0.0, WALL_H,
          LAG_W - 2 * WALL_T, WALL_T)
    f.box("lagoon_wall", "stone", LAG_LX, LAG_LY + LAG_D / 2.0 - WALL_T / 2.0, 0.0, WALL_H,
          LAG_W - 2 * WALL_T, WALL_T)
    # the water: one open slab between the walls, top below the coping
    f.box("lagoon_water", "water", LAG_LX, LAG_LY, FLOOR_T, WATER_T,
          LAG_W - 2 * WALL_T, LAG_D - 2 * WALL_T)
    # coping ring proud of the walls (side runs cover the corners, end runs butt between them)
    cop_w = 64.0
    for sgn in (-1.0, 1.0):
        f.box("lagoon_coping", "white", LAG_LX + sgn * (LAG_W / 2.0 - WALL_T / 2.0), LAG_LY,
              WALL_H, WALL_H + 7.0, cop_w, LAG_D + 2 * cop_w)
        f.box("lagoon_coping", "white", LAG_LX, LAG_LY + sgn * (LAG_D / 2.0 - WALL_T / 2.0),
              WALL_H, WALL_H + 7.0, LAG_W - WALL_T - cop_w, cop_w)
    # stepped sand beach at the south-west: three sand steps down into the water,
    # a wet band on the top step and foam strips where the middle step meets the water
    beach_x = -1600.0
    for k, top in enumerate((165.0, 118.0, 70.0)):
        f.box("beach_step", "sand", beach_x, -960.0 + k * 240.0, FLOOR_T, top, 1400.0, 240.0)
    f.box("beach_wet", "sand_wet", beach_x, -975.0, 165.0, 167.0, 1360.0, 210.0)
    for i in range(4):
        bx = beach_x - 560.0 + i * 373.0 + rng.uniform(-25.0, 25.0)
        f.box("beach_foam", "white", bx, -842.0 + rng.uniform(-12.0, 12.0), WATER_T, WATER_T + 3.0,
              190.0, 22.0, yaw=rng.uniform(-8.0, 8.0))
    # entry steps over the south wall at the beach: four treads up from the deck to a
    # landing slab resting on the coping, sill stones on the deck at the foot
    land_y = LAG_LY - LAG_D / 2.0 + WALL_T / 2.0
    f.box("entry_landing", "white", beach_x, land_y, WALL_H + 7.0, WALL_H + 15.0, 320.0, 210.0)
    for k, top in enumerate((180.0, 135.0, 90.0, 45.0)):
        f.box("entry_step", "white", beach_x, land_y - 105.0 - 27.5 - k * 55.0, FLOOR_T, top, 320.0, 55.0)
    for sgn in (-1.0, 1.0):
        f.box("entry_cheek", "stone", beach_x + sgn * 175.0, land_y - 105.0 - 27.5 - 110.0, 0.0, 150.0, 30.0, 260.0)
    # swim ladder just inside the west wall, rails grabbing over the coping
    for sy in (-60.0, 60.0):
        f.cyl("lagoon_ladder", "steel", LAG_LX - LAG_W / 2.0 + WALL_T + 26.0, -300.0 + sy,
              FLOOR_T, WALL_H + 60.0, 4.0)
    for z in (40.0, 82.0, 124.0):
        f.rod("lagoon_rung", "steel", LAG_LX - LAG_W / 2.0 + WALL_T + 26.0, -300.0, z, 120.0, 3.0,
              yaw=0.0, pitch=0.0, roll=90.0)
    bump("lagoons")


def staghorn(f, rng, lx, ly, z0, h, mk):
    """A branching staghorn coral: grey rock foot, branches splitting upward with pale tips."""
    f.ell("coral_foot", "rockdark", lx, ly, z0 + 8.0, 34.0, 30.0, 12.0)
    n = 6
    for k in range(n):
        a = k * 360.0 / n + rng.uniform(-14.0, 14.0)
        lean = rng.uniform(12.0, 30.0)
        l1 = h * rng.uniform(0.45, 0.6)
        bx, by = rel(lx, ly, a, math.sin(math.radians(lean)) * l1, 0.0)
        f.bar("coral_branch", mk, lx, ly, z0 + 10.0, bx, by, z0 + 10.0 + l1, 13.0)
        l2 = h - l1
        lean2 = lean + rng.uniform(8.0, 22.0)
        cx, cy = rel(bx, by, a, math.sin(math.radians(lean2)) * l2, 0.0)
        f.bar("coral_twig", mk, bx, by, z0 + 10.0 + l1, cx, cy, z0 + 10.0 + l1 + l2, 8.0)
        f.ell("coral_tip", "gelwhite", cx, cy, z0 + 10.0 + l1 + l2 + 4.0, 10.0, 10.0, 9.0)
    bump("staghorn corals")


def table_coral(f, rng, lx, ly, z0, r, mk):
    """A table coral: stem, flat disc top and rim knobs."""
    f.cyl("coral_stem", "rockdark", lx, ly, z0, z0 + 55.0, 16.0)
    f.cyl("coral_table", mk, lx, ly, z0 + 55.0, z0 + 68.0, r)
    for k in range(8):
        a = k * 45.0 + rng.uniform(-8.0, 8.0)
        kx, ky = rel(lx, ly, a, r - 6.0, 0.0)
        f.ell("coral_knob", mk, kx, ky, z0 + 72.0, 12.0, 12.0, 10.0)
    bump("table corals")


def sea_fan(f, rng, lx, ly, z0, r, mk):
    """A sea fan: two thin crossing vertical fans on a rock foot."""
    f.ell("coral_foot", "rockdark", lx, ly, z0 + 6.0, 22.0, 20.0, 9.0)
    f.cyl("coral_stem", mk, lx, ly, z0 + 8.0, z0 + 30.0, 7.0)
    f.ell("coral_fan", mk, lx, ly, z0 + 30.0 + r * 0.7, r, 10.0, r * 0.75, yaw=rng.uniform(0.0, 180.0))
    f.ell("coral_fan", mk, lx, ly, z0 + 30.0 + r * 0.55, r * 0.7, 9.0, r * 0.6,
          yaw=rng.uniform(0.0, 180.0))
    bump("sea fans")


def bommie(f, rng, lx, ly, z0, r, mk):
    """A rock bommie with coral heads growing on top."""
    f.ell("coral_rock", "rock", lx, ly, z0 + r * 0.35, r, r * 0.85, r * 0.5)
    f.ell("coral_rock", "rockdark", lx + r * 0.3, ly - r * 0.2, z0 + r * 0.7, r * 0.55, r * 0.5, r * 0.35)
    for k in range(6):
        a = rng.uniform(0.0, 360.0)
        d = rng.uniform(0.0, r * 0.6)
        kx, ky = rel(lx, ly, a, d, 0.0)
        f.ell("coral_head", mk, kx, ky, z0 + r * 0.75 + rng.uniform(0.0, 18.0),
              rng.uniform(10.0, 20.0), rng.uniform(10.0, 20.0), rng.uniform(9.0, 16.0))
    bump("bommies")


def anemone(f, rng, lx, ly, z0, mk):
    """An anemone tuft: tentacle cones round a pale mouth on a small rock."""
    f.ell("coral_foot", "rockdark", lx, ly, z0 + 5.0, 20.0, 18.0, 8.0)
    for k in range(10):
        a = k * 36.0 + rng.uniform(-10.0, 10.0)
        d = rng.uniform(4.0, 16.0)
        kx, ky = rel(lx, ly, a, d, 0.0)
        f.cone("coral_tentacle", mk, kx, ky, z0 + 8.0, z0 + rng.uniform(26.0, 40.0), 5.5)
    f.ell("coral_mouth", "gelwhite", lx, ly, z0 + 14.0, 9.0, 9.0, 6.0)
    bump("anemones")


def seagrass(f, rng, lx, ly, z0):
    """A sea-grass tuft: five thin leaning blades."""
    for k in range(5):
        a = rng.uniform(0.0, 360.0)
        h = rng.uniform(45.0, 95.0)
        lean = rng.uniform(6.0, 18.0)
        ex, ey = rel(lx, ly, a, math.sin(math.radians(lean)) * h, 0.0)
        f.bar("grass_blade", "seagrass", lx, ly, z0, ex, ey, z0 + h, 4.5)
    bump("seagrass tufts")


def build_corals(f, rng):
    """Coral shapes across the lagoon floor, kept below the water top, off the beach
    steps (south-west) and off the sunken bar (east)."""
    makers = ["staghorn", "table", "fan", "bommie", "anemone", "grass"]
    mats = ["coral_orange", "coral_pink", "coral_teal", "coral_lime"]
    spots = []
    gx = LAG_LX - LAG_W / 2.0 + 350.0
    while gx <= LAG_LX + LAG_W / 2.0 - 350.0:
        gy = LAG_LY - LAG_D / 2.0 + 350.0
        while gy <= LAG_LY + LAG_D / 2.0 - 350.0:
            on_beach = gx < -800.0 and gy < -250.0
            on_bar = gx > 100.0 and -850.0 < gy < 850.0
            if not on_beach and not on_bar:
                spots.append((gx + rng.uniform(-90.0, 90.0), gy + rng.uniform(-90.0, 90.0)))
            gy += 430.0
        gx += 460.0
    for i, (lx, ly) in enumerate(spots):
        kind = makers[(i + rng.randint(0, 2)) % len(makers)]
        mk = mats[(i * 2 + rng.randint(0, 1)) % len(mats)]
        if kind == "staghorn":
            staghorn(f, rng, lx, ly, FLOOR_T, rng.uniform(80.0, 105.0), mk)
        elif kind == "table":
            table_coral(f, rng, lx, ly, FLOOR_T, rng.uniform(55.0, 85.0), mk)
        elif kind == "fan":
            sea_fan(f, rng, lx, ly, FLOOR_T, rng.uniform(45.0, 62.0), mk)
        elif kind == "bommie":
            bommie(f, rng, lx, ly, FLOOR_T, rng.uniform(45.0, 70.0), mk)
        elif kind == "anemone":
            anemone(f, rng, lx, ly, FLOOR_T, mk)
        else:
            seagrass(f, rng, lx, ly, FLOOR_T)
    # shells and starfish on the sand steps (top steps at z 165 and 118, wet band at 167)
    for k in range(6):
        sx = -1600.0 + rng.uniform(-620.0, 620.0)
        sy = -960.0 + rng.uniform(-80.0, 80.0)
        f.ell("shell", "gelwhite", sx, sy, 172.0, 12.0, 9.0, 7.0, yaw=rng.uniform(0.0, 180.0))
    for k in range(3):
        sx = -1600.0 + rng.uniform(-600.0, 600.0)
        sy = -720.0 + rng.uniform(-60.0, 60.0)
        a0 = rng.uniform(0.0, 72.0)
        f.ell("starfish", "coral_orange", sx, sy, 124.0, 14.0, 14.0, 6.0)
        for a in range(5):
            ax, ay = rel(sx, sy, a0 + a * 72.0, 26.0, 0.0)
            f.boxc("starfish", "coral_orange", ax, ay, 123.0, 30.0, 11.0, 7.0, yaw=a0 + a * 72.0)
    # an open pearl clam in the shallows east of the beach steps
    cx0, cy0 = -350.0, -700.0
    f.ell("clam_base", "gelwhite", cx0, cy0, FLOOR_T + 16.0, 72.0, 56.0, 22.0)
    f.ell("clam_lid", "gelwhite", cx0 - 8.0, cy0 + 30.0, FLOOR_T + 62.0, 68.0, 52.0, 18.0,
          yaw=15.0, pitch=-38.0)
    f.ell("clam_pearl", "glow_warm", cx0, cy0, FLOOR_T + 36.0, 22.0, 22.0, 22.0)
    for dx, dy in ((-95.0, -30.0), (90.0, 40.0), (60.0, -70.0)):
        f.ell("clam_rock", "rock", cx0 + dx, cy0 + dy, FLOOR_T + 10.0, 30.0, 24.0, 16.0)
    bump("pearl clams")


def build_fish(f, rng):
    """Fish and a turtle on the lagoon floor under the glass panels, all below the water top."""
    fish_mats = ["coral_orange", "coral_teal", "coral_pink", "sun_fab"]
    for k in range(8):
        fx = rng.uniform(-1750.0, -50.0)
        fy = rng.uniform(420.0, 880.0)
        yaw = rng.uniform(0.0, 360.0)
        ff = f.sub(fx, fy, yaw, FLOOR_T + rng.uniform(88.0, 118.0))
        ff.ell("fish_body", fish_mats[k % len(fish_mats)], 0.0, 0.0, 0.0, 32.0, 10.0, 13.0)
        ff.boxc("fish_tail", fish_mats[k % len(fish_mats)], -40.0, 0.0, 0.0, 22.0, 4.0, 26.0, yaw=35.0)
        ff.ell("fish_eye", "black", 24.0, 7.0, 3.0, 3.0, 2.0, 3.0)
        bump("fish")
    # a turtle resting under the middle glass panel
    tf = f.sub(-875.0, 650.0, 35.0, FLOOR_T + 78.0)
    tf.ell("turtle_shell", "coral_teal", 0.0, 0.0, 0.0, 58.0, 44.0, 22.0)
    tf.ell("turtle_head", "seagrass", 68.0, 0.0, -4.0, 16.0, 12.0, 11.0)
    for dx, dy in ((38.0, 42.0), (38.0, -42.0), (-38.0, 42.0), (-38.0, -42.0)):
        tf.ell("turtle_flipper", "seagrass", dx, dy, -10.0, 20.0, 9.0, 6.0, yaw=40.0 if dy > 0 else -40.0)
    bump("turtles")


def build_sunken_bar(f, rng, bar_name):
    """The sunken bar island in the lagoon's east end: counter just out of the water,
    submerged stools, bartender platform at water level, back bar, canopy and lanterns."""
    # counter base rising from the lagoon floor to just above the water, stone top over it
    f.box("bar_base", "stone", 410.0, 0.0, FLOOR_T, 168.0, 300.0, 1400.0)
    f.box("bar_top", "white", 410.0, 0.0, 168.0, 176.0, 360.0, 1480.0)
    f.box("bar_trim", "brass", 232.0, 0.0, 160.0, 168.0, 12.0, 1400.0)
    # fluted dark fins on the counter's west face, between the waterline and the top
    ly = -660.0
    while ly <= 660.0:
        f.box("bar_fin", "dark_metal", 256.0, ly, 70.0, 160.0, 6.0, 9.0)
        ly += 44.0
    # brass foot rail in the water along the customer side
    f.rod("bar_footrail", "brass", 205.0, 0.0, 92.0, 1320.0, 4.0, yaw=0.0, pitch=0.0, roll=90.0)
    for ly in (-560.0, -280.0, 0.0, 280.0, 560.0):
        f.rod("bar_rail_post", "brass", 234.0, ly, 92.0, 56.0, 3.0, yaw=0.0, pitch=90.0)
    # submerged stools facing the counter: feet on the lagoon floor, seats under the surface
    stool_mats = ["teal_fab", "cream", "rose_fab", "cream", "teal_fab"]
    for i, ly in enumerate((-560.0, -280.0, 0.0, 280.0, 560.0)):
        f.cyl("stool_base", "dark_metal", 120.0, ly, FLOOR_T, FLOOR_T + 8.0, 26.0)
        f.cyl("stool_post", "steel", 120.0, ly, FLOOR_T + 8.0, 104.0, 5.0)
        f.cyl("stool_seat", stool_mats[i], 120.0, ly, 104.0, 116.0, 32.0)
        bump("bar stools")
    # glasses on the counter top (seen against the water)
    for gx, gy in ((380.0, -420.0), (440.0, -180.0), (380.0, 120.0), (440.0, 380.0), (410.0, 560.0)):
        f.cyl("bar_glass", "glass_teal", gx, gy, 176.0, 192.0, 6.0)
    # bartender platform at water level behind the counter, back-bar cabinet on it
    f.box("bar_platform", "stone_light", 675.0, 0.0, FLOOR_T, WATER_T, 230.0, 1480.0)
    f.box("bar_platform_top", "boardwalk", 675.0, 0.0, WATER_T, WATER_T + 6.0, 238.0, 1488.0)
    f.box("back_cabinet", "render", 740.0, 0.0, WATER_T + 6.0, 336.0, 90.0, 1240.0)
    f.box("back_top", "dark_metal", 740.0, 0.0, 336.0, 344.0, 104.0, 1280.0)
    for z in (222.0, 272.0, 322.0):
        f.box("back_shelf", "dark_metal", 672.0, 0.0, z, z + 6.0, 58.0, 1180.0)
        f.box("back_strip", "glow_warm", 672.0, 0.0, z - 5.0, z - 2.0, 52.0, 1160.0)
        for i in range(11):
            by = -540.0 + 108.0 * i + rng.uniform(-6.0, 6.0)
            f.cyl("back_bottle", ("sun_fab", "glass_teal", "coral_pink")[(i + int(z)) % 3],
                  672.0, by, z + 6.0, z + 36.0, 7.0)
    for gy in (-320.0, 0.0, 320.0):    # shakers and a sink rail on the cabinet face
        f.cyl("back_shaker", "steel", 688.0, gy, WATER_T + 6.0, WATER_T + 34.0, 7.0)
    # canopy on four posts standing in the lagoon, fabric roof, valance and lanterns
    for px, py in ((220.0, -780.0), (220.0, 780.0), (820.0, -780.0), (820.0, 780.0)):
        f.cyl("canopy_post", "dark_metal", px, py, FLOOR_T, 380.0, 7.0)
        f.cyl("canopy_foot", "dark_metal", px, py, FLOOR_T, FLOOR_T + 30.0, 20.0)
    f.box("canopy_roof", "cream", 520.0, 0.0, 380.0, 392.0, 820.0, 1780.0)
    f.box("canopy_trim", "teal_fab", 520.0, 0.0, 392.0, 398.0, 840.0, 1800.0)
    f.box("canopy_valance_w", "cream", 116.0, 0.0, 330.0, 380.0, 8.0, 1780.0)
    f.box("canopy_valance_e", "cream", 924.0, 0.0, 330.0, 380.0, 8.0, 1780.0)
    for lx, ly in ((400.0, -450.0), (400.0, 0.0), (400.0, 450.0), (700.0, -450.0), (700.0, 450.0)):
        f.cyl("canopy_cord", "dark_metal", lx, ly, 330.0, 380.0, 1.5)
        f.ell("canopy_lantern", "glow_warm", lx, ly, 318.0, 12.0, 12.0, 15.0)
    f.light("bar_light", 410.0, 0.0, 300.0, 520.0, 1200.0, (255, 214, 170))
    # lit name on the west valance, facing the stools and the lagoon
    tag = "bar_" + bar_name[:10].replace(" ", "_").replace("&", "and").replace("'", "").lower()
    f.text(tag, bar_name, 104.0, 0.0, 356.0, 44.0, (255, 226, 180), yaw=180.0)
    bump("sunken bars")


# glass panel holes in the viewing deck (x0, x1, y0, y1), inside deck rect below
VD_X0, VD_X1, VD_Y0, VD_Y1 = -1950.0, 150.0, 250.0, 1050.0
VD_HOLES = [(-1850.0, -1300.0, 410.0, 890.0),
            (-1150.0, -600.0, 410.0, 890.0),
            (-450.0, 100.0, 410.0, 890.0)]


def build_viewing_deck(f, rng):
    """The glass-bottom viewing deck over the north-west lagoon: steel posts from the
    lagoon floor, plank floor with three steel-framed glass panels, glass balustrades,
    and the walkable stair + landing from the north deck (east end of the north rail)."""
    # support posts from the lagoon floor to the deck underside
    for px in (-1850.0, -950.0, -50.0):
        for py in (330.0, 650.0, 970.0):
            f.cyl("vd_post", "steel", px, py, FLOOR_T, VD_TOP - 22.0, 9.0)
            f.cyl("vd_post_foot", "dark_metal", px, py, FLOOR_T, FLOOR_T + 26.0, 24.0)
    # plank fillers round the glass holes (each run butts its neighbours, none overlap)
    z0, z1 = VD_TOP - 22.0, VD_TOP
    f.box("vd_plank", "boardwalk", (VD_X0 + VD_X1) / 2.0, (VD_Y0 + 410.0) / 2.0, z0, z1,
          VD_X1 - VD_X0, 410.0 - VD_Y0)
    f.box("vd_plank", "boardwalk", (VD_X0 + VD_X1) / 2.0, (890.0 + VD_Y1) / 2.0, z0, z1,
          VD_X1 - VD_X0, VD_Y1 - 890.0)
    fillers = [(-1950.0, -1850.0), (-1300.0, -1150.0), (-600.0, -450.0), (100.0, 150.0)]
    for fx0, fx1 in fillers:
        if fx1 - fx0 >= 10.0:
            f.box("vd_plank", "boardwalk", (fx0 + fx1) / 2.0, 650.0, z0, z1, fx1 - fx0, 480.0)
    # steel-framed glass panels set into the holes, glass top 8 cm below the plank tops
    for (hx0, hx1, hy0, hy1) in VD_HOLES:
        cx, cy = (hx0 + hx1) / 2.0, (hy0 + hy1) / 2.0
        f.box("vd_frame", "steel", cx, hy0 + 10.0, VD_TOP - 18.0, VD_TOP - 2.0, hx1 - hx0, 20.0)
        f.box("vd_frame", "steel", cx, hy1 - 10.0, VD_TOP - 18.0, VD_TOP - 2.0, hx1 - hx0, 20.0)
        f.box("vd_frame", "steel", hx0 + 10.0, cy, VD_TOP - 18.0, VD_TOP - 2.0, 20.0, hy1 - hy0 - 40.0)
        f.box("vd_frame", "steel", hx1 - 10.0, cy, VD_TOP - 18.0, VD_TOP - 2.0, 20.0, hy1 - hy0 - 40.0)
        f.box("vd_glass", "glass", cx, cy, VD_TOP - 14.0, VD_TOP - 8.0,
              (hx1 - hx0) - 40.0, (hy1 - hy0) - 40.0)
    # glass balustrade on the west, south and north edges (north edge gap at the landing),
    # plus the east edge runs either side of the landing mouth
    def rail_run(lx0, ly0, lx1, ly1):
        ln = math.hypot(lx1 - lx0, ly1 - ly0)
        if ln < 30.0:
            return
        yawr = math.degrees(math.atan2(ly1 - ly0, lx1 - lx0))
        mx, my = (lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0
        f.boxc("vd_rail_glass", "glass", mx, my, VD_TOP + 52.0, ln, 4.0, 76.0, yaw=yawr)
        f.boxc("vd_rail_top", "steel", mx, my, VD_TOP + 94.0, ln, 8.0, 8.0, yaw=yawr)
        n = max(2, int(math.ceil(ln / 700.0)) + 1)
        for i in range(n):
            t = i / float(n - 1)
            f.cyl("vd_rail_post", "steel", lx0 + (lx1 - lx0) * t, ly0 + (ly1 - ly0) * t,
                  VD_TOP, VD_TOP + 98.0, 4.0)
    inset = 14.0
    rail_run(VD_X0 + inset, VD_Y0 + inset, VD_X1 - inset, VD_Y0 + inset)          # south edge
    rail_run(VD_X0 + inset, VD_Y1 - inset, VD_X0 + inset, VD_Y0 + inset)          # west edge
    rail_run(VD_X0 + inset, VD_Y1 - inset, -340.0, VD_Y1 - inset)                 # north, west of landing mouth
    rail_run(60.0, VD_Y1 - inset, VD_X1 - inset, VD_Y1 - inset)                   # north, east of landing mouth
    rail_run(VD_X1 - inset, VD_Y1 - inset, VD_X1 - inset, VD_Y0 + inset)          # east edge
    # bench along the north edge (view over the lagoon), planters, telescope at the west end
    f.box("vd_bench_seat", "white", -1100.0, 978.0, VD_TOP + 42.0, VD_TOP + 54.0, 520.0, 52.0)
    f.box("vd_bench_back", "white", -1100.0, 1010.0, VD_TOP + 42.0, VD_TOP + 105.0, 520.0, 10.0)
    for bx in (-1320.0, -880.0):
        f.box("vd_bench_leg", "dark_metal", bx, 978.0, VD_TOP, VD_TOP + 42.0, 10.0, 44.0)
    for px, py in ((-1800.0, 320.0), (-20.0, 320.0)):
        # hollow planter: four stone walls round an open soil bed, shrubs on the soil
        f.box("vd_planter", "planter", px, py - 48.0, VD_TOP, VD_TOP + 42.0, 240.0, 14.0)
        f.box("vd_planter", "planter", px, py + 48.0, VD_TOP, VD_TOP + 42.0, 240.0, 14.0)
        f.box("vd_planter", "planter", px - 113.0, py, VD_TOP, VD_TOP + 42.0, 14.0, 68.0)
        f.box("vd_planter", "planter", px + 113.0, py, VD_TOP, VD_TOP + 42.0, 14.0, 68.0)
        f.box("vd_planter_soil", "soil", px, py, VD_TOP + 34.0, VD_TOP + 38.0, 212.0, 68.0)
        for dx in (-70.0, 0.0, 70.0):
            f.ell("vd_shrub", "box_leaf", px + dx, py, VD_TOP + 66.0, 34.0, 30.0, 28.0)
    tf = f.sub(-1820.0, 950.0, 0.0, VD_TOP)
    tf.cyl("telescope_post", "dark_metal", 0.0, 0.0, 0.0, 108.0, 9.0)
    tf.cyl("telescope_base", "dark_metal", 0.0, 0.0, 0.0, 10.0, 30.0)
    tf.rod("telescope_tube", "brass", -18.0, 0.0, 128.0, 110.0, 13.0, yaw=0.0, pitch=-38.0, roll=0.0)
    tf.boxc("telescope_eye", "black", 18.0, 0.0, 96.0, 26.0, 14.0, 14.0)
    # walkable stair from the north main deck up to a landing on the coping, then onto
    # the viewing deck through the gap in its north rail (mouth x -340..60)
    lx0, lx1 = -340.0, 60.0
    land_cy = (VD_Y1 + 1240.0) / 2.0
    f.box("vd_landing", "boardwalk", (lx0 + lx1) / 2.0, land_cy, VD_TOP - 16.0, VD_TOP, lx1 - lx0, 1240.0 - VD_Y1)
    for px in (lx0 + 30.0, lx1 - 30.0):
        f.cyl("vd_land_post", "steel", px, 1180.0, -10.0, VD_TOP - 16.0, 9.0)
    ntr = 15
    rise = VD_TOP / ntr
    for k in range(ntr):
        top = VD_TOP - (k + 1) * rise
        cy = 1240.0 + 30.0 * (k + 0.5)
        f.box("vd_stair_tread", "stone_light", (lx0 + lx1) / 2.0, cy, top - 18.0, top, lx1 - lx0, 32.0)
    for sgn in (-1.0, 1.0):
        sx = (lx0 + lx1) / 2.0 + sgn * ((lx1 - lx0) / 2.0 - 8.0)
        fy = 1240.0 + 30.0 * ntr
        f.bar("vd_stair_stringer", "steel", sx, 1240.0, VD_TOP - 20.0, sx, fy, 20.0, 12.0)
        f.bar("vd_stair_rail", "steel", sx, 1240.0, VD_TOP + 92.0, sx, fy, 108.0, 6.0)
        for t in (0.0, 0.5, 1.0):
            py = 1240.0 + 30.0 * ntr * t
            pz = VD_TOP - VD_TOP * t
            rail_z = (VD_TOP + 92.0) * (1.0 - t) + 108.0 * t
            f.cyl("vd_stair_rail_post", "steel", sx, py, pz - 6.0, rail_z + 3.0, 3.5)
    bump("glass viewing decks")
    f.light("vd_light", -900.0, 650.0, VD_TOP + 160.0, 320.0, 1000.0, (255, 220, 180))


def palm(f, rng, lx, ly, z0, h, light=False):
    """A palm: the real SM_ext_palm mesh scaled to h when it loads, else a slim ringed
    trunk with a slight lean and a leaf-card crown. The rng draws are the same either
    way, so every later jittered piece lands where it landed."""
    lean = rng.uniform(-4.0, 4.0)
    la = rng.uniform(0.0, 360.0)
    fronds = [(k * 360.0 / 9.0 + rng.uniform(-8.0, 8.0), rng.uniform(-30.0, 30.0)) for k in range(9)]
    if "palm" in REAL:               # pivot at the base; bounds height set the scale at load
        s = h / PALM_H[0]
        f.mesh("palm", MESH_PATHS["palm"], None, lx, ly, z0, yaw=la, sx=s)
        f.cyl("palm_uplight", "glow_warm", lx, ly, z0 + 2.0, z0 + 7.0, 18.0)
        if light:
            f.light("palm_light", lx, ly, z0 + 120.0, 200.0, 700.0)
        bump("palms")
        return
    segs, sh = 7, (h - 60.0) / 7.0
    x, y = lx, ly
    for k in range(segs):
        r = 21.0 - k * 1.3
        dx, dy = rel(0.0, 0.0, la, math.sin(math.radians(lean)) * sh, 0.0)
        f.cyl("palm_trunk", "bark", x + dx / 2.0, y + dy / 2.0, z0 + k * sh - 2.0, z0 + (k + 1) * sh, r)
        x, y = x + dx, y + dy
    top = z0 + h - 60.0
    for a, tilt in fronds:  # leaf-card crown, no smooth blobs
        if "leaf" in REAL:
            f.mesh("palm_leaf", MESH_PATHS["leaf"], None, x, y, top + 30.0, yaw=a, pitch=tilt, sx=2.6)
        else:
            f.ell("palm_leaf", "leaf", x, y, top + 30.0, 120.0, 26.0, 8.0, yaw=a, pitch=tilt)
    f.ell("palm_nuts", "sun_fab", x, y, top, 22.0, 22.0, 22.0)
    f.cyl("palm_uplight", "glow_warm", lx, ly, z0 + 2.0, z0 + 7.0, 18.0)
    if light:
        f.light("palm_light", lx, ly, z0 + 120.0, 200.0, 700.0)
    bump("palms")


def planter_bed(f, rng, lx, ly, length, width):
    """A long low stone planter with soil and clipped shrubs (walls round an open bed)."""
    h, t = 40.0, 16.0
    x0, x1, y0, y1 = lx - length / 2.0, lx + length / 2.0, ly - width / 2.0, ly + width / 2.0
    for i, (a0, a1, b0, b1) in enumerate(((x0, x1, y0, y0 + t), (x0, x1, y1 - t, y1),
                                         (x0, x0 + t, y0 + t, y1 - t), (x1 - t, x1, y0 + t, y1 - t))):
        f.box("bed_wall", "stone", (a0 + a1) / 2.0, (b0 + b1) / 2.0, -2.0, h, a1 - a0, b1 - b0)
        if i < 2:
            f.box("bed_cap", "white", (a0 + a1) / 2.0, (b0 + b1) / 2.0, h, h + 4.0, a1 - a0 + 4.0, b1 - b0)
        else:
            f.box("bed_cap", "white", (a0 + a1) / 2.0, (b0 + b1) / 2.0, h, h + 4.0, a1 - a0, b1 - b0 - 4.0)
    f.box("bed_soil", "soil", lx, ly, h - 6.0, h, length - 2 * t, width - 2 * t)
    n = max(2, int(length / 90.0))
    for i in range(n):
        x = lx - length / 2.0 + 60.0 + (length - 120.0) * i / max(1, n - 1)
        if "shrub" in REAL:
            f.mesh("bed_shrub", MESH_PATHS["shrub"], None, x, ly, h,
                   yaw=float((int(x * 3) + int(ly * 7)) % 360), sx=0.55)
        else:
            f.ell("bed_shrub", "box_leaf", x, ly, h + 28.0, 28.0, width * 0.22, 28.0)
        if i % 2 == 0:
            f.ell("bed_flower", "rose_fab", x + 16.0, ly - width * 0.18, h + 22.0, 11.0, 10.0, 8.0)
    bump("planter beds")


def lamp_post(f, lx, ly, h=420.0, light=False):
    """A slim path light: a dark pole on a base plate, a brass head with a glowing underside."""
    f.cyl("lamp_base", "dark_metal", lx, ly, -2.0, 12.0, 16.0)
    f.cyl("lamp_pole", "dark_metal", lx, ly, 10.0, h - 40.0, 5.0)
    f.box("lamp_head", "brass", lx, ly, h - 44.0, h - 30.0, 26.0, 26.0)
    f.box("lamp_glow", "glow_warm", lx, ly, h - 46.0, h - 44.0, 22.0, 22.0)
    if light:
        f.light("path_light", lx, ly, h - 60.0, 260.0, 650.0, (255, 210, 160))
    bump("path lamps")


def tiki_torch(f, lx, ly, light=False):
    """A tiki torch: dark base, pale shaft with brass bands, brass cup, flame and glow."""
    f.cyl("torch_base", "dark_metal", lx, ly, -2.0, 5.0, 12.0)
    f.cyl("torch_shaft", "cream", lx, ly, 5.0, 155.0, 2.6)
    f.cyl("torch_band", "brass", lx, ly, 150.0, 157.0, 3.2)
    f.cyl("torch_cup", "brass", lx, ly, 155.0, 167.0, 5.0)
    f.ell("torch_flame", "flame", lx, ly, 185.0, 4.0, 4.0, 18.0)
    f.ell("torch_glow", "glow_warm", lx, ly, 178.0, 9.0, 9.0, 12.0)
    if light:
        f.light("torch_light", lx, ly, 190.0, 170.0, 520.0, (255, 172, 96))
    bump("tiki torches")


def festoon(f, p0, p1, sag=55.0):
    """One sagging festoon wire between two frame points (lx, ly, z): wire segments and bulbs."""
    w0 = f.world(p0[0], p0[1])
    w1 = f.world(p1[0], p1[1])
    z0, z1 = f.oz + p0[2], f.oz + p1[2]
    span = math.hypot(w1[0] - w0[0], w1[1] - w0[1])
    sag = min(sag, span * 0.08)
    n = max(4, int(math.ceil(span / 260.0)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((w0[0] + (w1[0] - w0[0]) * t, w0[1] + (w1[1] - w0[1]) * t,
                    z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        hl = math.hypot(dx, dy)
        if hl < 0.5:
            continue
        # positive pitch raises local +x (the wire's own direction)
        f.b.box("festoon_wire", "dark_metal", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
                math.hypot(hl, dz), 1.2, 1.2, math.degrees(math.atan2(dy, dx)),
                math.degrees(math.atan2(dz, hl)))
        bump("festoon spans")
    for i, p in enumerate(pts[1:-1]):
        f.b.cyl("festoon_holder", "black", p[0], p[1], p[2] - 2.75, 4.5, 1.5)
        f.b.ell("festoon_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 9.0,
                4.0, 4.0, 5.5)
        bump("festoon bulbs")


def bistro_set(f, rng, lx, ly):
    """A round cafe table with two chairs facing it."""
    f.cyl("bistro_base", "black", lx, ly, 0.0, 3.0, 24.0)
    f.cyl("bistro_post", "black", lx, ly, 3.0, 72.0, 3.0)
    f.cyl("bistro_top", "white", lx, ly, 72.0, 76.0, 38.0)
    f.cyl("bistro_drink", "sun_fab", lx + 10.0, ly - 8.0, 76.0, 88.0, 4.0)
    for sgn, dyaw in ((1.0, 180.0), (-1.0, 0.0)):
        cf = f.sub(lx + sgn * 62.0, ly, dyaw)
        cf.box("bistro_seat", "dark_metal", 0.0, 0.0, 44.0, 48.0, 42.0, 42.0)
        cf.box("bistro_back", "dark_metal", -20.0, 0.0, 48.0, 86.0, 4.0, 40.0)
        for u in (-18.0, 18.0):
            for v in (-18.0, 18.0):
                cf.box("bistro_leg", "dark_metal", u, v, 0.0, 44.0, 4.0, 4.0)
    bump("bistro sets")


def lounger(f, lx, ly, yaw):
    """A poolside lounger: a dark frame, a cushion pad, a stepped reclined back, a towel.
    Faces yaw (feet toward yaw, backrest at the far end)."""
    lf = f.sub(lx, ly, yaw)
    for u in (-68.0, 68.0):
        for v in (-24.0, 24.0):
            lf.box("lounger_leg", "black", u, v, 0.0, 30.0, 6.0, 6.0)
    lf.box("lounger_frame", "dark_metal", 0.0, 0.0, 30.0, 38.0, 176.0, 64.0)
    lf.box("lounger_pad", "cream", 0.0, 0.0, 38.0, 48.0, 168.0, 58.0)
    lf.box("lounger_back0", "cream", -82.0, 0.0, 38.0, 52.0, 14.0, 58.0)
    lf.box("lounger_back1", "cream", -90.0, 0.0, 52.0, 86.0, 14.0, 58.0)
    lf.box("lounger_towel", "teal_fab", 30.0, 0.0, 48.0, 51.0, 100.0, 40.0)
    bump("loungers")


def umbrella(f, lx, ly, mk):
    """A parasol: a weighted base, a pole, a fabric cone canopy and a finial ball."""
    f.cyl("umb_base", "dark_metal", lx, ly, 0.0, 9.0, 26.0)
    f.cyl("umb_pole", "steel", lx, ly, 9.0, 245.0, 2.5)
    f.cone("umb_canopy", mk, lx, ly, 275.0, 60.0, 145.0)
    f.ell("umb_finial", "brass", lx, ly, 309.0, 5.0, 5.0, 5.0)
    bump("umbrellas")


def lifeguard_chair(f, lx, ly, yaw):
    """A lifeguard chair facing yaw: splayed white legs, a navy seat, back rest, canopy."""
    gf = f.sub(lx, ly, yaw)
    for sx, sy in ((-1.0, -1.0), (1.0, -1.0), (-1.0, 1.0), (1.0, 1.0)):
        gf.bar("guard_leg", "white", sx * 92.0, sy * 62.0, 0.0, sx * 62.0, sy * 48.0, 258.0, 11.0)
    gf.box("guard_floor", "white", 0.0, 0.0, 258.0, 270.0, 210.0, 160.0)
    gf.box("guard_back", "white", -100.0, 0.0, 270.0, 392.0, 11.0, 160.0)
    gf.box("guard_seat", "navy_fab", -56.0, 0.0, 284.0, 300.0, 58.0, 118.0)
    gf.box("guard_footrest", "white", 95.0, 0.0, 200.0, 210.0, 24.0, 140.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            gf.cyl("guard_roof_post", "white", sx * 95.0, sy * 68.0, 270.0, 400.0, 4.0)
    gf.box("guard_roof", "cream", 0.0, 0.0, 400.0, 412.0, 250.0, 200.0)
    gf.box("guard_sign", "rose_fab", 108.0, 0.0, 300.0, 356.0, 5.0, 150.0)
    bump("lifeguard chairs")


def cabana(f, lx, ly, yaw):
    """A curtained cabana facing yaw: deck slab, four posts, flat roof, teal curtains
    on the sides and back, a daybed with cushions inside."""
    cf = f.sub(lx, ly, yaw)
    cf.box("cabana_slab", "stone_light", 0.0, 0.0, -2.0, 8.0, 760.0, 560.0)
    cf.box("cabana_daybed", "dark_metal", -40.0, 0.0, 8.0, 44.0, 240.0, 200.0)
    cf.box("cabana_pad", "teal_fab", -40.0, 0.0, 44.0, 60.0, 220.0, 180.0)
    cf.box("cabana_bolster", "teal_fab", -140.0, 0.0, 60.0, 82.0, 26.0, 150.0)
    for sy in (-55.0, 55.0):
        cf.box("cabana_pillow", "cream", -110.0, sy, 60.0, 74.0, 32.0, 44.0)
    for sx in (-190.0, 190.0):
        for sy in (-170.0, 170.0):
            cf.cyl("cabana_post", "dark_metal", sx, sy, 8.0, 270.0, 6.0)
    cf.box("cabana_roof", "cream", 0.0, 0.0, 270.0, 284.0, 500.0, 460.0)
    cf.box("cabana_trim", "teal_fab", 0.0, 0.0, 284.0, 292.0, 520.0, 480.0)
    cf.box("cabana_curtain_back", "teal_fab", -196.0, 0.0, 40.0, 268.0, 5.0, 330.0)
    for sy in (-172.0, 172.0):
        cf.box("cabana_curtain_side", "teal_fab", 0.0, sy, 60.0, 268.0, 380.0, 5.0)
    bump("cabanas")


def entry_sign(f, name, sub):
    """The lagoon entrance sign by the south steps: stone pillars, a panel and lit
    invented-name text on both faces. Faces south (-y) toward the approach."""
    for sx in (-360.0, 360.0):
        f.box("sign_pillar", "stone", sx, -1740.0, -2.0, 300.0, 60.0, 60.0)
        f.box("sign_pillar_cap", "white", sx, -1740.0, 300.0, 312.0, 76.0, 76.0)
    f.box("sign_panel", "dark_metal", 0.0, -1740.0, 200.0, 310.0, 780.0, 14.0)
    f.box("sign_panel_face", "render", 0.0, -1748.0, 206.0, 304.0, 752.0, 2.0)
    tag = "entry_" + name[:10].replace(" ", "_").replace("'", "").lower()
    f.text(tag, name, 0.0, -1756.0, 268.0, 46.0, (255, 236, 200), yaw=-90.0)
    f.text(tag + "_sub", sub, 0.0, -1756.0, 224.0, 24.0, (255, 226, 180), yaw=-90.0)
    f.text(tag + "_b", name, 0.0, -1724.0, 268.0, 46.0, (255, 236, 200), yaw=90.0)
    f.light("sign_light", 0.0, -1800.0, 250.0, 300.0, 800.0)
    bump("entry signs")


def build_fire_lounge(f, rng, lx, ly):
    """A fire-pit lounge: stone ring, bowl and flames, three sofas facing the fire."""
    lf = f.sub(lx, ly, 0.0)
    for k in range(10):
        a = math.radians(k * 36.0)
        lf.box("fire_stone", "stone", 88.0 * math.cos(a), 88.0 * math.sin(a), 0.0, 30.0,
               26.0, 44.0, yaw=math.degrees(a) + 90.0)
    lf.cyl("fire_bowl", "black", 0.0, 0.0, 0.0, 36.0, 52.0)
    lf.cyl("fire_coal", "black", 0.0, 0.0, 36.0, 42.0, 44.0)
    lf.cone("fire_flame", "flame", 0.0, 0.0, 60.0, 118.0, 17.0)
    lf.cone("fire_flame", "bulb_amber", 6.0, -4.0, 59.0, 99.0, 10.0)
    lf.light("fire_light", 0.0, 0.0, 150.0, 500.0, 850.0, (255, 170, 90))
    # sofas face the fire: west sofa faces east, east sofa west, south sofa north
    for (sx, sy, syaw) in ((-200.0, 0.0, 0.0), (200.0, 0.0, 180.0), (0.0, -200.0, 90.0)):
        sf = lf.sub(sx, sy, syaw)
        sf.box("sofa_base", "dark_metal", 0.0, 0.0, 18.0, 40.0, 90.0, 200.0)
        sf.box("sofa_seat", "cream", 0.0, 0.0, 40.0, 56.0, 84.0, 190.0)
        sf.box("sofa_back", "cream", -48.0, 0.0, 40.0, 100.0, 20.0, 200.0)
    bump("fire-pit lounges")


def build_dressing(f, rng, name, sub):
    """Palms, beds, cabana, loungers, torches, lamps, festoon court, fire lounge, sign."""
    for (lx, ly) in ((-2550.0, 1450.0), (2450.0, 1550.0), (-2600.0, -1780.0), (2450.0, -1500.0),
                     (1850.0, 1550.0), (-1500.0, 1650.0)):
        palm(f, rng, lx + rng.uniform(-40.0, 40.0), ly + rng.uniform(-40.0, 40.0), 0.0,
             rng.uniform(580.0, 700.0), light=(lx > 0 and ly > 0))
    planter_bed(f, rng, 1100.0, 1650.0, 1200.0, 180.0)
    planter_bed(f, rng, -2200.0, 1650.0, 800.0, 170.0)
    cabana(f, -2400.0, -1420.0, 0.0)
    # loungers and umbrellas facing the lagoon from the south deck, lifeguard by the beach
    lounger(f, 1150.0, -1420.0, 90.0)
    lounger(f, 1650.0, -1420.0, 90.0)
    lounger(f, 2150.0, -1420.0, 90.0)
    umbrella(f, 1400.0, -1420.0, "cream")
    umbrella(f, 1900.0, -1420.0, "teal_fab")
    lifeguard_chair(f, -1600.0, -1620.0, 90.0)
    for (lx, ly) in ((-900.0, -1280.0), (200.0, -1280.0), (1300.0, -1280.0), (2400.0, -1280.0),
                     (-900.0, 1560.0), (2400.0, 1200.0)):
        tiki_torch(f, lx, ly, light=(lx == 1300.0))
    lamp_post(f, -2620.0, 0.0, light=True)
    lamp_post(f, 2620.0, 1200.0, light=False)
    lamp_post(f, 2620.0, -1200.0, light=False)
    build_fire_lounge(f, rng, 2050.0, 850.0)
    bistro_set(f, rng, 2250.0, 350.0)
    bistro_set(f, rng, 1650.0, 250.0)
    # festoon court over the south loungers: four poles, wires with bulbs between the tops
    tops = []
    for lx, ly in ((950.0, -1780.0), (2350.0, -1780.0), (2350.0, -1080.0), (950.0, -1080.0)):
        f.cyl("festoon_pole", "dark_metal", lx, ly, 0.0, 330.0, 5.0)
        f.boxc("festoon_cap", "bulb_warm", lx, ly, 334.0, 10.0, 10.0, 8.0)
        tops.append((lx, ly, 330.0))
    for a, c in zip(tops, tops[1:] + tops[:1]):
        festoon(f, a, c)
    entry_sign(f, name, sub)
    bump("dressing")


def build_site(master, clear, cx, cy, name, bar_name, seed):
    """Queue one mermaid lagoon site centred at (cx, cy) into master. Returns (True, deckz) or (False, reason)."""
    tmp = Batch()
    rng = random.Random(seed)
    f = Frame(tmp, cx, cy, 0.0, 0.0)
    glo, ghi = None, None
    x = cx - SITE_W / 2.0
    while x <= cx + SITE_W / 2.0 + 1.0:
        y = cy - SITE_D / 2.0
        while y <= cy + SITE_D / 2.0 + 1.0:
            z = clear.ground(x, y)
            if z is None:
                return False, "ground vanished at (%.0f, %.0f)" % (x, y)
            glo = z if glo is None else min(glo, z)
            ghi = z if ghi is None else max(ghi, z)
            y += GRID
        x += GRID
    deckz = build_plinth(f, SITE_W, SITE_D, glo, ghi)
    f.oz = deckz
    build_lagoon(f, rng)
    build_corals(f, rng)
    build_fish(f, rng)
    build_sunken_bar(f, rng, bar_name)
    build_viewing_deck(f, rng)
    build_dressing(f, rng, name, "SUNKEN BAR - GLASS DECK")
    master.merge(tmp)
    return True, deckz


def run():
    load_materials()
    load_real_meshes()
    if unreal.load_asset(CUBE) is None or unreal.load_asset(CYL) is None \
            or unreal.load_asset(SPHERE) is None or unreal.load_asset(CONE) is None:
        raise RuntimeError("engine basic shapes did not load")
    # destroy only this job's own actors, after every asset has loaded
    doomed = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in doomed:
        ea.destroy_actor(a)
    log("removed %d old %s actors" % (len(doomed), P))
    clear = CC.Clearance(own_prefix=P, log=log)
    try:
        blocks = DP.theme_blocks("resort")
    except Exception as e:  # noqa: BLE001
        log("theme_blocks(resort) failed: %s" % e)
        return
    log("resort blocks: %d (%s)" % (len(blocks), ", ".join(blocks)))
    master = Batch()
    made = 0
    for bi, name in enumerate(blocks):
        if made >= MAX_SITES:
            break
        try:
            x0, x1, y0, y1 = OP.block(name)
        except Exception as e:  # noqa: BLE001
            log("block %s: no rect (%s), skipped" % (name, e))
            continue
        cx0, cy0 = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        hx = (x1 - x0) / 2.0 - EDGE_KEEP - SITE_W / 2.0
        hy = (y1 - y0) / 2.0 - EDGE_KEEP - SITE_D / 2.0
        if hx < 0 or hy < 0:
            log("block %s: buildable square too small, skipped" % name)
            continue
        placed = False
        for (cx, cy) in ((cx0, cy0), (cx0 - min(hx, 1000.0), cy0), (cx0 + min(hx, 1000.0), cy0),
                         (cx0, cy0 - min(hy, 1000.0)), (cx0, cy0 + min(hy, 1000.0))):
            ok = check_candidate(clear, cx, cy)
            if ok[0] is True:
                _, glo, ghi, _ = ok
                deckz = ghi + 31.0
                if not clear.is_clear(cx - SITE_W / 2.0 - 150.0, cx + SITE_W / 2.0 + 150.0,
                                      cy - SITE_D / 2.0 - 150.0, cy + SITE_D / 2.0 + 150.0,
                                      glo - 150.0, deckz + 900.0, margin=50.0,
                                      what="mermaid lagoon site on %s" % name):
                    continue
                snap = master.snapshot()
                done, info = build_site(master, clear, cx, cy, NAMES[made % len(NAMES)],
                                        BAR_NAMES[made % len(BAR_NAMES)], 742000 + bi * 977 + made * 131)
                if done is True:
                    if not clear.claim(cx - SITE_W / 2.0 - 150.0, cx + SITE_W / 2.0 + 150.0,
                                       cy - SITE_D / 2.0 - 150.0, cy + SITE_D / 2.0 + 150.0,
                                       glo - 150.0, info + 900.0):
                        master.rollback(snap)
                        log("block %s: claim failed after build, rolled back" % name)
                        continue
                    made += 1
                    placed = True
                    log("mermaid lagoon %d on block %s at (%.0f, %.0f), deck %.0f"
                        % (made, name, cx, cy, info))
                    break
                log("block %s at (%.0f, %.0f): %s" % (name, cx, cy, info))
            else:
                log("block %s at (%.0f, %.0f): %s" % (name, cx, cy, ok[1]))
        if not placed:
            log("block %s: no candidate fit, skipped" % name)
    master.flush()
    log("lagoons built: %d; instances: %s" % (made, COUNT))
    for k in sorted(COUNT):
        log("  %s: %s" % (k, COUNT[k]))


LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

try:
    run()
except Exception:
    LOG.append(traceback.format_exc())
    print(traceback.format_exc())

try:
    with open(LOG_PATH, "w") as fh:
        fh.write("\n".join(LOG) + "\n")
except Exception as e:  # noqa: BLE001
    print("could not write log: %s" % e)
