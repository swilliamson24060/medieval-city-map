// The Old City map: draws the model exported from Blender. Plain WebGL2, no libraries, works offline.
// Opens with a light version of every block. A block's full detail is fetched the first time somebody goes into it,
// and the light version stays on screen until it has arrived. The list of blocks and files comes from web/info.js.
{
const $ = s => document.querySelector(s), cv = $('#c'), still = matchMedia('(prefers-reduced-motion:reduce)').matches;
const KIND = {
  'Food and drink': ['--food', 'M6 4h9v13a3 3 0 0 1-3 3H9a3 3 0 0 1-3-3zM15 8h3v6h-3'],
  'Shops': ['--shop', 'M5 9h14l-1 11H6zM9 9V7a3 3 0 0 1 6 0v2'],
  'Services': ['--serv', 'M12 3l7 3v6c0 5-4 8-7 9-3-1-7-4-7-9V6z'],
  'Lodging': ['--lodg', 'M4 19v-8l8-7 8 7v8zM10 19v-5h4v5'],
  'Streets and landmarks': ['--land', 'M12 3l2.6 6 6.4.6-4.9 4.2 1.5 6.2L12 16.7 6.400 20l1.500-6.200L3 9.600 9.400 9z']
};
const icon = k => { const s = document.createElementNS('http://www.w3.org/2000/svg', 'svg'), p = document.createElementNS('http://www.w3.org/2000/svg', 'path'); s.setAttribute('viewBox', '0 0 24 24'); s.setAttribute('aria-hidden', 'true'); p.setAttribute('d', KIND[k][1]); s.append(p); return s; };
const el = (t, c, x) => { const e = document.createElement(t); if (c) e.className = c; if (x != null) e.textContent = x; return e; };
const fail = m => { $('#msg').textContent = m; $('#bar').hidden = true; };

// ---------- loading
let info; const imgs = {}, zip = {}, LAYERS = ['plaster', 'stone', 'brick', 'wood', 'tile', 'thatch', 'leaf', 'cloth', 'roof'];
const bytes = s => { if (Uint8Array.fromBase64) return Uint8Array.fromBase64(s); const b = atob(s), a = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) a[i] = b.charCodeAt(i); return a; };
window.CITY = { info(j) { info = j; }, geo(k, i, s) { (zip[k] ||= [])[i] = bytes(s); }, tex(n, u) { const im = new Image(); im.src = u; imgs[n] = im; } };
const script = u => new Promise((ok, no) => { const s = document.createElement('script'); s.src = u; s.onload = () => { s.remove(); ok(); }; s.onerror = () => { s.remove(); no(new Error(u)); }; document.body.append(s); });
async function fetchAll(files, tick) { let next = 0, n = 0; const lane = async () => { while (next < files.length) { await script(`web/${files[next++]}.js`); tick(++n / files.length); } }; await Promise.all([lane(), lane(), lane(), lane()]); }
const decoded = names => Promise.all(names.map(n => imgs[n].decode()));
// neighbouring values are stored as differences, low and high bytes apart, then gzipped (see web_export.py)
async function unpack(key) {
  const f = info.files[key], z = new Uint8Array(await new Response(new Blob(zip[key]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()), N = f.nv, M = f.ni; delete zip[key];
  const v = new Uint8Array(N * 16), w = new Uint16Array(v.buffer), ix = new Uint16Array(M); let at = 0;
  for (const slot of [0, 1, 2, 4, 5]) { let a = 0; for (let i = 0, o = slot; i < N; i++, o += 8) { const q = z[at + i] | z[at + N + i] << 8; a = a + (q >>> 1 ^ -(q & 1)) & 65535; w[o] = a; } at += 2 * N; }
  for (let i = 0; i < N; i++) w[i * 8 + 3] = z[at + i]; at += N;
  for (let k = 12; k < 16; k++) { let a = 0; for (let i = 0, o = k; i < N; i++, o += 16) { a = a + z[at + i] & 63; v[o] = Math.round(a * 255 / 63); } at += N; }
  let i = 0; for (const r of f.o) { let top = 0; for (const e = i + r[2]; i < e; i++) { const q = top - (z[at + i] | z[at + M + i] << 8); ix[i] = q; if (q >= top) top = q + 1; } }
  return { v, ix, f };
}

// ---------- small matrix helpers, column major
const mul = (a, b) => { const o = new Float32Array(16); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) o[c * 4 + r] = a[r] * b[c * 4] + a[4 + r] * b[c * 4 + 1] + a[8 + r] * b[c * 4 + 2] + a[12 + r] * b[c * 4 + 3]; return o; };
const norm = a => { const l = Math.hypot(...a) || 1; return a.map(v => v / l); }, cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const look = (e, t, u) => { const z = norm([e[0] - t[0], e[1] - t[1], e[2] - t[2]]), x = norm(cross(u, z)), y = cross(z, x); return new Float32Array([x[0], y[0], z[0], 0, x[1], y[1], z[1], 0, x[2], y[2], z[2], 0, -dot(x, e), -dot(y, e), -dot(z, e), 1]); };

const VS = `#version 300 es
precision highp float; layout(location=0) in vec3 p; layout(location=1) in uint m; layout(location=2) in ivec2 u; layout(location=3) in vec4 c;
uniform mat4 vp, sm; uniform vec3 lo, ex; uniform float us[NUS]; out vec3 w; out vec2 uv; out vec4 col; out vec4 sp; flat out uint mt;
void main(){ w = lo + p * ex; mt = m; uv = vec2(u) / us[m]; col = vec4(pow(c.rgb, vec3(2.2)), c.a); sp = sm * vec4(w, 1.); gl_Position = vp * vec4(w, 1.); }`;
const FS = `#version 300 es
precision highp float; precision highp sampler2DArray; precision highp sampler2DShadow; in vec3 w; in vec2 uv; in vec4 col; in vec4 sp; flat in uint mt; out vec4 o;
uniform sampler2DArray ta, tn; uniform sampler2D ga, gn; uniform sampler2DShadow sh; uniform vec3 eye, sun; uniform float sel, bias; uniform vec2 tx;
vec3 bump(vec3 n, vec3 q, vec3 t){ vec3 a = dFdx(w), b = dFdy(w); vec2 c = dFdx(q.xy), d = dFdy(q.xy); vec3 bp = cross(b, n), ap = cross(n, a); vec3 T = bp * c.x + ap * d.x, B = bp * c.y + ap * d.y; float k = inversesqrt(max(max(dot(T, T), dot(B, B)), 1e-20)); return normalize(T * k * t.x + B * k * t.y + n * t.z); }
float shade(vec3 n){ vec3 s = sp.xyz * .5 + .5; s.z -= bias; float r = 0.; for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) r += texture(sh, vec3(s.xy + vec2(x, y) * 1.1 * tx, s.z)); return r / 9.; }
void main(){
  vec3 g = normalize(cross(dFdx(w), dFdy(w))), V = normalize(eye - w); if (dot(g, V) < 0.) g = -g; vec3 n = g, a = col.rgb; float spec = 0.;
  if (mt < 8u || mt == ROOF) { float l = mt == ROOF ? 8. : float(mt); a *= texture(ta, vec3(uv, l)).rgb; vec3 t = texture(tn, vec3(uv, l)).xyz * 2. - 1.; t.xy *= .9; n = bump(g, vec3(uv, 0.), t); }
  else if (mt == 12u || mt > 13u) { vec2 q = vec2(uv.x, 1. - uv.y); a *= texture(ga, q).rgb; vec3 t = texture(gn, q).xyz * 2. - 1.; n = normalize(vec3(t.xy * 1.1, t.z)); }
  if (mt == 9u) spec = .35; if (mt == 13u) { spec = .3; n = vec3(0, 0, 1); } if (mt == 8u) spec = .12;
  float ao = mt == 12u || (mt > 13u && mt != ROOF) ? mix(.25, 1., col.a) : .12 + .88 * col.a, L = max(dot(n, sun), 0.) * step(0., dot(g, sun)); L *= L > 0. ? shade(g) : 1.;
  vec3 sky = vec3(.62, .69, .82) * 1.25, gnd = vec3(.42, .35, .27) * .8, c = a * (mix(gnd, sky, n.z * .5 + .5) * ao * (sel > .5 ? 1.9 : 1.4) + vec3(1., .88, .74) * 2.25 * L);
  vec3 R = reflect(-V, n); float F = spec * (.25 + .75 * pow(1. - max(dot(n, V), 0.), 4.)); c = mix(c, mix(vec3(.30, .27, .24), vec3(.75, .8, .88), smoothstep(-.1, .6, R.z)) * (.4 + .6 * col.a), F); c += spec * L * pow(max(dot(R, sun), 0.), 90.) * 3.;
  if (mt == 11u) c = col.rgb * 1.7; if (mt == 10u) c = col.rgb * .6;
  if (sel > .5) c = c * 1.22 + .006; else if (sel < -.5) { float l = dot(c, vec3(.3, .59, .11)); c = mix(c, vec3(l), .45) * .66; }
  c = mix(c, vec3(dot(c, vec3(.3, .59, .11))) * vec3(1.03, 1., .95), .34) * .74; c = (c * (2.51 * c + .03)) / (c * (2.43 * c + .59) + .14); o = vec4(pow(clamp(c, 0., 1.), vec3(1. / 2.2)), 1.);
}`;
const VD = `#version 300 es
precision highp float; layout(location=0) in vec3 p; uniform mat4 vp; uniform vec3 lo, ex; void main(){ gl_Position = vp * vec4(lo + p * ex, 1.); }`;
const FD = `#version 300 es
precision highp float; uniform vec4 id; out vec4 o; void main(){ o = id; }`;

let gl, prog, dep, U, D, W = 1, HH = 1, dpr = 1, dirty = true, picked = null, chosen = -1, filter = null, query = '', showNames = true, clean = false, idle = 0, mode = 'all', near = false, all = false, vis = [], aniso, SW, SH, shFbo, shMat, pickFbo, SUN = norm([-.472, -.604, .643]);
const link = (v, f) => { const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]) { const h = gl.createShader(t); gl.shaderSource(h, s); gl.compileShader(h); if (!gl.getShaderParameter(h, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(h)); gl.attachShader(p, h); } gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(p)); return p; };
const uni = p => { const o = {}; for (let i = 0, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i < n; i++) { const k = gl.getActiveUniform(p, i).name.replace('[0]', ''); o[k] = gl.getUniformLocation(p, k); } return o; };

