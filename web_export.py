# run from finish.py: writes the browser's copy of the model into web/.
# Every block (the square is one too, 'p'), and the shared street 's', gets two files: <key>_light.js, loaded for all of them at the start,
# and <key>_full*.js, loaded only when somebody looks at that block. So a new block adds little to the first load.
import gzip, re, io
GN = dict(a='ground', b='ground2', c='ground3', d='ground4', e='ground6', f='ground7', g='ground8', h='ground9', i='ground10', j='ground11', k='ground12', l='ground13', m='ground14', n='ground15', o='ground16', q='ground17', r='ground18', t='ground19', p='ground5')  # each block's painted ground
GR = [i for i, n in enumerate(MATS) if n.startswith('ground')]; US = [32000. if i in GR else 200. for i in range(len(MATS))]; KEY = {n: k for k, n, _ in BLOCKS}; KEY.update({SHARED: 's', CUT['Cut A']: 'a!', CUT['Cut B']: 'b!'})
lin = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
if os.path.isdir(f'{HERE}/web'): [os.remove(f'{HERE}/web/{f}') for f in os.listdir(f'{HERE}/web') if f.endswith('.js')]
os.makedirs(f'{HERE}/web', exist_ok=True)
zig = lambda a: ((a << 1) ^ (a >> 15)).astype(np.uint16)
def geometry(d, uv, col, shade, vmat):  # split corners by material, number them in order of use, round off. All ground is rounded to one shared grid, so that neighbours still meet exactly
    d.calc_loop_triangles(); T = len(d.loop_triangles); tv = np.empty(T * 3, np.int32); d.loop_triangles.foreach_get('vertices', tv); tp = np.empty(T, np.int32); d.loop_triangles.foreach_get('polygon_index', tp); g = vmat[tp]; key = tv.astype(np.int64) * 64 + np.repeat(g, 3); uq, first, inv = np.unique(key, return_index=True, return_inverse=True); order = np.argsort(first); rank = np.empty(len(uq), np.int64); rank[order] = np.arange(len(uq)); uq, idx = uq[order], rank[inv.ravel()]; vi, mi = uq // 64, uq % 64; assert len(uq) < 65536
    co = np.empty(len(d.vertices) * 3, np.float32); d.vertices.foreach_get('co', co); co = co.reshape(-1, 3)[vi].astype(np.float64); lo, hi = co.min(0), co.max(0); step = np.maximum((hi - lo) / 65000, .004); lo = np.where(np.isin(mi, GR).any() & (step == .004), np.floor(lo / .004) * .004, lo); u = uv[vi].astype(np.float64); u -= np.where(np.isin(mi, GR)[:, None], 0, np.round(u.mean(0)))
    return dict(p=np.round((co - lo) / step).astype(np.int64), m=mi.astype(np.uint8), u=np.clip(np.round(u * np.array(US)[mi][:, None]), -32767, 32767).astype(np.int64), c=np.concatenate([np.round(lin(col[vi, :3]) * 63), np.round(np.clip(shade[vi], 0, 1) * 63)[:, None]], 1).astype(np.int64), i=idx.astype(np.int64), lo=lo.round(4).tolist(), st=step.round(9).tolist(), hi=hi.round(3).tolist())
def pack(L):  # neighbouring vertices are alike, so store differences, low and high bytes apart, then compress
    out = []; two = lambda a: out.extend([(a & 255).astype(np.uint8).tobytes(), (a >> 8).astype(np.uint8).tobytes()]); cat = lambda k: np.concatenate([g[k] for g in L]); dif = lambda a: np.diff(a, prepend=0)
    P, U_, C_ = cat('p'), cat('u'), cat('c')
    for a in (P[:, 0], P[:, 1], P[:, 2], U_[:, 0], U_[:, 1]): two(zig(dif(a).astype(np.int16)))
    out.append(cat('m').tobytes()); [out.append((dif(C_[:, k]) & 63).astype(np.uint8).tobytes()) for k in range(4)]
    two(np.concatenate([np.concatenate(([0], np.maximum.accumulate(g['i'])[:-1] + 1)) - g['i'] for g in L])); return gzip.compress(b''.join(out), 9, mtime=0)
