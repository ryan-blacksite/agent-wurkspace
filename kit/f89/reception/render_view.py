"""Close-up / raking-light preview renders for the job 77 pieces (not the judge render).

usage: <bpyenv>/bin/python render_view.py out.png cam=x,y,z look=x,y,z [lens=50] [res=900x700] [light=studio|raking|warm]
                                       [samples=64] [backface=red] glb[@x,y,z[@rotz_deg]] [glb@...] ...
Pieces are placed at the given offsets (metres, Blender Z-up). A neutral floor plane sits at Z=0.
backface=red is the single-sided check render: Cycles ignores backface culling, so every material but fern
(meant to be two-sided) renders the back of a face flat red. Any red in the picture is a face pointing the wrong way.
"""
import math
import sys
import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
out = args[0]
opt = {'lens': '50', 'res': '900x700', 'light': 'studio', 'samples': '64', 'floor': 'oak', 'bg': '0.62'}
glbs = []
for a in args[1:]:
    if '=' in a and not a.endswith('.glb') and '.glb@' not in a:
        k, v = a.split('=', 1); opt[k] = v
    else:
        glbs.append(a)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
for g in glbs:
    parts = g.split('@')
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=parts[0])
    new = [o for o in bpy.data.objects if o not in before]
    off = Vector(map(float, parts[1].split(','))) if len(parts) > 1 else Vector()
    rz = math.radians(float(parts[2])) if len(parts) > 2 else 0.0
    for o in new:
        if o.parent is None:
            o.rotation_mode = 'XYZ'
            o.rotation_euler.z += rz
            o.location = o.location + off
if opt.get('backface') == 'red':
    for m in bpy.data.materials:
        if m.name.split('.')[0] in ('fern', 'floor') or not m.use_nodes:
            continue                      # leaves are meant to be two-sided; judged by name so old glbs show too
        nt = m.node_tree
        outn = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
        src = outn.inputs['Surface'].links[0].from_socket
        geo = nt.nodes.new('ShaderNodeNewGeometry')
        em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (1, 0, 0, 1); em.inputs[1].default_value = 3
        mix = nt.nodes.new('ShaderNodeMixShader')
        nt.links.new(geo.outputs['Backfacing'], mix.inputs[0])
        nt.links.new(src, mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], outn.inputs['Surface'])
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = int(opt['samples'])
try:
    sc.cycles.use_denoising = True
except Exception:
    pass
rx, ry = map(int, opt['res'].split('x'))
sc.render.resolution_x, sc.render.resolution_y = rx, ry
sc.view_settings.view_transform = 'AgX'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
bgv = float(opt['bg'])
w.node_tree.nodes['Background'].inputs[0].default_value = (bgv, bgv * 1.02, bgv * 1.06, 1)
w.node_tree.nodes['Background'].inputs[1].default_value = 0.5 if opt['light'] != 'raking' else 0.12
if opt['floor'] != 'none':
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0))
    fl = bpy.context.object; m = bpy.data.materials.new('floor'); m.use_nodes = True
    col = (0.55, 0.42, 0.30, 1) if opt['floor'] == 'oak' else (0.5, 0.5, 0.52, 1)
    m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = col
    m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.6
    fl.data.materials.append(m)


def light(kind, loc, energy, size=1.0, look=None, color=(1, 1, 1)):
    d = bpy.data.lights.new('L', kind); d.energy = energy; d.color = color
    if kind == 'AREA':
        d.size = size
    if kind == 'SUN':
        d.angle = math.radians(size)
    o = bpy.data.objects.new('L', d); sc.collection.objects.link(o); o.location = loc
    if look is not None:
        o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o


look = Vector(map(float, opt['look'].split(',')))
camp = Vector(map(float, opt['cam'].split(',')))
if opt['light'] == 'studio':
    light('AREA', camp + Vector((-3, 1, 3)), 900, 3, look)
    light('AREA', look + Vector((4, -3, 2.5)), 400, 3, look)
    light('AREA', look + Vector((0, 4, 4)), 300, 2, look)
elif opt['light'] == 'raking':
    # low-angle sun grazing across the wall face (wall faces -Y): from the upper left, ~12 deg off the wall plane
    s = light('SUN', (0, 0, 10), 4.5, 1.5, None, (1.0, 0.93, 0.82))
    s.rotation_euler = (Vector((0.95, 0.21, -0.55))).to_track_quat('-Z', 'Y').to_euler()
    light('AREA', camp + Vector((0, -1, 1)), 60, 4, look)
elif opt['light'] == 'warm':
    # interior: warm pendants overhead + soft fill from the camera side
    for x in (-1.8, -0.6, 0.6, 1.8):
        light('POINT', (x, -2.2, 3.0), 120, 0.2, None, (1.0, 0.82, 0.62))
    light('AREA', look + Vector((0, -5, 3)), 700, 5, look, (1.0, 0.95, 0.9))
    light('AREA', look + Vector((-4, -1, 3)), 250, 3, look)
cam = bpy.data.objects.new('C', bpy.data.cameras.new('C')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = float(opt['lens']); cam.location = camp
cam.rotation_euler = (look - camp).to_track_quat('-Z', 'Y').to_euler()
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print('rendered', out)
