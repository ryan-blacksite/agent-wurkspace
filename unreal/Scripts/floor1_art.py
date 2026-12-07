"""Floor 1: original wall art and sofa cushions.

Ryan, 2026-12-07: build the art ourselves instead of buying it. Large abstract canvases, minimalist line work and
photography-style prints that read as real gallery work in a modern office, with real colour against the greys;
in real-looking frames or as stretched canvas with depth, texture and a proper response to light. Cushions on the
sofas, the same way. Nothing toy-like or cartoon.

The pieces, textures and meshes come from art_generate.py (run it first, with desktop Python):
    python -I unreal/Scripts/art_generate.py
Then, in the Unreal editor on the PC, after floor1_books.py:
    py "C:/Projects/wurkit/bridget/agent-wurkspace/unreal/Scripts/floor1_art.py"

What it does, and it is safe to run again (it clears its own "art_" and "cushion_" actors first):
- Imports the images and meshes into /Game/Art/Gallery (once; set REIMPORT to redo it) and builds the materials:
  painted canvas and photo paper with their normal maps (paint ridges, canvas weave, paper), matte black
  aluminium frames, white mats, picture glass, and a woven linen for the cushions.
- Hangs art in every office and in the reception, board room, lounge, kitchen, nook and east hall. For each room it
  traces out from the middle to find stretches of solid wall with nothing standing in front (bookcases, logos, lamps
  and doorways all break a stretch), takes the longest, and hangs the first piece on the room's list that fits,
  centred on the stretch, 0.5 cm off the wall, at gallery height (or higher above a sofa or desk).
- Puts linen cushions on each sofa, in a colour pair per sofa. The cushion shapes are cloth-simulated in Blender
  (blender/bridget/cushion_build.py): filled with pressure, then settled onto a seat and a back cushion tilted like
  ours, so the lean, the flattened bottom and the corner wrinkles are in the mesh. Build them before this script:
    blender --background --factory-startup --python blender/bridget/cushion_build.py -- lean 50 unreal/Saved/ArtGen 3
    blender --background --factory-startup --python blender/bridget/cushion_build.py -- slump 45 unreal/Saved/ArtGen 7
"""
import math
import os

import unreal

LEVEL = "/Game/Maps/Floor1"
DEST = "/Game/Art/Gallery"
GEN = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Saved", "ArtGen"))
REIMPORT = os.environ.get("FLOOR1_ART_REIMPORT") == "1"
ART_FOLDER, CUSHION_FOLDER = "Floor1/Art", "Floor1/Cushions"
ART, CUSHION = "art_", "cushion_"
CUSHION_MESHES = ("cushion_lean_50", "cushion_slump_45")      # from blender/bridget/cushion_build.py

# name: (roughness of the image surface, normal flatten 0..1)
PIECES = {
    "canvas_field": (0.78, 0.6),
    "canvas_gesture": (0.62, 0.88),
    "canvas_forms": (0.72, 0.55),
    "line_contour": (0.88, 0.3),
    "line_arcs": (0.88, 0.3),
    "photo_sea_dawn": (0.55, 1.0),
    "photo_ridges": (0.55, 1.0),
    "photo_sea_dusk": (0.55, 1.0),
}
# Rooms with their own picks (in order of preference) and how many walls to hang. Offices take one piece each,
# rotating through OFFICE_ART so neighbours differ.
ROOM_ART = {
    "office_ryan": (["canvas_field", "photo_ridges", "canvas_forms"], 2),
    "room_reception": (["canvas_gesture", "photo_sea_dawn"], 1),
    "room_boardroom": (["canvas_forms", "photo_sea_dawn", "line_contour"], 2),
    "room_lounge": (["photo_ridges", "canvas_gesture", "line_arcs"], 2),
    "room_kitchen": (["line_arcs", "line_contour"], 1),
    "room_main_nook": (["photo_sea_dusk", "line_contour"], 1),
    "room_main_east_hall": (["line_contour", "photo_sea_dusk", "line_arcs"], 2),
}
OFFICE_ART = ["photo_sea_dawn", "line_contour", "canvas_forms", "photo_ridges", "line_arcs", "canvas_gesture",
              "photo_sea_dusk", "canvas_field"]
CLEAR = 30.0        # cm of bare wall kept either side of a piece
# Cushion linen colours (sRGB), and the pair each sofa gets (by the room the sofa stands in, nearest room centre).
LINEN = {
    "mustard": (196, 150, 48), "teal": (24, 96, 100), "burnt_orange": (196, 92, 42), "sage": (130, 150, 122),
    "navy": (36, 46, 76), "blush": (206, 152, 142), "chalk": (228, 226, 220),
}
SOFA_COLOURS = [("navy", "mustard"), ("teal", "chalk"), ("burnt_orange", "sage"), ("blush", "navy")]

actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
assets = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
ml = unreal.MathLibrary


def open_level():
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if not world or world.get_path_name().split(".")[0] != LEVEL:
        levels.load_level(LEVEL)
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()


def save_all():
    # Floor1 keeps one file per actor, so save every dirty package, not just the level.
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)


def srgb(c):
    f = lambda v: (v / 255.0) / 12.92 if v <= 10 else ((v / 255.0 + 0.055) / 1.055) ** 2.4
    return unreal.LinearColor(f(c[0]), f(c[1]), f(c[2]), 1.0)


# ---------------------------------------------------------------- import

def import_files(files, dest):
    tasks = []
    for f in files:
        t = unreal.AssetImportTask()
        t.filename = os.path.join(GEN, f)
        t.destination_path = dest
        t.automated = True
        t.replace_existing = True
        t.save = False
        tasks.append(t)
    tools.import_asset_tasks(tasks)


def import_all():
    if not os.path.isdir(GEN):
        raise RuntimeError(f"No generated art at {GEN}: run art_generate.py first")
    tex_dest, mesh_dest = DEST + "/Textures", DEST + "/Meshes"
    names = list(PIECES) + ["linen"]
    need_tex = [f"{n}_{k}.png" for n in names for k in ("bc", "n")
                if REIMPORT or not assets.does_asset_exist(f"{tex_dest}/{n}_{k}")]
    if need_tex:
        import_files(need_tex, tex_dest)
        for f in need_tex:
            tex = unreal.load_asset(f"{tex_dest}/{f[:-4]}")
            if f.endswith("_n.png"):
                tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
                tex.set_editor_property("srgb", False)
            assets.save_loaded_asset(tex)
    need_mesh = [f"{n}.obj" for n in list(PIECES) + list(CUSHION_MESHES)
                 if REIMPORT or not assets.does_asset_exist(f"{mesh_dest}/{n}")]
    if need_mesh:
        import_files(need_mesh, mesh_dest)
        for f in need_mesh:
            m = unreal.load_asset(f"{mesh_dest}/{f[:-4]}")
            ns = m.get_editor_property("nanite_settings")
            ns.set_editor_property("enabled", False)      # the picture glass is translucent, which Nanite can't draw
            m.set_editor_property("nanite_settings", ns)
            assets.save_loaded_asset(m)
    return bool(need_mesh)


# ---------------------------------------------------------------- materials

def new_material(name):
    path = f"{DEST}/Materials/{name}"
    if assets.does_asset_exist(path):
        assets.delete_asset(path)
    return tools.create_asset(name, DEST + "/Materials", unreal.Material, unreal.MaterialFactoryNew())


def scalar(m, name, value, x, y):
    s = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, x, y)
    s.set_editor_property("parameter_name", name)
    s.set_editor_property("default_value", value)
    return s


def vector(m, name, value, x, y):
    v = mel.create_material_expression(m, unreal.MaterialExpressionVectorParameter, x, y)
    v.set_editor_property("parameter_name", name)
    v.set_editor_property("default_value", value)
    return v


def texture(m, name, x, y, sampler, default, uv=None):
    t = mel.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, x, y)
    t.set_editor_property("parameter_name", name)
    t.set_editor_property("texture", unreal.load_asset(default))
    t.set_editor_property("sampler_type", sampler)
    if uv is not None:
        mel.connect_material_expressions(uv, "", t, "UVs")
    return t


def flat_normal(m, tex, amount_param, x, y):
    up = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, x - 200, y + 120)
    up.set_editor_property("constant", unreal.LinearColor(0.0, 0.0, 1.0, 1.0))
    lerp = mel.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, x, y)
    mel.connect_material_expressions(tex, "RGB", lerp, "A")
    mel.connect_material_expressions(up, "", lerp, "B")
    mel.connect_material_expressions(amount_param, "", lerp, "Alpha")
    return lerp


