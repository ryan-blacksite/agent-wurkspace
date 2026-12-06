"""Katrina's everyday Blender furniture and per-agent decor pieces.

Single source of truth for geometry. Both the pure-Python exporter
(``generate_assets.py``) and the Blender packaging script
(``build_in_blender.py``) read this module, so the .glb/.obj assets and the
.blend/renders always describe the same objects.

Conventions
-----------
* Units are metres, Z is up, origin sits on the floor at the piece centre
  (for wall pieces the origin is the centre of the mounting plate).
* A piece is a list of primitive parts. Each part is a box, cylinder or
  sphere with a palette material. Rotations are XYZ Euler degrees, applied
  about the part centre before translation.
* Ids are namespaced ``kt.<category>.<kind>.<variant>`` and are the key Derek's
  decor catalog uses in ``decor_id``. Do not rename an id once it ships.
* Pivots follow Bridget's import convention. Floor pieces pivot at the centre
  of the footprint on the floor (Z=0); surface pieces pivot at their own base;
  wall pieces pivot at the back-face centre, bottom edge. Every piece faces -Y.
"""

import math

# PBR palette: base colour (linear 0-1), metallic, roughness, optional emissive.
MATERIALS = {
    "walnut":          {"color": [0.24, 0.13, 0.07], "metallic": 0.0, "roughness": 0.50},
    "walnut_light":    {"color": [0.40, 0.25, 0.14], "metallic": 0.0, "roughness": 0.52},
    "oak":             {"color": [0.55, 0.40, 0.24], "metallic": 0.0, "roughness": 0.55},
    "black_steel":     {"color": [0.06, 0.06, 0.07], "metallic": 0.9, "roughness": 0.35},
    "aluminum":        {"color": [0.62, 0.64, 0.66], "metallic": 1.0, "roughness": 0.30},
    "fabric_grey":     {"color": [0.32, 0.33, 0.35], "metallic": 0.0, "roughness": 0.92},
    "fabric_navy":     {"color": [0.13, 0.17, 0.26], "metallic": 0.0, "roughness": 0.92},
    "fabric_sand":     {"color": [0.62, 0.55, 0.44], "metallic": 0.0, "roughness": 0.92},
    "leather_black":   {"color": [0.05, 0.05, 0.055], "metallic": 0.0, "roughness": 0.45},
    "ceramic_white":   {"color": [0.85, 0.85, 0.82], "metallic": 0.0, "roughness": 0.35},
    "ceramic_charcoal":{"color": [0.13, 0.13, 0.14], "metallic": 0.0, "roughness": 0.40},
    "plant_green":     {"color": [0.16, 0.34, 0.15], "metallic": 0.0, "roughness": 0.80},
    "brass":           {"color": [0.70, 0.54, 0.24], "metallic": 1.0, "roughness": 0.30},
    "paper_white":     {"color": [0.92, 0.91, 0.87], "metallic": 0.0, "roughness": 0.70},
    "screen_black":    {"color": [0.02, 0.02, 0.025], "metallic": 0.0, "roughness": 0.15,
                        "emissive": [0.03, 0.05, 0.09]},
    "lamp_glow":       {"color": [0.98, 0.92, 0.78], "metallic": 0.0, "roughness": 0.50,
                        "emissive": [1.0, 0.88, 0.62]},
    "rug_teal":        {"color": [0.10, 0.22, 0.22], "metallic": 0.0, "roughness": 0.95},
    "terra":           {"color": [0.45, 0.25, 0.17], "metallic": 0.0, "roughness": 0.80},
    "clock_face":      {"color": [0.90, 0.90, 0.88], "metallic": 0.0, "roughness": 0.50},
    "canvas_blue":     {"color": [0.16, 0.30, 0.40], "metallic": 0.0, "roughness": 0.80},
    "globe_blue":      {"color": [0.15, 0.32, 0.55], "metallic": 0.0, "roughness": 0.45},
    "book_red":        {"color": [0.45, 0.12, 0.10], "metallic": 0.0, "roughness": 0.75},
    "book_green":      {"color": [0.10, 0.28, 0.16], "metallic": 0.0, "roughness": 0.75},
    "book_blue":       {"color": [0.10, 0.18, 0.34], "metallic": 0.0, "roughness": 0.75},
    "book_sand":       {"color": [0.66, 0.58, 0.42], "metallic": 0.0, "roughness": 0.75},
    # Per-agent decor palette. Solid PBR colours only: no external textures.
    "paper_cream":     {"color": [0.93, 0.90, 0.80], "metallic": 0.0, "roughness": 0.80},
    "whiteboard":      {"color": [0.95, 0.96, 0.95], "metallic": 0.0, "roughness": 0.30},
    "mirror_glass":    {"color": [0.74, 0.80, 0.82], "metallic": 1.0, "roughness": 0.06},
    "gold":            {"color": [0.84, 0.66, 0.26], "metallic": 1.0, "roughness": 0.24},
    "fly_blue":        {"color": [0.05, 0.24, 0.60], "metallic": 0.0, "roughness": 0.55},
    "fly_gold":        {"color": [0.88, 0.67, 0.16], "metallic": 0.2, "roughness": 0.40},
    "led_green":       {"color": [0.14, 0.85, 0.30], "metallic": 0.0, "roughness": 0.35,
                        "emissive": [0.10, 0.70, 0.18]},
    "led_red":         {"color": [0.86, 0.12, 0.10], "metallic": 0.0, "roughness": 0.35,
                        "emissive": [0.60, 0.05, 0.04]},
    "highlight_yellow":{"color": [0.95, 0.80, 0.20], "metallic": 0.0, "roughness": 0.70},
    "teal":            {"color": [0.05, 0.44, 0.44], "metallic": 0.0, "roughness": 0.60},
    "purple":          {"color": [0.33, 0.16, 0.50], "metallic": 0.0, "roughness": 0.60},
    "orange":          {"color": [0.86, 0.40, 0.10], "metallic": 0.0, "roughness": 0.60},
    "navy":            {"color": [0.07, 0.12, 0.24], "metallic": 0.0, "roughness": 0.60},
    "wood_oak":        {"color": [0.62, 0.45, 0.26], "metallic": 0.0, "roughness": 0.55},
    "chrome":          {"color": [0.76, 0.78, 0.81], "metallic": 1.0, "roughness": 0.14},
    "rubber_black":    {"color": [0.03, 0.03, 0.03], "metallic": 0.0, "roughness": 0.90},
    "watercolor_blue": {"color": [0.36, 0.56, 0.66], "metallic": 0.0, "roughness": 0.85},
    "hockey_white":    {"color": [0.93, 0.94, 0.95], "metallic": 0.0, "roughness": 0.70},
    "moon_grey":       {"color": [0.66, 0.66, 0.70], "metallic": 0.0, "roughness": 0.80},
    "stone_grey":      {"color": [0.40, 0.42, 0.44], "metallic": 0.0, "roughness": 0.75},
    "earth_green":     {"color": [0.18, 0.40, 0.24], "metallic": 0.0, "roughness": 0.80},
    "bug_purple":      {"color": [0.42, 0.22, 0.55], "metallic": 0.0, "roughness": 0.70},
    "ink_red":         {"color": [0.65, 0.06, 0.06], "metallic": 0.0, "roughness": 0.45},
}


