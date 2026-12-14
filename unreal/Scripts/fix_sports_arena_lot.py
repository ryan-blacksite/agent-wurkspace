"""Job 1149 `fix_sports_arena_lot`: plant and soften the arena surface car park (add-only).

SWARM.md row 1149, word for word:
"Where: the surface car park beside the arena, about x -97000..-90000, y -86000..-80000.
Wrong: a bare asphalt field with white blotches, open to the street.
Do: hide and soften it add-only: tree rows between the bays, shade canopies over the middle
rows, a hedge and low wall on the street edges, and a fan plaza on the arena side with food
trucks, beer-garden tables and string lights.
Done: from (-86000, -84000, 3500) looking yaw 222 the lot reads as a planted car park with a
fan plaza. Add-only, own prefix (RULES.md): never delete, move, hide or edit another job's
actors or materials; check each spot with `city_clear` and stand pieces on `clear.ground()`."
Label prefix `fsalx_`, folder `City/Fix/Sports/ArenaLot`.

What it builds (engine shapes + new materials in /Game/City/Fix/Sports/ArenaLot only; nothing
else is touched, moved, hidden or re-materialled, and the only actors destroyed at the start
are this job's own `fsalx_` ones, so a re-run rebuilds the same lot):

- Street edges: a low stone wall with a pale cap and a layered clipped hedge just inside it,
  in 6 m segments all round the lot (120 cm inside the lot line), with gaps at the east entry
  (the camera side, y -84700..-83300) and a south street gap (x -95000..-93600). A segment
  that city_clear finds blocked (a lamp, a parked car over the line) is skipped and logged,
  never forced.
- Parking field (east/centre): three planted tree islands running east-west between the bay
  bands (soil strip, pale kerbs, shrubs, and a layered shade tree every 9 m: flared tapered
  trunk, limbs, two-tone crown blobs), fresh white stall lines in the two middle bands and
  two direction arrows down the entry aisle, and three slatted shade canopies (steel posts,
  frame beams, cream slats with warm bulbs under) over the middle rows.
- Fan plaza (west end, the arena side, in the Done view's line of sight): a paver pad with a
  kerb ring, three food trucks facing east over the tables (box body, cab with glass, wheels
  with rims, lit service hatch with counter, striped awning on poles, menu board, lit invented
  name: GoalMouth Grill, Overtime Bites, Away End Kitchen), five long beer-garden tables with
  benches, mugs and candles, string lights on six dark poles round and across the court,
  barrels, planters, two benches, four corner shade trees and a lit "FAN PLAZA" pylon.
- Entry dressing: two banded bollards at the east gap and two lamp posts in the field.

Method (RULES.md city build-out rules): one `city_clear.Clearance(own_prefix="fsalx_")` after
clearing only its own actors; every piece (or segment/group) is checked with `is_clear` and
stands on `clear.ground(x, y)` samples, never a guessed height; built spots are `claim`ed so
this run's own later pieces do not land on them. Ground that is missing or implausible in the
lot, or that slopes more than 180 cm under one piece, skips that piece and logs why. Repeated
parts are instanced (one ISM actor per part/material); point lights cast no shadows. Painting
is surface-only and never claimed, so a canopy post may stand over a stall line.

Run in the live editor (PC session only):
    py "Scripts/fix_sports_arena_lot.py"
Log: fix_sports_arena_lot.txt next to this script.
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

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "fsalx_"
FOLDER = "City/Fix/Sports/ArenaLot"
ASSETS = "/Game/" + FOLDER
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
SEED = 1149

# ------------------------------------------------------------------ where (world cm, z up)
LOT_X0, LOT_X1 = -97000.0, -90000.0
LOT_Y0, LOT_Y1 = -86000.0, -80000.0
EDGE = 120.0                                   # wall/hedge line sits this far inside the lot
EX0, EX1 = LOT_X0 + EDGE, LOT_X1 - EDGE
EY0, EY1 = LOT_Y0 + EDGE, LOT_Y1 - EDGE
WALL_OFF = (0.0, 30.0)                         # inward offsets from the edge line
HEDGE_OFF = (105.0, 185.0)
EAST_GAP = (-84700.0, -83300.0)                # entry gap in the east wall+hedge (along y)
SOUTH_GAP = (-95000.0, -93600.0)               # street gap in the south wall+hedge (along x)
SEG = 600.0                                    # perimeter segment length

PLAZA_X0, PLAZA_X1 = -96600.0, -94400.0        # fan plaza pad (west end; clear of the west hedge)
PLAZA_Y0, PLAZA_Y1 = -85600.0, -80400.0
ISLAND_Y = (-85000.0, -83300.0, -81600.0)      # planted tree islands, east-west
ISLAND_X0, ISLAND_X1 = -94100.0, -90500.0
ISLAND_SEG = 900.0
STALL_BANDS = ((-84840.0, -83460.0), (-83140.0, -81760.0))   # middle bands (between islands)
GROUND_TOP = 2500.0                            # traces start here (well above street ground)
GZ_OK = (-7000.0, 1500.0)                      # plausible ground window in this lot
SLOPE_MAX = 180.0                              # most ground may vary under one piece

L = []
COUNT = {}
M = {}
CLEAR = None
RNG = random.Random(SEED)


def log(msg):
    L.append(str(msg))
    print("fix_sports_arena_lot: " + str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def frange(a, b, step):
    out = []
    v = a
    while v < b - 1e-6:
        out.append(v)
        v += step
    return out


def xform(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=1.0, sz=1.0):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


# ------------------------------------------------------------------ instancing
_sds = [None]
_flagged = set()


def ism_actor(label, sm, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh with one material."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    if sm is None:
        raise RuntimeError("mesh for %s did not load" % label)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)            # first, so a later failure still leaves an fsalx_ actor
    a.set_folder_path(FOLDER)
    if _sds[0] is None:
        _sds[0] = unreal.get_editor_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,
                                                            new_class=unreal.InstancedStaticMeshComponent,
                                                            blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    comp.set_material(0, mat)
    try:
        comp.set_editor_property("cast_shadow", bool(shadow))
    except Exception:  # noqa: BLE001
        pass
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM
    base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
    if base is not None and base.get_path_name() not in _flagged:
        _flagged.add(base.get_path_name())
        try:  # flag ISM use on the base material, or Map Check warns it is missing
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log("  note: ISM usage not flagged on %s: %s" % (base.get_name(), e))
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


NO_SHADOW = ("bulb", "lit_warm", "sign_lit", "red_lamp")


class Batch:
    """Queues instances by (part label, mesh, material key); flush makes one ISM actor per queue,
    then spawns the queued signs and shadowless lights."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk not in M:
            raise KeyError("material key %r is not in M" % mk)
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        """A box centred at x, y, z, sized sx (along its yawed x) by sy by sz."""
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A cylinder centred on x, y, z; its axis is local z before yaw/pitch/roll."""
        if min(r, length) < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def text(self, label, txt, x, y, z, yaw, size, rgb=(255, 255, 255)):
        self.texts.append((label, txt, x, y, z, yaw, size,
                           unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255)))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor("%s_%s_%s" % (label, mk, mesh.rsplit("/", 1)[-1]), mesh, M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            _text_now(*t)
        for li in self.lights:
            _light_now(*li)
        log("instanced %d pieces in %d actors; %d signs; %d lights" % (n, len(self.q), len(self.texts), len(self.lights)))
        bump("instances", n)
        bump("ism_actors", len(self.q))
        self.q, self.texts, self.lights = {}, [], []


B = Batch()


def _text_now(label, txt, x, y, z, yaw, size, color):
    """A TextRender sign (its own actor). yaw 0 reads from +x, -90 from -y, 90 from +y."""
    try:
        a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                      unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
        c = a.text_render
        try:
            c.set_editor_property("text", txt)
        except Exception:  # noqa: BLE001
            c.set_text(txt)
        c.set_editor_property("world_size", float(size))
        c.set_editor_property("text_render_color", color)
        try:
            c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
            c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
        except Exception as e:  # noqa: BLE001
            log("  text alignment not set for %s: %s" % (label, e))
        a.set_actor_label(P + label)
        a.set_folder_path(FOLDER + "/Signs")
        bump("signs")
    except Exception as e:  # noqa: BLE001
        log("text %s not made: %s" % (label, e))


def _light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    try:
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
    except Exception as e:  # noqa: BLE001
        log("light %s not made: %s" % (label, e))


class Frame:
    """A local frame: lx forward, ly left, z up from oz. Parts take z0..z1 (bottom and top)."""

    def __init__(self, ox, oy, oz, yaw=0.0):
        self.ox, self.oy, self.oz, self.yaw = ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        B.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        B.box(label, mk, x, y, self.oz + zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        B.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A cylinder centred at (lx, ly, zc); pitch 90 lays it along local x, roll 90 along local y."""
        x, y = self.world(lx, ly)
        B.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        B.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)


