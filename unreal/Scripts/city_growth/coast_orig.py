import os
import unreal, json, traceback
G = os.environ.get("GRADE_DIR") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Saved", "Grade") + "/"
out = []
try:
    unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(["/Game/GradeTmp"], True)
    sm = unreal.EditorAssetLibrary.load_asset("/Game/GradeTmp/SM_Bay_CoastTerrain")
    md = sm.get_static_mesh_description(0)
    n = md.get_vertex_count()
    pos = []
    for i in range(n):
        p = md.get_vertex_position(unreal.VertexID(i))
        pos.append((p.x, p.y, p.z))
    cur = unreal.EditorAssetLibrary.load_asset("/Game/Bay/Meshes/SM_Bay_CoastTerrain").get_static_mesh_description(0)
    out.append("orig verts %d tris %d; current verts %d tris %d" % (n, md.get_triangle_count(), cur.get_vertex_count(), cur.get_triangle_count()))
    same_xy = all(abs(cur.get_vertex_position(unreal.VertexID(i)).x - pos[i][0]) < 0.01 and abs(cur.get_vertex_position(unreal.VertexID(i)).y - pos[i][1]) < 0.01 for i in range(0, n, 97))
    out.append("same vertex order (xy match on a sample): %s" % same_xy)
    json.dump(pos, open(G + "coast_orig_verts.json", "w"))
except Exception:
    out.append(traceback.format_exc())
open(G + "coast_orig.txt", "w").write("\n".join(out))
