"""Bay boats, detail pass: the ten small boats in the bay become real motor yachts and day cruisers.

Derek's job (Ryan, Dec 9): "I'd like to focus on more details. ... the boats in the water?"
Replaces the bay_boat0..9 actors from tower_city_bay.py (same ten places, same yaw and length) with:
- one smooth hull per boat from a single generated mesh (SM_Boatd_Hull, a plan-view outline extruded with
  GeometryScript, flat transom, straight-ish sides, a curved taper to a sharp bow), scaled per boat, a fifth of its
  height below the water;
- a dark boot stripe: the same outline, 1 cm bigger in plan, 12 cm tall, at the waterline;
- a white deck, with teak only on the aft cockpit and a strip on the swim platform;
- a yacht cabin set back from the bow, a dark glass band, a hardtop overhanging the back on two steel posts, a raked
  windscreen, a mast, cleats and bow railings. Boats 0-3 get a swim platform at the transom.
The cargo ship is left alone.

Run in the live editor (no save step here: whoever reviews the result saves it):
    py "Scripts/bay_boats_detail.py"
Safe to re-run: destroys every boatd_* actor first, removes only bay_boat<digit>_* actors, then rebuilds.
Writes bay_boats_detail.txt next to this file: what was removed, what was made per boat, any error (traceback).

Units are cm, z is up. Water surface z -3750. Boat i at (x, y) with yaw in degrees, bow along +x turned by yaw.
The hull mesh /Game/Bay/BoatsDetail/SM_Boatd_Hull is 100 units long, 33 wide and 100 tall, transom at x 0, centred
on y 0, base at z 0. Each boat scales it: x = length/100, y = beam/33, z = height/100.
"""
import math
import os
import random
import re
import traceback

import unreal

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
CUBE, CYL = "/Engine/BasicShapes/Cube", "/Engine/BasicShapes/Cylinder"
PREFIX = "boatd"
FOLDER = "Bay/BoatsDetail"
WZ = -3750.0                 # water surface
GAME = "/Game/Bay"
HULL_MESH = GAME + "/BoatsDetail/SM_Boatd_Hull"
NAVY_PATH = GAME + "/M_Bay_BoatNavy"
MATS = {
    "white": GAME + "/M_Bay_BoatWhite",
    "grey": GAME + "/MI_Bay_Concrete",
    "glass": GAME + "/M_Bay_BoatGlass",
    "steel": GAME + "/M_Bay_Steel",
    "teak": GAME + "/MI_Bay_Boardwalk",
}
FALLBACK_NAVY = GAME + "/M_Bay_ShipHull"

# (x, y, yaw deg, length cm), same places as tower_city_bay.py boats()
BOATS = [(7000, 2000, 0, 1300), (7900, 1400, 0, 900), (8800, 2000, 0, 1100),
         (7300, -4500, 0, 1500), (8400, -3800, 0, 800), (9300, -4700, 0, 1000),
         (10500, 6900, 90, 1200), (13000, 3500, 40, 2200), (16500, -2500, 75, 1800), (19000, 11000, 20, 2600)]
COLOURS = ["white", "grey", "white", "navy", "white", "white", "navy", "grey", "white", "white"]
SWIM_PLATFORM = {0, 1, 2, 3}
RAKE = 25.0                  # windscreen rake, degrees (positive pitch: top leans back toward the stern)

LOG = []


def log(msg):
    LOG.append(str(msg))
    print("[boatd] " + str(msg))


# ------------------------------------------------------------------ geometry
def to_world(x, y, yaw, lx, ly):
    """Boat-local (lx forward, ly to port) to world, for a boat at (x, y) with yaw."""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    return x + c * lx - s * ly, y + s * lx + c * ly


HW = 16.5                    # half beam of the unit outline (33 wide)
TAPER_AT = 70.0              # the bow taper starts 70 units from the transom: the front 30% converges


def outline_half(x):
    """Half width of the unit outline at x (0 transom .. 100 bow tip): parallel sides, then a rounded
    ellipse-shaped taper that ends in a narrow rounded bow."""
    if x <= TAPER_AT:
        return HW
    return HW * math.cos(math.asin(min(1.0, (x - TAPER_AT) / (100.0 - TAPER_AT))))


def half_beam(t, beam):
    """Half the beam at t (0 = transom, 1 = bow tip), from the same outline the hull mesh uses."""
    return 0.5 * beam * outline_half(100.0 * t) / HW


