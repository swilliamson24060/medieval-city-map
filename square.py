# Lopside Square, the city's main square: a wedge of ground between Millrace and Ravenscroft, wide at the south street, narrow at the north.
# Its own metres: u east of a crooked middle line, v north from the south street, bent into place by plan.lopside.
# House fronts stand plan.square_half(v) from the middle line; a cart lane about 5 m wide runs in front of them on each side.
from raven import *
import plan
half = lambda v: plan.square_half(v, math)
KERB = 5.2  # width of the lanes

def build(): start(40., 60., plan.lopside, plan.gz_square, 2411); hall(); cross_(); fountain(); bell(); market(); small(); stones(); dressing(); s_ground(); return PLACES
def say(m, name, kind, text, u, v, z, view, door=None): place(m, name, kind, text, u, v, z, door or (u, v - 3, 0)); PLACES[-1].update(view=view, inner=True)
def turned(m, u, v, a, f):  # build f() around the origin, then set it down at u, v turned by a
    old = m.xf; ca, sa = cos(a), sin(a); m.xf = lambda p: old((u + ca * p[0] - sa * p[1], v + sa * p[0] + ca * p[1], p[2])); f(); m.xf = old
def steps(m, x, y, R_, c, n=8, rot=pi / 8):  # rings of worn steps, widest first
    for k, r in enumerate(R_): cc = mul(c, U(.86, 1.06)); m.lathe((x, y, .2 * k - .25), [(0, r), (.4, r * .995), (.45, r * .97)], n, 'stone', cc, rot=rot, cap=False); disc(m, x, y, .2 * k + .2, r * .97, n, cc, rot)

