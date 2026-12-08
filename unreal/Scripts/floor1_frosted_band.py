"""Floor 1: a frosted band on the glass between offices (Ryan, Dec 7).

Ryan: "a frost glass look that is about 4 feet tall in the middle of the glass 3 feet off the
ground. Just the walls that divide offices." So on each office-to-office glass wall, each pane is
cut into clear glass below 3 ft, a frosted band from 3 ft to 7 ft, and clear glass above:
  wall_glass_<n>_pane_<a|b>   clear, floor to 3 ft (M_Glass)
  wall_glass_<n>_frost_<a|b>  frosted, 3 ft to 7 ft (M_Glass_Frosted)
  wall_glass_<n>_upper_<a|b>  clear, 7 ft to the head (M_Glass)
Dec 7, later: Ryan added the hall-end walls of Kori's and Bridget's offices (20, 24) and the
boardroom's inside glass wall onto the front hall (16), whose open door leaf gets the band too
(wall_glass_16_frost_door / upper_door). Hallway fronts and the outside glass stay clear.
Safe to run again: walls that already have their band are skipped.
"""
import unreal

DIVIDERS = [21, 22, 23, 25, 26, 27,  # wall_glass_<n>: glass walls with an office on both sides
            20, 24,                # hall-end walls of Kori's and Bridget's offices
            16,                    # boardroom, onto the front hall (has a door)
            28, 29,                # open office | east hall, Trinity | Grady (Ryan's editor selection)
            11, 12,                # Eli's glass front (door wall and the straight run beside it)
            13,                    # Taylor's, onto the nook (door)
            0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10,   # every office's glass front onto the halls (Ryan, Dec 8: frost on every glass wall)
            17]                    # kitchen | front hall
# 14 and 15 (Taylor | Ryan) went solid on 2026-12-08: floor1_ceo_walls.py
FROST_MAT = "/Game/Materials/M_Glass_Frosted"
GLASS_MAT = "/Game/Materials/M_Glass"
CUBE = "/Engine/BasicShapes/Cube"
FT = 30.48
LOW, HIGH = 3 * FT, 7 * FT            # band from 3 ft to 7 ft off the floor (cm)

actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
assets = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
log = []


def const(mat, v, x, y):
    n = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, x, y)
    n.set_editor_property("r", v)
    return n


def frosted():
    """Soft white, blurry-looking glass: mostly opaque, rough, a little light through."""
    if assets.does_asset_exist(FROST_MAT):
        mat = assets.load_asset(FROST_MAT)
    else:
        mat = assets.duplicate_asset(GLASS_MAT, FROST_MAT)
    mel.delete_all_material_expressions(mat)
    mat.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    mat.set_editor_property("two_sided", False)
    # diffuse, non-directional lighting: reads as milky frosted film, not as a clear reflective pane
    mat.set_editor_property("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_VOLUMETRIC_NON_DIRECTIONAL)
    col = mel.create_material_expression(mat, unreal.MaterialExpressionConstant3Vector, -400, 0)
    col.set_editor_property("constant", unreal.LinearColor(0.80, 0.83, 0.83, 1.0))
    mel.connect_material_property(col, "", MP.MP_BASE_COLOR)
    mel.connect_material_property(const(mat, 0.93, -400, 200), "", MP.MP_OPACITY)
    mel.connect_material_property(const(mat, 0.8, -400, 300), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(const(mat, 0.5, -400, 400), "", MP.MP_SPECULAR)
    mel.recompile_material(mat)
    assets.save_loaded_asset(mat, False)
    return mat


def piece(src, label, mat, z0, z1):
    """A copy of pane src cut to z0..z1 (cm)."""
    p, r, s = src.get_actor_location(), src.get_actor_rotation(), src.get_actor_scale3d()
    a = actors.spawn_actor_from_object(assets.load_asset(CUBE), unreal.Vector(p.x, p.y, (z0 + z1) / 2), r)
    a.set_actor_label(label)
    a.set_actor_scale3d(unreal.Vector(s.x, s.y, (z1 - z0) / 100.0))
    a.set_folder_path(src.get_folder_path())
    c = a.static_mesh_component
    c.set_material(0, mat)
    c.set_editor_property("cast_shadow", False)
    return a


def main():
    by_label = {a.get_actor_label(): a for a in actors.get_all_level_actors()}
    frost, glass = frosted(), assets.load_asset(GLASS_MAT)
    for n in DIVIDERS:
        name = f"wall_glass_{n}_"
        # split panes (pane_a / pane_b), a door leaf, or one single pane (frost / upper)
        parts = [(h, "pane_" + h, "_" + h) for h in ("a", "b")] + [("door", "door", "_door"), ("pane", "pane", "")]
        if not any(name + src in by_label for _, src, _ in parts):
            log.append(f"{name}: MISSING")
            continue
        for half, src, sfx in parts:
            pane = by_label.get(name + src)
            if pane is None:
                continue
            if name + "frost" + sfx in by_label:
                log.append(f"{name}{half}: already banded")
                continue
            o, e = pane.get_actor_bounds(False)
            bottom, top = o.z - e.z, o.z + e.z
            piece(pane, name + "frost" + sfx, frost, LOW, HIGH)
            piece(pane, name + "upper" + sfx, glass, HIGH, top)
            # the pane itself becomes the clear strip below the band (modify() so the save picks it up)
            pane.modify()
            s = pane.get_actor_scale3d()
            p = pane.get_actor_location()
            pane.set_actor_location(unreal.Vector(p.x, p.y, (bottom + LOW) / 2), False, False)
            pane.set_actor_scale3d(unreal.Vector(s.x, s.y, (LOW - bottom) / 100.0))
            log.append(f"{name}{half}: clear {bottom:.0f}-{LOW:.0f}, frosted {LOW:.0f}-{HIGH:.0f}, clear {HIGH:.0f}-{top:.0f}")
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    log.append("saved")


try:
    main()
except Exception:
    import traceback
    log.append(traceback.format_exc())
unreal.log("MCPFROST " + " | ".join(log))