def write(name, call, data): open(f'{HERE}/web/{name}.js', 'w').write(call + base64.b64encode(data).decode() + '");\n')
chunk, own = {}, {}; EDGE = {'a!': 'a', 'b!': 'b'}
def add_(key, lod, name, g): chunk.setdefault((EDGE.get(key, key[0]), lod), []).append((name, key, g))
def shared(key, lod, name, g, both):  # the street between the first two blocks is painted twice, once in each block's ground, so that either can be shown without the other's
    if key == 's' and (g['m'] == MATS.index('ground2')).any():
        assert (g['m'] == MATS.index('ground2')).all(); add_('s2', lod, name, g); h = dict(g); h['m'] = np.full_like(g['m'], MATS.index('ground')); u = g['u'].copy(); u[:, 0] = np.clip(np.round(((u[:, 0] / 32000 * 97.5 + 85.5) / 95) * 32000), 0, 32000); h['u'] = u; add_('s1', lod, name, h)
    else: add_(key, lod, name, g)
FM = [m for m in Mesh.all if m.f]
for k, (o, m) in enumerate(zip(obs, FM)):
    d = o.data; c = np.empty(len(d.vertices) * 4, np.float32); d.color_attributes['Col'].data.foreach_get('color', c); s = np.array([MATS.index(q.material.name) for q in o.material_slots]); pm_ = np.empty(len(d.polygons), np.int32); d.polygons.foreach_get('material_index', pm_); shared(KEY[m.coll], 'full', o.name, geometry(d, np.array(m.uv, np.float32), c.reshape(-1, 4), ao[off[k]:off[k + 1]], s[pm_]), 0)
NAMEOF = {id(m): o.name for o, m in zip(obs, FM)}
for k, m in enumerate(LM):
    k += len(obs); d, c, mt = lite[id(m)]; sh_ = ao[off[k]:off[k + 1]].copy(); vm = np.zeros(len(d.vertices), bool); lv_ = np.empty(len(d.loops), np.int32); d.loops.foreach_get('vertex_index', lv_); lt = np.empty(len(d.polygons), np.int32); d.polygons.foreach_get('loop_total', lt); vm[lv_[np.repeat(np.isin(mt, GR), lt)]] = True; sh_[vm] = 1  # the soft shading of the light ground is painted into its small picture instead
    shared(KEY[m.coll], 'light', NAMEOF.get(id(m), m.name), geometry(d, np.array(m.luv, np.float32), c, sh_, mt), 0)
