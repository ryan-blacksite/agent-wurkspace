"""par_chocolate_cafes (job 794): Chocolate and dessert cafes on the luxury streets.

SWARM.md job table, row 794, word for word:
"| 794 | `par_chocolate_cafes` | Chocolate and dessert cafes on the luxury streets: glass shopfronts,
terrace tables, a dessert counter | `pchcx_` | `City/Paradise/DessertCafes` |  | open |"

The governing text (RULES.md "City build-out rules" and SWARM.md Dec 13 utopia / paradise layer 7):
- Additions only. Never replace, move, hide or delete anything already built. The only actors destroyed
  are this job's own `pchcx_` prefix, at the start of the run. This job lists no hide-not-delete actors,
  so it hides nothing.
- Every spot checked first with `city_clear.Clearance(own_prefix="pchcx_")`; blocked, steep or
  ungrounded spots are skipped and logged. Things stand on `clear.ground(x, y)`, never a guessed height.
  After a footprint passes, it is claimed.
- Paradise layer 7 (777-796): own prefix and folder, invented names, no people, no real brands, no
  browns on furniture or facades, never Ryan's tower, clear of every earlier job's pieces. No final pass.
- The utopia rule: add places to sit and talk, never tear out. A chocolate cafe is exactly that: a glass
  shopfront people can see into, a dessert counter to stand at, and terrace tables outside.

What it builds (label prefix pchcx_, folder City/Paradise/DessertCafes; engine shapes and existing
materials only, no new assets, nothing saved):
The luxury streets are Uptown (Rodeo Drive, district_plan theme "uptown", blocks from
`district_plan.theme_blocks`) and Fashion Row (theme "fashion"). This script searches those blocks, in a
fixed seeded order, for a clear 30 m x 20 m site kept inside its block line, and builds up to four
freestanding chocolate cafes (one per block, skipping blocks whose theme use is parking):
- a level stone pad (structural slab skirted down past the lowest ground sample, 1 m paving flags,
  stone kerb ring, grass apron) so nothing floats on a slope;
- a low glass shopfront hall (stone end walls, pale back wall, full-height glass front with slim black
  mullions, glazed entry doors, deep roof slab with a lit invented-name fascia band);
- inside: a long dessert counter (dark stone front, brass trim and foot rail, pale top) with a framed
  glass display case holding two trays of chocolates, three cake stands, cups and pendants; a back-wall
  gift shelf with boxed chocolates and jars; a menu board; three counter stools; two round cafe tables
  with chairs, cake plates and cups;
- the terrace in front: three round tables with bistro chairs under a freestanding cream/green awning
  pergola (no facade is ever touched), a grey armchair pair with side table and floor lamp, stone
  planters, two lantern posts joined by a sagging festoon span, a bench, an A-frame menu stand, and a
  lit blade sign with the cafe's invented name at the walk.
Candidates per block are tried in a fixed order (open centre first, then turned/shifted). Every
footprint passes `is_clear()` before anything is queued there and is claimed after. A spot that is
blocked, steep (ground varies over 100 cm under the pad) or has no ground is skipped and logged; if no
block fits, the run logs that and ends cleanly. Repeated parts are instanced (one
InstancedStaticMeshComponent actor per part, mesh and material); real point lights are three per cafe
and cast no shadows; bulbs, lantern glass and glow strips are emissive materials. Materials are loaded
before anything is destroyed, so a missing material stops the run with the old pchcx_ build intact.

Run in the live editor (PC session only, after the Uptown and Fashion Row district jobs):
    py "Scripts/par_chocolate_cafes.py"
Log: par_chocolate_cafes.txt next to this script. Safe to re-run: it destroys every pchcx_ actor first
(after the existing-material check passes) and then rebuilds the same cafes.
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

P = "pchcx_"
FOLDER = "City/Paradise/DessertCafes"
THEMES = ("uptown", "fashion")   # the luxury streets: Rodeo Drive Uptown and Fashion Row

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
SG = "/Game/City/Signage/"
PL = "/Game/City/Plazas/"
PD = "/Game/Bay/ParkDetail/"
RB = "/Game/City/RealBuildings/"

# Existing materials only, first choice first. A key with no loadable path stops the run before anything
# is destroyed (RULES checklist item 8). Every path was checked against unreal/Content on this branch.
MATS = {
    "stone": [SF + "MI_SF_Stone", PL + "M_PLZ_Stone"],
    "pale": [SF + "MI_SF_PaleStone", PL + "M_PLZ_White"],
    "concrete": [PL + "M_PLZ_Concrete"],
    "pavers": [LX + "M_Lifex_PaverField"],
    "black": [LX + "M_Lifex_Black"],
    "dark_metal": [SF + "MI_SF_BlackMetal"],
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
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "table_top": [LX + "M_Lifex_TableTop", SF + "MI_SF_PaleStone"],
    "sweet_cream": [LX + "M_Lifex_FlowerWhite", LX + "M_Lifex_UmbCream"],
    "sweet_red": [LX + "M_Lifex_FlowerRed"],
    "sweet_sage": [LX + "M_Lifex_UmbSage"],
    "sweet_navy": [LX + "M_Lifex_UmbNavy"],
    "sweet_gold": [SF + "MI_SF_BrassGold"],
    "sweet_dark": [SF + "MI_SF_BlackStone", SG + "M_SGN_Charcoal"],
    "awning_cream": [SF + "MI_SF_AwningCream"],
    "awning_green": [SF + "MI_SF_AwningGreen"],
    "lantern": [RB + "M_RB_Lantern"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "grass": [PD + "MI_ParkX_Grass"],
}

# Invented cafe names only (never a real street or business).
SHOP_NAMES = ["Cacao & Cream", "Velvet Truffle", "The Gilded Truffle", "Noir Cacao",
              "Cocoa Atelier", "Maison Cacao", "The Chocolate Hour", "Golden Cacao"]

# Colours of the chocolates and gift boxes in the display case and on the shelves. Small food pieces
# only; furniture and facades stay white/grey/black/brass with no browns.
SWEET_KEYS = ("sweet_dark", "sweet_cream", "sweet_red", "sweet_sage", "sweet_navy", "sweet_gold")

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

SITE_W = 3000.0        # dressed site width (hall + terrace + planting edge)
SITE_D = 2000.0        # dressed site depth
MAX_SHOPS = 4
MAX_SLOPE = 100.0      # ground variation allowed under one pad (cm); more than this: skip the lot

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


NO_SHADOW = ("pavers", "glow", "bulb", "lantern", "wire", "glass", "bloom", "flower", "drum", "sweet_cream")


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights that go with
    them. flush() makes one ISM actor per queue. A place builds into its own Batch, merged only if it
    succeeds."""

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

    def sub(self, lx, ly, yaw=0.0, dz=0.0):
        """A frame at a local spot, turned yaw degrees more, dz above this frame's oz."""
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + dz, self.yaw + yaw)


