# Paints the ground of the two southern blocks in one go, then cuts it into ground8 (Oldgate) and ground9 (Minster Garth).
# Run:  blender -b --python ground_south.py     (after textures.py, whose finished paintings it blends into along the market street)
import bpy, sys, os, numpy as np; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
exec(open(f'{HERE}/textures.py').read().split('\nN = 1024')[0])  # the same noise and saving helpers
import plan
SRC = open(f'{HERE}/ground_north.py').read(); WEST = open(f'{HERE}/ground_west.py').read()
rng = np.random.default_rng(37); PX = 34; B = {k: plan.bounds(k) for k in ('gate', 'garth')}; X0, Y0 = min(b[0] for b in B.values()), min(b[1] for b in B.values()); X1, Y1 = max(b[2] for b in B.values()), max(b[3] for b in B.values())
exec(SRC[SRC.index('W, H = round('):SRC.index('mx, my = grow(')])  # canvas size, noise at the same grain, and grow()
gx, gy = grow(lambda X, Y: plan.inverse(plan.gate_xy, X, Y, 0., -72.6)); hx, hy = grow(lambda X, Y: plan.inverse(plan.garth_xy, X, Y, 87.7, -72.6)); left = gx < 83
n1, n2, n3, n4 = F(2., 3), F(1.6, 14), F(.7, 200), F(1.8, 7); sm, sm2 = F(3.6, 8), F(3.6, 5); f, e, i = cells(H, W, int(LM[1] / .30), int(LM[0] / .28), .34, .5, wx=(sm - .5) * 3, wy=(sm2 - .5) * 3); st = S(e, .04, .26); del f, e
exec(SRC[SRC.index('jx, jy = ('):SRC.index('mb, mw, md =')])  # box, way and spot tools
gb, gw, gd = tools(gx, gy); hb, hw, hd = tools(hx, hy); in_g, in_h = gb(0, 0, 78, 60, .1), hb(0, 0, 80, 60, .1); wl = gy - np.interp(gx, *zip(*plan.WALL))  # metres north of the old wall's middle
L_, R_ = left * 1., ~left * 1.; near = lambda a, b: S(wl, a - .5, a + .5) * (1 - S(wl, b - .5, b + .5)) * in_g
pave = np.maximum.reduce([.84 * L_ * S(gy, 59, 60.4), .84 * R_ * S(hy, 59, 60.4), .44 * gb(-9, -9, 0, 60), .42 * gb(-9, -9, 90, 0), .5 * gb(78, -9, 90, 60) * L_, .98 * gw(3.6, (37.4, 62), (37.4, 28), (37, 14), (37, -1)), .78 * near(1.6, 6.4), .7 * gb(58, 34, 68, 44),
    .42 * hb(-9, -9, 90, 0) * R_, .46 * hb(80, -9, 90, 60), .97 * hb(-9, 12, 13.4, 48) * R_, .84 * hb(11, 15.6, 68, 19.4) , .84 * hb(11, 40.6, 68, 45), .9 * hw(3., (42.2, 0), (42.2, 16)), .9 * hw(3., (44.6, 60), (44.6, 44)), .8 * hb(62, 15, 69.4, 46)])
