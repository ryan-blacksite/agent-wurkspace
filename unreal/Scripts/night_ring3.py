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
  one framed warm glow board facing the path, and, when a pool/lagoon actor stands within 45 m, lit
  edge discs round its deck perimeter.
- Every group passes clear.is_clear before it is built and is claimed after, so nothing lands in lanes,
  doors, stairs, other venues or buildings. Real-light budget: 48 spotlights + 48 point lights max.

Run in the live editor (PC session only):
    py "Scripts/night_ring3.py"
Log: night_ring3.txt next to this script.

Photoreal pass (job 502, pass_night_ring3): edits this script in place, same prefix nl338x_, same folder
City/Night/Ring3. Every anchor and piece XY position stays as the 338 script chose it, yaws are still drawn
from the same seed in anchor order (bulb sizes are fixed now, so the seeded sequence after the first festoon
differs from a 338 run; every yaw is still clear-checked before building), and every real light keeps its aim,
intensity and colour (a light origin follows its fixture's own traced ground where that differs by up to 75 cm).
Only the fixtures' detail and materials, the claim boxes, and placement checks that kept a piece from floating,
sinking or standing in water change. No new assets, no people, no brands.
What changed:
  1. P1: materials are now loaded before the old nl338x_ actors are destroyed, so a missing material stops the
     run with the old build intact (RULES checklist item 8).
  2. P1: anchor candidates that sit at the world origin are ISM holders (their instances carry the pieces), not
     places; they are ignored, as in night_ring2.py/night_r3_lights.py, so no festoon is built at downtown origin.
  3. P1: the festoon wire was square-section boxes with an inverted pitch; it is now a round wire between the
     posts, pitched onto each segment (the cylinder recipe in the 448/449 passes).
  4. P1: festoon posts, lanterns, uplights and the glow board were built from the anchor's ground height alone,
     so on a slope, a step or a roof edge they could float or sink, and a post could stand in lake/pool water
     (a thin surface Clearance does not block). Each post/lantern/uplight/board now stands on its own traced
     ground (skipped and logged when that ground is missing, far from the anchor level, or water).
  5. P1: claim boxes are sized to the fixtures (rotated festoon/glow-board rectangles, fixture-sized bases)
     instead of a 9.4 m square for every festoon, so a claimed festoon no longer blocks a lantern standing
     beside it. The conservative clearances checked before building are unchanged.
  6. P2: festoon posts are turned castings (bedded flange, body, waist, cap), a tapered pole with a mid collar,
     a top collar, hook stub and eyelet the wire ties to, and a finial bulb; bulbs are steel sockets with a warm
     bulb hanging under the wire at every interior point, instead of bare spheres including at the posts.
  7. P2: the lantern was a stone slab, a bare pole and an amber ball buried in its cap; it is now a turned base,
     collared pole, glass head (M_RB_Lantern) with a lit bulb inside and four cage bars, a stepped drip cap and
     a finial, at the same bollard height and spot.
  8. P2: the uplight can and pool-edge discs floated or interpenetrated (pale stone rim over a solid body, discs
     4 cm over the deck); both are now butt-stacked steel housings (trim ring, lit lens) bedded into the paving.
  9. P2: the glow board was one glowing slab with its cap floating 0.5 cm above it; it is now a framed panel -
     a dark core with a warm lit face (menu text lines under a glass front) on both faces, frame rails proud
     of the glass, a cap rail butt-jointed on top, collared legs with feet - in the same envelope at the same spot.
  10. P2: materials that read at night and carry no browns: M_Lifex_Black/BrushedSteel/PoleCollar for the metalwork
      (the brass and pale-stone accents are gone), M_Lifex_BulbWarm, M_Lifex_Wire, M_Lifex_UplightLens,
      M_RB_Lantern, M_RB_LitWarm behind M_RB_Glass. All existing assets on main; none created.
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

P = "nl338x_"
FOLDER = "City/Night/Ring3"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

LX = "/Game/City/StreetLife/"
RB = "/Game/City/RealBuildings/"
# Existing materials only (RULES checklist item 8; every path checked under unreal/Content on this branch).
# Night steel/glass tones as in the passed night scripts (jobs 448/449): no brass, pale stone or other browns.
MATS = {
    "dark": LX + "M_Lifex_Black",           # posts, frames, caps, board backs and legs
    "steel": LX + "M_Lifex_BrushedSteel",   # uplight cans and trim rings, bulb sockets, pool housings
    "collar": LX + "M_Lifex_PoleCollar",    # pole collars and eyelets
    "bulb": LX + "M_Lifex_BulbWarm",        # festoon/lantern bulbs and finials (emissive warm)
    "wire": LX + "M_Lifex_Wire",            # catenary wire
    "lens": LX + "M_Lifex_UplightLens",     # uplight and pool-edge lenses (emissive)
    "glass": RB + "M_RB_Lantern",           # lantern heads (warm glass over the bulb)
    "litwarm": RB + "M_RB_LitWarm",         # glow-board lit face, behind the glass front
    "glasspane": RB + "M_RB_Glass",         # glow-board glass front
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
WATER_BOXES = []      # (x0, x1, y0, y1, z0, z1) of water surfaces, read only (filled by scan_water in main)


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
_flagged = set()


def _flag_ism(mat):
    """Flag a material's base for instanced use once; a material without that call must not stop the flush."""
    try:
        base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
    except Exception:  # noqa: BLE001
        base = None
    if base is None or base.get_path_name() in _flagged:
        return
    _flagged.add(base.get_path_name())
    try:
        mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    except Exception as e:  # noqa: BLE001
        log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")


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
    _flag_ism(mat)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    if not shadow:
        comp.set_editor_property("cast_shadow", False)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(folder)
    return a


# Parts that must not cast: bulbs, wire, glass and lit lenses/faces. Matched exactly (the old prefix tuple also
# caught every glowboard_* part, including its dark back panel).
NO_SHADOW = {"bulb", "bulb_socket", "bulb_lantern", "wire", "lens_uplight", "lens_pool",
             "glass_lantern", "glowboard_face", "glowboard_glass", "glowboard_lines", "finial"}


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
        """A round bar of diameter w cm stretched between two world points (the festoon wire).

        The engine cylinder's long axis is +z: pitch it by acos(dz/ln) so +z turns onto the segment direction
        (the recipe in night_ring2.py/night_r3_lights.py). The 338 script used a square box here, which also
        tilted the wrong way across the sag."""
        dx, dy, dz = q[0] - p[0], q[1] - p[1], q[2] - p[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 0.3 or w < 0.3:
            return
        pitch = math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self._add(key, CYL, mat, xform((p[0] + q[0]) / 2.0, (p[1] + q[1]) / 2.0, (p[2] + q[2]) / 2.0,
                                       yaw, pitch, w / 100.0, w / 100.0, ln / 100.0))

    def flush(self):
        n = 0
        names = {}
        for (key, mesh, mname), (mat, ts) in self.q.items():
            names[key] = names.get(key, 0) + 1
            label = key if names[key] == 1 else f"{key}_{mname}"
            ism_actor(label, mesh, mat, ts, shadow=key not in NO_SHADOW)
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
        except Exception:  # noqa: BLE001
            continue
        # ISM holders sit at the world origin (their instances hold the pieces); they are not hangout spots.
        # Without this, the first anchor of a district could be a holder at downtown origin.
        if abs(v.x) < 200.0 and abs(v.y) < 200.0 and abs(v.z) < 200.0:
            continue
        out.append((label, v.x, v.y, v.z))
    return out


def pool_bounds(a):
    """XY bounds of a pool actor's largest modest non-instanced mesh, or None."""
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


def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


WATER_WORDS = ("water", "pool", "lagoon", "pond", "fountain", "river", "lake", "bath", "canal")


def _is_water(lab, comp):
    if "water" in lab:
        return True
    try:
        m = comp.get_material(0)
    except Exception:  # noqa: BLE001
        return False
    return m is not None and "water" in m.get_name().lower()


def scan_water():
    """Thin boxes of water-material meshes across the level (pools, ponds, lagoons, lakes). Read only."""
    out = []
    for a in ea.get_all_level_actors():
        try:
            lab = a.get_actor_label().lower()
        except Exception:  # noqa: BLE001
            continue
        if lab.startswith(P) or not any(w in lab for w in WATER_WORDS):
            continue
        try:
            comps = a.get_components_by_class(unreal.StaticMeshComponent)
        except Exception:  # noqa: BLE001
            continue
        for c in comps:
            try:
                if not c.is_visible():
                    continue
                sm = c.static_mesh
                if sm is None or not _is_water(lab, c):
                    continue
                bb = sm.get_bounding_box()
                lo, hi = bb.min, bb.max
                corners = [unreal.Vector(x, y, z) for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)]
                if isinstance(c, unreal.InstancedStaticMeshComponent):
                    for i in range(c.get_instance_count()):
                        t = c.get_instance_transform(i, True)
                        pts = [t.transform_location(p) for p in corners]
                        box = (min(p.x for p in pts), max(p.x for p in pts), min(p.y for p in pts),
                               max(p.y for p in pts), min(p.z for p in pts), max(p.z for p in pts))
                        if box[5] - box[4] <= 150.0:
                            out.append(box)
                else:
                    o, e = unreal.SystemLibrary.get_component_bounds(c)[:2]
                    box = (o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y, o.z - e.z, o.z + e.z)
                    if box[5] - box[4] <= 150.0:
                        out.append(box)
            except Exception:  # noqa: BLE001
                continue
    return out


def on_water(x, y, z):
    for w in WATER_BOXES:
        if w[0] - 50.0 <= x <= w[1] + 50.0 and w[2] - 50.0 <= y <= w[3] + 50.0 and w[4] - 50.0 <= z <= w[5] + 150.0:
            return True
    return False


def piece_ground(clear, x, y, gz, what):
    """The ground at x, y when a piece may stand there: traced, not water, and near the anchor level gz.

    The 338 script built every piece of a group from the anchor's ground height alone, so a post past a
    step, a roof edge or into a lake floated or sank. Returns None (and logs a skip) when unusable."""
    z = clear.ground(x, y)
    if z is None:
        skip(f"{what}: no ground")
        return None
    if on_water(x, y, z):
        skip(f"{what}: on water")
        return None
    if abs(z - gz) > 75.0:
        skip(f"{what}: ground at {z:.0f} differs from anchor level {gz:.0f}")
        return None
    return z


def _festoon_post(B, M, px, py, pz):
    """A slim festoon post: turned cast base bedded into the paving, tapered pole with collars, hook stub,
    eyelet the wire ties through, and a warm finial bulb. Top of the eyelet is pz + 416 (wire attaches there)."""
    B.cyl("post_base", M["dark"], px, py, pz - 2.0, pz + 4.0, 10.0)     # cast flange, bedded 2 cm
    B.cyl("post_base", M["dark"], px, py, pz + 4.0, pz + 16.0, 7.0)     # base body
    B.cyl("post_base", M["dark"], px, py, pz + 16.0, pz + 22.0, 5.0)    # waist
    B.cyl("post_base", M["dark"], px, py, pz + 22.0, pz + 28.0, 6.6)    # base cap
    B.cyl("post", M["dark"], px, py, pz + 26.0, pz + 218.0, 3.0)        # lower pole
    B.cyl("post", M["dark"], px, py, pz + 218.0, pz + 408.0, 2.6)       # upper pole, slimmer
    B.cyl("collar", M["collar"], px, py, pz + 216.0, pz + 220.0, 3.6)   # mid collar covers the taper step
    B.cyl("collar", M["collar"], px, py, pz + 400.0, pz + 408.0, 4.4)   # top collar
    B.cyl("post_base", M["dark"], px, py, pz + 408.0, pz + 414.0, 1.8)  # hook stub
    B.cyl("collar", M["collar"], px, py, pz + 412.0, pz + 416.0, 3.6)   # eyelet ring
    B.ell("finial", M["bulb"], px, py, pz + 418.0, 2.2, 2.2, 2.2)


def build_festoon(clear, B, M, ax, ay, gz, yaw, tag, rng):
    """Two turned posts with a catenary round-wire strand (socket + bulb at each interior point) + one point light.

    Post spots, span, sag and light are the 338 script's; each post now stands on its own traced ground, so a
    span whose far post would land past a step/roof edge or in water is skipped instead of floating."""
    r = math.radians(yaw)
    c, s = math.cos(r), math.sin(r)

    def loc(lx, ly, lz):
        return (ax + c * lx - s * ly, ay + s * lx + c * ly, gz + lz)

    x0, x1 = ax - 470.0, ax + 470.0
    y0, y1 = ay - 470.0, ay + 470.0
    if not clear.is_clear(x0, x1, y0, y1, gz, gz + 480.0, what=f"festoon {tag}"):
        return False
    posts = []
    for lx in (-380.0, 380.0):
        px, py, _ = loc(lx, 0.0, 0.0)
        pz = piece_ground(clear, px, py, gz, f"festoon post {tag}")
        if pz is None:
            return False
        posts.append((px, py, pz))
    # Claim only the rotated span rectangle (posts + wire), not the whole checked square.
    cx0, cx1, cy0, cy1 = rect_bounds(ax, ay, 820.0, 60.0, yaw)
    clear.claim(cx0, cx1, cy0, cy1, min([gz] + [pz for (_px, _py, pz) in posts]) - 5.0,
                max([gz] + [pz for (_px, _py, pz) in posts]) + 480.0)
    for (px, py, pz) in posts:
        _festoon_post(B, M, px, py, pz)
    a = (posts[0][0], posts[0][1], posts[0][2] + 414.0)
    b = (posts[1][0], posts[1][1], posts[1][2] + 414.0)
    n = 9
    pts = []
    for k in range(n):
        t = k / (n - 1)
        sag = 70.0 * (1.0 - (2.0 * t - 1.0) ** 2)
        pts.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t,
                    a[2] + (b[2] - a[2]) * t - sag))
    for k in range(n - 1):
        B.rod("wire", M["wire"], pts[k], pts[k + 1], 0.9)
    for (bx, by, bz) in pts[1:-1]:
        B.cyl("bulb_socket", M["steel"], bx, by, bz - 7.0, bz, 1.2)
        B.ell("bulb", M["bulb"], bx, by, bz - 9.8, 2.8, 2.8, 2.8)
        count("festoon_bulbs")
    cx, cy, cz = loc(0.0, 0.0, 370.0)
    point_light(f"festoon_{tag}", cx, cy, cz)
    count("festoons")
    return True


