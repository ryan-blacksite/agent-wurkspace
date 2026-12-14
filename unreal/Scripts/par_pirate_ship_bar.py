"""1123. par_pirate_ship_bar (prefix ppsb2x_, folder City/Paradise/PirateShipBar).

Job (unreal/Jobs/SWARM.md, table row 1123, word for word): "Pirate ship bar (walkable):
a big moored pirate ship with decks, rigging and a bar the user can board".

What it builds (one ship, first clear site wins, skipped + logged when blocked): a big
moored pirate ship floating in open bay water (water surface z -3750): a black steel
pontoon-style hull with a white boot stripe, gunports and cannon barrels, a planked
main deck with bulwarks, a raised forecastle and quarterdeck plus a poop deck joined by
stepped stairs, three masts with yards, furled sails, two full square sails, shroud and
stay rigging, a crow's nest, a helm wheel, a capstan, hatches, crates and rope coils, a
black pirate flag with a skull and crossbones, stern windows lit warm with the ship's
name, an aboard bar amidships (counter, back bar with lit bottles, stools, barrel
tables, canvas canopy, blade sign), a treasure chest, lantern posts with festoon
strands, mooring piles with rope lines, an anchor, fenders, a floating dock alongside
with a gangplank up through a rail gate so the user can board, and warm shadowless
point lights. All instanced: one ISM actor per part and material.

Where (world x, y, yaw deg, first clear site wins, one ship): S1 (12500, 1500, -15),
S2 (10000, -3000, 12), S3 (13000, 3800, 5). Each field is checked for bay water under
every corner, the marina and port keep-outs, the ship-channel lane and Clearance
obstacles before anything is built there. Clear of the island clubs (job 371), the
party barges (job 372) and the cinema barges.

Clearance: allow_water=True (this job floats, like jobs 29/371/372). The water
rectangles still apply, so land is never clear.

Run in the live editor (PC session only):  py "Scripts/par_pirate_ship_bar.py"
Log: par_pirate_ship_bar.txt next to this script. Never saves. Safe to re-run:
destroys every ppsb2x_* actor first, touches nothing else.
Units are cm, z is up. Water surface z -3750 (tower_city_bay.WZ).
Model: Muse Spark 1.3
"""

import math
import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "ppsb2x_"
FOLDER = "City/Paradise/PirateShipBar"
ASSETS = "/Game/City/Paradise/PirateShipBar"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

WZ = -3750.0            # bay water surface
MARGIN = 50.0           # cm clearance margin

# The bay as tower_city_bay.py lays it out: A = x >= 6500, y >= -9000; B = -2500..6500, y >= 6500.
WATER_RECTS = ((6500.0, 60000.0, -9000.0, 60000.0), (-2500.0, 6500.0, 6500.0, 60000.0))

# Keep-outs other jobs own (rect x0, x1, y0, y1, cm).
MARINA_EXCL = (6500.0, 17600.0, 5600.0, 12100.0)   # city_marina (job 29)
PORT_EXCL = (9000.0, 25000.0, 11000.0, 33000.0)    # port_entry island search (job 61)

# city_ocean.py's ship channel (cited, not imported: that script builds on import).
HC, HW, HF, R0 = 40.0, 12.0, 10.0, 40000.0        # heading deg, half width deg, falloff, ramp start

# Candidate ship fields (cx, cy, yaw deg); the first fully clear one gets the ship.
SITES = (
    (12500.0, 1500.0, -15.0),
    (10000.0, -3000.0, 12.0),
    (13000.0, 3800.0, 5.0),
)
SHIP_NAME = "SALTY PARROT"

# Whole-field box in the site frame (hull + bowsprit, dock, piles, strands).
FIELD = (-3800.0, 4000.0, -1700.0, 1700.0)

L = []
STAT = {}
TEXT_Q = []            # (label, words, x, y, z, yaw, size, color)
LIGHT_Q = []           # (label, x, y, z, intensity, radius)


def log(msg):
    L.append(str(msg))
    print("[ppsb2x] " + str(msg))


def count(key, n=1):
    STAT[key] = STAT.get(key, 0) + n


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw=0.0, pitch=0.0, sx=1.0, sy=None, sz=None, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]


def ism_actor(label, sm, mat, transforms, shadow=True):
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    if sm is None:
        raise RuntimeError(f"mesh for {label} did not load")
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
    if mat is not None:
        comp.set_material(0, mat)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for _m in comp.get_materials():
        if _m is not None:
            mel.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    if not shadow:
        comp.set_editor_property("cast_shadow", False)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("bulb", "wire", "led", "lens", "glow", "leaf", "vine", "lantern", "glass",
             "flame", "flower", "liquid", "mirror", "navlite", "window_lit", "gold")