pave = S(pave - .62 * S(sm * .5 + n1 * .25 + n2 * .25, .36, .7), .06, .36) * (1 - gb(46, 13, 61, 25, .4) * .9)
grass = np.clip(near(-7.5, -1.6) * .9 + gb(12, 38, 30, 48) * .7 + gb(44, 42, 58, 48) * .6 + gb(12, 11.4, 34, 17) * .6 + gb(41, 11.4, 66, 24) * .5 + hb(46, 11.4, 68, 15.8) * 1. + hb(46, 44.4, 69, 48.8) * 1. + hb(15.6, 22, 37.6, 38) * .5 + hb(14, 45, 40, 48.6) * .6, 0, 1) * S(n2 * .6 + n1 * .4, .24, .46)
paths = np.clip(gw(1.6, (37, 13), (22, 14), (13, 14)) + gw(1.6, (37, 13), (56, 15), (66, 22)) + gw(1.5, (37.4, 45), (24, 44), (13, 38)) + gw(1.5, (37.4, 45), (52, 46), (64, 44)) + hw(2.2, (13, 30), (46, 30)) + hw(1.3, (64, 13), (52, 13.4), (42, 14)) + hw(1.3, (64, 47), (52, 46.6), (44, 46)), 0, 1); grass *= 1 - paths * .9
wav = (sm2 - .5) * .9; rut = np.zeros((H, W), np.float32)
exec(SRC[SRC.index('def track('):SRC.index('M, Ra = west')])
track(gy - 63.4, left & (gy > 60)); track(hy - 63.4, ~left & (hy > 60)); track(gx + 3.6, gx < 0); track(gy + 3.6, left & (gy < 0)); track(hy + 3.6, ~left & (hy < 0)); track(gx - 81.4, left & (gx > 78)); track(hx - 83.6, hx > 80); track(gx - 37.4, left & (gy > 0) & (gy < 60))
rut *= S(n2, .3, .5); gut = (np.exp(-((gy + 1.6 + wav * .3) / .2) ** 2) * left + np.exp(-((hy + 1.6 + wav * .3) / .2) ** 2) * ~left) + np.exp(-((gx + 1.7 + wav * .3) / .2) ** 2) * (gy < 60) * .7 + np.exp(-((hx - 81.7 + wav * .3) / .2) ** 2) * (hy < 60) * .7
exec(SRC[SRC.index('mud = mix('):SRC.index('fur = .5')])  # mud, cobbles and grass exactly as in the north
wet = np.clip(S(1 - sm2 * .7 - n4 * .3, .54, .74) * (1 - grass), 0, 1) * (1 - .55 * pave); c *= (1 - .3 * wet)[..., None]
stain = lambda m_, col, k: mix(c, rgb(*col) * (.65 + .5 * n3)[..., None], np.clip(m_, 0, 1) * S(n4 * .6 + n2 * .4, .3, .6) * k)
c = stain(hb(12, 11.4, 46, 19.6), (196, 188, 168), .8); c = stain(hd(8, 38, 7), (190, 182, 164), .6); c = stain(hb(15, 21, 47, 39), (182, 174, 154), .5); c = stain(gb(53, 9, 62, 15) + gb(54, -3.4, 61, 0), (48, 42, 38), .8); c = stain(gb(46, 13, 61, 25), (150, 126, 90), .6); c = stain(gb(25, 11, 34, 18), (92, 72, 48), .6); c = stain(near(-2.6, -1.6) + near(1.6, 2.6), (84, 80, 66), .5)
c *= (1 - .34 * rut * (1 - .5 * pave) - .45 * np.clip(gut, 0, 1))[..., None]; hgt -= rut * .5 + gut * .5
straw = S(fbm(H, W, .45, 260, 95 / LM[0], 4 * 95 / LM[1]), .66, .72) * np.clip(L_ * S(gy, 59, 62) * .9 + R_ * S(hy, 59, 62) * .9 + .7 * gb(2, 38, 16, 49) + .7 * gb(24, 11, 34, 18) + .5 * near(2, 7) + .6 * hb(15, 21, 38, 39) + .4 * gb(-6, 4, 0, 40), 0, 1) * S(n4, .35, .55); c = mix(c, rgb(186, 164, 108), straw * .8); hgt += straw * .3
c = (c * (.9 + .2 * n1)[..., None] * .98).astype(np.float32)
# ---------- along the market street, start from a mirror image of what the first two paintings show there
exec(WEST[WEST.index('def load(n)'):WEST.index('E = np.array(')])
E = np.array([p[:2] for p in plan.path(plan.old, (-7.5, -11), (175.5, -11))]); lx = np.linspace(-7.5, 175.5, len(E)); X = np.interp(wx, E[:, 0], lx); d = np.abs(np.interp(wx, E[:, 0], E[:, 1])[None] - wy[:, None]); on = ((wx > E[0, 0]) & (wx < E[-1, 0]))[None] * 1.
for img, a, b, u0, wd in (('ground', -8, 84, -7.5, 95), ('ground2', 84, 176, 78, 97.5)): blend(d, on * ((X >= a) & (X < b))[None], load(img), np.broadcast_to(((X - u0) / wd)[None], d.shape), d / 77)
exec(SRC[SRC.index('g = hgt[::2'):SRC.index("for k, n in (('mill'")])
for k, n in (('gate', 'ground8'), ('garth', 'ground9')):
    x0, y0, x1, y1 = B[k]; a, b, p, q = round((x0 - X0) * PX), round((x1 - X0) * PX), round((Y1 - y1) * PX), round((Y1 - y0) * PX); save(n, c[p:q, a:b], None, q=85); save(n + '_n', nn[p // 2:q // 2, a // 2:b // 2], None, q=82); print(n, b - a, q - p, flush=True)
