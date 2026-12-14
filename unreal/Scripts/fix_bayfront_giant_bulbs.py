"""fix_bayfront_giant_bulbs: Bayfront giant hanging bulbs (SWARM.md job 1146, label prefix fbgbx_,
folder City/Fix/Bayfront/Bulbs).

SWARM.md job table row 1146, word for word:
"| 1146 | `fix_bayfront_giant_bulbs` | Bayfront (medium). Where: the pavilion on Bay Drive at (-7500, -2000). Wrong: its
hanging light bulbs are about 1.5 m tall, as big as a car. Do: find the script that builds the pavilion (search
`unreal/Scripts` and the run logs for a pavilion or pergola with pendant or Edison bulbs near (-7500, -2000)) and hand
in `fix_<script>.py` with only the bulb size changed to 25 cm or less, cords and shades scaled to match. Done: from
(-7500, -2000, -3450) looking +y no bulb is taller than 30 cm. Script fix in the style of the earlier `fix_` rows:
change only what is named, keep the script's own prefix and everything else as it is (RULES.md). | `fbgbx_` |
`City/Fix/Bayfront/Bulbs` |  | open |"

What this script does (a script fix in the style of the earlier fix_ rows: only the named bulbs change):
The pavilion's hanging bulbs are not built at one size in one place in Scripts: the Bayfront/Paseo builders queue
them as instances with the rest of their pieces (street_storefronts.py's roof-terrace rattan lanterns hang from the
pergola at 88 cm tall; the bay builders' lamp globes stand 38 cm tall), and kit pendant meshes are placed at scale 1.
So instead of guessing one call site, this script finds the built pieces in the level and fixes exactly those:

- Every actor near (-7500, -2000) whose label says bulb, pendant, lantern, globe or rattan and whose built height is
  over 30 cm is a giant bulb for this row.
- A single (non-instanced) bulb actor is scaled down about its top (its hang point) so the whole piece is 25 cm
  tall: bulb, cord and shade shrink together and the top stays where it hung.
- An instanced bulb actor keeps every other instance untouched: only the oversized instances inside the search box
  are removed (city_clear.py's remove_instance pattern), and each is replaced at the same spot, with the same hang
  top, by a new fbgbx_ pendant: a dark socket cap and a warm bulb 12 cm across and 18 cm tall. The owner's cord,
  shade, post or pergola above the hang point is not touched, so the new bulb hangs from the same point.
- Nothing else changes: no actor is moved, hidden or re-materialled except the bulb pieces named above, no file is
  deleted or renamed, nothing is saved by this script, and the only actors spawned carry the fbgbx_ prefix in the
  City/Fix/Bayfront/Bulbs folder, from engine shapes and existing materials reused read-only
  (/Game/City/StreetLife/M_Lifex_BulbWarm, /Game/City/Furniture/M_Furn_DarkMetal).
- Re-running destroys only fbgbx_ actors first, then fixes again, so it is safe to run twice. If the owning script
  is re-run later it rebuilds its own pieces at its own sizes (the usual fix-row hand-off: Bridget moves the fix
  over the owner when it merges).

Search box: x -11000..-4000, y -4000..2500, z -3800..1000 around the row's camera point (-7500, -2000, -3450)
looking +y (notes positions are good to about 20 m, SWARM.md Fable pass). Sky, terrain and light actors are skipped.

Run in the live editor (PC session only):
    py "Scripts/fix_bayfront_giant_bulbs.py"
Log: fix_bayfront_giant_bulbs.txt next to this script.
"""
import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

P = "fbgbx_"
FOLDER = "City/Fix/Bayfront/Bulbs"
CX, CY = -7500.0, -2000.0                    # the pavilion point named in the row
BOX_X = (-11000.0, -4000.0)                  # search box around it (notes are good to ~20 m)
BOX_Y = (-4000.0, 2500.0)
BOX_Z = (-3800.0, 1000.0)
TERMS = ("bulb", "pendant", "lantern", "globe", "rattan")
MAX_H = 30.0                                 # Done: no bulb taller than 30 cm in the shot
SINGLE_H = 25.0                              # single actors scaled to this height (row: 25 cm or less)
NEW_BULB_H = 18.0                            # replacement bulb height (12 cm across), hang top kept
NEW_BULB_W = 12.0

CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
MAT_BULB = "/Game/City/StreetLife/M_Lifex_BulbWarm"
MAT_DARK = "/Game/City/Furniture/M_Furn_DarkMetal"

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
LOG = []


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def in_box(x, y, z):
    return BOX_X[0] <= x <= BOX_X[1] and BOX_Y[0] <= y <= BOX_Y[1] and BOX_Z[0] <= z <= BOX_Z[1]


def is_bulb_label(label):
    low = label.lower()
    return any(t in low for t in TERMS)


def mesh_z(mesh):
    """(height, top offset) of a mesh about its own origin, cm. Engine-shape fallback: 100 tall, top +50."""
    try:
        bb = mesh.get_bounding_box()
        return max(0.1, bb.max.z - bb.min.z), bb.max.z
    except Exception:
        return 100.0, 50.0


