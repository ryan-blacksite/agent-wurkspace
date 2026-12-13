"""night_ring3: night lights for ring 3 (job 338 of the office swarm).

SWARM.md row 338, word for word:
"Night lights for ring 3: string lights over patios, uplit palms and trees, lit pool edges, lanterns, warm window glow on hangout spots"
Label prefix nl338x_, folder City/Night/Ring3.

SWARM.md "Wonders and night lights (327-338, Dec 13): add-only" as it applies here:
- Add only (never tear out, move or re-material a built piece); every spot checked with Scripts/city_clear.py.
- Lights for the hangout spots in ring 3 (the districts in district_plan.DISTRICTS named in the row:
  lakeside, campus, estates, fashion, market, music, cinema, resort).
- Festoon strings between posts over patios and terraces, uplights at the foot of palms and trees,
  lit edges on pools and water features, lanterns on paths, and a warm emissive glow on windows of
  bars and restaurants that read flat at night. Lights cast no shadows, and at most 150 real light
  actors; the rest is emissive. No final pass (Ryan's hold).

Where the lights go (nothing guessed):
- Anchors are the hangout, amenity and district-building actors already in the level in each ring 3
  district (hang_ 282-289 prefixes hlkx_/hcpx_/hesx_/hfsx_/hmkx_/hmux_/hcnx_/hrsx_, amenity amlkx_/amesx_,
  district lakx_/cmpx_/estx_/fshx_/mktx_/musx_/cinx_/rsrx_/bchrx_), up to 6 per district, hangouts first.
  A district with nothing built yet logs that and gets nothing.
- At each anchor: one festoon strand between two slim posts over the patio (catenary bulbs on a wire,
  one warm point light at its centre), two in-ground uplights with shadowless spotlights aimed at the
  nearest palms/trees (or up at the venue when no tree is near), three lantern bollards along the path,
  one double-faced warm glow board (menu/welcome board glow facing the path), and, when a pool/lagoon
  actor stands within 45 m, emissive edge discs round its deck perimeter.
- Every group passes clear.is_clear before it is built and is claimed after, so nothing lands in lanes,
  doors, stairs, other venues or buildings. Real-light budget: 48 spotlights + 48 point lights max.

Run in the live editor (PC session only):
    py "Scripts/night_ring3.py"
Log: night_ring3.txt next to this script.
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

P = "nl338x_"
FOLDER = "City/Night/Ring3"
ASSETS = "/Game/City/Night/Ring3"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

MI = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
MATS = {
    "post": MI + "MI_SF_BlackMetal",     # slim posts, uplight bodies, lantern posts
    "stone": MI + "MI_SF_StoneLight",    # lantern bases, uplight surrounds
    "brass": MI + "MI_SF_BrassGold",     # lantern collars and caps
    "bulb": LX + "M_Lifex_BulbWarm",     # festoon bulbs (emissive warm)
    "wire": LX + "M_Lifex_Wire",         # catenary wire
    "lens": MI + "MI_SF_WarmDisc",       # uplight lenses (emissive)
    "glow": MI + "MI_SF_DrumGlow",       # glow-board faces (emissive warm)
    "amber": MI + "MI_SF_Amber",         # lantern globes (emissive amber)
}

# ring 3 districts (district_plan.DISTRICTS) with the actor prefixes that anchor lights there:
# hangout jobs 282-289, amenities, district buildings, resort beach club.
DISTRICTS = {
    "lakeside": {"centre": (-30000.0, 96000.0), "fix": ("hlkx_", "amlkx_", "lakx_")},
    "campus": {"centre": (-72000.0, 96000.0), "fix": ("hcpx_", "cmpx_")},
    "estates": {"centre": (-114000.0, 96000.0), "fix": ("hesx_", "amesx_", "estx_")},
    "fashion": {"centre": (-125830.0, 42000.0), "fix": ("hfsx_", "fshx_")},
    "market": {"centre": (-125830.0, -24000.0), "fix": ("hmkx_", "mktx_")},
    "music": {"centre": (-125830.0, -72000.0), "fix": ("hmux_", "musx_")},
    "cinema": {"centre": (-30000.0, -108000.0), "fix": ("hcnx_", "cinx_")},
    "resort": {"centre": (-96000.0, -108000.0), "fix": ("hrsx_", "bchrx_", "rsrx_")},
}

MAX_ANCHORS = 6        # per district, hangout actors first
MAX_SPOTS = 48         # real shadowless spotlights, whole job (row allows 150 lights)
MAX_POINTS = 48        # real shadowless point lights, whole job
SEED = 33833

L = []
placed = {}
LIGHTS = {"spot": 0, "point": 0}


def log(msg):
    L.append(str(msg))
    print(str(msg))


def count(key, n=1):
    placed[key] = placed.get(key, 0) + n


def skip(msg):
    count("skipped")
    log(f"  skip: {msg}")


def xform(x, y, z, yaw=0.0, pitch=0.0, sx=1.0, sy=None, sz=None, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]


def ism_actor(label, sm, mat, transforms, shadow=True, folder=FOLDER):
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
    a.set_folder_path(folder)
    return a


NO_SHADOW = ("bulb", "wire", "lens", "glow", "amber", "globe")


class Batch:
    """Queues instances by (part, mesh, material); each queue becomes one ISM actor."""

    def __init__(self):
        self.q = {}
        self.warned = 0

    def _add(self, key, mesh, mat, t):
        mname = mat.get_name() if mat is not None else "-"
        self.q.setdefault((key, mesh, mname), (mat, []))[1].append(t)

    def box(self, key, mat, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if sx < 0.3 or sy < 0.3 or sz < 0.3:
            if self.warned < 20:
                log(f"WARNING: degenerate box {key} at ({x:.0f},{y:.0f},{z:.0f}) {sx:.1f}x{sy:.1f}x{sz:.1f}, skipped")
            self.warned += 1
            return
        self._add(key, CUBE, mat, xform(x, y, z, yaw, pitch, sx / 100.0, sy / 100.0, sz / 100.0, roll))

    def cyl(self, key, mat, x, y, z0, z1, r, yaw=0.0):
        h = abs(z1 - z0)
        if h < 0.3 or r < 0.3:
            return
        self._add(key, CYL, mat, xform(x, y, (z0 + z1) / 2.0, yaw, 0.0, r / 50.0, r / 50.0, h / 100.0))

    def ell(self, key, mat, x, y, z, rx, ry, rz, yaw=0.0):
        if rx < 0.3 or ry < 0.3 or rz < 0.3:
            return
        self._add(key, SPHERE, mat, xform(x, y, z, yaw, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def rod(self, key, mat, p, q, w):
        dx, dy, dz = q[0] - p[0], q[1] - p[1], q[2] - p[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 0.3:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
        self.box(key, mat, (p[0] + q[0]) / 2.0, (p[1] + q[1]) / 2.0, (p[2] + q[2]) / 2.0, ln, w, w, yaw, pitch)

    def flush(self):
        n = 0
        names = {}
        for (key, mesh, mname), (mat, ts) in self.q.items():
            names[key] = names.get(key, 0) + 1
            label = key if names[key] == 1 else f"{key}_{mname}"
            ism_actor(label, mesh, mat, ts, shadow=not key.startswith(NO_SHADOW))
            n += len(ts)
        log(f"instanced {n} pieces in {len(self.q)} actors")
        count("instances", n)
        count("ism_actors", len(self.q))
        self.q = {}


def _light_common(a, c, label, intensity, radius, temp):
    c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("use_temperature", True)
    c.set_editor_property("temperature", float(temp))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Lights")


def spot(label, p, target, cd=300.0, cone=30.0, radius=1500.0, temp=3000.0):
    """A shadowless spotlight at p aimed at target; honours the job's spot budget."""
    if LIGHTS["spot"] >= MAX_SPOTS:
        skip("spotlight budget used up")
        return False
    try:
        rot = unreal.MathLibrary.find_look_at_rotation(unreal.Vector(*p), unreal.Vector(*target))
        a = ea.spawn_actor_from_class(unreal.SpotLight, unreal.Vector(*p), rot)
        c = a.spot_light_component
        c.set_editor_property("outer_cone_angle", float(cone))
        c.set_editor_property("inner_cone_angle", float(cone) * 0.55)
        _light_common(a, c, label, cd, radius, temp)
        LIGHTS["spot"] += 1
        count("spotlights")
        return True
    except Exception as e:  # noqa: BLE001
        log(f"light {label} not made: {e}")
        return False