def hall():  # moot hall on open arches, closing the narrow end
    w, d = 9.4, 11.6; m = begin('Moot hall', 'C', (-5.4, 33.2), w, d, 0, .45); r = (0, 0, w, d); c = H('a59c8a'); z = 4.3; oak = OAK[1]; pl = H('c0a878')
    for s in 'frbl':
        P, L = side(r, s); n = 3 if s in 'fb' else 4; b = L / n
        for i in range(n): Q = lambda a, q, o=0., i=i: P(i * b + a, q, o); arched(m, Q, b, .42, b - .42, 2.2, z, 'stone', c); m.poly([Q(.3, -.2, -1.1), Q(b - .3, -.2, -1.1), Q(b - .3, 3.7, -1.1), Q(.3, 3.7, -1.1)], 'dark', (.045, .036, .028)); m.poly([Q(.42, -.1, -1.1), Q(.42, -.1, 0), Q(.42, 3.2, 0), Q(.42, 3.2, -1.1)], 'stone', mul(c, .55)); m.poly([Q(b - .42, -.1, 0), Q(b - .42, -.1, -1.1), Q(b - .42, 3.2, -1.1), Q(b - .42, 3.2, 0)], 'stone', mul(c, .55))
        [m.box((*[min(q) for q in zip(P(a - .3, 0, 0)[:2], P(a + .3, 0, .34)[:2])], -.3), (*[max(q) for q in zip(P(a - .3, 0, 0)[:2], P(a + .3, 0, .34)[:2])], U(2.5, 2.8)), 'stone', mul(c, U(.85, 1.05))) for a in [i * b for i in range(1, n)]]; beam(m, P, -.05, z - .1, L + .05, z - .1, .28, .16, H('b4ab98'), 'stone', 0)
    z1 = z + 3.5; j = .4; r2 = (-j, -j, w + j, d + j); m.poly([(r2[0], r2[1], z + .03), (r2[0], r2[3], z + .03), (r2[2], r2[3], z + .03), (r2[2], r2[1], z + .03)], 'wood', H('4a3e30'))
    for s in 'frbl':
        P, L = side(r2, s); wall(m, P, L, z, z1, 'plaster', pl, 0, z1 + .3); n = round(L / .66); [beam(m, P, clamp(L * i / n, .1, L - .1), z, clamp(L * i / n, .1, L - .1) + U(-.03, .03), z1, .19, .05, mul(oak, U(.8, 1.1))) for i in range(n + 1)]; [beam(m, P, 0, q, L, q, .24, .08, oak) for q in (z + .1, z + 1.0, z1 - .1)]
        A = {'f': (1.7, L - 1.7), 'b': (2.2, L / 2, L - 2.2), 'r': (2.2, 5.0, 7.8, 10.4), 'l': (2.0, 4.8, 7.6, 10.2)}[s]; [window(m, P, a, z + 1.15, 1.25, 1.75, mul(H('c8a060'), .4) if (s, i) == ('r', 1) else R.choice(['case'] * 5 + ['board']), H('6a3f3c') if s == 'f' else None) for i, a in enumerate(A)]; [patch(m, P, U(1, L - 1), z + U(.4, .8), U(.3, .6), U(.25, .5)) for _ in range(2)]
    top = gable(m, r2, z1, 1.32, 'v', 'slate', .45, .4, .3, .5, shed=((.62, .5, 1.1), None), holes=(((.3, .55, .75),), ((.7, .3, .5),)), miss=.03, wallc=pl); P = side(r2, 'f')[0]; dial(m, P, r2[2] / 2 + j / 2, z1 + 2.5, 1.0)
    # balcony for proclamations
    q = (w / 2 - 1.7, -j - 1.25, w / 2 + 1.7, -j); m.box((q[0], q[1], z + .1), (q[2], q[3], z + .26), 'wood', OAK[2]); door(m, P, w / 2 + j, 1.3, 2.3, H('6a3f3c'), base=z + .26, step=False); [m.stick((x, -j, z - .9), (x, q[1] + .15, z + .1), .17, .17, 'wood', oak) for x in (q[0] + .2, q[2] - .2)]
    for a, b in (((q[0], q[1]), (q[2], q[1])), ((q[0], q[3]), (q[0], q[1])), ((q[2], q[1]), (q[2], q[3]))): n = 9 if a[1] == b[1] else 4; m.stick((*a, z + 1.2), (*b, z + 1.2), .12, .09, 'wood', oak); [m.stick((*lerp((*a, 0), (*b, 0), i / n)[:2], z + .26), (*lerp((*a, 0), (*b, 0), i / n)[:2], z + 1.2), .07, .07, 'wood', OAK[0]) for i in range(n + 1)]
    drape(m, (q[0] + .5, q[1] - .08, z + 1.16), (q[2] - .5, q[1] - .08, z + 1.16), 1.25, H('6a3f44'), 6, 4, .06, .14); [drape(m, P(a - .5, z1 - .1, .16), P(a + .5, z1 - .1, .16), 2.9, H(cc), 3, 6, .06, .2) for a, cc in ((.62, '4f5d6b'), (r2[2] + j - .62, '7b6a3a'))]
    # outside stair up the east side, under a lean-to roof at the head
    x0, x1 = w + .02, w + 1.75; N = 14; ya, st = 1.2, .44
    for i in range(N): m.box((x0, ya + i * st, -.3), (x1, ya + (i + 1) * st + .01, z * (i + 1) / N + .02), 'stone', mul(H('968e80'), U(.86, 1.08)))
    yb = ya + N * st; m.box((x0, yb, -.3), (x1, yb + 1.9, z + .03), 'stone', H('968e80')); Pr = side(r2, 'r')[0]; door(m, Pr, yb + .95 + j, 1.15, 2.2, H('6a3f3c'), base=z + .05, step=False); [m.stick((x1 - .1, y, z), (x1 - .1, y, z + 2.5), .15, .15, 'wood', OAK[2]) for y in (yb + .1, yb + 1.8)]; slope(m, (x1 + .35, yb - .3, z + 2.4), (x1 + .35, yb + 2.2, z + 2.4), (x0 + j, yb + 2.2, z + 3.3), (x0 + j, yb - .3, z + 3.3), 'shingle', .05, .6, miss=.05); [m.stick((x1 - .08, ya + st * (2 * i + .5), z * (2 * i + 1) / N), (x1 - .08, ya + st * (2 * i + .5), z * (2 * i + 1) / N + 1), .07, .07, 'wood', oak) for i in range(7)]; m.stick((x1 - .08, ya + .2, z / N + 1.), (x1 - .08, yb, z + 1.), .1, .09, 'wood', oak)
    # clock turret over the ridge, with the bell that replaced the fallen one
    cx, cy = w / 2, 3.0; t = (cx - 1.25, cy - 1.25, cx + 1.25, cy + 1.25); tz = top + 1.7; [wall(m, *side(t, s), top - 1.9, tz, 'wood', H('8a7a64'), 0, tz) for s in 'frbl']; [beam(m, side(t, s)[0], a, top - 1.7, a, tz, .2, .07, oak) for s in 'frbl' for a in (.1, 2.4)]; op = tz + 1.7; [m.stick((x, y, tz - .1), (x, y, op), .18, .18, 'wood', OAK[2]) for x in (t[0] + .1, t[2] - .1) for y in (t[1] + .1, t[3] - .1)]; m.poly([(t[0], t[1], tz), (t[2], t[1], tz), (t[2], t[3], tz), (t[0], t[3], tz)], 'wood', H('5a4c3c')); m.lathe((cx, cy, tz + .55), [(0, .45), (.12, .38), (.55, .27), (.75, .1)], 12, 'iron', H('9a7c48')); m.stick((t[0], cy, op - .1), (t[2], cy, op - .1), .14, .14, 'wood', oak)
    e = 1.62; q = [(cx - e, cy - e, op), (cx + e, cy - e, op), (cx + e, cy + e, op), (cx - e, cy + e, op)]; mid = [(cx - .62, cy - .62, op + 1.3), (cx + .62, cy - .62, op + 1.3), (cx + .62, cy + .62, op + 1.3), (cx - .62, cy + .62, op + 1.3)]; ap = (cx + .1, cy, op + 4.6)
    for i in range(4): k = (i + 1) % 4; slope(m, q[i], q[k], mid[k], mid[i], 'copper', .05, .3, miss=.03); slope(m, mid[i], mid[k], ap, ap, 'copper', .03, .3, miss=.03)
    m.stick(sub(ap, (0, 0, .2)), add(ap, (.05, 0, 1.5)), .06, .06, 'iron', H('5a5348')); m.poly([add(ap, p) for p in ((-.7, 0, 1.15), (.1, 0, 1.02), (.75, 0, 1.2), (.1, 0, 1.38))], 'iron', H('8a7448')); [chimney(m, x, y, z1, zz) for x, y, zz in ((1.6, 9.2, top + .3), (8.2, 6.4, top - .6))]
    # scaffolding that never came down
    X = [-1.05, -1.95]; ys = (.6, 3.4, 6.2, 9.0, 11.2)
    for y in ys: [m.stick((x, y, -.1), (x + U(-.1, .1), y + U(-.08, .08), 9.3 + U(-.6, .8)), .13, .13, 'wood', R.choice(OAK)) for x in X]; [m.stick((X[1] - .3, y, q), (-.2, y, q + U(-.05, .05)), .1, .1, 'wood', OAK[2]) for q in (2.6, 5.2, 7.8)]
    for q in (2.6, 5.2, 7.8): [m.stick((X[0] - .1 - .26 * k, ys[0] - .4 + U(0, .5), q + .1), (X[0] - .1 - .26 * k, ys[-1 if q < 7 else -2] + U(-.2, .5), q + .1 + U(-.04, .04)), .24, .05, 'wood', mul(R.choice(OAK), U(.75, 1.1))) for k in range(3)]; m.stick((X[1], ys[0] - .3, q + 1.0), (X[1], ys[-1] + .3, q + 1.0 + U(-.1, .1)), .09, .09, 'wood', OAK[0])
    [m.stick((X[1], a, q), (X[1], b, q + 2.6), .09, .09, 'wood', OAK[3]) for a, b, q in ((ys[0], ys[1], 0), (ys[2], ys[1], 2.6), (ys[3], ys[4], 2.6), (ys[2], ys[3], 5.2))]; [m.stick((X[1] - .3, 7.3 + .5 * s, 0), (X[1] + .15, 7.3 + .5 * s, 5.6), .08, .08, 'wood', OAK[1]) for s in (0, 1)]; [m.stick((X[1] - .3 + .08 * .36 * i, 7.3, .3 + .36 * i), (X[1] - .3 + .08 * .36 * i, 7.8, .3 + .36 * i), .05, .05, 'wood', OAK[1]) for i in range(14)]
    drape(m, (X[1] - .1, 3.5, 7.7), (X[1] - .1, 6.1, 7.7), 2.5, H('a89c80'), 6, 6, .16, .25); [crate(m, -1.5, y, 5.25, .5) for y in (4.2, 9.7)]; barrel(m, -1.5, 1.6, 2.7, .8); heap(m, -1.6, 12.8, 1.1, .8, .5, 'plaster', H('a89c84')); [sign(m, side(r, 'f')[0], a, 3.3, 'griffin', '3f3a36', 'b89a5c', .55) for a in (w - .1,)]; [lantern(m, side(r, 'f')[0], a, 2.9, .6) for a in (3.13, 6.27)]
    [barrel(m, x, -.7) for x in (.5, 1.2)]; crate(m, 8.7, -.8, 0, .7); bench(m, 4.7, -.75, 0, 2.2); say(m, 'The Moot Hall', 'Services', 'Where the ward masters meet to argue about drains. The scaffolding went up for a week, nine years ago.', w / 2, 5.5, op + 6.2, [26, 27, 48, 6], (w / 2, -2.4, 0))

