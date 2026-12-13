"""amen_oldtown: Apartment amenities for Old Town (job 366 of the office swarm).

SWARM.md job table, row 366, word for word:
"| 366 | `amen_oldtown` | Apartment amenities (add-only): Old Town apartments: courtyard pools with tiled edges,
rooftop terraces with plunge pools and pergolas | `amolx_` | `City/Amenities/OldTown` | 113 (PC order) | open |"

SWARM.md, "Apartment amenities (290-299, 360-368, Dec 13): add-only", the rules that bind this job,
word for word (key lines):
"Ryan's apartment rule (top of this file): over-the-top amenities people can explore and use, everything beautiful.
Every rule of the hangout layer (265-289) holds here too: additions only, your own prefix, `Clearance`, no people, no
real brands, logs, self-review passes, no final pass."
"Water that reads as water: the city's water material, tiled or stone pool edges, steps and ledges you can see
under the surface, sand beaches that slope into the water, wet-edge darkening. Never water hidden inside a solid
deck (see fix 264)."
"The amenities of the richest places in the world: lagoons and wave pools with beaches, slide towers, lazy rivers,
rooftop and cliff-edge infinity pools with glass edges, swim-up bars, sky gardens, cabanas, daybeds, fire pits,
palms, lifeguard stands, beach club lounges."
"Rooftop pools: only on flat free roofs at least 15 m x 15 m, found the way `city_rooftops.py` finds roofs, 4 m
from rooftop plant, cranes, helipads and hatches, never on Ryan's tower."

Ryan (Dec 13, top of SWARM.md), word for word: "Apartments can't be normal apartments... they have to be
fucking awesome to explore and have absurd amenities like lagunas/wave pools with beaches and water parks (that the
user can actually go on). all the ridiculous amenities of the top societies in the world. And everything beautiful!"

Old Town's own look (SWARM.md 113, built by r2_oldtown.py, prefix otwx_): "stone and white-render three to five
storey buildings round cobbled squares, wine bar rows with lit awnings and terraces, bistro courts with trees and
string lights, small boutique hotels, a clock tower plaza at the district centre. Warm lit windows; stone, cream
render, dark metal; no browns on facades." This job matches that look: stone, pale stone, dark metal, black marble,
warm light, green planting. No browns anywhere. No slides and no lazy river in this brief, so there are no ride
centrelines and no WurkRide actors (job 290 needs none here).

What it builds (label prefix amolx_, folder City/Amenities/OldTown; engine shapes and existing materials only, no
new assets; part builders reuse the r2_oldtown.py kit under this job's prefix):
- courtyard pools (up to 4, one per Old Town block at most): a stone deck ring built as perimeter strips round an
  OPEN water basin (never a solid slab under the water: fix 264's lesson), tiled basin floor and inner walls in
  black marble, the city's water plane 45 cm below the deck, proud pale-stone coping round the water edge,
  submerged entry steps and an underwater bench ledge you can see under the surface, loungers, a bistro set with a
  market umbrella, planter beds with shrubs and flowers, clipped topiary, a vine pergola with a dining table,
  festoon lights, lantern posts, a lit invented-name sign and one warm point light.
- rooftop-style terraces with plunge pools and pergolas (up to 4, one per block at most): a raised stone terrace
  platform (a rooftop terrace in feel: a proud deck you step up onto) with its own small plunge pool (tiled edges,
  open water, coping, submerged step), a dark-metal vine pergola with a dining set under it, loungers, planters,
  lanterns, a lit name sign and one warm point light.
Why terraces and not roofs: Old Town's houses wear pitched slate roofs with dormers (r2_oldtown gable_roof), so
there is no flat free roof of 15 m x 15 m to put a pool on. The run still surveys the otwx_ actors for a flat roof
deck and logs what it finds; the terraces are then built at ground level as raised decks inside the block courts.

Where: only inside district_plan.theme_blocks("oldtown") (ring 2 south, A-D x S7-S8, centre (-30000, -85500)),
20 m inside the block line (EDGE_KEEP plus a court inset) so the street walls, sidewalks and job 112's band pieces
stay clear. Every footprint is checked with city_clear.Clearance(own_prefix="amolx_") before anything is placed
there and claimed after. A spot with no land, water, steep ground or something in the way is skipped and logged.
Nothing is destroyed, moved, hidden or edited except amolx_ actors; nothing is hidden (this job lists no
hide-not-delete actors).

Run in the live editor (PC session only, after jobs 113 r2_oldtown and 249 cl_ot_empty in the PC run order):
    py "Scripts/amen_oldtown.py"
Log: amen_oldtown.txt next to this script.
Model: Muse Spark 1.3

Photoreal pass, job 493 (pass_amen_oldtown), editing this script in place:
- placements kept: every pool, terrace, pergola, lamp, sign and light stays where it was; two
  submerged steps shift slightly to embed 2 cm into their basin wall (logged below).
- bug fixes: sign names were counted twice in the log (sign_totem and text_now both bumped);
  courtyard entry steps stopped 58 cm short of the east basin wall; the plunge step stopped 85 cm
  short of its wall and its top was coplanar with the water slab's underside (now 2 cm below it).
- photoreal detail: stepped (bevelled) coping profile on both pools; dark stone border inlay round
  the courtyard deck; brass foot plates under pergola posts; brass umbrella finials; warm glow cores
  inside every lamp lantern; courtyard planter beds shortened so they butt the new border inlay
  instead of crossing it.
- nothing hidden, nothing destroyed beyond amolx_ actors; no new clearance needed (every added
  piece sits inside the already-claimed footprints).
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

P = "amolx_"
FOLDER = "City/Amenities/OldTown"
THEME = "oldtown"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
PD = "/Game/Bay/ParkDetail/"
PLZ = "/Game/City/Plazas/"
RB = "/Game/City/RealBuildings/"
EX = "/Game/Materials/Exterior/"
BAY = "/Game/Bay/"
# Existing materials only, first choice first. Every path below was checked under unreal/Content on this branch.
# A key with no loadable path stops the run before anything is destroyed (RULES checklist item 8).
MATS = {
    "stone": [SF + "MI_SF_Stone", PLZ + "M_PLZ_Stone"],
    "stone_light": [SF + "MI_SF_PaleStone", SF + "MI_SF_StoneLight"],
    "plinth": [SF + "MI_SF_Stone", PLZ + "M_PLZ_Stone"],
    "plinth_cap": [RB + "M_RB_PathGranite", SF + "MI_SF_Stone"],
    "basin_tile": [EX + "M_Ext_BlackMarble", SF + "MI_SF_BlackStone"],
    "stone_dark": [PLZ + "M_PLZ_StoneDark", SF + "MI_SF_BlackStone"],
    "pavers": [LX + "M_Lifex_PaverField", RB + "M_RB_Pavers"],
    "pavers_light": [PD + "MI_ParkX_Pave", LX + "M_Lifex_PaverField"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "brass": [SF + "MI_SF_BrassGold"],
    "water": [PLZ + "M_PLZ_Water", BAY + "M_Bay_Water"],
    "umbrella": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "cushion": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Planter"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "box_leaf": [PD + "MI_ParkX_Leaf_shrub_a", PD + "M_ParkX_HedgeCore"],
    "bark": [LX + "MI_Lifex_BarkDark", PD + "MI_ParkX_BarkDark"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "table_top": [LX + "M_Lifex_TableTop", SF + "MI_SF_PaleStone"],
    "chair": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "lantern": [RB + "M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
}

# Invented names only (never a real business). Signs take them in order, per run.
POOL_NAMES = ["The Old Cellar Pool", "Merrow Court Baths", "The Bellwether Plunge",
              "Lantern Court Waters", "The Velvet Basin", "Cask & Stone Pool"]
TERRACE_NAMES = ["The Plaka Terrace", "Aster Rooftop Rooms", "The Acropolis View",
                 "Kernos Wine Terrace", "The High Parapet", "Melina Rooftop"]

RIM = 150.0            # a plinth/eave runs this far past its footprint on every side (cm)
WATER_TOL = 5.0        # ground this close to the bay's water height is water, not land
COURT_INSET = 2000.0   # amenities sit this far inside the block line past EDGE_KEEP: in the courts, not the walls
MAX_POOLS = 4
MAX_TERRACES = 4
POOL_W, POOL_D = 3000.0, 2400.0     # courtyard pool outer deck footprint (x length, y width)
TER_W, TER_D = 3000.0, 2400.0       # terrace platform outer footprint

LOG = []
COUNT = {}
SKIPPED = []
M = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
CONE = "/Engine/BasicShapes/Cone"
SPHERE = "/Engine/BasicShapes/Sphere"


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only, first choice first. A missing key stops the run before anything is destroyed."""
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
    log(f"materials: {len(M)} existing assets loaded, none created")


