# Paints the ground north of the first two blocks in one go, then cuts it into ground3 (Millrace), ground4 (Ravenscroft) and ground5 (Lopside Square).
# Run:  blender -b --python ground_north.py     (after textures.py, whose finished paintings it blends into)
import bpy, sys, os, numpy as np; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
exec(open(f'{HERE}/textures.py').read().split('\nN = 1024')[0])  # the same noise and saving helpers
import plan
rng = np.random.default_rng(23); PX = 36; B = {k: plan.bounds(k) for k in ('mill', 'plaza', 'raven')}; X0, Y0 = min(b[0] for b in B.values()), min(b[1] for b in B.values()); X1, Y1 = max(b[2] for b in B.values()), max(b[3] for b in B.values())
W, H = round((X1 - X0) * PX), round((Y1 - Y0) * PX); wx = X0 + (np.arange(W, dtype=np.float32) + .5) / PX; wy = Y1 - (np.arange(H, dtype=np.float32) + .5) / PX; LM = W / PX, H / PX; print('size', W, H)
F = lambda beta, lo, a=1., b=1.: fbm(H, W, beta, lo, a * 95 / LM[0], b * 95 / LM[1])  # same grain per metre as the first paintings
def grow(f, q=8):  # work a slow function out coarsely, then stretch it
    gx, gy = np.arange(X0 - 1, X1 + 1.3, q / PX), np.arange(Y0 - 1, Y1 + 1.3, q / PX); G = f(*np.meshgrid(gx, gy)); G = G if isinstance(G, tuple) else (G,); out = []
    fx, fy = (wx - gx[0]) * PX / q, (wy - gy[0]) * PX / q; ix, iy = fx.astype(int), fy.astype(int); fx, fy = (fx - ix)[None], (fy - iy)[:, None]
    for g in G: g = g.astype(np.float32); a, b, c, d = g[iy][:, ix], g[iy][:, ix + 1], g[iy + 1][:, ix], g[iy + 1][:, ix + 1]; out.append(((a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy).astype(np.float32))
    return out
mx, my = grow(lambda X, Y: plan.inverse(plan.mill_xy, X, Y, -8., 73.6)); rx, ry = grow(lambda X, Y: plan.inverse(plan.raven_xy, X, Y, 108.5, 75.))
def sd(X, Y):
    x, y = plan.inverse(plan.mill_xy, X, Y, -8., 73.6); d = np.full(x.shape, 1e9)
    for (a, b), (p, q) in zip(plan.STREAM, plan.STREAM[1:]): t = np.clip(((x - a) * (p - a) + (y - b) * (q - b)) / ((p - a) ** 2 + (q - b) ** 2), 0, 1); d = np.minimum(d, np.hypot(x - a - t * (p - a), y - b - t * (q - b)))
    return d
sd, = grow(sd, 4)
n1, n2, n3, n4 = F(2., 3), F(1.6, 14), F(.7, 200), F(1.8, 7); sm, sm2 = F(3.6, 8), F(3.6, 5); f, e, i = cells(H, W, int(LM[1] / .30), int(LM[0] / .28), .34, .5, wx=(sm - .5) * 3, wy=(sm2 - .5) * 3); st = S(e, .04, .26); del f, e
jx, jy = (sm - .5) * 4 + (n4 - .5) * 1.2, (sm2 - .5) * 4 + (n1 - .5) * 1.2
def tools(x, y):
    a, b = x + jx, y + jy
    def box(x0, y0, x1, y1, s=.5): return S(a, x0 - s, x0 + s) * (1 - S(a, x1 - s, x1 + s)) * S(b, y0 - s, y0 + s) * (1 - S(b, y1 - s, y1 + s))
    def way(w, *P): return np.max([1 - S(np.hypot(a - (p[0] + (t := np.clip(((a - p[0]) * (q[0] - p[0]) + (b - p[1]) * (q[1] - p[1])) / ((q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2), 0, 1)) * (q[0] - p[0])), b - (p[1] + t * (q[1] - p[1]))), w * .5, w) for p, q in zip(P, P[1:])], 0)
    return box, way, lambda x_, y_, r: 1 - S(np.hypot(a - x_, b - y_), r * .6, r * 1.2)
mb, mw, md = tools(mx, my); rb, rw, rd = tools(rx, ry); inside_m, inside_r = mb(0, 0, 74, 60, .1), rb(0, 0, 76, 60, .1)
place_ = S(mx, 73.5, 74.5) * (1 - S(rx, -.5, .5)); west, east = 1 - S(mx, 74, 80), S(rx, -6, 0)  # west and east halves, and the open place between
pave = np.maximum.reduce([.62 * place_ * S(my, -14, 0), .80 * mb(-9, -20, 80, 0), .46 * mb(-9, 0, 0, 68), .40 * mb(-9, 60, 80, 68), .8 * mb(74, -2, 80, 14), .75 * mb(74, 18, 81, 34), .7 * mw(2.6, (30.3, 0), (30.3, 13)), .35 * mw(1.8, (30.3, 13), (47.4, 13.2), (45.4, 20), (40.6, 28), (32.6, 35)), .5 * mb(45, 58, 54, 68),
    .95 * rb(-6, -20, 86, 0), .36 * rb(-6, 60, 86, 68), .5 * rb(76, 0, 86, 68), .9 * rb(-6, 18, 6, 36), .85 * rb(-4, -6, 14, 0), .9 * rw(3., (30.8, 0), (31.6, 19)), .85 * rb(21, 18.4, 44, 22.4, .2), .85 * rb(21, 18.4, 25.8, 33, .2), .85 * rb(39.4, 18.4, 44, 33, .2), .5 * rw(2., (32, 11), (48.6, 13), (48.4, 30), (47, 33))])
pave = S(pave - .62 * S(sm * .5 + n1 * .25 + n2 * .25, .36, .7), .06, .36); wetbed = 1 - S(sd, 2.0, 2.3)
grass = np.clip(inside_m * (1 - S(sd, 3.6, 7.5)) * 1.0 + mb(26, 19.5, 58, 36, 1.4) * .85 + mb(9, 20, 28, 29) * .7 + mb(28, 42, 45, 49) * .6 + mb(55, 14, 61, 24) * .7 + rb(25.8, 22.4, 39.4, 32.6, .2) * 1.1 + rb(49.8, 39.4, 60.6, 45.8, .5) * 1.1 + rd(54.6, 27.6, 8.) * .8 + rb(12, 13, 21, 35, 1.) * .7 + rb(27, 43, 45, 50.6) * .7 + rb(45, 11.6, 61, 21) * .6, 0, 1) * S(n2 * .6 + n1 * .4, .26, .5)
paths = np.clip(mw(1.5, (30.3, 11), (30.3, 13), (47.4, 13.2), (45.4, 20), (40.6, 28), (32.6, 35.4), (31.6, 43.6), (22, 49), (12, 50)) + mw(1.3, (40.6, 28), (48, 32), (53, 37.6), (58, 44)) + mw(1.2, (20, 29.4), (26, 30), (33, 33)) + mw(1.4, (11, 14), (11, 20), (14, 28)) + mb(10.6, 40.6, 27.6, 48.6) + rw(1.9, (32, 10), (32, 18.6)) + rw(1.6, (32, 11.4), (48.6, 13.2), (49, 22), (52.6, 31.6), (52, 38.6)) + rw(1.5, (32, 11.4), (20.6, 13.4), (20.4, 28), (17.4, 35)) + rw(1.3, (50, 24), (60, 24), (61, 38), (54, 46.6)) + rd(15.4, 41.4, 7.) + rw(1.2, (30, 28.2), (35, 28.2)) + rw(1.2, (32.6, 22), (32.6, 32)) + rw(1.5, (18, 47), (30, 43), (46, 43), (49, 38)), 0, 1); grass *= 1 - paths * .9
soil = np.clip(mb(46.7, 20.6, 53.9, 27.4, .2) + mb(14.6, 22, 25.7, 25.8, .2) + rb(12.6, 14.8, 18.3, 24, .2) + rb(38.4, 12.6, 46, 16.7, .2) + rb(28.8, 44.7, 38.1, 49.8, .2), 0, 1); wav = (sm2 - .5) * .9; rut = np.zeros((H, W), np.float32)
def track(d, on): 
    global rut
    for o in (-.62, .62): rut = np.maximum(rut, np.exp(-((d - o + wav) / .17) ** 2) * on)
M, Ra = west > .5, east > .5; track(my + 3.4, M); track(my - 63.2, M); track(my - 65, M & (mx < 40)); track(mx + 3.6, M & (sd > 5)); track(mx - 77.4, (my > 2) * 1.); track(ry + 4.6, Ra & (rx > -4)); track(ry - 63.4, Ra); track(rx - 79.6, Ra); track(rx + 3.4, Ra & (ry > 4)); mid = (mx - 74 - (-rx)) * .5; track(mid + 3.4, (place_ > .5) * (my > -3)); track(my + 5.6 - (mx - 78) * .16, (place_ > .5) * 1.); track(my - 14 + (mx - 78) * .5, (place_ > .5) * .7)
rut *= S(n2, .3, .5) * (1 - inside_m) * (1 - inside_r); gut = np.maximum(np.exp(-((my - 61.6 + wav * .3) / .2) ** 2) * M, np.exp(-((ry - 61.7 + wav * .3) / .2) ** 2) * Ra) * (sd > 3.4) + .6 * np.maximum(np.exp(-((mx + 5.4 + wav * .3) / .2) ** 2) * M * (sd > 5), np.exp(-((rx - 81.4 + wav * .3) / .2) ** 2) * Ra)
mud = mix(rgb(116, 101, 83), rgb(94, 80, 64), S(n1, .2, .8)) * (.74 + .3 * n2 + .3 * (n3 - .3))[..., None]; mud = mix(mud, rgb(132, 118, 97), S(sm2, .4, .8) * .45)
stone = rgb(172, 164, 150) * (.62 + .42 * i + .2 * (n3 - .5))[..., None]; stone = mix(stone, mud, (.25 + .45 * S(n2, .45, .7))); c = mix(mud, mix(mud * .72, stone, st), pave); hgt = (n2 * .3 + n3 * .12) * (1 - pave) + (st * .5 + .12 * n3) * pave; del stone
c = mix(c, mix(rgb(96, 98, 54), rgb(128, 118, 72), S(n1, .4, .65)) * (.55 + .8 * n3)[..., None], grass * (.55 + .45 * S(n3, .3, .5))); hgt = hgt * (1 - grass * .6) + grass * n3 * .5
fur = .5 + .5 * np.sin(np.where(M, my, ry) * 2 * np.pi / .9); c = mix(c, rgb(74, 56, 42) * (.7 + .4 * fur + .3 * n3)[..., None], soil * .92); hgt += soil * fur * .5
wet = np.clip(S(1 - sm2 * .7 - n4 * .3, .54, .74) * (1 - grass) + (1 - S(sd, 2.4, 3.6)) * .8, 0, 1) * (1 - .55 * pave); c *= (1 - .3 * wet)[..., None]
stain = lambda m_, col, k: mix(c, rgb(*col) * (.65 + .5 * n3)[..., None], np.clip(m_, 0, 1) * S(n4 * .6 + n2 * .4, .3, .6) * k)
c = stain(mb(10.6, 40.6, 26.6, 48.4), (84, 54, 36), .75); c = stain(rd(15.4, 41.4, 3.4), (150, 128, 92), .7); c = stain(mb(28, 47, 45, 51), (176, 166, 142), .4); c = stain(mb(4.6, -8, 27.6, -4.2), (74, 58, 42), .7); c = stain(rb(62, 0, 76, -1) + rb(29.8, -2, 32.6, 9), (150, 140, 120), .3); c = stain(np.maximum(md(6.4, 26, 5), md(50, 56, 4)) * 0 + rb(71, 31, 76, 34), (60, 56, 40), .4)
c *= (1 - .34 * rut * (1 - .5 * pave) - .45 * np.clip(gut, 0, 1))[..., None]; hgt -= rut * .5 + gut * .5
straw = S(fbm(H, W, .45, 260, 95 / LM[0], 4 * 95 / LM[1]), .66, .72) * np.clip(mb(4, -8, 28, -3.6) * 1.2 + .7 * mb(28, 47, 46, 51) + .5 * mb(-8, 10, 0, 22) + .5 * place_ + .6 * rb(9, 34, 22, 48) + .4 * rb(-6, 48, 0, 60) + .4 * rb(60, -9, 80, -5), 0, 1) * S(n4, .35, .55) * (sd > 2.6); c = mix(c, rgb(186, 164, 108), straw * .8); hgt += straw * .3
c *= (.9 + .2 * n1)[..., None]; c = mix(c, rgb(44, 48, 36) * (.6 + .6 * n3)[..., None], wetbed); c = (c * .98).astype(np.float32)
# ---------- the square: worn slabs laid askew inside the kerb, rings round the cross, the fountain and the stones. Nothing is painted outside the kerb
pu, pv, ph_ = grow(lambda X, Y: (lambda u, v: (u, v, plan.square_half(v)))(*plan.inverse(plan.square_xy, X, Y, 86.5, 73.)))
def paving(c, hgt):
    rs = np.where((pv.max(1) > -6) & (pv.min(1) < 62))[0]; cs = np.where((np.abs(pu) < 22).any(0))[0]; I = np.s_[rs[0]:rs[-1] + 1, cs[0]:cs[-1] + 1]; u, v, h = pu[I], pv[I], ph_[I]; a, b, d, e, g = n1[I], n2[I], n3[I], n4[I], sm[I]; wu, wv = u + (sm[I] - .5) * .5, v + (sm2[I] - .5) * .5; q = np.random.default_rng(61)
    kerb = h - 5.2 - np.abs(u) + (e - .5) * .3; inn = S(kerb, 0, .3) * S(v, -2.2, -1.2) * (1 - S(v, 57.5, 59)); s, t = wu * .94 + wv * .34, wv * .94 - wu * .34  # the slabs run askew to everything
    def slabs(x, y, w, l, k):
        r = np.floor(y / w).astype(int); x = x / l + .5 * (r % 2) + .17 * np.sin(r * 2.3); i = np.floor(x).astype(int); fx, fy = np.minimum(x % 1, 1 - x % 1) * l, np.minimum(y / w % 1, 1 - y / w % 1) * w; return S(np.minimum(fx, fy) + (d - .5) * .05, .015, .06), q.uniform(0, 1, (64, 64))[r % 64, (i + k) % 64]
    J, tone = slabs(s, t, .78, 1.15, 0); C = rgb(168, 160, 146) * (.62 + .4 * tone + .16 * (d - .5))[..., None]; C = mix(C, rgb(150, 128, 104) * (.7 + .3 * tone)[..., None], (tone > .82) * .6); band = np.zeros_like(u)
    for x, y, r0, r1, col in ((-8.2, 14.4, 3.6, 6.4, (186, 178, 162)), (6.4, 24.4, 3.4, 6.6, (140, 138, 134)), (-.2, 53.2, 0, 3.6, (150, 158, 164)), (2.6, 15.6, 1., 2.6, (178, 160, 134))):  # setts in rings
        D = np.hypot(wu - x, wv - y); ang = np.arctan2(wv - y, wu - x); k = np.floor(D / .34); m_ = np.maximum(6, np.round(2 * np.pi * (k + .5) * .34 / .4)); j_, tn = slabs(ang / (2 * np.pi) * m_ + 100, D, .34, 1., 7); fy = np.minimum(D / .34 % 1, 1 - D / .34 % 1) * .34; fx = np.minimum((ang / (2 * np.pi) * m_) % 1, 1 - (ang / (2 * np.pi) * m_) % 1) * .4; j_ = S(np.minimum(fx, fy) + (d - .5) * .04, .01, .05); on = S(D, r0 - .1, r0) * (1 - S(D, r1 - .1, r1)); J = J * (1 - on) + j_ * on; C = mix(C, rgb(*col) * (.62 + .4 * tn)[..., None], on)
    for p, r in (((-14, 3), (13.5, 9.6)), ((-8.2, 14.4), (6.4, 24.4)), ((-8.2, 14.4), (-1, 32)), ((6.4, 24.4), (1.4, 32))):  # pale strips people once processed along
        tt = np.clip(((wu - p[0]) * (r[0] - p[0]) + (wv - p[1]) * (r[1] - p[1])) / ((r[0] - p[0]) ** 2 + (r[1] - p[1]) ** 2), 0, 1); band = np.maximum(band, 1 - S(np.hypot(wu - p[0] - tt * (r[0] - p[0]), wv - p[1] - tt * (r[1] - p[1])), .42, .5))
    C = mix(C, C * 1.28, band * .8); lost = S(g * .5 + a * .3 + b * .2, .6, .68) + S(1 - S(np.hypot(u + 7.4, v - 25) + (e - .5) * 1.6, 2.2, 3.6), .2, .8); keep_ = inn * (1 - np.clip(lost, 0, 1)); grime_ = .22 + .5 * S(e * .5 + b * .5, .45, .72); base = c[I]; C = mix(C, base * .92, grime_ * .7); out = mix(base * .8, C, J)
    c2 = mix(base, out, keep_); line = np.exp(-((kerb - .12) / .13) ** 2) * S(v, -2.2, -1.2) * (1 - S(v, 57.5, 59)); c2 *= (1 - .42 * line)[..., None]
    def spot(x, y, r, col, k): return np.clip(1 - S(np.hypot(u - x, v - y) + (e - .5) * r, r * .5, r * 1.15), 0, 1)[..., None] * k * S(b * .6 + e * .4, .25, .6)[..., None], rgb(*col)
    for x, y, r, col, k in ((-3, 2.4, 2.4, (70, 78, 76), .5), (5, 3, 3., (92, 100, 58), .35), (-12, 2.6, 2.6, (96, 98, 58), .35), (13.4, 3.6, 2.2, (150, 104, 60), .4), (8.6, 29.4, 2.4, (62, 50, 40), .55), (6.4, 20.6, 3.4, (58, 62, 54), .45), (-1, 46.4, 3.2, (74, 60, 44), .6), (-.2, 53.2, 4.2, (206, 218, 226), .62), (4.6, 13.2, 1.3, (44, 38, 34), .75)): m_, col = spot(x, y, r, col, k); c2 = c2 * (1 - m_) + col * (.7 + .5 * d)[..., None] * m_
    st_ = S(fbm(H, W, .45, 260, 95 / LM[0], 4 * 95 / LM[1])[I], .64, .71) * np.clip((1 - S(v, 9, 13)) * inn + .7 * (1 - S(np.hypot(u - 2, v - 47), 2, 5)), 0, 1) * S(e, .3, .5); c2 = mix(c2, rgb(186, 164, 108), st_ * .75); c[I] = c2.astype(np.float32); hgt[I] = hgt[I] * (1 - keep_) + (J * .75 + .12 * d + .1 * tone) * keep_ - line * .35 + st_ * .2
paving(c, hgt)
# ---------- at the old north edge, start from a mirror image of what the first paintings show there
def load(n): im = bpy.data.images.load(f'{OUT}/{n}.jpg'); a = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(a); return a.reshape(im.size[1], im.size[0], 4)[..., :3]  # row 0 is the south edge
E = np.array([p[:2] for p in plan.path(plan.old, (-7.5, 66), (175.5, 66))]); lx = np.linspace(-7.5, 175.5, len(E)); ex = np.interp(wx, E[:, 0], lx); ey = np.interp(wx, E[:, 0], E[:, 1]); rows = np.where(wy < ey.max() + 3.)[0]; d = wy[rows][:, None] - ey[None]; t = (1 - S(d + (n4[rows] - .5) * 2.4 * S(d, 0, .8), .25, 2.6)) * ((wx > E[0, 0]) & (wx < E[-1, 0]))[None]
A1, A2 = load('ground'), load('ground2'); v = np.clip(76.98 - np.abs(d), 0, 76.98); u1, u2 = np.clip(ex + 7.5, 0, 94.98), np.clip(ex - 78, 0, 97.48); a = np.where((ex < 84)[None, :, None], A1[(v / 77 * A1.shape[0]).astype(int), (u1 / 95 * A1.shape[1]).astype(int)[None]], A2[(v / 77 * A2.shape[0]).astype(int), (u2 / 97.5 * A2.shape[1]).astype(int)[None]]); c[rows] = mix(c[rows], a, t)
g = hgt[::2, ::2]; dx, dy = np.gradient(g, axis=1) * 5, np.gradient(g, axis=0) * 5; nn = np.stack([-dx, dy, np.ones_like(dx)], -1); nn /= np.linalg.norm(nn, axis=-1, keepdims=True); nn = nn * .5 + .5
for k, n in (('mill', 'ground3'), ('raven', 'ground4'), ('plaza', 'ground5')):
    x0, y0, x1, y1 = B[k]; a, b, p, q = round((x0 - X0) * PX), round((x1 - X0) * PX), round((Y1 - y1) * PX), round((Y1 - y0) * PX); save(n, c[p:q, a:b], None, q=85); save(n + '_n', nn[p // 2:q // 2, a // 2:b // 2], None, q=82); print(n, b - a, q - p, flush=True)