def cross_():  # a roofed market cross, off to one side of everything
    m = Y('Truce Cross'); x, y = -8.2, 14.4; c = H('b0a793'); steps(m, x, y, (4.1, 3.65, 3.2), H('989080')); n = 8; rr = 2.55; b = .4; V = [(x + cos(pi / 8 + i * pi / 4) * rr, y + sin(pi / 8 + i * pi / 4) * rr) for i in range(n)]
    for i in range(n):
        P, L = ring_P(V[i], V[(i + 1) % n]); Q = lambda a, z, o=0.: P(a, z + b, o); arched(m, Q, L, .22, L - .22, 2.1, 3.7, 'stone', c, 0); I, l = ring_P(V[(i + 1) % n], V[i]); arched(m, lambda a, z, o=0.: I(a, z + b, o - .3), l, .3, l - .3, 2.1, 3.7, 'stone', mul(c, .6), 0)
        beam(m, P, -.06, b + 3.75, L + .06, b + 3.75, .3, .2, H('bdb5a2'), 'stone', 0); p = V[i]; a = pi / 8 + i * pi / 4; e = (cos(a), sin(a)); m.box((p[0] - .24, p[1] - .24, b - .1), (p[0] + .24, p[1] + .24, b + 2.0), 'stone', mul(c, U(.82, 1.0))); (i not in (2, 5)) and m.lathe((p[0] + e[0] * .1, p[1] + e[1] * .1, b + 3.8), [(0, .3), (.55, .26), (.6, .34), (.7, .22), (1.5, .03)], 4, 'stone', c, rot=a)
        W = [(rr + .15, 3.85), (rr * .86, 4.5), (rr * .6, 5.4), (rr * .36, 6.2), (.42, 6.9)]; [m.stick((x + e[0] * r0, y + e[1] * r0, b + z0), (x + e[0] * r1, y + e[1] * r1, b + z1), .2, .24, 'stone', mul(c, U(.9, 1.08)), (-e[1], e[0], 0)) for (r0, z0), (r1, z1) in zip(W, W[1:])]
    m.lathe((x, y, b + 3.8), [(0, rr + .1), (.65, rr * .82), (1.55, rr * .56), (2.35, rr * .32), (3.1, .3)], n, 'tile', H('6f7470'), rot=pi / 8, cap=False, col=lambda h, t: mul(mix(H('6c7274'), H('6a6e48'), clamp(nz(t * 4, h * 2) * 1.5 - .55)), .8 + .3 * nz(t * 11, h * 5))); m.lathe((x, y, b + 6.8), [(0, .55), (.5, .5), (.56, .62), (.7, .5), (2.7, .1), (2.75, .2), (2.95, .2), (3.0, .05)], 8, 'stone', c)
    o = (x + .06, y, b + 9.7); m.stick(o, add(o, (.16, 0, 1.2)), .13, .13, 'stone', c); m.stick(add(o, (-.34, 0, .8)), add(o, (.56, 0, .7)), .13, .13, 'stone', c); m.lathe((x, y, b - .1), [(0, .75), (.5, .72), (.55, .4), (3.8, .34)], 8, 'stone', mul(c, .85))
    [critter(m, x + cos(a) * r, y + sin(a) * r, z, .22, H(R.choice(('8f9296', '7a7e84', 'a8a49a'))), U(0, 6)) for a, r, z in ((.2, 3.4, .2), (1.4, 3.8, .2), (3.5, 3.9, .15), (4.2, 4.9, 0), (4.6, 5.2, 0), (5.0, 4.8, 0), (2.8, 2.5, b + 3.95))]; [tuft(m, x + cos(a) * 4.2, y + sin(a) * 4.2, U(.12, .26)) for a in np.arange(0, 6.2, .4)]; m.lathe((x + 2.3, y - 3.1, .15), [(0, .24), (.3, .2), (.34, .03)], 7, 'cloth', H('6a5a48'))
    say(m, 'Truce Cross', 'Streets and landmarks', 'No blade may be drawn in its shadow. That is the law, so at noon most people check exactly where the shadow is.', x, y, 11.2, [330, 30, 32, 3.6])

