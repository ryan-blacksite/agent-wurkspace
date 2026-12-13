"""par_bookshop_cafes (job 780): Bookshop cafes with reading terraces on the old town streets.

SWARM.md job table, row 780, word for word:
"| 780 | `par_bookshop_cafes` | Bookshop cafes with reading terraces on the old town streets: shelves,
armchairs in grey, a coffee counter, a terrace | `pbkcx_` | `City/Paradise/BookshopCafes` |  | open |"

The governing text (copied from RULES.md / SWARM.md Dec 11-13, kept word for word where it binds):
- RULES.md, "City build-out rules (Dec 11, jobs 24-33)": "Additions only. Never replace, move, hide or delete
  anything already built... The only actors you destroy are your own prefix's, at the start of your run."
  "Check every spot first. Import `unreal/Scripts/city_clear.py`, make one `Clearance(own_prefix=P, log=log)`
  at the start, and call `is_clear(...)` before you place each piece (or each group). If it isn't clear, skip
  it and log what was in the way. After you place something big, `claim(...)` its box. Stand things on
  `clear.ground(x, y)`, never on a guessed height." "Stay in your job's places (the "Where" line in
  `SWARM.md`)." "Scripts only, one shared checkout... Don't add big files... build from engine shapes and
  the existing materials."
- SWARM.md top (Dec 13, utopia): "We need to remember this needs to be utopia. Tons of places to hang out like
  clubs, bars, pubs, lounges rooftop views (like Athens!)... all loaded with places to hang out and enjoy the
  ambiance of that place while talking to others." So: add places to sit and talk, never tear out.
- SWARM.md, "Passes on 712-751 and paradise layer 7 (759-796, Dec 13)": add-only hangouts with the same rules
  as 739-758: own prefix and folder, `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`,
  skip and log where that finds nothing, invented names, no people, no real brands, no browns on furniture,
  never Ryan's tower, clear of every earlier job's pieces. Every RULES.md pass holds. No final pass.
- Old Town itself (SWARM.md 113, built by r2_oldtown.py, prefix otwx_): "stone and white-render three to five
  storey buildings round cobbled squares, wine bar rows with lit awnings and terraces, bistro courts with
  trees and string lights, small boutique hotels, a clock tower plaza at the district centre. Warm lit
  windows; stone, cream render, dark metal; no browns on facades." This job matches that look: pale stone,
  cream awning cloth, dark metal, brass, warm lit glass, grey armchair fabric.

What it builds (label prefix pbkcx_, folder City/Paradise/BookshopCafes; engine shapes and existing
materials only, no new assets, nothing saved):
Old Town is the eight ring-2-south blocks A-D x S7-S8 (outskirts_plan.DISTRICTS_RING2["oldtown"],
district_plan.THEMES["oldtown"], centre (-30000, -85500)), already built by r2_oldtown.py (otwx_) and
dressed by r2_oldtown_life.py (otwl_). This script finds sites at run time with city_clear.Clearance
and adds, inside those blocks only, up to three bookshop cafes (one per block):
- a dressed stone terrace pad (34 m x 22 m paving flags over a structural slab with a stone skirt, so
  nothing floats on a slope);
- a low bookshop hall at the back (stone end walls, cream back wall, full-height glass front with slim
  black mullions, deep roof slab with a lit invented-name band, glazed entry doors);
- inside: tall bookshelf runs along the back and one end wall (dark uprights and shelves, back panel,
  rows of book spines in varied heights and non-brown colours), two reading nooks (grey armchairs in
  facing pairs round a side table with a floor lamp, on a rug), and a coffee counter at the other end
  (stone front, brass foot rail, pale top, back shelf with cups, menu board, stools, pendants);
- the reading terrace in front: cafe tables with chairs under a freestanding cream awning pergola (no
  facade is ever touched), a grey armchair pair with a side table, stone planters with shrubs and
  flowers, two lantern posts with a sagging festoon-light span across the walkway, a bench, and a lit
  blade sign with the shop's invented name at the walk.
Candidates are tried in a fixed order per block (open centres first, by the block's r2_oldtown use, the
same whole-block split r2_oldtown_life.py makes). Every footprint is checked with is_clear() (kept inside
its own block), stands on clear.ground() samples (the paving top sits 2 cm above the highest sample,
with the skirt slab closing the low side), and is claimed after. A spot that is blocked, steep or has no
ground is skipped and logged; if nothing fits, the district logs that and ends cleanly.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with pbkcx_, and nothing else.
  It hides nothing (this job lists no hide-not-delete actors) and never moves, rotates, rescales,
  re-materials or edits any other job's actor.
- Materials are existing assets only, loaded before anything is destroyed, so a missing material stops
  the run with the old pbkcx_ build intact. No people, no real brands, invented names only, no browns.
- Repeated parts are instanced: one InstancedStaticMeshComponent actor per part, mesh and material.
  Real point lights are few (three per shop) and cast no shadows; bulbs, lantern glass and glow strips
  are emissive materials.

Run in the live editor (PC session only, after jobs 113 r2_oldtown and 143 r2_oldtown_life):
    py "Scripts/par_bookshop_cafes.py"
Log: par_bookshop_cafes.txt next to this script.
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

P = "pbkcx_"
FOLDER = "City/Paradise/BookshopCafes"
THEME = "oldtown"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
SG = "/Game/City/Signage/"
PL = "/Game/City/Plazas/"
PD = "/Game/Bay/ParkDetail/"
RB = "/Game/City/RealBuildings/"

# Existing materials only, first choice first. A key with no loadable path stops the run before anything is
# destroyed (RULES checklist item 8). Every path was checked against unreal/Content on this branch.
MATS = {
    "stone": [SF + "MI_SF_Stone", PL + "M_PLZ_Stone"],
    "stone_light": [SF + "MI_SF_StoneLight"],
    "pale": [SF + "MI_SF_PaleStone", PL + "M_PLZ_White"],
    "concrete": [PL + "M_PLZ_Concrete"],
    "pavers": [LX + "M_Lifex_PaverField"],
    "black": [LX + "M_Lifex_Black"],
    "dark_metal": [SF + "MI_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel"],
    "brass": [SF + "MI_SF_BrassGold"],
    "glass": [SF + "MI_SF_Glass"],
    "glass_upper": [SF + "MI_SF_GlassUpper"],
    "shelf": [SF + "MI_SF_IntDark", SF + "MI_SF_BlackStone"],
    "counter_front": [SF + "MI_SF_BlackStone"],
    "glow_warm": [SG + "M_SGN_GlowWarm"],
    "drum_glow": [SF + "MI_SF_DrumGlow"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "wire": [LX + "M_Lifex_Wire"],
    "charcoal": [SG + "M_SGN_Charcoal"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "soil": [LX + "M_Lifex_Soil"],
    "leaf": [PD + "MI_ParkX_Leaf_shrub_a"],
    "bloom": [PD + "M_ParkX_Bloom"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "book_cream": [LX + "M_Lifex_FlowerWhite"],
    "book_red": [LX + "M_Lifex_FlowerRed"],
    "book_sage": [LX + "M_Lifex_UmbSage"],
    "book_navy": [LX + "M_Lifex_UmbNavy"],
    "book_gold": [SF + "MI_SF_BrassGold"],
    "book_grey": [PL + "M_PLZ_Concrete"],
    "awning_cream": [SF + "MI_SF_AwningCream"],
    "awning_green": [SF + "MI_SF_AwningGreen"],
    "lantern": [RB + "M_RB_Lantern"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "grass": [PD + "MI_ParkX_Grass"],
}

# Invented shop names only (never a real street or business).
SHOP_NAMES = ["The Bound Page", "Chapter & Bean", "Dog-Eared Days", "The Quiet Shelf",
              "Folio & Froth", "Marginalia House"]

LOG = []
COUNT = {}
SKIPPED = []
M = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

SITE_W = 3400.0        # dressed site width (hall + terrace + planting edge)
SITE_D = 2200.0        # dressed site depth
MAX_SHOPS = 3

BLOCKS_INFO = {}       # block -> (x0, x1, y0, y1), set in run()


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
    log(f"materials: {len(M)} existing assets loaded, none created")


# ------------------------------------------------------------------ transforms and instancing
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


NO_SHADOW = ("pavers", "glow", "bulb", "lantern", "wire", "glass", "bloom", "flower", "drum")


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights that go with them.
    flush() makes one ISM actor per queue. A place builds into its own Batch, merged only if it succeeds."""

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

    def seg(self, label, mk, p0, p1, r):
        """A z-up cylinder mesh stretched from world point p0 to world point p1 (festoon wires are
        world-space segments between bulb points; never Frame.box centre/size args)."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1e-6 or r < 0.2:
            return
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self._put(label, CYL, mk, xform((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0,
                                        yaw, pitch, 0.0, r / 50.0, r / 50.0, ln / 100.0))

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
        return n


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (its front is local +x)."""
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


