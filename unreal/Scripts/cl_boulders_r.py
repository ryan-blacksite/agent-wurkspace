"""cl_boulders_r: Hills textured boulders set into the ground (job 261 of the office swarm).

SWARM.md row 261, word for word:
    "Cleanup: Hills: textured boulders set into the ground"

CLEANUP_NOTES.md heading "Hills: White low-poly boulders", word for word:
- Where: scattered over the brown hills, for example about x -103000, y 42000
  and x -70000, y 44000. Shots 09_nw_ring2_top.jpg, 31_techpark_drone.jpg,
  42_nw_FN4_drone.jpg.
- What's wrong: The boulders are plain white lumps with a few flat faces.
- Done looks like: Boulders have rock texture and colour, and sit partly in
  the ground.

Owner search (per "City cleanup (209-262, Dec 13): Fix it at the source"):
the white boulders are out_terrain.py's scatter (actors terrx_rock_1/2,
meshes SM_Terrx_Rock1/2 in /Game/Bay/TerrainDetail with the pale flat
M_Terrx_Limestone). That script is owned by the landscape job and this worker
may not edit another script's file, and SAFETY forbids destroying, moving or
hiding another job's actors. So per the row's own prefix/folder this script is
the cl_ fallback (prefix cl261x_, folder City/Cleanup/Land): additions only,
it dresses each white boulder in place with a textured faceted rock shell that
swallows the old lump and sits buried in the ground. The old cores stay in the
level; nothing of anyone else's is removed, moved, hidden or re-materialled.

What it builds (label prefix cl261x_, folder City/Cleanup/Land; engine shapes
replaced by existing faceted quarry stones, existing materials only):
- Finds every old white boulder at run time: any instanced/static-mesh piece
  whose actor label starts with terrx_rock_ (or whose mesh name says Terrx and
  Rock), wherever it stands on the hills.
- Round each one, one textured shell: a faceted quarry stone instance
  (SM_Wallx_Stone0-7, round-robin) with a real rock material (MI_Bay_Rock,
  M_Wallx_Riprap, MI_Bay_Stone), scaled 12 cm proud of the old lump on every
  side so no white shows, keeping the old yaw/pitch/roll, with its base buried
  about 35 percent of its height under the traced ground so it sits partly in
  the ground. One actor per stone variant (instanced), never a smooth ball.
- Only on the hills: skips anything inside the city plateau, the bay water or
  a protected rect. Every shell passes a clearance check first (against the
  level as it was before this run: the dressed lump itself and vegetation
  never count, everything solid still blocks); blocked shells are skipped and
  logged, never forced in. Neighbouring shells never block each other (no
  claims between shells: rocks interlock), so close boulder groups all dress.

Run in the live editor (PC session only, as RULES.md says):
    py "Scripts/cl_boulders_r.py"
Log: cl_boulders_r.txt next to this script. Safe to re-run: destroys every
actor labelled cl261x_* first, then rebuilds. Hides nothing, removes nothing
else, never saves.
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
mel = unreal.MaterialEditingLibrary

P = "cl261x_"
FOLDER = "City/Cleanup/Land"
LOG = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

# The city plateau out_terrain.py keeps its scatter out of (same rect).
PLATEAU = (-55330.0, 25200.0, -37500.0, 25500.0)

PAD = 12.0            # the shell stands this far proud of the old lump, every side
BURY = 0.35           # this fraction of the shell height sits under the ground
MIN_R = 20.0          # ignore degenerate lumps smaller than this (cm half-size)

STONE_MESHES = [
    "/Game/Bay/SeawallDetail/SM_Wallx_Stone%d" % i for i in range(8)
]
MAT_PATHS = {
    "rock": "/Game/Bay/MI_Bay_Rock",
    "riprap": "/Game/Bay/SeawallDetail/M_Wallx_Riprap",
    "stone": "/Game/Bay/MI_Bay_Stone",
}

L = []
counts = {}


def log(msg):
    L.append(str(msg))


def bump(key, n=1):
    counts[key] = counts.get(key, 0) + n


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z),
                            unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]


def ism_actor(label, sm, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent)."""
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
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", shadow)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns
        if _m is not None:
            mel.set_base_material_usage(_m.get_base_material(),
                                        unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """Queues instances by (mesh, material) and turns each queue into one ISM actor."""

    def __init__(self):
        self.q = {}

    def add(self, key, mesh, mat, t, shadow=True):
        self.q.setdefault(key, (mesh, mat, [], shadow))[2].append(t)

    def flush(self):
        n = 0
        for key, (mesh, mat, ts, shadow) in sorted(self.q.items()):
            ism_actor(key, mesh, mat, ts, shadow)
            n += len(ts)
        k = len(self.q)
        self.q = {}
        return k, n


def load_all():
    """Load every mesh/material first; stop before anything is destroyed when one is missing."""
    mats = {}
    for key, path in MAT_PATHS.items():
        m = unreal.load_asset(path)
        if m is None:
            raise RuntimeError("missing material %s (is it on main?)" % path)
        mats[key] = m
    meshes = []
    for path in STONE_MESHES:
        m = unreal.load_asset(path)
        if m is None:
            raise RuntimeError("missing mesh %s (is it on main?)" % path)
        meshes.append(m)
    log("assets: %d stone meshes, %d materials" % (len(meshes), len(mats)))
    return meshes, mats


def clear_previous():
    n = 0
    for a in list(ea.get_all_level_actors()):
        try:
            if a.get_actor_label().startswith(P):
                ea.destroy_actor(a)
                n += 1
        except Exception:  # noqa: BLE001
            continue
    return n


def in_plateau(x, y):
    return PLATEAU[0] <= x <= PLATEAU[1] and PLATEAU[2] <= y <= PLATEAU[3]


def in_forbidden(x, y):
    for r in CC.PROTECTED.values():
        if r[0] < x < r[1] and r[2] < y < r[3]:
            return "protected"
    for r in CC.WATER:
        if r[0] < x < r[1] and r[2] < y < r[3]:
            return "protected: bay water"
    return None


def rot_of(t):
    """(yaw, pitch, roll) of an instance transform, whatever wrapper the API returns."""
    try:
        r = t.rotation.rotator()
        return float(r.yaw), float(r.pitch), float(r.roll)
    except Exception:  # noqa: BLE001
        pass
    try:
        r = t.rotation
        return float(r.yaw), float(r.pitch), float(r.roll)
    except Exception:  # noqa: BLE001
        return 0.0, 0.0, 0.0


def old_boulders():
    """Every white terrx_ rock instance: (actor, comp, idx, box, yaw, pitch, roll).

    The box is the instance's world box (mesh bbox corners through the instance
    transform), so the shell can swallow the lump whatever its turn is.
    """
    out = []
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
                continue
            sm = c.static_mesh
            smn = sm.get_name() if sm is not None else ""
            try:
                cn = c.get_name()
            except Exception:  # noqa: BLE001
                cn = ""
            is_rock = label.startswith("terrx_rock") or (
                "terrx" in (label + " " + smn).lower() and "rock" in (smn + " " + cn).lower())
            if not is_rock:
                continue
            if isinstance(c, unreal.InstancedStaticMeshComponent):
                if sm is None:
                    continue
                try:
                    bb = sm.get_bounding_box()
                except Exception:  # noqa: BLE001
                    continue
                lo, hi = bb.min, bb.max
                corners = [unreal.Vector(x, y, z)
                           for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)]
                try:
                    n = c.get_instance_count()
                except Exception:  # noqa: BLE001
                    continue
                for i in range(n):
                    try:
                        t = c.get_instance_transform(i, True)
                        pts = [t.transform_location(p) for p in corners]
                    except Exception:  # noqa: BLE001
                        continue
                    box = (min(p.x for p in pts), max(p.x for p in pts),
                           min(p.y for p in pts), max(p.y for p in pts),
                           min(p.z for p in pts), max(p.z for p in pts))
                    yaw, pitch, roll = rot_of(t)
                    out.append((a, c, i, box, yaw, pitch, roll))
            else:
                try:
                    o, e = unreal.SystemLibrary.get_component_bounds(c)[:2]
                except Exception:  # noqa: BLE001
                    continue
                box = (o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y, o.z - e.z, o.z + e.z)
                out.append((a, c, None, box, 0.0, 0.0, 0.0))
    out.sort(key=lambda r: (r[3][0], r[3][2]))
    return out