def point_light(label, x, y, z, cd=60.0, radius=1200.0, temp=2700.0):
    """A shadowless warm point light; honours the job's point budget."""
    if LIGHTS["point"] >= MAX_POINTS:
        skip("point-light budget used up")
        return False
    try:
        a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
        _light_common(a, a.point_light_component, label, cd, radius, temp)
        LIGHTS["point"] += 1
        count("point_lights")
        return True
    except Exception as e:  # noqa: BLE001
        log(f"light {label} not made: {e}")
        return False


def load_mats():
    M = {}
    for key, path in MATS.items():
        m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
        if m is None:
            raise RuntimeError(f"required material missing on main: {path}")
        M[key] = m
    log(f"materials: {len(M)} reused, none made")
    return M


def scan_actors():
    """(label, x, y, z) for actors carrying a location; own prefix left out."""
    out = []
    for a in ea.get_all_level_actors():
        try:
            label = a.get_actor_label()
        except Exception:  # noqa: BLE001
            continue
        if label.startswith(P):
            continue
        try:
            v = a.get_actor_location()
            out.append((label, v.x, v.y, v.z))
        except Exception:  # noqa: BLE001
            continue
    return out


def pool_bounds(a):
    """XY bounds + top z of a pool actor's largest modest non-instanced mesh, or None."""
    best = None
    try:
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
    except Exception:  # noqa: BLE001
        return None
    for c in comps:
        try:
            if isinstance(c, unreal.InstancedStaticMeshComponent):
                continue
            o, e = unreal.SystemLibrary.get_component_bounds(c)[:2]
            if 2 * e.x > 6000.0 or 2 * e.y > 6000.0:
                continue
            if best is None or (e.x * e.y > best[4] * best[5]):
                best = (o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y, e.x, e.y)
        except Exception:  # noqa: BLE001
            continue
    return best


