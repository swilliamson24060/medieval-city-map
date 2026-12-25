# Paints the ground of Tallboys, the block of rival towers: ground17.
# Run:  blender -b --python ground_tall.py     (after the older painters, whose finished paintings it blends into along the shared streets)
import bpy, sys, os, numpy as np; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
exec(open(f'{HERE}/textures.py').read().split('\nN = 1024')[0])  # the same noise and saving helpers
import plan
SRC = open(f'{HERE}/ground_north.py').read(); WEST = open(f'{HERE}/ground_west.py').read()
rng = np.random.default_rng(89); PX = 33; X0, Y0, X1, Y1 = plan.bounds('tall')
exec(SRC[SRC.index('W, H = round('):SRC.index('mx, my = grow(')])  # canvas size, noise at the same grain, and grow()
x_, y_ = [np.array(q, np.float32) for q in np.broadcast_arrays(wx[None], wy[:, None])]
n1, n2, n3, n4 = F(2., 3), F(1.6, 14), F(.7, 200), F(1.8, 7); sm, sm2 = F(3.6, 8), F(3.6, 5); f, e, i = cells(H, W, int(LM[1] / .30), int(LM[0] / .28), .34, .5, wx=(sm - .5) * 3, wy=(sm2 - .5) * 3); st = S(e, .04, .26); del f, e
exec(SRC[SRC.index('jx, jy = ('):SRC.index('mb, mw, md =')])  # box, way and spot tools
box, way, dot = tools(x_, y_); wav = (sm2 - .5) * .9; rut = np.zeros((H, W), np.float32)
exec(SRC[SRC.index('def track('):SRC.index('M, Ra = west')])
ld, la = grow(lambda X, Y: plan.line_d(plan.even(plan._spline(plan.ALANE, 8), 1.))(X, Y), 4); ed, = grow(lambda X, Y: plan.ring_d(plan._AA, X, Y), 4); sd, = grow(lambda X, Y: plan.line_d(plan.A_FS[::2] + plan.A_FS[-1:])(X, Y)[0], 4); nd, = grow(lambda X, Y: plan.line_d(plan.A_FN[::2] + plan.A_FN[-1:])(X, Y)[0], 4)
jd = ld + (sm - .5) * .8; lane = 1 - S(np.abs(jd), 2.0, 2.7); square = box(123, 165, 152.4, 187, .8); south = S(sd + (sm - .5) * .4, -.9, -.2); back = S(nd + (sm - .5) * .8, -.4, .2) * (y_ > 180)
west = box(88, 138, 98.6, 186, .7); east = np.maximum(box(176, 140, 206, 157.5, .8), box(197, 150, 209, 185, .8)); out_ = np.clip(back + west * (y_ > 162) + S(x_, 199, 203), 0, 1)
pave = np.maximum.reduce([.86 * lane, .84 * square, .74 * south, .5 * back, .66 * west, .64 * east, .6 * way(2.2, (116, 162), (116, 141)), .6 * way(2.0, (155.6, 168), (155.6, 148))])
pave = S(pave - .62 * S(sm * .5 + n1 * .25 + n2 * .25, .36, .7), .06, .36); city = 1 - S(ed, 3, 7)
yards = np.clip(1 - lane - square - south - back - west - east, 0, 1); grass = np.clip(yards * .75 * (1 - box(152, 176, 184, 188, 1) * .4) + out_ * (1 - S(ed, .8, 3.)) * (y_ > 170) * 1.1, 0, 1) * S(n2 * .55 + n1 * .45, .24, .44)
track(ld, np.abs(ld) < 2.4); track(ed - 2.6, (y_ > 178) & (ed < 5)); track(x_ - 96.4, (y_ < 178) & (y_ > 142) & (x_ < 99))
rut *= S(n2, .28, .48); gut = np.exp(-((ld + .1 + wav * .2) / .22) ** 2) * .8 * (1 - square)
exec(SRC[SRC.index('mud = mix('):SRC.index('fur = .5')])  # mud, cobbles and grass exactly as in the north
wet = np.clip(S(1 - sm2 * .7 - n4 * .3, .54, .74) * (1 - grass) + lane * .15 + square * .3, 0, 1) * (1 - .55 * pave); c *= (1 - .3 * wet)[..., None]
stain = lambda m_, col, k: mix(c, rgb(*col) * (.65 + .5 * n3)[..., None], np.clip(m_, 0, 1) * S(n4 * .6 + n2 * .4, .3, .6) * k)
moss = square * S(n4 * .5 + n1 * .5, .44, .62); c = mix(c, rgb(84, 96, 62) * (.6 + .6 * n3)[..., None], moss * .55)  # it never dries out
sun = np.exp(-((np.hypot(x_ - 137.5, y_ - 171.4) + (sm - .5) * .4 - 1.5) / .12) ** 2); c = mix(c, rgb(222, 196, 108), sun * S(n4, .28, .42) * .85)  # a ring of yellow paint where the sun lands
c = stain(box(154, 179, 182, 187, 1.), (158, 148, 130), .8); c = stain(dot(161, 176, 4), (150, 140, 122), .6); c = stain(dot(111, 176, 4), (120, 106, 84), .5)
c *= (1 - .34 * rut * (1 - .5 * pave) - .45 * np.clip(gut, 0, 1))[..., None]; hgt -= rut * .5 + gut * .5
straw = S(fbm(H, W, .45, 260, 95 / LM[0], 4 * 95 / LM[1]), .66, .72) * np.clip(lane * .5 + back * .6 + square * .3 + west * .5, 0, 1) * S(n4, .35, .55); c = mix(c, rgb(186, 164, 108), straw * .8); hgt += straw * .3
c = (c * (.9 + .2 * n1)[..., None] * .98).astype(np.float32)
# ---------- along the shared edges, start from a mirror image of what the neighbours show there
exec(WEST[WEST.index('def load(n)'):WEST.index('E = np.array(')]); A = lambda P: np.array([p[:2] for p in P]); uv = lambda k: (lambda b: (lambda X, Y: ((X - b[0]) / (b[2] - b[0]), (Y - b[1]) / (b[3] - b[1]))))(plan.bounds(k)); WX, WY = np.broadcast_to(wx[None], (H, W)), np.broadcast_to(wy[:, None], (H, W))
E = A(plan.A_S); sy = np.interp(wx, E[:, 0], E[:, 1]); d = np.abs(WY - sy[None]); blend(d, ((wx > E[0, 0]) & (wx < E[-1, 0]))[None] * 1., load('ground4'), *uv('raven')(WX, sy[None] - d))
E = A(plan.A_E); sy = np.interp(wx, E[:, 0], E[:, 1]); d = np.abs(WY - sy[None]); blend(d, ((wx > E[0, 0]) & (wx < E[-1, 0]))[None] * 1., load('ground16'), *uv('snail')(WX, sy[None] - d))
E = A(plan.T_E); sx = np.interp(wy, E[:, 1], E[:, 0]); d = np.abs(WX - sx[:, None]); blend(d, ((wy > E[0, 1]) & (wy < E[-1, 1]))[:, None] * 1., load('ground15'), *uv('tum')(sx[:, None] - d, WY))
exec(SRC[SRC.index('g = hgt[::2'):SRC.index("for k, n in (('mill'")])
save('ground17', c, None, q=85); save('ground17_n', nn, None, q=82); print('done', W, H, flush=True)
