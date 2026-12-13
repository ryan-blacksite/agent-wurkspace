"""cl_strip_black_palms: The Strip palms look solid black (cleanup job 243 of the office swarm).

SWARM.md table row 243, word for word:
"Cleanup: The Strip: palms show green fronds and lit trunks | cl243x_ | City/Cleanup/Planting"

CLEANUP_NOTES.md heading "The Strip: Palms look solid black", word for word:
- Where: in front of the tower at about x -22000..-19000, y -38500. Shot 34_dt_south_edge_street.jpg.
- What's wrong: "A row of palms shows as flat black fan shapes with no green."
- Done looks like: "The palms show green fronds and a lit trunk in daylight."

What it builds (label prefix cl243x_, folder City/Cleanup/Planting, existing materials only, no new assets):
- A green re-skin of every palm piece in the area: each existing frond or head piece gets a slightly
  larger green leaf shell at the same transform and turn, each ring a bark band, each trunk segment a
  bark sleeve. The old piece stays inside its shell (additions only: nothing is moved, re-materialled,
  hidden or deleted), so a black fan reads green from the street.
- A fuller crown on every palm: extra drooping fronds in three tiers (raised, level, a short skirt) in
  several greens, so the silhouette reads palm and not fan.
- A lit trunk: an uplight lens at each palm's foot and a soft warm point light (no shadows) every second
  palm, lighting the bark sleeve from below.
- Positions are read from the level, never guessed: every visible palm instance in AREA is collected
  from its own transform, and only those in the area are dressed.

Safety (Ryan: "Be careful they don't destroy any of the city that's already built that we like"):
- Additions only. The only actors destroyed are cl243x_* at the start of the run.
- Every new piece is checked with city_clear.Clearance.blocked_by(..., veg_ok=True): the palm being
  dressed is set aside as vegetation, anything solid (a tower wall, a lamp, a rail) blocks and the
  piece is skipped and logged. This script never calls claim() or commit(): those would remove the
  very palms it dresses, and a worker may not remove another job's actors.
- No lights cast shadows; no text, no people, no brands.

Run in the live editor (PC session only):
    py "Scripts/cl_strip_black_palms.py"
Log: cl_strip_black_palms.txt next to this script.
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

P = "cl243x_"
FOLDER = "City/Cleanup/Planting"

# The job's "Where" (CLEANUP_NOTES): x -22000..-19000, y about -38500. The y band is +-1000 round the
# note's line, which covers a palm row and its crown without wandering out of the job.
AREA = (-22000.0, -19000.0, -39500.0, -37500.0)
NEAR = 2500.0           # palms this far outside AREA are only logged, never dressed
SEED = 24313

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
CONE = "/Engine/BasicShapes/Cone"

LIFE = "/Game/City/StreetLife"
PARK = "/Game/Bay/ParkDetail"
EXT = "/Game/Materials/Exterior"

# Existing materials only, first loadable path wins. Several greens on purpose: a black frond material
# is never reused, and neighbouring fronds vary like real ones.
MATS = {
    "leaf_a": [PARK + "/MI_ParkX_Leaf_lime", LIFE + "/M_Lifex_LeafB"],
    "leaf_b": [PARK + "/MI_ParkX_Leaf_plane", LIFE + "/M_Lifex_LeafB"],
    "leaf_c": [PARK + "/MI_ParkX_Leaf_oak", LIFE + "/M_Lifex_LeafA"],
    "leaf_d": [LIFE + "/MI_Lifex_Leaf_s1", LIFE + "/M_Lifex_LeafB"],
    "leaf_e": [LIFE + "/MI_Lifex_Leaf_s2", LIFE + "/M_Lifex_LeafB"],
    "bark": [EXT + "/M_Ext_PalmBark", LIFE + "/M_Lifex_Bark"],
    "bark_dark": [LIFE + "/MI_Lifex_BarkDark", LIFE + "/M_Lifex_Bark"],
    "uplight": [LIFE + "/M_Lifex_UplightLens", "/Game/City/Signage/M_SGN_GlowWarm"],
}
REQUIRED = ("leaf_a", "leaf_b", "bark", "bark_dark", "uplight")
LEAF_KEYS = ("leaf_a", "leaf_b", "leaf_c", "leaf_d", "leaf_e")

M = {}                 # material key -> loaded material
L = []                 # the log, written to cl_strip_black_palms.txt


def log(msg):
    L.append(str(msg))
    print(str(msg))


# ------------------------------------------------------------------ transforms and small helpers
def xform(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=1.0, sz=1.0):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def to_world(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


def piece_box(x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0):
    """Axis-aligned bounds of a sx x sy x sz box centred at x, y, z, turned yaw then pitched,
    grown 3 cm so neighbouring pieces never share a face."""
    hx, hy, hz = sx / 2.0, sy / 2.0, sz / 2.0
    ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    xs, ys, zs = [], [], []
    for ix in (-1.0, 1.0):
        for iy in (-1.0, 1.0):
            for iz in (-1.0, 1.0):
                px, py, pz = ix * hx, iy * hy, iz * hz
                px, pz = px * cp + pz * sp, -px * sp + pz * cp      # pitch about y
                px, py = px * ca - py * sa, px * sa + py * ca      # yaw about z
                xs.append(px)
                ys.append(py)
                zs.append(pz)
    return (x + min(xs) - 3.0, x + max(xs) + 3.0, y + min(ys) - 3.0, y + max(ys) + 3.0,
            z + min(zs) - 3.0, z + max(zs) + 3.0)


def grown(box, k):
    """The box scaled by k about its centre."""
    cx, cy, cz = (box[0] + box[1]) / 2.0, (box[2] + box[3]) / 2.0, (box[4] + box[5]) / 2.0
    hx, hy, hz = (box[1] - box[0]) / 2.0 * k, (box[3] - box[2]) / 2.0 * k, (box[5] - box[4]) / 2.0 * k
    return (cx - hx, cx + hx, cy - hy, cy + hy, cz - hz, cz + hz)


def in_area(x, y):
    return AREA[0] <= x <= AREA[1] and AREA[2] <= y <= AREA[3]


def near_area(x, y):
    return (AREA[0] - NEAR <= x <= AREA[1] + NEAR) and (AREA[2] - NEAR <= y <= AREA[3] + NEAR)


def load_materials():
    """Existing materials only. A required key with nothing loadable stops the run before anything is
    destroyed, so a previous build stays in the level (RULES checklist item 8)."""
    missing = []
    for key, paths in MATS.items():
        for path in paths:
            if not unreal.EditorAssetLibrary.does_asset_exist(path):
                continue
            mat = unreal.load_asset(path)
            if mat is not None:
                M[key] = mat
                if path != paths[0]:
                    log("material %s: first choice missing, using %s" % (key, path))
                break
        else:
            missing.append(key)
    if any(k in missing for k in REQUIRED):
        raise RuntimeError("missing required materials: %s" % ", ".join(sorted(missing)))
    if missing:
        log("optional materials missing (their pieces are skipped): %s" % ", ".join(sorted(missing)))


# ------------------------------------------------------------------ ISM actors
_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh with one material. mesh is an object or a path."""
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)          # first, so a later failure still leaves a cl243x_ actor to clean up
    a.set_folder_path(FOLDER)
    if isinstance(mesh, str):
        path = mesh
        mesh = unreal.load_asset(path)
        if mesh is None:
            raise RuntimeError("mesh did not load: %s" % path)
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,
                                                            new_class=unreal.InstancedStaticMeshComponent,
                                                            blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(mesh)
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM
    base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
    if base is not None and base.get_path_name() not in _flagged:     # Map Check: flag ISM use on the base
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log("  note: ISM usage not flagged on %s: %s" % (base.get_name(), e))
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


