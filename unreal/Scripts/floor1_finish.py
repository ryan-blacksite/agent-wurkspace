"""Make Floor 1 read like the glass office it is: glass, open doors, lit rooms, real surfaces (AWK-12).

Run inside the Unreal editor on the PC, with WurkitOffice open, after floor1_stairs.py:
    Output Log, Python:  py "Scripts/floor1_finish.py"
or through the Unreal MCP plugin's run-Python tool with the same path.

Every Floor1 actor is a BasicShapes cube with the white BasicShapeMaterial, so the glass
walls, the windows and the glass doors all render as solid white walls, and the office
doors sit closed in their frames. This script:
  1. makes its materials if they're missing, in /Game/Materials: M_Glass (clear, slightly
     blue), M_Frame (dark metal) and the base surfaces below,
  2. swaps the solid outside walls of the offices (wall_solid_ext_*) for framed window
     glass like the rest of the outside walls, keeping the wall behind the lift solid,
  3. puts M_Glass on every glass pane, transom, door leaf and window pane, with shadows off
     so light passes through, and M_Frame on their posts, heads, sills and ends,
  4. slides every glass door open over its own side panel, so each office has a doorway,
  5. gives the plain white floors and walls real base surfaces: polished light stone floors,
     warm wood office floors, soft neutral painted walls, a dark stone lift and steel lift
     doors (furniture and decor are left alone; Katrina owns those),
  6. adds ceiling lights to every room without one (boardroom, reception, kitchen, lounge,
     stairs, lift lobby, the open office and the corridors), copying light_kori's brightness,
  7. saves the level.
Safe to run again: materials are rebuilt with the colours below, walls already glazed stay glazed, doors already
open stay open, and the room lights it made before are replaced.

Layout metres to Unreal: UE X = layout y * 100, UE Y = layout x * 100, UE Z = z * 100.
Heights updated Dec 9 for the 3.8 m storeys (walls to 380, ceiling items and lights +25).
"""
import json
import math
import os
import re

import unreal

LEVEL = "/Game/Maps/Floor1"
MAT_DIR = "/Game/Materials"
LIGHT_FOLDER = "Floor1/RoomLights"
LIGHT_PREFIX = "room_light_"
OPEN_TAG = "door_open"
LIGHT_SPACING = 5.0      # metres between ceiling lights in big rooms
# Dec 9 height change (tower_levels.py): storeys 3.2 -> 3.8 m, ceiling at 3.45 m, walls run up into the roof slab to 3.8 m
WALL_TOP = 3.8           # metres (was 3.2)
RAISE = 0.6              # metres: glass reaching the old ceiling keeps its bottom and grows this much
CEIL_SHIFT = 0.25        # metres: pieces at the ceiling (glass heads) moved up this much
LIGHT_SHIFT = 0.25       # metres: lights at 2.4 m+ moved up this much
CEILING = 2.9 + LIGHT_SHIFT   # metres, room lights: 2.9 was just under the old 3.2 m walls

GLASS = re.compile(r"^wall_(glass|window)_\d+_(pane(_[ab])?|transom|door)$")
FRAME = re.compile(r"^wall_(glass|window)_\d+_(post\d*|dpost\d|head|sill(_[ab])?|end\d)$")
DOOR = re.compile(r"^wall_glass_(\d+)_door$")
EXT_SOLID = re.compile(r"^wall_solid_ext_")
WINDOW_PANE = re.compile(r"^wall_window_(\d+)_pane$")
WINDOW_ANY = re.compile(r"^wall_window_(\d+)_")
EXT_TAG = "ext_glass"
FIRST_NEW_WINDOW = 40    # label numbers for the new window walls, clear of the 0..8 built so far
CUBE = "/Engine/BasicShapes/Cube"

# base surfaces: label pattern, material key, only on thin slabs (floors)
SURFACES = [
    (re.compile(r"^office_"), "wood", True),
    (re.compile(r"^(floor_\d+|room_(?!light_).*)$"), "stone", True),
    (re.compile(r"^(stairs|stairs_landing|stairs_step_\d+)$"), "stone", False),
    (re.compile(r"^wall_solid_"), "paint", False),
    (re.compile(r"^elevator$"), "core", False),
    (re.compile(r"^elevator_door_[ab]$"), "steel", False),
    (re.compile(r"^(elevator_door_frame|stairs_rail)$"), "frame", False),
]
SLAB = 0.5               # metres; anything thicker isn't a floor slab

actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
assets = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary


def ue(x, y, z=0.0):
    return unreal.Vector(y * 100.0, x * 100.0, z * 100.0)


def layout():
    here = os.path.normpath(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),
                                         "..", "layout", "floor1.json"))
    with open(here) as f:
        return json.load(f)


