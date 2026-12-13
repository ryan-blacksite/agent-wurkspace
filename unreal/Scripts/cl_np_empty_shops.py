"""cl_np_empty_shops: North pad shops, lit fittings, stock and readable signs (job 227 of the office swarm).

SWARM.md job 227, word for word:
    "Cleanup: North pad shops: lit fittings, stock and readable signs"
(City cleanup 209-262, Dec 13; label prefix cl227x_, folder City/Cleanup/NorthPad.)

unreal/Jobs/CLEANUP_NOTES.md, word for word for this job:
    "North pad: Shops are empty with white boxes inside
    - Where: the shopfronts on the north pad at about x 2700, y 26000..30000. Shot 35_north_pad_street.jpg.
    - What's wrong: Three of the shops are dark and empty apart from plain white boxes. The shop signs are too small
      to read.
    - Done looks like: Every shop has lit fittings and stock inside, and a sign you can read from the street."

What it dresses, and where:
- The shopfronts on the north pad are the ground-floor bays of bayx_north_towers.py (job 46): a 6 m shop
  floor behind glass round each podium, with a lit ceiling, a white counter and two limestone display plinths per bay
  and an invented name on the fascia. This script adds inside and in front of those bays, on block N1: the block
  the note's span (about x 2700, y 26000..30000) is in. Block N2's shops are outside the noted span and are left to
  a follow-up (add "N2" to SCOPE_BLOCKS to dress them too). Nothing is removed, moved or hidden: the shops stay
  exactly as job 46 built them, and every new piece carries this job's own prefix.

What it adds, per shop (about 150-250 small pieces, all instanced):
- A lit sign over the shopfront: a dark stone face in a brushed-steel frame, a warm glow line under it and the
  shop's own invented name in big warm-white letters (sized to fit the bay), so the name reads from the street.
- Lit fittings: three pendant lamps (black drum shades, warm glowing diffusers), two ceiling LED strips and a
  strip under every shelf.
- Stock: one shelving wall (fins, four shelves with LED edges, goods), two window display tables, goods on the
  two display plinths and the counter top, a back-wall shelf with goods, and a potted plant by the door.
- The goods change with the shop's trade (read from its name): books, folded apparel, ceramics and homeware,
  jars and cups for food and drink, flower buckets for a florist.
- One warm, shadowless point light per shop, so the interiors read at night instead of going dark.

Rules kept:
- Additions only: it destroys only its own cl227x_* actors at the start (idempotent), and never any other actor,
  asset or file.
- Every piece or group is checked with one city_clear.Clearance (own prefix cl227x_) before it is placed and claimed
  after; a blocked spot is skipped and logged. The pad stands in the bay, so the Clearance is built with
  allow_water=True as jobs 45-47 do; every piece is attached to a shop standing on the traced floor, never over
  open water.
- Nothing is placed on a guessed height: each shop's floor is traced from just above the expected level, and
  every piece hangs from that floor (the sign 4.2-4.7 m up, the fittings under the ceiling, the stock on the
  shelves and plinths).
- Every loaded material and mesh already exists on main under unreal/Content; the four new flat materials are
  made at run time in /Game/City/Cleanup/NorthPad (nothing is committed as a binary asset).
- No people, no real brands, no browns: whites, greys, black metal, glass, sage, cream, navy and warm light.

No save step: whoever reviews the result saves it.
Run in the live editor (the PC session only, as RULES.md says), after jobs 45 and 46 have built on the pad (47's street
life sits below the sign line and is kept clear of):
    py "Scripts/cl_np_empty_shops.py"
Log: cl_np_empty_shops.txt next to this script.
"""
import json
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

# ------------------------------------------------------------------ names, paths, plan
P = "cl227x_"
FOLDER = "City/Cleanup/NorthPad"
ASSETS = "/Game/City/Cleanup/NorthPad"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
BLOCKS_JSON = os.path.join(HERE, "bayx_north_blocks.json")
SCOPE_BLOCKS = ("N1",)     # the block in the note's span; add "N2" to dress the rest of the pad
SEED = 227

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

# job 46 (bayx_north_towers.py) the shops belong to: its podium sizes, read from its script (not copied data)
INSET = 400.0             # block line to the podium glass line
H1 = 600.0                # shop floor height
PLATE_T = 120.0           # fascia plate over the shops: ceiling underside is H1 - PLATE_T
CORNER = 90.0             # corner column depth on the glass line
NAME_OFF = 30.6           # the shop's name actor stands this far out from the glass line
FLOOR_ABOVE_LOT = 10.0     # the shop floor slab sits on the lot: floor top = lot top + 10
# the ceiling underside is 470 over the shop floor (job 46: H1 - PLATE_T = 480 over its ground, the floor top is 10 up)

