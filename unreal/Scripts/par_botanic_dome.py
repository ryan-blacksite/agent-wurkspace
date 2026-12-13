"""par_botanic_dome: a big glass botanic dome in one of the large parks (job 380 of the swarm).

Ryan's request, word for word:
"A big glass botanic dome in one of the large parks: tropical trees, a waterfall
into a koi lagoon, walkways, and a bar under the canopy"

SWARM.md job 380 row, word for word:
"| 380 | `par_botanic_dome` | A big glass botanic dome in one of the large parks: tropical trees,
a waterfall into a koi lagoon, walkways, and a bar under the canopy | `pbdx_`
| `City/Paradise/BotanicDome` |  | open |"

Governing text (SWARM.md, "Ring 3 nights and more paradise (376-385, Dec 13): add-only",
word for word for this job): "380 and 381 go in the big parks, clear of the trails
from 370 and the lookouts from 373." Plus the add-only rules above it: additions only,
your own prefix and folder, `city_clear.Clearance` before every piece, stand on
`clear.ground(x, y)`, invented names, no people, no real brands, no browns on furniture.
Never build on Ryan's tower or inside another job's footprint; skip and log instead.
The trails (370) are not built yet, so there is nothing of theirs to avoid; the
lookouts (373, `phlx_`) are standing actors, so the clearance scan avoids them
automatically. Every RULES.md pass holds (bug pass, cleanup pass, photoreal bar,
cross-check by another AI family).

What it builds (label prefix pbdx_, folder City/Paradise/BotanicDome, existing
materials and engine shapes only, no new assets, nothing hidden, nothing removed
except its own prefix): ONE dome on the first large-park block (or bayfront-park
lawn spot) with a clear 72 m square of flat land, searched at run time in this
order: the Garden District (the botanical large-park district), wellness, techpark,
campus, lakeside, oldtown, sports, uptown, northwest, neighborhoods, arts, then
the bayfront park lawn. A district with no room logs that and the search moves on.
- A stepped circular stone terrace (three tiers, 70 m across) with a pale paver
  top, an entrance pylon sign ("THE VERDANT DOME"), bollard lights and planted
  palms in stone planters round the rim.
- A 44 m glass hemisphere on a stone base ring: 16 dark-steel meridian ribs in
  5 tiers, flat polygonal ring beams per tier, faceted glass panels bay by bay
  with closed joints, and a capped oculus with a finial. No pitched-piece
  guesswork: every sloped piece aims local +x along its (dx, dy, dz) with
  yaw=atan2(dy,dx), pitch=-atan2(dz, hypot(dx,dy)) (the festoon-wire convention
  from the merged food-truck script).
- Inside, on the terrace floor: a planted bed ring with shrubs and flowers, five
  tropical trees with layered leaf crowns, palms in planters, a rock waterfall
  in three cascades falling into an elliptical koi lagoon (stone rim, koi in
  orange/white/black under the surface, lily pads with flowers), a paver loop
  walk with spur paths and a railed footbridge over the lagoon, and the CANOPY
  BAR (counter with stools, back shelf with lit bottles, sign, fabric canopy,
  tables with chairs, festoon lights). Warm and cool point lights (no shadows),
  invented names only, no people, no real brands.

Photoreal pass (job 428, pass_par_botanic_dome, same prefix and folder, no new
footprints: every piece stays where the base script put it except the moves
logged below): planters rebuilt as four stone walls with visible soil and a cap
rim (was a solid block hiding its soil); bed-ring segments and flower beds skip
a 9-degree arc round each palm planter (they ran through the planters); the
falls walk now meets the loop south-east of the mound (it ran buried inside the
falls rock) and the loop gap moved 180 -> 206 degrees to meet it; the north
bridge steps moved 100 cm south to butt the deck (a 50 cm gap); table 2 moved
70 cm south so its chair clears a canopy post; koi lowered 5 cm fully under the
water surface; dome glass narrowed to butt-jointed panels; the pylon glow band
raised onto the base top (it was buried inside the base); tree root flares, soil
edging and a warm cove strip on the dome base ring. No actor hidden, nothing
moved past the claimed 72 m square, still safe to re-run (destroys only pbdx_*).

Run in the live editor (PC session only):
    py "Scripts/par_botanic_dome.py"
Log: par_botanic_dome.txt next to this script. Safe to re-run: it destroys every
pbdx_ actor first.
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

P = "pbdx_"
FOLDER = "City/Paradise/BotanicDome"

LX = "/Game/City/StreetLife/"
PD = "/Game/Bay/ParkDetail/"
PLZ = "/Game/City/Plazas/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
MATS = {
    "pave": [PD + "MI_ParkX_Pave"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "stone": [PLZ + "M_PLZ_Stone", RB + "M_RB_PathGranite"],
    "stone_white": [PLZ + "M_PLZ_White"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "dark_metal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SF + "M_SF_BrassGold", LX + "M_Lifex_Bronze"],
    "glass": [SF + "M_SF_Glass", "/Game/Bay/MI_Bay_GlassTeal"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm", SG + "M_SGN_GlowWarm"],
    "glow_warm": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "glow_white": [SG + "M_SGN_GlowWhite"],
    "leaf": [PD + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": [PD + "MI_ParkX_Leaf_lime"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_a", PLZ + "M_PLZ_Shrub"],
    "bloom": [PD + "M_ParkX_Bloom"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
    "bottle": [SF + "M_SF_Bottle", SF + "M_SF_Glass"],
    "bark": [LX + "MI_Lifex_BarkDark", PLZ + "M_PLZ_Trunk"],
    "trunk": [PLZ + "M_PLZ_Trunk", LX + "MI_Lifex_BarkDark"],
    "water": [PLZ + "M_PLZ_Water"],
    "rock": ["/Game/Bay/MI_Bay_Rock"],
    "koi_orange": [LX + "M_Lifex_FruitOrange"],
    "koi_white": [PLZ + "M_PLZ_White"],
    "koi_black": [LX + "M_Lifex_Black"],
    "lily": [PD + "MI_ParkX_Leaf_lime"],
    "fabric_cream": [LX + "M_Lifex_UmbCream"],
    "table_top": [LX + "M_Lifex_TableTop"],
    "palm": ["/Game/Exterior/Props/SM_ext_palm"],
    "shrub_mesh": ["/Game/Exterior/Props/SM_ext_shrub"],
}

# The dome: a 44 m glass hemisphere.
R_DOME = 2200.0
N_MER = 16
N_TIER = 5
DOME_H = R_DOME
# Terrace tiers (radii) and the checked half-side.
TERR = (3500.0, 3300.0, 3000.0)
HS = 3600.0
FLAT_TOL = 250.0
WATER_TOL = 5.0
MAX_LIGHTS = 14

DOME_NAME = "THE VERDANT DOME"
BAR_NAME = "CANOPY BAR"

# Search order: the big-park districts first, then the bayfront park lawn.
DISTRICT_ORDER = [
    ("gardens", "gardens"), ("wellness", "wellness"), ("techpark", "techpark"),
    ("campus", "campus"), ("lakeside", "lakeside"), ("oldtown", "oldtown"),
    ("sports", "sports"), ("uptown", "north"), ("northwest", "northwest"),
    ("neighborhoods", "southwest"), ("arts", "west"),
]
BAY_LAWN = (-3000.0, 5440.0, -12400.0, -3900.0)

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
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials/meshes only, first choice first. A missing key stops the
    run before anything is destroyed (RULES.md checklist item 8)."""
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
            raise RuntimeError(f"no existing asset for '{key}' (tried {', '.join(paths)})")
    log(f"assets: {len(M)} existing assets loaded, none created")


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent).
    mat None keeps the mesh's own materials (for project meshes like the palm)."""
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
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    if mat is not None:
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


