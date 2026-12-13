"""neon_infill: job 86 of the office swarm. The Neon District: fill empty lots (a night market
hall, smaller clubs, a late-night diner).

SWARM.md job 86, word for word:
    "| 86 | `neon_infill` | The Neon District: fill empty lots (a night market hall, smaller clubs, a
    late-night diner) | `neix_` | `Bay/East/Infill` | 43 | open |"

Wave 2 layer-1 rules (SWARM.md "Wave 2 (Ryan, Dec 12 night): jobs 80-111, in three layers"), word for word:
    "1. **District buildings (80-86):** fill what the district jobs left empty. Find empty blocks at run time: a block
    where `city_clear.Clearance` finds no building is empty; never guess. Build on `district_plan.theme_blocks(...)`
    with that district's theme and the same rules as 35-39 (`EDGE_KEEP`, plinths, skip steep lots). If the district's
    own script isn't on main yet, read it on its branch (`swarm/out_north`, `swarm/out_south`, `swarm/out_west`) and
    build against it."

The Neon District is the east pad across the bay (district_plan: "The Neon District (Dec 12: moved across the bay
to the east pad, jobs 42-44 and 69-71)"), so `theme_blocks("neon")` raises and the blocks come from job 42's
`bayx_east_blocks.json` instead (the same file job 43 builds on). Job 43 is on main; its podiums fill the SW, SE and
NW blocks, the globe block belongs to job 69 and the canal corridor to job 71. This script keeps all of that: it
skips the globe block by name and anything overlapping the canal corridor, probes every other block with one
`city_clear.Clearance` (own prefix `neix_`, `allow_water=True` like jobs 42/43 because the pad stands in the bay),
and builds only on a block where the inset rect is clear from the lot top to 15 m up. An occupied block is logged
with what is in the way and skipped. A block whose traced lot top is missing, wet or spread over 6 cm is skipped
(the pad is a flat slab, so this only fires when something is wrong).

What an empty block gets (label prefix neix_, folder Bay/East/Infill, new materials only in
/Game/Bay/East/Infill; invented names only, never real brands):
- SW: the night market hall ("NEON NIGHT MARKET"): a single-storey hall, white piers and glass between, a high
  monitor roof band glowing teal, two rows of stalls inside (counter, posts, canvas canopy with a neon trim, warm
  pendant), a lit sign, a roof parapet with a pink light line, and a paved forecourt with palms.
- SE: two smaller clubs side by side ("STATIC" in black glass with pink fins, "GLASSHOUSE" with a teal lattice on
  dark glass): the club module of job 43 (fascia, glass, lit room with a bar, sign), each its own look, parapet
  roofs with neon edges, forecourt planters.
- NW: the late-night diner ("AFTERGLOW DINER"): wraparound glass, a white fascia band with a pink neon edge, a
  counter with stools and banquettes inside, a paved terrace with umbrella tables, lit sign.
Any other empty block gets the smaller-clubs pair (the most generic neon use). Every building stands 3 m inside
its block line like job 43's podiums, tops stay under 10 m above the lot, and every box is clearance-checked and
claimed. Whites, greys, glass, brushed and dark metal, neon teal, pink, violet, ice and warm gold; no browns, no
red light, no real names or brands. Exteriors plus lit interiors seen through the glass; no people.

Rules kept:
- Additions only: destroys only its own neix_* actors at the start and touches nothing else. Hides nothing.
- Every block is checked with city_clear.Clearance (allow_water=True) before it is built and claimed after. All
  pieces also stand on the traced lot top, so nothing lands on open water or floats.
- Needs job 42 in the level and bayx_east_blocks.json next to this script; stops with an error if it is missing.
  Nothing is built in the canal corridor, on the streets, sidewalks or promenades, or on the globe block.

No save step: whoever reviews the result saves it.
Run in the live editor (the PC session only, as RULES.md says), after job 43:
    py "Scripts/neon_infill.py"
Log: neon_infill.txt next to this script.
Dev aid: NEIX_PLAN_ONLY=1 python3 neon_infill.py [blocks.json] lays everything out without Unreal and prints
the counts and the layout checks (checks only; builds nothing).
"""
import json
import math
import os
import random
import sys
import traceback

try:
    import unreal
except ImportError:          # only for NEIX_PLAN_ONLY outside the editor
    unreal = None

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
PLAN_ONLY = unreal is None or os.environ.get("NEIX_PLAN_ONLY") == "1"
if not PLAN_ONLY:
    import city_clear as CC  # noqa: E402
import district_plan as DP  # noqa: E402

# ------------------------------------------------------------------ names and paths
P = "neix_"
FOLDER = "Bay/East/Infill"
ASSETS = "/Game/Bay/East/Infill"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
BLOCKS_JSON = os.path.join(HERE, "bayx_east_blocks.json")

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
PALM = "/Game/Exterior/Props/SM_ext_palm"          # ~9.5 m palm, pivot at the base
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"        # ~1 m strap-leaf shrub, pivot at the soil

# existing materials only (all on main); the rest are made in ASSETS (see make_materials)
EXISTING = {
    "white": "/Game/Materials/CEO/M_Break_White",
    "black": "/Game/Materials/Eli/M_Eli_MatteBlack",
    "steel": "/Game/City/StreetLife/M_Lifex_BrushedSteel",
    "lightmetal": "/Game/City/RealBuildings/M_RB_LightMetal",
    "marble": "/Game/Materials/Exterior/M_Ext_BlackMarble",
    "ceiling": "/Game/Materials/Exterior/M_Ext_WarmDownlight",
    "warm": "/Game/Materials/Exterior/M_Ext_WarmStrip",
    "deck": "/Game/Materials/Tower/M_Roof_Pavers",
    "membrane": "/Game/Materials/Tower/M_Roof_Membrane",
    "grille": "/Game/Materials/Tower/M_Roof_Grille",
    "soil": "/Game/City/StreetLife/M_Lifex_Soil",
    "pavers": "/Game/City/Grid/MI_Grid_Pavers",
}
# made here: (rgb, roughness, metallic, emissive strength)
FLATS = {
    "glass_dark": ((0.020, 0.028, 0.036), 0.05, 0.85, 0.0),      # coated tower glass, reflective, unlit room behind
    "win_warm": ((1.00, 0.80, 0.58), 0.35, 0.0, 3.2),            # a lit interior seen through the glass
    "win_cool": ((0.80, 0.90, 1.00), 0.35, 0.0, 2.6),            # a lit cool interior
    "win_dim": ((0.30, 0.34, 0.42), 0.30, 0.0, 0.35),           # blinds down, a lamp on somewhere
    "neon_teal": ((0.00, 0.95, 0.85), 0.40, 0.0, 26.0),
    "neon_pink": ((1.00, 0.24, 0.66), 0.40, 0.0, 26.0),
    "neon_violet": ((0.56, 0.30, 1.00), 0.40, 0.0, 24.0),
    "neon_ice": ((0.78, 0.94, 1.00), 0.40, 0.0, 18.0),
    "neon_gold": ((1.00, 0.84, 0.55), 0.40, 0.0, 16.0),          # warm white-gold, never red
    "glow_teal": ((0.00, 0.75, 0.70), 0.50, 0.0, 2.2),           # a club's back wall, seen through its glass
    "glow_pink": ((0.95, 0.30, 0.66), 0.50, 0.0, 2.2),
    "glow_violet": ((0.50, 0.32, 0.95), 0.50, 0.0, 2.2),
    "graphite": ((0.090, 0.095, 0.105), 0.45, 0.30, 0.0),        # dark grey metal panel
    "mirror": ((0.85, 0.87, 0.90), 0.06, 1.0, 0.0),              # mirror steel louvres
    "signpanel": ((0.025, 0.026, 0.030), 0.30, 0.20, 0.0),       # the dark panel behind a sign's letters
    "porcelain": ((0.62, 0.63, 0.64), 0.55, 0.0, 0.0),           # honed pale grey porcelain
    "planter_grey": ((0.20, 0.21, 0.22), 0.80, 0.0, 0.0),       # dark grey fibre-cement planters
    "canvas": ((0.80, 0.81, 0.82), 0.85, 0.0, 0.0),              # white outdoor canvas
}