# ------------------------------------------------------------------ materials (own folder only)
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


# key: (asset name, rgb, roughness, metallic, emissive multiplier or None)
MAT_SPECS = {
    "pavers": ("M_Fsalx_Pavers", (0.52, 0.51, 0.47), 0.95, 0.0, None),
    "pavers_edge": ("M_Fsalx_PaverEdge", (0.66, 0.65, 0.60), 0.9, 0.0, None),
    "wall_stone": ("M_Fsalx_WallStone", (0.57, 0.55, 0.51), 0.85, 0.0, None),
    "wall_cap": ("M_Fsalx_WallCap", (0.72, 0.71, 0.67), 0.8, 0.0, None),
    "hedge": ("M_Fsalx_Hedge", (0.045, 0.14, 0.045), 1.0, 0.0, None),
    "leaf_a": ("M_Fsalx_LeafA", (0.09, 0.26, 0.07), 1.0, 0.0, None),
    "leaf_b": ("M_Fsalx_LeafB", (0.15, 0.34, 0.10), 1.0, 0.0, None),
    "leaf_dark": ("M_Fsalx_LeafDark", (0.05, 0.18, 0.05), 1.0, 0.0, None),
    "bark": ("M_Fsalx_Bark", (0.18, 0.14, 0.11), 1.0, 0.0, None),
    "soil": ("M_Fsalx_Soil", (0.09, 0.07, 0.05), 1.0, 0.0, None),
    "kerb": ("M_Fsalx_Kerb", (0.68, 0.68, 0.65), 0.85, 0.0, None),
    "steel_dark": ("M_Fsalx_SteelDark", (0.07, 0.08, 0.09), 0.45, 0.85, None),
    "galv": ("M_Fsalx_Galvanised", (0.55, 0.57, 0.60), 0.4, 1.0, None),
    "canopy_slat": ("M_Fsalx_CanopySlat", (0.80, 0.76, 0.66), 0.85, 0.0, None),
    "canopy_frame": ("M_Fsalx_CanopyFrame", (0.06, 0.30, 0.33), 0.5, 0.6, None),
    "paint_white": ("M_Fsalx_LineWhite", (0.84, 0.84, 0.82), 0.7, 0.0, None),
    "paint_yellow": ("M_Fsalx_LineYellow", (0.82, 0.62, 0.06), 0.7, 0.0, None),
    "timber_pale": ("M_Fsalx_TimberPale", (0.62, 0.59, 0.53), 0.85, 0.0, None),
    "truck_teal": ("M_Fsalx_TruckTeal", (0.05, 0.40, 0.43), 0.35, 0.25, None),
    "truck_coral": ("M_Fsalx_TruckCoral", (0.72, 0.24, 0.17), 0.35, 0.25, None),
    "truck_cream": ("M_Fsalx_TruckCream", (0.87, 0.85, 0.80), 0.4, 0.15, None),
    "truck_navy": ("M_Fsalx_TruckNavy", (0.09, 0.15, 0.33), 0.35, 0.25, None),
    "glass_dark": ("M_Fsalx_GlassDark", (0.07, 0.11, 0.15), 0.18, 0.4, None),
    "lit_warm": ("M_Fsalx_LitWarm", (0.98, 0.80, 0.55), 0.5, 0.0, 2.2),
    "bulb_warm": ("M_Fsalx_BulbWarm", (1.0, 0.82, 0.55), 0.4, 0.0, 4.0),
    "sign_lit": ("M_Fsalx_SignLit", (0.95, 0.90, 0.78), 0.5, 0.0, 1.6),
    "tyre": ("M_Fsalx_Tyre", (0.03, 0.03, 0.035), 0.95, 0.0, None),
    "red_lamp": ("M_Fsalx_RedLamp", (0.55, 0.05, 0.04), 0.4, 0.0, 1.5),
    "white_mug": ("M_Fsalx_MugWhite", (0.90, 0.90, 0.88), 0.5, 0.0, None),
    "flower_white": ("M_Fsalx_FlowerWhite", (0.90, 0.88, 0.80), 0.8, 0.0, None),
}