def build_festoon(clear, B, M, ax, ay, gz, yaw, tag, rng):
    """Two slim posts with a catenary bulb strand over the patio + one warm point light."""
    r = math.radians(yaw)
    c, s = math.cos(r), math.sin(r)

    def loc(lx, ly, lz):
        return (ax + c * lx - s * ly, ay + s * lx + c * ly, gz + lz)

    x0, x1 = ax - 470.0, ax + 470.0
    y0, y1 = ay - 470.0, ay + 470.0
    if not clear.is_clear(x0, x1, y0, y1, gz, gz + 480.0, what=f"festoon {tag}"):
        return False
    clear.claim(x0, x1, y0, y1, gz, gz + 480.0)
    for lx in (-380.0, 380.0):
        px, py, _ = loc(lx, 0.0, 0.0)
        B.cyl("post_base", M["post"], px, py, gz, gz + 5.0, 8.0)
        B.cyl("post", M["post"], px, py, gz, gz + 430.0, 4.0)
        B.cyl("post_collar", M["brass"], px, py, gz + 418.0, gz + 426.0, 5.2)
    a = loc(-380.0, 0.0, 430.0)
    b = loc(380.0, 0.0, 430.0)
    n = 9
    pts = []
    for k in range(n):
        t = k / (n - 1)
        sag = 70.0 * (1.0 - (2.0 * t - 1.0) ** 2)
        pts.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] - sag))
    for k in range(n - 1):
        p0 = (pts[k][0], pts[k][1], pts[k][2] + 3.0)
        p1 = (pts[k + 1][0], pts[k + 1][1], pts[k + 1][2] + 3.0)
        B.rod("wire", M["wire"], p0, p1, 1.6)
    for (bx, by, bz) in pts:
        B.cyl("bulb_socket", M["post"], bx, by, bz + 1.0, bz + 3.0, 1.2)
        br = rng.uniform(2.7, 3.4)
        B.ell("bulb", M["bulb"], bx, by, bz - 3.0, br, br, br + 1.0)
        count("festoon_bulbs")
    cx, cy, cz = loc(0.0, 0.0, 370.0)
    point_light(f"festoon_{tag}", cx, cy, cz)
    count("festoons")
    return True


def build_uplights(clear, B, M, ax, ay, gz, yaw, tag, tree_pts):
    """Two in-ground uplights with shadowless spots aimed at the nearest trees (else up at the venue)."""
    made = 0
    for k, ly in enumerate((220.0, -220.0)):
        r = math.radians(yaw)
        px = ax + math.cos(r) * 150.0 - math.sin(r) * ly
        py = ay + math.sin(r) * 150.0 + math.cos(r) * ly
        if not clear.is_clear(px - 25.0, px + 25.0, py - 25.0, py + 25.0, gz - 5.0, gz + 20.0,
                              what=f"uplight {tag}_{k}"):
            continue
        clear.claim(px - 25.0, px + 25.0, py - 25.0, py + 25.0, gz - 5.0, gz + 20.0)
        B.cyl("uplight_body", M["post"], px, py, gz - 2.0, gz + 3.0, 7.0)
        B.cyl("uplight_rim", M["stone"], px, py, gz + 2.7, gz + 4.5, 8.0)
        B.cyl("lens_uplight", M["lens"], px, py, gz + 4.2, gz + 5.5, 4.5)
        tgt = None
        best = 2500.0 ** 2
        for (tx, ty, tz) in tree_pts:
            d2 = (tx - px) ** 2 + (ty - py) ** 2
            if d2 < best:
                best = d2
                tgt = (tx, ty, tz + 500.0)
        if tgt is None:
            tgt = (ax, ay, gz + 900.0)
        if spot(f"uplight_{tag}_{k}", (px, py, gz + 8.0), tgt):
            made += 1
        count("uplights")
    return made