EXISTING = {
    "white": "/Game/Materials/CEO/M_Break_White",
    "black": "/Game/Materials/Eli/M_Eli_MatteBlack",
    "steel": "/Game/City/StreetLife/M_Lifex_BrushedSteel",
    "stone": "/Game/City/RealBuildings/M_RBT_Limestone",
    "floor": "/Game/Materials/M_Floor_Stone",
    "marble": "/Game/Materials/Exterior/M_Ext_BlackMarble",
    "glass": "/Game/City/Furniture/M_Furn_Glass",
    "warm": "/Game/Materials/Exterior/M_Ext_WarmStrip",
    "ceiling": "/Game/Materials/Exterior/M_Ext_WarmDownlight",
    "shelfglow": "/Game/City/StreetLife/M_Lifex_ShelfGlow",
    "counterglow": "/Game/City/StreetLife/M_Lifex_CounterGlow",
    "bulb": "/Game/City/StreetLife/M_Lifex_BulbWarm",
    "signglow": "/Game/City/Signage/M_SGN_GlowWarm",
    "shopglow": "/Game/City/Shops/M_SHOP_Glow",
    "planter": "/Game/City/StreetLife/M_Lifex_PlanterStone",
    "soil": "/Game/City/StreetLife/M_Lifex_Soil",
}
NEW = {  # made at run time in ASSETS: name -> (rgb, roughness)
    "sage": ((0.20, 0.27, 0.22), 0.60),
    "cream": ((0.80, 0.77, 0.70), 0.50),
    "slate": ((0.14, 0.16, 0.19), 0.50),
    "navy": ((0.05, 0.08, 0.16), 0.45),
}
LEAF_MESHES = {"leafA": "/Game/City/StreetLife/SM_Lifex_LeafA",
               "leafB": "/Game/City/StreetLife/SM_Lifex_LeafB"}
GOOD = ("white", "black", "steel", "stone", "sage", "cream", "slate", "navy")

EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
MEL = unreal.MaterialEditingLibrary
TOOLS = unreal.AssetToolsHelpers.get_asset_tools()

L = []
STATS = {}
M = {}
LEAF = {}
CLEAR = None


def log(msg):
    L.append(str(msg))
    print("CL227", msg)


def stat(k, n=1):
    STATS[k] = STATS.get(k, 0) + n


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]


def ism_actor(label, sm, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh + material. mat None keeps the mesh's own materials."""
    a = EAS.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)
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
    comp.set_static_mesh(unreal.load_asset(sm) if isinstance(sm, str) else sm)
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            MEL.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


class Batch:
    """Instances queued by (part key, mesh); each pair becomes one ISM actor labelled cl227x_<key>."""

    def __init__(self):
        self.q = {}

    def add(self, key, mesh, mat, t, shadow=True):
        e = self.q.setdefault((key, mesh), (mat, [], shadow))
        if e[0] != mat or e[2] != shadow:          # a part key must be one look: never silently the first one's
            raise ValueError("part %s mixes materials or shadow flags" % key)
        e[1].append(t)

    def cyl(self, key, mat, x, y, z0, z1, r, shadow=True):
        z0, z1 = sorted((z0, z1))
        if z1 - z0 < 0.05 or r < 0.05:
            return
        self.add(key, CYL, mat, xform(x, y, (z0 + z1) / 2.0, 0.0, r / 50.0, r / 50.0, (z1 - z0) / 100.0), shadow)

    def sphere(self, key, mat, x, y, z, r, shadow=True):
        if r < 0.05:
            return
        self.add(key, SPHERE, mat, xform(x, y, z, 0.0, r / 50.0), shadow)

    def flush(self):
        n = 0
        seen = {}
        for (key, mesh), (mat, ts, shadow) in sorted(self.q.items(), key=lambda kv: kv[0][0]):
            seen[key] = seen.get(key, 0) + 1          # one actor per mesh: key, key_2, key_3 ...
            ism_actor(key if seen[key] == 1 else "%s_%d" % (key, seen[key]), mesh, mat, ts, shadow)
            n += len(ts)
        log("instanced %d pieces in %d actors" % (n, len(self.q)))
        self.q = {}
        return n


B = Batch()


# ------------------------------------------------------------------ materials, names, lights
def make_flat(name, rgb, rough, metal=0.0, glow=0.0):
    path = "%s/%s" % (ASSETS, name)
    m = unreal.load_asset(path)
    if m is None:
        m = TOOLS.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError("could not create %s" % path)
    MEL.delete_all_material_expressions(m)
    c = MEL.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -500, 0)
    c.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    MEL.connect_material_property(c, "", unreal.MaterialProperty.MP_BASE_COLOR)
    if glow:
        e = MEL.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -500, 200)
        e.set_editor_property("constant", unreal.LinearColor(rgb[0] * glow, rgb[1] * glow, rgb[2] * glow, 1.0))
        MEL.connect_material_property(e, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    for val, prop, y in ((rough, unreal.MaterialProperty.MP_ROUGHNESS, 400),
                         (metal, unreal.MaterialProperty.MP_METALLIC, 500)):
        k = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, -250, y)
        k.set_editor_property("r", float(val))
        MEL.connect_material_property(k, "", prop)
    MEL.recompile_material(m)
    return m