def build_materials():
    for key, spec in MAT_SPECS.items():
        M[key] = make_mat(*spec)
    log("materials: %d new in %s (engine shapes only, nothing loaded or edited)" % (len(M), ASSETS))


# ------------------------------------------------------------------ clearance helpers
def ground_at(x, y):
    """Ground top at x, y from city_clear, or None (no hit / implausible height for this lot)."""
    gz = CLEAR.ground(x, y, GROUND_TOP)
    if gz is None or not (GZ_OK[0] < gz < GZ_OK[1]):
        return None
    return gz


def spot(x0, x1, y0, y1, height, what, zrel=-25.0, margin=30.0):
    """Check a footprint stands clear and on one reasonably level piece of ground.

    Returns the lowest sampled ground z (build from there, burying zrel), or None when the
    spot is skipped (logged). Sample points: centre and four inset corners."""
    x0, x1 = min(x0, x1), max(x0, x1)
    y0, y1 = min(y0, y1), max(y0, y1)
    ix = min(60.0, (x1 - x0) * 0.15)
    iy = min(60.0, (y1 - y0) * 0.15)
    pts = [((x0 + x1) / 2.0, (y0 + y1) / 2.0),
           (x0 + ix, y0 + iy), (x1 - ix, y0 + iy), (x0 + ix, y1 - iy), (x1 - ix, y1 - iy)]
    gzs = []
    for px, py in pts:
        gz = ground_at(px, py)
        if gz is None:
            bump("skip_noground")
            log("skip %s: no usable ground at (%.0f, %.0f)" % (what, px, py))
            return None
        gzs.append(gz)
    gz = min(gzs)
    if max(gzs) - gz > SLOPE_MAX:
        bump("skip_slope")
        log("skip %s: ground varies %.0f cm under it" % (what, max(gzs) - gz))
        return None
    if not CLEAR.is_clear(x0, x1, y0, y1, gz + zrel, gz + zrel + height, margin=margin, what=what):
        bump("skip_blocked")
        return None
    return gz


def claim(x0, x1, y0, y1, gz, zrel, height):
    CLEAR.claim(x0, x1, y0, y1, gz + zrel, gz + zrel + height)


