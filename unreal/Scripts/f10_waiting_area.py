"""Waiting area on floor 10 (job f10_waiting_area).

Brief (unreal/Jobs/SWARM.md section 8): once the FLY wall is gone, the reception room becomes a calm waiting area
facing the reception booth (job f10_reception_desk). White, light grey and black.

The room already has a seating group from the level (not moved, not replaced): sofa furn_266 against the south
wall (-1340, -470) facing north, rug furn_265 (-1340, -350), side table furn_267 (-1340, -340) with its plant and
props, and planters furn_269/270/271. This script COMPLETES that group:

What it builds (level Floor1, floor top z 3, units cm, z up):
- Two lounge armchairs (kt_furn_armchair_lounge) on the north side of the rug at about y -230, x -1400 and -1280,
  turned to face south toward the sofa. White.
- Floor lamp (kt_furn_lamp_floor) at the sofa's east end, (-1200, -470), clear of planter furn_269 at the west end.
  Black.
- No coffee table: the existing side table furn_267 takes that spot.
- Nothing of its own at the sofa, rug or planters: those are not made here.

Everything stays west of x -1060. The north half of the room (y > -150) stays open as the walkway.

Furniture is turned to face the target direction. That assumes the mesh's front is along its shorter horizontal
axis, which is the usual layout for sofas and chairs. Check this in the shots.

Checks (logged): every wait_ actor's bounds against every furn_*, cushion_* and prop_* actor's bounds. An
overlap is logged as a CLASH line. Any wait_ actor past x -1060 or north of y -150 is a WARNING line.

Labels start with wait_, folder Floor1/Reception. Materials are /Game/Reception/M_Wait_*.
Safe to re-run: destroys every wait_* actor first. Never saves. Never moves or deletes any other actor.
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

FZ = 3.0                       # floor top, floor 10
ROOM = (-1475.0, -1060.0, -525.0, 135.0)   # x0, x1, y0, y1
WEST_OF_X = -1060.0            # everything of ours stays west of this
NORTH_OPEN_Y = -150.0          # y above this stays open as the walkway
BOOTH_X_MAX = -1010.0          # nothing may reach east of this

ARMCHAIR = "/Game/FurnitureHQ/kt_furn_armchair_lounge/StaticMeshes/kt_furn_armchair_lounge"
LAMP = "/Game/FurnitureHQ/kt_furn_lamp_floor/kt_furn_lamp_floor/StaticMeshes/kt_furn_lamp_floor"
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
    L.append(f"{key}: no FurnitureHQ mesh found, using a cylinder or box")
    return None, None


def stand(a, cx, cy, face_deg):
    """Turn a so its front points at face_deg (0 = east, 90 = north, -90 = south), or leave the turn alone when
    face_deg is None. Then put its bounds centre at (cx, cy) with its bottom on the floor.

    Front is taken as the short horizontal axis: local +X when the mesh is longer along Y, local +Y when it is
    longer along X. At yaw 0 that gives front = +X, so yaw = face. For the local +Y case, yaw = face - 90."""
    if face_deg is not None:
        _, ext = a.get_actor_bounds(False)[:2]
        yaw = face_deg - 90.0 if ext.x >= ext.y else face_deg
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


def spawn_mesh(label, mesh, mat, cx, cy, face_deg=None):
    a = eas.spawn_actor_from_object(mesh, unreal.Vector(0.0, 0.0, FZ), unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    stand(a, cx, cy, face_deg)
    paint(a, mat)
    made.append(a)
    return a


def cyl(label, cx, cy, diam, h, z0, mat):
    """Cylinder of diameter diam and height h, bottom at z0, centred on (cx, cy)."""
    a = eas.spawn_actor_from_object(unreal.load_asset("/Engine/BasicShapes/Cylinder"),
                                    unreal.Vector(cx, cy, z0 + h / 2.0),
                                    unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
    a.set_actor_scale3d(unreal.Vector(diam / 100.0, diam / 100.0, h / 100.0))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    paint(a, mat)
    made.append(a)
    return a


def box_of(a):
    """(xmin, xmax, ymin, ymax, zmin, zmax) of an actor's bounds."""
    o, e = a.get_actor_bounds(False)[:2]
    return (o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y, o.z - e.z, o.z + e.z)