class Batch:
    """Queues instances by (part, mesh, material); one ISM actor per queue at flush."""

    def __init__(self):
        self.q = {}
        self.warned = 0

    def _add(self, key, mesh, mat, t):
        mname = mat.get_name() if mat is not None else "-"
        self.q.setdefault((key, mesh, mname), (mat, []))[1].append(t)

    def box(self, key, mat, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if sx < 0.5 or sy < 0.5 or sz < 0.5:
            if self.warned < 20:
                log(f"WARNING: degenerate box {key} at ({x:.0f},{y:.0f},{z:.0f}) "
                    f"{sx:.1f}x{sy:.1f}x{sz:.1f}, skipped")
            self.warned += 1
            return
        self._add(key, CUBE, mat, xform(x, y, z, yaw, pitch, sx / 100.0, sy / 100.0, sz / 100.0, roll))

    def cyl(self, key, mat, x, y, z0, z1, r, yaw=0.0, pitch=0.0, roll=0.0):
        h = abs(z1 - z0)
        if h < 0.5 or r < 0.5:
            return
        self._add(key, CYL, mat, xform(x, y, (z0 + z1) / 2.0, yaw, pitch, r / 50.0, r / 50.0, h / 100.0, roll))

    def ell(self, key, mat, x, y, z, rx, ry, rz, yaw=0.0):
        if rx < 0.5 or ry < 0.5 or rz < 0.5:
            return
        self._add(key, SPHERE, mat, xform(x, y, z, yaw, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def flush(self):
        names = {}
        for (key, _mesh, _mname) in self.q:
            names[key] = names.get(key, 0) + 1
        n = 0
        for (key, mesh, mname), (mat, ts) in self.q.items():
            label = key if names[key] == 1 else f"{key}_{mname}"
            ism_actor(label, mesh, mat, ts, shadow=not key.startswith(NO_SHADOW))
            n += len(ts)
        log(f"instanced {n} pieces in {len(self.q)} actors")
        count("instances", n)
        count("ism_actors", len(self.q))
        self.q = {}
        return n


class Frame:
    """A local frame: +lx forward (toward the bow), +ly to its left, z up from oz; yaw is the heading."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw
        r = math.radians(yaw)
        self.c, self.s = math.cos(r), math.sin(r)

    def w(self, lx, ly):
        return self.ox + self.c * lx - self.s * ly, self.oy + self.s * lx + self.c * ly

    def sub(self, lx, ly, yaw=0.0, dz=0.0):
        x, y = self.w(lx, ly)
        return Frame(self.b, x, y, self.oz + dz, self.yaw + yaw)

    def box(self, key, mat, lx, ly, lz, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.w(lx, ly)
        self.b.box(key, mat, x, y, self.oz + lz, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def slab(self, key, mat, lx0, lx1, ly0, ly1, z0, z1):
        self.box(key, mat, (lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0, (z0 + z1) / 2.0,
                 abs(lx1 - lx0), abs(ly1 - ly0), abs(z1 - z0))

    def cyl(self, key, mat, lx, ly, z0, z1, r):
        x, y = self.w(lx, ly)
        self.b.cyl(key, mat, x, y, self.oz + z0, self.oz + z1, r)

    def ell(self, key, mat, lx, ly, lz, rx, ry, rz, yaw=0.0):
        x, y = self.w(lx, ly)
        self.b.ell(key, mat, x, y, self.oz + lz, rx, ry, rz, self.yaw + yaw)

    def rod(self, key, mat, a, b, w, h=None):
        """A straight bar of square section w (x h) from local point a to b (each (lx, ly, lz))."""
        h = w if h is None else h
        dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
        self.box(key, mat, (a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0, (a[2] + b[2]) / 2.0,
                 ln, w, h, yaw, pitch)

    def plank(self, key, mat, a, b, width, thick):
        """A flat walkway slab from local point a to b: wide in the level plane, thin in z."""
        dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        horiz = math.hypot(dx, dy)
        ln = math.sqrt(horiz * horiz + dz * dz)
        if ln < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, horiz))
        self.box(key, mat, (a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0, (a[2] + b[2]) / 2.0,
                 ln + 60.0, width, thick, yaw, pitch)

    def text(self, label, words, lx, ly, lz, normal_deg, size, color):
        x, y = self.w(lx, ly)
        TEXT_Q.append((label, words, x, y, self.oz + lz, self.yaw + normal_deg, size, color))

    def aabb(self, lx0, lx1, ly0, ly1):
        pts = [self.w(a, b) for a in (lx0, lx1) for b in (ly0, ly1)]
        return min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)


def world_rod(b, key, mat, p, q, w):
    Frame(b, 0.0, 0.0, 0.0).rod(key, mat, p, q, w)


WHITE_TEXT = unreal.Color(r=244, g=246, b=250, a=255)


def spawn_texts():
    n = 0
    for label, words, x, y, z, yaw, size, color in TEXT_Q:
        try:
            a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                          unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
            c = a.text_render
            try:
                c.set_editor_property("text", words)
            except Exception:  # noqa: BLE001
                c.set_text(words)
            c.set_editor_property("world_size", float(size))
            c.set_editor_property("text_render_color", color)
            try:
                c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
                c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
            except Exception as e:  # noqa: BLE001
                log(f"  text alignment not set for {label}: {e}")
            a.set_actor_label(P + label)
            a.set_folder_path(FOLDER + "/Text")
            n += 1
        except Exception as e:  # noqa: BLE001
            log(f"text {label} not made: {e}")
    count("texts", n)


def spawn_lights():
    n = 0
    for label, x, y, z, inten, rad in LIGHT_Q:
        try:
            a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
            c = a.point_light_component
            c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
            c.set_editor_property("intensity", float(inten))
            c.set_editor_property("attenuation_radius", float(rad))
            c.set_editor_property("use_temperature", True)
            c.set_editor_property("temperature", 2700.0)
            c.set_editor_property("cast_shadows", False)
            a.set_actor_label(P + label)
            a.set_folder_path(FOLDER + "/Lights")
            n += 1
        except Exception as e:  # noqa: BLE001
            log(f"light {label} not made: {e}")
    count("lights", n)


# ------------------------------------------------------------------ materials
# key: (existing asset or None, fallback name, rgb, roughness, metallic, emissive)
MAT_SPEC = {
    "hull": ("/Game/Bay/M_Bay_Steel", "M_Ppsb2x_HullBlack", (0.05, 0.052, 0.055), 0.50, 0.35, 0.0),
    "wale": (None, "M_Ppsb2x_WaleGrey", (0.14, 0.145, 0.15), 0.55, 0.30, 0.0),
    "deck": ("/Game/Bay/MI_Bay_PaveLight", "M_Ppsb2x_DeckGrey", (0.38, 0.385, 0.39), 0.80, 0.0, 0.0),
    "trim": ("/Game/Bay/M_Bay_BoatWhite", "M_Ppsb2x_TrimWhite", (0.82, 0.81, 0.78), 0.50, 0.0, 0.0),
    "mast": (None, "M_Ppsb2x_MastDark", (0.16, 0.16, 0.165), 0.70, 0.10, 0.0),
    "canvas": (None, "M_Ppsb2x_Canvas", (0.80, 0.78, 0.72), 0.90, 0.0, 0.0),
    "rope": (None, "M_Ppsb2x_Rope", (0.55, 0.54, 0.51), 0.90, 0.0, 0.0),
    "brass": (None, "M_Ppsb2x_Brass", (0.55, 0.38, 0.12), 0.35, 0.90, 0.0),
    "iron": (None, "M_Ppsb2x_Iron", (0.09, 0.09, 0.10), 0.45, 0.85, 0.0),
    "glass": ("/Game/Bay/M_Bay_BoatGlass", "M_Ppsb2x_Glass", (0.02, 0.035, 0.06), 0.05, 0.30, 0.0),
    "window_lit": (None, "M_Ppsb2x_WindowLit", (1.0, 0.72, 0.38), 0.4, 0.0, 3.0),
    "bulb": (None, "M_Ppsb2x_Bulb", (1.0, 0.78, 0.5), 0.4, 0.0, 12.0),
    "wire": (None, "M_Ppsb2x_Wire", (0.02, 0.02, 0.02), 0.5, 0.0, 0.0),
    "led": (None, "M_Ppsb2x_WarmStrip", (1.0, 0.6, 0.28), 0.5, 0.0, 10.0),
    "bottle": (None, "M_Ppsb2x_Bottle", (0.06, 0.14, 0.10), 0.12, 0.0, 0.0),
    "liquid_amber": (None, "M_Ppsb2x_LiquidAmber", (0.85, 0.45, 0.10), 0.20, 0.0, 1.2),
    "gold": (None, "M_Ppsb2x_Gold", (0.95, 0.70, 0.20), 0.25, 0.80, 1.5),
    "flag": (None, "M_Ppsb2x_FlagBlack", (0.015, 0.015, 0.018), 0.85, 0.0, 0.0),
    "skull": (None, "M_Ppsb2x_SkullWhite", (0.88, 0.87, 0.83), 0.60, 0.0, 0.15),
    "cushion": (None, "M_Ppsb2x_Cushion", (0.55, 0.12, 0.10), 0.90, 0.0, 0.0),
    "sign": (None, "M_Ppsb2x_SignPanel", (0.03, 0.04, 0.06), 0.35, 0.2, 0.15),
    "nav_red": (None, "M_Ppsb2x_NavRed", (0.90, 0.05, 0.03), 0.4, 0.0, 6.0),
    "nav_grn": (None, "M_Ppsb2x_NavGreen", (0.03, 0.80, 0.10), 0.4, 0.0, 6.0),
}


def make_mat(name, rgb, rough, metal, emit):
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception:  # noqa: BLE001
        pass
    try:
        m.set_editor_property("two_sided", True)
    except Exception:  # noqa: BLE001
        pass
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
    M = {}
    reused = made = 0
    for key, (path, name, rgb, rough, metal, emit) in MAT_SPEC.items():
        mat = None
        if path and unreal.EditorAssetLibrary.does_asset_exist(path):
            mat = unreal.load_asset(path)
        if mat is None:
            if path:
                log(f"  material {key}: {path} missing, making {name}")
            mat = make_mat(name, rgb, rough, metal, emit)
            made += 1
        else:
            reused += 1
        M[key] = mat
    log(f"materials: {reused} reused from the bay kit, {made} made in {ASSETS}")
    return M


# ------------------------------------------------------------------ furniture
def bar_stool(f, M, lx, ly, z0):
    g = f.sub(lx, ly)
    g.cyl("stool_post", M["iron"], 0.0, 0.0, z0, z0 + 60.0, 4.0)
    g.cyl("stool_base", M["iron"], 0.0, 0.0, z0, z0 + 4.0, 20.0)
    g.cyl("stool_seat", M["mast"], 0.0, 0.0, z0 + 60.0, z0 + 68.0, 21.0)
    g.box("stool_footring", M["brass"], 0.0, 0.0, z0 + 20.0, 30.0, 30.0, 2.0)
    count("stools")


def bottle_row(f, M, lx, ly, lz, xs, seed):
    for i, bx in enumerate(xs):
        k = (i + seed) % 3
        mat = M["bottle"] if k == 0 else (M["liquid_amber"] if k == 1 else M["glass"])
        f.cyl("bar_bottle", mat, lx + bx, ly, lz, lz + 26.0, 4.5)
        count("bottles")


def lantern_post(f, M, lx, ly, h=290.0, z0=0.0):
    f.cyl("lantern_post", M["iron"], lx, ly, z0, z0 + h, 3.0)
    f.box("lantern_cap", M["iron"], lx, ly, z0 + h + 12.0, 22.0, 22.0, 3.0)
    f.box("lantern_glass", M["bulb"], lx, ly, z0 + h - 8.0, 14.0, 14.0, 18.0)
    f.box("lantern_base", M["iron"], lx, ly, z0 + h - 19.0, 18.0, 18.0, 3.0)
    count("lanterns")


def strand(b, M, f, a, b_, sag=60.0):
    """A festoon strand between two local points (lx, ly, lz): a sagging wire with warm bulbs."""
    ax, ay, az = a
    bx, bx_y, bz = b_[0], b_[1], b_[2]
    n = max(2, int(math.hypot(bx - ax, bx_y - ay) / 150.0))
    prev = None
    for i in range(n + 1):
        t = i / n
        px = ax + (bx - ax) * t
        py = ay + (bx_y - ay) * t
        pz = az + (bz - az) * t - sag * 4.0 * t * (1.0 - t)
        if prev is not None:
            f.rod("wire", M["wire"], prev, (px, py, pz), 1.2)
        if 0 < i < n and i % 2 == 0:
            f.ell("bulb", M["bulb"], px, py, pz - 8.0, 3.5, 3.5, 4.5)
            count("bulbs")
        prev = (px, py, pz)
    count("wires")


def barrel(f, M, lx, ly, z0=0.0, with_top=False):
    f.cyl("barrel", M["wale"], lx, ly, z0, z0 + 88.0, 30.0)
    f.cyl("barrel_hoop", M["iron"], lx, ly, z0 + 12.0, z0 + 16.0, 31.0)
    f.cyl("barrel_hoop", M["iron"], lx, ly, z0 + 72.0, z0 + 76.0, 31.0)
    f.cyl("barrel_lid", M["deck"], lx, ly, z0 + 88.0, z0 + 91.0, 28.0)
    if with_top:
        f.cyl("barrel_tabletop", M["deck"], lx, ly, z0 + 91.0, z0 + 95.0, 45.0)
    count("barrels")


def crate(f, M, lx, ly, z0, s=70.0):
    f.box("crate", M["deck"], lx, ly, z0 + s / 2.0, s, s, s)
    f.box("crate_band", M["iron"], lx, ly, z0 + s / 2.0, s + 2.0, s + 2.0, 6.0)
    count("crates")


def rope_coil(f, M, lx, ly, z0=0.0):
    for k in range(3):
        f.cyl("rope_coil", M["rope"], lx, ly, z0 + k * 9.0, z0 + k * 9.0 + 9.0, 26.0 - k * 3.0)
    count("coils")


# ------------------------------------------------------------------ hull and decks
def build_hull(f, M):
    # stepped hull: three narrowing slabs + angled bow wedges, floating with the waterline buried
    f.slab("hull_low", M["hull"], -2000.0, 2000.0, -500.0, 500.0, -280.0, -40.0)
    f.slab("hull_mid", M["hull"], -2200.0, 2200.0, -600.0, 600.0, -40.0, 140.0)
    f.slab("hull_up", M["hull"], -2350.0, 2250.0, -650.0, 650.0, 140.0, 300.0)
    for sy in (-1.0, 1.0):  # bow wedges tapering toward the stem
        g = f.sub(2250.0, sy * 380.0, yaw=sy * -28.0)
        g.box("hull_bow", M["hull"], 330.0, 0.0, 30.0, 760.0, 480.0, 320.0)
    f.slab("hull_stem", M["wale"], 2540.0, 2620.0, -40.0, 40.0, -20.0, 480.0)
    # white boot stripe just over the waterline + dark wale strake under the deck edge
    for sy in (-1.0, 1.0):
        f.box("hull_boot", M["trim"], 0.0, sy * 601.5, -70.0, 4400.0, 2.5, 12.0)
        f.box("hull_wale", M["wale"], 0.0, sy * 651.0, 250.0, 4700.0, 3.0, 40.0)
    f.box("transom", M["hull"], -2352.0, 0.0, 160.0, 6.0, 1200.0, 300.0)
    f.box("transom_trim", M["trim"], -2355.0, 0.0, 300.0, 3.0, 1210.0, 14.0)
    # gunports: black squares along both sides, every 300 cm
    for px in range(-1800, 1801, 300):
        for sy in (-1.0, 1.0):
            f.box("gunport", M["flag"], px, sy * 652.0, 200.0, 60.0, 2.5, 60.0)
    # main deck top at z 302 (2 cm proud of the hull top so the two never flicker)
    f.slab("main_deck", M["deck"], -2350.0, 2250.0, -620.0, 620.0, 280.0, 302.0)
    for px in range(-2300, 2251, 230):  # deck plank seams read as planks, not one slab
        f.box("deck_seam", M["wale"], px, 0.0, 302.5, 3.0, 1240.0, 1.0)
    count("hull_pieces", 12)


CANNON_LX = (-1500.0, -900.0, 900.0, 1500.0)


def build_bulwark(f, M):
    # bulwark with open gun gaps where the cannon barrels run out (298..430, cap 430..445),
    # plus a 240 cm boarding gate on the port side where the gangplank lands (lx 80..320)
    for sy in (-1.0, 1.0):
        edge = sy * 635.0
        segs = [(-2350.0, -1560.0), (-1440.0, -960.0), (-840.0, 840.0), (960.0, 1440.0), (1560.0, 2250.0)]
        if sy < 0.0:
            segs = [(-2350.0, -1560.0), (-1440.0, -960.0), (-840.0, 80.0), (320.0, 840.0),
                    (960.0, 1440.0), (1560.0, 2250.0)]
        for (x0, x1) in segs:
            f.slab("bulwark", M["hull"], x0, x1, min(edge, sy * 620.0), max(edge, sy * 620.0), 298.0, 430.0)
            f.slab("bulwark_cap", M["trim"], x0, x1, min(sy * 647.0, edge), max(sy * 647.0, edge), 430.0, 445.0)
        # rail posts + handrail where the bulwark runs (posts stand on the cap into the rail)
        for px in range(-2300, 2251, 200):
            if sy < 0.0 and 80.0 < px < 320.0:
                continue  # boarding gate
            f.box("rail_post", M["mast"], px, edge, 465.0, 5.0, 5.0, 80.0)
        if sy < 0.0:
            f.box("rail_top", M["trim"], -1135.0, edge, 505.0, 2430.0, 8.0, 6.0)
            f.box("rail_top", M["trim"], 1285.0, edge, 505.0, 1930.0, 8.0, 6.0)
        else:
            f.box("rail_top", M["trim"], -50.0, edge, 505.0, 4600.0, 8.0, 6.0)
    # stern rail across the transom
    f.slab("bulwark", M["hull"], -2365.0, -2335.0, -620.0, 620.0, 298.0, 430.0)
    f.slab("bulwark_cap", M["trim"], -2365.0, -2335.0, -620.0, 620.0, 430.0, 445.0)
    count("bulwark_pieces", 12)


def build_cannons(f, M):
    for px in CANNON_LX:
        for sy in (-1.0, 1.0):
            f.box("cannon_carriage", M["mast"], px, sy * 480.0, 332.0, 120.0, 70.0, 60.0)
            for wy in (445.0, 515.0):
                f.cyl("cannon_wheel", M["iron"], px, sy * wy, 302.0, 342.0, 20.0)
            g = f.sub(px, sy * 480.0)
            g.box("cannon_barrel", M["iron"], 0.0, sy * 190.0, 130.0, 40.0, 300.0, 40.0)
            g.box("cannon_muzzle", M["iron"], 0.0, sy * 345.0, 132.0, 52.0, 24.0, 52.0)
    count("cannons", 8)


# ------------------------------------------------------------------ raised decks, stairs, stern
def build_stern_decks(f, M):
    # quarterdeck aft (top z 540), poop deck above it (top z 780), forecastle forward (top z 500)
    f.slab("quarterdeck", M["deck"], -2350.0, -900.0, -600.0, 600.0, 520.0, 540.0)
    for px in range(-2320, -901, 230):
        f.box("deck_seam", M["wale"], px, 0.0, 540.5, 3.0, 1200.0, 1.0)
    f.slab("quarter_front", M["hull"], -920.0, -900.0, -600.0, 600.0, 300.0, 540.0)
    f.slab("poopdeck", M["deck"], -2350.0, -1500.0, -560.0, 560.0, 760.0, 780.0)
    f.slab("poop_front", M["hull"], -1520.0, -1500.0, -560.0, 560.0, 540.0, 780.0)
    f.slab("forecastle", M["deck"], 1400.0, 2250.0, -600.0, 600.0, 480.0, 500.0)
    f.slab("forecastle_front", M["hull"], 1400.0, 1420.0, -600.0, 600.0, 300.0, 500.0)
    # rails round the raised decks
    for (x0, x1, y0, y1, z) in ((-2350.0, -900.0, -600.0, 600.0, 540.0),
                                (-2350.0, -1500.0, -560.0, 560.0, 780.0),
                                (1400.0, 2250.0, -600.0, 600.0, 500.0)):
        for px in range(int(x0), int(x1) + 1, 200):
            for py in (y0, y1):
                f.box("deck_post", M["mast"], px, py, z + 50.0, 5.0, 5.0, 100.0)
        for py in (y0, y1):
            f.box("deck_rail", M["trim"], (x0 + x1) / 2.0, py, z + 100.0, abs(x1 - x0), 6.0, 6.0)
    f.box("deck_rail", M["trim"], -2350.0, 0.0, 640.0, 6.0, 1200.0, 6.0)
    f.box("deck_rail", M["trim"], -2350.0, 0.0, 880.0, 6.0, 1120.0, 6.0)
    for py in range(-600, 601, 200):
        f.box("deck_post", M["mast"], -2350.0, py, 590.0, 5.0, 5.0, 100.0)
    for py in range(-560, 561, 200):
        f.box("deck_post", M["mast"], -2350.0, py, 830.0, 5.0, 5.0, 100.0)
    count("raised_decks", 3)


def build_stairs(f, M):
    # (low_lx, high_lx, base_z, rise): each flight climbs from low_lx to high_lx, top
    # step flush with the deck wall it lands on. Decks: main 302, quarter 540, poop 780,
    # forecastle 500.
    for (lo, hi, base, rise, width) in ((-675.0, -900.0, 302.0, 59.5, 220.0),
                                        (-1275.0, -1500.0, 540.0, 60.0, 200.0),
                                        (1175.0, 1400.0, 302.0, 49.5, 220.0)):
        for i in range(4):
            last = (i == 3)
            w = 75.0 if last else 50.0
            cx = hi + math.copysign(w / 2.0, lo - hi) if last else lo + (hi - lo) * (i + 0.5) / 4.0
            top = base + rise * (i + 1)
            f.box("stair", M["deck"], cx, 0.0, top - rise / 2.0, w, width, rise)
        for sy in (-width / 2.0, width / 2.0):
            for i in range(4):
                px = lo + (hi - lo) * (i + 0.5) / 4.0
                f.box("stair_post", M["mast"], px, sy, base + rise * (i + 1) + 30.0, 4.0, 4.0, 80.0)
            f.rod("stair_rail", M["trim"], (lo, sy, base + 100.0), (hi, sy, base + rise * 4.0 + 60.0), 4.0)
    count("stairs", 3)


def build_stern(f, M):
    # stern gallery wall between the quarterdeck and the poop, carrying lit windows + name,
    # and a lower stern wall closing the gap under the quarterdeck overhang
    f.slab("stern_lower", M["hull"], -2354.0, -2334.0, -600.0, 600.0, 300.0, 520.0)
    f.slab("stern_gallery", M["hull"], -2355.0, -2320.0, -562.0, 562.0, 519.0, 780.0)
    for wy in (-360.0, -180.0, 0.0, 180.0, 360.0):
        f.box("stern_window", M["window_lit"], -2356.0, wy, 660.0, 3.0, 110.0, 90.0)
        f.box("stern_mullion", M["hull"], -2357.0, wy, 660.0, 2.0, 8.0, 90.0)
    f.box("stern_nameboard", M["flag"], -2357.0, 0.0, 570.0, 3.0, 700.0, 60.0)
    f.box("stern_gilt", M["brass"], -2356.5, 0.0, 537.0, 2.0, 700.0, 4.0)
    f.text("stern_name", SHIP_NAME, -2360.0, 0.0, 570.0, 180.0, 30.0, WHITE_TEXT)
    for wy in (-560.0, 560.0):
        f.box("stern_lantern_arm", M["iron"], -2380.0, wy, 760.0, 60.0, 5.0, 5.0)
        f.box("stern_lantern", M["bulb"], -2410.0, wy, 730.0, 20.0, 20.0, 30.0)
        f.box("stern_lantern_cap", M["iron"], -2410.0, wy, 748.0, 26.0, 26.0, 5.0)
    # helm wheel on the quarterdeck facing aft
    f.box("wheel_pedestal", M["mast"], -2100.0, 0.0, 580.0, 30.0, 30.0, 80.0)
    for k in range(8):
        a = math.radians(k * 22.5)
        f.box("wheel_rim", M["mast"], -2118.0, math.cos(a) * 55.0, 675.0 + math.sin(a) * 55.0,
              8.0, 30.0, 8.0, roll=math.degrees(a))
    f.rod("wheel_spoke", M["mast"], (-2118.0, -70.0, 680.0), (-2118.0, 70.0, 680.0), 4.0)
    f.rod("wheel_spoke", M["mast"], (-2118.0, 0.0, 610.0), (-2118.0, 0.0, 750.0), 4.0)
    f.cyl("wheel_hub", M["brass"], -2118.0, 0.0, 660.0, 700.0, 10.0)
    # capstan + hatches + anchor windlass on the main deck
    f.cyl("capstan", M["mast"], 300.0, 0.0, 296.0, 400.0, 45.0)
    f.cyl("capstan_head", M["mast"], 300.0, 0.0, 400.0, 420.0, 60.0)
    for k in range(6):
        a = math.radians(k * 30.0)
        f.rod("capstan_bar", M["mast"], (300.0 + math.cos(a) * 30.0, math.sin(a) * 30.0, 395.0),
              (300.0 + math.cos(a) * 120.0, math.sin(a) * 120.0, 395.0), 5.0)
    for hx in (-400.0, 700.0):
        f.box("hatch_coaming", M["hull"], hx, -150.0, 332.0, 200.0, 130.0, 60.0)
        f.box("hatch_grate", M["mast"], hx, -150.0, 364.0, 180.0, 110.0, 6.0)
    count("stern_pieces", 10)


# ------------------------------------------------------------------ masts, sails, rigging, flag
MASTS = (
    # (name, lx, base_z, top_z, radius)
    ("fore", 1500.0, 500.0, 2600.0, 26.0),
    ("main", 0.0, 300.0, 3000.0, 30.0),
    ("mizzen", -1500.0, 540.0, 2300.0, 22.0),
)
YARDS = (
    # (mast_lx, z, half_length)
    (1500.0, 2200.0, 750.0),
    (1500.0, 1700.0, 600.0),
    (0.0, 2600.0, 850.0),
    (0.0, 2000.0, 700.0),
    (-1500.0, 1950.0, 550.0),
)
FULL_SAILS = (
    # (mast_lx, yard_z, half_width, drop): a full square sail hung under a yard
    (1500.0, 2200.0, 640.0, 700.0),
    (0.0, 2000.0, 600.0, 640.0),
)


def build_masts(f, M):
    for _name, lx, base, top, r in MASTS:
        f.cyl("mast", M["mast"], lx, 0.0, base - 60.0, top, r)
        f.cyl("mast_top", M["mast"], lx, 0.0, top, top + 40.0, r * 0.5)
        f.box("mast_cap", M["brass"], lx, 0.0, top + 42.0, 12.0, 12.0, 10.0)
        f.cyl("mast_band", M["iron"], lx, 0.0, base + 200.0, base + 215.0, r + 2.0)
    # crow's nest on the mainmast
    f.cyl("crows_nest", M["mast"], 0.0, 0.0, 2050.0, 2130.0, 90.0)
    f.cyl("crows_floor", M["deck"], 0.0, 0.0, 2130.0, 2136.0, 88.0)
    f.box("crows_rim", M["mast"], 0.0, 0.0, 2160.0, 190.0, 12.0, 40.0)
    f.box("crows_rim", M["mast"], 0.0, 0.0, 2160.0, 12.0, 190.0, 40.0)
    # yards (furled canvas rolls are slung under them in build_sails)
    for (lx, z, hl) in YARDS:
        f.box("yard", M["mast"], lx, 0.0, z, 24.0, hl * 2.0, 24.0)
        f.box("yard_iron", M["iron"], lx, 0.0, z, 30.0, 14.0, 30.0)
    count("masts", 3)


def build_sails(f, M):
    # furled canvas rolls under each yard, except the two yards carrying full sails
    full_yards = {(lx, yz) for (lx, yz, _hw, _drop) in FULL_SAILS}
    for (lx, z, hl) in YARDS:
        if (lx, z) in full_yards:
            continue
        f.box("furled_sail", M["canvas"], lx, 0.0, z - 45.0, 50.0, hl * 2.0 - 40.0, 55.0)
        for bx in (-hl + 120.0, 0.0, hl - 120.0):
            f.box("sail_tie", M["rope"], lx, bx, z - 45.0, 56.0, 10.0, 61.0)
    # two full square sails, bellied slightly with three overlapping cloths each
    for (lx, yz, hw, drop) in FULL_SAILS:
        f.box("sail_cloth", M["canvas"], lx - 14.0, 0.0, yz - drop / 2.0, 6.0, hw * 2.0, drop)
        f.box("sail_cloth", M["canvas"], lx + 2.0, 0.0, yz - drop / 2.0, 6.0, hw * 2.0 - 60.0, drop - 20.0)
        f.box("sail_foot", M["mast"], lx, 0.0, yz - drop - 8.0, 18.0, hw * 2.0, 18.0)
    # bowsprit jutting forward and up from the bow
    f.rod("bowsprit", M["mast"], (2250.0, 0.0, 450.0), (3050.0, 0.0, 700.0), 34.0)
    f.rod("bowsprit_tip", M["mast"], (3050.0, 0.0, 700.0), (3600.0, 0.0, 860.0), 20.0)
    f.box("bowsprit_cap", M["brass"], 3600.0, 0.0, 860.0, 22.0, 22.0, 22.0)
    count("sails", 2)


def build_rigging(f, M):
    # shrouds: two rods per side from each mast band down to the rails
    for (_name, lx, base, top, _r) in MASTS:
        band = base + 350.0
        for sy in (-1.0, 1.0):
            f.rod("shroud", M["rope"], (lx, 0.0, top - 150.0), (lx + 120.0, sy * 632.0, 505.0), 4.0)
            f.rod("shroud", M["rope"], (lx, 0.0, band), (lx - 150.0, sy * 632.0, 505.0), 4.0)
    # stays along the ship: bowsprit tip -> fore top -> main top -> mizzen top -> stern
    f.rod("stay", M["rope"], (3600.0, 0.0, 860.0), (1500.0, 0.0, 2580.0), 5.0)
    f.rod("stay", M["rope"], (1500.0, 0.0, 2400.0), (0.0, 0.0, 2980.0), 5.0)
    f.rod("stay", M["rope"], (0.0, 0.0, 2800.0), (-1500.0, 0.0, 2280.0), 5.0)
    f.rod("stay", M["rope"], (-1500.0, 0.0, 2100.0), (-2350.0, 0.0, 900.0), 5.0)
    # lifts from yard tips up to the mast tops
    for (lx, z, hl) in YARDS:
        top = 2600.0 if lx > 1000.0 else (3000.0 if abs(lx) < 1000.0 else 2300.0)
        for sy in (-1.0, 1.0):
            f.rod("lift", M["rope"], (lx, sy * hl, z), (lx, 0.0, top - 100.0), 3.0)
    # anchor: ring + shank + arms hung at the bow starboard side + chain to the hawse
    f.cyl("anchor_ring", M["iron"], 2050.0, 640.0, 420.0, 470.0, 14.0)
    f.box("anchor_shank", M["iron"], 2050.0, 655.0, 300.0, 16.0, 16.0, 180.0)
    f.box("anchor_arm", M["iron"], 2050.0, 655.0, 220.0, 16.0, 130.0, 16.0)
    f.rod("anchor_chain", M["iron"], (2050.0, 640.0, 420.0), (1900.0, 600.0, 320.0), 5.0)
    count("rigging_rods", 30)


def build_flag(f, M):
    # pirate flag at the mainmast truck: black panel, white skull + crossbones, both faces
    f.box("flag_panel", M["flag"], -30.0, 120.0, 2850.0, 6.0, 320.0, 200.0)
    for sy in (117.0, 123.0):
        f.ell("skull", M["skull"], -30.0, sy, 2870.0, 42.0, 4.0, 46.0)
        f.box("skull_jaw", M["skull"], -30.0, sy, 2828.0, 40.0, 4.0, 22.0)
        f.box("bone", M["skull"], -30.0, sy, 2790.0, 4.0, 150.0, 12.0, roll=28.0)
        f.box("bone", M["skull"], -30.0, sy, 2790.0, 4.0, 150.0, 12.0, roll=-28.0)
    # anchor riding light at the main truck + red/green side lights at the bow rails
    f.box("anchor_light", M["bulb"], 0.0, 0.0, 3060.0, 14.0, 14.0, 18.0)
    f.box("navlite_red", M["nav_red"], 2100.0, 620.0, 515.0, 12.0, 12.0, 14.0)
    f.box("navlite_grn", M["nav_grn"], 2100.0, -620.0, 515.0, 12.0, 12.0, 14.0)
    count("flags", 1)


# ------------------------------------------------------------------ the aboard bar
def build_bar(f, M):
    # bar on the starboard side of the main deck: counter, back bar with lit bottles,
    # stools, a canvas canopy with pendants and a blade sign facing the gangway
    f.box("bar_counter", M["mast"], -595.0, 350.0, 356.0, 210.0, 55.0, 108.0)
    f.box("bar_counter_top", M["deck"], -595.0, 350.0, 412.0, 230.0, 71.0, 5.0)
    f.box("bar_footrail", M["brass"], -595.0, 321.0, 327.0, 190.0, 3.0, 3.0)
    for lx in (-670.0, -595.0, -520.0):
        f.box("bar_footbracket", M["iron"], lx, 321.0, 313.5, 2.0, 2.0, 27.0)
    f.box("bar_led", M["led"], -595.0, 322.8, 406.0, 210.0, 1.6, 1.8)
    for lx in (-685.0, -640.0, -595.0, -550.0, -505.0):
        f.box("bar_reveal", M["iron"], lx, 322.6, 356.0, 3.0, 1.6, 96.0)
    f.box("bar_backcab", M["mast"], -595.0, 525.0, 354.0, 210.0, 50.0, 104.0)
    f.box("bar_backtop", M["deck"], -595.0, 525.0, 406.0, 220.0, 60.0, 3.5)
    for sx in (-695.0, -495.0):
        f.box("bar_shelfpost", M["iron"], sx, 538.0, 460.0, 5.0, 5.0, 112.0)
    for z in (440.0, 482.0):
        f.slab("bar_shelf", M["mast"], -698.0, -492.0, 526.0, 550.0, z, z + 3.0)
    f.box("glass_mirror", M["glass"], -595.0, 552.0, 462.0, 208.0, 1.4, 118.0)
    bottle_row(f, M, -595.0, 538.0, 443.0, [float(v) for v in range(-95, 96, 24)], 1)
    bottle_row(f, M, -595.0, 538.0, 485.0, [float(v) for v in range(-95, 96, 24)], 2)
    for lx in (-670.0, -620.0, -570.0, -520.0):
        bar_stool(f, M, lx, 250.0, 302.0)
    # canopy over the bar: four posts, a canvas top, a scalloped valance, pendants
    for px in (-710.0, -480.0):
        for py in (270.0, 560.0):
            f.box("bar_post", M["trim"], px, py, 444.0, 8.0, 8.0, 288.0)
    f.box("bar_canopy", M["canvas"], -595.0, 415.0, 588.0, 270.0, 340.0, 8.0)
    for i in range(9):
        f.box("bar_valance", M["canvas"], -715.0 + i * 30.0, 252.0, 560.0, 24.0, 3.0, 30.0)
    f.box("bar_beam_led", M["led"], -595.0, 274.0, 574.0, 240.0, 1.6, 2.0)
    for lx in (-670.0, -595.0, -520.0):
        f.rod("bar_pendant_wire", M["flag"], (lx, 415.0, 584.0), (lx, 415.0, 528.0), 1.2)
        f.ell("bulb_pendant", M["bulb"], lx, 415.0, 520.0, 7.0, 7.0, 8.0)
    # blade sign on the canopy facing the boarding gate
    f.box("bar_sign", M["sign"], -595.0, 240.0, 540.0, 200.0, 4.0, 56.0)
    f.box("bar_sign_led", M["led"], -595.0, 237.5, 511.5, 190.0, 1.0, 1.6)
    for lx in (-670.0, -520.0):
        f.box("bar_sign_hanger", M["iron"], lx, 240.0, 579.0, 2.0, 2.0, 11.0)
    f.text("bar_blade", SHIP_NAME, -595.0, 237.0, 540.0, -90.0, 15.0, WHITE_TEXT)
    count("bars", 1)


def build_deck_lounge(f, M):
    # barrel tables with stools port side, crates and coils, treasure chest by the stern
    for (lx, ly) in ((-200.0, -350.0), (200.0, -350.0)):
        barrel(f, M, lx, ly, z0=302.0, with_top=True)
        bar_stool(f, M, lx - 75.0, ly, 302.0)
        bar_stool(f, M, lx + 75.0, ly, 302.0)
    barrel(f, M, -1100.0, 300.0, z0=302.0)
    barrel(f, M, -1100.0, 380.0, z0=302.0)
    crate(f, M, 1050.0, 400.0, 302.0)
    crate(f, M, 1050.0, 400.0, 372.0, s=55.0)
    crate(f, M, -1250.0, -350.0, 302.0, s=60.0)
    rope_coil(f, M, 1200.0, -300.0, z0=302.0)
    rope_coil(f, M, -200.0, 450.0, z0=302.0)
    # treasure chest on the quarterdeck: dark chest, brass bands, gold inside, gold pile
    g = f.sub(-1900.0, 300.0, dz=540.0)
    g.box("chest", M["mast"], 0.0, 0.0, 35.0, 120.0, 70.0, 70.0)
    g.box("chest_lid", M["mast"], 0.0, -5.0, 82.0, 120.0, 70.0, 26.0, pitch=-18.0)
    for bx in (-40.0, 40.0):
        g.box("chest_band", M["brass"], bx, 0.0, 40.0, 10.0, 74.0, 78.0)
    g.box("chest_gold", M["gold"], 0.0, 0.0, 72.0, 100.0, 55.0, 8.0)
    g.ell("gold_pile", M["gold"], 90.0, 0.0, 8.0, 35.0, 30.0, 12.0)
    for i in range(5):
        g.cyl("gold_coin", M["gold"], -80.0 + i * 12.0, 55.0, 0.0, 4.0, 6.0)
    count("lounge_sets", 2)
    # lantern posts fore and aft + festoon strands along both rails
    lantern_post(f, M, 1800.0, -400.0, z0=302.0)
    lantern_post(f, M, 1800.0, 400.0, z0=302.0)
    lantern_post(f, M, -1050.0, -450.0, z0=302.0)
    lantern_post(f, M, -1050.0, 450.0, z0=302.0)
    strand(None, M, f, (1800.0, -400.0, 584.0), (1800.0, 400.0, 584.0))
    strand(None, M, f, (-1050.0, -450.0, 584.0), (-1050.0, 450.0, 584.0))
    strand(None, M, f, (1800.0, -400.0, 584.0), (-1050.0, -450.0, 584.0))
    strand(None, M, f, (1800.0, 400.0, 584.0), (-1050.0, 450.0, 584.0))


def build_dock_and_mooring(f, M, b):
    # floating dock alongside the port side with piles, cleats and lamps. The dock
    # sub-frame sits at the water surface (oz = WZ), so its slab heights are relative.
    g = f.sub(200.0, -1150.0)
    g.slab("dock_float", M["hull"], -1000.0, 1000.0, -200.0, 200.0, -120.0, 55.0)
    g.slab("dock_deck", M["deck"], -1000.0, 1000.0, -200.0, 200.0, 55.0, 75.0)
    g.slab("dock_edge", M["led"], -1000.0, 1000.0, -202.0, -198.0, 71.0, 74.0)
    for px in (-900.0, 0.0, 900.0):
        for py in (-180.0, 180.0):
            gx, gy = g.w(px, py)
            b.cyl("moor_pile", M["hull"], gx, gy, WZ - 200.0, WZ + 175.0, 18.0)
            b.cyl("moor_cap", M["iron"], gx, gy, WZ + 175.0, WZ + 183.0, 21.0)
    for px in (-700.0, 700.0):
        g.box("dock_cleat", M["iron"], px, 0.0, 78.0, 24.0, 8.0, 8.0)
        g.box("dock_lamp", M["bulb"], px, 150.0, 140.0, 12.0, 12.0, 16.0)
        g.cyl("dock_lamp_post", M["iron"], px, 150.0, 75.0, 132.0, 2.5)
    # gangplank from the dock up through the gate in the port bulwark to the main deck
    f.plank("gang_plank", M["deck"], (800.0, -950.0, 79.0), (200.0, -620.0, 304.0), 120.0, 8.0)
    for t in (0.25, 0.75):
        px = 800.0 + (200.0 - 800.0) * t
        py = -950.0 + (-620.0 + 950.0) * t
        pz = 79.0 + (304.0 - 79.0) * t
        f.box("gang_post", M["mast"], px - 55.0, py, pz + 45.0, 4.0, 4.0, 90.0)
        f.box("gang_post", M["mast"], px + 55.0, py, pz + 45.0, 4.0, 4.0, 90.0)
    f.rod("gang_rail", M["trim"], (800.0, -1005.0, 170.0), (200.0, -675.0, 395.0), 4.0)
    f.rod("gang_rail", M["trim"], (800.0, -895.0, 170.0), (200.0, -565.0, 395.0), 4.0)
    # mooring: four steel piles off the bow and quarters, rope lines to deck bollards
    # (the stern pair lands on the quarterdeck top, out from under its overhang)
    for (px, py) in ((2700.0, 900.0), (2700.0, -900.0), (-2700.0, 900.0), (-2700.0, -900.0)):
        wx, wy = f.w(px, py)
        b.cyl("ship_pile", M["hull"], wx, wy, WZ - 200.0, WZ + 180.0, 18.0)
        b.cyl("ship_pile_cap", M["iron"], wx, wy, WZ + 180.0, WZ + 188.0, 21.0)
        ex, ey = f.w(px * 0.80, py * 0.60)
        bz, rope_z = (302.0, 330.0) if px > 0.0 else (542.0, 570.0)
        b.cyl("ship_bollard", M["hull"], ex, ey, bz, bz + 26.0, 7.0)
        b.cyl("ship_bollard_cap", M["iron"], ex, ey, bz + 26.0, bz + 30.0, 8.5)
        world_rod(b, "rope", M["rope"], (wx, wy, WZ + 170.0), (ex, ey, rope_z), 4.0)


# ------------------------------------------------------------------ siting
def on_water(x, y):
    return any(r[0] <= x <= r[1] and r[2] <= y <= r[3] for r in WATER_RECTS)


def in_shipping_lane(x, y):
    if math.hypot(x, y) < R0:
        return False
    d = abs((math.degrees(math.atan2(y, x)) - HC + 180.0) % 360.0 - 180.0)
    return d <= HW + HF


def rects_overlap(a, b):
    return a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]


def site_ok(f, cx, cy):
    """Every field corner and the centre must be bay water, out of the marina/port
    boxes and the ship-channel lane. Returns an (x0, x1, y0, y1) box or None."""
    pts = [f.w(lx, ly) for lx in (FIELD[0], FIELD[1], (FIELD[0] + FIELD[1]) / 2.0)
           for ly in (FIELD[2], FIELD[3], (FIELD[2] + FIELD[3]) / 2.0)]
    for (px, py) in pts:
        if not on_water(px, py):
            return None
        if in_shipping_lane(px, py):
            return None
    x0, x1, y0, y1 = f.aabb(FIELD[0], FIELD[1], FIELD[2], FIELD[3])
    if rects_overlap((x0, x1, y0, y1), MARINA_EXCL):
        return None
    if rects_overlap((x0, x1, y0, y1), PORT_EXCL):
        return None
    return (x0, x1, y0, y1)


# ------------------------------------------------------------------ assembly
def build_ship(b, M, clear, cx, cy, yaw):
    """The whole pirate ship at (cx, cy, yaw). Returns True when built."""
    f = Frame(b, cx, cy, WZ, yaw)
    box = site_ok(f, cx, cy)
    what = f"pirate ship at ({cx:.0f},{cy:.0f})"
    if box is None:
        log(f"skip {what}: outside bay water, in the ship-channel lane or overlapping "
            f"the marina/port keep-outs")
        return False
    x0, x1, y0, y1 = box
    if not clear.is_clear(x0, x1, y0, y1, WZ - 300.0, WZ + 3200.0, margin=MARGIN, what=what):
        return False

    build_hull(f, M)
    build_bulwark(f, M)
    build_cannons(f, M)
    build_stern_decks(f, M)
    build_stairs(f, M)
    build_stern(f, M)
    build_masts(f, M)
    build_sails(f, M)
    build_rigging(f, M)
    build_flag(f, M)
    build_bar(f, M)
    build_deck_lounge(f, M)
    build_dock_and_mooring(f, M, b)

    wx, wy = f.w(-595.0, 415.0)
    LIGHT_Q.append(("bar", wx, wy, WZ + 560.0, 900.0, 1600.0))
    wx, wy = f.w(-1900.0, 0.0)
    LIGHT_Q.append(("quarterdeck", wx, wy, WZ + 900.0, 700.0, 1400.0))
    wx, wy = f.w(1800.0, 0.0)
    LIGHT_Q.append(("foredeck", wx, wy, WZ + 620.0, 500.0, 1100.0))

    clear.claim(x0, x1, y0, y1, WZ - 300.0, WZ + 3200.0)
    count("ships")
    log(f"{SHIP_NAME}: built at ({cx:.0f},{cy:.0f}) yaw {yaw}, main deck top {WZ + 302.0:.0f}")
    return True


def clear_old():
    mine = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in mine:
        ea.destroy_actor(a)
    return len(mine)


def main():
    n_old = clear_old()
    log(f"destroyed {n_old} {P}* actors (earlier run)")
    M = build_materials()
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    b = Batch()
    made = 0
    for cx, cy, yaw in SITES:
        if made >= 1:
            break
        if build_ship(b, M, clear, cx, cy, yaw):
            made += 1
    b.flush()
    spawn_texts()
    spawn_lights()
    log(f"made {made} pirate ship; skipped {len(SITES) - made} blocked sites")
    for k in sorted(STAT):
        log(f"stat {k}: {STAT[k]}")


try:
    _base = os.path.splitext(__file__)[0]
except NameError:
    _base = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),
                         "Scripts", "par_pirate_ship_bar")

try:
    main()
except Exception:  # noqa: BLE001
    L.append("ERROR:\n" + traceback.format_exc())
    print("[ppsb2x] ERROR\n" + traceback.format_exc())
    raise
finally:
    with open(_base + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