def fountain():  # turned towards the moon temple, not towards the square
    m = Y('Three Founders'); x, y = 6.4, 24.4; c = H('a8a08e'); steps(m, x, y, (4.2, 3.75), H('958d7d'), 12, 0); m.lathe((x, y, .1), [(0, 3.3), (.2, 3.35), (.7, 3.15), (.75, 3.4), (.92, 3.4), (.94, 3.0), (.4, 2.95)], 24, 'stone', c, cap=False, wob=.006); m.poly([(x + cos(2 * pi * i / 24) * 3.0, y + sin(2 * pi * i / 24) * 3.0, .78) for i in range(24)], 'water', H('46564e'))
    m.lathe((x, y, .3), [(0, 1.7), (.75, 1.6), (.8, 1.85), (1.0, 1.85), (1.02, .7), (4.1, .5), (4.15, .8), (4.35, .7)], 6, 'stone', c, cap=True); m.lathe((x, y, 4.6), [(0, .4), (.12, .75), (.42, 1.45), (.55, 1.6), (.62, 1.6), (.63, 1.4), (.45, 1.1)], 18, 'stone', mul(c, .95), cap=False); m.poly([(x + cos(2 * pi * i / 18) * 1.38, y + sin(2 * pi * i / 18) * 1.38, 5.16) for i in range(18)], 'water', H('4a5a50')); m.lathe((x, y, 5.0), [(0, .3), (.7, .2), (.74, .32), (.95, .24), (1.3, .03)], 8, 'stone', c)
    for i, a in enumerate((-2.2, -.1, 2.0)):  # two founders stand; of the third only the shoes are left
        px, py = x + cos(a) * 1.25, y + sin(a) * 1.25
        if i != 0: turned(m, px, py, a + pi / 2, lambda: figure(m, 0, 0, 1.3, 2.5, H(('', 'a39c8c', '989284')[i]))); turned(m, px, py, a + pi / 2, lambda: m.stick((.62, -.35, 1.3), (.66, -.35, 3.5), .09, .09, 'stone', H('8f8878')) if i == 1 else m.box((-.32, -.72, 2.55), (.32, -.55, 2.98), 'stone', H('a8a090')))
        else: turned(m, px, py, a + pi / 2, lambda: [m.lathe((s * .16, -.12, 1.32), [(0, .13), (.14, .13), (.2, .1), (.3, .115)], 8, 'plaster', H('a39c8c'), ax=((1, 0, 0), (0, 1.7, 0), (0, 0, 1))) for s in (-1, 1)]); m.lathe((px, py, 1.3), [(0, .1), (.22, .09), (.3, .03)], 7, 'cloth', H('8a3a44'))
        q = a + 1.05; k = [(x + cos(q) * r, y + sin(q) * r, z) for r, z in ((1.5, 5.2), (1.85, 5.05), (2.05, 4.3), (2.15, 3.2), (2.2, 2.0), (2.22, .8))]; [m.stick(p, s, .07, .05, 'water', H('8a9a94')) for p, s in zip(k, k[1:])] if i != 1 else None; m.lathe((x + cos(q) * 1.62, y + sin(q) * 1.62, 5.05), [(-.1, .05), (0, .17), (.2, .13), (.26, .03)], 7, 'stone', c)
    m.lathe((x - 2.6, y - 3.9, 0), [(0, .13), (.3, .17)], 9, 'wood', OAK[1]); [critter(m, x + cos(a) * 3.2, y + sin(a) * 3.2, 1.0, .2, H('8f9296'), U(0, 6)) for a in (.7, 3.6, 3.9)]; [tuft(m, x + cos(a) * 4.28, y + sin(a) * 4.28, U(.12, .24)) for a in np.arange(0, 6.2, .45)]
    say(m, 'The Three Founders', 'Streets and landmarks', 'Two of them, these days. The third was taken down after the trial, all but the shoes. Safe to drink before noon.', x, y, 6.6, [62, 27, 27, 2.6])

def bell():  # the old hall bell, lying where it landed
    m = Y('Fallen Bell'); x, y = -7.4, 25.0; ez = nrm((-.26, .16, 1)); ex = nrm(crs((0, 1, 0), ez)); ey = crs(ez, ex); A = (ex, ey, ez); br = lambda h, t: mul(mix(mix(H('7d6a42'), H('5f8070'), clamp(nz(t * 3, h * 1.3) * 1.9 - .5)), H('3c3a30'), .35 * nz(t * 11, h * 5)), .8 + .35 * nz(t * 15, h * 3))
    m.lathe((x, y, -.42), [(0, 2.05), (.12, 2.12), (.3, 2.02), (.36, 1.9), (.9, 1.62), (.96, 1.68), (1.04, 1.6), (1.8, 1.4), (2.5, 1.28), (2.56, 1.34), (2.66, 1.26), (3.0, 1.02), (3.2, .5), (3.24, .1)], 28, 'iron', H('7d6a42'), ax=A, cap=False, col=br); T = lambda u, v, h: add((x, y, -.42), add(add(sc(ex, u), sc(ey, v)), sc(ez, h)))
    [m.stick(T(cos(a) * .42, sin(a) * .42, 3.15), T(cos(a) * .3, sin(a) * .3, 3.75), .16, .16, 'iron', H('6a6a50')) for a in np.arange(0, 6.2, pi / 3)]; m.lathe(T(0, 0, 3.7), [(0, .42), (.16, .42), (.2, .1)], 10, 'iron', H('6a6a50'), ax=A)
    a = -1.9; pr = [(.05, 2.09), (.45, 1.86), (.85, 1.68), (1.3, 1.56), (1.7, 1.46), (2.05, 1.38)]; [m.stick(T(cos(a + p) * r0, sin(a + p) * r0, h0), T(cos(a + q) * r1, sin(a + q) * r1, h1), wd, .06, 'dark', (.02, .017, .014), (cos(a), sin(a), 0)) for (h0, r0), (h1, r1), p, q, wd in zip(pr, pr[1:], (0, .07, -.02, .06, .0), (.07, -.02, .06, .0, .05), (.2, .16, .13, .09, .05))]
    for i in range(19): a = i * .34 + U(-.1, .1); r = U(2.15, 3.0); rock(m, (x + cos(a) * r, y + sin(a) * r, .1), U(.55, .95), mul(H('948c7c'), U(.8, 1.1)), flat=.5)
    [m.lathe((x + cos(a) * 2.5 + .1, y + sin(a) * 2.5, .32), [(0, .06), (h, .055)], 7, 'cloth', H('d0c4a0')) or m.lathe((x + cos(a) * 2.5 + .1, y + sin(a) * 2.5, .32 + h), [(0, .03), (.05, .04), (.13, .005)], 5, 'glow', H('e0a850')) for a, h in ((4.0, .2), (4.25, .3), (4.5, .16), (4.75, .24))]; bench(m, x - 3.6, y - 1.2, 1.35, 2.0); bench(m, x + 1.2, y - 3.9, .15, 2.0); [tuft(m, x + cos(a) * 2.9, y + sin(a) * 2.9, U(.15, .36)) for a in np.arange(0, 6.2, .22)]
    say(m, 'The Fallen Bell', 'Streets and landmarks', 'It came down from the hall tower one still night, and nobody owns a cart that could move it. “Meet at the Bell” means here.', x, y, 3.9, [332, 33, 19, 1.4])

