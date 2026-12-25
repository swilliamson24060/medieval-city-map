# run from build.py: adds place names, saves the .blend, bakes soft shading, exports .glb and the browser data
import numpy as np, base64
def coll(n): c = bpy.data.collections.new(n); sc_.collection.children.link(c); return c
labels = coll('Labels for renders'); nc = {}
for k, n, _ in BLOCKS: nc[k] = bpy.data.collections.new(n + ' place names'); bpy.data.collections[n].children.link(nc[k])
lm = bpy.data.materials.new('label'); lm.use_nodes = True; lb = lm.node_tree.nodes['Principled BSDF']; lb.inputs['Base Color'].default_value = lb.inputs['Emission Color'].default_value = (.95, .88, .7, 1); lb.inputs['Emission Strength'].default_value = 1
for p in places:
    e = bpy.data.objects.new(p['name'], None); e.empty_display_type = 'SINGLE_ARROW'; e.empty_display_size = 1.5; e.location = (p['x'], p['y'], p['z'] + .5); e.show_name = e.show_in_front = True; nc[p['blk']].objects.link(e)
    for o in (e, bpy.data.objects[p['obj']]): o['place'] = p['name']; o['kind'] = p['kind']; o['description'] = p['text']
    t = bpy.data.curves.new('Label ' + p['name'], 'FONT'); t.body = p['name']; t.size = 1.5; t.align_x = 'CENTER'; t.extrude = .03; t.materials.append(lm); o = bpy.data.objects.new('Label ' + p['name'], t); o.location = (p['x'], p['y'], p['z'] + 1.6); k = o.constraints.new('COPY_ROTATION'); k.target = cam; labels.objects.link(o)
labels.hide_viewport = labels.hide_render = True
for n in CUT.values(): c = bpy.data.collections[n]; c.hide_viewport = c.hide_render = True  # shown only when a block stands alone
aim(48, 18, 2, 20, 43, 740, 46)
for s in bpy.data.screens:
    for ar in s.areas:
        if ar.type == 'VIEW_3D':
            v = ar.spaces[0]; v.shading.type = 'MATERIAL'; v.clip_end = 2000; v.region_3d.view_perspective = 'CAMERA'; v.overlay.show_relationship_lines = False; v.overlay.show_extras = True
for im in bpy.data.images:
    if im.source == 'FILE': im.pack()
if '--save' in A: bpy.ops.wm.save_as_mainfile(filepath=f'{HERE}/medieval-city-map.blend', compress=True); print('BLEND', round(time.time() - t0, 1), 's', flush=True)

# the light version of every mesh, as plain mesh data: never placed in the scene, only written for the browser
lite = {}
for m in Mesh.all:
    if not m.lf: continue
    me = bpy.data.meshes.new('light'); ln = np.array([len(f) for f in m.lf], np.int32); idx = np.array([i for f in m.lf for i in f], np.int32); mt = np.array(m.lm, np.int32); me.vertices.add(len(m.lv)); me.vertices.foreach_set('co', np.array(m.lv, np.float32).ravel()); me.loops.add(len(idx)); me.loops.foreach_set('vertex_index', idx); me.polygons.add(len(ln)); me.polygons.foreach_set('loop_start', np.concatenate(([0], np.cumsum(ln)[:-1])).astype(np.int32)); me.polygons.foreach_set('loop_total', ln); me.update(calc_edges=True); lite[id(m)] = (me, fade(np.array(m.lc, np.float32), mt, ln, idx), mt)

# soft shading: how much sky each vertex can see, tested a hand's width off the surface so timbers do not blacken the wall behind
V, NR, off = [], [], [0]
LM = [m for m in Mesh.all if id(m) in lite]
for d in [o.data for o in obs] + [lite[id(m)][0] for m in LM]:
    n = len(d.vertices); v = np.empty(n * 3, np.float32); d.vertices.foreach_get('co', v); m = np.zeros((n, 3), np.float32); np_ = len(d.polygons); fn = np.empty(np_ * 3, np.float32); d.polygons.foreach_get('normal', fn); lt = np.empty(np_, np.int32); d.polygons.foreach_get('loop_total', lt); li = np.empty(lt.sum(), np.int32); d.loops.foreach_get('vertex_index', li)
    np.add.at(m, li, np.repeat(fn.reshape(-1, 3), lt, 0)); V.append(v.reshape(-1, 3)); NR.append(m); off.append(off[-1] + n)
