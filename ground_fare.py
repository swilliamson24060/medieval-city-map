# Paints the ground of Farewell: the moat, the queen's road and the fields outside the second gate: ground19.
# Run:  blender -b --python ground_fare.py     (after the older painters, whose finished paintings it blends into along the shared edges)
import bpy, sys, os, numpy as np; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
exec(open(f'{HERE}/textures.py').read().split('\nN = 1024')[0])  # the same noise and saving helpers
import plan
SRC = open(f'{HERE}/ground_north.py').read(); WEST = open(f'{HERE}/ground_west.py').read()
rng = np.random.default_rng(103); PX = 27; X0, Y0, X1, Y1 = plan.bounds('fare')
exec(SRC[SRC.index('W, H = round('):SRC.index('mx, my = grow(')])  # canvas size, noise at the same grain, and grow()
x_, y_ = [np.array(q, np.float32) for q in np.broadcast_arrays(wx[None], wy[:, None])]
n1, n2, n3, n4 = F(2., 3), F(1.6, 14), F(.7, 200), F(1.8, 7); sm, sm2 = F(3.6, 8), F(3.6, 5); f, e, i = cells(H, W, int(LM[1] / .30), int(LM[0] / .28), .34, .5, wx=(sm - .5) * 3, wy=(sm2 - .5) * 3); st = S(e, .04, .26); del f, e
exec(SRC[SRC.index('jx, jy = ('):SRC.index('mb, mw, md =')])  # box, way and spot tools
box, way, dot = tools(x_, y_); wav = (sm2 - .5) * .9; rut = np.zeros((H, W), np.float32)
exec(SRC[SRC.index('def track('):SRC.index('M, Ra = west')])
line = lambda P: grow(lambda X, Y: plan.line_d(plan.even(plan._spline(P, 8), 1.))(X, Y), 4); (hd, ha), (ed, ea), (nd, na), (sd, sa), (wd, wa) = [line(P) for P in (plan.HROAD, plan.EROAD, plan.NROAD, plan.SLANE, plan.WALL_E)]; hz, = grow(plan.moat, 4)
strip = lambda d, w: 1 - S(np.abs(d + (sm - .5) * .9), w - .4, w + .7); hi, ea_, no, sl = strip(hd, 3.1), strip(ed, 2.6), strip(nd, 2.5), strip(sd, 2.0); road = np.maximum.reduce([hi, ea_, no, sl])
inside = S(-wd, 1.2, 2.2) * (1 - S(y_ + jy, 46, 62)); fade = 1 - S(np.hypot(x_ - 274, y_ + 5), 34, 86)  # paving gives out with distance from the gate
paths = np.clip(np.maximum.reduce([way(1.5, (308, 49), (297.5, 55.6), (287, 62), (288, 72), (302, 74)), way(1.4, (326, 58), (316, 63), (306, 72)), way(1.5, (337, 32), (346, 38), (350, 45), (352, 40)), way(1.7, (344, 1), (341, -8), (350, -12)), way(1.3, (300, -6), (299, -20), (299, -30)), way(1.3, (311, -4), (314, -20), (324, -22), (336, -14)), way(1.4, (350, 1), (357, 12), (354, 22)), way(1.3, (293, 0), (293, 14), (300, 15)), way(1.4, (322, 12), (320, 32), (319, 46))]), 0, 1)
yard = np.maximum.reduce([box(301, 3, 334, 14), box(302, 14, 332, 52) * .55, box(310, -14, 334, -5), box(334, -30, 358, -10) * .75, dot(338.4, 71, 7), box(290, 5, 298, 17) * .6, dot(327.6, -23.6, 5), box(343, 0, 362, 10) * .7])
pave = np.maximum.reduce([.97 * hi * (.55 + .45 * fade), .42 * ea_, .4 * no * (1 - S(na, 30, 60)), .5 * sl, .5 * inside * (1 - S(y_ + jy, 4, 22)), .95 * box(289.5, -9.5, 297, -.5), .6 * yard * (1 - S(y_ + jy, 9, 16)) * (1 - S(x_ + jx, 330, 338)) * S(y_, 0, 3)]); pave = S(pave - .62 * S(sm * .5 + n1 * .25 + n2 * .25, .36, .7), .06, .36)
grass = np.clip(1.12 - 1.1 * np.maximum.reduce([road, .92 * paths, yard * .8, inside * .5]), 0, 1) * S(n2 * .55 + n1 * .45, .16, .36)
soil = np.clip(np.maximum.reduce([dot(x, y, r) for x, y, r in ((355, 20, 6.5), (360, 20, 5), (352, 16, 3.5))]), 0, 1); grass *= 1 - .8 * soil
for d in (hd, ed, nd): track(d - .75, np.abs(d) < 2.4); track(d + .85, np.abs(d) < 2.4)
track(sd, np.abs(sd) < 1.6); rut *= S(n2, .28, .48)
exec(SRC[SRC.index('mud = mix('):SRC.index('fur = .5')])  # mud, cobbles and grass exactly as in the north
fur = .5 + .5 * np.sin((x_ * .8 + y_ * .6) * 2 * np.pi / .95); c = mix(c, rgb(78, 60, 44) * (.7 + .4 * fur + .3 * n3)[..., None], soil * .8); hgt = hgt + soil * fur * .4
wet = np.clip(S(1 - sm2 * .7 - n4 * .3, .54, .74) * (1 - grass), 0, 1) * (1 - .55 * pave); c *= (1 - .3 * wet)[..., None]
stain = lambda m_, col, k: mix(c, rgb(*col) * (.65 + .5 * n3)[..., None], np.clip(m_, 0, 1) * S(n4 * .6 + n2 * .4, .3, .6) * k)
low = 1 - S(hz + (n4 - .5) * .3, -.75, -.25); bed = mix(rgb(110, 100, 74), rgb(74, 74, 52), S(n1, .3, .7)) * (.7 + .34 * n2 + .24 * (n3 - .3))[..., None]; c = mix(c, bed, low * .9); damp = 1 - S(hz, -1.75, -1.2); c *= (1 - .4 * damp)[..., None]
c = stain(hi * (1 - pave), (138, 124, 100), .5); c = stain(dot(311.6, 67, 6.5), (176, 152, 92), .8); c = stain(dot(345.6, -19.4, 10), (158, 128, 84), .7); c = stain(dot(338.4, 70.6, 1.3), (40, 36, 32), .9); c = stain(dot(353, 5.4, 4), (52, 48, 40), .4); c = stain(np.maximum(dot(288, 70, 9), dot(284, 76, 7)), (112, 128, 62), .4)
ring_ = np.exp(-((np.hypot(x_ - 351, y_ - 45.6) - 4.6 + wav * .5) / .35) ** 2); c = stain(ring_, (190, 180, 156), .5)
bloom = grass * (F(.5, 330) > .80) * S(n1, .45, .6); c = mix(c, rgb(214, 208, 170), bloom * .7)  # daisies
fall = grass * (F(.5, 330) > .84) * np.maximum(dot(288, 70, 11), dot(285, 77, 9)); c = mix(c, rgb(150, 66, 44), fall * .8)  # windfalls
c *= (1 - .34 * rut * (1 - .5 * pave))[..., None]; hgt = hgt - rut * .5
straw = S(fbm(H, W, .45, 260, 95 / LM[0], 4 * 95 / LM[1]), .66, .72) * np.clip(road * .6 + yard * .7 + dot(311.6, 67, 7), 0, 1) * S(n4, .35, .55); c = mix(c, rgb(186, 164, 108), straw * .8); hgt = hgt + straw * .3
c = (c * (.9 + .2 * n1)[..., None] * .98).astype(np.float32); hgt = np.broadcast_to(hgt, (H, W))
# ---------- along the shared edges, start from a mirror image of what the neighbours show there
exec(WEST[WEST.index('def load(n)'):WEST.index('E = np.array(')]); A = lambda P: np.array([p[:2] for p in P]); uv = lambda k: (lambda b: (lambda X, Y: ((X - b[0]) / (b[2] - b[0]), (Y - b[1]) / (b[3] - b[1]))))(plan.bounds(k)); WX, WY = np.broadcast_to(wx[None], (H, W)), np.broadcast_to(wy[:, None], (H, W))
R_ = A(plan.F_R); k = int(np.argmax(R_[:, 0] + R_[:, 1])); QE = A(plan.F_Q)[::-1]; SE = A(plan.F_S)[::-1]
for E, img, key in ((R_[k:][::-1], 'ground13', 'ring'), (QE, 'ground12', 'quarry'), (SE, 'ground16', 'snail')):
    o = np.argsort(E[:, 1]); E = E[o]; sx = np.interp(wy, E[:, 1], E[:, 0]); d = np.abs(WX - sx[:, None]); blend(d, ((wy > E[0, 1]) & (wy < E[-1, 1]))[:, None] * (WX > sx[:, None] - .5), load(img), *uv(key)(sx[:, None] - d, WY))
E = R_[:k + 1]; E = E[np.argsort(E[:, 0])]; sy = np.interp(wx, E[:, 0], E[:, 1]); d = np.abs(WY - sy[None]); blend(d, ((wx > E[0, 0]) & (wx < E[-1, 0]))[None] * (WY > sy[None] - .5), load('ground13'), *uv('ring')(WX, sy[None] - d))
exec(SRC[SRC.index('g = hgt[::2'):SRC.index("for k, n in (('mill'")])
save('ground19', c, None, q=85); save('ground19_n', nn, None, q=82); print('done', W, H, flush=True)