NO_SHADOW = ("glow", "bulb", "glass", "wire", "bloom", "flower", "ball_", "water", "jet", "koi", "lily")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights."""

    def __init__(self):
        self.q = {}
        self.qm = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, x, y, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        """A cylinder centred at height zc (world), length tall. For frames, use Frame.cyl."""
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, zc, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, label, mk, x, y, z, yaw, scale):
        """A project mesh instance (keeps its own materials: no material override)."""
        self.qm.setdefault((label, MATS[mk][0]), []).append(
            xform(x, y, z, yaw, 0.0, 0.0, scale, scale, scale))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        for k, ts in other.qm.items():
            self.qm.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor(f"{label}_{mk}_{mesh.rsplit('/', 1)[-1]}", mesh, M[mk], ts, shadow)
            n += len(ts)
        for (label, mesh), ts in sorted(self.qm.items()):
            ism_actor(f"{label}_{mesh.rsplit('/', 1)[-1]}", mesh, None, ts, True)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q) + len(self.qm)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.qm, self.texts, self.lights = {}, {}, [], []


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
    a.set_actor_label(P + f"{label}_{SEQ['text']}")
    SEQ["text"] += 1
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small point light, no shadows (Map Check: no shadows a light doesn't need)."""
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


def aim(x0, y0, z0, x1, y1, z1):
    """Centre, yaw and pitch aiming a box's local +x from p0 to p1, plus its length
    (the merged food-truck festoon-wire convention)."""
    dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
    hl = math.hypot(dx, dy)
    return ((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0,
            math.degrees(math.atan2(dy, dx)), math.degrees(math.atan2(-dz, hl)) if hl > 1e-6 else 0.0,
            math.sqrt(hl * hl + dz * dz))


class Frame:
    """A local frame: lx forward, ly left, z up from oz. Parts take z0..z1 (heights
    above the frame) unless *c (a centre height)."""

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

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


def beam(b, label, mk, x0, y0, z0, x1, y1, z1, w, h, extra=0.0):
    """A straight bar of w x h section from p0 to p1 (a rib, a rail, a wire)."""
    cx, cy, cz, yaw, pitch, ln = aim(x0, y0, z0, x1, y1, z1)
    b.box(label, mk, cx, cy, cz, ln + extra, w, h, yaw, pitch)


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
def tree(f, rng, lx, ly, z0, h, leaf="leaf", bark="trunk"):
    """A tropical tree: a tapering trunk with a root flare, four limbs, and a
    layered crown of overlapping leaf masses (the merged outskirts-park recipe)."""
    r0 = 13.0 + h / 110.0
    f.cyl("tree_root", bark, lx, ly, z0 - 20.0, z0 + 30.0, r0 * 1.6)
    f.cyl("tree_trunk", bark, lx, ly, z0 - 20.0, z0 + h * 0.34, r0)
    f.cyl("tree_trunk", bark, lx, ly, z0 + h * 0.34 - 2.0, z0 + h * 0.55, r0 * 0.72)
    for k in range(4):
        a = k * 90.0 + rng.uniform(-25.0, 25.0)
        ln = h * 0.30
        dx, dy = rel(0.0, 0.0, a, ln * 0.35, 0.0)
        f.rod("tree_limb", bark, lx + dx, ly + dy, z0 + h * 0.52, ln, r0 * 0.38, yaw=a, pitch=-55.0)
    crown = h * 0.33
    for _ in range(9):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(0.15, 0.62) * crown
        dx, dy = rel(0.0, 0.0, a, rr, 0.0)
        zc = z0 + h * rng.uniform(0.62, 0.9)
        s = crown * rng.uniform(0.42, 0.62)
        f.ell("tree_crown", leaf, lx + dx, ly + dy, zc, s, s * rng.uniform(0.85, 1.1), s * 0.72, yaw=a)
    f.ell("tree_crown", leaf, lx, ly, z0 + h * 0.93, crown * 0.55, crown * 0.55, crown * 0.42)
    bump("trees")


def palm_planter(f, rng, lx, ly, z0, uplight=True):
    """A square stone planter: four walls with a cap rim, soil set 6 cm down so
    it reads from above, a palm, shrubs at its corners."""
    s = 280.0
    t = 24.0
    for q in (-1.0, 1.0):
        f.box("planter_wall", "stone", lx, q * (s / 2.0 - t / 2.0), z0 - 2.0, z0 + 58.0, s - 2.0 * t, t)
        f.box("planter_wall", "stone", q * (s / 2.0 - t / 2.0), ly, z0 - 2.0, z0 + 58.0, t, s)
        f.box("planter_cap", "stone_white", lx, q * (s / 2.0 - t / 2.0),
              z0 + 58.0, z0 + 64.0, s - 2.0 * t - 8.0, t + 8.0)
        f.box("planter_cap", "stone_white", q * (s / 2.0 - t / 2.0), ly,
              z0 + 58.0, z0 + 64.0, t + 8.0, s + 8.0)
    f.box("planter_soil", "soil", lx, ly, z0 + 44.0, z0 + 52.0, s - 2.0 * t, s - 2.0 * t)
    x, y = f.world(lx, ly)
    f.b.mesh("palm", "palm", x, y, f.oz + z0 + 52.0, rng.uniform(0.0, 360.0), rng.uniform(0.9, 1.05))
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.ell("planter_shrub", "shrub", lx + sx * (s / 2.0 - 40.0), ly + sy * (s / 2.0 - 40.0),
                  z0 + 84.0, 30.0, 30.0, 24.0)
    if uplight:
        f.cyl("palm_uplight", "dark_metal", lx + s / 2.0 + 30.0, ly, z0 - 1.0, z0 + 5.0, 14.0)
        f.light("palm_light", lx + s / 2.0 + 30.0, ly, z0 + 120.0, 500.0, 750.0, (255, 214, 170))
    bump("palm planters")


def shrub_bed(f, rng, lx, ly, z0, r=90.0):
    """A clipped shrub mound with a flower ring."""
    f.ell("bed_shrub", "shrub", lx, ly, z0 + 30.0, r * 0.42, r * 0.42, r * 0.34)
    for k in range(6):
        a = k * 60.0 + rng.uniform(-8.0, 8.0)
        dx, dy = rel(0.0, 0.0, a, r * 0.42, 0.0)
        f.ell("bed_flower", rng.choice(("flower_white", "flower_red", "flower_gold")),
              lx + dx, ly + dy, z0 + 8.0, 9.0, 9.0, 6.0)
    bump("shrub beds")


def bollard(f, lx, ly, z0):
    """A slim black path bollard with a warm glowing head under a cap."""
    f.box("boll_base", "black", lx, ly, z0 - 1.0, z0 + 2.0, 18.0, 18.0)
    f.cyl("boll_pole", "black", lx, ly, z0, z0 + 66.0, 5.5)
    f.cyl("boll_band", "brass", lx, ly, z0 + 62.0, z0 + 68.0, 6.5)
    f.cyl("boll_glass", "bulb_warm", lx, ly, z0 + 67.5, z0 + 84.0, 5.0)
    f.cyl("boll_cap", "black", lx, ly, z0 + 83.5, z0 + 90.0, 7.0)
    bump("bollards")


def festoon(b, x0, y0, z0, x1, y1, z1, sag=70.0, step=260.0):
    """A sagging wire with warm bulbs between two points (above head height)."""
    ln = math.hypot(x1 - x0, y1 - y0)
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        cx, cy, cz, yaw, pitch, ln2 = aim(a[0], a[1], a[2], c[0], c[1], c[2])
        b.box("fest_wire", "black", cx, cy, cz, ln2, 1.0, 1.0, yaw, pitch)
    for i, p in enumerate(pts[1:-1]):
        b.cyl("fest_holder", "black", p[0], p[1], p[2] - 0.25, 3.5, 1.2)
        b.ell("fest_bulb", "bulb_warm", p[0], p[1], p[2] - 7.0, 3.6, 3.6, 5.0)
    bump("festoon spans")


def bottles(f, rng, ly0, ly1, z, lx, n=6):
    """Lit bottles in a row along the shelf (spread in ly at fixed lx)."""
    for i in range(n):
        ly = ly0 + (ly1 - ly0) * (i + 0.5) / n
        mat = "bulb_warm" if i % 3 == 0 else "bottle"
        f.cyl("bottle", mat, lx, ly, z, z + 32.0, 4.5)
    bump("bottles", n)


# ------------------------------------------------------------------ the dome shell
def ring_beam(b, fz, cx, cy, r, z, w=24.0, h=30.0, tag="dome_beam", mk="dark_metal"):
    """A flat polygonal ring of butt-jointed steel boxes round (cx, cy): each segment
    is sized to the inner-edge butt length 2*(r-w/2)*tan(pi/n), so neighbours meet
    edge to edge with no overlap and no shared faces."""
    n = 32
    seg = 2.0 * (r - w / 2.0) * math.tan(math.pi / n)
    for k in range(n):
        a = (k + 0.5) * 360.0 / n
        x = cx + math.cos(math.radians(a)) * r
        y = cy + math.sin(math.radians(a)) * r
        b.box(tag, mk, x, y, fz + z, seg, w, h, yaw=a + 90.0)
    bump("ring beam segments", n)


def build_shell(b, cx, cy, pz):
    """The glass hemisphere: base ring, 16 meridian ribs in 5 tiers, ring beams,
    faceted glass panels bay by bay, and a capped oculus."""
    rings = []
    for k in range(N_TIER + 1):
        phi = math.radians(90.0 * k / N_TIER)
        rings.append((R_DOME * math.cos(phi), pz + R_DOME * math.sin(phi)))
    # base ring beam on the floor, with a warm cove strip proud of its outer face
    ring_beam(b, 0.0, cx, cy, R_DOME + 14.0, pz + 15.0, tag="dome_base")
    ring_beam(b, 0.0, cx, cy, R_DOME + 30.0, pz + 5.0, w=6.0, h=8.0, tag="dome_cove", mk="glow_warm")
    # ribs and ring beams
    for m in range(N_MER):
        a = m * 360.0 / N_MER
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        for t in range(1, N_TIER + 1):
            r0, z0 = rings[t - 1]
            r1, z1 = rings[t]
            x0, y0 = cx + ca * (r0 + 14.0), cy + sa * (r0 + 14.0)
            if t < N_TIER:
                x1, y1 = cx + ca * (r1 + 14.0), cy + sa * (r1 + 14.0)
            else:
                x1, y1 = cx, cy  # top tier meets at the apex
            beam(b, "dome_rib", "dark_metal", x0, y0, z0, x1, y1, z1, 20.0, 26.0, extra=14.0)
    for k in range(1, N_TIER):
        rk, zk = rings[k]
        ring_beam(b, 0.0, cx, cy, rk + 14.0, zk, tag="dome_beam")
    bump("ribs", N_MER * N_TIER)
    # glass panels, one per tier per bay, pushed 6 cm out past the ribs' inner
    # face; panel width is the bay chord plus 2 cm so neighbours butt (the ribs
    # cover the seams) instead of overlapping
    for t in range(1, N_TIER + 1):
        r0, z0 = rings[t - 1]
        r1, z1 = rings[t]
        rm = (r0 + r1) / 2.0 + 6.0
        zm = (z0 + z1) / 2.0
        run = r0 - r1
        dz = z1 - z0
        slant = math.hypot(run, dz) + 10.0
        width = 2.0 * rm * math.sin(math.pi / N_MER) + 2.0
        for m in range(N_MER):
            a = (m + 0.5) * 360.0 / N_MER
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            # aim local +x outward-down along the slope (symmetric box, tilt is what matters)
            dx, dy = ca * run, sa * run
            hl = math.hypot(dx, dy)
            yaw = math.degrees(math.atan2(dy, dx))
            pitch = math.degrees(math.atan2(dz, hl)) if hl > 1e-6 else 0.0
            b.box("dome_glass", "glass", cx + ca * rm, cy + sa * rm, zm,
                  slant, width, 2.0, yaw, pitch)
    bump("glass panels", N_MER * N_TIER)
    # oculus cap and finial at the apex
    b.cyl("dome_cap", "dark_metal", cx, cy, pz + DOME_H, 14.0, 150.0)
    b.cyl("dome_collar", "brass", cx, cy, pz + DOME_H + 13.0, 12.0, 110.0)
    b.ell("dome_finial", "brass", cx, cy, pz + DOME_H + 60.0, 55.0, 55.0, 55.0)
    b.cyl("dome_spire", "dark_metal", cx, cy, pz + DOME_H + 67.0, 96.0, 12.0)
    bump("oculus caps")


# ------------------------------------------------------------------ terrace, lagoon, falls, bar
def build_terrace(b, cx, cy, gz, foot):
    """Three stepped circular stone tiers with a pale paver top disc (pz) and a
    white coping ring built from butt-jointed boxes (no coplanar tops)."""
    r_out, r_mid, r_in = TERR
    b.cyl("terr_outer", "stone", cx, cy, (foot + gz + 16.0) / 2.0, gz + 16.0 - foot, r_out)
    b.cyl("terr_mid", "stone", cx, cy, gz + 21.0, 14.0, r_mid)
    b.cyl("terr_top", "pave", cx, cy, gz + 33.0, 14.0, r_in + 30.0)
    n = 48
    seg = 2.0 * 2940.0 * math.tan(math.pi / n)
    for k in range(n):
        a = (k + 0.5) * 360.0 / n
        ra = math.radians(a)
        b.box("terr_edge", "stone_white", cx + math.cos(ra) * 2985.0, cy + math.sin(ra) * 2985.0,
              gz + 42.0, seg - 2.0, 90.0, 4.0, yaw=a + 90.0)
    pz = gz + 40.0
    bump("terrace tiers", 3)
    return pz


LAG = {"cx": -450.0, "cy": 50.0, "rx": 850.0, "ry": 620.0}


def lagoon_ok(x, y, pad=0.0):
    """True when (x, y) in dome-local coords is clear of the lagoon water."""
    dx = (x - LAG["cx"]) / (LAG["rx"] + pad)
    dy = (y - LAG["cy"]) / (LAG["ry"] + pad)
    return dx * dx + dy * dy > 1.0


BAR = {"x0": 600.0, "x1": 1700.0, "y0": -600.0, "y1": 600.0}
FALLS = {"x0": -1900.0, "x1": -1100.0, "y0": -500.0, "y1": 300.0}


def spot_free(x, y, r=120.0):
    """True when a dome-local spot is clear of the lagoon, the bar, the falls mound,
    the loop walk band, the bridge line and the entrance walk."""
    if not lagoon_ok(x, y, pad=r + 60.0):
        return False
    if BAR["x0"] - r < x < BAR["x1"] + r and BAR["y0"] - r < y < BAR["y1"] + r:
        return False
    if FALLS["x0"] - r < x < FALLS["x1"] + r and FALLS["y0"] - r < y < FALLS["y1"] + r:
        return False
    d = math.hypot(x, y)
    if 1550.0 - r < d < 2000.0 + r:
        return False
    if abs(x) < 150.0 + r and -3000.0 < y < -1500.0:
        return False
    if abs(y + 2600.0) < 500.0 + r and abs(x) < 500.0 + r:
        return False
    return True


def build_lagoon(b, f, rng):
    """An elliptical koi lagoon: concrete floor, water sheet, stone rim with cap,
    koi under the surface, lily pads with flowers, and a railed footbridge."""
    cx, cy, rx, ry = LAG["cx"], LAG["cy"], LAG["rx"], LAG["ry"]
    f.cyl("lagoon_floor", "concrete", cx, cy, 0.0, 8.0, rx + 40.0, ry + 40.0)
    f.cyl("lagoon_water", "water", cx, cy, 8.0, 55.0, rx - 10.0, ry - 10.0)
    n = 36
    per = math.pi * (3.0 * (rx + ry) - math.sqrt((3.0 * rx + ry) * (rx + 3.0 * ry)))
    seg = per / n - 2.0  # 2 cm joints: neighbours butt, never overlap, never share a face
    for k in range(n):
        a = 360.0 * k / n
        r = math.radians(a)
        x = cx + math.cos(r) * rx
        y = cy + math.sin(r) * ry
        tx, ty = -math.sin(r) * rx, math.cos(r) * ry
        yaw = math.degrees(math.atan2(ty, tx))
        lf = f.sub(x - f.ox, y - f.oy, yaw - f.yaw)
        lf.box("lagoon_rim", "stone", 0.0, 0.0, 0.0, 70.0, seg, 70.0)
        lf.box("lagoon_cap", "stone_white", 0.0, 0.0, 70.0, 76.0, seg, 82.0)
    bump("lagoon rim segments", n)
    # koi: small bright fish fully under the surface (water top is 55, koi tops
    # 52, so no backs breach; lilies sit proud on the +0.5 rule)
    for i in range(9):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(0.15, 0.7)
        x = cx + math.cos(a) * rx * rr
        y = cy + math.sin(a) * ry * rr
        mk = ("koi_orange", "koi_white", "koi_black")[i % 3]
        f.ell("koi", mk, x, y, 44.0, 26.0, 10.0, 8.0, yaw=rng.uniform(0.0, 360.0))
    bump("koi", 9)
    for i in range(5):
        a = rng.uniform(0.0, 360.0)
        x = cx + math.cos(a) * rx * 0.55
        y = cy + math.sin(a) * ry * 0.55
        f.cyl("lily_pad", "lily", x, y, 55.5, 57.5, 28.0)
        if i % 2 == 0:
            f.ell("lily_bloom", "flower_white" if i % 4 == 0 else "bloom", x, y, 62.0, 9.0, 9.0, 7.0)
    bump("lily pads", 5)
    # footbridge over the lagoon on its short axis
    bf = f.sub(cx, cy, 90.0)
    bf.box("bridge_deck", "stone_white", 0.0, 0.0, 78.0, 90.0, 2 * ry + 260.0, 150.0)
    for sy in (-1.0, 1.0):
        bf.box("bridge_rail_top", "dark_metal", 0.0, sy * 70.0, 150.0, 156.0, 2 * ry + 260.0, 5.0)
        bf.box("bridge_rail_mid", "dark_metal", 0.0, sy * 70.0, 112.0, 116.0, 2 * ry + 260.0, 4.0)
        for k in range(9):
            lx = -(2 * ry + 260.0) / 2.0 + 60.0 + k * ((2 * ry + 140.0) / 8.0)
            bf.box("bridge_post", "dark_metal", lx, sy * 70.0, 90.0, 150.0, 5.0, 5.0)
    bump("bridges")


def build_falls(b, f, rng):
    """A rock waterfall in three cascades falling east into the lagoon: solid
    stepped rock boxes (each step's east face is the next fall), a top pool,
    one water sheet down each face landing on the step below (the last into the
    lagoon), and a foam strip where each sheet lands."""
    x0, x1, y0, y1 = FALLS["x0"], FALLS["x1"], FALLS["y0"], FALLS["y1"]
    mx, my = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    w = x1 - x0
    for i, ztop in enumerate((200.0, 380.0, 560.0)):
        f.box("falls_rock", "rock", mx - i * 130.0, my, 0.0, ztop,
              w - i * 160.0, 640.0 - i * 90.0)
    bump("falls steps", 3)
    # cap boulders along the top edge, jittered so they read as tumbled rock
    for k in range(7):
        lx = x0 + 60.0 + k * ((w - 120.0) / 6.0)
        f.boxc("falls_boulder", "rock", lx + rng.uniform(-30.0, 30.0),
               y0 + 40.0 + rng.uniform(-20.0, 20.0), 600.0 + rng.uniform(-15.0, 15.0),
               rng.uniform(150.0, 220.0), rng.uniform(120.0, 170.0), rng.uniform(110.0, 160.0),
               yaw=rng.uniform(0.0, 180.0))
    bump("falls boulders", 7)
    # top pool on the highest step, and the three falling sheets
    f.cyl("falls_pool", "water", mx - 130.0, my, 560.0, 576.0, 260.0, 200.0)
    for (sx0, zt, sx1, zb, foam_z) in ((-1520.0, 565.0, -1380.0, 385.0, 380.0),
                                       (-1310.0, 385.0, -1170.0, 205.0, 200.0),
                                       (-1100.0, 205.0, -960.0, 55.0, 55.0)):
        cx, cy, cz, yaw, pitch, ln = aim(sx0, my, zt, sx1, my, zb)
        b.box("falls_sheet", "water", f.ox + cx, f.oy + cy, f.oz + cz, ln, 400.0, 6.0, yaw, pitch)
        f.box("falls_foam", "glow_white", sx1 - 30.0, my, foam_z, foam_z + 10.0, 60.0, 410.0)
    f.light("falls_light", mx, my + 100.0, 620.0, 260.0, 1000.0, (200, 230, 255))
    bump("falls cascades", 3)


def build_bar(b, f, rng):
    """The CANOPY BAR: counter with stools, back shelf with lit bottles and a sign,
    a slatted canopy, tables with chairs, and festoon lights."""
    bf = f.sub(1150.0, 100.0, 0.0)
    # counter and stools
    bf.box("bar_plinth", "black", 0.0, 0.0, 0.0, 10.0, 70.0, 500.0)
    bf.box("bar_base", "concrete", 0.0, 0.0, 10.0, 105.0, 60.0, 500.0)
    bf.box("bar_top", "stone_white", 0.0, 0.0, 105.0, 113.0, 80.0, 520.0)
    bf.box("bar_led", "bulb_warm", 31.0, 0.0, 96.0, 102.0, 2.0, 500.0)
    for i in range(4):
        sy = -180.0 + i * 120.0
        bf.cyl("bar_stool_seat", "koi_black", 95.0, sy, 62.0, 72.0, 22.0)
        bf.cyl("bar_stool_post", "steel", 95.0, sy, 0.0, 62.0, 3.0)
        bf.cyl("bar_stool_foot", "black", 95.0, sy, 0.0, 3.0, 11.0)
    # back shelf with bottles and the bar name
    for sx in (-1.0, 1.0):
        bf.box("bar_shelf_post", "black", -160.0, sx * 240.0, 0.0, 230.0, 12.0, 12.0)
    for z in (120.0, 175.0, 228.0):
        bf.box("bar_shelf", "concrete", -155.0, 0.0, z, z + 6.0, 40.0, 480.0)
        bottles(bf, rng, -220.0, 220.0, z + 6.0, -155.0, n=6)
    bf.box("bar_sign_panel", "black", -60.0, 0.0, 200.0, 250.0, 8.0, 520.0)
    for sy in (-200.0, 200.0):
        bf.box("bar_sign_rod", "black", -60.0, sy, 250.0, 305.0, 4.0, 4.0)
    bf.text("bar_sign", BAR_NAME, -55.0, 0.0, 225.0, 30.0, (255, 236, 205), yaw=0.0)
    # slatted canopy over the counter, slats butted onto the beams
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            bf.box("bar_canopy_post", "black", sx * 350.0, sy * 350.0, 0.0, 280.0, 14.0, 14.0)
    bf.box("bar_canopy_beam", "black", 0.0, -350.0, 280.0, 300.0, 740.0, 14.0)
    bf.box("bar_canopy_beam", "black", 0.0, 350.0, 280.0, 300.0, 740.0, 14.0)
    for i in range(7):
        ly = -300.0 + i * 100.0
        bf.boxc("bar_canopy_slat", "fabric_cream", 0.0, ly, 302.5, 720.0, 86.0, 5.0)
    bump("bar canopies")
    # two tables with chairs, clear of the counter, stools and canopy posts
    # (table 2 sits 70 cm south of the base spot so its chair clears a post)
    for tx, ty in ((1450.0, -50.0), (800.0, -420.0)):
        tf = f.sub(tx, ty, 0.0)
        tf.cyl("table_base", "black", 0.0, 0.0, 0.0, 6.0, 30.0)
        tf.cyl("table_post", "steel", 0.0, 0.0, 6.0, 70.0, 3.5)
        tf.cyl("table_top", "table_top", 0.0, 0.0, 70.0, 75.0, 55.0)
        for sy in (-1.0, 1.0):
            cf = tf.sub(0.0, sy * 95.0, -90.0 if sy > 0 else 90.0)
            cf.box("chair_seat", "dark_metal", 0.0, 0.0, 44.0, 49.0, 46.0, 46.0)
            cf.box("chair_back", "dark_metal", -21.0, 0.0, 49.0, 95.0, 5.0, 46.0)
            for dx in (-18.0, 18.0):
                for dy in (-18.0, 18.0):
                    cf.box("chair_leg", "black", dx, dy, 0.0, 44.0, 4.0, 4.0)
        bump("tables")
    b.light("bar_light", f.ox + 1150.0, f.oy + 100.0, f.oz + 260.0, 220.0, 1100.0, (255, 205, 150))
    # festoon posts over the bar court, clear of the loop walk
    tops = []
    for px, py in ((650.0, -450.0), (1550.0, -450.0), (650.0, 650.0), (1550.0, 650.0)):
        f.cyl("fest_post", "black", px, py, 0.0, 460.0, 3.5)
        f.cyl("fest_cap", "brass", px, py, 456.0, 462.0, 5.0)
        tops.append((f.ox + px, f.oy + py, f.oz + 460.0))
    festoon(b, *tops[0], *tops[1])
    festoon(b, *tops[2], *tops[3])
    bump("bars")


def build_walks(b, f):
    """A paver loop walk with spur paths to the portal, the bar and the falls.
    Spurs sit 0.5 cm sunk (tops 5.5) so spur/loop crossings never share a face,
    and the loop leaves gaps where the spurs meet it. The falls spur runs
    south-east of the mound to a viewing spot off its south face (the mound
    rock fills its old line)."""
    # loop: 40 butt-jointed segments on a 1750 cm radius (tangential frame: sx
    # along the walk, sy across it)
    r, w, n = 1750.0, 200.0, 40
    seg = 2.0 * (r - w / 2.0) * math.tan(math.pi / n)
    kept = 0
    for k in range(n):
        a = (k + 0.5) * 360.0 / n
        if min(abs((a - c + 180.0) % 360.0 - 180.0) for c in (0.0, 206.0, 270.0)) < 6.0:
            continue  # gap where a spur meets the loop
        ra = math.radians(a)
        x, y = math.cos(ra) * r, math.sin(ra) * r
        lf = f.sub(x, y, a + 90.0)
        lf.box("walk_paver", "pave", 0.0, 0.0, 0.0, 6.0, seg, w)
        kept += 1
    bump("walk segments", kept)
    # spurs: entrance, bar, falls (axis-aligned boxes, tops 5.5 under the loop's 6)
    for (x0, x1, y0, y1) in ((-150.0, 150.0, -2200.0, -1650.0),
                             (600.0, 1700.0, -150.0, 150.0),
                             (-1700.0, -1350.0, -850.0, -650.0)):
        f.box("walk_paver", "pave", (x0 + x1) / 2.0, (y0 + y1) / 2.0, -0.5, 5.5,
              x1 - x0, y1 - y0)
    bump("walk spurs", 3)
    # steps down from each bridge end (deck top 90) to the terrace floor; each
    # upper step tucks 50 cm under the deck end
    for sy, ey in ((-1.0, -700.0), (1.0, 700.0)):
        f.box("bridge_step", "stone_white", -450.0, ey + sy * 45.0, 30.0, 60.0, 150.0, 90.0)
        f.box("bridge_step", "stone_white", -450.0, ey + sy * 135.0, 0.0, 30.0, 150.0, 90.0)
    bump("bridge steps", 4)


def build_portal(b, f):
    """The south entrance: a stone-and-glass vestibule with double doors, a lit
    name band on the fascia, a transom over the doors, and a pylon sign with
    bollards out on the terrace, clear of the walk line."""
    pf = f.sub(0.0, -2200.0, 0.0)
    # side walls: corner stone piers, glass between, mullions on the glass
    for sx in (-1.0, 1.0):
        for ly in (-30.0, -670.0):
            pf.box("portal_pier", "stone", sx * 330.0, ly, 0.0, 340.0, 80.0, 80.0)
        pf.box("portal_glass", "glass", sx * 330.0, -350.0, 40.0, 300.0, 4.0, 640.0)
        for ly in (-150.0, -550.0):
            pf.box("portal_mullion", "dark_metal", sx * 330.0, ly, 40.0, 300.0, 10.0, 10.0)
    pf.box("portal_roof", "concrete", 0.0, -350.0, 320.0, 350.0, 760.0, 760.0)
    pf.box("portal_fascia", "dark_metal", 0.0, -724.0, 290.0, 320.0, 760.0, 12.0)
    pf.box("portal_band", "black", 0.0, -733.0, 292.0, 318.0, 700.0, 6.0)
    pf.text("portal_name", DOME_NAME, 0.0, -737.0, 305.0, 26.0, (255, 244, 224), yaw=-90.0)
    # double glass doors with brass pulls and a transom over them
    for sx in (-1.0, 1.0):
        pf.box("portal_door", "glass", sx * 75.0, -680.0, 8.0, 290.0, 140.0, 6.0)
        pf.box("portal_pull", "brass", sx * 18.0, -676.0, 110.0, 200.0, 4.0, 4.0)
        pf.box("portal_jamb", "dark_metal", sx * 150.0, -680.0, 8.0, 300.0, 10.0, 10.0)
    pf.box("portal_transom", "glass", 0.0, -680.0, 290.0, 320.0, 300.0, 4.0)
    pf.box("portal_threshold", "stone_white", 0.0, -680.0, 0.0, 8.0, 330.0, 40.0)
    pf.light("portal_light", 0.0, -350.0, 300.0, 200.0, 900.0, (255, 214, 170))
    # pylon sign and bollards out on the terrace, clear of the walk line
    f.box("pylon_base", "stone", 500.0, -3160.0, -24.0, 90.0, 64.0, 700.0)
    f.box("pylon_panel", "black", 518.0, -3160.0, 90.0, 168.0, 8.0, 620.0)
    f.box("pylon_glowband", "glow_warm", 518.0, -3160.0, 90.0, 98.0, 12.0, 628.0)
    f.text("pylon_name", DOME_NAME, 523.0, -3160.0, 129.0, 30.0, (255, 244, 224), yaw=180.0)
    f.box("pylon_cap", "stone_white", 500.0, -3160.0, 168.0, 180.0, 80.0, 720.0)
    for bx, by in ((200.0, -3160.0), (800.0, -3160.0)):
        bollard(f, bx, by, -12.0)
    bump("portals")


def build_planting(b, f, rng):
    """The interior bed ring, tropical trees, palm planters and lagoon-side beds.
    The ring leaves gaps at the entrance walk and round each palm planter (a
    planter stands in each gap, so no bed runs through one)."""
    # planter angles (dome-local degrees): the four diagonal bed-ring planters
    # plus the two portal planters, whose beds would otherwise cross them
    planter_angles = (45.0, 135.0, 225.0, 315.0,
                      math.degrees(math.atan2(-2500.0, 700.0)) % 360.0,
                      math.degrees(math.atan2(-2500.0, -700.0)) % 360.0)

    def near_planter(a, tol=9.0):
        return min(abs((a - c + 180.0) % 360.0 - 180.0) for c in planter_angles) < tol

    # bed ring: soil beds with shrubs between the dome and the rim (tangential
    # frame: sx along the ring, sy across it; 65 cm gaps read as bed divisions)
    placed_beds = 0
    n = 32
    for k in range(n):
        a = (k + 0.5) * 360.0 / n
        if abs((a - 270.0 + 180.0) % 360.0 - 180.0) < 12.0:
            continue  # gap where the entrance walk crosses the ring
        if near_planter(a):
            continue  # a palm planter stands here instead of a bed
        ra = math.radians(a)
        x, y = math.cos(ra) * 2675.0, math.sin(ra) * 2675.0
        lf = f.sub(x, y, a + 90.0)
        lf.box("bed_soil", "soil", 0.0, 0.0, 0.0, 12.0, 460.0, 550.0)
        lf.ell("bed_shrub", "shrub", 0.0, 0.0, 42.0, 150.0, 120.0, 90.0)
        placed_beds += 1
    bump("bed segments", placed_beds)
    for k in range(24):
        a = k * 15.0 + rng.uniform(-4.0, 4.0)
        if abs((a - 270.0 + 180.0) % 360.0 - 180.0) < 12.0:
            continue
        if near_planter(a):
            continue  # a palm planter stands here instead of flowers
        ra = math.radians(a)
        shrub_bed(f, rng, math.cos(ra) * 2675.0, math.sin(ra) * 2675.0, 12.0, r=90.0)
    # five tropical trees on hand-picked clear spots (jittered, spacing-checked)
    placed = []
    for lx, ly, h in ((-350.0, 1150.0, 950.0), (750.0, 900.0, 800.0), (100.0, -1100.0, 900.0),
                      (-700.0, -1000.0, 850.0), (300.0, 1150.0, 1000.0)):
        jx, jy = lx + rng.uniform(-25.0, 25.0), ly + rng.uniform(-25.0, 25.0)
        if not spot_free(jx, jy, r=260.0):
            log(f"  tree at ({jx:.0f}, {jy:.0f}) skipped: too close to a feature")
            continue
        if any(math.hypot(jx - px, jy - py) < 450.0 for px, py in placed):
            log(f"  tree at ({jx:.0f}, {jy:.0f}) skipped: too close to another tree")
            continue
        f.box("tree_soil", "soil", jx, jy, 0.0, 10.0, 260.0, 260.0)
        for ex, ey, sx, sy in ((0.0, 130.0, 250.0, 10.0), (0.0, -130.0, 250.0, 10.0),
                               (130.0, 0.0, 10.0, 270.0), (-130.0, 0.0, 10.0, 270.0)):
            f.box("tree_edge", "stone", jx + ex, jy + ey, 0.0, 14.0, sx, sy)
        bump("tree edgings", 4)
        tree(f, rng, jx, jy, 10.0, h, leaf=rng.choice(("leaf", "leaf2")))
        placed.append((jx, jy))
    log(f"  trees placed: {len(placed)}/5")
    # palm planters: two flanking the portal on the terrace, four out in the bed
    # ring (each ring planter grounds on the terrace in its bed gap, not on soil)
    for px, py, pz in ((700.0, -2500.0, 2.0), (-700.0, -2500.0, 2.0),
                       (1891.0, 1891.0, 2.0), (-1891.0, 1891.0, 2.0),
                       (1891.0, -1891.0, 2.0), (-1891.0, -1891.0, 2.0)):
        if not spot_free(px, py, r=200.0):
            log(f"  planter at ({px:.0f}, {py:.0f}) skipped: no clear spot")
            continue
        palm_planter(f, rng, px, py, pz)
    # lagoon-side flower beds
    for lx, ly in ((500.0, 750.0), (-1350.0, 650.0), (-350.0, -750.0), (450.0, -700.0)):
        if lagoon_ok(lx, ly, pad=150.0) and spot_free(lx, ly, r=120.0):
            shrub_bed(f, rng, lx, ly, 6.0, r=110.0)
    f.light("dome_light_a", 0.0, 900.0, 1500.0, 260.0, 2200.0, (255, 214, 170))
    f.light("dome_light_b", 600.0, -800.0, 1500.0, 260.0, 2200.0, (255, 214, 170))


# ------------------------------------------------------------------ site search
def try_block(b, clear, block, district, rng):
    """Try a block centre as the dome site. Returns (cx, cy, gz, foot) or None."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    pts = [(cx - HS, cy - HS), (cx + HS, cy - HS), (cx - HS, cy + HS),
           (cx + HS, cy + HS), (cx, cy), (cx - HS, cy), (cx + HS, cy),
           (cx, cy - HS), (cx, cy + HS)]
    for (qx, qy) in pts:
        if keepout(qx, qy):
            log(f"skip {block} ({district}): inside the River Walk keep-out")
            return None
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
    if not clear.is_clear(cx - HS, cx + HS, cy - HS, cy + HS, foot, gz + DOME_H + 400.0,
                           what=f"dome {block} ({district})"):
        return None
    return (cx, cy, gz, foot)


def try_lawn(b, clear, cx, cy, rng):
    """Try a bayfront-lawn spot as the dome site. Returns (cx, cy, gz) or None."""
    pts = [(cx - HS, cy - HS), (cx + HS, cy - HS), (cx - HS, cy + HS),
           (cx + HS, cy + HS), (cx, cy), (cx - HS, cy), (cx + HS, cy),
           (cx, cy - HS), (cx, cy + HS)]
    for (qx, qy) in pts:
        if keepout(qx, qy):
            log(f"skip lawn ({cx:.0f}, {cy:.0f}): inside the River Walk keep-out")
            return None
    zs = []
    for (qx, qy) in pts:
        z = land(clear, qx, qy)
        if z is None:
            log(f"skip lawn ({cx:.0f}, {cy:.0f}): no land (water or nothing under it)")
            return None
        zs.append(z)
    if max(zs) - min(zs) > FLAT_TOL:
        log(f"skip lawn ({cx:.0f}, {cy:.0f}): ground varies {max(zs) - min(zs):.0f} cm")
        return None
    gz = max(zs)
    foot = min(zs) - 100.0
    if not clear.is_clear(cx - HS, cx + HS, cy - HS, cy + HS, foot, gz + DOME_H + 400.0,
                           what=f"dome lawn ({cx:.0f}, {cy:.0f})"):
        return None
    return (cx, cy, gz, foot)


def build_dome(b, clear, cx, cy, gz, foot, rng):
    """The whole dome on its terrace frame (axis-aligned, centre cx, cy)."""
    local = Batch()
    snap = dict(COUNT)
    try:
        pz = build_terrace(local, cx, cy, gz, foot)
        f = Frame(local, cx, cy, pz, 0.0)
        build_shell(local, cx, cy, pz)
        build_lagoon(local, f, rng)
        build_falls(local, f, rng)
        build_bar(local, f, rng)
        build_walks(local, f)
        build_portal(local, f)
        build_planting(local, f, rng)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"dome FAILED at ({cx:.0f}, {cy:.0f}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - HS, cx + HS, cy - HS, cy + HS, foot, gz + DOME_H + 400.0)
    b.merge(local)
    log(f"built {DOME_NAME} at ({cx:.0f}, {cy:.0f}, terrace {pz:.0f})")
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
    rng = random.Random(OP.seed("pbdx-search"))
    built = None

    for district, opkey in DISTRICT_ORDER:
        try:
            blocks = OP.district_blocks(opkey)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            SKIPPED.append(f"{district} (no blocks)")
            continue
        for block in sorted(blocks, key=OP.seed):
            site = try_block(batch, clear, block, district, rng)
            if site is None:
                continue
            at = build_dome(batch, clear, site[0], site[1], site[2], site[3], rng)
            if at is not None:
                built = (district, block, at[0], at[1])
                break
        if built is not None:
            break
        SKIPPED.append(f"{district} (nothing fitted)")
        log(f"{district}: no block had room for the dome")

    if built is None:
        x0, x1, y0, y1 = BAY_LAWN
        for gx in (x0 + HS, (x0 + x1) / 2.0, x1 - HS):
            for gy in (y0 + HS, (y0 + y1) / 2.0, y1 - HS):
                site = try_lawn(batch, clear, gx, gy, rng)
                if site is None:
                    continue
                at = build_dome(batch, clear, site[0], site[1], site[2], site[3], rng)
                if at is not None:
                    built = ("bayfront park", f"lawn ({gx:.0f}, {gy:.0f})", at[0], at[1])
                    break
            if built is not None:
                break

    batch.flush()
    if built is not None:
        log(f"dome built: {DOME_NAME} in {built[0]} on {built[1]} at ({built[2]:.0f}, {built[3]:.0f})")
    else:
        log("dome NOT built: no large park had a clear 72 m site; nothing placed")
    log("trails from job 370 are not in the level yet, so there was nothing of theirs to avoid; "
        "the lookouts from job 373 (phlx_) are standing actors and the clearance scan avoids them")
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