const part = {}, ground = {}, jobs = {};  // what is on the graphics card: part['c' + 'light' or 'full'], ground[name]
function upload({ v, ix, f }) { // one vertex buffer and one index buffer for each file, one range for each object
  const vb = gl.createBuffer(), ib = gl.createBuffer(), of = {}; gl.bindVertexArray(null); gl.bindBuffer(gl.ARRAY_BUFFER, vb); gl.bufferData(gl.ARRAY_BUFFER, v, gl.STATIC_DRAW); let nv = 0, ni = 0;
  f.o.forEach(([o, a, b, lo, st], k) => { const q = gl.createVertexArray(), s = nv * 16; gl.bindVertexArray(q); gl.bindBuffer(gl.ARRAY_BUFFER, vb); for (let j = 0; j < 4; j++) gl.enableVertexAttribArray(j); gl.vertexAttribPointer(0, 3, gl.UNSIGNED_SHORT, false, 16, s); gl.vertexAttribIPointer(1, 1, gl.UNSIGNED_SHORT, 16, s + 6); gl.vertexAttribIPointer(2, 2, gl.SHORT, 16, s + 8); gl.vertexAttribPointer(3, 4, gl.UNSIGNED_BYTE, true, 16, s + 12); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ib); if (!k) gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, ix, gl.STATIC_DRAW); of[o] = { q, n: b, at: ni * 2, lo, st }; nv += a; ni += b; });
  gl.bindVertexArray(null); return { of, vb, ib };
}
const fine = t => { gl.generateMipmap(t); gl.texParameteri(t, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); if (aniso) gl.texParameterf(t, aniso.TEXTURE_MAX_ANISOTROPY_EXT, 8); };
function surfaces(end, a, b) { // wall and roof pictures, as two stacks
  for (const [unit, suf, size, fmt] of [[0, '', a, gl.SRGB8_ALPHA8], [1, '_n', b, gl.RGBA8]]) { gl.activeTexture(gl.TEXTURE0 + unit); const old = gl.getParameter(gl.TEXTURE_BINDING_2D_ARRAY); if (old) gl.deleteTexture(old); gl.bindTexture(gl.TEXTURE_2D_ARRAY, gl.createTexture()); gl.texStorage3D(gl.TEXTURE_2D_ARRAY, Math.log2(size) + 1, fmt, size, size, LAYERS.length); LAYERS.forEach((n, i) => { gl.texSubImage3D(gl.TEXTURE_2D_ARRAY, 0, 0, 0, i, size, size, 1, gl.RGBA, gl.UNSIGNED_BYTE, imgs[n + suf + end]); delete imgs[n + suf + end]; }); fine(gl.TEXTURE_2D_ARRAY); }
}
function flat(im, fmt) { const max = Math.min(narrow() ? 2048 : 8192, gl.getParameter(gl.MAX_TEXTURE_SIZE)), t = gl.createTexture(); if (im.width > max) { const k = document.createElement('canvas'); k.width = max; k.height = im.height * max / im.width | 0; k.getContext('2d').drawImage(im, 0, 0, k.width, k.height); im = k; } gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, fmt, gl.RGBA, gl.UNSIGNED_BYTE, im); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); fine(gl.TEXTURE_2D); return t; }
let level; // a flat normal map for the small ground pictures
function setup() {
  prog = link(VS.replace('NUS', info.uvs.length), FS.replaceAll('ROOF', info.mats.indexOf('roof') + 'u')); dep = link(VD, FD); U = uni(prog); D = uni(dep); aniso = gl.getExtension('EXT_texture_filter_anisotropic'); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); surfaces('~', 256, 256);
  const one = document.createElement('canvas'); one.width = one.height = 1; const x = one.getContext('2d'); x.fillStyle = 'rgb(128,128,255)'; x.fillRect(0, 0, 1, 1); level = flat(one, gl.RGBA8); for (const n of Object.values(info.ground)) ground[n] = { small: flat(imgs[n + '~'], gl.SRGB8_ALPHA8) };
  const top = gl.getParameter(gl.MAX_TEXTURE_SIZE), st = gl.createTexture(); SW = Math.min(narrow() ? 4096 : 6144, top); SH = Math.min(narrow() ? 3072 : 4096, top); gl.activeTexture(gl.TEXTURE4); gl.bindTexture(gl.TEXTURE_2D, st); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.DEPTH_COMPONENT24, SW, SH); for (const [k, v] of [[gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
  shFbo = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, shFbo); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, st, 0); gl.drawBuffers([gl.NONE]); gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.enable(gl.DEPTH_TEST);
  gl.useProgram(prog); gl.uniform1i(U.ta, 0); gl.uniform1i(U.tn, 1); gl.uniform1i(U.ga, 2); gl.uniform1i(U.gn, 3); gl.uniform1i(U.sh, 4); gl.uniform2f(U.tx, 1 / SW, 1 / SH); gl.uniform1fv(U.us, info.uvs); gl.uniform3fv(U.sun, SUN);
  pickFbo = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, pickFbo); const rc = gl.createRenderbuffer(), rd = gl.createRenderbuffer(); gl.bindRenderbuffer(gl.RENDERBUFFER, rc); gl.renderbufferStorage(gl.RENDERBUFFER, gl.RGBA8, 1, 1); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.RENDERBUFFER, rc); gl.bindRenderbuffer(gl.RENDERBUFFER, rd); gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT24, 1, 1); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, rd); gl.bindFramebuffer(gl.FRAMEBUFFER, null);
}

