"""Waiting area on floor 10 (job f10_waiting_area).

Brief (unreal/Jobs/SWARM.md section 8): once the FLY wall is gone, the reception room becomes a calm waiting area
facing the reception booth (job f10_reception_desk). White, light grey and black.

What it builds (level Floor1, floor top z 3, units cm, z up):
- Room x -1475..-1060, y -525..135. Booth centre (-892, -437), its west opening at about x -966.
  Everything stays west of x -1010, and the seating stays west of x -1086, so a walkway of 120 cm or more
  is left between the seating and the booth opening.
- Sofa (kt_furn_sofa_lounge) against the west wall at (-1418, -330), light grey.
- Two lounge armchairs (kt_furn_armchair_lounge) at (-1245, -190) and (-1245, -470), white.
- Coffee table at (-1290, -330): a FurnitureHQ coffee table if one is found, else a white top on a black pedestal.
- Floor lamp (kt_furn_lamp_floor) at (-1438, -170), black.
- Tall planter (kt_furn_planter_floor) at (-1436, -488), black.
- Rug at (-1320, -330), 240 x 190 x 1 cm, bottom 0.6 cm above the floor top, light grey.

Furniture is turned to face east (toward the booth). That assumes the mesh's front is along its shorter
horizontal axis, which is the usual layout for sofas and chairs. Check this in the shots.

Labels start with wait_, folder Floor1/Reception. Materials are /Game/Reception/M_Wait_*.
Safe to re-run: destroys every wait_* actor first. Never saves. Never moves or deletes any other actor;
furn_* actors that overlap the room are listed in the log only.
Log: unreal/Scripts/f10_waiting_area.txt (next to this script).

Run in the live editor (Bridget runs it; this script never saves):
    py "Scripts/f10_waiting_area.py"
"""

import os
import traceback

import unreal

P = "wait_"
FOLDER = "Floor1/Reception"
MATS = "/Game/Reception"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"

FZ = 3.0                       # floor top, floor 10
ROOM = (-1475.0, -1060.0, -525.0, 135.0)   # x0, x1, y0, y1
BOOTH_X_MAX = -1010.0          # nothing may reach east of this
SEAT_X_MAX = -1086.0           # keeps a 120 cm walkway to the booth opening (about x -966)

MESH = {
    "sofa": "/Game/FurnitureHQ/kt_furn_sofa_lounge/kt_furn_sofa_lounge/StaticMeshes/kt_furn_sofa_lounge",
    "armchair": "/Game/FurnitureHQ/kt_furn_armchair_lounge/StaticMeshes/kt_furn_armchair_lounge",
    "lamp": "/Game/FurnitureHQ/kt_furn_lamp_floor/kt_furn_lamp_floor/StaticMeshes/kt_furn_lamp_floor",
    "plant": "/Game/FurnitureHQ/kt_furn_planter_floor/kt_furn_planter_floor/StaticMeshes/kt_furn_planter_floor",
}
KEYWORDS = ("sofa", "lounge", "armchair", "coffee", "table", "plant", "lamp", "rug")

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()
L = []
made = []
HITS = []


def flat(name, rgb, rough):
    """A plain material in /Game/Reception, rebuilt on every run (same approach as f10_reception_desk.py)."""
    m = unreal.load_asset(f"{MATS}/{name}") or tools.create_asset(
        name, MATS, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    c.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(c, "", MP.MP_BASE_COLOR)
    k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 150)
    k.set_editor_property("r", rough)
    mel.connect_material_property(k, "", MP.MP_ROUGHNESS)
    k2 = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 250)
    k2.set_editor_property("r", 0.0)
    mel.connect_material_property(k2, "", MP.MP_METALLIC)
    mel.recompile_material(m)
    return m


def asset_path(name):
    """'/Game/A/Name.Name' -> '/Game/A/Name' (the dot must come after the last slash)."""
    dot = name.rfind(".")
    return name[:dot] if dot > name.rfind("/") else name


def load_mesh(path):
    obj = unreal.load_asset(path)
    return obj if isinstance(obj, unreal.StaticMesh) else None