def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def in_block(block, x0, x1, y0, y1, keep=60.0):
    """True when the box is inside its own block, `keep` cm inside the block line (never in a street, a
    sidewalk or another district)."""
    r = BLOCKS_INFO.get(block)
    return (r is not None and x0 >= r[0] + keep and x1 <= r[1] - keep
            and y0 >= r[2] + keep and y1 <= r[3] - keep)


def in_riverwalk(x0, x1, y0, y1):
    """True when the box meets the River Walk ground (district_plan.RW_SITE). Uptown and Fashion Row
    blocks are far from it, but the check is cheap insurance."""
    r = DP.RW_SITE
    return x0 < r[1] and r[0] < x1 and y0 < r[3] and r[2] < y1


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
    if in_riverwalk(x0, x1, y0, y1):
        log(f"skip {what}: River Walk ground")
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
            f.box("flag", mk, lx, ly, -3.5, 0.0, fx - joint, fy - joint)
    bump("paving flags", nx * ny)


def pad(b, cx, cy, top, low, yaw):
    """The cafe's ground in a yawed frame (origin at the footprint centre, oz at the flag top): grass
    apron, structural stone slab skirted down past the lowest sample, paving flags, and a kerb ring.
    Returns the flag top (top), which everything else stands on."""
    f = Frame(b, cx, cy, top, yaw)
    low_rel = low - top                      # lowest sampled ground relative to the flag top (<= -2)
    gw, gd = SITE_W + 600.0, SITE_D + 600.0  # grass apron past the kerb
    f.box("apron_soil", "soil", 0.0, 0.0, low_rel - 30.0, -9.0, gw, gd)
    f.box("apron_grass", "grass", 0.0, 0.0, -9.0, -6.0, gw, gd)
    f.box("pad_slab", "stone", 0.0, 0.0, low_rel - 30.0, -3.0, SITE_W, SITE_D)
    laid_flags(f, SITE_W, SITE_D)
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    f.box("kerb_n", "kerb", 0.0, hd - 15.0, low_rel - 30.0, 20.0, SITE_W, 30.0)
    f.box("kerb_s", "kerb", 0.0, -hd + 15.0, low_rel - 30.0, 20.0, SITE_W, 30.0)
    f.box("kerb_e", "kerb", hw - 15.0, 0.0, low_rel - 30.0, 20.0, 30.0, SITE_D - 60.0)
    f.box("kerb_w", "kerb", -hw + 15.0, 0.0, low_rel - 30.0, 20.0, 30.0, SITE_D - 60.0)
    bump("pads")
    return top