// ---------- full detail, one block at a time
let sharp = null, street = null; const block = k => info.blocks.find(b => b.k === k), has = k => !!part[k + 'full'];
// the larger wall and roof pictures, and the street between the first two blocks, are shared: loaded once, whoever asks first
const surf = tick => sharp ||= (async () => { await fetchAll(LAYERS.flatMap(n => n === 'roof' ? ['tex_roof'] : [`tex_${n}`, `tex_${n}_n`]), tick); await decoded(LAYERS.flatMap(n => [n, n + '_n'])); surfaces('', 1024, 512); })().catch(e => { sharp = null; throw e; });
const lane = () => street ||= (async () => { await fetchAll(full('s'), () => {}); part.sfull = upload(await unpack('sfull')); })().catch(e => { street = null; delete zip.sfull; throw e; });
const full = k => [...Array(info.files[k + 'full'].n).keys()].map(i => `${k}_full${i}`);
function need(k) {
  if (jobs[k]) return jobs[k].go; const job = jobs[k] = { n: 0 }, g = info.ground[k], w = sharp ? 0 : .4;
  job.go = (async () => {
    let x = 0, y = 0; const told = () => { job.n = x * w + y * (1 - w); chip(); };
    await Promise.all([surf(v => { x = v; told(); }), 'ab'.includes(k) && lane(), fetchAll([...full(k), `tex_${g}`, `tex_${g}_n`], v => { y = v; told(); })]);
    await decoded([g, g + '_n']); part[k + 'full'] = upload(await unpack(k + 'full'));
    Object.assign(ground[g], { c: flat(imgs[g], gl.SRGB8_ALPHA8), n: flat(imgs[g + '_n'], gl.RGBA8) }); delete imgs[g]; delete imgs[g + '_n']; job.done = true;
    if (narrow()) for (const b of info.blocks) if (b.k !== k && has(b.k) && b.k !== mode) drop(b.k); // phones keep one block at a time
    refresh();
  })().catch(e => { console.error(e); delete jobs[k]; delete zip[k + 'full']; bad = k; }).finally(chip);
  bad = null; chip(); return job.go;
}
function drop(k) { const p = part[k + 'full'], g = ground[info.ground[k]]; for (const o of Object.values(p.of)) gl.deleteVertexArray(o.q); gl.deleteBuffer(p.vb); gl.deleteBuffer(p.ib); gl.deleteTexture(g.c); gl.deleteTexture(g.n); g.c = g.n = null; delete part[k + 'full']; delete jobs[k]; }
let bad = null;
function chip() { // says what is still on its way
  const w = Object.entries(jobs).filter(([, j]) => !j.done), e = $('#chip'); e.hidden = !w.length && !bad; if (e.hidden) return; $('#again').hidden = !bad; $('#got').hidden = !!bad;
  $('#what').textContent = bad ? 'The full detail did not load. This is the light version.' : w.length > 1 ? 'Loading full detail' : `Loading full detail of ${block(w[0][0]).n}`; if (!bad) $('#got').value = w.reduce((s, [, j]) => s + j.n, 0) / w.length;
}

