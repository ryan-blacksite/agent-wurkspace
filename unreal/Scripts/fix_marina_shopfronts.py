"""fix_marina_shopfronts: fit out eight Marina ground-floor units so they read as open (job 1160 of the office swarm).

SWARM.md job 1160, word for word:
    "The Marina (low). Where: the ground-floor units on the Marina pad's main street, x -2000..9000, y 26000..40000.
    Wrong: most units are empty white boxes behind glass. Do: fit out eight units add-only so they read as open: a
    yacht-club lounge, a wine bar, a gelato shop, a gallery and so on, each with a counter, seating, shelves or art,
    warm lights and a blade sign outside. Done: from (-1500, 32500, -3420) looking +x the units on both sides show
    furnished interiors. Add-only, own prefix (RULES.md): never delete, move, hide or edit another job's actors or
    materials; check each spot with `city_clear` and stand pieces on `clear.ground()`."

What it dresses, and where:
- The Marina pad's middle cross street (crs_m in bayx_north_blocks.json, y 31000..33000) is the main street in the
  done shot: camera (-1500, 32500, -3420) looking +x stands in it, west of the blocks. Its two sides are the north
  face of block N1 (glass line y 30600, shops facing +y) and the south face of block N2 (glass line y 33400, shops
  facing -y), both built by bayx_north_towers.py (job 46): a 6 m shop floor behind glass, a lit ceiling, a white
  counter and two limestone plinths in every bay (read here from job 46's own actors, never copied data).
- Eight bays are picked, four per side, spread west-to-east along the street (indices at 0, 1/3, 2/3 and the last
  bay of each face, so the shot down +x has furnished units receding on both sides). Each is fitted out by theme,
  in the same west-to-east order: south side (N1 north face) a yacht-club lounge, a wine bar, a gelato shop and a
  gallery; north side (N2 south face) a seafood bar, a bakery-cafe, a bookshop studio and a florist-market.
- Nothing is removed, moved or hidden: job 46's shops stay exactly as built (and job 227's dressing of N1, where
  it is already in the level, stays too: every group here is checked with city_clear first, so a spot 227 already
  furnished is skipped and logged, and the pieces below fill the open floor: seating, stools, a low bookcase in
  front of the back wall, high back-wall art, counter dressing and the blade signs 227 does not make).

What it adds, per unit (all hand-checked groups, instanced):
- A blade sign outside: two steel arms off the west pier face of the bay, hangers, and a dark panel
    (130 cm projection, 70 cm tall) at z 360..430 over the shop floor, carrying the shop's own fascia name in
    warm-white letters on both faces, the west face toward the done-shot camera. It sits above the 300..340
    awning line job 47's cafe fronts hang at and clear of job 227's flat fascia signs, so neither fouls it.
- Warm light: three black drum pendants with glowing diffusers (over the window tables and the counter) and one
  warm shadowless point light per shop, so the interiors read at the night the Marina is graded at.
- Seating by the glass: two round cafe tables with a lantern each, chairs facing in and out, so furnished
  silhouettes show through the glass at the grazing angle of the done shot. The lounge gets a lounge-chair pair
  facing the window instead of one table; the bookshop gets a reading armchair.
- The existing job 46 counter dressed by trade: gelato tubs in five scoops, bottles for the bars, a cake stand
  and trays for the bakery, book stacks and a vase for the rest; bar stools in front of the counter for the
  lounge, wine and seafood units.
- Shelves or art, by theme: a low bookcase against the back wall (bottles for the wine bar, jars for the bakery,
  books for the bookshop, goods for the florist-market) with an LED strip under every shelf, and a framed
  back-wall panel high over the counter (seascape bars for the lounge, wave lines for the seafood bar, a menu
  board of lit lines for the gelato shop, three abstract panels for the gallery). The gallery and lounge also
  dress job 46's two plinths with a vase sculpture and a plant.

Rules kept:
- Additions only: it destroys only its own fmsfx_* actors at the start (idempotent) and never any other actor,
  asset or file. No save, no shell calls. Outside its folder (City/Fix/Marina/Shopfronts) it touches nothing.
- One city_clear.Clearance(own_prefix="fmsfx_", allow_water=True) (the pad stands in city_clear's bay-water
  rectangle, as jobs 45-47 use); every piece or group is is_clear-checked before it is placed and claim()ed
  after, and a blocked spot is skipped and logged. Blade-sign and wall pieces are checked with margin=0 so they
  may touch the fascia face they mount on without overlapping it.
- Every floor is traced with clear.ground(x, y, z_top=expect+60) just above the expected shop-floor level
  (lot top + 10 from bayx_north_blocks.json), never from the sky, and every piece stands on that traced floor.
  All floors are measured before anything is spawned. A bay with no traced floor, or no job 46 shop name on the
  two scoped faces, is skipped and logged, never forced.
- Every loaded material and mesh already exists on main under unreal/Content (the paths job 46 and job 227 load);
  the six new flat materials are made at run time in /Game/City/Fix/Marina/Shopfronts (label prefix fmsfx_,
  folder City/Fix/Marina/Shopfronts). Nothing is committed as a binary asset.
- No people, no real brands, no browns: whites, greys, black metal, glass, navy, sage, cream, slate, muted rose
  and warm light.

Run in the live editor (the PC session only, as RULES.md says), after jobs 45 and 46 have built on the pad:
    py "Scripts/fix_marina_shopfronts.py"
Log: fix_marina_shopfronts.txt next to this script.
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
P = "fmsfx_"
FOLDER = "City/Fix/Marina/Shopfronts"
ASSETS = "/Game/City/Fix/Marina/Shopfronts"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
BLOCKS_JSON = os.path.join(HERE, "bayx_north_blocks.json")
SEED = 1160

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

# job 46 (bayx_north_towers.py) geometry, read from its script: the podium glass line and the shop floor
INSET = 400.0             # block line to the podium glass line
FLOOR_ABOVE_LOT = 10.0     # shop floor top = lot top + 10 (job 46's pod_shopfloor slab)
NAME_OFF = 30.6           # a shop name actor stands this far out from its glass line (job 46's text placement)
CEIL_Z = 470.0            # ceiling underside over the shop floor (H1 - fascia plate = 480 over ground, floor is 10 up)

EXISTING = {
    "white": "/Game/Materials/CEO/M_Break_White",
    "black": "/Game/Materials/Eli/M_Eli_MatteBlack",
    "steel": "/Game/City/StreetLife/M_Lifex_BrushedSteel",
    "stone": "/Game/City/RealBuildings/M_RBT_Limestone",
    "marble": "/Game/Materials/Exterior/M_Ext_BlackMarble",
    "glass": "/Game/City/Furniture/M_Furn_Glass",
    "warm": "/Game/Materials/Exterior/M_Ext_WarmStrip",
    "shelfglow": "/Game/City/StreetLife/M_Lifex_ShelfGlow",
    "bulb": "/Game/City/StreetLife/M_Lifex_BulbWarm",
    "signglow": "/Game/City/Signage/M_SGN_GlowWarm",
    "planter": "/Game/City/StreetLife/M_Lifex_PlanterStone",
    "soil": "/Game/City/StreetLife/M_Lifex_Soil",
}
NEW = {  # made at run time in ASSETS: key -> (rgb, roughness, glow)
    "navy": ((0.05, 0.08, 0.16), 0.45, 0.0),
    "sage": ((0.20, 0.27, 0.22), 0.60, 0.0),
    "cream": ((0.80, 0.77, 0.70), 0.50, 0.0),
    "slate": ((0.14, 0.16, 0.19), 0.50, 0.0),
    "rose": ((0.55, 0.34, 0.32), 0.55, 0.0),
    "amber": ((0.62, 0.38, 0.10), 0.25, 0.5),
}
LEAF_MESHES = {"leafA": "/Game/City/StreetLife/SM_Lifex_LeafA",
               "leafB": "/Game/City/StreetLife/SM_Lifex_LeafB"}
GOOD = ("white", "cream", "sage", "navy", "slate", "stone")
# the two scoped faces of the done shot: (block name, outward yaw, theme list west-to-east)
FACES = (
    ("N1", 90.0, ("lounge", "wine", "gelato", "gallery")),
    ("N2", 270.0, ("seafood", "bakery", "books", "florist")),
)
THEME_WORDS = {   # fallback blade names when a fascia name cannot be read
    "lounge": "YACHT CLUB", "wine": "WINE BAR", "gelato": "GELATO", "gallery": "GALLERY",
    "seafood": "OYSTER BAR", "bakery": "BAKERY CAFE", "books": "BOOKS", "florist": "FLORIST",
}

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
    print("FMSFX", msg)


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
    """Instances queued by (part key, mesh); each pair becomes one ISM actor labelled fmsfx_<key>.
    A part key must be one look: mixing materials or shadow flags under one key raises."""

    def __init__(self):
        self.q = {}

    def add(self, key, mesh, mat, t, shadow=True):
        e = self.q.setdefault((key, mesh), (mat, [], shadow))
        if e[0] != mat or e[2] != shadow:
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


# ------------------------------------------------------------------ materials, text, lights
def make_flat(name, rgb, rough, glow=0.0):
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
                         (0.0, unreal.MaterialProperty.MP_METALLIC, 500)):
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
    for key, (rgb, rough, glow) in NEW.items():
        M[key] = make_flat("M_Fmsfx_" + key.capitalize(), rgb, rough, glow)
    LEAF = {}
    for key, path in LEAF_MESHES.items():
        a = unreal.load_asset(path)
        if a is None:
            log("leaf mesh %s not loaded: plants will be simple pots" % path)
        LEAF[key] = a
    if missing:
        raise RuntimeError("missing assets (should be on main): " + ", ".join(missing))
    log("materials: %d existing, %d made in %s" % (len(EXISTING), len(NEW), ASSETS))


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
    stat("blade texts")
    return a


def point_light(label, x, y, z, cd, radius):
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
    c.set_editor_property("light_color", unreal.Color(r=255, g=205, b=155, a=255))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Lights")
    stat("lights")


# ------------------------------------------------------------------ one shop bay
class Shop:
    """One named shop bay on a scoped face: glass-line origin, outward yaw, bay width along the face
    (a, relative to the bay centre) and the traced floor it stands on. o is out from the glass
    (negative into the shop, job 46's convention), a runs along the face, z is over the floor."""

    def __init__(self, label, name, x, y, yaw, width, block, lot_z, tag, theme):
        self.label, self.name = label, name
        self.x, self.y, self.yaw = x, y, yaw
        self.c, self.s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        self.width = width
        self.half = width / 2.0
        self.block, self.lot_z = block, lot_z
        self.tag, self.theme = tag, theme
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
        if abs(o1 - o0) < 0.05 or abs(a1 - a0) < 0.05 or abs(z1 - z0) < 0.05:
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

    def uv_box(self, key, mat, oc, ac, face, u0, u1, v0, v1, z0, z1, shadow=True):
        """A box in a chair's own axes (u forward, v sideways) mapped onto the shop's o/a axes.
        face: out (+o), in (-o), plusa (+a) or minusa (-a). Corners map min/max, so no box is flipped."""
        def m(u, v):
            if face == "out":
                return oc + u, ac + v
            if face == "in":
                return oc - u, ac - v
            if face == "plusa":
                return oc + v, ac + u
            return oc - v, ac - u
        pts = [m(u, v) for u in (u0, u1) for v in (v0, v1)]
        self.box(key, mat, min(p[0] for p in pts), max(p[0] for p in pts),
                 min(p[1] for p in pts), max(p[1] for p in pts), z0, z1, shadow)


def read_blocks():
    if not os.path.exists(BLOCKS_JSON):
        raise RuntimeError("%s not found next to this script: the Marina pad plan (job 45) must be on the branch"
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
    """Every instance transform of the level's ISM actors with this label (job 46's piers, counters, plinths)."""
    out = []
    for a in EAS.get_all_level_actors():
        if a.get_actor_label() != label:
            continue
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            for i in range(c.get_instance_count()):
                out.append(c.get_instance_transform(i, True))
    return out


def pick_four(n):
    """Four spread indices out of n bays (west to east): first, thirds, last. All of them when there are <= 4."""
    if n <= 4:
        return list(range(n))
    out = []
    for i in range(4):
        j = int(round(i * (n - 1) / 3.0))
        if j not in out:
            out.append(j)
    return out


def find_shops(blocks):
    """The named shop bays on the two scoped faces, from job 46's own actors: its shop name texts (bay centres),
    its pod piers (bay bounds). Returns at most eight Shop objects, four per side, west to east."""
    texts = []
    for a in EAS.get_all_level_actors():
        lb = a.get_actor_label()
        if not (lb.startswith("bxnt_") and re.search(r"_shop\d+$", lb)):
            continue
        try:
            words = str(a.text_render.get_editor_property("text"))
        except Exception:  # noqa: BLE001
            words = ""
        loc, rot = a.get_actor_location(), a.get_actor_rotation()
        texts.append((lb, words.strip(), loc.x, loc.y, rot.yaw % 360.0))
    if not texts:
        log("no bxnt_ shop names in the level: job 46 has not built (or built differently): nothing to fit out")
        return []
    piers = [t.translation for t in ism_transforms("bxnt_pod_pier")]
    shops = []
    for blk_name, want_yaw, themes in FACES:
        if blk_name not in blocks:
            log("block %s not in the pad plan: its face is skipped" % blk_name)
            continue
        x0, x1, y0, y1, lot_z = blocks[blk_name]
        glass_y = (y1 - INSET) if want_yaw == 90.0 else (y0 + INSET)   # N1 north face / N2 south face
        oy = 1.0 if want_yaw == 90.0 else -1.0
        face = []
        for lb, words, tx, ty, yaw in texts:
            yaw = round(yaw / 90.0) * 90.0 % 360.0
            if yaw != want_yaw:
                continue
            ox, oyaw = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
            gx, gy = tx - NAME_OFF * ox, ty - NAME_OFF * oyaw
            if abs(gy - glass_y) > 10.0 or not (x0 - 50.0 <= gx <= x1 + 50.0):
                continue
            ps = []
            for pt in piers:
                d = (pt.y - glass_y) * oy
                if abs(d + 5.0) <= 2.0:                     # pod piers stand 5 cm inside the glass line
                    ps.append(pt.x)
            ps = sorted(set(round(s, 1) for s in ps))
            lo = max([s for s in ps if s < gx - 20.0], default=None)
            hi = min([s for s in ps if s > gx + 20.0], default=None)
            if lo is not None and hi is not None:
                width = hi - lo
            else:
                width = 700.0
                log("  %s: no pier pair found on the %s face, assuming a %.0f cm bay" % (lb, blk_name, width))
            if width < 300.0:
                log("  %s skipped: bay %.0f cm too narrow" % (lb, width))
                continue
            face.append((gx, lb, words, width, lot_z))
        face.sort(key=lambda q: q[0])                        # west to east along the street
        chosen = pick_four(len(face))
        log("face %s (glass y %.0f, yaw %.0f): %d named bays, fitting out %d"
            % (blk_name, glass_y, want_yaw, len(face), len(chosen)))
        for k, idx in enumerate(chosen):
            gx, lb, words, width, lot_z = face[idx]
            side = "s" if blk_name == "N1" else "n"
            shops.append(Shop(lb, words, gx, glass_y, want_yaw, width, blk_name, lot_z,
                              "%s%d" % (side, k + 1), themes[k]))
    return shops


def measure_floor(sh):
    """The shop floor top at open points, traced with clear.ground() from just above the expected level
    (never from the sky: a trace from z 60000 would hit the slabs above). None when no floor is traced."""
    expect = sh.lot_z + FLOOR_ABOVE_LOT
    zs = []
    for o, a in ((-90.0, 0.0), (-220.0, 0.0), (-450.0, 0.0),
                 (-120.0, sh.half - 90.0), (-120.0, -sh.half + 90.0)):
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


# ------------------------------------------------------------------ furniture (shop-local, no sub-frames needed)
def chair(sh, oc, ac, face, seat_key):
    """A cafe chair facing `face`: four legs, a woven seat, a back panel and top rail. Feet on the floor (z 0)."""
    for su in (-18.0, 18.0):
        for sv in (-18.0, 18.0):
            sh.uv_box("chair_frame", M["black"], oc, ac, face, su - 1.5, su + 1.5, sv - 1.5, sv + 1.5, 0.0, 44.0)
    sh.uv_box(seat_key, M[seat_key.split("_")[-1]], oc, ac, face, -21.0, 21.0, -21.0, 21.0, 44.0, 47.5)
    sh.uv_box("chair_frame", M["black"], oc, ac, face, -21.0, -19.0, -21.0, 21.0, 43.0, 47.0)
    sh.uv_box("chair_back", M["black"], oc, ac, face, -22.5, -20.5, -20.0, 20.0, 47.0, 86.0)
    sh.uv_box("chair_frame", M["black"], oc, ac, face, -23.0, -20.0, -21.0, 21.0, 84.0, 87.5)


def lounge_chair(sh, oc, ac, face, cushion_key):
    """A low lounge armchair facing `face`: legs, a deep seat cushion, back cushion butted to the back posts, arms."""
    for su in (-30.0, 30.0):
        for sv in (-30.0, 30.0):
            sh.uv_box("lounge_frame", M["black"], oc, ac, face, su - 2.5, su + 2.5, sv - 2.5, sv + 2.5, 0.0, 24.0)
    sh.uv_box("lounge_frame", M["black"], oc, ac, face, -33.0, 33.0, -33.0, 33.0, 20.0, 24.5)
    sh.uv_box("lounge_cushion_" + cushion_key, M[cushion_key], oc, ac, face, -30.0, 32.0, -30.0, 30.0, 24.5, 40.0)
    for sv in (-33.0, 33.0):
        sh.uv_box("lounge_frame", M["black"], oc, ac, face, -33.0, 33.0, sv - 3.0, sv + 3.0, 48.0, 53.0)
        for su in (-30.0, 30.0):
            sh.uv_box("lounge_frame", M["black"], oc, ac, face, su - 2.0, su + 2.0, sv - 2.0, sv + 2.0, 24.5, 48.0)
    for sv in (-31.0, 31.0):
        sh.uv_box("lounge_frame", M["black"], oc, ac, face, -35.0, -31.0, sv - 3.0, sv + 3.0, 24.5, 76.0)
    sh.uv_box("lounge_cushion_" + cushion_key, M[cushion_key], oc, ac, face, -35.0, -31.0, -30.0, 30.0, 40.0, 78.0)


def round_table(sh, oc, ac, top_key="table_top", r=32.0):
    sh.cyl(top_key, M["marble"], oc, ac, 72.0, 75.0, r)
    sh.cyl("table_apron", M["black"], oc, ac, 64.0, 69.0, r * 0.5)
    sh.cyl("table_frame", M["black"], oc, ac, 2.0, 69.0, 3.0)
    sh.cyl("table_frame", M["black"], oc, ac, 0.0, 2.0, 20.0)


def lantern(sh, oc, ac, z):
    """A small hurricane lantern standing on a table top at z."""
    sh.cyl("lantern_base", M["black"], oc, ac, z, z + 1.5, 6.0)
    sh.cyl("lantern_glass", M["glass"], oc, ac, z + 1.5, z + 16.0, 5.0)
    sh.cyl("lantern_flame", M["amber"], oc, ac, z + 2.0, z + 8.0, 1.8, shadow=False)
    sh.cyl("lantern_cap", M["black"], oc, ac, z + 16.0, z + 17.5, 4.5)


def stool(sh, oc, ac):
    sh.cyl("stool_base", M["black"], oc, ac, 0.0, 2.5, 19.0)
    sh.cyl("stool_stem", M["steel"], oc, ac, 2.5, 60.0, 2.6)
    sh.cyl("stool_seat", M["slate"], oc, ac, 60.0, 66.0, 21.0)
    sh.cyl("stool_seatrim", M["black"], oc, ac, 58.0, 60.5, 21.5)


def bottle(sh, oc, ac, z, kind):
    body = M["amber"] if kind == "amber" else M["sage"]
    sh.cyl("bottle_body_" + kind, body, oc, ac, z, z + 21.0, 4.4)
    sh.cyl("bottle_neck_" + kind, body, oc, ac, z + 21.0, z + 28.0, 1.7)


def one_good(sh, oc, ac, z, kind, rng):
    """One small stock piece standing on z (a shelf board or counter top), by trade."""
    def pick():
        k = GOOD[rng.randrange(len(GOOD))]
        return k
    if kind == "books":
        aa = ac - 9.0
        for _ in range(rng.choice((2, 3))):
            t, h = rng.uniform(2.4, 4.2), rng.uniform(16.0, 25.0)
            k = pick()
            sh.box("stock_book_" + k, M[k], oc - 7.0, oc + 7.0, aa, aa + t, z, z + h)
            aa += t + 0.6
    elif kind == "wine" or kind == "lounge" or kind == "seafood":
        bottle(sh, oc, ac, z, "amber" if rng.random() < 0.6 else "green")
    elif kind == "bakery":
        sh.cyl("stock_jar", M["cream"], oc, ac, z, z + 11.0, 4.5)
        sh.cyl("stock_jar_lid", M["steel"], oc, ac, z + 11.0, z + 13.0, 4.9)
    elif kind == "florist":
        sh.cyl("stock_bucket", M["steel"], oc, ac, z, z + 16.0, 6.5)
        sh.cyl("stock_stem", M["sage"], oc, ac, z + 16.0, z + 27.0, 0.5)
        sh.leaf(oc, ac, z + 27.0, rng.uniform(0.3, 0.45), rng)
    elif kind == "gelato":
        k = rng.choice(("cream", "rose", "sage", "white"))
        sh.cyl("stock_tub_" + k, M[k], oc, ac, z, z + 9.0, 8.0)
        sh.cyl("stock_tubrim", M["steel"], oc, ac, z + 9.0, z + 10.5, 8.5)
    else:   # gallery and everything else: a vase with a steel neck, a bowl beside it
        k = pick()
        r = rng.uniform(5.0, 8.0)
        h = rng.uniform(14.0, 24.0)
        sh.cyl("stock_vase_" + k, M[k], oc, ac, z, z + h, r)
        sh.cyl("stock_vase_neck", M["steel"], oc, ac, z + h, z + h + 4.0, r * 0.45)
        k2 = pick()
        sh.cyl("stock_bowl_" + k2, M[k2], oc + 15.0, ac, z, z + 5.0, 6.0)


# ------------------------------------------------------------------ the dressing, piece by piece
def blade_sign(sh):
    """The blade sign outside, mounted on the bay's west pier face (the limestone pier stands 30 cm proud of
    the glass, o +30, so the mount plate bolts to a real face): arms out from the pier, hangers, and a dark
    panel 130 x 70 cm at z 360..430 (above job 47's awning line and clear of job 227's flat fascia sign) with
    the shop's fascia name on both faces. The west face (world -x) is the one the done-shot camera reads first.
    Checked with margin=0 from the pier face plane (o 30) up, so touching the pier and the fascia plate above
    does not count as overlapping them."""
    west_is_plusa = (sh.yaw == 90.0)          # on the N1 north face +a runs west; on the N2 south face it runs east
    ab = sh.half if west_is_plusa else -sh.half
    if not sh.chk(30.0, 192.0, ab - 30.0, ab + 30.0, 350.0, 470.0, "blade sign", margin=0.0):
        return
    sh.take(30.0, 192.0, ab - 30.0, ab + 30.0, 350.0, 470.0)
    sh.box("blade_mount", M["black"], 30.0, 36.0, ab - 26.0, ab + 26.0, 428.0, 468.0)
    sh.box("blade_arm", M["black"], 30.0, 190.0, ab - 2.0, ab + 2.0, 458.0, 466.0)
    for oo in (95.0, 168.0):
        sh.box("blade_hanger", M["black"], oo - 1.5, oo + 1.5, ab - 1.5, ab + 1.5, 430.0, 458.0)
    sh.box("blade_panel", M["navy"], 62.0, 190.0, ab - 3.0, ab + 3.0, 360.0, 430.0)
    sh.box("blade_frame", M["steel"], 60.0, 192.0, ab - 3.6, ab + 3.6, 430.0, 434.0)
    sh.box("blade_frame", M["steel"], 60.0, 192.0, ab - 3.6, ab + 3.6, 356.0, 360.0)
    sh.box("blade_glow", M["signglow"], 70.0, 182.0, ab - 3.4, ab + 3.4, 352.5, 356.0, shadow=False)
    words = sh.name.upper() if sh.name else THEME_WORDS[sh.theme]
    size = min(17.0, 108.0 / (0.66 * max(1, len(words))))
    if size < 6.5:
        log("  %s: name %r too long for a 130 cm blade, panel left blank" % (sh.label, words))
        return
    cx, cy = sh.pt(126.0, ab)
    text("blade_%s_w" % sh.tag, words, cx - 4.6, cy, sh.floor + 395.0, 180.0, size)
    text("blade_%s_e" % sh.tag, words, cx + 4.6, cy, sh.floor + 395.0, 0.0, size)
    stat("blade signs")


def pendants(sh):
    spots = ((-150.0, -0.30 * sh.half), (-150.0, 0.30 * sh.half), (-555.0, 0.0))
    for i, (o, a) in enumerate(spots):
        if not sh.chk(o - 16.0, o + 16.0, a - 16.0, a + 16.0, 390.0, CEIL_Z - 3.0, "pendant %d" % i):
            continue
        sh.take(o - 16.0, o + 16.0, a - 16.0, a + 16.0, 390.0, CEIL_Z - 3.0)
        sh.cyl("pend_canopy", M["black"], o, a, CEIL_Z - 6.0, CEIL_Z - 4.0, 6.0)
        sh.cyl("pend_cable", M["black"], o, a, 420.0, CEIL_Z - 6.0, 0.7)
        sh.cyl("pend_shade", M["black"], o, a, 400.0, 420.0, 15.0)
        sh.cyl("pend_glow", M["bulb"], o, a, 399.0, 400.0, 13.0, shadow=False)
        sh.sphere("pend_bulb", M["bulb"], o, a, 395.5, 3.5, shadow=False)


def window_seating(sh, rng):
    """Two cafe tables by the glass with chairs facing in and out, plus a lantern on each.
    The lounge theme replaces the inboard chair of the west table with a lounge pair facing the window."""
    for side in (-1.0, 1.0):
        ac = side * 0.30 * sh.half
        oc = -155.0
        lounge_side = (sh.theme == "lounge" and side < 0) or (sh.theme == "books" and side > 0)
        back_off = 80.0 if lounge_side else 60.0     # a lounge chair is deeper than a cafe chair
        if not sh.chk(oc - back_off - 38.0, oc + 88.0, ac - 72.0, ac + 72.0, 0.5, 95.0, "window table"):
            continue
        sh.take(oc - back_off - 38.0, oc + 88.0, ac - 72.0, ac + 72.0, 0.5, 95.0)
        round_table(sh, oc, ac)
        lantern(sh, oc + 10.0, ac + 10.0, 75.0)
        chair(sh, oc + 60.0, ac, "in", "chair_seat_sage")
        if lounge_side:
            lounge_chair(sh, oc - back_off, ac, "out", "cream" if sh.theme == "lounge" else "navy")
        else:
            chair(sh, oc - 60.0, ac, "out", "chair_seat_cream")
        stat("window tables")


def counter_stools(sh):
    if not sh.chk(-532.0, -478.0, -115.0, 115.0, 0.5, 70.0, "counter stools"):
        return
    sh.take(-532.0, -478.0, -115.0, 115.0, 0.5, 70.0)
    for ac in (-70.0, 0.0, 70.0):
        stool(sh, -505.0, ac)
    stat("counter stools")


def counter_top(sh, rng, counters):
    """Dress job 46's existing back counter (found from its own transforms): till, tray and cups, then the
    trade's goods on top at z 95 (the counter top over the shop floor)."""
    got = [sh.local(tr.translation.x, tr.translation.y) for tr in counters]
    got = [q for q in got if -620.0 < q[0] < -540.0 and abs(q[1]) < sh.half]
    if not got:
        log("  %s: no job 46 counter found in this bay, counter dressing skipped" % sh.label)
        return
    ac = got[0][1]
    if not sh.chk(-608.0, -552.0, ac - 88.0, ac + 88.0, 95.5, 142.0, "counter top"):
        return
    sh.take(-608.0, -552.0, ac - 88.0, ac + 88.0, 95.5, 142.0)
    sh.box("ct_till", M["black"], -594.0, -568.0, ac + 56.0, ac + 82.0, 95.5, 108.0)
    sh.box("ct_till_screen", M["slate"], -592.0, -570.0, ac + 58.0, ac + 80.0, 108.0, 124.0)
    if sh.theme == "gelato":
        for i, k in enumerate(("white", "rose", "sage", "cream", "slate")):
            aa = ac - 62.0 + 26.0 * i
            sh.cyl("gelato_tubrim", M["steel"], -585.0, aa, 95.5, 97.5, 11.5)
            sh.cyl("gelato_tub_" + k, M[k], -585.0, aa, 97.5, 107.0, 10.5)
            sh.sphere("gelato_scoop_" + k, M[k], -585.0, aa, 109.0, 7.0, shadow=False)
    elif sh.theme in ("wine", "lounge", "seafood"):
        if sh.theme == "seafood":
            sh.box("ct_ice", M["cream"], -600.0, -560.0, ac - 70.0, ac + 24.0, 95.5, 99.0)
        for i in range(5):
            bottle(sh, -598.0, ac - 58.0 + 19.0 * i, 99.0 if sh.theme == "seafood" else 95.5,
                   "amber" if i % 3 else "green")
        sh.cyl("ct_tray", M["steel"], -572.0, ac - 30.0, 95.5, 97.0, 12.0)
        for k in (-7.0, 0.0, 7.0):
            sh.cyl("ct_cup", M["white"], -572.0, ac - 30.0 + k, 97.0, 104.0, 3.0)
    elif sh.theme == "bakery":
        sh.cyl("ct_stand", M["steel"], -585.0, ac - 40.0, 95.5, 112.0, 3.0)
        sh.cyl("ct_standfoot", M["steel"], -585.0, ac - 40.0, 95.5, 97.5, 11.0)
        sh.cyl("ct_cake", M["cream"], -585.0, ac - 40.0, 112.0, 121.0, 10.0)
        sh.cyl("ct_dome", M["glass"], -585.0, ac - 40.0, 112.0, 130.0, 12.5, shadow=False)
        sh.box("ct_tray", M["steel"], -596.0, -574.0, ac + 6.0, ac + 54.0, 95.5, 98.0)
        for k in (-14.0, 0.0, 14.0):
            sh.cyl("ct_cup", M["white"], -585.0, ac + 30.0 + k, 98.0, 105.0, 4.0)
    else:
        for j, k in enumerate(("navy", "cream", "sage")):
            sh.box("ct_book_" + k, M[k], -596.0, -574.0, ac - 64.0 + 30.0 * j, ac - 64.0 + 30.0 * j + 18.0,
                   95.5, 95.5 + 3.0 + 2.0 * j)
        sh.cyl("stock_vase_cream", M["cream"], -585.0, ac + 52.0, 95.5, 114.0, 6.5)
        sh.leaf(-585.0, ac + 52.0, 118.0, 0.35, rng)


def back_bookcase(sh, rng):
    """A low bookcase against the back wall, beside the counter: uprights, three lit shelves, the trade's
    goods. It stands 24 cm in front of the back wall so job 227's high back shelf (where present) stays clear."""
    a1 = -108.0                       # wholly beside the counter (its a range is about +-90)
    a0 = -(sh.half - 38.0)
    w = a1 - a0
    if w < 90.0:
        log("  %s: bay too narrow for the back bookcase" % sh.label)
        return
    o0, o1 = -626.0, -584.0
    if not sh.chk(o0, o1, a0, a1, 0.5, 188.0, "back bookcase"):
        return
    sh.take(o0, o1, a0, a1, 0.5, 188.0)
    sh.box("bc_back", M["white"], o0, o0 + 2.0, a0, a1, 2.0, 186.0)
    for aa in (a0, a1 - 3.0):
        sh.box("bc_side", M["white"], o0, o1, aa, aa + 3.0, 2.0, 186.0)
    sh.box("bc_top", M["white"], o0, o1, a0, a1, 183.0, 186.0)
    for lv in (8.0, 62.0, 116.0):
        sh.box("bc_shelf", M["white"], o0 + 2.0, o1, a0, a1, lv, lv + 3.0)
        sh.box("bc_led", M["shelfglow"], o1 - 2.5, o1 - 1.0, a0 + 4.0, a1 - 4.0, lv - 1.2, lv - 0.2, shadow=False)
        n = max(2, int(w / 55.0))
        for i in range(n):
            one_good(sh, (o0 + o1) / 2.0, a0 + w * (i + 0.5) / n, lv + 3.0, sh.theme, rng)
    stat("bookcases")


def back_art(sh, rng):
    """Framed panels high on the back wall over the counter (z 248..328, clear of job 227's back shelf):
    seascape bars for the lounge, wave lines for the seafood bar, a lit menu board for the gelato shop,
    three abstract panels for the gallery, a single framed print for the rest."""
    def panel(ac, w, bg, motif, lines=0):
        o0, o1, z0, z1 = -648.0, -641.0, 248.0, 328.0
        if not sh.chk(o0, o1, ac - w / 2.0, ac + w / 2.0, z0, z1, "back art"):
            return
        sh.take(o0, o1, ac - w / 2.0, ac + w / 2.0, z0, z1)
        sh.box("art_panel_" + bg, M[bg], o0 + 1.0, o0 + 3.0, ac - w / 2.0 + 5.0, ac + w / 2.0 - 5.0, z0 + 5.0, z1 - 5.0)
        for zz0, zz1 in ((z0, z0 + 5.0), (z1 - 5.0, z1)):
            sh.box("art_frame", M["black"], o0, o1, ac - w / 2.0, ac + w / 2.0, zz0, zz1)
        for aa0, aa1 in ((ac - w / 2.0, ac - w / 2.0 + 5.0), (ac + w / 2.0 - 5.0, ac + w / 2.0)):
            sh.box("art_frame", M["black"], o0, o1, aa0, aa1, z0, z1)
        if lines:   # a menu board: dark face, cream price lines and a warm title strip
            sh.box("art_title", M["signglow"], o0 + 3.0, o0 + 4.2, ac - w / 2.0 + 24.0, ac + w / 2.0 - 24.0,
                   z1 - 24.0, z1 - 16.0, shadow=False)
            for i in range(lines):
                zz = z0 + 16.0 + 13.0 * i
                sh.box("art_line", M["cream"], o0 + 3.0, o0 + 4.0, ac - w / 2.0 + 18.0,
                       ac + w / 2.0 - 18.0 - 12.0 * (i % 3), zz, zz + 3.5, shadow=False)
        else:
            for i, (mf, mw, mz) in enumerate(((-22.0, 0.62, -18.0), (-6.0, 0.8, -4.0), (8.0, 0.45, 10.0))):
                sh.box("art_motif_" + motif, M[motif], o0 + 3.0, o0 + 4.4, ac - mw * w / 2.0, ac + mw * w / 2.0,
                       288.0 + mz, 292.5 + mz, shadow=False)

    if sh.theme == "gallery":
        for ac in (-0.52 * sh.half, 0.0, 0.52 * sh.half):
            panel(ac, min(185.0, 0.42 * sh.width), "cream", rng.choice(("navy", "sage", "rose", "slate")))
    elif sh.theme == "gelato":
        panel(0.0, 230.0, "slate", "cream", lines=4)
    else:
        panel(0.28 * sh.half, 250.0, "cream" if sh.theme != "lounge" else "navy",
              {"lounge": "cream", "seafood": "navy", "wine": "amber"}.get(sh.theme, "sage"))
    stat("art panels")


def plinth_tops(sh, rng, plinths):
    """Dress job 46's two limestone plinths (found from its transforms) for the gallery and the lounge:
    a vase sculpture and a potted plant, standing on the plinth tops at z 80."""
    if sh.theme not in ("gallery", "lounge"):
        return
    got = []
    for tr in plinths:
        o, a = sh.local(tr.translation.x, tr.translation.y)
        if -340.0 < o < -260.0 and abs(a) < sh.half:
            got.append(round(a, 1))
    for i, a in enumerate(sorted(got)[:2]):
        if not sh.chk(-322.0, -278.0, a - 34.0, a + 34.0, 80.5, 132.0, "plinth display"):
            continue
        sh.take(-322.0, -278.0, a - 34.0, a + 34.0, 80.5, 132.0)
        if sh.theme == "gallery":
            vk = "slate" if i else "cream"
            sh.cyl("plinth_vase_" + vk, M[vk], -300.0, a, 80.5, 104.0, 9.0)
            sh.sphere("plinth_vase_top", M["steel"], -300.0, a, 106.0, 4.0)
        else:
            sh.cyl("plant_pot", M["planter"], -300.0, a, 80.5, 102.5, 12.0)
            sh.cyl("plant_soil", M["soil"], -300.0, a, 102.5, 103.5, 10.0)
            for k in range(4):
                sh.leaf(-300.0 + rng.uniform(-4, 4), a + rng.uniform(-4, 4), 105.0 + k * 6.0, 0.32, rng)


def florist_corner(sh, rng):
    if sh.theme != "florist":
        return
    oc, ac = -300.0, sh.half - 85.0
    if sh.chk(oc - 30.0, oc + 30.0, ac - 60.0, ac + 60.0, 0.5, 85.0, "florist buckets"):
        sh.take(oc - 30.0, oc + 30.0, ac - 60.0, ac + 60.0, 0.5, 85.0)
        for da in (-42.0, 0.0, 42.0):
            sh.cyl("florist_bucket", M["steel"], oc, ac + da, 0.5, 34.0, 13.0)
            sh.cyl("florist_stem", M["sage"], oc, ac + da, 34.0, 56.0, 0.6)
            sh.leaf(oc, ac + da, 58.0, 0.42, rng)
            sh.sphere("florist_head", M["rose"], oc, ac + da, 62.0, 5.0, shadow=False)
        stat("flower buckets")
    oc, ac = -360.0, -(sh.half - 80.0)
    if sh.chk(oc - 32.0, oc + 32.0, ac - 58.0, ac + 58.0, 0.5, 80.0, "market crates"):
        sh.take(oc - 32.0, oc + 32.0, ac - 58.0, ac + 58.0, 0.5, 80.0)
        for j, (da, zz) in enumerate(((-30.0, 0.5), (28.0, 0.5), (0.0, 30.5))):
            sh.box("crate", M["stone"], oc - 26.0, oc + 26.0, ac + da - 26.0, ac + da + 26.0, zz, zz + 28.0)
            for k in range(3):
                one_good(sh, oc - 10.0 + 10.0 * k, ac + da - 14.0 + 14.0 * k, zz + 28.0, "florist", rng)
        stat("market crates")


def lamp(sh):
    x, y = sh.pt(-300.0, 0.0)
    point_light("light_%s" % sh.tag, x, y, sh.floor + 360.0, 300.0, 950.0)


def dress_shop(sh, plinths, counters):
    rng = random.Random(SEED + sum(ord(c) for c in sh.label) + sum(ord(c) for c in sh.tag))
    blade_sign(sh)
    pendants(sh)
    window_seating(sh, rng)
    if sh.theme in ("lounge", "wine", "seafood"):
        counter_stools(sh)
    counter_top(sh, rng, counters)
    if sh.theme != "gallery":
        back_bookcase(sh, rng)
    back_art(sh, rng)
    plinth_tops(sh, rng, plinths)
    florist_corner(sh, rng)
    lamp(sh)
    log("  %s %-22s theme %-8s bay %4.0f cm, floor z %.1f, %d pieces"
        % (sh.label, (sh.name or THEME_WORDS[sh.theme])[:22], sh.theme, sh.width, sh.floor, sh.pieces))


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
        log("no scoped shopfronts found on the Marina pad (jobs 45-46 must have built there): nothing to fit out")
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
    log("fitted out %d of %d scoped units on the Marina main street (%s)"
        % (len(keep), len(shops),
           ", ".join("%s %d" % kv for kv in sorted(STATS.items())) or "nothing"))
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
