"""Job 214, cl_dt_dead_ends: Downtown streets that run straight into raw hillsides.

Ryan (Dec 13, CLEANUP_NOTES.md): "Downtown: Streets run straight into raw hillsides."
Where: (1) avenue x -19330..-16330 at its north end (y 25500);
(2) the north edge road at its west end (about x -43000).
What's wrong: both streets end at a bare hill with no turn, junction or wall.
Done looks like: each street either carries on as a road or ends in a finished
junction or turning place.

What it builds (label prefix cl214x_, folder City/Cleanup/Downtown):
- Site A (avenue A north end): closes the open north side of the avenue / north
  edge junction with a granite kerb across the mouth, a concrete footway link
  joining both sidewalks, a granite retaining end wall with coping and a steel
  railing against the hill, tactile paving, a limit line, and a planted soil
  bed with leafy shrubs and one street tree behind
  the wall so the hill reads finished, not raw.
- Site B (north edge road west end, at the west mouth of the avenue C-D
  junction): the same kit turned 90 degrees: kerb, footway link, retaining end
  wall with coping and railing, tactile paving, stop paint, and planting
  behind the wall.
All dimensions match the downtown cross-section in city_grid.py (asphalt top
-3798, kerb/footway top -3783, 25 cm kerbs, 40 cm coping, 80 cm tactile band).
Every piece is checked with city_clear.Clearance first and skipped with a log
line when blocked; wall tops adapt to the hill ground so nothing is buried.

Run in the live editor (PC session only, after city_grid.py, whose materials
and cross-section it reuses; it makes no new assets):
    py "Scripts/cl_dt_dead_ends.py"
Log: cl_dt_dead_ends.txt next to this script. Safe to run again: it destroys
every cl214x_ actor first, then rebuilds.
"""

import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

P = "cl214x_"
FOLDER = "City/Cleanup/Downtown"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

ASPH = -3798.0        # downtown asphalt top (city_grid.py)
SW = -3783.0          # kerb / footway top (15 cm reveal)
PAINT_UP = 0.5        # paint top above the asphalt
MARGIN = 50.0         # clearance margin (cm)

L = []
counts = {}


def log(msg):
    L.append(str(msg))


def bump(key, n=1):
    counts[key] = counts.get(key, 0) + n


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]


def ism_actor(label, sm, mat_list, transforms, shadow=True):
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
    comp.set_editor_property("cast_shadow", shadow)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("paint_white", "paint_yellow")


