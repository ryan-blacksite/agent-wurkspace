"""Job out_bay_reskin: photoreal glass on the old waterfront skyline towers (bay_b<digits>_*).

Ryan: "there's still a lot of work to be done ... details are good in some places and absolute dog shit in other
places. All you gotta do is look around."  (Outdoor quality pass, Dec 9; whites, greys, black metal and glass.)

The old towers (tower_city_bay.py) use M_Bay_Facade instances: stretched repeating window textures, lit windows
that read as flat tan squares in daylight, smeared glass on round parts, and brick / salmon masonry boxes.
This script only changes MATERIALS on those actors. It spawns nothing, moves nothing, edits no old material asset.

What it does
- Finds every actor labelled bay_b<digits>_* in any Bay folder except Bay/City (city_grid removes that one).
- Glass / facade slots get job 12's world-aligned curtain wall instance /Game/Bay/SkylineDetail/MI_Sky_<Style>_<Flat|Round>.
  Style is picked per building number from a hash: Silver 35%, BlueGrey 25%, Dark 20%, Bronze 20%. All parts of one
  building (also its twin tower / sub parts, number mod 1000) share the style. Cylinders use _Round.
- Brick / warm grid slots -> MI_Sky_Spandrel_Flat/_Round; stone / concrete / roof / cap / tank / copper slots ->
  MI_Reskx_PanelWhite / MI_Reskx_PanelGrey / MI_Reskx_RoofGrey (made here, folder /Game/Bay/ReskinDetail, parent
  M_Reskx_Panel). Cones and spheres are not supported by the curtain wall mapping, so they get a plain panel.
  Black trim, steel and the helipad paint are already neutral and are kept.
- Every original (actor label, component, slot, old material path) is saved in out_bay_reskin_restore.json (first run
  wins). To revert, run with the environment variable OUT_BAY_RESKIN_REVERT=1.
- Log: out_bay_reskin.txt next to this script. Saves nothing.

Needs job 12 (out_skyline_glass) run first so the MI_Sky_* instances exist.
Run:  py "Scripts/out_bay_reskin.py"
"""
import json
import os
import re
import traceback

import unreal

PREFIX = "reskx_"
FOLDER = "Bay/ReskinDetail"
OUT = "/Game/Bay/ReskinDetail"
SKY = "/Game/Bay/SkylineDetail"
HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(HERE, "out_bay_reskin.txt")
RESTORE = os.path.join(HERE, "out_bay_reskin_restore.json")
RX = re.compile(r"^bay_b(\d+)_")
L = []

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()

STYLES = [("Silver", 35), ("BlueGrey", 25), ("Dark", 20), ("Bronze", 20)]

# old material asset name (lower case, MI_Bay_ prefix removed) -> role
GLASS = {"glassblue", "glassgreen", "glassbronze", "glassgray", "darkglass", "glassnavy", "glassteal", "glasssilver",
         "glassrose", "glasssteel", "ribbonwhite", "ribbonblue", "ribbondark", "gridstone", "gridgray"}
SPAND = {"brick", "gridwarm", "gridcream", "gridred"}
WHITE = {"stone", "stonewhite", "concretewhite"}
GREY = {"concrete", "brickgray", "roofplant", "copperroof", "housec"}
KEEP = {"trim", "steel", "heliPad".lower(), "boatwhite"}


def role_of(path):
    n = path.rsplit("/", 1)[-1].rsplit(".", 1)[0].lower()
    for pre in ("mi_bay_", "m_bay_"):
        if n.startswith(pre):
            n = n[len(pre):]
    if n in GLASS:
        return "glass"
    if n in SPAND:
        return "spandrel"
    if n in WHITE:
        return "white"
    if n in GREY:
        return "grey"
    if n in KEEP:
        return "keep"
    return None


def style_of(num):
    h = ((num % 1000) * 2654435761) & 0xFFFFFFFF
    h = (h ^ (h >> 15)) % 100
    acc = 0
    for name, pct in STYLES:
        acc += pct
        if h < acc:
            return name
    return STYLES[-1][0]


