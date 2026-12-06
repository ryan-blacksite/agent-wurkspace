"""Floor 1 layout for Agent Wurkspace, from Kori's miami-hq floor plan.

Writes floor1.json: rooms, walls and every furniture/decor placement, in
metres. Z up, -Y is the front of the building (elevators and reception),
+Y the back (ocean view). Piece ids are Katrina's catalog ids; a piece's
local -Y is its front, and rot is degrees about Z.

    python make_layout.py OUT.json
"""
import json, sys, math

FLOOR = {"x0": -10.0, "x1": 10.0, "y0": -24.0, "y1": 22.0}
EXT = 0.25            # exterior wall thickness
INT = 0.15            # interior wall thickness
H = 3.2               # wall height (no ceiling in the cutaway)
CORR = 3.5            # corridor half width: main floor is x -3.5..3.5
DESK_TOP = 0.7675
SIDE_TOP = 0.5375

AGENTS_LEFT = ["katrina", "trinity", "alex", "zane", "quinn", "max", "derek"]   # front to back
AGENTS_RIGHT = ["eli", "taylor", "grady", "bridget", "kori"]                     # next to Ryan
NAMES = {"eli": "Eli", "taylor": "Taylor", "grady": "Grady", "bridget": "Bridget", "kori": "Kori",
         "katrina": "Katrina", "trinity": "Trinity", "alex": "Alex", "zane": "Zane", "quinn": "Quinn",
         "max": "Max", "derek": "Derek", "ryan": "Ryan"}
DECOR = {
    "eli": [("kt.decor.eli.orgchart", "wall"), ("kt.decor.eli.worldclock", "wall2"), ("kt.decor.eli.baton", "desk")],
    "taylor": [("kt.decor.taylor.mirror", "wall"), ("kt.decor.taylor.bell", "desk")],
    "grady": [("kt.decor.grady.deployphoto", "wall"), ("kt.decor.grady.launchbutton", "desk"), ("kt.decor.grady.rocket", "shelf")],
    "bridget": [("kt.decor.bridget.colorwheel", "wall"), ("kt.decor.bridget.brushjar", "desk")],
    "kori": [("kt.decor.kori.blueprint", "wall"), ("kt.decor.kori.lunaglobe", "shelf")],
    "katrina": [("kt.decor.katrina.checklist", "wall"), ("kt.decor.katrina.stamp", "desk"), ("kt.decor.katrina.bugplush", "shelf")],
    "trinity": [("kt.decor.trinity.thumbgrid", "wall"), ("kt.decor.trinity.clapperboard", "desk")],
    "alex": [("kt.decor.alex.print", "wall"), ("kt.decor.alex.starlamp", "desk")],
    "zane": [("kt.decor.zane.rinkphoto", "wall"), ("kt.decor.zane.hockeystick", "floor")],
    "quinn": [("kt.decor.quinn.watercolor", "wall"), ("kt.decor.quinn.teapot", "shelf")],
    "max": [("kt.decor.max.emblem", "wall"), ("kt.decor.max.letteropener", "desk")],
    "derek": [("kt.decor.derek.teamphoto", "wall"), ("kt.decor.derek.toolbox", "shelf")],
}

rooms, walls, items = [], [], []


def item(piece, x, y, z=0.0, rot=0.0, room=None):
    items.append({"piece": piece, "pos": [round(x, 3), round(y, 3), round(z, 3)], "rot": rot, "room": room})


def wall(kind, a, b, thick=INT, door=None, height=H):
    """kind: solid | glass | window | core. a, b are (x, y) end points on the wall's centre line.
    door: (offset from a along the wall, width) for a glass door or doorway."""
    walls.append({"kind": kind, "a": list(a), "b": list(b), "thick": thick, "height": height,
                  **({"door": list(door)} if door else {})})


def room(rid, kind, name, x0, x1, y0, y1, agent=None, actor=None):
    r = {"id": rid, "kind": kind, "name": name, "rect": [x0, y0, x1, y1],
         "actor_name": actor or (f"office_{agent}" if agent else f"room_{rid}")}
    if agent: r["agent_id"] = agent
    rooms.append(r)
    return r


