"""Floor 1: glass between the agent offices, darker outside glass (Ryan, Dec 7).

Ryan marked eight white walls in the editor: the walls between the agent offices on both sides of
the main corridor, plus the two between Kori's and Bridget's offices and the front hall. This
  1. swaps each of those solid walls for a framed glass wall like the office fronts (no door):
     two panes split by a post, end posts, head and sill, M_Glass panes, M_Frame frame,
  2. moves the art that hung on them to a solid wall left in the same office, or takes it
     off where the office has none (Kori, Alex, Quinn: glass on three sides, window behind),
  3. makes M_Glass_Exterior (M_Glass, a bit darker and less see-through) and puts it on
     every outside window pane, transom and door,
  4. saves the level.
Safe to run again: walls already swapped are skipped, art already moved stays where it is.
Run in the editor: py "<repo>/unreal/Scripts/floor1_glass_dividers.py"
Heights updated Dec 9 for the 3.8 m storeys (walls to 380, ceiling items and lights +25).
"""
import unreal

CUBE = "/Engine/BasicShapes/Cube"
GLASS_MAT = "/Game/Materials/M_Glass"
FRAME_MAT = "/Game/Materials/M_Frame"
EXT_MAT = "/Game/Materials/M_Glass_Exterior"
FOLDER = "Floor1/Walls/Glass"
# Dec 9 height change (tower_levels.py): storeys 320 -> 380, ceiling at 345, walls run up into the roof slab to 380
WALL_TOP = 380.0             # was 320
RAISE = 60.0                 # glass reaching the old ceiling keeps its bottom and grows this much
CEIL_SHIFT = 25.0            # pieces at the ceiling (the glass head) moved up this much

# solid wall label -> new glass wall number (wall_glass_<n>_*), clear of the 0..17 built so far
WALLS = {"wall_solid_0": 20, "wall_solid_1": 21, "wall_solid_2": 22, "wall_solid_3": 23,
         "wall_solid_5": 24, "wall_solid_6": 25, "wall_solid_7": 26, "wall_solid_8": 27,
         # Dec 7, later (Ryan selected them in the editor): open office | east hall, Trinity | Grady
         "wall_solid_12": 28, "wall_solid_13": 29}

# art label -> new (x, y, z, yaw), or None to take it off. Yaw 90 faces -X, 180 faces -Y.
ART = {
    "art_office_kori_0_photo_sea_dusk": None,
    "art_office_alex_0_photo_sea_dawn": None,
    "art_office_quinn_0_line_contour": None,
    # Katrina and Derek: the solid side wall on the ocean side of the office (x 1042.5 face)
    "art_office_katrina_0_canvas_gesture": (1042.5, -995.0, 112.0, 90.0),
    "art_office_derek_0_canvas_forms": (1042.5, 117.5, 112.0, 90.0),
    # Bridget, Max, Zane: the solid back wall (y 457.5 face), between the shelf and the floor lamp
    "art_office_bridget_0_line_contour": (-455.0, 457.5, 112.0, 180.0),
    "art_office_max_0_canvas_field": (-15.0, 457.5, 112.0, 180.0),
    "art_office_zane_0_line_arcs": (427.0, 457.5, 112.0, 180.0),
    # east hall: no solid wall left there
    "art_room_main_east_hall_0_line_contour": None,
    # Trinity and Grady: their solid back wall (wall_solid_14, x 592.5 face), between shelf and floor lamp
    "art_office_trinity_0_photo_ridges": (592.5, 735.0, 112.0, 90.0),
    "art_office_grady_0_line_arcs": (592.5, 1175.0, 112.0, 90.0),
}

actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
assets = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
log = []


def spawn(mesh, mat, label, x, y, z, sx, sy, sz, shadows, yaw=90.0):
    a = actors.spawn_actor_from_object(mesh, unreal.Vector(x, y, z), unreal.Rotator(pitch=0.0, yaw=yaw, roll=0.0))
    a.set_actor_label(label)
    a.set_actor_scale3d(unreal.Vector(sx, sy, sz))
    a.set_folder_path(FOLDER)
    c = a.static_mesh_component
    c.set_material(0, mat)
    c.set_editor_property("cast_shadow", shadows)
    return a


def glass_wall(wall, n, mesh, glass, frame):
    """Framed glass over the solid wall's span, at its centre line, along UE Y or UE X."""
    o, e = wall.get_actor_bounds(False)
    along_y = e.y >= e.x
    line, u0, u1 = (o.x, o.y - e.y, o.y + e.y) if along_y else (o.y, o.x - e.x, o.x + e.x)
    yaw = 90.0 if along_y else 0.0
    at = (lambda u: (line, u)) if along_y else (lambda u: (u, line))
    mid = (u0 + u1) / 2.0
    name = f"wall_glass_{n}_"

    def put(mat, label, u, z, sx, sy, sz, shadows):
        x, y = at(u)
        spawn(mesh, mat, label, x, y, z, sx, sy, sz, shadows, yaw)

    for half, (a, b) in (("a", (u0, mid)), ("b", (mid, u1))):
        ln, c = (b - a) / 100.0, (a + b) / 2.0
        put(glass, name + "pane_" + half, c, 158.5 + RAISE / 2, ln, 0.02, 3.07 + RAISE / 100.0, False)
        put(frame, name + "sill_" + half, c, 2.5, ln, 0.08, 0.05, True)
    put(frame, name + "head", mid, 316.0 + CEIL_SHIFT, (u1 - u0) / 100.0, 0.08, 0.08, True)
    put(frame, name + "end0", u0 + 2.5, WALL_TOP / 2, 0.05, 0.09, WALL_TOP / 100.0, True)
    put(frame, name + "end1", u1 - 2.5, WALL_TOP / 2, 0.05, 0.09, WALL_TOP / 100.0, True)
    put(frame, name + "post1", mid, WALL_TOP / 2, 0.05, 0.09, WALL_TOP / 100.0, True)
    return u0, u1


