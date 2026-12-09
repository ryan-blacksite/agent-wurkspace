"""Stop floor (and floor-9 ceiling) pieces from overlapping at the same height (Ryan, Dec 9).

Ryan: "The floor in the entryway of the CEO office has the tile overlap. It causes glitches like we talked about.
Can we just not overlap the floor or fix it somehow. It's extremely annoying. Not just a little."

Two surfaces at exactly the same height fight over which one is drawn (z-fighting), and the joint flickers as a
saw-tooth. A scan of every floor-like piece in the level for coplanar faces that share ground found these:

- Floor 10, CEO entry: office_ryan and office_taylor were rectangles (the bounding boxes of their rooms). The wall
  between the rooms, with the door in it, runs on a diagonal, so the two rectangles overlapped by 14.6 m2 around
  the door, both with their tops at z 3. Each floor is now the room's real outline from layout/floor1.json
  (an extruded polygon, same 3 cm slab, same material), so they meet edge to edge under the diagonal wall.
- Floor 10, Eli's office: same diagonal-wall problem next to the ocean nook (glass wall 11). Eli's rectangle reached
  past the glass into the nook. It is now the room's outline too. (The nook floor sits 1 cm lower, so this one
  showed as a wood wedge on the wrong side of the glass rather than a flicker.)
- Floor 10, CEO balcony door: the balcony deck started 4 cm inside the office floor (x 1496 vs 1500), both tops at
  z 3. The deck now starts at the office floor's edge.
- Floor 9, stairwell: stairs_down_floor lay exactly on the tower slab (both tops at z -380, same stone). The slab
  already covers it (tower_build.py says so too), so it is hidden.
- Floor 9, ceilings: floor9_build.py's ceilings (f9_ceiling0..3) have their undersides at z -36, exactly where the
  tower's own ceilings (tower_f9_ceiling_0..5) are. Each tower ceiling is cut down to the strips the floor-9
  ceilings don't cover (stair opening, core edges), so nothing is drawn twice.

Left alone (not coplanar, 3-5 mm apart, no flicker at these distances): the lobby floor plane over the floor-1 slab,
the floor-9 concrete and carpet over the slab, the street's zebra stripes.
If tower_build.py is run again it rebuilds the full tower ceilings: run this script after it.

Run:  py "Scripts/floor_overlaps_fix.py"   Saves only the pieces it changes and the three new floor meshes.
"""
import json
import os
import traceback

import unreal

HERE = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "Scripts")
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
LOG = os.path.join(HERE, "floor_overlaps_fix.txt")
MESH_DIR = "/Game/Tower/FloorShapes"
ROOMS = ("office_ryan", "office_taylor", "office_eli")
L = []
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
GS = unreal.GeometryScript_Primitives
touched = []


def actors():
    return {a.get_actor_label(): a for a in eas.get_all_level_actors()}


def room_outline(rid):
    """The room's outline in Unreal cm. layout/floor1.json is metres with Unreal x = layout y and Unreal y = layout x."""
    data = json.load(open(os.path.join(REPO, "layout", "floor1.json"), encoding="utf-8"))
    for r in data["rooms"]:
        if r["id"] == rid:
            return [(p[1] * 100.0, p[0] * 100.0) for p in r["poly"]]
    raise RuntimeError("no room " + rid)


def signed_area(pts):
    return 0.5 * sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1]
                     for i in range(len(pts)))


def top_sign(mesh):
    """Winding sign of the upward-facing top triangles, computed the same way for any mesh."""
    v, t, *_ = unreal.ProceduralMeshLibrary.get_section_from_static_mesh(mesh, 0, 0)
    zmax = max(p.z for p in v)
    s = 0
    for i in range(0, len(t), 3):
        p, q, r = v[t[i]], v[t[i + 1]], v[t[i + 2]]
        if min(p.z, q.z, r.z) > zmax - 0.01:
            s += (q.x - p.x) * (r.y - p.y) - (q.y - p.y) * (r.x - p.x)
    return 1 if s > 0 else -1


