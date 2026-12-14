"""par_helipad_lounges: helipad sky lounges on a few downtown tower roofs (job 591 of the office swarm).

SWARM.md job 591, word for word:
"Helipad sky lounges on a few downtown tower roofs: the H pad marking, a glass-walled lounge beside it,
loungers, wind screens, lights"
Label prefix phpx_, folder City/Paradise/HelipadLounges. Removes: nothing (additions only).

What it builds (at most three places, where a roof will honestly hold one):
- A 33.5 m x 21.5 m module found at run time on a flat downtown roof, the way hang_rooftops.py and
  city_rooftops.py find roofs (downward traces past HLOD stand-ins and hidden actors; real-building
  "_rooftop" slabs and generated towx_ tower roofs; never Ryan's tower, which the clearance check's
  protected area and the downtown scan bounds both exclude). Every candidate spot passes the 4 m
  clearance check through city_clear.Clearance(own_prefix="phpx_") (with hang_rooftops' host-tower
  exception for towx_ roofs, whose whole-tower box covers their own roof) and a dense trace grid over
  the whole footprint (plus a ring 2 m outside it on towx_ towers) before anything is queued there.
  The venue box is then claimed, so nothing piles up, and one venue per roof plane is built.
- On the paved deck: a 11.5 m helipad disc with a white perimeter line, touchdown ring, H marking and
  12 green perimeter lights; a glass wind screen between the pad and the lounge (with a walking gap);
  a tapered windsock on a pole clear of the pad; planters with shrubs on the north strip; and three
  loungers with side tables on a south terrace behind a glass wind screen.
- Beside the pad, a glass-walled lounge pavilion: stone floor slab, corner posts, full-height glass on
  all four sides (west side split by a 4.2 m sliding-door opening with its two doors slid open inside),
  mullions, headers and shoes, a stone canopy with a dark cap, warm strip lights under the canopy, and
  a lit name sign on the west face looking over the pad. Inside: a bar along the north wall (counter,
  five stools facing it, back-bar with three lit bottle shelves), a sofa and two lounge chairs round a
  coffee table facing the east glass, a side table, and a planter with a shrub in the south-east corner.
- No new perimeter rail: a rail close to a helipad would foul its obstacle-free area, and the host
  roof's own parapet stands beyond the flat area the trace grid proves (the grid samples at least to
  the deck edge, and 2 m past it on towx_ towers). The glass wind screens are the wind protection.
- Real light actors: at most four shadowless point lights per venue (lounge, two pad floods on
  the canopy, lounger terrace), budget 12 for the job. Everything else that glows is emissive
  material. No people, no real brands, invented lounge names only. No browns: pale stone, whites,
  slate fabric, black metal, steel, glass.

Meshes are built here at run time from raw triangles (the city_rooftops.py / hang_rooftops.py MD
machinery, copied so nothing is imported across jobs): chamfered boxes, lathes and bars, one material
per part, instanced one actor per part across the city. Assets go in /Game/City/Paradise/HelipadLounges
(materials M_Phx_*, meshes SM_Phx_*). The rail/lounge glass reuses the storefronts' glass instance
(/Game/City/Storefronts/MI/MI_SF_Glass, on main) when present, otherwise a tinted glass of our own.

Photoreal pass (job 628, pass_par_helipad_lounges): same prefix, folder, module and placements.
What changed:
- Bug: Batch queued its instances by (part, mesh, shadow) only, so bottles of different glass
  colours silently took the first colour queued (every bottle one material) and their actors
  shared one label. The material is now part of the key and of the actor label.
- Pad: the perimeter line, touchdown ring and H are 0.6 cm thick rings and slabs sunk into the
  deck (the old line floated 0.4 cm and the H slabs were coplanar with the deck top, which
  flickers); a steel band runs round the rim; the 12 green lights are seated in steel trim
  rings with a capped lens (the old cone ended in zero-area triangles).
- Lounge: eight warm puck downlights under the canopy (trim ring + lens), so the lit glass reads
  lit at night; the under-canopy LED strips are set into the canopy instead of ending coplanar
  with it; the second sliding door panel is added (a 4.2 m opening had one 2.1 m panel), with its
  rails and inside pulls on both; the sign standoffs reach the glass; two floodlight housings on
  the canopy's west edge carry the pad lights (moved off the pad centre, where they hung 1.7 m
  over the pad with no fixture).
- Bar: a two-tap chrome tower with a drip tray and two tumblers on the top.
- Seating: a flat-woven rug under the group, a stone tray and two tumblers on the coffee table.
- Entry: a slim console against the west glass with a stoneware vase.
- Loungers: a rolled towel on each. Terrace: a slim lamp post under the terrace light.
- Materials: the amber bottle (the only brown in the set) is gone: blue, green and clear glass
  only, plus a grey rug. No people, no new brands.
Model: SubQ Savant 1.4 Free (photoreal pass 628; base script by Muse Ember)

Run in the live editor (PC session only):
    py "Scripts/par_helipad_lounges.py"
Log: par_helipad_lounges.txt next to this script.
"""
import math
import os
import random
import re
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import city_plan as CP  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "phpx_"
FOLDER = "City/Paradise/HelipadLounges"
ASSETS = "/Game/City/Paradise/HelipadLounges"

STEP = 600.0             # scan lattice (6 m), as hang_rooftops.py
ROOF_MIN = 1500.0        # a roof must be at least this far above street G (15 m)
FLAT_TOL = 60.0          # neighbours / support samples count as the same roof within this (cm)
FLAT_R = 320.0           # neighbour sampling radius for the flat test
FLAT_NEED = 6            # of the 8 neighbours
MARGIN = 400.0           # keep 4 m clear of rooftop plant, cranes, helipads and hatches
CLAIM_H = 450.0          # venue check/claim height: covers the canopy (339) and the windsock pole top (425)
MAX_VENUES = 3           # "a few downtown tower roofs"
MAX_LIGHTS = 12          # shadowless point lights, budget for the whole job
SEED = 59133

SHRUB = "/Game/Exterior/Props/SM_ext_shrub"    # on main: unreal/Content/Exterior/Props/SM_ext_shrub.uasset
GLASS_EXISTING = "/Game/City/Storefronts/MI/MI_SF_Glass"   # on main, used as lounge glass by many jobs

# the roof slab itself on the real buildings (city_rooftops.py's rule)
ROOF_SURFACE = re.compile(r"_rooftop(_\d+)?$")
REAL_PREFIXES = ("hqk_", "bldk_", "entx_")

# ------------------------------------------------------------------ module layout (venue-local, cm)
# Local frame: deck centred on (0, 0), x along the deck (pad west, lounge east), y to the north.
# Deck top is z+5 over the roof (pavers); the lounge floor slab top is z+17. Furniture stands on those.
W = 3350.0               # deck along x: 300 margin + 1150 pad + 450 gap + 1150 lounge + 300 margin
D = 2150.0               # deck along y: lounge 1350 + 400 margin each side (pad 1150 fits inside)
PAD_R = 575.0
PAD_CX, PAD_CY = -800.0, 0.0            # pad disc: x -1375..-225, y -575..575
LOUNGE_CX = 800.0                       # lounge walls: x 225..1375, y -675..675
LOUNGE_X0, LOUNGE_X1 = 225.0, 1375.0
LOUNGE_Y0, LOUNGE_Y1 = -675.0, 675.0
DECK_T = 5.0                            # paver top, relative to the roof surface
FLOOR_T = 17.0                          # lounge slab top, relative to the roof surface

NAMES = ["AERIS SKY LOUNGE", "VERTICA HELIPAD LOUNGE", "THE HELIPORT LOUNGE"]

L = []
placed = {}
LIGHTS = [0]
MAT_OK = {}
FLAGGED = set()     # base materials already checked for the instanced-static-mesh usage flag


def log(msg):
    L.append(str(msg))
    print(str(msg))


def count(key, n=1):
    placed[key] = placed.get(key, 0) + n


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def local(x, y, yaw, lx, ly):
    """World (x, y) of a venue-local offset (lx, ly) on an object at (x, y, yaw)."""
    r = math.radians(yaw)
    return x + math.cos(r) * lx - math.sin(r) * ly, y + math.sin(r) * lx + math.cos(r) * ly


def rot2(lx, ly, deg):
    r = math.radians(deg)
    return lx * math.cos(r) - ly * math.sin(r), lx * math.sin(r) + ly * math.cos(r)


_sds = [None]
NO_SHADOW_MATS = ("glass", "glow", "pad_green")


def ism_actor(label, sm, mat_list, transforms, no_shadow=False):
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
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
    for i, m_ in enumerate(mat_list):
        if m_ is not None:
            comp.set_material(i, m_)
    if no_shadow:
        try:
            comp.set_editor_property("cast_shadow", False)
        except Exception as e:  # noqa: BLE001
            log(f"  note: {label}: cast_shadow not set ({e})")
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts the attach
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is None:
            continue
        base = _m.get_base_material()
        if base is None:
            continue
        bname = base.get_name()
        if bname in FLAGGED:
            continue
        FLAGGED.add(bname)
        try:
            if base.get_editor_property("used_with_instanced_static_meshes"):
                continue                    # already flagged (a shared project material): leave it alone
        except Exception:  # noqa: BLE001
            pass
        unreal.MaterialEditingLibrary.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """One InstancedStaticMeshComponent actor per (part, mesh): transforms queued, flushed once at the end."""

    def __init__(self):
        self.q = {}

    def mesh(self, key, sm, mat, x, y, z, yaw=0.0, s=1.0, no_shadow=False):
        # the material is part of the key: a part reused in several materials (the bottles) must not
        # collapse into one batch that keeps only the first material queued for it
        mk = mat.get_name() if mat is not None else ""
        ent = self.q.setdefault((key, sm, no_shadow, mk), (mat, []))
        ent[1].append(xform(x, y, z, yaw, s))

    def flush(self):
        n = 0
        for (key, sm, no_shadow, mk), (mat, ts) in self.q.items():
            ism_actor(f"{key}_{mk}" if mk else key, sm, [mat], ts, no_shadow)
            n += len(ts)
        k = len(self.q)
        self.q = {}
        log(f"instanced {n} pieces in {k} actors")
        return n


