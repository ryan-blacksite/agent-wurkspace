"""Export the photoreal pieces as GLBs that Unreal can import.

The photoreal look comes from procedural Cycles materials, which glTF can't
carry. So each piece is rebuilt from hq_pieces.py / hq_all.py, joined into one
mesh, UV-unwrapped, and its materials are baked into textures (base colour,
roughness, metallic, normal, and emission where something glows). The GLB gets
one material that uses those textures.

Same convention as Katrina's originals: metres, Z-up, origin on the floor at the
piece centre, front facing -Y. So dress_offices.py places them the same way.

usage: python export_glb.py OUTDIR SPECS_DIR [piece ...]
"""
import sys, os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(sys.argv[1])
SPECS_DIR = sys.argv[2]
ONLY = sys.argv[3:]
os.makedirs(OUT, exist_ok=True)
# hq_pieces reads OUT RES SAMPLES [only...] and hq_all pops SPECS_DIR from argv[4].
sys.argv = [sys.argv[0], os.path.join(OUT, "_tmp"), "64", "1", SPECS_DIR]
sys.path.insert(0, HERE)
import bpy  # noqa: E402
import hq_all as A  # noqa: E402
H = A.H
S = A.S

BIG = 1024     # texture size for pieces over 0.8 m across
SMALL = 512    # everything else


def all_pieces():
    pcs = list(S.PIECES) + (list(S._build_per_agent()) if hasattr(S, "_build_per_agent") else [])
    ids, seen = [], set()
    for pid in list(H.PIECES) + [p["id"] for p in pcs]:
        if pid not in seen:
            seen.add(pid); ids.append(pid)
    return ids, {p["id"]: p for p in pcs}


def build(pid, specs):
    H.MATS.clear(); H.reset()
    if pid in H.PIECES:
        H.PIECES[pid][0]()
    elif pid in A.CUSTOM:
        A.CUSTOM[pid]()
    else:
        A.build(specs[pid])
    sc = bpy.context.scene
    for ob in list(sc.objects):
        if ob.type not in {"MESH", "CURVE", "FONT", "SURFACE", "META"}:
            bpy.data.objects.remove(ob, do_unlink=True)
    bpy.ops.object.select_all(action="DESELECT")
    obs = list(sc.objects)
    for ob in obs:
        ob.hide_set(False); ob.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.convert(target="MESH")
    bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    ob.name = ob.data.name = pid
    return ob


def unwrap(ob):
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.004, area_weight=0.0, scale_to_bounds=False)
    bpy.ops.uv.pack_islands(margin=0.004)
    bpy.ops.object.mode_set(mode="OBJECT")


def principled(mat):
    for n in mat.node_tree.nodes:
        if n.type == "BSDF_PRINCIPLED":
            return n
    return None


def output(mat):
    for n in mat.node_tree.nodes:
        if n.type == "OUTPUT_MATERIAL" and n.is_active_output:
            return n
    for n in mat.node_tree.nodes:
        if n.type == "OUTPUT_MATERIAL":
            return n


def source(mat, b, name):
    """The socket feeding b.inputs[name], or a constant node holding its value."""
    nt = mat.node_tree
    sock = b.inputs[name]
    if sock.is_linked:
        return sock.links[0].from_socket
    v = sock.default_value
    if hasattr(v, "__len__"):
        c = nt.nodes.new("ShaderNodeRGB"); c.outputs[0].default_value = tuple(v)
    else:
        c = nt.nodes.new("ShaderNodeValue"); c.outputs[0].default_value = v
    c["_bake_tmp"] = True
    return c.outputs[0]


