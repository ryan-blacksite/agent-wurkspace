"""fix_arts_roof_terraces: rooftop terraces and forecourt sculptures in the Arts District (SWARM row 1161).

SWARM.md job table, row 1161, word for word:
"Arts District (medium). Where: the flat roofs of the Arts District blocks, x -96000..-60000, y -20000..12000. Wrong: every roof is an empty dark slab and the district reads as plain white boxes, with nothing that says art. Do: on twelve roofs build rooftop terraces: a sculpture garden, an open-air gallery bar, a cinema deck, pergolas, planters and string lights, with a glass rail at the edge, and put one large sculpture on the forecourt of six blocks. Done: from (-98000, -6000, 8000) looking +x at least eight roofs in view carry terraces. Add-only, own prefix (RULES.md): never delete, move, hide or edit another job's actors or materials; check each spot with `city_clear` and stand pieces on `clear.ground()`. | `fartx_` | `City/Fix/Arts/Roofs` |  | open"

What it builds (label prefix fartx_, folder City/Fix/Arts/Roofs, own materials M_Fartx_* in
/Game/City/Fix/Arts/Roofs, engine shapes instanced the way hang_arts.py does it):
- Twelve rooftop terraces on twelve Arts District roofs (outskirts_plan "west": cols E/F/G x rows
  N2/N1/S1/S2/S3), found at run time with downward traces (the city_rooftops.py way): flat, 15 m+
  above the block's street, clear above. West blocks first, so the terraces face the Done viewpoint
  at x -98000 looking +x. Kinds in rotation: sculpture garden, open-air gallery bar, cinema deck,
  pergola lounge, planter garden with string lights. Every terrace: a paver deck, a glass rail at
  the edge, a pergola or festoon-mast string lights, planters, benches/seating, warm light and a
  lit invented-name sign.
- One large sculpture (about 9-11 m) on the forecourt of six blocks: a stone pad, an abstract
  painted-steel piece in three variants, a plaque and an uplight.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with fartx_, nothing else.
  It never moves, hides, deletes or re-materials another job's actors. Its "Removes" is nothing.
- Every footprint is checked with city_clear.Clearance (own_prefix "fartx_") before anything is
  placed (footprint plus margin and full height) and claimed after. A spot with no ground, too steep,
  or in the way is skipped and logged.
- Everything stands on the traced roof under it (terraces) or the traced ground under it
  (forecourts); deck tops sit 0.5 cm or more above what they touch. No two surfaces share a height
  over the same ground.
- No people, no real brands. New materials only in this job's own asset folder.
- Stays inside the Arts District blocks, off the protected tower and the bay water (the clearance
  check blocks those anyway).

Run in the live editor (PC session only):
    py "Scripts/fix_arts_roof_terraces.py"
Log: fix_arts_roof_terraces.txt next to this script.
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
import outskirts_plan as OP  # noqa: E402

P = "fartx_"
FOLDER = "City/Fix/Arts/Roofs"
ASSETS = "/Game/City/Fix/Arts/Roofs"

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

RINSET = 1500.0        # roof lattice stays this far inside the block lines
FINSET = 1200.0        # forecourt strip stays this far inside the block lines
ROOF_MIN_UP = 1500.0   # a roof must stand this far above its block's street level
ROOF_FLAT = 80.0       # neighbours count as the same roof within this (cm)
ROOF_R = 700.0         # neighbour sampling radius for the flat test
ROOF_NEED = 7          # of the 8 neighbours that must match
SLOPE_OK = 400.0       # max ground variation under a forecourt pad
TER_W, TER_D = 1300.0, 1100.0   # terrace deck size (13 x 11 m)
TOP_EXTRA = 550.0      # clearance height claimed above a terrace roof (festoon masts)
MAX_LIGHTS = 30        # shadowless point lights, budget for the whole job

LOG = []
COUNT = {}
SKIPPED = []
LIGHTS = [0]
M = {}


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def slug(name):
    return "".join(c.lower() if c.isalnum() else "_" for c in name).strip("_")


# ------------------------------------------------------------------ own materials
def make_mat(name, rgb, rough=0.5, metal=0.0, emit=None):
    path = "%s/%s" % (ASSETS, name)
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError("could not create material %s" % path)
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        log("  note: %s: used_with_instanced_static_meshes not set (%s)" % (name, e))
    col = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    col.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(col, "", MP.MP_BASE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 150)
    r.set_editor_property("r", float(rough))
    mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    mt = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 250)
    mt.set_editor_property("r", float(metal))
    mel.connect_material_property(mt, "", MP.MP_METALLIC)
    if emit:
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 350)
        e.set_editor_property("constant", unreal.LinearColor(rgb[0] * emit, rgb[1] * emit, rgb[2] * emit, 1.0))
        mel.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def build_materials():
    specs = {
        "deck": ("M_Fartx_Deck", (0.60, 0.59, 0.56), 0.70, 0.0, None),
        "band": ("M_Fartx_Band", (0.10, 0.10, 0.11), 0.50, 0.0, None),
        "white": ("M_Fartx_White", (0.82, 0.82, 0.80), 0.50, 0.0, None),
        "black": ("M_Fartx_BlackMetal", (0.035, 0.035, 0.04), 0.42, 0.85, None),
        "steel": ("M_Fartx_Steel", (0.55, 0.55, 0.57), 0.32, 1.0, None),
        "brass": ("M_Fartx_Brass", (0.52, 0.40, 0.18), 0.35, 1.0, None),
        "glass": ("M_Fartx_Glass", (0.05, 0.07, 0.09), 0.08, 0.30, 0.5),
        "fabric": ("M_Fartx_Fabric", (0.78, 0.74, 0.66), 0.92, 0.0, None),
        "teal": ("M_Fartx_Teal", (0.10, 0.35, 0.38), 0.80, 0.0, None),
        "rust": ("M_Fartx_Rust", (0.55, 0.25, 0.10), 0.80, 0.0, None),
        "planter": ("M_Fartx_Planter", (0.42, 0.41, 0.39), 0.75, 0.0, None),
        "soil": ("M_Fartx_Soil", (0.05, 0.045, 0.04), 0.95, 0.0, None),
        "leaf": ("M_Fartx_Leaf", (0.10, 0.30, 0.10), 0.90, 0.0, None),
        "leaf2": ("M_Fartx_Leaf2", (0.30, 0.45, 0.12), 0.90, 0.0, None),
        "bloom": ("M_Fartx_Bloom", (0.75, 0.30, 0.35), 0.70, 0.0, 0.3),
        "art_red": ("M_Fartx_ArtRed", (0.62, 0.08, 0.06), 0.45, 0.15, None),
        "art_blue": ("M_Fartx_ArtBlue", (0.05, 0.22, 0.55), 0.45, 0.15, None),
        "art_yellow": ("M_Fartx_ArtYellow", (0.85, 0.60, 0.05), 0.45, 0.15, None),
        "screen": ("M_Fartx_Screen", (0.90, 0.88, 0.82), 0.60, 0.0, 1.6),
        "bulb": ("M_Fartx_Bulb", (1.00, 0.62, 0.28), 0.40, 0.0, 3.0),
        "uplight": ("M_Fartx_Uplight", (1.00, 0.75, 0.45), 0.40, 0.0, 2.0),
        "marble": ("M_Fartx_Marble", (0.75, 0.74, 0.72), 0.30, 0.0, None),
    }
    for key, (name, rgb, rough, metal, emit) in specs.items():
        M[key] = make_mat(name, rgb, rough, metal, emit)
    log("materials: %d own materials in %s" % (len(M), ASSETS))


# ------------------------------------------------------------------ instancing
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
    if base is not None and base.get_path_name() not in _flagged:
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log("  note: ISM usage not flagged on %s: %s" % (base.get_name(), e))
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("glass", "screen", "bulb", "uplight")


class Batch:
    """Queues instances by (part label, mesh, material key); flush() makes one ISM actor per queue."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk not in M:
            raise KeyError("material key %r is not in M" % mk)
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def count(self):
        return sum(len(ts) for ts in self.q.values())

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor("%s_%s_%s" % (label, mk, mesh.rsplit("/", 1)[-1]), mesh, M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log("instanced %d pieces in %d actors; %d signs; %d lights"
            % (n, len(self.q), len(self.texts), len(self.lights)))
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces."""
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
        log("  text alignment not set for %s: %s" % (label, e))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if LIGHTS[0] >= MAX_LIGHTS:
        log("  light budget spent, skip %s" % label)
        return
    LIGHTS[0] += 1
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
    """A local frame: lx forward, ly left, z up from oz. Parts take z0..z1 (bottom and top)."""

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


def rect_bounds(cx, cy, w, d, yaw):
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def sample_ground(clear, cx, cy, w, d, yaw=0.0, n=3):
    zs = []
    for i in range(n):
        for j in range(n):
            x, y = rel(cx, cy, yaw, (i / (n - 1.0) - 0.5) * w, (j / (n - 1.0) - 0.5) * d)
            z = clear.ground(x, y)
            if z is None:
                return None
            zs.append(z)
    return min(zs), max(zs)


# ------------------------------------------------------------------ shared terrace parts (all in a Frame)
def deck(f, w, d, skirt_dn=-20.0, band=True):
    """A paver deck: top at frame 0, a skirt down toward the roof, a dark band round the rim."""
    f.box("deck", "deck", 0.0, 0.0, -20.0, 0.5, w, d)
    if skirt_dn < -20.0:  # four skirt walls down toward what the deck stands on
        for sx in (-1.0, 1.0):
            f.box("deck_skirt", "planter", sx * (w / 2.0 - 10.0), 0.0, skirt_dn, -20.0, 20.0, d)
            f.box("deck_skirt", "planter", 0.0, sx * (d / 2.0 - 10.0), skirt_dn, -20.0, w - 40.0, 20.0)
    if band:  # 1 cm proud of the skirt/deck side so no two faces are coplanar
        for sx in (-1.0, 1.0):
            f.box("deck_band", "band", sx * (w / 2.0 - 14.0), 0.0, -20.0, 0.5, 30.0, d)
            f.box("deck_band", "band", 0.0, sx * (d / 2.0 - 14.0), -20.0, 0.5, w - 58.0, 30.0)
    bump("decks")


def glass_rail(f, w, d, h=110.0):
    """A glass balustrade round a w x d rectangle: steel shoes and top rails, glass panels, posts."""
    hx, hy = w / 2.0 - 6.0, d / 2.0 - 6.0
    runs = [((-hx, -hy), (hx, -hy)), ((hx, -hy), (hx, hy)), ((hx, hy), (-hx, hy)), ((-hx, hy), (-hx, -hy))]
    ends = []
    for (x0, y0), (x1, y1) in runs:
        ln = math.hypot(x1 - x0, y1 - y0)
        if ln < 20.0:
            continue
        cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        yaw = 0.0 if abs(y1 - y0) < 1.0 else 90.0
        f.box("rail_shoe", "black", cx, cy, 0.0, 10.0, ln - 8.0, 10.0, yaw=yaw)
        f.box("rail_glass", "glass", cx, cy, 10.0, h, ln - 14.0, 3.0, yaw=yaw)
        f.box("rail_top", "steel", cx, cy, h, h + 6.0, ln - 8.0, 8.0, yaw=yaw)
        ends += [(x0, y0), (x1, y1)]
    for px, py in set(ends):
        f.box("rail_post", "black", px, py, 0.0, h + 6.0, 8.0, 8.0)
    bump("glass rails")


def wire(f, x0, y0, z0, x1, y1, z1, sag=60.0, segs=5):
    """A sagging festoon wire between two frame points, with warm bulbs at the joints."""
    pts = []
    for k in range(segs + 1):
        t = k / float(segs)
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t,
                    z0 + (z1 - z0) * t - math.sin(math.pi * t) * sag))
    for k in range(segs):
        ax, ay, az = pts[k]
        bx, by, bz = pts[k + 1]
        mx, my, mz = (ax + bx) / 2.0, (ay + by) / 2.0, (az + bz) / 2.0
        dx, dy, dz = bx - ax, by - ay, bz - az
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1.0:
            continue
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        wx, wy = f.world(mx, my)
        f.b.cyl("wire", "black", wx, wy, f.oz + mz, ln + 2.0, 1.0, f.yaw + yaw, pitch, 0.0)
        if k < segs:
            jx, jy = f.world(bx, by)
            f.b.ell("bulb", "bulb", jx, jy, f.oz + bz - 6.0, 4.5, 4.5, 4.5)
            bump("bulbs")


def festoon(f, w, d, h=420.0):
    """Four corner poles and a taller centre mast, wires corner to centre with bulbs."""
    hx, hy = w / 2.0 - 90.0, d / 2.0 - 90.0
    for px, py in ((hx, hy), (hx, -hy), (-hx, hy), (-hx, -hy)):
        f.cyl("fest_post", "black", px, py, 0.0, h - 40.0, 5.0)
        f.cyl("fest_base", "steel", px, py, 0.0, 6.0, 10.0)
        f.ell("fest_cap", "brass", px, py, h - 36.0, 7.0, 7.0, 7.0)
    f.cyl("fest_mast", "black", 0.0, 0.0, 0.0, h + 40.0, 6.0)
    f.cyl("fest_mast_base", "steel", 0.0, 0.0, 0.0, 8.0, 14.0)
    f.ell("fest_finial", "bulb", 0.0, 0.0, h + 48.0, 9.0, 9.0, 9.0)
    for px, py in ((hx, hy), (hx, -hy), (-hx, hy), (-hx, -hy)):
        wire(f, px, py, h - 40.0, 0.0, 0.0, h + 36.0)
    bump("festoons")


def planter_box(f, lx, ly, rng, yaw=0.0, flowers=True):
    """A stone planter: box, soil, shrubs and flower dots."""
    g = f.sub(lx, ly, yaw)
    g.box("planter", "planter", 0.0, 0.0, 0.0, 55.0, 130.0, 65.0)
    g.box("planter_rim", "deck", 0.0, 0.0, 55.0, 60.0, 138.0, 73.0)
    g.box("soil", "soil", 0.0, 0.0, 56.0, 60.5, 122.0, 57.0)
    for i in range(3):
        px = -40.0 + i * 40.0 + rng.uniform(-6.0, 6.0)
        r = rng.uniform(22.0, 30.0)
        g.ell("shrub", "leaf" if i % 2 == 0 else "leaf2", px, rng.uniform(-8.0, 8.0), 60.0 + r * 0.8, r, r, r * 1.1)
        if flowers:
            for _ in range(3):
                g.ell("flower", "bloom", px + rng.uniform(-22.0, 22.0), rng.uniform(-20.0, 20.0),
                      62.0 + rng.uniform(0.0, 10.0), 4.0, 4.0, 4.0)
    bump("planters")


def bench(f, lx, ly, yaw=0.0):
    """A backless stone-and-steel bench."""
    g = f.sub(lx, ly, yaw)
    for sy in (-1.0, 1.0):
        g.box("bench_leg", "black", 0.0, sy * 80.0, 0.0, 45.0, 45.0, 12.0)
    g.box("bench_seat", "deck", 0.0, 0.0, 45.0, 50.0, 60.0, 200.0)
    bump("benches")


def stool(f, lx, ly, z=0.0):
    """A round bar stool: disc base, stem, seat."""
    f.cyl("stool_base", "black", lx, ly, z, z + 4.0, 20.0)
    f.cyl("stool_stem", "steel", lx, ly, z + 4.0, z + 68.0, 3.0)
    f.cyl("stool_seat", "fabric", lx, ly, z + 68.0, z + 78.0, 22.0)
    bump("stools")


def lounge_chair(f, lx, ly, yaw, fabric="teal"):
    """A low lounge chair facing frame yaw: seat, back, arms."""
    g = f.sub(lx, ly, yaw)
    g.box("chair_seat", fabric, 0.0, 0.0, 28.0, 42.0, 70.0, 70.0)
    g.box("chair_back", fabric, -38.0, 0.0, 42.0, 78.0, 12.0, 70.0)
    for sy in (-1.0, 1.0):
        g.box("chair_arm", fabric, 0.0, sy * 41.0, 42.0, 66.0, 12.0, 70.0)
        g.box("chair_leg", "black", 20.0, sy * 30.0, 0.0, 28.0, 8.0, 8.0)
        g.box("chair_leg", "black", -20.0, sy * 30.0, 0.0, 28.0, 8.0, 8.0)
    bump("chairs")


def pergola(f, w, d, h=300.0, fabric_roof=False):
    """A black-steel pergola: posts, beams, slats, optionally a canvas panel."""
    hx, hy = w / 2.0 - 40.0, d / 2.0 - 40.0
    for px in (-hx, hx):
        for py in (-hy, hy):
            f.cyl("perg_post", "black", px, py, 0.0, h, 8.0)
            f.cyl("perg_pad", "steel", px, py, 0.0, 6.0, 14.0)
    for py in (-hy, hy):
        f.box("perg_beam", "black", 0.0, py, h, h + 18.0, w, 14.0)
    n = max(2, int(w / 90.0))
    for i in range(n):
        x = -hx + (i + 0.5) * (2.0 * hx) / n
        f.box("perg_slat", "steel", x, 0.0, h + 18.0, h + 24.0, 10.0, d)
    if fabric_roof:
        f.box("perg_canvas", "fabric", 0.0, 0.0, h + 26.0, h + 30.0, w - 60.0, d - 60.0)
    bump("pergolas")


def bar_counter(f, lx, ly, yaw, length, rng, name):
    """An open-air bar counter along local y with back shelf, bottles, stools and a lit sign."""
    g = f.sub(lx, ly, yaw)
    hl = length / 2.0
    g.box("bar_plinth", "black", 0.0, 0.0, 0.0, 8.0, 60.0, length)
    g.box("bar_body", "white", 0.0, 0.0, 8.0, 100.0, 56.0, length - 8.0)
    g.box("bar_top", "marble", 0.0, 0.0, 100.0, 106.0, 70.0, length)
    g.box("bar_edge", "brass", 34.0, 0.0, 98.0, 101.0, 3.0, length)
    for sy in (-1.0, 1.0):  # back shelf posts and two lit bottle shelves behind the counter
        g.box("bar_shelf_post", "black", -70.0, sy * (hl - 8.0), 0.0, 200.0, 8.0, 8.0)
    for sz in (120.0, 160.0):
        g.box("bar_shelf", "steel", -70.0, 0.0, sz, sz + 3.0, 30.0, length - 20.0)
        g.box("bar_shelf_glow", "bulb", -70.0, 0.0, sz - 2.0, sz, 2.0, length - 24.0)
        for i in range(max(2, int((length - 40.0) / 22.0))):
            if rng.random() < 0.2:
                continue
            y = -hl + 20.0 + i * 22.0
            hb = rng.uniform(22.0, 30.0)
            g.cyl("bottle", "teal" if (i + int(sz)) % 2 == 0 else "rust", -70.0, y, sz + 3.0, sz + 3.0 + hb, 3.5)
            bump("bottles")
    k = max(2, int((length - 40.0) / 80.0))
    for i in range(k):
        stool(g, 90.0, -hl + 20.0 + (i + 0.5) * (length - 40.0) / k)
    bw = min(length, 30.0 * len(name))
    g.box("bar_sign_board", "black", -70.0, 0.0, 206.0, 246.0, 4.0, bw)
    g.text("sign_" + slug(name), name, -67.0, 0.0, 226.0, 40.0, (255, 214, 170))
    g.light("bar_light_" + slug(name), 0.0, 0.0, 260.0, 1000.0, 1400.0)
    bump("bars")


def gallery_wall(f, lx, ly, yaw, length, arts, rng):
    """A low white gallery wall with framed art panels and a caption strip."""
    g = f.sub(lx, ly, yaw)
    g.box("gal_wall", "white", 0.0, 0.0, 0.0, 240.0, 24.0, length)
    g.box("gal_cap", "steel", 0.0, 0.0, 240.0, 246.0, 30.0, length)
    n = min(3, len(arts))
    for i in range(n):
        y = -length / 2.0 + (i + 0.5) * length / n
        pw = min(200.0, length / n - 40.0)
        g.box("gal_frame", "black", 14.0, y, 70.0, 210.0, 4.0, pw + 12.0)
        g.box("gal_art", arts[i], 15.0, y, 76.0, 204.0, 2.0, pw)
    g.box("gal_label", "brass", 14.0, length / 2.0 - 30.0, 30.0, 50.0, 2.0, 60.0)
    bump("gallery walls")


def cinema_screen(f, w, d, rng):
    """A cinema screen wall at the north end, bench rows facing it, projector at the south end."""
    sy = d / 2.0 - 70.0
    for sx in (-1.0, 1.0):  # screen posts and glowing screen panel
        f.box("screen_post", "black", sx * 330.0, sy, 0.0, 400.0, 16.0, 16.0)
    f.box("screen_back", "black", 0.0, sy + 12.0, 40.0, 400.0, 700.0, 10.0)
    f.box("screen_face", "screen", 0.0, sy + 6.0, 46.0, 394.0, 660.0, 4.0)
    f.box("screen_base", "white", 0.0, sy, 0.0, 46.0, 740.0, 60.0)
    for i in range(3):  # bench rows facing the screen (+y), stepped cushions
        y = sy - 260.0 - i * 190.0
        bench(f, 0.0, y)
        f.box("cine_cushion", "rust" if i % 2 == 0 else "teal", 0.0, y, 50.0, 56.0, 56.0, 170.0)
    f.box("proj_post", "black", 0.0, -d / 2.0 + 90.0, 0.0, 150.0, 12.0, 12.0)  # projector on a post
    f.box("proj_box", "black", 0.0, -d / 2.0 + 90.0, 150.0, 190.0, 60.0, 30.0)
    f.box("proj_lens", "uplight", 0.0, -d / 2.0 + 108.0, 162.0, 178.0, 8.0, 8.0)
    bump("cinemas")


def garden_sculpture(f, lx, ly, kind, rng, s=1.0):
    """A terrace-scale art piece (1.5-2.6 m): twist stack, arc or orb."""
    g = f.sub(lx, ly, rng.uniform(-15.0, 15.0))
    g.box("scul_plinth", "white", 0.0, 0.0, 0.0, 40.0 * s, 120.0 * s, 120.0 * s)
    g.box("scul_cap", "band", 0.0, 0.0, 40.0 * s, 44.0 * s, 126.0 * s, 126.0 * s)
    z = 44.0 * s
    mats = ("art_red", "art_blue", "art_yellow")
    if kind == 0:  # twist: three blocks turning as they rise
        for i in range(3):
            h = (60.0 - i * 10.0) * s
            g.box("scul_block", mats[(i) % 3], 0.0, 0.0, z, z + h, (90.0 - i * 14.0) * s,
                  (60.0 - i * 8.0) * s, yaw=i * 18.0)
            z += h
        g.ell("scul_orb", "brass", 0.0, 0.0, z + 22.0 * s, 22.0 * s, 22.0 * s, 22.0 * s)
    elif kind == 1:  # arc: two leaning pillars and a beam with a hanging orb
        for sx in (-1.0, 1.0):
            g.box("scul_pillar", mats[0] if sx < 0 else mats[1], sx * 40.0 * s, 0.0, z, z + 150.0 * s,
                  22.0 * s, 22.0 * s, yaw=0.0, roll=sx * -12.0)
        g.box("scul_beam", "brass", 0.0, 0.0, z + 168.0 * s, z + 182.0 * s, 130.0 * s, 18.0 * s)
        g.cyl("scul_drop", "black", 0.0, 0.0, z + 110.0 * s, z + 168.0 * s, 2.5)
        g.ell("scul_orb", mats[2], 0.0, 0.0, z + 92.0 * s, 18.0 * s, 18.0 * s, 18.0 * s)
    else:  # bloom: a stem with tilted petal discs and a bulb heart
        g.cyl("scul_stem", "steel", 0.0, 0.0, z, z + 130.0 * s, 9.0 * s)
        for i in range(5):
            a = i * 72.0 + rng.uniform(-8.0, 8.0)
            px, py = math.cos(math.radians(a)) * 42.0 * s, math.sin(math.radians(a)) * 42.0 * s
            g.box("scul_petal", mats[i % 3], px, py, z + 118.0 * s, z + 126.0 * s, 60.0 * s, 34.0 * s,
                  yaw=-a, pitch=18.0)
        g.ell("scul_heart", "bulb", 0.0, 0.0, z + 148.0 * s, 16.0 * s, 16.0 * s, 16.0 * s)
    bump("garden sculptures")


# ------------------------------------------------------------------ the five terrace kinds
def terrace_sign(f, name, lx, ly, yaw=0.0):
    bw = min(560.0, 30.0 * len(name))
    f.box("name_board", "black", lx, ly, 190.0, 250.0, 6.0, bw)
    f.text("sign_" + slug(name), name, lx + 4.0, ly, 220.0, 40.0, (255, 214, 170), yaw=yaw)
    f.light("venue_light_" + slug(name), lx, ly, 300.0, 900.0, 1300.0)


def build_sculpture_garden(f, w, d, rng, name):
    """Planters round the edge, two art pieces, benches between them, festoon lights over all."""
    for sx in (-1.0, 1.0):
        planter_box(f, sx * (w / 2.0 - 130.0), -d / 2.0 + 120.0, rng, yaw=90.0)
        planter_box(f, sx * (w / 2.0 - 130.0), d / 2.0 - 120.0, rng, yaw=90.0)
    garden_sculpture(f, -w / 4.0, 40.0, 0, rng)
    garden_sculpture(f, w / 4.0, -60.0, 2, rng)
    bench(f, -w / 4.0, -300.0, yaw=0.0)
    bench(f, w / 4.0, 300.0, yaw=0.0)
    festoon(f, w - 160.0, d - 160.0)
    terrace_sign(f, name, 0.0, -d / 2.0 + 60.0)
    bump("sculpture gardens")


def build_gallery_bar(f, w, d, rng, name):
    """A bar counter under a canvas pergola, a gallery wall of framed art, stools and planters."""
    bar_counter(f.sub(-w / 2.0 + 330.0, 0.0, 90.0), 0.0, 0.0, 0.0, 520.0, rng, name)
    pergola(f.sub(-w / 2.0 + 330.0, 0.0), 760.0, 700.0, fabric_roof=True)
    gallery_wall(f, w / 2.0 - 160.0, 0.0, 90.0, 640.0, ("art_red", "art_blue", "art_yellow"), rng)
    lounge_chair(f, w / 2.0 - 380.0, -280.0, -90.0, "teal")
    lounge_chair(f, w / 2.0 - 380.0, 280.0, -90.0, "rust")
    planter_box(f, -w / 2.0 + 120.0, -d / 2.0 + 120.0, rng)
    planter_box(f, -w / 2.0 + 120.0, d / 2.0 - 120.0, rng)
    wire(f, -w / 2.0 + 60.0, -d / 2.0 + 60.0, 380.0, w / 2.0 - 60.0, -d / 2.0 + 60.0, 380.0)
    wire(f, -w / 2.0 + 60.0, d / 2.0 - 60.0, 380.0, w / 2.0 - 60.0, d / 2.0 - 60.0, 380.0)
    bump("gallery bars")


def build_cinema_deck(f, w, d, rng, name):
    """A screen wall, bench rows, a projector, side planters and string lights."""
    cinema_screen(f, w, d, rng)
    planter_box(f, -w / 2.0 + 120.0, 0.0, rng, yaw=90.0, flowers=False)
    planter_box(f, w / 2.0 - 120.0, 0.0, rng, yaw=90.0, flowers=False)
    for sx in (-1.0, 1.0):
        f.cyl("cine_pole", "black", sx * (w / 2.0 - 70.0), -d / 2.0 + 70.0, 0.0, 380.0, 5.0)
    wire(f, -w / 2.0 + 70.0, -d / 2.0 + 70.0, 380.0, w / 2.0 - 70.0, -d / 2.0 + 70.0, 380.0)
    wire(f, -w / 2.0 + 70.0, 0.0, 380.0, w / 2.0 - 70.0, 0.0, 380.0)
    terrace_sign(f, name, 0.0, -d / 2.0 + 60.0)
    bump("cinema decks")


def build_pergola_lounge(f, w, d, rng, name):
    """A canvas pergola over lounge chairs and a low table, planters at the corners, festoon over."""
    pergola(f, w - 200.0, d - 200.0, fabric_roof=True)
    lounge_chair(f, -160.0, -120.0, 90.0, "teal")
    lounge_chair(f, -160.0, 120.0, 90.0, "rust")
    lounge_chair(f, 160.0, 0.0, -90.0, "fabric")
    f.box("lounge_table", "marble", 0.0, 0.0, 34.0, 44.0, 90.0, 90.0)
    f.box("lounge_tray", "brass", 0.0, 0.0, 44.0, 48.0, 40.0, 40.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            planter_box(f, sx * (w / 2.0 - 130.0), sy * (d / 2.0 - 130.0), rng)
    festoon(f, w - 160.0, d - 160.0, h=460.0)
    terrace_sign(f, name, 0.0, -d / 2.0 + 60.0)
    bump("pergola lounges")


def build_planter_garden(f, w, d, rng, name):
    """Rows of planters, benches between them, a centre mast of string lights."""
    for i in range(3):
        x = -w / 2.0 + 220.0 + i * (w - 440.0) / 2.0
        planter_box(f, x, -d / 2.0 + 150.0, rng)
        planter_box(f, x, d / 2.0 - 150.0, rng)
    bench(f, -w / 4.0, 0.0, yaw=90.0)
    bench(f, w / 4.0, 0.0, yaw=90.0)
    garden_sculpture(f, 0.0, 0.0, 1, rng, s=0.8)
    festoon(f, w - 160.0, d - 160.0)
    terrace_sign(f, name, 0.0, -d / 2.0 + 60.0)
    bump("planter gardens")


# ------------------------------------------------------------------ forecourt monuments (about 9-11 m)
def forecourt_sculpture(f, kind, rng, name):
    """One large abstract sculpture on the forecourt pad, with a plaque and an uplight."""
    f.box("mon_plinth", "white", 0.0, 0.0, 0.0, 120.0, 340.0, 340.0)
    f.box("mon_cap", "band", 0.0, 0.0, 120.0, 132.0, 352.0, 352.0)
    mats = ("art_red", "art_blue", "art_yellow")
    z = 132.0
    if kind == 0:  # rising twist: five turning blocks and a brass orb
        for i in range(5):
            h = 130.0 - i * 12.0
            f.box("mon_block", mats[i % 3], 0.0, 0.0, z, z + h, 220.0 - i * 26.0, 150.0 - i * 16.0,
                  yaw=i * 16.0)
            z += h
        f.ell("mon_orb", "brass", 0.0, 0.0, z + 55.0, 55.0, 55.0, 55.0)
        z += 110.0
    elif kind == 1:  # grand arc: two leaning pillars, a beam, a hanging orb
        for sx in (-1.0, 1.0):
            f.box("mon_pillar", mats[0] if sx < 0 else mats[1], sx * 110.0, 0.0, z, z + 620.0,
                  90.0, 90.0, yaw=0.0, roll=sx * -10.0)
        f.box("mon_beam", "brass", 0.0, 0.0, z + 700.0, z + 760.0, 560.0, 80.0)
        f.cyl("mon_drop", "black", 0.0, 0.0, z + 420.0, z + 700.0, 8.0)
        f.ell("mon_orb", mats[2], 0.0, 0.0, z + 350.0, 70.0, 70.0, 70.0)
        z += 760.0
    else:  # bloom tower: a tapered stem, a ring of tilted petals, a glowing heart
        f.cyl("mon_stem", "steel", 0.0, 0.0, z, z + 560.0, 40.0)
        for i in range(7):
            a = i * (360.0 / 7.0) + rng.uniform(-6.0, 6.0)
            px, py = math.cos(math.radians(a)) * 170.0, math.sin(math.radians(a)) * 170.0
            f.box("mon_petal", mats[i % 3], px, py, z + 520.0, z + 548.0, 260.0, 140.0,
                  yaw=-a, pitch=22.0)
        f.ell("mon_heart", "bulb", 0.0, 0.0, z + 640.0, 65.0, 65.0, 65.0)
        z += 705.0
    for sx in (-1.0, 1.0):  # plaque legs and an angled caption board facing the street (-x)
        f.box("mon_plaq_leg", "black", -260.0, sx * 60.0, 0.0, 90.0, 8.0, 8.0)
    f.box("mon_plaq", "black", -260.0, 0.0, 90.0, 150.0, 6.0, 200.0, pitch=-18.0)
    f.text("sign_" + slug(name), name, -263.0, 0.0, 122.0, 30.0, (255, 214, 170), yaw=180.0)
    f.box("mon_uplight", "uplight", -420.0, 0.0, 0.0, 14.0, 30.0, 30.0)
    f.light("mon_light_" + slug(name), -420.0, 0.0, 120.0, 800.0, 1200.0)
    bump("forecourt sculptures")
    return z


# ------------------------------------------------------------------ site finding
def arts_blocks_west_first():
    blocks = OP.district_blocks("west")
    return sorted(blocks, key=lambda n: OP.block(n)[0])


def find_roof_spot(clear, block, w, d, yaw, what):
    """A flat free roof: lattice trace, 15 m+ above the block's street level, flat 12 m+ across, clear above."""
    x0, x1, y0, y1 = OP.block(block)
    pts = []
    nx = max(2, int((x1 - x0 - 2 * RINSET) / 1200.0) + 1)
    ny = max(2, int((y1 - y0 - 2 * RINSET) / 1200.0) + 1)
    for i in range(nx):
        for j in range(ny):
            x = x0 + RINSET + i * (x1 - x0 - 2 * RINSET) / max(1, nx - 1)
            y = y0 + RINSET + j * (y1 - y0 - 2 * RINSET) / max(1, ny - 1)
            z = clear.ground(x, y)
            if z is not None:
                pts.append((x, y, z))
    if not pts:
        return None
    street = min(z for _, _, z in pts)
    for x, y, z in pts:
        if z - street < ROOF_MIN_UP:
            continue
        ok = 0
        for k in range(8):
            a = k * 45.0
            nx2, ny2 = x + math.cos(math.radians(a)) * ROOF_R, y + math.sin(math.radians(a)) * ROOF_R
            z2 = clear.ground(nx2, ny2)
            if z2 is not None and abs(z2 - z) <= ROOF_FLAT:
                ok += 1
        if ok < ROOF_NEED:
            continue
        bx0, bx1, by0, by1 = rect_bounds(x, y, w + 200.0, d + 200.0, yaw)
        if not clear.is_clear(bx0, bx1, by0, by1, z, z + TOP_EXTRA, margin=0.0, what=what):
            continue
        clear.claim(bx0, bx1, by0, by1, z, z + TOP_EXTRA)
        return {"cx": x, "cy": y, "mn": z, "base": z + 20.0, "w": w, "d": d, "yaw": yaw, "roof": z}
    return None


def find_forecourt_spot(clear, block, w, d, yaw, what):
    """A flat clear ground spot on the block's west (street-facing) strip: the sculpture forecourt."""
    x0, x1, y0, y1 = OP.block(block)
    xs0, xs1 = x0 + FINSET, x0 + FINSET + 2200.0
    nx = max(1, int((xs1 - xs0) / 800.0) + 1)
    ny = max(1, int((y1 - y0 - 2 * FINSET) / 800.0) + 1)
    for i in range(nx):
        for j in range(ny):
            cx = xs0 + (i + 0.5) * (xs1 - xs0) / nx
            cy = y0 + FINSET + (j + 0.5) * (y1 - y0 - 2 * FINSET) / ny
            gs = sample_ground(clear, cx, cy, w + 200.0, d + 200.0, yaw, 3)
            if gs is None:
                continue
            mn, mx = gs
            if mx - mn > SLOPE_OK:
                continue
            base = mx + 20.0
            bx0, bx1, by0, by1 = rect_bounds(cx, cy, w + 200.0, d + 200.0, yaw)
            if not clear.is_clear(bx0, bx1, by0, by1, mn - 150.0, base + 1300.0, margin=0.0, what=what):
                continue
            clear.claim(bx0, bx1, by0, by1, mn - 150.0, base + 1300.0)
            return {"cx": cx, "cy": cy, "mn": mn, "base": base, "w": w, "d": d, "yaw": yaw}
    return None


TERRACE_PLAN = [
    ("Wind Garden", build_sculpture_garden),
    ("Canvas & Cork", build_gallery_bar),
    ("The Starlight Reel", build_cinema_deck),
    ("The Shaded Line", build_pergola_lounge),
    ("Bloom Deck", build_planter_garden),
    ("Stone Chorus", build_sculpture_garden),
    ("The Varnish Bar", build_gallery_bar),
    ("Moon Reel", build_cinema_deck),
    ("Lattice Rest", build_pergola_lounge),
    ("The Green Grid", build_planter_garden),
    ("Iron Bloom", build_sculpture_garden),
    ("Frame & Fern", build_gallery_bar),
]

SCULPTURES = ["Rising Chorus", "Terra Figure", "Arc Study", "Bloom Tower", "Kiln Song", "Glass Tide"]


def main():
    b = Batch()
    clear = CC.Clearance(own_prefix=P, log=log)
    blocks = arts_blocks_west_first()
    log("arts blocks (west first): %d (%s)" % (len(blocks), ", ".join(blocks)))
    built = []
    used_roof_blocks = set()

    for name, builder in TERRACE_PLAN:
        rng = random.Random(OP.seed(name))
        done = False
        order = [bl for bl in blocks if bl not in used_roof_blocks] + [bl for bl in blocks if bl in used_roof_blocks]
        for block in order:
            s = find_roof_spot(clear, block, TER_W, TER_D, 0.0, "%s terrace roof on %s" % (name, block))
            if s is None:
                continue
            f = Frame(b, s["cx"], s["cy"], s["base"], s["yaw"])
            deck(f, TER_W, TER_D, -20.0)
            builder(f, TER_W, TER_D, rng, name)
            glass_rail(f, TER_W - 30.0, TER_D - 30.0)
            log("built %s terrace on %s roof at (%.0f, %.0f) roof %.0f"
                % (name, block, s["cx"], s["cy"], s["roof"]))
            built.append((name, block, s["cx"], s["cy"], s["base"], True))
            used_roof_blocks.add(block)
            bump("terraces")
            done = True
            break
        if not done:
            SKIPPED.append(name)
            log("skip %s terrace: no clear roof on any arts block" % name)

    used_court_blocks = set()
    for i, name in enumerate(SCULPTURES):
        rng = random.Random(OP.seed(name))
        done = False
        order = [bl for bl in blocks if bl not in used_court_blocks] + [bl for bl in blocks if bl in used_court_blocks]
        for block in order:
            s = find_forecourt_spot(clear, block, 1500.0, 1500.0, 0.0, "%s forecourt on %s" % (name, block))
            if s is None:
                continue
            f = Frame(b, s["cx"], s["cy"], s["base"], s["yaw"])
            deck(f, 1500.0, 1500.0, s["mn"] - 150.0 - s["base"])
            forecourt_sculpture(f, i % 3, rng, name)
            log("built %s forecourt sculpture on %s at (%.0f, %.0f) base %.0f"
                % (name, block, s["cx"], s["cy"], s["base"]))
            built.append((name, block, s["cx"], s["cy"], s["base"], False))
            used_court_blocks.add(block)
            bump("forecourts")
            done = True
            break
        if not done:
            SKIPPED.append(name)
            log("skip %s forecourt: no clear ground on any arts block" % name)

    b.flush()
    log("venues built: %d (terraces and forecourts); skipped: %s" % (len(built), SKIPPED or "none"))
    for name, block, cx, cy, base, roof in built:
        log("  %s on %s (%.0f, %.0f) base %.0f%s" % (name, block, cx, cy, base, " ROOF" if roof else ""))
    log("counts: %s; clearance skips: %d" % (dict(sorted(COUNT.items())), clear.skipped))


try:
    build_materials()
    for _a in list(ea.get_all_level_actors()):
        try:
            if _a.get_actor_label().startswith(P):
                ea.destroy_actor(_a)
        except Exception:
            pass
    log("cleanup: destroyed own prefix %s actors" % P)
    main()
except Exception:
    traceback.print_exc()
    LOG.append(traceback.format_exc())

out = os.path.splitext(__file__)[0] + ".txt"
with open(out, "w") as fh:
    fh.write("\n".join(LOG) + "\n")
print("log written to %s" % out)