def build_uplights(clear, B, M, ax, ay, gz, yaw, tag, tree_pts):
    """Two in-ground uplights (steel can, butt-stacked trim ring and lit lens) with shadowless spots aimed
    at the nearest trees (else up at the venue). Spots keep their 338 aims/intensities; the origin follows
    the can's own traced ground."""
    made = 0
    for k, ly in enumerate((220.0, -220.0)):
        r = math.radians(yaw)
        px = ax + math.cos(r) * 150.0 - math.sin(r) * ly
        py = ay + math.sin(r) * 150.0 + math.cos(r) * ly
        ugz = piece_ground(clear, px, py, gz, f"uplight {tag}_{k}")
        if ugz is None:
            continue
        if not clear.is_clear(px - 25.0, px + 25.0, py - 25.0, py + 25.0, ugz - 5.0, ugz + 20.0,
                              what=f"uplight {tag}_{k}"):
            continue
        clear.claim(px - 25.0, px + 25.0, py - 25.0, py + 25.0, ugz - 5.0, ugz + 20.0)
        B.cyl("uplight_body", M["steel"], px, py, ugz - 2.0, ugz + 2.0, 7.0)
        B.cyl("uplight_trim", M["steel"], px, py, ugz + 2.0, ugz + 3.5, 8.5)
        B.cyl("lens_uplight", M["lens"], px, py, ugz + 3.5, ugz + 5.0, 5.8)
        tgt = None
        best = 2500.0 ** 2
        for (tx, ty, tz) in tree_pts:
            d2 = (tx - px) ** 2 + (ty - py) ** 2
            if d2 < best:
                best = d2
                tgt = (tx, ty, tz + 500.0)
        if tgt is None:
            tgt = (ax, ay, gz + 900.0)
        if spot(f"uplight_{tag}_{k}", (px, py, ugz + 8.0), tgt):
            made += 1
        count("uplights")
    return made