def mesh_id(mesh):
    """A stable name for a mesh given as an object or an asset path."""
    return mesh if isinstance(mesh, str) else mesh.get_path_name()


class Batch:
    """Queues instances by (part, mesh, material); flush() makes one ISM actor per queue."""

    def __init__(self):
        self.q = {}

    def add(self, key, mesh, mat, t):
        if mesh is None or mat is None:
            return
        e = self.q.setdefault(key, (mesh, mat, []))
        # the same asset comes back as a fresh wrapper from every actor: compare asset paths, not objects
        if mesh_id(e[0]) != mesh_id(mesh) or e[1].get_path_name() != mat.get_path_name():
            raise RuntimeError("part %s mixes meshes or materials" % key)
        e[2].append(t)

    def flush(self):
        n = 0
        for key in sorted(self.q):
            mesh, mat, ts = self.q[key]
            ism_actor(key, mesh, mat, ts)
            n += len(ts)
        k = len(self.q)
        self.q = {}
        return n, k


def light_now(label, x, y, z, intensity, radius, rgb=(255, 214, 170)):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    a.set_actor_label(P + label)          # first, so a later failure still leaves a cl243x_ actor to clean up
    a.set_folder_path(FOLDER + "/Lights")
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    c.set_editor_property("cast_shadows", False)