# ------------------------------------------------------------------ small pieces (in a Frame, z from oz)


def gift_shelf(f, rng, lx, ly, z0, length):
    """A tall back-wall shelf facing local +y of its frame: dark uprights, back panel, five shelves,
    and on them gift boxes with lids and jars of dark chocolates. Boxes sit 0.5 cm into their shelf."""
    sf = f.sub(lx, ly, 0.0, z0)
    H, DEPTH = 240.0, 36.0
    nsec = max(2, int(length / 150.0))
    sec = length / nsec
    for s in range(nsec + 1):
        x = -length / 2.0 + s * sec
        sf.box("shelf_upright", "shelf", x, 0.0, -2.0, H, 5.0, DEPTH)
        sf.box("shelf_upright_cap", "brass", x, 0.0, H, H + 6.0, 7.0, DEPTH + 2.0)
    sf.box("shelf_plinth", "shelf", 0.0, 0.0, -2.0, 12.0, length, DEPTH + 4.0)
    sf.box("shelf_back", "shelf", 0.0, -DEPTH / 2.0 + 2.0, 12.0, H, length, 3.0)
    sf.box("shelf_cornice", "brass", 0.0, 0.0, H + 6.0, H + 12.0, length + 4.0, DEPTH + 6.0)
    levels = [14.0, 60.0, 106.0, 152.0, 198.0]
    for lv in levels:
        sf.box("shelf_board", "shelf", 0.0, 0.0, lv - 3.0, lv, length, DEPTH - 4.0)
    for lv in levels[1:]:
        sf.box("shelf_strip", "drum_glow", 0.0, 2.0, lv - 5.0, lv - 3.0, length - 20.0, DEPTH - 12.0)
    for s in range(nsec):
        x0 = -length / 2.0 + s * sec + 8.0
        for lv in levels:
            x = x0 + rng.uniform(0.0, 6.0)
            while x < x0 + sec - 30.0:
                if rng.random() < 0.4:      # a glass jar of dark chocolates with a brass lid
                    sf.cyl("shelf_jar_fill", "sweet_dark", x + 9.0, 2.0, lv - 0.5, lv + 17.0, 6.0)
                    sf.cyl("shelf_jar", "glass", x + 9.0, 2.0, lv - 0.5, lv + 19.0, 7.5)
                    sf.cyl("shelf_jar_lid", "brass", x + 9.0, 2.0, lv + 19.0, lv + 23.0, 8.0)
                    x += 24.0
                else:                       # a gift box with a lid and a ribbon strip
                    bw = rng.uniform(26.0, 38.0)
                    bh = rng.uniform(12.0, 18.0)
                    mk = rng.choice(SWEET_KEYS)
                    sf.box("gift_box", mk, x + bw / 2.0, 2.0, lv - 0.5, lv + bh, bw, 24.0)
                    sf.box("gift_lid", mk, x + bw / 2.0, 2.0, lv + bh - 0.5, lv + bh + 3.0, bw + 2.0, 26.0)
                    sf.box("gift_ribbon", "brass", x + bw / 2.0, 2.0, lv + bh + 3.0, lv + bh + 4.2, 6.0, 27.0)
                    x += bw + rng.uniform(3.0, 9.0)
    bump("gift shelves")


def chocolate_row(cf, rng, lx0, lx1, ly, z_top):
    """One row of domed chocolates on a tray top at z_top: small ellipsoids in varied non-brown colours,
    sunk 0.5 cm into the tray."""
    x = lx0
    n = 0
    while x < lx1 - 8.0:
        cf.ell("display_choc", rng.choice(SWEET_KEYS), x + 5.0, ly, z_top + 2.5, 5.5, 4.5, 3.0,
               yaw=rng.uniform(-15.0, 15.0))
        x += rng.uniform(13.0, 17.0)
        n += 1
    bump("display chocolates", n)