# ---------------------------------------------------------------- agent offices
def agent_office(agent, side, y0, y1):
    """side -1 = left wing (back wall at x=-10), +1 = right wing."""
    xb = side * (FLOOR["x1"] - EXT)          # inner face of the back (exterior) wall
    xc = side * CORR                          # glass front line
    x0, x1 = sorted((xb, xc))
    rid = f"office_{agent}"
    room(rid, "office", f"{NAMES[agent]}'s office", x0, x1, y0, y1, agent=agent)
    ym = (y0 + y1) / 2
    def X(u): return xb - side * u           # u = metres from the back wall toward the corridor
    face_corr = -90.0 * side                  # piece front (-Y) toward the corridor
    face_back = -face_corr
    # glass front with a door near the front end
    wall("glass", (xc, y0), (xc, y1), thick=0.06, door=(0.6, 1.0))
    # built-in shelf on the back wall, art beside it
    item("kt.furn.shelf.builtin", X(0.18), ym - 0.95, 0, face_corr, rid)
    item("kt.decor.frame.wall", X(0.0), ym + 0.9, 1.25, face_corr, rid)
    # desk, sitter between desk and back wall
    dx = X(2.0)
    item("kt.furn.desk.standard", dx, ym, 0, face_back, rid)
    item("kt.furn.chair.task", X(1.35), ym, 0, face_corr, rid)
    item("kt.furn.monitor.office", X(2.2), ym + 0.15, DESK_TOP, face_back, rid)
    item("kt.furn.lamp.desk", X(2.15), ym - 0.6, DESK_TOP, face_back, rid)
    item("kt.furn.chair.guest", X(3.05), ym - 0.5, 0, face_back, rid)
    item("kt.furn.chair.guest", X(3.05), ym + 0.5, 0, face_back, rid)
    item("kt.furn.rug.office", X(2.4), ym, 0, 90, rid)
    item("kt.furn.lamp.floor", X(0.5), ym + 1.55, 0, 0, rid)
    item("kt.furn.bin.waste", X(1.3), ym - 1.5, 0, 0, rid)
    item("kt.furn.table.side", X(0.55), ym - 1.75 + 0.1, 0, 0, rid)
    item("kt.furn.planter.floor", X(5.4), ym + 1.45, 0, 0, rid)
    # the agent's own decor
    for pid, slot in DECOR[agent]:
        if slot == "wall":
            item(pid, X(3.9), y1 - INT / 2, 1.3, 0.0, rid)          # side wall, facing -Y into the room
        elif slot == "wall2":
            item(pid, X(3.9), y0 + INT / 2, 1.3, 180.0, rid)
        elif slot == "desk":
            item(pid, X(1.85), ym + 0.55, DESK_TOP, face_back, rid)
        elif slot == "shelf":
            item(pid, X(0.55), ym - 1.65, SIDE_TOP, face_corr, rid)
        elif slot == "floor":
            item(pid, X(5.0), y1 - 0.3, 0, 0.0, rid)


def side_walls(side, ys):
    xb = side * (FLOOR["x1"] - EXT); xc = side * CORR
    for y in ys:
        wall("solid", (xb, y), (xc, y))


# left wing: stair block, 7 offices, board room, huddle room
ly = [-20 + 4 * i for i in range(8)]                    # -20 .. 8
for i, a in enumerate(AGENTS_LEFT):
    agent_office(a, -1, ly[i], ly[i + 1])
side_walls(-1, ly)
# right wing: Ryan's corner office, 5 offices, Recharge Lounge
ry = [-8 + 4 * i for i in range(6)]                     # -8 .. 12
for i, a in enumerate(AGENTS_RIGHT):
    agent_office(a, 1, ry[i], ry[i + 1])
side_walls(1, ry)
wall("solid", (3, 22 - EXT), (3, 12), thick=0.06)       # placeholder, replaced below
walls.pop()