def build_lanterns(clear, B, M, ax, ay, gz, yaw, tag):
    """Three lantern bollards in an arc along the path side."""
    made = 0
    for k, ang in enumerate((115.0, 155.0, 195.0)):
        r = math.radians(yaw + ang)
        px, py = ax + math.cos(r) * 520.0, ay + math.sin(r) * 520.0
        if not clear.is_clear(px - 30.0, px + 30.0, py - 30.0, py + 30.0, gz, gz + 145.0,
                              what=f"lantern {tag}_{k}"):
            continue
        clear.claim(px - 30.0, px + 30.0, py - 30.0, py + 30.0, gz, gz + 145.0)
        B.box("lantern_base", M["stone"], px, py, gz + 4.0, 24.0, 24.0, 8.0)
        B.cyl("lantern_post", M["post"], px, py, gz + 8.0, gz + 98.0, 5.0)
        B.cyl("lantern_collar", M["brass"], px, py, gz + 96.0, gz + 102.0, 6.4)
        B.ell("lantern_globe", M["amber"], px, py, gz + 114.0, 8.0, 8.0, 9.5)
        B.cyl("lantern_cap", M["post"], px, py, gz + 122.0, gz + 128.0, 7.0)
        made += 1
        count("lanterns")
    return made


def build_glowboard(clear, B, M, ax, ay, gz, yaw, tag):
    """A double-faced warm glow board on legs facing the path (window-glow warmth, freestanding)."""
    r = math.radians(yaw)
    c, s = math.cos(r), math.sin(r)
    bx = ax + c * 60.0 - s * 300.0
    by = ay + s * 60.0 + c * 300.0
    if not clear.is_clear(bx - 95.0, bx + 95.0, by - 95.0, by + 95.0, gz, gz + 210.0,
                          what=f"glowboard {tag}"):
        return False
    clear.claim(bx - 95.0, bx + 95.0, by - 95.0, by + 95.0, gz, gz + 210.0)
    gyaw = yaw + 90.0
    gr = math.radians(gyaw)
    gc, gs = math.cos(gr), math.sin(gr)
    for side in (-50.0, 50.0):
        lx = bx + gc * side
        ly = by + gs * side
        B.cyl("glowboard_leg", M["post"], lx, ly, gz, gz + 110.0, 3.5)
    B.box("glowboard_face", M["glow"], bx, by, gz + 152.0, 130.0, 5.0, 85.0, yaw=gyaw)
    B.box("glowboard_cap", M["post"], bx, by, gz + 197.0, 136.0, 8.0, 4.0, yaw=gyaw)
    count("glowboards")
    return True


def build_pool_edge(clear, B, M, pool_actor, tag):
    """Emissive edge discs round the deck perimeter of the nearest pool actor."""
    bb = pool_bounds(pool_actor)
    if bb is None:
        skip(f"pool edge {tag}: no modest mesh bounds")
        return 0
    x0, x1, y0, y1 = bb[0], bb[1], bb[2], bb[3]
    per = []
    x = x0 + 100.0
    while x < x1 - 100.0:
        per.append((x, y0 - 60.0))
        per.append((x, y1 + 60.0))
        x += 200.0
    y = y0 + 100.0
    while y < y1 - 100.0:
        per.append((x0 - 60.0, y))
        per.append((x1 + 60.0, y))
        y += 200.0
    made = 0
    for (px, py) in per[:28]:
        gz = clear.ground(px, py)
        if gz is None:
            continue
        if not clear.is_clear(px - 15.0, px + 15.0, py - 15.0, py + 15.0, gz, gz + 12.0,
                              what=f"pool edge {tag}"):
            continue
        clear.claim(px - 15.0, px + 15.0, py - 15.0, py + 15.0, gz, gz + 12.0)
        B.cyl("pooledge_disc", M["lens"], px, py, gz + 4.0, gz + 7.0, 6.0)
        made += 1
    count("pool_edge_discs", made)
    return made