def dessert_counter(f, rng, lx, ly, z0, tag=""):
    """The dessert counter facing local +y of its frame (stools on the +y side): dark stone front with
    brass trim, pale top, a framed glass display case with two trays of chocolates, three cake stands,
    cups, three stools and three pendants."""
    cf = f.sub(lx, ly, 0.0, z0)
    W = 940.0
    cf.box("dc_front", "counter_front", 0.0, 0.0, -2.0, 104.0, W, 56.0)
    cf.box("dc_panel", "black", 0.0, 28.5, 14.0, 92.0, W - 40.0, 2.0)
    cf.box("dc_trim", "brass", 0.0, 28.5, 88.0, 92.0, W - 40.0, 2.5)
    cf.box("dc_top", "pale", 0.0, 0.0, 104.0, 110.0, W + 20.0, 84.0)
    cf.box("dc_rail", "brass", 0.0, 44.0, 20.0, 26.0, W - 20.0, 4.0)
    # framed glass display case on the back half of the top: pane front/back/top/ends, brass edges
    case_ly = -16.0
    cf.box("case_front", "glass", 0.0, case_ly + 18.5, 112.0, 152.0, 874.0, 3.0)
    cf.box("case_back", "glass", 0.0, case_ly - 18.5, 112.0, 152.0, 874.0, 3.0)
    cf.boxc("case_top", "glass", 0.0, case_ly - 1.0, 150.5, 874.0, 38.0, 3.0)
    for sx in (-1.0, 1.0):
        cf.box("case_end", "glass", sx * 438.5, case_ly, 112.0, 152.0, 3.0, 40.0)
    cf.box("case_edge_b", "brass", 0.0, case_ly + 20.0, 110.0, 113.0, 884.0, 2.5)
    cf.box("case_edge_t", "brass", 0.0, case_ly + 20.0, 149.0, 152.0, 884.0, 2.5)
    cf.box("case_tray_low", "shelf", 0.0, case_ly, 109.5, 113.0, 840.0, 34.0)
    for ly2 in (case_ly - 11.0, case_ly, case_ly + 11.0):
        chocolate_row(cf, rng, -415.0, 415.0, ly2, 113.0)
    for sx in (-400.0, 400.0):
        cf.box("case_shelf_leg", "shelf", sx, case_ly, 113.0, 130.0, 4.0, 30.0)
    cf.box("case_shelf", "shelf", 0.0, case_ly, 130.0, 131.5, 840.0, 34.0)
    for ly2 in (case_ly - 11.0, case_ly, case_ly + 11.0):
        chocolate_row(cf, rng, -415.0, 415.0, ly2, 131.5)
    # three cake stands on the front half of the top, with cups between them
    for gx in (-300.0, 0.0, 300.0):
        cf.cyl("stand_foot", "brass", gx, 20.0, 109.5, 112.0, 9.0)
        cf.cyl("stand_stem", "brass", gx, 20.0, 112.0, 128.0, 1.6)
        cf.cyl("stand_plate", "pale", gx, 20.0, 128.0, 130.0, 13.0)
        cf.cyl("cake_body", "sweet_cream", gx, 20.0, 129.5, 139.0, 10.0)
        cf.cyl("cake_top", "sweet_red", gx, 20.0, 139.0, 142.0, 10.2)
        cf.ell("cake_cherry", "sweet_red", gx, 20.0, 143.5, 2.6, 2.6, 2.6)
    for gx in (-150.0, 150.0):
        cf.cyl("dc_cup", "sweet_cream", gx, 24.0, 109.5, 116.5, 3.5)
    # stools on the front (+y) side, cups and pendants over the counter
    for i in range(3):
        sx = -280.0 + i * 280.0
        cf.cyl("dc_stool", "charcoal", sx, 105.0, 58.0, 64.0, 17.0)
        cf.cyl("dc_stool_stem", "black", sx, 105.0, -2.0, 58.0, 2.6)
        cf.cyl("dc_stool_foot", "brass", sx, 105.0, 12.0, 15.0, 14.0)
    for sx in (-300.0, 0.0, 300.0):
        cf.cyl("dc_cord", "black", sx, 0.0, 286.0, 360.0, 1.2)  # shade top into the hall ceiling (340): never floating
        cf.cyl("dc_shade", "brass", sx, 0.0, 262.0, 288.0, 22.0)
        cf.ell("dc_bulb", "bulb_warm", sx, 0.0, 258.0, 4.0, 4.0, 6.0)
    bump("dessert counters")


def bistro_chair(ff):
    """A bistro chair facing +x of its frame: seat, back, back rail and four legs into the seat."""
    ff.box("ch_seat", "black", 0.0, 0.0, 43.0, 46.0, 42.0, 40.0)
    ff.box("ch_seat_cushion", "charcoal", 0.0, 0.0, 46.0, 48.5, 40.0, 38.0)
    ff.box("ch_back", "black", -19.0, 0.0, 46.0, 88.0, 3.0, 38.0)
    ff.box("ch_back_rail", "brass", -21.5, 0.0, 84.0, 88.0, 2.0, 38.0)
    for dx, dy in ((-17.0, -16.0), (-17.0, 16.0), (17.0, -16.0), (17.0, 16.0)):
        ff.box("ch_leg", "black", dx, dy, -0.5, 43.5, 2.5, 2.5)  # 0.5 into the floor: never floating