def const(mat, v, x, y):
    n = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, x, y)
    n.set_editor_property("r", v)
    return n


def exterior_glass():
    """M_Glass, a bit darker: deeper tint, a little less see-through face-on."""
    if assets.does_asset_exist(EXT_MAT):
        mat = assets.load_asset(EXT_MAT)
    else:
        mat = assets.duplicate_asset(GLASS_MAT, EXT_MAT)
    mel.delete_all_material_expressions(mat)
    col = mel.create_material_expression(mat, unreal.MaterialExpressionConstant3Vector, -400, 0)
    col.set_editor_property("constant", unreal.LinearColor(0.012, 0.022, 0.024, 1.0))
    mel.connect_material_property(col, "", MP.MP_BASE_COLOR)
    fr = mel.create_material_expression(mat, unreal.MaterialExpressionFresnel, -600, 200)
    fr.set_editor_property("exponent", 4.0)
    fr.set_editor_property("base_reflect_fraction", 0.04)
    lerp = mel.create_material_expression(mat, unreal.MaterialExpressionLinearInterpolate, -400, 200)
    mel.connect_material_expressions(const(mat, 0.24, -600, 120), "", lerp, "A")   # interior glass: 0.12
    mel.connect_material_expressions(const(mat, 0.62, -600, 320), "", lerp, "B")   # interior glass: 0.55
    mel.connect_material_expressions(fr, "", lerp, "Alpha")
    mel.connect_material_property(lerp, "", MP.MP_OPACITY)
    mel.connect_material_property(const(mat, 0.02, -400, 400), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(const(mat, 1.0, -400, 480), "", MP.MP_SPECULAR)
    mel.recompile_material(mat)
    assets.save_loaded_asset(mat, False)
    return mat


def main():
    by_label = {a.get_actor_label(): a for a in actors.get_all_level_actors()}
    mesh = assets.load_asset(CUBE)
    glass, frame = assets.load_asset(GLASS_MAT), assets.load_asset(FRAME_MAT)

    for label, n in WALLS.items():
        wall = by_label.get(label)
        if wall is None:
            log.append(f"{label}: already glass" if f"wall_glass_{n}_head" in by_label else f"{label}: MISSING")
            continue
        # anything else hanging on this wall (other than the art handled below)?
        o, e = wall.get_actor_bounds(False)
        for k, a in by_label.items():
            if k == label or k.startswith(("wall_", "floor", "room_", "office_", "HLOD")) or k in ART:
                continue
            p = a.get_actor_location()
            if abs(p.x - o.x) < 25 and o.y - e.y <= p.y <= o.y + e.y and p.z > 60:
                log.append(f"  note: {k} at {p.x:.0f},{p.y:.0f},{p.z:.0f} is near {label}")
        y0, y1 = glass_wall(wall, n, mesh, glass, frame)
        actors.destroy_actor(wall)
        log.append(f"{label} -> wall_glass_{n} at x {o.x:.0f}, y {y0:.0f}..{y1:.0f}")

    for label, where in ART.items():
        a = by_label.get(label)
        if a is None:
            log.append(f"{label}: not in level (already taken off?)")
            continue
        if where is None:
            actors.destroy_actor(a)
            log.append(f"{label}: taken off (no solid wall left in the office)")
        else:
            x, y, z, yaw = where
            a.modify()   # mark the actor's package dirty so save_dirty_packages writes the move
            a.set_actor_location(unreal.Vector(x, y, z), False, False)
            a.set_actor_rotation(unreal.Rotator(pitch=0.0, yaw=yaw, roll=0.0), False)
            log.append(f"{label}: moved to {x:.0f},{y:.0f} yaw {yaw:.0f}")

    ext = exterior_glass()
    n = 0
    for k, a in by_label.items():
        if k.startswith("wall_window_") and any(k.endswith(s) for s in ("_pane", "_pane_a", "_pane_b", "_transom", "_door")):
            a.modify()
            a.static_mesh_component.set_material(0, ext)
            n += 1
    log.append(f"M_Glass_Exterior on {n} outside window pieces")

    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    log.append("saved")


try:
    main()
except Exception:
    import traceback
    log.append(traceback.format_exc())
unreal.log("MCPGLASS " + " | ".join(log))
