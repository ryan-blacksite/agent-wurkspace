"""Floor 1 layout for Agent Wurkspace, from Ryan's own floor sketch (Dec 6).

Writes floor1.json: rooms, walls and every furniture/decor placement, in
metres. Z up, -Y is the street side (entrance, reception), +Y the ocean
side (Ryan's, Eli's and Taylor's offices). Piece ids are Katrina's catalog
ids; a piece's local -Y is its front, and rot is degrees about Z. Rooms that
are not rectangles carry a "poly" outline; "rect" is then its bounding box.

    python make_layout.py OUT.json
"""
import json, sys, math

FLOOR = {"x0": -13.5, "x1": 13.5, "y0": -15.0, "y1": 15.0}
EXT = 0.25            # exterior wall thickness
INT = 0.15            # interior wall thickness
GL = 0.06             # glass front thickness
H = 3.2               # wall height (no ceiling in the cutaway)
DESK_TOP = 0.7675
SIDE_TOP = 0.5375
XI0, XI1 = FLOOR["x0"] + EXT, FLOOR["x1"] - EXT      # inner faces of the exterior walls
YI0, YI1 = FLOOR["y0"] + EXT, FLOOR["y1"] - EXT

# grid lines taken from Ryan's sketch (about 22 px to the metre)
XL = -6.85            # glass fronts of the left column
XM0, XM1 = -1.9, 4.65 # middle column: glass fronts, solid back wall
XG = 7.9              # open office glass front, kitchen/lounge line
XT = 9.0              # wall between Trinity and Grady
YF = -10.6            # back of the front rooms (board room, reception, kitchen)
ROWS = [-7.25, -2.85, 1.6, 6.0, 10.5]
YTF, YTB = -0.55, 6.0 # Trinity/Grady: glass front, back wall

LEFT = ["kori", "alex", "quinn", "katrina"]       # street side to ocean side
MIDDLE = ["bridget", "max", "zane", "derek"]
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


def item(piece, x, y, z=0.0, rot=0.0, room=None, **extra):
    items.append({"piece": piece, "pos": [round(x, 3), round(y, 3), round(z, 3)], "rot": round(rot, 2), "room": room, **extra})


def wall(kind, a, b, thick=INT, door=None, height=H):
    """kind: solid | glass | window | core. a, b are (x, y) end points on the wall's centre line.
    door: (offset from a along the wall, width) for a glass door or doorway."""
    walls.append({"kind": kind, "a": [round(a[0], 3), round(a[1], 3)], "b": [round(b[0], 3), round(b[1], 3)],
                  "thick": thick, "height": height, **({"door": list(door)} if door else {})})


def room(rid, kind, name, x0, x1, y0, y1, agent=None, actor=None, poly=None):
    if poly:
        xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    r = {"id": rid, "kind": kind, "name": name, "rect": [x0, y0, x1, y1],
         "actor_name": actor or (f"office_{agent}" if agent else f"room_{rid}")}
    if poly: r["poly"] = [list(p) for p in poly]
    if agent: r["agent_id"] = agent
    rooms.append(r)
    return r


def facing(dx, dy):
    """rot (degrees) that turns a piece's front (-Y) toward (dx, dy)."""
    return round(math.degrees(math.atan2(dx, -dy)), 2)