def cafe_table(ff, rng, chairs=2):
    """A round cafe table (frame oz at the support top) with chairs facing it, a dessert plate and a cup
    on the pale stone top."""
    ff.cyl("ct_top", "table_top", 0.0, 0.0, 69.5, 73.5, 38.0)
    ff.cyl("ct_edge", "brass", 0.0, 0.0, 68.0, 70.0, 40.0)
    ff.cyl("ct_stem", "black", 0.0, 0.0, 2.0, 68.0, 3.0)
    ff.cyl("ct_foot", "black", 0.0, 0.0, -0.5, 2.0, 22.0)
    ff.cyl("ct_plate", "pale", -12.0, 14.0, 73.0, 75.0, 11.0)   # 0.5 into the top: sits on it
    ff.box("ct_cake", "sweet_cream", -12.0, 14.0, 74.5, 81.0, 12.0, 10.0)
    ff.box("ct_cake_top", "sweet_red", -12.0, 14.0, 81.0, 83.0, 12.4, 10.4)
    ff.cyl("ct_cup", "sweet_cream", 14.0, -12.0, 73.0, 80.0, 3.8)
    ff.cyl("ct_vase", "sweet_sage", 10.0, 16.0, 73.0, 80.0, 2.2)
    ff.ell("ct_flower", "flower_red", 10.0, 16.0, 83.0, 4.0, 4.0, 4.0)
    for k in range(chairs):
        a = k * 360.0 / chairs + rng.uniform(-14.0, 14.0)
        cf = ff.sub(*rel(0.0, 0.0, a, 64.0, 0.0), yaw=a + 180.0)   # each chair faces the table
        bistro_chair(cf)
    bump("cafe tables")