class Batch:
    """Queues instances by part key; flush() spawns one instanced actor each."""

    def __init__(self):
        self.q = {}

    def add(self, key, mesh, mat, t, shadow=True):
        self.q.setdefault(key, (mesh, mat, [], shadow))[2].append(t)

    def box(self, key, x0, x1, y0, y1, z0, z1, mat, yaw=0.0, shadow=True):
        if abs(x1 - x0) < 0.05 or abs(y1 - y0) < 0.05 or abs(z1 - z0) < 0.05:
            return
        self.add(key, CUBE, mat, xform((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, yaw,
                                       abs(x1 - x0) / 100, abs(y1 - y0) / 100, abs(z1 - z0) / 100), shadow)

    def cyl(self, key, x, y, z0, z1, r, mat):
        if z1 - z0 < 0.05 or r < 0.05:
            return
        self.add(key, CYL, mat, xform(x, y, (z0 + z1) / 2, 0.0, r / 50, r / 50, (z1 - z0) / 100))

    def ell(self, key, x, y, z, rx, ry, rz, mat, yaw=0.0):
        if min(rx, ry, rz) < 0.05:
            return
        self.add(key, SPHERE, mat, xform(x, y, z, yaw, rx / 50, ry / 50, rz / 50))

    def flush(self):
        n = 0
        for key, (mesh, mat, ts, shadow) in sorted(self.q.items()):
            ism_actor(key, mesh, [mat], ts, shadow and key not in NO_SHADOW)
            n += len(ts)
            bump("inst_" + key, len(ts))
        k = len(self.q)
        self.q = {}
        log("instanced %d pieces in %d actors" % (n, k))
        return n


def load_assets():
    missing = []

    def need(path):
        a = unreal.load_asset(path)
        if a is None:
            missing.append(path)
        return a

    M = {
        "walk": need("/Game/City/Grid/MI_Grid_WalkX"),
        "granite": need("/Game/City/Grid/MI_Grid_Granite"),
        "soil": need("/Game/City/Grid/MI_Grid_Soil"),
        "shrub": need("/Game/City/Grid/MI_Grid_Shrub"),
        "leaf_mid": need("/Game/City/Traffic/M_Traf_LeafMid"),
        "leaf_deep": need("/Game/City/Traffic/M_Traf_LeafDeep"),
        "leaf_light": need("/Game/City/Traffic/M_Traf_LeafLight"),
        "bark": need("/Game/City/Traffic/M_Traf_Bark"),
        "white": need("/Game/City/Grid/MI_Grid_PaintWhite"),
        "tactile": need("/Game/City/Grid/MI_Grid_Tactile"),
        "dark": need("/Game/City/Furniture/M_Furn_DarkMetal"),
    }
    if missing:
        raise RuntimeError("missing assets: " + ", ".join(missing))
    return M


def near(a, b, tol):
    return abs(a - b) <= tol


def shrub(B, M, clear, x, y, seed, what):
    """A leafy (not ball-like) shrub: soil mound plus three overlapping lumps
    in two greens. Skipped unless the whole 160 cm footprint is clear."""
    g = clear.ground(x, y)
    if g is None:
        log("skip %s: no ground" % what)
        return False
    r = 80.0
    if not clear.is_clear(x - r, x + r, y - r, y + r, g - 20.0, g + 170.0, MARGIN, what):
        return False
    B.ell("soil_mound", x, y, g + 8.0, 85.0, 85.0, 22.0, M["soil"])
    import random as _random
    rng = _random.Random(seed)
    mats = [M["shrub"], M["leaf_mid"], M["leaf_deep"]]
    for k in range(3):
        ox = rng.uniform(-38.0, 38.0)
        oy = rng.uniform(-38.0, 38.0)
        rad = rng.uniform(38.0, 62.0)
        B.ell("shrub_lump", x + ox, y + oy, g + 30.0 + k * 22.0 + rng.uniform(0.0, 12.0),
              rad, rad * rng.uniform(0.85, 1.0), rad * 0.75, mats[k % 3], rng.uniform(0, 360))
    clear.claim(x - r, x + r, y - r, y + r, g - 20.0, g + 170.0)
    bump("shrubs")
    return True


def tree(B, M, clear, x, y, seed, what):
    """One small street tree: flared trunk plus a crown of seven overlapping
    leaf clusters in three greens (no single ball)."""
    g = clear.ground(x, y)
    if g is None:
        log("skip %s: no ground" % what)
        return False
    r = 260.0
    H = 640.0
    if not clear.is_clear(x - r, x + r, y - r, y + r, g - 20.0, g + H + 260.0, MARGIN, what):
        return False
    import random as _random
    rng = _random.Random(seed)
    B.cyl("tree_trunk", x, y, g - 10.0, g + 90.0, 22.0, M["bark"])
    B.cyl("tree_trunk", x + rng.uniform(-14.0, 14.0), y + rng.uniform(-14.0, 14.0),
          g + 80.0, g + H, 13.0, M["bark"])
    mats = [M["shrub"], M["leaf_mid"], M["leaf_deep"], M["leaf_light"]]
    crown = [(0.0, 0.0, 150.0, 190.0), (150.0, 40.0, 60.0, 140.0), (-140.0, 60.0, 80.0, 135.0),
             (40.0, -150.0, 70.0, 140.0), (-60.0, -140.0, 90.0, 130.0),
             (60.0, 120.0, 210.0, 130.0), (-40.0, -30.0, 250.0, 150.0)]
    for k, (ox, oy, oz, rad) in enumerate(crown):
        B.ell("tree_crown", x + ox, y + oy, g + H + oz, rad, rad * 0.9, rad * 0.8,
              mats[k % 4], rng.uniform(0, 360))
    clear.claim(x - r, x + r, y - r, y + r, g - 20.0, g + H + 260.0)
    bump("trees")
    return True


def build_end(B, M, clear, ax, fixed_c, hc, hb, mouth, beyond, what_prefix):
    """Finish one dead street end. The road runs along axis ax ('x' or 'y')
    with centre line fixed_c, carriageway half hc and reserve half hb; the
    street's asphalt ends at `mouth` and the hill lies `beyond` it (beyond is
    +1 for the +s side, -1 for the -s side). All street heights are the
    downtown ones (ASPH, SW) so new work butts flush to the old."""
    if ax == "y":
        def R(s, v):
            return (fixed_c + v, s)
    else:
        def R(s, v):
            return (s, fixed_c + v)

    def rect(s0, s1, v0, v1):
        (x0, y0), (x1, y1) = R(s0, v0), R(s1, v1)
        return (min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1))

    # sample the ground just beyond the mouth; the wall adapts to the hill
    cx, cy = R(mouth + beyond * 500.0, 0.0)
    g_wall = clear.ground(cx, cy)
    mx, my = R(mouth - beyond * 300.0, 0.0)
    g_mouth = clear.ground(mx, my)
    if g_wall is None and g_mouth is None:
        log("skip %s: no ground at either sample" % what_prefix)
        return
    if g_wall is None:
        g_wall = g_mouth
    if g_mouth is None:
        g_mouth = g_wall

    wall_top = max(SW + 15.0, g_wall + 60.0)
    wall_bot = min(ASPH - 20.0, g_wall - 100.0)

    # 1. retaining end wall across the whole reserve, just beyond the mouth
    s0, s1 = mouth + beyond * 30.0, mouth + beyond * 400.0
    x0, x1, y0, y1 = rect(s0, s1, -hb, hb)
    what = "%s end wall" % what_prefix
    if clear.is_clear(x0, x1, y0, y1, wall_bot, wall_top + 130.0, MARGIN, what):
        B.box("end_wall", x0, x1, y0, y1, wall_bot, wall_top, M["granite"])
        # coping slab: 40 cm wider each side, 15 cm tall on the wall top
        (sx0, sy0), (sx1, sy1) = R(s0, -hb - 40.0), R(s1, hb + 40.0)
        B.box("end_coping", min(sx0, sx1), max(sx0, sx1), min(sy0, sy1), max(sy0, sy1),
              wall_top, wall_top + 15.0, M["granite"])
        # shallow pilasters every 3 m break the 30 m face (8 cm proud of the
        # street-side face, same granite: the offset faces read as shadow
        # joints, not flat render)
        v = -hb + 150.0
        while v < hb - 100.0:
            (px0, py0), (px1, py1) = R(s0 - beyond * 8.0, v - 30.0), R(s0, v + 30.0)
            B.box("end_pilaster", min(px0, px1), max(px0, px1), min(py0, py1), max(py0, py1),
                  wall_bot + 40.0, wall_top, M["granite"])
            v += 300.0
        # steel railing on the coping: posts every 150 cm, two bars that run
        # along the wall (the v direction), 5 cm square
        nposts = max(2, int(round((2 * hb) / 150.0)) + 1)
        s_bar = s1 - beyond * 60.0
        for k in range(nposts):
            v = -hb + (2 * hb) * k / (nposts - 1)
            px, py = R(s_bar, v)
            B.box("rail_post", px - 3.0, px + 3.0, py - 3.0, py + 3.0,
                  wall_top + 15.0, wall_top + 120.0, M["dark"])
        (bx0, by0), (bx1, by1) = R(s_bar, -hb), R(s_bar, hb)
        for h in (120.0, 70.0):
            z0, z1 = wall_top + 15.0 + h - 2.5, wall_top + 15.0 + h + 2.5
            if ax == "y":
                B.box("rail_bar_%d" % int(h), min(bx0, bx1), max(bx0, bx1),
                      s_bar - 2.5, s_bar + 2.5, z0, z1, M["dark"])
            else:
                B.box("rail_bar_%d" % int(h), s_bar - 2.5, s_bar + 2.5,
                      min(by0, by1), max(by0, by1), z0, z1, M["dark"])
        clear.claim(x0, x1, y0, y1, wall_bot, wall_top + 130.0)
        bump("end_walls")
    else:
        log("skip %s end wall coping/railing: wall blocked so they go too" % what_prefix)
        return

    # 2. kerb across the carriageway mouth (only where the street is at grade).
    # Inset 15 cm from the side kerb lines so it butts to them without sharing
    # a face, and clear of the footway link below.
    if near(g_mouth, ASPH, 120.0):
        ks0, ks1 = mouth - beyond * 130.0, mouth - beyond * 105.0
        x0, x1, y0, y1 = rect(ks0, ks1, -hc + 15.0, hc - 15.0)
        what = "%s mouth kerb" % what_prefix
        if clear.is_clear(x0, x1, y0, y1, ASPH - 30.0, SW + 30.0, MARGIN, what):
            B.box("mouth_kerb", x0, x1, y0, y1, SW - 30.0, SW, M["granite"])
            clear.claim(x0, x1, y0, y1, ASPH - 30.0, SW + 30.0)
            bump("mouth_kerbs")
    else:
        log("skip %s mouth kerb: mouth ground %.0f too far from street %.0f"
            % (what_prefix, g_mouth, ASPH))

    # 3. footway link joining both sidewalks across the end. It butts against
    # the mouth kerb (no shared volume) and sits 0.5 cm proud of the old
    # footway tops so a repaved cap never flickers against them.
    if near(g_mouth, SW, 150.0):
        fs0, fs1 = mouth - beyond * 400.0, mouth - beyond * 130.0
        x0, x1, y0, y1 = rect(fs0, fs1, -hb, hb)
        what = "%s footway link" % what_prefix
        if clear.is_clear(x0, x1, y0, y1, SW - 60.0, SW + 120.0, MARGIN, what):
            B.box("footway_link", x0, x1, y0, y1, SW - 35.0, SW + 0.5, M["walk"])
            # tactile band at the mouth side of the link
            ts0, ts1 = mouth - beyond * 400.0, mouth - beyond * 320.0
            tx0, tx1, ty0, ty1 = rect(ts0, ts1, -200.0, 200.0)
            B.box("tactile_end", tx0, tx1, ty0, ty1, SW + 0.5, SW + 2.5, M["tactile"])
            clear.claim(x0, x1, y0, y1, SW - 60.0, SW + 120.0)
            bump("footway_links")
    else:
        log("skip %s footway link: mouth ground %.0f too far from footway %.0f"
            % (what_prefix, g_mouth, SW))

    # 4. paint: a transverse limit line just before the kerb. It sits inside
    # the last 170 cm before the mouth, clear of the junction's own dashes
    # (they stop 900 cm out), stop bars and zebra bands. No centre lines:
    # they would run through the junction zebra bands at the same height.
    if near(g_mouth, ASPH, 60.0):
        ps0, ps1 = mouth - beyond * 170.0, mouth - beyond * 130.0
        x0, x1, y0, y1 = rect(ps0, ps1, -735.0, 735.0)
        what = "%s limit line" % what_prefix
        if clear.is_clear(x0, x1, y0, y1, ASPH - 10.0, ASPH + 30.0, 0.0, what):
            B.box("paint_white", x0, x1, y0, y1, ASPH - 0.2, ASPH + PAINT_UP, M["white"], shadow=False)
            clear.claim(x0, x1, y0, y1, ASPH - 10.0, ASPH + 30.0)
            bump("limit_lines")
    else:
        log("skip %s paint: mouth ground %.0f too far from asphalt %.0f"
            % (what_prefix, g_mouth, ASPH))

    # 5. planting behind the wall: soil bed, shrubs, one tree
    bx0, bx1 = mouth + beyond * 450.0, mouth + beyond * 1250.0
    seed_base = 2140 + (0 if ax == "y" else 500)
    spots = [(0.30, -hb + 600.0, "bed shrub west"), (0.55, 0.0, "bed shrub middle"),
             (0.80, hb - 600.0, "bed shrub east")]
    for frac, v, nm in spots:
        s = bx0 + (bx1 - bx0) * frac
        px, py = R(s, v)
        shrub(B, M, clear, px, py, seed_base + int(frac * 100) + int(v), "%s %s" % (what_prefix, nm))
    tx, ty = R(mouth + beyond * 850.0, (-hb + 300.0) if beyond > 0 else (hb - 300.0))
    tree(B, M, clear, tx, ty, seed_base + 77, "%s bed tree" % what_prefix)


