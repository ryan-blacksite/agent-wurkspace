"""Waiting area on floor 10 (job f10_waiting_area).

Brief (unreal/Jobs/SWARM.md section 8): once the FLY wall is gone, the reception room becomes a calm waiting area
facing the reception booth (job f10_reception_desk). White, light grey and black.

The room already has a seating group from the level (not moved, not replaced): sofa furn_266 against the south
wall (-1340, -470) facing north, rug furn_265 (-1340, -350), side table furn_267 (-1340, -340) with its plant and
props, and planters furn_269/270/271. This script COMPLETES that group:

What it builds (level Floor1, floor top z 3, units cm, z up):
- Two lounge armchairs (kt_furn_armchair_lounge) on the north side of the rug, CHAIR_SPREAD cm either side of the
  sofa's centre line (x -1340), facing south toward the sofa and each toed in CHAIR_TOE_IN degrees toward the
  middle, so they read as a conversation group. Front edge RUG_LAP cm onto the rug. Warm oatmeal boucle fabric
  (M_Wait_Fabric); slots named like legs/feet/metal/wood get black instead.
- Floor lamp (kt_furn_lamp_floor) at the sofa's east end, (-1200, -470), clear of planter furn_269 at the west end.
  Black.
- No coffee table: the existing side table furn_267 takes that spot.
- Nothing of its own at the sofa, rug or planters: those are not made here.

Everything stays west of x -1060. The north half of the room (y > -150) stays open as the walkway.

Furniture is turned to face the target direction. That assumes the mesh's front is along its shorter horizontal
axis, which is the usual layout for sofas and chairs. Check this in the shots.

Checks (logged): every wait_ actor's bounds against every furn_*, cushion_* and prop_* actor's bounds. An
overlap is logged as a CLASH line, except the armchairs standing on the rug, which is intended and logged as
"on rug". Bounds are axis-aligned, so for the angled chairs the check is on the safe side. The gap between the two
chairs is logged too. Any wait_ actor past x -1060 or north of y -150 is a WARNING line.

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

GROUP_X = -1340.0             # centre line of the sofa and rug
CHAIR_SPREAD = 70.0            # each armchair's centre is this far from GROUP_X (about 28 cm between the fronts)
CHAIR_TOE_IN = 12.0            # degrees each armchair turns from due south toward the centre line
CHAIR_Y = -230.0               # armchair centre y when the rug is not found
RUG_LAP = 12.0                 # armchair fronts reach this far onto the rug
RUG = "furn_265"
LEG_WORDS = ("leg", "foot", "feet", "metal", "wood")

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


def fabric(name, dark, light, rough):
    """Boucle / wool look: fine world-space noise mixes two close tones (the nubby weave), and a fresnel term
    lightens grazing angles a little (the soft fuzz of the pile). Not saved, same as flat()."""
    m = unreal.load_asset(f"{MATS}/{name}") or tools.create_asset(
        name, MATS, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)

    def vec(rgb, x, y):
        c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, x, y)
        c.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
        return c

    def const(v, x, y):
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, x, y)
        k.set_editor_property("r", v)
        return k

    def lerp(a, b, alpha, x, y):
        n = mel.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, x, y)
        for src, pin in ((a, "A"), (b, "B"), (alpha, "Alpha")):
            mel.connect_material_expressions(src, "", n, pin)
        return n

    # position input left open = world position; scale 0.8 gives nubs of roughly a centimetre
    weave = mel.create_material_expression(m, unreal.MaterialExpressionNoise, -900, 0)
    for k, v in (("scale", 0.8), ("levels", 2), ("output_min", 0.0), ("output_max", 1.0), ("turbulence", True),
                 ("quality", 2), ("noise_function", unreal.NoiseFunction.NOISEFUNCTION_GRADIENT_ALU)):
        weave.set_editor_property(k, v)
    col = lerp(vec(dark, -900, -250), vec(light, -900, -150), weave, -650, -100)
    fuzz = mel.create_material_expression(m, unreal.MaterialExpressionFresnel, -900, 250)
    fuzz.set_editor_property("exponent", 3.0)
    fuzz.set_editor_property("base_reflect_fraction", 0.0)
    sheen = tuple(min(1.0, c * 1.25) for c in light)
    mel.connect_material_property(lerp(col, vec(sheen, -650, 150), fuzz, -400, 0), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(const(rough, -400, 200), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(const(0.0, -400, 300), "", MP.MP_METALLIC)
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


def paint(a, mat, leg_mat=None):
    """Override every material slot on this actor's own component. With leg_mat, slots named like legs get that."""
    comp = a.static_mesh_component
    names = [str(s) for s in comp.get_material_slot_names()]
    for i in range(max(1, comp.get_num_materials())):
        slot = names[i] if i < len(names) else ""
        is_leg = leg_mat is not None and any(w in slot.lower() for w in LEG_WORDS)
        comp.set_material(i, leg_mat if is_leg else mat)
        L.append(f"  {a.get_actor_label()} slot {i} '{slot}': {(leg_mat if is_leg else mat).get_name()}")