# ---------------------------------------------------------------- agent offices
def agent_office(rid, name, agent, back, front, vlo, vhi, d, solid_sides=(True, True), vc=None):
    """back: coordinate of the back wall's inner face. front: the glass line.
    d: '+x' | '-x' | '+y' | '-y', the direction from the back wall to the glass.
    vlo, vhi: side wall centre lines along the other axis. solid_sides: (vlo side, vhi side)."""
    sgn = 1 if d[0] == "+" else -1
    ax = d[1]
    vc = (vlo + vhi) / 2 if vc is None else vc
    depth = abs(front - back)

    def P(u, v):
        return (back + sgn * u, v) if ax == "x" else (v, back + sgn * u)

    fwd = (sgn, 0) if ax == "x" else (0, sgn)
    vdir = (0, 1) if ax == "x" else (1, 0)
    to_front = facing(*fwd)
    to_back = facing(-fwd[0], -fwd[1])
    to_vlo = facing(-vdir[0], -vdir[1]); to_vhi = facing(*vdir)

    def put(pid, u, v, z=0.0, rot=0.0):
        x, y = P(u, vc + v)
        item(pid, x, y, z, rot, rid)

    # built-in shelf on the back wall, art beside it
    put("kt.furn.shelf.builtin", 0.18, -0.95, 0, to_front)
    # books on two of its boards (board tops at 0.835 and 1.235 m), the decor spec's shelf piece
    put("kt.decor.shelf.books", 0.18, -1.25, 0.835, to_front)
    put("kt.decor.shelf.books", 0.18, -0.70, 1.235, to_front)
    put("kt.decor.frame.wall", 0.0, 0.9, 1.25, to_front)
    # desk, sitter between desk and back wall, guests on the glass side
    put("kt.furn.desk.standard", 2.0, 0, 0, to_back)
    put("kt.furn.chair.task", 1.35, 0, 0, to_front)
    put("kt.furn.monitor.office", 2.2, 0.15, DESK_TOP, to_back)
    put("kt.furn.lamp.desk", 2.15, -0.6, DESK_TOP, to_back)
    put("kt.furn.chair.guest", 3.05, -0.5, 0, to_back)
    put("kt.furn.chair.guest", 3.05, 0.5, 0, to_back)
    put("kt.furn.rug.office", 2.4, 0, 0, 90 if ax == "x" else 0)
    put("kt.furn.lamp.floor", 0.5, 1.55, 0, 0)
    put("kt.furn.bin.waste", 1.3, -1.5, 0, 0)
    put("kt.furn.table.side", 0.55, -1.65, 0, 0)
    put("kt.furn.planter.floor", depth - 0.85, 1.45, 0, 0)
    if not agent:
        return
    side_hi = vhi - vc - INT / 2; side_lo = vlo - vc + INT / 2
    free = [s for s, ok in ((side_hi, solid_sides[1]), (side_lo, solid_sides[0])) if ok]
    for pid, slot in DECOR[agent]:
        if slot in ("wall", "wall2"):
            if len(free) == 2:
                v = side_hi if slot == "wall" else side_lo
                put(pid, depth - 2.35, v, 1.3, to_vlo if v > 0 else to_vhi)
            elif len(free) == 1:
                v = free[0]; u = depth - 2.35 if slot == "wall" else depth - 3.6
                put(pid, u, v, 1.3, to_vlo if v > 0 else to_vhi)
            else:   # no solid side wall: hang it on the back wall
                put(pid, 0.0, 2.25 if slot == "wall" else -2.25, 1.3, to_front)
        elif slot == "desk":
            put(pid, 1.85, 0.55, DESK_TOP, to_back)
        elif slot == "shelf":
            put(pid, 0.55, -1.65, SIDE_TOP, to_front)
        elif slot == "floor":
            put(pid, depth - 1.25, (vhi - vc) - 0.3, 0, 0)


def office_row(agent, glass_x, back_face, y0, y1, d):
    rid = f"office_{agent}"
    x0, x1 = sorted((glass_x, back_face))
    room(rid, "office", f"{NAMES[agent]}'s office", x0, x1, y0, y1, agent=agent)
    wall("glass", (glass_x, y0), (glass_x, y1), thick=GL, door=(0.6, 1.0))
    agent_office(rid, NAMES[agent], agent, back_face, glass_x, y0, y1, d)


# left column: exterior back wall, glass onto the main corridor
for i, a in enumerate(LEFT):
    office_row(a, XL, XI0, ROWS[i], ROWS[i + 1], "+x")
for y in ROWS:
    wall("solid", (FLOOR["x0"], y), (XL, y))
# middle column: solid back wall shared with the east side, glass onto the main corridor
for i, a in enumerate(MIDDLE):
    office_row(a, XM0, XM1 - INT / 2, ROWS[i], ROWS[i + 1], "-x")
for y in ROWS:
    wall("solid", (XM0, y), (XM1, y))