def box(size, pos, material, rot=None):
    return {"shape": "box", "size": list(size), "pos": list(pos),
            "rot": list(rot or (0, 0, 0)), "material": material}


def cyl(radius, height, pos, material, rot=None, segments=24):
    return {"shape": "cylinder", "radius": radius, "height": height,
            "segments": segments, "pos": list(pos), "rot": list(rot or (0, 0, 0)),
            "material": material}


def sphere(radius, pos, material, segments=20, rings=12):
    return {"shape": "sphere", "radius": radius, "segments": segments,
            "rings": rings, "pos": list(pos), "rot": [0, 0, 0], "material": material}


PIECES = [
    # ---------------------------------------------------------------- furniture
    {
        "id": "kt.furn.desk.standard",
        "name": "Standard Office Desk",
        "category": "furniture",
        "slot": "desk",
        "tags": ["everyday", "desk", "workstation"],
        "parts": [
            box((1.60, 0.80, 0.045), (0, 0, 0.745), "walnut"),
            box((0.045, 0.72, 0.72), (-0.74, 0, 0.36), "walnut"),
            box((0.42, 0.72, 0.70), (0.55, 0, 0.35), "walnut"),
            box((0.42, 0.05, 0.10), (0.55, -0.335, 0.05), "black_steel"),
            box((0.38, 0.02, 0.17), (0.55, -0.362, 0.60), "walnut_light"),
            box((0.38, 0.02, 0.17), (0.55, -0.362, 0.40), "walnut_light"),
            box((0.38, 0.02, 0.17), (0.55, -0.362, 0.20), "walnut_light"),
            box((0.18, 0.025, 0.02), (0.55, -0.377, 0.60), "aluminum"),
            box((0.18, 0.025, 0.02), (0.55, -0.377, 0.40), "aluminum"),
            box((0.18, 0.025, 0.02), (0.55, -0.377, 0.20), "aluminum"),
            box((1.45, 0.025, 0.38), (0, 0.35, 0.52), "walnut"),
        ],
    },
    {
        "id": "kt.furn.chair.task",
        "name": "Task Chair",
        "category": "furniture",
        "slot": "floor",
        "tags": ["everyday", "seating", "desk"],
        "parts": [
            cyl(0.32, 0.04, (0, 0, 0.02), "black_steel", segments=5),
            cyl(0.035, 0.26, (0, 0, 0.15), "aluminum"),
            box((0.50, 0.48, 0.09), (0, 0, 0.45), "fabric_grey"),
            box((0.46, 0.07, 0.52), (0, 0.20, 0.80), "fabric_grey", rot=(-8, 0, 0)),
            box((0.05, 0.30, 0.04), (-0.27, 0.02, 0.63), "black_steel"),
            box((0.05, 0.30, 0.04), (0.27, 0.02, 0.63), "black_steel"),
            box((0.04, 0.04, 0.20), (-0.27, 0.06, 0.53), "black_steel"),
            box((0.04, 0.04, 0.20), (0.27, 0.06, 0.53), "black_steel"),
        ],
    },
    {
        "id": "kt.furn.chair.guest",
        "name": "Guest Chair",
        "category": "furniture",
        "slot": "floor",
        "tags": ["everyday", "seating", "guest"],
        "parts": [
            box((0.48, 0.46, 0.09), (0, 0, 0.44), "fabric_navy"),
            box((0.46, 0.08, 0.46), (0, 0.20, 0.70), "fabric_navy", rot=(-6, 0, 0)),
            cyl(0.018, 0.40, (-0.20, -0.18, 0.20), "black_steel"),
            cyl(0.018, 0.40, (0.20, -0.18, 0.20), "black_steel"),
            cyl(0.018, 0.40, (-0.20, 0.18, 0.20), "black_steel"),
            cyl(0.018, 0.40, (0.20, 0.18, 0.20), "black_steel"),
        ],
    },
    {
        "id": "kt.furn.drawers.filing",
        "name": "Two-drawer Filing Cabinet",
        "category": "furniture",
        "slot": "floor",
        "tags": ["everyday", "storage", "drawers"],
        "parts": [
            box((0.45, 0.60, 0.72), (0, 0, 0.36), "ceramic_charcoal"),
            box((0.41, 0.02, 0.30), (0, -0.31, 0.50), "aluminum"),
            box((0.41, 0.02, 0.30), (0, -0.31, 0.18), "aluminum"),
            box((0.16, 0.03, 0.025), (0, -0.325, 0.54), "black_steel"),
            box((0.16, 0.03, 0.025), (0, -0.325, 0.22), "black_steel"),
            box((0.46, 0.61, 0.02), (0, 0, 0.73), "walnut"),
        ],
    },
    {
        "id": "kt.furn.shelf.builtin",
        "name": "Walnut Built-in Bookshelf",
        "category": "furniture",
        "slot": "shelf",
        "tags": ["everyday", "storage", "built-in"],
        "parts": [
            box((1.20, 0.03, 2.00), (0, 0.16, 1.00), "walnut"),
            box((0.04, 0.34, 2.00), (-0.58, 0, 1.00), "walnut"),
            box((0.04, 0.34, 2.00), (0.58, 0, 1.00), "walnut"),
            box((1.20, 0.34, 0.04), (0, 0, 1.98), "walnut"),
            box((1.20, 0.34, 0.04), (0, 0, 0.02), "walnut"),
            box((1.12, 0.32, 0.03), (0, 0, 0.42), "walnut"),
            box((1.12, 0.32, 0.03), (0, 0, 0.82), "walnut"),
            box((1.12, 0.32, 0.03), (0, 0, 1.22), "walnut"),
            box((1.12, 0.32, 0.03), (0, 0, 1.62), "walnut"),
        ],
    },
    {
        "id": "kt.furn.lamp.desk",
        "name": "Desk Lamp",
        "category": "furniture",
        "slot": "desk",
        "tags": ["everyday", "lighting", "desk"],
        "parts": [
            cyl(0.11, 0.025, (0, 0, 0.0125), "black_steel"),
            cyl(0.012, 0.42, (0, 0, 0.23), "aluminum"),
            box((0.34, 0.02, 0.02), (0.17, 0, 0.44), "aluminum"),
            cyl(0.09, 0.10, (0.34, 0, 0.40), "lamp_glow"),
        ],
    },
    {
        "id": "kt.furn.lamp.floor",
        "name": "Floor Lamp",
        "category": "furniture",
        "slot": "floor",
        "tags": ["everyday", "lighting"],
        "parts": [
            cyl(0.16, 0.03, (0, 0, 0.015), "black_steel"),
            cyl(0.015, 1.55, (0, 0, 0.80), "black_steel"),
            cyl(0.18, 0.30, (0, 0, 1.62), "lamp_glow"),
        ],
    },
    {
        "id": "kt.furn.table.side",
        "name": "Round Side Table",
        "category": "furniture",
        "slot": "floor",
        "tags": ["everyday", "table", "guest"],
        "parts": [
            cyl(0.26, 0.035, (0, 0, 0.52), "walnut"),
            cyl(0.035, 0.50, (0, 0, 0.27), "black_steel"),
            cyl(0.20, 0.025, (0, 0, 0.0125), "black_steel"),
        ],
    },
    {
        "id": "kt.furn.planter.floor",
        "name": "Floor Planter",
        "category": "furniture",
        "slot": "floor",
        "tags": ["everyday", "plant", "green"],
        "parts": [
            cyl(0.22, 0.42, (0, 0, 0.21), "terra"),
            cyl(0.235, 0.04, (0, 0, 0.41), "terra"),
            cyl(0.20, 0.03, (0, 0, 0.425), "walnut"),
            sphere(0.28, (0.10, 0.05, 0.72), "plant_green"),
            sphere(0.24, (-0.10, -0.06, 0.66), "plant_green"),
            sphere(0.20, (0.02, 0.12, 0.84), "plant_green"),
        ],
    },
    {
        "id": "kt.furn.bin.waste",
        "name": "Waste Bin",
        "category": "furniture",
        "slot": "floor",
        "tags": ["everyday", "bin"],
        "parts": [
            cyl(0.15, 0.34, (0, 0, 0.17), "black_steel"),
            cyl(0.155, 0.02, (0, 0, 0.345), "aluminum"),
        ],
    },
    {
        "id": "kt.furn.rug.office",
        "name": "Office Area Rug",
        "category": "furniture",
        "slot": "floor",
        "tags": ["everyday", "rug", "textile"],
        "parts": [
            box((2.40, 1.60, 0.02), (0, 0, 0.01), "rug_teal"),
        ],
    },
    {
        "id": "kt.furn.monitor.office",
        "name": "Office Monitor",
        "category": "furniture",
        "slot": "desk",
        "tags": ["everyday", "equipment", "desk"],
        "parts": [
            box((0.30, 0.20, 0.02), (0, 0, 0.01), "black_steel"),
            box((0.05, 0.05, 0.22), (0, 0.02, 0.12), "black_steel"),
            box((0.62, 0.02, 0.36), (0, 0, 0.34), "screen_black"),
        ],
    },
    # ------------------------------------------------------------------- decor
    {
        "id": "kt.decor.frame.wall",
        "name": "Framed Wall Art",
        "category": "decor",
        "slot": "wall",
        "tags": ["decor", "art", "wall"],
        "parts": [
            box((0.62, 0.035, 0.82), (0, -0.0175, 0.41), "walnut"),
            box((0.54, 0.014, 0.74), (0, -0.042, 0.41), "canvas_blue"),
        ],
    },
    {
        "id": "kt.decor.shelf.books",
        "name": "Shelf Book Run",
        "category": "decor",
        "slot": "shelf",
        "tags": ["decor", "books", "shelf"],
        "parts": [
            box((0.05, 0.18, 0.22), (-0.18, 0, 0.11), "book_red"),
            box((0.05, 0.18, 0.24), (-0.12, 0, 0.12), "book_green"),
            box((0.05, 0.18, 0.21), (-0.06, 0, 0.105), "book_blue"),
            box((0.05, 0.18, 0.26), (0.0, 0, 0.13), "book_sand"),
            box((0.05, 0.18, 0.23), (0.06, 0, 0.115), "book_red"),
            box((0.05, 0.18, 0.20), (0.12, 0, 0.10), "book_blue"),
            box((0.05, 0.18, 0.25), (0.18, 0, 0.125), "book_green"),
        ],
    },
    {
        "id": "kt.decor.plant.small",
        "name": "Small Potted Plant",
        "category": "decor",
        "slot": "shelf",
        "tags": ["decor", "plant", "green"],
        "parts": [
            cyl(0.07, 0.10, (0, 0, 0.05), "ceramic_white"),
            cyl(0.06, 0.015, (0, 0, 0.105), "walnut"),
            sphere(0.07, (0, 0, 0.18), "plant_green"),
            sphere(0.06, (0.04, 0.02, 0.22), "plant_green"),
            sphere(0.05, (-0.04, -0.02, 0.21), "plant_green"),
        ],
    },
    {
        "id": "kt.decor.trophy",
        "name": "Brass Signature Trophy",
        "category": "decor",
        "slot": "desk",
        "tags": ["decor", "trophy", "signature"],
        "parts": [
            box((0.12, 0.12, 0.03), (0, 0, 0.015), "walnut"),
            cyl(0.025, 0.10, (0, 0, 0.08), "brass"),
            cyl(0.07, 0.10, (0, 0, 0.18), "brass"),
            sphere(0.05, (0, 0, 0.25), "brass"),
        ],
    },
    {
        "id": "kt.decor.globe",
        "name": "Desk Globe",
        "category": "decor",
        "slot": "shelf",
        "tags": ["decor", "globe", "signature"],
        "parts": [
            cyl(0.14, 0.025, (0, 0, 0.0125), "walnut"),
            cyl(0.02, 0.28, (0, 0, 0.16), "brass"),
            sphere(0.16, (0, 0, 0.38), "globe_blue"),
            cyl(0.015, 0.36, (0, 0, 0.38), "brass", rot=(0, 90, 0)),
        ],
    },
    {
        "id": "kt.decor.clock.wall",
        "name": "Wall Clock",
        "category": "decor",
        "slot": "wall",
        "tags": ["decor", "clock", "wall"],
        "parts": [
            cyl(0.18, 0.05, (0, -0.025, 0.18), "black_steel", rot=(90, 0, 0)),
            cyl(0.155, 0.006, (0, -0.053, 0.18), "clock_face", rot=(90, 0, 0)),
            box((0.012, 0.005, 0.10), (0, -0.0585, 0.21), "black_steel"),
            box((0.08, 0.005, 0.012), (0.03, -0.0585, 0.18), "black_steel"),
        ],
    },
]

