# Paints the ground of the two western blocks in one go, then cuts it into ground6 (Cutwater) and ground7 (Kingsbarrow).
# Run:  blender -b --python ground_west.py     (after textures.py and ground_north.py, whose finished paintings it blends into)
import bpy, sys, os, numpy as np; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
exec(open(f'{HERE}/textures.py').read().split('\nN = 1024')[0])  # the same noise and saving helpers
import plan
SRC = open(f'{HERE}/ground_north.py').read()
rng = np.random.default_rng(29); PX = 34; B = {k: plan.bounds(k) for k in ('cut', 'mound')}; X0, Y0 = min(b[0] for b in B.values()), min(b[1] for b in B.values()); X1, Y1 = max(b[2] for b in B.values()), max(b[3] for b in B.values())
exec(SRC[SRC.index('W, H = round('):SRC.index('mx, my = grow(')])  # canvas size, noise at the same grain, and grow()
ex, ey = grow(lambda X, Y: plan.inverse(plan.cut_xy, X, Y, -94., 73.)); fx, fy = grow(lambda X, Y: plan.inverse(plan.mound_xy, X, Y, -88., 1.7)); mx, my = grow(lambda X, Y: plan.inverse(plan.mill_xy, X, Y, -8., 73.6))
def dist(x, y, P, close=False):
    d = np.full(x.shape, 1e9)
    for (a, b), (p, q) in zip(P, P[1:] + (P[:1] if close else [])): t = np.clip(((x - a) * (p - a) + (y - b) * (q - b)) / ((p - a) ** 2 + (q - b) ** 2), 0, 1); d = np.minimum(d, np.hypot(x - a - t * (p - a), y - b - t * (q - b)))
    return d
def dock(X, Y):  # metres from the quay edge, negative in the water
    x, y = plan.inverse(plan.cut_xy, X, Y, -94., 73.); P = plan.QS + plan.QN[::-1]; c = np.zeros(x.shape, bool)
    for (xa, ya), (xb, yb) in zip(P, P[1:] + P[:1]): c ^= ((ya > y) != (yb > y)) & (x < (xb - xa) * (y - ya) / ((yb - ya) or 1e-9) + xa)
    d = np.minimum(dist(x, y, plan.QS), dist(x, y, plan.QN)); return np.where(c, -d, d)
sd, = grow(dock, 4); up = plan.hill(fx, fy); ra = np.sqrt(((fx - plan.MX) / plan.MA) ** 2 + ((fy - plan.MY) / plan.MB) ** 2)
n1, n2, n3, n4 = F(2., 3), F(1.6, 14), F(.7, 200), F(1.8, 7); sm, sm2 = F(3.6, 8), F(3.6, 5); f, e, i = cells(H, W, int(LM[1] / .30), int(LM[0] / .28), .34, .5, wx=(sm - .5) * 3, wy=(sm2 - .5) * 3); st = S(e, .04, .26); del f, e
exec(SRC[SRC.index('jx, jy = ('):SRC.index('mb, mw, md =')])  # box, way and spot tools
eb, ew, ed = tools(ex, ey); kb, kw, kd = tools(fx, fy); north, south = S(ey, -8, -5), 1 - S(ey, -8, -5); in_e, in_k = eb(0, 0, 76, 60, .1), kb(0, 0, 76, 60, .1)
pave = np.maximum.reduce([.72 * eb(-9, -16, 90, 0) * S(fy, 59, 60.5), .44 * eb(-9, 0, 0, 68), .42 * eb(-9, 60, 90, 68), .48 * eb(76, 0, 90, 68), .95 * north * (1 - S(sd + (sm - .5) * 3, 3.0, 5.4)), .8 * eb(26.6, 0, 32.6, 19), .55 * eb(11, 11, 64, 18), .7 * eb(24, 38, 40, 50),
    .84 * kb(-9, -14, 90, 0), .98 * kw(4., (37, -2), (37, 20)), .42 * kb(-9, 0, 0, 62), .5 * kb(76, 0, 90, 62), .75 * kb(65, 25, 78, 30), .85 * kd(62.4, 16.4, 2.6), .6 * kb(60, 11, 66, 25)])
