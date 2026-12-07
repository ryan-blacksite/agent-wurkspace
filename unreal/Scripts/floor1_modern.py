"""Floor 1, modern minimalist pass: no browns, and no made-up toy decor.

Ryan's direction: high-end modern minimalist, whites and light greys with charcoal, matte black, dark stone,
glass and brushed metal. No browns or warm wood. Decor should be generic real-looking things, not custom-built
props.

Run in the Unreal editor on the PC, after dress_offices.py (it re-places the furniture, which undoes this):
    py "C:/Projects/wurkit/bridget/agent-wurkspace/unreal/Scripts/floor1_modern.py"

What it does, and it is safe to run again:
- Builds /Game/Materials/Modern/M_Recolor: it keeps a piece's own baked textures (grain, stitching, normals) and
  regrades the colour to a neutral grey at a set brightness. "Warm only" changes just the browns, tans and brass, so
  plants stay green.
- Gives each placed furniture piece a recoloured copy of its material (MI_<piece>_Modern), set per piece below.
- Sets the room lights to neutral 4300 K (they were warm 3200 K, which turned white walls beige) and the
  post-process white balance to neutral.
- Evens out pieces whose baked wood is a patchwork (desks, guest chairs, side tables), which read as a checker once
  grey.
- Decor keeps real, natural colour (Ryan, 2026-12-07: the first pass read as a black-and-white scene). The rug and
  the Megascans ceramics keep their own colours, plants stay green, and on the bookcases only the walnut carcass is
  regraded (a UV mask) so the book spines keep theirs. The rugs, which sat under the floor slabs, are set on top. floor1_books.py swaps the toy book blocks for scanned books.
- Deletes the made-up personal decor pieces (toy-like props from the decor briefs). Real-looking generic pieces
  (plants, the wall clock) stay.
"""
import unreal

LEVEL = "/Game/Maps/Floor1"
DEST = "/Game/Materials/Modern"
MASTER = DEST + "/M_Recolor"
MR_DEFAULT = ("/Game/FurnitureHQ/kt_furn_desk_standard/kt_furn_desk_standard/Textures/"
              "kt_furn_desk_standard_Metallic-kt_furn_desk_standard_Roughness")

# piece: (amount, brightness, warm only)
RECOLOR = {
    "kt.furn.desk.standard": (1.0, 0.42, 0.0),    # walnut -> ebonised, grain kept
    "kt.furn.chair.guest": (1.0, 0.55, 0.0),      # walnut and blue -> charcoal frame and fabric
    "kt.furn.sofa.lounge": (1.0, 0.30, 0.0),      # tan leather -> black leather
    "kt.furn.shelf.builtin": (1.0, 0.75, 0.0),    # walnut carcass -> charcoal; the book spines keep their colour (MASK)
    "kt.furn.table.side": (1.0, 0.45, 0.0),       # walnut top -> black
    "kt.furn.drawers.filing": (1.0, 0.8, 1.0),    # wood top -> grey
    "kt.furn.planter.floor": (1.0, 0.35, 1.0),    # terracotta -> charcoal, plant stays green
    "kt.decor.plant.small": (1.0, 0.6, 1.0),      # walnut soil cap -> grey
    "kt.furn.lamp.desk": (1.0, 1.1, 1.0),         # brass -> brushed steel
    "kt.furn.lamp.floor": (1.0, 1.1, 1.0),
    "kt.decor.clock.wall": (1.0, 1.0, 1.0),
}
# Pieces whose baked wood is a patchwork (reads as a checker in grey): even tone at this brightness instead.
FLATTEN = {
    "kt.furn.desk.standard": 0.08,   # even matte charcoal top
    "kt.furn.chair.guest": 0.12,
    "kt.furn.table.side": 0.08,
}
# Regrade only this UV rectangle (u_min, v_min, u_max, v_max) of a piece's texture. The bookcase atlas keeps its
# walnut carcass in the bottom-left block; the rest is book spines, which keep their own colour.
MASK = {
    "kt.furn.shelf.builtin": (0.0, 0.69, 0.28, 1.0),
}
# Decor that keeps its own, natural colour (Ryan, 2026-12-07: architecture and furniture neutral, decor in colour).
# If an earlier run regraded one of these, its own material goes back on.
NATURAL = ("kt.furn.rug.office", "kt.decor.shelf.books")
# Megascans ceramics placed by floor1_props.py keep their natural glaze: undo the old greying pass.
CERAMICS = (
    "/Game/Fab/Megascans/3D/Ceramic_Bowl_tmrlegrhw/Medium/tmrlegrhw_tier_2/Materials/MI_tmrlegrhw",
    "/Game/Fab/Megascans/3D/Ceramic_Flower_Pot_uirgdihiw/Medium/uirgdihiw_tier_2/Materials/MI_uirgdihiw",
)
# Made-up personal props and blank placeholders. Everything "kt.decor.<agent>.*" goes, plus these.
REMOVE_GENERIC = ("kt.decor.trophy", "kt.decor.globe", "kt.decor.frame.wall")
KEEP = ("kt.decor.plant.small", "kt.decor.shelf.books", "kt.decor.clock.wall")
# Neutral 4300 K office light instead of warm 3200 K tungsten, which turned white walls beige, and a white balance
# that reads it as white.
LIGHT_K = 4300.0
WHITE_BALANCE_K = 5200.0

actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
assets = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary


def open_level():
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if not world or world.get_path_name().split(".")[0] != LEVEL:
        levels.load_level(LEVEL)


def save_all():
    # Floor1 keeps one file per actor, so save every dirty package, not just the level.
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)


tools = unreal.AssetToolsHelpers.get_asset_tools()

GRADE = """
float lum = dot(C, float3(0.2126, 0.7152, 0.0722));
float warm = saturate((C.r - C.b) * 5.0) * saturate(1.0 - (C.g - C.r) * 60.0);
// Optional UV rectangle: regrade only inside it (for atlases that mix furniture wood with decor).
float2 uv = frac(UV);
float inside = step(UMin, uv.x) * step(uv.x, UMax) * step(VMin, uv.y) * step(uv.y, VMax);
float m = Amount * lerp(1.0, warm, WarmOnly) * lerp(1.0, inside, UseMask);
// Flatten: some baked textures are a patchwork of wood pieces whose grain runs different ways, which reads as a
// checker once it is grey. Replace everything but the near-black parts (metal legs, handles) with one even tone.
float body = saturate((lum - 0.03) * 30.0);
lum = lerp(lum, lerp(lum, FlatLum, body), Flatten);
return lerp(C, Tint * lum * Gain, m);
"""


def texture_param(m, name, x, y, sampler, default):
    t = mel.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, x, y)
    t.set_editor_property("parameter_name", name)
    t.set_editor_property("texture", unreal.load_asset(default))
    t.set_editor_property("sampler_type", sampler)
    return t


def scalar(m, name, value, x, y):
    s = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, x, y)
    s.set_editor_property("parameter_name", name)
    s.set_editor_property("default_value", value)
    return s