wall("solid", (XM1, ROWS[0]), (XM1, ROWS[-1]))
# open office, east side, glass onto the side walk (the smaller room, kept for the next hire)
room("office_open", "office", "Open office", XG, XI1, ROWS[0], ROWS[1], actor="office_open")
wall("glass", (XG, ROWS[0]), (XG, ROWS[1]), thick=GL, door=(0.6, 1.0))
agent_office("office_open", "Open", None, XI1, XG, ROWS[0], ROWS[1], "-x")
wall("solid", (XG, ROWS[0]), (FLOOR["x1"], ROWS[0]))
wall("solid", (XG, ROWS[1]), (FLOOR["x1"], ROWS[1]))
# Trinity and Grady, glass onto the east hall, backing onto Ryan
room("office_trinity", "office", "Trinity's office", XM1, XT, YTF, YTB, agent="trinity")
agent_office("office_trinity", "Trinity", "trinity", YTB - INT / 2, YTF, XM1, XT, "-y")
room("office_grady", "office", "Grady's office", XT, XI1, YTF, YTB, agent="grady")
agent_office("office_grady", "Grady", "grady", YTB - INT / 2, YTF, XT, FLOOR["x1"], "-y")
wall("glass", (XM1, YTF), (XT, YTF), thick=GL, door=(0.5, 1.0))
wall("glass", (XT, YTF), (XI1, YTF), thick=GL, door=(0.5, 1.0))
wall("solid", (XT, YTF), (XT, YTB))
wall("solid", (XM1, YTB), (FLOOR["x1"], YTB))

# ---------------------------------------------------------------- the three ocean-side offices
# Eli, executive office, bottom left: two window walls, angled glass front
EP = [(FLOOR["x0"], ROWS[-1]), (XL, ROWS[-1]), (-5.25, 12.6), (-5.25, FLOOR["y1"]), (FLOOR["x0"], FLOOR["y1"])]
room("office_eli", "office", "Eli's office", 0, 0, 0, 0, agent="eli", poly=EP)
wall("glass", EP[1], EP[2], thick=GL, door=(0.7, 1.2))
wall("glass", EP[2], EP[3], thick=GL)
agent_office("office_eli", "Eli", "eli", XI0, -5.25, ROWS[-1], FLOOR["y1"], "+x", solid_sides=(True, False))

# Taylor, exec assistant, bottom middle: Ryan is reached through her office
TP = [(-0.3, ROWS[-1]), (5.5, ROWS[-1]), (XG, 12.7), (XG, FLOOR["y1"]), (-0.3, FLOOR["y1"])]
room("office_taylor", "office", "Taylor's office", 0, 0, 0, 0, agent="taylor", poly=TP)
wall("solid", (-0.3, ROWS[-1]), (-0.3, 12.6))
wall("glass", (-0.3, 12.6), (-0.3, FLOOR["y1"]), thick=GL, door=(0.5, 1.2))
agent_office("office_taylor", "Taylor", "taylor", ROWS[-1] + INT / 2, YI1, -0.3, 5.5, "+y",
             solid_sides=(False, False), vc=2.6)

# Ryan, CEO corner office: window walls on the east and ocean sides
RP = [(XM1, YTB), (FLOOR["x1"], YTB), (FLOOR["x1"], FLOOR["y1"]), (XG, FLOOR["y1"]), (XG, 12.7), (5.5, ROWS[-1]), (XM1, ROWS[-1])]
room("office_ryan", "office", "Ryan's office", 0, 0, 0, 0, agent="ryan", poly=RP)
wall("solid", (XM1, ROWS[-1]), (5.5, ROWS[-1]))
# Ryan asked for the wall shared with Taylor's office to be solid (Dec 7); the connecting door stays.
wall("solid", (5.5, ROWS[-1]), (XG, 12.7), door=(1.0, 1.2))
wall("solid", (XG, 12.7), (XG, FLOOR["y1"]))
R = "office_ryan"
for x in (6.0, 8.6):
    item("kt.furn.shelf.builtin", x, YTB + INT / 2 + 0.18, 0, 180, R)
    item("kt.decor.shelf.books", x - 0.3, YTB + INT / 2 + 0.18, 0.835, 180, R)