# ------------------------------------------------------------------ transforms and instancing (r2_oldtown kit, own prefix)
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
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
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM, or PIE aborts
    base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
    if base is not None and base.get_path_name() not in _flagged:     # Map Check: ISM use flagged on the base material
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


NO_SHADOW = ("glow", "lit", "water", "jet", "lens", "glass", "bulb", "lantern", "foam", "wire")


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights that go with them."""

    def __init__(self):
        self.q = {}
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

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        """A cylinder centred on x, y, z, its axis along local z before the turn."""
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

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights

    def count(self):
        return sum(len(ts) for ts in self.q.values())

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor(f"{label}_{mk}_{mesh.rsplit('/', 1)[-1]}", mesh, M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (the facade's outward normal)."""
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
        log(f"  text alignment not set for {label}: {e}")
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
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
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward, ly left, z up from oz. Parts take z0..z1 (bottom and top) unless named *c."""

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
        """A cylinder centred at (lx, ly, zc); pitch 90 lays it along local x, roll 90 along local y."""
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def cone(self, label, mk, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw)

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
        """A frame at a local spot, turned yaw degrees more."""
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


# ------------------------------------------------------------------ ground and lots
def land(clear, x, y):
    """Top z of the land at x, y: clear.ground, but None over water (ring 2 land is not all checked)."""
    z = clear.ground(x, y)
    if z is None or abs(z - CP.WATER_Z) <= WATER_TOL:
        return None
    return z


def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def sample_ground(clear, cx, cy, w, d, yaw=0.0, n=5):
    """(lowest, highest) land over an n x n grid across a w x d rectangle, or None if any sample has no land."""
    zs = []
    for i in range(n):
        for j in range(n):
            x, y = rel(cx, cy, yaw, (i / (n - 1.0) - 0.5) * w, (j / (n - 1.0) - 0.5) * d)
            z = land(clear, x, y)
            if z is None:
                return None
            zs.append(z)
    return min(zs), max(zs)


def find_spot(clear, blocks, w, d, h, what, slope=350.0, used=None):
    """First clear flat spot for a w x d footprint (axis aligned) inside the Old Town blocks, COURT_INSET past
    EDGE_KEEP inside the block line so the street walls stay clear. Tries the court centre then the quarter
    points (courts often hold a central fountain), and returns {cx, cy, mn, mx, block} or None."""
    used = used or set()
    for block in blocks:
        if block in used:
            continue
        x0, x1, y0, y1 = OP.block(block)
        keep = OP.EDGE_KEEP + COURT_INSET
        ix0, ix1, iy0, iy1 = x0 + keep, x1 - keep, y0 + keep, y1 - keep
        if ix1 - ix0 < w + 2 * RIM or iy1 - iy0 < d + 2 * RIM:
            log(f"skip {what}: block {block} court too small once the street walls keep clear")
            continue
        cx, cy = (ix0 + ix1) / 2.0, (iy0 + iy1) / 2.0
        qx, qy = (ix1 - ix0 - w - 2 * RIM) / 4.0, (iy1 - iy0 - d - 2 * RIM) / 4.0
        spots = [(cx, cy), (cx - qx, cy), (cx + qx, cy), (cx, cy - qy), (cx, cy + qy)]
        for (sx, sy) in spots:
            gs = sample_ground(clear, sx, sy, w + 2 * RIM, d + 2 * RIM)
            if gs is None:
                continue
            if gs[1] - gs[0] > slope:
                continue
            mn, mx = gs
            bx0, bx1, by0, by1 = rect_bounds(sx, sy, w + 2 * RIM, d + 2 * RIM, 0.0)
            if clear.blocked_by(bx0, bx1, by0, by1, mn - 200.0, mx + h + 400.0) is not None:
                continue
            if not clear.is_clear(bx0, bx1, by0, by1, mn - 200.0, mx + h + 400.0,
                                  what=f"{what} footprint on {block}"):
                continue
            log(f"{what}: spot on {block} at ({sx:.0f}, {sy:.0f}), ground {mn:.0f}..{mx:.0f}")
            return {"cx": sx, "cy": sy, "mn": mn, "mx": mx, "block": block}
        log(f"skip {what}: {block} court blocked, steep, wet or with no land")
        SKIPPED.append(f"{what} on {block}")
    log(f"skip {what}: no clear flat court left in the Old Town blocks")
    return None


def claim_rect(clear, cx, cy, w, d, yaw, z0, z1):
    x0, x1, y0, y1 = rect_bounds(cx, cy, w, d, yaw)
    return clear.claim(x0, x1, y0, y1, z0, z1)


def survey_flat_roofs():
    """Old Town's houses wear pitched slate roofs (r2_oldtown gable_roof), so this run expects to find no flat
    free roof deck of 15 m x 15 m. The scan below is read-only: it only lists otwx_ actors that name a flat roof
    or deck, and logs the count. The terraces are built at ground level as raised decks instead."""
    found = []
    for a in ea.get_all_level_actors():
        lab = a.get_actor_label()
        if not lab.startswith("otwx_"):
            continue
        low = lab.lower()
        if "flat" in low or ("roof" in low and "deck" in low):
            found.append(lab)
    log(f"roof survey: {len(found)} otwx_ flat-roof/deck actors: "
        f"{', '.join(sorted(set(found))[:8]) or 'none'}; pitched slate roofs take no pools, terraces go at ground")
    return found


# ------------------------------------------------------------------ small parts (r2_oldtown kit, own prefix)
def topiary(f, lx, ly, z0, kind=0, size=1.0):
    """A carved stone planter with a clipped box topiary: a ball, a cone or a two-ball stack."""
    s = 80.0 * size
    f.box("planter_base", "planter", lx, ly, z0 - 2.0, z0 + 12.0, s + 16.0, s + 16.0)
    f.box("planter_body", "planter", lx, ly, z0 + 12.0, z0 + 72.0 * size, s, s)
    f.box("planter_lip", "planter", lx, ly, z0 + 72.0 * size, z0 + 82.0 * size, s + 12.0, s + 12.0)
    f.box("planter_soil", "soil", lx, ly, z0 + 76.0 * size, z0 + 80.0 * size, s - 4.0, s - 4.0)
    top = z0 + 80.0 * size
    if kind == 0:
        f.ell("topiary", "box_leaf", lx, ly, top + 48.0 * size, 50.0 * size, 50.0 * size, 50.0 * size)
    elif kind == 1:
        f.cone("topiary", "box_leaf", lx, ly, top - 5.0, top + 150.0 * size, 42.0 * size)
    else:
        f.cyl("topiary_stem", "bark", lx, ly, top - 5.0, top + 70.0 * size, 3.0)
        f.ell("topiary", "box_leaf", lx, ly, top + 40.0 * size, 34.0 * size, 34.0 * size, 34.0 * size)
        f.ell("topiary", "box_leaf", lx, ly, top + 115.0 * size, 26.0 * size, 26.0 * size, 26.0 * size)
    bump("topiaries")


def planter_bed(f, rng, lx, ly, z0, length, width, flowers="flower_white"):
    """A long low stone planter with clipped shrubs and a flower edge."""
    f.box("bed_wall", "planter", lx, ly, z0 - 2.0, z0 + 45.0, length, width)
    f.box("bed_soil", "soil", lx, ly, z0 + 40.0, z0 + 44.0, length - 16.0, width - 16.0)
    n = max(2, int(length / 70.0))
    for i in range(n):
        x = lx - length / 2.0 + 35.0 + (length - 70.0) * i / max(1, n - 1)
        f.ell("bed_shrub", "box_leaf", x, ly + rng.uniform(-8.0, 8.0), z0 + 72.0, 38.0, width * 0.36, 34.0)
        if i % 2 == 0:
            f.ell("bed_flower", flowers, x + 18.0, ly - width * 0.32, z0 + 50.0, 14.0, 12.0, 8.0)
    bump("planter beds")


def lamp_post(f, lx, ly, z0, h=420.0):
    """A classic black lamp post: stepped base, fluted pole, glazed lantern in a metal frame and cap."""
    f.cyl("lamp_base", "black", lx, ly, z0 - 2.0, z0 + 40.0, 16.0)
    f.cyl("lamp_base", "black", lx, ly, z0 + 40.0, z0 + 60.0, 11.0)
    f.cyl("lamp_pole", "black", lx, ly, z0 + 58.0, z0 + h - 50.0, 6.0)
    f.cyl("lamp_collar", "brass", lx, ly, z0 + h - 52.0, z0 + h - 44.0, 8.0)
    f.box("lamp_lantern", "lantern", lx, ly, z0 + h - 42.0, z0 + h + 14.0, 26.0, 26.0)
    f.ell("lamp_glow", "bulb_warm", lx, ly, z0 + h - 14.0, 6.0, 6.0, 9.0)
    f.box("lamp_frame", "black", lx, ly, z0 + h - 46.0, z0 + h - 42.0, 32.0, 32.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box("lamp_frame", "black", lx + sx * 13.5, ly + sy * 13.5, z0 + h - 44.0, z0 + h + 16.0, 3.0, 3.0)
    f.box("lamp_frame", "black", lx, ly, z0 + h + 14.0, z0 + h + 18.0, 31.0, 31.0)
    f.cone("lamp_cap", "black", lx, ly, z0 + h + 16.0, z0 + h + 46.0, 26.0)
    f.cyl("lamp_finial", "brass", lx, ly, z0 + h + 42.0, z0 + h + 52.0, 4.0)
    bump("lamps")


def bistro_set(f, rng, lx, ly, z0, umbrella="umbrella", chairs=2):
    """A round cafe table with bistro chairs facing it and, if umbrella, a square market umbrella over it."""
    f.cyl("cafe_top", "table_top", lx, ly, z0 + 72.0, z0 + 75.0, 36.0)
    f.cyl("cafe_stem", "black", lx, ly, z0, z0 + 72.0, 3.0)
    f.cyl("cafe_foot", "black", lx, ly, z0 - 1.0, z0 + 2.0, 24.0)
    for k in range(chairs):
        a = k * 360.0 / chairs + rng.uniform(-10.0, 10.0)
        cf = f.sub(*rel(lx, ly, a, 62.0, 0.0), yaw=a + 180.0, z=z0)   # each chair faces the table
        cf.box("chair_seat", "chair", 0.0, 0.0, 44.0, 48.0, 42.0, 42.0)
        cf.box("chair_back", "chair", -20.0, 0.0, 48.0, 88.0, 3.0, 40.0)
        for dx, dy in ((-18.0, -18.0), (-18.0, 18.0), (18.0, -18.0), (18.0, 18.0)):
            cf.box("chair_leg", "black", dx, dy, 0.0, 44.0, 2.5, 2.5)
    if umbrella:
        f.cyl("umb_pole", "black", lx, ly, z0 + 75.0, z0 + 255.0, 2.5)
        for k in range(4):
            a = k * 90.0
            cx, cy = rel(lx, ly, a, 70.0, 0.0)
            f.boxc("umb_panel", umbrella, cx, cy, z0 + 238.0, 150.0, 210.0, 2.0, yaw=a, pitch=-14.0)
        f.cyl("umb_finial", "brass", lx, ly, z0 + 250.0, z0 + 266.0, 4.0)
    bump("cafe tables")


def lounger(f, lx, ly, z0, yaw):
    """A poolside lounger facing local +x: a low frame, a cushion deck and a raised backrest at the -x end."""
    lf = f.sub(lx, ly, yaw, z0)
    lf.box("lounger_frame", "dark_metal", 0.0, 0.0, 20.0, 27.0, 195.0, 66.0)
    lf.box("lounger_cushion", "cushion", 8.0, 0.0, 27.0, 36.0, 180.0, 58.0)
    lf.boxc("lounger_back", "cushion", -108.0, 0.0, 66.0, 125.0, 58.0, 9.0, yaw=180.0, pitch=36.0)
    for dx in (-85.0, 85.0):
        for dy in (-26.0, 26.0):
            lf.box("lounger_leg", "dark_metal", dx, dy, 0.0, 20.0, 6.0, 6.0)
    bump("loungers")


def pergola(f, rng, lx, ly, z0, w, d, h=300.0):
    """A dark-metal pergola: posts, paired beams, cross slats, and climbing vines."""
    pf = f.sub(lx, ly, 0.0, z0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            pf.box("perg_post", "dark_metal", sx * (w / 2.0 - 8.0), sy * (d / 2.0 - 8.0), 0.0, h, 12.0, 12.0)
            pf.box("perg_foot", "brass", sx * (w / 2.0 - 8.0), sy * (d / 2.0 - 8.0), 0.0, 6.0, 26.0, 26.0)
    for sy in (-1.0, 1.0):
        pf.box("perg_beam", "dark_metal", 0.0, sy * (d / 2.0 - 8.0), h - 14.0, h, w, 10.0)
    n = max(3, int(w / 55.0))
    for i in range(n):
        x = -w / 2.0 + 25.0 + (w - 50.0) * i / (n - 1)
        pf.box("perg_slat", "dark_metal", x, 0.0, h, h + 8.0, 6.0, d)
    for _ in range(7):     # climbing vines
        x = rng.uniform(-w / 2.0, w / 2.0)
        for _k in range(4):
            pf.ell("perg_vine", "box_leaf", x + rng.uniform(-6.0, 6.0), rng.uniform(-d / 2.0, d / 2.0),
                   h + rng.uniform(0.0, 20.0), 16.0, 20.0, 10.0)
    bump("pergolas")


def string_lights(f, x0, y0, z0, x1, y1, z1, sag=60.0, bulbs=7):
    """A sagging string of small warm bulbs between two points (in the frame's local space)."""
    pts = []
    for i in range(bulbs + 1):
        t = i / float(bulbs)
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)))
    for i in range(bulbs):
        ax, ay, az = pts[i]
        bx, by, bz = pts[i + 1]
        dx, dy, dz = bx - ax, by - ay, bz - az
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1.0:
            continue
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        wx, wy = f.world((ax + bx) / 2.0, (ay + by) / 2.0)
        f.b.cyl("string_wire", "black", wx, wy, f.oz + (az + bz) / 2.0, ln, 0.8, yaw, pitch, 0.0)
        if i:
            f.ell("string_bulb", "bulb_warm", ax, ay, az - 4.0, 3.2, 3.2, 4.5)
    bump("string spans")


