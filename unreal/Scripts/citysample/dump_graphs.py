"""Writes Epic's City Sample graphs out as text so their inputs, settings and style names can be read. Changes nothing.
Output: C:/EpicSamples/out/graphs/*.t3d and params.txt"""
import os
import traceback

import unreal

OUT = "C:/EpicSamples/out/graphs"
os.makedirs(OUT, exist_ok=True)
reg = unreal.AssetRegistryHelpers.get_asset_registry()
reg.scan_paths_synchronous(["/CitySamplePCG"], True)
with open(OUT + "/params.txt", "w", encoding="utf-8") as f:
    for d in reg.get_assets_by_path("/CitySamplePCG", True):
        cls = str(d.asset_class_path.asset_name)
        path = str(d.package_name)
        if cls not in ("PCGGraph", "PCGGraphInstance", "DataTable", "PCGDataAsset"):
            continue
        if not any(k in path for k in ("/Levels/PCG/", "/Examples/", "/Primitives/Buildings", "/Primitives/City", "/Primitives/Road", "/Primitives/Lot")):
            f.write("SKIP %s %s\n" % (cls, path))
            continue
        try:
            t = unreal.AssetExportTask()
            t.object = d.get_asset()
            t.filename = OUT + "/" + path.strip("/").replace("/", "__") + ".t3d"
            t.automated = True
            t.prompt = False
            t.replace_identical = True
            t.exporter = unreal.ObjectExporterT3D()
            ok = unreal.Exporter.run_asset_export_task(t)
            f.write("%s %s %s\n" % ("OK" if ok else "FAIL", cls, path))
        except Exception:
            f.write("ERR %s %s\n%s\n" % (cls, path, traceback.format_exc()[-400:]))
    f.write("END\n")