def vparam(m, name, rgb, x, y):
    e = mel.create_material_expression(m, unreal.MaterialExpressionVectorParameter, x, y)
    e.set_editor_property("parameter_name", name)
    e.set_editor_property("default_value", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    return e


def sparam(m, name, v, x, y):
    e = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, x, y)
    e.set_editor_property("parameter_name", name)
    e.set_editor_property("default_value", float(v))
    return e


def build_panel_materials():
    unreal.EditorAssetLibrary.make_directory(OUT)
    mp = f"{OUT}/M_Reskx_Panel"
    m = unreal.load_asset(mp) or tools.create_asset("M_Reskx_Panel", OUT, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    mel.connect_material_property(vparam(m, "Tint", (0.5, 0.5, 0.5), -500, 0), "", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(sparam(m, "Rough", 0.5, -500, 150), "", unreal.MaterialProperty.MP_ROUGHNESS)
    mel.connect_material_property(sparam(m, "Metal", 0.0, -500, 250), "", unreal.MaterialProperty.MP_METALLIC)
    mel.recompile_material(m)
    out = {}
    for name, rgb, rough, metal in (("MI_Reskx_PanelWhite", (0.52, 0.52, 0.50), 0.45, 0.0),
                                    ("MI_Reskx_PanelGrey", (0.17, 0.175, 0.18), 0.5, 0.15),
                                    ("MI_Reskx_RoofGrey", (0.14, 0.145, 0.15), 0.85, 0.0)):
        mi = unreal.load_asset(f"{OUT}/{name}") or tools.create_asset(name, OUT, unreal.MaterialInstanceConstant,
                                                                      unreal.MaterialInstanceConstantFactoryNew())
        mi.set_editor_property("parent", m)
        mel.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
        mel.set_material_instance_scalar_parameter_value(mi, "Rough", rough)
        mel.set_material_instance_scalar_parameter_value(mi, "Metal", metal)
        mel.update_material_instance(mi)
        out[name] = mi
    return out


def comps_of(a):
    try:
        return list(a.get_components_by_class(unreal.StaticMeshComponent))
    except Exception:  # noqa: BLE001
        c = getattr(a, "static_mesh_component", None)
        return [c] if c else []


def slot_count(c):
    n = 0
    try:
        n = c.get_num_materials()
    except Exception:  # noqa: BLE001
        pass
    if not n:
        try:
            n = len(c.static_mesh.static_materials)
        except Exception:  # noqa: BLE001
            n = 0
    return n


def revert():
    data = json.load(open(RESTORE))
    by = {a.get_actor_label(): a for a in ea.get_all_level_actors()}
    n = 0
    for e in data["entries"]:
        a = by.get(e["actor"])
        if not a:
            continue
        for c in comps_of(a):
            if c.get_name() == e["comp"]:
                old = unreal.load_asset(e["material"]) if e["material"] else None
                c.set_material(e["slot"], old)
                n += 1
    L.append(f"reverted {n} slots")


def main():
    if os.environ.get("OUT_BAY_RESKIN_REVERT") == "1":
        revert()
        return
    gone = 0
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(PREFIX):
            ea.destroy_actor(a)
            gone += 1
    L.append(f"destroyed {gone} old {PREFIX} actors")

    sky = {}
    for st in ("BlueGrey", "Silver", "Bronze", "Dark", "Spandrel"):
        for sh in ("Flat", "Round"):
            mi = unreal.load_asset(f"{SKY}/MI_Sky_{st}_{sh}")
            if not mi:
                raise RuntimeError(f"missing {SKY}/MI_Sky_{st}_{sh}: run out_skyline_glass.py first")
            sky[(st, sh)] = mi
    panels = build_panel_materials()
    L.append(f"panel materials: {sorted(panels)}")

    targets = []
    folders = {}
    for a in ea.get_all_level_actors():
        m = RX.match(a.get_actor_label())
        if not m:
            continue
        fp = str(a.get_folder_path())
        if fp == "Bay/City" or fp.startswith("Bay/City/"):
            continue
        targets.append((a, int(m.group(1))))
        folders[fp] = folders.get(fp, 0) + 1
    L.append(f"matching actors: {len(targets)}; by folder: {folders}")

    rest = {"entries": []}
    if os.path.exists(RESTORE):
        rest = json.load(open(RESTORE))
    known = {(e["actor"], e["comp"], e["slot"]) for e in rest["entries"]}

    per_style, per_folder, per_role, unknown, round_log, in_use = {}, {}, {}, {}, [], {}
    changed = 0
    for a, num in targets:
        label = a.get_actor_label()
        fp = str(a.get_folder_path())
        style = style_of(num)
        for c in comps_of(a):
            mesh = c.static_mesh
            mname = mesh.get_name() if mesh else ""
            low = mname.lower()
            rnd = "cylinder" in low
            if not mesh:
                continue
            if "cone" in low or "sphere" in low:
                shape = "plain"
            elif rnd:
                shape = "Round"
            elif "cube" in low:
                shape = "Flat"
            else:
                try:
                    e = mesh.get_bounds().box_extent
                    shape = "Round" if abs(e.x - e.y) < 0.03 * max(e.x, e.y) and e.z > e.x * 1.2 else "Flat"
                except Exception:  # noqa: BLE001
                    shape = "Flat"
                round_log.append(f"{label}: mesh {mname} treated as {shape} by bounds")
            if rnd and len(round_log) < 40:
                round_log.append(f"{label}: {mname} -> Round (mesh name)")
            for i in range(slot_count(c)):
                old = c.get_material(i)
                op = old.get_path_name() if old else ""
                in_use[op] = in_use.get(op, 0) + 1
                if op.startswith(SKY) or op.startswith(OUT):
                    continue            # already reskinned on an earlier run (original is in the restore file)
                key = (label, c.get_name(), i)
                if key not in known:
                    rest["entries"].append({"actor": label, "comp": c.get_name(), "slot": i, "material": op})
                    known.add(key)
                role = role_of(op) if op else None
                if role is None:
                    unknown[op or "<empty>"] = unknown.get(op or "<empty>", 0) + 1
                    continue
                if role == "keep":
                    continue
                if role == "glass":
                    new = panels["MI_Reskx_PanelGrey"] if shape == "plain" else sky[(style, shape)]
                    tag = style
                elif role == "spandrel":
                    new = panels["MI_Reskx_PanelWhite"] if shape == "plain" else sky[("Spandrel", shape)]
                    tag = "Spandrel"
                elif role == "white":
                    new = panels["MI_Reskx_PanelWhite"]
                    tag = "PanelWhite"
                else:
                    new = panels["MI_Reskx_RoofGrey" if old and "roof" in op.lower() or "copper" in op.lower() else "MI_Reskx_PanelGrey"]
                    tag = "PanelGrey/RoofGrey"
                c.set_material(i, new)
                changed += 1
                per_style[tag] = per_style.get(tag, 0) + 1
                per_folder[fp] = per_folder.get(fp, 0) + 1
                per_role[role] = per_role.get(role, 0) + 1
    json.dump(rest, open(RESTORE, "w"), indent=1)
    L.append(f"slots changed: {changed}; restore entries: {len(rest['entries'])}")
    L.append(f"per style/material: {per_style}")
    L.append(f"per folder: {per_folder}")
    L.append(f"per role: {per_role}")
    L.append("old materials in use (slot count): " + json.dumps(in_use, indent=1))
    L.append(f"unclassified slots (left as they were): {unknown}")
    L.extend(round_log[:40])


try:
    main()
except Exception:  # noqa: BLE001
    L.append("ERROR\n" + traceback.format_exc())
with open(LOG, "w") as f:
    f.write("\n".join(L) + "\n")
unreal.log("out_bay_reskin: " + (L[-1] if L else ""))