def market():  # crooked rows across the wide end
    m = Y('Lopside market')
    for u, v, a, cc, g, b in ((-13.2, .6, .12, 'red', 'veg', 0), (-8.6, 1.5, -.08, 'ochre', 'bread', 0), (-4.2, .8, .2, 'blue', 'fish', 0), (3.6, 1.2, -.14, 'green', 'veg', 0), (8.2, .4, .05, 'cloth', 'pots', 0), (12.0, 1.8, .3, 'red', 'spice', 0), (-9.0, 8.9, pi - .1, 'cloth', 'cloth', 0), (-4.8, 8.2, pi + .16, 'green', 'hats', 0), (-.8, 5.4, .1, 'ochre', 'cheese', 0), (5.4, 8.8, pi + .05, 'blue', 'toys', 0), (9.8, 8.4, pi - .2, 'ochre', 'jars', 0), (13.6, 8.6, pi + .1, 'cloth', 'misc', 1), (-13.6, 7.0, 1.4, 'blue', 'leather', 0), (7.0, 5.4, .06, 'red', 'wax', 0)): turned(m, u, v, a, lambda: mstall(m, 0, 0, cc, g, b))
    cart(m, -11.4, 4.6, .2, 'sacks'); cart(m, 13.2, 5.4, 1.2, 'hay'); cart(m, 1.4, 9.6, 2.7, None, True); [f(m, u, v) for f, u, v in ((crate, -6.0, 4.6), (crate, -5.4, 5.0), (barrel, 3.0, 4.6), (barrel, 3.7, 4.8), (sack, 11.0, 5.0), (sack, 11.5, 4.7), (crate, 1.2, 1.2), (sack, -1.0, 1.0), (barrel, -9.6, 5.6))]; [cage(m, u, v, .05, .7, .5, .5) for u, v in ((-2.4, 3.2), (-1.5, 3.3))]; [critter(m, u, v, .1, .2, H('b8a888'), U(0, 6)) for u, v in ((-2.1, 3.45), (-1.2, 3.5), (2.2, 6.6), (2.7, 7.0), (-6.8, 6.2))]; [critter(m, u, v, .12, .42, H('7a6248'), U(0, 6)) for u, v in ((4.4, 6.9), (-10.6, 10.9))]
    say(m, 'Lopside Market', 'Shops', 'Every day except Restday. Prices rise towards the hall and quality falls towards the street, so shop in the middle.', 0, 5, 4.0, [18, 34, 46, 1], (0, -1, 0))