SIGN_RGB = {"teal": (60, 255, 236), "pink": (255, 92, 190), "violet": (176, 120, 255), "ice": (214, 244, 255),
            "gold": (255, 222, 160)}

# ------------------------------------------------------------------ sizes (cm)
INSET = 300.0          # building stays this far inside the block line, like job 43's podiums
H1 = 650.0             # club/diner ground floor: glass hall, double height
ROOM_D = 650.0         # depth of the lit rooms behind the ground-floor glass
PIER = 60.0            # white pier between bays
FASCIA = 110.0         # sign fascia over the ground-floor glass
GROUND_SPREAD = 6.0    # max spread of the traced lot top over a block
PROBE_H = 1500.0       # empty-block probe: lot top +40 cm to +15 m (covers every infill top plus margin)

WATER_Z = -3750.0

# Which empty block gets which use (the table's parenthetical: market hall, smaller clubs, late-night diner).
# Anything not listed gets the clubs pair, the most generic neon use.
INFILL = {"SW": "market", "SE": "clubs", "NW": "diner"}

L = []
STATS = {}
MADE = {"texts": 0}


def log(msg):
    L.append(str(msg))
    print("NEIX", msg)


def stat(k, n=1):
    STATS[k] = STATS.get(k, 0) + n


# ------------------------------------------------------------------ small helpers
def grow(r, d):
    """Rectangle (x0, x1, y0, y1) grown by d on every side (shrunk when d < 0)."""
    return (r[0] - d, r[1] + d, r[2] - d, r[3] + d)


def _unit(v):
    ln = math.sqrt(sum(c * c for c in v))
    return tuple(c / ln for c in v) if ln > 1e-9 else None


def up_axis(ax, out=None):
    """A unit vector square to the segment direction ax: `out` (or world up) with its part along ax taken away;
    falls back to world up, then to a horizontal square to ax, when that leaves nothing."""
    a = _unit(ax)
    for want in ((out[0], out[1], 0.0) if out is not None else None, (0.0, 0.0, 1.0), (-a[1], a[0], 0.0)):
        if want is None:
            continue
        d = want[0] * a[0] + want[1] * a[1] + want[2] * a[2]
        u = _unit((want[0] - d * a[0], want[1] - d * a[1], want[2] - d * a[2]))
        if u is not None:
            return u
    return (0.0, 0.0, 1.0)


def basis_rotator(ax, up):
    """(roll, pitch, yaw) in degrees of the rotation that takes the box's X axis to ax and its Z axis to up (up
    square to ax)."""
    a = _unit(ax)
    yaw = math.atan2(a[1], a[0])
    pitch = math.atan2(a[2], math.hypot(a[0], a[1]))
    sp, cp, sy, cy = math.sin(pitch), math.cos(pitch), math.sin(yaw), math.cos(yaw)
    z0 = (-sp * cy, -sp * sy, cp)
    y0 = (-sy, cy, 0.0)
    roll = math.atan2(sum(u * v for u, v in zip(up, y0)), sum(u * v for u, v in zip(up, z0)))
    return math.degrees(roll), math.degrees(pitch), math.degrees(yaw)


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


# ------------------------------------------------------------------ instancing
_sds = [None]