def build_materials():
    st = unreal.MaterialSamplerType
    # painted canvas / printed paper: the image, its normal map, a roughness
    m = new_material("M_ArtSurface")
    base = texture(m, "Image", -900, -200, st.SAMPLERTYPE_COLOR, "/Engine/EngineResources/WhiteSquareTexture")
    nrm = texture(m, "Surface", -900, 150, st.SAMPLERTYPE_NORMAL, "/Engine/EngineMaterials/DefaultNormal")
    mel.connect_material_property(base, "RGB", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(flat_normal(m, nrm, scalar(m, "Flatten", 0.0, -700, 300), -400, 150), "",
                                  unreal.MaterialProperty.MP_NORMAL)
    mel.connect_material_property(scalar(m, "Roughness", 0.7, -400, 0), "", unreal.MaterialProperty.MP_ROUGHNESS)
    mel.connect_material_property(scalar(m, "Specular", 0.5, -400, 60), "", unreal.MaterialProperty.MP_SPECULAR)
    mel.recompile_material(m)
    assets.save_loaded_asset(m)
    surface = m

    # frames, mats, canvas backs: one colour, metallic, roughness
    m = new_material("M_ArtSolid")
    mel.connect_material_property(vector(m, "Color", unreal.LinearColor(0.5, 0.5, 0.5, 1), -400, -100), "",
                                  unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(scalar(m, "Metallic", 0.0, -400, 0), "", unreal.MaterialProperty.MP_METALLIC)
    mel.connect_material_property(scalar(m, "Roughness", 0.5, -400, 60), "", unreal.MaterialProperty.MP_ROUGHNESS)
    mel.recompile_material(m)
    assets.save_loaded_asset(m)
    solid = m

    # picture glass: clear, faint reflections
    m = new_material("M_ArtGlass")
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
    mel.connect_material_property(vector(m, "Color", unreal.LinearColor(0.0, 0.0, 0.0, 1), -400, -100), "",
                                  unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(scalar(m, "Opacity", 0.07, -400, 0), "", unreal.MaterialProperty.MP_OPACITY)
    mel.connect_material_property(scalar(m, "Roughness", 0.04, -400, 60), "", unreal.MaterialProperty.MP_ROUGHNESS)
    mel.connect_material_property(scalar(m, "Specular", 1.0, -400, 120), "", unreal.MaterialProperty.MP_SPECULAR)
    mel.recompile_material(m)
    assets.save_loaded_asset(m)
    glass = m

    # linen: woven texture tiled ~10 cm, tinted, with a soft sheen at grazing angles like real cloth
    m = new_material("M_Linen")
    uv = mel.create_material_expression(m, unreal.MaterialExpressionTextureCoordinate, -1200, 0)
    uv.set_editor_property("u_tiling", 5.0)
    uv.set_editor_property("v_tiling", 5.0)
    base = texture(m, "Weave", -900, -200, st.SAMPLERTYPE_COLOR, "/Engine/EngineResources/WhiteSquareTexture", uv)
    nrm = texture(m, "WeaveNormal", -900, 150, st.SAMPLERTYPE_NORMAL, "/Engine/EngineMaterials/DefaultNormal", uv)
    tint = vector(m, "Tint", unreal.LinearColor(0.5, 0.5, 0.5, 1), -900, -350)
    mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -600, -250)
    mel.connect_material_expressions(base, "RGB", mul, "A")
    mel.connect_material_expressions(tint, "", mul, "B")
    fres = mel.create_material_expression(m, unreal.MaterialExpressionFresnel, -900, -450)
    fres.set_editor_property("exponent", 3.0)
    sheen = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -600, -450)
    mel.connect_material_expressions(fres, "", sheen, "A")
    mel.connect_material_expressions(scalar(m, "Sheen", 0.12, -900, -520), "", sheen, "B")
    add = mel.create_material_expression(m, unreal.MaterialExpressionAdd, -400, -300)
    mel.connect_material_expressions(mul, "", add, "A")
    mel.connect_material_expressions(sheen, "", add, "B")
    mel.connect_material_property(add, "", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(nrm, "RGB", unreal.MaterialProperty.MP_NORMAL)
    mel.connect_material_property(scalar(m, "Roughness", 0.92, -400, 60), "", unreal.MaterialProperty.MP_ROUGHNESS)
    mel.recompile_material(m)
    assets.save_loaded_asset(m)
    linen = m
    return surface, solid, glass, linen


def instance(name, parent, scalars=None, vectors=None, textures=None):
    path = f"{DEST}/Materials/{name}"
    if assets.does_asset_exist(path):
        assets.delete_asset(path)
    mi = tools.create_asset(name, DEST + "/Materials", unreal.MaterialInstanceConstant,
                            unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi, parent)
    for k, v in (scalars or {}).items():
        mel.set_material_instance_scalar_parameter_value(mi, k, v)
    for k, v in (vectors or {}).items():
        mel.set_material_instance_vector_parameter_value(mi, k, v)
    for k, v in (textures or {}).items():
        mel.set_material_instance_texture_parameter_value(mi, k, unreal.load_asset(v))
    mel.update_material_instance(mi)
    assets.save_loaded_asset(mi)
    return mi


def dress_meshes(surface, solid, glass, linen):
    frame = instance("MI_Art_FrameBlack", solid, {"Metallic": 0.0, "Roughness": 0.42},
                     {"Color": unreal.LinearColor(0.012, 0.012, 0.013, 1)})
    mat = instance("MI_Art_Mat", solid, {"Roughness": 0.95}, {"Color": srgb((236, 234, 228))})
    back = instance("MI_Art_Back", solid, {"Roughness": 0.95}, {"Color": srgb((150, 146, 138))})
    pane = instance("MI_Art_Glass", glass)
    tex = DEST + "/Textures/"
    for name, (rough, flat) in PIECES.items():
        art = instance(f"MI_Art_{name}", surface, {"Roughness": rough, "Flatten": flat},
                       textures={"Image": tex + name + "_bc", "Surface": tex + name + "_n"})
        mesh = unreal.load_asset(f"{DEST}/Meshes/{name}")
        for slot, mi in (("Art", art), ("Frame", frame), ("Mat", mat), ("Back", back), ("Glass", pane)):
            i = mesh.get_material_index(slot)
            if i >= 0:
                mesh.set_material(i, mi)
        assets.save_loaded_asset(mesh)
    cushions = {}
    for cname, c in LINEN.items():
        cushions[cname] = instance(f"MI_Linen_{cname}", linen, {"Sheen": 0.10},
                                   {"Tint": srgb(c)},
                                   {"Weave": tex + "linen_bc", "WeaveNormal": tex + "linen_n"})
    for cname in CUSHION_MESHES:
        cmesh = unreal.load_asset(f"{DEST}/Meshes/{cname}")
        cmesh.set_material(0, cushions["chalk"])
        assets.save_loaded_asset(cmesh)
    if assets.does_asset_exist(f"{DEST}/Meshes/cushion"):        # the old hand-built box cushion
        assets.delete_asset(f"{DEST}/Meshes/cushion")
    # the OBJ importer makes a placeholder material per slot name; nothing uses them now
    for p in assets.list_assets(DEST + "/Meshes", recursive=False):
        a = unreal.load_asset(p)
        if isinstance(a, unreal.MaterialInterface):
            assets.delete_asset(p)
    return cushions


# ---------------------------------------------------------------- hanging the art

def trace(world, a, b, ignore=()):
    hit = unreal.SystemLibrary.line_trace_single(world, a, b, unreal.TraceTypeQuery.ECC_VISIBILITY, True,
                                                 list(ignore), unreal.DrawDebugTrace.NONE, True)
    if not hit:
        return None
    t = hit.to_tuple()
    return t[3], t[4], t[9]


def wall_runs(world, centre, ext):
    """For each of the four directions: (direction, distance to a solid wall, best clear stretch (start, end) along
    the wall, measured along the tangent from the room centre)."""
    out = []
    for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        dv = unreal.Vector(d[0], d[1], 0.0)
        tv = unreal.Vector(-d[1], d[0], 0.0)
        reach = (ext.x if d[0] else ext.y) + 150.0
        span = ext.y if d[0] else ext.x
        # distance to the wall: the most common solid-wall hit across the room (one trace from the middle can hit a
        # bookcase or a lamp instead)
        dists = []
        s = -span
        while s <= span:
            o = unreal.Vector(centre.x, centre.y, 150.0) + tv * s
            h = trace(world, o, o + dv * reach)
            if h and h[2] and h[2].get_actor_label().startswith("wall_solid"):
                dists.append(round(h[0]))
            s += 20.0
        if not dists:
            continue
        dist = float(max(set(dists), key=dists.count))
        ok = []
        s = -span
        while s <= span:
            good = True
            for z in (150.0, 215.0):
                o = unreal.Vector(centre.x, centre.y, z) + tv * s
                hh = trace(world, o, o + dv * (dist + 40.0))
                if not hh or not hh[2] or not hh[2].get_actor_label().startswith("wall_solid") or abs(hh[0] - dist) > 3.0:
                    good = False
                    break
            ok.append((s, good))
            s += 10.0
        best, cur = None, None
        for s, g in ok:
            if g:
                cur = (cur[0], s) if cur else (s, s)
                if not best or cur[1] - cur[0] > best[1] - best[0]:
                    best = cur
            else:
                cur = None
        if best:
            out.append((dv, tv, dist, best))
    out.sort(key=lambda r: -(r[3][1] - r[3][0]))
    return out


def hang(world, room, centre, picks, count, sizes):
    placed = []
    used = set()
    for dv, tv, dist, (s0, s1) in wall_runs(world, centre, room[1]):
        if len(placed) >= count:
            break
        run = s1 - s0
        for name in picks:
            ow, oh = sizes[name]
            if name in used or ow > run - 2 * CLEAR:
                continue
            mid = (s0 + s1) / 2.0
            cz = max(150.0, 112.0 + oh / 2.0)
            cz = min(cz, 262.0 - oh / 2.0)
            wall = unreal.Vector(centre.x, centre.y, 0.0) + tv * mid + dv * (dist - 0.5)
            yaw = math.degrees(math.atan2(dv.x, -dv.y))
            mesh = unreal.load_asset(f"{DEST}/Meshes/{name}")
            a = actors.spawn_actor_from_object(mesh, unreal.Vector(wall.x, wall.y, cz - oh / 2.0),
                                               unreal.Rotator(0.0, 0.0, yaw))
            a.set_actor_label(f"{ART}{room[2]}_{len(placed)}_{name}")
            a.set_folder_path(ART_FOLDER)
            a.static_mesh_component.set_editor_property("cast_shadow", True)
            used.add(name)
            placed.append(name)
            break
    return placed


# ---------------------------------------------------------------- cushions

# sofa-local (cm): front of the sofa is +Y. The meshes' origin is where the back cushion meets the seat, centred on
# the cushion, and the lean is already in the shape (simulated against a back tilted 15 degrees, like this sofa's).
SEAT_Z, BACK_AT_SEAT_Y, SINK = 46.0, -6.0, 1.5
SPOTS = [  # (x, mesh, colour index, turn deg, forward cm)
    (-63.0, "cushion_lean_50", 0, 5.0, 0.0),
    (-30.0, "cushion_slump_45", 1, -9.0, 2.0),
    (63.0, "cushion_lean_50", 0, -6.0, 0.0),
]


def place_cushions(world, sofa, colours, cushions, idx):
    tf = sofa.get_actor_transform()
    n = 0
    for x, mname, ci, turn, fwd in SPOTS:
        mesh = unreal.load_asset(f"{DEST}/Meshes/{mname}")
        loc = ml.transform_location(tf, unreal.Vector(x, BACK_AT_SEAT_Y + fwd, SEAT_Z - SINK))
        rot = ml.compose_rotators(unreal.Rotator(0.0, 0.0, turn), sofa.get_actor_rotation())
        a = actors.spawn_actor_from_object(mesh, loc, rot)
        a.set_actor_label(f"{CUSHION}{idx:02d}_{n}")
        a.set_folder_path(CUSHION_FOLDER)
        a.static_mesh_component.set_material(0, cushions[colours[ci]])
        n += 1
    return n


def main():
    world = open_level()
    for a in actors.get_all_level_actors():
        if a.get_actor_label().startswith((ART, CUSHION)):
            actors.destroy_actor(a)
    import_all()
    cushions = dress_meshes(*build_materials())
    sizes = {}
    for name in PIECES:
        b = unreal.load_asset(f"{DEST}/Meshes/{name}").get_bounding_box()
        sizes[name] = (b.max.x - b.min.x, b.max.z - b.min.z)

    rooms = []
    for a in actors.get_all_level_actors():
        lab = a.get_actor_label()
        if lab.startswith("office_") or lab in ROOM_ART:
            o, e = a.get_actor_bounds(False)
            rooms.append((o, e, lab))
    rooms.sort(key=lambda r: r[2])
    report, office_i = [], 0
    for o, e, lab in rooms:
        if lab in ROOM_ART:
            picks, count = ROOM_ART[lab]
        else:
            picks = OFFICE_ART[office_i % len(OFFICE_ART):] + OFFICE_ART[:office_i % len(OFFICE_ART)]
            count = 1
            office_i += 1
        got = hang(world, (o, e, lab), o, picks, count, sizes)
        report.append(f"{lab}: {', '.join(got) if got else 'no clear wall'}")

    sofas = sorted([a for a in actors.get_all_level_actors() if a.get_actor_label().endswith("kt.furn.sofa.lounge")],
                   key=lambda a: a.get_actor_label())
    n = 0
    for i, sofa in enumerate(sofas):
        n += place_cushions(world, sofa, SOFA_COLOURS[i % len(SOFA_COLOURS)], cushions, i)
    save_all()
    unreal.log("floor1_art: " + " | ".join(report) + f" | {n} cushions on {len(sofas)} sofas")


main()
