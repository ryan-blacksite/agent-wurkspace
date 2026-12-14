"""par_streetside_bistros_uptown (job 1045): Uptown corner bistros with wicker chairs, awnings and
flower boxes (office swarm, paradise layer).

SWARM.md job table, row 1045, word for word:
"| 1045 | `par_streetside_bistros_uptown` | Uptown bistros: corner bistros with wicker chairs, awnings and
flower boxes | `psbu2x_` | `City/Paradise/UptownBistros` |  | open |"

The governing text (copied from RULES.md / SWARM.md Dec 11-14, kept word for word where it binds):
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
- SWARM.md, Uptown (job 35, out_north.py, onorx_): luxury towers over a street wall of white and cream
  classical stone buildings set EDGE_KEEP (15 m) inside the block line, with striped awnings over lit
  boutiques and cafes, sidewalk cafe seating, topiary in stone planters; the 15 m forecourt band between
  the street wall and the block line carries paving, street trees, planters and cafe tables. This job adds
  its corner bistros into that same forecourt band only, at block corners (diagonal candidates first, then
  face spots near a corner), and never touches a facade, awning or window of job 35's buildings: the bistro
  awning is a freestanding pergola and the flower boxes are freestanding stone troughs (the par_cobble_bistros
  pattern), so no existing actor is attached to, moved or edited.

What it builds (label prefix psbu2x_, folder City/Paradise/UptownBistros; engine shapes and existing
materials only, no new assets, nothing saved):
Uptown is the twelve outskirts_plan "north" blocks A-D x N3-N5
(district_plan.theme_blocks("uptown"), centre (-30000, 42000)), already built by out_north.py (onorx_),
dressed by out_roads.py (job 34) and hang_uptown.py (hupx_). This script finds corner spots at run time
with city_clear.Clearance and adds, inside those blocks' forecourts only, up to twelve corner bistros
(at most two per block). Each bistro is a 10 m x 10 m dressed terrace turned diagonally toward its block
corner (face-near-corner fallbacks are turned square to their street):
- dressed paving: a structural stone slab reaching past the lowest ground sample, with individual 1 m
  paver flags on top (2 cm joints, tops staggered so nothing flickers);
- a freestanding striped awning pergola over the tables: four dark posts with brass collars running into
  a flat cream-and-colour cloth roof, rafters underneath, valances with scalloped hems on the three
  street-facing edges, warm festoon bulbs under the front beam, and the bistro's invented name lit on a
  sign board at the corner point;
- three round marble cafe tables, each with two wicker bistro chairs facing it (rattan seat and slatted
  back on black legs, cream cushion), cups, a bottle and a candle on the tops;
- stone flower boxes along the street edges (front pair and one on each side): body, overlapping lip,
  soil below the lip, clipped leaves and alternating white, red and gold blooms seated on the soil;
- two classic lantern posts at the front corners with hanging flower baskets and a sagging festoon span
  between them across the corner, a mushroom patio heater, an A-frame menu stand at the entrance gap,
  and a bench along the building edge facing the tables.
Every footprint is checked with is_clear() (and kept inside its own block, at least 60 cm inside the block
line so job 34's sidewalk and base course stay clear), stands on clear.ground() samples (the paving top
sits 2 cm above the highest sample, ground spread over 60 cm is skipped), and is claimed after. A spot
that is blocked, steep, wet or has no ground is skipped and logged; if nothing fits, the district logs
that and ends cleanly.

Rules this script keeps (mirroring par_cobble_bistros.py):
- Additions only. At the start it destroys only actors whose label starts with psbu2x_, and nothing else.
  It hides nothing and never moves, rotates, rescales, re-materials or edits any other job's actor.
- Materials are existing assets only, loaded before anything is destroyed, so a missing material stops
  the run with the old psbu2x_ build intact. No people, no real brands, invented names only.
- Repeated parts are instanced: one InstancedStaticMeshComponent actor per part, mesh and material.
  Real point lights are few (one per bistro) and cast no shadows; bulbs, lantern glass and glow are
  emissive materials.

Run in the live editor (PC session only, after jobs 34 out_roads and 35 out_north):
    py "Scripts/par_streetside_bistros_uptown.py"
Log: par_streetside_bistros_uptown.txt next to this script.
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

P = "psbu2x_"
FOLDER = "City/Paradise/UptownBistros"
THEME = "uptown"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
PL = "/Game/City/Plazas/"

# Existing materials only, first choice first. A key with no loadable path stops the run before anything is
# destroyed (RULES checklist item 8). Every path was checked against unreal/Content on this branch (these are
# the same paths par_cobble_bistros.py, par_street_cafes.py and hang_uptown.py load).
MATS = {
    "stone": [SF + "MI_SF_Stone", PL + "M_PLZ_Stone"],
    "stone_trim": [PL + "M_PLZ_White", SF + "MI_SF_PaleStone"],
    "pavers": [LX + "M_Lifex_PaverField"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel"],
    "brass": [SF + "MI_SF_BrassGold"],
    "glass": [SF + "MI_SF_Glass"],
    "table_top": [LX + "M_Lifex_TableTop", SF + "MI_SF_PaleStone"],
    "rattan": [LX + "M_Lifex_Rattan", LX + "M_Lifex_TableTop"],
    "cushion": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "soil": [LX + "M_Lifex_Soil", PL + "M_PLZ_Soil"],
    "box_leaf": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_shrub_a"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold", LX + "M_Lifex_FlowerWhite"],
    "awning_cream": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "awning_red": [SF + "MI_SF_AwningRed", LX + "M_Lifex_AwningRed"],
    "awning_green": [SF + "MI_SF_AwningGreen", LX + "M_Lifex_UmbSage"],
    "awning_navy": [LX + "M_Lifex_UmbNavy", SF + "MI_SF_AwningCream"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber", LX + "M_Lifex_BulbWarm"],
    "wire": [LX + "M_Lifex_Wire", LX + "M_Lifex_Black"],
    "lantern": ["/Game/City/RealBuildings/M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "bottle": [SF + "MI_SF_Bottle"],
    "glow": ["/Game/City/Signage/M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
}

# Invented bistro names only (never a real street or business, none reused from out_north / hang_uptown).
BISTRO_NAMES = ["Cafe Alouette", "Bistro Marne", "Cafe Pellin", "Bistro Sorrel",
                "Cafe Virelai", "Bistro Anselle", "Cafe Corbain", "Bistro Fenwick",
                "Cafe Gallant", "Bistro Helier", "Cafe Iverness", "Bistro Jolivet"]
AWNING_COLOURS = ["awning_red", "awning_green", "awning_navy", "awning_cream"]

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

PAD_W = 1000.0           # dressed terrace size (square)
MAX_BISTROS = 12
PER_BLOCK = 2
MAX_SLOPE = 60.0         # ground spread allowed under one terrace (cm)

BLOCKS_INFO = {}         # block -> (x0, x1, y0, y1), set in run()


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


NO_SHADOW = ("glow", "water", "jet", "bulb", "lantern", "wire", "glass")


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights that go with them.
    flush() makes one ISM actor per queue. A bistro builds into its own Batch, merged only if it succeeds."""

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
    """True when the box is inside its own Uptown block, `keep` cm inside the block line (never in a
    street, a sidewalk or another district; 60 cm matches out_north's LINE_KEEP for forecourt pieces)."""
    r = BLOCKS_INFO.get(block)
    return (r is not None and x0 >= r[0] + keep and x1 <= r[1] - keep
            and y0 >= r[2] + keep and y1 <= r[3] - keep)