def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def in_block(block, x0, x1, y0, y1, keep=60.0):
    """True when the box is inside its own Old Town block, `keep` cm inside the block line (never in a
    street, a sidewalk or another district)."""
    r = BLOCKS_INFO.get(block)
    return (r is not None and x0 >= r[0] + keep and x1 <= r[1] - keep
            and y0 >= r[2] + keep and y1 <= r[3] - keep)


def sample_deck(clear, cx, cy, w, d, yaw, what, max_slope=50.0):
    """Deck top z for a w x d footprint at (cx, cy) turned yaw: 2 cm above the highest of five ground
    samples (centre + inset corners), or None (logged) when a sample has no ground or the ground varies
    by more than max_slope. The caller checks and claims the box."""
    zs = []
    for lx, ly in ((0.0, 0.0), (-w / 2.0 + 40.0, -d / 2.0 + 40.0), (w / 2.0 - 40.0, -d / 2.0 + 40.0),
                   (w / 2.0 - 40.0, d / 2.0 - 40.0), (-w / 2.0 + 40.0, d / 2.0 - 40.0)):
        x, y = rel(cx, cy, yaw, lx, ly)
        z = clear.ground(x, y)
        if z is None:
            log(f"skip {what}: no ground")
            return None
        zs.append(z)
    span = max(zs) - min(zs)
    if span > max_slope:
        log(f"skip {what}: ground varies {span:.0f} cm")
        return None
    return max(zs) + 2.0, min(zs)


def deck_box(clear, block, cx, cy, w, d, yaw, h, what, margin=0.0):
    """(deck_top, ground_low) for a checked, claimed footprint w x d x h at (cx, cy), or None (logged).
    The box starts 20 cm under the lowest sampled ground so the stone skirt slab is inside it."""
    s = sample_deck(clear, cx, cy, w, d, yaw, what)
    if s is None:
        return None
    top, low = s
    x0, x1, y0, y1 = rect_bounds(cx, cy, w, d, yaw)
    if not in_block(block, x0, x1, y0, y1):
        log(f"skip {what}: outside block {block}")
        return None
    if not clear.is_clear(x0, x1, y0, y1, low - 20.0, top + h, margin=margin, what=what):
        return None
    clear.claim(x0, x1, y0, y1, low - 20.0, top + h)
    return top, low


