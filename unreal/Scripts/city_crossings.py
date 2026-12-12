"""city_crossings: intersection detail on what city_grid laid (job 32 of the office swarm).

SWARM.md job 32, word for word:
"Detail on what `city_grid` laid: kerb ramps with tactile paving at every crossing, traffic signals and pedestrian
signals on poles at every grid intersection, stop lines, lane arrows, street name signs (invented names) at the
corners, storm drains and manholes where missing. **Where:** the intersections and the 10 m of street and corner
sidewalk around each one. Road markings float 0.5 cm above the asphalt; check there is no existing marking there
first."

What it does (prefix xwkx_, folder City/Crossings, materials in /Game/City/Crossings):
- Additions only. At the start it destroys only its own xwkx_ actors. Removes: nothing.
- city_grid already laid the stop bars, the 17-bar zebras, the dropped kerbs with ramps and tactile paving, the drain
  grates and a manhole in every junction, so none of those is "missing" and none is added here.
- For every approach into an avenue x cross-street intersection (the AXIS included; an approach exists only where the
  street carries on past the junction) it adds, on the corner to the right of the arriving traffic (we drive on the
  right): a signal pole with a mast arm over the inbound lanes and a vehicle head (red/amber/green) over each of the
  two lanes, two pedestrian signals facing across the two zebras at that corner, a green street-name plate on the arm
  naming the street being crossed (invented names, TextRender), and two lane arrows, one per inbound lane, centred
  10 m back from the junction (behind the stop bar at 7.5-7.9 m; clear of the lane lines at +-3.75 m).
- Every pole spot is checked with city_clear.Clearance before it is built; every height comes from a downward trace.
  Road paint is 7 mm thick, its underside 0.5 cm above the traced asphalt.
- Instanced: one actor per part across the whole city, plus the street-name TextRender actors.

Run in the live editor (PC session only):
    py "Scripts/city_crossings.py"
Log: city_crossings.txt next to this script.
"""
import math
import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_plan as CP  # noqa: E402
import city_clear as CC  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "xwkx_"
FOLDER = "City/Crossings"
ASSETS = "/Game/City/Crossings"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"

PAINT_Z = 0.5            # road paint underside floats this far above the asphalt
PAINT_T = 0.7            # paint thickness (as city_grid)
POLE_IN = 250.0          # signal pole: this far in from both block lines of its corner
HALF = CP.STREET / 2.0   # street axis from the block line
LANES = (225.0, 575.0)   # inbound lane centres from the street axis (street_traffic LANE_IN / LANE_OUT)
ARROW_BACK = 1000.0      # lane arrows centred this far back from the junction (stop bar 750..790; arrow 890..1110)

AVENUE_NAMES = ["AL NOOR AVENUE", "MARINA AVENUE", "ORCHID AVENUE", "WEST GATE AVENUE"]
CROSS_NAMES = ["NORTH GATE ROAD", "GARDEN ROAD", "CENTRAL AXIS", "HARBOUR ROAD",
               "SOUTH GATE ROAD", "SUNSET ROAD"]

L = []
placed = {}
TEXTS = []


def log(msg):
    L.append(str(msg))
    print(str(msg))


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]


def ism_actor(label, sm, mat_list, transforms):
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts the attach
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            unreal.MaterialEditingLibrary.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    def __init__(self):
        self.q = {}

    def _add(self, key, mesh, mat, t):
        self.q.setdefault((key, mesh), (mat, []))[1].append(t)

    def box(self, key, mat, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0):
        self._add(key, CUBE, mat, xform(x, y, z, yaw, sx / 100.0, sy / 100.0, sz / 100.0, pitch))

    def cyl(self, key, mat, x, y, z0, z1, r):
        h = abs(z1 - z0)
        if h < 0.01:
            return
        self._add(key, CYL, mat, xform(x, y, (z0 + z1) / 2.0, 0.0, r / 50.0, r / 50.0, h / 100.0))

    def flush(self):
        n = 0
        for (key, mesh), (mat, ts) in self.q.items():
            ism_actor(key, mesh, [mat], ts)
            n += len(ts)
        k = len(self.q)
        self.q = {}
        log(f"instanced {n} pieces in {k} actors")
        return n


def to_world(ox, oy, yaw, lx, ly):
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    def __init__(self, b, ox, oy, oz, yaw):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def box(self, key, mat, lx, ly, lz, sx, sy, sz):
        x, y = to_world(self.ox, self.oy, self.yaw, lx, ly)
        self.b.box(key, mat, x, y, self.oz + lz, sx, sy, sz, self.yaw)

    def boxr(self, key, mat, lx, ly, lz, sx, sy, sz, dyaw):
        x, y = to_world(self.ox, self.oy, self.yaw, lx, ly)
        self.b.box(key, mat, x, y, self.oz + lz, sx, sy, sz, self.yaw + dyaw)

    def cyl(self, key, mat, lx, ly, z0, z1, r):
        x, y = to_world(self.ox, self.oy, self.yaw, lx, ly)
        self.b.cyl(key, mat, x, y, self.oz + z0, self.oz + z1, r)


