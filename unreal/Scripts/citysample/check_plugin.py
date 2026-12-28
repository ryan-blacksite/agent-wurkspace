"""Read-only: in our project, loads the City Sample PCG graphs and walks everything they depend on, listing packages that
are missing. Also dumps each graph's nodes/parameters it can read. Output: Saved/citysample/plugin.json."""
import collections
import json
import os
import traceback

import unreal

OUT = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()), "citysample")
WANT = ["PCG_3_1_1_Districts", "PCG_3_1_2_Roads", "PCG_3_1_4_Lots", "PCG_3_2_1_Ground", "PCG_3_2_2_LeftOverLots",
        "PCG_3_3_1_Buildings", "PCG_3_3_2_Rooftops", "PCG_2_1_MainTower_Footprint"]
try:
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    ar.search_all_assets(True)
    here = ar.get_assets_by_path("/CitySamplePCG", True)
    by = collections.defaultdict(list)
    for d in here:
        by[str(d.asset_name)].append(str(d.package_name))
    out = dict(plugin_assets=len(here), graphs={}, missing={}, building_related=[p for v in by.values() for p in v if "Primitives" in p or "DataAssets" in p or "/Examples/" in p])
    opt = unreal.AssetRegistryDependencyOptions(include_soft_package_references=True, include_hard_package_references=True,
                                                include_searchable_names=False, include_soft_management_references=False, include_hard_management_references=False)
    seen, todo, need = set(), [], collections.defaultdict(set)
    for w in WANT:
        for p in by.get(w, []):
            g = unreal.load_asset(p)
            info = dict(path=p, cls=g.get_class().get_name(), nodes=[], desc="")
            for n in (g.get_editor_property("nodes") if g and g.get_class().get_name() == "PCGGraph" else []):
                s = n.get_settings()
                info["nodes"].append([str(n.get_editor_property("node_title")), s.get_class().get_name() if s else None, n.get_name()])
            out["graphs"][w] = info
            todo.append(p)
    exist = {}
    while todo:
        p = todo.pop()
        if p in seen:
            continue
        seen.add(p)
        for d in ar.get_dependencies(p, opt) or []:
            d = str(d)
            if d.startswith("/Script") or d.startswith("/Engine"):
                continue
            if d not in exist:
                exist[d] = unreal.EditorAssetLibrary.does_asset_exist(d) or bool(ar.get_assets_by_package_name(d))
            if exist[d]:
                todo.append(d)
            else:
                need[d].add(p)
    out["walked"] = len(seen)
    out["missing"] = {k: sorted(v)[:3] for k, v in need.items()}
    json.dump(out, open(OUT + "/plugin.json", "w"), indent=1)
    msg = "ok"
except Exception:
    msg = traceback.format_exc()
open(OUT + "/plugin.done", "w").write(msg)
if os.environ.get("CITYSAMPLE_QUIT") == "1":
    unreal.SystemLibrary.quit_editor()
