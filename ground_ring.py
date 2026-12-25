# Paints the ground of Ringside, the old arena and the city wall behind it: ground13.
# Run:  blender -b --python ground_ring.py     (after the older painters, whose finished paintings it blends into along the shared streets)
import bpy, sys, os, numpy as np; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
exec(open(f'{HERE}/textures.py').read().split('\nN = 1024')[0])  # the same noise and saving helpers
import plan
SRC = open(f'{HERE}/ground_north.py').read(); WEST = open(f'{HERE}/ground_west.py').read()
rng = np.random.default_rng(71); PX = 31; X0, Y0, X1, Y1 = plan.bounds('ring')
exec(SRC[SRC.index('W, H = round('):SRC.index('mx, my = grow(')])  # canvas size, noise at the same grain, and grow()
inv = lambda X, Y: plan.inverse(plan.ring_xy, X, Y, 180., -80.)
x_, y_ = grow(lambda X, Y: inv(X, Y))
n1, n2, n3, n4 = F(2., 3), F(1.6, 14), F(.7, 200), F(1.8, 7); sm, sm2 = F(3.6, 8), F(3.6, 5); f, e, i = cells(H, W, int(LM[1] / .30), int(LM[0] / .28), .34, .5, wx=(sm - .5) * 3, wy=(sm2 - .5) * 3); st = S(e, .04, .26); del f, e
exec(SRC[SRC.index('jx, jy = ('):SRC.index('mb, mw, md =')])  # box, way and spot tools
box, way, dot = tools(x_, y_)
wd, wa = grow(lambda X, Y: plan.rwall_d(*inv(X, Y)), 4); od, = grow(lambda X, Y: plan.ring_d(np.array(plan.OVAL), *inv(X, Y)), 4)
jo = od + (sm - .5) * 1.4; inn, outs = S(-wd, 1.2, 3.), S(wd, 1.2, 3.); court = S(jo, plan.ODEEP + .2, plan.ODEEP + 1.4); road = S(-jo, -.4, .3) * (1 - S(-jo, 4.0, 5.2)); lane = S(-wd, 1.0, 2.) * (1 - S(-wd, 5.0, 6.6)); front = np.interp(y_, [0, 7, 20, 40, 60, 68], [5, 4.0, 1.1, -1.9, -2.6, -3]); west = 1 - S(x_ - front, -.6, .4)
gates = np.maximum.reduce([way(3.4, (72, 35), (92, 34)), way(3.4, (-4, 36), (22, 35)), way(2.2, (45, 68), (43.6, 58), (44, 44)), way(2.4, (47, 26), (47.6, 12), (48, 1))])
pave = np.maximum.reduce([.66 * west, .82 * road, .55 * S(y_, 65.6, 67), .5 * gates * (1 - court), .34 * lane]) * inn
pave = S(pave - .62 * S(sm * .5 + n1 * .25 + n2 * .25, .36, .7), .06, .36)
bank = np.exp(-(wd / 3.) ** 2); yards = inn * S(-jo, 4.4, 5.6) * S(-wd, 5.8, 7.) * (1 - west) * (1 - S(y_, 64.6, 66)); path = way(2.4, (6, -26), (40, -21.6), (62, -16.4), (80, -5), (94, 10), (101.6, 28), (104, 46), (104, 74))
grass = np.clip(outs * 1.05 * (1 - path * .85) + bank * .8 + yards * .85 + court * dot(30, 41, 5) * .5, 0, 1) * S(n2 * .55 + n1 * .45, .22, .43); grass *= 1 - gates * .8 * inn
wav = (sm2 - .5) * .9; rut = np.zeros((H, W), np.float32)
exec(SRC[SRC.index('def track('):SRC.index('M, Ra = west')])
track(od + 2.2, (od < 0) * 1.); track(wd + 3.6, (wd < 0) * 1.); track(x_ - front + 3.6, x_ < front); track(wd - 17.2, wd > 14); 
rut *= S(n2, .28, .48); gut = np.exp(-((od + 4.0 + wav * .3) / .2) ** 2) * .7 + np.exp(-((x_ - front + 1.0 + wav * .3) / .2) ** 2) * .7
exec(SRC[SRC.index('mud = mix('):SRC.index('fur = .5')])  # mud, cobbles and grass exactly as in the north
wet = np.clip(S(1 - sm2 * .7 - n4 * .3, .54, .74) * (1 - grass), 0, 1) * (1 - .55 * pave) * (1 - court * .7); c *= (1 - .3 * wet)[..., None]
stain = lambda m_, col, k: mix(c, rgb(*col) * (.65 + .5 * n3)[..., None], np.clip(m_, 0, 1) * S(n4 * .6 + n2 * .4, .3, .6) * k)
sand = mix(rgb(196, 174, 130), rgb(170, 146, 106), S(n1, .25, .75)) * (.72 + .34 * n2 + .22 * (n3 - .3))[..., None]; c = mix(c, sand, court * (1 - grass) * (.86 - .3 * S(n4, .5, .75))); hgt = hgt * (1 - court * .5) + court * n3 * .3  # the old arena floor
for a, b, r in ((37.4, 30.2, 3.3), (37.4, 30.2, 3.0)): q = np.hypot(x_ - a + (sm - .5) * .4, y_ - b + (sm2 - .5) * .4); c = mix(c, rgb(214, 206, 186), np.exp(-((q - r) / .12) ** 2) * court * S(n4, .3, .5) * (r > 3.1))
c = stain(dot(37.4, 30.2, 3.) * court, (150, 122, 84), .6); c = stain(dot(30, 41, 5), (96, 78, 56), .5); c = stain(dot(20, -1, 4) * inn, (78, 62, 46), .5)
bed = S(wd, 6, 7.6) * (1 - S(wd, 10.6, 12)) * S(np.interp(wa, *plan._RK), .6, .85); c = mix(c, rgb(46, 46, 34) * (.6 + .6 * n3)[..., None], bed * .9)
c *= (1 - .34 * rut * (1 - .5 * pave) - .45 * np.clip(gut, 0, 1))[..., None]; hgt -= rut * .5 + gut * .5
straw = S(fbm(H, W, .45, 260, 95 / LM[0], 4 * 95 / LM[1]), .66, .72) * np.clip(road * .6 + lane * .7 + court * .5 + west * .6 + gates * .5, 0, 1) * S(n4, .35, .55); c = mix(c, rgb(186, 164, 108), straw * .8); hgt += straw * .3
c = (c * (.9 + .2 * n1)[..., None] * .98).astype(np.float32)
# ---------- along the shared edges, start from a mirror image of what the neighbours show there
exec(WEST[WEST.index('def load(n)'):WEST.index('E = np.array(')]); A = lambda P: np.array([p[:2] for p in P]); uv = lambda k: (lambda b: (lambda X, Y: ((X - b[0]) / (b[2] - b[0]), (Y - b[1]) / (b[3] - b[1]))))(plan.bounds(k)); WX, WY = np.broadcast_to(wx[None], (H, W)), np.broadcast_to(wy[:, None], (H, W))
E = A(plan.path(plan.qy, (2, -7.6), (88, -7.6))); sy = np.interp(wx, E[:, 0], E[:, 1]); d = np.abs(sy[None] - WY); blend(d, ((wx > E[0, 0] - 4) & (wx < E[-1, 0]))[None] * 1., load('ground12'), *uv('quarry')(WX, sy[None] + d))
for P, img, k in ((plan.M_E, 'ground9', 'garth'), (plan.O_E[plan._ek - 4:], 'ground10', 'out')): E = A(P); sx = np.interp(wy, E[:, 1], E[:, 0]); d = np.abs(sx[:, None] - WX); blend(d, ((wy > E[0, 1]) & (wy <= E[-1, 1] + (1. if k == 'garth' else .6)))[:, None] * 1., load(img), *uv(k)(sx[:, None] - d, WY))
exec(SRC[SRC.index('g = hgt[::2'):SRC.index("for k, n in (('mill'")])
save('ground13', c, None, q=85); save('ground13_n', nn, None, q=82); print('done', W, H, flush=True)