def xform(wx, wy, z, yaw, sx, sy, sz, pitch=0.0):
    return unreal.Transform(unreal.Vector(wx, wy, z), unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def hull_outline():
    """Plan outline of the 100 x 33 unit hull, transom at x 0 (flat, square), bow tip at x 100. Sides parallel to
    x 70, then the front 30 percent converges on an ellipse-shaped curve to a narrow rounded bow (zero width at
    x 100 with a vertical tangent). 39 points, starboard side out, port side back."""
    back = [10.0 * i for i in range(8)]                                  # 0 .. 70
    angles = [(math.pi / 2) * k / 12 for k in range(1, 12)]              # 11 steps round the bow
    bow = [(TAPER_AT + 30.0 * math.sin(a), HW * math.cos(a)) for a in angles]
    right = [(x, -HW) for x in back] + [(x, -y) for x, y in bow] + [(100.0, 0.0)]
    left = [(x, y) for x, y in reversed(bow)] + [(x, HW) for x in reversed(back)]
    return [unreal.Vector2D(x, y) for x, y in right + left]


def make_hull_mesh():
    """SM_Boatd_Hull: the outline extruded 100 cm up. Replaces any earlier asset of that name."""
    if unreal.EditorAssetLibrary.does_asset_exist(HULL_MESH):
        unreal.EditorAssetLibrary.delete_asset(HULL_MESH)
    dm = unreal.DynamicMesh()
    unreal.GeometryScript_Primitives.append_simple_extrude_polygon(
        dm, unreal.GeometryScriptPrimitiveOptions(), unreal.Transform(), hull_outline(), 100.0, 0, True)
    opts = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
    res = unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm, HULL_MESH, opts)
    sm = res[0] if isinstance(res, tuple) else res
    if sm is None:
        raise RuntimeError("could not create " + HULL_MESH)
    return sm


# ------------------------------------------------------------------ instancing
class Parts:
    """Queues instances by key (one key = one part of one boat) and turns each queue into one ISM actor."""

    def __init__(self):
        self.q = {}

    def add(self, key, mesh, mat, t):
        self.q.setdefault(key, (mesh, mat, []))[2].append(t)

    def flush(self):
        counts = {}
        for key, (mesh, mat, ts) in self.q.items():
            ism_actor(f"{PREFIX}_{key}", mesh, mat, ts)
            counts[key] = len(ts)
        self.q = {}
        return counts


_sds = [None]


def ism_actor(label, mesh_path, mat, transforms):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh_path)
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root, new_class=unreal.InstancedStaticMeshComponent,
                                                             blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", True)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    return a


