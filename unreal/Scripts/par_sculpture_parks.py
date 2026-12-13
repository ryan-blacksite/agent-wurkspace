"""par_sculpture_parks: sculpture parks in the big parks (SWARM.md job 564 of the office swarm).

SWARM.md job table, row 564, word for word:
"| 564 | `par_sculpture_parks` | Sculpture parks in the big parks: abstract steel and stone pieces on plinths,
gravel paths, benches, uplights, a small cafe kiosk | `pspx_` | `City/Paradise/SculptureParks` |  | open |"

Governing text (SWARM.md intro and RULES.md city build-out rules, which bind this job):
- Additions only, never replace, move, hide or delete anything already built. The only actors destroyed
  are this script's own `pspx_` prefix, at the start of the run. Removes: nothing.
- Every spot checked first with `city_clear.Clearance(own_prefix="pspx_")`; skip and log anything not
  clear. Stand everything on `clear.ground(x, y)`, never on a guessed height.
- Stay in the job's places ("in the big parks"), off asphalt, clear of the River Walk keep-out and of
  Ryan's tower. The look: whites, light and mid greys, glass, brushed and dark metal, blacks; no browns,
  no wood, real proportions, invented names only, no people, no real brands.
- Pitch convention where a piece is pitched (the merged-script convention): positive pitch raises
  local +x and tips local +z toward -x; negative pitch leans local +z toward the yaw direction.

What it builds (label prefix pspx_, folder City/Paradise/SculptureParks; existing materials and meshes
and engine shapes only, no new assets, nothing hidden, nothing removed except its own prefix):
- Up to three sculpture parks, one per park district at most, on the first empty block centre found at
  run time in the park-friendly districts tried in this order: gardens, campus, lakeside, wellness,
  estates, oldtown, southwest, north, west, sports, resort, hillside, techpark, northwest (read from
  `outskirts_plan.py`, so nothing ever lands on asphalt). A site is a level stone terrace 70 x 50 m
  centred in its 90 m block, at least 5 m inside the block line at its checked apron, on dry traced
  land varying at most 100 cm, fully clear of every existing actor (so the bayfront park, the landmark
  parks of job 92 and every other paradise job's pieces block a site wherever they stand), and clear
  of the River Walk keep-out. A district with no fitting block is logged and the next is tried; a park
  that cannot be built is skipped whole, never half-built.
- Each park: a stone terrace with a kerb ring and a gated south entrance (steps down to the ground
  outside the gate, a lit entrance sign with the park's invented name, stone planters with shrubs);
  gravel paths (a north-south spine, an east-west cross and a perimeter loop, all butted edge to edge
  so no two tops share a height over the same ground) between four lawn panels with stone edging;
  seven abstract sculptures on stone pads and plinths with dark cap slabs, uplight lenses and a title
  plaque each - twisting stone slabs, a standing steel ring round a stem, a stone arch, a black orb
  with a steel equator on a drum, three fanned glass sails in a steel rail, offset alternating
  stone/black cubes split by dark slabs, a wave of white stone fins, and three tall discs on steel
  rods; a centre medallion with a wayfinding totem; stone-and-steel benches facing the sculptures,
  the paths and the gate; slim bollard path lights and sculpture uplights (emissive lenses, with a
  capped few real shadowless point lights); two leafy trees built from layered leaf-cluster meshes,
  two palms in stone planters, shrub planters and litter bins; and a small cafe kiosk at the
  north-east lawn facing the paths (stone pad, black posts, glass sides, back bar with lit bottle
  shelves, counter with stools and cups, a lit invented-name fascia, two pavement tables with chairs
  and an umbrella, a festoon span). Repeated parts are instanced (one ISM actor per part). No people,
  no real brands, no browns.

Run in the live editor (PC session only, after the ring 1-3 districts it sits between):
    py "Scripts/par_sculpture_parks.py"
Log: par_sculpture_parks.txt next to this script. Safe to re-run: it destroys every pspx_ actor first
(after every reused asset path has been loaded, so a missing asset stops the run before anything is
destroyed) and then rebuilds the same parks on the same blocks.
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
import outskirts_plan as OP  # noqa: E402

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "pspx_"
FOLDER = "City/Paradise/SculptureParks"

PD = "/Game/Bay/ParkDetail/"
BAY = "/Game/Bay/"
PLZ = "/Game/City/Plazas/"
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
EXT = "/Game/Materials/Exterior/"
# Existing materials only, first choice first. All paths verified under unreal/Content/.
MATS = {
    "grass": [PD + "MI_ParkX_Grass"],
    "lawn": [RB + "M_RBT_Lawn", PD + "MI_ParkX_Grass"],
    "gravel": [BAY + "M_Bay_Sand", LX + "M_Lifex_PaverField"],
    "pave": [PD + "MI_ParkX_Pave"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "stone": [PLZ + "M_PLZ_Stone", RB + "M_RB_PathGranite"],
    "stonedark": [PLZ + "M_PLZ_StoneDark"],
    "white": [PLZ + "M_PLZ_White", SF + "M_SF_PaleStone"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "darkmetal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "glass": [SF + "M_SF_Glass"],
    "soil": [PLZ + "M_PLZ_Soil", LX + "M_Lifex_Soil"],
    "bark": [PD + "M_ParkX_Bark", PLZ + "M_PLZ_Trunk"],
    "leaf": [PD + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": [PD + "MI_ParkX_Leaf_lime"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_a", PLZ + "M_PLZ_Shrub"],
    "glow_warm": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "glow_white": [SG + "M_SGN_GlowWhite"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm", SG + "M_SGN_GlowWarm"],
    "lens": [LX + "M_Lifex_UplightLens", SG + "M_SGN_GlowWarm"],
    "shelfglow": [LX + "M_Lifex_ShelfGlow", SG + "M_SGN_GlowWarm"],
    "warmstrip": [EXT + "M_Ext_WarmStrip", SG + "M_SGN_GlowWarm"],
    "bottle": [SF + "M_SF_Bottle", SF + "M_SF_Glass"],
    "fabric_cream": [LX + "M_Lifex_UmbCream"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
    "panel": [SG + "M_SGN_Panel", LX + "M_Lifex_Black"],
}
MESHES = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",        # ~9.5 m at scale 1, pivot at the base
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",      # ~1 m at scale 1, pivot at the soil
    "leafA": "/Game/Bay/ParkDetail/SM_ParkX_LeafA",    # ~100 cm leaf-card ball, pivot at its centre
    "leafB": "/Game/Bay/ParkDetail/SM_ParkX_LeafB",
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

PARK_NAMES = ["HALCYON SCULPTURE PARK", "MERIDIAN SCULPTURE GARDEN", "THE QUIET FIELD"]
CAFE_NAMES = ["PLINTH CAFE", "GRAVEL & STEEL CAFE", "THE UPLIGHT CAFE"]
SCULPT_TITLES = [
    ("Salt Column", "A. Hobryn"), ("Hollow Choir", "S. Prill"), ("Iron Bloom", "E. Undrell"),
    ("Glass Tide", "T. Callish"), ("Nine Turns", "R. Vexley"), ("Quiet Engine", "J. Fennick"),
    ("Paper Sea", "C. Brax"), ("Tide Bell", "M. Sollow"), ("Stone Accord", "L. Marren"),
    ("Counterweight", "D. Ilves"), ("North Figure", "P. Amara"), ("Field Harmonic", "N. Quill"),
    ("Low Veil", "H. Sorren"), ("Third Shore", "I. Vane"),
]
DISTRICT_ORDER = ["gardens", "campus", "lakeside", "wellness", "estates", "oldtown", "southwest",
                  "north", "west", "sports", "resort", "hillside", "techpark", "northwest"]
SITE_W, SITE_D = 7000.0, 5000.0     # one park's terrace, 70 x 50 m
FLAT_TOL = 100.0                    # max traced ground spread under a site (cm)
WATER_TOL = 5.0
MAX_PARKS = 3
MAX_LIGHTS = 12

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
    """Existing materials and meshes only. A key with nothing loadable stops the run before anything
    is destroyed (RULES.md checklist item 8)."""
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
        if not eal.does_asset_exist(path) or unreal.load_asset(path) is None:
            raise RuntimeError(f"required mesh missing: {key} {path}")
    if not eal.does_asset_exist(TEXT_MAT):
        raise RuntimeError(f"required text material missing: {TEXT_MAT}")
    log(f"materials: {len(M)} existing materials and {len(MESHES)} existing meshes loaded, none created")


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


NO_SHADOW = ("glow", "lens", "glass", "bulb", "wire")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A park builds into its own Batch, merged only
    when the whole park succeeds.

    NOTE: box/cyl/ell/cone take centre positions and full sizes (engine-centred 100 cm shapes),
    while Frame.box takes bottom/top heights above the frame. They must not be mixed up.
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

    def cone(self, label, mk, x, y, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, zc, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def mesh(self, label, key, mk, x, y, z, yaw, scale):
        self._put(label, MESHES[key], mk, xform(x, y, z, yaw, 0.0, 0.0, scale, scale, scale))

    def bar(self, label, mk, p0, p1, w, h=None):
        """A straight square-section bar from world point p0 to p1 (positive pitch raises local +x)."""
        h = w if h is None else h
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 0.5 or min(w, h) < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
        self._put(label, CUBE, mk, xform((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2,
                                         yaw, pitch, 0.0, ln / 100.0, w / 100.0, h / 100.0))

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


_text_mat = [None, False]   # (asset, tried): loaded once, then reused for every sign


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (0 faces +x, -90 faces -y)."""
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
    box()/cyl()/cone() take bottom/top heights above the frame; boxc()/ell()/rod() take a centre height."""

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

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A cylinder centred at (lx, ly, zc); pitch 90 lays its axis along local x, roll 90 along local y.
        Negative pitch leans its +z axis toward its yaw direction."""
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def cone(self, label, mk, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def mesh(self, label, key, mk, lx, ly, z, yaw, scale):
        x, y = self.world(lx, ly)
        self.b.mesh(label, key, mk, x, y, self.oz + z, self.yaw + yaw, scale)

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
def bollard(f, lx, ly, z0):
    """A slim black path bollard: foot plate, pole, steel band, warm glowing head and cap."""
    f.box("boll_base", "black", lx, ly, z0, z0 + 3.0, 18.0, 18.0)
    f.cyl("boll_pole", "black", lx, ly, z0, z0 + 66.0, 5.5)
    f.cyl("boll_band", "steel", lx, ly, z0 + 58.0, z0 + 64.0, 6.5)
    f.cyl("boll_glass", "bulb_warm", lx, ly, z0 + 64.0, z0 + 82.0, 5.0)
    f.cyl("boll_cap", "black", lx, ly, z0 + 82.0, z0 + 88.0, 7.0)
    bump("bollard lights")


def bench(f, lx, ly, z0, face_yaw):
    """A park bench facing `face_yaw` (the sitter looks that way): three pale seat slats with gaps,
    two back slats on steel posts, panel end frames, and a warm strip recessed under the seat front.
    Legs bury 2 cm into the surface they stand on."""
    bf = f.sub(lx, ly, face_yaw, z0)
    for sy in (-80.0, 80.0):                      # panel end frames (foot, front leg, seat bearer)
        bf.box("bench_frame", "darkmetal", 0.0, sy, -2.0, 42.0, 48.0, 6.0)
        bf.box("bench_frame", "darkmetal", 0.0, sy, 42.0, 46.0, 52.0, 6.0)
        bf.box("bench_post", "darkmetal", -24.0, sy, 42.0, 86.0, 6.0, 6.0)
    for lx_ in (-18.0, 0.0, 18.0):
        bf.box("bench_seat", "white", lx_, 0.0, 42.0, 46.0, 14.0, 180.0)
    bf.box("bench_strip", "warmstrip", 26.0, 0.0, 30.0, 36.0, 4.0, 160.0)
    for z0b, z1b in ((58.0, 68.0), (74.0, 84.0)):
        bf.box("bench_back", "white", -27.0, 0.0, z0b, z1b, 5.0, 180.0)
    bump("benches")


def litter_bin(f, lx, ly, z0):
    """A round black litter bin with a steel rim and a dome lid."""
    f.cyl("bin_body", "black", lx, ly, z0 - 2.0, z0 + 68.0, 28.0)
    f.cyl("bin_rim", "darkmetal", lx, ly, z0 + 64.0, z0 + 72.0, 30.0)
    f.ell("bin_lid", "darkmetal", lx, ly, z0 + 78.0, 30.0, 30.0, 12.0)
    bump("litter bins")


def shrub_planter(f, rng, lx, ly, z0, yaw=0.0):
    """A low stone planter (four walls round visible soil, no solid block) with a real shrub mesh
    and a few flower dots at its foot."""
    pf = f.sub(lx, ly, yaw, z0)
    for s in (-1.0, 1.0):
        pf.box("planter_wall", "stone", 0.0, s * 49.0, 0.0, 42.0, 220.0, 12.0)
        pf.box("planter_wall", "stone", s * 104.0, 0.0, 0.0, 42.0, 12.0, 86.0)
    pf.box("planter_soil", "soil", 0.0, 0.0, 36.0, 42.0, 196.0, 86.0)
    pf.mesh("planter_shrub", "shrub", None, 0.0, 0.0, 40.0, rng.uniform(0.0, 360.0), rng.uniform(0.8, 1.0))
    for i in range(4):
        mk = "flower_white" if i % 2 else "flower_gold"
        pf.ell("planter_bloom", mk, -80.0 + i * 52.0, rng.choice((-28.0, 28.0)), 50.0, 9.0, 9.0, 7.0)
    bump("shrub planters")


def leafy_tree(f, rng, lx, ly, z0, s=1.0):
    """A leafy park tree: a two-course tapering trunk, four limbs leaning out and up (negative pitch
    leans the limb's +z axis toward its yaw), and a crown of overlapping leaf-card cluster meshes
    with gaps between them."""
    f.cyl("tree_trunk", "bark", lx, ly, z0 - 4.0, z0 + 150.0 * s, 13.0 * s)
    f.cyl("tree_trunk", "bark", lx, ly, z0 + 148.0 * s, z0 + 232.0 * s, 10.0 * s)
    for k in range(4):
        a = k * 90.0 + rng.uniform(-25.0, 25.0) + 20.0
        lh, lv = 115.0 * s, 125.0 * s
        ex, ey = rel(lx, ly, a, lh, 0.0)
        ln = math.hypot(lh, lv)
        f.rod("tree_limb", "bark", (lx + ex) / 2.0, (ly + ey) / 2.0, z0 + 205.0 * s + lv / 2.0,
              ln, 6.0 * s, yaw=a, pitch=-math.degrees(math.atan2(lh, lv)))
    for k in range(6):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(20.0, 125.0) * s
        dx, dy = rel(0.0, 0.0, a, rr, 0.0)
        f.mesh("tree_crown", rng.choice(("leafA", "leafB")), rng.choice(("leaf", "leaf2")), lx + dx, ly + dy,
               z0 + rng.uniform(285.0, 350.0) * s, rng.uniform(0.0, 360.0),
               rng.uniform(2.0, 2.9) * s)
    f.mesh("tree_crown", "leafA", "leaf", lx, ly, z0 + 385.0 * s, rng.uniform(0.0, 360.0), 2.4 * s)
    bump("leafy trees")


def palm_at(f, rng, lx, ly, z0):
    """A real palm mesh (scaled to about 7 m) in a round stone planter ring with soil at its foot."""
    f.cyl("palm_ring", "stone", lx, ly, z0, z0 + 16.0, 78.0)
    f.cyl("palm_soil", "soil", lx, ly, z0 + 12.0, z0 + 18.0, 66.0)
    f.mesh("palm", "palm", None, lx, ly, z0 + 16.0, rng.uniform(0.0, 360.0), 0.74)
    bump("palms")


# ------------------------------------------------------------------ sculptures
def sculpture(f, lx, ly, facing, kind, title, artist):
    """One abstract sculpture on a stone pad and plinth (f is the park frame, oz at the terrace top;
    the lawn top is 4 cm above it). The plaque faces `facing` degrees, toward the paths; the piece
    itself is turned the way its profile reads best from there."""
    pad_top = 10.0
    f.box("sculp_pad", "stone", lx, ly, -2.0, pad_top, 560.0, 560.0)
    sf0 = f.sub(lx, ly, 0.0, pad_top)
    for s in (-1.0, 1.0):                        # dark pad edge strips, butted at the corners
        sf0.box("sculp_pad_edge", "stonedark", 0.0, s * 268.0, 0.0, 3.5, 560.0, 24.0)
        sf0.box("sculp_pad_edge", "stonedark", s * 268.0, 0.0, 0.0, 3.5, 24.0, 512.0)
    # profile offset: the arch and the fin wave read from the side, so turn them 90 degrees
    # to the plaque face; everything else reads from the front.
    off = 90.0 if kind in (2, 6) else 0.0
    sf = f.sub(lx, ly, facing + off, pad_top)
    sf.box("sculp_plinth", "white", 0.0, 0.0, 0.0, 96.0, 280.0, 280.0)
    sf.box("sculp_cap", "stonedark", 0.0, 0.0, 96.0, 108.0, 300.0, 300.0)
    t = 108.0
    if kind == 0:                                # a twisting stack of shrinking white slabs
        w = 210.0
        for k in range(5):
            sf.boxc("sculp_twist", "white", 0.0, 0.0, t + 45.0, w, w * 0.72, 90.0, yaw=k * 16.0)
            t += 90.0
            w *= 0.82
        sf.ell("sculp_tip", "steel", 0.0, 0.0, t + 14.0, 16.0, 16.0, 16.0)
    elif kind == 1:                              # a standing steel ring in the y-z plane on a stem
        r, n, cz = 170.0, 14, t + 300.0
        sf.cyl("sculp_stem", "steel", 0.0, 0.0, t, t + 132.0, 10.0)
        for k in range(n):
            a0 = math.radians(360.0 * k / n)
            a1 = math.radians(360.0 * (k + 1) / n)
            p0 = (0.0, r * math.cos(a0), cz + r * math.sin(a0))
            p1 = (0.0, r * math.cos(a1), cz + r * math.sin(a1))
            wx0, wy0 = sf.world(p0[0], p0[1])
            wx1, wy1 = sf.world(p1[0], p1[1])
            wz0, wz1 = sf.oz + p0[2], sf.oz + p1[2]
            dx, dy, dz = wx1 - wx0, wy1 - wy0, wz1 - wz0
            ln = math.sqrt(dx * dx + dy * dy + dz * dz)
            if ln < 1e-6:
                continue
            ux, uy, uz = dx / ln, dy / ln, dz / ln
            ext = 13.0                           # stretch each chord past both ends: joints stay closed
            f.b.bar("sculp_ring", "steel", (wx0 - ux * ext, wy0 - uy * ext, wz0 - uz * ext),
                    (wx1 + ux * ext, wy1 + uy * ext, wz1 + uz * ext), 26.0)
    elif kind == 2:                              # a stone arch: two piers, caps and a lintel
        for s in (-1.0, 1.0):
            sf.box("sculp_pier", "stone", s * 105.0, 0.0, t, t + 420.0, 90.0, 90.0)
            sf.box("sculp_piercap", "stone", s * 105.0, 0.0, t + 420.0, t + 436.0, 110.0, 110.0)
        sf.box("sculp_lintel", "stone", 0.0, 0.0, t + 436.0, t + 526.0, 480.0, 96.0)
        sf.ell("sculp_boss", "steel", 0.0, 0.0, t + 544.0, 18.0, 18.0, 18.0)
    elif kind == 3:                              # a black orb on a drum with a steel equator band
        sf.cyl("sculp_drum", "black", 0.0, 0.0, t, t + 120.0, 90.0)
        sf.ell("sculp_orb", "black", 0.0, 0.0, t + 270.0, 150.0, 150.0, 150.0)
        sf.cyl("sculp_band", "steel", 0.0, 0.0, t + 262.0, t + 278.0, 152.0)
    elif kind == 4:                              # three glass sails fanned in a steel base rail
        sf.box("sculp_sailrail", "steel", 0.0, 0.0, t, t + 36.0, 84.0, 340.0)
        for a in (-16.0, 0.0, 16.0):
            vf = sf.sub(0.0, 0.0, a, t)
            vf.box("sculp_sail", "glass", 0.0, 0.0, 8.0, 438.0, 12.0, 280.0, pitch=-8.0)
    elif kind == 5:                              # alternating white and black cubes split by dark slabs
        y = t
        s = 150.0
        offs = ((0.0, 0.0), (22.0, -16.0), (-18.0, 14.0), (14.0, 10.0), (-10.0, -8.0), (6.0, 4.0))
        for k, (ox, oy) in enumerate(offs):
            mk = "white" if k % 2 == 0 else "black"
            sf.boxc("sculp_cube", mk, ox, oy, y + s / 2.0, s, s, s)
            y += s
            sf.box("sculp_slab", "stonedark", ox, oy, y, y + 10.0, s + 16.0, s + 16.0)
            y += 10.0
            s *= 0.88
    elif kind == 6:                              # a wave of white stone fins on a dark base block
        sf.box("sculp_finbase", "stonedark", 0.0, 0.0, 0.0, t + 20.0, 560.0, 110.0)
        for k in range(7):
            h = 200.0 + 220.0 * math.sin(math.pi * k / 6.0)
            sf.box("sculp_fin", "white", -240.0 + k * 80.0, 0.0, t + 20.0, t + 20.0 + h, 40.0, 64.0)
    else:                                        # three steel discs of rising height on rods
        for dy, h, r in ((-125.0, 295.0, 95.0), (0.0, 385.0, 115.0), (125.0, 320.0, 100.0)):
            sf.cyl("sculp_rod", "steel", 0.0, dy, t, t + h - r + 12.0, 7.0)
            sf.rod("sculp_disc", "steel", 0.0, dy, t + h, 18.0, r, pitch=90.0)
    # plaque on the plinth face toward the paths, with its title just in front of the face
    pf = f.sub(lx, ly, facing, pad_top)
    pf.box("sculp_plaque", "darkmetal", 141.5, 0.0, 28.0, 58.0, 3.0, 176.0)
    pf.text("sculp_title", f"{title}  \u00b7  {artist}", 146.0, 0.0, 43.0, 12.0, (238, 238, 240))
    for s in (-1.0, 1.0):                        # ground uplights flanking the plaque face
        pf.cyl("sculp_uplight", "darkmetal", 225.0, s * 95.0, -6.0, 2.0, 14.0)
        pf.cyl("sculp_lens", "lens", 225.0, s * 95.0, 2.0, 4.5, 10.0)
    bump("sculptures")


# ------------------------------------------------------------------ cafe kiosk
def cafe_table(f, lx, ly, z0, yaw, umbrella=False):
    """A round cafe table (stone top on a steel post) with two chairs facing it."""
    f.cyl("ctab_base", "darkmetal", lx, ly, z0, z0 + 6.0, 30.0)
    f.cyl("ctab_post", "steel", lx, ly, z0 + 6.0, z0 + 72.0, 5.0)
    f.cyl("ctab_top", "white", lx, ly, z0 + 72.0, z0 + 78.0, 58.0)
    f.cyl("ctab_cup", "white", lx + 18.0, ly - 12.0, z0 + 78.0, z0 + 86.0, 4.0)
    for a in (yaw, yaw + 180.0):
        cx, cy = rel(lx, ly, a, 105.0, 0.0)
        cf = f.sub(cx, cy, a + 180.0, z0)
        cf.box("chair_seat", "fabric_cream", 0.0, 0.0, 44.0, 50.0, 44.0, 44.0)
        cf.box("chair_back", "fabric_cream", -21.0, 0.0, 52.0, 92.0, 5.0, 44.0)
        for sx in (-17.0, 17.0):
            for sy in (-17.0, 17.0):
                cf.cyl("chair_leg", "darkmetal", sx, sy, -2.0, 44.0, 2.2)
    if umbrella:
        f.cyl("umb_pole", "steel", lx, ly, z0 + 78.0, z0 + 238.0, 3.0)
        f.cone("umb_cloth", "fabric_cream", lx, ly, z0 + 222.0, z0 + 258.0, 125.0)
        f.ell("umb_fin", "darkmetal", lx, ly, z0 + 264.0, 7.0, 7.0, 7.0)
    bump("cafe tables")


def festoon(b, p0, p1, sag=55.0, step=270.0):
    """A sagging festoon wire with warm bulbs between two world points (above head height)."""
    ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t,
                    p0[2] + (p1[2] - p0[2]) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        b.bar("fest_wire", "black", a, c, 2.0)
    for i, p in enumerate(pts[1:-1]):
        b.ell("fest_bulb", "bulb_warm" if i % 3 else "glow_warm", p[0], p[1], p[2] - 9.0, 4.0, 4.0, 5.5)
    bump("festoon spans")


def build_cafe(f, rng, lx, ly, yaw, name):
    """A small cafe kiosk on the north-east lawn, front (+lx local) facing `yaw` toward the paths:
    posts and glass sides, a back bar with lit bottles, a counter with stools, cups and taps, a
    stone roof over a dark fascia with a lit name sign, a paved terrace with two tables, and a
    festoon span between two terrace poles. f is the park frame (oz at the terrace top); the lawn
    top is 4 cm above it and the cafe pad top 10 cm above it."""
    kf = f.sub(lx, ly, yaw, 4.0)
    kf.box("cafe_pad", "pave", 0.0, 0.0, -6.0, 6.0, 980.0, 760.0)
    for lx_ in (190.0, -190.0):
        for ly_ in (150.0, -150.0):
            kf.box("cafe_foot", "stonedark", lx_, ly_, 6.0, 24.0, 36.0, 36.0)
            kf.box("cafe_post", "black", lx_, ly_, 24.0, 314.0, 14.0, 14.0)
    # back wall and back bar: pale panel, dark rail, glass shelves with lit bottles
    kf.box("cafe_back", "white", -183.0, 0.0, 24.0, 314.0, 6.0, 314.0)
    kf.box("cafe_backrail", "black", -172.0, 0.0, 116.0, 126.0, 20.0, 314.0)
    for sz in (156.0, 216.0):
        kf.box("cafe_shelf", "glass", -162.0, 0.0, sz, sz + 4.0, 36.0, 280.0)
        kf.box("cafe_shelfglow", "shelfglow", -162.0, 0.0, sz - 5.0, sz - 0.5, 20.0, 260.0)
        for j in range(7):
            bx = -110.0 + j * 36.0 + rng.uniform(-3.0, 3.0)
            bh = rng.uniform(17.0, 26.0)
            kf.cyl("cafe_bottle", "bottle", -162.0, bx, sz + 4.0, sz + 4.0 + bh,
                   rng.uniform(3.2, 4.2))
    # glass side walls with rails and mullions; the front bays stay open
    for s in (-1.0, 1.0):
        kf.box("cafe_glass", "glass", -55.0, s * 160.0, 66.0, 266.0, 270.0, 3.0)
        kf.box("cafe_glassrail", "black", -55.0, s * 160.0, 50.0, 66.0, 280.0, 10.0)
        kf.box("cafe_glassrail", "black", -55.0, s * 160.0, 266.0, 282.0, 280.0, 10.0)
        for mx in (-140.0, -40.0, 60.0):
            kf.box("cafe_mullion", "black", mx, s * 160.0, 66.0, 266.0, 6.0, 8.0)
    # roof: dark fascia band under a pale stone slab, glow disc and one warm light inside
    kf.box("cafe_fascia", "black", 225.0, 0.0, 292.0, 314.0, 10.0, 400.0)
    kf.box("cafe_fascia", "black", -225.0, 0.0, 292.0, 314.0, 10.0, 400.0)
    for s in (-1.0, 1.0):
        kf.box("cafe_fascia", "black", 0.0, s * 195.0, 292.0, 314.0, 440.0, 10.0)
    kf.box("cafe_roof", "white", 0.0, 0.0, 314.0, 328.0, 480.0, 400.0)
    kf.cyl("cafe_can", "black", 0.0, 0.0, 292.0, 314.0, 18.0)
    kf.cyl("cafe_lens", "lens", 0.0, 0.0, 288.0, 292.0, 14.0)
    kf.light("cafe_light", 0.0, 0.0, 270.0, 200.0, 950.0)
    kf.box("cafe_signface", "glow_white", 231.0, 0.0, 294.0, 312.0, 3.0, 310.0)
    kf.text("cafe_name", name, 235.0, 0.0, 303.0, 15.0, (52, 52, 56))
    # counter with stone top, steel foot rail, taps, cups, a menu panel, and three stools
    kf.box("cafe_counter", "darkmetal", 120.0, 0.0, 6.0, 102.0, 40.0, 220.0)
    kf.box("cafe_countertop", "stone", 120.0, 0.0, 102.0, 110.0, 52.0, 236.0)
    kf.rod("cafe_footrail", "steel", 152.0, 0.0, 36.0, 210.0, 3.0, roll=90.0)
    for dy in (-80.0, 0.0, 80.0):
        kf.box("cafe_footrail_bracket", "darkmetal", 146.0, dy, 32.0, 38.0, 14.0, 6.0)
    for dy in (-45.0, 45.0):
        kf.cyl("cafe_tap", "steel", 118.0, dy, 110.0, 146.0, 2.6)
        kf.rod("cafe_taparm", "steel", 127.0, dy, 144.0, 18.0, 2.2, pitch=90.0)
    for dy in (-70.0, 0.0, 70.0):
        kf.cyl("cafe_cup", "white", 112.0, dy, 110.0, 118.0, 4.5)
    kf.box("cafe_menu", "panel", 96.0, -78.0, 110.0, 166.0, 4.0, 84.0)
    kf.text("cafe_menu_text", "MENU", 100.0, -78.0, 141.0, 13.0, (238, 238, 240))
    for dy in (-70.0, 0.0, 70.0):
        kf.cyl("stool_base", "black", 192.0, dy, 6.0, 12.0, 19.0)
        kf.cyl("stool_pole", "darkmetal", 192.0, dy, 12.0, 58.0, 3.0)
        kf.cyl("stool_seat", "black", 192.0, dy, 58.0, 66.0, 20.0)
        kf.cyl("stool_pad", "fabric_cream", 192.0, dy, 66.0, 72.0, 17.0)
    # terrace tables in front of the counter, one under an umbrella; festoon poles at the pad corners
    cafe_table(kf, 350.0, -150.0, 6.0, 20.0, umbrella=True)
    cafe_table(kf, 350.0, 150.0, 6.0, -20.0)
    tops = []
    for sy in (-330.0, 330.0):
        kf.cyl("fest_pole", "black", 460.0, sy, 6.0, 246.0, 4.0)
        kf.ell("fest_polefin", "bulb_warm", 460.0, sy, 252.0, 6.0, 6.0, 6.0)
        wx, wy = kf.world(460.0, sy)
        tops.append((wx, wy, kf.oz + 246.0))
    festoon(f.b, tops[0], tops[1])
    bump("cafe kiosks")


# ------------------------------------------------------------------ one park
def build_park(local, cx, cy, pz_top, foot, gz_out, park_name, cafe_name, rng, park_idx):
    """Build one whole sculpture park into the sub-batch `local` (the caller claimed the site)."""
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    f = Frame(local, cx, cy, pz_top, 0.0)
    foot_rel = foot - pz_top
    # terrace body and grass skin (skin top is the frame's 0)
    f.box("terrace_body", "stone", 0.0, 0.0, foot_rel, -2.0, 2 * hw, 2 * hd)
    f.box("terrace_grass", "grass", 0.0, 0.0, -2.0, 0.0, 2 * hw, 2 * hd)
    # kerb ring on the edge; the south run leaves the 500 cm gate gap
    f.box("kerb_n", "kerb", 0.0, hd - 15.0, 0.0, 22.0, 2 * hw, 30.0)
    f.box("kerb_s_w", "kerb", (-hw - 250.0) / 2.0, -hd + 15.0, 0.0, 22.0, hw - 250.0, 30.0)
    f.box("kerb_s_e", "kerb", (250.0 + hw) / 2.0, -hd + 15.0, 0.0, 22.0, hw - 250.0, 30.0)
    for s in (-1.0, 1.0):
        f.box("kerb_side", "kerb", s * (hw - 15.0), 0.0, 0.0, 22.0, 30.0, 2 * hd - 60.0)
    # gate steps down to the traced ground outside (treads 36 cm, risers up to 17 cm)
    drop = pz_top - gz_out
    if drop >= 25.0:
        n = int(math.ceil(drop / 17.0))
        rise = drop / n
        for k in range(n):
            f.box("gate_step", "stone", 0.0, -hd - 18.0 - 36.0 * k, foot_rel,
                  -rise * (k + 1), 440.0, 36.0)
        bump("gate step flights")
    f.box("gate_threshold", "pave", 0.0, -hd + 40.0, 0.0, 5.0, 500.0, 80.0)
    # entrance sign just inside the gate, on the west lawn, facing the arriving visitor (south)
    f.box("sign_base", "stone", -750.0, -2080.0, 0.0, 90.0, 700.0, 64.0)
    for sx in (-1030.0, -470.0):
        f.box("sign_post", "black", sx, -2060.0, 90.0, 168.0, 14.0, 14.0)
    f.box("sign_panel", "panel", -750.0, -2060.0, 100.0, 168.0, 620.0, 8.0)
    f.box("sign_glowband", "glow_warm", -750.0, -2058.0, 90.0, 100.0, 628.0, 12.0)
    f.text("sign_name", park_name, -750.0, -2066.0, 134.0, 28.0, (255, 244, 224), yaw=-90.0)
    f.box("sign_cap", "stone", -750.0, -2070.0, 168.0, 180.0, 720.0, 80.0)
    for sx in (-1030.0, -470.0):
        f.cyl("sign_uplight", "darkmetal", sx, -2140.0, 2.0, 7.0, 13.0)
        f.cyl("sign_lens", "lens", sx, -2140.0, 7.0, 9.5, 9.0)
    bump("entrance signs")
    # gravel paths: spine, cross and perimeter loop. Segments butt edge to edge (the cross pieces
    # stop at the spine's edges, the side loop pieces stop at the north/south strips' inner edges),
    # so no two gravel tops overlap. All gravel tops are 8 cm over the terrace grass.
    f.box("path_spine", "gravel", 0.0, 0.0, 0.0, 8.0, 320.0, 4880.0)
    for s in (-1.0, 1.0):
        f.box("path_cross", "gravel", s * 1800.0, 0.0, 0.0, 8.0, 3280.0, 320.0)
        # north/south loop strips stop at the spine's edges (the spine piece covers the crossing);
        # side loop strips stop at the cross path's edges. Every joint butts, nothing overlaps.
        f.box("path_loop_w", "gravel", -1800.0, s * 2300.0, 0.0, 8.0, 3280.0, 280.0)
        f.box("path_loop_e", "gravel", 1800.0, s * 2300.0, 0.0, 8.0, 3280.0, 280.0)
        f.box("path_loop_side", "gravel", s * 3300.0, s * 1160.0, 0.0, 8.0, 280.0, 2000.0)
    # lawn panels in the four quadrants, tops 4 cm over the terrace grass
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box("lawn", "lawn", sx * 1660.0, sy * 1160.0, -6.0, 4.0, 3000.0, 2000.0)
            # stone edging along the two path-facing edges of each lawn (tops 12 cm, over the lawn)
            f.box("lawn_edge", "stonedark", sx * 172.0, sy * 1160.0, 0.0, 12.0, 24.0, 2000.0)
            f.box("lawn_edge", "stonedark", sx * 1666.0, sy * 172.0, 0.0, 12.0, 2964.0, 24.0)
    # centre medallion and wayfinding totem at the crossing's north-east lawn corner
    f.cyl("medallion", "stonedark", 0.0, 0.0, 8.0, 11.0, 300.0)
    f.light("centre_light", 0.0, 0.0, 150.0, 140.0, 800.0)
    f.box("totem_base", "stonedark", 460.0, 460.0, 4.0, 18.0, 260.0, 60.0)
    f.box("totem_body", "black", 460.0, 460.0, 18.0, 176.0, 180.0, 22.0)
    f.box("totem_glow", "glow_white", 460.0, 447.0, 120.0, 168.0, 150.0, 3.0)
    f.text("totem_text", "SCULPTURE PARK", 460.0, 443.0, 144.0, 13.0, (52, 52, 56), yaw=-90.0)
    f.box("totem_cap", "steel", 460.0, 460.0, 176.0, 184.0, 200.0, 36.0)
    bump("wayfinding totems")
    # sculptures: two per quadrant except the north-east outer spot, which is the cafe kiosk
    spots = []
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            spots.append((sx * 900.0, sy * 900.0))                 # inner, facing the crossing
            if not (sx > 0 and sy > 0):
                spots.append((sx * 2100.0, sy * 1500.0))           # outer, facing the crossing
    for i, (lx, ly) in enumerate(spots):
        facing = math.degrees(math.atan2(-ly, -lx))
        kind = (i * 3 + park_idx * 2) % 8
        title, artist = SCULPT_TITLES[(i * 2 + park_idx * 3) % len(SCULPT_TITLES)]
        sculpture(f, lx, ly, facing, kind, title, artist)
    cafe_yaw = math.degrees(math.atan2(-1500.0, -2300.0))
    build_cafe(f, rng, 2300.0, 1500.0, cafe_yaw, cafe_name)
    # benches: four facing the inner sculptures across the cross paths, two facing into the park
    bench(f, -900.0, 265.0, 4.0, 90.0)
    bench(f, 900.0, 265.0, 4.0, 90.0)
    bench(f, -900.0, -265.0, 4.0, -90.0)
    bench(f, 900.0, -265.0, 4.0, -90.0)
    bench(f, -420.0, -1900.0, 4.0, 90.0)
    bench(f, 420.0, -1900.0, 4.0, 90.0)
    # bollard path lights along the spine and cross paths (on the lawn edge, 4 cm over the terrace)
    for by in (-1650.0, -750.0, 750.0, 1650.0):
        bollard(f, -280.0, by, 4.0)
        bollard(f, 280.0, by, 4.0)
    for bx in (-1650.0, -750.0, 750.0, 1650.0):
        bollard(f, bx, 280.0, 4.0)
    # planting: leafy trees at the NW and SE lawn corners, palms at the NE and SW corners,
    # shrub planters flanking the gate path, bins beside them
    leafy_tree(f, rng, -2900.0, 1950.0, 4.0, rng.uniform(0.95, 1.15))
    leafy_tree(f, rng, 2900.0, -1950.0, 4.0, rng.uniform(0.85, 1.05))
    palm_at(f, rng, 2900.0, 2050.0, 4.0)
    palm_at(f, rng, -2900.0, -2050.0, 4.0)
    shrub_planter(f, rng, -650.0, -1850.0, 4.0)
    shrub_planter(f, rng, 650.0, -1850.0, 4.0)
    litter_bin(f, -460.0, -1780.0, 4.0)
    litter_bin(f, 460.0, -1780.0, 4.0)
    bump("sculpture parks")


# ------------------------------------------------------------------ one park on one block
def try_block(b, clear, block, district, park_name, cafe_name, rng, park_idx):
    """Try the block's centre as a sculpture park site. Returns the centre or None."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    gx, gd = hw + 300.0, hd + 300.0
    if (cx - gx < x0 + 500.0 or cx + gx > x1 - 500.0
            or cy - gd < y0 + 500.0 or cy + gd > y1 - 500.0):
        return None
    for qx, qy in ((cx - gx, cy - gd), (cx + gx, cy - gd), (cx - gx, cy + gd),
                   (cx + gx, cy + gd), (cx, cy), (cx, cy - hd - 180.0)):
        if keepout(qx, qy):
            log(f"skip {block} ({district}): inside the River Walk keep-out")
            return None
    pts = [(cx - hw, cy - hd), (cx + hw, cy - hd), (cx - hw, cy + hd), (cx + hw, cy + hd),
           (cx, cy), (cx - hw, cy), (cx + hw, cy), (cx, cy - hd), (cx, cy + hd),
           (cx, cy - hd - 180.0)]
    zs = []
    for (qx, qy) in pts:
        z = land(clear, qx, qy)
        if z is None:
            log(f"skip {block} ({district}): no land (water or nothing under it)")
            return None
        zs.append(z)
    if max(zs) - min(zs) > FLAT_TOL:
        log(f"skip {block} ({district}): ground varies {max(zs) - min(zs):.0f} cm over limit {FLAT_TOL:.0f}")
        return None
    gz = max(zs)
    foot = min(zs) - 100.0
    if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 900.0,
                          what=f"sculpture park {block} ({district})"):
        return None
    local = Batch()
    snap = dict(COUNT)
    try:
        build_park(local, cx, cy, gz + 2.0, foot, zs[-1], park_name, cafe_name, rng, park_idx)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"park FAILED on {block} ({district}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 900.0)
    b.merge(local)
    log(f"built {park_name} on {block} ({district}) at ({cx:.0f}, {cy:.0f}, terrace {gz + 2.0:.0f})")
    return (cx, cy)


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing asset stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    built = []                  # (district, block, cx, cy)

    for district in DISTRICT_ORDER:
        if len(built) >= MAX_PARKS:
            break
        try:
            blocks = OP.district_blocks(district)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            SKIPPED.append(f"{district} (no blocks)")
            continue
        placed_here = False
        for block in sorted(blocks, key=OP.seed):
            rng = random.Random(OP.seed("pspx-" + block))
            park_name = PARK_NAMES[len(built) % len(PARK_NAMES)]
            cafe_name = CAFE_NAMES[len(built) % len(CAFE_NAMES)]
            at = try_block(batch, clear, block, district, park_name, cafe_name, rng, len(built))
            if at is not None:
                built.append((district, block, at[0], at[1]))
                placed_here = True
                break
        if not placed_here:
            SKIPPED.append(f"{district} (nothing fitted)")
            log(f"{district}: no block had room for a sculpture park")
        else:
            log(f"{district}: sculpture park placed ({len(built)}/{MAX_PARKS})")

    batch.flush()
    log(f"parks built: {len(built)}/{MAX_PARKS} " +
        (", ".join(f"{PARK_NAMES[i % len(PARK_NAMES)]} ({d} {blk})"
                   for i, (d, blk, _, _) in enumerate(built)) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    if len(built) < MAX_PARKS:
        log(f"ERROR: only {len(built)} sculpture park(s) built; job 564 asks for sculpture parks in "
            "the big parks (every park district was tried; see the skip lines above)")
    log("nothing hidden, nothing moved, nothing removed except %s actors from the previous run" % P)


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