def abox(label, mk, x0, x1, y0, y1, z0, z1):
    """An axis-aligned box from corner ranges (queued in the shared Batch)."""
    B.box(label, mk, (x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0,
          abs(x1 - x0), abs(y1 - y0), abs(z1 - z0))


# ------------------------------------------------------------------ trees and shrubs
def tree(x, y, z0, h, rng):
    """One layered shade tree standing on z0: flared tapered trunk, limbs, twigs, a two-tone
    blob crown (no single smooth ball) and a metal pit frame with soil."""
    r0 = 12.0 + h / 110.0
    B.cyl("tree_flare", "bark", x, y, z0 - 15.0 + (h * 0.06 + 15.0) / 2.0, h * 0.06 + 15.0, r0 * 1.55)
    B.cyl("tree_trunk", "bark", x, y, z0 + h * 0.20, h * 0.31, r0)
    B.cyl("tree_trunk", "bark", x, y, z0 + h * 0.44, h * 0.22, r0 * 0.72)
    B.cyl("tree_trunk", "bark", x, y, z0 + h * 0.60, h * 0.17, r0 * 0.46)
    for k in range(5):
        a = k * 72.0 + rng.uniform(-16.0, 16.0)
        ln = h * rng.uniform(0.26, 0.36)
        ar = math.radians(a)
        dx, dy = math.cos(ar) * ln * 0.35, math.sin(ar) * ln * 0.35
        B.cyl("tree_limb", "bark", x + dx, y + dy, z0 + h * rng.uniform(0.52, 0.60), ln, r0 * 0.32,
              yaw=a, pitch=-rng.uniform(38.0, 52.0))
    crown = h * 0.33
    for i in range(10):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(0.08, 0.60) * crown
        ar = math.radians(a)
        bx_c, by_c = x + math.cos(ar) * rr, y + math.sin(ar) * rr
        zc = z0 + h * rng.uniform(0.62, 0.90)
        sc = crown * rng.uniform(0.36, 0.56)
        mk = "leaf_dark" if rr < crown * 0.35 else ("leaf_a" if i % 2 else "leaf_b")
        B.ell("tree_crown", mk, bx_c, by_c, zc, sc, sc * rng.uniform(0.85, 1.1), sc * 0.72, yaw=a)
    B.ell("tree_crown", "leaf_b", x, y, z0 + h * 0.93, crown * 0.52, crown * 0.52, crown * 0.40)
    fs = 170.0  # pit frame: soil inside four metal angles, never a solid plate
    for s in (-1.0, 1.0):
        abox("tree_grate", "steel_dark", x - fs / 2.0, x + fs / 2.0,
             y + s * (fs / 2.0 - 7.0), y + s * (fs / 2.0 + 7.0), z0 - 1.0, z0 + 2.0)
        abox("tree_grate", "steel_dark", x + s * (fs / 2.0 - 7.0), x + s * (fs / 2.0 + 7.0),
             y - fs / 2.0, y + fs / 2.0, z0 + 0.5, z0 + 2.0)  # 0.5 higher: corners never share a face
    abox("tree_pit", "soil", x - fs / 2.0 + 7.0, x + fs / 2.0 - 7.0,
         y - fs / 2.0 + 7.0, y + fs / 2.0 - 7.0, z0 - 2.0, z0 + 1.0)
    bump("trees")


def shrub(x, y, z0, s, rng):
    """One uneven shrub mass on z0 (three offset blobs, two greens)."""
    for dx, dy, mk in ((0.0, 0.0, "leaf_a"), (-0.45 * s, 0.25 * s, "leaf_dark"), (0.4 * s, -0.3 * s, "leaf_b")):
        B.ell("shrub", mk, x + dx, y + dy, z0 + s * rng.uniform(0.42, 0.55),
              s * rng.uniform(0.55, 0.72), s * rng.uniform(0.5, 0.65), s * rng.uniform(0.4, 0.52),
              yaw=rng.uniform(0.0, 180.0))
    bump("shrubs")


# ------------------------------------------------------------------ perimeter wall + hedge
def band_box(side, a, b, off0, off1):
    """(x0, x1, y0, y1) of a perimeter band: along-run a..b, inward offset off0..off1 from the edge line."""
    if side == "S":
        return a, b, EY0 + off0, EY0 + off1
    if side == "N":
        return a, b, EY1 - off1, EY1 - off0
    if side == "W":
        return EX0 + off0, EX0 + off1, a, b
    return EX1 - off1, EX1 - off0, a, b    # E


def build_perimeter_seg(side, a, b, idx):
    what = "perimeter %s seg %d" % (side, idx)
    x0, x1, y0, y1 = band_box(side, a, b, WALL_OFF[0], HEDGE_OFF[1])
    gz = spot(x0, x1, y0, y1, 175.0, what, margin=0.0)   # segments butt: a margin would self-block
    if gz is None:
        return
    wx0, wx1, wy0, wy1 = band_box(side, a, b, WALL_OFF[0], WALL_OFF[1])
    abox("edge_wall", "wall_stone", wx0, wx1, wy0, wy1, gz - 25.0, gz + 55.0)
    cx0, cx1, cy0, cy1 = band_box(side, a, b, WALL_OFF[0] - 2.0, WALL_OFF[1] + 2.0)
    abox("edge_wall_cap", "wall_cap", cx0, cx1, cy0, cy1, gz + 55.0, gz + 68.0)
    ha, hb = a, b
    if side in ("W", "E"):     # hedges butt the south/north hedge bands instead of crossing them
        ha, hb = max(a, EY0 + HEDGE_OFF[1]), min(b, EY1 - HEDGE_OFF[1])
    if hb - ha > 50.0:
        hx0, hx1, hy0, hy1 = band_box(side, ha, hb, HEDGE_OFF[0], HEDGE_OFF[1])
        hh = 118.0 + RNG.uniform(-10.0, 14.0)
        abox("edge_hedge", "hedge", hx0, hx1, hy0, hy1, gz - 10.0, gz + hh)
        tx0, tx1, ty0, ty1 = band_box(side, ha, hb, 122.0, 168.0)
        abox("edge_hedge_top", "hedge", tx0, tx1, ty0, ty1, gz + hh, gz + hh + 16.0)
    claim(x0, x1, y0, y1, gz, -25.0, 175.0)
    bump("perimeter_segs")


def build_perimeter():
    runs = [("S", EX0, EX1, SOUTH_GAP), ("N", EX0, EX1, None),
            ("W", EY0 + HEDGE_OFF[1], EY1 - HEDGE_OFF[1], None),   # corners belong to the S/N runs
            ("E", EY0 + HEDGE_OFF[1], EY1 - HEDGE_OFF[1], EAST_GAP)]
    for side, a0, a1, gap in runs:
        pts = frange(a0, a1, SEG) + [a1]
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i + 1]
            if gap is not None and a < gap[1] and gap[0] < b:
                bump("perimeter_gaps")
                continue
            build_perimeter_seg(side, a, b, i)
    log("perimeter: wall+hedge segments placed (gaps left at the east entry and south street)")


# ------------------------------------------------------------------ planted islands
def build_island(y_c, idx):
    n = int(round((ISLAND_X1 - ISLAND_X0) / ISLAND_SEG))
    for i in range(n):
        x0 = ISLAND_X0 + i * ISLAND_SEG
        x1 = x0 + ISLAND_SEG
        what = "island %d seg %d" % (idx, i)
        gz = spot(x0, x1, y_c - 160.0, y_c + 160.0, 1000.0, what, margin=0.0)   # segments butt end to end
        if gz is None:
            continue
        abox("island_soil", "soil", x0, x1, y_c - 134.0, y_c + 134.0, gz - 25.0, gz + 14.0)
        abox("island_kerb", "kerb", x0, x1, y_c - 160.0, y_c - 134.0, gz - 5.0, gz + 22.0)
        abox("island_kerb", "kerb", x0, x1, y_c + 134.0, y_c + 160.0, gz - 5.0, gz + 22.0)
        shrub(x0 + 270.0, y_c + RNG.uniform(-30.0, 30.0), gz + 14.0, 150.0, RNG)
        shrub(x1 - 270.0, y_c + RNG.uniform(-30.0, 30.0), gz + 14.0, 150.0, RNG)
        tree((x0 + x1) / 2.0, y_c, gz + 12.0, RNG.uniform(800.0, 920.0), RNG)
        claim(x0, x1, y_c - 160.0, y_c + 160.0, gz, -25.0, 1000.0)
        bump("island_segs")


