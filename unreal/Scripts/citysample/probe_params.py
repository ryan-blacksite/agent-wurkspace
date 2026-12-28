"""Checks which ways of pointing Epic's graphs at our own actors work from Python. Changes nothing on disk.
Output: Saved/citysample/probe.txt"""
import os
import traceback

import unreal

out = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()), "citysample", "probe.txt")
f = open(out, "w", encoding="utf-8")


def p(*a):
    f.write(" ".join(str(x) for x in a) + "\n")
    f.flush()


try:
    for c in ("PCGGraphParametersHelpers", "PCGGraph", "PCGGraphInstance", "PCGSubgraphSettings", "PCGNode", "PCGGraphInterface", "PCGVolume", "PCGComponent"):
        k = getattr(unreal, c, None)
        p("##", c, [n for n in dir(k) if not n.startswith("_")] if k else None)
    p((unreal.PCGGraphParametersHelpers.set_soft_object_parameter.__doc__ or "")[:600])
    g = unreal.load_asset("/CitySamplePCG/Levels/PCG/PCG_3_1_4_Lots")
    for prop in ("nodes", "user_parameters"):
        try:
            p(prop, str(g.get_editor_property(prop))[:300])
        except Exception as x:
            p(prop, "ERR", x)
    for n in g.get_editor_property("nodes"):
        t = str(n.get_editor_property("node_title"))
        if t in ("Get Roads", "Get Districts", "Get Landmark", "Get Highway", "Get City Shape"):
            s = n.get_settings()
            p(t, s.get_class().get_name())
            for prop in ("subgraph_instance", "subgraph_override"):
                try:
                    i = s.get_editor_property(prop)
                    p("  ", prop, i, i.get_class().get_name() if i else None)
                    for q in ("parameters_overrides", "graph"):
                        try:
                            v = i.get_editor_property(q)
                            p("    ", q, v.export_text()[:500] if hasattr(v, "export_text") else v)
                        except Exception as x:
                            p("    ", q, "ERR", x)
                except Exception as x:
                    p("  ", prop, "ERR", x)
except Exception:
    p(traceback.format_exc())
p("END")
f.close()