objs, seen_, files, size = [], {}, {}, {}
for (key, lod), L in chunk.items():
    rows = []
    for n, k, g in L:
        if (n, k) not in seen_: seen_[n, k] = len(objs); objs.append(dict(n=n, k=k, b=[g['lo'], g['hi']])); gm = sorted(set(g['m'].tolist()) & set(GR)); assert len(gm) < 2, n; gm and objs[-1].update(g=MATS[gm[0]])
        rows.append([seen_[n, k], len(g['m']), len(g['i']), g['lo'], g['st']])
    z = pack([g for _, _, g in L]); N_ = 1 if lod == 'light' else max(1, round(len(z) / 1.5e6)); q = -(-len(z) // N_); files[key + lod] = dict(n=N_, nv=sum(r[1] for r in rows), ni=sum(r[2] for r in rows), o=rows); size[key + lod] = len(z)
    for i in range(N_): write(f'{key}_{lod}{i}', f'CITY.geo("{key}{lod}",{i},"', z[i * q:(i + 1) * q])
# pictures. The eight wall and roof surfaces come small for the start and larger with the first full block; ground comes per block
def picture(im, w, h, q, path='tmp'):
    if tuple(im.size) != (w, h): im.scale(w, h)
    im.filepath_raw = f'{HERE}/web/{path}'; im.file_format = 'WEBP'; im.save(quality=q); b = open(f'{HERE}/web/{path}', 'rb').read(); os.remove(f'{HERE}/web/{path}'); return b
def load(n, data=False):
    im = bpy.data.images.load(f'{HERE}/textures/{n}.jpg', check_existing=False)
    if data: im.colorspace_settings.name = 'Non-Color'
    return im
tex = [n for n in MATS if os.path.exists(f'{HERE}/textures/{n}.jpg') and not n.startswith('ground')]; small = []
for n in tex:
    for suf in ('', '_n'):
        im = load(n + suf, bool(suf)); write(f'tex_{n}{suf}', f'CITY.tex("{n}{suf}","data:image/webp;base64,', picture(im, *(1024, 1024, 80) if not suf else (512, 512, 80))); bpy.data.images.remove(im); im = load(n + suf, bool(suf)); small.append(f'CITY.tex("{n}{suf}~","data:image/webp;base64,' + base64.b64encode(picture(im, 256, 256, 76)).decode() + '");'); bpy.data.images.remove(im)
open(f'{HERE}/web/tex_small.js', 'w').write('\n'.join(small) + '\n')
def roof_picture():  # 4 m of laid tiles in uneven colours, for the light version's plain roofs (material 'roof', used nowhere else)
    im = load('tile'); a = np.empty(1024 * 1024 * 4, np.float32); im.pixels.foreach_get(a); a = np.tile(a.reshape(1024, 1024, 4)[::4, ::4], (4, 4, 1)); q = np.random.default_rng(5); ny, nx = 14, 12; y, x = np.mgrid[0:1024, 0:1024] / 1024; r = np.floor(y * ny).astype(int); u = x * nx + .5 * (r % 2); c = np.floor(u).astype(int) % nx; fy, fx = y * ny % 1, u % 1
    b = q.uniform(.76, 1.24, (ny, nx)); h = q.uniform(-.07, .07, (ny, nx)); lift = np.clip(fy / .16, 0, 1) * .45 + .55; gap = np.clip(np.minimum(fx, 1 - fx) / .06, 0, 1) * .3 + .7; k = (b[r, c] * lift * gap)[..., None]; a[..., :3] *= k * np.stack([1 + h[r, c], np.ones_like(x), 1 - h[r, c]], -1); a[..., 3] = 1; im.pixels.foreach_set(np.clip(a, 0, 1).ravel()); im.update(); return im
for n, e in (('roof', 1024), ('roof~', 256)):
    im = roof_picture(); s = f'CITY.tex("{n}","data:image/webp;base64,' + base64.b64encode(picture(im, e, e, 78)).decode() + '");\n'; bpy.data.images.remove(im); g = np.ones(e * e * 4, np.float32); g.reshape(-1, 4)[:, :2] = .502; im = bpy.data.images.new('flat', 64, 64); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(g[:64 * 64 * 4]); im.update(); s += f'CITY.tex("{n.replace("roof", "roof_n")}","data:image/webp;base64,' + base64.b64encode(picture(im, e // 2 if e > 256 else e, e // 2 if e > 256 else e, 80)).decode() + '");\n'; bpy.data.images.remove(im); open(f'{HERE}/web/tex_{n.replace("~", "_small")}.js', 'w').write(s)
def shade_map(n, w, h, cell=.5):  # soft shading of the full ground, smoothed on to a picture-sized grid
    gi = MATS.index(n); W_, H_ = (95, 77) if n == 'ground' else (97.5, 77) if n == 'ground2' else (lambda b: (b[2] - b[0], b[3] - b[1]))(plan.bounds({'ground3': 'mill', 'ground4': 'raven', 'ground5': 'plaza', 'ground6': 'cut', 'ground7': 'mound', 'ground8': 'gate', 'ground9': 'garth', 'ground10': 'out', 'ground11': 'scant', 'ground12': 'quarry', 'ground13': 'ring', 'ground14': 'isle', 'ground15': 'tum', 'ground16': 'snail', 'ground17': 'tall', 'ground18': 'span', 'ground19': 'fare'}[n])); nx, ny = int(W_ / cell), int(H_ / cell); s, t = np.zeros((ny, nx)), np.zeros((ny, nx))
    for (key, lod), L in chunk.items():
        for _, _, g in L if lod == 'full' else ():
            ok = g['m'] == gi; u, v, a = g['u'][ok, 0] / 32000, g['u'][ok, 1] / 32000, g['c'][ok, 3] / 63; ix, iy = np.clip((u * nx).astype(int), 0, nx - 1), np.clip((v * ny).astype(int), 0, ny - 1); np.add.at(s, (iy, ix), a); np.add.at(t, (iy, ix), 1)
    for _ in range(3): s, t = [(4 * z + np.roll(z, 1, 0) + np.roll(z, -1, 0) + np.roll(z, 1, 1) + np.roll(z, -1, 1)) / 8 for z in (s, t)]
    a = np.where(t > 1e-4, s / np.maximum(t, 1e-4), 1); fx, fy = np.clip((np.arange(w) + .5) / w * nx - .5, 0, nx - 1.01), np.clip((np.arange(h) + .5) / h * ny - .5, 0, ny - 1.01); i, j = fx.astype(int), fy.astype(int); fx, fy = (fx - i)[None], (fy - j)[:, None]; return (a[j][:, i] * (1 - fx) + a[j][:, i + 1] * fx) * (1 - fy) + (a[j + 1][:, i] * (1 - fx) + a[j + 1][:, i + 1] * fx) * fy
for key, n in GN.items():
    for suf in ('', '_n'): im = load(n + suf, bool(suf)); w, h = im.size; write(f'tex_{n}{suf}', f'CITY.tex("{n}{suf}","data:image/webp;base64,', picture(im, w, h, 74 if not suf else 66)); bpy.data.images.remove(im)
    im = load(n); w, h = im.size; e = 1024 / max(w, h); w, h = round(w * e), round(h * e); im.scale(w, h); p = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(p); p = p.reshape(h, w, 4); p[..., :3] *= ((1 - .42 * (1 - shade_map(n, w, h))) ** (1 / 2.2))[..., None]; im.pixels.foreach_set(p.ravel()); im.update(); write(f'tex_{n}~'.replace('~', '_small'), f'CITY.tex("{n}~","data:image/webp;base64,', picture(im, w, h, 72)); bpy.data.images.remove(im)
# places: which meshes light up together, and which way each front door looks
GROUP = [(r'Lane tenement', r'Lane tenement'), (r'Wallside', r'Wallside'), (r'Lantern Court', r'Lantern Court'), (r'Gilded Griffin$', r'Griffin lean-to'), (r'Wheelside', r'Wheelside'), (r'Duckboard Row', r'Duckboard Row'), (r'Scholars Row', r'Scholars Row'), (r'Drowned Saint', r'Leaning tower'), (r'College tower', r'Grey College hall|Cloister')]
out = []
for p in places:
    q = {k: (round(float(v), 2) if isinstance(v, (float, np.floating)) else v) for k, v in p.items() if k != 'obj'}; own_ = [i for i, o in enumerate(objs) if o['n'] == p['obj'] or any(re.match(a, p['obj']) and re.match(b, o['n']) for a, b in GROUP)]; q['o'] = own_
    if p['blk'] in 'ab':  # the first two blocks stand square to the map
        lx = p['dx'] - (crown.X0 if p['blk'] == 'b' else 0); vx, vy = p['x'] - p['dx'], p['y'] - p['dy']; vx, vy = (.4, 1) if math.hypot(vx, vy) < 1 else (vx, vy); q['yaw'] = int(math.floor(math.atan2(vx, vy) / math.pi * 2 + .5)) * 90; q['inner'] = bool(9 < lx < 71 and 9 < p['dy'] < 51)
    out.append(q)
def frame_(key): return frame0_(key) + ([[round(q[0], 1), round(q[1], 1), -10] for q in plan.REGIONS['quarry'][::40]] if key == 'k' else [])  # the quarry block has a deep edge
def frame0_(key):  # points that a view of the block has to take in: its street edge at ground level, its corners at roof level
    if key in 'ab': x = crown.X0 if key == 'b' else 0; return [[x - 7, -11, 0], [x + 87, -11, 0], [x + 87, 66, 0], [x - 7, 66, 0]] + [[x + a, b, 15] for a in (0, 80) for b in (0, 60)]
    if key in 'lmnoqrt': return [[round(q[0], 1), round(q[1], 1), 0] for q in plan.REGIONS[dict(l='ring', m='isle', n='tum', o='snail', q='tall', r='span', t='fare')[key]][::24]] + [[round(p['x'], 1), round(p['y'], 1), p['z'] + 2] for p in places if p['blk'] == key]
    if key == 'j': return [[round(q[0], 1), round(q[1], 1), 0] for q in plan.REGIONS['scant'][::24]] + [[round(v, 1) for v in plan.scant((a, b, 14))] for a in (0, 84) for b in (2, 58)]
    if key == 'i': return [[round(q[0], 1), round(q[1], 1), 0] for q in plan.REGIONS['out'][::24]] + [[round(v, 1) for v in plan.outside((a, b, 12))] for a in (2, 182) for b in (-4, -64)]
    f, w, h, r = dict(c=(plan.millrace, plan.MW, plan.MH, 'mill'), d=(plan.ravens, plan.RW, plan.RH, 'raven'), e=(plan.cutwater, plan.EW, plan.EH, 'cut'), f=(plan.kingsbarrow, plan.FW, plan.FH, 'mound'), g=(plan.oldgate, plan.GW, plan.GH, 'gate'), h=(plan.garth, plan.HW, plan.HH, 'garth'), k=(plan.quarrel, plan.QW, plan.QH, 'quarry')).get(key) or (lambda q: plan.lopside((q[0] - 15, q[1], q[2])), 30, 52, 'plaza'); return [[round(q[0], 1), round(q[1], 1), 0] for q in plan.REGIONS[r][::24]] + [[round(p['x'], 1), round(p['y'], 1), p['z'] + 3] for p in places if p['blk'] == key and p['z'] > 25] + [[round(v, 1) for v in f((a, b, 15))] for a in (0, w) for b in (0, h)]
MB = lambda *ks: round(sum(os.path.getsize(f'{HERE}/web/{f}') for f in os.listdir(f'{HERE}/web') if any(re.match(k, f) for k in ks)) / 1e6, 1)
info = dict(mats=MATS, uvs=US, blocks=[dict(k=k, n=n, f=frame_(k), g=GN[k], mb=MB(rf'{k}_full', rf'tex_{GN[k]}(_n)?\.js')) for k, n, _ in BLOCKS], ground=GN, tex=tex, surf=MB(r'tex_(?!ground|small|roof_small)'), files=files, objs=objs, places=out)
open(f'{HERE}/web/info.js', 'w').write('CITY.info(' + json.dumps(info, ensure_ascii=False, separators=(',', ':')) + ');\n')
print('WEB start', MB('info', 'tex_small', 'tex_roof_small', r'tex_ground\d*_small', r'\w_light'), 'MB  each block', {b['k']: b['mb'] for b in info['blocks']}, 'surfaces', info['surf'], 'all', MB('.*'), 'light verts', sum(f['nv'] for k, f in files.items() if 'light' in k), 'full', sum(f['nv'] for k, f in files.items() if 'full' in k), round(time.time() - t0, 1), 's', flush=True)