def ism_actor(label, sm, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh + material. mat None keeps the mesh's own materials."""
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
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
    comp.set_static_mesh(unreal.load_asset(sm) if isinstance(sm, str) else sm)
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    # the root must match the static ISM, or PIE aborts the attach
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    mel = unreal.MaterialEditingLibrary
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            mel.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


def mat_name(mat):
    """A material's short name for queue keys and labels: the asset name without its M_/MI_/Neix_ prefixes (in plan
    mode the material is already its key in M)."""
    if mat is None:
        return "own"
    if isinstance(mat, str):
        return mat
    n = mat.get_name()
    for pre in ("MI_", "M_", "Neix_"):
        if n.startswith(pre):
            n = n[len(pre):]
    return n


class Batch:
    """Instances queued by (part key, mesh, material); each triple becomes one ISM actor, labelled neix_<key>, or
    neix_<key>_<material> when one part key carries more than one material on the same mesh. In plan mode it also
    records the boxes (for the layout checks) and keeps the queue, so the harness can read which material each
    piece got."""

    def __init__(self):
        self.q = {}
        self.boxes = []          # plan mode: (key, x0, x1, y0, y1, z0, z1) of every piece, rotation ignored
        self.done = {}           # plan mode: (label, material) -> instances, kept after flush for the checks

    def add(self, key, mesh, mat, t, shadow=True):
        self.q.setdefault((key, mesh, mat_name(mat)), (mat, [], shadow))[1].append(t)

    def _put(self, key, mesh, mat, x, y, z, yaw, sx, sy, sz, shadow, bounds=None):
        if PLAN_ONLY:
            r = 50.0 * math.hypot(sx, sy)            # any yaw stays inside this square
            self.boxes.append((key,) + (bounds or (x - r, x + r, y - r, y + r, z - 50.0 * sz, z + 50.0 * sz)))
            self.add(key, mesh, mat, None, shadow)
            return
        self.add(key, mesh, mat, xform(x, y, z, yaw, sx, sy, sz), shadow)

    def box(self, key, mat, x0, x1, y0, y1, z0, z1, shadow=True):
        x0, x1 = sorted((x0, x1))
        y0, y1 = sorted((y0, y1))
        z0, z1 = sorted((z0, z1))
        if x1 - x0 < 0.05 or y1 - y0 < 0.05 or z1 - z0 < 0.05:
            return
        self._put(key, CUBE, mat, (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, 0.0,
                  (x1 - x0) / 100.0, (y1 - y0) / 100.0, (z1 - z0) / 100.0, shadow, (x0, x1, y0, y1, z0, z1))

    def rbox(self, key, mat, r, z0, z1, shadow=True):
        self.box(key, mat, r[0], r[1], r[2], r[3], z0, z1, shadow)

    def ybox(self, key, mat, cx, cy, z0, z1, length, thick, yaw, shadow=True):
        """A box `length` long along yaw and `thick` across, centred on (cx, cy)."""
        if length < 0.05 or thick < 0.05 or z1 - z0 < 0.05:
            return
        bounds = None
        if PLAN_ONLY:
            # exact axis-aligned bounds of the rotated rectangle, so the plan check sees no false overhangs
            c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
            ex = abs(c) * length / 2 + abs(s) * thick / 2
            ey = abs(s) * length / 2 + abs(c) * thick / 2
            bounds = (cx - ex, cx + ex, cy - ey, cy + ey, z0, z1)
        self._put(key, CUBE, mat, cx, cy, (z0 + z1) / 2, yaw, length / 100.0, thick / 100.0, (z1 - z0) / 100.0,
                  shadow, bounds)

    def seg(self, key, mat, ax, ay, bx, by, z0, z1, thick, ext=0.0, shadow=True):
        """A box along the segment a-b (extended by ext at each end), `thick` across."""
        dx, dy = bx - ax, by - ay
        ln = math.hypot(dx, dy)
        if ln < 0.05:
            return
        self.ybox(key, mat, (ax + bx) / 2, (ay + by) / 2, z0, z1, ln + 2 * ext, thick,
                  math.degrees(math.atan2(dy, dx)), shadow)

    def strut(self, key, mat, p0, p1, thick, width, out=None, ext=0.0, shadow=True):
        """A box along the 3D segment p0-p1, `width` along its own up axis and `thick` across."""
        ax = (p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2])
        ln = math.sqrt(ax[0] ** 2 + ax[1] ** 2 + ax[2] ** 2)
        if ln < 0.05 or thick < 0.05 or width < 0.05:
            return
        up = up_axis(ax, out)
        roll, pitch, yaw = basis_rotator(ax, up)
        cx, cy, cz = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2
        if out is not None:
            cx, cy, cz = cx + up[0] * width / 2, cy + up[1] * width / 2, cz + up[2] * width / 2
        if PLAN_ONLY:
            a = _unit(ax)
            yv = (up[1] * a[2] - up[2] * a[1], up[2] * a[0] - up[0] * a[2], up[0] * a[1] - up[1] * a[0])
            h = [abs(a[i]) * (ln / 2 + ext) + abs(yv[i]) * thick / 2 + abs(up[i]) * width / 2 for i in range(3)]
            self._put(key, CUBE, mat, cx, cy, cz, yaw, (ln + 2 * ext) / 100.0, thick / 100.0, width / 100.0, shadow,
                      (cx - h[0], cx + h[0], cy - h[1], cy + h[1], cz - h[2], cz + h[2]))
            return
        t = unreal.Transform(unreal.Vector(cx, cy, cz), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                             unreal.Vector((ln + 2 * ext) / 100.0, thick / 100.0, width / 100.0))
        self.add(key, CUBE, mat, t, shadow)

    def cyl(self, key, mat, x, y, z0, z1, r, shadow=True):
        z0, z1 = sorted((z0, z1))
        if z1 - z0 < 0.05 or r < 0.05:
            return
        self._put(key, CYL, mat, x, y, (z0 + z1) / 2, 0.0, r / 50.0, r / 50.0, (z1 - z0) / 100.0, shadow,
                  (x - r, x + r, y - r, y + r, z0, z1))

    def sphere(self, key, mat, x, y, z, r, shadow=True):
        self._put(key, SPHERE, mat, x, y, z, 0.0, r / 50.0, r / 50.0, r / 50.0, shadow)

    def mesh(self, key, mesh, x, y, z, yaw, s, shadow=True):
        self._put(key, mesh, None, x, y, z, yaw, s, s, s, shadow)

    def flush(self):
        n = sum(len(v[1]) for v in self.q.values())
        mats_of = {}
        for key, mesh, mn in self.q:
            mats_of.setdefault((key, mesh), []).append(mn)
        for (key, mesh, mn), (mat, ts, shadow) in self.q.items():
            label = key if len(mats_of[(key, mesh)]) == 1 else "%s_%s" % (key, mn.lower())
            if PLAN_ONLY:
                self.done[(label, mn)] = self.done.get((label, mn), 0) + len(ts)
            else:
                ism_actor(label, mesh, mat, ts, shadow)
        log("instanced %d pieces in %d actors" % (n, len(self.q)))
        self.q = {}
        return n


def text(label, words, x, y, z, yaw, size, color):
    """A lit invented name; yaw is the outward normal of the face it is on."""
    MADE["texts"] += 1
    if PLAN_ONLY:
        return None
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z), unreal.Rotator(0.0, 0.0, yaw))
    c = a.text_render
    rgb = SIGN_RGB[color]
    for prop, val in (("text", words), ("world_size", float(size)),
                      ("text_render_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255)),
                      ("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER),
                      ("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)):
        try:
            c.set_editor_property(prop, val)
        except Exception as e:  # noqa: BLE001
            if prop == "text":
                c.set_text(words)
            else:
                log("text %s: %s not set (%s)" % (label, prop, e))
    if TEXT_MAT[0] is not None:
        c.set_editor_property("text_material", TEXT_MAT[0])
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Signs")
    return a


# ------------------------------------------------------------------ materials
TEXT_MAT = [None]


def make_text_material(name="M_Neix_SignText", mult=14.0):
    """The engine's default text material, duplicated once with an emissive term (vertex colour x mult), so the sign
    letters glow in their own colour (job 43's recipe)."""
    path = "%s/%s" % (ASSETS, name)
    m = unreal.load_asset(path)
    if m is None:
        mel = unreal.MaterialEditingLibrary
        src = unreal.load_asset("/Engine/EngineMaterials/DefaultTextMaterialOpaque")
        m = unreal.AssetToolsHelpers.get_asset_tools().duplicate_asset(name, ASSETS, src)
        vc = mel.create_material_expression(m, unreal.MaterialExpressionVertexColor, -600, 500)
        mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -300, 500)
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -600, 600)
        k.set_editor_property("r", float(mult))
        mel.connect_material_expressions(vc, "", mul, "A")
        mel.connect_material_expressions(k, "", mul, "B")
        mel.connect_material_property(mul, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
        mel.recompile_material(m)
    return m


def _asset(name, cls, factory):
    path = "%s/%s" % (ASSETS, name)
    m = unreal.load_asset(path)
    if m is None:
        m = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, ASSETS, cls, factory)
    if m is None:
        raise RuntimeError("could not create %s" % path)
    return m


def make_flat(name, rgb, rough, metal=0.0, glow=0.0):
    mel = unreal.MaterialEditingLibrary
    m = _asset(name, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -500, 0)
    c.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(c, "", unreal.MaterialProperty.MP_BASE_COLOR)
    if glow:
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -500, 200)
        e.set_editor_property("constant", unreal.LinearColor(rgb[0] * glow, rgb[1] * glow, rgb[2] * glow, 1.0))
        mel.connect_material_property(e, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    for val, prop, y in ((rough, unreal.MaterialProperty.MP_ROUGHNESS, 400),
                         (metal, unreal.MaterialProperty.MP_METALLIC, 500)):
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -250, y)
        k.set_editor_property("r", float(val))
        mel.connect_material_property(k, "", prop)
    mel.recompile_material(m)
    return m


def make_glass(name, rgb, lo, hi, rough=0.03, spec=0.9):
    """Two-sided translucent glass, Fresnel-weighted opacity (lo face-on, hi at grazing angles)."""
    mel = unreal.MaterialEditingLibrary
    m = _asset(name, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property("two_sided", True)
    for prop, val in (("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING),
                      ("screen_space_reflections", False), ("allow_front_layer_translucency", False)):
        try:
            m.set_editor_property(prop, val)
        except Exception as e:  # noqa: BLE001
            log("%s: property %s not set (%s)" % (name, prop, e))
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -700, 0)
    c.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(c, "", unreal.MaterialProperty.MP_BASE_COLOR)
    fr = mel.create_material_expression(m, unreal.MaterialExpressionFresnel, -700, 300)
    fr.set_editor_property("exponent", 3.0)
    a = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -700, 450)
    a.set_editor_property("r", float(lo))
    b = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -700, 520)
    b.set_editor_property("r", float(hi))
    lerp = mel.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, -450, 400)
    mel.connect_material_expressions(a, "", lerp, "A")
    mel.connect_material_expressions(b, "", lerp, "B")
    mel.connect_material_expressions(fr, "", lerp, "Alpha")
    mel.connect_material_property(lerp, "", unreal.MaterialProperty.MP_OPACITY)
    for val, prop, y in ((rough, unreal.MaterialProperty.MP_ROUGHNESS, 200),
                         (0.0, unreal.MaterialProperty.MP_METALLIC, 300),
                         (spec, unreal.MaterialProperty.MP_SPECULAR, 100)):
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -450, y)
        k.set_editor_property("r", float(val))
        mel.connect_material_property(k, "", prop)
    mel.recompile_material(m)
    return m