V, NR = np.concatenate(V), np.concatenate(NR); NR /= np.maximum(np.linalg.norm(NR, axis=1, keepdims=True), 1e-6); NV = len(V)
C = np.concatenate([V + NR * .13, V - NR * .13]); D = np.concatenate([NR, -NR]); C[:, 2] = np.maximum(C[:, 2], .12); X = np.cross(D, np.where(np.abs(D[:, 2:]) > .9, [[1, 0, 0]], [[0, 0, 1]])); X /= np.linalg.norm(X, axis=1, keepdims=True) + 1e-9; Y = np.cross(D, X); r = .004
P = np.stack([C + X * r, C - X * r * .5 + Y * r * .87, C - X * r * .5 - Y * r * .87], 1).reshape(-1, 3).astype(np.float32); me = bpy.data.meshes.new('probe'); nt = len(C); me.vertices.add(nt * 3); me.vertices.foreach_set('co', P.ravel()); me.loops.add(nt * 3); me.loops.foreach_set('vertex_index', np.arange(nt * 3, dtype=np.int32)); me.polygons.add(nt); me.polygons.foreach_set('loop_start', np.arange(nt, dtype=np.int32) * 3); me.polygons.foreach_set('loop_total', np.full(nt, 3, np.int32)); me.update(calc_edges=True)
at = me.color_attributes.new('AO', 'FLOAT_COLOR', 'POINT'); me.color_attributes.active_color = at; pm = bpy.data.materials.new('probe'); pm.use_nodes = True; me.materials.append(pm); ob = bpy.data.objects.new('probe', me); sc_.collection.objects.link(ob); ob.visible_diffuse = ob.visible_shadow = ob.visible_glossy = ob.visible_transmission = False
bpy.context.view_layer.objects.active = ob; [o.select_set(False) for o in bpy.context.selected_objects]; ob.select_set(True); sc_.world.light_settings.distance = 9; cy.samples = 48; bpy.ops.object.bake(type='AO', target='VERTEX_COLORS'); a = np.empty(nt * 12, np.float32); me.color_attributes['AO'].data.foreach_get('color', a); a = a.reshape(nt, 3, 4)[..., 0].mean(1); ao = np.maximum(a[:NV], a[NV:]); bpy.data.objects.remove(ob); print('AO', round(time.time() - t0, 1), 's  mean', ao.mean().round(3), 'dark share', (ao < .05).mean().round(3), flush=True)

exec(open(f'{HERE}/web_export.py').read())
# game-engine copy, with the soft shading multiplied into the vertex colours
if '--save' in A:
    for k, o in enumerate(obs): at = o.data.color_attributes['Col']; c = np.empty(len(o.data.vertices) * 4, np.float32); at.data.foreach_get('color', c); c = c.reshape(-1, 4); c[:, :3] *= (.35 + .65 * np.clip(ao[off[k]:off[k + 1]], 0, 1))[:, None]; at.data.foreach_set('color', c.ravel())
    [o.select_set(False) for o in bpy.context.selected_objects]; [o.select_set(True) for o in obs if o.users_collection[0].name not in CUT.values()]; [o.select_set(True) for c in nc.values() for o in c.objects]
    bpy.ops.export_scene.gltf(filepath=f'{HERE}/medieval-city-map.glb', export_format='GLB', use_selection=True, export_vertex_color='MATERIAL', export_extras=True, export_hierarchy_full_collections=True, export_image_format='JPEG', export_jpeg_quality=85, export_cameras=False, export_lights=False, export_animations=False); print('GLB', round(time.time() - t0, 1), 's', flush=True)