def _lantern(B, M, px, py, pz):
    """One path lantern bollard at the 338 height (~1.3 m): turned cast base bedded into the paving, collared
    pole, warm glass head with a lit bulb inside and four cage bars, stepped drip cap and finial."""
    B.cyl("lantern_base", M["dark"], px, py, pz - 2.0, pz + 4.0, 9.0)    # cast flange, bedded 2 cm
    B.cyl("lantern_base", M["dark"], px, py, pz + 4.0, pz + 14.0, 6.4)   # base body
    B.cyl("lantern_base", M["dark"], px, py, pz + 14.0, pz + 20.0, 4.6)  # waist
    B.cyl("lantern_base", M["dark"], px, py, pz + 20.0, pz + 26.0, 6.0)  # base cap
    B.cyl("lantern_post", M["dark"], px, py, pz + 24.0, pz + 84.0, 2.6)  # pole
    B.cyl("collar", M["collar"], px, py, pz + 80.0, pz + 86.0, 3.4)      # collar under the head
    B.cyl("lantern_cap", M["dark"], px, py, pz + 86.0, pz + 90.0, 7.6)   # bottom ring of the head
    B.cyl("glass_lantern", M["glass"], px, py, pz + 89.5, pz + 112.0, 6.8)
    B.ell("bulb_lantern", M["bulb"], px, py, pz + 101.0, 2.9, 2.9, 2.9)  # the lit bulb inside the glass
    for kk in range(4):
        a = math.radians(45.0 + kk * 90.0)
        B.box("lantern_cap", M["dark"], px + math.cos(a) * 7.0, py + math.sin(a) * 7.0,
              pz + 101.0, 1.4, 1.4, 23.0, yaw=math.degrees(a))
    B.cyl("lantern_cap", M["dark"], px, py, pz + 111.0, pz + 116.0, 8.2)  # drip cap
    B.cyl("lantern_cap", M["dark"], px, py, pz + 116.0, pz + 120.0, 6.8)
    B.cyl("lantern_cap", M["dark"], px, py, pz + 120.0, pz + 123.0, 4.8)
    B.ell("finial", M["bulb"], px, py, pz + 124.5, 2.2, 2.2, 2.2)