def spawn_mesh(label, mesh, mat, cx, cy, face_deg=None, leg_mat=None):
    a = eas.spawn_actor_from_object(mesh, unreal.Vector(0.0, 0.0, FZ), unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    stand(a, cx, cy, face_deg)
    paint(a, mat, leg_mat)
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
        mesh = a.static_mesh_component.get_editor_property("static_mesh").get_path_name()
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
            if not overlap(wb, box_of(o)):
                continue
            if label.startswith(RUG) and "armchair" in a.get_actor_label():
                L.append(f"{a.get_actor_label()} on rug {label} (intended)")
                continue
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

    # ---- materials: oatmeal boucle for the armchairs, black for the lamp and any chair legs
    cloth = fabric("M_Wait_Fabric", (0.47, 0.42, 0.36), (0.62, 0.57, 0.50), 0.9)
    black = flat("M_Wait_Black", (0.02, 0.02, 0.021), 0.35)

    # ---- two lounge armchairs on the north side of the rug, facing the sofa, each toed in toward the centre line
    chairs = []
    for i, side in enumerate((-1.0, 1.0), start=1):          # west chair, then east chair
        x = GROUP_X + side * CHAIR_SPREAD
        if arm_m is not None:
            # -90 is due south; the west chair turns a little east (toward 0), the east chair a little west
            chairs.append(spawn_mesh(f"armchair{i}", arm_m, cloth, x, CHAIR_Y,
                                     face_deg=-90.0 - side * CHAIR_TOE_IN, leg_mat=black))
        else:
            a = eas.spawn_actor_from_object(unreal.load_asset("/Engine/BasicShapes/Cube"),
                                            unreal.Vector(x, CHAIR_Y, FZ + 40.0),
                                            unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
            a.set_actor_scale3d(unreal.Vector(0.8, 0.8, 0.8))
            a.set_actor_label(f"{P}armchair{i}")
            a.set_folder_path(FOLDER)
            paint(a, cloth)
            made.append(a)
            chairs.append(a)
            L.append(f"armchair{i}: mesh missing, 80 cm box used")

    # ---- slide the armchairs north or south so their fronts sit RUG_LAP cm onto the rug's north edge
    rug = next((a for k, a in others.items() if k.startswith(RUG)), None)
    if rug is None:
        L.append(f"rug {RUG}* not found; armchairs left at y {CHAIR_Y}")
    else:
        rug_north = box_of(rug)[3]
        for a in chairs:
            b = box_of(a)
            dy = (rug_north - RUG_LAP) - b[2]
            dy = max(-30.0, min(dy, 30.0, NORTH_OPEN_Y - 5.0 - b[3]))     # small nudge only; stay out of the walkway
            a.add_actor_world_offset(unreal.Vector(0.0, dy, 0.0), False, False)
        L.append(f"rug north edge y {rug_north:.1f}; armchair fronts set {RUG_LAP} cm onto it where the limits allow")
    if len(chairs) == 2:
        gap = box_of(chairs[1])[0] - box_of(chairs[0])[1]
        L.append(f"gap between the armchairs (nearest corners, at the fronts): {gap:.1f} cm"
                 + ("" if gap >= 20.0 else "  WARNING under 20 cm"))
        L.append(f"armchair1 clearance to the west wall x {ROOM[0]}: {box_of(chairs[0])[0] - ROOM[0]:.1f} cm")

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