def spawn_mesh(label, sm, mat, loc, yaw, scale):
    """One static mesh actor (the hull mesh, scaled per boat)."""
    a = eas.spawn_actor_from_object(sm, loc, unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    a.set_actor_scale3d(scale)
    a.static_mesh_component.set_material(0, mat)
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    return a


# ------------------------------------------------------------------ boat parts (instanced)
def lbox(P, key, mat, boat, lx0, lx1, ly0, ly1, z0, z1):
    """An axis-aligned box in the boat's frame, placed and turned with the boat."""
    x, y, yaw = boat
    cx, cy = to_world(x, y, yaw, (lx0 + lx1) / 2, (ly0 + ly1) / 2)
    P.add(key, CUBE, mat, xform(cx, cy, (z0 + z1) / 2, yaw, abs(lx1 - lx0) / 100, abs(ly1 - ly0) / 100, abs(z1 - z0) / 100))


def panel(P, key, mat, boat, cx, cz, thick, width, length, pitch):
    """A flat panel standing in the boat's frame: centre at local x cx and world z cz, thin in x, `length` tall,
    tilted by pitch (positive pitch on a +x facing actor tilts its front up, so the top leans back)."""
    x, y, yaw = boat
    wx, wy = to_world(x, y, yaw, cx, 0.0)
    P.add(key, CUBE, mat, xform(wx, wy, cz, yaw, thick / 100, width / 100, length / 100, pitch))


def world_box(P, key, mat, wx, wy, z0, z1, yaw, dx, dy):
    P.add(key, CUBE, mat, xform(wx, wy, (z0 + z1) / 2, yaw, dx / 100, dy / 100, (z1 - z0) / 100))


def wcyl(P, key, mat, wx, wy, z0, z1, r):
    P.add(key, CYL, mat, xform(wx, wy, (z0 + z1) / 2, 0.0, r / 50, r / 50, (z1 - z0) / 100))


def build_boat(P, rng, i, boat, length, colour, swim, mats, hull_sm):
    x, y, yaw = boat
    B = length / 3.0                                   # beam a third of the length
    Hh = min(260.0, max(90.0, 0.11 * length))          # keel to deck line
    z_keel = WZ - 0.2 * Hh                              # a fifth of the hull below the water
    z_top = WZ + 0.8 * Hh                               # hull deck line
    zd = z_top + 2.0                                    # white deck top, 2 cm above the deck line
    k = lambda part: f"{i}_{part}"
    boat_label = lambda part: f"{PREFIX}_{i}_{part}"

    # hull: the smooth outline mesh, transom at the stern end of the boat
    hx, hy = to_world(x, y, yaw, -length / 2, 0.0)
    spawn_mesh(boat_label("hull"), hull_sm, mats[colour], unreal.Vector(hx, hy, z_keel), yaw,
               unreal.Vector(length / 100, B / 33, Hh / 100))
    # boot stripe: same outline, 1 cm bigger in plan, 12 cm tall, at the waterline
    sx, sy = to_world(x, y, yaw, -length / 2 - 1, 0.0)
    spawn_mesh(boat_label("stripe"), hull_sm, mats["glass"], unreal.Vector(sx, sy, WZ + 3), yaw,
               unreal.Vector((length + 2) / 100, (B + 2) / 33, 0.12))
    # white deck: same outline inset 3 percent, bottom buried in the hull, top 2 cm above the deck line
    dx_, dy_ = to_world(x, y, yaw, -length / 2 + 0.015 * length, 0.0)
    spawn_mesh(boat_label("deck"), hull_sm, mats["white"], unreal.Vector(dx_, dy_, z_top - 1), yaw,
               unreal.Vector(0.97 * length / 100, 0.97 * B / 33, 3 / 100))

    # teak cockpit on the rear 25 percent of the deck, 0.6 cm proud of the white deck
    lbox(P, k("cockpit"), mats["teak"], boat, -length / 2 + 0.015 * length, -length / 2 + 0.25 * length,
         -0.45 * B, 0.45 * B, zd - 1, zd + 0.6)

    # cabin: front set back from the bow by 35 percent of the length, taller (0.11 length)
    ch = 0.11 * length
    cx1 = length / 2 - 0.35 * length                    # cabin front, local x
    cab_len = length * (0.30 + rng.uniform(-0.03, 0.03))
    cx0 = cx1 - cab_len                                 # cabin back
    chw = 0.30 * B
    # body (white), dark glass band wrapping it, hardtop overhanging the back by 10 percent of the cabin length
    lbox(P, k("cabin"), mats["white"], boat, cx0, cx1, -chw, chw, zd - 1, zd + 0.84 * ch)
    lbox(P, k("glass"), mats["glass"], boat, cx0 - 1.5, cx1 + 1.5, -chw - 1.5, chw + 1.5, zd + 0.40 * ch, zd + 0.80 * ch)
    roof_back = cx0 - 0.10 * cab_len
    lbox(P, k("roof"), mats["white"], boat, roof_back, cx1 + 3, -chw - 3, chw + 3, zd + 0.82 * ch, zd + ch)
    # two thin steel posts carry the overhang, behind the cabin, under the roof
    for sgn in (-1, 1):
        px, py = to_world(x, y, yaw, cx0 - 0.05 * cab_len, sgn * (chw - 2))
        wcyl(P, k("rpost"), mats["steel"], px, py, zd - 1, zd + 0.82 * ch, 1.0)
    # raked windscreen: top edge at the roof front, leaning back toward the stern
    ps = math.radians(RAKE)
    wlen = 0.42 * ch
    top_x, top_z = cx1 + 2.0, zd + 0.80 * ch
    ctr_x = top_x + 0.5 * wlen * math.sin(ps)
    ctr_z = top_z - 0.5 * wlen * math.cos(ps)
    panel(P, k("screen"), mats["glass"], boat, ctr_x, ctr_z, 1.5, 1.7 * chw, wlen, RAKE)
    # mast on the roof
    mxl = (roof_back + cx1 + 3) / 2
    mx, my = to_world(x, y, yaw, mxl, 0.0)
    wcyl(P, k("mast"), mats["steel"], mx, my, zd + ch - 1, zd + ch + max(60.0, 0.6 * ch), 1.2)

    # two cleats near the transom
    for sgn in (-1, 1):
        lbox(P, k("cleat"), mats["steel"], boat, -0.43 * length, -0.43 * length + 8, sgn * 0.11 * length - 3,
             sgn * 0.11 * length + 3, zd - 1, zd + 2.5)

    # bow railing: posts on both sides and a top rail between them
    rail_h = max(40.0, 0.65 * ch)
    posts = {}
    for sgn in (-1, 1):
        posts[sgn] = []
        for t in (0.60, 0.72, 0.84, 0.94):
            lx = -length / 2 + t * length
            ly = sgn * 0.92 * half_beam(t, B)
            posts[sgn].append((lx, ly))
            wx, wy = to_world(x, y, yaw, lx, ly)
            wcyl(P, k("post"), mats["steel"], wx, wy, zd - 1, zd + rail_h, 1.2)
        for (lx0, ly0), (lx1, ly1) in zip(posts[sgn], posts[sgn][1:]):
            wx, wy = to_world(x, y, yaw, (lx0 + lx1) / 2, (ly0 + ly1) / 2)
            seg = math.hypot(lx1 - lx0, ly1 - ly0)
            seg_yaw = yaw + math.degrees(math.atan2(ly1 - ly0, lx1 - lx0))
            world_box(P, k("rail"), mats["steel"], wx, wy, zd + rail_h - 0.8, zd + rail_h + 0.8, seg_yaw, seg + 1.0, 1.6)

    # swim platform at the transom: white, with a teak strip on top
    if swim:
        lbox(P, k("swim"), mats["white"], boat, -length / 2 - 45, -length / 2 + 30, -0.25 * B, 0.25 * B,
             WZ - 0.1 * Hh, WZ + 0.12 * Hh)
        lbox(P, k("swimstrip"), mats["teak"], boat, -length / 2 - 45, -length / 2 + 30, -0.15 * B, 0.15 * B,
             WZ + 0.12 * Hh - 1, WZ + 0.12 * Hh + 1)


def navy_material():
    """M_Bay_BoatNavy: a plain navy base colour, made once. Falls back to M_Bay_ShipHull if that cannot be made."""
    m = unreal.load_asset(NAVY_PATH)
    if m is not None:
        return m, "existing M_Bay_BoatNavy"
    try:
        tools = unreal.AssetToolsHelpers.get_asset_tools()
        mel = unreal.MaterialEditingLibrary
        m = tools.create_asset("M_Bay_BoatNavy", GAME, unreal.Material, unreal.MaterialFactoryNew())
        c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
        c.set_editor_property("constant", unreal.LinearColor(0.02, 0.07, 0.16, 1.0))
        mel.connect_material_property(c, "", unreal.MaterialProperty.MP_BASE_COLOR)
        mel.recompile_material(m)
        return m, "created M_Bay_BoatNavy"
    except Exception:  # noqa: BLE001
        log("could not make M_Bay_BoatNavy, using M_Bay_ShipHull:\n" + traceback.format_exc())
        return unreal.load_asset(FALLBACK_NAVY), "fallback M_Bay_ShipHull"


def clear_old():
    """Destroy every boatd_ actor, then every bay_boat<digit>_ actor (and nothing else)."""
    acts = eas.get_all_level_actors()
    mine = [a for a in acts if a.get_actor_label().startswith(PREFIX + "_")]
    pat = re.compile(r"^bay_boat\d+_")
    old = [a for a in acts if pat.match(a.get_actor_label())]
    for a in mine + old:
        eas.destroy_actor(a)
    return len(mine), len(old)


PIER_MARGIN = 40.0           # cm between a hull and a pier or dock edge


def pier_boxes():
    """Plan-view bounds (xmin, xmax, ymin, ymax, label) of every bay_pier* and bay_dock* actor. Read only."""
    boxes = []
    for a in eas.get_all_level_actors():
        lab = a.get_actor_label()
        if lab.startswith("bay_pier") or lab.startswith("bay_dock"):
            origin, extent = a.get_actor_bounds(False)
            boxes.append((origin.x - extent.x, origin.x + extent.x, origin.y - extent.y, origin.y + extent.y, lab))
    return boxes


def hull_aabb(x, y, yaw, length, beam, aft=0.0):
    """Plan-view box that holds the boat's rectangle (conservative for the pointed bow); aft pads the stern end."""
    pts = [to_world(x, y, yaw, lx, ly) for lx in (-length / 2 - aft, length / 2) for ly in (-beam / 2, beam / 2)]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs), max(xs), min(ys), max(ys)