def small():
    # ---------------- pie hut
    m = begin('Pie hut', 'C', (7.0, 31.2), 3.8, 3.0, 0, 1.3); r = (0, 0, 3.8, 3.0); c = H('c0a070')
    for s in 'frbl': framed(m, *side(r, s), -.2, 2.5, c, 0, 0, blank=s == 'f')
    P = side(r, 'f')[0]; stall(m, P, 1.55, 2.4, 'bread', 'awn', 'red', .95, 1.2); door(m, side(r, 'r')[0], 1.5, .8, 1.8, H('7a4a3a')); top = gable(m, r, 2.5, 1.1, 'u', 'shingle', .4, .3, .14, .6, miss=.04, wallc=c, win=False, holes=((), ((.6, .4, .3),))); chimney(m, 3.1, 1.9, 2.2, top + 1.3, 1.0, .8, pots=2); sign(m, P, 3.45, 2.6, 'loaf', '7a4a3a', 'd8b878', .42); [barrel(m, *q) for q in ((-.6, .6), (-.7, 1.4), (4.3, 2.6))]; [(barrel(m, a, b, 0, 1.1), m.lathe((a, b, .88), [(0, .5), (.05, .5)], 10, 'wood', OAK[1])) for a, b in ((.4, -2.6), (3.2, -2.9))]; heap(m, 1.6, 3.7, .9, .5, .5, 'wood', H('7a6248')); [m.stick((2.6 + .2 * i, 3.3, .1 + .16 * (i % 3)), (2.6 + .2 * i, 4.2, .1 + .16 * (i % 3)), .16, .16, 'wood', R.choice(OAK)) for i in range(7)]
    say(m, 'Nan Tuckett’s Pies', 'Food and drink', 'Hot, or cheap. Ask what is in them and she will ask how hungry you are.', 1.9, 1.5, top + 1.6, [44, 30, 20, 1.4], (1.6, -2, 0))
    # ---------------- asking board
    m = Y('Asking board'); x, y = -10.0, 32.0
    def board():
        [m.stick((s * 1.75, 0, -.2), (s * 1.75 + U(-.05, .05), 0, 2.7), .18, .18, 'wood', OAK[1]) for s in (-1, 0, 1)]; [m.stick((-1.85, -.1, .85 + .22 * i), (1.85, -.1, .85 + .22 * i + U(-.02, .02)), .06, .21, 'wood', mul(R.choice(OAK), U(.65, .95)), (0, 0, 1)) for i in range(8)]; [slope(m, (-2.2, -.7, 2.55), (2.2, -.7, 2.55), (2.2, 0, 3.05), (-2.2, 0, 3.05), 'shingle', .05, .7, miss=.06), slope(m, (2.2, .6, 2.6), (-2.2, .6, 2.6), (-2.2, 0, 3.05), (2.2, 0, 3.05), 'shingle', .05, .7, miss=.06)]
        for i in range(34): u, z, w, h = U(-1.7, 1.5), U(.8, 2.1), U(.16, .34), U(.2, .42); t = U(-.06, .06); m.poly([(u, -.15 - .003 * i, z), (u + w, -.15 - .003 * i, z + t), (u + w - t, -.15 - .003 * i, z + h + t), (u - t, -.15 - .003 * i, z + h)], 'cloth', mul(H(R.choice(('d8ceb0', 'cfc4a4', 'c0b492', 'e0d8c0', 'c8a890'))), U(.8, 1.1)))
        lantern(m, lambda a, z, o=0.: (a, -.12 - o, z), 1.75, 2.35); bench(m, 0, 1.2, .1, 1.8)
    turned(m, x, y, .28, board); say(m, 'The Asking Board', 'Services', 'Work, wanted, lost and for sale. A notice stays up until somebody takes it, or the nail gives out.', x, y, 3.6, [2, 22, 15, 1.4])
    # ---------------- ribbon pole
    m = Y('Ribbon pole'); x, y = 2.6, 15.6; H_ = 12.4; m.lathe((x, y, -.2), [(0, 1.5), (.5, 1.45)], 14, 'stone', H('98907f'), cap=False); disc(m, x, y, .3, 1.45, 14, H('98907f')); m.lathe((x, y, .25), [(0, 1.1), (.35, 1.05)], 14, 'stone', H('98907f'), cap=False); disc(m, x, y, .6, 1.05, 14, H('a0988a')); tip = (x + .35, y - .1, H_); m.stick((x, y, .4), tip, .34, .34, 'wood', H('a89a82'), taper=.6); ax = ((1, 0, -.03), (0, 1, 0), (.03, 0, 1)); m.lathe(sub(tip, (.02, 0, .5)), [(0, .85), (.08, .9), (.16, .85), (.08, .8), (0, .85)], 16, 'wood', H('6a6a40'), ax=ax, cap=False); leaves(m, [(add(tip, (cos(a) * .86, sin(a) * .86, -.45)), nrm((cos(a), sin(a), .5))) for a in np.arange(0, 6.3, .07)], .17, GREEN + AUT); [m.stick(add(tip, (cos(a) * .85, sin(a) * .85, -.45)), add(tip, (0, 0, -.05)), .04, .04, 'cloth', H('9a8a68')) for a in np.arange(0, 6.2, pi / 2)]; m.lathe(tip, [(0, .1), (.12, .22), (.32, .24), (.5, .1), (.9, .02)], 8, 'iron', H('a88a4c'))
    for i in range(16):
        a = i * pi / 8 + U(-.08, .08); cc = H(('8a4a44', 'b8a060', '56687a', '6a7a52', 'a89a86')[i % 5]); far = i % 4 != 1; rr = U(3.9, 4.7) if far else .45; q = []
        for k in range(11): t = k / 10; r = .86 + (rr - .86) * (t ** 1.5 if far else min(1, t * 2)); g = a + (0 if far else t * 7.5); z = (H_ - .5) + ((.25 if far else 3.2) - H_ + .5) * t; q.append((x + .35 * (z / H_) + cos(g) * r, y + sin(g) * r, z))
        [m.stick(p, s, .13, .02, 'cloth', mul(cc, U(.8, 1.1)), (cos(a), sin(a), .3)) for p, s in zip(q, q[1:])]; far and m.stick((q[-1][0], q[-1][1], -.05), (q[-1][0], q[-1][1], .4), .07, .07, 'wood', OAK[2])
    say(m, 'The Ribbon Pole', 'Streets and landmarks', 'Danced round at midsummer and leaned on for the rest of the year. Tie a ribbon and somebody is meant to come home.', x, y, H_ + 1.1, [340, 20, 36, 5.6])
    # ---------------- sedan chairs
    m = Y('Chair rank')
    def chair(cc, lid=True):
        k = H(cc); [wall(m, *side((-.45, -.5, .45, .5), s), .28, 1.75, 'wood', mul(k, U(.85, 1.1)), 0) for s in 'frbl']; [m.stick((a, b, .1), (a, b, 1.8), .08, .08, 'wood', H('8a7448')) for a in (-.45, .45) for b in (-.5, .5)]; [m.poly([(s * .47, -.3, 1.0), (s * .47, .3, 1.0), (s * .47, .3, 1.55), (s * .47, -.3, 1.55)], 'dark', (.03, .025, .02)) for s in (-1, 1)]; m.lathe((0, 0, 1.76), [(0, .78), (.12, .7), (.32, .3), (.36, .1), (.5, .02)], 4, 'cloth', mul(k, .8), rot=pi / 4); [m.stick((s * .52, -1.7, .62), (s * .52, 1.7, .62 + U(-.04, .1)), .07, .07, 'wood', OAK[0]) for s in (-1, 1)]
    for u, v, a, cc in ((-12.8, 18.4, .1, '5a3438'), (-12.7, 22.4, -.12, '3f4c54'), (-11.9, 26.4, .5, '5f6048')): turned(m, u, v, a, lambda: chair(cc))
    bench(m, -11.3, 20.4, pi / 2 + .1, 2.2); turned(m, -11.2, 23.4, 0, lambda: (m.stick((0, 0, 0), (0, 0, 2.6), .1, .1, 'wood', OAK[1]), lantern(m, lambda a, z, o=0.: (a, -o, z), 0, 2.3))); say(m, 'The Chair Rank', 'Services', 'Sedan chairs and linkboys. Two strong lads, one small box, and no questions about where you have been.', -12.4, 21, 3.0, [186, 34, 20, 1.2], (-9, 21, 0))
    # ---------------- puppet booth
    m = Y('Puppet booth'); x, y = 11.2, 15.6
    def booth():
        S_ = lambda h, t: mul(H(('8a4a44', 'b8aa8c')[int(t / (2 * pi) * 16 + .02) % 2]), .82 + .3 * nz(t * 5, h * 3)); m.lathe((0, 0, 0), [(0, 1.25), (1.35, 1.12)], 16, 'cloth', H('8a4a44'), cap=False, col=S_); m.lathe((0, 0, 2.5), [(0, 1.08), (.12, 1.3), (.35, 1.32), (.45, 1.1), (1.7, .05)], 16, 'cloth', H('8a4a44'), cap=False, col=S_); [m.stick((cos(a) * 1.08, sin(a) * 1.08, 0), (cos(a) * 1.06, sin(a) * 1.06, 2.7), .1, .1, 'wood', OAK[1]) for a in np.arange(pi / 4, 6.4, pi / 2)]
        m.lathe((0, .3, 1.35), [(0, .8), (1.2, .8)], 12, 'cloth', H('3a3038'), cap=False); m.box((-.95, -1.2, 1.3), (.95, -.75, 1.4), 'wood', H('8a7448')); [(m.lathe((u, -.9, 1.4), [(0, .13), (.3, .1), (.34, .05), (.4, .1), (.5, .1), (.58, .02)], 8, 'cloth', H(cc))) for u, cc in ((-.4, '8a5a3a'), (.35, '4f6a5a'))]; flag(m, (0, 0, 4.0), .9, '7a5a34', .3)
        for k in range(3): [bench(m, u, -3.0 - 1.15 * k + U(-.1, .1), U(-.1, .1), 1.7) for u in ((-1.05, 1.0) if k else (0.,))]
    turned(m, x, y, .5, booth); say(m, 'The Small Theatre', 'Streets and landmarks', 'Puppets. Every show ends with the watch captain being eaten, and the watch captain has never missed one.', x, y, 5.4, [30, 22, 19, 1.6], (x + 1.5, y - 3, 0))