def discover():
    names = list(unreal.EditorAssetLibrary.list_assets("/Game/FurnitureHQ", recursive=True))
    hits = [n for n in names if any(k in n.lower() for k in KEYWORDS)]
    L.append(f"FurnitureHQ assets listed: {len(names)}; names matching {', '.join(KEYWORDS)}: {len(hits)}")
    for n in hits[:400]:
        L.append(f"  considered: {n}")
    return hits


def pick(key, known):
    """The known FurnitureHQ mesh if it loads, else the first keyword match that is a static mesh."""
    m = load_mesh(known)
    if m is not None:
        return known, m
    for n in HITS:
        if key in n.lower():
            p = asset_path(n)
            m = load_mesh(p)
            if m is not None:
                L.append(f"{key}: known path missing, using {p}")
                return p, m
    L.append(f"{key}: no FurnitureHQ mesh found, using a box or cylinder")
    return None, None


def stand(a, cx, cy, face_east):
    """Turn a to face east (optional), then put its bounds centre at (cx, cy) with its bottom on the floor."""
    if face_east:
        _, ext = a.get_actor_bounds(False)[:2]
        yaw = -90.0 if ext.x >= ext.y else 0.0   # short axis to +x (east) for the long-axis-x case
        a.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw), False)
    origin, ext = a.get_actor_bounds(False)[:2]
    loc = a.get_actor_location()
    a.set_actor_location(unreal.Vector(loc.x + cx - origin.x, loc.y + cy - origin.y,
                                       loc.z + FZ - (origin.z - ext.z)), False, False)


def paint(a, mat):
    comp = a.static_mesh_component
    n = 1
    try:
        n = max(1, len(comp.get_static_mesh().static_materials))
    except Exception:  # noqa: BLE001
        pass
    for i in range(n):
        comp.set_material(i, mat)