def bake_channel(ob, img, name):
    """Bake one Principled input (or the normal) of every material into img."""
    saved = []
    for mat in ob.data.materials:
        nt = mat.node_tree
        tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = img; tex["_bake_tmp"] = True
        nt.nodes.active = tex
        if name == "Normal":
            continue
        out = output(mat); b = principled(mat)
        prev = out.inputs["Surface"].links[0].from_socket if out.inputs["Surface"].is_linked else None
        saved.append((mat, prev))
        em = nt.nodes.new("ShaderNodeEmission"); em["_bake_tmp"] = True
        if name == "Emission":
            if b is not None and b.inputs["Emission Strength"].default_value > 0:
                nt.links.new(source(mat, b, "Emission Color"), em.inputs["Color"])
                em.inputs["Strength"].default_value = 1.0
            else:
                em.inputs["Color"].default_value = (0, 0, 0, 1)
        elif b is not None:
            nt.links.new(source(mat, b, name), em.inputs["Color"])
        else:
            em.inputs["Color"].default_value = (0, 0, 0, 1) if name == "Metallic" else (0.5, 0.5, 0.5, 1)
        nt.links.new(em.outputs[0], out.inputs["Surface"])
    sc = bpy.context.scene
    sc.cycles.samples = 4 if name == "Normal" else 1
    bpy.ops.object.bake(type="NORMAL" if name == "Normal" else "EMIT", normal_space="TANGENT",
                        margin=8, use_clear=True)
    for mat, prev in saved:
        out = output(mat)
        if prev is not None:
            mat.node_tree.links.new(prev, out.inputs["Surface"])
    for mat in ob.data.materials:
        nt = mat.node_tree
        for n in [n for n in nt.nodes if n.get("_bake_tmp")]:
            nt.nodes.remove(n)


def glows(ob):
    for mat in ob.data.materials:
        b = principled(mat)
        if b is not None and b.inputs["Emission Strength"].default_value > 0:
            return True
    return False


def export(pid, specs):
    ob = build(pid, specs)
    bpy.ops.object.select_all(action="DESELECT"); ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    unwrap(ob)
    size = BIG if max(ob.dimensions) > 0.8 else SMALL
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.use_denoising = False
    chans = [("Base Color", "sRGB"), ("Roughness", "Non-Color"), ("Metallic", "Non-Color"), ("Normal", "Non-Color")]
    if glows(ob):
        chans.append(("Emission", "sRGB"))
    imgs = {}
    for name, cs in chans:
        img = bpy.data.images.new(f"{pid}_{name.replace(' ', '')}", size, size, alpha=False,
                                  float_buffer=(name == "Normal"))
        img.colorspace_settings.name = cs
        if name == "Normal":
            img.generated_color = (0.5, 0.5, 1.0, 1.0)
        bake_channel(ob, img, name)
        img.pack()
        imgs[name] = img
    # One material that uses the baked textures.
    m = bpy.data.materials.new(pid); m.use_nodes = True
    nt = m.node_tree; n = nt.nodes; l = nt.links; b = n["Principled BSDF"]
    def tex(name, y):
        t = n.new("ShaderNodeTexImage"); t.image = imgs[name]; t.location = (-600, y); return t
    l.new(tex("Base Color", 300).outputs["Color"], b.inputs["Base Color"])
    l.new(tex("Roughness", 0).outputs["Color"], b.inputs["Roughness"])
    l.new(tex("Metallic", -300).outputs["Color"], b.inputs["Metallic"])
    nm = n.new("ShaderNodeNormalMap"); nm.location = (-300, -600)
    l.new(tex("Normal", -600).outputs["Color"], nm.inputs["Color"]); l.new(nm.outputs["Normal"], b.inputs["Normal"])
    if "Emission" in imgs:
        l.new(tex("Emission", -900).outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = 1.0
    ob.data.materials.clear(); ob.data.materials.append(m)
    for p in ob.data.polygons:
        p.material_index = 0
    path = os.path.join(OUT, pid + ".glb")
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=True,
                              export_image_format="JPEG", export_jpeg_quality=88)
    print(f"exported {pid} {len(ob.data.polygons)} faces, {size}px, {os.path.getsize(path) // 1024} KB", flush=True)


def main():
    ids, specs = all_pieces()
    for pid in ids:
        if ONLY and pid not in ONLY:
            continue
        export(pid, specs)


if __name__ == "__main__":
    main()
