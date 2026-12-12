"""Open a sea channel to the north-east so the open ocean shows from the tower (CEO office, floor 10).

Run in the editor:  py "Scripts/city_ocean.py" [dry]

How it works (no landscape heightmap edits):
  * SM_Bay_CoastTerrain (the hills ring, built by tower_city_bay.py coast()) has its vertices in a
    wedge centred on heading HC lowered below the water line (sea floor at ZT), with a soft falloff
    on both sides so the channel edges read as hills running down into the sea.
  * Past ~410 m the landscape lies under the coast mesh, so the landscape components that would
    now poke up through the lowered coast are hidden (bVisible off, collision kept).
    Components that hold dry ground inside 405 m (the shore strip with the houses) are never hidden.
Safe to run again: the coast cut is recorded in the mesh's metadata and is skipped once done;
hiding components is idempotent. Log: Scripts/city_ocean.txt
"""
import unreal, os, sys, math

HC, HW, HF = 40.0, 12.0, 10.0       # channel heading, half width, falloff (deg)
R0, R1 = 40000.0, 47000.0           # radial ramp (cm) from the shore strip into the channel
ZT = -4550.0                         # sea floor (water is -3750)
WATER = -3750.0
COAST = "/Game/Bay/Meshes/SM_Bay_CoastTerrain"
TAG = "city_ocean_cut"
DRY = "dry" in sys.argv
LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "city_ocean.txt")
out = []


def log(*a):
    out.append(" ".join(str(x) for x in a))