def laid_flags(f, w, d, mk="pavers", flag=100.0, joint=2.0):
    """Individual 1 m dressing flags over a structural slab, in frame f (origin at the footprint centre,
    oz at the flag top). Each flag overlaps the slab 0.5 cm, so no two tops share a height (no flicker);
    the visible 2 cm joint shows the slab beneath. Flags butt edge to edge in plan."""
    nx = max(1, int(round(w / flag)))
    ny = max(1, int(round(d / flag)))
    fx, fy = w / nx, d / ny
    for i in range(nx):
        for j in range(ny):
            lx = -w / 2.0 + fx * (i + 0.5)
            ly = -d / 2.0 + fy * (j + 0.5)
            f.box("flag", mk, lx, ly, -3.5, 0.5, fx - joint, fy - joint)
    bump("paving flags", nx * ny)


def dress_slab(f, w, d, low_rel):
    """The structural stone slab under the flags, reaching down past the lowest sampled ground (low_rel
    is relative to the flag top), so its stone face closes the low side. Nothing floats."""
    f.box("deck_slab", "stone", 0.0, 0.0, low_rel - 20.0, -3.0, w, d)


# ------------------------------------------------------------------ small pieces (in a Frame, z from oz)
BOOK_KEYS = ("book_cream", "book_red", "book_sage", "book_navy", "book_gold", "book_grey", "charcoal")


def shelf_run(f, rng, lx, ly, z0, length, yaw=0.0, tag=""):
    """A tall bookshelf run facing local +x of its turn: dark uprights, back panel, five shelves, and
    rows of book spines in varied heights and non-brown colours. Books sit on (0.5 cm into) each shelf."""
    sf = f.sub(lx, ly, yaw, z0)
    H, DEPTH = 250.0, 34.0
    nsec = max(2, int(length / 130.0))
    sec = length / nsec
    for s in range(nsec + 1):
        x = -length / 2.0 + s * sec
        sf.box("shelf_upright", "shelf", x, 0.0, -2.0, H, 5.0, DEPTH)
        sf.box("shelf_upright_cap", "brass", x, 0.0, H, H + 6.0, 7.0, DEPTH + 2.0)
    sf.box("shelf_plinth", "shelf", 0.0, 0.0, -2.0, 12.0, length, DEPTH + 4.0)
    sf.box("shelf_back", "shelf", 0.0, -DEPTH / 2.0 + 2.0, 12.0, H, length, 3.0)
    sf.box("shelf_cornice", "brass", 0.0, 0.0, H + 6.0, H + 12.0, length + 4.0, DEPTH + 6.0)
    levels = [14.0, 62.0, 110.0, 158.0, 206.0]
    for lv in levels:
        sf.box("shelf_board", "shelf", 0.0, 0.0, lv - 3.0, lv, length, DEPTH - 4.0)
    # a warm glow strip under each shelf board above the lowest (the plinth fills that gap),
    # touching the board's underside so nothing floats
    for lv in levels[1:]:
        sf.box("shelf_strip", "drum_glow", 0.0, 0.0, lv - 5.0, lv - 3.0, length - 20.0, DEPTH - 10.0)
    for s in range(nsec):
        x0 = -length / 2.0 + s * sec + 6.0
        for lv in levels:
            x = x0 + rng.uniform(0.0, 4.0)
            while x < x0 + sec - 14.0:
                bw = rng.uniform(3.5, 6.5)
                bh = rng.uniform(20.0, 32.0)
                lean = rng.choice((0.0, 0.0, 0.0, 6.0))
                sf.box("book", rng.choice(BOOK_KEYS), x + bw / 2.0, 1.0, lv, lv + bh, bw,
                       DEPTH - 12.0, pitch=lean)
                x += bw + rng.uniform(0.2, 1.6)
                if rng.random() < 0.06:  # an occasional gap, so runs never read as a solid bar
                    x += rng.uniform(4.0, 10.0)
    bump("shelf runs")


def armchair(f, lx, ly, z0, yaw=0.0, cushion="concrete"):
    """A grey reading armchair facing +x of its frame: charcoal body, light grey cushions, dark legs
    running into the seat, a tilted back with a brass stud row. No browns."""
    cf = f.sub(lx, ly, yaw, z0)
    for dx, dy in ((-30.0, -28.0), (-30.0, 28.0), (30.0, -28.0), (30.0, 28.0)):
        cf.box("arm_leg", "black", dx, dy, -2.0, 14.0, 4.0, 4.0)
    cf.box("arm_seat", "charcoal", 0.0, 0.0, 14.0, 34.0, 78.0, 74.0)
    cf.box("arm_cushion", cushion, 0.0, 2.0, 34.0, 44.0, 64.0, 60.0)
    cf.box("arm_back", "charcoal", -36.0, 0.0, 34.0, 104.0, 14.0, 74.0, pitch=-8.0)
    cf.box("arm_back_pad", cushion, -29.0, 0.0, 44.0, 96.0, 9.0, 58.0, pitch=-8.0)
    for sy in (-1.0, 1.0):
        cf.box("arm_side", "charcoal", 2.0, sy * 40.0, 14.0, 62.0, 70.0, 12.0)
        cf.box("arm_side_top", cushion, 2.0, sy * 40.0, 62.0, 68.0, 72.0, 14.0)
    for i in range(5):
        cf.ell("arm_stud", "brass", -43.5, -24.0 + i * 12.0, 96.0, 1.6, 1.6, 1.6)
    bump("armchairs")


def side_table(f, lx, ly, z0, rng):
    """A small round side table: dark pedestal, pale stone top, a book stack and a cup on top."""
    tf = f.sub(lx, ly, 0.0, z0)
    tf.cyl("st_foot", "black", 0.0, 0.0, -2.0, 2.0, 24.0)
    tf.cyl("st_stem", "black", 0.0, 0.0, 2.0, 52.0, 3.0)
    tf.cyl("st_top", "pale", 0.0, 0.0, 52.0, 57.0, 30.0)
    tf.cyl("st_rim", "brass", 0.0, 0.0, 50.5, 53.0, 31.0)
    tf.box("st_book1", rng.choice(BOOK_KEYS), -6.0, 4.0, 57.0, 60.5, 22.0, 16.0, yaw=rng.uniform(-12.0, 12.0))
    tf.box("st_book2", rng.choice(BOOK_KEYS), -6.0, 4.0, 60.5, 63.5, 18.0, 13.0, yaw=rng.uniform(-12.0, 12.0))
    tf.cyl("st_cup", "book_cream", 14.0, -10.0, 57.0, 64.0, 3.5)
    bump("side tables")