def sign_totem(f, lx, ly, z0, name, yaw=0.0, face_yaw=0.0, panel_w=300.0):
    """A slim dark sign totem with a lit name on its broad face. face_yaw is the way the lettering faces."""
    tf = f.sub(lx, ly, yaw, z0)
    for sy in (-panel_w / 2.0 + 18.0, panel_w / 2.0 - 18.0):
        tf.box("sign_post", "dark_metal", 0.0, sy, 0.0, 210.0, 10.0, 10.0)
    tf.box("sign_panel", "basin_tile", 0.0, 0.0, 110.0, 200.0, 6.0, panel_w)
    tf.text("sign_name", name.upper(), 8.0, 0.0, 155.0, 30.0, (255, 205, 150), yaw=face_yaw)


# ------------------------------------------------------------------ courtyard pools
def build_courtyard_pool(clear, rng, spot, name, b):
    """A courtyard pool: deck ring as perimeter strips round open water, tiled basin, coping, submerged steps and
    a bench ledge, loungers, a pergola dining corner, planters, festoon lights and a lit sign. Returns the Frame."""
    ow, od = POOL_W, POOL_D
    deck_top = spot["mx"] + 60.0      # local z 0; basin floor and water sit below, ground stays buried
    f = Frame(b, spot["cx"], spot["cy"], deck_top, 0.0)
    px0, px1 = -ow / 2.0 - RIM, ow / 2.0 + RIM
    py0, py1 = -od / 2.0 - RIM, od / 2.0 + RIM
    base_below = spot["mn"] - 110.0 - deck_top
    bw, bd = 1500.0, 1000.0          # basin opening
    # perimeter deck strips: south and north run the full length; east/west fill between them, butt-jointed
    strips = [
        (0.0, (py0 - bd / 2.0) / 2.0, ow + 2 * RIM, (-bd / 2.0) - py0),
        (0.0, (bd / 2.0 + py1) / 2.0, ow + 2 * RIM, py1 - (bd / 2.0)),
        ((px0 - bw / 2.0) / 2.0, 0.0, (-bw / 2.0) - px0, bd),
        ((bw / 2.0 + px1) / 2.0, 0.0, px1 - (bw / 2.0), bd),
    ]
    for (sx_c, sy_c, sx_l, sy_l) in strips:
        if sx_l <= 0 or sy_l <= 0:
            continue
        f.box("pool_plinth", "plinth", sx_c, sy_c, base_below, -18.0, sx_l, sy_l)
        f.box("pool_deck", "pavers", sx_c, sy_c, -18.0, 0.0, sx_l, sy_l)
        f.box("pool_deckcap", "pavers_light", sx_c, sy_c, 0.0, 4.0, sx_l - 8.0, sy_l - 8.0)
    # basin floor and inner walls (the water sits in an open basin, never inside a solid deck)
    f.box("pool_floor", "basin_tile", 0.0, 0.0, -170.0, -150.0, bw + 60.0, bd + 60.0)
    f.box("pool_wall", "stone_dark", 0.0, -bd / 2.0 - 10.0, -150.0, -18.0, bw + 40.0, 20.0)
    f.box("pool_wall", "stone_dark", 0.0, bd / 2.0 + 10.0, -150.0, -18.0, bw + 40.0, 20.0)
    f.box("pool_wall", "stone_dark", -bw / 2.0 - 10.0, 0.0, -150.0, -18.0, 20.0, bd + 40.0)
    f.box("pool_wall", "stone_dark", bw / 2.0 + 10.0, 0.0, -150.0, -18.0, 20.0, bd + 40.0)
    # open water, its top 45 cm below deck level so the tiled edge reads in it
    f.box("pool_water", "water", 0.0, 0.0, -48.0, -45.0, bw - 10.0, bd - 10.0)
    # tiled edge: proud pale-stone coping round the water on all four sides, 12 cm proud, never coplanar,
    # plus a stepped upper course (a bevelled profile that catches the light up close)
    f.box("pool_coping", "stone_light", 0.0, -bd / 2.0 - 28.0, 0.0, 12.0, bw + 112.0, 56.0)
    f.box("pool_coping", "stone_light", 0.0, bd / 2.0 + 28.0, 0.0, 12.0, bw + 112.0, 56.0)
    f.box("pool_coping", "stone_light", -bw / 2.0 - 28.0, 0.0, 0.0, 12.0, 56.0, bd + 56.0)
    f.box("pool_coping", "stone_light", bw / 2.0 + 28.0, 0.0, 0.0, 12.0, 56.0, bd + 56.0)
    f.box("pool_coping_top", "stone_light", 0.0, -bd / 2.0 - 28.0, 12.0, 16.0, bw + 96.0, 40.0)
    f.box("pool_coping_top", "stone_light", 0.0, bd / 2.0 + 28.0, 12.0, 16.0, bw + 96.0, 40.0)
    f.box("pool_coping_top", "stone_light", -bw / 2.0 - 28.0, 0.0, 12.0, 16.0, 40.0, bd + 40.0)
    f.box("pool_coping_top", "stone_light", bw / 2.0 + 28.0, 0.0, 12.0, 16.0, 40.0, bd + 40.0)
    # dark stone border inlay round the deck cap: a frame the furniture butts inside of, never crossed
    cap_hx, cap_hy = ow / 2.0 + RIM - 4.0, od / 2.0 + RIM - 4.0
    f.box("pool_border", "stone_dark", 0.0, -(cap_hy - 60.0), 4.0, 8.0, cap_hx * 2.0, 120.0)
    f.box("pool_border", "stone_dark", 0.0, cap_hy - 60.0, 4.0, 8.0, cap_hx * 2.0, 120.0)
    f.box("pool_border", "stone_dark", -(cap_hx - 60.0), 0.0, 4.0, 8.0, 120.0, cap_hy * 2.0 - 240.0)
    f.box("pool_border", "stone_dark", cap_hx - 60.0, 0.0, 4.0, 8.0, 120.0, cap_hy * 2.0 - 240.0)
    # submerged entry steps at the east end, butting the basin wall and stepping down through the waterline
    for k in range(3):
        top_k = -18.0 - k * 42.0
        f.box("pool_step", "basin_tile", bw / 2.0 - 30.0 - k * 62.0, 0.0, top_k - 16.0, top_k, 64.0, bd - 120.0)
    # underwater bench ledge along the north wall, its top just under the water so it reads through the surface
    f.box("pool_bench", "basin_tile", -120.0, bd / 2.0 - 65.0, -150.0, -50.0, 900.0, 130.0)
    # deck dressing: loungers on the south deck facing the water, a bistro set and a pergola dining corner
    lounger(f, -560.0, -bd / 2.0 - 330.0, 4.0, 90.0)
    lounger(f, 60.0, -bd / 2.0 - 330.0, 4.0, 90.0)
    lounger(f, -560.0, bd / 2.0 + 330.0, 4.0, -90.0)
    lounger(f, 60.0, bd / 2.0 + 330.0, 4.0, -90.0)
    bistro_set(f, rng, -ow / 2.0 + 420.0, -od / 2.0 + 420.0, 4.0, umbrella="umbrella", chairs=2)
    pergola(f, rng, -ow / 2.0 + 460.0, od / 2.0 - 420.0, 4.0, 700.0, 560.0, h=285.0)
    bistro_set(f, rng, -ow / 2.0 + 460.0, od / 2.0 - 420.0, 4.0, umbrella=None, chairs=3)
    planter_bed(f, rng, ow / 2.0 - 440.0, -od / 2.0 + 420.0, 4.0, 840.0, 150.0)
    planter_bed(f, rng, ow / 2.0 - 440.0, od / 2.0 - 420.0, 4.0, 840.0, 150.0, flowers="flower_red")
    topiary(f, bw / 2.0 + 380.0, -420.0, 4.0, kind=0, size=1.0)
    topiary(f, bw / 2.0 + 380.0, 420.0, 4.0, kind=1, size=0.9)
    lamp_post(f, ow / 2.0 - 260.0, od / 2.0 - 260.0, 4.0)
    lamp_post(f, -ow / 2.0 + 260.0, -od / 2.0 + 260.0, 4.0)
    string_lights(f, -ow / 2.0 + 260.0, -od / 2.0 + 260.0, 300.0, ow / 2.0 - 260.0, -od / 2.0 + 260.0,
                  300.0, sag=55.0, bulbs=9)
    string_lights(f, -ow / 2.0 + 260.0, od / 2.0 - 260.0, 300.0, ow / 2.0 - 260.0, od / 2.0 - 260.0,
                  300.0, sag=55.0, bulbs=9)
    sign_totem(f, -ow / 2.0 + 420.0, 0.0, 4.0, name, yaw=0.0, face_yaw=0.0, panel_w=380.0)
    f.light("pool_light", 0.0, 0.0, 320.0, 600.0, 1900.0)
    bump("courtyard pools")
    bump("pool pieces", b.count())
    return f