def stones():  # older than the square
    m = Y('Cold Stones'); x, y = -.2, 53.2; c = H('8a94a0')
    for i in range(7):
        a = i * 2 * pi / 7 + .3; r = 2.7 + U(-.15, .2); h = (2.5, 1.7, 3.1, 2.1, .0, 2.7, 1.5)[i]; p = (x + cos(a) * r, y + sin(a) * r * 1.1, -.3); e = (-sin(a), cos(a), 0)
        if h: l = (U(-.12, .12), U(-.12, .12), 1); m.lathe(p, [(0, .56), (h * .4, .5), (h * .8, .42), (h + .15, .26), (h + .3, .12)], 7, 'stone', mul(c, U(.85, 1.1)), wob=.12, ax=(e, sc((cos(a), sin(a), 0), .5), nrm(l))); m.lathe(add(p, sc(nrm(l), h + .22)), [(0, .2), (.09, .16), (.13, .02)], 7, 'plaster', H('dfe8ee'), ax=(e, sc((cos(a), sin(a), 0), .5), (0, 0, 1)))
        else: m.lathe(add(p, (0, 0, .55)), [(-1.3, .3), (-.8, .5), (.6, .46), (1.2, .22)], 7, 'stone', c, wob=.1, ax=((0, 0, .6), (cos(a), sin(a), 0), e))
        if i in (0, 2, 5): P = lambda s, z: (p[0] - cos(a) * .3 + e[0] * s, p[1] - sin(a) * .3 + e[1] * s, z); [m.stick(P(*b), P(*d), .045, .03, 'glow', mul(H('8fc0dc'), .6)) for b, d in (((0, .7), (0, 1.5)), ((0, 1.4), (.17, 1.15)), ((0, 1.1), (-.17, .85)))]
    m.lathe((x, y, -.1), [(0, 1.0), (.2, .95), (.24, .3)], 11, 'stone', mul(c, .9), wob=.05); m.poly([(x + cos(i * pi / 8) * .8, y + sin(i * pi / 8) * .8, .15) for i in range(16)], 'plaster', H('ccd8e0')); [rock(m, (x + U(-3.6, 3.6), y + U(-3.8, 3.8), .05), U(.2, .4), mul(c, U(.8, 1.05))) for _ in range(9)]; [tuft(m, x + cos(a) * U(2.2, 3.5), y + sin(a) * U(2.4, 3.8), U(.15, .3), [H('9aa89a'), H('a8b4a8'), H('7f8f7a')]) for a in np.arange(0, 6.2, .09)]
    say(m, 'The Cold Stones', 'Streets and landmarks', 'Seven stones, older than the city. Frost sits on them at midsummer, and carts go round without being told.', x, y, 3.8, [196, 36, 25, 1])