def build_lanterns(clear, B, M, ax, ay, gz, yaw, tag):
    """Three lantern bollards in an arc along the path side, each standing on its own traced ground."""
    made = 0
    for k, ang in enumerate((115.0, 155.0, 195.0)):
        r = math.radians(yaw + ang)
        px, py = ax + math.cos(r) * 520.0, ay + math.sin(r) * 520.0
        lgz = piece_ground(clear, px, py, gz, f"lantern {tag}_{k}")
        if lgz is None:
            continue
        if not clear.is_clear(px - 30.0, px + 30.0, py - 30.0, py + 30.0, lgz, lgz + 145.0,
                              what=f"lantern {tag}_{k}"):
            continue
        clear.claim(px - 30.0, px + 30.0, py - 30.0, py + 30.0, lgz, lgz + 145.0)
        _lantern(B, M, px, py, lgz)
        made += 1
        count("lanterns")
    return made


def build_glowboard(clear, B, M, ax, ay, gz, yaw, tag):
    """A framed double-faced warm glow board on legs facing the path, in the 338 envelope at the same spot.

    Layers butt-joint along the board's thickness axis on both faces of a dark core: warm lit face, menu
    text lines, glass front, then frame rails proud of the glass; a cap rail sits on the core top (the 338
    cap floated 0.5 cm above its glowing slab). Legs stand on level traced ground or the board is skipped."""
    r = math.radians(yaw)
    c, s = math.cos(r), math.sin(r)
    bx = ax + c * 60.0 - s * 300.0
    by = ay + s * 60.0 + c * 300.0
    gyaw = yaw + 90.0
    gr = math.radians(gyaw)
    gc, gs = math.cos(gr), math.sin(gr)
    leg_pts = [(bx + gc * side, by + gs * side) for side in (-50.0, 50.0)]
    grounds = []
    for (lx, ly) in leg_pts:
        lz = piece_ground(clear, lx, ly, gz, f"glowboard {tag}")
        if lz is None:
            return False
        grounds.append(lz)
    if max(grounds) - min(grounds) > 40.0:
        skip(f"glowboard {tag}: leg ground varies {max(grounds) - min(grounds):.0f} cm")
        return False
    bgz = min(grounds)
    if not clear.is_clear(bx - 95.0, bx + 95.0, by - 95.0, by + 95.0, bgz, bgz + 210.0,
                          what=f"glowboard {tag}"):
        return False
    cx0, cx1, cy0, cy1 = rect_bounds(bx, by, 150.0, 40.0, gyaw)
    clear.claim(cx0, cx1, cy0, cy1, bgz, bgz + 210.0)
    # Board local axes: width along gyaw, thickness along the left perpendicular (-sin, cos) of gyaw.
    pxn, pyn = -gs, gc

    def at(off, lat, zc):
        return (bx + pxn * off + gc * lat, by + pyn * off + gs * lat, zc)

    for (lx, ly) in leg_pts:
        B.cyl("glowboard_foot", M["dark"], lx, ly, bgz - 1.0, bgz + 2.5, 5.5)
        B.cyl("glowboard_leg", M["dark"], lx, ly, bgz, bgz + 110.0, 3.5)
        B.cyl("collar", M["collar"], lx, ly, bgz + 100.0, bgz + 106.0, 4.3)
    cz = bgz + 152.0
    B.box("glowboard_back", M["dark"], bx, by, cz, 132.0, 3.4, 87.0, yaw=gyaw)   # dark core, +-1.7
    for sgn in (1.0, -1.0):
        B.box("glowboard_face", M["litwarm"], *at(sgn * 2.45, 0.0, cz), 118.0, 1.5, 73.0, yaw=gyaw)
        # Menu text lines printed on the lit face, under the glass: three dark rows, differing lengths, no words.
        for (lat, dz, ln) in ((-8.0, 17.0, 96.0), (-20.0, 0.0, 72.0), (-12.0, -17.0, 88.0)):
            B.box("glowboard_lines", M["dark"], *at(sgn * 3.4, lat, cz + dz), ln, 0.4, 2.2, yaw=gyaw)
        B.box("glowboard_glass", M["glasspane"], *at(sgn * 4.2, 0.0, cz), 122.0, 1.2, 77.0, yaw=gyaw)
        for lat in (-63.0, 63.0):
            B.box("glowboard_frame", M["dark"], *at(sgn * 5.5, lat, cz), 6.0, 1.4, 76.0, yaw=gyaw)
        for dz in (-41.0, 41.0):
            B.box("glowboard_frame", M["dark"], *at(sgn * 5.5, 0.0, cz + dz), 132.0, 1.4, 6.0, yaw=gyaw)
    B.box("glowboard_cap", M["dark"], bx, by, bgz + 197.5, 140.0, 16.0, 4.0, yaw=gyaw)
    count("glowboards")
    return True


def build_pool_edge(clear, B, M, pool_actor, tag):
    """Lit edge discs round the deck perimeter of the nearest pool actor: a steel housing bedded into the
    deck under a butt-stacked emissive lens (the 338 discs floated 4 cm over the surface)."""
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
        B.cyl("pooledge_base", M["steel"], px, py, gz - 1.0, gz + 2.0, 7.0)
        B.cyl("lens_pool", M["lens"], px, py, gz + 2.0, gz + 3.4, 5.5)
        made += 1
    count("pool_edge_discs", made)
    return made


def main():
    log("night_ring3: night lights for ring 3 (job 338)")
    M = load_mats()   # before destroying anything: a missing material stops the run with the old build intact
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
    WATER_BOXES[:] = scan_water()
    log(f"water boxes: {len(WATER_BOXES)} (posts/lanterns/boards never stand on them)")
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