# exterior: agent-office stretches are solid walnut, the rest is glass curtain wall
xe = FLOOR["x1"] - EXT / 2
wall("solid", (-xe, -20), (-xe, 8), thick=EXT)          # left offices
wall("window", (-xe, 8), (-xe, 22 - EXT / 2), thick=EXT)
wall("window", (-xe, -24 + EXT / 2), (-xe, -20), thick=EXT)
wall("solid", (xe, -8), (xe, 12), thick=EXT)            # right offices
wall("window", (xe, -24 + EXT / 2), (xe, -8), thick=EXT)
wall("window", (xe, 12), (xe, 22 - EXT / 2), thick=EXT)
wall("window", (-xe, 22 - EXT / 2), (xe, 22 - EXT / 2), thick=EXT)   # back, ocean side
wall("window", (-xe, -24 + EXT / 2), (-CORR, -24 + EXT / 2), thick=EXT)  # stair block front
wall("window", (CORR, -24 + EXT / 2), (xe, -24 + EXT / 2), thick=EXT)    # Ryan's front window
wall("core", (-CORR, -24 + EXT / 2), (CORR, -24 + EXT / 2), thick=EXT)     # elevator core

# ---------------------------------------------------------------- Ryan's corner office
room("office_ryan", "office", "Ryan's office", 3.0, 9.75, -23.75, -8.0, agent="ryan")
wall("glass", (CORR, -20), (CORR, -8), thick=0.06, door=(9.4, 1.2))
wall("solid", (CORR, -24 + EXT), (CORR, -20), thick=INT)
R = "office_ryan"
item("kt.furn.shelf.builtin", 5.15, -8.255, 0, 0, R)
item("kt.furn.shelf.builtin", 8.35, -8.255, 0, 0, R)
item("kt.decor.ryan.shieldprint", 6.75, -8.075, 1.25, 0, R)
item("kt.furn.desk.standard", 6.75, -10.3, 0, 180, R)
item("kt.furn.chair.task", 6.75, -9.6, 0, 0, R)
item("kt.furn.monitor.office", 6.95, -10.5, DESK_TOP, 180, R)
item("kt.decor.ryan.pindisplay", 6.2, -10.55, DESK_TOP, 180, R)
item("kt.decor.trophy", 7.35, -10.1, DESK_TOP, 180, R)
item("kt.furn.lamp.desk", 6.05, -10.05, DESK_TOP, 180, R)
item("kt.furn.chair.guest", 6.25, -11.55, 0, 180, R)
item("kt.furn.chair.guest", 7.25, -11.55, 0, 180, R)
item("kt.furn.rug.office", 6.75, -10.9, 0, 0, R)
item("kt.furn.table.side", 9.15, -10.4, 0, 0, R)
item("kt.decor.globe", 9.15, -10.4, SIDE_TOP, 200, R)
# seating corner by the two windows
item("kt.furn.rug.office", 6.6, -20.9, 0, 0, R)
item("kt.furn.sofa.lounge", 6.6, -22.65, 0, 180, R)
item("kt.furn.table.side", 6.6, -21.0, 0, 0, R)
item("kt.furn.chair.guest", 5.8, -19.55, 0, 0, R)
item("kt.furn.chair.guest", 7.4, -19.55, 0, 0, R)
item("kt.furn.lamp.floor", 8.75, -23.05, 0, 0, R)
item("kt.furn.planter.floor", 9.2, -23.2, 0, 0, R)
item("kt.furn.planter.floor", 4.1, -23.2, 0, 0, R)
item("kt.furn.planter.floor", 9.2, -15.0, 0, 0, R)
item("kt.decor.plant.small", 6.6, -21.0, SIDE_TOP, 0, R)

# ---------------------------------------------------------------- elevator lobby, stairs, reception
room("elevators", "core", "Elevators", -CORR, CORR, -23.75, -20, actor="elevator")
wall("glass", (-CORR, -20), (CORR, -20), thick=0.06, door=(2.2, 1.6))
wall("solid", (-CORR, -23.75), (-CORR, -20), thick=INT)
room("stairs", "core", "Glass stairwell", -9.75, -CORR, -23.75, -20, actor="stairs")
wall("glass", (-9.75, -20), (-CORR, -20), thick=0.06, door=(5.2, 1.2))
room("reception", "lounge", "Reception", -CORR, CORR, -20, -12)
L = "reception"
item("kt.furn.rug.office", 0, -16, 0, 90, L)
item("kt.furn.sofa.lounge", -2.6, -16, 0, 90, L)
item("kt.furn.sofa.lounge", 2.6, -16, 0, -90, L)
item("kt.furn.table.side", 0, -16, 0, 0, L)
item("kt.decor.plant.small", 0, -16, SIDE_TOP, 0, L)
item("kt.furn.chair.guest", 0, -14.35, 0, 0, L)
item("kt.furn.chair.guest", 0, -17.65, 0, 180, L)
item("kt.furn.planter.floor", -3.0, -19.5, 0, 0, L)
item("kt.furn.planter.floor", 3.0, -19.5, 0, 0, L)
room("main", "floor", "Main floor", -CORR, CORR, -12, 21.75, actor="room_main")
item("kt.furn.planter.floor", -2.9, 21.3, 0, 0, "main")
item("kt.furn.planter.floor", 2.9, 21.3, 0, 0, "main")