# ------------------------------------------------------------------ materials
def make_mat(name, rgb, rough=0.5, metal=0.0, emit=None):
    path = f"{ASSETS}/{name}"
    # check first: load_asset on a missing path logs "Failed to find object" on every first run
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
    if emit:
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 350)
        e.set_editor_property("constant", unreal.LinearColor(rgb[0] * emit, rgb[1] * emit, rgb[2] * emit, 1.0))
        mel.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def build_materials():
    return {
        "paint": make_mat("M_XPaint", (0.86, 0.86, 0.84), 0.55, 0.0),
        "dark": make_mat("M_XDarkMetal", (0.050, 0.050, 0.055), 0.40, 0.85),
        "black": make_mat("M_XBlack", (0.012, 0.012, 0.014), 0.50, 0.30),
        "plate": make_mat("M_XSignPlate", (0.020, 0.20, 0.11), 0.50, 0.20),
        "red": make_mat("M_XRed", (0.55, 0.03, 0.03), 0.40, 0.0, emit=1.6),
        "amber": make_mat("M_XAmber", (0.65, 0.35, 0.03), 0.40, 0.0, emit=1.2),
        "green": make_mat("M_XGreen", (0.05, 0.45, 0.18), 0.40, 0.0, emit=1.2),
        "screen": make_mat("M_XScreen", (0.90, 0.90, 0.85), 0.40, 0.0, emit=1.5),
    }


# ------------------------------------------------------------------ ground
STREET_RISE = 150.0       # highest ground above street level (CP.G) a piece may stand on, cm


def ground_at(clear, x, y):
    """Top z under (x, y), from city_clear's downward trace (it ignores this job's own prefix)."""
    z = clear.ground(x, y)
    # Dec 11: west of x ~-43000 the coast terrain (bay_coast_terrain) covers the grid's edge, up to 24 m above the
    # street, and pieces were landing on the hillside. Street pieces belong at street level: no ground up there.
    if z is not None and z > CP.G + STREET_RISE:
        return None
    return z