def build_master():
    if assets.does_asset_exist(MASTER):
        assets.delete_asset(MASTER)
    m = tools.create_asset("M_Recolor", DEST, unreal.Material, unreal.MaterialFactoryNew())
    st = unreal.MaterialSamplerType
    base = texture_param(m, "BaseColorTexture", -1200, -200, st.SAMPLERTYPE_COLOR, "/Engine/EngineResources/WhiteSquareTexture")
    norm = texture_param(m, "NormalTexture", -1200, 150, st.SAMPLERTYPE_NORMAL, "/Engine/EngineMaterials/DefaultNormal")
    # The default must be a linear (non-sRGB) texture like the pieces' own metallic-roughness maps, or the material
    # fails to compile and every piece silently falls back to the engine's grey checker material.
    mr = texture_param(m, "MetallicRoughnessTexture", -1200, 450, st.SAMPLERTYPE_LINEAR_COLOR, MR_DEFAULT)
    emi = texture_param(m, "EmissiveTexture", -1200, 750, st.SAMPLERTYPE_COLOR, "/Engine/EngineResources/Black")

    c = mel.create_material_expression(m, unreal.MaterialExpressionCustom, -700, -200)
    c.set_editor_property("code", GRADE)
    c.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    names = ["C", "Amount", "Gain", "WarmOnly", "Tint", "Flatten", "FlatLum", "UV", "UseMask", "UMin", "VMin", "UMax", "VMax"]
    ins = []
    for n in names:
        i = unreal.CustomInput()
        i.set_editor_property("input_name", n)
        ins.append(i)
    c.set_editor_property("inputs", ins)
    tint = mel.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -1000, 0)
    tint.set_editor_property("parameter_name", "Tint")
    tint.set_editor_property("default_value", unreal.LinearColor(1.0, 1.0, 1.0, 1.0))
    mel.connect_material_expressions(base, "RGB", c, "C")
    mel.connect_material_expressions(scalar(m, "Amount", 1.0, -1000, -350), "", c, "Amount")
    mel.connect_material_expressions(scalar(m, "Gain", 1.0, -1000, -270), "", c, "Gain")
    mel.connect_material_expressions(scalar(m, "WarmOnly", 0.0, -1000, -190), "", c, "WarmOnly")
    mel.connect_material_expressions(tint, "", c, "Tint")
    flatten = scalar(m, "Flatten", 0.0, -1000, -110)
    mel.connect_material_expressions(flatten, "", c, "Flatten")
    mel.connect_material_expressions(scalar(m, "FlatLum", 0.2, -1000, -30), "", c, "FlatLum")
    uv = mel.create_material_expression(m, unreal.MaterialExpressionTextureCoordinate, -1000, 50)
    mel.connect_material_expressions(uv, "", c, "UV")
    for i, (n, v) in enumerate((("UseMask", 0.0), ("UMin", 0.0), ("VMin", 0.0), ("UMax", 1.0), ("VMax", 1.0))):
        mel.connect_material_expressions(scalar(m, n, v, -1300, -400 + 80 * i), "", c, n)
    mel.connect_material_property(c, "", unreal.MaterialProperty.MP_BASE_COLOR)

    # Flatten evens out the baked normal and roughness too: their patches shade as a checker even in one colour.
    up = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -1000, 250)
    up.set_editor_property("constant", unreal.LinearColor(0.0, 0.0, 1.0, 1.0))
    nl = mel.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, -700, 150)
    mel.connect_material_expressions(norm, "RGB", nl, "A")
    mel.connect_material_expressions(up, "", nl, "B")
    mel.connect_material_expressions(flatten, "", nl, "Alpha")
    mel.connect_material_property(nl, "", unreal.MaterialProperty.MP_NORMAL)
    mel.connect_material_property(mr, "B", unreal.MaterialProperty.MP_METALLIC)    # glTF: G roughness, B metallic
    rl = mel.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, -700, 450)
    mel.connect_material_expressions(mr, "G", rl, "A")
    mel.connect_material_expressions(scalar(m, "FlatRoughness", 0.5, -1000, 550), "", rl, "B")
    mel.connect_material_expressions(flatten, "", rl, "Alpha")
    mel.connect_material_property(rl, "", unreal.MaterialProperty.MP_ROUGHNESS)
    ef = mel.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -1000, 850)
    ef.set_editor_property("parameter_name", "EmissiveFactor")
    ef.set_editor_property("default_value", unreal.LinearColor(0.0, 0.0, 0.0, 1.0))
    mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -700, 750)
    mel.connect_material_expressions(emi, "RGB", mul, "A")
    mel.connect_material_expressions(ef, "", mul, "B")
    mel.connect_material_property(mul, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    m.set_editor_property("two_sided", True)
    mel.recompile_material(m)
    assets.save_loaded_asset(m)
    return m


def piece_of(label):
    # furn_123_kt.decor.max.emblem -> kt.decor.max.emblem
    parts = label.split("_", 2)
    return parts[2] if len(parts) == 3 and label.startswith("furn_") else None


def doomed(piece):
    if piece in KEEP:
        return False
    if piece in REMOVE_GENERIC:
        return True
    bits = piece.split(".")
    return piece.startswith("kt.decor.") and len(bits) == 4   # kt.decor.<agent>.<thing>


def recolored(original, piece, master):
    name = "MI_" + piece.replace(".", "_") + "_Modern"
    path = f"{DEST}/{name}"
    if assets.does_asset_exist(path):
        assets.delete_asset(path)
    mi = tools.create_asset(name, DEST, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi, master)
    for p in original.get_editor_property("texture_parameter_values"):
        mel.set_material_instance_texture_parameter_value(mi, p.parameter_info.name, p.parameter_value)
    for p in original.get_editor_property("vector_parameter_values"):
        if str(p.parameter_info.name) == "EmissiveFactor":
            mel.set_material_instance_vector_parameter_value(mi, "EmissiveFactor", p.parameter_value)
    amount, gain, warm = RECOLOR[piece]
    flat = FLATTEN.get(piece)
    if flat is not None:
        mel.set_material_instance_scalar_parameter_value(mi, "Flatten", 1.0)
        mel.set_material_instance_scalar_parameter_value(mi, "FlatLum", flat)
    mel.set_material_instance_scalar_parameter_value(mi, "Amount", amount)
    mel.set_material_instance_scalar_parameter_value(mi, "Gain", gain)
    mel.set_material_instance_scalar_parameter_value(mi, "WarmOnly", warm)
    rect = MASK.get(piece)
    if rect is not None:
        mel.set_material_instance_scalar_parameter_value(mi, "UseMask", 1.0)
        for n, v in zip(("UMin", "VMin", "UMax", "VMax"), rect):
            mel.set_material_instance_scalar_parameter_value(mi, n, v)
    mel.update_material_instance(mi)
    assets.save_loaded_asset(mi)
    return mi


def neutral_light():
    n = 0
    for a in actors.get_all_level_actors():
        for lc in a.get_components_by_class(unreal.PointLightComponent):
            lc.set_editor_property("use_temperature", True)
            lc.set_editor_property("temperature", LIGHT_K)
            n += 1
        if isinstance(a, unreal.PostProcessVolume):
            s = a.get_editor_property("settings")
            s.set_editor_property("override_white_temp", True)
            s.set_editor_property("white_temp", WHITE_BALANCE_K)
            a.set_editor_property("settings", s)
    return n


def natural_ceramics():
    # Put Saturation and Brightness back to the Megascans defaults (an earlier pass greyed the glaze).
    for path in CERAMICS:
        if not assets.does_asset_exist(path):
            continue
        mi = unreal.load_asset(path)
        parent = mi.get_editor_property("parent")
        for n in ("Saturation", "Brightness"):
            mel.set_material_instance_scalar_parameter_value(mi, n, mel.get_material_default_scalar_parameter_value(parent, n))
        mel.update_material_instance(mi)
        assets.save_loaded_asset(mi)


def lift_rugs():
    """The rugs were placed at z 0, under the 2-3 cm room and office floor slabs, so they never showed. Set each one
    on the top of the floor slab it lies on."""
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    furniture = [a for a in actors.get_all_level_actors() if a.get_actor_label().startswith(("furn_", "prop_"))]
    n = 0
    for a in actors.get_all_level_actors():
        if not a.get_actor_label().endswith("kt.furn.rug.office"):
            continue
        p = a.get_actor_location()
        tops = []
        for dx, dy in ((0, 0), (60, 40), (-60, -40), (60, -40), (-60, 40)):
            hit = unreal.SystemLibrary.line_trace_single(
                world, unreal.Vector(p.x + dx, p.y + dy, 40.0), unreal.Vector(p.x + dx, p.y + dy, -20.0),
                unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, furniture, unreal.DrawDebugTrace.NONE, True)
            if hit:
                t = hit.to_tuple()
                if t[9] and t[9].get_actor_label().startswith(("room_", "office_")):
                    tops.append(t[4].z)
        if tops:
            a.modify()      # mark the actor's file dirty, or save_dirty_packages skips the move
            a.set_actor_location(unreal.Vector(p.x, p.y, max(tops) + 0.05), False, False)
            n += 1
    return n


def restore_natural(comp, piece):
    # Undo an earlier regrade: the piece's own material goes back on; returns its old modern copy to delete.
    comp.set_material(0, comp.static_mesh.get_material(0))
    return f"{DEST}/MI_" + piece.replace(".", "_") + "_Modern"


def main():
    open_level()
    natural_ceramics()
    lights = neutral_light()
    master = build_master()
    made, removed, regraded, stale = {}, [], 0, set()
    for a in actors.get_all_level_actors():
        piece = piece_of(a.get_actor_label())
        if not piece:
            continue
        if doomed(piece):
            removed.append(piece)
            actors.destroy_actor(a)
            continue
        if piece in NATURAL:
            stale.add(restore_natural(a.static_mesh_component, piece))
            continue
        if piece not in RECOLOR:
            continue
        comp = a.static_mesh_component
        if piece not in made:
            made[piece] = recolored(comp.static_mesh.get_material(0), piece, master)
        comp.set_material(0, made[piece])
        regraded += 1
    rugs = lift_rugs()
    save_all()
    for path in stale:
        if assets.does_asset_exist(path):
            assets.delete_asset(path)
    unreal.log(f"floor1_modern: {lights} lights at {LIGHT_K:.0f} K, regraded {regraded} pieces ({len(made)} materials), {rugs} rugs set on the floor, removed {len(removed)} decor props: "
               f"{sorted(set(removed))}")


main()
