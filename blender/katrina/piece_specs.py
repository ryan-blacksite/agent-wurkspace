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
"""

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
            cyl(0.32, 0.04, (0, 0, 0.05), "black_steel", segments=5),
            cyl(0.035, 0.22, (0, 0, 0.18), "aluminum"),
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
            cyl(0.11, 0.025, (0, 0, 0.012), "black_steel"),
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
            cyl(0.20, 0.025, (0, 0, 0.012), "black_steel"),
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
            box((0.62, 0.035, 0.82), (0, 0, 0), "walnut"),
            box((0.54, 0.02, 0.74), (0, -0.028, 0), "canvas_blue"),
        ],
    },
    {
        "id": "kt.decor.shelf.books",
        "name": "Shelf Book Run",
        "category": "decor",
        "slot": "shelf",
        "tags": ["decor", "books", "shelf"],
        "parts": [
            box((0.05, 0.18, 0.22), (-0.21, 0, 0.11), "book_red"),
            box((0.05, 0.18, 0.24), (-0.15, 0, 0.12), "book_green"),
            box((0.05, 0.18, 0.21), (-0.09, 0, 0.105), "book_blue"),
            box((0.05, 0.18, 0.26), (-0.03, 0, 0.13), "book_sand"),
            box((0.05, 0.18, 0.23), (0.03, 0, 0.115), "book_red"),
            box((0.05, 0.18, 0.20), (0.09, 0, 0.10), "book_blue"),
            box((0.05, 0.18, 0.25), (0.15, 0, 0.125), "book_green"),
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
            cyl(0.14, 0.025, (0, 0, 0.012), "walnut"),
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
            cyl(0.18, 0.05, (0, 0, 0), "black_steel", rot=(90, 0, 0)),
            cyl(0.155, 0.052, (0, -0.001, 0), "clock_face", rot=(90, 0, 0)),
            box((0.012, 0.005, 0.10), (0, -0.03, 0.03), "black_steel"),
            box((0.08, 0.005, 0.012), (0.03, -0.03, 0), "black_steel"),
        ],
    },
]

SLOTS = ["desk", "wall", "shelf", "floor", "window"]