def sample_deck(clear, cx, cy, w, d, yaw, what, max_slope=MAX_SLOPE):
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


def deck_box(clear, block, cx, cy, w, d, yaw, h, what, margin=10.0):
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
def wicker_chair(ff):
    """A bistro wicker chair facing +x of its frame: a rattan seat with a cream cushion seated on it,
    a slatted rattan back on rattan stiles, and black metal legs running into the seat."""
    ff.cyl("wc_seat", "rattan", 0.0, 0.0, 42.0, 46.0, 22.0, ry=20.0)
    ff.cyl("wc_cushion", "cushion", 0.0, 0.0, 46.0, 49.0, 20.0, ry=18.0)
    for dy in (-18.0, 18.0):
        ff.cyl("wc_stile", "rattan", -20.0, dy, 42.0, 92.0, 1.9)
    for dy in (-18.0, 18.0):
        for dx in (-16.0, 17.0):
            ff.box("wc_leg", "black", dx, dy, 0.0, 42.5, 2.5, 2.5)  # 0.5 into the seat: never floating
    for z0 in (60.0, 72.0, 84.0):
        ff.box("wc_slat", "rattan", -20.0, 0.0, z0, z0 + 7.0, 3.0, 40.0)
    ff.box("wc_splat", "rattan", -20.0, 0.0, 56.0, 90.0, 2.5, 7.0)
    ff.cyl("wc_toprail", "rattan", -20.0, 0.0, 90.0, 95.0, 2.6, ry=21.0)
    bump("wicker chairs")


