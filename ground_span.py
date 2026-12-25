# Paints the ground of Longstride: the river bed, the quay on the city's side and the meadow on the far bank: ground18.
# Run:  blender -b --python ground_span.py     (after the older painters, whose finished paintings it blends into along the shared streets)
import bpy, sys, os, numpy as np; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
exec(open(f'{HERE}/textures.py').read().split('\nN = 1024')[0])  # the same noise and saving helpers
import plan
SRC = open(f'{HERE}/ground_north.py').read(); WEST = open(f'{HERE}/ground_west.py').read()
rng = np.random.default_rng(97); PX = 29; X0, Y0, X1, Y1 = plan.bounds('span')
exec(SRC[SRC.index('W, H = round('):SRC.index('mx, my = grow(')])  # canvas size, noise at the same grain, and grow()
x_, y_ = [np.array(q, np.float32) for q in np.broadcast_arrays(wx[None], wy[:, None])]
n1, n2, n3, n4 = F(2., 3), F(1.6, 14), F(.7, 200), F(1.8, 7); sm, sm2 = F(3.6, 8), F(3.6, 5); f, e, i = cells(H, W, int(LM[1] / .30), int(LM[0] / .28), .34, .5, wx=(sm - .5) * 3, wy=(sm2 - .5) * 3); st = S(e, .04, .26); del f, e
exec(SRC[SRC.index('jx, jy = ('):SRC.index('mb, mw, md =')])  # box, way and spot tools
box, way, dot = tools(x_, y_); wav = (sm2 - .5) * .9; rut = np.zeros((H, W), np.float32)
exec(SRC[SRC.index('def track('):SRC.index('M, Ra = west')])
qd, fd = grow(lambda X, Y: plan.span_parts(X, Y), 4); bd, ba = grow(lambda X, Y: plan.line_d(plan.even(plan._spline(plan.BR, 8), 1.))(X, Y), 4); hz = np.where(qd <= 0, 0, plan.QBED + np.where(fd > 0, plan._s(fd / 8.4) * (.62 - plan.QBED), 0)); quay = 1 - S(qd, -.1, .3); land = S(fd, 4.2, 6.4)
road = (1 - S(np.abs(bd + (sm - .5) * .9), 2.0, 2.9)) * (x_ < -160); path_ = np.maximum(way(1.5, (-182, 30), (-181, 12), (-184, -6), (-180, -16)), way(1.5, (-184, 30), (-183, 44), (-178, 53))) * land
pave = np.maximum(.72 * quay, .66 * road); pave = S(pave - .62 * S(sm * .5 + n1 * .25 + n2 * .25, .36, .7), .06, .36)
grass = np.clip(land * (1 - road) * (1 - .85 * np.clip(path_, 0, 1)) * 1.1 + quay * (y_ < -8) * .55, 0, 1) * S(n2 * .55 + n1 * .45, .18, .36)
track(bd, (np.abs(bd) < 2) & (x_ < -172)); track(qd + 9.8, (y_ < 60) & (y_ > -8) & (qd > -13)); rut *= S(n2, .28, .48)
exec(SRC[SRC.index('mud = mix('):SRC.index('fur = .5')])  # mud, cobbles and grass exactly as in the north
wet = np.clip(S(1 - sm2 * .7 - n4 * .3, .54, .74) * (1 - grass), 0, 1) * (1 - .55 * pave); c *= (1 - .3 * wet)[..., None]
stain = lambda m_, col, k: mix(c, rgb(*col) * (.65 + .5 * n3)[..., None], np.clip(m_, 0, 1) * S(n4 * .6 + n2 * .4, .3, .6) * k)
low = (1 - S(hz + (n4 - .5) * .3, -.45, -.1)) * (1 - quay); silt = mix(rgb(128, 114, 90), rgb(98, 90, 72), S(n1, .3, .7)) * (.7 + .34 * n2 + .24 * (n3 - .3))[..., None]; c = mix(c, silt, low * .9); hgt = hgt * (1 - low * .6) + low * n3 * .3
tide = np.exp(-((hz + .72 + (n4 - .5) * .24) / .12) ** 2) * low; c = mix(c, rgb(84, 76, 46) * (.6 + .6 * n3)[..., None], tide * S(n2, .35, .6) * .8)  # a line of weed and sticks where the water last stood
damp = 1 - S(hz, -1.05, -.62); c *= (1 - .42 * damp * (1 - quay))[..., None]; deep = 1 - S(hz, -1.7, -1.05); c = mix(c, rgb(44, 48, 38) * (.6 + .6 * n3)[..., None], deep * (1 - quay))
for x, y, r in ((-187, 8, 2.2), (-192, 40, 2.), (-179, 44, 1.6), (-190, -2, 1.8)): c = stain(dot(x, y, r) * land, (112, 128, 62), .5)
c = stain(road, (128, 116, 98), .3); c = stain(way(2., (-104, 4), (-97, 4)), (150, 140, 122), .3)
bloom = land * (1 - road) * (F(.5, 330) > .80) * S(n1, .45, .6); c = mix(c, rgb(214, 208, 170), bloom * .7)  # daisies
c *= (1 - .34 * rut * (1 - .5 * pave))[..., None]; hgt = hgt - rut * .5
straw = S(fbm(H, W, .45, 260, 95 / LM[0], 4 * 95 / LM[1]), .66, .72) * np.clip(road * .7 + quay * .6 + tide, 0, 1) * S(n4, .35, .55); c = mix(c, rgb(186, 164, 108), straw * .8); hgt = hgt + straw * .3
c = (c * (.9 + .2 * n1)[..., None] * .98).astype(np.float32); hgt = np.broadcast_to(hgt, (H, W))
# ---------- along the shared edges, start from a mirror image of what the neighbours show there
exec(WEST[WEST.index('def load(n)'):WEST.index('E = np.array(')]); A = lambda P: np.array([p[:2] for p in P]); uv = lambda k: (lambda b: (lambda X, Y: ((X - b[0]) / (b[2] - b[0]), (Y - b[1]) / (b[3] - b[1]))))(plan.bounds(k)); WX, WY = np.broadcast_to(wx[None], (H, W)), np.broadcast_to(wy[:, None], (H, W))
E = A(plan.P_K)[1:]; sx = np.interp(wy, E[:, 1], E[:, 0]); d = np.abs(sx[:, None] - WX); blend(d, ((wy > E[0, 1]) & (wy < E[-1, 1]))[:, None] * 1., load('ground7'), *uv('mound')(sx[:, None] + d, WY))
E = A(plan.P_S); sy = np.interp(wx, E[:, 0], E[:, 1]); d = np.abs(WY - sy[None]); blend(d, ((wx > E[0, 0]) & (wx < E[-1, 0]))[None] * 1., load('ground11'), *uv('scant')(WX, sy[None] - d))
exec(SRC[SRC.index('g = hgt[::2'):SRC.index("for k, n in (('mill'")])
save('ground18', c, None, q=85); save('ground18_n', nn, None, q=82); print('done', W, H, flush=True)