def spawn_mesh(label, mesh, mat, cx, cy, face_east=True):
    a = eas.spawn_actor_from_object(mesh, unreal.Vector(0.0, 0.0, FZ), unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    stand(a, cx, cy, face_east)
    paint(a, mat)
    made.append(a)
    return a


def block(label, cx, cy, sx, sy, sz, z0, mat):
    """Box of size sx x sy x sz (cm), bottom at z0, centred on (cx, cy)."""
    a = eas.spawn_actor_from_object(unreal.load_asset(CUBE), unreal.Vector(cx, cy, z0 + sz / 2.0),
                                    unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
    a.set_actor_scale3d(unreal.Vector(sx / 100.0, sy / 100.0, sz / 100.0))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    paint(a, mat)
    made.append(a)
    return a


def cyl(label, cx, cy, diam, h, z0, mat):
    """Cylinder of diameter diam and height h, bottom at z0, centred on (cx, cy)."""
    a = eas.spawn_actor_from_object(unreal.load_asset(CYL), unreal.Vector(cx, cy, z0 + h / 2.0),
                                    unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
    a.set_actor_scale3d(unreal.Vector(diam / 100.0, diam / 100.0, h / 100.0))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    paint(a, mat)
    made.append(a)
    return a


def scan_in_way(acts):
    x0, x1, y0, y1 = ROOM
    for label, a in acts.items():
        if not label.startswith("furn_"):
            continue
        o, e = a.get_actor_bounds(False)[:2]
        if o.x + e.x > x0 and o.x - e.x < x1 and o.y + e.y > y0 and o.y - e.y < y1:
            L.append(f"furn_* actor in the room (not moved): {label}")


def record(a):
    o, e = a.get_actor_bounds(False)[:2]
    loc = a.get_actor_location()
    lab = a.get_actor_label()
    mesh = "primitive"
    try:
        mesh = a.static_mesh_component.get_static_mesh().get_path_name()
    except Exception:  # noqa: BLE001
        pass
    L.append(f"{lab}: {mesh} at ({loc.x:.1f}, {loc.y:.1f}, {loc.z:.1f}) yaw {a.get_actor_rotation().yaw:.1f}; "
             f"bounds x {o.x - e.x:.1f}..{o.x + e.x:.1f}, y {o.y - e.y:.1f}..{o.y + e.y:.1f}, "
             f"z {o.z - e.z:.1f}..{o.z + e.z:.1f}")
    if o.x + e.x > SEAT_X_MAX:
        L.append(f"  WARNING {lab} reaches x {o.x + e.x:.1f}, past the walkway limit {SEAT_X_MAX}")
    if o.x + e.x > BOOTH_X_MAX:
        L.append(f"  WARNING {lab} reaches east of the booth limit x {BOOTH_X_MAX}")


def run():
    global HITS
    acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
    old = [a for k, a in acts.items() if k.startswith(P)]
    for a in old:
        eas.destroy_actor(a)
    L.append(f"destroyed {len(old)} earlier {P}* actors")
    scan_in_way(acts)

    HITS = discover()
    sofa_p, sofa_m = pick("sofa", MESH["sofa"])
    arm_p, arm_m = pick("armchair", MESH["armchair"])
    lamp_p, lamp_m = pick("lamp", MESH["lamp"])
    plant_p, plant_m = pick("plant", MESH["plant"])
    table_p, table_m = pick("coffee", "/Game/FurnitureHQ/__none__")

    # ---- materials: white, light grey, black
    white = flat("M_Wait_White", (0.90, 0.90, 0.88), 0.45)
    grey = flat("M_Wait_LightGrey", (0.62, 0.62, 0.63), 0.55)
    black = flat("M_Wait_Black", (0.02, 0.02, 0.021), 0.35)
    rug_m = flat("M_Wait_Rug", (0.78, 0.78, 0.77), 0.95)

    # ---- rug: 0.6 cm above the floor top, 1 cm thick, so no surface shares a height with the floor
    block("rug", -1320.0, -330.0, 240.0, 190.0, 1.0, FZ + 0.6, rug_m)

    # ---- sofa against the west wall, facing the booth
    if sofa_m is not None:
        spawn_mesh("sofa", sofa_m, grey, -1418.0, -330.0)
    else:
        block("sofa", -1418.0, -330.0, 90.0, 200.0, 80.0, FZ, grey)

    # ---- two lounge armchairs facing east
    for i, y in enumerate((-190.0, -470.0), start=1):
        if arm_m is not None:
            spawn_mesh(f"armchair{i}", arm_m, white, -1245.0, y)
        else:
            block(f"armchair{i}", -1245.0, y, 80.0, 80.0, 80.0, FZ, white)

    # ---- coffee table: FurnitureHQ table if found, else a white top on a black pedestal
    if table_m is not None:
        spawn_mesh("table", table_m, white, -1290.0, -330.0, face_east=False)
    else:
        cyl("table_base", -1290.0, -330.0, 50.0, 1.0, FZ, black)
        cyl("table_pedestal", -1290.0, -330.0, 8.0, 40.5, FZ, black)
        cyl("table_top", -1290.0, -330.0, 90.0, 2.0, FZ + 40.0, white)
        L.append("coffee table: primitive (white top, black pedestal)")

    # ---- floor lamp and tall planter, black
    if lamp_m is not None:
        spawn_mesh("lamp", lamp_m, black, -1438.0, -170.0, face_east=False)
    else:
        cyl("lamp", -1438.0, -170.0, 30.0, 160.0, FZ, black)
    if plant_m is not None:
        spawn_mesh("plant", plant_m, black, -1436.0, -488.0, face_east=False)
    else:
        cyl("plant", -1436.0, -488.0, 50.0, 60.0, FZ, black)

    for a in made:
        record(a)
    L.append(f"made {len(made)} {P}* actors; meshes used: sofa={sofa_p}, armchair={arm_p}, table={table_p}, "
             f"lamp={lamp_p}, plant={plant_p}")
    L.append("rug: 240 x 190 x 1 cm, bottom at z 3.6 (0.6 above the floor top)")


def write_log():
    path = os.path.splitext(__file__)[0] + ".txt"
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")


try:
    run()
except Exception:
    L.append("ERROR:\n" + traceback.format_exc())
    write_log()
    raise
write_log()