# ------------------------------------------------------------------ paint (surface only, never claimed)
def build_paint():
    placed = skipped = 0
    for band in STALL_BANDS:
        for x in frange(ISLAND_X0 + 50.0, ISLAND_X1 - 40.0, 260.0):
            gz = ground_at(x, (band[0] + band[1]) / 2.0)
            if gz is None:
                skipped += 1
                continue
            if not CLEAR.is_clear(x - 6.0, x + 6.0, band[0] + 30.0, band[1] - 30.0,
                                  gz - 5.0, gz + 8.0, margin=0.0):
                skipped += 1
                continue
            abox("stall_line", "paint_white", x - 6.0, x + 6.0, band[0] + 30.0, band[1] - 30.0, gz - 1.0, gz + 1.5)
            placed += 1
    bump("stall_lines", placed)
    log("paint: %d stall lines laid, %d skipped (ground or a car over the line)" % (placed, skipped))
    for cx in (-92000.0, -90700.0):     # arrows down the entry aisle, pointing west into the lot
        cy = -84150.0
        gz = ground_at(cx, cy)
        if gz is None or not CLEAR.is_clear(cx - 260.0, cx + 260.0, cy - 130.0, cy + 130.0,
                                            gz - 5.0, gz + 8.0, margin=0.0):
            bump("skip_blocked")
            log("skip aisle arrow at (%.0f, %.0f)" % (cx, cy))
            continue
        abox("aisle_arrow", "paint_white", cx - 90.0, cx + 210.0, cy - 13.0, cy + 13.0, gz - 1.0, gz + 1.5)
        for s in (-1.0, 1.0):
            ar = math.radians(180.0 - s * 40.0)
            hx, hy = cx - 210.0 + math.cos(ar) * 85.0, cy + math.sin(ar) * 85.0
            B.box("aisle_arrow_head", "paint_white", hx, hy, gz + 0.25, 170.0, 26.0, 2.5,
                  yaw=math.degrees(ar))
        bump("arrows")