def cafe_table(ff, rng, chair_angles=(0.0, 180.0)):
    """A round marble bistro table with wicker chairs facing it: a weighted foot, a black pedestal with
    a brass collar, a marble top with a brass rim, two cups, a bottle and a candle glow on the top."""
    ff.cyl("ct_foot", "black", 0.0, 0.0, 0.0, 2.5, 22.0)
    ff.cyl("ct_stem", "black", 0.0, 0.0, 2.0, 68.0, 3.0)
    ff.cyl("ct_collar", "brass", 0.0, 0.0, 58.0, 64.0, 5.0)
    ff.cyl("ct_edge", "brass", 0.0, 0.0, 67.0, 69.5, 40.0)
    ff.cyl("ct_top", "table_top", 0.0, 0.0, 69.0, 73.0, 38.0)
    ff.cyl("ct_candle", "glow", 12.0, -10.0, 73.0, 77.0, 2.2)
    ff.cyl("ct_cup", "cushion", -12.0, 12.0, 73.0, 78.0, 4.0)
    ff.cyl("ct_cup", "cushion", -16.0, -14.0, 73.0, 78.0, 4.0)
    ff.cyl("ct_bottle", "bottle", 16.0, 14.0, 72.5, 97.0, 4.0)   # foot buried 0.5 in the top
    for a0 in chair_angles:
        a = a0 + rng.uniform(-12.0, 12.0)
        cf = ff.sub(*rel(0.0, 0.0, a, 66.0, 0.0), yaw=a + 180.0)   # each chair faces the table
        wicker_chair(cf)
    bump("cafe tables")