# ------------------------------------------------------------------ terraces with plunge pools and pergolas
def build_terrace(clear, rng, spot, name, b):
    """A rooftop-style terrace: a raised stone platform you step up onto, carrying a small plunge pool with tiled
    edges and open water, a vine pergola with a dining set, loungers, planters, lanterns and a lit sign."""
    ow, od = TER_W, TER_D
    base = spot["mx"] + 20.0
    f = Frame(b, spot["cx"], spot["cy"], base, 0.0)
    below = spot["mn"] - 110.0 - base
    # raised terrace platform with a proud cap course; the deck top sits 150 cm above the court
    plat_h = 150.0
    f.box("ter_plinth", "plinth", 0.0, 0.0, below, plat_h, ow + 2 * RIM, od + 2 * RIM)
    f.box("ter_cap", "plinth_cap", 0.0, 0.0, plat_h, plat_h + 6.0, ow + 2 * RIM + 8.0, od + 2 * RIM + 8.0)
    f.box("ter_deck", "pavers_light", 0.0, 0.0, plat_h + 6.0, plat_h + 22.0, ow, od)
    f.box("ter_inlay", "pavers", 0.0, 0.0, plat_h + 22.0, plat_h + 26.0, ow - 300.0, od - 300.0)
    dz = plat_h + 26.0      # terrace walking level in this frame
    # wide entrance steps up the front centre, sized to the traced court in front of the platform
    gx, gy = f.world(0.0, -od / 2.0 - RIM - 170.0)
    gz = land(clear, gx, gy)
    if gz is not None and base + plat_h - gz > 30.0:
        drop = base + plat_h + 26.0 - gz
        n = int(max(2, min(12, math.ceil(drop / 17.0))))
        # the steps run past the platform's claimed footprint, so check and claim their own strip first
        wx0, wy0 = f.world(0.0, -od / 2.0 - RIM - 18.0 - n * 34.0 - 30.0)
        wx1, wy1 = f.world(0.0, -od / 2.0 - RIM + 30.0)
        ex0, ex1 = min(wx0, wx1) - 390.0, max(wx0, wx1) + 390.0
        ey0, ey1 = min(wy0, wy1), max(wy0, wy1)
        if clear.is_clear(ex0, ex1, ey0, ey1, gz - 30.0, base + plat_h + 60.0, what="terrace entry steps"):
            for k in range(n):
                zt = base + plat_h + 26.0 - (drop / float(n)) * (k + 1) - base
                f.box("ter_step", "plinth_cap", 0.0, -od / 2.0 - RIM - 18.0 - k * 34.0, zt - 16.0, zt, 700.0, 36.0)
            clear.claim(ex0, ex1, ey0, ey1, gz - 30.0, base + plat_h + 60.0)
            bump("terrace steps")
        else:
            log("terrace entry steps skipped: blocked")
    # plunge pool on the west half: tiled floor and walls, open water, coping, one submerged step
    pw, pd = 640.0, 1050.0
    pcx, pcy = -ow / 2.0 + 640.0, 0.0
    f.box("plunge_floor", "basin_tile", pcx, pcy, dz - 130.0, dz - 110.0, pw + 40.0, pd + 40.0)
    f.box("plunge_wall", "stone_dark", pcx, pcy - pd / 2.0 - 8.0, dz - 110.0, dz + 62.0, pw + 40.0, 16.0)
    f.box("plunge_wall", "stone_dark", pcx, pcy + pd / 2.0 + 8.0, dz - 110.0, dz + 62.0, pw + 40.0, 16.0)
    f.box("plunge_wall", "stone_dark", pcx - pw / 2.0 - 8.0, pcy, dz - 110.0, dz + 62.0, 16.0, pd + 40.0)
    f.box("plunge_wall", "stone_dark", pcx + pw / 2.0 + 8.0, pcy, dz - 110.0, dz + 62.0, 16.0, pd + 40.0)
    f.box("plunge_water", "water", pcx, pcy, dz + 20.0, dz + 23.0, pw - 8.0, pd - 8.0)
    f.box("plunge_coping", "stone_light", pcx, pcy - pd / 2.0 - 22.0, dz + 62.0, dz + 74.0, pw + 96.0, 44.0)
    f.box("plunge_coping", "stone_light", pcx, pcy + pd / 2.0 + 22.0, dz + 62.0, dz + 74.0, pw + 96.0, 44.0)
    f.box("plunge_coping", "stone_light", pcx - pw / 2.0 - 22.0, pcy, dz + 62.0, dz + 74.0, 44.0, pd + 44.0)
    f.box("plunge_coping", "stone_light", pcx + pw / 2.0 + 22.0, pcy, dz + 62.0, dz + 74.0, 44.0, pd + 44.0)
    f.box("plunge_coping_top", "stone_light", pcx, pcy - pd / 2.0 - 22.0, dz + 74.0, dz + 78.0, pw + 80.0, 28.0)
    f.box("plunge_coping_top", "stone_light", pcx, pcy + pd / 2.0 + 22.0, dz + 74.0, dz + 78.0, pw + 80.0, 28.0)
    f.box("plunge_coping_top", "stone_light", pcx - pw / 2.0 - 22.0, pcy, dz + 74.0, dz + 78.0, 28.0, pd + 28.0)
    f.box("plunge_coping_top", "stone_light", pcx + pw / 2.0 + 22.0, pcy, dz + 74.0, dz + 78.0, 28.0, pd + 28.0)
    f.box("plunge_step", "basin_tile", pcx + pw / 2.0 - 73.0, pcy, dz - 62.0, dz + 18.0, 150.0, pd - 160.0)
    # pergola with a dining set on the east half, loungers facing the pool, planters round the edge
    pergola(f, rng, ow / 2.0 - 620.0, od / 2.0 - 480.0, dz, 760.0, 620.0, h=285.0)
    bistro_set(f, rng, ow / 2.0 - 620.0, od / 2.0 - 480.0, dz, umbrella=None, chairs=3)
    lounger(f, -120.0, -od / 2.0 + 380.0, dz, 90.0)
    lounger(f, 480.0, -od / 2.0 + 380.0, dz, 90.0)
    planter_bed(f, rng, 120.0, od / 2.0 - 300.0, dz, 1100.0, 150.0)
    topiary(f, -ow / 2.0 + 320.0, od / 2.0 - 320.0, dz, kind=2, size=1.0)
    topiary(f, ow / 2.0 - 350.0, -od / 2.0 + 320.0, dz, kind=0, size=1.0)
    lamp_post(f, ow / 2.0 - 260.0, od / 2.0 - 260.0, dz, h=380.0)
    lamp_post(f, -ow / 2.0 + 260.0, -od / 2.0 + 260.0, dz, h=380.0)
    string_lights(f, -ow / 2.0 + 260.0, -od / 2.0 + 260.0, dz + 300.0, ow / 2.0 - 260.0, -od / 2.0 + 260.0,
                  dz + 300.0, sag=55.0, bulbs=9)
    sign_totem(f, ow / 2.0 - 420.0, -od / 2.0 + 320.0, dz, name, yaw=0.0, face_yaw=0.0, panel_w=380.0)
    f.light("terrace_light", ow / 2.0 - 620.0, od / 2.0 - 480.0, dz + 260.0, 550.0, 1700.0)
    bump("terraces with plunge pools")
    bump("terrace pieces", b.count())
    return f