# ------------------------------------------------------------------ shade canopies
def build_canopy(cx, cy, idx):
    x0, x1, y0, y1 = cx - 700.0, cx + 700.0, cy - 550.0, cy + 550.0
    gz = spot(x0, x1, y0, y1, 480.0, "canopy %d" % idx)
    if gz is None:
        return
    f = Frame(cx, cy, gz, 0.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.cyl("canopy_post", "canopy_frame", sx * 640.0, sy * 500.0, -10.0, 430.0, 9.0)
            f.box("canopy_post_base", "galv", sx * 640.0, sy * 500.0, -2.0, 8.0, 42.0, 42.0)
    for sy in (-1.0, 1.0):
        f.box("canopy_beam", "canopy_frame", 0.0, sy * 500.0, 418.0, 442.0, 1400.0, 24.0)
    for sx in (-1.0, 1.0):
        f.box("canopy_beam", "canopy_frame", sx * 640.0, 0.0, 418.0, 442.0, 24.0, 1000.0)
    for yy in frange(-500.0, 500.0, 58.0):
        f.box("canopy_slat", "canopy_slat", 0.0, yy, 442.0, 449.0, 1320.0, 30.0)
    for xx in frange(cx - 520.0, cx + 520.0, 260.0):
        B.ell("canopy_bulb", "bulb_warm", xx, cy, gz + 408.0, 5.0, 5.0, 7.0)
    claim(x0, x1, y0, y1, gz, -25.0, 480.0)
    bump("canopies")


# ------------------------------------------------------------------ fan plaza
def build_plaza_pad():
    mx = (PLAZA_X0 + PLAZA_X1) / 2.0
    my = (PLAZA_Y0 + PLAZA_Y1) / 2.0
    quads = [(PLAZA_X0, mx, PLAZA_Y0, my), (mx, PLAZA_X1, PLAZA_Y0, my),
             (PLAZA_X0, mx, my, PLAZA_Y1), (mx, PLAZA_X1, my, PLAZA_Y1)]
    for i, (x0, x1, y0, y1) in enumerate(quads):
        gz = spot(x0, x1, y0, y1, 420.0, "plaza pad quad %d" % i, margin=0.0)   # quads butt each other
        if gz is None:
            continue
        abox("plaza_pad", "pavers", x0, x1, y0, y1, gz - 25.0, gz + 8.0)
        claim(x0, x1, y0, y1, gz, -25.0, 43.0)    # pad top is gz+8; furniture checks start above this
        bump("plaza_quads")
    # kerb ring round the pad (butted runs, checked above the pad claim)
    runs = [(PLAZA_X0, PLAZA_X1, PLAZA_Y0, PLAZA_Y0 + 30.0), (PLAZA_X0, PLAZA_X1, PLAZA_Y1 - 30.0, PLAZA_Y1),
            (PLAZA_X0, PLAZA_X0 + 30.0, PLAZA_Y0 + 30.0, PLAZA_Y1 - 30.0),
            (PLAZA_X1 - 30.0, PLAZA_X1, PLAZA_Y0 + 30.0, PLAZA_Y1 - 30.0)]
    for i, (x0, x1, y0, y1) in enumerate(runs):
        gz = spot(x0, x1, y0, y1, 40.0, "plaza kerb %d" % i, zrel=20.0, margin=0.0)   # runs butt at corners
        if gz is None:
            continue
        abox("plaza_kerb", "pavers_edge", x0, x1, y0, y1, gz + 8.0, gz + 16.0)
        claim(x0, x1, y0, y1, gz, 8.0, 8.0)   # exact kerb height, so corner trees check clear above it
        bump("plaza_kerbs")


def build_food_truck(cx, cy, gz, accent, name, idx):
    """One food truck at (cx, cy) on pad ground gz, turned yaw -90: length along world y,
    cab to the south, lit service side facing east (+x, the tables). Local lx = truck length."""
    f = Frame(cx, cy, gz + 8.0, -90.0)
    f.box("truck_skirt", "steel_dark", -10.0, 0.0, 35.0, 62.0, 660.0, 232.0)
    f.box("truck_body", accent, -115.0, 0.0, 62.0, 300.0, 450.0, 240.0)
    f.box("truck_body_cap", "truck_cream", -115.0, 0.0, 300.0, 318.0, 462.0, 248.0)
    f.box("truck_cab", accent, 220.0, 0.0, 62.0, 215.0, 220.0, 230.0)
    f.box("truck_cab_roof", "truck_cream", 220.0, 0.0, 215.0, 230.0, 228.0, 238.0)
    f.box("truck_windshield", "glass_dark", 331.0, 0.0, 150.0, 212.0, 8.0, 204.0)
    f.box("truck_grille", "steel_dark", 331.0, 0.0, 82.0, 130.0, 8.0, 140.0)
    for s in (-1.0, 1.0):
        f.box("truck_side_window", "glass_dark", 225.0, s * 116.0, 150.0, 205.0, 110.0, 6.0)
        f.box("truck_headlamp", "lit_warm", 332.0, s * 95.0, 122.0, 146.0, 8.0, 26.0)
        f.box("truck_tail_lamp", "red_lamp", -342.0, s * 92.0, 120.0, 150.0, 6.0, 24.0)
    f.box("truck_bumper", "galv", 345.0, 0.0, 45.0, 78.0, 24.0, 236.0)
    f.box("truck_rear_step", "galv", -350.0, 0.0, 40.0, 62.0, 22.0, 200.0)
    for lx in (-205.0, 215.0):
        for s in (-1.0, 1.0):
            f.rod("truck_wheel", "tyre", lx, s * 112.0, 38.0, 32.0, 38.0, roll=90.0)
            f.rod("truck_rim", "galv", lx, s * 112.0, 38.0, 36.0, 20.0, roll=90.0)
    # service side (+ly, east): dark opening, lit interior, sign band, counter, striped awning
    f.box("truck_hatch", "steel_dark", -135.0, 121.0, 170.0, 260.0, 230.0, 6.0)
    f.box("truck_hatch_lit", "lit_warm", -135.0, 125.0, 182.0, 250.0, 216.0, 4.0)
    f.box("truck_sign_band", "steel_dark", -135.0, 124.0, 264.0, 298.0, 300.0, 8.0)
    f.box("truck_counter", "galv", -135.0, 148.0, 164.0, 178.0, 260.0, 58.0)
    for k in range(5):
        mk = accent if k % 2 else "truck_cream"
        f.box("truck_awning", mk, -271.0 + 68.0 * k, 196.0, 300.0, 306.0, 68.0, 196.0, roll=14.0)
    for lx in (-265.0, -5.0):
        f.cyl("truck_awning_pole", "galv", lx, 272.0, 0.0, 278.0, 5.0)
    f.box("truck_menu", "steel_dark", -292.0, 124.0, 182.0, 254.0, 44.0, 8.0)
    f.box("truck_menu_line", "lit_warm", -292.0, 129.0, 238.0, 248.0, 36.0, 3.0)
    f.box("truck_roof_vent", "galv", -160.0, 0.0, 318.0, 342.0, 110.0, 84.0)
    f.box("truck_roof_vent_cap", "steel_dark", -160.0, 0.0, 342.0, 350.0, 122.0, 96.0)
    f.rod("truck_tank", "galv", -315.0, -70.0, 92.0, 120.0, 22.0, pitch=90.0)
    tx, ty = f.world(-135.0, 134.0)
    B.text("truck_name_%d" % idx, name, tx, ty, gz + 8.0 + 281.0, 0.0, 27.0)
    bump("food_trucks")


def build_trucks():
    trucks = [(-96100.0, -84600.0, "truck_teal", "GOALMOUTH GRILL"),
              (-96100.0, -83000.0, "truck_coral", "OVERTIME BITES"),
              (-96100.0, -81400.0, "truck_navy", "AWAY END KITCHEN")]
    for i, (cx, cy, accent, name) in enumerate(trucks):
        x0, x1, y0, y1 = cx - 124.0, cx + 292.0, cy - 358.0, cy + 358.0
        gz = spot(x0, x1, y0, y1, 360.0, "food truck %d" % i, zrel=20.0, margin=25.0)
        if gz is None:
            continue
        build_food_truck(cx, cy, gz, accent, name, i)
        claim(x0, x1, y0, y1, gz, 20.0, 360.0)


def build_tables():
    spots = [(-95150.0, -84600.0), (-95150.0, -83000.0), (-95150.0, -81400.0),
             (-94700.0, -83800.0), (-94700.0, -82200.0)]
    for i, (cx, cy) in enumerate(spots):
        x0, x1, y0, y1 = cx - 130.0, cx + 130.0, cy - 225.0, cy + 225.0
        gz = spot(x0, x1, y0, y1, 110.0, "beer table %d" % i, zrel=20.0, margin=20.0)
        if gz is None:
            continue
        f = Frame(cx, cy, gz + 8.0, 90.0)     # long axis along world y
        f.box("table_top", "timber_pale", 0.0, 0.0, 72.0, 80.0, 420.0, 115.0)
        f.box("table_edge", "steel_dark", 0.0, 0.0, 66.0, 72.0, 400.0, 96.0)
        for sx in (-1.0, 1.0):
            for sy in (-1.0, 1.0):
                f.box("table_leg", "steel_dark", sx * 170.0, sy * 42.0, 8.0, 66.0, 9.0, 9.0)
            f.box("table_foot", "steel_dark", sx * 170.0, 0.0, 0.0, 8.0, 16.0, 150.0)
            f.box("table_crossbar", "steel_dark", sx * 170.0, 0.0, 30.0, 38.0, 8.0, 96.0)
        for sy in (-1.0, 1.0):
            f.box("bench_seat", "timber_pale", 0.0, sy * 108.0, 45.0, 52.0, 400.0, 34.0)
            for sx in (-1.0, 1.0):
                f.box("bench_leg", "steel_dark", sx * 165.0, sy * 108.0, 0.0, 45.0, 10.0, 10.0)
        for lx in (-120.0, 120.0):
            for ly in (-32.0, 32.0):
                f.cyl("table_mug", "white_mug", lx, ly, 80.0, 92.0, 5.5)
        f.cyl("table_candle", "bulb_warm", 0.0, 0.0, 80.0, 90.0, 4.5)
        f.cyl("table_candle_base", "steel_dark", 0.0, 0.0, 80.0, 84.0, 7.0)
        claim(x0, x1, y0, y1, gz, 20.0, 110.0)
        bump("beer_tables")


def festoon_span(a, b):
    """Bulbs and wire along a sagging line between two pole tops a and b ((x, y, z) tuples)."""
    d = math.hypot(b[0] - a[0], b[1] - a[1])
    n = max(2, int(d / 62.0))
    prev = None
    for k in range(n + 1):
        t = k / float(n)
        x = a[0] + (b[0] - a[0]) * t
        y = a[1] + (b[1] - a[1]) * t
        z = a[2] + (b[2] - a[2]) * t - 70.0 * 4.0 * t * (1.0 - t)
        if prev is not None:
            mx, my, mz = (prev[0] + x) / 2.0, (prev[1] + y) / 2.0, (prev[2] + z) / 2.0
            ln = math.dist(prev, (x, y, z))
            yaw = math.degrees(math.atan2(y - prev[1], x - prev[0]))
            pitch = math.degrees(math.atan2(z - prev[2], math.hypot(x - prev[0], y - prev[1])))
            B.box("festoon_wire", "steel_dark", mx, my, mz, ln + 2.0, 2.5, 2.5, yaw=yaw, pitch=pitch)
        if 0 < k < n:
            B.ell("festoon_bulb", "bulb_warm", x, y, z - 9.0, 4.5, 4.5, 6.0)
        prev = (x, y, z)
    bump("festoon_spans")


def build_plaza_lights():
    poles = [(-96300.0, -85120.0), (-96300.0, -83000.0), (-96300.0, -80880.0),
             (-94880.0, -80880.0), (-94880.0, -83000.0), (-94880.0, -85120.0)]
    tops = []
    for i, (x, y) in enumerate(poles):
        gz = spot(x - 30.0, x + 30.0, y - 30.0, y + 30.0, 470.0, "festoon pole %d" % i,
                  zrel=20.0, margin=0.0)
        if gz is None:
            tops.append(None)
            continue
        B.cyl("festoon_pole", "steel_dark", x, y, gz + 8.0 + 230.0, 460.0, 7.0)
        B.cyl("festoon_pole_base", "steel_dark", x, y, gz + 8.0 + 7.0, 14.0, 24.0)
        B.cyl("festoon_pole_collar", "galv", x, y, gz + 8.0 + 430.0, 10.0, 10.0)
        B.ell("festoon_pole_cap", "galv", x, y, gz + 8.0 + 468.0, 9.0, 9.0, 9.0)
        claim(x - 30.0, x + 30.0, y - 30.0, y + 30.0, gz, 20.0, 470.0)
        tops.append((x, y, gz + 8.0 + 452.0))
        bump("festoon_poles")
    order = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0), (1, 4)]
    for a_i, b_i in order:
        if tops[a_i] is not None and tops[b_i] is not None:
            festoon_span(tops[a_i], tops[b_i])
    mid = [t for t in tops if t is not None]
    if mid:
        gx = sum(t[0] for t in mid) / len(mid)
        gy = sum(t[1] for t in mid) / len(mid)
        gz = ground_at(gx, gy)
        if gz is not None:
            B.light("plaza_light", gx, gy, gz + 8.0 + 380.0, 650.0, 2000.0)
            bump("lights_queued")