# ------------------------------------------------------------------ finding the palms
def is_palm(label, mesh_name):
    t = (label + " " + mesh_name).lower()
    if "planter" in t:                  # palm planters hold palms, they are not palms
        return False
    return "palm" in t or "frond" in t


def part_of(label, mesh_name):
    """What a palm piece is: frond, head, ring, trunk, whole (a one-mesh palm), or None (not dressed)."""
    t = (label + " " + mesh_name).lower()
    if "uplight" in t or "grate" in t:
        return None
    if "ring" in t:
        return "ring"
    if "trunk" in t or "bark" in t:
        return "trunk"
    if "head" in t or "crown" in t:
        return "head"
    if "frond" in t or "leaf" in t:
        return "frond"
    return "whole"


def palm_pieces():
    """Every visible palm piece in AREA, read from the level: one dict per piece (label, mesh, transform,
    box, kind). Also counts palm pieces just outside AREA so a miss is visible in the log."""
    out = []
    near = 0
    for a in ea.get_all_level_actors():
        try:
            label = a.get_actor_label()
        except Exception:  # noqa: BLE001
            continue
        if label.startswith(P):
            continue
        try:
            comps = a.get_components_by_class(unreal.StaticMeshComponent)
        except Exception:  # noqa: BLE001
            continue
        for c in comps:
            try:
                if not c.is_visible():
                    continue
            except Exception:  # noqa: BLE001
                pass
            sm = c.static_mesh
            if sm is None:
                continue
            mn = sm.get_name()
            if not is_palm(label, mn):
                continue
            kind = part_of(label, mn)
            if kind is None:
                continue
            if isinstance(c, unreal.InstancedStaticMeshComponent):
                try:
                    bb = sm.get_bounding_box()
                except Exception:  # noqa: BLE001
                    continue
                lo, hi = bb.min, bb.max
                corners = [unreal.Vector(x, y, z) for x in (lo.x, hi.x) for y in (lo.y, hi.y)
                           for z in (lo.z, hi.z)]
                for i in range(c.get_instance_count()):
                    try:
                        t = c.get_instance_transform(i, True)
                    except Exception:  # noqa: BLE001
                        continue
                    pts = [t.transform_location(p) for p in corners]
                    box = (min(p.x for p in pts), max(p.x for p in pts), min(p.y for p in pts),
                           max(p.y for p in pts), min(p.z for p in pts), max(p.z for p in pts))
                    cx, cy = (box[0] + box[1]) / 2.0, (box[2] + box[3]) / 2.0
                    if in_area(cx, cy):
                        out.append({"label": label, "mesh": sm, "t": t, "box": box, "kind": kind})
                    elif near_area(cx, cy):
                        near += 1
            else:
                try:
                    o, e = unreal.SystemLibrary.get_component_bounds(c)[:2]
                except Exception:  # noqa: BLE001
                    continue
                box = (o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y, o.z - e.z, o.z + e.z)
                if in_area(o.x, o.y):
                    try:
                        t = c.get_world_transform()
                    except Exception:  # noqa: BLE001
                        continue
                    out.append({"label": label, "mesh": sm, "t": t, "box": box, "kind": kind})
                elif near_area(o.x, o.y):
                    near += 1
    return out, near


# ------------------------------------------------------------------ building
def put(B, clear, stats, key, mesh, mat_key, t, box):
    """Check a piece (the dressed palm set aside as vegetation) and queue it; skipped pieces are counted."""
    if mat_key not in M:
        stats["no_mat"] += 1
        return False
    why = clear.blocked_by(box[0], box[1], box[2], box[3], box[4], box[5], margin=0.0, veg_ok=True)
    if why is not None:
        stats["blocked"] += 1
        stats["reasons"].add(str(why))
        return False
    B.add(key, mesh, M[mat_key], t)
    stats["pieces"] += 1
    return True


def reskin(B, clear, stats, p, idx):
    """A slightly larger shell of the same shape, in green (fronds, heads) or bark (trunks, rings), over an
    existing palm piece so the old surface never shows."""
    kind = p["kind"]
    if kind in ("frond", "head"):
        mat_key = LEAF_KEYS[idx % len(LEAF_KEYS)]
        k = 1.18 if kind == "frond" else 1.12
    elif kind == "ring":
        mat_key, k = "bark_dark", 1.12
    elif kind == "trunk":
        mat_key, k = "bark", 1.15
    else:
        return False
    t = p["t"]
    s = t.scale3d
    rot = t.rotation.rotator() if hasattr(t.rotation, "rotator") else t.rotation
    nt = unreal.Transform(t.translation, rot,
                          unreal.Vector(s.x * k, s.y * k, s.z * (1.02 if kind in ("trunk", "ring") else k)))
    return put(B, clear, stats, "%s_%s_%s" % (kind, mat_key, p["mesh"].get_name()), p["mesh"], mat_key, nt,
               grown(p["box"], k))