item("kt.decor.ryan.shieldprint", 11.3, YTB + INT / 2, 1.25, 180, R)
item("kt.furn.rug.office", 10.7, 11.5, 0, 0, R)
item("kt.furn.desk.standard", 10.7, 12.2, 0, 180, R)
item("kt.furn.chair.task", 10.7, 12.9, 0, 0, R)
item("kt.furn.monitor.office", 10.9, 12.0, DESK_TOP, 180, R)
item("kt.decor.ryan.pindisplay", 10.15, 11.95, DESK_TOP, 180, R)
item("kt.decor.trophy", 11.3, 12.4, DESK_TOP, 180, R)
item("kt.furn.lamp.desk", 10.0, 12.45, DESK_TOP, 180, R)
item("kt.furn.chair.guest", 10.2, 10.95, 0, 180, R)
item("kt.furn.chair.guest", 11.2, 10.95, 0, 180, R)
item("kt.furn.table.side", 12.95, 12.6, 0, 0, R)
item("kt.decor.globe", 12.95, 12.6, SIDE_TOP, 200, R)
# seating by the east windows
item("kt.furn.rug.office", 11.6, 8.4, 0, 90, R)
item("kt.furn.sofa.lounge", 12.75, 8.4, 0, -90, R)
item("kt.furn.table.side", 11.45, 8.4, 0, 0, R)
item("kt.decor.plant.small", 11.45, 8.4, SIDE_TOP, 0, R)
item("kt.furn.chair.guest", 10.0, 7.85, 0, 90, R)
item("kt.furn.chair.guest", 10.0, 8.95, 0, 90, R)
item("kt.furn.lamp.floor", 12.95, 6.55, 0, 0, R)
item("kt.furn.planter.floor", 12.9, 14.4, 0, 0, R)
item("kt.furn.planter.floor", 8.5, 14.4, 0, 0, R)
item("kt.furn.planter.floor", 5.15, 6.6, 0, 0, R)

# ---------------------------------------------------------------- street side: board room, reception, kitchen, lounge
room("boardroom", "meeting_room", "Board room", XI0, -5.25, YI0, YF)
wall("solid", (FLOOR["x0"], YF), (-11.35, YF))
wall("glass", (-11.35, YF), (-5.25, YF), thick=GL, door=(2.2, 1.4))
wall("solid", (-5.25, FLOOR["y0"]), (-5.25, YF))
B = "boardroom"
item("@conf_table", -9.25, -12.7, 0, 90, B, size=[1.3, 4.6])
for k in range(4):
    x = -11.0 + k * 1.17
    item("kt.furn.chair.task", x, -13.75, 0, 180, B)
    item("kt.furn.chair.task", x, -11.65, 0, 0, B)
item("kt.furn.chair.task", -12.1, -12.7, 0, 90, B)
item("kt.furn.chair.task", -6.4, -12.7, 0, -90, B)
item("kt.decor.frame.wall", -5.25 - INT / 2, -12.7, 1.25, -90, B)
item("kt.furn.planter.floor", -12.9, -14.35, 0, 0, B)
item("kt.furn.planter.floor", -5.8, -14.35, 0, 0, B)

room("reception", "lounge", "Reception", -5.25, 1.35, YI0, YF)
L_ = "reception"
item("@counter", -1.95, -12.0, 0, 0, L_, size=[2.6, 0.75, 1.05])
item("kt.furn.chair.task", -1.95, -11.25, 0, 0, L_)
item("kt.furn.monitor.office", -1.6, -11.85, 1.05, 180, L_)
item("kt.furn.rug.office", -3.5, -13.4, 0, 90, L_)
item("kt.furn.sofa.lounge", -4.7, -13.4, 0, 90, L_)
item("kt.furn.table.side", -3.4, -13.4, 0, 0, L_)
item("kt.decor.plant.small", -3.4, -13.4, SIDE_TOP, 0, L_)
item("kt.furn.planter.floor", -4.75, -14.35, 0, 0, L_)
item("kt.furn.planter.floor", 0.85, -14.35, 0, 0, L_)
item("kt.furn.planter.floor", 0.85, -11.2, 0, 0, L_)

