"""cl_gardens_white_box: Garden District H-S4 white-box dressing (job 254 of the office swarm).

SWARM.md job table, row 254, word for word:
"Cleanup: Garden District H-S4: windows, doors and detail on the white box"

unreal/Jobs/CLEANUP_NOTES.md heading, word for word:
"### Garden District: Plain white box building"
- **Where:** H-S4, x -100330..-91330, y -46500..-37500. Shots `10_sw_ring2_top.jpg`, `28_gardens_drone.jpg`.
- **What's wrong:** The building is a plain white box with no visible windows or detail.
- **Done looks like:** The building has windows, doors and material detail.

What it builds and where: on block H-S4 (ring 2 Garden District, x -100330..-91330,
y -46500..-37500) it finds the plain white box building at run time (the largest tall
blank mass on the block, whatever script made it) and dresses it, additions only, without
touching it: glass window bands with slim black mullions and stone sill/spandrel bands on
every clear face and floor, a stone base band and a crowning cornice, and on the front
face (toward the district centre) a real entrance - black portal frame, glass double
doors with brass pulls, a stone canopy with brass fascia and a glowing soffit, lantern
cubes, two warm downlights, entrance steps down to the ground, and two planted stone
planters flanking the door. Label prefix cl254x_, folder City/Cleanup/Gardens.

Rules this script keeps (RULES.md city build-out rules + the task SAFETY rules):
- Additions only. At the start it destroys only actors whose label starts with cl254x_,
  and nothing else. It never moves, rotates, rescales, re-materials, hides or edits any
  existing actor. Its "Removes" is nothing and it hides nothing.
- Every dressing zone is checked with city_clear.Clearance.is_clear first and claimed
  after; face-mounted trim sits strictly proud of the host wall (margin 0 so the host
  itself is not hit) and freestanding pieces use margin 30. Anything not clear is skipped
  and logged. Every piece stays inside H-S4.
- Engine shapes and existing materials only (a verified subset of r2_gardens.py's set).
  No new assets, no big files, no people, no real brands.
- The host is found, not guessed: the largest non-vegetation obstacle box at least
  1200 cm square in plan and 400 cm tall above the ground, centred inside H-S4. If none
  is found, or there is no ground, it logs that and ends cleanly.

Run in the live editor (PC session only):
    py "Scripts/cl_gardens_white_box.py"
Log: cl_gardens_white_box.txt next to this script.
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
import city_plan as CP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

P = "cl254x_"
FOLDER = "City/Cleanup/Gardens"
BLOCK = "H-S4"
BX0, BX1, BY0, BY1 = OP.block(BLOCK)
GARDEN_CENTRE = (-103330.0, -36000.0)  # district_plan.DISTRICTS["gardens"]["centre"]

# Existing materials only, first choice first. A key with no loadable path stops the run
# before anything is destroyed (every path below was checked in unreal/Content).
MATS = {
    "stone": ["/Game/City/Storefronts/MI/MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "glass_dark": ["/Game/City/Rooftops/M_Roof_Glass", "/Game/City/Storefronts/MI/MI_SF_Glass"],
    "glass_lit": ["/Game/City/Storefronts/MI/MI_SF_Panel_upper", "/Game/City/Shops/M_SHOP_WarmGlass"],
    "mullion": ["/Game/City/Storefronts/MI/MI_SF_BlackMetal", "/Game/City/StreetLife/M_Lifex_Black"],
    "black": ["/Game/City/StreetLife/M_Lifex_Black"],
    "brass": ["/Game/City/Storefronts/MI/MI_SF_BrassGold"],
    "glow": ["/Game/City/Signage/M_SGN_GlowWarm"],
    "planter": ["/Game/City/StreetLife/M_Lifex_PlanterStone"],
    "leaf": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_shrub_a"],
    "soil": ["/Game/City/StreetLife/M_Lifex_Soil"],
}

LOG = []
COUNT = {}
SKIPPED = []
M = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
SPHERE = "/Engine/BasicShapes/Sphere"


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only, first choice first (RULES checklist item 8)."""
    for key, paths in MATS.items():
        for i, path in enumerate(paths):
            if not eal.does_asset_exist(path):
                continue
            mat = unreal.load_asset(path)
            if mat is not None:
                M[key] = mat
                if i:
                    log(f"material {key}: first choice missing, using {path}")
                break
        if key not in M:
            raise RuntimeError(f"material key {key!r}: none of {paths} exists")


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material."""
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
            log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("glow", "lit", "glass")


class Batch:
    """Queues instances by (part label, mesh, material key); flush() makes one ISM actor per queue."""

    def __init__(self):
        self.q = {}
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0)

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def count(self):
        return sum(len(ts) for ts in self.q.values())

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor(f"{label}_{mk}_{mesh.rsplit('/', 1)[-1]}", mesh, M[mk], ts, shadow)
            n += len(ts)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.lights)} lights")
        self.q, self.lights = {}, []


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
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
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward (the face's outward normal), ly left along the face, absolute z."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, zc, rx, ry, rz, self.yaw + yaw)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


def sample_ground(clear, x, y):
    """Top z of what you'd stand on, or None over water / no hit."""
    z = clear.ground(x, y)
    if z is None or abs(z - CP.WATER_Z) <= 5.0:
        return None
    return z