# ------------------------------------------------------------------ pieces
def street_name(name, x, y, z, yaw, size=20.0):
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    for prop, val in (("text", name), ("world_size", size),
                      ("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER),
                      ("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER),
                      ("text_render_color", unreal.Color(r=235, g=238, b=232, a=255))):
        try:
            c.set_editor_property(prop, val)
        except Exception:  # noqa: BLE001
            try:
                c.set_text(name)
            except Exception:  # noqa: BLE001
                pass
    a.set_actor_label(f"{P}text_{len(TEXTS):03d}_" + name.replace(" ", "_"))
    a.set_folder_path(FOLDER + "/Text")
    TEXTS.append(a)


def arrow(f, mat, length):
    """A flat lane arrow pointing along local +x, its tip at +length/2: a shaft and a chevron head whose two bars
    meet at the tip."""
    w = 34.0
    lz = PAINT_Z + PAINT_T / 2.0
    tip = length * 0.5
    f.box("arrow", mat, -6.0, 0.0, lz, 2.0 * tip - 12.0, w, PAINT_T)     # shaft: -tip .. tip - 12
    hl, ang = length * 0.36, 38.0
    cx = tip - hl / 2.0 * math.cos(math.radians(ang))
    cy = hl / 2.0 * math.sin(math.radians(ang))
    for s in (-1.0, 1.0):     # the bar on the +y side runs back to +y, so it is turned by -ang
        f.boxr("arrow", mat, cx, s * cy, lz, hl, w * 0.46, PAINT_T, -s * ang)


def signal_corner(b, M, px, py, heading, name, clear):
    """Signal pole on the corner to the right of traffic arriving with `heading`. Frame: local +x runs from the pole
    toward the street axis (the mast arm, over the inbound lanes), local +y is the heading, so the lenses and the
    name plate face local -y, toward the oncoming cars."""
    z = ground_at(clear, px, py)
    if z is None:
        log(f"skip signal at ({px:.0f},{py:.0f}): no ground")
        return False
    if not clear.is_clear(px - 70, px + 70, py - 70, py + 70, z, z + 650, what=f"signal at ({px:.0f},{py:.0f})"):
        return False
    clear.claim(px - 70, px + 70, py - 70, py + 70, z, z + 650)
    placed["signal"] = placed.get("signal", 0) + 1
    f = Frame(b, px, py, z, heading - 90.0)
    reach = HALF - POLE_IN                       # pole to street axis
    f.cyl("pole", M["dark"], 0.0, 0.0, 0.0, 640.0, 12.0)
    f.cyl("polebase", M["dark"], 0.0, 0.0, 0.0, 24.0, 20.0)
    f.box("arm", M["dark"], (reach - 150.0) / 2.0, 0.0, 600.0, reach - 150.0, 14.0, 14.0)
    for lane in LANES:                           # one head over each inbound lane
        lx = reach - lane
        f.box("head", M["black"], lx, 0.0, 520.0, 44.0, 26.0, 128.0)
        for lz, key in ((562.0, "red"), (520.0, "amber"), (478.0, "green")):
            f.box(key + "light", M[key], lx, -14.0, lz, 26.0, 3.0, 26.0)
    # pedestrian signals: one faces across the approach road (+x), one across the other street (+y)
    f.box("ped", M["black"], 22.0, 0.0, 260.0, 24.0, 34.0, 44.0)
    f.box("pedscreen", M["screen"], 35.0, 0.0, 260.0, 2.0, 24.0, 30.0)
    f.box("ped", M["black"], 0.0, 22.0, 260.0, 34.0, 24.0, 44.0)
    f.box("pedscreen", M["screen"], 0.0, 35.0, 260.0, 24.0, 2.0, 30.0)
    # street-name plate on the arm, facing the oncoming cars
    f.box("plate", M["plate"], 280.0, -12.0, 642.0, 240.0, 3.0, 36.0)
    tx, ty = to_world(px, py, f.yaw, 280.0, -14.5)
    street_name(name, tx, ty, z + 642.0, f.yaw - 90.0, size=20.0)
    return True


def inside(rect, x, y):
    return rect[0] <= x <= rect[1] and rect[2] <= y <= rect[3]


def one_junction(b, M, av, cr, av_name, cr_name, clear):
    ix0, ix1 = max(av[0], cr[0]), min(av[1], cr[1])
    iy0, iy1 = max(av[2], cr[2]), min(av[3], cr[3])
    if ix1 - ix0 < 1000.0 or iy1 - iy0 < 1000.0:
        return
    jx, jy = (ix0 + ix1) / 2.0, (iy0 + iy1) / 2.0
    # (heading, corner signs, the street the approach runs on, the street being crossed)
    approaches = [
        (90.0, (-1, -1), av, cr_name),    # northbound on the avenue: arrives from -y, right side is -x
        (270.0, (+1, +1), av, cr_name),   # southbound: from +y, right side +x
        (0.0, (-1, +1), cr, av_name),     # eastbound on the cross street: from -x, right side +y
        (180.0, (+1, -1), cr, av_name),   # westbound: from +x, right side -y
    ]
    for heading, (ox, oy), street, crossing in approaches:
        h = math.radians(heading)
        ex, ey = jx - math.cos(h) * HALF, jy - math.sin(h) * HALF     # where the approach meets the junction
        bx, by = to_world(ex, ey, heading, -ARROW_BACK, 0.0)
        if not inside(street, bx, by):
            continue                                                 # the street ends at this junction
        px = ix0 + POLE_IN if ox < 0 else ix1 - POLE_IN
        py = iy0 + POLE_IN if oy < 0 else iy1 - POLE_IN
        signal_corner(b, M, px, py, heading, crossing, clear)
        for lane in LANES:                                           # local +y is to the right of the heading
            ax, ay = to_world(ex, ey, heading, -ARROW_BACK, lane)
            # a car may stand on the spot (street_traffic uses the same lanes): skip it, and never paint on a roof
            if not clear.is_clear(ax - 130.0, ax + 130.0, ay - 130.0, ay + 130.0, CP.G - 20.0, CP.G + 250.0,
                                  what=f"lane arrow at ({ax:.0f},{ay:.0f})"):
                continue
            z = ground_at(clear, ax, ay)
            if z is not None and z <= CP.G + 30.0:
                arrow(Frame(b, ax, ay, z, heading), M["paint"], 220.0)
                placed["arrow"] = placed.get("arrow", 0) + 1


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors")

    clear = CC.Clearance(own_prefix=P, log=log)
    mats = build_materials()
    b = Batch()
    n = 0
    for ai, av in enumerate(CP.AVENUES):
        for ci, cr in enumerate(CP.CROSS_STREETS):
            one_junction(b, mats, av, cr, AVENUE_NAMES[ai], CROSS_NAMES[ci], clear)
            n += 1
    b.flush()
    log(f"junctions: {n}; placed: " + (", ".join(f"{k} {v}" for k, v in sorted(placed.items())) or "nothing"))
    log(f"skipped {clear.skipped} spots that were not clear; street-name texts: {len(TEXTS)}")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-1800:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass

