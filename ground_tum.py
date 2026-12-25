# Paints the ground of Tumblewater, the hill with the stream running down it: ground15.
# Run:  blender -b --python ground_tum.py     (after the older painters, whose finished paintings it blends into along the shared streets)
import bpy, sys, os, numpy as np; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
exec(open(f'{HERE}/textures.py').read().split('\nN = 1024')[0])  # the same noise and saving helpers
import plan
SRC = open(f'{HERE}/ground_north.py').read(); WEST = open(f'{HERE}/ground_west.py').read()
rng = np.random.default_rng(79); PX = 27; X0, Y0, X1, Y1 = plan.bounds('tum')
exec(SRC[SRC.index('W, H = round('):SRC.index('mx, my = grow(')])  # canvas size, noise at the same grain, and grow()
inv = lambda X, Y: plan.inverse(plan.tum_xy, X, Y, plan.TX0, 142., 24)
x_, y_ = grow(lambda X, Y: inv(X, Y))
n1, n2, n3, n4 = F(2., 3), F(1.6, 14), F(.7, 200), F(1.8, 7); sm, sm2 = F(3.6, 8), F(3.6, 5); f, e, i = cells(H, W, int(LM[1] / .30), int(LM[0] / .28), .34, .5, wx=(sm - .5) * 3, wy=(sm2 - .5) * 3); st = S(e, .04, .26); del f, e
exec(SRC[SRC.index('jx, jy = ('):SRC.index('mb, mw, md =')])  # box, way and spot tools
box, way, dot = tools(x_, y_); wav = (sm2 - .5) * .9; rut = np.zeros((H, W), np.float32)
exec(SRC[SRC.index('def track('):SRC.index('M, Ra = west')])
w0, w1, w2 = plan.tw0(x_), plan.tw1(x_), plan.tw2(x_); sd, = grow(lambda X, Y: np.abs(plan.tstream_d(*inv(X, Y))[0]), 4); pd = plan.tpond(x_, y_); ed, = grow(lambda X, Y: plan.ring_d(plan._TA, *inv(X, Y)), 4)
wide = lambda v, a, b: S(v, a - .4, a + .4) * (1 - S(v, b - .5, b + .5)); ja, jb, jc = [y_ - w + (sm - .5) * .8 for w in (w0, w1, w2)]
legs = np.maximum.reduce([wide(ja, 0, 5.2) * S(x_, 2, 5), wide(jb, 0, 5.2) * S(x_, 1, 4) * (1 - S(x_, 108, 112)), wide(jc, 0, 5.2) * S(x_, 14, 20) * (1 - S(x_, 107, 111)), way(5.4, (114, 0), (113.6, 9), (108, 16)) * (y_ < w0 + 5.6), way(5.6, (12, 19), (5.6, 26), (7, 35), (14, 38)), way(5.6, (98, 40), (105, 45), (105, 54), (97, 57))]); foot = 1 - S(y_, 1.6, 2.8)
walk = np.maximum.reduce([way(1.7, (30, 0), (30.4, 60), (28, 69)), way(1.6, (30, 62), (44, 62), (52, 63)), way(1.5, (28, 70), (20, 76), (14, 72)), way(1.6, (66, 66), (78, 67), (90, 62))])
pave = S(np.maximum(.74 * foot, np.maximum(.62 * legs, .5 * walk * (y_ < w2 + 16))) - .62 * S(sm * .5 + n1 * .25 + n2 * .25, .36, .7), .06, .36) * S(ed, .5, 1.5 + 3 * foot)
yards = wide(y_, 11.6, 99) * (y_ < w0) + wide(jb, -2.6, -.2) + wide(jc, -2.6, -.2); out_ = np.clip(1 - S(ed, 5, 9) + S(jc, 14.6, 16.4) + (1 - S(x_, 11, 14)) + S(x_, 100, 104), 0, 1) * S(y_, 9, 14)
grass = np.clip(np.maximum(out_ * 1.15, yards * .7) * (1 - legs) * (1 - walk * .8) * (1 - foot), 0, 1) * S(n2 * .55 + n1 * .45, .2, .4)
for w, a, b in ((w0, 8, 110), (w1, 14, 100), (w2, 20, 98)): track(y_ - w - 2.6, (x_ > a) & (x_ < b) & (np.abs(sd) > 2.4))
track(y_ + 3.0, y_ < 2)
rut *= S(n2, .28, .48); gut = (np.exp(-((ja - 4.6 + wav * .2) / .2) ** 2) + np.exp(-((jb - 4.6 + wav * .2) / .2) ** 2)) * .7 * S(x_, 12, 16) * (1 - S(x_, 96, 100)) + np.exp(-((y_ - 1.7 + wav * .3) / .2) ** 2) * .7
exec(SRC[SRC.index('mud = mix('):SRC.index('fur = .5')])  # mud, cobbles and grass exactly as in the north
damp = (1 - S(sd, 2.3, 4.2)) * (y_ < 66) + (1 - S(pd, 1.02, 1.25)); wet = np.clip(S(1 - sm2 * .7 - n4 * .3, .54, .74) * (1 - grass) + damp * .8, 0, 1) * (1 - .55 * pave); c *= (1 - .3 * wet)[..., None]
stain = lambda m_, col, k: mix(c, rgb(*col) * (.65 + .5 * n3)[..., None], np.clip(m_, 0, 1) * S(n4 * .6 + n2 * .4, .3, .6) * k)
rows = np.clip(1 - S(np.abs((x_ * .5 + y_ * .86) % 2.1 - 1.05), .3, .55), 0, 1) * box(64, 74, 96, 90, .8) * S(ed, 1.5, 3); c = mix(c, rgb(112, 88, 62) * (.7 + .4 * n3)[..., None], rows * .8)  # vines
chalk = out_ * (1 - S(ed, 1.5, 9)) * S(n4 * .6 + n1 * .4, .52, .66); c = mix(c, rgb(170, 160, 140) * (.7 + .35 * n3)[..., None], chalk * .7); hgt -= chalk * .2
c = stain(dot(27, 70, 4), (150, 142, 124), .6); c = stain(way(2.6, (70, 22), (90, 22)) + way(2.4, (84, 38), (94, 38)), (128, 104, 74), .5); c = stain(dot(46, 82, 4.2), (110, 92, 66), .7)
bed = np.clip((1 - S(sd, 2.0, 2.3)) * (y_ < 66) + 1 - S(pd, .97, 1.03), 0, 1)
c *= (1 - .34 * rut * (1 - .5 * pave) - .45 * np.clip(gut, 0, 1))[..., None]; hgt -= rut * .5 + gut * .5; c = mix(c, rgb(44, 48, 36) * (.6 + .6 * n3)[..., None], bed)
straw = S(fbm(H, W, .45, 260, 95 / LM[0], 4 * 95 / LM[1]), .66, .72) * np.clip(legs * .5 + foot * .5 + yards * .5, 0, 1) * S(n4, .35, .55) * (sd > 2.6); c = mix(c, rgb(186, 164, 108), straw * .8); hgt += straw * .3
c = (c * (.9 + .2 * n1)[..., None] * .98).astype(np.float32)
# ---------- along the shared edges, start from a mirror image of what the neighbours show there
exec(WEST[WEST.index('def load(n)'):WEST.index('E = np.array(')]); A = lambda P: np.array([p[:2] for p in P]); uv = lambda k: (lambda b: (lambda X, Y: ((X - b[0]) / (b[2] - b[0]), (Y - b[1]) / (b[3] - b[1]))))(plan.bounds(k)); WX, WY = np.broadcast_to(wx[None], (H, W)), np.broadcast_to(wy[:, None], (H, W))
E = A(plan.TUM_S); sy = np.interp(wx, E[:, 0], E[:, 1]); d = np.abs(WY - sy[None])
for img, k, a, b in (('ground6', 'cut', E[0, 0], -.3), ('ground3', 'mill', -.3, 86.4), ('ground5', 'plaza', 86.4, E[-1, 0])): blend(d, ((wx > a) & (wx <= b))[None] * 1., load(img), *uv(k)(WX, sy[None] - d))
exec(SRC[SRC.index('g = hgt[::2'):SRC.index("for k, n in (('mill'")])
save('ground15', c, None, q=85); save('ground15_n', nn, None, q=82); print('done', W, H, flush=True)