def make_materials():
    if PLAN_ONLY:
        return {k: k for k in list(EXISTING) + list(FLATS) + ["railglass", "shopglass"]}
    m, missing = {}, []
    for key, path in EXISTING.items():
        a = unreal.load_asset(path)
        if a is None:
            missing.append(path)
        m[key] = a
    for path in (PALM, SHRUB):
        if unreal.load_asset(path) is None:
            missing.append(path)
    if missing:
        raise RuntimeError("missing assets (should be on main): " + ", ".join(missing))
    for key, (rgb, rough, metal, glow) in FLATS.items():
        m[key] = make_flat("M_Neix_" + "".join(w.capitalize() for w in key.split("_")), rgb, rough, metal, glow)
    try:
        TEXT_MAT[0] = make_text_material()
    except Exception as e:  # noqa: BLE001
        log("emissive sign-text material failed (%s); the signs use the default text material" % e)
    m["railglass"] = make_glass("M_Neix_RailGlass", (0.52, 0.64, 0.64), 0.12, 0.78)
    m["shopglass"] = make_glass("M_Neix_ShopGlass", (0.18, 0.22, 0.24), 0.07, 0.80)
    log("materials: %d existing loaded; made %d flat/emissive and 2 glass materials in %s"
        % (len(EXISTING), len(FLATS), ASSETS))
    return m


# ------------------------------------------------------------------ plan geometry
def offset_poly(pts, d, miter=2.5):
    """The closed anticlockwise polygon moved outward by d (inward when d < 0), mitred."""
    n = len(pts)
    out = []
    for i in range(n):
        ax, ay = pts[i - 1]
        bx, by = pts[i]
        cx, cy = pts[(i + 1) % n]
        n1 = (by - ay, -(bx - ax))
        n2 = (cy - by, -(cx - bx))
        l1, l2 = math.hypot(*n1) or 1.0, math.hypot(*n2) or 1.0
        n1 = (n1[0] / l1, n1[1] / l1)
        n2 = (n2[0] / l2, n2[1] / l2)
        mx, my = n1[0] + n2[0], n1[1] + n2[1]
        ml = math.hypot(mx, my)
        if ml < 1e-6:
            mx, my, ml = n1[0], n1[1], 1.0
        mx, my = mx / ml, my / ml
        cosh = max(1e-3, mx * n1[0] + my * n1[1])
        k = min(abs(d) / cosh, miter * abs(d))
        out.append((bx + math.copysign(k, d) * mx, by + math.copysign(k, d) * my))
    return out


def band(B, key, mat, pts, z0, z1, thick, ext=2.0, shadow=True):
    """A thin band along a closed polygon (slab edge, parapet, light strip)."""
    n = len(pts)
    for i in range(n):
        (ax, ay), (bx, by) = pts[i], pts[(i + 1) % n]
        B.seg(key, mat, ax, ay, bx, by, z0, z1, thick, ext, shadow)


# ------------------------------------------------------------------ faces, planting, signs, rooms
class Face:
    """One side of an axis-aligned rectangle r. `along` runs a0..a1 on the face (west->east on N and S,
    south->north on E and W); `out` is the distance outward from the face line. yaw = the outward normal."""

    def __init__(self, name, r):
        self.name = name
        if name == "E":
            self.ax, self.n, self.F, self.a0, self.a1, self.yaw = "y", (1, 0), r[1], r[2], r[3], 0.0
        elif name == "W":
            self.ax, self.n, self.F, self.a0, self.a1, self.yaw = "y", (-1, 0), r[0], r[2], r[3], 180.0
        elif name == "N":
            self.ax, self.n, self.F, self.a0, self.a1, self.yaw = "x", (0, 1), r[3], r[0], r[1], 90.0
        else:
            self.ax, self.n, self.F, self.a0, self.a1, self.yaw = "x", (0, -1), r[2], r[0], r[1], 270.0

    def pt(self, a, o):
        if self.ax == "x":
            return a, self.F + o * self.n[1]
        return self.F + o * self.n[0], a

    def rect(self, s0, s1, o0, o1):
        (xa, ya), (xb, yb) = self.pt(s0, o0), self.pt(s1, o1)
        return (min(xa, xb), max(xa, xb), min(ya, yb), max(ya, yb))


def planter(B, M, key, r, z, h, rim=6.0):
    """A grey fibre-cement planter on z with a 6 cm rim; returns the soil top (3 cm under the rim)."""
    B.rbox(key, M["planter_grey"], r, z, z + h - 6.0)
    x0, x1, y0, y1 = r
    zr0, zr1 = z + h - 6.0, z + h
    B.box(key + "_rim", M["planter_grey"], x0, x1, y0, y0 + rim, zr0, zr1)
    B.box(key + "_rim", M["planter_grey"], x0, x1, y1 - rim, y1, zr0, zr1)
    B.box(key + "_rim", M["planter_grey"], x0, x0 + rim, y0 + rim, y1 - rim, zr0, zr1)
    B.box(key + "_rim", M["planter_grey"], x1 - rim, x1, y0 + rim, y1 - rim, zr0, zr1)
    B.box(key + "_soil", M["soil"], x0 + rim, x1 - rim, y0 + rim, y1 - rim, zr0, z + h - 3.0)
    return z + h - 3.0


def sign(B, M, f, s0, s1, gz, words, color, neon, label, h1=H1):
    """A lit sign on the fascia: dark panel, neon frame, the invented name in front."""
    sc = (s0 + s1) / 2
    w = min(s1 - s0 - 80.0, max(260.0, 34.0 * len(words) + 120.0))
    if w < 120.0:
        return
    z0, z1 = gz + h1 - FASCIA + 14.0, gz + h1 - 16.0
    B.rbox("pod_signpanel", M["signpanel"], f.rect(sc - w / 2, sc + w / 2, 0.0, 9.0), z0, z1)
    for zz in (z0 - 5.0, z1 + 1.0):
        B.rbox("pod_" + neon, M[neon], f.rect(sc - w / 2 - 4.0, sc + w / 2 + 4.0, 9.0, 13.0), zz, zz + 4.0,
               shadow=False)
    for ss in (sc - w / 2 - 4.0, sc + w / 2):
        B.rbox("pod_" + neon, M[neon], f.rect(ss, ss + 4.0, 9.0, 13.0), z0 - 1.0, z1 + 1.0, shadow=False)
    x, y = f.pt(sc, 16.0)
    text(label, words, x, y, (z0 + z1) / 2, f.yaw, min(62.0, (z1 - z0) * 0.62), color)


def room(B, M, f, s0, s1, gz, back, ceiling="ceiling"):
    """The lit room behind a bay: floor, back wall (lit in the bay's colour), side walls, a lit ceiling."""
    top = gz + H1 - FASCIA
    B.rbox("pod_roomfloor", M["marble"], f.rect(s0, s1, -ROOM_D, -2.0), gz, gz + 8.0)
    B.rbox("pod_roomback", M[back], f.rect(s0, s1, -ROOM_D - 12.0, -ROOM_D), gz + 8.0, top)
    for s in (s0, s1 - 12.0):
        B.rbox("pod_roomside", M["graphite"], f.rect(s, s + 12.0, -ROOM_D, -2.0), gz + 8.0, top)
    B.rbox("pod_roomceil", M[ceiling], f.rect(s0 + 12.0, s1 - 12.0, -ROOM_D, -2.0), top - 10.0, top)


