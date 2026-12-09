"""Lobby decor: a few small finishing pieces in the ground lobby (job lobby_decor).

Brief (unreal/Jobs/SWARM.md section 4; there is no separate verbatim quote from Ryan for this job):
    "a few of: a slim black magazine rack or console by each sofa, low planters with real-looking leafy plants
    along the inside of the curtain wall, a framed abstract print on the wood-lined hall wall, a brass umbrella
    stand by the entrance. Keep walkways clear."

What it builds (all labelled lobx_*, folder Lobby/Decor; positions measured from the lobby_* actors in the level):
- 2 slim black side consoles, one at an end of each lounge sofa, standing on the sofa's rug: 70 x 34 x 52 cm, a
  top on two end panels with a low shelf, two magazines on top. The left sofa's console is at its east end, so
  nothing stands in front of the lift door; the right sofa's is at its west end.
- 3 low trough planters along the inside of the curtain wall (y -1310..-1258; one west of the lift, two east of
  it): 140 x 52 x 45 cm black trough, soil, two SM_ext_shrub at a little over half size. Nothing reaches the glass.
- 1 framed abstract print on the hall wall face (y 40, x 410..530, z 90..240): four black frame bars, a cream
  canvas set back inside them, three shapes.
- 1 brass umbrella stand against the front wall just south of the entrance (-1462, -662): 52 cm tall, 13 cm
  radius, dark opening, two leaning umbrellas with brass handles.

Only adds. On start it destroys every lobx_* actor, then builds again. It never touches lobby_* actors, creates
no assets and saves nothing. Needs tower_lobby.py to have run first (it creates the materials used here).

Run:
    py "Scripts/lobby_decor.py"
"""
import math
import os
import sys
import traceback

import unreal

sys.path.insert(0, os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "Scripts"))
import tower_levels as TL  # noqa: E402

P = "lobx_"
FOLDER = "Lobby/Decor"
CUBE, CYL = "/Engine/BasicShapes/Cube", "/Engine/BasicShapes/Cylinder"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"
SHRUB_C = (-18.15, 5.05)      # the shrub mesh is not centred on its origin: its middle, in mesh units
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
}

# Same base as tower_lobby.py (Z0), and its floor plane sits 0.4 above that (shell "floor").
Z0 = TL.GROUND + 0.8
FLOOR = Z0 + 0.4

RUG_TOP = 1.6                # the sofa rugs' top above FLOOR (lobby_rug_* top is 1.8; legs sit 2 mm into the pile)
# Measured in the level: lobby_sofa_l x -838.9..-601.1, y -1048.3..-952.7 (faces +y); lobby_sofa_r the same x,
# y 152.7..248.3 (faces -y). Rugs: x -906..-534, y -1021..-749 and -51..221. The lift door is x -978..-807 at y -1117.
SOFA_X = (-838.9, -601.1)
CONSOLE_D, CONSOLE_L, CONSOLE_H = 34.0, 70.0, 52.0
CONSOLE_GAP = 5.0            # clear of the sofa's arm
CONSOLES = (                 # (name, x0 of the console, y0)
    ("l", SOFA_X[1] + CONSOLE_GAP, -1020.0),               # east end of the left sofa (the west end faces the lift)
    ("r", SOFA_X[0] - CONSOLE_GAP - CONSOLE_D, 150.0),     # west end of the right sofa
)
# Curtain wall: glass inner face y -1336, sill to y -1332. The lift shaft fills x -1072..-717 along it.
PLANTER_Y = (-1310.0, -1258.0)   # the leaves reach about 48 cm from the middle: they stop at the sill
PLANTER_X = (-1365.0, -573.0, -353.0)   # trough centres: one west of the lift, two east of it
PLANTER_L, PLANTER_H = 140.0, 45.0
HALL_FACE_Y = 40.0           # the wood-lined hall wall's face (lobby_hall_wall_l spans y 28..40)
UMBRELLA_XY = (-1462.0, -662.0)  # against the front wall, just south of the entrance (its south post is at y -625)

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
created = []
L = []
LOG = os.path.splitext(__file__)[0] + ".txt"