// what is on show: every block, or the one chosen, with its neighbours if wanted
function refresh() {
  const on = k => mode === 'all' || near || mode === k, s = on('a') || on('b'), first = on('a') && (mode === 'a' || !on('b')); vis = [];
  const seen = k => ({ 'a!': on('a') && !on('b'), 'b!': on('b') && !on('a'), s, s1: s && first, s2: s && !first })[k] ?? on(k);
  info.objs.forEach((o, i) => { if (!seen(o.k)) return; const k = o.k[0], r = part[k + 'full'] || part[k + 'light'], d = r.of[i]; if (d) vis.push({ i, o, d }); }); shadows();
}
function shadows() { // the sun never moves, so its shadows are drawn once for each choice of blocks
  const v = look(SUN, [0, 0, 0], cross(SUN, [1, 0, 0])), lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
  for (const { o } of vis) for (let i = 0; i < 8; i++) { const p = [0, 1, 2].map(k => o.b[i >> k & 1][k]); for (let k = 0; k < 3; k++) { const q = v[k] * p[0] + v[4 + k] * p[1] + v[8 + k] * p[2] + v[12 + k]; lo[k] = Math.min(lo[k], q); hi[k] = Math.max(hi[k], q); } }
  lo[2] -= 2; hi[2] += 2; const e = hi.map((h, k) => h - lo[k]), c = hi.map((h, k) => h + lo[k]); shMat = mul(new Float32Array([2 / e[0], 0, 0, 0, 0, 2 / e[1], 0, 0, 0, 0, -2 / e[2], 0, -c[0] / e[0], -c[1] / e[1], c[2] / e[2], 1]), v);
  gl.bindFramebuffer(gl.FRAMEBUFFER, shFbo); gl.viewport(0, 0, SW, SH); gl.clear(gl.DEPTH_BUFFER_BIT); gl.useProgram(dep); common(D, shMat); gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(1.5, 2); for (const t of vis) draw(t, D); gl.disable(gl.POLYGON_OFFSET_FILL); gl.bindFramebuffer(gl.FRAMEBUFFER, null);
  gl.useProgram(prog); gl.uniformMatrix4fv(U.sm, false, shMat); gl.uniform1f(U.bias, .18 / e[2]); dirty = true;
}
const common = (u, m) => gl.uniformMatrix4fv(u.vp, false, m);
const draw = ({ d }, u) => { gl.uniform3fv(u.lo, d.lo); gl.uniform3fv(u.ex, d.st); gl.bindVertexArray(d.q); gl.drawElements(gl.TRIANGLES, d.n, gl.UNSIGNED_SHORT, d.at); };

