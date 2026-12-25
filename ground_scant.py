# Paints the ground of Scantwall, the south-west corner: ground11.
# Run:  blender -b --python ground_scant.py     (after the older painters, whose finished paintings it blends into along the shared streets)
import bpy, sys, os, numpy as np; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
exec(open(f'{HERE}/textures.py').read().split('\nN = 1024')[0])  # the same noise and saving helpers
import plan
SRC = open(f'{HERE}/ground_north.py').read(); WEST = open(f'{HERE}/ground_west.py').read()
rng = np.random.default_rng(61); PX = 34; X0, Y0, X1, Y1 = plan.bounds('scant')
exec(SRC[SRC.index('W, H = round('):SRC.index('mx, my = grow(')])  # canvas size, noise at the same grain, and grow()
x_, y_ = grow(lambda X, Y: plan.inverse(plan.scant_xy, X, Y, -95.4, -72.))
n1, n2, n3, n4 = F(2., 3), F(1.6, 14), F(.7, 200), F(1.8, 7); sm, sm2 = F(3.6, 8), F(3.6, 5); f, e, i = cells(H, W, int(LM[1] / .30), int(LM[0] / .28), .34, .5, wx=(sm - .5) * 3, wy=(sm2 - .5) * 3); st = S(e, .04, .26); del f, e
exec(SRC[SRC.index('jx, jy = ('):SRC.index('mb, mw, md =')])  # box, way and spot tools
box, way, dot = tools(x_, y_)
wd, wa = grow(lambda X, Y: plan.wall_d(*plan.inverse(plan.scant_xy, X, Y, -95.4, -72.)), 4); inn = S(-wd, 1.5, 3.5); outs = S(wd, 1.5, 3.5); gone = S(wa, 6., 7.4)  # city side, far side, and where the wall has gone
cut = way(3.6, *plan.SHORTCUT); lane = way(3.4, (92, -5.4), (72, -5.0), (64, -.4), (57, 4.0), (47.4, 4.4), (43, 5), (33, .6), (31, -1)); west = way(3.2, (-2.2, 66), (-2., 30), (-2.6, 14), (3, 6), (14, 2), (22, -1.6))
pave = np.maximum.reduce([.80 * S(y_, 57.4, 58.6), .48 * S(x_, 83.4, 84.6), .86 * cut * S(y_, 2, 10) + .5 * cut * (1 - S(y_, 2, 10)), .56 * lane, .34 * west, .5 * box(20, -6, 32, 4), .5 * box(52, 3, 65, 8.4)])
pave = S(pave - .62 * S(sm * .5 + n1 * .25 + n2 * .25, .36, .7), .06, .36)
bank = np.exp(-(wd / 2.6) ** 2) * S(wa, 3.2, 4.4); yard = box(11, 13, 73, 47, .4)
grass = np.clip(outs * (1.05 - .5 * cut) + bank * 1.0 + yard * .62 + box(5, -8, 21, 13) * .9 * inn + S(-x_, 3.6, 4.6) * inn * .8, 0, 1) * S(n2 * .55 + n1 * .45, .22, .43)
paths = np.clip(way(1.6, (49, 30), (38, 33), (26, 31), (14, 26), (1, 25.4)) + way(1.5, (50, 38), (62, 33), (73, 24), (84, 22)) + way(1.4, (26, 41), (32, 33)) + way(1.4, (46, -13), (30, -18), (10, -17), (-7, -8)) + way(1.3, (47, -16), (60, -21), (76, -25), (90, -26)) + way(1.2, (62, 33), (61, 20)) + dot(60.4, 28.6, 2.6) + dot(26, 36.4, 3.4) * .8 + way(1.2, (-14, 50), (-12, 24), (-6, 2)) * .7, 0, 1); grass *= 1 - paths * .9
soil = np.clip(sum(box(a, b, a + 7.4, b + 4.4, .15) for a, b in ((11, -21.6), (20.4, -23), (29.8, -21.6))) + box(9.4, 1, 16.4, 9.6, .2), 0, 1); wav = (sm2 - .5) * .9; rut = np.zeros((H, W), np.float32)
exec(SRC[SRC.index('def track('):SRC.index('M, Ra = west')])
D = x_ - np.interp(y_, [p[1] for p in plan.SHORTCUT], [p[0] for p in plan.SHORTCUT]); track(D - .8, y_ < 58); track(D + .8, y_ < 58); track(y_ - 61.8, y_ > 58); track(x_ - 86.6, x_ > 84); track(y_ + 5.2 - .4 * (84 - x_) * (x_ < 72) * .35, (x_ > 66) & (y_ < 0)); track(x_ + 2.2, (y_ > 14) & (x_ < 0))
rut *= S(n2, .28, .48); gut = np.exp(-((y_ - 59.5 + wav * .3) / .2) ** 2) + np.exp(-((x_ - 85.3 + wav * .3) / .2) ** 2) * (y_ > -4) * .7
exec(SRC[SRC.index('mud = mix('):SRC.index('fur = .5')])  # mud, cobbles and grass exactly as in the north
fur = .5 + .5 * np.sin(x_ * 2 * np.pi / .9); c = mix(c, rgb(74, 56, 42) * (.7 + .4 * fur + .3 * n3)[..., None], soil * .92); hgt += soil * fur * .5
wet = np.clip(S(1 - sm2 * .7 - n4 * .3, .54, .74) * (1 - grass), 0, 1) * (1 - .55 * pave); c *= (1 - .3 * wet)[..., None]
stain = lambda m_, col, k: mix(c, rgb(*col) * (.65 + .5 * n3)[..., None], np.clip(m_, 0, 1) * S(n4 * .6 + n2 * .4, .3, .6) * k)
c = stain(box(20, -7, 32, 5), (190, 182, 164), .75); c = stain(dot(47, -3, 6), (168, 160, 144), .7); c = stain(np.exp(-(wd / 1.7) ** 2) * S(wa, 4.6, 5.4), (170, 162, 146), .42); c = stain(dot(26, 36.4, 3.6), (192, 168, 122), .9); c = stain(dot(4, 43, 4), (46, 42, 40), .75); c = stain(box(56, 47, 61, 48.6), (92, 52, 46), .7)
bed = S(wd, 6, 7.6) * (1 - S(wd, 10.6, 12)) * (1 - S(wa, 2.6, 3.8)); c = mix(c, rgb(46, 46, 34) * (.6 + .6 * n3)[..., None], bed * .9)
c *= (1 - .34 * rut * (1 - .5 * pave) - .45 * np.clip(gut, 0, 1))[..., None]; hgt -= rut * .5 + gut * .5
straw = S(fbm(H, W, .45, 260, 95 / LM[0], 4 * 95 / LM[1]), .66, .72) * np.clip(S(y_, 58, 60) * .8 + .5 * cut + .6 * box(12, 14, 46, 32) + .5 * lane + .7 * dot(4, -4.5, 4) + .5 * west, 0, 1) * S(n4, .35, .55); c = mix(c, rgb(186, 164, 108), straw * .8); hgt += straw * .3
c = (c * (.9 + .2 * n1)[..., None] * .98).astype(np.float32)
# ---------- along the shared edges, start from a mirror image of what the neighbours show there
exec(WEST[WEST.index('def load(n)'):WEST.index('E = np.array(')]); A = lambda P: np.array([p[:2] for p in P]); uv = lambda k: (lambda b: (lambda X, Y: ((X - b[0]) / (b[2] - b[0]), (Y - b[1]) / (b[3] - b[1]))))(plan.bounds(k)); WX, WY = np.broadcast_to(wx[None], (H, W)), np.broadcast_to(wy[:, None], (H, W))
E = A(plan.SC_N); o = np.argsort(E[:, 0]); sy = np.interp(wx, E[o, 0], E[o, 1]); d = np.abs(sy[None] - WY); blend(d, ((wx > E[:, 0].min()) & (wx < E[:, 0].max()))[None] * 1., load('ground7'), *uv('mound')(WX, sy[None] + d))
for P, img, k in ((plan.G_W, 'ground8', 'gate'), (plan.O_W[:51], 'ground10', 'out')): E = A(P)[::-1]; sx = np.interp(wy, E[:, 1], E[:, 0]); d = np.abs(sx[:, None] - WX); blend(d, ((wy > E[0, 1]) & (wy <= E[-1, 1] + (.6 if k == 'out' else 0)))[:, None] * 1., load(img), *uv(k)(sx[:, None] + d, WY))
exec(SRC[SRC.index('g = hgt[::2'):SRC.index("for k, n in (('mill'")])
save('ground11', c, None, q=85); save('ground11_n', nn, None, q=82); print('done', W, H, flush=True)