def glazing(B, M, f, g0, g1, gz, top, pane=150.0, mull="black"):
    """Shop glass from g0 to g1 with mullions every ~pane cm and a riser; a pull handle at the middle pane."""
    if g1 - g0 < 40.0:
        return
    B.rbox("pod_riser", M["porcelain"], f.rect(g0, g1, -10.0, 4.0), gz, gz + 12.0)
    B.rbox("pod_glass", M["shopglass"], f.rect(g0, g1, -2.0, 0.0), gz + 12.0, top, shadow=False)
    n = max(1, int(round((g1 - g0) / pane)))
    for i in range(1, n):
        s = g0 + (g1 - g0) * i / n
        B.rbox("pod_mullion", M[mull], f.rect(s - 3.0, s + 3.0, 0.0, 6.0), gz + 12.0, top)
    dc = g0 + (g1 - g0) * (n // 2) / n
    B.rbox("pod_handle", M["steel"], f.rect(dc + 20.0, dc + 23.0, 6.0, 10.0), gz + 90.0, gz + 210.0)


def canopy(B, M, f, s0, s1, gz, neon, depth=180.0, h1=H1):
    """A white entrance canopy with a light line along its front and a lit soffit."""
    z = gz + h1 - FASCIA - 30.0
    B.rbox("pod_canopy", M["white"], f.rect(s0, s1, 0.0, depth), z, z + 22.0)
    B.rbox("pod_canopy_soffit", M["ceiling"], f.rect(s0 + 10.0, s1 - 10.0, 2.0, depth - 10.0), z - 1.4, z)
    B.rbox("pod_" + neon, M[neon], f.rect(s0, s1, depth, depth + 4.0), z + 6.0, z + 14.0, shadow=False)


def bench(B, M, x0, x1, y0, y1, z):
    """A white bench with a dark seat on the paving at z."""
    B.box("court_bench", M["white"], x0, x1, y0, y1, z, z + 42.0)
    B.box("court_bench_seat", M["graphite"], x0 + 4.0, x1 - 4.0, y0 + 3.0, y1 - 3.0, z + 42.0, z + 46.0)


def lobby_planters(B, M, f, gz, spots, palms=False):
    """Low grey planters with shrubs (and palms where there is room overhead) on the forecourt paving."""
    for s in spots:
        soil = planter(B, M, "court_planter", f.rect(s - 120.0, s + 120.0, 90.0, 190.0), gz + 0.5, 55.0)
        for k in range(3):
            x, y = f.pt(s - 70.0 + 70.0 * k, 140.0)
            B.mesh("court_shrub", SHRUB, x, y, soil, 120.0 * k + s * 0.1, 0.7)
        if palms:
            x, y = f.pt(s, 140.0)
            B.mesh("court_palm", PALM, x, y, soil, (s * 0.37) % 360.0, 0.55)


# ------------------------------------------------------------------ the three infill uses
def roof_cap(B, M, r, zslab, neon, plant=True):
    """A low parapet ring on the roof slab with a neon line on its outer face, and a plant box with a grille
    (seen from the towers and the catwalk). The ring stands on the slab edge, so nothing it rings is buried."""
    x0, x1, y0, y1 = r
    B.box("roof_parapet", M["white"], x0 - 10.0, x1 + 10.0, y1 - 10.0, y1 + 10.0, zslab, zslab + 60.0)
    B.box("roof_parapet", M["white"], x0 - 10.0, x1 + 10.0, y0 - 10.0, y0 + 10.0, zslab, zslab + 60.0)
    B.box("roof_parapet", M["white"], x1 - 10.0, x1 + 10.0, y0 + 10.0, y1 - 10.0, zslab, zslab + 60.0)
    B.box("roof_parapet", M["white"], x0 - 10.0, x0 + 10.0, y0 + 10.0, y1 - 10.0, zslab, zslab + 60.0)
    x0, x1, y0, y1 = grow(r, 12.0)
    band(B, "roof_" + neon, M[neon], [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], zslab + 34.0, zslab + 40.0, 3.0,
         shadow=False)
    if plant:
        fx, fy = (r[0] + r[1]) / 2, (r[2] + r[3]) / 2
        B.box("roof_plant", M["white"], fx - 300.0, fx + 300.0, fy - 220.0, fy + 220.0, zslab, zslab + 320.0)
        B.box("roof_plant_louvre", M["grille"], fx - 302.0, fx + 302.0, fy - 222.0, fy + 222.0, zslab + 52.0,
              zslab + 260.0)


def small_club(B, M, f, s0, s1, gz, name, style, tag):
    """One smaller club bay: fascia, glass, lit room with a bar, its sign and canopy. Styles: fins (black glass,
    pink neon fins), lattice (teal diamond lattice on dark glass)."""
    top = gz + H1 - FASCIA
    g0, g1 = s0 + PIER / 2, s1 - PIER / 2
    if style == "fins":
        clad, back, neon, color = "signpanel", "glow_pink", "neon_pink", "pink"
    else:
        clad, back, neon, color = "graphite", "glow_teal", "neon_teal", "teal"
    B.rbox("pod_fascia", M[clad], f.rect(s0, s1, -4.0, 8.0), top, gz + H1)
    glazing(B, M, f, g0, g1, gz, top, pane=120.0 if style == "fins" else 150.0)
    room(B, M, f, g0, g1, gz, back)
    B.rbox("pod_bar", M["white" if clad == "graphite" else "graphite"],
           f.rect(g0 + 80.0, g1 - 80.0, -ROOM_D + 20.0, -ROOM_D + 90.0), gz + 8.0, gz + 115.0)
    B.rbox("pod_" + neon, M[neon], f.rect(g0 + 80.0, g1 - 80.0, -ROOM_D + 90.0, -ROOM_D + 92.0), gz + 100.0,
           gz + 106.0, shadow=False)
    if style == "fins":
        s = g0 + 30.0
        while s < g1 - 20.0:
            B.rbox("pod_fin", M["signpanel"], f.rect(s - 4.0, s + 4.0, 0.0, 30.0), gz + 12.0, top)
            B.rbox("pod_" + neon, M[neon], f.rect(s - 2.0, s + 2.0, 30.0, 34.0), gz + 40.0, top - 10.0, shadow=False)
            s += 60.0
    else:
        z0, z1 = gz + 12.0, top
        for sl in (1.0, -1.0):
            c = g0 - (z1 - z0) - 150.0
            while c < g1 + (z1 - z0) + 150.0:
                pts = []
                for zz in (z0, z1):
                    ss = c + sl * (zz - z0)
                    if g0 <= ss <= g1:
                        pts.append((ss, zz))
                for ss in (g0, g1):
                    zz = z0 + (ss - c) * sl
                    if z0 < zz < z1:
                        pts.append((ss, zz))
                if len(pts) >= 2:
                    (sa, za), (sb, zb) = pts[0], pts[1]
                    pa, pb = f.pt(sa, 6.5), f.pt(sb, 6.5)
                    B.strut("pod_" + neon, M[neon], (pa[0], pa[1], za), (pb[0], pb[1], zb), 3.0, 4.0, shadow=False)
                c += 150.0
    sign(B, M, f, s0, s1, gz, name, color, neon, "sign_%s_%s" % (tag, name.replace(" ", "_").lower()))
    stat("clubs")


def build_market(B, M, r1, gz, tag):
    """The night market hall: a glass hall with white piers, a glowing monitor roof, two rows of stalls, a lit
    sign, and a palm forecourt. Footprint 44 x 26 m, centred in the block's inset rect."""
    cx, cy = (r1[0] + r1[1]) / 2, (r1[2] + r1[3]) / 2
    r = (cx - 2200.0, cx + 2200.0, cy - 1300.0, cy + 1300.0)
    wall_h, zr = 560.0, gz + 560.0
    # paved forecourt over the whole inset rect, flush with the block's paving
    B.rbox("court_pavers", M["pavers"], r1, gz, gz + 0.5)
    # perimeter piers every ~4 m, glass between, on all four faces
    neon = "neon_teal"
    for fname in ("N", "E", "S", "W"):
        f = Face(fname, r)
        n = max(2, int(round((f.a1 - f.a0) / 400.0)))
        for i in range(n):
            s0 = f.a0 + (f.a1 - f.a0) * i / n
            s1 = f.a0 + (f.a1 - f.a0) * (i + 1) / n
            B.rbox("hall_pier", M["white"], f.rect(s0, s0 + PIER, -6.0, 14.0), gz, gz + wall_h)
            glazing(B, M, f, s0 + PIER, s1, gz, gz + wall_h - FASCIA, pane=180.0, mull="lightmetal")
        # the far corner pier, so the glass ends in white at both ends of every face like job 43's podiums
        B.rbox("hall_pier", M["white"], f.rect(f.a1 - PIER, f.a1, -6.0, 14.0), gz, gz + wall_h)
        # fascia band with a teal light line over the whole face
        B.rbox("hall_fascia", M["white"], f.rect(f.a0, f.a1, -4.0, 8.0), gz + wall_h - FASCIA, gz + wall_h)
        B.rbox("hall_" + neon, M[neon], f.rect(f.a0, f.a1, 8.0, 11.0), gz + wall_h - 30.0, gz + wall_h - 24.0,
               shadow=False)
    # lit interior: marble floor, warm ceiling, stall rows
    B.rbox("hall_floor", M["marble"], grow(r, -20.0), gz, gz + 8.0)
    B.rbox("hall_ceil", M["ceiling"], grow(r, -30.0), gz + wall_h - FASCIA - 10.0, gz + wall_h - FASCIA)
    rng = random.Random(86)
    for row, ry in enumerate((cy - 620.0, cy + 620.0)):
        for k in range(6):
            sx = cx - 1830.0 + k * 732.0
            trim = ("neon_teal", "neon_pink", "neon_violet")[(k + row) % 3]
            B.box("hall_stall", M["white"], sx - 150.0, sx + 150.0, ry - 110.0, ry + 110.0, gz + 8.0, gz + 98.0)
            B.box("hall_stall_top", M["graphite"], sx - 150.0, sx + 150.0, ry - 110.0, ry + 110.0, gz + 98.0,
                  gz + 104.0)
            for dx in (-130.0, 130.0):
                for dy in (-90.0, 90.0):
                    B.cyl("hall_post", M["steel"], sx + dx, ry + dy, gz + 104.0, gz + 344.0, 4.0)
            B.box("hall_canopy", M["canvas"], sx - 170.0, sx + 170.0, ry - 130.0, ry + 130.0, gz + 344.0, gz + 356.0)
            B.box("hall_" + trim, M[trim], sx - 170.0, sx + 170.0, ry - 130.0, ry + 130.0, gz + 340.0, gz + 344.0,
                  shadow=False)
            B.sphere("hall_pendant", M["neon_gold"], sx, ry, gz + 300.0, 12.0, shadow=False)
            if rng.random() < 0.5:
                B.box("hall_goods", M["win_warm"], sx - 110.0, sx + 110.0, ry - 70.0, ry + 70.0, gz + 104.0,
                      gz + 150.0, shadow=False)
    # monitor roof: a raised glowing band along the axis, solid roof either side, parapet with a pink line
    B.box("hall_roof", M["white"], r[0], r[1], r[2], cy - 350.0, zr, zr + 40.0)
    B.box("hall_roof", M["white"], r[0], r[1], cy + 350.0, r[3], zr, zr + 40.0)
    B.box("hall_monitor_glass", M["shopglass"], r[0] + 200.0, r[1] - 200.0, cy - 350.0, cy + 350.0, zr, zr + 190.0,
          shadow=False)
    for mx in (r[0] + 200.0, r[1] - 200.0):
        B.box("hall_monitor_end", M["white"], mx - 30.0, mx + 30.0, cy - 350.0, cy + 350.0, zr, zr + 230.0)
    B.box("hall_monitor_roof", M["white"], r[0] + 170.0, r[1] - 170.0, cy - 380.0, cy + 380.0, zr + 190.0, zr + 230.0)
    B.box("hall_monitor_neon", M["neon_teal"], r[0] + 200.0, r[1] - 200.0, cy - 352.0, cy - 348.0, zr + 40.0,
          zr + 46.0, shadow=False)
    B.box("hall_monitor_neon", M["neon_teal"], r[0] + 200.0, r[1] - 200.0, cy + 348.0, cy + 352.0, zr + 40.0,
          zr + 46.0, shadow=False)
    roof_cap(B, M, r, zr + 40.0, "neon_pink", plant=False)
    # the sign on the south face: dark panel, pink frame, teal letters (no plant boxes on this roof: the
    # monitor band owns the middle, so the parapet ring stands alone)
    f = Face("S", r)
    sign(B, M, f, cx - 1100.0, cx + 1100.0, gz, "NEON NIGHT MARKET", "teal", "neon_pink", "sign_%s_market" % tag,
         h1=wall_h)
    canopy(B, M, f, cx - 500.0, cx + 500.0, gz, "neon_teal", 220.0, h1=wall_h)
    # palm forecourt: planters with palms and benches clear of the hall and the sign approach
    n_pl = 0
    for gx in (r1[0] + 700.0, r1[1] - 700.0):
        for gy in (r1[2] + 700.0, r1[3] - 700.0):
            if gx < r[0] - 500.0 or gx > r[1] + 500.0 or gy < r[2] - 500.0 or gy > r[3] + 500.0:
                soil = planter(B, M, "court_planter", (gx - 90.0, gx + 90.0, gy - 90.0, gy + 90.0), gz + 0.5, 75.0)
                B.mesh("court_palm", PALM, gx, gy, soil, (gx * 0.37 + gy * 0.11) % 360.0, 0.55)
                n_pl += 1
    bench(B, M, r1[0] + 120.0, r1[0] + 480.0, cy - 25.0, cy + 25.0, gz + 0.5)
    bench(B, M, r1[1] - 480.0, r1[1] - 120.0, cy - 25.0, cy + 25.0, gz + 0.5)
    stat("market_hall")
    log("market hall 44 x 26 m, monitor roof, 12 stalls, %d forecourt palms" % n_pl)
    return zr + 230.0


def build_clubs(B, M, r1, gz, tag):
    """Two smaller clubs side by side: STATIC (pink fins) west, GLASSHOUSE (teal lattice) east. Each ~20 m wide,
    parapet roofs with neon edges, a shared paved forecourt with planters."""
    cx = (r1[0] + r1[1]) / 2
    B.rbox("court_pavers", M["pavers"], r1, gz, gz + 0.5)
    specs = (("STATIC", "fins"), ("GLASSHOUSE", "lattice"))
    tops = []
    for i, (name, style) in enumerate(specs):
        s0, s1 = (r1[0] + 400.0, cx - 200.0) if i == 0 else (cx + 200.0, r1[1] - 400.0)
        r = (s0, s1, (r1[2] + r1[3]) / 2 - 900.0, (r1[2] + r1[3]) / 2 + 900.0)
        for fname in ("N", "E", "S", "W"):
            f = Face(fname, r)
            a0, a1 = (f.a0 + 120.0, f.a1 - 120.0) if fname in ("E", "W") else (f.a0, f.a1)
            if fname == "S":
                small_club(B, M, f, a0, a1, gz, name, style, tag)
                B.rbox("pod_pier", M["white"], f.rect(a0 - PIER / 2, a0 + PIER / 2, -6.0, 14.0), gz, gz + H1)
                B.rbox("pod_pier", M["white"], f.rect(a1 - PIER / 2, a1 + PIER / 2, -6.0, 14.0), gz, gz + H1)
                canopy(B, M, f, (a0 + a1) / 2 - 300.0, (a0 + a1) / 2 + 300.0, gz,
                       "neon_pink" if style == "fins" else "neon_teal", 200.0)
            else:
                # quiet faces: white piers, graphite panels with a slim neon line, no signs
                B.rbox("pod_fascia", M["graphite"], f.rect(a0, a1, -4.0, 8.0), gz + H1 - FASCIA, gz + H1)
                B.rbox("pod_glass_dark", M["glass_dark"], f.rect(a0, a1, -2.0, 0.0), gz + 12.0, gz + H1 - FASCIA,
                       shadow=False)
                B.rbox("pod_" + ("neon_pink" if style == "fins" else "neon_teal"), M["neon_pink" if style == "fins"
                       else "neon_teal"], f.rect(a0, a1, 0.0, 2.0), gz + 300.0, gz + 304.0, shadow=False)
                room(B, M, f, a0, a1, gz, "glow_pink" if style == "fins" else "glow_teal")
        B.rbox("club_core", M["white"], grow(r, -(ROOM_D + 14.0)), gz, gz + H1 + 40.0)
        # a solid attic band closes the 40 cm between the fascia top and the parapet, so no slot opens there
        B.rbox("club_attic", M["white"], grow(r, -8.0), gz + H1, gz + H1 + 40.0)
        tops.append(gz + H1 + 40.0)
        roof_cap(B, M, r, gz + H1 + 40.0, "neon_pink" if style == "fins" else "neon_teal")
        log("club %s %.0f m wide, style %s" % (name, (s1 - s0) / 100, style))
    # forecourt planters with shrubs along the north edge, clear of both fronts
    f = Face("N", r1)
    lobby_planters(B, M, f, gz, [r1[0] + 1500.0, r1[1] - 1500.0])
    return max(tops) + 60.0


def build_diner(B, M, r1, gz, tag):
    """The late-night diner: wraparound glass, a white fascia band with a pink neon edge, counter with stools and
    banquettes inside, a terrace with umbrella tables, an ice-lit sign. Footprint 30 x 16 m."""
    cx, cy = (r1[0] + r1[1]) / 2, (r1[2] + r1[3]) / 2
    r = (cx - 1500.0, cx + 1500.0, cy - 800.0, cy + 800.0)
    B.rbox("court_pavers", M["pavers"], r1, gz, gz + 0.5)
    for fname in ("N", "E", "S", "W"):
        f = Face(fname, r)
        B.rbox("pod_fascia", M["white"], f.rect(f.a0, f.a1, -4.0, 8.0), gz + H1 - FASCIA, gz + H1)
        glazing(B, M, f, f.a0 + PIER / 2, f.a1 - PIER / 2, gz, gz + H1 - FASCIA, pane=180.0, mull="lightmetal")
        B.rbox("pod_" + "neon_pink", M["neon_pink"], f.rect(f.a0, f.a1, 8.0, 11.0), gz + H1 - 40.0, gz + H1 - 34.0,
               shadow=False)
    # interior: marble floor, warm ceiling, a counter with stools down the middle, banquettes round the glass
    B.rbox("diner_floor", M["marble"], grow(r, -20.0), gz, gz + 8.0)
    B.rbox("diner_ceil", M["ceiling"], grow(r, -30.0), gz + H1 - FASCIA - 10.0, gz + H1 - FASCIA)
    B.box("diner_counter", M["white"], cx - 900.0, cx + 900.0, cy - 90.0, cy + 90.0, gz + 8.0, gz + 112.0)
    B.box("diner_counter_neon", M["neon_ice"], cx - 900.0, cx + 900.0, cy + 90.0, cy + 92.0, gz + 14.0, gz + 18.0,
          shadow=False)
    for k in range(7):
        sx = cx - 750.0 + k * 250.0
        B.cyl("diner_stool", M["graphite"], sx, cy + 190.0, gz + 8.0, gz + 68.0, 22.0)
        B.cyl("diner_stool", M["graphite"], sx, cy - 190.0, gz + 8.0, gz + 68.0, 22.0)
    for sgn in (1.0, -1.0):
        B.box("diner_banquette", M["graphite"], cx - 1200.0, cx + 1200.0, cy + sgn * 560.0 - 70.0,
              cy + sgn * 560.0, gz + 8.0, gz + 55.0)
        B.box("diner_banquette_back", M["graphite"], cx - 1200.0, cx + 1200.0, cy + sgn * 630.0 - 35.0,
              cy + sgn * 630.0, gz + 55.0, gz + 120.0)
        for k in range(5):
            sx = cx - 960.0 + k * 480.0
            B.cyl("diner_table", M["marble"], sx, cy + sgn * 400.0, gz + 8.0, gz + 66.0, 34.0)
            B.sphere("diner_pendant", M["neon_gold"], sx, cy + sgn * 400.0, gz + H1 - FASCIA - 90.0, 13.0,
                     shadow=False)
    f = Face("S", r)
    sign(B, M, f, cx - 900.0, cx + 900.0, gz, "AFTERGLOW DINER", "ice", "neon_ice", "sign_%s_diner" % tag)
    canopy(B, M, f, cx - 600.0, cx + 600.0, gz, "neon_pink", 220.0)
    # fix 122: the old full-height opaque core (grow(r, -(ROOM_D + 14.0)), cx +-836, cy +-136, gz..gz+H1+40)
    # ran straight through the counter (cy +-90) and its ice neon strip (cy +90..+92). Removed entirely:
    # the diner interior stays open (counter freestanding, banquettes round the glass), and the solid attic
    # band below still closes the fascia-to-parapet slot so no gap opens in the roof.
    # a solid attic band closes the 40 cm between the fascia top and the parapet, so no slot opens there
    B.rbox("diner_attic", M["white"], grow(r, -8.0), gz + H1, gz + H1 + 40.0)
    roof_cap(B, M, r, gz + H1 + 40.0, "neon_ice")
    # terrace: three umbrella tables south of the diner, planters with shrubs either side
    for k in (-1, 0, 1):
        tx = cx + k * 900.0
        ty = cy + 1500.0
        B.cyl("ter_table", M["marble"], tx, ty, gz + 0.5, gz + 72.0, 40.0)
        B.cyl("ter_umbrella_pole", M["steel"], tx, ty, gz + 0.5, gz + 300.0, 4.0)
        B.box("ter_umbrella", M["canvas"], tx - 130.0, tx + 130.0, ty - 130.0, ty + 130.0, gz + 300.0, gz + 312.0)
        B.cyl("ter_stool", M["graphite"], tx - 90.0, ty, gz + 0.5, gz + 50.0, 20.0)
        B.cyl("ter_stool", M["graphite"], tx + 90.0, ty, gz + 0.5, gz + 50.0, 20.0)
    lobby_planters(B, M, Face("S", r1), gz, [r1[0] + 1200.0, r1[1] - 1200.0])
    stat("diner")
    log("diner 30 x 16 m, counter with 14 stools, banquettes, 3 umbrella tables")
    return gz + H1 + 100.0


# ------------------------------------------------------------------ the blocks
def _num(v):
    """v as a finite float, or None (for null, text, booleans, NaN and the like)."""
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return None
    v = float(v)
    return v if math.isfinite(v) else None


def read_blocks(path):
    """Read and check job 42's blocks json. Everything that could be wrong with it is found here, before run()
    destroys the old neix_ actors: a missing file, bad JSON, or a block without four numbers stops the run with
    anything already standing left alone."""
    if not os.path.exists(path):
        raise RuntimeError("bayx_east_blocks.json not found next to this script: job 42 (bayx_east_streets) must "
                           "run first and write it")
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, dict):
        raise RuntimeError("bayx_east_blocks.json is not a JSON object")
    raw = data.get("blocks")
    if not isinstance(raw, list) or not raw:
        raise RuntimeError("bayx_east_blocks.json holds no blocks")
    blocks = []
    for b in raw:
        if not isinstance(b, dict) or not isinstance(b.get("name"), str) \
                or any(_num(b.get(k)) is None for k in ("x0", "x1", "y0", "y1")):
            raise RuntimeError("bayx_east_blocks.json has a block without a name and four numbers: %r" % (b,))
        if b.get("z") is not None and _num(b.get("z")) is None:
            raise RuntimeError("bayx_east_blocks.json block %s has a lot top that is not a number: %r"
                               % (b["name"], b.get("z")))
        blocks.append(b)
    blocks.sort(key=lambda b: b["name"])
    globe = data.get("globe_block")
    canal = data.get("canal")
    canal = canal.get("corridor") if isinstance(canal, dict) else None
    if canal is not None:
        if not isinstance(canal, list) or len(canal) != 4 or any(_num(v) is None for v in canal):
            raise RuntimeError("bayx_east_blocks.json canal corridor is not four numbers: %r" % (canal,))
        canal = [float(v) for v in canal]
    log("blocks json: %d blocks %s; globe block %s (job 69); canal corridor %s (job 71)" % (
        len(blocks), [b["name"] for b in blocks], globe, canal))
    return blocks, globe, canal


