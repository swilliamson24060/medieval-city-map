# blender -b --python build.py -- [--save] [--ao] [@name:x,y,z,yaw,pitch,dist[,lens] ...]   (start the numbers with one of c to r to give them in that block's own metres)
import bpy, sys, os, time, math, json; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
t0 = time.time(); A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
from lib import *; import city, crown, mill, raven, square, cutwater, barrow, oldgate, minster, kindling, scantwall, quarrel, ringside, stray, tumble, snail, tall, span, farewell, plan
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
for c in list(bpy.data.collections): bpy.data.collections.remove(c)
sc_ = bpy.context.scene; bpy.context.preferences.filepaths.save_version = 0
ROUGH = dict(plaster=.95, stone=.93, brick=.93, wood=.85, tile=.82, thatch=1, leaf=.8, cloth=.95, iron=.55, glass=.22, dark=1, glow=.6, ground=.95, water=.06, ground2=.95, ground3=.95, ground4=.95, ground5=.95, roof=.9, ground6=.95, ground7=.95, ground8=.95, ground9=.95, ground10=.95, ground11=.95, ground12=.95, ground13=.95, ground14=.95, ground15=.95, ground16=.95, ground17=.95, ground18=.95, ground19=.95)
for n in MATS:
    m = bpy.data.materials.new(n); m.use_nodes = True; N, Lk = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; b.inputs['Roughness'].default_value = ROUGH[n]; b.inputs['Metallic'].default_value = .6 if n == 'iron' else 0; vc = N.new('ShaderNodeVertexColor'); vc.layer_name = 'Col'; col = vc.outputs['Color']
    if os.path.exists(f'{HERE}/textures/{n}.jpg'):
        t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{HERE}/textures/{n}.jpg'); x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; Lk.new(t.outputs['Color'], x.inputs[6]); Lk.new(col, x.inputs[7]); col = x.outputs[2]
        q = N.new('ShaderNodeTexImage'); q.image = bpy.data.images.load(f'{HERE}/textures/{n}_n.jpg'); q.image.colorspace_settings.name = 'Non-Color'; nm = N.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = .8; Lk.new(q.outputs['Color'], nm.inputs['Color']); Lk.new(nm.outputs['Normal'], b.inputs['Normal'])
        t.location, q.location, x.location, nm.location = (-700, 300), (-700, -100), (-300, 300), (-300, -100)
    Lk.new(col, b.inputs['Base Color'])
    if n == 'glow': Lk.new(col, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 4
# ---------- the blocks. id, name, builder. New ones go before the square, which stays last: each has its own random seed, so the others keep their look
BLOCKS = [('a', 'Lantern Court', city.build), ('b', 'Crown Yard', crown.build), ('c', 'Millrace', mill.build), ('d', 'Ravenscroft', raven.build), ('e', 'Cutwater', cutwater.build), ('f', 'Kingsbarrow', barrow.build), ('g', 'Oldgate', oldgate.build), ('h', 'Minster Garth', minster.build), ('i', 'Kindling', kindling.build), ('j', 'Scantwall', scantwall.build), ('k', 'Long Quarrel', quarrel.build), ('l', 'Ringside', ringside.build), ('m', 'Stray Island', stray.build), ('n', 'Tumblewater', tumble.build), ('o', 'Snailsway', snail.build), ('q', 'Tallboys', tall.build), ('r', 'Longstride', span.build), ('t', 'Farewell', farewell.build), ('p', 'Lopside Square', square.build)]
if 'ONLY' in os.environ: BLOCKS = [b for b in BLOCKS if b[0] in os.environ['ONLY']]  # quick test pictures of single blocks, for instance ONLY=i
NAME = {k: n for k, n, _ in BLOCKS}; SHARED = 'Shared street'; CUT = {'Cut A': 'Cut edge, Lantern Court alone', 'Cut B': 'Cut edge, Crown Yard alone'}
places = city.PLACES
for k, n, make in BLOCKS:
    na, pa = len(Mesh.all), len(places); make()
    for m in Mesh.all[na:]: m.coll = CUT.get(m.coll) or (SHARED if m.coll == SHARED else n)
    for p in places[pa:]: p['blk'] = k
obs = to_blender(); nv = sum(len(o.data.vertices) for o in obs); print('GEOM', len(obs), 'light', sum(len(m.lv) for m in Mesh.all), 'objects', nv, 'verts', sum(len(o.data.polygons) for o in obs), 'faces', round(time.time() - t0, 1), 's', flush=True)
top = sorted(((len(o.data.vertices), o.name) for o in obs), reverse=True)[:8]; print('TOP', top)

# light: low sun through haze
w = bpy.data.worlds.new('Sky'); sc_.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (.70, .74, .80, 1); bg.inputs[1].default_value = 1.35
sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); sun.data.energy = 3.7; sun.data.color = (1, .87, .70); sun.data.angle = math.radians(1.5); sun.rotation_euler = (math.radians(50), 0, math.radians(-38)); sc_.collection.objects.link(sun)
cam = bpy.data.objects.new('Camera', bpy.data.cameras.new('Camera')); sc_.collection.objects.link(cam); sc_.camera = cam; cam.data.clip_end = 3000
def aim(x, y, z, yaw, pitch, dist, lens=50):  # yaw 0 looks north
    a, p = math.radians(yaw), math.radians(pitch); d = (math.sin(a) * math.cos(p), math.cos(a) * math.cos(p), -math.sin(p)); cam.location = (x - d[0] * dist, y - d[1] * dist, z - d[2] * dist); cam.rotation_euler = (math.radians(90) - p, 0, -a); cam.data.lens = lens
sc_.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'METAL'; pr.get_devices()
for d in pr.devices: d.use = d.type == 'METAL'
cy = sc_.cycles; cy.device = 'GPU'; cy.samples = int(os.environ.get('SPP', 48)); cy.use_denoising = True; cy.max_bounces = 4; sc_.view_settings.view_transform = 'AgX'; sc_.view_settings.look = 'AgX - Base Contrast'; sc_.view_settings.exposure = .25; sc_.render.resolution_x, sc_.render.resolution_y = (1500, 940) if 'SMALL' not in os.environ else (820, 560) if os.environ['SMALL'] == '2' else (1100, 700)
if 'RES' in os.environ: sc_.render.resolution_x, sc_.render.resolution_y = map(int, os.environ['RES'].split('x'))
sc_.render.image_settings.file_format = 'JPEG'; sc_.render.image_settings.quality = 90
if os.path.exists(f'{HERE}/finish.py') and ('--save' in A or '--ao' in A): exec(open(f'{HERE}/finish.py').read())
OUT = os.environ.get('SHOTS', HERE)
for a in A:
    if a.startswith('@'):
        n, v = a[1:].split(':'); v = v.split(','); bend = dict(c=plan.millrace, d=plan.ravens, e=plan.cutwater, f=plan.kingsbarrow, g=plan.oldgate, h=plan.garth, i=plan.outside, j=plan.scant, k=plan.quarrel, l=plan.ringside, m=plan.strayisle, n=plan.tumble, o=plan.snailsway, q=plan.asis, r=plan.asis, t=plan.asis, p=plan.lopside).get(v[0]); v = [float(q) for q in v if q not in NAME]; v[:2] = bend((v[0], v[1], 0))[:2] if bend else v[:2]; aim(*v); sc_.render.filepath = f'{OUT}/{n}.jpg'; t = time.time(); bpy.ops.render.render(write_still=True); print('SHOT', n, round(time.time() - t, 1), 's', flush=True)