# ------------------------------------------------------------------ materials
def make_mat(name, rgb, rough=0.5, metal=0.0, emit=None, two_sided=False):
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        log(f"  note: {name}: used_with_instanced_static_meshes not set ({e})")
    col = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    col.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(col, "", MP.MP_BASE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 150)
    r.set_editor_property("r", float(rough))
    mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    mt = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 250)
    mt.set_editor_property("r", float(metal))
    mel.connect_material_property(mt, "", MP.MP_METALLIC)
    try:
        m.set_editor_property("two_sided", bool(two_sided))
    except Exception as e:  # noqa: BLE001
        log(f"  note: {name}: two_sided not set ({e})")
    if emit:
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 350)
        e.set_editor_property("constant", unreal.LinearColor(rgb[0] * emit, rgb[1] * emit, rgb[2] * emit, 1.0))
        mel.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


MAT = {}


def build_materials():
    specs = {
        "stone": ("M_Phx_StonePale", (0.62, 0.61, 0.58), 0.65, 0.0, None),
        "stone_mid": ("M_Phx_StoneMid", (0.47, 0.47, 0.46), 0.70, 0.0, None),
        "dark_stone": ("M_Phx_DarkStone", (0.07, 0.07, 0.075), 0.35, 0.0, None),
        "white": ("M_Phx_White", (0.80, 0.80, 0.79), 0.45, 0.0, None),
        "pad_deck": ("M_Phx_PadDeck", (0.095, 0.095, 0.105), 0.80, 0.0, None),
        "black_metal": ("M_Phx_BlackMetal", (0.030, 0.030, 0.035), 0.40, 0.85, None),
        "steel": ("M_Phx_Steel", (0.56, 0.56, 0.57), 0.32, 1.0, None),
        "fabric": ("M_Phx_FabricLight", (0.62, 0.62, 0.60), 0.92, 0.0, None),
        "slate": ("M_Phx_FabricSlate", (0.24, 0.27, 0.31), 0.90, 0.0, None),
        "fabric_white": ("M_Phx_FabricWhite", (0.82, 0.82, 0.80), 0.85, 0.0, None, True),
        "rug": ("M_Phx_Rug", (0.30, 0.31, 0.33), 0.95, 0.0, None),
        "soil": ("M_Phx_Soil", (0.030, 0.030, 0.030), 0.95, 0.0, None),
        "glow": ("M_Phx_GlowWarm", (1.00, 0.62, 0.28), 0.40, 0.0, 3.0, True),
        "pad_green": ("M_Phx_PadLight", (0.06, 0.70, 0.14), 0.40, 0.0, 3.0),
        "bottle_blue": ("M_Phx_BottleBlue", (0.06, 0.10, 0.20), 0.12, 0.0, 0.35),
        "bottle_green": ("M_Phx_BottleGreen", (0.05, 0.20, 0.08), 0.15, 0.0, 0.4),
        "bottle_clear": ("M_Phx_BottleClear", (0.50, 0.55, 0.55), 0.10, 0.0, 0.3),
    }
    for key, spec in specs.items():
        name, rgb, rough, metal, emit = spec[:5]
        ts = spec[5] if len(spec) > 5 else False
        MAT[key] = make_mat(name, rgb, rough, metal, emit, ts)
    # lounge glass: the storefronts' glass instance when it is in the project (many jobs use it as
    # rail_glass), otherwise our own dark tinted glass.
    if unreal.EditorAssetLibrary.does_asset_exist(GLASS_EXISTING):
        MAT["glass"] = unreal.load_asset(GLASS_EXISTING)
        log(f"lounge glass: existing {GLASS_EXISTING}")
    else:
        MAT["glass"] = make_mat("M_Phx_Glass", (0.03, 0.045, 0.06), 0.03, 0.4)
        log("lounge glass: own dark glass (storefront glass not found)")
    MAT_OK["shrub"] = unreal.EditorAssetLibrary.does_asset_exist(SHRUB)
    if not MAT_OK["shrub"]:
        log(f"{SHRUB} not found: planters get soil only")


# ------------------------------------------------------------------ generated meshes (no engine primitives)
# The raw-mesh machinery of city_rooftops.py / hang_rooftops.py, copied here (nothing is imported across
# jobs): every piece is a real mesh built once from raw triangles, chamfered boxes, lathes and bars,
# each carrying one material; a piece is a few meshes placed with one transform. Furniture local frame:
# base at z 0, centred on x 0, y 0; seating local forward is +x (the sitter faces +x, backrest on -x).
FLIP = True      # triangle winding of the generated meshes (as street_life.py / city_rooftops.py)


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _norm(a):
    ln = math.sqrt(_dot(a, a)) or 1.0
    return (a[0] / ln, a[1] / ln, a[2] / ln)


def _rot(yaw=0.0, pitch=0.0, roll=0.0):
    """3x3 rotation (roll about x, then pitch about y, then yaw about z), degrees."""
    cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    cr, sr = math.cos(math.radians(roll)), math.sin(math.radians(roll))
    rz = ((cy, -sy, 0.0), (sy, cy, 0.0), (0.0, 0.0, 1.0))
    ry = ((cp, 0.0, sp), (0.0, 1.0, 0.0), (-sp, 0.0, cp))
    rx = ((1.0, 0.0, 0.0), (0.0, cr, -sr), (0.0, sr, cr))

    def mul(a, b):
        return tuple(tuple(sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)) for i in range(3))
    return mul(rz, mul(ry, rx))


def _apply(m, p):
    return (m[0][0] * p[0] + m[0][1] * p[1] + m[0][2] * p[2],
            m[1][0] * p[0] + m[1][1] * p[1] + m[1][2] * p[2],
            m[2][0] * p[0] + m[2][1] * p[1] + m[2][2] * p[2])


