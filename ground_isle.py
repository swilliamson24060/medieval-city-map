# Paints the ground of Stray Island, the river bed round it and the quay on the city's side: ground14.
# Run:  blender -b --python ground_isle.py     (after ground_west.py, whose finished painting it blends into along the shared street)
import bpy, sys, os, numpy as np; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
exec(open(f'{HERE}/textures.py').read().split('\nN = 1024')[0])  # the same noise and saving helpers
import plan
SRC = open(f'{HERE}/ground_north.py').read(); WEST = open(f'{HERE}/ground_west.py').read()
rng = np.random.default_rng(73); PX = 31; X0, Y0, X1, Y1 = plan.bounds('isle')
exec(SRC[SRC.index('W, H = round('):SRC.index('mx, my = grow(')])  # canvas size, noise at the same grain, and grow()
inv = lambda X, Y: plan.inverse(plan.isle_xy, X, Y, -190., 50.)
x_, y_ = grow(lambda X, Y: inv(X, Y)); u_, = grow(lambda X, Y: plan.inverse(plan.cut_xy, X, Y, -94., 73.)[0])
n1, n2, n3, n4 = F(2., 3), F(1.6, 14), F(.7, 200), F(1.8, 7); sm, sm2 = F(3.6, 8), F(3.6, 5); f, e, i = cells(H, W, int(LM[1] / .30), int(LM[0] / .28), .34, .5, wx=(sm - .5) * 3, wy=(sm2 - .5) * 3); st = S(e, .04, .26); del f, e
exec(SRC[SRC.index('jx, jy = ('):SRC.index('mb, mw, md =')])  # box, way and spot tools
box, way, dot = tools(x_, y_)
idd, = grow(lambda X, Y: plan.ring_d(plan._IA, *inv(X, Y)), 4); hz, = grow(lambda X, Y: plan.isle_h(*inv(X, Y)), 4); quay = S(u_, plan.QX - .3, plan.QX + .1); hz = np.where(u_ > plan.QX, 0, hz); shr = plan.shore(x_, y_)
lane = way(3.0, (58, 86), (54, 76), (51, 64), (49.4, 50), (50.4, 38), (54, 27)); side_ = way(2.8, (72, 43), (50, 45)) + way(1.6, (50, 57), (32, 54)) + way(1.4, (51, 38), (35, 34)) + way(1.4, (53, 72), (40, 74)); east = S(jx + x_, 61.4, 62.4) * S(idd, -.2, .3)
pave = np.maximum.reduce([.72 * lane, .74 * np.clip(way(2.8, (72, 43), (50, 45)), 0, 1), .62 * east, .66 * quay, .5 * S(idd, .1, .4) * (1 - S(idd, 1.2, 2.)) * (1 - shr)])
pave = S(pave - .62 * S(sm * .5 + n1 * .25 + n2 * .25, .36, .7), .06, .36)
grass = np.clip(S(idd, 1., 3.5) * (1 - lane) * (1 - .8 * np.clip(side_, 0, 1)) * (1 - east) * .9 + S(hz, .05, .35) * (idd < -3) * 1., 0, 1) * S(n2 * .55 + n1 * .45, .22, .43)
wav = (sm2 - .5) * .9; rut = np.zeros((H, W), np.float32); hgt = 0
exec(SRC[SRC.index('def track('):SRC.index('M, Ra = west')])
track(x_ - np.interp(y_, [27, 38, 50, 64, 76, 86], [54, 50.4, 49.4, 51, 54, 58]), (idd > 2) * 1.); gut = np.zeros((H, W), np.float32); rut *= S(n2, .28, .48)
exec(SRC[SRC.index('mud = mix('):SRC.index('fur = .5')])  # mud, cobbles and grass exactly as in the north
wet = np.clip(S(1 - sm2 * .7 - n4 * .3, .54, .74) * (1 - grass), 0, 1) * (1 - .55 * pave); c *= (1 - .3 * wet)[..., None]
stain = lambda m_, col, k: mix(c, rgb(*col) * (.65 + .5 * n3)[..., None], np.clip(m_, 0, 1) * S(n4 * .6 + n2 * .4, .3, .6) * k)
low = (1 - S(hz + (n4 - .5) * .3, -.45, -.1)) * (1 - quay); silt = mix(rgb(128, 114, 90), rgb(98, 90, 72), S(n1, .3, .7)) * (.7 + .34 * n2 + .24 * (n3 - .3))[..., None]; c = mix(c, silt, low * .9); hgt = hgt * (1 - low * .6) + low * n3 * .3
tide = np.exp(-((hz + .72 + (n4 - .5) * .24) / .12) ** 2) * low; c = mix(c, rgb(84, 76, 46) * (.6 + .6 * n3)[..., None], tide * S(n2, .35, .6) * .8)  # a line of weed and sticks where the water last stood
damp = 1 - S(hz, -1.05, -.62); c *= (1 - .42 * damp * (1 - quay))[..., None]; deep = 1 - S(hz, -1.7, -1.05); c = mix(c, rgb(44, 48, 38) * (.6 + .6 * n3)[..., None], deep * (1 - quay))
c = stain(dot(43, 82, 4), (70, 56, 42), .5); c = stain(way(2., (68, 43), (52, 44)), (150, 140, 122), .3)
c *= (1 - .34 * rut * (1 - .5 * pave))[..., None]; hgt = hgt - rut * .5
straw = S(fbm(H, W, .45, 260, 95 / LM[0], 4 * 95 / LM[1]), .66, .72) * np.clip(lane * .7 + quay * .6 + tide, 0, 1) * S(n4, .35, .55); c = mix(c, rgb(186, 164, 108), straw * .8); hgt = hgt + straw * .3
c = (c * (.9 + .2 * n1)[..., None] * .98).astype(np.float32); hgt = np.broadcast_to(hgt, (H, W))
# ---------- along the shared street, start from a mirror image of what Cutwater shows there
exec(WEST[WEST.index('def load(n)'):WEST.index('E = np.array(')]); WX, WY = np.broadcast_to(wx[None], (H, W)), np.broadcast_to(wy[:, None], (H, W)); b = plan.bounds('cut')
E = np.array([p[:2] for p in plan.C_W])[::-1]; sx = np.interp(wy, E[:, 1], E[:, 0]); d = np.abs(sx[:, None] - WX); blend(d, ((wy > E[0, 1]) & (wy < E[-1, 1]))[:, None] * 1., load('ground6'), (sx[:, None] + d - b[0]) / (b[2] - b[0]), (WY - b[1]) / (b[3] - b[1]))
exec(SRC[SRC.index('g = hgt[::2'):SRC.index("for k, n in (('mill'")])
save('ground14', c, None, q=85); save('ground14_n', nn, None, q=82); print('done', W, H, flush=True)