def dressing():
    m = Y('Square kerb and lamps')
    for s in (-1, 1):
        for v in np.arange(-1.5, 58, 3.3):
            u = s * (half(v) - KERB) + U(-.15, .15)
            if R.random() < .12 or (s > 0 and 24.8 < v < 28): continue
            m.lathe((u, v, -.2), [(0, .17), (.8, .14), (.9, .16), (1.05, .03)], 7, 'stone', mul(H('8d8677'), U(.85, 1.05)), ax=((1, 0, 0), (0, 1, 0), (U(-.16, .16), U(-.16, .16), 1)))
    for u, v in ((-15.4, 11.2), (15.0, 12.0), (-1.2, 20.6), (12.4, 28.4), (-10.6, 36.4), (6.8, 45.0), (-4.6, 47.4)):  # lamp posts, not all of them lit
        q = (u + U(-.12, .12), v + U(-.12, .12), 3.5); m.lathe((u, v, -.2), [(0, .3), (.45, .26), (.5, .1)], 8, 'stone', H('8d8677')); m.stick((u, v, .2), q, .13, .13, 'wood', OAK[1]); lit = R.random() < .7; m.lathe(q, [(0, .1), (.05, .2), (.5, .24)], 6, 'glow' if lit else 'glass', H('d8a858') if lit else H('4a4c42')); m.lathe(add(q, (0, 0, .5)), [(0, .32), (.25, .06), (.4, .02)], 6, 'iron', H('4a4540')); [m.stick(add(q, (cos(a) * .2, sin(a) * .2, .04)), add(q, (cos(a) * .24, sin(a) * .24, .52)), .03, .03, 'iron', H('3a3531')) for a in np.arange(0, 6.2, pi / 3)]
    # pennants strung from the hall to the pole, and on to a lamp
    for a, b, k in (((2.2, 32.6, 8.2), (2.9, 15.6, 10.8), 26), ((2.9, 15.6, 10.8), (15.0, 12.0, 3.9), 20), ((2.9, 15.6, 10.8), (-15.4, 11.2, 3.9), 28)):
        q = [add(lerp(a, b, i / k), (0, 0, -1.5 * sin(pi * i / k))) for i in range(k + 1)]
        for i, (p, s) in enumerate(zip(q, q[1:])): m.stick(p, s, .03, .03, 'cloth', H('8a7c60')); (R.random() < .8) and m.poly([p, lerp(p, s, .75), add(lerp(p, s, .38), (U(-.06, .06), U(-.06, .06), -.5))], 'cloth', mul(H(('8a4a44', 'b8a060', '56687a', '6a7a52', 'b0a690')[i % 5]), U(.75, 1.1)))
    t = Y('Square trees'); tree(t, 13.4, 20.4, 5.6, 2.4); tree(t, -13.4, 11.8, 5.0, 2.1, AUT, .15); tree(t, 8.4, 41.0, 4.6, 1.9, dens=.9)
    for u, v in ((13.4, 20.4), (-13.4, 11.8), (8.4, 41.0)): [t.stick((u + cos(a) * .95, v + sin(a) * .95, .42), (u + cos(a + pi / 3) * .95, v + sin(a + pi / 3) * .95, .42), .34, .06, 'wood', R.choice(OAK)) for a in np.arange(0, 6.2, pi / 3)]; [t.stick((u + cos(a) * .95, v + sin(a) * .95, 0), (u + cos(a) * .95, v + sin(a) * .95, .4), .1, .1, 'wood', OAK[3]) for a in np.arange(0, 6.2, pi / 3)]
    s = Y('Square clutter'); cart(s, 3.0, 47.2, 1.9, 'hay'); cart(s, -7.6, 41.0, 1.4, None); [f(s, u, v) for f, u, v in ((barrel, -4.6, 45.6), (barrel, -3.9, 45.9), (crate, 1.8, 45.7), (crate, 2.5, 46.0), (sack, 1.1, 45.6), (crate, -13.6, 14.8), (barrel, 13.4, 24.6), (sack, 13.2, 25.3))]; [heap(s, u, v, r, r * .8, r * .4, 'ground', H(cc)) for u, v, r, cc in ((-6.6, 46.4, .9, '51432f'), (12.6, 11.2, .7, '453a2d'))]; [rubble(s, u, v, 1.0, .8, 18, H('8a8072')) for u, v in ((-8.0, 44.6), (5.4, 19.0))]
    s.box((-1.7, 47.2, -.1), (.9, 47.9, .55), 'stone', H('8d8577')); s.poly([(-1.55, 47.32, .57), (.75, 47.32, .57), (.75, 47.78, .57), (-1.55, 47.78, .57)], 'water', H('3f4a44')); s.stick((-.4, 48.2, 0), (-.4, 48.2, 1.7), .22, .22, 'wood', OAK[1]); s.stick((-.4, 48.2, 1.2), (-.4, 47.6, 1.1), .08, .08, 'iron', H('5a564e')); s.stick((-.4, 48.3, 1.5), (-.1, 49.0, 1.0), .06, .06, 'iron', H('5a564e'))  # pump and horse trough
    [critter(s, -.6 + U(-2.4, 2.4), 21.5 + U(-1.6, 1.6), .04, U(.17, .22), H(R.choice(('8f9296', '7a7e84', 'a8a49a', '6e7278'))), U(0, 6)) for _ in range(24)]  # pigeons
    w = Y('Square weeds')
    for _ in range(620): v = U(-1.5, 58); s_ = R.choice((-1, 1)); tuft(w, s_ * (half(v) - KERB) + U(-.45, .45), v, U(.09, .24))
    for _ in range(260): a = U(0, 4); x0, y0, x1, y1 = (-5.6, 33, 4.2, 45); u, v = (U(x0, x1), y0 - .1) if a < 1 else (x1 + 1.9, U(34, 41)) if a < 2 else (U(x0, x1), y1 + .1) if a < 3 else (x0 - .1, U(y0, y1)); tuft(w, u + U(-.1, .1), v + U(-.1, .1), U(.1, .28))
    p = Y('Square puddles')
    for x, y, r in ((-3.4, 12.6, 1.1), (7.4, 12.2, .9), (-1.0, 28.4, 1.2), (-11.0, 24.0, .8), (10.2, 20.2, .9), (-8.4, 39.4, .8), (4.6, 50.0, .8), (-14.4, 4.2, .9), (.4, 3.4, .8)): n = 18; ph = U(0, 6); p.q([p.p((x + cos(2 * pi * i / n) * r * (1.1 + .25 * sin(4 * pi * i / n + ph)), y + sin(2 * pi * i / n) * r * (.6 + .12 * sin(6 * pi * i / n + ph)), gz(x, y) + .035), (0, 0), H('4e493d')) for i in range(n)], 'water')

def s_ground(): plan.region_mesh('Ground of Lopside Square', 'plaza', 'ground5', 'Grounds', .75); plan.skirt('Ground edge of Lopside Square', 'plaza', 'Grounds', deep=1.6)