class MD:
    """Raw mesh data. Each triangle keeps how it should face: ("away", point) for convex parts, ("out" / "in", axis
    point) for the walls of round parts round a vertical axis, ("dir", vector) for flat faces. build() turns every
    triangle to match, so the builders below need not care about winding."""

    def __init__(self):
        self.v, self.uv, self.t = [], [], []

    def _vert(self, p, uv=(0.0, 0.0)):
        self.v.append(tuple(float(c) for c in p))
        self.uv.append(uv)
        return len(self.v) - 1

    def quad(self, ps, face):
        i = [self._vert(p, u) for p, u in zip(ps, ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)))]
        self.t += [(i[0], i[1], i[2], face), (i[0], i[2], i[3], face)]

    def add(self, other, off=(0.0, 0.0, 0.0), yaw=0.0, pitch=0.0, roll=0.0):
        """Copy another MD in, rotated (degrees) and moved."""
        m = _rot(yaw, pitch, roll)
        base = len(self.v)
        for p, u in zip(other.v, other.uv):
            q = _apply(m, p)
            self._vert((q[0] + off[0], q[1] + off[1], q[2] + off[2]), u)
        for a, b, c, (mode, ref) in other.t:
            if mode == "dir":
                ref2 = _apply(m, ref)
            else:
                q = _apply(m, ref)
                ref2 = (q[0] + off[0], q[1] + off[1], q[2] + off[2])
            if mode in ("out", "in") and (abs(pitch) > 1e-6 or abs(roll) > 1e-6):
                mode = "away" if mode == "out" else mode    # only yaw keeps an axis vertical; tipped round parts are
            self.t.append((a + base, b + base, c + base, (mode, ref2)))    # closed and convex enough for "away"
        return self

    # -- convex parts
    def box(self, x0, x1, y0, y1, z0, z1, e=1.0):
        """A box with every edge chamfered by e (hard edges: each face, strip and corner has its own vertices)."""
        sx, sy, sz = x1 - x0, y1 - y0, z1 - z0
        e = max(0.0, min(e, sx / 2.2, sy / 2.2, sz / 2.2))
        a, b, c = sx / 2.0, sy / 2.0, sz / 2.0
        A, B, C = a - e, b - e, c - e
        o = ((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0)
        face = ("away", o)

        def Pp(x, y, z):
            return (o[0] + x, o[1] + y, o[2] + z)
        for s in (-1.0, 1.0):
            self.quad([Pp(s * a, -B, -C), Pp(s * a, B, -C), Pp(s * a, B, C), Pp(s * a, -B, C)], face)
            self.quad([Pp(-A, s * b, -C), Pp(A, s * b, -C), Pp(A, s * b, C), Pp(-A, s * b, C)], face)
            self.quad([Pp(-A, -B, s * c), Pp(A, -B, s * c), Pp(A, B, s * c), Pp(-A, B, s * c)], face)
        if e <= 0.0:
            return self
        for s1 in (-1.0, 1.0):
            for s2 in (-1.0, 1.0):
                self.quad([Pp(s1 * a, s2 * B, -C), Pp(s1 * A, s2 * b, -C),
                           Pp(s1 * A, s2 * b, C), Pp(s1 * a, s2 * B, C)], face)
                self.quad([Pp(s1 * a, -B, s2 * C), Pp(s1 * A, -B, s2 * c),
                           Pp(s1 * A, B, s2 * c), Pp(s1 * a, B, s2 * C)], face)
                self.quad([Pp(-A, s1 * b, s2 * C), Pp(-A, s1 * B, s2 * c),
                           Pp(A, s1 * B, s2 * c), Pp(A, s1 * b, s2 * C)], face)
        for s1 in (-1.0, 1.0):
            for s2 in (-1.0, 1.0):
                for s3 in (-1.0, 1.0):
                    i = [self._vert(Pp(s1 * a, s2 * B, s3 * C)), self._vert(Pp(s1 * A, s2 * b, s3 * C)),
                         self._vert(Pp(s1 * A, s2 * B, s3 * c))]
                    self.t.append((i[0], i[1], i[2], face))
        return self

    def bar(self, p0, p1, w, h=None, up=(0.0, 0.0, 1.0)):
        """A straight bar of w x h section from p0 to p1 (a strut, a rail, a rung, a cable)."""
        h = w if h is None else h
        d = _norm(_sub(p1, p0))
        s = _cross(d, up)
        if _dot(s, s) < 1e-6:
            s = _cross(d, (1.0, 0.0, 0.0))
        s = _norm(s)
        t = _cross(s, d)
        return self.prism(p0, p1, (s[0] * w / 2, s[1] * w / 2, s[2] * w / 2),
                          (t[0] * h / 2, t[1] * h / 2, t[2] * h / 2))

    def prism(self, p0, p1, sv, tv):
        """A four-sided prism along p0 -> p1 whose section has half-axes sv and tv (tilted blades use this)."""
        mid = ((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0)
        face = ("away", mid)

        def corner(p, i, j):
            return (p[0] + i * sv[0] + j * tv[0], p[1] + i * sv[1] + j * tv[1], p[2] + i * sv[2] + j * tv[2])
        ring = ((-1, -1), (1, -1), (1, 1), (-1, 1))
        for k in range(4):
            i0, j0 = ring[k]
            i1, j1 = ring[(k + 1) % 4]
            self.quad([corner(p0, i0, j0), corner(p0, i1, j1), corner(p1, i1, j1), corner(p1, i0, j0)], face)
        self.quad([corner(p0, i, j) for i, j in ring], face)
        self.quad([corner(p1, i, j) for i, j in ring], face)
        return self

    # -- round parts round a vertical axis at (cx, cy)
    def lathe(self, cx, cy, prof, n=24, top=True, bottom=False, inner=False):
        """A smooth round wall through prof [(z, r)] bottom to top; top/bottom caps on request. inner: the wall faces
        the axis (the inside of a stack or a shroud)."""
        rows = []
        for (z, r) in prof:
            rows.append([self._vert((cx + r * math.cos(2 * math.pi * j / n), cy + r * math.sin(2 * math.pi * j / n), z),
                                    (j / float(n), z / 100.0)) for j in range(n + 1)])
        face = ("in" if inner else "out", (cx, cy, 0.0))
        for i in range(len(rows) - 1):
            for j in range(n):
                a, b, c, d = rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]
                self.t += [(a, b, c, face), (a, c, d, face)]
        for cap, (z, r), up in ((top, prof[-1], 1.0), (bottom, prof[0], -1.0)):
            if cap and r > 0.01:
                self.disc(cx, cy, z, r, n, up)
        return self

    def cyl(self, cx, cy, z0, z1, r, n=24, top=True, bottom=False):
        return self.lathe(cx, cy, [(z0, r), (z1, r)], n, top, bottom)

    def disc(self, cx, cy, z, r, n=24, up=1.0):
        c = self._vert((cx, cy, z))
        rim = [self._vert((cx + r * math.cos(2 * math.pi * j / n), cy + r * math.sin(2 * math.pi * j / n), z))
               for j in range(n)]
        for j in range(n):
            self.t.append((c, rim[j], rim[(j + 1) % n], ("dir", (0.0, 0.0, up))))
        return self

    def annulus(self, cx, cy, z, ro, ri, n=48, up=1.0):
        for j in range(n):
            a0, a1 = 2 * math.pi * j / n, 2 * math.pi * (j + 1) / n
            c0, s0, c1, s1 = math.cos(a0), math.sin(a0), math.cos(a1), math.sin(a1)
            self.quad([(cx + ri * c0, cy + ri * s0, z), (cx + ro * c0, cy + ro * s0, z),
                       (cx + ro * c1, cy + ro * s1, z), (cx + ri * c1, cy + ri * s1, z)], ("dir", (0.0, 0.0, up)))
        return self

    def tube(self, cx, cy, z0, z1, ro, ri, n=24):
        """A hollow round wall (a stool footring, a fire-pit rim): outside, inside, top and bottom rims."""
        self.lathe(cx, cy, [(z0, ro), (z1, ro)], n, top=False)
        self.lathe(cx, cy, [(z0, ri), (z1, ri)], n, top=False, inner=True)
        for j in range(n):
            a0, a1 = 2 * math.pi * j / n, 2 * math.pi * (j + 1) / n
            c0, s0, c1, s1 = math.cos(a0), math.sin(a0), math.cos(a1), math.sin(a1)
            self.quad([(cx + ri * c0, cy + ri * s0, z1), (cx + ro * c0, cy + ro * s0, z1),
                       (cx + ro * c1, cy + ro * s1, z1), (cx + ri * c1, cy + ri * s1, z1)], ("dir", (0.0, 0.0, 1.0)))
            self.quad([(cx + ri * c0, cy + ri * s0, z0), (cx + ro * c0, cy + ro * s0, z0),
                       (cx + ro * c1, cy + ro * s1, z0), (cx + ri * c1, cy + ri * s1, z0)], ("dir", (0.0, 0.0, -1.0)))
        return self


def oriented(md):
    """Every triangle of md as (a, b, c) with cross(b - a, c - a) pointing the way its facing rule says."""
    out = []
    for a, b, c, (mode, ref) in md.t:
        pa, pb, pc = md.v[a], md.v[b], md.v[c]
        n = _cross(_sub(pb, pa), _sub(pc, pa))
        cen = ((pa[0] + pb[0] + pc[0]) / 3.0, (pa[1] + pb[1] + pc[1]) / 3.0, (pa[2] + pb[2] + pc[2]) / 3.0)
        if mode == "dir":
            want = ref
        elif mode in ("out", "in"):
            want = (cen[0] - ref[0], cen[1] - ref[1], 0.0)
            if mode == "in":
                want = (-want[0], -want[1], 0.0)
        else:
            want = _sub(cen, ref)
        out.append((a, b, c) if _dot(n, want) >= 0.0 else (a, c, b))
    return out


MESH_TRIS = {}
MESHES = {}


def mesh_asset(name, md):
    """A static mesh asset ASSETS/name from an MD (city_rooftops.mesh_asset, with MD's facing rule)."""
    path = f"{ASSETS}/{name}"
    sm = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if sm is None:
        sm = tools.create_asset(name, ASSETS, unreal.StaticMesh, None)
    if sm is None:
        raise RuntimeError(f"could not create mesh {path}")
    d = unreal.StaticMesh.create_static_mesh_description(sm)
    d.reserve_new_vertices(len(md.v))
    d.reserve_new_vertex_instances(len(md.v))
    d.reserve_new_triangles(len(md.t))
    vi = []
    for (x, y, z), (u, v) in zip(md.v, md.uv):
        vid = d.create_vertex()
        d.set_vertex_position(vid, unreal.Vector(x, y, z))
        ins = d.create_vertex_instance(vid)
        d.set_vertex_instance_uv(ins, unreal.Vector2D(u, v), 0)
        vi.append(ins)
    pg = d.create_polygon_group()
    d.set_polygon_group_material_slot_name(pg, "m")
    for a, b, c in oriented(md):
        d.create_triangle(pg, [vi[a], vi[c], vi[b]] if FLIP else [vi[a], vi[b], vi[c]])
    sm.build_from_static_mesh_descriptions([d], False, False)
    for _ in range(max(1, sm.get_num_sections(0)) - len(sm.static_materials)):
        sm.add_material(unreal.load_asset("/Engine/EngineMaterials/DefaultMaterial"))
    MESH_TRIS[name] = len(md.t)
    return sm


def mesh_of(key, md):
    """The cached SM_Phx_<Key> asset for a part key."""
    name = "SM_Phx_" + "".join(w.capitalize() for w in key.split("_"))
    if name not in MESHES:
        MESHES[name] = mesh_asset(name, md)
    return MESHES[name]


# ---- furniture meshes (local frame: base z 0, centred x/y, seating faces +x), as hang_rooftops.py's
def tilted_box(sx, sy, sz):
    """A box centred on the origin, size sx x sy x sz (pitched by the caller via MD.add, for back cushions)."""
    return MD().box(-sx / 2, sx / 2, -sy / 2, sy / 2, -sz / 2, sz / 2, min(2.0, sx / 4.0))


def m_sofa():
    frame = MD()
    frame.box(-42, 40, -105, 105, 14, 36, 2.0)                       # base
    frame.box(-42, -28, -105, 105, 36, 80, 2.0)                       # back frame
    for sy in (-1.0, 1.0):
        frame.box(-42, 42, (95 if sy > 0 else -105), (105 if sy > 0 else -95), 36, 64, 1.5)   # arms
    steel = MD()
    for sx in (-34.0, 32.0):
        for sy in (-92.0, 92.0):
            steel.box(sx - 3, sx + 3, sy - 3, sy + 3, 0, 14, 0.6)
    fabric = MD()
    for sy in (-51.5, 51.5):                                          # two seat cushions
        fabric.box(-28, 38, sy - 48, sy + 48, 36, 51, 3.0)
        fabric.add(tilted_box(14, 92, 42), (-23, sy, 60), pitch=-12.0)   # back cushions, leaning back
    return [("sofa_frame", frame, "black_metal"), ("sofa_steel", steel, "steel"), ("sofa_fabric", fabric, "fabric")]


def m_lounge_chair():
    frame = MD()
    frame.box(-45, 45, -42, 42, 16, 34, 2.0)                          # seat frame
    for sy in (-40.5, 40.5):
        frame.box(-32, 30, sy - 3, sy + 3, 34, 58, 1.2)                # arms, inset 1.5 from the frame sides
    frame.add(MD().box(-4, 4, -42, 42, -33, 33, 1.5), (-36, 0, 62), pitch=-38.0)  # back shell, tilted
    steel = MD()
    for sx in (-36.0, 36.0):
        for sy in (-34.0, 34.0):
            steel.box(sx - 3, sx + 3, sy - 3, sy + 3, 0, 16, 0.6)
    fabric = MD()
    fabric.box(-18, 44, -38, 38, 34, 48, 3.0)                         # seat cushion
    fabric.add(tilted_box(11, 76, 56), (-27, 0, 63), pitch=-38.0)   # back cushion
    return [("chair_frame", frame, "black_metal"), ("chair_steel", steel, "steel"), ("chair_fabric", fabric, "slate")]


def m_coffee_table():
    top = MD().box(-62, 62, -31, 31, 40, 46, 1.5)
    legs = MD()
    legs.box(-54, 54, -24, 24, 12, 16, 0.6)                           # lower shelf
    for sx in (-50.0, 50.0):
        for sy in (-20.0, 20.0):
            legs.box(sx - 2.5, sx + 2.5, sy - 2.5, sy + 2.5, 0, 40, 0.4)
    return [("ctable_top", top, "stone"), ("ctable_frame", legs, "black_metal")]


def m_side_table():
    top = MD().cyl(0.0, 0.0, 52, 57, 30, 24, True, True)      # capped underneath too: no open top
    stem = MD().cyl(0.0, 0.0, 6, 52, 4, 16).cyl(0.0, 0.0, 0, 6, 19, 24)
    return [("stable_top", top, "stone"), ("stable_stem", stem, "black_metal")]


def m_stool():
    metal = MD()
    metal.cyl(0.0, 0.0, 7, 76, 4.5, 16)                              # stem, base to seat underside
    metal.cyl(0.0, 0.0, 0, 7, 24, 24)                                 # base disc
    metal.tube(0.0, 0.0, 27, 31, 18, 15.5, 24)                        # footring
    for a in (0.0, 90.0, 180.0, 270.0):                               # spokes tying the ring to the stem
        r = math.radians(a)
        metal.bar((0.0, 0.0, 29.0), (16 * math.cos(r), 16 * math.sin(r), 29.0), 3.0)
    seat = MD().cyl(0.0, 0.0, 76, 84, 21, 24, True, True)   # capped underneath: no open seat shell
    back = MD()
    back.add(tilted_box(6, 40, 24), (-20, 0, 95), pitch=-8.0)         # low backrest on the -x side
    back.bar((-19.0, -14.0, 84.0), (-21.0, -12.0, 92.0), 3.0)         # its two supports from the seat edge
    back.bar((-19.0, 14.0, 84.0), (-21.0, 12.0, 92.0), 3.0)
    return [("stool_metal", metal, "black_metal"), ("stool_seat", seat, "fabric"), ("stool_back", back, "black_metal")]


def m_bar_counter(ln):
    body = MD()
    body.box(-35, 35, -ln / 2, ln / 2, 8, 104, 2.0)                   # dark-metal body
    body.box(-30, 30, -ln / 2 + 6, ln / 2 - 6, 0, 8, 0.8)             # kick recess
    fins = MD()
    y = -ln / 2 + 24
    while y <= ln / 2 - 24:                                           # vertical fins proud of the front (+x)
        fins.box(35, 40, y - 3, y + 3, 10, 100, 0.6)
        y += 18.0
    fins.box(40, 46, -ln / 2 + 10, ln / 2 - 10, 22, 27, 0.8)           # footrail, clear of the fins
    top = MD().box(-46, 46, -ln / 2 - 6, ln / 2 + 6, 104, 111, 1.5)   # stone top, overhang both faces
    glow = MD().box(30.5, 34.5, -ln / 2 + 12, ln / 2 - 12, 7.6, 8.4, 0.3)   # toe-kick wash under the body
    return [(f"bar_body{int(ln)}", body, "black_metal"), (f"bar_fins{int(ln)}", fins, "steel"),
            (f"bar_top{int(ln)}", top, "stone"), (f"bar_glow{int(ln)}", glow, "glow")]


def m_back_bar(ln):
    frame = MD()
    for sy in (-1.0, 1.0):                                            # end panels
        frame.box(-20, 20, sy * (ln / 2 - 5) - 5, sy * (ln / 2 - 5) + 5, 0, 212, 1.5)
    frame.box(-20, -16, -ln / 2, ln / 2, 0, 212, 0.8)                 # back panel
    frame.box(-20, 20, -ln / 2, ln / 2, 206, 214, 1.2)                # top
    shelves = MD()
    for z in (58, 108, 158):                                          # three bottle shelves
        shelves.box(-16, 17, -ln / 2 + 10, ln / 2 - 10, z, z + 4, 0.6)
    strip = MD().box(14, 17, -ln / 2 + 10, ln / 2 - 10, 196, 199, 0.5)   # warm strip under the top
    return [(f"back_frame{int(ln)}", frame, "black_metal"), (f"back_shelf{int(ln)}", shelves, "dark_stone"),
            (f"back_strip{int(ln)}", strip, "glow")]


def m_bottle():
    prof = [(0.0, 4.2), (20.0, 4.2), (24.0, 3.4), (29.0, 1.5), (32.0, 1.3)]
    return [("bottle", MD().lathe(0.0, 0.0, prof, 12, top=True), None)]   # material set per batch below


def m_planter_long(ln=240):
    stone = MD().box(-ln / 2, ln / 2, -27, 27, 0, 52, 2.0)
    cope = MD()
    cope.box(-ln / 2 - 3, ln / 2 + 3, -33, -27, 52, 58, 0.8)
    cope.box(-ln / 2 - 3, ln / 2 + 3, 27, 33, 52, 58, 0.8)
    cope.box(-ln / 2 - 3, -ln / 2 + 3, -27, 27, 52, 58, 0.8)
    cope.box(ln / 2 - 3, ln / 2 + 3, -27, 27, 52, 58, 0.8)
    soil = MD().box(-ln / 2 + 4, ln / 2 - 4, -23, 23, 48, 54, 0.5)
    return [("planter_stone", stone, "stone_mid"), ("planter_cope", cope, "stone"), ("planter_soil", soil, "soil")]


def m_planter_box(s=95):
    stone = MD().box(-s / 2, s / 2, -s / 2, s / 2, 0, 52, 2.0)
    cope = MD()
    cope.box(-s / 2 - 3, s / 2 + 3, -s / 2 - 3, -s / 2 + 3, 52, 58, 0.8)
    cope.box(-s / 2 - 3, s / 2 + 3, s / 2 - 3, s / 2 + 3, 52, 58, 0.8)
    cope.box(-s / 2 - 3, -s / 2 + 3, -s / 2 + 3, s / 2 - 3, 52, 58, 0.8)
    cope.box(s / 2 - 3, s / 2 + 3, -s / 2 + 3, s / 2 - 3, 52, 58, 0.8)
    soil = MD().box(-s / 2 + 5, s / 2 - 5, -s / 2 + 5, s / 2 - 5, 48, 54, 0.5)
    return [("pbox_stone", stone, "stone_mid"), ("pbox_cope", cope, "stone"), ("pbox_soil", soil, "soil")]


def m_lounger():
    frame = MD()
    frame.box(-92, 92, -32, 32, 22, 30, 1.2)                          # white frame deck
    for sx in (-78.0, 78.0):
        for sy in (-26.0, 26.0):
            frame.box(sx - 4, sx + 4, sy - 4, sy + 4, 0, 22, 0.6)
    fabric = MD()
    fabric.box(-90, 90, -29, 29, 30, 39, 2.5)                         # mattress
    fabric.add(tilted_box(58, 54, 9), (-66, 0, 54), pitch=-32.0)  # raised head section
    fabric.box(-88, -62, -17, 17, 39, 47, 2.5)                        # pillow, flat at the head end
    return [("lounge_frame", frame, "white"), ("lounge_fabric", fabric, "fabric_white")]


# ---- photoreal pass additions (job 628): every piece stays inside the same validated venue box
def m_rug(w=520, d=420):
    """A flat-woven rug under the seating group: a 1.2 cm field, its foot sunk into the floor slab."""
    return [("rug", MD().box(-w / 2, w / 2, -d / 2, d / 2, -0.15, 1.2, 0.3), "rug")]


def m_tray(ln=46, wd=30):
    """A stone serving tray on the coffee table: a base and a raised rim."""
    base = MD().box(-ln / 2, ln / 2, -wd / 2, wd / 2, -0.2, 1.0, 0.3)
    rim = MD()
    rim.box(-ln / 2, ln / 2, -wd / 2, -wd / 2 + 2, 1.0, 3.0, 0.2)
    rim.box(-ln / 2, ln / 2, wd / 2 - 2, wd / 2, 1.0, 3.0, 0.2)
    rim.box(-ln / 2, -ln / 2 + 2, -wd / 2 + 2, wd / 2 - 2, 1.0, 3.0, 0.2)
    rim.box(ln / 2 - 2, ln / 2, -wd / 2 + 2, wd / 2 - 2, 1.0, 3.0, 0.2)
    return [("tray_base", base, "stone"), ("tray_rim", rim, "steel")]


def m_tumbler():
    """A short glass tumbler, open at the top, on a closed base sunk 0.15 into the surface."""
    prof = [(-0.15, 3.0), (0.3, 3.4), (9.6, 3.9), (10.0, 3.8)]
    return [("tumbler", MD().lathe(0.0, 0.0, prof, 16, top=False, bottom=True), "bottle_clear")]


def m_tap_tower():
    """A two-tap chrome tower for the bar top: a column, two spouts over the counter and two tap
    handles behind, on a drip tray."""
    body = MD()
    body.cyl(0.0, 0.0, -0.2, 3.0, 6.0, 16)
    body.cyl(0.0, 0.0, 3.0, 24.0, 2.4, 16)
    body.cyl(0.0, 0.0, 24.0, 27.0, 4.2, 16)
    for sy in (-5.0, 5.0):
        body.bar((1.2, sy, 20.0), (8.0, sy, 12.0), 1.5)              # spout, out over the counter
        body.bar((0.0, sy, 25.0), (-3.0, sy, 32.0), 1.7)             # tap handle, leaning back
    tray = MD().box(-8.0, 12.0, -16.0, 16.0, -0.2, 0.6, 0.2)         # drip tray, flush on the top
    return [("tap_body", body, "steel"), ("tap_tray", tray, "black_metal")]


def m_console(ln=180):
    """A slim entry console against the west glass: a stone top, a dark shelf and four legs."""
    top = MD().box(-45, 45, -ln / 2, ln / 2, 82, 88, 1.2)
    shelf = MD().box(-35, 35, -ln / 2 + 10, ln / 2 - 10, 22, 25, 0.5)
    legs = MD()
    for sx in (-38.0, 38.0):
        for sy in (-1.0, 1.0):
            legs.box(sx - 3, sx + 3, sy * (ln / 2 - 6) - 3, sy * (ln / 2 - 6) + 3, -0.15, 82, 0.6)
    return [("console_top", top, "stone"), ("console_shelf", shelf, "dark_stone"),
            ("console_legs", legs, "black_metal")]


def m_vase():
    """A tall stoneware vase for the console: a hollow lathe, closed at the foot."""
    prof = [(-0.15, 9.0), (5.0, 12.0), (16.0, 14.0), (28.0, 9.5), (36.0, 5.5), (39.0, 5.0)]
    return [("vase", MD().lathe(0.0, 0.0, prof, 20, top=False, bottom=True), "white")]


def m_towel():
    """A rolled towel lying across a lounger (34 cm long, along y), bottom at z 0."""
    roll = MD().cyl(0.0, 0.0, -17.0, 17.0, 6.3, 16, top=True, bottom=True)
    band = MD().cyl(0.0, 0.0, -3.0, 3.0, 6.8, 16, top=True, bottom=True)
    out = MD()
    out.add(roll, (0.0, 0.0, 6.15), roll=90.0)
    out.add(band, (0.0, 0.0, 6.15), roll=90.0)
    return [("towel", out, "fabric_white")]


def m_lamp_post():
    """A slim terrace lamp post whose 2.1 m head carries the terrace light: a foot, a post, a shade
    and a warm lens under it."""
    post = MD()
    post.cyl(0.0, 0.0, 0.0, 4.0, 14.0, 16)
    post.cyl(0.0, 0.0, 4.0, 200.0, 3.5, 12)
    post.cyl(0.0, 0.0, 200.0, 212.0, 9.0, 16)
    lens = MD().disc(0.0, 0.0, 200.2, 7.0, 16, up=-1.0)   # just over the post top, inside the shade
    return [("terr_post", post, "black_metal"), ("terr_lens", lens, "glow")]


# ---- deck, pad, lounge structure and windsock (built in venue-local coordinates, base at the roof)
def m_deck(w, d):
    """Pavers (110 cm module, 2 cm joints, 5 cm thick) and a dark border strip, for a w x d deck."""
    pave = MD()
    nx = max(1, int(round(w / 110.0)))
    ny = max(1, int(round(d / 110.0)))
    pw, pd = w / nx, d / ny
    for i in range(nx):
        for j in range(ny):
            x0, y0 = -w / 2 + i * pw, -d / 2 + j * pd
            pave.box(x0 + 1, x0 + pw - 1, y0 + 1, y0 + pd - 1, 0, 5, 0.4)
    border = MD()
    bw = 22.0
    border.box(-w / 2, w / 2, -d / 2, -d / 2 + bw, 0, 6, 0.5)
    border.box(-w / 2, w / 2, d / 2 - bw, d / 2, 0, 6, 0.5)
    border.box(-w / 2, -w / 2 + bw, -d / 2 + bw, d / 2 - bw, 0, 6, 0.5)
    border.box(w / 2 - bw, w / 2, -d / 2 + bw, d / 2 - bw, 0, 6, 0.5)
    return [(f"deck_pave{int(w)}x{int(d)}", pave, "stone"), (f"deck_bord{int(w)}x{int(d)}", border, "dark_stone")]


def m_pad():
    """Helipad disc on the deck top: chamfered non-slip deck at z 5..15 with a steel edge band, and at
    z 15.6 (0.6 cm proud, sunk into the deck so no face is coplanar with it) a white perimeter line, a
    touchdown ring and an H. Twelve green perimeter lights just inside the edge, each seated in a
    steel trim ring with a capped lens."""
    deck = MD().lathe(PAD_CX, PAD_CY, [(5.0, PAD_R - 10.0), (7.0, PAD_R), (13.0, PAD_R), (15.0, PAD_R - 10.0)], 64, top=True)
    edge = MD().tube(PAD_CX, PAD_CY, 7.0, 13.0, PAD_R + 1.0, PAD_R - 0.2, 64)   # inner wall inside the deck
    mark = MD()
    mark.tube(PAD_CX, PAD_CY, 14.8, 15.6, 545.0, 515.0, 64)           # perimeter line
    mark.tube(PAD_CX, PAD_CY, 14.8, 15.6, 330.0, 302.0, 48)           # touchdown ring
    mark.box(PAD_CX - 150, PAD_CX - 90, PAD_CY - 170, PAD_CY + 170, 14.8, 15.6, 0.0)    # H strokes (along y)
    mark.box(PAD_CX + 90, PAD_CX + 150, PAD_CY - 170, PAD_CY + 170, 14.8, 15.6, 0.0)
    mark.box(PAD_CX - 90, PAD_CX + 90, PAD_CY - 28, PAD_CY + 28, 14.8, 15.6, 0.0)       # H crossbar
    lights = MD()
    trim = MD()
    for a in range(12):
        ang = math.radians(a * 30.0 + 15.0)
        lx, ly = PAD_CX + 558.0 * math.cos(ang), PAD_CY + 558.0 * math.sin(ang)
        lights.lathe(lx, ly, [(13.6, 8.0), (19.0, 7.0), (22.0, 3.0), (22.8, 1.4)], 12, top=True)
        trim.tube(lx, ly, 13.6, 16.2, 10.6, 7.8, 12)                 # inner wall inside the lens
    return [("pad_deck", deck, "pad_deck"), ("pad_edge", edge, "steel"), ("pad_mark", mark, "white"),
            ("pad_light", lights, "pad_green"), ("pad_light_trim", trim, "black_metal")]


def _wall_glass(md, horiz, fixed, a0, a1, z0, z1):
    """One glass pane on a wall line: horiz walls run along x at y=fixed, others along y at x=fixed."""
    t = 0.8
    if horiz:
        md.box(a0, a1, fixed - t, fixed + t, z0, z1, 0.3)
    else:
        md.box(fixed - t, fixed + t, a0, a1, z0, z1, 0.3)


def m_lounge():
    """The glass-walled lounge pavilion and the two wind screens, in venue coordinates. Walls stand on
    the floor slab top (z 17) to the header underside (z 292); the canopy slab is z 320..334 with a
    dark cap z 334..339. The west wall has a 4.2 m door opening (y -210..210) with two sliding panels
    parked open inside the south and north glass segments."""
    floor = MD()
    floor.box(205, 1395, -695, 695, 5, 17, 1.5)                       # stone floor slab on the deck
    floor.box(185, 205, -210, 210, 5, 9, 0.6)                         # door threshold step down to the deck
    stone = MD()
    stone.box(185, 1415, -715, 715, 320, 334, 2.0)                    # canopy slab, overhangs the walls by 40
    dark = MD()
    dark.box(175, 1425, -725, 725, 334, 339, 1.0)                     # dark canopy cap
    dark.box(207, 213, -300, 300, 240, 304, 0.8)                      # lit sign panel on the west face
    frame = MD()
    for (px, py) in ((LOUNGE_X0, LOUNGE_Y0), (LOUNGE_X0, LOUNGE_Y1), (LOUNGE_X1, LOUNGE_Y0), (LOUNGE_X1, LOUNGE_Y1)):
        frame.box(px - 6, px + 6, py - 6, py + 6, 17, 320, 0.8)       # corner posts
    # headers (z 292..320) and bottom shoes (z 17..25)
    frame.box(LOUNGE_X1 - 4, LOUNGE_X1 + 4, -669, 669, 292, 320, 0.6)  # east
    frame.box(LOUNGE_X0 - 4, LOUNGE_X0 + 4, -669, 669, 292, 320, 0.6)  # west (continuous over the door)
    frame.box(231, 1369, LOUNGE_Y1 - 4, LOUNGE_Y1 + 4, 292, 320, 0.6)  # north
    frame.box(231, 1369, LOUNGE_Y0 - 4, LOUNGE_Y0 + 4, 292, 320, 0.6)  # south
    frame.box(LOUNGE_X1 - 3, LOUNGE_X1 + 3, -669, 669, 17, 25, 0.5)
    frame.box(LOUNGE_X0 - 3, LOUNGE_X0 + 3, -669, -210, 17, 25, 0.5)
    frame.box(LOUNGE_X0 - 3, LOUNGE_X0 + 3, 210, 669, 17, 25, 0.5)
    frame.box(231, 1369, LOUNGE_Y1 - 3, LOUNGE_Y1 + 3, 17, 25, 0.5)
    frame.box(231, 1369, LOUNGE_Y0 - 3, LOUNGE_Y0 + 3, 17, 25, 0.5)
    # mullions between the glass panes
    for my in (-335.0, 0.0, 335.0):
        frame.box(LOUNGE_X1 - 3, LOUNGE_X1 + 3, my - 3, my + 3, 25, 292, 0.4)
    for mx in (512.0, 800.0, 1088.0):
        frame.box(mx - 3, mx + 3, LOUNGE_Y1 - 3, LOUNGE_Y1 + 3, 25, 292, 0.4)
        frame.box(mx - 3, mx + 3, LOUNGE_Y0 - 3, LOUNGE_Y0 + 3, 25, 292, 0.4)
    for my in (-440.0, 440.0):
        frame.box(LOUNGE_X0 - 3, LOUNGE_X0 + 3, my - 3, my + 3, 25, 292, 0.4)
    # door jambs and the parked sliding door's rails
    for jy in (-210.0, 210.0):
        frame.box(LOUNGE_X0 - 6, LOUNGE_X0 + 6, jy - 3, jy + 3, 17, 292, 0.5)
    for sgn in (-1.0, 1.0):                                           # both parked sliding panels
        frame.box(243, 251, sgn * 205, sgn * 415, 25, 31, 0.4)        # bottom rail
        frame.box(243, 251, sgn * 205, sgn * 415, 279, 285, 0.4)      # top rail
        frame.box(247.4, 250.4, sgn * 220, sgn * 224, 95, 155, 0.4)   # inside pull at the leading edge
    # sign panel standoffs, from the panel back (x 213) to the west glass face (x 224.2)
    for sy in (-250.0, 250.0):
        frame.box(213, 224.6, sy - 3, sy + 3, 268, 278, 0.4)
    # wind screen between pad and lounge (x 0, y -675..100; the gap past y 100 is the walking route)
    frame.box(-3, 3, -675, 100, 5, 13, 0.5)                           # shoe
    frame.box(-4.5, 4.5, -675, 100, 150, 158, 0.6)                    # top rail
    for py in (-675.0, -450.0, -225.0, 0.0, 100.0):
        frame.box(-3, 3, py - 3, py + 3, 5, 155, 0.4)
    # wind screen along the lounger terrace (y -1040, x 250..1300)
    frame.box(250, 1300, -1044, -1036, 5, 13, 0.5)
    frame.box(250, 1300, -1044.5, -1035.5, 150, 158, 0.6)
    for px in (250.0, 550.0, 900.0, 1300.0):
        frame.box(px - 3, px + 3, -1043, -1037, 5, 155, 0.4)
    # windsock pole at the north strip, clear of the pad (pad north edge y 575; pole at y 950)
    frame.cyl(-150.0, 950.0, 5, 425, 4.0, 12)
    frame.cyl(-150.0, 950.0, 5, 13, 14.0, 16)
    frame.cyl(-150.0, 950.0, 392, 412, 6.5, 16)                       # swivel hub at the sock mouth
    frame.cyl(-150.0, 950.0, 425, 430, 5.0, 12)                       # pole cap
    glass = MD()
    _wall_glass(glass, False, LOUNGE_X1, -669, 669, 25, 292)           # east
    _wall_glass(glass, False, LOUNGE_X0, -669, -210, 25, 292)          # west, south segment
    _wall_glass(glass, False, LOUNGE_X0, 210, 669, 25, 292)            # west, north segment
    _wall_glass(glass, True, LOUNGE_Y1, 231, 1369, 25, 292)            # north
    _wall_glass(glass, True, LOUNGE_Y0, 231, 1369, 25, 292)            # south
    glass.box(246, 247.6, -415, -205, 31, 279, 0.3)                    # sliding doors, parked open inside
    glass.box(246, 247.6, 205, 415, 31, 279, 0.3)
    glass.box(-0.8, 0.8, -675, 100, 13, 150, 0.3)                      # pad wind screen pane
    glass.box(250, 1300, -1040.8, -1039.2, 13, 150, 0.3)               # terrace wind screen pane
    glow = MD()
    glow.box(1360, 1370, -600, 600, 318, 321, 0.3)                     # strip lights set into the canopy
    glow.box(300, 1300, 660, 670, 318, 321, 0.3)
    glow.box(300, 1300, -670, -660, 318, 321, 0.3)
    for dx in (450.0, 650.0, 850.0, 1050.0):                           # warm puck downlights on the soffit
        for dy in (-330.0, 330.0):
            frame.tube(dx, dy, 317.6, 320.5, 11.0, 9.0, 20)            # trim ring, top set into the canopy
            glow.disc(dx, dy, 318.2, 9.0, 20, up=-1.0)                 # lens facing down
    for fy in (-430.0, 430.0):                                         # pad flood housings on the west edge
        frame.box(191, 208, fy - 24, fy + 24, 306, 320.5, 0.8)         # top set into the canopy
        glow.box(190, 192, fy - 20, fy + 20, 309, 317, 0.3)
    return [("lg_floor", floor, "stone_mid"), ("lg_stone", stone, "stone"), ("lg_dark", dark, "dark_stone"),
            ("lg_frame", frame, "black_metal"), ("lg_glass", glass, "glass"), ("lg_glow", glow, "glow")]


def _oct_tube(md, x0, x1, cy, cz, r0, r1, n=8, wall=1.2, rim0=False, rim1=False, tip=False):
    """One tapered octagonal tube along +x at (cy, cz): outer and inner walls, an end rim at x0 and/or
    x1 when asked, and a closed tip at x1 when asked (joined sections and bands stay open)."""
    def ring(x, r):
        return [(x, cy + r * math.cos(2 * math.pi * j / n + math.pi / n),
                 cz + r * math.sin(2 * math.pi * j / n + math.pi / n)) for j in range(n)]
    ro0, ro1 = ring(x0, r0), ring(x1, r1)
    ri0, ri1 = ring(x0, r0 - wall), ring(x1, r1 - wall)
    for j in range(n):
        k = (j + 1) % n
        a = 2 * math.pi * (j + 0.5) / n + math.pi / n
        out_f = ("dir", (0.0, math.cos(a), math.sin(a)))
        in_f = ("dir", (0.0, -math.cos(a), -math.sin(a)))
        md.quad([ro0[j], ro0[k], ro1[k], ro1[j]], out_f)
        md.quad([ri0[j], ri0[k], ri1[k], ri1[j]], in_f)
        if rim0:
            md.quad([ro0[j], ro0[k], ri0[k], ri0[j]], ("dir", (-1.0, 0.0, 0.0)))
        if rim1:
            md.quad([ro1[j], ro1[k], ri1[k], ri1[j]], ("dir", (1.0, 0.0, 0.0)))
    if tip:
        c = md._vert((x1, cy, cz))
        tipv = [md._vert(p) for p in ro1]
        for j in range(n):
            md.t.append((c, tipv[j], tipv[(j + 1) % n], ("dir", (1.0, 0.0, 0.0))))


def m_windsock():
    """Tapered windsock at the pole top (-150, 950, z 400), streaming east (+x) away from the pad in
    three banded sections, plus its steel bands. Venue coordinates (built into the venue mesh)."""
    sock = MD()
    segs = ((-150.0, -103.0, 17.0, 13.5), (-103.0, -57.0, 13.5, 10.0), (-57.0, -10.0, 10.0, 6.0))
    for i, (x0, x1, r0, r1) in enumerate(segs):
        _oct_tube(sock, x0, x1, 950.0, 400.0, r0, r1, rim0=(i == 0), tip=(i == len(segs) - 1))
    bands = MD()
    for (bx, br) in ((-103.0, 14.3), (-57.0, 10.8)):
        _oct_tube(bands, bx - 1.5, bx + 1.5, 950.0, 400.0, br, br, wall=0.8, rim0=True, rim1=True)
    return [("sock", sock, "fabric_white"), ("sock_band", bands, "steel")]


PARTS = {}
STRUCT = []


def build_pieces():
    """Every piece's meshes, as {piece: [(part key, mesh, material key)]} plus the venue STRUCT list
    (deck, pad, lounge and windsock, built in venue coordinates and placed at each venue origin)."""
    specs = {
        "sofa": m_sofa(), "lounge_chair": m_lounge_chair(), "coffee_table": m_coffee_table(),
        "side_table": m_side_table(), "stool": m_stool(), "planter_long": m_planter_long(),
        "planter_box": m_planter_box(), "lounger": m_lounger(), "bar800": m_bar_counter(800.0),
        "backbar800": m_back_bar(800.0), "rug": m_rug(), "tray": m_tray(), "tumbler": m_tumbler(),
        "tap_tower": m_tap_tower(), "console": m_console(), "vase": m_vase(), "towel": m_towel(),
        "lamp_post": m_lamp_post(),
    }
    bottle_md = m_bottle()[0][1]
    specs["bottle"] = [("bottle", bottle_md, None)]
    for piece, parts in specs.items():
        PARTS[piece] = []
        for key, md, mk in parts:
            PARTS[piece].append((key, mesh_of(key, md), mk))
    struct_specs = m_deck(W, D) + m_pad() + m_lounge() + m_windsock()
    for key, md, mk in struct_specs:
        STRUCT.append((key, mesh_of(key, md), mk))
    log("meshes: " + ", ".join(f"{k} {v}" for k, v in sorted(MESH_TRIS.items())))
    return PARTS


def place(b, piece, x, y, z, yaw=0.0, s=1.0):
    """Queue every part of a furniture piece at (x, y, z) with the piece's yaw."""
    for key, sm, mk in PARTS[piece]:
        mat = MAT[mk] if mk else None
        b.mesh(key, sm, mat, x, y, z, yaw, s, no_shadow=(mk in NO_SHADOW_MATS if mk else False))
    count(piece)


def place_shrub(b, x, y, z, s):
    if MAT_OK.get("shrub"):
        b.mesh("shrub", SHRUB, None, x, y, z, random.Random(int(x * 3 + y * 7 + z) & 0x7FFFFFFF).uniform(0, 360), s)
        count("shrub")


BOTTLE_MATS = ("bottle_blue", "bottle_green", "bottle_clear")


def bottles_on_shelf(b, cx, cy, zroof, vyaw, lx, ly, yaw_rel, ln, shelf_z, rng):
    """A row of lit bottles on one back-bar shelf. The shelf runs along the bar's local y; the back-bar
    centre is at venue-local (lx, ly) with venue-relative yaw yaw_rel, on the lounge floor (zroof+FLOOR_T)."""
    n = max(4, int(ln // 55))
    sm = PARTS["bottle"][0][1]
    for i in range(n):
        off = -ln / 2 + 40 + (ln - 80) * (i + 0.5) / n + rng.uniform(-6, 6)
        ox, oy = rot2(2, off, yaw_rel)
        wx, wy = local(cx, cy, vyaw, lx + ox, ly + oy)
        mk = BOTTLE_MATS[rng.randrange(3)]
        b.mesh("bottle", sm, MAT[mk], wx, wy, zroof + FLOOR_T + shelf_z + 4, vyaw + yaw_rel,
               rng.uniform(0.9, 1.1), no_shadow=True)
    count("bottle_row", n)


# ------------------------------------------------------------------ lights and text
def point_light(label, x, y, z, cd, radius, temp=2700.0):
    if LIGHTS[0] >= MAX_LIGHTS:
        log(f"  light budget used up: {label} skipped")
        return
    try:
        a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
        c = a.point_light_component
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
        c.set_editor_property("intensity", float(cd))
        c.set_editor_property("attenuation_radius", float(radius))
        c.set_editor_property("use_temperature", True)
        c.set_editor_property("temperature", float(temp))
        c.set_editor_property("cast_shadows", False)
        a.set_actor_label(P + label)
        a.set_folder_path(FOLDER + "/Lights")
        LIGHTS[0] += 1
        count("light")
    except Exception as e:  # noqa: BLE001
        log(f"light {label} not made: {e}")


def spawn_text(label, text, x, y, z, yaw, size):
    """Lit name lettering just off a sign panel's face (yaw = the way the text faces, its outward normal)."""
    try:
        a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                      unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
        c = a.text_render
        try:
            c.set_editor_property("text", text)
        except Exception:  # noqa: BLE001
            c.set_text(text)
        c.set_editor_property("world_size", float(size))
        c.set_editor_property("text_render_color", unreal.Color(r=255, g=214, b=160, a=255))
        try:
            c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
            c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
        except Exception as e:  # noqa: BLE001
            log(f"  text alignment not set for {label}: {e}")
        a.set_actor_label(P + label)
        a.set_folder_path(FOLDER + "/Text")
        count("sign_text")
    except Exception as e:  # noqa: BLE001
        log(f"text {label} not made: {e}")


# ------------------------------------------------------------------ venue layout (venue-local frame)
def vplace(b, piece, cx, cy, zroof, vyaw, lx, ly, zrel, yaw_rel=0.0, s=1.0):
    """Place a furniture piece at venue-local (lx, ly), zrel above the roof surface, facing yaw_rel
    relative to the venue (its own forward is local +x)."""
    wx, wy = local(cx, cy, vyaw, lx, ly)
    place(b, piece, wx, wy, zroof + zrel, vyaw + yaw_rel, s)


def shrubs_in_planter(b, cx, cy, zroof, vyaw, lx, ly, yaw_rel, along, soil_z):
    """Three shrubs along a long planter's soil (hang_rooftops' planter_row spacing)."""
    rng = random.Random(int(lx * 3 + ly * 7 + soil_z) & 0x7FFFFFFF)
    for off in (-along / 2 + 40, 0.0, along / 2 - 40):
        ox, oy = rot2(off, 0.0, yaw_rel)
        wx, wy = local(cx, cy, vyaw, lx + ox, ly + oy)
        place_shrub(b, wx, wy, zroof + soil_z, rng.uniform(0.48, 0.60))


def build_venue(b, cx, cy, zroof, vyaw, idx, name):
    """One helipad sky lounge at (cx, cy) on a roof at zroof, venue yaw vyaw. All furniture is checked
    inside the validated footprint by layout (see the module constants); the venue box itself was
    clearance-checked and claimed by the caller before this runs."""
    rng = random.Random(SEED + idx * 131)
    for key, sm, mk in STRUCT:
        b.mesh(key, sm, MAT[mk], cx, cy, zroof, vyaw, 1.0, no_shadow=(mk in NO_SHADOW_MATS))
    count("venue_structure")
    # lounger terrace on the south strip (deck top), heads west, feet east toward the view
    for lx in (400.0, 750.0, 1100.0):
        vplace(b, "lounger", cx, cy, zroof, vyaw, lx, -900.0, DECK_T, 0.0)
    for lx in (575.0, 925.0):
        vplace(b, "side_table", cx, cy, zroof, vyaw, lx, -900.0, DECK_T, 0.0)
    # north strip planters with shrubs (deck top; soil top is planter base + 54)
    for lx in (450.0, 950.0):
        vplace(b, "planter_long", cx, cy, zroof, vyaw, lx, 950.0, DECK_T, 0.0)
        shrubs_in_planter(b, cx, cy, zroof, vyaw, lx, 950.0, 0.0, 240.0, DECK_T + 54.0)
    # lounge interior (floor slab top): bar along the north wall, stools facing it (north)
    vplace(b, "backbar800", cx, cy, zroof, vyaw, 800.0, 595.0, FLOOR_T, -90.0)
    vplace(b, "bar800", cx, cy, zroof, vyaw, 800.0, 435.0, FLOOR_T, -90.0)
    for sx in (500.0, 650.0, 800.0, 950.0, 1100.0):
        vplace(b, "stool", cx, cy, zroof, vyaw, sx, 305.0, FLOOR_T, 90.0)
    for sz_ in (58, 108, 158):   # shelf bottoms; bottles_on_shelf adds the 4 cm shelf thickness
        bottles_on_shelf(b, cx, cy, zroof, vyaw, 800.0, 595.0, -90.0, 800.0, sz_, rng)
    # sofa facing east across the coffee table, two chairs facing it (west), side table between them
    vplace(b, "sofa", cx, cy, zroof, vyaw, 550.0, -350.0, FLOOR_T, 0.0)
    vplace(b, "coffee_table", cx, cy, zroof, vyaw, 730.0, -350.0, FLOOR_T, 0.0)
    vplace(b, "lounge_chair", cx, cy, zroof, vyaw, 940.0, -480.0, FLOOR_T, 180.0)
    vplace(b, "lounge_chair", cx, cy, zroof, vyaw, 940.0, -220.0, FLOOR_T, 180.0)
    vplace(b, "side_table", cx, cy, zroof, vyaw, 940.0, -350.0, FLOOR_T, 0.0)
    # planter with a shrub in the south-east corner of the lounge
    vplace(b, "planter_box", cx, cy, zroof, vyaw, 1250.0, -500.0, FLOOR_T, 0.0)
    wx, wy = local(cx, cy, vyaw, 1250.0, -500.0)
    place_shrub(b, wx, wy, zroof + FLOOR_T + 54.0, 0.52)
    # photoreal pass 628: rug and tableware in the seating group, tap tower and glasses at the bar,
    # an entry console, a towel on each lounger and a lamp post under the terrace light
    vplace(b, "rug", cx, cy, zroof, vyaw, 746.0, -350.0, FLOOR_T, 0.0)
    vplace(b, "tray", cx, cy, zroof, vyaw, 730.0, -350.0, FLOOR_T + 46.0, 0.0)
    for gx in (700.0, 760.0):
        vplace(b, "tumbler", cx, cy, zroof, vyaw, gx, -330.0, FLOOR_T + 46.0, 0.0)
    vplace(b, "tap_tower", cx, cy, zroof, vyaw, 800.0, 455.0, FLOOR_T + 111.0, -90.0)
    for gx in (620.0, 980.0):
        vplace(b, "tumbler", cx, cy, zroof, vyaw, gx, 445.0, FLOOR_T + 111.0, 0.0)
    vplace(b, "console", cx, cy, zroof, vyaw, 275.0, 480.0, FLOOR_T, 0.0)
    vplace(b, "vase", cx, cy, zroof, vyaw, 275.0, 480.0, FLOOR_T + 88.0, 0.0)
    for lx in (400.0, 750.0, 1100.0):
        vplace(b, "towel", cx, cy, zroof, vyaw, lx + 55.0, -900.0, DECK_T + 39.0, 0.0)
    vplace(b, "lamp_post", cx, cy, zroof, vyaw, 750.0, -800.0, DECK_T, 0.0)
    # lit name sign on the west face, lettering 7 cm in front of the panel (panel west face x 207)
    tx, ty = local(cx, cy, vyaw, 200.0, 0.0)
    spawn_text(f"sign{idx}", name, tx, ty, zroof + 272.0, vyaw + 180.0, 40.0)
    # warm light in the lounge, cool floods over the pad, warm light on the lounger terrace
    lx_, ly_ = local(cx, cy, vyaw, 800.0, 0.0)
    point_light(f"l{idx}_lounge", lx_, ly_, zroof + 285.0, 80.0, 950.0, 2700.0)
    log(f"  venue {idx}: pad light moved from the pad centre at z 170 to the canopy flood housings at z 310")
    for fy, tag in ((-430.0, "S"), (430.0, "N")):
        px_, py_ = local(cx, cy, vyaw, 196.0, fy)
        point_light(f"l{idx}_pad{tag}", px_, py_, zroof + 310.0, 55.0, 1250.0, 4000.0)
    gx, gy = local(cx, cy, vyaw, 750.0, -800.0)
    point_light(f"l{idx}_terrace", gx, gy, zroof + 200.0, 40.0, 800.0, 2700.0)


# ------------------------------------------------------------------ roof finding (city_rooftops.py's method)
_IGN = []


def hidden_actors():
    """Actors the roof traces look through: every actor whose meshes are all hidden (jobs hide old
    buildings and keep their collision on). Our own are all destroyed before the scan."""
    out = []
    for a in ea.get_all_level_actors():
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if comps and not any(c.is_visible() for c in comps):
            out.append(a)
    return out


def roof_at(clear, x, y):
    """(top z, label of the actor hit) under (x, y): the same downward complex trace as
    Clearance.ground(), past World Partition HLOD stand-ins and hidden actors; this job's own pieces
    are all destroyed at the start and only spawned at the end (lights and text have no mesh to hit)."""
    ignore = list(_IGN)
    for _ in range(8):
        r = unreal.SystemLibrary.line_trace_single(clear.world, unreal.Vector(x, y, 60000.0),
                                                   unreal.Vector(x, y, -20000.0),
                                                   unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                                                   True, ignore, unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return None, ""
        t = h.to_tuple()
        if not t[0]:
            return None, ""
        actor = t[9] if len(t) > 9 and isinstance(t[9], unreal.Actor) else next(
            (v for v in t if isinstance(v, unreal.Actor)), None)
        if actor is not None and ("HLOD" in actor.get_actor_label() or "HLOD" in actor.get_class().get_name()):
            ignore.append(actor)
            continue
        return t[5].z, (actor.get_actor_label() if actor is not None else "")
    return None, ""


def roof_class(label):
    """'real' for a real building's rooftop slab, 'towx' for a generated tower's own mesh, else None."""
    if label.startswith(REAL_PREFIXES) and ROOF_SURFACE.search(label):
        return "real"
    if label.startswith("towx_") and "beacon" not in label:
        return "towx"
    return None


def block_tag(label):
    """towx_B_N2_p0 -> B_N2 (the block tag inside a generated tower's label)."""
    rest = label[5:]
    return rest.split("_p")[0] if "_p" in rest else rest


def host_match(who, cluster):
    """True when a trace hit on `who` is the cluster host's own roof surface. towx_ matches need the
    "_" boundary (block B_N2 must not match B_N20_*); real buildings match their own rooftop slab
    label exactly, so a trace on a neighbour's same-height roof never counts as the host's."""
    if cluster["kind"] == "real":
        return who == cluster["label"]
    tag = "towx_" + cluster["tag"]
    return who == tag or who.startswith(tag + "_")


def scan(clear):
    """Flat roof points on the downtown grid, clustered by (host actor, height). Returns roof clusters
    with a bounding box (expanded by one lattice step: a flat point's roof extends past the sample)."""
    x0, x1 = -55330.0, -7330.0
    y0, y1 = -37500.0, 25500.0
    clusters = {}
    nx = int((x1 - x0) / STEP)
    ny = int((y1 - y0) / STEP)
    for i in range(nx):
        x = x0 + (i + 0.5) * STEP
        for j in range(ny):
            y = y0 + (j + 0.5) * STEP
            z, who = roof_at(clear, x, y)
            if z is None or z < CP.G + ROOF_MIN:
                continue
            kind = roof_class(who)
            if kind is None:
                continue
            probe = {"kind": kind, "label": who, "tag": block_tag(who) if kind == "towx" else ""}
            good = 0
            for k in range(8):
                a = math.radians(k * 45.0)
                zn, wn = roof_at(clear, x + FLAT_R * math.cos(a), y + FLAT_R * math.sin(a))
                if zn is not None and abs(zn - z) <= FLAT_TOL and host_match(wn, probe):
                    good += 1
            if good < FLAT_NEED:
                continue
            ckey = (who, kind, int(round(z / 100.0)))
            c = clusters.setdefault(ckey, {"label": who, "kind": kind,
                                            "tag": probe["tag"], "zs": [], "pts": []})
            c["zs"].append(z)
            c["pts"].append((x, y))
    out = []
    for c in clusters.values():
        xs = [p[0] for p in c["pts"]]
        ys = [p[1] for p in c["pts"]]
        zs = sorted(c["zs"])
        c["z"] = zs[len(zs) // 2]
        c["bbox"] = (min(xs) - STEP, max(xs) + STEP, min(ys) - STEP, max(ys) + STEP)
        c["npts"] = len(c["pts"])
        bb = c["bbox"]
        c["area"] = (bb[1] - bb[0]) * (bb[3] - bb[2])
        out.append(c)
    out.sort(key=lambda c: (-c["area"], -c["z"], c["label"]))
    log(f"roof clusters: {len(out)} flat roof planes (real slabs and tower roofs, >=15 m up)")
    for c in out[:20]:
        bb = c["bbox"]
        log(f"  roof {c['label']} [{c['kind']}] z {c['z']:.0f} ({(c['z'] - CP.G) / 100:.0f} m up), "
            f"{(bb[1] - bb[0]) / 100:.0f} x {(bb[3] - bb[2]) / 100:.0f} m traced, {c['npts']} flat points")
    return out


def clearance_ok(clear, cluster, cx, cy, z, w, d):
    """The 4 m clearance check over the venue box. For a generated tower, only the host tower's own
    pieces may block (its whole-tower bounding box covers its roof; obs_deck.py makes the same
    exception) - every other actor still blocks, and the protected areas / bay water always block."""
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2
    why = clear.blocked_by(x0, x1, y0, y1, z + 1, z + CLAIM_H, margin=MARGIN)
    if why is None:
        return True, ""
    if cluster["kind"] != "towx":
        return False, why
    if why.startswith("protected"):
        return False, why
    accepted = ("towx_" + cluster["tag"], "towx_beacons")
    try:
        hits = clear._hits((x0, x1, y0, y1, z + 1, z + CLAIM_H), MARGIN)  # noqa: SLF001 - see obs_deck precedent
        labels = {clear.boxes[i][1] for i in hits if clear.boxes[i][0] is not None}
    except Exception as e:  # noqa: BLE001
        return False, f"towx exception unavailable ({e}); first blocker {why}"
    bad = sorted(lb for lb in labels if not any(lb == a or lb.startswith(a + "_") for a in accepted))
    if bad:
        return False, bad[0]
    return True, ""


def support_ok(clear, cluster, cx, cy, z, w, d):
    """Dense trace grid over the venue: every sample must land on the host roof at the one height.
    For towx_ towers a ring 2 m outside the venue is sampled too, so same-mesh clutter (penthouse,
    parapet, crane base) just outside the deck also rejects the spot (the 4 m margin cannot see
    inside one mesh)."""
    pts = []
    xs = []
    x = cx - w / 2 + 75
    while x <= cx + w / 2 - 74:
        xs.append(x)
        x += 150.0
    ys = []
    y = cy - d / 2 + 75
    while y <= cy + d / 2 - 74:
        ys.append(y)
        y += 150.0
    for gx in xs:
        for gy in ys:
            pts.append((gx, gy))
    per = []
    nxx = max(2, int(w / 150.0))
    nyy = max(2, int(d / 150.0))
    for i in range(nxx + 1):
        per.append((cx - w / 2 + 20 + (w - 40) * i / nxx, cy - d / 2 + 20))
        per.append((cx - w / 2 + 20 + (w - 40) * i / nxx, cy + d / 2 - 20))
    for j in range(nyy + 1):
        per.append((cx - w / 2 + 20, cy - d / 2 + 20 + (d - 40) * j / nyy))
        per.append((cx + w / 2 - 20, cy - d / 2 + 20 + (d - 40) * j / nyy))
    pts += per
    if cluster["kind"] == "towx":
        ap = 200.0
        for i in range(9):
            t = i / 8.0
            pts.append((cx - w / 2 - ap + (w + 2 * ap) * t, cy - d / 2 - ap))
            pts.append((cx - w / 2 - ap + (w + 2 * ap) * t, cy + d / 2 + ap))
            pts.append((cx - w / 2 - ap, cy - d / 2 - ap + (d + 2 * ap) * t))
            pts.append((cx + w / 2 + ap, cy - d / 2 - ap + (d + 2 * ap) * t))
    for (gx, gy) in pts:
        zn, who = roof_at(clear, gx, gy)
        if zn is None or abs(zn - z) > FLAT_TOL or not host_match(who, cluster):
            return False, (gx, gy, zn, who)
    return True, None


def try_venue(clear, cluster, tries=40):
    """Search centre-out inside the traced flat area for one validated spot, venue yaw 0 then 90.
    Returns (cx, cy, vyaw) or None."""
    bb = cluster["bbox"]
    for vyaw, w, d in ((0.0, W, D), (90.0, D, W)):
        cx0, cx1 = bb[0] + w / 2, bb[1] - w / 2
        cy0, cy1 = bb[2] + d / 2, bb[3] - d / 2
        if cx1 < cx0 or cy1 < cy0:
            continue
        mx, my = (bb[0] + bb[1]) / 2, (bb[2] + bb[3]) / 2
        cands = []
        gx = cx0
        while gx <= cx1 + 1:
            gy = cy0
            while gy <= cy1 + 1:
                cands.append((math.hypot(gx - mx, gy - my), gx, gy))
                gy += 250.0
            gx += 250.0
        cands.sort()
        tried = 0
        for _dist, gx, gy in cands:
            if tried >= tries:
                break
            tried += 1
            ok, _why = clearance_ok(clear, cluster, gx, gy, cluster["z"], w, d)
            if not ok:
                continue
            ok, _bad = support_ok(clear, cluster, gx, gy, cluster["z"], w, d)
            if not ok:
                continue
            return gx, gy, vyaw
    return None


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors")

    clear = CC.Clearance(own_prefix=P, log=log)
    _IGN[:] = hidden_actors()
    log(f"roof traces look through {len(_IGN)} hidden actors (and HLOD stand-ins)")
    build_materials()
    build_pieces()
    b = Batch()
    clusters = scan(clear)

    venues = 0
    for cluster in clusters:
        if venues >= MAX_VENUES:
            break
        spot = try_venue(clear, cluster)
        if not spot:
            log(f"no validated {W / 100:.1f} x {D / 100:.1f} m spot on roof {cluster['label']} "
                f"at z {cluster['z']:.0f}: skipped")
            continue
        cx, cy, vyaw = spot
        w_used, d_used = (W, D) if vyaw == 0.0 else (D, W)
        venues += 1
        name = NAMES[(venues - 1) % len(NAMES)]
        # claim the venue box before building, so a later venue (another cluster on the same roof)
        # cannot overlap it
        clear.claim(cx - w_used / 2, cx + w_used / 2, cy - d_used / 2, cy + d_used / 2,
                    cluster["z"] + 1, cluster["z"] + CLAIM_H)
        build_venue(b, cx, cy, cluster["z"], vyaw, venues, name)
        count("venue")
        log(f"venue {venues}: '{name}' ({w_used / 100:.1f} x {d_used / 100:.1f} m, yaw {vyaw:.0f}) on "
            f"{cluster['label']} roof at ({cx:.0f},{cy:.0f},{cluster['z']:.0f}), "
            f"{(cluster['z'] - CP.G) / 100:.0f} m over the street")

    b.flush()
    log("placed counts: " + (", ".join(f"{k} {v}" for k, v in sorted(placed.items())) or "nothing"))
    log(f"venues built: {venues} (target: a few, at most {MAX_VENUES}; each a {W / 100:.1f} x "
        f"{D / 100:.1f} m helipad lounge module on its own downtown roof plane)")
    if not venues:
        log("no downtown roof held the helipad lounge module: nothing built (see the roof cluster log above)")
    log(f"skipped {clear.skipped} spots that were not clear")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-1800:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