_IGNORE = []


def hidden_actors():
    """Our own actors, and every actor whose meshes are all hidden (job 42 hides the old pad towers)."""
    out = []
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for a in eas.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            out.append(a)
            continue
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if comps and not any(c.is_visible() for c in comps):
            out.append(a)
    return out


def trace_ground(x, y, z_from, z_to):
    """Top of the visible ground at x, y between z_from and z_to (skips own, hidden, HLOD and landscape proxies)."""
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    ignore = list(_IGNORE)
    for _ in range(12):
        r = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, z_from), unreal.Vector(x, y, z_to),
                                                   unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore,
                                                   unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return None
        t = h.to_tuple()
        if not t[0]:
            return None
        a = t[9] if len(t) > 9 else None
        if a is not None and ("HLOD" in a.get_actor_label() or a.get_class().get_name().startswith("Landscape")):
            ignore.append(a)
            continue
        return t[5].z
    return None


def measure_ground(r, json_z):
    """The lot top under the building: 3 x 3 traces from 30 m above job 42's lot top; None (and why) when the
    ground is missing, wet or uneven."""
    ref = float(json_z) if json_z is not None else -3720.0
    if PLAN_ONLY:
        return ref, "plan: lot top z %.1f from the json" % ref
    zs = []
    for i in range(3):
        for j in range(3):
            x = r[0] + (r[1] - r[0]) * (0.1 + 0.4 * i)
            y = r[2] + (r[3] - r[2]) * (0.1 + 0.4 * j)
            zs.append(trace_ground(x, y, ref + 3000.0, ref - 600.0))
    if any(z is None for z in zs):
        return None, "no ground under %d of 9 traces" % sum(1 for z in zs if z is None)
    lo, hi = min(zs), max(zs)
    if lo < WATER_Z + 5.0:
        return None, "ground at z %.1f is at the water" % lo
    if hi - lo > GROUND_SPREAD:
        return None, "ground spread %.1f cm (z %.1f..%.1f): something stands on the lot" % (hi - lo, lo, hi)
    if abs(hi - ref) > 20.0:
        return None, "traced lot top z %.1f differs from the json's %.1f by %.1f cm" % (hi, ref, hi - ref)
    return hi, "lot top z %.1f (9 traces, spread %.1f cm)" % (hi, hi - lo)