def median(vals):
    s = sorted(vals)
    return s[len(s) // 2]


def find_hosts(clear):
    """The plain-box masses on H-S4: tall, wide, non-vegetation obstacle boxes centred in the block."""
    cands = []
    for i, (b, who) in enumerate(clear.boxes):
        if b is None:
            continue
        h = b[5] - b[4]
        if h < 400.0:
            continue
        w, d = b[1] - b[0], b[3] - b[2]
        if w < 1200.0 or d < 1200.0:
            continue
        cx, cy = (b[0] + b[1]) / 2.0, (b[2] + b[3]) / 2.0
        if not (BX0 + 800.0 < cx < BX1 - 800.0 and BY0 + 800.0 < cy < BY1 - 800.0):
            continue
        ref = clear.refs[i]
        if ref is not None and ref[3]:
            continue
        if who.startswith(P):
            continue
        blocked_by_water = any(b[0] < r[1] and r[0] < b[1] and b[2] < r[3] and r[2] < b[3]
                               for r in CC.WATER)
        if blocked_by_water:
            continue
        cands.append((b, who))
    hosts = []
    for b, who in cands:
        pts = [(b[0] - 300.0, (b[2] + b[3]) / 2.0), (b[1] + 300.0, (b[2] + b[3]) / 2.0),
               ((b[0] + b[1]) / 2.0, b[2] - 300.0), ((b[0] + b[1]) / 2.0, b[3] + 300.0)]
        gz = [z for z in (sample_ground(clear, x, y) for x, y in pts) if z is not None]
        if not gz:
            SKIPPED.append(f"{who}: no ground round it")
            continue
        g = median(gz)
        if b[4] <= g - 150.0:
            continue  # starts underground: a plinth or foundation, not the wall mass
        if b[5] - max(b[4], g) < 350.0:
            continue
        hosts.append({"box": b, "who": who, "gz": g, "area": (b[1] - b[0]) * (b[3] - b[2])})
    hosts.sort(key=lambda h: h["area"], reverse=True)
    return hosts[:3]


def face_zone(Y, plane, s0, s1, z0, z1, out0, out1):
    """Axis-aligned world box of a dressing strip on face Y (outward normal yaw)."""
    if Y == 0:
        return (plane + out0, plane + out1, s0, s1, z0, z1)
    if Y == 90:
        return (s0, s1, plane + out0, plane + out1, z0, z1)
    if Y == 180:
        return (plane - out1, plane - out0, s0, s1, z0, z1)
    return (s0, s1, plane - out1, plane - out0, z0, z1)


def dress_face(batch, clear, rng, H, Y, front, do_entry):
    """Windows, bands, base and cornice on one face of one host mass. Returns pieces placed."""
    hx0, hx1, hy0, hy1, hz0, hz1 = H["box"]
    wb, top = hz0, hz1
    if Y == 0:
        plane, s0, s1, ox, oy = hx1, hy0, hy1, hx1, (hy0 + hy1) / 2.0
    elif Y == 90:
        plane, s0, s1, ox, oy = hy1, hx0, hx1, (hx0 + hx1) / 2.0, hy1
    elif Y == 180:
        plane, s0, s1, ox, oy = hx0, hy0, hy1, hx0, (hy0 + hy1) / 2.0
    else:
        plane, s0, s1, ox, oy = hy0, hx0, hx1, (hx0 + hx1) / 2.0, hy0
    L = s1 - s0
    if L < 1200.0:
        SKIPPED.append(f"face {Y} of {H['who']} (face under 12 m)")
        return 0
    f = Frame(batch, ox, oy, 0.0, float(Y))
    made = 0

    zb = face_zone(Y, plane, s0, s1, wb + 120.0, top, 0.5, 45.0)
    if not clear.is_clear(*zb, margin=0.0, what=f"face {Y} trim {H['who']}"):
        SKIPPED.append(f"face {Y} of {H['who']} (blocked trim zone)")
        return 0
    clear.claim(*zb)

    nbays = max(1, int(round(L / 340.0)))
    while nbays > 1 and L / nbays - 150.0 < 90.0:
        nbays -= 1
    bay = L / nbays

    def glass_mk():
        return "glass_lit" if rng.random() < 0.35 else "glass_dark"

    def pane_row(z0, z1, skip_door):
        n = 0
        for k in range(nbays):
            c = -L / 2.0 + (k + 0.5) * bay
            if skip_door and abs(c) < 430.0:
                continue
            f.box("pane", glass_mk(), 2.5, c, z0, z1, 3.0, bay - 150.0)
            n += 1
        bump("panes", n)
        joints = [-L / 2.0 + k * bay for k in range(nbays + 1)]
        m = 0
        for j in joints:
            if skip_door and abs(j) < 430.0:
                continue
            f.box("mullion", "mullion", 4.5, j, z0, z1, 7.0, 14.0)
            m += 1
        bump("mullions", m)
        return n + m

    # ground-floor glass (taller, storefront-like)
    gtop = min(wb + 440.0, top - 60.0)
    skip_door = bool(front and do_entry)
    if gtop - (wb + 130.0) >= 150.0:
        made += pane_row(wb + 130.0, gtop, skip_door)
    # head band over the ground floor
    if top >= wb + 620.0:
        f.box("band_head", "stone", 2.25, 0.0, wb + 440.0, wb + 500.0, 2.5, L)
        made += 1
        bump("bands", 1)
    # upper floors: stone sill, glass, stone spandrel per floor
    zf = wb + 510.0
    while zf + 340.0 <= top - 60.0:
        f.box("band_sill", "stone", 2.25, 0.0, zf, zf + 70.0, 2.5, L)
        made += pane_row(zf + 74.0, zf + 276.0, False) + 1
        f.box("band_spandrel", "stone", 2.25, 0.0, zf + 280.0, zf + 340.0, 2.5, L)
        made += 1
        bump("bands", 2)
        zf += 340.0
    # crowning cornice at the wall top
    f.box("cornice", "stone", 16.0, 0.0, top - 45.0, top - 5.0, 30.0, L)
    made += 1
    bump("bands", 1)

    # stone base band (its own thin zone: a plinth may already cover the base)
    zb_base = face_zone(Y, plane, s0, s1, wb - 10.0, wb + 125.0, 1.0, 7.0)
    if clear.is_clear(*zb_base, margin=0.0, what=f"face {Y} base {H['who']}"):
        clear.claim(*zb_base)
        f.box("base", "stone", 4.0, 0.0, wb - 5.0, wb + 115.0, 6.0, L)
        made += 1
        bump("bands", 1)
    else:
        SKIPPED.append(f"face {Y} base of {H['who']} (plinth or paving covers it)")

    if front and do_entry:
        made += dress_entry(batch, clear, f, H, Y)
    return made


def dress_entry(batch, clear, f, H, Y):
    """The front entrance: portal, glass doors, canopy, steps, planters, lanterns, lights."""
    hx0, hx1, hy0, hy1, hz0, hz1 = H["box"]
    wb = hz0
    made = 0
    # ground at the door and the canopy posts
    door_xy = f.world(200.0, 0.0)
    gd_door = sample_ground(clear, *door_xy)
    if gd_door is None:
        gd_door = wb + 10.0
    if gd_door > wb + 10.0:
        SKIPPED.append(f"entrance of {H['who']} (ground over the threshold)")
        return 0
    if wb + 10.0 - gd_door > 200.0:
        SKIPPED.append(f"entrance of {H['who']} (threshold {wb + 10.0 - gd_door:.0f} cm over ground)")
        return 0
    ze = face_zone(Y, *face_plane_span(H, Y), wb - 5.0, wb + 540.0, 0.0, 420.0)
    if not clear.is_clear(*ze, margin=0.0, what=f"entrance {H['who']}"):
        SKIPPED.append(f"entrance of {H['who']} (blocked)")
        return 0
    clear.claim(*ze)

    # portal frame + glass double doors + brass pulls
    for s in (-325.0, 325.0):
        f.box("portal_post", "mullion", 6.0, s, wb + 10.0, wb + 430.0, 10.0, 50.0)
        made += 1
    f.box("portal_head", "mullion", 6.5, 0.0, wb + 430.0, wb + 490.0, 11.0, 700.0)
    made += 1
    for s in (-145.0, 145.0):
        f.box("door_glass", "glass_dark", 2.25, s, wb + 10.0, wb + 420.0, 2.5, 280.0)
        made += 1
    f.box("door_stile", "mullion", 3.0, 0.0, wb + 10.0, wb + 420.0, 4.0, 8.0)
    made += 1
    for s in (-25.0, 25.0):
        f.box("door_pull", "brass", 7.5, s, wb + 150.0, wb + 270.0, 5.0, 5.0)
        made += 1
    bump("portal", 7)

    # canopy slab, brass fascia, glowing soffit, lantern cubes, downlights
    f.box("canopy", "stone", 155.0, 0.0, wb + 505.0, wb + 521.0, 300.0, 780.0)
    f.box("canopy_fascia", "brass", 305.0, 0.0, wb + 501.0, wb + 521.0, 8.0, 780.0)
    f.box("canopy_soffit", "glow", 150.0, 0.0, wb + 502.0, wb + 504.0, 280.0, 720.0)
    made += 3
    for s in (-250.0, 250.0):
        f.box("lantern", "glow", 17.0, s, wb + 440.0, wb + 470.0, 8.0, 20.0)
        made += 1
    for i, s in enumerate((-150.0, 150.0)):
        f.light(f"canopy_light_{i}", 160.0, s, wb + 470.0, 500.0, 1300.0)
    # canopy posts stand on their own ground samples (world boxes, margin 30)
    for s in (-350.0, 350.0):
        wx, wy = f.world(290.0, s)
        gd = sample_ground(clear, wx, wy)
        if gd is None:
            SKIPPED.append(f"canopy post at {s:.0f} (no ground)")
            continue
        if not clear.is_clear(wx - 36.0, wx + 36.0, wy - 36.0, wy + 36.0, gd, wb + 505.0,
                              margin=30.0, what=f"canopy post {H['who']}"):
            SKIPPED.append(f"canopy post at {s:.0f} (blocked)")
            continue
        clear.claim(wx - 36.0, wx + 36.0, wy - 36.0, wy + 36.0, gd, wb + 505.0)
        batch.box("canopy_post", "mullion", wx, wy, (gd + wb + 505.0) / 2.0, 12.0, 12.0,
                  wb + 505.0 - gd, yaw=float(Y))
        made += 1
        bump("portal", 1)

    # steps down to the ground (or a threshold slab when near level)
    drop = wb + 10.0 - gd_door
    if drop > 25.0:
        n = max(1, int(math.ceil(drop / 20.0)))
        rise = drop / n
        for i in range(n):
            top_i = wb + 10.0 - i * rise
            f.box("step", "stone", 3.0 + i * 34.0 + 34.0, 0.0, top_i - 16.0, top_i, 68.0, 720.0)
            made += 1
        bump("steps", n)
    else:
        f.box("threshold", "stone", 43.0, 0.0, gd_door, wb + 10.0, 80.0, 720.0)
        made += 1
        bump("steps", 1)

    # flanking planters on their own ground
    for s in (-560.0, 560.0):
        wx, wy = f.world(170.0, s)
        gd = sample_ground(clear, wx, wy)
        if gd is None:
            SKIPPED.append(f"planter at {s:.0f} (no ground)")
            continue
        if not clear.is_clear(wx - 110.0, wx + 110.0, wy - 110.0, wy + 110.0, gd, gd + 260.0,
                              margin=30.0, what=f"planter {H['who']}"):
            SKIPPED.append(f"planter at {s:.0f} (blocked)")
            continue
        clear.claim(wx - 110.0, wx + 110.0, wy - 110.0, wy + 110.0, gd, gd + 260.0)
        batch.box("planter", "planter", wx, wy, gd + 35.0, 100.0, 100.0, 70.0, yaw=float(Y))
        batch.box("soil", "soil", wx, wy, gd + 63.0, 84.0, 84.0, 6.0, yaw=float(Y))
        batch.ell("shrub", "leaf", wx, wy, gd + 105.0, 40.0, 40.0, 45.0)
        made += 3
        bump("planters", 3)
    return made


def face_plane_span(H, Y):
    hx0, hx1, hy0, hy1, _hz0, _hz1 = H["box"]
    if Y == 0:
        return hx1, hy0, hy1
    if Y == 90:
        return hy1, hx0, hx1
    if Y == 180:
        return hx0, hy0, hy1
    return hy0, hx0, hx1


def run():
    load_materials()  # before anything is destroyed: a missing material stops the run intact
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    hosts = find_hosts(clear)
    log(f"hosts on {BLOCK}: " + (", ".join(f"{h['who']} {h['box'][1] - h['box'][0]:.0f}x"
                                          f"{h['box'][3] - h['box'][2]:.0f}x{h['box'][5] - h['box'][4]:.0f}cm"
                                          for h in hosts) or "none"))
    if not hosts:
        log(f"no white-box host found on {BLOCK}; nothing built")
        return

    batch = Batch()
    for idx, H in enumerate(hosts):
        rng = random.Random(OP.seed(f"{P}{BLOCK}-{idx}"))
        hx0, hx1, hy0, hy1, _hz0, _hz1 = H["box"]
        cx, cy = (hx0 + hx1) / 2.0, (hy0 + hy1) / 2.0
        dots = {0: GARDEN_CENTRE[0] - cx, 90: GARDEN_CENTRE[1] - cy,
                180: cx - GARDEN_CENTRE[0], 270: cy - GARDEN_CENTRE[1]}
        order = sorted(dots, key=lambda y: dots[y], reverse=True)
        total = 0
        for Y in order:
            total += dress_face(batch, clear, rng, H, Y, front=(Y == order[0]),
                                do_entry=(idx == 0 and Y == order[0]))
        log(f"host {H['who']}: {total} dressing pieces, faces {order}")
    batch.flush()
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")


def write_log():
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-2000:]}")
try:
    write_log()
except Exception:  # noqa: BLE001
    pass