def tag(a, label):
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    created.append(a)
    return a


def box(label, x0, x1, y0, y1, z0, z1, mat, yaw=0.0):
    x0, x1 = sorted((x0, x1))
    y0, y1 = sorted((y0, y1))
    a = ea.spawn_actor_from_object(unreal.load_asset(CUBE), unreal.Vector((x0 + x1) / 2, (y0 + y1) / 2, FLOOR + (z0 + z1) / 2),
                                   unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    a.set_actor_scale3d(unreal.Vector((x1 - x0) / 100, (y1 - y0) / 100, (z1 - z0) / 100))
    a.static_mesh_component.set_material(0, mat)
    return tag(a, label)


def cyl(label, x, y, z0, z1, r, mat):
    a = ea.spawn_actor_from_object(unreal.load_asset(CYL), unreal.Vector(x, y, FLOOR + (z0 + z1) / 2))
    a.set_actor_scale3d(unreal.Vector(r / 50, r / 50, (z1 - z0) / 100))
    a.static_mesh_component.set_material(0, mat)
    return tag(a, label)


def rod(label, x, y, z, start, length, r, tilt, yaw, mat):
    """A round bar leaning `tilt` degrees off upright toward `yaw`, on the line that starts at (x, y, z).
    The bar covers `start`..`start + length` along that line."""
    t, w = math.radians(tilt), math.radians(yaw)
    d = (math.sin(t) * math.cos(w), math.sin(t) * math.sin(w), math.cos(t))
    m = start + length / 2
    a = ea.spawn_actor_from_object(unreal.load_asset(CYL), unreal.Vector(x + d[0] * m, y + d[1] * m, FLOOR + z + d[2] * m),
                                   unreal.Rotator(roll=0.0, pitch=-tilt, yaw=yaw))
    a.set_actor_scale3d(unreal.Vector(r / 50, r / 50, length / 100))
    a.static_mesh_component.set_material(0, mat)
    return tag(a, label)


def shrub(label, x, y, z, yaw, s, m):
    """One SM_ext_shrub with the middle of its leaves over (x, y)."""
    w = math.radians(yaw)
    cx, cy = SHRUB_C[0] * s, SHRUB_C[1] * s
    px = x - (cx * math.cos(w) - cy * math.sin(w))
    py = y - (cx * math.sin(w) + cy * math.cos(w))
    a = ea.spawn_actor_from_object(unreal.load_asset(SHRUB), unreal.Vector(px, py, FLOOR + z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    a.set_actor_scale3d(unreal.Vector(s, s, s))
    a.static_mesh_component.set_material(0, m["leaf"])
    return tag(a, label)


def load_mats():
    mats = {}
    for key, path in MAT_PATHS.items():
        mats[key] = unreal.load_asset(path)
        if mats[key] is None:
            raise RuntimeError(f"material missing: {path} (run tower_lobby.py first)")
    if unreal.load_asset(SHRUB) is None:
        raise RuntimeError(f"mesh missing: {SHRUB}")
    return mats


def consoles(m):
    b, h = RUG_TOP, CONSOLE_H
    for side, x0, y0 in CONSOLES:
        x1, y1 = x0 + CONSOLE_D, y0 + CONSOLE_L
        box(f"console_{side}_top", x0, x1, y0, y1, h - 3, h, m["black"])
        box(f"console_{side}_end0", x0 + 2, x1 - 2, y0 + 3, y0 + 5.5, b, h - 3, m["black"])
        box(f"console_{side}_end1", x0 + 2, x1 - 2, y1 - 5.5, y1 - 3, b, h - 3, m["black"])
        box(f"console_{side}_shelf", x0 + 3, x1 - 3, y0 + 5.5, y1 - 5.5, 15, 17, m["black"])
        cx, cy = (x0 + x1) / 2, y0 + 24
        box(f"console_{side}_mag0", cx - 11, cx + 11, cy - 14.5, cy + 14.5, h, h + 1.6, m["cream"], yaw=4.0)
        box(f"console_{side}_mag1", cx - 10.5, cx + 10.5, cy - 14, cy + 14, h + 1.6, h + 2.4, m["dark"], yaw=-9.0)
    L.append(f"consoles: 2 slim black consoles {CONSOLE_L:.0f} x {CONSOLE_D:.0f} x {CONSOLE_H:.0f} cm on the sofa rugs, "
             f"{CONSOLE_GAP:.0f} cm off the sofa arms (left sofa: east end, right sofa: west end)")


def planters(m):
    y0, y1 = PLANTER_Y
    y, h = (y0 + y1) / 2, PLANTER_H
    for i, x in enumerate(PLANTER_X):
        box(f"planter{i}", x - PLANTER_L / 2, x + PLANTER_L / 2, y0, y1, 0, h, m["black"])
        box(f"planter{i}_soil", x - PLANTER_L / 2 + 2.5, x + PLANTER_L / 2 - 2.5, y0 + 2.5, y1 - 2.5, h, h + 1.0, m["soil"])
        for j, (dx, yaw, s) in enumerate(((-33.0, 25.0 + 70.0 * i, 0.58), (33.0, 200.0 + 55.0 * i, 0.52))):
            shrub(f"planter{i}_shrub{j}", x + dx, y, h, yaw, s, m)
    L.append(f"planters: {len(PLANTER_X)} troughs {PLANTER_L:.0f} x {y1 - y0:.0f} x {h:.0f} cm with two shrubs each, "
             f"inside the curtain wall, y {y0}..{y1}")


def hall_print(m):
    x0, x1, z0, z1 = 410.0, 530.0, 90.0, 240.0
    f, w = HALL_FACE_Y, 3.0
    # the frame: two uprights, top and bottom bars butted between them, 3.5 cm proud of the wall
    box("print_frame_l", x0, x0 + w, f, f + 3.5, z0, z1, m["black"])
    box("print_frame_r", x1 - w, x1, f, f + 3.5, z0, z1, m["black"])
    box("print_frame_b", x0 + w, x1 - w, f, f + 3.5, z0, z0 + w, m["black"])
    box("print_frame_t", x0 + w, x1 - w, f, f + 3.5, z1 - w, z1, m["black"])
    # the canvas sits back inside the frame, the shapes are just proud of it
    box("print_canvas", x0 + w, x1 - w, f, f + 2.0, z0 + w, z1 - w, m["cream"])
    box("print_shape0", 426.0, 466.0, f + 2.0, f + 2.5, 102.0, 148.0, m["stone"])
    box("print_shape1", 479.0, 485.0, f + 2.0, f + 2.5, 102.0, 226.0, m["brass"])
    box("print_shape2", 426.0, 471.0, f + 2.0, f + 2.5, 162.0, 198.0, m["black"])
    L.append("hall print: four frame bars, canvas, three shapes on the hall wall")


def umbrella(m):
    x, y = UMBRELLA_XY
    cyl("umbrella_stand", x, y, 0, 52, 13.0, m["brass"])
    cyl("umbrella_stand_mouth", x, y, 52, 52.4, 11.4, m["black"])      # reads as the open top
    # two closed umbrellas leaning on the rim: a black canopy and a thinner handle on the same line
    for k, (dx, dy, tilt, yaw, n) in enumerate(((-3.0, 0.0, 7.0, 180.0, 70.0), (3.0, 2.0, 6.0, 40.0, 64.0))):
        rod(f"umbrella{k}", x + dx, y + dy, 4.0, 0.0, n, 3.2, tilt, yaw, m["dark" if k else "black"])
        rod(f"umbrella{k}_handle", x + dx, y + dy, 4.0, n, 14.0, 1.2, tilt, yaw, m["brass"])
    L.append("umbrella stand: 52 cm brass stand with two umbrellas, against the front wall south of the entrance")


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
    if len(created) >= 40:
        raise RuntimeError(f"{len(created)} actors: the job allows fewer than 40")


try:
    run()
except Exception:  # noqa: BLE001 - the error goes into the log
    L.append("FAILED: " + traceback.format_exc())

with open(LOG, "w", encoding="utf-8") as f:
    f.write("\n".join(L) + "\n")
unreal.log("LOBBYDECOR " + " | ".join(L))