def main():
    log("night_ring3: night lights for ring 3 (job 338)")
    removed = 0
    for a in list(ea.get_all_level_actors()):
        try:
            if a.get_actor_label().startswith(P):
                ea.destroy_actor(a)
                removed += 1
        except Exception:  # noqa: BLE001
            continue
    log(f"removed {removed} old {P} actors")
    count("removed", removed)

    clear = CC.Clearance(own_prefix=P, log=log)
    M = load_mats()
    B = Batch()
    rng = random.Random(SEED)

    actors = scan_actors()
    log(f"scanned {len(actors)} placed actors for anchors")

    trees = [(x, y, z) for (label, x, y, z) in actors if CC.is_vegetation(label)]
    log(f"tree/palm actors in level: {len(trees)}")

    pools = []  # (actor, x, y) for pool/lagoon actors, found once so anchors share the scan
    for a in ea.get_all_level_actors():
        try:
            lb = a.get_actor_label()
        except Exception:  # noqa: BLE001
            continue
        low = lb.lower()
        if ("pool" not in low and "lagoon" not in low) or "pooledge" in low:
            continue
        if lb.startswith(P):
            continue
        try:
            v = a.get_actor_location()
        except Exception:  # noqa: BLE001
            continue
        pools.append((a, v.x, v.y))
    log(f"pool/lagoon actors in level: {len(pools)}")

    for key, spec in DISTRICTS.items():
        cx, cy = spec["centre"]
        cands = []
        for i, fix in enumerate(spec["fix"]):
            for (label, x, y, z) in actors:
                if label.startswith(fix):
                    cands.append((i, label, x, y, z))
        cands.sort(key=lambda t: (t[0], t[1]))
        anchors = []
        for (_, label, x, y, z) in cands:
            if all(math.hypot(x - qx, y - qy) > 1200.0 for (qx, qy, _, _) in anchors):
                anchors.append((x, y, z, label))
            if len(anchors) >= MAX_ANCHORS:
                break
        if not anchors:
            log(f"{key}: no hangout/amenity/district actors in the level yet, nothing placed")
            count(f"anchors_{key}", 0)
            continue
        log(f"{key}: {len(anchors)} anchors near ({cx:.0f},{cy:.0f})")
        count(f"anchors_{key}", len(anchors))
        for n, (x, y, z, label) in enumerate(anchors):
            tag = f"{key}_{n}"
            gz = clear.ground(x, y)
            if gz is None:
                skip(f"anchor {tag} ({label}): no ground")
                continue
            yaw = rng.uniform(0.0, 360.0)
            near_trees = [(tx, ty, tz) for (tx, ty, tz) in trees
                          if (tx - x) ** 2 + (ty - y) ** 2 < 2500.0 ** 2][:8]
            if build_festoon(clear, B, M, x, y, gz, yaw, tag, rng):
                log(f"{tag}: festoon over patio at ({x:.0f},{y:.0f}) from {label}")
            build_uplights(clear, B, M, x, y, gz, yaw, tag, near_trees)
            build_lanterns(clear, B, M, x, y, gz, yaw, tag)
            build_glowboard(clear, B, M, x, y, gz, yaw, tag)
            pool_a = None
            pool_d2 = 4500.0 ** 2
            for (a, vx, vy) in pools:
                d2 = (vx - x) ** 2 + (vy - y) ** 2
                if d2 < pool_d2:
                    pool_d2 = d2
                    pool_a = a
            if pool_a is not None:
                made = build_pool_edge(clear, B, M, pool_a, tag)
                if made:
                    log(f"{tag}: {made} pool-edge discs round {pool_a.get_actor_label()}")

    B.flush()
    log(f"real lights: {LIGHTS['spot']} spotlights + {LIGHTS['point']} point lights "
        f"(job cap {MAX_SPOTS + MAX_POINTS})")
    log(f"counts: {placed}")
    with open(os.path.splitext(__file__)[0] + ".txt", "w") as f:
        f.write("\n".join(L) + "\n")


try:
    main()
except Exception:
    msg = traceback.format_exc()
    print(msg)
    try:
        with open(os.path.splitext(__file__)[0] + ".txt", "w") as f:
            f.write("\n".join(L) + "\n" + msg)
    except Exception:  # noqa: BLE001
        pass