// ---------- camera
let cam = { x: 84, y: 27, z: 3, yaw: 28, pit: 40, d: 200 }, goal = null, eye = [0, 0, 0], VP;
const narrow = () => innerWidth <= 820, insets = () => clean ? { l: 0, b: 0 } : narrow() ? { l: 0, b: $('#side').classList.contains('up') ? $('#side').offsetHeight : $('#card').hidden ? innerHeight - ($('#extra').hidden ? $('#blocks') : $('#extra')).offsetTop + 8 : $('#card').offsetHeight + 12 } : { l: 330, b: 0 };
function view() {
  const a = cam.yaw * Math.PI / 180, p = cam.pit * Math.PI / 180, f = [Math.sin(a) * Math.cos(p), Math.cos(a) * Math.cos(p), -Math.sin(p)]; eye = [cam.x - f[0] * cam.d, cam.y - f[1] * cam.d, cam.z - f[2] * cam.d];
  const n = Math.max(.5, cam.d * .06), r = cam.d + 500, t = 1 / Math.tan(.34), as = innerWidth / innerHeight, q = insets(), ox = q.l / innerWidth, oy = q.b / innerHeight, up = [Math.sin(a), Math.cos(a), .05];
  return VP = mul(new Float32Array([t / as, 0, 0, 0, 0, t, 0, 0, -ox, -oy, -(r + n) / (r - n), -1, 0, 0, -2 * r * n / (r - n), 0]), look(eye, [cam.x, cam.y, cam.z], up));
}
const frames = () => info.blocks.filter(b => mode === 'all' || b.k === mode).flatMap(b => b.f);
const clampCam = c => { const F = frames(), X = F.map(p => p[0]), Y = F.map(p => p[1]); c.x = Math.max(Math.min(...X), Math.min(Math.max(...X), c.x)); c.y = Math.max(Math.min(...Y), Math.min(Math.max(...Y), c.y)); c.pit = Math.max(9, Math.min(89, c.pit)); c.d = Math.max(14, Math.min(1600, c.d)); return c; };
const fly = g => { g = clampCam({ ...cam, ...g }); let dy = ((g.yaw - cam.yaw + 540) % 360 + 360) % 360 - 180; g.yaw = cam.yaw + dy; if (still) { cam = g; goal = null; } else goal = { from: { ...cam }, to: g, t: performance.now(), ms: 900 }; dirty = true; };
const nudge = f => { goal = null; f(cam); clampCam(cam); dirty = true; };

// the closest, centred view that still takes in everything on show
function whole(pit, yaw) {
  const keep = cam, P = frames(), mid = k => (Math.min(...P.map(p => p[k])) + Math.max(...P.map(p => p[k]))) / 2, n = insets(), l = n.l / innerWidth + .02, r = 1 - (narrow() ? .02 : .055), t = clean ? .03 : .1, b = 1 - n.b / innerHeight - .03;
  cam = { x: mid(0), y: mid(1), z: 3, yaw, pit, d: 300 };
  for (let i = 0; i < 14; i++) { view(); const q = P.map(p => project(...p)), u = q.map(v => v[0]), v = q.map(v => v[1]), L = Math.min(...u), R = Math.max(...u), T = Math.min(...v), B = Math.max(...v); pan(((l + r) - (L + R)) / 2 * innerWidth, ((t + b) - (T + B)) / 2 * innerHeight); cam.d *= Math.max((R - L) / (r - l), (B - T) / (b - t)) ** .9; }
  const best = clampCam(cam); cam = keep; return best;
}
const home = () => whole((mode === 'all' ? 44 : 40) + (narrow() ? 18 : 0), mode !== 'all' ? 28 : innerHeight > innerWidth ? 78 : 24);