# ---------------------------------------------------------------- board room, huddle room
room("boardroom", "meeting_room", "Board room", -9.75, -CORR, 8, 16)
wall("glass", (-CORR, 8), (-CORR, 16), thick=0.06, door=(0.6, 1.2))
wall("solid", (-9.75, 16), (-CORR, 16), thick=INT)
B = "boardroom"
items.append({"piece": "@conf_table", "pos": [-6.6, 12.0, 0], "rot": 0, "room": B, "size": [1.3, 4.6]})
for k in range(4):
    y = 10.25 + k * 1.17
    item("kt.furn.chair.task", -7.65, y, 0, 90, B)
    item("kt.furn.chair.task", -5.55, y, 0, -90, B)
item("kt.furn.chair.task", -6.6, 14.85, 0, 0, B)
item("kt.furn.chair.task", -6.6, 9.15, 0, 180, B)
item("kt.decor.frame.wall", -6.6, 8 + INT / 2, 1.25, 180, B)
item("kt.furn.planter.floor", -9.2, 15.4, 0, 0, B)
room("huddle", "meeting_room", "Huddle room", -9.75, -CORR, 16, 21.75)
wall("glass", (-CORR, 16), (-CORR, 21.75), thick=0.06, door=(0.5, 1.2))
H2 = "huddle"
items.append({"piece": "@conf_table", "pos": [-6.6, 19.0, 0], "rot": 0, "room": H2, "size": [1.2, 2.2]})
for y in (18.4, 19.6):
    item("kt.furn.chair.guest", -7.55, y, 0, 90, H2)
    item("kt.furn.chair.guest", -5.65, y, 0, -90, H2)
item("kt.furn.chair.guest", -6.6, 20.55, 0, 0, H2)
item("kt.furn.planter.floor", -9.2, 21.2, 0, 0, H2)

# ---------------------------------------------------------------- Recharge Lounge
room("lounge", "lounge", "Recharge Lounge", CORR, 9.75, 12, 21.75)
wall("glass", (CORR, 12), (CORR, 21.75), thick=0.06, door=(0.6, 1.4))
LG = "lounge"
item("kt.furn.rug.office", 6.5, 17.6, 0, 0, LG)
item("kt.furn.sofa.lounge", 6.5, 15.6, 0, 180, LG)
item("kt.furn.table.side", 6.5, 17.4, 0, 0, LG)
item("kt.decor.plant.small", 6.5, 17.4, SIDE_TOP, 0, LG)
item("kt.furn.chair.guest", 5.6, 19.0, 0, 0, LG)
item("kt.furn.chair.guest", 7.4, 19.0, 0, 0, LG)
item("kt.furn.lamp.floor", 8.9, 15.2, 0, 0, LG)
item("kt.furn.planter.floor", 9.2, 21.2, 0, 0, LG)
item("kt.furn.planter.floor", 4.1, 21.2, 0, 0, LG)
item("kt.furn.shelf.builtin", 6.5, 12.255, 0, 180, LG)

out = {
    "floor": 1, "name": "Blacksite Labs HQ, floor 1",
    "source": "Kori's miami-hq floor plan (comms repo concepts/office-service/miami-hq), refined",
    "units": "metres, Z up, -Y is the front (elevators), +Y the ocean side",
    "bounds": FLOOR, "wall_height": H,
    "rooms": rooms, "walls": walls, "items": items,
}
json.dump(out, open(sys.argv[1], "w"), indent=1)
print(len(rooms), "rooms", len(walls), "walls", len(items), "items")
