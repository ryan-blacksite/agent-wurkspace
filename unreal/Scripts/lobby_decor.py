"""Lobby decor: a few small finishing pieces in the ground lobby (job lobby_decor).

Brief (unreal/Jobs/SWARM.md section 4; there is no separate verbatim quote from Ryan for this job):
    "a few of: a slim black magazine rack or console by each sofa, low planters with real-looking leafy plants
    along the inside of the curtain wall, a framed abstract print on the wood-lined hall wall, a brass umbrella
    stand by the entrance. Keep walkways clear."

What it builds (all labelled lobx_*, folder Lobby/Decor; positions read from tower_lobby.py):
- 2 magazine consoles, one beside each lounge sofa: black body, two magazines on top, 4 cm clear of the sofa back.
- 3 indoor palm planters along the inside of the curtain wall (y -1280, x -1380, -560, -360): 70 x 70 x 60 cm
  black planter, soil, one SM_ext_palm at scale 0.42 (leaf reaches roughly 1.5 m above the rim).
- 1 framed abstract print on the hall wall face (y 40, x 410..530, z 95..245): black frame, cream canvas, three shapes.
- 1 umbrella stand just outside the entrance (-1400, -760): 55 cm black body, 18 cm radius, 2 cm brass rim band,
  with two black umbrellas.

Only adds. On start it destroys every lobx_* actor, then builds again. It never touches lobby_* actors, creates
no assets and saves nothing. Needs tower_lobby.py to have run first (it creates the materials used here).

Run:
    py "Scripts/lobby_decor.py"
"""
import os
import sys
import traceback

import unreal

sys.path.insert(0, os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "Scripts"))
import tower_levels as TL  # noqa: E402

P = "lobx_"
FOLDER = "Lobby/Decor"
CUBE, CYL = "/Engine/BasicShapes/Cube", "/Engine/BasicShapes/Cylinder"
PALM = "/Game/Exterior/Props/SM_ext_palm"
MATS = "/Game/Materials/Lobby"
EXT = "/Game/Materials/Exterior"
MAT_PATHS = {
    "black": f"{MATS}/M_Lobby_Black",
    "brass": f"{MATS}/M_Lobby_Brass",
    "cream": f"{MATS}/M_Lobby_BookCream",
    "dark": f"{MATS}/M_Lobby_BookDark",
    "stone": f"{MATS}/M_Lobby_StoneFascia",
    "soil": f"{EXT}/M_Ext_Soil",
    "leaf": f"{EXT}/M_Ext_Leaf",
    "bark": f"{EXT}/M_Ext_PalmBark",
}

# Same base as tower_lobby.py (Z0), and its floor plane sits 0.4 above that (shell "floor").
Z0 = TL.GROUND + 0.8
FLOOR = Z0 + 0.4

GY = 1344.0                  # curtain wall on the left (y = -GY); the lobby glass line
SOFA_Y = (-1000.0, 200.0)    # lounge sofa centres (x -720); the sofas face the aisle
SOFA_BACK_X = -900.0         # x of the sofa back's face, estimated from the lobby shot (not measured)
CONSOLE_D = 40.0             # console depth along x
CONSOLE_X = SOFA_BACK_X - 4.0 - CONSOLE_D / 2   # east face 4 cm clear of the sofa back: centre -922
PLANTER_Y = -GY + 64.0       # inside the curtain wall: -1280
PLANTER_X = (-1380.0, -560.0, -360.0)
PLANTER_H = 60.0
HALL_FACE_Y = 40.0           # the wood-lined hall wall's face (hall_wall_l spans y 28..40)
UMBRELLA_XY = (-1400.0, -760.0)  # beside the entrance, south of the opening (y -625..-175)

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
created = []
L = []
LOG = os.path.splitext(__file__)[0] + ".txt"


def tag(a, label):
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    created.append(a)
    return a


def box(label, x0, x1, y0, y1, z0, z1, mat):
    x0, x1 = sorted((x0, x1))
    y0, y1 = sorted((y0, y1))
    a = ea.spawn_actor_from_object(unreal.load_asset(CUBE), unreal.Vector((x0 + x1) / 2, (y0 + y1) / 2, FLOOR + (z0 + z1) / 2))
    a.set_actor_scale3d(unreal.Vector((x1 - x0) / 100, (y1 - y0) / 100, (z1 - z0) / 100))
    a.static_mesh_component.set_material(0, mat)
    return tag(a, label)


