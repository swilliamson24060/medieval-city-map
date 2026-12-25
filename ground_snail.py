# Paints the ground of Snailsway, one lane coiled up like a shell: ground16.
# Run:  blender -b --python ground_snail.py     (after the older painters, whose finished paintings it blends into along the shared streets)
import bpy, sys, os, numpy as np; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
exec(open(f'{HERE}/textures.py').read().split('\nN = 1024')[0])  # the same noise and saving helpers
import plan
SRC = open(f'{HERE}/ground_north.py').read(); WEST = open(f'{HERE}/ground_west.py').read()
rng = np.random.default_rng(83); PX = 33; X0, Y0, X1, Y1 = plan.bounds('snail')
exec(SRC[SRC.index('W, H = round('):SRC.index('mx, my = grow(')])  # canvas size, noise at the same grain, and grow()
inv = lambda X, Y: plan.inverse(plan.snail_xy, X, Y, plan.NX0, plan.NY0)
x_, y_ = grow(lambda X, Y: inv(X, Y))
n1, n2, n3, n4 = F(2., 3), F(1.6, 14), F(.7, 200), F(1.8, 7); sm, sm2 = F(3.6, 8), F(3.6, 5); f, e, i = cells(H, W, int(LM[1] / .30), int(LM[0] / .28), .34, .5, wx=(sm - .5) * 3, wy=(sm2 - .5) * 3); st = S(e, .04, .26); del f, e
exec(SRC[SRC.index('jx, jy = ('):SRC.index('mb, mw, md =')])  # box, way and spot tools
box, way, dot = tools(x_, y_); wav = (sm2 - .5) * .9; rut = np.zeros((H, W), np.float32)
exec(SRC[SRC.index('def track('):SRC.index('M, Ra = west')])
cd, ct = grow(lambda X, Y: plan.coil_d(*inv(X, Y)), 4); cd = np.where(np.abs(cd) < 60, cd, 60); r = np.hypot(x_, y_); ed, = grow(lambda X, Y: plan.ring_d(np.array([p[:2] for p in plan.REGIONS['snail']][::2]), X, Y), 4)
jd = cd + (sm - .5) * .7; lane = 1 - S(np.abs(jd), 2.0, 2.6); first = ct < 1; band = S(jd, 2.0, 2.6); outside = first * S(jd, 11.2, 12.) + (r > 47.5); court = (1 - S(r, 12, 16)) * (jd < -1.8) + 0; court = np.clip((ct > 1) * (1 - S(jd, -2.4, -1.8)) + (r < 8), 0, 1)
city = np.clip((1 - S(x_, -26, -20)) * (1 - S(y_, 32, 40)) + (1 - S(y_, -40, -37)), 0, 1); outside = np.clip(outside, 0, 1)
pave = np.maximum.reduce([.86 * lane, .7 * outside * city, .42 * outside * (1 - city), .74 * court, .7 * way(3., (-26, -40), (-14, -34))])
pave = S(pave - .62 * S(sm * .5 + n1 * .25 + n2 * .25, .36, .7), .06, .36)
grass = np.clip(outside * (1 - city) * S(6.0 - ed, 0, 2.5) * 1.1 + outside * dot(44, -30, 8) + (first * 0), 0, 1) * S(n2 * .55 + n1 * .45, .24, .44)
track(cd, np.abs(cd) < 2); track(cd - 14.0, first & (cd > 11.4)); track(y_ + 46.4, y_ < -43)
rut *= S(n2, .28, .48); gut = np.exp(-((cd + .1 + wav * .2) / .22) ** 2) * .8
exec(SRC[SRC.index('mud = mix('):SRC.index('fur = .5')])  # mud, cobbles and grass exactly as in the north
wet = np.clip(S(1 - sm2 * .7 - n4 * .3, .54, .74) * (1 - grass) + lane * .15, 0, 1) * (1 - .55 * pave); c *= (1 - .3 * wet)[..., None]
stain = lambda m_, col, k: mix(c, rgb(*col) * (.65 + .5 * n3)[..., None], np.clip(m_, 0, 1) * S(n4 * .6 + n2 * .4, .3, .6) * k)
q = np.exp(-(((cd * 1.0 + 1.3 + .5 * np.sin(ct * 60)) + (sm - .5) * .3) / .07) ** 2) * (np.abs(cd) < 2.2) * S(n4, .34, .5); c = mix(c, rgb(206, 208, 196), q * .7)  # a long silver trail
ring = np.exp(-(((r + (sm - .5) * .5) % 1.7 - .85) / .10) ** 2) * court * (r < 9.5); c *= (1 - .3 * ring)[..., None]
c = stain(dot(-36.5, 31, 5.4), (168, 146, 106), .8); c = stain(lane, (120, 112, 98), .25)
c *= (1 - .34 * rut * (1 - .5 * pave) - .45 * np.clip(gut, 0, 1))[..., None]; hgt -= rut * .5 + gut * .5
straw = S(fbm(H, W, .45, 260, 95 / LM[0], 4 * 95 / LM[1]), .66, .72) * np.clip(lane * .5 + outside * .6 + court * .4, 0, 1) * S(n4, .35, .55); c = mix(c, rgb(186, 164, 108), straw * .8); hgt += straw * .3
c = (c * (.9 + .2 * n1)[..., None] * .98).astype(np.float32)
# ---------- along the shared edges, start from a mirror image of what the neighbours show there
exec(WEST[WEST.index('def load(n)'):WEST.index('E = np.array(')]); A = lambda P: np.array([p[:2] for p in P]); uv = lambda k: (lambda b: (lambda X, Y: ((X - b[0]) / (b[2] - b[0]), (Y - b[1]) / (b[3] - b[1]))))(plan.bounds(k)); WX, WY = np.broadcast_to(wx[None], (H, W)), np.broadcast_to(wy[:, None], (H, W))
E = A(plan._ne); sy = np.interp(wx, E[:, 0], E[:, 1]); d = np.abs(WY - sy[None]); blend(d, ((wx > E[0, 0]) & (wx < E[-1, 0]))[None] * 1., load('ground12'), *uv('quarry')(WX, sy[None] - d))
E = A(plan.RAV_E); sx = np.interp(wy, E[:, 1], E[:, 0]); d = np.abs(WX - sx[:, None]); blend(d, ((wy > E[0, 1]) & (wy < E[-1, 1]))[:, None] * 1., load('ground4'), *uv('raven')(sx[:, None] - d, WY))
exec(SRC[SRC.index('g = hgt[::2'):SRC.index("for k, n in (('mill'")])
save('ground16', c, None, q=85); save('ground16_n', nn, None, q=82); print('done', W, H, flush=True)