def ss(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def mask(x, y):
    d = abs(math.degrees(math.atan2(y, x)) - HC)
    return (1.0 - ss(HW, HW + HF, d)) * ss(R0, R1, math.hypot(x, y))


try:
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    acts = eas.get_all_level_actors()
    TT = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1
    sm = unreal.EditorAssetLibrary.load_asset(COAST)
    coast_actors = [a for a in acts if a.get_class().get_name() == "StaticMeshActor" and a.static_mesh_component.static_mesh == sm]
    for a in coast_actors:
        t = a.get_actor_transform()
        log("coast actor", a.get_actor_label(), t.translation, t.rotation.rotator(), t.scale3d)
    lands = [a for a in acts if a.get_class().get_name() in ("Landscape", "LandscapeStreamingProxy")]
    not_land = [a for a in acts if a not in lands]
    not_coast = [a for a in acts if a not in coast_actors]

    def trace(x, y, ignore):
        h = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, 90000), unreal.Vector(x, y, -40000), TT, True, ignore, unreal.DrawDebugTrace.NONE, True)
        return h.to_tuple()[4].z if h else None

    # 1) decide which landscape components to hide, from heights measured BEFORE the coast cut
    hide, keep_conflict = [], []
    G = 7
    for p in ([] if "rebuild" in sys.argv else lands):
        comps = p.get_components_by_class(unreal.LandscapeComponent)
        if not comps:
            continue
        po, pe = p.get_actor_bounds(False)
        side = 2.0 * pe.x / max(1, round(math.sqrt(len(comps))))
        for c in comps:
            a0 = c.get_world_location()
            half = side / 2.0
            o = unreal.Vector(a0.x + half, a0.y + half, 0)
            e = unreal.Vector(half, half, 0)
            cx, cy = o.x, o.y
            rc = math.hypot(cx, cy)
            dh = abs(math.degrees(math.atan2(cy, cx)) - HC)
            if rc + e.x * 1.5 < R0 - 2000 or dh > HW + HF + 20:
                continue
            poke = False; dry_strip = False
            for gi in range(G):
                for gj in range(G):
                    x = o.x - e.x + 2 * e.x * gi / (G - 1); y = o.y - e.y + 2 * e.y * gj / (G - 1)
                    zl = trace(x, y, not_land)
                    if zl is None:
                        continue
                    r = math.hypot(x, y)
                    if r < 40500 and zl > WATER + 10:
                        dry_strip = True
                    m = mask(x, y)
                    zc = trace(x, y, not_coast) if r >= 40500 else None
                    if zc is None:
                        zc_new = None
                    else:
                        zc_new = zc + (min(zc, ZT) - zc) * m
                    if m > 0 and zl > WATER - 50 and (zc_new is None or zl > zc_new - 30):
                        poke = True
            if poke and not dry_strip:
                hide.append(c)
            elif poke:
                keep_conflict.append(c.get_name())
    log("components to hide:", len(hide), "kept (dry shore strip):", keep_conflict)

    # 2) lower the coast mesh in the channel
    # The mesh is rebuilt from a FRESH description (positions, UVs, triangles copied in order) so the build
    # computes smooth normals again; rebuilding the description read back from the mesh keeps stale/zero normals
    # and the hills render flat navy.
    already = unreal.EditorAssetLibrary.get_metadata_tag(sm, TAG) == "1"
    if not DRY and (unreal.EditorAssetLibrary.get_metadata_tag(sm, TAG + "_n") != "1" or "rebuild" in sys.argv):
        md = sm.get_static_mesh_description(0)
        n = md.get_vertex_count(); changed = 0
        d = unreal.StaticMesh.create_static_mesh_description(sm)
        d.reserve_new_vertices(n); d.reserve_new_vertex_instances(md.get_vertex_instance_count())
        d.reserve_new_triangles(md.get_triangle_count())
        vmap = {}
        for i in range(n):
            p = md.get_vertex_position(unreal.VertexID(i))
            zn = p.z
            if not already:
                m = mask(p.x, p.y)
                if m > 0.0:
                    zn = p.z + (min(p.z, ZT) - p.z) * m
                    changed += zn != p.z
            vmap[i] = d.create_vertex()
            d.set_vertex_position(vmap[i], unreal.Vector(p.x, p.y, zn))
        imap = {}
        for k in range(md.get_vertex_instance_count()):
            iid = unreal.VertexInstanceID(k)
            v = md.get_vertex_instance_vertex(iid)
            ni = d.create_vertex_instance(vmap[v.id_value])
            # planar UVs from world XY (1 tile per 100 m): valid tangents for the material's micro normal
            pv = d.get_vertex_position(vmap[v.id_value])
            d.set_vertex_instance_uv(ni, unreal.Vector2D(pv.x / 10000.0, pv.y / 10000.0), 0)
            imap[k] = ni
        pg = d.create_polygon_group()
        d.set_polygon_group_material_slot_name(pg, "coast")
        for t in range(md.get_triangle_count()):
            tri = md.get_triangle_vertex_instances(unreal.TriangleID(t))
            ids = [imap[x.id_value] for x in tri]
            d.create_triangle(pg, [ids[0], ids[2], ids[1]] if "flip" in sys.argv else ids)  # flip: one-off repair
        sm.build_from_static_mesh_descriptions([d], False, False)
        # one material slot per section/group (stand-in material: the components carry the real ones as
        # overrides). Without slots Map Check warns 'More overridden materials' on every actor using the mesh.
        _gc = d.get_polygon_group_count() if hasattr(d, "get_polygon_group_count") else 0
        for _ in range(max(sm.get_num_sections(0), _gc) - len(sm.static_materials)):
            sm.add_material(unreal.load_asset("/Engine/EngineMaterials/DefaultMaterial"))
        unreal.EditorAssetLibrary.set_metadata_tag(sm, TAG, "1")
        unreal.EditorAssetLibrary.set_metadata_tag(sm, TAG + "_n", "1")
        log("coast rebuilt with fresh normals; verts lowered now:", changed, "of", n, "(already cut before:", already, ")",
            "saved:", unreal.EditorAssetLibrary.save_loaded_asset(sm, False))

    # 3) hide the landscape components under the channel
    if not DRY:
        for c in hide:
            c.get_owner().modify()
            c.set_editor_property("visible", False)
        log("hidden:", [c.get_owner().get_actor_label() + "." + c.get_name() for c in hide])
except Exception:
    import traceback
    log("ERROR", traceback.format_exc())
with open(LOG, "w") as f:
    f.write("\n".join(out) + "\n")
print("CITY_OCEAN DONE")