def overlap(b1, b2):
    return all(b1[i] < b2[i + 1] and b2[i] < b1[i + 1] for i in (0, 2, 4))


def scan_in_way(acts):
    x0, x1, y0, y1 = ROOM
    for label, a in acts.items():
        if not label.startswith("furn_"):
            continue
        b = box_of(a)
        if b[1] > x0 and b[0] < x1 and b[3] > y0 and b[2] < y1:
            L.append(f"furn_* actor in the room (not moved): {label}")


def record(a):
    b = box_of(a)
    loc = a.get_actor_location()
    lab = a.get_actor_label()
    mesh = "primitive"
    try:
        mesh = a.static_mesh_component.get_static_mesh().get_path_name()
    except Exception:  # noqa: BLE001
        pass
    L.append(f"{lab}: {mesh} at ({loc.x:.1f}, {loc.y:.1f}, {loc.z:.1f}) yaw {a.get_actor_rotation().yaw:.1f}; "
             f"bounds x {b[0]:.1f}..{b[1]:.1f}, y {b[2]:.1f}..{b[3]:.1f}, z {b[4]:.1f}..{b[5]:.1f}")
    if b[1] > WEST_OF_X:
        L.append(f"  WARNING {lab} reaches x {b[1]:.1f}, past the limit {WEST_OF_X}")
    if b[1] > BOOTH_X_MAX:
        L.append(f"  WARNING {lab} reaches east of the booth limit x {BOOTH_X_MAX}")
    if b[3] > NORTH_OPEN_Y:
        L.append(f"  WARNING {lab} reaches y {b[3]:.1f}, into the open walkway north of y {NORTH_OPEN_Y}")


def clash_check(others):
    """Every wait_ actor's bounds against the existing furn_*, cushion_* and prop_* bounds."""
    n = 0
    for a in made:
        wb = box_of(a)
        for label, o in others.items():
            if not label.startswith(("furn_", "cushion_", "prop_")):
                continue
            if overlap(wb, box_of(o)):
                n += 1
                L.append(f"CLASH {a.get_actor_label()} with {label}")
    L.append(f"clash check: {n} overlap(s) against furn_*, cushion_*, prop_* actors")


def run():
    global HITS
    acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
    others = {k: a for k, a in acts.items() if not k.startswith(P)}
    old = [a for k, a in acts.items() if k.startswith(P)]
    for a in old:
        eas.destroy_actor(a)
    L.append(f"destroyed {len(old)} earlier {P}* actors")
    scan_in_way(acts)

    HITS = discover()
    arm_p, arm_m = pick("armchair", ARMCHAIR)
    lamp_p, lamp_m = pick("lamp", LAMP)

    # ---- materials: white and black
    white = flat("M_Wait_White", (0.90, 0.90, 0.88), 0.45)
    black = flat("M_Wait_Black", (0.02, 0.02, 0.021), 0.35)

    # ---- two lounge armchairs on the north side of the rug, facing south toward the sofa
    for i, x in enumerate((-1400.0, -1280.0), start=1):
        if arm_m is not None:
            spawn_mesh(f"armchair{i}", arm_m, white, x, -230.0, face_deg=-90.0)
        else:
            a = eas.spawn_actor_from_object(unreal.load_asset("/Engine/BasicShapes/Cube"),
                                            unreal.Vector(x, -230.0, FZ + 40.0),
                                            unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
            a.set_actor_scale3d(unreal.Vector(0.8, 0.8, 0.8))
            a.set_actor_label(f"{P}armchair{i}")
            a.set_folder_path(FOLDER)
            paint(a, white)
            made.append(a)
            L.append(f"armchair{i}: mesh missing, 80 cm box used")

    # ---- floor lamp at the sofa's east end, clear of planter furn_269 at the west end
    if lamp_m is not None:
        spawn_mesh("lamp", lamp_m, black, -1200.0, -470.0)
    else:
        cyl("lamp", -1200.0, -470.0, 30.0, 160.0, FZ, black)
        L.append("lamp: mesh missing, cylinder used")

    for a in made:
        record(a)
    clash_check(others)
    L.append(f"made {len(made)} {P}* actors; meshes used: armchair={arm_p}, lamp={lamp_p}")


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