def build_plaza_trees_and_dressing():
    corners = [(-96440.0, -85400.0), (-96440.0, -80580.0), (-94580.0, -85400.0), (-94580.0, -80580.0)]
    for i, (x, y) in enumerate(corners):
        gz = spot(x - 230.0, x + 230.0, y - 230.0, y + 230.0, 820.0, "plaza tree %d" % i,
                  zrel=20.0, margin=0.0)
        if gz is None:
            continue
        tree(x, y, gz + 8.0, RNG.uniform(680.0, 780.0), RNG)
        claim(x - 230.0, x + 230.0, y - 230.0, y + 230.0, gz, 20.0, 820.0)
        bump("plaza_trees")
    # planters along the plaza's east edge
    for i, cy in enumerate((-83800.0, -82200.0)):
        x = -94480.0
        gz = spot(x - 40.0, x + 40.0, cy - 95.0, cy + 95.0, 130.0, "plaza planter %d" % i,
                  zrel=20.0, margin=15.0)
        if gz is None:
            continue
        abox("planter_body", "wall_stone", x - 35.0, x + 35.0, cy - 90.0, cy + 90.0, gz + 8.0, gz + 58.0)
        abox("planter_cap", "wall_cap", x - 40.0, x + 40.0, cy - 95.0, cy + 95.0, gz + 58.0, gz + 68.0)
        abox("planter_soil", "soil", x - 26.0, x + 26.0, cy - 80.0, cy + 80.0, gz + 58.0, gz + 66.0)
        shrub(x, cy - 45.0, gz + 66.0, 95.0, RNG)
        shrub(x, cy + 45.0, gz + 66.0, 95.0, RNG)
        for fy in frange(cy - 70.0, cy + 70.0, 28.0):
            B.ell("planter_flower", "flower_white", x + RNG.uniform(-18.0, 18.0), fy,
                  gz + 118.0, 5.0, 5.0, 5.0)
        claim(x - 40.0, x + 40.0, cy - 95.0, cy + 95.0, gz, 20.0, 130.0)
        bump("planters")
    # barrels where the tables end
    barrel_spots = [(-95100.0, -80980.0), (-94970.0, -80890.0), (-95060.0, -80760.0),
                    (-94930.0, -81070.0), (-95130.0, -80780.0)]
    barrel_mks = ("truck_navy", "canopy_frame", "galv")
    for i, (x, y) in enumerate(barrel_spots):
        gz = spot(x - 35.0, x + 35.0, y - 35.0, y + 35.0, 100.0, "barrel %d" % i, zrel=20.0, margin=0.0)
        if gz is None:
            continue
        B.cyl("barrel", barrel_mks[i % 3], x, y, gz + 8.0 + 45.0, 90.0, 30.0)
        B.cyl("barrel_band", "steel_dark", x, y, gz + 8.0 + 68.0, 6.0, 31.5)
        claim(x - 35.0, x + 35.0, y - 35.0, y + 35.0, gz, 20.0, 100.0)
        bump("barrels")
    # two benches on the plaza's south edge, facing the court
    for i, cx in enumerate((-95800.0, -95150.0)):
        cy = -85250.0
        gz = spot(cx - 95.0, cx + 95.0, cy - 35.0, cy + 35.0, 95.0, "plaza bench %d" % i,
                  zrel=20.0, margin=15.0)
        if gz is None:
            continue
        f = Frame(cx, cy, gz + 8.0, 0.0)
        f.box("bench_seat", "timber_pale", 0.0, 0.0, 45.0, 52.0, 190.0, 48.0)
        f.box("bench_back", "timber_pale", 0.0, -24.0, 62.0, 100.0, 190.0, 8.0)
        for sx in (-1.0, 1.0):
            f.box("bench_leg", "steel_dark", sx * 80.0, 0.0, 0.0, 45.0, 10.0, 44.0)
            f.box("bench_back_post", "steel_dark", sx * 80.0, -24.0, 45.0, 100.0, 8.0, 8.0)
        claim(cx - 95.0, cx + 95.0, cy - 35.0, cy + 35.0, gz, 20.0, 95.0)
        bump("benches")
    # lit pylon at the plaza's south-east corner, on the asphalt just off the pad
    x, y = -94150.0, -85500.0
    gz = spot(x - 60.0, x + 60.0, y - 140.0, y + 140.0, 390.0, "fan plaza pylon", margin=20.0)
    if gz is not None:
        f = Frame(x, y, gz, 0.0)
        for sy in (-1.0, 1.0):
            f.cyl("pylon_post", "steel_dark", 0.0, sy * 95.0, -10.0, 250.0, 7.0)
        f.box("pylon_panel", "steel_dark", 0.0, 0.0, 240.0, 360.0, 18.0, 270.0)
        f.box("pylon_face", "sign_lit", 11.0, 0.0, 252.0, 348.0, 4.0, 248.0)
        f.box("pylon_face_s", "sign_lit", 0.0, -136.0, 252.0, 348.0, 248.0, 4.0)
        B.text("pylon_fan_plaza", "FAN PLAZA", x + 16.0, y, gz + 300.0, 0.0, 42.0)
        B.text("pylon_fan_plaza_s", "FAN PLAZA", x, y - 142.0, gz + 300.0, -90.0, 42.0)
        claim(x - 60.0, x + 60.0, y - 140.0, y + 140.0, gz, -25.0, 390.0)
        bump("pylon")