def flower_box(ff, rng, width=170.0):
    """A stone flower box (trough): body, lip overlapping it 0.5 cm, soil 0.5 cm below the lip top,
    clipped leaves and alternating white, red and gold blooms seated on the soil."""
    ff.box("fb_body", "planter", 0.0, 0.0, 0.0, 40.0, 40.0, width)
    ff.box("fb_plinth", "stone_trim", 0.0, 0.0, -1.0, 4.0, 46.0, width + 6.0)
    ff.box("fb_lip", "stone_trim", 0.0, 0.0, 39.5, 46.0, 46.0, width + 8.0)  # 0.5 into the body
    ff.box("fb_soil", "soil", 0.0, 0.0, 42.0, 45.5, 32.0, width - 12.0)       # 0.5 below the lip top
    n = max(2, int(width / 30.0))
    for i in range(n):
        u = -width / 2.0 + 15.0 + (width - 30.0) * i / (n - 1)
        zz = 48.0 + rng.uniform(0.0, 8.0)
        ff.ell("fb_leaf", "box_leaf", rng.uniform(-5.0, 5.0), u, zz, 15.0, 15.0, 11.0)
        if i % 2 == 0:
            mk = ("flower_white", "flower_red", "flower_gold")[(i // 2) % 3]
            ff.ell("fb_flower", mk, 0.0, u, zz + 6.0, 7.0, 7.0, 6.0)
    bump("flower boxes")


def bench(f, lx, ly, yaw):
    """A street bench facing local -x of its turn (its back slats stand at local +x): dark-metal slats
    on two end frames."""
    bf = f.sub(lx, ly, yaw)
    for k in range(3):
        bf.box("bench_slat", "dark_metal", -18.0 + k * 14.0, 0.0, 42.0, 46.0, 11.0, 180.0)
    for k in range(2):
        bf.box("bench_backslat", "dark_metal", 22.0 + k * 2.0, 0.0, 58.0 + k * 16.0, 68.0 + k * 16.0, 3.0, 180.0)
    for sy in (-80.0, 80.0):
        bf.box("bench_frame", "black", 0.0, sy, 0.0, 46.0, 46.0, 6.0)
        bf.box("bench_frame", "black", 24.0, sy, 46.0, 86.0, 5.0, 6.0)
    bump("benches")


def heater(f, lx, ly):
    """A mushroom patio heater on the paving: weighted base, black pole with a brass collar, a steel
    burner, a glass tube with a warm flame inside, and a dark reflector cap with a brass finial."""
    hf = f.sub(lx, ly, 0.0)
    hf.cyl("heater_base", "black", 0.0, 0.0, 0.0, 5.0, 18.0)
    hf.cyl("heater_pole", "black", 0.0, 0.0, 5.0, 132.0, 2.0)
    hf.cyl("heater_collar", "brass", 0.0, 0.0, 62.0, 66.0, 3.4)
    hf.cyl("heater_burner", "steel", 0.0, 0.0, 132.0, 142.0, 6.0)
    hf.cyl("heater_glass", "glass", 0.0, 0.0, 142.0, 168.0, 5.0)
    hf.ell("heater_flame", "glow", 0.0, 0.0, 155.0, 2.4, 2.4, 11.0)
    hf.cyl("heater_cap_under", "steel", 0.0, 0.0, 168.0, 170.0, 15.0)
    hf.ell("heater_cap", "black", 0.0, 0.0, 177.0, 28.0, 28.0, 9.0)
    hf.cyl("heater_finial", "brass", 0.0, 0.0, 184.0, 190.0, 3.0)
    bump("patio heaters")


def menu_stand(f, lx, ly):
    """An A-frame menu stand facing the street (+lx): two black boards meeting at a brass hinge, a
    cream panel on the street face with dark menu lines pitched flush with the board, thin glass cover."""
    mf = f.sub(lx, ly, 0.0)
    mf.boxc("menu_board_front", "black", 12.0, 0.0, 47.0, 3.0, 58.0, 88.0, pitch=12.0)
    mf.boxc("menu_board_back", "black", -12.0, 0.0, 47.0, 3.0, 58.0, 88.0, pitch=-12.0)
    mf.boxc("menu_hinge", "brass", 0.0, 0.0, 89.0, 5.0, 62.0, 5.0)
    pcx, pcz = 12.0 + 2.2 * math.cos(math.radians(12.0)), 47.0 + 2.2 * math.sin(math.radians(12.0))
    mf.boxc("menu_panel", "cushion", pcx, 0.0, pcz, 1.2, 50.0, 74.0, pitch=12.0)
    for h in (-24.0, -8.0, 8.0, 24.0):
        lx2 = pcx + 1.1 * math.cos(math.radians(12.0)) - h * math.sin(math.radians(12.0))
        lz2 = pcz + 1.1 * math.sin(math.radians(12.0)) + h * math.cos(math.radians(12.0))
        mf.boxc("menu_line", "black", lx2, 0.0, lz2, 0.8, 38.0, 2.2, pitch=12.0)
    mf.boxc("menu_glass", "glass", pcx + 0.9, 0.0, pcz, 0.4, 46.0, 70.0, pitch=12.0)
    bump("menu stands")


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
    world-space cylinder between bulb points; holders run into the wire."""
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


def awning_pergola(f, mk, half=360.0):
    """A freestanding striped awning over the whole terrace: four dark posts running into a flat cloth
    roof (cream and colour stripes butt edge to edge), rafters and beams underneath, valances with
    scalloped hems on the three street-facing edges, and warm bulbs under the front beam. Freestanding,
    so no facade is ever touched; the posts stand on the terrace paving inside the claimed footprint."""
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.cyl("perg_post", "black", sx * half, sy * half, -2.0, 252.0, 5.0)   # top 2 cm into the roof
            f.cyl("perg_foot", "black", sx * half, sy * half, -3.0, 5.0, 11.0)
            f.cyl("perg_collar", "brass", sx * half, sy * half, 238.0, 248.0, 8.0)
    # rafters and edge beams under the cloth (roof underside at z 250)
    for ly in (-300.0, -150.0, 0.0, 150.0, 300.0):
        f.box("perg_rafter", "dark_metal", 0.0, ly, 246.0, 250.0, 720.0, 4.0)
    f.box("perg_beam", "dark_metal", half + 8.0, 0.0, 244.0, 252.0, 8.0, half * 2.0 + 40.0)
    for sy in (-1.0, 1.0):
        f.box("perg_beam", "dark_metal", 0.0, sy * (half + 8.0), 244.0, 252.0, half * 2.0 + 40.0, 8.0)
    # striped flat cloth roof: eight 100 cm stripes across the 800 cm span, butted edge to edge
    for i in range(8):
        smk = "awning_cream" if i % 2 == 0 else mk
        f.boxc("perg_roof", smk, 0.0, -350.0 + 100.0 * i, 251.25, 840.0, 100.0, 2.5)
    # valances on the +lx (corner/street) edge and both side edges; the -lx edge faces the building
    edge = half + 52.0
    f.box("perg_valance", mk, edge, 0.0, 222.0, 252.0, 2.5, half * 2.0 + 80.0)
    for sy in (-1.0, 1.0):
        f.box("perg_valance", mk, 0.0, sy * edge, 222.0, 252.0, half * 2.0 + 80.0, 2.5)
    n = max(4, int((half * 2.0) / 55.0))
    for i in range(n):
        u = -half + 25.0 + (half * 2.0 - 50.0) * i / (n - 1)
        f.ell("perg_scallop", mk, edge + 1.0, u, 220.0, 1.5, 24.0, 12.0)
        f.ell("perg_scallop", mk, u, edge + 1.0, 220.0, 24.0, 1.5, 12.0)
        f.ell("perg_scallop", mk, u, -edge - 1.0, 220.0, 24.0, 1.5, 12.0)
    # warm bulbs under the front beam, each on a holder running into the beam underside (z 244)
    for i in range(9):
        ly = -half + 10.0 + (half * 2.0 - 20.0) * i / 8.0
        f.cyl("perg_holder", "black", half + 8.0, ly, 212.0, 244.0, 0.8)
        f.ell("perg_bulb", "bulb_warm" if i % 2 else "bulb_amber", half + 8.0, ly, 209.0, 3.2, 3.2, 4.0)
    bump("awning pergolas")


def corner_sign(f, name, tag):
    """A lit bistro sign on two posts at the corner point of the terrace, facing out along +lx (toward
    the street corner). Posts stand behind the board, their fronts buried in its back face."""
    for sy in (-120.0, 120.0):
        f.cyl("sign_post", "dark_metal", 454.0, sy, -2.0, 282.0, 4.0)
        f.cyl("sign_foot", "black", 454.0, sy, -3.0, 4.0, 10.0)
    f.box("sign_board", "black", 460.0, 0.0, 230.0, 282.0, 5.0, 340.0)
    f.box("sign_edge", "brass", 460.0, 0.0, 230.0, 238.0, 7.0, 340.0)
    # text sits 0.9 cm in front of the board's +x face (face at 462.5)
    f.text(f"bistro_sign_{tag}", name, 463.4, 0.0, 257.0, 13.0, (255, 226, 186), yaw=0.0)


# ------------------------------------------------------------------ the corner bistro
def build_bistro(b, clear, rng, block, cx, cy, yaw, name, tag, mk, what):
    """One corner bistro: a 10 m x 10 m dressed terrace turned yaw (lx toward the street corner), with a
    freestanding awning pergola, three marble tables with wicker chairs, flower boxes along the street
    edges, lantern posts and festoon across the corner, a heater, a menu stand and a bench. The centre
    of the front edge is the entrance gap (menu stand and sign either side of it). Returns True when
    built (the footprint is checked and claimed; nothing is queued on failure)."""
    r = deck_box(clear, block, cx, cy, PAD_W, PAD_W, yaw, 380.0, what, margin=10.0)
    if r is None:
        return False
    top, low = r
    f = Frame(b, cx, cy, top, yaw)
    dress_slab(f, PAD_W, PAD_W, low - top)
    laid_flags(f, PAD_W, PAD_W)
    awning_pergola(f, mk)
    # tables: a back pair under the awning and one in front facing the corner
    cafe_table(f.sub(-170.0, -240.0, rng.choice((0.0, 90.0))), rng, chair_angles=(0.0, 180.0))
    cafe_table(f.sub(-170.0, 240.0, rng.choice((0.0, 90.0))), rng, chair_angles=(0.0, 180.0))
    cafe_table(f.sub(180.0, 0.0, rng.choice((0.0, 90.0))), rng, chair_angles=(90.0, -90.0))
    # flower boxes: a pair along the front (corner) edge either side of the entrance, one on each side
    flower_box(f.sub(430.0, -230.0, 0.0), rng, width=170.0)
    flower_box(f.sub(430.0, 230.0, 0.0), rng, width=170.0)
    flower_box(f.sub(0.0, -430.0, 90.0), rng, width=240.0)
    flower_box(f.sub(0.0, 430.0, 90.0), rng, width=240.0)
    tops = []
    for sy in (-430.0, 430.0):
        tops.append(lantern_post(f, 430.0, sy, h=300.0))
    festoon_span(f, tops[0], tops[1], sag=55.0)
    heater(f, -310.0, 0.0)
    menu_stand(f, 350.0, -110.0)
    bench(f, -430.0, 180.0, 180.0)   # along the building edge, facing the tables and the corner
    corner_sign(f, name, tag)
    f.light(f"bistro_light_{tag}", 0.0, 0.0, 240.0, 180.0, 750.0, (255, 198, 132))
    bump("corner bistros")
    log(f"bistro '{name}' on {block} at ({cx:.0f}, {cy:.0f}) yaw {yaw:.0f} awning {mk}")
    return True


# ------------------------------------------------------------------ candidate corners and faces
def candidates(block, rng):
    """(cx, cy, yaw) terrace centres for one Uptown block, corner spots first: the four block corners
    turned diagonally toward the corner (centre 950 cm inside both block lines, so the turned 10 m
    terrace stays inside the 15 m forecourt and at least ~170 cm inside the block line), then face spots
    near each corner turned square to their street (centre 900 cm inside the line). Order within each
    group is shuffled with the block's seed so a re-run gives the same district."""
    x0, x1, y0, y1 = OP.block(block)
    corners = [(x1 - 950.0, y1 - 950.0, 45.0), (x0 + 950.0, y1 - 950.0, 135.0),
               (x0 + 950.0, y0 + 950.0, 225.0), (x1 - 950.0, y0 + 950.0, -45.0)]
    faces = [(x1 - 900.0, y0 + 1400.0, 0.0), (x1 - 900.0, y1 - 1400.0, 0.0),
             (x0 + 900.0, y0 + 1400.0, 180.0), (x0 + 900.0, y1 - 1400.0, 180.0),
             (x0 + 1400.0, y1 - 900.0, 90.0), (x1 - 1400.0, y1 - 900.0, 90.0),
             (x0 + 1400.0, y0 + 900.0, -90.0), (x1 - 1400.0, y0 + 900.0, -90.0)]
    rng.shuffle(corners)
    rng.shuffle(faces)
    return corners + faces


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
    log(f"Uptown blocks {sorted(blocks)}")
    batch = Batch()
    n_built = 0
    order = sorted(blocks, key=lambda bl: (OP.seed(bl), bl))
    for block in order:
        if n_built >= MAX_BISTROS:
            break
        rng = random.Random(OP.seed(block) + 1045)
        placed = 0
        for cx, cy, yaw in candidates(block, rng):
            if placed >= PER_BLOCK or n_built >= MAX_BISTROS:
                break
            name = BISTRO_NAMES[n_built % len(BISTRO_NAMES)]
            mk = AWNING_COLOURS[n_built % len(AWNING_COLOURS)]
            local = Batch()
            try:
                if build_bistro(local, clear, rng, block, cx, cy, yaw, name, n_built + 1, mk,
                                f"bistro {block}"):
                    batch.merge(local)
                    placed += 1
                    n_built += 1
            except Exception as e:  # noqa: BLE001
                log(f"FAILED bistro on {block}, nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
                SKIPPED.append(f"bistro {block} (error)")
        log(f"{block}: {placed} bistros (running total {n_built})")
    batch.flush()
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())) or "nothing"))
    log(f"bistros: {n_built}")
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    if n_built == 0:
        log("Uptown forecourts have no clear room for corner bistros right now; nothing built.")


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