# ------------------------------------------------------- per-agent decor
# Wall pieces follow Bridget's pivot: back face at Y=0, bottom edge at Z=0,
# centred on X, front facing -Y. Surface pieces sit on their own base at Z=0.
WALL_T = 0.028
WALL_ART_D = 0.012
WALL_FACE = -(WALL_T + WALL_ART_D)


def _art_wall(width, height, face_mat, frame_mat="walnut", border=0.06):
    return [
        box((width, WALL_T, height), (0, -WALL_T / 2, height / 2), frame_mat),
        box((width - border, WALL_ART_D, height - border),
            (0, -(WALL_T + WALL_ART_D / 2), height / 2), face_mat),
    ]


def _wall_bar(width, height, depth, x, z, mat, rot=None):
    """A raised detail on the wall-art front, back touching the art face."""
    return box((width, depth, height), (x, WALL_FACE - depth / 2, z), mat, rot=rot)


def _wall_disc(radius, depth, x, z, mat, segments=32):
    """A disc mounted straight to the wall, back face at Y=0."""
    return cyl(radius, depth, (x, -depth / 2, z), mat,
               rot=(90, 0, 0), segments=segments)


def _wall_disc_front(radius, depth, x, z, mat, segments=32):
    """A disc sitting on the wall-art front (clock face, mirror glass)."""
    return cyl(radius, depth, (x, WALL_FACE - depth / 2, z), mat,
               rot=(90, 0, 0), segments=segments)