def build_floor_mesh(rid, centre, thick, flip):
    pts = room_outline(rid)
    if (signed_area(pts) < 0) != flip:
        pts = pts[::-1]
    local = [unreal.Vector2D(x - centre.x, y - centre.y) for x, y in pts]
    dm = unreal.DynamicMesh()
    xf = unreal.Transform(location=unreal.Vector(0.0, 0.0, -thick / 2.0))
    GS.append_simple_extrude_polygon(dm, unreal.GeometryScriptPrimitiveOptions(), xf, local, thick, 0, True)
    path = f"{MESH_DIR}/SM_Floor_{rid}"
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        unreal.EditorAssetLibrary.delete_asset(path)
    opts = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
    opts.set_editor_property("enable_collision", True)
    opts.set_editor_property("collision_mode", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    opts.set_editor_property("enable_recompute_normals", True)
    opts.set_editor_property("enable_recompute_tangents", True)
    res = unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm, path, opts)
    mesh = res[0] if isinstance(res, (tuple, list)) else res
    if not isinstance(mesh, unreal.StaticMesh):
        raise RuntimeError(f"mesh for {rid} not made: {res}")
    return mesh


def reshape_rooms(by):
    cube_sign = top_sign(unreal.load_asset("/Engine/BasicShapes/Cube.Cube"))
    for rid in ROOMS:
        a = by[rid]
        c = a.static_mesh_component
        mats = [c.get_material(i) for i in range(c.get_num_materials())]
        o, e = a.get_actor_bounds(False)
        loc = a.get_actor_location()
        thick = e.z * 2.0
        mesh = build_floor_mesh(rid, loc, thick, False)
        if top_sign(mesh) != cube_sign:            # wound the wrong way: the top would face down
            mesh = build_floor_mesh(rid, loc, thick, True)
        if top_sign(mesh) != cube_sign:
            raise RuntimeError(f"{rid}: could not get the top face to face up")
        c.set_static_mesh(mesh)
        a.set_actor_scale3d(unreal.Vector(1.0, 1.0, 1.0))
        a.set_actor_rotation(unreal.Rotator(0.0, 0.0, 0.0), False)
        for i, m in enumerate(mats[:max(1, c.get_num_materials())]):
            c.set_material(i, m)
        o2, e2 = a.get_actor_bounds(False)
        L.append(f"{rid}: outline {len(room_outline(rid))} corners, z {o2.z - e2.z:.2f}..{o2.z + e2.z:.2f}, "
                 f"material {c.get_material(0).get_name()}")
        touched.append(a)
        touched.append(mesh)


def set_box(a, x0, x1, y0, y1, z0, z1):
    """A 1 m engine cube placed to fill the box exactly."""
    a.set_actor_location(unreal.Vector((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), False, False)
    a.set_actor_scale3d(unreal.Vector((x1 - x0) / 100.0, (y1 - y0) / 100.0, (z1 - z0) / 100.0))
    touched.append(a)


def balcony(by):
    a = by["ceoo_balc_deck"]
    o, e = a.get_actor_bounds(False)
    x_edge = 1500.0                                  # office_ryan's east edge
    set_box(a, x_edge, o.x + e.x, o.y - e.y, o.y + e.y, o.z - e.z, o.z + e.z)
    L.append(f"ceoo_balc_deck now starts at x {x_edge:.0f} (was {o.x - e.x:.0f})")


def floor9(by):
    a = by["stairs_down_floor"]
    a.static_mesh_component.set_visibility(False)
    touched.append(a)
    L.append("stairs_down_floor hidden (the floor-9 slab covers the same ground)")
    # what the floor-9 ceilings (f9_ceiling0..3) leave uncovered of each tower ceiling
    keep = {"tower_f9_ceiling_0": (-1494, -1475, 128, 338),
            "tower_f9_ceiling_1": (-1475, -1170, 128, 142),
            "tower_f9_ceiling_2": (-1475, -1170, 322, 338),
            "tower_f9_ceiling_3": (-1170, -1060, 128, 338),
            "tower_f9_ceiling_4": (-1060, -725, -1147, -1122),
            "tower_f9_ceiling_5": (-725, -718, -1344, -1122)}
    for nm, (x0, x1, y0, y1) in keep.items():
        a = by[nm]
        o, e = a.get_actor_bounds(False)
        set_box(a, x0, x1, y0, y1, o.z - e.z, o.z + e.z)
        L.append(f"{nm} trimmed to x {x0}..{x1}, y {y0}..{y1}")


def save():
    pkgs, seen = [], set()
    for t in touched:
        p = t.get_package() if isinstance(t, unreal.Actor) else t.get_outermost()
        if p.get_name() not in seen:
            seen.add(p.get_name())
            pkgs.append(p)
    ok = unreal.EditorLoadingAndSavingUtils.save_packages(pkgs, False)
    L.append(f"saved {len(pkgs)} packages: {ok}")
    L.extend("  " + p.get_name() for p in pkgs)


try:
    by = actors()
    reshape_rooms(by)
    balcony(by)
    floor9(by)
    save()
except Exception:
    L.append("FAILED\n" + traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(L) + "\n")