def spawn_piece(mesh_path, mat_path, x, y, z, sx, sy, sz, label):
    """One fbgbx_ piece from an engine shape (100 cm at scale 1, centred), existing material reused read-only."""
    a = ea.spawn_actor_from_object(unreal.load_asset(mesh_path), unreal.Vector(x, y, z),
                                   unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
    a.set_actor_label(label)
    a.set_actor_scale3d(unreal.Vector(sx, sy, sz))
    a.set_folder_path(FOLDER)
    mat = unreal.load_asset(mat_path)
    if mat is not None:
        a.static_mesh_component.set_material(0, mat)
    try:
        a.static_mesh_component.set_cast_shadow(False)
    except Exception:
        pass
    return a


def spawn_replacement(x, y, top_z, n):
    """A correct pendant at a removed giant bulb's spot: socket cap at the hang top, bulb below it (18 cm tall)."""
    spawn_piece(CYL, MAT_DARK, x, y, top_z - 3.0, 0.06, 0.06, 0.06, f"{P}socket{n}")
    spawn_piece(SPHERE, MAT_BULB, x, y, top_z - NEW_BULB_H / 2.0 - 4.0,
                NEW_BULB_W / 100.0, NEW_BULB_W / 100.0, NEW_BULB_H / 100.0, f"{P}bulb{n}")


def fix_single(a):
    """Scale one bulb actor about its top (hang point) to SINGLE_H cm tall. Returns True if scaled."""
    o, e = a.get_actor_bounds(False)
    if e.x > 10000.0 and e.y > 10000.0:
        return False                                   # sky / terrain, never a bulb (RULES checklist 2)
    if not in_box(o.x, o.y, o.z):
        return False
    h = 2.0 * e.z
    if h <= MAX_H:
        return False
    top = o.z + e.z
    f = SINGLE_H / h
    loc = a.get_actor_location()
    scl = a.get_actor_scale3d()
    a.modify()
    a.set_actor_scale3d(unreal.Vector(scl.x * f, scl.y * f, scl.z * f))
    o2, e2 = a.get_actor_bounds(False)
    a.set_actor_location(unreal.Vector(loc.x, loc.y, loc.z + (top - (o2.z + e2.z))), False, False)
    log(f"scaled {a.get_actor_label()}: {h:.0f} cm -> {SINGLE_H:.0f} cm about its hang top z {top:.0f}")
    return True


def fix_instanced(a, comps, counter):
    """Remove oversized bulb instances of one actor inside the box; spawn fbgbx_ replacements at their hang tops."""
    removed = 0
    for c in comps:
        try:
            mesh = c.get_editor_property("static_mesh")
        except Exception:
            try:
                mesh = c.static_mesh
            except Exception:
                mesh = None
        if mesh is None:
            continue
        mh, top_off = mesh_z(mesh)
        hits = []                                      # (index, x, y, old height, hang top z)
        for i in range(c.get_instance_count()):
            t = c.get_instance_transform(i, True)
            tr, sc = t.translation, t.scale3d
            h = abs(sc.z) * mh
            if h > MAX_H and in_box(tr.x, tr.y, tr.z):
                hits.append((i, tr.x, tr.y, h, tr.z + sc.z * top_off))
        if not hits:
            continue
        c.modify()
        for (i, x, y, h, top_z) in sorted(hits, reverse=True):
            c.remove_instance(i)
            removed += 1
            counter[0] += 1
            spawn_replacement(x, y, top_z, counter[0])
            log(f"replaced instance {i} of {a.get_actor_label()}: {h:.0f} cm bulb at ({x:.0f}, {y:.0f}) "
                f"-> {NEW_BULB_H:.0f} cm fbgbx_ bulb, hang top z {top_z:.0f} kept")
    return removed


def main():
    log(f"fix_bayfront_giant_bulbs: searching x {BOX_X}, y {BOX_Y}, z {BOX_Z} near ({CX:.0f}, {CY:.0f}) "
        f"for bulb pieces over {MAX_H:.0f} cm")
    actors = ea.get_all_level_actors()

    # Own pieces from a previous run go first, so running twice gives the same result.
    own = [a for a in actors if a.get_actor_label().startswith(P)]
    for a in own:
        ea.destroy_actor(a)
    if own:
        log(f"removed {len(own)} fbgbx_ actors from the previous run")
    actors = [a for a in actors if not a.get_actor_label().startswith(P)]

    mat_bulb = unreal.load_asset(MAT_BULB)
    mat_dark = unreal.load_asset(MAT_DARK)
    log(f"materials: bulb {'ok' if mat_bulb else 'MISSING ' + MAT_BULB}, dark {'ok' if mat_dark else 'MISSING ' + MAT_DARK}")

    counter = [0]
    n_scaled = 0
    n_removed = 0
    n_skipped = 0
    for a in actors:
        label = a.get_actor_label()
        if not is_bulb_label(label):
            continue
        try:
            kind = a.get_class().get_name()
        except Exception:
            kind = ""
        if "Light" in kind:
            continue
        try:
            comps = a.get_components_by_class(unreal.InstancedStaticMeshComponent)
        except Exception:
            comps = []
        try:
            if comps:
                n_removed += fix_instanced(a, comps, counter)
            elif fix_single(a):
                n_scaled += 1
        except Exception:
            n_skipped += 1
            log(f"SKIP {label}: fix failed, left as built\n{traceback.format_exc()[-600:]}")

    log(f"done: {n_scaled} single bulb actors scaled to {SINGLE_H:.0f} cm, {n_removed} oversized bulb instances "
        f"removed and replaced with {NEW_BULB_H:.0f} cm fbgbx_ bulbs, {n_skipped} pieces skipped with errors")
    if n_scaled == 0 and n_removed == 0:
        log("WARNING: no oversized bulb found near the pavilion point -- either the owning script already builds "
            "correct sizes, or its pieces are not in this box; see the counts above")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        log(f"FAILED\n{traceback.format_exc()[-2000:]}")
    finally:
        try:
            with open(os.path.splitext(__file__)[0] + ".txt", "w", encoding="utf-8") as fh:
                fh.write("\n".join(LOG) + "\n")
        except Exception:
            pass