// ---------- places. 'p' is the square: it is drawn with its neighbours round it, unless they are switched off
const pins = [], kinds = [], tags = []; const here = p => mode === 'all' || mode === p.blk, matches = p => (!filter || p.kind === filter) && (!query || (p.name + ' ' + p.kind + ' ' + p.text).toLowerCase().includes(query));
function places() {
  const P = info.places; P.forEach((p, i) => { const b = el('button', 'pin'), d = el('i'); b.style.setProperty('--c', `var(${KIND[p.kind][0]})`); b.setAttribute('aria-label', p.name); d.append(icon(p.kind)); b.append(d, el('span', '', p.name)); b.onclick = () => choose(i); b.tabIndex = -1; $('#pins').append(b); pins.push({ p, b, w: 0 }); });
  for (const k in KIND) { const b = el('button'), t = el('span'); kinds.push([k, t]); b.style.setProperty('--c', `var(${KIND[k][0]})`); b.setAttribute('aria-pressed', 'false'); b.append(icon(k), t); b.onclick = () => { filter = filter === k ? null : k; for (const c of $('#kinds').children) c.setAttribute('aria-pressed', String(c === b && !!filter)); list(); }; $('#kinds').append(b); }
  for (const b of [{ k: 'all', n: 'Whole city' }, ...info.blocks]) { const e = el('button', '', b.n); e.dataset.m = b.k; $('#blocks').append(e); if (b.k === 'all') continue; const t = el('button', 'tag', b.n), F = b.f.slice(-4); t.onclick = () => show(b.k); t.tabIndex = -1; $('#pins').append(t); tags.push({ k: b.k, t, at: [0, 1].map(j => F.reduce((s, p) => s + p[j] / 4, 0)) }); }
  title(); list();
}
const count = n => ['No', 'One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine', 'Ten', 'Eleven', 'Twelve', 'Thirteen', 'Fourteen', 'Fifteen', 'Sixteen'][n] || String(n);
function title() {
  const b = block(mode); $('h1').textContent = b ? b.n : 'The Old City'; $('header p').textContent = b ? mode === 'p' ? 'The city’s main square. The middle of the city is somewhere else.' : mode === 'i' ? 'The suburb outside the city wall. If an army comes, this burns first.' : mode === 'j' ? 'The south-west corner, where the city wall slowly gives up.' : mode === 'k' ? 'Houses round the old quarry. Half the city was dug out of this hole.' : mode === 'l' ? 'An old arena with houses built into it. The lions left. The queue did not.' : mode === 'm' ? 'An island in the river. On older maps it is further upstream.' : mode === 'n' ? 'A hill with a stream down it and houses up it. Bring a hat, and somebody to push.' : mode === 'o' ? 'One street, coiled up like a snail. You cannot get lost, but you can get dizzy.' : mode === 'q' ? 'Two families, and one long argument in stone. Mind your head.' : mode === 'r' ? 'A crooked old bridge with houses on it. Nobody is sure which bank it belongs to.' : mode === 't' ? 'The suburb outside the queen’s gate, tidied up for one visit. The city says goodbye here, and sells you things you forgot.' : 'One block of a crowded old city, and the streets around it.' : `${count(info.blocks.length - 3)} blocks of a crowded old city, the lopsided square they share, and the two suburbs outside its gates.`;
  for (const [k, t] of kinds) { const n = info.places.filter(p => p.kind === k && here(p)).length; t.textContent = `${k} (${n})`; t.parentNode.hidden = !n && filter !== k; } for (const e of $('#blocks').children) { const on = e.dataset.m === mode; e.setAttribute('aria-pressed', String(on)); if (on) $('#blocks').scrollLeft = e.offsetLeft - ($('#blocks').clientWidth - e.offsetWidth) / 2; }
  $('#hint span').textContent = b ? 'Click any building to see what it is.' : 'Click a block or the square to go in.'; extra();
}
function extra() { // one more choice, depending on the view
  const e = $('#extra'), rest = info.blocks.filter(b => !has(b.k)), mb = info.blocks.filter(b => !has(b.k)).reduce((s, b) => s + b.mb, 0) + (sharp ? 0 : info.surf);
  e.hidden = mode === 'all' ? narrow() || !rest.length || all : false; e.textContent = mode === 'all' ? `Load full detail everywhere (${Math.round(mb)} MB)` : 'Show neighbouring blocks'; if (mode === 'all') e.removeAttribute('aria-pressed'); else e.setAttribute('aria-pressed', String(near));
  e.style.top = narrow() ? '' : $('#blocks').offsetTop + $('#blocks').offsetHeight + 8 + 'px'; // the picker takes a second row when the window is not wide
}
function show(m, stay) { if (m === mode) { if (!stay) act.home(); return; } near = m === 'p' || (near && m !== 'all' && mode !== 'p'); mode = m; title(); choose(-1); refresh(); if (m !== 'all') need(m); if (!stay) fly(home()); }
function list() {
  const L = $('#list'); L.replaceChildren(); let n = 0; const quiet = mode === 'all' && !query && !filter;
  info.places.map((p, i) => [p, i]).sort((a, b) => a[0].name.replace(/^The /, '').localeCompare(b[0].name.replace(/^The /, ''))).forEach(([p, i]) => { const ok = matches(p) && here(p); pins[i].b.classList.toggle('off', !ok || (quiet && !p.mark)); if (!ok) return; n++; const li = el('li'), b = el('button', '', ''); b.style.setProperty('--c', `var(${KIND[p.kind][0]})`); b.append(icon(p.kind), el('span', '', p.name)); if (mode === 'all') b.append(el('small', '', block(p.blk).n)); b.setAttribute('aria-current', String(i === chosen)); b.onclick = () => choose(i, true); li.append(b); L.append(li); });
  const far = query ? info.places.filter(p => matches(p) && !here(p)).length : 0, M = $('#more'); M.hidden = !far; L.hidden = !n; M.textContent = `Show ${far}${n ? ' more' : ''} in other blocks`; $('#none').hidden = n + far > 0; dirty = true;
}
function choose(i, fromList) {
  chosen = i; pins.forEach((q, k) => q.b.classList.toggle('on', k === i)); if (i < 0) { picked = null; $('#card').hidden = true; $('#hint').hidden = false; list(); return; }
  const p = info.places[i], c = $('#card'); if (p.blk !== mode) { show(p.blk, true); chosen = i; pins[i].b.classList.add('on'); } picked = new Set(p.o); c.hidden = false; $('#hint').hidden = true; c.querySelector('h2').textContent = p.name; c.querySelector('b').textContent = p.kind; c.querySelector('p').textContent = p.text; if (narrow()) sheet(false); list(); if (fromList) $(`#list [aria-current=true]`)?.scrollIntoView({ block: 'nearest' });
  if (p.view) { const [yaw, pit, d, z] = p.view; fly({ x: p.x, y: p.y, z, yaw, pit, d: d * (narrow() ? 1.35 : 1) }); return; }
  const hgt = Math.min(p.z, 16), low = p.z < 6;
  fly({ x: (p.x + p.dx) / 2, y: (p.y + p.dy) / 2, z: low ? 1.5 : hgt * .36, yaw: p.yaw + (p.inner ? 0 : 14), pit: p.inner ? (low ? 70 : 50) : 27, d: (low ? 27 : 24 + hgt * 1.35) * (narrow() ? 1.35 : 1) });
}
function sheet(up) { $('#side').classList.toggle('up', up); const b = $('#open'); b.classList.toggle('x', up); b.setAttribute('aria-expanded', String(up)); b.setAttribute('aria-label', up ? 'Close the list' : 'Places'); b.querySelector('path').setAttribute('d', up ? 'M6 6l12 12M18 6L6 18' : 'M4 6h16M4 12h16M4 18h16'); if (up) $('#card').hidden = true; dirty = true; }
const project = (x, y, z) => { const m = VP, w = m[3] * x + m[7] * y + m[11] * z + m[15]; return [(m[0] * x + m[4] * y + m[8] * z + m[12]) / w * .5 + .5, .5 - (m[1] * x + m[5] * y + m[9] * z + m[13]) / w * .5, w]; };
function layout() {
  const busy = mode === 'all' && (query || filter), G = []; for (const { k, t, at } of tags) { const s = project(...at, 17), on = showNames && !busy && k !== mode && (mode === 'all' || (near && chosen < 0)) && s[2] > 0; t.hidden = !on; if (on) { const w = t.offsetWidth / 2, h = t.offsetHeight / 2; const x = Math.min(s[0] * innerWidth, innerWidth - (narrow() ? 66 : 76) - w), l = narrow() ? 6 : 336; G.push({ t, w, h, x: x > l ? Math.max(x, l + w) : x, y: s[1] * innerHeight }); } }
  for (let n = 0; n < 8; n++) for (const a of G) for (const b of G) { const o = a.h + b.h + 4 - (b.y - a.y); if (a !== b && b.y >= a.y && o > 0 && Math.abs(a.x - b.x) < a.w + b.w + 4) { a.y -= o / 2; b.y += o / 2; } } // block names never cover each other
  for (const { t, x, y } of G) t.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px) translate(-50%,-50%)`;
  const used = G.map(g => [g.x - g.w, g.y - g.h, g.x + g.w, g.y + g.h, -9]), q = pins.map((t, i) => { const s = project(t.p.x, t.p.y, t.p.z + 1); return { t, i, x: s[0] * innerWidth, y: s[1] * innerHeight - 14, w: s[2] }; }).sort((a, b) => (b.i === chosen) - (a.i === chosen) || a.w - b.w);
  for (const s of q) for (const k of [0, 1]) if (!k && !s.t.b.classList.contains('off')) used.push([s.x - 15, s.y - 15, s.x + 15, s.y + 15, s.i]);
  for (const s of q) { const b = s.t.b; b.style.transform = `translate(${s.x.toFixed(1)}px,${s.y.toFixed(1)}px)`; b.style.visibility = s.w > 0 ? '' : 'hidden'; if (b.classList.contains('off')) continue; if (!s.t.w) s.t.w = s.t.p.name.length * 7.6 + 24; const r = [s.x + 17, s.y - 13, s.x + 19 + s.t.w, s.y + 13], hit = s.i !== chosen && (!showNames || r[2] > innerWidth - (narrow() ? 4 : 70) || used.some(u => u[4] !== s.i && r[0] < u[2] && r[2] > u[0] && r[1] < u[3] && r[3] > u[1])); b.classList.toggle('quiet', hit); if (!hit) used.push([...r, s.i]); } }

// ---------- frame
function frame(now) {
  requestAnimationFrame(frame); const r = Math.min(devicePixelRatio || 1, narrow() ? 2 : 2), w = Math.round(innerWidth * r), h = Math.round(innerHeight * r); if (cv.width !== w || cv.height !== h) { cv.width = W = w; cv.height = HH = h; dirty = true; }
  if (goal) { const t = Math.min(1, (now - goal.t) / goal.ms), e = t < 0 ? 0 : t * t * (3 - 2 * t); for (const k in cam) cam[k] = goal.from[k] + (goal.to[k] - goal.from[k]) * e; if (k_far(goal)) cam.d += Math.sin(Math.PI * e) * 12; if (t >= 1) goal = null; dirty = true; }
  if (!dirty) return; dirty = false; render(); if (!clean) layout();
}
const k_far = g => Math.hypot(g.from.x - g.to.x, g.from.y - g.to.y) > 25;
function render() {
  view(); gl.viewport(0, 0, W, HH); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); gl.useProgram(prog); common(U, VP); gl.uniform3fv(U.eye, eye);
  for (const t of vis) { if (t.o.g) { const g = ground[t.o.g]; gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, g.c || g.small); gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, g.n || level); } gl.uniform1f(U.sel, !picked ? 0 : picked.has(t.i) ? 1 : t.o.n.startsWith('Ground') ? 0 : -1); draw(t, U); }
}
function pick(x, y) { // draw object numbers into a single pixel under the pointer, returns the object
  view(); const sx = W / innerWidth, px = x * sx, py = HH - y * sx, m = new Float32Array([W, 0, 0, 0, 0, HH, 0, 0, 0, 0, 1, 0, W - 2 * px, HH - 2 * py, 0, 1]); gl.bindFramebuffer(gl.FRAMEBUFFER, pickFbo); gl.viewport(0, 0, 1, 1); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); gl.useProgram(dep); common(D, mul(m, VP)); for (const t of vis) { const n = t.i + 1; gl.uniform4f(D.id, (n & 255) / 255, (n >> 8) / 255, 0, 1); draw(t, D); } const b = new Uint8Array(4); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, b); gl.bindFramebuffer(gl.FRAMEBUFFER, null); dirty = true;
  return b[0] + b[1] * 256 - 1;
}
function click(x, y) { const n = pick(x, y), k = n < 0 ? '' : info.objs[n].k[0]; if (k && k !== mode && block(k)) return show(k); choose(mode === 'all' ? -1 : info.places.findIndex(p => p.o.includes(n) && p.blk === mode)); }

// ---------- input
const pts = new Map(); let moved = 0, last = null;
const pan = (dx, dy) => { const a = cam.yaw * Math.PI / 180, k = cam.d * .68 / innerHeight, s = Math.max(.45, Math.sin(cam.pit * Math.PI / 180)); cam.x -= (Math.cos(a) * dx - Math.sin(a) * dy / s) * k; cam.y -= (-Math.sin(a) * dx - Math.cos(a) * dy / s) * k; };
cv.addEventListener('pointerdown', e => { cv.setPointerCapture(e.pointerId); pts.set(e.pointerId, [e.clientX, e.clientY]); if (pts.size === 1) moved = 0; last = null; cv.classList.add('drag'); goal = null; });
cv.addEventListener('pointermove', e => { const o = pts.get(e.pointerId); if (!o) return; const dx = e.clientX - o[0], dy = e.clientY - o[1]; pts.set(e.pointerId, [e.clientX, e.clientY]); moved += Math.abs(dx) + Math.abs(dy);
  if (pts.size === 1) nudge(c => { if (e.buttons & 6 || e.shiftKey) pan(dx, dy); else { c.yaw -= -dx * .28; c.pit += dy * .22; } });
  else if (pts.size === 2) { const [a, b] = [...pts.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]), t = Math.atan2(b[1] - a[1], b[0] - a[0]), m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]; if (last) nudge(c => { c.d *= last.d / d; let q = t - last.t; if (q > Math.PI) q -= 2 * Math.PI; if (q < -Math.PI) q += 2 * Math.PI; c.yaw -= q * 57.3; pan(m[0] - last.m[0], m[1] - last.m[1]); }); last = { d, t, m }; } });
const lift = e => { if (!pts.delete(e.pointerId)) return; last = null; if (!pts.size) { cv.classList.remove('drag'); if (e.type === 'pointerup' && moved < 6 && e.button === 0 && !clean) click(e.clientX, e.clientY); } };
cv.addEventListener('pointerup', lift); cv.addEventListener('pointercancel', lift); cv.addEventListener('contextmenu', e => e.preventDefault());
cv.addEventListener('wheel', e => { e.preventDefault(); nudge(c => c.d *= Math.exp(Math.max(-60, Math.min(60, e.deltaMode ? e.deltaY * 20 : e.deltaY)) * .0022)); }, { passive: false });
cv.addEventListener('keydown', e => { const k = { ArrowLeft: [30, 0], ArrowRight: [-30, 0], ArrowUp: [0, 30], ArrowDown: [0, -30] }[e.key]; if (k) { e.preventDefault(); nudge(() => pan(...k)); } else if (e.key === '+' || e.key === '=') act.in(); else if (e.key === '-') act.out(); else if (e.key === 'Escape') choose(-1); });
const act = { in: () => fly({ d: cam.d * .7 }), out: () => fly({ d: cam.d * 1.4 }), left: () => fly({ yaw: cam.yaw + 45 }), right: () => fly({ yaw: cam.yaw - 45 }), top: () => fly(whole(89, 0)), home: () => { choose(-1); fly(home()); }, names: () => { showNames = !showNames; $('[data-a=names]').setAttribute('aria-pressed', String(showNames)); dirty = true; } };
$('#tools').onclick = e => { const b = e.target.closest('button'); if (b) act[b.dataset.a](); }; $('#blocks').onclick = e => { const b = e.target.closest('button'); if (b) show(b.dataset.m); }; $('#more').onclick = () => { show('all'); list(); }; $('#again').onclick = () => { const k = bad; need(k); };
$('#extra').onclick = async () => { if (mode !== 'all') { near = !near; extra(); refresh(); return; } all = true; extra(); for (const { k } of info.blocks) { await need(k); if (!has(k)) break; } all = false; extra(); };
 $('#shut').onclick = () => choose(-1); $('#open').onclick = () => sheet(!$('#side').classList.contains('up'));
$('#find').oninput = e => { query = e.target.value.trim().toLowerCase(); list(); }; $('#find').onkeydown = e => { if (e.key === 'Enter') $('#list button')?.click(); }; addEventListener('resize', () => { extra(); dirty = true; });

// ---------- clear view: nothing on screen but the city; the button itself fades until the pointer moves
const wake = () => { clearTimeout(idle); document.body.classList.remove('idle'); if (clean) idle = setTimeout(() => document.body.classList.add('idle'), 2000); };
act.clean = () => { clean = !clean; if (clean) { choose(-1); sheet(false); } document.body.classList.toggle('clean', clean); const b = $('[data-a=clean]'); b.setAttribute('aria-pressed', String(clean)); b.title = clean ? 'Bring the tags back (Esc)' : 'Hide all tags and panels'; (clean ? cv : b).focus({ preventScroll: true }); dirty = true; wake(); };
for (const t of ['pointermove', 'pointerdown']) addEventListener(t, () => { if (clean) wake(); }, { passive: true });
addEventListener('keydown', e => { if (!clean) return; if (e.key === 'Escape') act.clean(); else if (e.key === 'Tab') wake(); });

(async () => {
  try {
    gl = cv.getContext('webgl2', { antialias: true, alpha: true, premultipliedAlpha: true, powerPreference: 'high-performance' }); if (!gl) return fail('This browser cannot show 3D graphics. Try a current version of Chrome, Edge, Safari or Firefox.');
    if (!window.DecompressionStream) return fail('This browser is too old for the map. Try a current version of Chrome, Edge, Safari or Firefox.');
    await script('web/info.js'); const bar = $('#bar'), K = [...info.blocks.map(b => b.k), 's'], G = Object.values(info.ground); await fetchAll([...K.map(k => `${k}_light0`), 'tex_small', 'tex_roof_small', ...G.map(g => `tex_${g}_small`)], v => bar.value = v * .92); await decoded([...LAYERS.flatMap(n => [n + '~', n + '_n~']), ...G.map(g => g + '~')]);
    setup(); for (const k of K) part[k + 'light'] = upload(await unpack(k + 'light')); for (const k in imgs) delete imgs[k]; places(); refresh(); cam = home(); cv.addEventListener('webglcontextlost', () => { $('#load').hidden = false; fail('The 3D view stopped. Reload the page to bring it back.'); }); requestAnimationFrame(t => { frame(t); $('#load').hidden = true; window.model = true; });
    window.MAP = { cam: c => { goal = null; Object.assign(cam, c); clampCam(cam); dirty = true; }, choose, pick, click, show, need, has, info, jobs, get mode() { return mode; }, get vis() { return vis.length; }, get cam_() { return { ...cam }; }, fps: k => { const t = performance.now(), b = new Uint8Array(4); for (let i = 0; i < k; i++) { cam.yaw += .5; render(); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, b); } dirty = true; return (performance.now() - t) / k; } };
  } catch (e) { console.error(e); fail('The map could not be loaded. Keep the “web” folder next to this page and reload.'); }
})();
}