def constant(mat, value, prop, y):
    node = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, -300, y)
    node.set_editor_property("r", value)
    mel.connect_material_property(node, "", prop)


def make_material(name, colour, translucent, opacity=1.0, metallic=0.0, roughness=0.5):
    path = f"{MAT_DIR}/{name}"
    if assets.does_asset_exist(path):
        # rebuild it, so a colour changed here reaches materials made by an earlier run
        mat = assets.load_asset(path)
        mel.delete_all_material_expressions(mat)
    else:
        tools = unreal.AssetToolsHelpers.get_asset_tools()
        mat = tools.create_asset(name, MAT_DIR, unreal.Material, unreal.MaterialFactoryNew())
    if translucent:
        mat.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
        mat.set_editor_property("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_SURFACE)
        mat.set_editor_property("two_sided", True)
    base = mel.create_material_expression(mat, unreal.MaterialExpressionConstant3Vector, -300, -200)
    base.set_editor_property("constant", unreal.LinearColor(*colour, 1.0))
    mel.connect_material_property(base, "", unreal.MaterialProperty.MP_BASE_COLOR)
    constant(mat, metallic, unreal.MaterialProperty.MP_METALLIC, 0)
    constant(mat, roughness, unreal.MaterialProperty.MP_ROUGHNESS, 100)
    if translucent:
        constant(mat, opacity, unreal.MaterialProperty.MP_OPACITY, 200)
    mel.recompile_material(mat)
    assets.save_loaded_asset(mat)
    return mat


def dress(actor, mat, shadows):
    comp = getattr(actor, "static_mesh_component", None)
    if comp is None:
        return
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", shadows)


def surfaces(by_label, mats):
    """Base materials on the floors, walls, lift and stairs, which were the engine's plain white."""
    done = skipped = 0
    for label, a in by_label.items():
        for pattern, key, slab_only in SURFACES:
            if not pattern.match(label):
                continue
            if slab_only and a.get_actor_scale3d().z > SLAB:
                unreal.log_warning(f"floor1_finish: {label} isn't a floor slab, left as it is")
                skipped += 1
            else:
                dress(a, mats[key], True)
                done += 1
            break
    return done, skipped


def cube_box(a):
    """Centre and half sizes in cm of an unrotated 1 m cube actor."""
    s = a.get_actor_scale3d()
    return a.get_actor_location(), (s.x * 50.0, s.y * 50.0, s.z * 50.0)


def window_template(by_label, lines):
    """Read the pieces of an existing outside window wall that runs along UE X, so the new glass matches it."""
    for label, pane in by_label.items():
        m = WINDOW_PANE.match(label)
        if not m:
            continue
        c, h = cube_box(pane)
        line = next((ln for ln in lines if abs(c.y - ln) < 30.0), None)
        if line is None or h[0] <= h[1]:
            continue
        n = m.group(1)
        sign = 1.0 if line > 0 else -1.0
        t = {}
        for piece in ("pane", "head", "sill", "end0"):
            a = by_label.get(f"wall_window_{n}_{piece}")
            if a is None:
                break
            pc, ph = cube_box(a)
            t[piece] = {"z": pc.z, "sz": ph[2] / 50.0, "sy": ph[1] / 50.0, "sx": ph[0] / 50.0,
                        "off": (pc.y - line) * sign}
        else:
            e0, e1 = by_label[f"wall_window_{n}_end0"], by_label.get(f"wall_window_{n}_end1")
            posts = sum(1 for k in by_label if re.match(rf"^wall_window_{n}_post\d+$", k))
            length = abs(e1.get_actor_location().x - e0.get_actor_location().x) if e1 else 2.0 * h[0]
            t["bay"] = max(100.0, length / (posts + 1))
            unreal.log(f"floor1_finish: new outside glass copies wall_window_{n}")
            return t
    unreal.log_warning("floor1_finish: no outside window wall to copy, using default sizes")
    return {"pane": {"z": 163.0 + RAISE * 50.0, "sz": 3.08 + RAISE, "sy": 0.012, "sx": 1.0, "off": 0.0},
            "head": {"z": 317.0 + CEIL_SHIFT * 100.0, "sz": 0.06, "sy": 0.08, "sx": 1.0, "off": 0.0},
            "sill": {"z": 2.5, "sz": 0.05, "sy": 0.08, "sx": 1.0, "off": 0.0},
            "end0": {"z": WALL_TOP * 50.0, "sz": WALL_TOP, "sy": 0.08, "sx": 0.08, "off": 0.0}, "bay": 300.0}


def spawn_cube(mesh, label, folder, x, y, z, sx, sy, sz):
    a = actors.spawn_actor_from_object(mesh, unreal.Vector(x, y, z), unreal.Rotator(0, 0, 0))
    a.set_actor_label(label)
    a.set_actor_scale3d(unreal.Vector(sx, sy, sz))
    if folder:
        a.set_folder_path(folder)
    a.set_editor_property("tags", [unreal.Name(EXT_TAG)])
    return a


def glaze(mesh, t, idx, folder, line, u0, u1):
    """Framed window glass along UE X from u0 to u1 (cm) on the outside wall line at UE Y = line."""
    sign = 1.0 if line > 0 else -1.0
    y = lambda p: line + t[p]["off"] * sign
    mid, ln = (u0 + u1) / 2.0, (u1 - u0) / 100.0
    name = f"wall_window_{idx}_"
    for p in ("pane", "head", "sill"):
        spawn_cube(mesh, name + p, folder, mid, y(p), t[p]["z"], ln, t[p]["sy"], t[p]["sz"])
    post = t["end0"]
    half = post["sx"] * 50.0
    for p, u in (("end0", u0 + half), ("end1", u1 - half)):
        spawn_cube(mesh, name + p, folder, u, y("end0"), post["z"], post["sx"], post["sy"], post["sz"])
    n = max(0, round((u1 - u0) / t["bay"]) - 1)
    for k in range(1, n + 1):
        spawn_cube(mesh, f"{name}post{k}", folder, u0 + k * (u1 - u0) / (n + 1), y("end0"), post["z"],
                   post["sx"], post["sy"], post["sz"])
    return 4 + n + 1


def exterior_glass(L, by_label):
    """Swap the offices' solid outside walls for window glass; the wall behind the lift stays solid."""
    b = L["bounds"]
    lines = [(b["x0"] + 0.125) * 100.0, (b["x1"] - 0.125) * 100.0]   # outside wall centre lines, UE Y
    solids = [(k, a) for k, a in by_label.items() if EXT_SOLID.match(k)]
    if not solids:
        return 0, 0
    mesh = assets.load_asset(CUBE)
    t = window_template(by_label, lines)
    used = [int(m.group(1)) for k in by_label for m in [WINDOW_ANY.match(k)] if m]
    idx = max([FIRST_NEW_WINDOW - 1] + used) + 1
    walls = pieces = 0
    for label, a in solids:
        c, h = cube_box(a)
        line = next((ln for ln in lines if abs(c.y - ln) < 30.0), None)
        if line is None or h[0] <= h[1]:
            unreal.log_warning(f"floor1_finish: {label} isn't on an east or west outside wall, left as it is")
            continue
        lo, hi = c.x - h[0], c.x + h[0]
        keep = None
        for r in L["rooms"]:
            rx0, ry0, rx1, ry1 = r["rect"]
            on_line = abs(rx0 * 100.0 - line) < 30.0 or abs(rx1 * 100.0 - line) < 30.0
            if r["kind"] == "core" and on_line and ry0 * 100.0 < hi and ry1 * 100.0 > lo:
                keep = (max(lo, ry0 * 100.0), min(hi, ry1 * 100.0))
        spans = [(lo, hi)] if keep is None else [(lo, keep[0]), (keep[1], hi)]
        spans = [(u0, u1) for u0, u1 in spans if u1 - u0 >= 30.0]
        if not spans:
            continue
        folder = a.get_folder_path()
        if keep is None:
            actors.destroy_actor(a)
        else:
            s = a.get_actor_scale3d()
            a.set_actor_location(unreal.Vector((keep[0] + keep[1]) / 2.0, c.y, c.z), False, False)
            a.set_actor_scale3d(unreal.Vector((keep[1] - keep[0]) / 100.0, s.y, s.z))
        for u0, u1 in spans:
            pieces += glaze(mesh, t, idx, folder, line, u0, u1)
            idx += 1
            walls += 1
    return walls, pieces


def slide_open(door, panel):
    """Slide a door leaf along its wall until it sits over its side panel."""
    if OPEN_TAG in [str(t) for t in door.tags]:
        return False
    # Scale is in the door's own frame, so slide along its own axes turned into world space.
    # (Sliding along world X/Y pushed the doors of turned walls out into the hall.)
    s = door.get_actor_scale3d()
    here, there = door.get_actor_location(), panel.get_actor_location()
    fwd, right = door.get_actor_forward_vector(), door.get_actor_right_vector()
    along, across, width = (fwd, right, s.x) if s.x >= s.y else (right, fwd, s.y)
    to_panel = (there.x - here.x) * along.x + (there.y - here.y) * along.y
    step = along * math.copysign(width * 100.0 * 0.95, to_panel)
    # nudge it off the wall line so it doesn't z-fight with the panel it slides over
    door.set_actor_location(here + step + across * 4.0, False, False)
    door.set_editor_property("tags", list(door.tags) + [unreal.Name(OPEN_TAG)])
    return True


def room_lights(L, by_label, every):
    for a in every:
        if a.get_actor_label().startswith(LIGHT_PREFIX):
            actors.destroy_actor(a)
    ref = by_label.get("light_kori")
    ref_comp = ref.get_component_by_class(unreal.PointLightComponent) if ref else None
    made = 0
    for room in L["rooms"]:
        # offices have their own light_<agent>, driven by the live feed; the open office has none
        if room["id"].startswith("office_") and f"light_{room['id'][len('office_'):]}" in by_label:
            continue
        x0, y0, x1, y1 = room["rect"]
        nx = max(1, math.ceil((x1 - x0) / LIGHT_SPACING))
        ny = max(1, math.ceil((y1 - y0) / LIGHT_SPACING))
        radius = 100.0 * max(4.0, 1.2 * math.hypot((x1 - x0) / nx, (y1 - y0) / ny))
        for i in range(nx):
            for j in range(ny):
                cx = x0 + (i + 0.5) * (x1 - x0) / nx
                cy = y0 + (j + 0.5) * (y1 - y0) / ny
                light = actors.spawn_actor_from_class(unreal.PointLight, ue(cx, cy, CEILING), unreal.Rotator(0, 0, 0))
                light.set_actor_label(f"{LIGHT_PREFIX}{room['id']}_{i}_{j}")
                light.set_folder_path(LIGHT_FOLDER)
                comp = light.get_component_by_class(unreal.PointLightComponent)
                comp.set_mobility(unreal.ComponentMobility.MOVABLE)
                if ref_comp is not None:
                    comp.set_editor_property("intensity_units", ref_comp.get_editor_property("intensity_units"))
                    comp.set_editor_property("intensity", ref_comp.get_editor_property("intensity"))
                comp.set_editor_property("attenuation_radius", radius)
                made += 1
    return made, ref_comp is not None


def main():
    levels.load_level(LEVEL)
    L = layout()
    glass = make_material("M_Glass", (0.80, 0.88, 0.92), True, opacity=0.18, roughness=0.05)
    frame = make_material("M_Frame", (0.06, 0.06, 0.07), False, metallic=0.8, roughness=0.35)
    mats = {
        # Dark slate and charcoal: under the room lights anything above ~0.15 reads white (AWK-12).
        "stone": make_material("M_Floor_Stone", (0.07, 0.065, 0.06), False, roughness=0.3),
        "wood": make_material("M_Floor_Wood", (0.30, 0.18, 0.10), False, roughness=0.4),
        "paint": make_material("M_Wall_Paint", (0.11, 0.10, 0.095), False, roughness=0.85),
        "core": make_material("M_Core_Stone", (0.08, 0.075, 0.07), False, roughness=0.4),
        "steel": make_material("M_Steel", (0.60, 0.59, 0.56), False, metallic=1.0, roughness=0.3),
        "frame": frame,
    }

    every = actors.get_all_level_actors()
    n_ext, n_ext_pieces = exterior_glass(L, {a.get_actor_label(): a for a in every})
    every = actors.get_all_level_actors()
    by_label = {a.get_actor_label(): a for a in every}
    n_glass = n_frame = n_open = 0
    for label, a in by_label.items():
        if GLASS.match(label):
            dress(a, glass, False)
            n_glass += 1
        elif FRAME.match(label):
            dress(a, frame, True)
            n_frame += 1
        m = DOOR.match(label)
        if m:
            sides = [by_label.get(f"wall_glass_{m.group(1)}_pane_{k}") for k in "ab"]
            sides = [p for p in sides if p is not None]
            # slide over the longer panel, so the open door stays inside the wall
            panel = max(sides, key=lambda p: max(p.get_actor_scale3d().x, p.get_actor_scale3d().y), default=None)
            if panel is None:
                unreal.log_warning(f"floor1_finish: {label} has no side panel, left closed")
            elif slide_open(a, panel):
                n_open += 1

    n_surf, n_skip = surfaces(by_label, mats)
    n_lights, copied = room_lights(L, by_label, every)
    if not copied:
        unreal.log_warning("floor1_finish: light_kori not found, room lights use the engine's default brightness")

    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    unreal.log(f"floor1_finish: {n_ext} outside walls glazed ({n_ext_pieces} pieces), {n_glass} glass pieces, "
               f"{n_frame} frame pieces, {n_open} doors opened, {n_surf} surfaces dressed ({n_skip} skipped), "
               f"{n_lights} room lights, level saved")


main()
