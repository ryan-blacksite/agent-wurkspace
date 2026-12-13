import os
"""coast_grade: after the job 21 landscape grade, sink the coast mesh (SM_Bay_CoastTerrain, the static-mesh hills skin
from tower_city_bay.py) 2 m under the new ground wherever the ground was graded (coastmask.bin, the graded cells + 30 m),
so the graded landscape is what shows. Same rebuild method as city_ocean.py (fresh description, planar UVs, one slot).
Vertices outside the mask are untouched. Guarded by the metadata tag grade21_cut. Log: coast_grade2.txt.
Restore: the asset backup SM_Bay_CoastTerrain.backup.uasset next to this script (or git)."""
import unreal, array, math, sys, traceback
G = os.environ.get("GRADE_DIR") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Saved", "Grade") + "/"
COAST = "/Game/Bay/Meshes/SM_Bay_CoastTerrain"
TAG = "grade21_cut"
N, X0, STEP = 2017, -100800.0, 100.0
out = []
try:
    H = array.array("H"); H.frombytes(open(G + "heights.bin", "rb").read())
    MK = open(G + "coastmask.bin", "rb").read()
    def zat(x, y):
        fx, fy = (x - X0) / STEP, (y - X0) / STEP
        i, j = int(math.floor(fx)), int(math.floor(fy))
        if i < 0 or j < 0 or i >= N - 1 or j >= N - 1:
            return None
        if not (MK[j * N + i] or MK[j * N + i + 1] or MK[(j + 1) * N + i] or MK[(j + 1) * N + i + 1]):
            return None
        tx, ty = fx - i, fy - j
        h = (H[j * N + i] * (1 - tx) * (1 - ty) + H[j * N + i + 1] * tx * (1 - ty) + H[(j + 1) * N + i] * (1 - tx) * ty
             + H[(j + 1) * N + i + 1] * tx * ty)
        return -3700.0 + (h - 32768.0) / 128.0 * 100.0
    import json
    NEWZ = json.load(open(G + "coast_newz.json"))
    sm = unreal.EditorAssetLibrary.load_asset(COAST)
    acts = [a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
            if a.get_class().get_name() == "StaticMeshActor" and a.static_mesh_component.static_mesh == sm]
    for a in acts:
        t = a.get_actor_transform()
        out.append("coast actor %s at %s rot %s scale %s" % (a.get_actor_label(), t.translation, t.rotation.rotator(), t.scale3d))
    assert len(acts) == 1, "expected one coast actor"
    t = acts[0].get_actor_transform()
    r = t.rotation.rotator()
    assert abs(r.roll) < 0.01 and abs(r.pitch) < 0.01 and abs(r.yaw) < 0.01, "coast actor is rotated"
    T, S = t.translation, t.scale3d
    if unreal.EditorAssetLibrary.get_metadata_tag(sm, TAG) == "1" and "again" not in sys.argv:
        out.append("already done (tag %s); pass 'again' to redo" % TAG)
    else:
        md = unreal.EditorAssetLibrary.load_asset("/Game/GradeTmp/SM_Bay_CoastTerrain").get_static_mesh_description(0)   # the original
        n = md.get_vertex_count(); changed = 0; maxdrop = 0.0
        d = unreal.StaticMesh.create_static_mesh_description(sm)
        d.reserve_new_vertices(n); d.reserve_new_vertex_instances(md.get_vertex_instance_count())
        d.reserve_new_triangles(md.get_triangle_count())
        vmap = {}
        for i in range(n):
            p = md.get_vertex_position(unreal.VertexID(i))
            wx, wy, wz = T.x + p.x * S.x, T.y + p.y * S.y, T.z + p.z * S.z
            zn = p.z
            zn = NEWZ[i]                       # from coast_newz.json (computed from the ORIGINAL vertices, offline)
            if zn < p.z - 1:
                changed += 1
                maxdrop = max(maxdrop, p.z - zn)
            vmap[i] = d.create_vertex()
            d.set_vertex_position(vmap[i], unreal.Vector(p.x, p.y, zn))
        imap = {}
        for k in range(md.get_vertex_instance_count()):
            iid = unreal.VertexInstanceID(k)
            v = md.get_vertex_instance_vertex(iid)
            ni = d.create_vertex_instance(vmap[v.id_value])
            pv = d.get_vertex_position(vmap[v.id_value])
            d.set_vertex_instance_uv(ni, unreal.Vector2D(pv.x / 10000.0, pv.y / 10000.0), 0)
            imap[k] = ni
        pg = d.create_polygon_group()
        d.set_polygon_group_material_slot_name(pg, "coast")
        for tr in range(md.get_triangle_count()):
            tri = md.get_triangle_vertex_instances(unreal.TriangleID(tr))
            d.create_triangle(pg, [imap[x.id_value] for x in tri])
        sm.build_from_static_mesh_descriptions([d], False, False)
        _gc = d.get_polygon_group_count() if hasattr(d, "get_polygon_group_count") else 0
        for _ in range(max(sm.get_num_sections(0), _gc) - len(sm.static_materials)):
            sm.add_material(unreal.load_asset("/Engine/EngineMaterials/DefaultMaterial"))
        unreal.EditorAssetLibrary.set_metadata_tag(sm, TAG, "1")
        out.append("vertices %d, sunk %d (max drop %.0f cm); saved %s" % (n, changed, maxdrop * S.z, unreal.EditorAssetLibrary.save_loaded_asset(sm, False)))
except Exception:
    out.append("ERROR " + traceback.format_exc())
open(G + "coast_grade2.txt", "w").write("\n".join(str(x) for x in out) + "\n")