def blocked_except(clear, q, dressed):
    """Blocker label for box q, or None. The dressed lump itself (actor, comp,
    instance), our own prefix and vegetation never block; everything solid does.

    Vegetation (out_terrain scrub) is let through the way cl_palms.py lets the
    wrapped palm through: bushes and rocks interleave on a hillside, and a leaf
    canopy overlapping a shell edge is not a collision. No claim/commit is used
    (cl_np_dirt_shore.py pattern): every shell is checked against the level as
    it was before this run, so neighbouring shells never block each other.
    """
    da, dc, di = dressed
    try:
        dpath = da.get_path_name()
    except Exception:  # noqa: BLE001
        dpath = None
    try:
        cpath = dc.get_path_name()
    except Exception:  # noqa: BLE001
        cpath = None
    for i in clear._hits(q, 0.0):
        try:
            b, who = clear.boxes[i]
        except Exception:  # noqa: BLE001
            continue
        if b is None:
            continue
        if who.startswith(P):
            continue
        ref = clear.refs[i]
        if ref is not None and ref[3]:
            continue
        if ref is not None and di is not None:
            try:
                ra, rc, ri = ref[0], ref[1], ref[2]
                if (ra.get_path_name() == dpath and rc.get_path_name() == cpath
                        and ri == di):
                    continue
            except Exception:  # noqa: BLE001
                pass
        return who
    return None