def armchair(f, lx, ly, z0, yaw=0.0, cushion="concrete"):
    """A grey lounge armchair facing +x of its frame: charcoal body, light grey cushions, dark legs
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
    """A small round side table: dark pedestal, pale stone top, a gift box and a cup on top."""
    tf = f.sub(lx, ly, 0.0, z0)
    tf.cyl("st_foot", "black", 0.0, 0.0, -2.0, 2.0, 24.0)
    tf.cyl("st_stem", "black", 0.0, 0.0, 2.0, 52.0, 3.0)
    tf.cyl("st_top", "pale", 0.0, 0.0, 52.0, 57.0, 30.0)
    tf.cyl("st_rim", "brass", 0.0, 0.0, 50.5, 53.0, 31.0)
    tf.box("st_box", rng.choice(SWEET_KEYS), -6.0, 4.0, 56.5, 68.5, 24.0, 18.0, yaw=rng.uniform(-12.0, 12.0))
    tf.box("st_box_lid", rng.choice(SWEET_KEYS), -6.0, 4.0, 68.5, 71.5, 26.0, 20.0, yaw=rng.uniform(-12.0, 12.0))
    tf.cyl("st_cup", "sweet_cream", 14.0, -10.0, 56.5, 63.5, 3.5)
    bump("side tables")


def floor_lamp(f, lx, ly, z0):
    """A floor lamp: dark base and stem, glowing drum shade, warm bulb inside."""
    f.cyl("fl_base", "black", lx, ly, z0 - 2.0, z0 + 3.0, 16.0)
    f.cyl("fl_stem", "dark_metal", lx, ly, z0 + 3.0, z0 + 150.0, 2.2)
    f.cyl("fl_shade", "drum_glow", lx, ly, z0 + 148.0, z0 + 176.0, 20.0)
    f.cyl("fl_cap", "black", lx, ly, z0 + 176.0, z0 + 180.0, 20.5)
    f.ell("fl_bulb", "bulb_warm", lx, ly, z0 + 160.0, 4.0, 4.0, 6.0)
    bump("floor lamps")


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


def menu_stand(f, lx, ly, yaw=0.0):
    """An A-frame menu stand facing local +x of its turn: two board panels meeting at a hinge bar, a
    cream panel on the front face with dark menu lines pitched flush with the board. Its frame stands
    on the terrace stone (the caller puts the sub-frame 0.5 cm up)."""
    mf = f.sub(lx, ly, yaw, 0.5)
    mf.boxc("menu_board_front", "black", 12.0, 0.0, 43.0, 3.0, 58.0, 88.0, pitch=12.0)
    mf.boxc("menu_board_back", "black", -12.0, 0.0, 43.0, 3.0, 58.0, 88.0, pitch=-12.0)
    mf.boxc("menu_hinge", "brass", 0.0, 0.0, 85.0, 5.0, 62.0, 5.0)
    pcx, pcz = 12.0 + 2.2 * math.cos(math.radians(12.0)), 43.0 + 2.2 * math.sin(math.radians(12.0))
    mf.boxc("menu_panel", "sweet_cream", pcx, 0.0, pcz, 1.2, 50.0, 74.0, pitch=12.0)
    for h in (-24.0, -8.0, 8.0, 24.0):
        lx2 = pcx + 1.1 * math.cos(math.radians(12.0)) - h * math.sin(math.radians(12.0))
        lz2 = pcz + 1.1 * math.sin(math.radians(12.0)) + h * math.cos(math.radians(12.0))
        mf.boxc("menu_line", "black", lx2, 0.0, lz2, 0.8, 38.0, 2.2, pitch=12.0)
    bump("menu stands")


# ------------------------------------------------------------------ the shop
HALL_W, HALL_D, HALL_H = 1800.0, 900.0, 340.0


def hall(b, hx, hy, pz, yaw, shop_name, rng, tag):
    """The low glass shopfront hall at the back of the site: stone end walls, pale back wall, glass
    front with slim black mullions, deep roof slab with a lit name band, glazed entry doors, and
    inside: the dessert counter, the gift shelf, and two cafe tables."""
    f = Frame(b, hx, hy, pz, yaw)
    W, D, H = HALL_W, HALL_D, HALL_H
    f.box("hall_floor", "stone", 0.0, 0.0, -6.0, 0.5, W + 120.0, D + 120.0)
    f.box("hall_floor_in", "pale", 0.0, 0.0, 0.5, 4.5, W, D)
    f.box("hall_roof", "concrete", 0.0, 0.0, H, H + 36.0, W + 160.0, D + 160.0)
    f.box("hall_roof_edge", "black", 0.0, 0.0, H - 26.0, H, W + 164.0, D + 164.0)
    f.box("hall_fascia", "black", 0.0, D / 2.0 + 76.0, H - 78.0, H - 26.0, W - 200.0, 6.0)
    f.box("hall_band", "glow_warm", 0.0, D / 2.0 + 79.5, H - 70.0, H - 34.0, W - 280.0, 1.5)
    f.text(f"hall_name_{tag}", shop_name, 0.0, D / 2.0 + 82.0, H - 52.0, 20.0, (40, 40, 40), yaw=90.0)
    # stone end walls; pale back wall; glass front with slim black mullions
    for sx in (-1.0, 1.0):
        f.box("hall_end", "stone", sx * (W / 2.0 - 30.0), 0.0, 4.0, H - 26.0, 60.0, D)
        f.box("hall_end_cap", "brass", sx * (W / 2.0 - 30.0), 0.0, H - 40.0, H - 26.0, 64.0, D + 4.0)
    f.box("hall_back", "pale", 0.0, -D / 2.0 + 30.0, 4.0, H - 26.0, W - 120.0, 60.0)
    f.box("hall_glass", "glass", 0.0, D / 2.0 - 4.0, 4.0, H - 26.0, W - 120.0, 3.0)
    f.box("hall_sill", "black", 0.0, D / 2.0 - 4.0, 4.0, 22.0, W - 120.0, 8.0)
    f.box("hall_head", "black", 0.0, D / 2.0 - 4.0, H - 44.0, H - 26.0, W - 120.0, 8.0)
    # lit backdrop panels inside the glass, standing on the floor and flanking the entry doors
    # (the door zone stays open, so the way in reads clear through the glass)
    for sx in (-1.0, 1.0):
        f.box("hall_glow", "drum_glow", sx * 560.0, D / 2.0 - 40.0, 4.0, 280.0, 480.0, 1.5)
    n = 7
    for i in range(n + 1):
        mx = -W / 2.0 + 60.0 + i * ((W - 120.0) / n)
        f.box("hall_mull", "black", mx, D / 2.0 - 4.0, 22.0, H - 44.0, 10.0, 8.0)
    # entry doors centred on the front glass, set proud so no face is coplanar
    f.box("hall_door_l", "glass_upper", -90.0, D / 2.0 - 1.5, 4.0, 290.0, 84.0, 3.0)
    f.box("hall_door_r", "glass_upper", 90.0, D / 2.0 - 1.5, 4.0, 290.0, 84.0, 3.0)
    f.box("hall_door_frame", "brass", 0.0, D / 2.0 - 1.5, 4.0, 296.0, 8.0, 8.0)
    for dx in (-180.0, 180.0):
        f.box("hall_pull", "brass", dx, D / 2.0 + 4.0, 120.0, 220.0, 4.0, 4.0)
    # inside: gift shelf along the back wall (west of centre), dessert counter east of centre facing
    # the door, two cafe tables west, menu board over the counter on the back wall (east of the shelf,
    # 0.5 cm into the wall face at ly -390, so it never floats and the shelf never hides it)
    gift_shelf(f, rng, -330.0, -D / 2.0 + 105.0, 4.5, 1000.0)
    dessert_counter(f, rng, 280.0, -40.0, 4.5, tag=tag)
    f.box("dc_menu", "black", 520.0, -D / 2.0 + 60.5, 215.0, 270.0, 560.0, 2.0)
    f.box("dc_menu_edge", "brass", 520.0, -D / 2.0 + 60.5, 211.0, 215.0, 564.0, 2.5)
    f.text(f"dc_menu_text_{tag}", "TRUFFLES  CAKE  COFFEE", 520.0, -D / 2.0 + 63.0, 242.0, 11.0,
           (255, 226, 186), yaw=90.0)
    for tx, ty, tyaw in ((-580.0, -140.0, 20.0), (-580.0, 170.0, 130.0)):
        tf = f.sub(tx, ty, tyaw, 4.5)
        cafe_table(tf, rng, chairs=2)
    f.light(f"shop_light_hall_{tag}", 0.0, 120.0, 295.0, 220.0, 900.0, (255, 195, 130))
    f.light(f"shop_light_counter_{tag}", 280.0, -40.0, 295.0, 180.0, 700.0, (255, 200, 140))
    bump("halls")


def terrace(b, tx, ty, pz, yaw, shop_name, rng, tag):
    """The terrace in front of the hall: tables under an awning pergola, a grey armchair pair,
    planters, lantern posts with a festoon span, a bench, a menu stand, and the blade sign."""
    f = Frame(b, tx, ty, pz, yaw)
    # the pale stone starts 2 cm past the hall floor's front edge: butted, never coplanar
    f.box("ter_stone", "pale", 0.0, 0.0, -2.0, 0.5, 2800.0, 780.0)
    awning_mk = rng.choice(("awning_cream", "awning_green"))
    # built in a frame turned 180 degrees, so the valance and its bulbs face the walk (+ly), not the hall
    pf = f.sub(-450.0, -110.0, 180.0)
    awning_pergola(pf, rng, 0.0, -135.0, 1300.0, awning_mk)
    for lx in (-850.0, -450.0, -50.0):
        tf = f.sub(lx, -120.0, rng.choice((0.0, 90.0)), 0.5)
        cafe_table(tf, rng, chairs=2)
    armchair(f, 750.0, -180.0, 0.5, yaw=90.0)
    armchair(f, 750.0, 40.0, 0.5, yaw=-90.0)
    side_table(f, 750.0, -70.0, 0.5, rng)
    floor_lamp(f, 900.0, 140.0, 0.5)
    for px, py in ((-1300.0, -340.0), (1300.0, -340.0)):
        planter_box(f, rng, px, py, 0.5, yaw=90.0 if px < 0 else -90.0, width=170.0)
    tops = []
    for lx in (-1150.0, 1150.0):
        t = lantern_post(f, lx, 320.0, h=300.0)
        tops.append(t)
    festoon_span(f, tops[0], tops[1], sag=60.0)
    bench(f, 150.0, 350.0, -90.0)
    menu_stand(f, 1050.0, -260.0, yaw=90.0)   # front faces the walk (+ly of the terrace frame)
    # blade sign on two posts beside the terrace, facing the walk
    bf = f.sub(-1350.0, 180.0)
    for sy in (-110.0, 110.0):
        bf.box("blade_post", "black", 0.0, sy, -2.0, 250.0, 10.0, 10.0)
    bf.box("blade_board", "black", 0.0, 0.0, 240.0, 320.0, 10.0, 260.0)
    bf.box("blade_face", "glow_warm", 5.5, 0.0, 248.0, 312.0, 1.0, 246.0)
    bf.text(f"blade_name_{tag}", shop_name, 7.5, 0.0, 280.0, 13.0, (45, 45, 45), yaw=0.0)
    f.light(f"shop_light_ter_{tag}", 0.0, 100.0, 320.0, 200.0, 1100.0, (255, 195, 130))
    bump("terraces")


def build_shop(b, cx, cy, pz, yaw, shop_name, rng, tag):
    """The whole chocolate cafe on its pad frame (centre cx, cy, flag top pz, turned yaw)."""
    f = Frame(b, cx, cy, pz, yaw)
    hx, hy = f.world(0.0, -400.0)
    hall(b, hx, hy, pz, yaw, shop_name, rng, tag)
    tx, ty = f.world(0.0, 500.0)
    terrace(b, tx, ty, pz, yaw, shop_name, rng, tag)
    # planting flanking the hall's back corners, clear of the hall and the terrace stone
    for px in (-1250.0, 1250.0):
        planter_box(f, rng, px, -820.0, 0.0, width=170.0)


def try_site(b, clear, block, shop_name, rng, tag):
    """Try candidate site centres in the block for the chocolate cafe. Returns the centre or None."""
    x0, x1, y0, y1 = OP.block(block)
    cx0, cy0 = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    for lx, ly, yw in ((0.0, 0.0, 0.0), (-1200.0, 0.0, 90.0), (1200.0, 0.0, 90.0),
                       (0.0, -900.0, 0.0), (0.0, 900.0, 0.0)):
        cx, cy = cx0 + lx, cy0 + ly
        r = deck_box(clear, block, cx, cy, SITE_W if yw == 0.0 else SITE_D,
                     SITE_D if yw == 0.0 else SITE_W, yw, 550.0,
                     f"chocolate cafe {block} ({shop_name})", margin=10.0)
        if r is None:
            continue
        top, low = r
        shop_b = Batch()
        snap = dict(COUNT)
        try:
            pz = pad(shop_b, cx, cy, top, low, yw)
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


def theme_uses(theme, blocks, centre):
    """The whole-block use split the district script makes (same seeds), so this script knows which
    block is parking. Mirrors the use split in the district and life scripts."""
    mix = DP.THEMES[theme]
    n = len(blocks)
    exact = {k: v * n for k, v in mix.items() if v > 0}
    counts = {k: max(1, int(math.floor(x))) for k, x in exact.items()}
    while sum(counts.values()) > n:
        over = [k for k in counts if counts[k] > 1]
        if not over:
            break
        k = max(over, key=lambda kk: counts[kk] - exact[kk])
        counts[k] -= 1
    while sum(counts.values()) < n:
        k = max(counts, key=lambda k: exact[k] - counts[k])
        counts[k] += 1
    uses = []
    for k in mix:
        uses += [k] * counts.get(k, 0)
    random.Random(OP.seed(theme + "-uses")).shuffle(uses)
    out = dict(zip(sorted(blocks, key=OP.seed), uses))
    if "clock_tower" in out.values():
        clock = min(blocks, key=lambda bl: math.hypot(block_centre(bl)[0] - centre[0],
                                                     block_centre(bl)[1] - centre[1]))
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
    all_blocks = []
    uses = {}
    for theme in THEMES:
        blocks = DP.theme_blocks(theme)
        all_blocks += blocks
        uses.update(theme_uses(theme, blocks, DP.DISTRICTS[theme]["centre"]))
        for bl in blocks:
            BLOCKS_INFO[bl] = OP.block(bl)
    bounds = (min(r[0] for r in BLOCKS_INFO.values()), max(r[1] for r in BLOCKS_INFO.values()),
              min(r[2] for r in BLOCKS_INFO.values()), max(r[3] for r in BLOCKS_INFO.values()))
    log(f"luxury blocks {sorted(all_blocks)}; district bounds {bounds}")
    log("uses: " + ", ".join(f"{bl}={uses[bl]}" for bl in sorted(all_blocks, key=OP.seed)))
    batch = Batch()
    names = list(SHOP_NAMES)
    random.Random(OP.seed(P + "names")).shuffle(names)
    built = []                  # (block, name, cx, cy)
    # fixed seeded order across both luxury districts, so the four cafes spread over both streets
    order = sorted(all_blocks, key=lambda bl: (OP.seed(P + bl), bl))
    for block in order:
        if len(built) >= MAX_SHOPS:
            break
        if uses.get(block) == "parking":
            log(f"{block} (parking): skipped, the parking block stays as built")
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
            log(f"{block} ({uses.get(block)}): no clear room for a chocolate cafe")
    batch.flush()
    log(f"shops built: {len(built)}/{MAX_SHOPS} " +
        (", ".join(f"'{n}' on {b}" for b, n, _, _ in built) or "none"))
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())) or "nothing"))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    if not built:
        log("Uptown and Fashion Row have no clear room for chocolate cafes right now; nothing built.")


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