def load_materials():
    global M, LEAF
    M, missing = {}, []
    for key, path in EXISTING.items():
        a = unreal.load_asset(path)
        if a is None:
            missing.append(path)
        M[key] = a
    for key, (rgb, rough) in NEW.items():
        M[key] = make_flat("M_NP_" + key.capitalize(), rgb, rough)
    LEAF = {}
    for key, path in LEAF_MESHES.items():
        a = unreal.load_asset(path)
        if a is None:
            missing.append(path)
        LEAF[key] = a
    if missing:
        raise RuntimeError("missing assets (should be on main): " + ", ".join(missing))
    log("materials: %d existing, %d made in %s; %d leaf meshes" % (len(EXISTING), len(NEW), ASSETS, len(LEAF)))


def text(label, words, x, y, z, yaw, size, color=(255, 240, 214)):
    """A warm-white sign name; yaw is the outward normal of the face it is on (job 46's convention)."""
    a = EAS.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                   unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw % 360.0))
    c = a.text_render
    for prop, val in (("text", words), ("world_size", float(size)),
                      ("text_render_color", unreal.Color(r=color[0], g=color[1], b=color[2], a=255)),
                      ("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER),
                      ("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)):
        try:
            c.set_editor_property(prop, val)
        except Exception as e:  # noqa: BLE001
            if prop == "text":
                c.set_text(words)
            else:
                log("text %s: %s not set (%s)" % (label, prop, e))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Signs")
    stat("name signs")
    return a


def point_light(label, x, y, z, cd, radius, color=(255, 205, 155)):
    """A warm shadowless point light (Map Check: no shadows a light doesn't need)."""
    a = EAS.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(cd))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("cast_shadows", False)
    c.set_editor_property("light_color", unreal.Color(r=color[0], g=color[1], b=color[2], a=255))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Lights")
    stat("lights")


# ------------------------------------------------------------------ the shops
def read_blocks():
    if not os.path.exists(BLOCKS_JSON):
        raise RuntimeError("%s not found next to this script: the north pad's plan (job 45) must be on the branch"
                           % os.path.basename(BLOCKS_JSON))
    with open(BLOCKS_JSON, "r", encoding="utf-8") as f:
        data = json.load(f)
    blocks = {}
    for b in data.get("blocks") or []:
        blocks[str(b.get("name"))] = (float(b["x0"]), float(b["x1"]), float(b["y0"]), float(b["y1"]),
                                      float(b.get("z", -3723.5)))
    if not blocks:
        raise RuntimeError("%s holds no blocks" % os.path.basename(BLOCKS_JSON))
    return blocks


def ism_transforms(label):
    """Every instance transform of the level's ISM actors with this label (job 46's pod piers and fittings)."""
    out = []
    for a in EAS.get_all_level_actors():
        if a.get_actor_label() != label:
            continue
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            for i in range(c.get_instance_count()):
                out.append(c.get_instance_transform(i, True))
    return out


class Shop:
    """One named shop bay: its glass line, its frame (o out from the glass, a along it, the viewer's right positive)
    and the floor it stands on."""

    def __init__(self, label, name, x, y, yaw, left, right, block, lot_z, left_wall, right_wall):
        self.label, self.name = label, name
        self.x, self.y, self.yaw = x, y, yaw
        self.c, self.s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        self.left, self.right = left, right
        self.half = (right - left) / 2.0
        self.block, self.lot_z = block, lot_z
        self.left_wall, self.right_wall = left_wall, right_wall
        self.floor = None
        self.pieces = 0

    def pt(self, o, a):
        return self.x + self.c * o - self.s * a, self.y + self.s * o + self.c * a

    def local(self, px, py):
        dx, dy = px - self.x, py - self.y
        return dx * self.c + dy * self.s, -dx * self.s + dy * self.c

    def rect(self, o0, o1, a0, a1):
        pts = [self.pt(o, a) for o in (o0, o1) for a in (a0, a1)]
        return (min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts))

    def chk(self, o0, o1, a0, a1, z0, z1, what, margin=1.0):
        r = self.rect(o0, o1, a0, a1)
        return CLEAR.is_clear(r[0], r[1], r[2], r[3], self.floor + z0, self.floor + z1, margin=margin,
                              what="%s %s" % (what, self.label))

    def take(self, o0, o1, a0, a1, z0, z1):
        r = self.rect(o0, o1, a0, a1)
        CLEAR.claim(r[0], r[1], r[2], r[3], self.floor + z0, self.floor + z1)

    def box(self, key, mat, o0, o1, a0, a1, z0, z1, shadow=True):
        if (abs(o1 - o0) < 0.05 or abs(a1 - a0) < 0.05 or abs(z1 - z0) < 0.05):
            return
        wx, wy = self.pt((o0 + o1) / 2.0, (a0 + a1) / 2.0)
        B.add(key, CUBE, mat, xform(wx, wy, self.floor + (z0 + z1) / 2.0, self.yaw,
                                   abs(o1 - o0) / 100.0, abs(a1 - a0) / 100.0, abs(z1 - z0) / 100.0), shadow)
        self.pieces += 1

    def cyl(self, key, mat, o, a, z0, z1, r, shadow=True):
        if abs(z1 - z0) < 0.05 or r < 0.05:
            return
        wx, wy = self.pt(o, a)
        B.cyl(key, mat, wx, wy, self.floor + z0, self.floor + z1, r, shadow)
        self.pieces += 1

    def sphere(self, key, mat, o, a, z, r, shadow=True):
        wx, wy = self.pt(o, a)
        B.sphere(key, mat, wx, wy, self.floor + z, r, shadow)
        self.pieces += 1

    def leaf(self, o, a, z, s, rng):
        k = "leafA" if rng.random() < 0.5 else "leafB"
        if LEAF.get(k) is None:
            return
        wx, wy = self.pt(o, a)
        B.add(k, LEAF[k], None, xform(wx, wy, self.floor + z, rng.uniform(0.0, 360.0), s, s * rng.uniform(0.85, 1.1),
                                      s * rng.uniform(0.8, 1.0)))
        self.pieces += 1


def find_shops(blocks):
    """Every named shop bay on the scoped blocks, from job 46's own actors: its shop name texts (bay centres), its
    pod piers (bay bounds) and its block plan (the podium line)."""
    texts = []
    for a in EAS.get_all_level_actors():
        lb = a.get_actor_label()
        # exactly job 46's shop name actors: bxnt_<block>_shopNN (not its pod_shopfloor / pod_shopfront_glow)
        if not (lb.startswith("bxnt_") and re.search(r"_shop\d+$", lb)):
            continue
        try:
            words = str(a.text_render.get_editor_property("text"))
        except Exception:  # noqa: BLE001
            words = ""
        loc, rot = a.get_actor_location(), a.get_actor_rotation()
        texts.append((lb, words, loc.x, loc.y, rot.yaw % 360.0))
    if not texts:
        return []
    piers = [t.translation for t in ism_transforms("bxnt_pod_pier")]
    shops = []
    scoped_out = 0
    for lb, words, tx, ty, yaw in sorted(texts):
        yaw = round(yaw / 90.0) * 90.0 % 360.0
        ox, oy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        gx, gy = tx - NAME_OFF * ox, ty - NAME_OFF * oy            # the glass line under the name
        blk = next((n for n, r in blocks.items()
                    if r[0] - 200.0 <= gx <= r[1] + 200.0 and r[2] - 200.0 <= gy <= r[3] + 200.0), None)
        if blk is None:
            log("  %s skipped: not on a block of the pad plan" % lb)
            continue
        if blk not in SCOPE_BLOCKS:
            scoped_out += 1
            continue
        x0, x1, y0, y1, lot_z = blocks[blk]
        r1 = (x0 + INSET, x1 - INSET, y0 + INSET, y1 - INSET)
        if abs(ox) > 0.5:                                          # E / W face: runs along y
            axis, along, F, a0, a1 = "y", gy, (r1[1] if ox > 0 else r1[0]), r1[2], r1[3]
        else:                                                     # N / S face: runs along x
            axis, along, F, a0, a1 = "x", gx, (r1[3] if oy > 0 else r1[2]), r1[0], r1[1]
        o_line = (gx - F) * ox if axis == "y" else (gy - F) * oy
        if abs(o_line) > 2.0 or not (a0 - 50.0 <= along <= a1 + 50.0):
            log("  %s skipped: its name is not on a podium face (%.0f, %.0f, yaw %.0f)" % (lb, gx, gy, yaw))
            continue
        ps = []
        for pt in piers:
            d = (pt.x - F) * ox if axis == "y" else (pt.y - F) * oy
            if abs(d + 5.0) > 2.0:                                 # pod piers stand 5 cm inside the glass line
                continue
            s = pt.y if axis == "y" else pt.x
            # the bay line only: a pier of a crossing face sits near a corner, where the corner column is the bound
            if a0 + CORNER - 5.0 <= s <= a1 - CORNER + 5.0:
                ps.append(s)
        ps = sorted(set(round(s, 1) for s in ps))
        lo = max([s for s in ps if s < along - 20.0], default=None)
        hi = min([s for s in ps if s > along + 20.0], default=None)
        left = lo if lo is not None else a0 + CORNER
        right = hi if hi is not None else a1 - CORNER
        if right - left < 300.0:
            log("  %s skipped: bay %.0f cm too narrow" % (lb, right - left))
            continue
        if abs((left + right) / 2.0 - along) > 60.0:
            log("  %s: bay centre %.1f differs from its name's %.1f" % (lb, (left + right) / 2.0, along))
        shops.append(Shop(lb, words, gx, gy, yaw, left, right, blk, lot_z, lo is not None, hi is not None))
    log("shops found on %s: %d named bays (%d more on other blocks of the pad, outside this job's span)"
        % (", ".join(SCOPE_BLOCKS), len(shops), scoped_out))
    return shops


def measure_floor(sh):
    """The shop floor top at a few open points, traced from just above the expected level (never from the sky: the
    tower above would be hit first). None when there is no floor where job 46's shop should stand."""
    expect = sh.lot_z + FLOOR_ABOVE_LOT
    zs = []
    for o, a in ((-90.0, 0.0), (-200.0, 0.0), (-430.0, 0.0), (-120.0, sh.half - 90.0), (-120.0, -sh.half + 90.0)):
        x, y = sh.pt(o, a)
        z = CLEAR.ground(x, y, z_top=expect + 60.0)
        if z is not None:
            zs.append(z)
    if not zs:
        log("  %s skipped: no shop floor traced" % sh.label)
        return None
    lo, hi = min(zs), max(zs)
    if hi - lo > 3.0:
        log("  %s: floor traces spread %.1f cm (z %.1f..%.1f): using the highest" % (sh.label, hi - lo, lo, hi))
    if abs(hi - expect) > 40.0:
        log("  %s skipped: floor z %.1f is %.0f cm from the expected %.1f" % (sh.label, hi, hi - expect, expect))
        return None
    return hi


# ------------------------------------------------------------------ stock
def one_good(sh, o, a, z, kind, rng):
    """One small stock cluster standing on z (a shelf, plinth or counter top). Each part key carries its material's
    name, because one instanced part is one mesh and one material."""
    def pick():
        k = GOOD[rng.randrange(len(GOOD))]
        return k, M[k]

    if kind == "books":
        aa = a - 8.0
        for _ in range(rng.choice((2, 3))):
            t, h = rng.uniform(2.2, 4.0), rng.uniform(15.0, 24.0)
            k, mat = pick()
            sh.box("stock_book_" + k, mat, o - 6.5, o + 6.5, aa, aa + t, z, z + h)
            aa += t + 0.5
    elif kind == "apparel":
        for j in range(rng.choice((2, 3))):
            w = rng.uniform(14.0, 18.0)
            k, mat = pick()
            sh.box("stock_fold_" + k, mat, o - 8.0, o + 8.0, a - w / 2.0, a + w / 2.0, z + 3.0 * j, z + 3.0 * j + 2.6)
    elif kind == "food":
        r = rng.uniform(4.0, 5.0)
        sh.cyl("stock_jar", M["glass"], o, a, z, z + 11.0, r)
        sh.cyl("stock_jar_lid", M["steel"], o, a, z + 11.0, z + 13.0, r + 0.4)
    elif kind == "florist":
        sh.cyl("stock_bucket", M["steel"], o, a, z, z + 18.0, 7.0)
        for _ in range(3):
            sh.cyl("stock_stem", M["sage"], o + rng.uniform(-3, 3), a + rng.uniform(-3, 3), z + 18.0, z + 30.0, 0.4)
        sh.leaf(o, a, z + 30.0, rng.uniform(0.25, 0.4), rng)
    else:   # home and everything else: a vase with a metal neck, and a small bowl beside it
        k, mat = pick()
        r = rng.uniform(5.0, 8.0)
        h = rng.uniform(14.0, 24.0)
        sh.cyl("stock_vase_" + k, mat, o, a, z, z + h, r)
        sh.cyl("stock_vase_neck", M["steel"], o, a, z + h, z + h + 4.0, r * 0.45)
        k2, mat2 = pick()
        sh.cyl("stock_bowl_" + k2, mat2, o + 14.0, a, z, z + 5.0, 6.0)


def goods_row(sh, o0, o1, a, z, kind, rng, n=4):
    step = (o1 - o0) / n
    for i in range(n):
        one_good(sh, o0 + step * (i + 0.5) + rng.uniform(-5, 5), a, z, kind, rng)


def shop_kind(name):
    n = name.upper()
    if re.search(r"\b(BAR|GELATO|BAKERY|WINE|CAFE|COFFEE|KITCHEN|BISTRO|TRATTORIA|OYSTER|RAW)\b", n):
        return "food"
    if re.search(r"FLORIST|FLOWERS", n):
        return "florist"
    if re.search(r"BOOKS|PRINT|STATIONERY|RECORDS", n):
        return "books"
    if re.search(r"GALLERY|CERAMICS|INTERIORS|HOMEWARE|LINENS|COTTON|JEWELLERS|WATCHES|EYEWEAR|BEAUTY|SPA|OPTICS"
                 r"|PILATES|YOGA|SWIM|SPORT|CYCLES|SURF|SHOES|TAILORS|KIDS|PHARMACY|TECH", n):
        return "home"
    return "apparel"


# ------------------------------------------------------------------ the dressing, piece by piece
def sign(sh):
    """The lit name over the shopfront: dark stone face, steel frame, warm glow line, big warm-white letters."""
    w = min(sh.half - 45.0, 330.0)
    if w < 80.0:
        log("  %s: bay too narrow for a sign" % sh.label)
        return
    if not sh.chk(8.2, 11.8, -w, w, 419.5, 467.5, "sign"):
        return
    sh.take(8.2, 11.8, -w, w, 419.5, 467.5)
    sh.box("sign_frame", M["steel"], 8.6, 11.4, -w, w, 421.5, 424.0)
    sh.box("sign_frame", M["steel"], 8.6, 11.4, -w, w, 465.0, 467.5)
    sh.box("sign_frame", M["steel"], 8.6, 11.4, -w, -w + 3.0, 424.0, 465.0)
    sh.box("sign_frame", M["steel"], 8.6, 11.4, w - 3.0, w, 424.0, 465.0)
    sh.box("sign_face", M["marble"], 8.7, 11.2, -w + 3.0, w - 3.0, 424.0, 465.0)
    sh.box("sign_glow", M["signglow"], 8.9, 11.0, -w + 8.0, w - 8.0, 419.8, 421.5, shadow=False)
    size = min(34.0, (2.0 * w - 40.0) / (0.66 * max(1, len(sh.name))))
    if size < 16.0:
        log("  %s: name %r too long for a %.0f cm sign, no letters" % (sh.label, sh.name, 2.0 * w))
        return
    tx, ty = sh.pt(11.6, 0.0)
    text("sign_" + sh.label, sh.name, tx, ty, sh.floor + 444.5, sh.yaw, size)


def pendants(sh):
    for i, (o, a) in enumerate(((-200.0, -0.35 * sh.half), (-200.0, 0.35 * sh.half), (-500.0, 0.0))):
        if not sh.chk(o - 16.0, o + 16.0, a - 16.0, a + 16.0, 390.0, 467.0, "pendant %d" % i):
            continue
        sh.take(o - 16.0, o + 16.0, a - 16.0, a + 16.0, 390.0, 467.0)
        sh.cyl("pend_canopy", M["black"], o, a, 464.0, 466.0, 6.0)
        sh.cyl("pend_cable", M["black"], o, a, 420.0, 464.0, 0.7)
        sh.cyl("pend_shade", M["black"], o, a, 400.0, 420.0, 15.0)
        sh.cyl("pend_glow", M["bulb"], o, a, 399.0, 400.0, 13.0, shadow=False)
        sh.sphere("pend_bulb", M["bulb"], o, a, 395.5, 3.5, shadow=False)


def ceiling_strips(sh):
    for side in (-1.0, 1.0):
        a = side * (sh.half - 40.0)
        if not sh.chk(-600.0, -80.0, a - 1.0, a + 1.0, 464.0, 466.5, "ceiling strip"):
            continue
        sh.take(-600.0, -80.0, a - 1.0, a + 1.0, 464.0, 466.5)
        sh.box("ceil_strip", M["warm"], -600.0, -80.0, a - 1.0, a + 1.0, 464.5, 466.0, shadow=False)


def side_shelf(sh, rng, kind):
    """A shelving wall on the party-wall side that has one: back panel, three fins, four lit shelves with goods."""
    side = 1.0 if sh.right_wall else (-1.0 if sh.left_wall else 0.0)
    if side == 0.0:
        log("  %s: no party wall to shelve against" % sh.label)
        return
    aw = side * (sh.half - 6.0)               # the party wall's inner face
    a_out = aw - side * 2.0                   # the unit's back, 2 cm off the wall
    a_in = aw - side * 30.0                   # its aisle-side face
    o0, o1 = -480.0, -120.0
    if not sh.chk(o0, o1, a_in, a_out, 11.5, 228.0, "side shelf", margin=1.5):
        return
    sh.take(o0, o1, a_in, a_out, 11.5, 228.0)
    sh.box("sh_back", M["white"], o0, o1, a_out, a_out - side * 2.0, 12.0, 226.0)
    for oc in (-130.0, -300.0, -470.0):        # 0.3 short of the shelves' front faces, so no two faces are coplanar
        sh.box("sh_fin", M["white"], oc - 1.0, oc + 1.0, a_in + side * 0.3, a_out, 12.0, 226.0)
    for lv in (50.0, 100.0, 150.0, 200.0):
        sh.box("sh_shelf", M["white"], o0, o1, a_in, a_out, lv, lv + 2.0)
        sh.box("sh_led", M["shelfglow"], o0 + 4.0, o1 - 4.0, a_in + side * 0.3, a_in + side * 2.0, lv - 0.9, lv - 0.1,
               shadow=False)
        sh.box("sh_tag", M["cream"], o0 + 6.0, o1 - 6.0, a_in, a_in + side * 1.2, lv + 0.4, lv + 1.4, shadow=False)
        goods_row(sh, o0 + 20.0, o1 - 20.0, (a_in + a_out) / 2.0, lv + 2.0, kind, rng)


def window_tables(sh, rng, kind):
    for side in (-1.0, 1.0):
        ac = side * (sh.half - 165.0)
        o0, o1, a0, a1 = -165.0, -75.0, ac - 27.5, ac + 27.5
        if not sh.chk(o0, o1, a0, a1, 11.5, 112.0, "window table"):
            continue
        sh.take(o0, o1, a0, a1, 11.5, 112.0)
        sh.box("wt_top", M["marble"], o0, o1, a0, a1, 75.0, 78.0)
        sh.box("wt_apron", M["black"], o0 + 4.0, o1 - 4.0, a0 + 2.0, a1 - 2.0, 71.0, 75.0)
        for oo in (o0 + 6.0, o1 - 6.0):
            for aa in (a0 + 5.0, a1 - 5.0):
                sh.box("wt_leg", M["black"], oo - 1.5, oo + 1.5, aa - 1.5, aa + 1.5, 12.0, 71.0)
        for k in range(2):
            one_good(sh, (o0 + o1) / 2.0 + rng.uniform(-12, 12), ac + (k - 0.5) * 34.0, 78.0, kind, rng)


def plinth_tops(sh, rng, kind, plinths):
    got = []
    for tr in plinths:
        o, a = sh.local(tr.translation.x, tr.translation.y)
        if -340.0 < o < -260.0 and abs(a) < sh.half:
            got.append(round(a, 1))
    for a in sorted(got)[:2]:
        if not sh.chk(-320.0, -280.0, a - 45.0, a + 45.0, 80.6, 128.0, "plinth display"):
            continue
        sh.take(-320.0, -280.0, a - 45.0, a + 45.0, 80.6, 128.0)
        one_good(sh, -300.0, a - 25.0, 80.6, kind, rng)
        one_good(sh, -300.0, a + 25.0, 80.6, kind, rng)


def counter_top(sh, rng, kind, counters):
    got = [sh.local(tr.translation.x, tr.translation.y) for tr in counters]
    got = [q for q in got if -620.0 < q[0] < -540.0 and abs(q[1]) < sh.half]
    if not got:
        return
    ac = got[0][1]
    if not sh.chk(-605.0, -555.0, ac - 85.0, ac + 85.0, 95.5, 140.0, "counter top"):
        return
    sh.take(-605.0, -555.0, ac - 85.0, ac + 85.0, 95.5, 140.0)
    sh.box("ct_till", M["black"], -592.0, -566.0, ac + 30.0, ac + 68.0, 95.5, 108.0)
    sh.box("ct_till_screen", M["slate"], -590.0, -568.0, ac + 32.0, ac + 66.0, 108.0, 124.0)
    sh.cyl("ct_tray", M["steel"], -580.0, ac - 24.0, 95.5, 97.0, 12.0)
    for k in (-7.0, 0.0, 7.0):
        sh.cyl("ct_cup", M["white"], -580.0, ac - 24.0 + k, 97.0, 104.0, 3.0)
    one_good(sh, -580.0, ac - 55.0, 95.5, kind, rng)


def back_shelf(sh, rng, kind):
    o0, o1 = -648.0, -630.0
    a0, a1 = -sh.half + 40.0, sh.half - 40.0
    if a1 - a0 < 80.0:
        return
    if not sh.chk(o0, o1, a0, a1, 130.0, 232.0, "back shelf"):
        return
    sh.take(o0, o1, a0, a1, 130.0, 232.0)
    sh.box("bs_panel", M["marble"], -648.0, -646.0, a0, a1, 130.0, 232.0)
    for aa in (a0 + 14.0, a1 - 14.0):
        sh.box("bs_bracket", M["steel"], -646.0, -632.0, aa - 1.5, aa + 1.5, 130.0, 160.0)
    sh.box("bs_board", M["white"], -646.0, -628.0, a0, a1, 160.0, 162.0)
    sh.box("bs_led", M["shelfglow"], -629.5, -628.5, a0 + 4.0, a1 - 4.0, 158.0, 159.8, shadow=False)
    n = max(2, int((a1 - a0) / 70.0))
    for i in range(n):
        one_good(sh, -637.0, a0 + (a1 - a0) * (i + 0.5) / n, 162.0, kind, rng)


def door_plant(sh, rng):
    o, a = -55.0, -(sh.half - 70.0)
    if not sh.chk(o - 16.0, o + 16.0, a - 16.0, a + 16.0, 11.0, 120.0, "door plant"):
        return
    sh.take(o - 16.0, o + 16.0, a - 16.0, a + 16.0, 11.0, 120.0)
    sh.cyl("plant_pot", M["planter"], o, a, 10.2, 40.2, 14.0)
    sh.cyl("plant_soil", M["soil"], o, a, 40.2, 41.2, 12.0)
    for k in range(5):
        sh.leaf(o + rng.uniform(-5, 5), a + rng.uniform(-5, 5), 42.5 + k * 8.0, rng.uniform(0.35, 0.5), rng)


def wall_art(sh, rng):
    """A framed abstract print on the party wall opposite the shelving (the shop is seen through the glass, so both
    side walls read from the street). Only where the opposite wall exists: a corner bay wraps round instead."""
    shelf = 1.0 if sh.right_wall else (-1.0 if sh.left_wall else 0.0)
    if shelf == 0.0:
        return
    side = -shelf
    if not (sh.left_wall if side < 0 else sh.right_wall):
        return
    aw = side * (sh.half - 6.0)
    o0, o1, z0, z1 = -360.0, -220.0, 150.0, 235.0
    a_back, a_front = aw - side * 2.0, aw - side * 5.0
    if not sh.chk(o0, o1, min(a_back, a_front), max(a_back, a_front), z0, z1, "wall art"):
        return
    sh.take(o0, o1, min(a_back, a_front), max(a_back, a_front), z0, z1)
    sh.box("art_panel", M["cream"], o0 + 5.0, o1 - 5.0, a_back, a_back - side * 1.5, z0 + 5.0, z1 - 5.0)
    for zz0, zz1 in ((z0, z0 + 5.0), (z1 - 5.0, z1)):
        sh.box("art_frame", M["black"], o0, o1, a_front, a_back, zz0, zz1)
    for oo0, oo1 in ((o0, o0 + 5.0), (o1 - 5.0, o1)):
        sh.box("art_frame", M["black"], oo0, oo1, a_front, a_back, z0 + 5.0, z1 - 5.0)
    k = GOOD[rng.randrange(len(GOOD))]
    sh.box("art_motif_" + k, M[k], o0 + 30.0, o1 - 40.0, a_back - side * 1.5, a_back - side * 2.2, z0 + 25.0, z1 - 15.0)
    sh.box("art_motif_line", M["steel"], o0 + 20.0, o1 - 20.0, a_back - side * 2.2, a_back - side * 2.9,
           z0 + 14.0, z0 + 18.0)


def door_mat(sh):
    o0, o1, a0, a1 = -100.0, -30.0, -70.0, 70.0
    if not sh.chk(o0, o1, a0, a1, 10.2, 11.6, "door mat"):
        return
    sh.take(o0, o1, a0, a1, 10.2, 11.6)
    sh.box("door_mat", M["slate"], o0, o1, a0, a1, 10.2, 11.2, shadow=False)


def lamp(sh):
    x, y = sh.pt(-280.0, 0.0)
    point_light("light_%s" % sh.label, x, y, sh.floor + 430.0, 380.0, 1000.0)


def dress_shop(sh, plinths, counters):
    rng = random.Random(SEED + sum(ord(c) for c in sh.label))
    kind = shop_kind(sh.name)
    sign(sh)
    pendants(sh)
    ceiling_strips(sh)
    side_shelf(sh, rng, kind)
    wall_art(sh, rng)
    window_tables(sh, rng, kind)
    plinth_tops(sh, rng, kind, plinths)
    counter_top(sh, rng, kind, counters)
    back_shelf(sh, rng, kind)
    door_plant(sh, rng)
    door_mat(sh)
    lamp(sh)
    log("  %-18s %-22s kind %-8s bay %4.0f cm, floor z %.1f, %d pieces"
        % (sh.label, sh.name[:22], kind, sh.right - sh.left, sh.floor, sh.pieces))


# ------------------------------------------------------------------ run
def run():
    global CLEAR
    gone = [a for a in EAS.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        EAS.destroy_actor(a)
    log("destroyed %d old %s* actors (only my own)" % (len(gone), P))
    blocks = read_blocks()
    load_materials()
    CLEAR = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    shops = find_shops(blocks)
    if not shops:
        log("no shopfronts found on the north pad (jobs 45-46 must have built there): nothing to dress")
        return
    plinths = ism_transforms("bxnt_pod_plinth")
    counters = ism_transforms("bxnt_pod_counter")
    log("job 46 fittings read from the level: %d plinth instances, %d counter instances" % (len(plinths), len(counters)))
    # every floor is measured before anything is spawned, so the traces never hit this run's own pieces
    keep = []
    for sh in shops:
        z = measure_floor(sh)
        if z is not None:
            sh.floor = z
            keep.append(sh)
    for sh in keep:
        dress_shop(sh, plinths, counters)
    B.flush()
    log("dressed %d of %d shops on the north pad; %s"
        % (len(keep), len(shops), ", ".join("%s %d" % kv for kv in sorted(STATS.items())) or "nothing"))
    log("skipped %d spots that were not clear" % CLEAR.skipped)


try:
    run()
except Exception as e:  # noqa: BLE001
    log("FAILED: %s\n%s" % (e, traceback.format_exc()[-1800:]))
try:
    with open(LOG_PATH, "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