# The stairwell is enclosed in the break room's left corner (Dec 6), so the space in front of
# the lift stays open. Switchback stairs, entered from the break room by a door at the hall end.
XS = 3.3              # stairwell partition, between the stairwell and the kitchen
ST = room("stairs", "core", "Stairs", 1.35, XS, YI0, YF, actor="stairs")


def stair_boxes(x0, x1, y_top, y_back, rise=H, risers=16, tread=0.26, rail=0.05):
    """Switchback: flight A climbs from the hall end (y_top) toward the street, a landing at
    half height, flight B climbs back to the floor above. Boxes are solid blocks (graybox), so
    Blender and Unreal place exactly the same thing. Each box: name, kind, centre, size (m)."""
    half = risers // 2
    r = rise / risers
    w = (x1 - x0 - rail) / 2
    xa, xb = x0 + w / 2, x1 - w / 2            # flight A on the outer wall, flight B by the door
    land = y_top - half * tread                 # where flight A meets the landing
    out = []
    for k in range(1, half + 1):
        out.append({"name": f"stairs_step_{k}", "kind": "tread", "center": [xa, y_top - (k - 0.5) * tread, k * r / 2],
                    "size": [w, tread, k * r]})
    out.append({"name": "stairs_landing", "kind": "tread", "center": [(x0 + x1) / 2, (land + y_back) / 2, half * r / 2],
                "size": [x1 - x0, land - y_back, half * r]})
    for k in range(half + 1, risers + 1):
        out.append({"name": f"stairs_step_{k}", "kind": "tread", "center": [xb, land + (k - half - 0.5) * tread, k * r / 2],
                    "size": [w, tread, k * r]})
    out.append({"name": "stairs_rail", "kind": "glass", "center": [(x0 + x1) / 2, (y_top + land) / 2, (rise + 0.9) / 2],
                "size": [0.012, y_top - land, rise + 0.9]})
    return [{**b, "center": [round(v, 4) for v in b["center"]], "size": [round(v, 4) for v in b["size"]]} for b in out]


ST["boxes"] = stair_boxes(1.35 + INT / 2, XS - INT / 2, YF - 1.1, YI0)   # 1.1 m clear at the bottom, by the door
room("kitchen", "kitchen", "Kitchen", XS, XG, YI0, YF)
wall("solid", (1.35, FLOOR["y0"]), (1.35, YF))
wall("glass", (1.35, YF), (XG, YF), thick=GL, door=(2.0, 1.4))
wall("solid", (XG, FLOOR["y0"]), (XG, YF))
K = "kitchen"
item("@counter", 5.6, YI0 + 0.33, 0, 0, K, size=[4.0, 0.65, 0.92])
item("@counter", 5.75, -12.75, 0, 0, K, size=[2.4, 1.0, 0.92])
for x in (5.0, 5.75, 6.5):
    item("kt.furn.chair.guest", x, -11.8, 0, 0, K)
item("kt.decor.plant.small", 3.9, YI0 + 0.33, 0.92, 0, K)
item("kt.decor.plant.small", 5.75, -12.75, 0.92, 0, K)
item("kt.furn.planter.floor", 7.4, -11.1, 0, 0, K)

room("lounge", "lounge", "Lounge", XG, XI1, YI0, ROWS[0])
LG = "lounge"
item("kt.furn.rug.office", 11.2, -11.0, 0, 90, LG)
item("kt.furn.sofa.lounge", 12.75, -11.0, 0, -90, LG)
item("kt.furn.table.side", 11.15, -11.0, 0, 0, LG)
item("kt.decor.plant.small", 11.15, -11.0, SIDE_TOP, 0, LG)
item("kt.furn.chair.guest", 9.7, -11.6, 0, 90, LG)
item("kt.furn.chair.guest", 9.7, -10.4, 0, 90, LG)
item("kt.furn.lamp.floor", 12.95, -13.4, 0, 0, LG)
item("kt.furn.planter.floor", 12.9, -14.35, 0, 0, LG)
item("kt.furn.planter.floor", 8.4, -14.35, 0, 0, LG)
item("kt.furn.shelf.builtin", XG + INT / 2 + 0.18, -13.0, 0, 90, LG)