def shell_for(cx, cy, rx, ry, rz_old, yaw, pitch, roll, ground):
    """Shell box + instance transform for one lump, or (None, reason) to skip."""
    if rx < MIN_R or ry < MIN_R or rz_old < MIN_R:
        return None, "degenerate lump (half-size %.0f, %.0f, %.0f)" % (rx, ry, rz_old)
    rx_n, ry_n, rz_n = rx + PAD, ry + PAD, rz_old + PAD
    h_n = 2.0 * rz_n
    bottom = ground - BURY * h_n
    top = bottom + h_n
    zc = (bottom + top) / 2.0
    return (cx - rx_n, cx + rx_n, cy - ry_n, cy + ry_n, bottom, top,
            xform(cx, cy, zc, yaw, rx_n / 50.0, ry_n / 50.0, rz_n / 50.0,
                  pitch=pitch, roll=roll)), None


def run():
    meshes, mats = load_all()
    log("removed %d old %s* actors" % (clear_previous(), P))
    clear = CC.Clearance(own_prefix=P, log=log)

    rocks = old_boulders()
    log("white boulders found: %d terrx_rock instances" % len(rocks))
    if not rocks:
        log("no white boulders in the level; nothing built")
        log("hides: none (the section lists no hide-not-delete)")
        return

    mat_keys = ["rock"] * 7 + ["riprap"] * 2 + ["stone"]  # mostly textured rock, some darker/pale variety
    B = Batch()
    dressed = skipped = 0
    skip_reasons = {}
    for idx, (a, c, ii, box, yaw, pitch, roll) in enumerate(rocks):
        x0, x1, y0, y1, z0, z1 = box
        cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        tag = "boulder %d at (%.0f, %.0f)" % (idx, cx, cy)
        forbid = in_forbidden(cx, cy)
        if forbid is not None:
            skipped += 1
            skip_reasons[forbid] = skip_reasons.get(forbid, 0) + 1
            if len(L) < 60:
                log("skip %s: %s" % (tag, forbid))
            continue
        if in_plateau(cx, cy):
            skipped += 1
            skip_reasons["city plateau"] = skip_reasons.get("city plateau", 0) + 1
            if len(L) < 60:
                log("skip %s: inside the city plateau" % tag)
            continue
        g = clear.ground(cx, cy)
        if g is None:
            skipped += 1
            skip_reasons["no ground"] = skip_reasons.get("no ground", 0) + 1
            if len(L) < 60:
                log("skip %s: no ground" % tag)
            continue
        rx, ry, rz_old = (x1 - x0) / 2.0, (y1 - y0) / 2.0, (z1 - z0) / 2.0
        spec, reason = shell_for(cx, cy, rx, ry, rz_old, yaw, pitch, roll, g)
        if spec is None:
            skipped += 1
            skip_reasons[reason] = skip_reasons.get(reason, 0) + 1
            if len(L) < 60:
                log("skip %s: %s" % (tag, reason))
            continue
        qx0, qx1, qy0, qy1, qz0, qz1, t = spec
        if qz1 <= qz0:
            skipped += 1
            skip_reasons["degenerate shell"] = skip_reasons.get("degenerate shell", 0) + 1
            continue
        why = blocked_except(clear, (qx0, qx1, qy0, qy1, qz0, qz1), (a, c, ii))
        if why is not None:
            skipped += 1
            skip_reasons["blocked"] = skip_reasons.get("blocked", 0) + 1
            if len(L) < 60:
                log("skip %s: blocked by %s" % (tag, why))
            continue
        mesh = meshes[idx % len(meshes)]
        mat = mats[mat_keys[idx % len(mat_keys)]]
        B.add("rockwrap_%s" % mat_keys[idx % len(mat_keys)], mesh, mat, t, shadow=True)
        bump("shells")
        dressed += 1

    ka, ni = B.flush()
    log("dressed %d of %d white boulders in %d instanced actors (%d instances)"
        % (dressed, len(rocks), ka, ni))
    log("skipped %d (%s)" % (skipped, ", ".join(
        "%s x%d" % (k, v) for k, v in sorted(skip_reasons.items())) or "none"))
    log("shells placed: %d (%s)" % (counts.get("shells", 0),
                                    "faceted quarry stone, 12 cm proud, base buried 35 pct"))
    log("hides: none (the section lists no hide-not-delete)")


try:
    run()
except Exception as e:  # noqa: BLE001
    log("FAILED: %s %s" % (e, traceback.format_exc()[-1500:]))
try:
    with open(LOG, "w", encoding="utf-8") as _f:
        _f.write("\n".join(L) + "\n")
except Exception:  # noqa: BLE001
    pass
unreal.log("CL261X " + " | ".join(L))
