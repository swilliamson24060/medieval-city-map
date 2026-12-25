# Paints the ground of Long Quarrel, round the old quarry: ground12.
# Run:  blender -b --python ground_quarry.py     (after the older painters, whose finished paintings it blends into along the shared streets)
import bpy, sys, os, numpy as np; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
exec(open(f'{HERE}/textures.py').read().split('\nN = 1024')[0])  # the same noise and saving helpers
import plan
SRC = open(f'{HERE}/ground_north.py').read(); WEST = open(f'{HERE}/ground_west.py').read()
rng = np.random.default_rng(67); PX = 34; X0, Y0, X1, Y1 = plan.bounds('quarry')
exec(SRC[SRC.index('W, H = round('):SRC.index('mx, my = grow(')])  # canvas size, noise at the same grain, and grow()
x_, y_ = grow(lambda X, Y: plan.inverse(plan.quarry_xy, X, Y, 180., -4.))
n1, n2, n3, n4 = F(2., 3), F(1.6, 14), F(.7, 200), F(1.8, 7); sm, sm2 = F(3.6, 8), F(3.6, 5); f, e, i = cells(H, W, int(LM[1] / .30), int(LM[0] / .28), .34, .5, wx=(sm - .5) * 3, wy=(sm2 - .5) * 3); st = S(e, .04, .26); del f, e
exec(SRC[SRC.index('jx, jy = ('):SRC.index('mb, mw, md =')])  # box, way and spot tools
box, way, dot = tools(x_, y_)
ra, sa = grow(lambda X, Y: tuple(plan.ring_d(A, *plan.inverse(plan.quarry_xy, X, Y, 180., -4.)) for A in (plan._RA, plan._SA)), 4); hole, deep = S(ra, 0, .3), S(sa, 0, .3); up = 1 - hole
cart = way(4.2, (61, -6), (61, 6), (64.6, 12), (64, 15.8), (45, 16), (28, 16), (19.4, 20), (19, 34), (21, 43), (30, 43.6)) * (1 - deep) + way(4.0, (24, 38.6), (40, 38.8), (53, 38), (54, 30), (44, 24)) * deep
pave = np.maximum.reduce([.62 * (1 - S(x_, -.6, .4)), .66 * (1 - S(y_, -.6, .4)), .44 * S(x_, 79.4, 80.6), .5 * S(y_, 59.4, 60.6), .8 * way(2.6, (-1, 25), (14.6, 25)), .8 * way(2.8, (61, -1), (61, 11)) * up, .7 * way(2.6, (54, 61), (54, 46.6)), .5 * box(10.4, 10, 15, 50) * up])
pave = S(pave - .62 * S(sm * .5 + n1 * .25 + n2 * .25, .36, .7), .06, .36) * up
grass = np.clip(up * box(10.6, 10.6, 69, 49, .3) * .85 + hole * (1 - deep) * .55 * (1 - cart) + deep * (dot(56, 27, 6.5) * .8 + dot(27, 23, 3.4) * .7 + dot(60, 38, 4) * .7), 0, 1) * S(n2 * .55 + n1 * .45, .26, .47); paths = np.clip(cart + way(1.4, (24, 34), (34, 26), (50, 24)) * deep, 0, 1); grass *= 1 - paths * .9
wav = (sm2 - .5) * .9; rut = np.zeros((H, W), np.float32)
exec(SRC[SRC.index('def track('):SRC.index('M, Ra = west')])
track(x_ + 3.2, (x_ < 0) & (y_ < 60)); track(y_ + 3.4, y_ < 0); track(x_ - 83.4, x_ > 80); track(y_ - 63.4, y_ > 60); track(y_ - 15.2, (hole > .5) & (deep < .5) & (y_ < 19)); track(y_ - 16.8, (hole > .5) & (deep < .5) & (y_ < 19)); track(x_ - 60.3, y_ < 13); track(x_ - 61.9, y_ < 13); track(y_ - 38.0, (deep > .5) & (y_ > 36)); track(y_ - 39.4, (deep > .5) & (y_ > 36))
rut *= S(n2, .28, .48); gut = (np.exp(-((y_ + 1.6 + wav * .3) / .2) ** 2) + np.exp(-((y_ - 61.6 + wav * .3) / .2) ** 2) + np.exp(-((x_ + 1.6 + wav * .3) / .2) ** 2) * (np.abs(y_ - 30) < 31) + np.exp(-((x_ - 81.6 + wav * .3) / .2) ** 2) * (np.abs(y_ - 30) < 31)) * .8
exec(SRC[SRC.index('mud = mix('):SRC.index('fur = .5')])  # mud, cobbles and grass exactly as in the north
wet = np.clip(S(1 - sm2 * .7 - n4 * .3, .54, .74) * (1 - grass) + deep * dot(56, 27, 5) * .8, 0, 1) * (1 - .55 * pave); c *= (1 - .3 * wet)[..., None]
stain = lambda m_, col, k: mix(c, rgb(*col) * (.65 + .5 * n3)[..., None], np.clip(m_, 0, 1) * S(n4 * .6 + n2 * .4, .3, .6) * k)
bare = np.clip(hole * (1 - grass), 0, 1); c = mix(c, rgb(176, 166, 146) * (.62 + .3 * n1 + .3 * n3)[..., None], bare * (.5 + .4 * S(n2, .35, .6)))  # pale stone dust over everything below the rim
c = stain(way(3.4, (61, -6), (61, 12)) + way(3., (-4, 30), (-4, 10)) * .4, (182, 172, 152), .5); c = stain(dot(30, 30, 5) * deep, (92, 78, 60), .6); c = stain(dot(-.6, 14, 2), (60, 60, 58), .4)
c *= (1 - .34 * rut * (1 - .5 * pave) - .45 * np.clip(gut, 0, 1))[..., None]; hgt -= rut * .5 + gut * .5
straw = S(fbm(H, W, .45, 260, 95 / LM[0], 4 * 95 / LM[1]), .66, .72) * np.clip((1 - S(x_, -2, 0)) * .7 + (1 - S(y_, -2, 0)) * .7 + S(y_, 60, 62) * .5 + .6 * box(40, 9, 52, 13), 0, 1) * S(n4, .35, .55); c = mix(c, rgb(186, 164, 108), straw * .8); hgt += straw * .3
c = (c * (.9 + .2 * n1)[..., None] * .98).astype(np.float32)
# ---------- along the shared edges, start from a mirror image of what the neighbours show there
exec(WEST[WEST.index('def load(n)'):WEST.index('E = np.array(')]); WX, WY = np.broadcast_to(wx[None], (H, W)), np.broadcast_to(wy[:, None], (H, W))
E = np.array([p[:2] for p in plan.CY_E]); sx = np.interp(wy, E[:, 1], E[:, 0]); ly = np.interp(wy, E[:, 1], np.linspace(-11, 66, len(E))); d = np.abs(sx[:, None] - WX); blend(d, ((wy > E[0, 1]) & (wy < E[-1, 1]))[:, None] * 1., load('ground2'), (175.5 - d - 78) / 97.5, np.broadcast_to(((ly + 11) / 77)[:, None], d.shape))
E = np.array([p[:2] for p in plan._T]); b = plan.bounds('raven'); sy = np.interp(wx, E[:, 0], E[:, 1]); d = np.abs(sy[None] - WY); blend(d, ((wx > E[0, 0]) & (wx < E[-1, 0]))[None] * 1., load('ground4'), (WX - b[0]) / (b[2] - b[0]), (sy[None] + d - b[1]) / (b[3] - b[1]))
exec(SRC[SRC.index('g = hgt[::2'):SRC.index("for k, n in (('mill'")])
save('ground12', c, None, q=85); save('ground12_n', nn, None, q=82); print('done', W, H, flush=True)