room("elevators", "core", "Lift", XI0, -11.35, YF, ROWS[0], actor="elevator")
wall("core", (-11.35, YF), (-11.35, ROWS[0]), thick=EXT)

# ---------------------------------------------------------------- open floor: main corridor, halls, ocean nook
room("hall", "floor", "Front hall", -11.35, XG, YF, ROWS[0], actor="room_main")
room("main", "floor", "Main floor", XL, XM0, ROWS[0], ROWS[-1], actor="room_main")
room("east_walk", "floor", "East walk", XM1, XG, ROWS[0], YTF, actor="room_main")
room("east_hall", "floor", "East hall", XG, XI1, ROWS[1], YTF, actor="room_main")
room("nook", "floor", "Ocean nook", XL, -0.3, ROWS[-1], YI1, actor="room_main")
item("kt.furn.sofa.lounge", -2.8, 13.0, 0, 180, "nook")
item("kt.furn.table.side", -2.8, 14.0, 0, 0, "nook")
item("kt.decor.plant.small", -2.8, 14.0, SIDE_TOP, 0, "nook")
item("kt.furn.planter.floor", -4.75, 14.4, 0, 0, "nook")
item("kt.furn.planter.floor", -0.85, 14.4, 0, 0, "nook")
item("kt.furn.planter.floor", -10.9, -9.9, 0, 0, "hall")
item("kt.furn.planter.floor", 7.4, -9.9, 0, 0, "hall")
item("kt.furn.planter.floor", 12.9, -1.2, 0, 0, "east_hall")

# ---------------------------------------------------------------- exterior
e = EXT / 2
X0, X1, Y0, Y1 = FLOOR["x0"] + e, FLOOR["x1"] - e, FLOOR["y0"] + e, FLOOR["y1"] - e
wall("window", (X0, Y0), (-5.25, Y0), thick=EXT)                       # board room
wall("window", (-5.25, Y0), (1.35, Y0), thick=EXT, door=(2.1, 2.4))    # entrance
wall("window", (1.35, Y0), (X1, Y0), thick=EXT)                        # kitchen, lounge
wall("window", (X0, Y0), (X0, YF), thick=EXT)                          # board room
wall("solid", (X0, YF), (X0, ROWS[0]), thick=EXT)                      # lift (the left offices' glass is appended last)
wall("window", (X0, ROWS[-1]), (X0, Y1), thick=EXT)                    # Eli
wall("window", (X1, Y0), (X1, ROWS[0]), thick=EXT)                     # lounge
wall("window", (X1, ROWS[0]), (X1, ROWS[1]), thick=EXT)                # open office
wall("window", (X1, ROWS[1]), (X1, YTF), thick=EXT)                    # east hall
wall("window", (X1, YTF), (X1, YTB), thick=EXT)                        # Grady
wall("window", (X1, YTB), (X1, Y1), thick=EXT)                         # Ryan
wall("window", (X0, Y1), (X1, Y1), thick=EXT)                          # ocean side

# stairwell partition, appended last so the earlier wall indices stay put; door at the hall end
wall("solid", (XS, FLOOR["y0"]), (XS, YF), door=(3.35, 1.0))
# window wall for Kori, Alex, Quinn and Katrina (Ryan, Dec 7: every office on an outside wall gets glass)
wall("window", (X0, ROWS[0]), (X0, ROWS[-1]), thick=EXT)

out = {
    "floor": 1, "name": "Blacksite Labs HQ, floor 1",
    "source": "Ryan's floor sketch, Dec 6",
    "units": "metres, Z up, -Y is the street side (entrance), +Y the ocean side",
    "bounds": FLOOR, "wall_height": H,
    "rooms": rooms, "walls": walls, "items": items,
}
json.dump(out, open(sys.argv[1], "w"), indent=1)
print(len(rooms), "rooms", len(walls), "walls", len(items), "items")