def floor_lamp(f, lx, ly, z0):
    """A floor lamp: dark base and stem, glowing drum shade, warm bulb inside."""
    f.cyl("fl_base", "black", lx, ly, z0 - 2.0, z0 + 3.0, 16.0)
    f.cyl("fl_stem", "dark_metal", lx, ly, z0 + 3.0, z0 + 150.0, 2.2)
    f.cyl("fl_shade", "drum_glow", lx, ly, z0 + 148.0, z0 + 176.0, 20.0)
    f.cyl("fl_cap", "black", lx, ly, z0 + 176.0, z0 + 180.0, 20.5)
    f.ell("fl_bulb", "bulb_warm", lx, ly, z0 + 160.0, 4.0, 4.0, 6.0)
    bump("floor lamps")


def reading_nook(f, rng, lx, ly, z0, yaw=0.0):
    """Two grey armchairs facing each other across a side table, a floor lamp behind, on a rug."""
    nf = f.sub(lx, ly, yaw, 0.0)
    nf.box("nook_rug", "charcoal", 0.0, 0.0, z0 - 0.5, z0 + 1.0, 300.0, 220.0)
    nf.box("nook_rug_trim", "brass", 0.0, 0.0, z0 + 1.0, z0 + 2.0, 304.0, 8.0)
    nf.box("nook_rug_trim", "brass", 0.0, 0.0, z0 + 1.0, z0 + 2.0, 8.0, 224.0)
    armchair(nf, -75.0, 0.0, z0 + 2.0, yaw=90.0)
    armchair(nf, 75.0, 0.0, z0 + 2.0, yaw=-90.0)
    side_table(nf, 0.0, 0.0, z0 + 2.0, rng)
    floor_lamp(nf, -120.0, -80.0, z0 + 2.0)
    bump("reading nooks")


def coffee_counter(f, rng, lx, ly, z0, yaw=0.0, tag=""):
    """The coffee counter: dark stone front with brass trim, pale top, back shelf with cups, menu
    board, three stools, two pendants. Faces local +x of its turn (stools on the +x side)."""
    cf = f.sub(lx, ly, yaw, z0)
    W = 520.0
    cf.box("cc_front", "counter_front", 0.0, 0.0, -2.0, 104.0, W, 56.0)
    cf.box("cc_panel", "black", 0.0, 28.5, 14.0, 92.0, W - 40.0, 2.0)
    cf.box("cc_trim", "brass", 0.0, 28.5, 88.0, 92.0, W - 40.0, 2.5)
    cf.box("cc_top", "pale", 0.0, 0.0, 104.0, 110.0, W + 20.0, 84.0)
    cf.box("cc_rail", "brass", 0.0, 44.0, 20.0, 26.0, W - 20.0, 4.0)
    # back bar: shelf wall with cups and glasses, menu board above
    cf.box("cc_back", "shelf", 0.0, -150.0, -2.0, 250.0, W, 24.0)
    for lv in (90.0, 160.0):
        cf.box("cc_shelf", "shelf", 0.0, -134.0, lv - 3.0, lv, W - 60.0, 18.0)
        cf.box("cc_shelf_light", "drum_glow", 0.0, -128.0, lv + 24.0, lv + 26.0, W - 70.0, 1.2)
        for i in range(10):
            bx = -W / 2.0 + 50.0 + i * ((W - 100.0) / 9.0)
            if rng.random() < 0.55:
                cf.cyl("cc_cup", rng.choice(("book_cream", "book_red", "book_grey")), bx, -134.0,
                       lv, lv + 9.0, 3.6)
            else:
                cf.cyl("cc_glass", "glass", bx, -134.0, lv, lv + 14.0, 3.0)
    cf.box("cc_menu", "black", 0.0, -137.0, 190.0, 244.0, 300.0, 2.0)
    cf.box("cc_menu_edge", "brass", 0.0, -137.0, 186.0, 190.0, 304.0, 2.5)
    cf.text(f"cc_menu_text_{tag}", "COFFEE  TEA  CAKE", 0.0, -135.5, 217.0, 9.0, (255, 226, 186), yaw=0.0)
    # stools and cups on the counter
    for i in range(3):
        sx = -160.0 + i * 160.0
        cf.cyl("cc_stool", "charcoal", sx, 120.0, 58.0, 64.0, 17.0)
        cf.cyl("cc_stool_stem", "black", sx, 120.0, -2.0, 58.0, 2.6)
        cf.cyl("cc_stool_foot", "brass", sx, 120.0, 12.0, 15.0, 14.0)
    for gx in (-120.0, 40.0, 180.0):
        cf.cyl("cc_cup_top", "book_cream", gx, 10.0, 110.0, 117.0, 3.5)
    for sx in (-130.0, 130.0):
        cf.cyl("cc_cord", "black", sx, 0.0, 280.0, 364.0, 1.2)  # shade top to 4 cm into the roof: never floating
        cf.cyl("cc_shade", "brass", sx, 0.0, 256.0, 282.0, 22.0)
        cf.ell("cc_bulb", "bulb_warm", sx, 0.0, 252.0, 4.0, 4.0, 6.0)
    bump("coffee counters")