def clear_of_piers(x, y, yaw, length, beam, boxes, aft=0.0):
    """Shift the boat sideways (its own port or starboard, the smaller shift first, 10 cm steps) until its footprint
    is PIER_MARGIN clear of every pier or dock box. Returns (x, y, shift_cm, hit_label or None)."""
    if not boxes:
        return x, y, 0.0, None
    hit_label = None
    for step in range(0, 4001, 10):
        for sgn in ((1,) if step == 0 else (1, -1)):
            ly = sgn * step
            wx, wy = to_world(x, y, yaw, 0.0, ly)
            ax0, ax1, ay0, ay1 = hull_aabb(wx, wy, yaw, length, beam, aft)
            blocked = None
            for bx0, bx1, by0, by1, lab in boxes:
                if (ax1 > bx0 - PIER_MARGIN and ax0 < bx1 + PIER_MARGIN
                        and ay1 > by0 - PIER_MARGIN and ay0 < by1 + PIER_MARGIN):
                    blocked = lab
                    break
            if blocked is None:
                return wx, wy, float(ly), hit_label
            hit_label = hit_label or blocked
    raise RuntimeError(f"no clear spot within 40 m of ({x}, {y})")


def main():
    mine, old = clear_old()
    log(f"destroyed {mine} boatd_ actors (earlier run) and {old} bay_boat actors")
    if old == 0 and mine == 0:
        raise RuntimeError("no bay_boat<digit>_ actors found on a first run: the bay (tower_city_bay.py) must be built first")

    mats = {}
    for key, path in MATS.items():
        m = unreal.load_asset(path)
        if m is None:
            raise RuntimeError("missing material " + path)
        mats[key] = m
    navy, how = navy_material()
    if navy is None:
        raise RuntimeError("no navy material: neither M_Bay_BoatNavy nor M_Bay_ShipHull loads")
    mats["navy"] = navy
    log(f"navy: {how}")

    hull_sm = make_hull_mesh()
    log(f"made {HULL_MESH} (outline {len(hull_outline())} points, extruded 100 cm)")

    boxes = pier_boxes()
    log(f"pier and dock boxes read: {len(boxes)} ({', '.join(b[4] for b in boxes) or 'none'})")
    placed = []
    for i, (x, y, yaw, length) in enumerate(BOATS):
        aft = 50.0 if i in SWIM_PLATFORM else 0.0          # the swim platform reaches 45 cm past the transom
        wx, wy, shift, hit = clear_of_piers(x, y, yaw, length, length / 3.0, boxes, aft)
        if shift:
            log(f"boat {i} moved {shift:+.0f} cm sideways from ({x}, {y}) to ({wx:.0f}, {wy:.0f}) to clear {hit}")
        placed.append((wx, wy, yaw, length))

    P = Parts()
    rng = random.Random(9)
    for i, (x, y, yaw, length) in enumerate(placed):
        build_boat(P, rng, i, (x, y, yaw), length, COLOURS[i], i in SWIM_PLATFORM, mats, hull_sm)
    counts = P.flush()

    total_actors = 0
    total_inst = 0
    for i, (x, y, yaw, length) in enumerate(placed):
        parts = {key[len(f"{i}_"):]: n for key, n in counts.items() if key.startswith(f"{i}_")}
        parts.update({"hull": 1, "stripe": 1, "deck": 1})     # the three mesh actors
        actors = len(parts)
        inst = sum(parts.values())
        total_actors += actors
        total_inst += inst
        log(f"boat {i} at ({x}, {y}) yaw {yaw}, length {length} cm, beam {length / 3:.0f} cm, "
            f"height {min(260.0, max(90.0, 0.11 * length)):.0f} cm, {COLOURS[i]} hull, "
            f"swim platform {'yes' if i in SWIM_PLATFORM else 'no'}: {actors} actors, {inst} instances; "
            + ", ".join(f"{p} {n}" for p, n in sorted(parts.items())))
    log(f"made {total_actors} actors ({total_inst} instances) for 10 boats; the cargo ship is untouched")


try:
    _base = os.path.splitext(__file__)[0]
except NameError:
    _base = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "Scripts", "bay_boats_detail")

try:
    main()
except Exception:  # noqa: BLE001
    LOG.append("ERROR:\n" + traceback.format_exc())
    print("[boatd] ERROR\n" + traceback.format_exc())
    raise
finally:
    with open(_base + ".txt", "w", encoding="utf-8") as f:
        f.write("\n".join(LOG) + "\n")