class PlanClear:
    """Plan-mode stand-in for city_clear.Clearance: everything is clear, claims are recorded."""

    def __init__(self):
        self.skipped = 0
        self.claims = []

    def is_clear(self, *a, **k):
        return True

    def claim(self, *a):
        self.claims.append(a)

    def blocked_by(self, *a, **k):
        return None


def build_block(B, clear, M, blk, globe, canal):
    name = str(blk.get("name"))
    block = (float(blk["x0"]), float(blk["x1"]), float(blk["y0"]), float(blk["y1"]))
    if name == globe:
        log("%s: skipped, it is the globe block (job 69)" % name)
        return
    if canal and block[2] < canal[3] and canal[2] < block[3]:
        log("%s: skipped, it overlaps the canal corridor (job 71)" % name)
        return
    ref = float(blk["z"]) if blk.get("z") is not None else -3720.0
    r1 = grow(block, -INSET)
    # empty test first, anchored on the json lot top (not on a trace, which on an occupied block would land on a
    # podium roof and read as empty ground): the inset rect from 40 cm over the lot to 15 m up must hold no
    # building. Streets, lamps, promenades and the lot pad itself stay outside the inset rect or under it.
    why = clear.blocked_by(r1[0], r1[1], r1[2], r1[3], ref + 40.0, ref + PROBE_H, margin=10.0)
    if why is not None:
        clear.skipped += 1
        log("%s: occupied, skipped (blocked by %s)" % (name, why))
        return
    gz, how = measure_ground(r1, blk.get("z"))
    if gz is None:
        log("%s: skipped, %s" % (name, how))
        return
    log("%s: empty %.0f x %.0f m block, %s; building %s" % (
        name, (block[1] - block[0]) / 100, (block[3] - block[2]) / 100, how, INFILL.get(name, "clubs")))
    use = INFILL.get(name, "clubs")
    if use == "market":
        top = build_market(B, M, r1, gz, name)
    elif use == "diner":
        top = build_diner(B, M, r1, gz, name)
    else:
        top = build_clubs(B, M, r1, gz, name)
    # the whole inset column the building stands in, so nothing later lands on it
    clear.claim(r1[0], r1[1], r1[2], r1[3], gz, top + 400.0)
    stat("blocks_built")


