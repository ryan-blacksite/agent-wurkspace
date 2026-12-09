"""Floor 10 (level Floor1): the CEO hearth marble and Eli's marble slab (2026-12-09).

Ryan said go on: "fix the hearth marble in the CEO office (lit so bright its veins barely show) and give Eli's office
marble the same vein fix you did in the CEO office."
- Eli: floor1_eli_builtin.py had the same wiring mistake as the CEO marbles (the noise pin is "World Position", not
  "Position"), so M_Eli_Marble never got its diagonal. The helper is fixed there and this rebuilds the material with
  that script's own marble().
- Hearth: M_CEO_MarbleGrey is so pale that the hearth blew out to white under the fire light and the wall washer.
  The hearth gets its own stone, M_CEO_HearthMarble (floor1_ceo_office.py hearth_marble()): mid grey, dark veins.
  M_CEO_MarbleGrey itself is unchanged (Taylor's office uses it). The lights are unchanged.
Run:  py "Scripts/floor1_marble_hearth_eli.py"
Saves only the two materials and the CEO-office actors whose stone slot it changes. Safe to run again.
"""
import os

import unreal

_here = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "Scripts")
out, saved = [], []


def _load(name, stop):
    src = open(os.path.join(_here, name), encoding="utf-8-sig").read()
    ns = {}
    exec(compile(src[:src.index(stop)], name, "exec"), ns)
    return ns


def run():
    eli = _load("floor1_eli_builtin.py", "# ------------------------------------------------------------------ meshes")
    saved.append(eli["marble"]().get_path_name())
    out.append("M_Eli_Marble ok")

    ceo = _load("floor1_ceo_office.py", "def walnut_dark():")
    stone = ceo["hearth_marble"]()
    saved.append(stone.get_path_name())

    # the hearth: CEO-office pieces (ceoo_*) in the west built-in that carry the pale grey marble
    ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    pkgs = []
    for a in ea.get_all_level_actors():
        label = a.get_actor_label()
        if not label.startswith("ceoo_") or not isinstance(a, unreal.StaticMeshActor):
            continue
        c = a.static_mesh_component
        hit = [i for i, m in enumerate(c.get_materials()) if m and m.get_name() in ("M_CEO_MarbleGrey", "M_CEO_HearthMarble")]
        if not hit:
            continue
        a.modify()
        for i in hit:
            c.set_material(i, stone)
        pkgs.append(a.get_package())
        loc = a.get_actor_location()
        out.append(f"{label} ({loc.x:.0f},{loc.y:.0f},{loc.z:.0f}) slots {hit}")
    if not pkgs:
        raise RuntimeError("hearth: no ceoo_ actor carries M_CEO_MarbleGrey")
    ok = unreal.EditorLoadingAndSavingUtils.save_packages(pkgs, False)
    out.append(f"saved actors ok={ok}")
    saved.extend(p.get_name() for p in pkgs)


try:
    run()
except Exception:
    import traceback
    out.append(traceback.format_exc())
unreal.log("MCPMARBLEFIX " + " | ".join(out))
open(unreal.Paths.project_saved_dir() + "marble_hearth_eli.txt", "w").write(" | ".join(out) + "\n" + "\n".join(saved) + "\nDONE\n")