def bistro_chair(ff):
    """A bistro chair facing +x of its frame: seat, back, back rail and four legs into the seat."""
    ff.box("ch_seat", "black", 0.0, 0.0, 43.0, 46.0, 42.0, 40.0)
    ff.box("ch_back", "black", -19.0, 0.0, 46.0, 88.0, 3.0, 38.0)
    ff.box("ch_back_rail", "brass", -21.5, 0.0, 84.0, 88.0, 2.0, 38.0)
    for dx, dy in ((-17.0, -16.0), (-17.0, 16.0), (17.0, -16.0), (17.0, 16.0)):
        ff.box("ch_leg", "black", dx, dy, 0.0, 43.5, 2.5, 2.5)  # 0.5 into the seat: never floating


def cafe_table(ff, rng, chairs=2):
    """A round terrace table with chairs facing it, a plate and a bottle on the pale stone top."""
    ff.cyl("ct_top", "pale", 0.0, 0.0, 69.5, 73.5, 38.0)
    ff.cyl("ct_edge", "brass", 0.0, 0.0, 68.0, 70.0, 40.0)
    ff.cyl("ct_stem", "black", 0.0, 0.0, 2.0, 68.0, 3.0)
    ff.cyl("ct_foot", "black", 0.0, 0.0, 0.0, 2.0, 22.0)
    ff.cyl("ct_candle", "bulb_amber", 10.0, 8.0, 73.0, 77.0, 2.2)
    ff.cyl("ct_plate", "pale", -12.0, 14.0, 73.0, 75.0, 11.0)   # 0.5 into the top: sits on it
    ff.cyl("ct_bottle", "glass", 16.0, -14.0, 73.0, 97.0, 4.0)  # foot buried 0.5 in the top
    for k in range(chairs):
        a = k * 360.0 / chairs + rng.uniform(-14.0, 14.0)
        cf = ff.sub(*rel(0.0, 0.0, a, 64.0, 0.0), yaw=a + 180.0)   # each chair faces the table
        bistro_chair(cf)
    bump("cafe tables")