def cyl(label, x, y, z0, z1, r, mat):
    a = ea.spawn_actor_from_object(unreal.load_asset(CYL), unreal.Vector(x, y, FLOOR + (z0 + z1) / 2))
    a.set_actor_scale3d(unreal.Vector(r / 50, r / 50, (z1 - z0) / 100))
    a.static_mesh_component.set_material(0, mat)
    return tag(a, label)


def palm(label, x, y, z, yaw, m):
    a = ea.spawn_actor_from_object(unreal.load_asset(PALM), unreal.Vector(x, y, FLOOR + z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    a.set_actor_scale3d(unreal.Vector(0.42, 0.42, 0.42))
    a.static_mesh_component.set_material(0, m["bark"])
    a.static_mesh_component.set_material(1, m["leaf"])
    return tag(a, label)


def load_mats():
    mats = {}
    for key, path in MAT_PATHS.items():
        mats[key] = unreal.load_asset(path)
        if mats[key] is None:
            raise RuntimeError(f"material missing: {path} (run tower_lobby.py first)")
    if unreal.load_asset(PALM) is None:
        raise RuntimeError(f"mesh missing: {PALM}")
    return mats


def consoles(m):
    for side, y in (("l", SOFA_Y[0]), ("r", SOFA_Y[1])):
        y0, y1 = y - 55.0, y + 55.0
        h = CONSOLE_D / 2
        box(f"console_{side}", CONSOLE_X - h, CONSOLE_X + h, y0, y1, 0, 58, m["black"])
        box(f"console_{side}_mag0", CONSOLE_X - 17, CONSOLE_X + 17, y0 + 5, y0 + 50, 58.5, 61.0, m["cream"])
        box(f"console_{side}_mag1", CONSOLE_X - 15, CONSOLE_X + 15, y0 + 10, y0 + 45, 61.5, 64.0, m["dark"])
    L.append(f"consoles: 2 black magazine consoles, x {CONSOLE_X} (4 cm clear of the sofa back at x {SOFA_BACK_X})")


def planters(m):
    y = PLANTER_Y
    for i, x in enumerate(PLANTER_X):
        box(f"planter{i}", x - 35, x + 35, y - 35, y + 35, 0, PLANTER_H, m["black"])
        box(f"planter{i}_soil", x - 31, x + 31, y - 31, y + 31, PLANTER_H - 8, PLANTER_H - 2, m["soil"])
        palm(f"planter{i}_palm", x, y, PLANTER_H - 2, 37.0 * i, m)
    L.append(f"planters: {len(PLANTER_X)} palm planters 70 x 70 x {PLANTER_H} cm along the curtain wall, y {y}")


def hall_print(m):
    x0, x1, z0, z1 = 410.0, 530.0, 95.0, 245.0
    f = HALL_FACE_Y
    box("print_frame", x0, x1, f - 0.2, f + 4.0, z0, z1, m["black"])
    box("print_canvas", x0 + 4, x1 - 4, f + 4.0, f + 4.6, z0 + 4, z1 - 4, m["cream"])
    box("print_shape0", 425.0, 465.0, f + 4.6, f + 6.0, 105.0, 150.0, m["stone"])
    box("print_shape1", 478.0, 484.0, f + 4.6, f + 6.0, 105.0, 230.0, m["brass"])
    box("print_shape2", 425.0, 470.0, f + 4.6, f + 6.0, 165.0, 200.0, m["black"])
    L.append("hall print: frame, canvas, three shapes on the hall wall")


def umbrella(m):
    x, y = UMBRELLA_XY
    cyl("umbrella_stand", x, y, 0, 53, 18.0, m["black"])
    cyl("umbrella_rim", x, y, 53, 55, 18.0, m["brass"])
    cyl("umbrella_a", x - 5, y, 10, 80, 2.5, m["black"])
    cyl("umbrella_b", x + 5, y + 3, 10, 76, 2.5, m["black"])
    L.append("umbrella stand: 55 cm black body, brass rim band, two black umbrellas, by the entrance")


def run():
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    L.append(f"removed {len(gone)} old lobx_ actors")
    m = load_mats()
    consoles(m)
    planters(m)
    hall_print(m)
    umbrella(m)
    L.append(f"made {len(created)} actors in {FOLDER}")


try:
    run()
except Exception:  # noqa: BLE001 - the error goes into the log
    L.append("FAILED: " + traceback.format_exc())

with open(LOG, "w", encoding="utf-8") as f:
    f.write("\n".join(L) + "\n")
unreal.log("LOBBYDECOR " + " | ".join(L))