pave = S(pave - .62 * S(sm * .5 + n1 * .25 + n2 * .25, .36, .7), .06, .36) * (1 - eb(16.6, 38.6, 26.8, 49.6, .4)); wetbed = 1 - S(sd, -.12, .02)
grass = np.clip(S(up, .05, .5) * 1.1 + north * in_e * (eb(57, 41, 65, 49) * .8 + eb(10.4, 34, 14.6, 46) * .6 + eb(27, 44, 34, 50) * .5 + eb(56, 30.6, 65, 41) * .5) + kb(56, 37, 65.4, 48.4) * .8 + kb(13.4, 20, 17, 45) * .7 + kb(40, 12, 60, 16) * .7, 0, 1) * S(n2 * .6 + n1 * .4, .24, .46)
paths = np.clip(np.exp(-((ra + (sm - .5) * .12 - 1.13) / .06) ** 2) * in_k + kw(1.9, (65.4, 27.3), (61, 28.4), (56, 30.4), (50, 31.2), (43, 30.6)) + kd(38, 30.6, 5.4) * .8 + .7 * kw(.7, (37, 21), (31, 23), (27, 29), (31, 35), (40, 36), (47, 33)) + .6 * kw(.6, (18, 22), (25, 25), (30, 31)) + kb(22.6, 45.6, 36.4, 49) + ew(1.6, (13, 34), (13, 47), (28, 47)) + ew(1.6, (57, 29), (58, 44), (48, 48)), 0, 1); grass *= (1 - paths * .9) * (1 - kb(35.7, 12, 38.3, 20.5, .06))
soil = np.clip(kb(7.6, 21.8, 12.8, 42.4, .2), 0, 1); wav = (sm2 - .5) * .9; rut = np.zeros((H, W), np.float32); E_, K_ = (ey > -6), (fy < 62)
exec(SRC[SRC.index('def track('):SRC.index('M, Ra = west')])
track(fy + 4.2, K_); track(fy + 7.6, K_ & (fx > 20)); track(fx + 3.6, K_ & (fy > -4)); track(fx - 79.0, K_ & (fy > -4)); track(ey + 4.6, (ey < 0) & (fy > 60)); track(ex + 3.6, E_ & (np.abs(ey - 30.2) > 5)); track(ey - 63.4, E_); track(ex - 79.4, E_ & (ey < 62) & (sd > 4))
rut *= S(n2, .3, .5) * (1 - in_e) * (1 - in_k); gut = (np.exp(-((ey - 61.6 + wav * .3) / .2) ** 2) + np.exp(-((ey + 1.7 + wav * .3) / .2) ** 2) * (fy > 60.5)) * (sd > 3.4) + np.exp(-((fx + 5.6 + wav * .3) / .2) ** 2) * (fy < 61) * (fy > -8) * .7 + np.exp(-((fy + 6.0 + wav * .3) / .2) ** 2) * .8
exec(SRC[SRC.index('mud = mix('):SRC.index('fur = .5')])  # mud, cobbles and grass exactly as in the north
fur = .5 + .5 * np.sin(fy * 2 * np.pi / .9); c = mix(c, rgb(74, 56, 42) * (.7 + .4 * fur + .3 * n3)[..., None], soil * .92); hgt += soil * fur * .5
wet = np.clip(S(1 - sm2 * .7 - n4 * .3, .54, .74) * (1 - grass) + (1 - S(np.abs(sd), .6, 2.2)) * .7, 0, 1) * (1 - .55 * pave); c *= (1 - .3 * wet)[..., None]
stain = lambda m_, col, k: mix(c, rgb(*col) * (.65 + .5 * n3)[..., None], np.clip(m_, 0, 1) * S(n4 * .6 + n2 * .4, .3, .6) * k)
c = stain(eb(17, 38.6, 27.4, 49.6), (176, 152, 108), .75); c = stain(eb(24, 38.6, 39.6, 51), (128, 134, 132), .4); c = stain(eb(-3, 46.6, -.2, 54), (44, 40, 38), .7); c = stain(kb(0, -3.4, 14, 0) + kb(12, 9, 16, 14), (62, 52, 46), .75); c = stain(kb(8, 12, 15.4, 20.6), (70, 56, 38), .8); c = stain(kd(38, 30.6, 4.6), (186, 176, 150), .45); c = stain(ed(9, -2.4, 4), (70, 66, 60), .4)
c *= (1 - .34 * rut * (1 - .5 * pave) - .45 * np.clip(gut, 0, 1))[..., None]; hgt -= rut * .5 + gut * .5
straw = S(fbm(H, W, .45, 260, 95 / LM[0], 4 * 95 / LM[1]), .66, .72) * np.clip(kb(4, -8, 66, -3) * .9 + .6 * eb(12, 11, 60, 17.6) + .5 * eb(26, 39, 56, 50) + .5 * kb(56, 36, 66, 48) + .5 * kb(-6, 4, 0, 30) + .4 * eb(-6, 4, 0, 22), 0, 1) * S(n4, .35, .55) * (sd > .6); c = mix(c, rgb(186, 164, 108), straw * .8); hgt += straw * .3
c *= (.9 + .2 * n1)[..., None]; c = mix(c, rgb(44, 48, 36) * (.6 + .6 * n3)[..., None], wetbed); c = (c * .98).astype(np.float32)
# ---------- along the shared edges, start from a mirror image of what the older paintings show there
def load(n): im = bpy.data.images.load(f'{OUT}/{n}.jpg'); a = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(a); return a.reshape(im.size[1], im.size[0], 4)[..., :3]  # row 0 is the south edge
def blend(d, on, img, u, v): t = (1 - S(d + (n4 - .5) * 2.4 * S(d, 0, .8), .25, 2.6)) * on * (d < 4.5); I = np.where(t > 0); h, w = img.shape[:2]; c[I] = mix(c[I], img[np.clip((v[I] * h).astype(int), 0, h - 1), np.clip((u[I] * w).astype(int), 0, w - 1)], t[I])
E = np.array([p[:2] for p in plan.K_E]); px = np.interp(wy, E[:, 1], E[:, 0]); ly = np.interp(wy, E[:, 1], np.linspace(-11, 66, len(E))); d = px[:, None] - wx[None]
blend(np.abs(d), (wy < E[-1, 1])[:, None] * 1., load('ground'), np.abs(d) / 95, np.broadcast_to((ly[:, None] + 11) / 77, d.shape))
d = np.abs(-7.5 - mx); b = plan.bounds('mill'); q = plan.mill_xy(-7.5 + d, my); blend(d, (my > -5.5) * (my < 68) * 1., load('ground3'), (q[0] - b[0]) / (b[2] - b[0]), (q[1] - b[1]) / (b[3] - b[1]))
exec(SRC[SRC.index('g = hgt[::2'):SRC.index("for k, n in (('mill'")])
for k, n in (('cut', 'ground6'), ('mound', 'ground7')):
    x0, y0, x1, y1 = B[k]; a, b, p, q = round((x0 - X0) * PX), round((x1 - X0) * PX), round((Y1 - y1) * PX), round((Y1 - y0) * PX); save(n, c[p:q, a:b], None, q=85); save(n + '_n', nn[p // 2:q // 2, a // 2:b // 2], None, q=82); print(n, b - a, q - p, flush=True)