# ------------------------------------------------------------------ run
def run():
    try:
        load_materials()
    except Exception as e:
        log(f"materials failed: {e}")
        raise
    # Idempotent start: destroy only this job's own actors, nothing else.
    for a in list(ea.get_all_level_actors()):
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
    log(f"removed old {P} actors")
    survey_flat_roofs()     # read-only; Old Town's pitched slate roofs take no pools

    clear = CC.Clearance(own_prefix=P, log=log)
    rng = random.Random(366)
    blocks = DP.theme_blocks(THEME)
    log(f"Old Town blocks: {', '.join(blocks)}")
    used = set()
    b = Batch()
    pool_names = list(POOL_NAMES)
    ter_names = list(TERRACE_NAMES)
    rng.shuffle(pool_names)
    rng.shuffle(ter_names)

    n_pool, n_ter = 0, 0
    for block in blocks:
        if n_pool >= MAX_POOLS:
            break
        spot = find_spot(clear, [block], POOL_W, POOL_D, 500.0, f"courtyard pool on {block}")
        if spot is None:
            continue
        local = Batch()
        try:
            build_courtyard_pool(clear, rng, spot, pool_names[n_pool % len(pool_names)], local)
        except Exception as e:
            log(f"courtyard pool on {block} failed: {e}\n{traceback.format_exc()}")
            SKIPPED.append(f"courtyard pool on {block} (builder failed)")
            continue
        claim_rect(clear, spot["cx"], spot["cy"], POOL_W + 2 * RIM, POOL_D + 2 * RIM, 0.0,
                   spot["mn"] - 200.0, spot["mx"] + 500.0 + 400.0)
        b.merge(local)
        used.add(block)
        n_pool += 1
        log(f"courtyard pool {n_pool}/{MAX_POOLS} on {block} at ({spot['cx']:.0f}, {spot['cy']:.0f})")

    for block in blocks:
        if n_ter >= MAX_TERRACES or block in used:
            continue
        spot = find_spot(clear, [block], TER_W, TER_D, 600.0, f"plunge terrace on {block}")
        if spot is None:
            continue
        local = Batch()
        try:
            build_terrace(clear, rng, spot, ter_names[n_ter % len(ter_names)], local)
        except Exception as e:
            log(f"plunge terrace on {block} failed: {e}\n{traceback.format_exc()}")
            SKIPPED.append(f"plunge terrace on {block} (builder failed)")
            continue
        claim_rect(clear, spot["cx"], spot["cy"], TER_W + 2 * RIM, TER_D + 2 * RIM, 0.0,
                   spot["mn"] - 200.0, spot["mx"] + 600.0 + 400.0)
        b.merge(local)
        used.add(block)
        n_ter += 1
        log(f"plunge terrace {n_ter}/{MAX_TERRACES} on {block} at ({spot['cx']:.0f}, {spot['cy']:.0f})")

    if n_pool + n_ter == 0:
        log("no amenity fit: every Old Town court was blocked, steep, wet or had no ground; ending cleanly")
    b.flush()
    for key in sorted(COUNT):
        log(f"count {key}: {COUNT[key]}")
    if SKIPPED:
        log(f"skipped ({len(SKIPPED)}): " + "; ".join(SKIPPED[:20]))
    log(f"done: {n_pool} courtyard pools, {n_ter} plunge terraces in the Old Town blocks {sorted(used) or 'none'}")
    with open(os.path.splitext(__file__)[0] + ".txt", "w") as fh:
        fh.write("\n".join(LOG) + "\n")


try:
    run()
except Exception:
    log(traceback.format_exc())
    try:
        with open(os.path.splitext(__file__)[0] + ".txt", "w") as fh:
            fh.write("\n".join(LOG) + "\n")
    except Exception:  # noqa: BLE001
        pass
    raise
