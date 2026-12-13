"""par_cobble_bistros (job 698): Cobbled bistro lanes in Old Town (office swarm, paradise layer).

SWARM.md job table, row 698, word for word:
"| 698 | `par_cobble_bistros` | Cobbled bistro lanes in Old Town: narrow lanes with cafe tables, flower boxes
on windows, lanterns, awnings, a small fountain square | `pcblx_` | `City/Paradise/CobbleBistros` |  | open |"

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
- SWARM.md, "Outside cleanup" (jobs 42-53) look: "whites, greys, glass, brushed and dark metal, no browns,
  real proportions, invented names."
- SWARM.md, "Wave 2 (Ryan, Dec 12 night): jobs 80-111" layer rules: additions only, never save, destroy only
  your own prefix, `Clearance(own_prefix=...)`, no people, no real brands, bug and cleanup passes.
- Old Town itself (SWARM.md 113, built by r2_oldtown.py, prefix otwx_): "stone and white-render three to five
  storey buildings round cobbled squares, wine bar rows with lit awnings and terraces, bistro courts with
  trees and string lights, small boutique hotels, a clock tower plaza at the district centre. Warm lit
  windows; stone, cream render, dark metal; no browns on facades." This job matches that look exactly:
  pale stone cobbles, cream/red/green awning cloth, dark metal, brass, warm lantern light, flower colour.

What it builds (label prefix pcblx_, folder City/Paradise/CobbleBistros; engine shapes and existing
materials only, no new assets, nothing saved):
Old Town is the eight ring-2-south blocks A-D x S7-S8 (outskirts_plan.DISTRICTS_RING2["oldtown"],
district_plan.THEMES["oldtown"], centre (-30000, -85500)), already built by r2_oldtown.py (otwx_) and
dressed by r2_oldtown_life.py (otwl_). This script finds lanes at run time with city_clear.Clearance and
adds, inside those blocks only:
- narrow cobbled bistro lanes (5.2 m wide dressed paving, 18 m long): a stone slab under individual
  1 m cobble flags with tight joints, cafe tables with chairs along one edge under a freestanding awning
  pergola (so no facade is touched), a clear walking strip down the other edge, stone flower boxes with
  leaves and blooms along the table edge and hanging baskets on the lantern posts, two lantern posts with
  sagging festoon-light spans across the lane, a bench, and a lit invented lane-name sign at the head.
- one small fountain square (14 m x 14 m dressed paving): an octagonal stone fountain (segmented basin
  wall, water surface, pedestal and bowl, jet nozzles), benches and lanterns round it, festoon posts
  ringing it, and cafe tables at the corners.
Candidates are tried in a fixed order per block (courts and open centres first, by the block's
r2_oldtown use, the same whole-block split r2_oldtown_life.py makes), at most two lanes per block and
fourteen lanes district-wide, plus one fountain square on the first block that fits. Every footprint is
checked with is_clear() (and kept inside its own block), stands on clear.ground() samples (the paving
top sits 2 cm above the highest sample, with a stone skirt slab closing the low side), and is claimed
after. A spot that is blocked, steep, wet or has no ground is skipped and logged; if nothing fits, the
district logs that and ends cleanly.

Rules this script keeps (mirroring r2_oldtown_life.py):
- Additions only. At the start it destroys only actors whose label starts with pcblx_, and nothing else.
  It hides nothing (this job lists no hide-not-delete actors) and never moves, rotates, rescales,
  re-materials or edits any other job's actor.
- Materials are existing assets only, loaded before anything is destroyed, so a missing material stops
  the run with the old pcblx_ build intact. No people, no real brands, invented names only, no browns.
- Repeated parts are instanced: one InstancedStaticMeshComponent actor per part, mesh and material.
  Real point lights are few (two per lane, one at the fountain) and cast no shadows; bulbs, lantern
  glass and glow strips are emissive materials.

Run in the live editor (PC session only, after jobs 113 r2_oldtown and 143 r2_oldtown_life):
    py "Scripts/par_cobble_bistros.py"
Log: par_cobble_bistros.txt next to this script.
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

P = "pcblx_"
FOLDER = "City/Paradise/CobbleBistros"
THEME = "oldtown"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
PL = "/Game/City/Plazas/"

# Existing materials only, first choice first. A key with no loadable path stops the run before anything is
# destroyed (RULES checklist item 8). Every path was checked against unreal/Content on this branch.
MATS = {
    "stone": [SF + "MI_SF_Stone", PL + "M_PLZ_Stone"],
    "stone_light": [SF + "MI_SF_StoneLight"],
    "stone_white": [SF + "MI_SF_PaleStone", PL + "M_PLZ_White"],
    "stone_trim": [PL + "M_PLZ_White", SF + "MI_SF_PaleStone"],
    "pavers": [LX + "M_Lifex_PaverField"],
    "black": [LX + "M_Lifex_Black"],
    "dark_metal": [SF + "MI_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel"],
    "brass": [SF + "MI_SF_BrassGold"],
    "glass": [SF + "MI_SF_Glass"],
    "table_top": [LX + "M_Lifex_TableTop"],
    "chair": [LX + "M_Lifex_Black"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "soil": [LX + "M_Lifex_Soil"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "box_leaf": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_shrub_a"],
    "awning_cream": [SF + "MI_SF_AwningCream"],
    "awning_red": [SF + "MI_SF_AwningRed"],
    "awning_green": [SF + "MI_SF_AwningGreen"],
    "umbrella": [LX + "M_Lifex_UmbCream"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "wire": [LX + "M_Lifex_Wire"],
    "lantern": ["/Game/City/RealBuildings/M_RB_Lantern"],
    "bottle": [SF + "MI_SF_Bottle"],
    "water": [PL + "M_PLZ_Water"],
    "jet": [PL + "M_PLZ_Jet"],
}

# Invented lane names only (never a real street or business).
LANE_NAMES = ["Linden Lane", "Copper Court Lane", "The Lantern Alley", "Vellum Lane", "Amber Court",
              "The Flower Arcade", "Kestrel Lane", "Sable Alley", "The Marrow Walk", "Ivesby Lane",
              "Bellwether Court", "The Olive Passage", "Marbeck Row", "The Quiet Terrace"]
SQUARE_NAME = "Fountain Court"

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

LANE_W = 520.0         # dressed lane width (table edge + walking strip)
LANE_L = 1800.0        # dressed lane length
MAX_LANES = 14
PER_BLOCK = 2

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


NO_SHADOW = ("pavers", "glow", "water", "jet", "bulb", "lantern", "wire", "glass")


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


def sample_deck(clear, cx, cy, w, d, yaw, what, max_slope=30.0):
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
def chair(ff):
    """A bistro chair facing +x of its frame: seat, back, back rail and four legs (legs run into the seat)."""
    ff.box("ch_seat", "chair", 0.0, 0.0, 43.0, 46.0, 42.0, 40.0)
    ff.box("ch_back", "chair", -19.0, 0.0, 46.0, 88.0, 3.0, 38.0)
    ff.box("ch_back_rail", "brass", -21.5, 0.0, 84.0, 88.0, 2.0, 38.0)
    for dx, dy in ((-17.0, -16.0), (-17.0, 16.0), (17.0, -16.0), (17.0, 16.0)):
        ff.box("ch_leg", "black", dx, dy, 0.0, 43.5, 2.5, 2.5)  # 0.5 into the seat: never floating


def cafe_table(ff, rng, chairs=2, umbrella=None):
    """A round bistro table with chairs facing it and, if umbrella, a market umbrella over it. The stone
    top overlaps the brass rim 0.5 cm (no coplanar seat); the umbrella foot is buried 0.5 cm in the top."""
    ff.cyl("ct_top", "table_top", 0.0, 0.0, 69.5, 73.5, 38.0)
    ff.cyl("ct_edge", "brass", 0.0, 0.0, 68.0, 70.0, 40.0)
    ff.cyl("ct_stem", "black", 0.0, 0.0, 2.0, 68.0, 3.0)
    ff.cyl("ct_foot", "black", 0.0, 0.0, 0.0, 2.0, 22.0)
    ff.cyl("ct_candle", "bulb_amber", 10.0, 8.0, 73.0, 77.0, 2.2)
    ff.cyl("ct_plate", "stone_white", -12.0, 14.0, 73.0, 75.0, 11.0)   # 0.5 into the top: sits on it
    ff.cyl("ct_bottle", "bottle", 16.0, -14.0, 73.0, 97.0, 4.0)        # foot buried 0.5 in the top
    for k in range(chairs):
        a = k * 360.0 / chairs + rng.uniform(-14.0, 14.0)
        cf = ff.sub(*rel(0.0, 0.0, a, 64.0, 0.0), yaw=a + 180.0)   # each chair faces the table
        chair(cf)
    if umbrella:
        ff.cyl("umb_pole", "black", 0.0, 0.0, 73.0, 245.0, 2.2)  # foot buried 0.5 in the top: never floating
        for k in range(4):
            a = k * 90.0
            cx, cy = rel(0.0, 0.0, a, 62.0, 0.0)
            ff.boxc("umb_panel", umbrella, cx, cy, 236.0, 132.0, 170.0, 2.0, yaw=a, pitch=-13.0)
        ff.cyl("umb_finial", "black", 0.0, 0.0, 243.0, 258.0, 3.5)
    bump("cafe tables")


def flower_trough(ff, rng, width=170.0):
    """A stone flower box (the window-box trough of the lanes): body, lip overlapping it 0.5 cm, soil
    0.5 cm below the lip top, clipped leaves and alternating blooms."""
    ff.box("fb_body", "planter", 0.0, 0.0, 0.0, 40.0, 40.0, width)
    ff.box("fb_lip", "stone_trim", 0.0, 0.0, 39.5, 46.0, 46.0, width + 8.0)  # 0.5 into the body
    ff.box("fb_soil", "soil", 0.0, 0.0, 42.0, 45.5, 32.0, width - 12.0)       # 0.5 below the lip top
    n = max(2, int(width / 30.0))
    for i in range(n):
        u = -width / 2.0 + 15.0 + (width - 30.0) * i / (n - 1)
        zz = 48.0 + rng.uniform(0.0, 8.0)
        ff.ell("fb_leaf", "box_leaf", rng.uniform(-5.0, 5.0), u, zz, 15.0, 15.0, 11.0)
        if i % 2 == 0:
            ff.ell("fb_flower", "flower_red" if (i // 2) % 2 else "flower_white", 0.0, u, zz + 6.0,
                   7.0, 7.0, 6.0)
    bump("flower boxes")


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


def lantern_post(f, lx, ly, h=300.0, basket=True):
    """A classic black lantern post: stepped base, fluted pole, brass collar, glazed lantern in a metal
    frame, cap and finial, with a hanging flower basket under the frame when asked. Returns the lantern
    top point (local x, y, frame-relative z) for festoon spans."""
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
    if basket:
        f.cyl("basket_cord", "wire", lx + 20.0, ly, h - 46.0, h - 20.0, 0.6)
        f.cyl("basket_pot", "planter", lx + 20.0, ly, h - 72.0, h - 46.0, 13.0)
        f.ell("basket_leaf", "box_leaf", lx + 20.0, ly, h - 38.0, 15.0, 15.0, 10.0)
        f.ell("basket_flower", "flower_red", lx + 20.0, ly, h - 34.0, 7.0, 7.0, 6.0)
    bump("lantern posts")
    return lx, ly, h + 10.0


def festoon_span(f, p0, p1, sag=45.0, step=230.0):
    """A sagging wire with warm bulbs between two frame-local points (x, y, z above f.oz). The wire is a
    world-space cylinder between bulb points (r2_oldtown_life fix 166 pattern); holders run into the wire."""
    ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t,
                    p0[2] + (p1[2] - p0[2]) * t - sag * 4.0 * t * (1.0 - t)))
    wpts = [f.world(px, py) + (f.oz + pz,) for px, py, pz in pts]
    for a, c in zip(wpts, wpts[1:]):
        f.b.seg("fst_wire", "wire", a, c, 0.5)  # a real 1 cm cable next to the bulbs
    for i, p in enumerate(pts[1:-1]):
        f.cyl("fst_holder", "black", p[0], p[1], p[2] - 2.7, p[2] - 0.2, 1.6)
        f.ell("fst_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 9.0, 4.0, 4.0, 5.5)
    bump("festoon spans")


def awning_pergola(f, rng, cx, cy, length, mk, posts_y=(30.0, 240.0)):
    """A freestanding awning over a table row along the lane: four dark posts reaching into the flat
    cloth roof, a scalloped valance and warm bulbs under its front edge. Freestanding, so no facade is
    ever touched; the posts stand on the lane paving (the caller keeps the walking strip clear)."""
    for sx in (-1.0, 1.0):
        for py in posts_y:
            x = cx + sx * (length / 2.0 - 20.0)
            f.cyl("perg_post", "dark_metal", x, py, -2.0, 252.0, 5.0)   # top 2 cm into the roof slab
            f.cyl("perg_foot", "black", x, py, -3.0, 5.0, 10.0)
            f.cyl("perg_collar", "brass", x, py, 240.0, 250.0, 8.0)
    y_mid = (posts_y[0] + posts_y[1]) / 2.0
    # a flat cloth roof (no slope sign to get wrong): its underside at z 250 overlaps the valance top by
    # 2 cm, so the valance hangs from the roof with no gap; the ridge bar sits 1 cm into the roof top.
    f.boxc("perg_roof", mk, cx, y_mid, 251.25, length + 60.0, (posts_y[1] - posts_y[0]) + 70.0, 2.5)
    f.box("perg_ridge", "dark_metal", cx, posts_y[1], 251.5, 257.5, length + 40.0, 8.0)
    y_edge = posts_y[0] - 18.0
    f.box("perg_valance", mk, cx, y_edge, 224.0, 252.0, length + 40.0, 2.5)
    n = max(4, int(length / 55.0))
    for i in range(n):
        x = cx - length / 2.0 + 25.0 + (length - 50.0) * i / (n - 1)
        f.ell("perg_scallop", mk, x, y_edge, 220.0, 24.0, 1.5, 12.0)
        f.cyl("perg_holder", "black", x, y_edge + 5.0, 211.0, 226.0, 0.8)  # foot 2 cm into the bulb
        f.ell("perg_bulb", "bulb_warm" if i % 2 else "bulb_amber", x, y_edge + 5.0, 209.0, 3.2, 3.2, 4.0)
    bump("awning pergolas")


def lane_sign(f, name, tag):
    """A lit lane-name sign on two posts at the lane head, facing down the lane. The posts stand inside
    the checked footprint (40 cm in from the head end), so nothing pokes past the claim."""
    xh = -LANE_L / 2.0 + 40.0
    for sy in (-70.0, 70.0):
        # posts stand 6 cm behind the board centre, their fronts buried 1.5 cm in its back face
        f.cyl("sign_post", "dark_metal", xh - 6.0, sy, -2.0, 230.0, 4.0)
        f.cyl("sign_foot", "black", xh - 6.0, sy, -3.0, 4.0, 9.0)
    f.box("sign_board", "black", xh, 0.0, 200.0, 244.0, 5.0, 220.0)
    f.box("sign_edge", "brass", xh, 0.0, 200.0, 208.0, 7.0, 220.0)
    # text sits 0.9 cm in front of the board's +x face (face at xh + 2.5)
    f.text(f"lane_sign_{tag}", name, xh + 3.4, 0.0, 222.0, 13.0, (255, 226, 186), yaw=0.0)


# ------------------------------------------------------------------ places
def build_lane(b, clear, rng, block, cx, cy, yaw, name, tag, what):
    """One narrow cobbled bistro lane: dressed paving (18 m long, 5.2 m wide), three cafe tables along
    the +y edge under an awning pergola, flower troughs between them, lantern posts at both ends and the
    middle with festoon spans between them over the walkway, a bench, and the lane-name sign. The walking
    strip on the -y edge stays clear. Returns True when built (the footprint is checked and claimed;
    nothing is queued on failure)."""
    r = deck_box(clear, block, cx, cy, LANE_L, LANE_W, yaw, 380.0, what, margin=10.0)
    if r is None:
        return False
    top, low = r
    f = Frame(b, cx, cy, top, yaw)
    dress_slab(f, LANE_L, LANE_W, low - top)
    laid_flags(f, LANE_L, LANE_W)
    awning_mk = rng.choice(("awning_cream", "awning_red", "awning_green"))
    awning_pergola(f, rng, 0.0, 0.0, LANE_L - 300.0, awning_mk)
    for lx in (-600.0, 0.0, 600.0):
        tf = f.sub(lx, 135.0, rng.choice((0.0, 90.0)))
        cafe_table(tf, rng, chairs=2, umbrella="umbrella" if rng.random() < 0.35 else None)
    for lx in (-300.0, 300.0):
        # turned 90 degrees so the trough runs along the lane (its width is along local y)
        tf = f.sub(lx, 225.0, yaw=90.0)
        flower_trough(tf, rng, width=170.0)
    tops = []
    for lx in (-LANE_L / 2.0 + 60.0, LANE_L / 2.0 - 60.0):
        t = lantern_post(f, lx, -205.0, h=300.0)
        tops.append(t)
        flower_trough(f.sub(lx, -120.0, yaw=90.0), rng, width=140.0)
    mid = lantern_post(f, 0.0, -205.0, h=300.0)
    festoon_span(f, tops[0], mid, sag=60.0)
    festoon_span(f, mid, tops[1], sag=60.0)
    bench(f, -450.0, -210.0, -90.0)   # along the lane, facing the tables across the walkway
    lane_sign(f, name, tag)
    f.light(f"lane_light_{int(cx)}_{int(cy)}", 0.0, -100.0, 260.0, 150.0, 650.0, (255, 196, 130))
    f.light(f"lane_light2_{int(cx)}_{int(cy)}", -600.0, 100.0, 240.0, 110.0, 550.0, (255, 206, 140))
    bump("bistro lanes")
    log(f"lane '{name}' on {block} at ({cx:.0f}, {cy:.0f}) yaw {yaw:.0f}")
    return True


def build_fountain_square(b, clear, rng, block, cx, cy, yaw, what):
    """The small fountain square: 14 m x 14 m dressed paving, an octagonal stone fountain at the centre
    (segmented basin wall so the water shows, pedestal and bowl, jet nozzles), benches and lanterns
    round it, festoon posts ringing the square, and cafe tables at the corners."""
    W = 1400.0
    r = deck_box(clear, block, cx, cy, W, W, yaw, 400.0, what, margin=10.0)
    if r is None:
        return False
    top, low = r
    f = Frame(b, cx, cy, top, yaw)
    dress_slab(f, W, W, low - top)
    laid_flags(f, W, W)
    # octagonal basin: eight wall segments butt edge to edge, water inside below the rim
    R = 330.0
    seg_len = 2.0 * R * math.sin(math.pi / 8.0) - 2.0
    for k in range(8):
        a = k * 45.0
        x, y = rel(0.0, 0.0, a, R, 0.0)
        bf = f.sub(x, y, a + 180.0)
        bf.box("fount_wall", "stone", 0.0, 0.0, 0.0, 58.0, 22.0, seg_len)
        # coping length = the exact chord, so neighbours butt edge to edge (no coplanar overlap flicker)
        bf.box("fount_coping", "stone_trim", 0.0, 0.0, 57.5, 66.0, 34.0, seg_len + 2.0)
    f.cyl("fount_water", "water", 0.0, 0.0, 44.0, 46.0, R - 8.0)   # edge buried 3 cm in the wall
    f.cyl("fount_ped", "stone", 0.0, 0.0, 40.0, 120.0, 42.0)
    f.cyl("fount_ped_cap", "stone_trim", 0.0, 0.0, 118.0, 132.0, 58.0)
    f.cyl("fount_bowl", "stone_trim", 0.0, 0.0, 130.0, 152.0, 150.0)
    f.cyl("fount_bowl_water", "water", 0.0, 0.0, 148.0, 150.0, 132.0)
    f.cyl("fount_spire", "stone", 0.0, 0.0, 150.0, 205.0, 14.0)
    f.ell("fount_finial", "brass", 0.0, 0.0, 212.0, 16.0, 16.0, 10.0)
    for k in range(8):
        a = k * 45.0 + 22.5
        x, y = rel(0.0, 0.0, a, 150.0, 0.0)
        f.ell("fount_jet", "jet", x, y, 158.0, 7.0, 7.0, 22.0)
    for k, a in enumerate((45.0, 135.0, 225.0, 315.0)):
        x, y = rel(0.0, 0.0, a, 520.0, 0.0)
        bench(f, x, y, a)   # a bench faces local -x of its turn: yaw a faces it in toward the fountain
    tops = []
    for a in (0.0, 90.0, 180.0, 270.0):
        x, y = rel(0.0, 0.0, a, 620.0, 0.0)
        tops.append(lantern_post(f, x, y, h=315.0, basket=False))
    for k in range(len(tops)):
        festoon_span(f, tops[k], tops[(k + 1) % len(tops)], sag=70.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            tf = f.sub(sx * 470.0, sy * 470.0, rng.choice((0.0, 90.0)))
            cafe_table(tf, rng, chairs=2, umbrella="umbrella" if (sx * sy > 0) else None)
            flower_trough(f.sub(sx * 600.0, sy * 600.0), rng, width=150.0)
    # the name sign stands on the west edge midway between the lantern posts (not on one)
    f.box("square_sign", "black", -620.0, 310.0, 150.0, 190.0, 5.0, 300.0)
    f.box("square_sign_edge", "brass", -620.0, 310.0, 150.0, 158.0, 7.0, 300.0)
    f.cyl("square_sign_post", "dark_metal", -626.0, 310.0, 0.0, 152.0, 5.0)   # behind the board, front in its back
    f.text("square_sign_text", SQUARE_NAME, -620.0 + 3.4, 310.0, 170.0, 15.0, (255, 226, 186), yaw=0.0)
    f.light(f"square_light_{int(cx)}_{int(cy)}", 0.0, 0.0, 280.0, 160.0, 750.0, (255, 198, 132))
    bump("fountain squares")
    log(f"fountain square '{SQUARE_NAME}' on {block} at ({cx:.0f}, {cy:.0f}) yaw {yaw:.0f}")
    return True


# ------------------------------------------------------------------ blocks
def block_centre(block):
    x0, x1, y0, y1 = OP.block(block)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


def front_yaw(block):
    """The side of the block facing the district centre (0 east, 90 north, 180 west, -90 south),
    the same convention r2_oldtown_life.py uses."""
    cx, cy = block_centre(block)
    tx, ty = DP.DISTRICTS[THEME]["centre"]
    dx, dy = tx - cx, ty - cy
    if abs(dx) >= abs(dy):
        return 0.0 if dx > 0 else 180.0
    return 90.0 if dy > 0 else -90.0


def lane_candidates(block, use):
    """(lx, ly, yaw) lane centres in block-local terms (lx forward toward the district centre's side),
    courts first, by the block's r2_oldtown use. Lanes run along local x (length 18 m) at yaw 0 or 90;
    the cross offsets keep the dressed box (5.2 m x 18 m) inside the block."""
    fy = front_yaw(block)
    court = use in ("wine_bar_row", "bistro_court", "square", "park", "boutique_hotel", "parking")
    spots = []
    if court:
        spots += [(0.0, -1100.0, fy), (0.0, 1100.0, fy + 180.0),
                  (-1100.0, 0.0, fy + 90.0), (1100.0, 0.0, fy - 90.0),
                  (0.0, -1900.0, fy), (0.0, 1900.0, fy + 180.0)]
    spots += [(-1500.0, -1500.0, 0.0), (1500.0, 1500.0, 0.0), (-1500.0, 1500.0, 90.0),
              (1500.0, -1500.0, 90.0), (0.0, 0.0, fy)]
    return spots


def fountain_candidates(block, use):
    """Fountain-square centres in block-local terms: the open centre first, then the four quarters."""
    fy = front_yaw(block)
    if use in ("square", "park"):
        return [(0.0, 0.0, fy), (-1500.0, -1500.0, fy), (1500.0, -1500.0, fy),
                (-1500.0, 1500.0, fy), (1500.0, 1500.0, fy)]
    return [(-1500.0, -1500.0, fy), (1500.0, 1500.0, fy), (0.0, 0.0, fy)]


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
    clock = min(blocks, key=lambda bl: math.hypot(block_centre(bl)[0] - centre[0], block_centre(bl)[1] - centre[1]))
    if out.get(clock) != "clock_tower":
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
    lane_names = iter(LANE_NAMES)
    n_lanes = 0
    n_fountains = 0
    order = sorted(blocks, key=lambda bl: (OP.seed(bl), bl))
    for block in order:
        rng = random.Random(OP.seed(block) + 698)
        cx0, cy0 = block_centre(block)
        fy = front_yaw(block)
        # fountain square first (one district-wide), preferring the square/park blocks
        if n_fountains == 0 and uses[block] in ("square", "park"):
            local = Batch()
            try:
                for lx, ly, yw in fountain_candidates(block, uses[block]):
                    wx, wy = rel(cx0, cy0, fy, lx, ly)
                    if build_fountain_square(local, clear, rng, block, wx, wy, yw,
                                             f"fountain square {block}"):
                        batch.merge(local)
                        n_fountains += 1
                        break
            except Exception as e:  # noqa: BLE001
                log(f"FAILED fountain square on {block}, nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
                SKIPPED.append(f"fountain square {block} (error)")
        placed = 0
        for lx, ly, yw in lane_candidates(block, uses[block]):
            if placed >= PER_BLOCK or n_lanes >= MAX_LANES:
                break
            wx, wy = rel(cx0, cy0, fy, lx, ly)
            name = next(lane_names, f"Bistro Lane {n_lanes + 1}")
            local = Batch()
            try:
                if build_lane(local, clear, rng, block, wx, wy, yw, name, n_lanes + 1, f"lane {block}"):
                    batch.merge(local)
                    placed += 1
                    n_lanes += 1
            except Exception as e:  # noqa: BLE001
                log(f"FAILED lane on {block}, nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
                SKIPPED.append(f"lane {block} (error)")
        log(f"{block} ({uses[block]}): {placed} lanes")
    if n_fountains == 0:
        # second chance: any block, courts and centres
        for block in order:
            if n_fountains:
                break
            rng = random.Random(OP.seed(block) + 1698)
            cx0, cy0 = block_centre(block)
            fy = front_yaw(block)
            local = Batch()
            try:
                for lx, ly, yw in fountain_candidates(block, uses[block]):
                    wx, wy = rel(cx0, cy0, fy, lx, ly)
                    if build_fountain_square(local, clear, rng, block, wx, wy, yw,
                                             f"fountain square {block}"):
                        batch.merge(local)
                        n_fountains += 1
                        break
            except Exception as e:  # noqa: BLE001
                log(f"FAILED fountain square on {block}, nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
                SKIPPED.append(f"fountain square {block} (error)")
    batch.flush()
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())) or "nothing"))
    log(f"lanes: {n_lanes}; fountain squares: {n_fountains}")
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    if n_lanes == 0 and n_fountains == 0:
        log("Old Town has no clear room for cobbled bistro lanes right now; nothing built.")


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
