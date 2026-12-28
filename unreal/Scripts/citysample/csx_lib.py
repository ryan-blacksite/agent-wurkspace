"""Shared pieces for running Epic's City Sample graphs on our own actors. Epic's assets are never changed: each graph is
copied to /Game/CitySampleBlock (kept off GitHub) and the copy is pointed at our actors by tag."""
import unreal

DIR = "/Game/CitySampleBlock"
STEPS = "/CitySamplePCG/Examples/City/CitySample_Generator_Steps_"
BY_TAG = "/PCGPrimitives/Primitives/Get/Get_ActorData"
H = unreal.PCGGraphParametersHelpers
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def copy_graph(step, name):
    dst = "%s/%s" % (DIR, name)
    if unreal.EditorAssetLibrary.does_asset_exist(dst):
        return unreal.load_asset(dst)
    g = unreal.EditorAssetLibrary.duplicate_asset(STEPS + step, dst)
    if not g:
        raise RuntimeError("could not copy " + step)
    return g


def subgraphs(g):
    """(title, used graph name, settings, instance) for every sub-graph node."""
    for n in g.get_editor_property("nodes"):
        s = n.get_settings()
        if isinstance(s, unreal.PCGSubgraphSettings):
            i = s.get_editor_property("subgraph_instance")
            used = i.get_editor_property("graph") if i else None
            yield str(n.get_editor_property("node_title")), used.get_name() if used else "", s, i


def read_by_tag(g, title, tag):
    """Makes the 'Get ...' node called title read our actors carrying tag, not an actor in Epic's level."""
    for t, _u, s, _i in subgraphs(g):
        if t.strip().lower() == title.lower():
            s.set_subgraph(unreal.load_asset(BY_TAG))
            i = s.get_editor_property("subgraph_instance")
            H.set_string_parameter(i, "ActorTag", tag) if '"' in i.get_editor_property("parameters_overrides").export_text() else H.set_name_parameter(i, "ActorTag", tag)
            txt = i.get_editor_property("parameters_overrides").export_text()
            if tag not in txt:
                raise RuntimeError("tag not applied on %s: %s" % (title, txt[:300]))
            return txt
    raise RuntimeError("no node called " + title)


def set_buildings(g, styles, height, seed=None):
    """Fixes style list and height on a copy of the buildings step."""
    done = []
    for t, used, _s, i in subgraphs(g):
        if used == "Assign_CitySampleBuildings":
            H.set_string_parameter(i, "BuildingsStyles", styles)
            if seed is not None:
                H.set_int32_parameter(i, "Seed", seed)
            done.append("styles=" + str(H.get_string_parameter(i, "BuildingsStyles")))
        elif used == "Write_Attribute_fromTexture":
            H.set_double_parameter(i, "RemapValueOutLow", float(height))
            H.set_double_parameter(i, "RemapValueOutHigh", float(height))
            done.append("height=%s" % H.get_double_parameter(i, "RemapValueOutHigh"))
    if len(done) < 2:
        raise RuntimeError("buildings settings not found: " + str(done))
    return done


def footprint(label, pts, z, tags, folder="CitySample/Footprints"):
    """A closed straight-edged outline actor. pts are world (x, y), anticlockwise."""
    cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(cx, cy, z), unreal.Rotator())
    a.set_actor_label(label)
    a.set_folder_path(folder)
    a.tags = [unreal.Name(t) for t in tags]
    sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    root = sub.k2_gather_subobject_data_for_instance(a)[0]
    par = unreal.AddNewSubobjectParams(parent_handle=root, new_class=unreal.SplineComponent, blueprint_context=None)
    _h, why = sub.add_new_subobject(par)
    sp = a.get_component_by_class(unreal.SplineComponent)
    if not sp:
        raise RuntimeError("no outline made: " + str(why))
    sp.clear_spline_points(False)
    for x, y in pts:
        sp.add_spline_point(unreal.Vector(x, y, z), unreal.SplineCoordinateSpace.WORLD, False)
    for k in range(len(pts)):
        sp.set_spline_point_type(k, unreal.SplinePointType.LINEAR, False)
    sp.set_closed_loop(True, False)
    sp.update_spline()
    return a


def volume(label, g, at, size, tags=(), folder="CitySample/Generators"):
    v = eas.spawn_actor_from_class(unreal.PCGVolume, unreal.Vector(*at), unreal.Rotator())
    v.set_actor_label(label)
    v.set_folder_path(folder)
    v.tags = [unreal.Name(t) for t in tags]
    v.set_actor_scale3d(unreal.Vector(*[s / 200.0 for s in size]))
    c = v.get_component_by_class(unreal.PCGComponent)
    c.set_editor_property("generation_trigger", unreal.PCGComponentGenerationTrigger.GENERATE_ON_DEMAND)
    c.set_graph(g)
    return v, c


def pieces(actor):
    return sum(c.get_instance_count() for c in actor.get_components_by_class(unreal.InstancedStaticMeshComponent))