def frond(B, clear, stats, rng, x, y, z, yaw, pitch, length, mat_key):
    """A two-segment drooping frond from (x, y, z) along yaw, raised by pitch."""
    p2 = pitch - rng.uniform(24.0, 34.0)
    l1, l2 = length * 0.55, length * 0.45
    w1, w2 = rng.uniform(42.0, 56.0), rng.uniform(28.0, 40.0)
    cx, cy = to_world(x, y, yaw, math.cos(math.radians(pitch)) * l1 / 2.0, 0.0)
    cz = z + math.sin(math.radians(pitch)) * l1 / 2.0
    put(B, clear, stats, "frond_" + mat_key, CUBE, mat_key,
        xform(cx, cy, cz, yaw, pitch, 0.0, l1 / 100.0, w1 / 100.0, 0.04),
        piece_box(cx, cy, cz, l1, w1, 4.0, yaw, pitch))
    ex, ez = math.cos(math.radians(pitch)) * l1, z + math.sin(math.radians(pitch)) * l1
    cx, cy = to_world(x, y, yaw, ex + math.cos(math.radians(p2)) * l2 / 2.0, 0.0)
    cz = ez + math.sin(math.radians(p2)) * l2 / 2.0
    put(B, clear, stats, "frond_" + mat_key, CUBE, mat_key,
        xform(cx, cy, cz, yaw, p2, 0.0, l2 / 100.0, w2 / 100.0, 0.035),
        piece_box(cx, cy, cz, l2, w2, 3.5, yaw, p2))


def full_crown(B, clear, stats, rng, x, y, z):
    """Extra fronds round a palm's head: raised, level and a short drooping skirt, in mixed greens."""
    n = 0
    for tier, (count, pitch, ln, dz) in enumerate(((5, 24.0, 1.0, 0.0), (5, -2.0, 1.05, -8.0),
                                                  (4, -46.0, 0.62, -40.0))):
        for k in range(count):
            yaw = k * 360.0 / count + tier * 29.0 + rng.uniform(-9.0, 9.0)
            p = pitch + rng.uniform(-9.0, 9.0)
            length = rng.uniform(300.0, 400.0) * ln
            before = stats["pieces"]
            frond(B, clear, stats, rng, x, y, z + dz + rng.uniform(-10.0, 10.0), yaw, p, length,
                  LEAF_KEYS[(k + tier) % len(LEAF_KEYS)])
            n += stats["pieces"] - before
    # the crown shaft: a short green cone closing the frond bases
    cz = z - 55.0
    put(B, clear, stats, "crown_shaft", CONE, "leaf_c",
        xform(x, y, cz, 0.0, 0.0, 0.0, 0.30, 0.30, 1.10),
        piece_box(x, y, cz, 30.0, 30.0, 110.0))
    return n


def trunk_sleeve(B, clear, stats, x, y, z0, z1, r):
    """A bark sleeve with ring bands up a whole-mesh palm's trunk (engine-shape palms get theirs reskinned)."""
    z = z0
    k = 0
    n = 0
    while z < z1 - 12.0:
        seg = min(85.0, z1 - z)
        rr = max(12.0, r * (1.0 - 0.30 * (z - z0) / max(1.0, z1 - z0)))
        cz = z + seg / 2.0
        if put(B, clear, stats, "sleeve", CYL, "bark",
               xform(x, y, cz, 0.0, 0.0, 0.0, rr / 50.0, rr / 50.0, (seg + 2.0) / 100.0),
               piece_box(x, y, cz, 2 * rr, 2 * rr, seg + 2.0)):
            n += 1
        if k % 2 == 1:
            if put(B, clear, stats, "sleeve_ring", CYL, "bark_dark",
                   xform(x, y, z + seg - 4.0, 0.0, 0.0, 0.0, (rr + 2.5) / 50.0, (rr + 2.5) / 50.0, 0.05),
                   piece_box(x, y, z + seg - 4.0, 2 * (rr + 2.5), 2 * (rr + 2.5), 5.0)):
                n += 1
        z += seg
        k += 1
    return n


def uplight(B, clear, stats, x, y, z, idx):
    """A lens at the palm's foot and, every second palm, a soft warm light up the trunk."""
    lx, ly = x + 70.0, y
    put(B, clear, stats, "uplight_lens", CYL, "uplight",
        xform(lx, ly, z + 4.0, 0.0, 0.0, 0.0, 0.16, 0.16, 0.08),
        piece_box(lx, ly, z + 4.0, 16.0, 16.0, 8.0))
    if idx % 2 == 0:
        light_now("palm_light_%d" % idx, x, y, z + 70.0, 650.0, 900.0)