def _piece(pid, name, agent, slot, tags, parts):
    return {"id": pid, "name": name, "category": "decor", "agent": agent,
            "slot": slot, "tags": tags, "parts": parts}


def _build_per_agent():
    pieces = []

    # Eli - technical orchestrator. Framed org chart, world clock, baton.
    parts = _art_wall(1.10, 0.80, "paper_cream")
    for x, z in ((0, 0.64), (-0.28, 0.42), (0, 0.42), (0.28, 0.42),
                 (-0.28, 0.18), (0, 0.18), (0.28, 0.18)):
        parts.append(_wall_bar(0.18, 0.09, 0.006, x, z, "teal"))
    parts.append(_wall_bar(0.006, 0.16, 0.004, 0, 0.53, "stone_grey"))
    parts.append(_wall_bar(0.60, 0.006, 0.004, 0, 0.46, "stone_grey"))
    for x in (-0.28, 0, 0.28):
        parts.append(_wall_bar(0.006, 0.16, 0.004, x, 0.30, "stone_grey"))
    pieces.append(_piece("kt.decor.eli.orgchart", "Hand-drawn Org Chart",
                         "eli", "wall", ["decor", "agent", "eli", "org-chart"],
                         parts))

    parts = [box((0.95, 0.022, 0.40), (0, -0.011, 0.20), "walnut")]
    for x in (-0.34, -0.11, 0.11, 0.34):
        parts.append(cyl(0.085, 0.016, (x, -0.030, 0.20), "black_steel",
                         rot=(90, 0, 0)))
        parts.append(cyl(0.072, 0.004, (x, -0.040, 0.20), "clock_face",
                         rot=(90, 0, 0)))
        parts.append(box((0.006, 0.004, 0.045), (x, -0.0435, 0.22),
                         "black_steel"))
        parts.append(box((0.035, 0.004, 0.006), (x + 0.015, -0.0435, 0.20),
                         "black_steel"))
    pieces.append(_piece("kt.decor.eli.worldclock", "Team World Clock Board",
                         "eli", "wall", ["decor", "agent", "eli", "clock"],
                         parts))

    parts = [
        cyl(0.06, 0.015, (0, 0, 0.0075), "walnut"),
        cyl(0.008, 0.34, (0, 0, 0.185), "paper_white"),
        cyl(0.013, 0.06, (0, 0, 0.045), "wood_oak"),
        sphere(0.012, (0, 0, 0.36), "wood_oak"),
    ]
    pieces.append(_piece("kt.decor.eli.baton", "Conductor's Baton",
                         "eli", "desk", ["decor", "agent", "eli", "baton"],
                         parts))

    # Taylor - executive assistant. Gilt mirror, brass desk bell.
    parts = [
        cyl(0.30, 0.030, (0, -0.015, 0.30), "gold", rot=(90, 0, 0), segments=40),
        cyl(0.255, 0.008, (0, -0.034, 0.30), "mirror_glass",
            rot=(90, 0, 0), segments=40),
        box((0.10, 0.020, 0.04), (0, -0.015, 0.62), "gold"),
    ]
    pieces.append(_piece("kt.decor.taylor.mirror", "Small Gilt Mirror",
                         "taylor", "wall", ["decor", "agent", "taylor", "mirror"],
                         parts))

    parts = [
        cyl(0.06, 0.015, (0, 0, 0.0075), "walnut"),
        cyl(0.045, 0.055, (0, 0, 0.0425), "brass"),
        sphere(0.018, (0, 0, 0.072), "gold"),
        cyl(0.008, 0.020, (0, 0, 0.082), "brass"),
    ]
    pieces.append(_piece("kt.decor.taylor.bell", "Brass Desk Bell",
                         "taylor", "desk", ["decor", "agent", "taylor", "bell"],
                         parts))

    # Grady - merge captain. Deploy photo, launch button, model rocket.
    parts = _art_wall(0.70, 0.50, "canvas_blue", "black_steel")
    parts.append(_wall_bar(0.40, 0.012, 0.006, 0, 0.10, "fly_gold"))
    parts.append(box((0.16, 0.006, 0.03), (-0.05, WALL_FACE - 0.003, 0.22),
                     "led_green", rot=(0, -35, 0)))
    parts.append(box((0.27, 0.006, 0.03), (0.06, WALL_FACE - 0.003, 0.27),
                     "led_green", rot=(0, 40, 0)))
    pieces.append(_piece("kt.decor.grady.deployphoto", "First Clean Deploy Photo",
                         "grady", "wall", ["decor", "agent", "grady", "deploy"],
                         parts))

    parts = [
        box((0.22, 0.16, 0.05), (0, 0, 0.025), "black_steel"),
        cyl(0.075, 0.030, (0, 0, 0.065), "chrome"),
        cyl(0.085, 0.008, (0, 0, 0.052), "led_red"),
        sphere(0.060, (0, 0, 0.080), "led_green"),
    ]
    pieces.append(_piece("kt.decor.grady.launchbutton", "Big Green Launch Button",
                         "grady", "desk",
                         ["decor", "agent", "grady", "launch"], parts))

    parts = [
        cyl(0.06, 0.020, (0, 0, 0.010), "walnut"),
        cyl(0.045, 0.30, (0, 0, 0.170), "hockey_white"),
        cyl(0.020, 0.10, (0, 0, 0.370), "paper_white"),
        sphere(0.020, (0, 0, 0.420), "led_red"),
        box((0.020, 0.070, 0.120), (-0.055, 0, 0.080), "led_red"),
        box((0.020, 0.070, 0.120), (0.055, 0, 0.080), "led_red"),
    ]
    pieces.append(_piece("kt.decor.grady.rocket", "Model Rocket",
                         "grady", "desk",
                         ["decor", "agent", "grady", "rocket"], parts))

    # Bridget - frontend lead. Color-wheel poster, jar of brushes.
    parts = [_wall_disc(0.34, 0.020, 0, 0.34, "whiteboard", segments=40)]
    wheel = ["led_red", "orange", "highlight_yellow", "earth_green",
             "fly_blue", "purple"]
    for i, mat in enumerate(wheel):
        angle = math.radians(60 * i)
        x = 0.17 * math.cos(angle)
        z = 0.34 + 0.17 * math.sin(angle)
        parts.append(_wall_disc(0.10, 0.006, x, z, mat, segments=28))
    parts.append(_wall_disc_front(0.055, 0.008, 0, 0.34, "whiteboard"))
    pieces.append(_piece("kt.decor.bridget.colorwheel", "Painted Color Wheel",
                         "bridget", "wall",
                         ["decor", "agent", "bridget", "color"], parts))

    parts = [
        cyl(0.05, 0.11, (0, 0, 0.055), "ceramic_white"),
        cyl(0.045, 0.010, (0, 0, 0.115), "aluminum"),
    ]
    brush_mats = ["led_red", "orange", "fly_blue", "earth_green", "purple"]
    for i, mat in enumerate(brush_mats):
        x = -0.03 + i * 0.015
        parts.append(cyl(0.005, 0.18, (x, 0.005, 0.19), "wood_oak",
                         rot=(8 * (i - 2), 0, 0)))
        parts.append(sphere(0.008, (x, 0.005, 0.28), mat))
    pieces.append(_piece("kt.decor.bridget.brushjar", "Jar of Brushes",
                         "bridget", "desk",
                         ["decor", "agent", "bridget", "brushes"], parts))

    # Kori - backend lead. Backend blueprint, Luna moon globe.
    parts = _art_wall(0.90, 0.60, "fly_blue", "aluminum")
    parts += [
        _wall_bar(0.70, 0.006, 0.006, 0, 0.10, "hockey_white"),
        _wall_bar(0.006, 0.40, 0.006, -0.25, 0.30, "hockey_white"),
        _wall_bar(0.006, 0.40, 0.006, 0.25, 0.30, "hockey_white"),
        _wall_bar(0.50, 0.006, 0.006, 0, 0.30, "hockey_white"),
        _wall_bar(0.006, 0.20, 0.006, 0, 0.40, "hockey_white"),
    ]
    pieces.append(_piece("kt.decor.kori.blueprint", "Backend Blueprint",
                         "kori", "wall",
                         ["decor", "agent", "kori", "blueprint"], parts))

    parts = [
        cyl(0.05, 0.015, (0, 0, 0.0075), "black_steel"),
        cyl(0.012, 0.13, (0, 0, 0.08), "brass"),
        sphere(0.09, (0, 0, 0.22), "moon_grey"),
        cyl(0.006, 0.22, (0, 0, 0.22), "brass", rot=(0, 90, 0)),
    ]
    pieces.append(_piece("kt.decor.kori.lunaglobe", "Luna Moon Globe",
                         "kori", "desk",
                         ["decor", "agent", "kori", "moon"], parts))

    # Katrina - senior developer / QA. Ticked checklist, QA stamp, bug plush.
    parts = _art_wall(0.70, 0.90, "paper_cream")
    for i in range(6):
        z = 0.72 - i * 0.11
        parts.append(_wall_bar(0.36, 0.012, 0.004, -0.08, z, "stone_grey"))
        parts.append(box((0.05, 0.006, 0.014), (0.205, WALL_FACE - 0.003,
                                                z + 0.006), "led_green",
                         rot=(0, 40, 0)))
        parts.append(box((0.09, 0.006, 0.014), (0.235, WALL_FACE - 0.003,
                                                z - 0.004), "led_green",
                         rot=(0, -45, 0)))
    pieces.append(_piece("kt.decor.katrina.checklist", "All-green Checklist",
                         "katrina", "wall",
                         ["decor", "agent", "katrina", "checklist"], parts))

    parts = [
        box((0.12, 0.09, 0.02), (0, 0, 0.010), "ink_red"),
        box((0.10, 0.07, 0.03), (0, 0, 0.025), "wood_oak"),
        box((0.035, 0.035, 0.07), (0, 0, 0.075), "wood_oak"),
        sphere(0.025, (0, 0, 0.115), "wood_oak"),
    ]
    pieces.append(_piece("kt.decor.katrina.stamp", "Break-it QA Stamp",
                         "katrina", "desk",
                         ["decor", "agent", "katrina", "stamp"], parts))

    parts = [
        sphere(0.080, (0, 0, 0.080), "bug_purple"),
        sphere(0.055, (0, -0.10, 0.085), "bug_purple"),
        sphere(0.012, (-0.03, -0.145, 0.105), "paper_white"),
        sphere(0.012, (0.03, -0.145, 0.105), "paper_white"),
        cyl(0.004, 0.10, (0.06, 0, 0.08), "rubber_black", rot=(0, 90, 0)),
        cyl(0.004, 0.10, (-0.06, 0, 0.08), "rubber_black", rot=(0, 90, 0)),
    ]
    pieces.append(_piece("kt.decor.katrina.bugplush", "Bug Plush",
                         "katrina", "shelf",
                         ["decor", "agent", "katrina", "bug"], parts))

    # Trinity - content lead. Thumbnail grid, clapperboard.
    parts = _art_wall(0.76, 0.76, "whiteboard", "black_steel", border=0.05)
    thumbs = ["fly_blue", "led_red", "highlight_yellow", "teal", "purple",
              "orange", "earth_green", "led_green", "fly_gold"]
    for i, mat in enumerate(thumbs):
        row, col = divmod(i, 3)
        parts.append(_wall_bar(0.18, 0.18, 0.006, (col - 1) * 0.22,
                               0.56 - row * 0.22, mat))
    pieces.append(_piece("kt.decor.trinity.thumbgrid", "Best-post Thumbnail Grid",
                         "trinity", "wall",
                         ["decor", "agent", "trinity", "thumbnails"], parts))

    parts = [
        box((0.30, 0.22, 0.02), (0, 0, 0.010), "black_steel"),
        box((0.30, 0.05, 0.015), (0, -0.10, 0.028), "black_steel",
            rot=(-18, 0, 0)),
    ]
    for i in range(5):
        parts.append(box((0.045, 0.02, 0.004), (-0.10 + i * 0.05, -0.06, 0.021),
                         "hockey_white", rot=(0, 0, -35)))
    pieces.append(_piece("kt.decor.trinity.clapperboard", "Clapperboard",
                         "trinity", "desk",
                         ["decor", "agent", "trinity", "clapperboard"], parts))

    # Alex - engineer. Star lamp, framed print.
    parts = [
        cyl(0.05, 0.015, (0, 0, 0.0075), "black_steel"),
        cyl(0.008, 0.22, (0, 0, 0.115), "aluminum"),
        sphere(0.020, (0, 0, 0.230), "lamp_glow"),
        box((0.020, 0.015, 0.16), (0, 0, 0.230), "lamp_glow"),
        box((0.160, 0.015, 0.020), (0, 0, 0.230), "lamp_glow"),
        box((0.020, 0.015, 0.16), (0, 0, 0.230), "lamp_glow", rot=(0, 45, 0)),
        box((0.160, 0.015, 0.020), (0, 0, 0.230), "lamp_glow", rot=(0, 45, 0)),
    ]
    pieces.append(_piece("kt.decor.alex.starlamp", "Small Star Lamp",
                         "alex", "desk",
                         ["decor", "agent", "alex", "star"], parts))

    parts = _art_wall(0.50, 0.70, "paper_cream", "black_steel")
    for i, width in enumerate((0.30, 0.24, 0.34, 0.20)):
        parts.append(_wall_bar(width, 0.020, 0.004, 0, 0.48 - i * 0.10,
                               "stone_grey"))
    parts.append(_wall_bar(0.05, 0.05, 0.005, 0, 0.16, "fly_blue"))
    pieces.append(_piece("kt.decor.alex.print", "One-thing Print",
                         "alex", "wall",
                         ["decor", "agent", "alex", "print"], parts))

    # Zane - engineer. Rink photo, hockey stick.
    parts = _art_wall(0.80, 0.50, "hockey_white", "black_steel")
    parts += [
        _wall_bar(0.64, 0.006, 0.005, 0, 0.08, "fly_blue"),
        _wall_bar(0.64, 0.006, 0.005, 0, 0.42, "fly_blue"),
        _wall_bar(0.006, 0.34, 0.005, -0.32, 0.25, "fly_blue"),
        _wall_bar(0.006, 0.34, 0.005, 0.32, 0.25, "fly_blue"),
        _wall_bar(0.006, 0.34, 0.005, 0, 0.25, "led_red"),
        _wall_disc_front(0.06, 0.005, 0, 0.25, "fly_blue"),
        box((0.05, 0.010, 0.015), (0.10, WALL_FACE - 0.005, 0.16), "orange"),
    ]
    pieces.append(_piece("kt.decor.zane.rinkphoto", "Rink at Golden Hour",
                         "zane", "wall",
                         ["decor", "agent", "zane", "rink"], parts))

    parts = [
        cyl(0.09, 0.020, (0, 0, 0.010), "rubber_black"),
        box((0.030, 0.030, 0.90), (0, 0, 0.470), "wood_oak", rot=(0, 10, 0)),
        box((0.100, 0.030, 0.030), (0.08, 0, 0.020), "wood_oak",
            rot=(0, 0, 20)),
        box((0.035, 0.100, 0.035), (0, 0, 0.920), "rubber_black"),
    ]
    pieces.append(_piece("kt.decor.zane.hockeystick", "Leaning Hockey Stick",
                         "zane", "floor",
                         ["decor", "agent", "zane", "hockey"], parts))

    # Quinn - light work. Watercolor lake, teapot.
    parts = _art_wall(0.55, 0.45, "paper_cream", "wood_oak")
    parts += [
        _wall_bar(0.45, 0.12, 0.005, 0, 0.33, "watercolor_blue"),
        _wall_bar(0.45, 0.08, 0.005, 0, 0.24, "earth_green"),
        _wall_bar(0.45, 0.10, 0.005, 0, 0.13, "watercolor_blue"),
        _wall_bar(0.09, 0.02, 0.006, -0.10, 0.33, "highlight_yellow"),
    ]
    pieces.append(_piece("kt.decor.quinn.watercolor", "Still-lake Watercolor",
                         "quinn", "wall",
                         ["decor", "agent", "quinn", "watercolor"], parts))

    parts = [
        cyl(0.09, 0.020, (0, 0, 0.010), "ceramic_white"),
        sphere(0.075, (0, 0, 0.090), "ceramic_white"),
        cyl(0.05, 0.020, (0, 0, 0.160), "ceramic_white"),
        sphere(0.015, (0, 0, 0.175), "brass"),
        cyl(0.012, 0.10, (0.085, 0, 0.120), "ceramic_white", rot=(0, 55, 0)),
        box((0.020, 0.020, 0.080), (-0.085, 0, 0.090), "ceramic_white"),
    ]
    pieces.append(_piece("kt.decor.quinn.teapot", "Slow-brewing Teapot",
                         "quinn", "desk",
                         ["decor", "agent", "quinn", "teapot"], parts))

    # Max - auditor. Magnifier emblem, brass letter opener.
    parts = _art_wall(0.50, 0.60, "paper_cream")
    parts += [
        _wall_disc_front(0.16, 0.020, 0, 0.38, "brass"),
        _wall_disc_front(0.12, 0.010, 0, 0.38, "mirror_glass"),
        box((0.035, 0.020, 0.18), (0.10, WALL_FACE - 0.010, 0.16), "wood_oak",
            rot=(0, 35, 0)),
    ]
    pieces.append(_piece("kt.decor.max.emblem", "Magnifier Emblem",
                         "max", "wall",
                         ["decor", "agent", "max", "emblem"], parts))

    parts = [
        box((0.26, 0.04, 0.008), (0, 0, 0.004), "brass", rot=(0, 0, 6)),
        cyl(0.020, 0.09, (0.15, 0, 0.020), "wood_oak", rot=(0, 90, 0)),
    ]
    pieces.append(_piece("kt.decor.max.letteropener", "Brass Letter Opener",
                         "max", "desk",
                         ["decor", "agent", "max", "letter-opener"], parts))

    # Derek - light work. First-day team photo, tiny toolbox.
    parts = _art_wall(0.60, 0.45, "paper_cream", "wood_oak")
    for x in (-0.20, -0.10, 0, 0.10, 0.20):
        parts.append(_wall_bar(0.07, 0.12, 0.004, x, 0.14, "fly_blue"))
        parts.append(cyl(0.028, 0.006, (x, WALL_FACE - 0.003, 0.22),
                         "ceramic_white", rot=(90, 0, 0)))
    pieces.append(_piece("kt.decor.derek.teamphoto", "First-day Team Photo",
                         "derek", "wall",
                         ["decor", "agent", "derek", "team-photo"], parts))

    parts = [
        box((0.26, 0.14, 0.12), (0, 0, 0.060), "led_red"),
        box((0.28, 0.15, 0.02), (0, 0, 0.130), "black_steel"),
        box((0.10, 0.02, 0.04), (0, -0.075, 0.090), "black_steel"),
        box((0.14, 0.02, 0.02), (0, 0, 0.160), "black_steel"),
        box((0.02, 0.02, 0.04), (-0.06, 0, 0.145), "black_steel"),
        box((0.02, 0.02, 0.04), (0.06, 0, 0.145), "black_steel"),
    ]
    pieces.append(_piece("kt.decor.derek.toolbox", "Tiny Toolbox",
                         "derek", "shelf",
                         ["decor", "agent", "derek", "toolbox"], parts))

    # Ryan - CEO corner office. Winged FLY shield print, pin display.
    parts = _art_wall(0.90, 0.80, "fly_blue", "fly_gold")
    parts.append(box((0.22, 0.010, 0.24), (0, WALL_FACE - 0.005, 0.44),
                     "fly_gold"))
    parts.append(box((0.10, 0.010, 0.10), (0, WALL_FACE - 0.005, 0.31),
                     "fly_gold", rot=(0, 45, 0)))
    for side in (-1, 1):
        parts.append(box((0.26, 0.008, 0.10), (side * 0.27,
                                               WALL_FACE - 0.004, 0.46),
                         "fly_gold", rot=(0, side * 18, 0)))
        parts.append(box((0.18, 0.008, 0.08), (side * 0.33,
                                               WALL_FACE - 0.004, 0.38),
                         "fly_gold", rot=(0, side * 28, 0)))
    pieces.append(_piece("kt.decor.ryan.shieldprint", "Winged FLY Shield Print",
                         "ryan", "wall",
                         ["decor", "agent", "ryan", "shield"], parts))

    parts = [
        box((0.32, 0.04, 0.02), (0, 0, 0.010), "walnut"),
        box((0.05, 0.05, 0.03), (0, 0, 0.025), "walnut"),
        box((0.30, 0.03, 0.20), (0, 0, 0.130), "navy"),
    ]
    for i in range(6):
        x = -0.10 + (i % 3) * 0.10
        z = 0.08 + (i // 3) * 0.08
        parts.append(cyl(0.018, 0.008, (x, -0.019, z), "fly_gold",
                         rot=(90, 0, 0)))
        parts.append(cyl(0.010, 0.004, (x, -0.023, z), "led_red",
                         rot=(90, 0, 0)))
    pieces.append(_piece("kt.decor.ryan.pindisplay", "Lions Pin Display",
                         "ryan", "desk",
                         ["decor", "agent", "ryan", "pins"], parts))

    return pieces


PIECES.extend(_build_per_agent())

SLOTS = ["desk", "wall", "shelf", "floor", "window"]
