# Paints the ground outside the current wall: ground10 (Kindling). Paving gives out within a stone's throw of the gate.
# Run:  blender -b --python ground_out.py     (after ground_south.py, whose finished paintings it blends into along the inner lane)
import bpy, sys, os, numpy as np; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
exec(open(f'{HERE}/textures.py').read().split('\nN = 1024')[0])  # the same noise and saving helpers
import plan
SRC = open(f'{HERE}/ground_north.py').read(); WEST = open(f'{HERE}/ground_west.py').read()
rng = np.random.default_rng(53); PX = 26; B = {'out': plan.bounds('out')}; X0, Y0, X1, Y1 = B['out']
exec(SRC[SRC.index('W, H = round('):SRC.index('mx, my = grow(')])  # canvas size, noise at the same grain, and grow()
x_, y_ = grow(lambda X, Y: plan.inverse(plan.out_xy, X, Y, 0., -80.1))
n1, n2, n3, n4 = F(2., 3), F(1.6, 14), F(.7, 200), F(1.8, 7); sm, sm2 = F(3.6, 8), F(3.6, 5); f, e, i = cells(H, W, int(LM[1] / .30), int(LM[0] / .28), .34, .5, wx=(sm - .5) * 3, wy=(sm2 - .5) * 3); st = S(e, .04, .26); del f, e
exec(SRC[SRC.index('jx, jy = ('):SRC.index('mb, mw, md =')])  # box, way and spot tools
box, way, dot = tools(x_, y_); road = lambda w: way(w, *plan.ROAD); far = S(-y_, 22, 74)  # how far from the gate
rd, ln, dr = road(6.4), way(4.2, *plan.LANE), way(4.4, *plan.DROVE); inn = box(12, -44, 27, -25); beasts = box(60, -46, 100, -25.4); kiln = box(66, -80, 101, -52)
pave = np.maximum.reduce([.5 * S(y_, -3.7, -3.1), .98 * box(37.6, -9, 43.6, 2), rd * (.95 - .75 * far), .3 * ln, .16 * dr, .5 * inn, .22 * beasts, .5 * box(103, -42, 117, -26), .45 * box(130, -44, 151, -25), .4 * box(158, -63, 181, -49)])
pave = S(pave - .62 * S(sm * .5 + n1 * .25 + n2 * .25, .36, .7), .06, .36); out = 1 - S(y_, -9.6, -8.8)
wild = np.clip(1 - 1.15 * np.maximum.reduce([rd, ln, dr, inn, beasts, kiln * .9, box(103, -64, 118, -26), box(44, -66, 64, -25) * .8, box(36, -80, 50, -42) * .6, box(118, -45, 128, -25) * .8, box(130, -44, 151, -25) * .5, box(158, -63, 181, -49) * .4, box(0, -30, 27, -24)]), 0, 1)
berm = S(-y_, 6.4, 7.) * (1 - S(-y_, 10.6, 11.6)) * .85 + S(-y_, 16.4, 17.4) * (1 - S(-y_, 19, 20)) * .9; grass = np.clip(wild * S(-y_, 19, 20) * 1.1 + berm, 0, 1) * S(n2 * .55 + n1 * .45, .2, .42)
paths = np.clip(way(1.6, (14, -40), (13, -48), (16, -66), (28, -70), (48, -70)) + way(1.4, (42, -44), (33, -50), (16, -57)) + way(1.6, (142, -46), (139, -58)) + way(1.4, (168, -46), (169, -52)) + way(1.5, (110, -48), (110, -56)) + way(1.3, (72, -20), (72, -24)) + way(1.3, (164, -24), (170, -33), (176, -40)) + way(1.4, (30, -74), (6, -74)) * .7, 0, 1); grass *= 1 - paths * .9
soil = np.clip(box(2.6, -64, 12.2, -49.4, .2) + box(17.4, -64, 30, -52.4, .2) + box(4, -40, 11.4, -33.6, .2), 0, 1); wav = (sm2 - .5) * .9; rut = np.zeros((H, W), np.float32)
exec(SRC[SRC.index('def track('):SRC.index('M, Ra = west')])
alongx = lambda P: y_ - np.interp(x_, *zip(*P)); alongy = lambda P: x_ - np.interp(-y_, [-p[1] for p in P], [p[0] for p in P])
D = alongy(plan.ROAD); track(D - .9, y_ < -20); track(D + 1.3, y_ < -20); D = alongx(plan.LANE); track(D, y_ < -18); D = alongx(plan.DROVE); track(D, x_ > 47); track(D - 1.1, x_ > 47); track(y_ + 1.6, y_ > -4)
rut *= S(n2, .28, .48); gut = np.exp(-((y_ + 3.3 + wav * .2) / .16) ** 2) * .8
exec(SRC[SRC.index('mud = mix('):SRC.index('fur = .5')])  # mud, cobbles and grass exactly as in the north
fur = .5 + .5 * np.sin(x_ * 2 * np.pi / .9); c = mix(c, rgb(74, 56, 42) * (.7 + .4 * fur + .3 * n3)[..., None], soil * .92); hgt += soil * fur * .5
wet = np.clip(S(1 - sm2 * .7 - n4 * .3, .54, .74) * (1 - grass), 0, 1) * (1 - .55 * pave); c *= (1 - .3 * wet)[..., None]
stain = lambda m_, col, k: mix(c, rgb(*col) * (.65 + .5 * n3)[..., None], np.clip(m_, 0, 1) * S(n4 * .6 + n2 * .4, .3, .6) * k)
c = stain(kiln * S(sm, .3, .62), (132, 98, 78), .6); c = stain(dot(92, -72, 7), (138, 96, 66), .8); c = stain(dot(110, -58, 6), (206, 200, 186), .9); c = stain(box(103, -42, 117, -26), (88, 56, 46), .55); c = stain(beasts, (84, 64, 44), .7); c = stain(inn, (112, 90, 62), .5); c = stain(box(104, -20, 112, -9), (90, 60, 48), .5); c = stain(dot(34, -55, 6), (72, 60, 46), .8); c = stain(box(57, -27, 62, -23.6), (38, 34, 32), .8); c = stain(box(138, -62, 150, -52), (116, 100, 76), .5)
bed = S(-y_, 10.4, 11.4) * (1 - S(-y_, 16.6, 17.6)); c = mix(c, rgb(46, 46, 34) * (.6 + .6 * n3)[..., None], bed * .9)
c *= (1 - .34 * rut * (1 - .5 * pave) - .45 * np.clip(gut, 0, 1))[..., None]; hgt -= rut * .5 + gut * .5
straw = S(fbm(H, W, .45, 260, 95 / LM[0], 4 * 95 / LM[1]), .66, .72) * np.clip(1.1 * inn + 1.1 * beasts + .5 * rd + .5 * dr + .8 * box(20, -24, 37, -19.6) + .7 * box(58, -66, 74, -51), 0, 1) * S(n4, .35, .55) * out; c = mix(c, rgb(186, 164, 108), straw * .8); hgt += straw * .3
c = (c * (.9 + .2 * n1)[..., None] * .98).astype(np.float32)
# ---------- along the inner lane, start from a mirror image of what Oldgate and Minster Garth show there
exec(WEST[WEST.index('def load(n)'):WEST.index('E = np.array(')])
E = np.array([p[:2] for p in plan.O_N]); sy = np.interp(wx, E[:, 0], E[:, 1]); d = np.abs(sy[None] - wy[:, None]); on = ((wx > E[0, 0]) & (wx < E[-1, 0]))[None] * 1.; cut = plan.G_E[0][0]
for img, k in (('ground8', 'gate'), ('ground9', 'garth')): a, b, p, q = plan.bounds(k); blend(d, on * (((wx < cut) if k == 'gate' else (wx >= cut))[None]), load(img), np.broadcast_to(((wx - a) / (p - a))[None], d.shape), (sy[None] + d - b) / (q - b))
exec(SRC[SRC.index('g = hgt[::2'):SRC.index("for k, n in (('mill'")])
save('ground10', c, None, q=85); save('ground10_n', nn, None, q=82); print('done', W, H, flush=True)