# ------------------------------------------------------------------ run
def run():
    blocks_path = BLOCKS_JSON
    if PLAN_ONLY and len(sys.argv) > 1 and sys.argv[1].endswith(".json"):
        blocks_path = sys.argv[1]
    # read and check the json, and load or make the materials, before anything is destroyed: if either fails, the
    # run stops here with anything already standing left alone
    blocks, globe, canal = read_blocks(blocks_path)
    M = make_materials()
    if not PLAN_ONLY:
        eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
        unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
        gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
        for a in gone:
            eas.destroy_actor(a)
        log("destroyed %d old %s* actors (only my own)" % (len(gone), P))
    if PLAN_ONLY:
        clear = PlanClear()
    else:
        clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
        _IGNORE[:] = hidden_actors()
        log("ground traces skip %d actors (own and hidden)" % len(_IGNORE))
    B = Batch()
    for blk in blocks:
        try:
            build_block(B, clear, M, blk, globe, canal)
        except Exception as e:  # noqa: BLE001
            log("FAILED on block %s: %s\n%s" % (blk.get("name"), e, traceback.format_exc()[-1500:]))
    B.flush()
    log("built: %s; %d sign texts" % (", ".join("%s %d" % kv for kv in sorted(STATS.items())) or "nothing",
                                      MADE["texts"]))
    log("skipped %d spots that were not clear" % clear.skipped)
    if PLAN_ONLY:
        lots = [(float(b["x0"]), float(b["x1"]), float(b["y0"]), float(b["y1"])) for b in blocks
                if b.get("name") != globe and
                not (canal and float(b["y0"]) < canal[3] and canal[2] < float(b["y1"]))]
        out = [bx for bx in B.boxes if not any(bx[1] >= r[0] - 0.5 and bx[2] <= r[1] + 0.5 and bx[3] >= r[2] - 0.5
                                              and bx[4] <= r[3] + 0.5 for r in lots)]
        low = [bx for bx in B.boxes if bx[5] < -3720.0 - 0.5]
        log("plan check: %d of %d pieces reach past a block line %s; %d reach under the lot top %s" % (
            len(out), len(B.boxes), sorted(set(b[0] for b in out))[:12], len(low), sorted(set(b[0] for b in low))[:12]))
    uses = {k: v for k, v in STATS.items() if k in ("market_hall", "clubs", "diner")}
    log("infill lots by use: %s; district_plan.THEMES['neon'] asks %s" % (
        ", ".join("%s %d" % kv for kv in sorted(uses.items())) or "none (every block occupied or reserved)",
        ", ".join("%s %.0f%%" % (k, 100 * v) for k, v in sorted(DP.THEMES["neon"].items()))))
    return B


try:
    run()
except Exception as e:  # noqa: BLE001
    log("FAILED: %s\n%s" % (e, traceback.format_exc()[-1800:]))
if not PLAN_ONLY:
    try:
        with open(LOG_PATH, "w", encoding="utf-8") as _f:
            _f.write("\n".join(L))
    except Exception:  # noqa: BLE001
        pass