def planter_box(f, rng, lx, ly, z0, yaw=0.0, width=170.0):
    """A stone planter: body, lip overlapping it 0.5 cm, soil below the lip top, clipped leaves and blooms."""
    pf = f.sub(lx, ly, yaw, z0)
    pf.box("fb_body", "planter", 0.0, 0.0, -2.0, 40.0, 40.0, width)
    pf.box("fb_lip", "pale", 0.0, 0.0, 39.5, 46.0, 46.0, width + 8.0)  # 0.5 into the body
    pf.box("fb_soil", "soil", 0.0, 0.0, 42.0, 45.5, 32.0, width - 12.0)  # 0.5 below the lip top
    n = max(2, int(width / 30.0))
    for i in range(n):
        u = -width / 2.0 + 15.0 + (width - 30.0) * i / (n - 1)
        zz = 48.0 + rng.uniform(0.0, 8.0)
        pf.ell("fb_leaf", "leaf", rng.uniform(-5.0, 5.0), u, zz, 15.0, 15.0, 11.0)
        if i % 2 == 0:
            pf.ell("fb_flower", "flower_red" if (i // 2) % 2 else "flower_white", 0.0, u, zz + 6.0,
                   7.0, 7.0, 6.0)
    bump("planters")


def bench(f, lx, ly, yaw):
    """A street bench facing local -x of its turn (its back slats stand at local +x): dark-metal slats
    (no browns) on two end frames."""
    bf = f.sub(lx, ly, yaw)
    for k in range(3):
        bf.box("bench_slat", "dark_metal", -18.0 + k * 14.0, 0.0, 42.0, 46.0, 11.0, 180.0)
    for k in range(2):
        bf.box("bench_backslat", "dark_metal", 22.0 + k * 2.0, 0.0, 58.0 + k * 16.0, 68.0 + k * 16.0, 3.0, 180.0)
    for sy in (-80.0, 80.0):
        bf.box("bench_frame", "black", 0.0, sy, 0.0, 46.0, 46.0, 6.0)
        bf.box("bench_frame", "black", 24.0, sy, 46.0, 86.0, 5.0, 6.0)
    bump("benches")


def lantern_post(f, lx, ly, h=300.0):
    """A classic black lantern post: stepped base, pole, brass collar, glazed lantern in a metal frame,
    cap and finial, with a hanging flower basket. Returns the lantern top (local x, y, z above f.oz)."""
    f.cyl("lamp_base", "black", lx, ly, -2.0, 40.0, 16.0)
    f.cyl("lamp_base", "black", lx, ly, 40.0, 60.0, 11.0)
    f.cyl("lamp_pole", "black", lx, ly, 58.0, h - 50.0, 6.0)
    f.cyl("lamp_collar", "brass", lx, ly, h - 52.0, h - 44.0, 8.0)
    f.box("lamp_lantern", "lantern", lx, ly, h - 42.0, h + 14.0, 26.0, 26.0)
    f.box("lamp_frame", "black", lx, ly, h - 46.0, h - 42.0, 32.0, 32.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box("lamp_frame", "black", lx + sx * 13.5, ly + sy * 13.5, h - 44.0, h + 16.0, 3.0, 3.0)
    f.box("lamp_frame", "black", lx, ly, h + 14.0, h + 18.0, 31.0, 31.0)
    f.cone("lamp_cap", "black", lx, ly, h + 16.0, h + 46.0, 26.0)
    f.cyl("lamp_finial", "brass", lx, ly, h + 42.0, h + 52.0, 4.0)
    f.cyl("basket_cord", "wire", lx + 20.0, ly, h - 46.0, h - 20.0, 0.6)
    f.cyl("basket_pot", "planter", lx + 20.0, ly, h - 72.0, h - 46.0, 13.0)
    f.ell("basket_leaf", "leaf", lx + 20.0, ly, h - 38.0, 15.0, 15.0, 10.0)
    f.ell("basket_flower", "flower_red", lx + 20.0, ly, h - 34.0, 7.0, 7.0, 6.0)
    bump("lantern posts")
    return lx, ly, h + 10.0


def festoon_span(f, p0, p1, sag=45.0, step=230.0):
    """A sagging wire with warm bulbs between two frame-local points (x, y, z above f.oz). The wire is a
    world-space cylinder between bulb points; holders and bulbs are placed in world space too, so the
    span is right whatever the frame's yaw is."""
    p0w = f.world(p0[0], p0[1])
    p1w = f.world(p1[0], p1[1])
    z0, z1 = f.oz + p0[2], f.oz + p1[2]
    ln = math.hypot(p1w[0] - p0w[0], p1w[1] - p0w[1])
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((p0w[0] + (p1w[0] - p0w[0]) * t, p0w[1] + (p1w[1] - p0w[1]) * t,
                    z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        f.b.seg("fst_wire", "wire", a, c, 0.5)  # a real 1 cm cable next to the bulbs
    for i, p in enumerate(pts[1:-1]):
        f.b.cyl("fst_holder", "black", p[0], p[1], p[2] - 1.45, 2.5, 1.6)  # runs into the wire: never floating
        f.b.ell("fst_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 9.0, 4.0, 4.0, 5.5)
    bump("festoon spans")


def awning_pergola(f, rng, cx, cy, length, mk):
    """A freestanding awning over the terrace tables: four dark posts reaching into a flat cloth roof,
    a scalloped valance and warm bulbs under its front edge. Freestanding, so no facade is ever touched."""
    for sx in (-1.0, 1.0):
        for py in (30.0, 240.0):
            x = cx + sx * (length / 2.0 - 20.0)
            f.cyl("perg_post", "dark_metal", x, cy + py, -2.0, 252.0, 5.0)   # top 2 cm into the roof
            f.cyl("perg_foot", "black", x, cy + py, -3.0, 5.0, 10.0)
            f.cyl("perg_collar", "brass", x, cy + py, 240.0, 250.0, 8.0)
    y_mid = cy + 135.0
    f.boxc("perg_roof", mk, cx, y_mid, 251.25, length + 60.0, 280.0, 2.5)
    f.box("perg_ridge", "dark_metal", cx, cy + 240.0, 251.5, 257.5, length + 40.0, 8.0)
    y_edge = cy + 12.0
    f.box("perg_valance", mk, cx, y_edge, 224.0, 252.0, length + 40.0, 2.5)
    n = max(4, int(length / 55.0))
    for i in range(n):
        x = cx - length / 2.0 + 25.0 + (length - 50.0) * i / (n - 1)
        f.ell("perg_scallop", mk, x, y_edge, 220.0, 24.0, 1.5, 12.0)
        f.cyl("perg_holder", "black", x, y_edge + 5.0, 211.0, 226.0, 0.8)  # foot 2 cm into the bulb
        f.ell("perg_bulb", "bulb_warm" if i % 2 else "bulb_amber", x, y_edge + 5.0, 209.0, 3.2, 3.2, 4.0)
    bump("awning pergolas")


# ------------------------------------------------------------------ the shop
HALL_W, HALL_D, HALL_H = 2000.0, 1000.0, 360.0


def hall(b, hx, hy, pz, yaw, shop_name, rng, tag):
    """The low bookshop hall at the back of the site: stone end walls, cream back wall, glass front
    with slim black mullions, deep roof slab with a lit name band, glazed entry doors, and inside:
    shelf runs, reading nooks, and the coffee counter."""
    f = Frame(b, hx, hy, pz, yaw)
    W, D, H = HALL_W, HALL_D, HALL_H
    f.box("hall_floor", "stone", 0.0, 0.0, -6.0, 0.5, W + 120.0, D + 120.0)
    f.box("hall_floor_in", "pale", 0.0, 0.0, 0.5, 4.5, W, D)
    f.box("hall_roof", "concrete", 0.0, 0.0, H, H + 36.0, W + 160.0, D + 160.0)
    f.box("hall_roof_edge", "black", 0.0, 0.0, H - 26.0, H, W + 164.0, D + 164.0)
    f.box("hall_fascia", "black", 0.0, D / 2.0 + 76.0, H - 78.0, H - 26.0, W - 200.0, 6.0)
    f.box("hall_band", "glow_warm", 0.0, D / 2.0 + 79.5, H - 70.0, H - 34.0, W - 280.0, 1.5)
    f.text(f"hall_name_{tag}", shop_name, 0.0, D / 2.0 + 82.0, H - 52.0, 20.0, (66, 40, 14), yaw=90.0)
    # stone end walls; cream back wall; glass front with slim black mullions
    for sx in (-1.0, 1.0):
        f.box("hall_end", "stone", sx * (W / 2.0 - 30.0), 0.0, 4.0, H - 26.0, 60.0, D)
        f.box("hall_end_cap", "brass", sx * (W / 2.0 - 30.0), 0.0, H - 40.0, H - 26.0, 64.0, D + 4.0)
    f.box("hall_back", "pale", 0.0, -D / 2.0 + 30.0, 4.0, H - 26.0, W - 120.0, 60.0)
    f.box("hall_glass", "glass", 0.0, D / 2.0 - 4.0, 4.0, H - 26.0, W - 120.0, 3.0)
    f.box("hall_sill", "black", 0.0, D / 2.0 - 4.0, 4.0, 22.0, W - 120.0, 8.0)
    f.box("hall_head", "black", 0.0, D / 2.0 - 4.0, H - 44.0, H - 26.0, W - 120.0, 8.0)
    f.box("hall_glow", "drum_glow", 0.0, D / 2.0 - 40.0, 40.0, 280.0, W - 200.0, 1.5)
    n = 9
    for i in range(n + 1):
        mx = -W / 2.0 + 60.0 + i * ((W - 120.0) / n)
        f.box("hall_mull", "black", mx, D / 2.0 - 4.0, 22.0, H - 44.0, 10.0, 8.0)
    # entry doors centred on the front glass, set proud so no face is coplanar
    f.box("hall_door_l", "glass_upper", -90.0, D / 2.0 - 1.5, 4.0, 290.0, 84.0, 3.0)
    f.box("hall_door_r", "glass_upper", 90.0, D / 2.0 - 1.5, 4.0, 290.0, 84.0, 3.0)
    f.box("hall_door_frame", "brass", 0.0, D / 2.0 - 1.5, 4.0, 296.0, 8.0, 8.0)
    for dx in (-180.0, 180.0):
        f.box("hall_pull", "brass", dx, D / 2.0 + 4.0, 120.0, 220.0, 4.0, 4.0)
    # inside: shelf runs along the back wall and the west end, nooks in the middle, counter east
    bf = f.sub(0.0, -D / 2.0 + 105.0, 0.0, 4.5)
    shelf_run(bf, rng, -150.0, 0.0, 0.0, 1200.0, yaw=0.0, tag=tag)
    wf = f.sub(-W / 2.0 + 105.0, -50.0, 90.0, 4.5)
    shelf_run(wf, rng, 0.0, 0.0, 0.0, 700.0, yaw=0.0, tag=tag + "w")
    reading_nook(f, rng, -420.0, 120.0, 4.5, yaw=90.0)
    reading_nook(f, 60.0, 140.0, 4.5, yaw=90.0)
    coffee_counter(f, rng, 640.0, -160.0, 4.5, yaw=-90.0, tag=tag)
    f.light(f"shop_light_hall_{tag}", 0.0, 130.0, 300.0, 220.0, 950.0, (255, 195, 130))
    f.light(f"shop_light_counter_{tag}", 640.0, -160.0, 300.0, 180.0, 700.0, (255, 200, 140))
    bump("halls")


def terrace(b, tx, ty, pz, yaw, shop_name, rng, tag):
    """The reading terrace in front of the hall: tables under an awning pergola, a grey armchair pair,
    planters, lantern posts with a festoon span, a bench, and the blade sign."""
    f = Frame(b, tx, ty, pz, yaw)
    # the stone starts 2 cm past the hall floor's front edge: butted, never coplanar
    f.box("ter_stone", "pale", 0.0, 0.0, -2.0, 0.5, 3000.0, 820.0)
    awning_mk = rng.choice(("awning_cream", "awning_green"))
    awning_pergola(f, rng, -500.0, -250.0, 1400.0, awning_mk)
    for lx in (-900.0, -500.0, -100.0):
        tf = f.sub(lx, -115.0, rng.choice((0.0, 90.0)))
        cafe_table(tf, rng, chairs=2)
    armchair(f, 700.0, -150.0, 0.5, yaw=90.0)
    armchair(f, 700.0, 50.0, 0.5, yaw=-90.0)
    side_table(f, 700.0, -50.0, 0.5, rng)
    floor_lamp(f, 850.0, 150.0, 0.5)
    for px, py in ((-1400.0, -380.0), (1400.0, -380.0), (-1400.0, 380.0), (1400.0, 380.0)):
        planter_box(f, rng, px, py, 0.5, yaw=90.0 if px < 0 else -90.0, width=170.0)
    tops = []
    for lx in (-1250.0, 1250.0):
        t = lantern_post(f, lx, 330.0, h=300.0)
        tops.append(t)
    festoon_span(f, tops[0], tops[1], sag=60.0)
    bench(f, 200.0, 360.0, -90.0)
    # blade sign on two posts beside the terrace, facing the street
    bf = f.sub(-1450.0, 200.0)
    for sy in (-110.0, 110.0):
        bf.box("blade_post", "black", 0.0, sy, -2.0, 250.0, 10.0, 10.0)
    bf.box("blade_board", "black", 0.0, 0.0, 240.0, 320.0, 10.0, 260.0)
    bf.box("blade_face", "glow_warm", 5.5, 0.0, 248.0, 312.0, 1.0, 246.0)
    bf.text(f"blade_name_{tag}", shop_name, 7.5, 0.0, 280.0, 13.0, (60, 38, 14), yaw=0.0)
    f.light(f"shop_light_ter_{tag}", 0.0, 100.0, 320.0, 200.0, 1100.0, (255, 195, 130))
    bump("terraces")


def build_shop(b, cx, cy, pz, yaw, shop_name, rng, tag):
    """The whole bookshop cafe on its pad frame (centre cx, cy, pad top pz, turned yaw)."""
    f = Frame(b, cx, cy, pz, yaw)
    hx, hy = f.world(0.0, -450.0)
    hall(b, hx, hy, pz, yaw, shop_name, rng, tag)
    tx, ty = f.world(0.0, 522.0)
    terrace(b, tx, ty, pz, yaw, shop_name, rng, tag)
    # lawn edging and planting round the pad (2 cm inside the site edge, clear of the hall and terrace)
    for px, py in ((-1580.0, 950.0), (1580.0, 950.0), (-1580.0, -950.0), (1580.0, -950.0)):
        planter_box(f, rng, px, py, 0.0, width=170.0)


def pad(b, cx, cy, gz, hw, hd):
    """The shop's ground: a grass apron with a paved pad and a kerb ring. Returns the pad top."""
    x0, x1, y0, y1 = cx - hw, cx + hw, cy - hd, cy + hd
    gx, gd = hw + 300.0, hd + 300.0                      # grass apron past the kerb
    b.box("grass_soil", "soil", cx, cy, gz - 40.0, gz + 6.0, 2 * gx, 2 * gd)
    b.box("grass_top", "grass", cx, cy, gz + 6.0, gz + 12.0, 2 * gx, 2 * gd)
    b.box("pad_body", "soil", cx, cy, gz - 40.0, gz + 10.0, 2 * hw, 2 * hd)
    b.box("pad_top", "pavers", cx, cy, gz + 10.0, gz + 16.0, 2 * hw, 2 * hd)
    b.box("kerb_n", "kerb", cx, y1 - 15.0, gz - 40.0, gz + 41.0, 2 * hw, 30.0)
    b.box("kerb_s", "kerb", cx, y0 + 15.0, gz - 40.0, gz + 41.0, 2 * hw, 30.0)
    b.box("kerb_e", "kerb", x1 - 15.0, cy, gz - 40.0, gz + 41.0, 30.0, 2 * hd)
    b.box("kerb_w", "kerb", x0 + 15.0, cy, gz - 40.0, gz + 41.0, 30.0, 2 * hd)
    return gz + 16.0


def try_site(b, clear, block, shop_name, rng, tag):
    """Try candidate site centres in the block for the bookshop cafe. Returns the centre or None."""
    x0, x1, y0, y1 = OP.block(block)
    cx0, cy0 = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    for lx, ly, yw in ((0.0, 0.0, 0.0), (-1200.0, 0.0, 90.0), (1200.0, 0.0, 90.0),
                       (0.0, -800.0, 0.0), (0.0, 800.0, 0.0)):
        cx, cy = cx0 + lx, cy0 + ly
        r = deck_box(clear, block, cx, cy, SITE_W if yw == 0.0 else SITE_D,
                     SITE_D if yw == 0.0 else SITE_W, yw, 550.0,
                     f"bookshop {block} ({shop_name})", margin=10.0)
        if r is None:
            continue
        top, low = r
        shop_b = Batch()
        snap = dict(COUNT)
        try:
            pz = pad(shop_b, cx, cy, top - 2.0, hw, hd)
            build_shop(shop_b, cx, cy, pz, yw, shop_name, rng, tag)
        except Exception as e:  # noqa: BLE001
            COUNT.clear()
            COUNT.update(snap)
            log(f"shop FAILED on {block}, nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
            return None
        b.merge(shop_b)  # deck_box already checked and claimed the footprint
        log(f"built '{shop_name}' on {block} at ({cx:.0f}, {cy:.0f}) yaw {yw:.0f} (pad {pz:.0f})")
        return (cx, cy)
    return None


# ------------------------------------------------------------------ blocks
def block_centre(block):
    x0, x1, y0, y1 = OP.block(block)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


def oldtown_uses(blocks, centre):
    """The same whole-block use split r2_oldtown.py makes (same seeds), so this script knows which
    block is a court, a square or a park. Mirrors r2_oldtown_life.oldtown_uses."""
    mix = DP.THEMES[THEME]
    n = len(blocks)
    exact = {k: v * n for k, v in mix.items() if v > 0}
    counts = {k: max(1, int(math.floor(x))) for k, x in exact.items()}
    while sum(counts.values()) > n:
        k = max((k for k in counts if counts[k] > 1), key=lambda k: counts[k] - exact[k])
        counts[k] -= 1
    while sum(counts.values()) < n:
        k = max(counts, key=lambda k: exact[k] - counts[k])
        counts[k] += 1
    uses = []
    for k in mix:
        uses += [k] * counts.get(k, 0)
    random.Random(OP.seed(THEME + "-uses")).shuffle(uses)
    out = dict(zip(sorted(blocks, key=OP.seed), uses))
    clock = min(blocks, key=lambda bl: math.hypot(block_centre(bl)[0] - centre[0],
                                                  block_centre(bl)[1] - centre[1]))
    if "clock_tower" in out.values() and out.get(clock) != "clock_tower":
        other = next(bl for bl in out if out[bl] == "clock_tower")
        out[clock], out[other] = out[other], out[clock]
    return out


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run intact
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")
    clear = CC.Clearance(own_prefix=P, log=log)
    blocks = DP.theme_blocks(THEME)
    for bl in blocks:
        BLOCKS_INFO[bl] = OP.block(bl)
    bounds = (min(r[0] for r in BLOCKS_INFO.values()), max(r[1] for r in BLOCKS_INFO.values()),
              min(r[2] for r in BLOCKS_INFO.values()), max(r[3] for r in BLOCKS_INFO.values()))
    log(f"Old Town blocks {sorted(blocks)}; district bounds {bounds}")
    uses = oldtown_uses(blocks, DP.DISTRICTS[THEME]["centre"])
    log("uses: " + ", ".join(f"{bl}={uses[bl]}" for bl in sorted(blocks, key=OP.seed)))
    batch = Batch()
    names = list(SHOP_NAMES)
    random.Random(OP.seed(P + "names")).shuffle(names)
    built = []                  # (block, name, cx, cy)
    # open blocks first (courts and squares take shopfronts best), clock tower plaza last
    order = sorted(blocks, key=lambda bl: (uses[bl] == "clock_tower", OP.seed(bl), bl))
    for block in order:
        if len(built) >= MAX_SHOPS:
            break
        if uses[block] == "clock_tower":
            log(f"{block} (clock_tower): skipped, the tower plaza stays clear")
            continue
        rng = random.Random(OP.seed(P + block))
        name = names[len(built) % len(names)]
        local = Batch()
        try:
            at = try_site(local, clear, block, name, rng, f"s{len(built)}")
        except Exception as e:  # noqa: BLE001
            log(f"FAILED site hunt on {block}, nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
            SKIPPED.append(f"shop {block} (error)")
            continue
        if at is not None:
            batch.merge(local)
            built.append((block, name, at[0], at[1]))
        else:
            SKIPPED.append(f"{block} (nothing fitted)")
            log(f"{block} ({uses[block]}): no clear room for a bookshop cafe")
    batch.flush()
    log(f"shops built: {len(built)}/{MAX_SHOPS} " +
        (", ".join(f"'{n}' on {b}" for b, n, _, _ in built) or "none"))
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())) or "nothing"))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    if not built:
        log("Old Town has no clear room for bookshop cafes right now; nothing built.")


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