def trunk_clusters(pieces):
    """Group trunk instances into palms (a trunk leans a few cm per segment; 150 cm joins them)."""
    clusters = []
    for p in pieces:
        if p["kind"] != "trunk":
            continue
        b = p["box"]
        cx, cy = (b[0] + b[1]) / 2.0, (b[2] + b[3]) / 2.0
        for c in clusters:
            if (c["x"] - cx) ** 2 + (c["y"] - cy) ** 2 <= 150.0 ** 2:
                c["items"].append(p)
                c["x"] = sum(((i["box"][0] + i["box"][1]) / 2.0) for i in c["items"]) / len(c["items"])
                c["y"] = sum(((i["box"][2] + i["box"][3]) / 2.0) for i in c["items"]) / len(c["items"])
                break
        else:
            clusters.append({"x": cx, "y": cy, "items": [p]})
    return clusters


# ------------------------------------------------------------------ run
def run():
    load_materials()
    # Only now touch the level: everything above can fail without losing a previous run.
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log("cleared %d %s actors" % (len(gone), P))

    # Vegetation is set aside for each check (veg_ok): the palm being dressed must not block its own
    # shell. Nothing is ever removed: this script never calls is_clear(), claim() or commit().
    clear = CC.Clearance(own_prefix=P, log=log)

    pieces, near = palm_pieces()
    log("palm pieces in AREA x %.0f..%.0f, y %.0f..%.0f: %d (and %d just outside, not touched)"
        % (AREA[0], AREA[1], AREA[2], AREA[3], len(pieces), near))
    if not pieces:
        log("WARNING: no palm pieces found in the area; nothing built")
        return

    kinds = {}
    for p in pieces:
        kinds[p["kind"]] = kinds.get(p["kind"], 0) + 1
    log("  by part: " + ", ".join("%s %d" % (k, kinds[k]) for k in sorted(kinds)))

    B = Batch()
    stats = {"pieces": 0, "blocked": 0, "no_mat": 0, "reasons": set()}
    rng = random.Random(SEED)

    for idx, p in enumerate(pieces):
        try:
            reskin(B, clear, stats, p, idx)
        except Exception:  # noqa: BLE001
            log("  piece failed (%s): %s" % (p["label"], traceback.format_exc()[-400:]))

    # fuller crowns and lit trunks at every palm
    palms = 0
    for c in trunk_clusters(pieces):
        z0 = min(i["box"][4] for i in c["items"])
        ztop = max(i["box"][5] for i in c["items"])
        try:
            full_crown(B, clear, stats, rng, c["x"], c["y"], ztop + 40.0)
            uplight(B, clear, stats, c["x"], c["y"], z0, palms)
            palms += 1
        except Exception:  # noqa: BLE001
            log("  palm at %.0f, %.0f failed: %s" % (c["x"], c["y"], traceback.format_exc()[-400:]))

    # one-mesh palms: a bark sleeve and a crown from their own bounds
    for p in pieces:
        if p["kind"] != "whole":
            continue
        b = p["box"]
        x, y = (b[0] + b[1]) / 2.0, (b[2] + b[3]) / 2.0
        z0, z1 = b[4], b[5]
        h = z1 - z0
        r = max(14.0, min(28.0, (b[1] - b[0] + b[3] - b[2]) / 8.0))
        try:
            trunk_sleeve(B, clear, stats, x, y, z0, z0 + h * 0.65, r)
            full_crown(B, clear, stats, rng, x, y, z0 + h * 0.80)
            uplight(B, clear, stats, x, y, z0, palms)
            palms += 1
        except Exception:  # noqa: BLE001
            log("  whole palm at %.0f, %.0f failed: %s" % (x, y, traceback.format_exc()[-400:]))

    n, k = B.flush()
    log("palms dressed: %d; %d pieces in %d actors (%d blocked spots skipped, %d without a material)"
        % (palms, n, k, stats["blocked"], stats["no_mat"]))
    if stats["reasons"]:
        log("  blocked by: " + "; ".join(sorted(stats["reasons"])[:8]))
    log("done: the palm row in the area now shows green fronds and a lit trunk; old pieces stay under the shells")


def write_log():
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")


try:
    run()
except Exception:  # noqa: BLE001
    log("ERROR: unhandled exception")
    log(traceback.format_exc()[-3000:])
try:
    write_log()
except Exception:  # noqa: BLE001
    pass