def main():
    log("cl_dt_dead_ends: finish two streets that run into raw hillsides")
    removed = 0
    for a in list(ea.get_all_level_actors()):
        try:
            if a.get_actor_label().startswith(P):
                ea.destroy_actor(a)
                removed += 1
        except Exception:  # noqa: BLE001
            continue
    log("removed %d own actors (prefix %s)" % (removed, P))

    M = load_assets()
    clear = CC.Clearance(own_prefix=P, log=log)

    B = Batch()

    # Site A: avenue x -19330..-16330 (centre -17830, carriageway half 1000,
    # reserve half 1500) ends at its north end y 25500; hill beyond (+y).
    build_end(B, M, clear, "y", -17830.0, 1000.0, 1500.0, 25500.0, 1.0, "site A avenue-A north")

    # Site B: north edge road (centre y 24000, carriageway half 1000, reserve
    # half 1500) ends at x -43330, the west edge of the avenue C-D junction;
    # the dirt-covered leg (job 211) west of there is the hill it runs into.
    build_end(B, M, clear, "x", 24000.0, 1000.0, 1500.0, -43330.0, -1.0, "site B north-edge west")

    B.flush()
    for k in sorted(counts):
        log("%s: %d" % (k, counts[k]))
    log("skipped spots: %d" % clear.skipped)
    log("done")


try:
    main()
except Exception:
    log(traceback.format_exc())
    raise
finally:
    with open(LOG_PATH, "w") as f:
        f.write("\n".join(L) + "\n")