# ------------------------------------------------------------------ entry dressing
def build_entry():
    for i, by in enumerate((-84650.0, -83350.0)):
        x = -90200.0
        gz = spot(x - 18.0, x + 18.0, by - 18.0, by + 18.0, 120.0, "entry bollard %d" % i, margin=10.0)
        if gz is None:
            continue
        B.cyl("entry_bollard", "steel_dark", x, by, gz + 52.0, 104.0, 11.0)
        B.cyl("entry_bollard_band", "paint_yellow", x, by, gz + 86.0, 18.0, 12.0)
        B.ell("entry_bollard_cap", "galv", x, by, gz + 106.0, 11.0, 11.0, 6.0)
        claim(x - 18.0, x + 18.0, by - 18.0, by + 18.0, gz, -25.0, 120.0)
        bump("bollards")
    for i, (x, y) in enumerate(((-90350.0, -83950.0), (-93800.0, -80600.0))):
        gz = spot(x - 35.0, x + 35.0, y - 35.0, y + 35.0, 560.0, "field lamp %d" % i, margin=15.0)
        if gz is None:
            continue
        B.cyl("lamp_pole", "galv", x, y, gz + 275.0, 550.0, 8.0)
        B.cyl("lamp_base", "galv", x, y, gz + 25.0, 50.0, 16.0)
        B.box("lamp_arm", "galv", x - 55.0, y, gz + 532.0, 130.0, 8.0, 10.0)
        B.box("lamp_head", "steel_dark", x - 125.0, y, gz + 518.0, 46.0, 22.0, 12.0)
        B.box("lamp_lens", "bulb_warm", x - 125.0, y, gz + 512.0, 38.0, 16.0, 3.0)
        claim(x - 35.0, x + 35.0, y - 35.0, y + 35.0, gz, -25.0, 560.0)
        bump("field_lamps")
    gz = ground_at(-90350.0, -83950.0)
    if gz is not None:
        B.light("entry_lamp", -90475.0, -83950.0, gz + 490.0, 500.0, 1700.0)
        bump("lights_queued")


# ------------------------------------------------------------------ run
def run():
    global CLEAR
    build_materials()    # before touching the level: a material failure keeps the last good run
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log("cleared %d %s actors from the previous run" % (len(gone), P))
    CLEAR = CC.Clearance(own_prefix=P, log=log)

    build_perimeter()
    build_plaza_pad()
    for i, y_c in enumerate(ISLAND_Y):
        build_island(y_c, i)
    build_paint()
    build_canopy(-93200.0, -84150.0, 0)
    build_canopy(-91600.0, -84150.0, 1)
    build_canopy(-92400.0, -82450.0, 2)
    build_trucks()
    build_tables()
    build_plaza_lights()
    build_plaza_trees_and_dressing()
    build_entry()
    B.flush()
    log("done: counts %s" % ", ".join("%s=%d" % (k, COUNT[k]) for k in sorted(COUNT)))
    log("the lot (x %.0f..%.0f, y %.0f..%.0f) now reads planted from (-86000, -84000, 3500) "
        "looking yaw 222: hedge+wall edges, tree islands and canopies in the field, fan plaza "
        "with trucks, tables and string lights at the west end" % (LOT_X0, LOT_X1, LOT_Y0, LOT_Y1))


try:
    run()
except Exception:  # noqa: BLE001
    log("ERROR: unhandled exception")
    log(traceback.format_exc())

with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as f:
    f.write("\n".join(L) + "\n")
