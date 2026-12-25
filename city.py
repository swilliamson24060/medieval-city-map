# The block. Same plan and place names as the voxel version, x east 0..80, y north 0..60, market street to the south.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from lib import *
PLACES = []
OX = [0.]  # where the block being built starts, west to east
def _at(f): return lambda s: (lambda ox: lambda p: (f(s, p)[0] + ox, f(s, p)[1], p[2]))(OX[0])
BLK = dict(w=80., h=60.)  # size of the block being built
FR = {'S': _at(lambda s, p: (s + p[0], p[1])), 'E': _at(lambda s, p: (80 - p[1], s + p[0])), 'N': _at(lambda s, p: (s - p[0], 60 - p[1])), 'W': _at(lambda s, p: (p[1], s - p[0])), 'C': _at(lambda s, p: (s[0] + p[0], s[1] + p[1]))}
def crooked(w, d, h, amt=1.):  # lean, settle and bulge, applied to everything fixed to a building
    lu, lv, st, a, b = U(-.028, .028) * amt, U(-.022, .012) * amt, U(-.02, .02) * amt, U(0, 6), U(0, 6)
    def g(p):
        u, v, z = p; k = max(z, 0); return (u + lu * k + .045 * amt * sin(v * .8 + k * .7 + a) * min(1, k / 2), v + lv * k + .05 * amt * sin(u * .75 + k * .6 + b) * min(1, k / 2), z + st * (u - w / 2) * min(1, k / 3) + .03 * amt * sin(u * .5 + v * .4 + a) * min(1, k / 3))
    return g
def begin(name, sd, start, w, d, h, amt=1.):
    fr, g = FR[sd](start), crooked(w, d, h, amt); m = Mesh(name, lambda p: fr(g(p))); m.fr = fr; return m
def place(m, name, kind, text, u, v, z, door=None):
    door = door or (u, -.5, 0); a = warp(m.fr((u, v, 0))); b = warp(m.fr(door)); l = m.fr(door); lx, ly = l[0] - OX[0], l[1]; e, f = warp(m.fr((door[0], door[1] + 1, 0))), warp(m.fr((door[0], door[1], 0)))
    PLACES.append(dict(name=name, kind=kind, text=text, x=a[0], y=a[1], z=z, dx=b[0], dy=b[1], obj=m.name, yaw=round(math.degrees(atan2(e[0] - f[0], e[1] - f[1])), 1), inner=bool(9 < lx < BLK['w'] - 9 and 9 < ly < BLK['h'] - 9)))

EMB = dict(  # sign emblems as outlines in a unit square
  griffin=[[(-.8, -.5), (-.5, -.1), (-.7, .5), (-.2, .2), (.1, .7), (.3, .3), (.7, .5), (.6, .1), (.8, -.1), (.4, -.1), (.4, -.6), (.2, -.6), (.1, -.2), (-.3, -.2), (-.4, -.6), (-.6, -.6)]], bag=[[(-.5, -.6), (.5, -.6), (.6, 0), (.2, .35), (.4, .65), (-.4, .65), (-.2, .35), (-.6, 0)]], loaf=[[(-.8, -.2), (-.6, -.4), (.6, -.4), (.8, -.2), (.7, .2), (.3, .4), (-.3, .4), (-.7, .2)]],
  star=[[(cos(pi * i / 8 + pi / 2) * (.8 if i % 2 == 0 else .3), sin(pi * i / 8 + pi / 2) * (.8 if i % 2 == 0 else .3)) for i in range(16)]], bottle=[[(-.45, -.7), (.45, -.7), (.5, -.1), (.16, .2), (.16, .7), (-.16, .7), (-.16, .2), (-.5, -.1)]], shears=[[(-.6, .7), (-.45, .75), (.1, -.1), (.5, -.6), (.3, -.7), (0, -.2)], [(.6, .7), (.45, .75), (-.1, -.1), (-.5, -.6), (-.3, -.7), (0, -.2)]],
  shield=[[(-.6, .7), (.6, .7), (.6, 0), (0, -.8), (-.6, 0)]], hammer=[[(-.6, .2), (.6, .2), (.6, .65), (-.6, .65)], [(-.1, -.8), (.1, -.8), (.1, .2), (-.1, .2)]], pot=[[(-.3, -.7), (.3, -.7), (.6, -.1), (.3, .4), (.4, .65), (-.4, .65), (-.3, .4), (-.6, -.1)]], drop=[[(0, .8), (.45, 0), (.4, -.45), (0, -.7), (-.4, -.45), (-.45, 0)]], eye=[[(-.8, 0), (-.3, .4), (.3, .4), (.8, 0), (.3, -.4), (-.3, -.4)]],
  ham=[[(-.7, .5), (-.1, .6), (.4, .1), (.75, -.5), (.6, -.65), (.1, -.3), (-.5, -.2), (-.8, .1)]], book=[[(-.7, -.5), (0, -.35), (.7, -.5), (.7, .45), (0, .6), (-.7, .45)]], boot=[[(-.4, .75), (.15, .75), (.15, -.1), (.65, -.35), (.65, -.65), (-.4, -.65)]], candle=[[(-.18, -.7), (.18, -.7), (.18, .3), (-.18, .3)], [(-.12, .38), (.12, .38), (0, .8)]], barrel=[[(-.35, -.7), (.35, -.7), (.5, 0), (.35, .7), (-.35, .7), (-.5, 0)]])
def sheet(m, P, a, z, o, pts, t, mat, c):
    f = [[m.p(P(a + s * t / 2, z + q[1], o + q[0]), (q[0], q[1]), c) for q in pts] for s in (-1, 1)]; ar = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:] + pts[:1]))
    n = len(pts); m.q(f[0] if ar > 0 else f[0][::-1], mat); m.q(f[1][::-1] if ar > 0 else f[1], mat); [m.q([f[0][i], f[1][i], f[1][(i + 1) % n], f[0][(i + 1) % n]], mat) for i in range(n)]
def sign(m, P, a, z, em, bc='6a5a46', fc='c9a85c', s=.52):
    I = H('3a3531'); j = getattr(m, 'j', 0) or 0; m.stick(P(a, z + .75, -.05 - j), P(a, z + .82, 1.55), .05, .05, 'iron', I); m.stick(P(a, z + .1, -j), P(a, z + .78, .9), .035, .035, 'iron', I); tl = U(-.06, .06)
    for o in (.55, 1.25): m.stick(P(a, z + .78, o), P(a, z + .52, o), .03, .03, 'iron', I)
    k = s; pts = [(-k, -k * .8), (-k * .5, -k * 1.1), (k * .5, -k * 1.1), (k, -k * .8), (k, k), (-k, k)]; q = lambda l, f: [(x * f + tl * y * f, y * f) for x, y in l]
    sheet(m, P, a, z, .9, q(pts, 1), .06, 'wood', H(bc)); [sheet(m, P, a, z, .9, q([(x * s, y * s) for x, y in e], .82), .11, 'wood', H(fc)) for e in EMB[em]]
def lantern(m, P, a, z, o=.35): m.stick(P(a, z + .3, 0), P(a, z + .3, o), .04, .04, 'iron', H('3a3531')); c = P(a, z - .1, o); m.lathe(c, [(0, .05), (.02, .1), (.26, .11)], 6, 'glow', H('d8a858')); m.lathe(add(c, (0, 0, .26)), [(0, .15), (.13, .02)], 6, 'iron', H('3a3531'))

GOODS = dict(veg=['7a7a3c', '9c5a34', '8a8a50', '7d4434'], bread=['a87c48', 'b48a56', '94683a'], cloth=['7a4a42', '4f5d6b', '7b6a3a', '5c6650'], pots=['8f5b41', '7a6a58', '9a6a4a'], jars=['5f7a6a', '6a5a7a', '8a6a3a', '7a3a3a'], meat=['7a3f38', '8c5248', 'a8907a'], misc=['8a7a5c', '6a5a48', '9a8a6a', '5f5648'], leather=['6a4a34', '5a4030', '7c5c40'], wax=['c4b48c', 'b8a478', 'd0c4a0'])
def stall(m, P, a, w, goods, canopy='board', c=None, z=.95, h=1.35):
    """an unglazed shop window: shutter let down as a counter, another propped up as a canopy"""
    m.poly([P(a - w / 2, z, .02), P(a + w / 2, z, .02), P(a + w / 2, z + h, .02), P(a - w / 2, z + h, .02)], 'dark', (.03, .024, .018)); oak = R.choice(OAK)
    for x in (a - w / 2, a + w / 2): beam(m, P, x, z - .9, x, z + h + .1, .16, .1, oak)
    beam(m, P, a - w / 2 - .1, z + h + .06, a + w / 2 + .1, z + h + .06, .18, .11, oak); [beam(m, P, a - w / 2 + .1, z + q, a + w / 2 - .1, z + q, .05, .03, mul(oak, .5), bow=0) for q in (h * .4, h * .72)]
    n = 4
    for i in range(n): o = .1 + .62 * i / n; m.stick(P(a - w / 2 - .05, z - .04, o + .08), P(a + w / 2 + .05, z - .04 + U(-.02, .02), o + .08), .15, .045, 'wood', mul(oak, U(.8, 1.2)))
    for x in (a - w * .4, a + w * .4): m.stick(P(x, z - .6, .04), P(x, z - .08, .62), .06, .06, 'wood', oak)
    for _ in range(int(w * 9)): x, o, r = a + U(-.46, .46) * w, U(.14, .62), U(.05, .1); m.lathe(P(x, z, o), [(0, r * .7), (r * .8, r), (r * 1.7, r * .6)], 7, 'cloth', mul(H(R.choice(GOODS[goods])), U(.75, 1.15)))
    zc = z + h + .16
    if canopy == 'board':
        for i in range(5): x = a - w / 2 + w * (i + .5) / 5; m.stick(P(x, zc, .02), P(x, zc - .22 + U(-.02, .02), 1.0), w / 5.2, .04, 'wood', mul(oak, U(.75, 1.15)))
        for x in (a - w * .45, a + w * .45): m.stick(P(x, z + .5, .06), P(x, zc - .2, .9), .05, .05, 'wood', oak)
    else: awn(m, lambda s, t: P(a - w * .56 + w * 1.12 * s, zc + .25 - .55 * t, .03 + 1.35 * t), w * 1.1, c or 'cloth')
def awn(m, S, w, cols):
    cs = {'red': ('8a4a40', 'b8aa90'), 'blue': ('56687a', 'b4aa94'), 'green': ('5f6c4e', 'b0a688'), 'ochre': ('a58446', 'b8aa8c'), 'cloth': ('9c8e74', 'a89a80')}[cols]; ns, nt = max(4, round(w / .38)), 4
    for i in range(ns):
        for j in range(nt):
            if R.random() < .035 and j: continue
            e = [(i / ns, j / nt), (i / ns, (j + 1) / nt), ((i + 1) / ns, (j + 1) / nt), ((i + 1) / ns, j / nt)]; q = [add(S(x, y), (0, 0, -.14 * sin(pi * x) * y - .10 * sin(pi * y) - (.07 * abs(sin(x * 17)) if y == 1 else 0))) for x, y in e]
            cc = [mul(mix(H(cs[i % 2]), DIRT, .1 + .3 * nz(p[0] * 1.6, p[1] * 1.6, p[2] * 2)), U(.92, 1.04)) for p in q]; m.q([m.p(p, (x * w, y * 1.3), c) for p, c, (x, y) in zip(q, cc, e)], 'cloth')

STN = [H(h) for h in ('a39c8e', '979084', 'aaa190', '8f897f')]
def stonewall(m, P, L, z0, z1, c, wins=0, base=0., ww=.8, wh=1.2, sill=1., top=True, mat='stone'):
    wall(m, P, L, z0, z1, mat, c, base, z1 + .2 if top else None, .8)
    for i in range(wins): window(m, P, L * (i + .5) / wins, z0 + sill + (max(0, -z0) if z0 < 0 else 0), ww, wh, R.choice(['case'] * 7 + ['board', 'dead']), stone=True)
def shopfront(goods, d=.22, a=.62, sw=None, canopy='board', cloth=None, dc=None):
    def go(m, P, L): door(m, P, L * d, .95, 2.05, dc); stall(m, P, L * a, sw or L * .42, goods, canopy, cloth)
    return go
def homefront(d=.25, dc=None, wins=1):
    def go(m, P, L): door(m, P, L * d, .92, 1.95, dc); [window(m, P, L * (d + (1 - d) * (i + .65) / (wins + .1)), .95, .8, .95, R.choice(['case', 'case', 'board']), R.choice(PAINT)) for i in range(wins)]
    return go

def house(name, sd, start, w, d, n, c, kind='red', axis='v', pitch=1.25, g='stone', gc=None, jet=.3, exL=0, exR=0, shut=None, sag=.16, moss=.4, holes=((), ()), shed=(None, None), miss=.012, front=None, chim=None, wins=.72, gh=2.85, fh=2.45, passage=None, back=0, amt=1., up='framed', top_extra=None):
    m = begin(name, sd, start, w, d, 0, amt); c, gc = H(c), gc or R.choice(STN); z = gh
    if passage:
        a, b = passage
        for r in ((0, 0, a, d), (b, 0, w, d)): [wall(m, *side(r, s), -.35, gh, g, gc, 0, gh) for s in 'frbl']
        m.poly([(a, 0, gh - .05), (a, d, gh - .05), (b, d, gh - .05), (b, 0, gh - .05)], 'wood', H('4a3e30')); [m.stick((a, v, gh - .15), (b, v, gh - .15), .18, .2, 'wood', R.choice(OAK)) for v in np.arange(.15, d, 1.4)]
    else:
        for s in 'frbl':
            P, L = side((0, 0, w, d), s); ex = s == 'f' or s == 'b' or (s == 'l' and exL) or (s == 'r' and exR)
            if g == 'framed': framed(m, P, L, -.3, gh, gc, 0, wins=0 if s == 'f' or not ex else .3, blank=not ex)
            else: stonewall(m, P, L, -.35, gh, gc, (2 if ex and s != 'f' and L > 5 else 0), mat=g)
    P0, L0 = side((0, 0, w, d), 'f')
    if front: front(m, P0, L0)
    Pb, Lb = side((0, 0, w, d), 'b')
    if not passage: door(m, Pb, Lb * .8, .85, 1.9)
    j0 = 0.
    for k in range(1, n):
        j = j0 + jet * U(.7, 1.2); r = (0, -j, w, d); z1 = z + fh * U(.96, 1.04)
        if jet: m.poly([(0, -j, z + .02), (0, -j0, z + .02), (w, -j0, z + .02), (w, -j, z + .02)], 'wood', H('4a3e30')); [m.stick((u, -j - .07, z - .05), (u, .1 - j0, z - .05), .13, .16, 'wood', R.choice(OAK)) for u in np.arange(.15, w, .55)]
        for s in 'frbl':
            P, L = side(r, s); ex = s in 'fb' or (s == 'l' and exL) or (s == 'r' and exR)
            if up == 'framed': framed(m, P, L, z, z1, mul(c, U(.94, 1.04)), 0, wins if ex else 0, shut if s != 'b' else None, last=k < n - 1, blank=not ex)
            else: stonewall(m, P, L, z, z1, c, max(1, round(L / 2.4)) if ex else 0, mat=up, sill=.8, top=k == n - 1)
        z, j0 = z1, j
    r = (0, -j0, w, d); top = gable(m, r, z, pitch, axis, kind, .3 if axis == 'u' else .16, .35 if axis == 'v' else .12, sag, moss, holes, shed, miss, c if up == 'framed' else c, 'framed' if up == 'framed' else up, faces=(1, 1))
    for q in chim or [(w - .7, d * U(.3, .7), 0)]: hh = z + (min(q[0], w - q[0]) if axis == 'v' else min(q[1] + j0, d - q[1])) * pitch; chimney(m, q[0], q[1], z - .4, max(hh + 1.3, top - U(.1, .7)) + q[2], pots=R.choice((1, 2, 2)))
    m.z, m.r, m.j, m.top, m.ze = z, r, j0, top, z; return m
def dormer(m, u, v, z, w=1.5, h=1.15, depth=2.4, kind='red', c=None):
    r = (u - w / 2, v, u + w / 2, v + depth); P, L = side(r, 'f'); wall(m, P, L, z - .3, z + h, 'plaster', c, -9, z + h + .3); [wall(m, *side(r, s), z - .3, z + h, 'plaster', c, -9, z + h + .2) for s in 'lr']; [beam(m, P, x, z - .2, x, z + h, .14) for x in (.07, L - .07)]; window(m, P, L / 2, z + .12, .7, .82, R.choice(['case', 'case', 'board'])); gable(m, r, z + h, 1.0, 'v', kind, .18, .22, .02, .4, wallc=c, win=False, faces=(1, 0))
def round_P(cx, cy, r, t0=0.): return lambda a, z, o=0.: (cx + cos(t0 + a / r) * (r + o), cy + sin(t0 + a / r) * (r + o), z)
def cone(m, cx, cy, r, z, h, kind, n=10, tip=(0, 0), moss=.3, sag=.1):
    ap = (cx + tip[0], cy + tip[1], z + h); ring = [(cx + cos(2 * pi * i / n) * r, cy + sin(2 * pi * i / n) * r, z) for i in range(n)]
    for i in range(n): slope(m, ring[i], ring[(i + 1) % n], ap, ap, kind, sag, moss, tw=.3, ex=.32, patchy=False)
    m.lathe(sub(ap, (0, 0, .3)), [(0, .12), (.3, .1), (.5, .03), (1.2, .02)], 6, 'iron', H('5a5348')); return z + h
def crenels(m, r, z, c, t=.45):
    for s in 'frbl':
        P, L = side(r, s); n = round(L / 1.5)
        for i in range(n):
            hh = .95 if R.random() > .16 else U(.2, .6)
            if R.random() < .06: continue
            a = (i + .2) * L / n; b = (i + .78) * L / n; q = [P(a, z - .1, .06), P(b, z - .1, .06), P(b, z - .1, -t), P(a, z - .1, -t)]; lo = [m.p(x, (k * .3, 0), c) for k, x in enumerate(q)]; hi = [m.p(add(x, (0, 0, hh * U(.9, 1.05))), (k * .3, .4), mul(c, 1.05)) for k, x in enumerate(q)]; [m.q([lo[k], lo[(k + 1) % 4], hi[(k + 1) % 4], hi[k]], 'stone') for k in range(4)]; m.q(hi, 'stone')
def arched(m, P, L, a0, a1, sp, top, mat, c, z0=-.35):
    wall(m, P, a0, z0, top, mat, c, 0, top); Pr = lambda a, z, o=0.: P(a1 + a, z, o); wall(m, Pr, L - a1, z0, top, mat, c, 0, top); n = 12; cx, rr = (a0 + a1) / 2, (a1 - a0) / 2; A = [(cx - cos(pi * i / n) * rr, sp + sin(pi * i / n) * rr * .85) for i in range(n + 1)]
    for p, q in zip(A, A[1:]): m.poly([P(p[0], p[1]), P(q[0], q[1]), P(q[0], top), P(p[0], top)], mat, mul(c, .9)); beam(m, P, p[0], p[1], q[0], q[1], .34, .08, mul(c, U(.85, 1.15)), 'stone', 0)

def build():
    # ---------------- market street, west to east
    m = house('Gilded Griffin', 'S', 0, 19, 13.5, 3, 'c9b890', 'red', 'u', .95, gc=H('a39a88'), exL=1, exR=0, shut=H('5c6a4e'), sag=.34, moss=.45, shed=((.72, .45, .9), None), holes=((), ((.3, .4, .7),)), chim=[(1.6, 6, .3), (15.5, 9, 0)], gh=3.2, fh=2.6, amt=.8, miss=.02)
    P, L = side((0, 0, 19, 13.5), 'f'); door(m, P, 9.4, 1.7, 2.35, H('5c6a4e'), arch=True); [window(m, P, a, 1.05, 1.25, 1.25, mul(H('d09a50'), .45) if a in (4.6, 7.0, 14.4) else 'case', H('5c6a4e'), stone=True) for a in (1.9, 4.6, 7.0, 12, 14.4, 17)]; [lantern(m, P, a, 2.4) for a in (8.1, 10.7)]
    for u in (4.2, 14.8): gable(m, (u - 2.6, m.r[1] - .25, u + 2.6, m.r[1] + 6.5), m.z + .1, 1.2, 'v', 'red', .28, .4, .1, .45, wallc=H('c9b890'), faces=(1, 0))
    dormer(m, 9.5, m.r[1] + 1.6, m.z + 1.55, c=H('c0ae88')); sign(m, side(m.r, 'f')[0], 11.6, 4.0, 'griffin', '4f5c44', 'c2a052', .75)
    q = begin('Griffin lean-to', 'S', 4, 9, 3, 0); [wall(q, *side((0, 13.4, 9, 15.6), s), -.3, 2.1, 'plaster', H('b8a582'), 0, 2.1) for s in 'rbl']; slope(q, (9.3, 15.95, 1.95), (-.3, 15.95, 1.95), (-.3, 13.3, 3.5), (9.3, 13.3, 3.5), 'shingle', .14, .6, miss=.03, shed=(.3, .5, .8)); door(q, side((0, 13.4, 9, 15.6), 'b')[0], 2, .9, 1.7)
    place(m, 'The Gilded Griffin', 'Food and drink', 'The biggest inn in the ward. Hot food, thin ale, and beds by the night. Stabling round the back, through the west gate.', 9.5, 6, m.top, (9.4, -1.2, 0))
    m = house('General store', 'S', 19, 8, 11, 3, 'b9a06c', 'brown', 'v', 1.3, shut=H('566470'), front=shopfront('veg', .2, .62, 3.6, 'cloth', 'green'), shed=(None, (.4, .5, .8)), sag=.2); P, L = side(m.r, 'f'); sign(m, P, 2.0, 3.3, 'bag'); hz = m.z + 3.4
    m.stick((4, m.r[1] - 1.5, hz), (4, m.r[1] + .3, hz), .2, .22, 'wood', OAK[1]); m.stick((4, m.r[1] - 1.3, hz - .1), (4, m.r[1] - 1.3, hz - 3.2), .04, .04, 'cloth', H('9a8a68')); sack(m, 4, m.r[1] - 1.3, hz - 3.7)
    place(m, 'Penhallow & Daughters', 'Shops', 'General goods: rope, lamp oil, nails, onions, blankets. If they do not have it, they know who does.', 4, 5, m.top)
    m = house('Bakery', 'S', 27, 7, 11, 3, 'cfc4ac', 'red', 'v', 1.2, g='brick', gc=H('b8a898'), shut=H('74503f'), front=shopfront('bread', .82, .36, 3.0, 'board'), chim=[(.9, 6, .8)], sag=.18); sign(m, side(m.r, 'f')[0], 5.6, 3.3, 'loaf'); place(m, 'Hob’s Oven', 'Food and drink', 'Coarse bread, meat pies, and yesterday’s loaves at half price. Opens before dawn.', 3.5, 5, m.top)
    m = house('Fountain Arch', 'S', 34, 6, 11, 4, 'a9aea0', 'slate', 'v', 1.35, passage=(1.7, 5.3), jet=.22, shut=H('6a6258'), sag=.14, fh=2.35); P, L = side((0, 0, 6, 11), 'f'); door(m, P, .85, .8, 1.9); lantern(m, side((0, 0, 1.7, 11), 'r')[0], 1.2, 2.2); place(m, 'Fountain Arch', 'Streets and landmarks', 'Covered way from the market to Lantern Court. Mind your purse, and your head.', 3, 5, m.top)
    # the magic shop, darker and more crooked than its neighbours
    m = house('Ninth Lantern', 'S', 40, 10, 12, 3, '77707c', 'violet', 'v', 1.45, g='stone', gc=H('7e7a78'), shut=H('7a6a42'), front=None, sag=.3, moss=.35, amt=.9, chim=[(1.2, 7.5, 1.)], gh=3.0, miss=.02); P, L = side((0, 0, 10, 12), 'f'); door(m, P, 2.1, 1.05, 2.2, H('5a4a68'), arch=True); window(m, P, 5.2, .9, 2.3, 1.5, mul(H('6a5aa0'), .6)); [lantern(m, P, a, 2.35) for a in (1.0, 3.2)]; sign(m, side(m.r, 'f')[0], 3.6, 3.4, 'star', '4c4258', 'c8b070', .6)
    cx, cy, rr = 8.3, m.r[1] + .55, 1.55; m.lathe((cx, cy, 0), [(1.9, .3), (2.9, rr)] + [(z, rr * (1 + .02 * sin(z * 2))) for z in np.arange(3.6, 14.4, .7)], 14, 'stone', H('8b867f'), kk=1); TP = round_P(cx, cy, rr); [window(m, TP, a * rr, z, .55, 1.0, H('5fb0b4') if z > 11 else 'case', stone=True) for a, z in ((4.4, 3.7), (5.2, 6.2), (4.2, 8.6), (5.1, 11.6), (3.9, 11.6), (6.2, 11.6), (2.8, 11.6), (1.2, 11.7))]; m.lathe((cx, cy, 10.9), [(0, rr * 1.04), (.12, rr * 1.14), (.24, rr * 1.04)], 14, 'stone', H('9a948a'), cap=False)
    tp = cone(m, cx, cy, rr + .5, 13.7, 5.4, 'violet', 12, (.75, -.35)); m.lathe((cx + .75, cy - .35, tp + .55), [(-.24, 0), (0, .26), (.24, 0)], 6, 'glow', H('7fc8c0'))
    place(m, 'The Ninth Lantern', 'Shops', 'Potions, scrolls, wands and curios. The blue light on the turret burns all night; nobody has seen it refilled.', 5, 5, tp + 1, (2.1, -1, 0))
    m = house('Apothecary', 'S', 50, 7, 11, 3, 'aeb092', 'slate', 'v', 1.2, g='framed', gc=H('a8a78a'), shut=H('59604a'), front=shopfront('jars', .8, .37, 2.9, 'cloth', 'cloth'), sag=.2, moss=.7); sign(m, side(m.r, 'f')[0], 5.4, 3.3, 'bottle', fc='8fa58c'); place(m, 'Moss & Mortar', 'Shops', 'Herbs, poultices and honest medicine. Cures without spells, and some without much hope.', 3.5, 5, m.top)
    m = house('Tailor', 'S', 57, 6, 11, 4, 'b98a6c', 'brown', 'v', 1.25, g='framed', gc=H('b08a70'), shut=H('4f6068'), front=shopfront('cloth', .2, .64, 2.5, 'cloth', 'red'), sag=.12, fh=2.35, amt=1.2); sign(m, side(m.r, 'f')[0], 1.7, 3.3, 'shears', fc='b0b0a8'); place(m, 'Threadgold', 'Shops', 'Tailor and weaver. Mends, alters, and does not ask about the bloodstains.', 3, 5, m.top)
    guild(); smithy(); chapel(); graveyard()
    m = house('Pottery', 'E', 39.3, 6.7, 11, 3, 'a87a5e', 'brown', 'v', 1.2, exL=1, shut=H('59604a'), front=shopfront('pots', .2, .62, 2.9, 'board'), sag=.2, moss=.6); sign(m, side(m.r, 'f')[0], 1.8, 3.3, 'pot', fc='a8714f'); place(m, 'Clay Wren', 'Shops', 'Pots, jugs, lamps and grave urns. Seconds sold cheap from the crate by the door.', 3.3, 5, m.top); [m.lathe((U(3, 6), -U(.8, 1.5), 0), [(0, .1), (.2, .2), (.4, .12), (.46, .15)], 9, 'tile', mul(R.choice(TINT['red']), U(.8, 1.2))) for _ in range(7)]
    baths()
    # ---------------- the north lane, east to west: tall, cheap and failing
    T0 = Mesh.all[-1]
    lane = [(66, 7, 4, 'b09a6e', 'brown', 'framed'), (59, 7, 5, '9c7a66', 'slate', 'stone'), (52, 7, 4, 'bdb299', 'red', 'framed'), (40.5, 7, 5, 'a3a48a', 'shingle', 'stone'), (26.5, 6.5, 5, 'b59c6a', 'red', 'framed'), (20, 7, 4, '9aa09c', 'brown', 'brick')]
    for i, (s, w, n, c, k, g) in enumerate(lane):
        ho = [(((.3, .3, .6),), ()), (((.35, .5, 1.1),), ()), ((), ((.5, .7, .7),)), ((), ((.6, .45, 1.2),)), (((.7, .6, .9),), ((.3, .3, .6),)), ((), ((.6, .3, .8),))][i]
        m = house(f'Lane tenement {i + 1}', 'N', s, w, U(9.4, 10.4), n, c, k, 'v', U(1.1, 1.4), g=g, gc=H('a8987c') if g != 'brick' else H('a89888'), jet=U(.24, .36), shut=R.choice(PAINT) if i % 2 else None, sag=U(.2, .36), moss=.75, holes=ho, shed=[(None, (.5, .5, .9)), (None, None), ((.4, .4, .9), None), (None, None), (None, (.3, .5, .8)), ((.6, .5, 1.), None)][i], miss=.045, front=homefront(R.choice((.22, .78)) if i % 2 else .25), wins=.8, fh=2.3, gh=2.6, amt=1.5, top_extra=None)
        if i == 1: place(m, 'Lane tenements', 'Lodging', 'Rooms by the week, straw included. Cheap, crowded, and loud above the third floor.', 3.5, 4, m.top)
        P = side(m.r, 'f')[0]
        if i in (0, 3): [m.stick((x, -2.6, -.1), (x + U(-.2, .2), m.r[1] - .02, U(4.6, 5.6)), .24, .24, 'wood', R.choice(OAK)) for x in (1.2, w - 1.4)]; m.stick((1.2, -2.0, .9), (w - 1.4, -2.0, .9), .12, .12, 'wood', R.choice(OAK))  # raking shores
    m = house('Lane arch', 'N', 45, 4.5, 10, 4, 'b9ad92', 'brown', 'v', 1.3, passage=(1.4, 4.0), jet=.2, sag=.16, moss=.7, fh=2.3, miss=.04)
    burnt(); watch()
    # ---------------- west street, north to south
    m = house('Butcher', 'W', 47, 7, 10, 3, 'c2b69c', 'red', 'v', 1.2, shut=H('6b4a3c'), exL=0, front=shopfront('meat', .2, .62, 3.0, 'cloth', 'red'), sag=.2); sign(m, side(m.r, 'f')[0], 1.8, 3.3, 'ham', fc='a86a58'); place(m, 'Brannock’s Block', 'Food and drink', 'Butcher. Fresh on market days, salted the rest of the week. The dogs outside are not for sale.', 3.5, 4, m.top)
    m = house('Bookseller', 'W', 40, 7, 10, 4, '9aa3a0', 'slate', 'v', 1.3, g='framed', gc=H('a3a698'), shut=H('4f6068'), front=shopfront('cloth', .8, .37, 2.8, 'board'), sag=.15); sign(m, side(m.r, 'f')[0], 5.3, 3.3, 'book', fc='b8a680'); place(m, 'Quill & Vellum', 'Shops', 'Books bought and sold, letters written, maps copied. Prices rise with the number of questions.', 3.5, 4, m.top)
    m = house('Cobbler', 'W', 33, 7, 10, 3, 'b59a66', 'brown', 'v', 1.2, shut=H('59604a'), front=shopfront('leather', .2, .62, 2.8, 'board'), sag=.26, shed=((.5, .4, .9), None), miss=.03); sign(m, side(m.r, 'f')[0], 1.8, 3.3, 'boot', fc='8a6444'); place(m, 'Last & Sole', 'Shops', 'Cobbler. Boots made, mended and re-soled while you wait on the bench.', 3.5, 4, m.top)
    m = house('Chandler', 'W', 26, 6.4, 10, 4, 'b08868', 'red', 'v', 1.25, g='brick', gc=H('b0a090'), exR=1, shut=H('7b6a4a'), front=shopfront('wax', .8, .38, 2.6, 'cloth', 'ochre'), sag=.18, fh=2.35); sign(m, side(m.r, 'f')[0], 5.0, 3.3, 'candle', fc='d0c090'); place(m, 'Tallow Row', 'Shops', 'Candles, lamp wicks and soap. You will smell it before you see it.', 3.2, 4, m.top)
    yard(); court(); streets(); ground()
    return PLACES

def guild():
    m = begin('Adventurers Guild', 'S', 63, 17, 14, 0, .35); c = H('a59d8c'); r = (0, 0, 17, 14); z = 9.4
    for s in 'frbl': P, L = side(r, s); wall(m, P, L, -.35, z, 'stone', c, 0, z, .8); [beam(m, P, 0, q, L, q, .22, .1, H('b5ad9b'), 'stone', 0) for q in (3.6, 6.6)]
    P, L = side(r, 'f'); door(m, P, 8.5, 2.1, 2.5, H('6b3f36'), stone=True, arch=True); [window(m, P, a, 1.15, 1.2, 1.7, 'case', stone=True) for a in (2.2, 5, 12, 14.8)]; [window(m, P, a, q, .95, 1.5, R.choice(['case', 'case', 'case', 'board']), stone=True) for a in (2, 4.8, 7.2, 9.8, 12.2, 15) for q in (4.3, 7.2)]
    P, L = side(r, 'r'); [window(m, P, a, q, .95, 1.5, R.choice(['case', 'case', 'case', 'dead']), stone=True) for a in (2, 5, 8, 11.6) for q in (1.2, 4.3, 7.2)]; P, L = side(r, 'b'); [window(m, P, a, q, .9, 1.4, stone=True) for a in (3, 8.5, 14) for q in (4.3, 7.2)]; door(m, P, 5.5, 1.1, 2.1)
    top = gable(m, r, z, .98, 'v', 'slate', .1, -.2, .3, .45, holes=((), ((.7, .35, .7),)), miss=.02, wallc=c, wkind='stone', faces=(1, 1), win=True); half = 8.5
    for v in (0, 14):  # crow steps, some fallen
        for i in range(9):
            for s in (-1, 1):
                if (i, s, v) in ((3, 1, 0), (6, -1, 14)): continue
                x = i * half / 9; hh = z + (x + half / 9) * .98 + .45; a, b = (x, x + half / 9 + .02); u0, u1 = (a, b) if s < 0 else (17 - b, 17 - a); m.box((u0, v - .32, z + x * .98 - .5), (u1, v + .32, hh), 'stone', mul(c, U(.85, 1.1)))
    chimney(m, 1.2, 5, z - .3, z + 5.4, 1.1, .8, 'stone', 3, H('a39a8a')); chimney(m, 15.6, 9, z - .3, z + 5.0, 1.1, .8, 'stone', 2, H('a39a8a')); P = side(r, 'f')[0]
    ivy(m, side(r, 'f')[0], 15.6, 2.4, 6.5); ivy(m, side(r, 'r')[0], 12, 5, 7); [patch(m, side(r, 'f')[0], a, q, U(.4, .9), U(.3, .6), 'brick', H('a89a88')) for a, q in ((3.4, 6.2), (13.4, 3.4), (1.0, 2.9), (6.0, 8.8), (11, 5.9))]
    for a in (6.4, 10.6):  # torn banners
        m.stick(P(a, 6.3, 0), P(a, 6.4, .55), .06, .06, 'iron', H('3a3531')); n = 5; rows = [[m.p(P(a - .4 + .8 * i / 3, 6.25 - 2.3 * j / n * (1 if j < n else U(.8, 1.12)), .4 + .05 * sin(j * 1.3 + i)), (i * .25, j * .4), mul(mix(H('7a3f38'), DIRT, .1 + .07 * j), U(.9, 1.1))) for i in range(4)] for j in range(n + 1)]; [m.q([p[i], q[i], q[i + 1], p[i + 1]], 'cloth') for p, q in zip(rows, rows[1:]) for i in range(3)]
    [lantern(m, P, a, 2.7) for a in (6.9, 10.1)]; sign(m, P, 3.6, 3.7, 'shield', '54483a', '9aa0a0', .7); B = lambda *a, **k: m.stick(*a, **k)
    for x in (13.2, 15.4): m.stick((x, -2.6, -.2), (x + U(-.05, .05), -2.6, 2.1), .13, .13, 'wood', OAK[0])
    m.stick((13.0, -2.6, 1.45), (15.6, -2.6, 1.45), .06, 1.0, 'wood', OAK[1]); m.stick((12.9, -2.75, 2.12), (15.7, -2.75, 2.12), .7, .05, 'wood', OAK[3])
    for i in range(9): a, q = 13.3 + U(0, 2), 1.05 + U(0, .7); m.poly([(a, -2.68, q), (a + .22, -2.68, q + U(-.03, .03)), (a + .22, -2.68, q + .28), (a, -2.68, q + .28)], 'cloth', mul(H('d0c4a4'), U(.8, 1.1)))
    place(m, 'Adventurers’ Guild', 'Services', 'Contracts are posted on the board outside. Sign up within; bring your own weapons and somebody to notify.', 8.5, 6, top, (8.5, -1.4, 0))
def smithy():
    m = begin('Smithy', 'E', 14, 8, 11, 0, .7); r = (0, 0, 8, 11); c = H('8f887c'); P, L = side(r, 'f'); arched(m, P, 4, .5, 3.4, 1.5, 3.2, 'stone', c); P2 = lambda a, z, o=0.: P(4 + a, z, o); arched(m, P2, 4, .6, 3.5, 1.5, 3.2, 'stone', c)
    for s in 'rbl': wall(m, *side(r, s), -.35, 3.2, 'stone', c, 0, 3.2)
    m.poly([(0, 1.5, -.3), (8, 1.5, -.3), (8, 1.5, 3.2), (0, 1.5, 3.2)], 'dark', (.03, .022, .018)); m.poly([(0, 0, 3.15), (0, 1.5, 3.15), (8, 1.5, 3.15), (8, 0, 3.15)], 'wood', H('3a2f26')); m.box((5, .75, 0), (7, 1.45, .8), 'brick', H('8a7a6c')); [m.lathe((5.3 + .22 * i, 1.08 + U(-.12, .12), .78), [(0, .14), (.09, .02)], 6, 'glow', H(R.choice(['ff7a2a', 'e8501c', 'ffa040']))) for i in range(7)]
    z = 5.7
    for s in 'frbl': P1, L1 = side(r, s); stonewall(m, P1, L1, 3.2, z, H('a89484'), 3 if s == 'f' else 2 if s == 'b' else 0, mat='brick', sill=.7)
    top = gable(m, r, z, 1.05, 'v', 'slate', .16, .2, .18, .4, miss=.02, wallc=H('a89484'), wkind='brick'); chimney(m, 7.1, 4, 3, top + 1.4, 1.5, 1.3, 'brick', 1); sign(m, P, 4, 3.8, 'hammer', fc='9a9a96')
    m.lathe((2.2, -1.9, 0), [(0, .3), (.55, .26)], 9, 'wood', OAK[1]); m.box((1.75, -2.05, .55), (2.65, -1.75, .85), 'iron', H('55524e')); barrel(m, 3.9, -.8); [m.stick((6.6 + .13 * i, -.5, 0), (6.5 + .15 * i, -.06, 1.7), .05, .05, 'iron', H('6a625a')) for i in range(6)]
    place(m, 'Anvil & Ember', 'Shops', 'Weapons, tools and horseshoes. The forge is lit from first bell to last.', 4, 5, top)
def chapel():
    m = begin('Chapel', 'E', 22.2, 11, 20, 0, .3); c = H('b0a68f'); r = (.8, 3.4, 10.2, 20); z = 7.2
    for s in 'frbl': P, L = side(r, s); wall(m, P, L, -.4, z, 'stone', c, 0, z, 1.)
    top = gable(m, r, z, 1.3, 'v', 'copper', .1, .1, .22, .5, holes=((), ((.55, .5, .8),)), shed=((.3, .4, .9), None), miss=.02, wallc=c, wkind='stone', faces=(1, 1), win=False)
    def lan(P, a, q, w, h): window(m, P, a, q, w, h, 'case', stone=True); m.poly([P(a + cos(pi * i / 6) * (w / 2 + .1), q + h + .1 + sin(pi * i / 6) * w * .55, .03) for i in range(7)], 'glass', H('5a5040')); [beam(m, P, a + cos(pi * i / 6) * (w / 2 + .06), q + h + .1 + sin(pi * i / 6) * w * .6, a + cos(pi * (i + 1) / 6) * (w / 2 + .06), q + h + .1 + sin(pi * (i + 1) / 6) * w * .6, .14, .12, H('a89f8d'), 'stone', 0) for i in range(6)]
    for s in 'lr':
        P, L = side(r, s)
        for i in range(5):
            lan(P, 2 + i * 3.2, 1.9, .95, 2.7)
            if i < 4: a = 3.6 + i * 3.2; q = [P(a - .35, 0, 0), P(a + .35, 0, 0), P(a + .35, 0, 1.0), P(a - .35, 0, 1.0)]; lo = [min(x[k] for x in q) for k in (0, 1)]; hi = [max(x[k] for x in q) for k in (0, 1)]; m.box((*lo, -.3), (*hi, 3.2), 'stone', mul(c, .9)); q = [P(a - .3, 0, 0), P(a + .3, 0, .55)]; m.box((min(q[0][0], q[1][0]), min(q[0][1], q[1][1]), 3.2), (max(q[0][0], q[1][0]), max(q[0][1], q[1][1]), 5.4), 'stone', mul(c, .95))
    ivy(m, side(r, 'r')[0], 11.5, 6, 6); lan(side(r, 'b')[0], 4.7, 2.4, 2.2, 4)
    t = (3.0, 0, 8.0, 4.6); tz = 18
    for s in 'frbl':
        P, L = side(t, s); wall(m, P, L, -.4, tz, 'stone', c, 0, tz, .9); [beam(m, P, -.05, q, L + .05, q, .26, .12, H('bdb39c'), 'stone', 0) for q in (6.8, 13.2, tz - .1)]; w = 1.5; m.poly([P(L / 2 - w / 2, 14, .03), P(L / 2 + w / 2, 14, .03), P(L / 2 + w / 2, 16.4, .03), P(L / 2, 17.1, .03), P(L / 2 - w / 2, 16.4, .03)], 'dark', (.03, .026, .022)); [beam(m, P, L / 2 - w / 2, 14.2 + .4 * i, L / 2 + w / 2, 14.2 + .4 * i + U(-.04, .04), .22, .1, OAK[i % 4]) for i in range(6) if R.random() > .15]; [beam(m, P, a, 13.9, a, 16.6, .2, .12, H('b5ab96'), 'stone', 0) for a in (L / 2 - w / 2 - .1, L / 2 + w / 2 + .1)]
        if s in 'lr': lan(P, L / 2, 8.4, .6, 2)
    P, L = side(t, 'f'); door(m, P, 2.5, 1.9, 2.5, H('6e4638'), stone=True, arch=True); lan(P, 2.5, 8, 1, 2.6); m.lathe(P(2.5, 5.3, .02), [(0, .75), (.12, .85), (.12, .65), (.02, .6)], 16, 'stone', H('a89f8d'), ax=((1, 0, 0), (0, 0, 1), (0, -1, 0)), cap=False); m.poly([P(2.5 + cos(pi * i / 6) * .64, 5.3 + sin(pi * i / 6) * .64, .05) for i in range(12)], 'glass', H('6a5a48'))
    e = .3; q = [(t[0] - e, t[1] - e, tz), (t[2] + e, t[1] - e, tz), (t[2] + e, t[3] + e, tz), (t[0] - e, t[3] + e, tz)]; ap = (5.9, 2.0, tz + 9.6)
    for i in range(4): slope(m, q[i], q[(i + 1) % 4], ap, ap, 'copper', .12, .35, miss=.03, holes=((.45, .3, .5),) if i == 0 else ())
    m.stick(sub(ap, (0, 0, .4)), add(ap, (.12, 0, 2)), .07, .07, 'iron', H('6a5f48')); m.stick(add(ap, (-.4, 0, 1.3)), add(ap, (.55, 0, 1.38)), .07, .07, 'iron', H('6a5f48')); m.box((3.6, -1.1, -.3), (7.4, 0, .14), 'stone', H('958d7e'))
    place(m, 'Chapel of the Morning Bell', 'Services', 'The bell opens and closes the market. Healing for the faithful, soup for everyone else.', 5.5, 7, tz + 11, (5.5, -1.6, 0))
def graveyard():
    m = Mesh('Graveyard', coll='Grounds'); c = H('8f897c'); W = lambda a, b, h: m.stick((a[0], a[1], h / 2 - .15), (b[0], b[1], h / 2 - .15 + U(-.05, .05)), .4, h + .3, 'stone', mul(c, U(.85, 1.1)))
    for i in range(5): y0 = 33.5 + i * 1.14; (abs(y0 - 35.7) > .8) and W((79.7, y0), (79.7, y0 + 1.16), U(1.2, 1.5))
    for y in (35.0, 37.0): m.lathe((79.7, y, -.1), [(0, .34), (1.8, .32), (1.86, .42), (2.0, .1)], 4, 'stone', c, rot=pi / 4)
    [m.stick((79.7 - .9 * sin(1.1) * k / 6, 35.1 + .9 * cos(1.1) * k / 6 * 1.2, .1), (79.7 - .9 * sin(1.1) * k / 6, 35.1 + .9 * cos(1.1) * k / 6 * 1.2, 1.5), .03, .03, 'iron', H('4a4039')) for k in range(7)]
    for _ in range(34):
        x, y = U(62, 78.3), R.choice((U(33.9, 35.2), U(37, 38.4))); l = U(-.22, .22); h = U(.45, .95); f = U(-.25, .25); P = lambda a, z: (x + f * a + l * z * .5, y + a, z - .1 + .2 * l * a); pts = [(-.24, 0), (.24, 0), (.25, h * .75), (.14, h * .95), (-.1, h), (-.25, h * .72)]
        if R.random() < .15: m.stick((x, y, 0), (x + .1 + l, y, .95), .09, .09, 'wood', OAK[0]); m.stick((x + l * .6, y - .28, .68), (x + l * .6, y + .28, .7), .08, .08, 'wood', OAK[0]); continue
        a = [m.p(add(P(*q), (.06, 0, 0)), q, mul(c, U(.8, 1.1))) for q in pts]; b = [m.p(add(P(*q), (-.06, 0, 0)), q, mul(c, .8)) for q in pts]; m.q(a, 'stone'); m.q(b[::-1], 'stone'); [m.q([b[i], b[(i + 1) % 6], a[(i + 1) % 6], a[i]], 'stone') for i in range(6)]
    tree(m, 66, 38, 5.2, 2.3, [H('4a5236'), H('3f4830')], dens=1.2); tree(m, 75.4, 34.1, 4.6, 2.2, AUT, .55, .5); m.fr = lambda p: p; m.xf = lambda p: p
    place(m, 'Old Graveyard', 'Streets and landmarks', 'Leaning stones and a gate that no longer shuts. Quiet by day.', 71, 36, 5.5, (80.5, 35.9, 0))
def baths():
    m = begin('Bathhouse', 'E', 46, 14, 14, 0, .3); c = H('b7a583'); r = (0, 0, 14, 14); z = 6.0
    for s in 'frbl': P, L = side(r, s); wall(m, P, L, -.4, z + .7, 'plaster' if s == 'b' else 'stone', c, 0, z + .6, 1.); beam(m, P, 0, z, L, z, .24, .14, H('b8ab90'), 'stone', 0); beam(m, P, 0, z + .72, L, z + .72, .2, .1, H('a89c84'), 'stone', 0); (s in 'fr') and [window(m, P, a, q, .8, 1., R.choice(['case', 'case', 'dead']), stone=True) for a in (2, 4.5, 9.5, 12) for q in (1.7, 4.2)]
    P, L = side(r, 'f'); door(m, P, 7, 1.7, 2.4, H('4f6068'), stone=True, arch=True); [m.lathe(P(a, -.2, .6), [(0, .32), (.3, .32), (.34, .24), (3.2, .2), (3.25, .3), (3.5, .32)], 12, 'stone', H('b8ac92')) for a in (5.3, 8.7)]; m.box((4.8, -1.05, 3.3), (9.2, 0, 3.75), 'stone', H('a89c84')); patch(m, P, 11.2, 3.4, .7, .5, 'brick')
    n = 12; g = [[m.p((.2 + 13.6 * i / n, .2 + 13.6 * j / n, z + .25 + .06 * nz(i, j)), (i * .4, j * .4), mul(H('8a8070'), .7 + .5 * nz(i * .9, j * .9))) for j in range(n + 1)] for i in range(n + 1)]; [m.q([g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]], 'stone') for i in range(n) for j in range(n)]
    o = (7, 7, z); m.lathe(o, [(.1, 4.5), (1.7, 4.4), (1.75, 4.7), (1.95, 4.7)], 24, 'stone', H('ab9f86')); DP = round_P(7, 7, 4.45); [window(m, DP, 4.45 * pi / 4 * i, z + .55, .6, .8, R.choice(['case', 'dead']), stone=True) for i in range(8)]
    def patina(h, t): return mul(mix(H('5f8878'), H('4c5648') if nz(t * 3, h) > .6 else H('86a792'), .6 * nz(t * 9, h * .7, 2)), .75 + .4 * nz(t * 14, h * 2))
    m.lathe(o, [(1.95 + 4.0 * sin(a) * .92, 4.45 * cos(a)) for a in np.linspace(0, 1.45, 11)], 32, 'tile', H('6f9684'), col=patina, cap=False); [[m.stick((7 + cos(t) * 4.5 * cos(a), 7 + sin(t) * 4.5 * cos(a), z + 1.97 + 3.7 * sin(a)), (7 + cos(t) * 4.5 * cos(b), 7 + sin(t) * 4.5 * cos(b), z + 1.97 + 3.7 * sin(b)), .16, .1, 'tile', H('5a7a6a'), (cos(t), sin(t), .3)) for a, b in zip(np.linspace(0, 1.4, 7), np.linspace(0, 1.4, 7)[1:])] for t in np.arange(0, 2 * pi, pi / 6)]
    m.lathe((7, 7, z + 5.5), [(0, .7), (.9, .6), (.95, .85), (1.5, .3), (2.0, .04)], 10, 'stone', H('9a917e')); chimney(m, 2, 12, z - .2, z + 3.6, 1.1, 1.1, 'brick', 2); ivy(m, side(r, 'f')[0], 1.5, 2.6, 5); sign(m, P, 10.9, 3.5, 'drop', '6a5a46', '7f9aa0')
    place(m, 'The Copper Dome', 'Services', 'Public baths. Hot pool, cold pool, and the best gossip in the ward. Two coppers, towel extra.', 7, 7, z + 8, (7, -1.4, 0))
def burnt():
    m = begin('Burnt house', 'N', 33.5, 7, 10, 0, 1.4); c = H('5a4e44'); ch = H('2a2522')
    for s in 'frbl': P, L = side((0, 0, 7, 10), s); k = U(0, 9); wall(m, P, L, -.35, 0, 'stone', c, 0, None, 1.2, hi=lambda a: max(.5, (2.9 if s in 'lr' else 1.7) + 1.1 * sin(a * 1.1 + k) + .5 * sin(a * 3.1 + k)), step=.4); wall(m, lambda a, z, o=0., P=P, L=L: P(L - a, z, -.35), L, -.35, 0, 'stone', mul(c, .7), 0, None, 1.2, hi=lambda a, L=L: max(.5, (2.9 if s in 'lr' else 1.7) + 1.1 * sin((L - a) * 1.1 + k) + .5 * sin((L - a) * 3.1 + k)), step=.4)
    for x in (.25, 2.4, 4.6, 6.75):
        for y in (.25, 5, 9.75):
            if R.random() < .85: m.stick((x, y, 0), (x + U(-.3, .3), y + U(-.3, .3), U(2.2, 5.4)), .2, .2, 'wood', mul(ch, U(.8, 1.6)), taper=.7)
    for _ in range(15): x, y = U(.6, 6.4), U(.8, 9); a = U(0, 6.28); l = U(1.5, 3.6); m.stick((x, y, U(.1, .5)), (x + cos(a) * l * .8, y + sin(a) * l * .8, U(.3, 2.8)), .16, .16, 'wood', mul(ch, U(.8, 1.8)))
    [heap(m, U(1.2, 5.8), U(1.2, 8.8), U(.9, 1.7), U(.9, 1.7), U(.4, .9), 'ground', H('3d352e')) for _ in range(6)]; rubble(m, 3.5, 5, 3, 4.4, 90, H('6a5f54')); chimney(m, 6.2, 5.5, 0, 7.6, 1.1, .9, 'brick', 0, H('8a7a6e')); [tuft(m, *m_, .35) for m_ in ()]
    for i in range(4): m.stick((.4 + i * 1.7, -.7, .55 + U(-.1, .1)), (2.2 + i * 1.5, -.7, .6 + U(-.1, .1)), .04, .2, 'wood', R.choice(OAK), (0, 0, 1))
    place(m, 'The Burnt House', 'Streets and landmarks', 'Gutted by fire last winter and never rebuilt. The neighbours use it as a tip and prefer not to discuss it.', 3.5, 5, 7.6)
def rubble(m, x, y, rx, ry, n, c, mat='stone'):
    for _ in range(n): a, q = U(0, 6.28), sqrt(U(0, 1)); s = U(.08, .24); px, py = x + cos(a) * rx * q, y + sin(a) * ry * q; e = nrm((U(-1, 1), U(-1, 1), U(-.3, .3))); m.stick((px, py, s * .3), add((px, py, s * .3), sc(e, s * 1.5)), s, s * .8, mat, mul(c, U(.6, 1.3)))
def watch():
    m = begin('Watch-house', 'N', 13, 13, 13, 0, .3); c = H('85807a'); r = (0, 0, 13, 13); z = 8.4
    for s in 'frbl': P, L = side(r, s); wall(m, P, L, -.4, z + .5, 'stone', c, 0, z + .4, 1.); beam(m, P, 0, z - .2, L, z - .2, .3, .16, H('938d84'), 'stone', 0); (s != 'l') and [window(m, P, a, q, .5, 1.05, R.choice(['case', 'dead', 'case']), stone=True) for a in (2.2, 5, 8.2, 11) for q in (1.6, 5.6)]
    crenels(m, r, z + .5, c); m.poly([(.2, .2, z), (12.8, .2, z), (12.8, 12.8, z), (.2, 12.8, z)], 'stone', H('6f6a62')); P, L = side(r, 'f'); door(m, P, 6.6, 1.5, 2.3, H('4f5a60'), stone=True, arch=True); [lantern(m, P, a, 2.6) for a in (5.3, 7.9)]; sign(m, P, 9.4, 3.6, 'eye', '4a4c4c', 'b0a88c', .6)
    t = (8.4, -.35, 13.35, 4.6); tz = 14.2
    for s in 'frbl': P, L = side(t, s); wall(m, P, L, -.4, tz, 'stone', mul(c, .95), 0, tz, .9); beam(m, P, 0, tz - .2, L, tz - .2, .3, .2, H('938d84'), 'stone', 0); m.poly([P(L / 2 - .9, tz - 2.6, .03), P(L / 2 + .9, tz - 2.6, .03), P(L / 2 + .9, tz - .7, .03), P(L / 2 - .9, tz - .7, .03)], 'dark', (.03, .026, .022)); [beam(m, P, a, tz - 2.7, a, tz - .6, .2, .12, H('938d84'), 'stone', 0) for a in (L / 2 - 1, L / 2, L / 2 + 1)]; window(m, P, L / 2, 9.4, .4, 1.1, 'dead', stone=True)
    e = .45; q = [(t[0] - e, t[1] - e, tz), (t[2] + e, t[1] - e, tz), (t[2] + e, t[3] + e, tz), (t[0] - e, t[3] + e, tz)]; ap = ((t[0] + t[2]) / 2, (t[1] + t[3]) / 2, tz + 4); [slope(m, q[i], q[(i + 1) % 4], ap, ap, 'slate', .1, .4, miss=.03) for i in range(4)]
    m.stick(sub(ap, (0, 0, .3)), add(ap, (0, 0, 3.4)), .09, .09, 'wood', OAK[1]); F = [[m.p(add(ap, (.1 + .5 * i, .12 * sin(i * 1.4), 3.2 - .32 * j - .05 * i + (U(-.2, .1) if i == 4 else 0))), (i * .4, j * .3), mul(H('56657a'), U(.8, 1.05))) for j in range(4)] for i in range(5)]; [m.q([F[i][j], F[i + 1][j], F[i + 1][j + 1], F[i][j + 1]], 'cloth') for i in range(4) for j in range(3)]
    place(m, 'North Watch-house', 'Services', 'City watch. Report thefts here, or collect whoever they caught. The lookout sees every roof in the ward.', 6.5, 6, tz + 6, (6.6, -1.4, 0))
def yard():
    g = begin('West gate', 'W', 19.5, 4.5, 1, 0, .4); c = H('948c7e'); P, L = side((0, 0, 4.5, .9), 'f'); arched(g, P, L, .8, 3.7, 2.2, 4.4, 'stone', c); P2, _ = side((0, 0, 4.5, .9), 'b'); arched(g, P2, L, .8, 3.7, 2.2, 4.4, 'stone', c); [wall(g, *side((0, 0, 4.5, .9), s), -.3, 4.4, 'stone', c, 0) for s in 'rl']; wall(g, lambda a, z, o=0.: (.8, a, z), .9, -.3, 2.4, 'stone', c, 0); wall(g, lambda a, z, o=0.: (3.7, .9 - a, z), .9, -.3, 2.4, 'stone', c, 0); slope(g, (-.2, -.25, 4.35), (4.7, -.25, 4.35), (4.7, .45, 5.0), (-.2, .45, 5.0), 'red', .08, .7); slope(g, (4.7, 1.15, 4.35), (-.2, 1.15, 4.35), (-.2, .45, 5.0), (4.7, .45, 5.0), 'red', .08, .7); ridge(g, (-.2, .45, 5.0), (4.7, .45, 5.0), .08, 'red')
    for k in range(6): g.stick((.85 - .05 * k, 1.0 + .22 * k, .1), (.85 - .05 * k, 1.0 + .22 * k, 2.3), .2, .05, 'wood', mul(OAK[1], U(.7, 1.1)), (1, 0, 0))
    m = begin('Stables', 'C', (11.8, 21.6), 15, 6, 0, 1.2); r = (0, 0, 15, 6); [wall(m, *side(r, s), -.3, 2.7, 'wood', H('8a7a64'), 0, 2.7) for s in 'rbl']; m.poly([(0, 1.4, -.2), (15, 1.4, -.2), (15, 1.4, 2.7), (0, 1.4, 2.7)], 'dark', (.035, .028, .02)); m.poly([(0, 0, 2.65), (0, 1.4, 2.65), (15, 1.4, 2.65), (15, 0, 2.65)], 'wood', H('3f3428'))
    for i in range(6): m.stick((i * 3, 0, -.2), (i * 3 + U(-.08, .08), 0, 2.7), .22, .22, 'wood', R.choice(OAK)); (i < 5) and (i != 3) and [m.stick((i * 3 + .15, .1, .25 + .27 * k), (i * 3 + 2.85, .1, .25 + .27 * k + U(-.03, .03)), .05, .25, 'wood', mul(R.choice(OAK), U(.7, 1.1))) for k in range(4)]
    m.stick((-.1, 0, 2.75), (15.1, 0, 2.7), .22, .25, 'wood', OAK[0]); top = gable(m, r, 2.8, 1.1, 'u', 'thatch', .55, .4, .3, .55, wallc=H('8a7a64'), wkind='wood', win=False); place(m, 'Griffin Stables', 'Services', 'Stalls, fodder and a farrier on market days. Turn in at the west gate.', 7.5, 3, top)
    p = Mesh('Inn yard', coll='Grounds'); cart(p, 9.2, 18.6, .25, 'hay'); cart(p, 23.2, 17.2, 2.6, None, True); [barrel(p, 11 + .62 * i, 16.0 + U(-.06, .06)) for i in range(5)]; [barrel(p, 11.3 + .64 * i, 16.02, .8) for i in range(3)]; barrel(p, 16, 16.4, 0, 1, .3); heap(p, 25.2, 20.2, 1.5, 1.2, 1.0, 'ground', H('5a4630')); heap(p, 18.5, 20.6, .9, .7, .6, 'thatch', H('a8956a')); p.box((19.5, 18.9, 0), (22, 19.6, .55), 'wood', H('7a6a55')); p.box((19.6, 19, .5), (21.9, 19.5, .52), 'water', H('3a4038')); [sack(p, 13 + U(0, 2), 19.8 + U(0, .5)) for _ in range(5)]
def court():
    cs = ['bfb193', 'a5a688', 'b7a070', 'a8806a']; ks = ['brown', 'red', 'shingle', 'slate']
    for i in range(4):
        m = house(f'Lantern Court {i + 1}', 'C', (28 + i * 6.5, 29), 6.5, 9.6, 3, cs[i], ks[i], 'u', 1.05, g=['brick', 'stone', 'framed', 'stone'][i], gc=[H('b0a090'), None, H('b0a07c'), None][i], jet=.24, exL=i == 0, exR=i == 3, shut=PAINT[i], sag=U(.14, .28), moss=.6, shed=((None, None), ((.4, .5, .8), None), (None, None), (None, None))[i], miss=.025, front=homefront(.24), chim=[(5.7, 5, .2)], fh=2.3, gh=2.55); dormer(m, 3.2, m.r[1] + 1.2, m.z + 1.35, 1.35, 1.0, 2.2, ks[i], H(cs[i]))
        if i == 1: place(m, 'Lantern Court', 'Lodging', 'Family houses around the shared well. Knock first; they look out for one another here.', 6.5, 4, m.top)
    m = house('Cooperage', 'C', (14, 34.4), 8, 9.2, 2, 'b7ab90', 'thatch', 'v', 1.1, g='framed', gc=H('ab9f84'), exL=1, exR=1, sag=.3, moss=.6, front=shopfront('misc', .2, .64, 3.2, 'board'), jet=.0); sign(m, side(m.r, 'f')[0], 1.8, 3.2, 'barrel', fc='a07c50', s=.45); place(m, 'Staves', 'Shops', 'Cooper. Barrels, buckets and tubs, made to order or fished out of the pile.', 4, 4, m.top)
    p = Mesh('Court props', coll='Grounds'); [barrel(p, 15 + (i % 5) * .66, 33.4 - (i // 5) * .7, 0) for i in range(8)]; barrel(p, 19.6, 33.2, 0, 1.1, 1.2); [p.stick((21.3 + .14 * i, 33.3, .06 + .05 * (i % 3)), (21.3 + .14 * i + U(-.1, .1), 34.6, .06 + .05 * (i % 3)), .11, .05, 'wood', R.choice(OAK)) for i in range(9)]
    # well
    w = Mesh('Well', coll='Grounds'); w.fr = lambda q: q; x, y = 38, 20.4; w.lathe((x, y, -.2), [(0, 1.15), (1.05, 1.08), (1.1, 1.18), (1.24, 1.16), (1.25, .84), (.75, .82)], 16, 'stone', H('958d7f'), wob=.02, cap=False); w.poly([(x + cos(pi * i / 8) * .84, y + sin(pi * i / 8) * .84, .62) for i in range(16)], 'dark', (.02, .02, .02)); [w.stick((x + s, y, .9), (x + s * .96, y + .05, 2.6), .15, .15, 'wood', OAK[1]) for s in (-1.02, 1.02)]; w.stick((x - 1, y, 1.9), (x + 1.25, y, 1.9), .16, .16, 'wood', OAK[2]); w.stick((x + .1, y, 1.9), (x + .12, y, 1.25), .03, .03, 'cloth', H('9a8a68')); w.lathe((x + .12, y, .95), [(0, .13), (.3, .17)], 9, 'wood', OAK[0]); gable(w, (x - 1.2, y - .85, x + 1.2, y + .85), 2.6, .9, 'u', 'shingle', .2, .15, .06, .7, wallc=H('8a7a64'), wkind='wood', win=False, miss=.05); place(w, 'The Shared Well', 'Streets and landmarks', 'The only sweet water inside the block. Everyone passes here at some point in the day.', x, y, 4, (x, y - 2, 0))
    t = Mesh('Trees', coll='Grounds'); tree(t, 30.6, 19.8, 7.2, 3.9, dens=1.15); tree(t, 58, 26.0, 4.6, 2.3, AUT, .15); tree(t, 37.6, 44.6, 4.3, 2.0, AUT, .5, .5); tree(t, 11.6, 45, 4.8, 2.2)
    p = Mesh('Gardens', coll='Grounds'); fence(p, [(41, 12.4), (41, 18.2), (49.2, 18.2)], gap=.12); fence(p, [(49.4, 12.4), (49.4, 18.2), (54.2, 18.4), (54.2, 12.2)], gap=.1); fence(p, [(56.8, 39.8), (64.8, 39.8), (64.8, 47.2)], gap=.1); fence(p, [(62.6, 47.2), (56.8, 47.2), (56.8, 39.8)], gap=.15); fence(p, [(10.4, 28.6), (14, 28.6), (14, 31.2), (10.4, 31.2), (10.4, 29.8)], .8, gap=.05); V = [H('6b7343'), H('59653a'), H('7d7f4a'), H('6a5a3a')]
    for x0, x1, ys, s in ((41.5, 48.8, np.arange(12.9, 18, .9), .5), (50, 53.8, np.arange(12.6, 18, .9), .42), (57.5, 64.2, np.arange(40.5, 47, .9), .48)):
        for yy in ys: [tuft(p, xx + U(-.1, .1), yy + U(-.08, .08), s, V) for xx in np.arange(x0, x1, .3) if R.random() > .25]
    p.stick((61, 43.5, 0), (61, 43.5, 1.8), .08, .08, 'wood', OAK[0]); p.stick((60.3, 43.5, 1.35), (61.7, 43.5, 1.42), .07, .07, 'wood', OAK[0]); p.lathe((61, 43.5, 1.75), [(0, .1), (.15, .16), (.32, .1), (.34, .3), (.36, .1), (.55, .06)], 8, 'thatch', H('9a8a60')); p.poly([(60.4, 43.45, 1.42), (61.6, 43.45, 1.42), (61.35, 43.4, .55), (60.7, 43.4, .62)], 'cloth', H('6a5a4c'))
    # washing lines, privies, ovens, smith's yard, woodpiles
    l = Mesh('Washing lines', coll='Grounds')
    for y, x0, x1 in ((25.6, 45, 53.5), (23.6, 45, 53.5)):
        [l.stick((x, y, -.2), (x + U(-.15, .15), y, 2.4), .11, .11, 'wood', OAK[1]) for x in (x0, x1)]; z = lambda a: 2.25 - .35 * sin(pi * (a - x0) / (x1 - x0)); q = np.linspace(x0, x1, 12); [l.stick((a, y, z(a)), (b, y, z(b)), .025, .025, 'cloth', H('9a8a68')) for a, b in zip(q, q[1:])]; a = x0 + .5
        while a < x1 - 1.2:
            ww, hh, c = U(.5, 1.2), U(.6, 1.15), H(R.choice(['b5ab98', 'a89c86', '8a7060', '6f7a80', 'b0a48c', '8a8468'])); G = [[l.p((a + ww * i / 3, y + .08 * sin(i * 2 + j) * j / 3, z(a + ww * i / 3) - hh * j / 3 * U(.95, 1.03)), (i * .3, j * .3), mul(c, U(.88, 1.06))) for j in range(4)] for i in range(4)]; [l.q([G[i][j], G[i][j + 1], G[i + 1][j + 1], G[i + 1][j]], 'cloth') for i in range(3) for j in range(3)]; a += ww + U(.1, .6)
    s = Mesh('Sheds', coll='Grounds')
    for x, y in ((29.5, 47.4), (31.6, 47.5), (33.7, 47.3)):
        rr = (x, y, x + 1.4, y + 1.5); [wall(s, *side(rr, k), -.2, 2.0, 'wood', mul(R.choice(OAK), .9), 0, 2.1) for k in 'frbl']; door(s, side(rr, 'f')[0], .7, .75, 1.6, OAK[3], step=False); slope(s, (x - .15, y - .3, 1.95), (x + 1.55, y - .3, 1.95), (x + 1.55, y + 1.7, 2.45), (x - .15, y + 1.7, 2.45), 'shingle', .06, .8, miss=.05)
    for x in (47, 50.2): s.lathe((x, 46.4, -.1), [(0, 1.1), (.9, 1.1), (1.3, .95), (1.75, .5), (1.85, .1)], 12, 'brick', H('9a8a7a')); s.poly([(x - .32, 45.27, .55), (x + .32, 45.27, .55), (x + .25, 45.25, 1.0), (x - .25, 45.25, 1.0)], 'dark', (.04, .025, .02)); s.lathe((x, 46.8, 1.3), [(0, .2), (1.2, .17)], 8, 'brick', H('7a6a5c'))
    def logs(x, y, a, n=6, L=1.0):
        for r_ in range(4): [s.stick((x + cos(a) * (i + .5 * (r_ % 2)) * .24, y + sin(a) * (i + .5 * (r_ % 2)) * .24, .12 + r_ * .2), (x + cos(a) * (i + .5 * (r_ % 2)) * .24 - sin(a) * L, y + sin(a) * (i + .5 * (r_ % 2)) * .24 + cos(a) * L, .12 + r_ * .2 + U(-.03, .03)), .2, .19, 'wood', mul(R.choice(OAK), U(.6, 1.1))) for i in range(n - r_)]
    logs(52.4, 46.2, 0, 9); logs(27.2, 32, pi / 2, 10); logs(55.2, 31, pi / 2, 9); logs(24.4, 41, pi / 2, 7); heap(s, 63.8, 16.6, 1.6, 1.3, .9, 'ground', H('2a2624')); heap(s, 66.6, 18.6, 1.1, .9, .5, 'ground', H('4a4038')); [crate(s, 61.6 + U(-.5, .5), 19.8 + i * .8) for i in range(3)]; cart(s, 65.4, 20.6, .4); heap(s, 43.4, 45.4, 1.4, 1.1, .7, 'ground', H('4f3f2e')); rubble(s, 43.4, 45.4, 1.7, 1.4, 26, H('8a7a62')); rubble(s, 36, 49.4, 1.6, .9, 40, H('5a5048'))
def streets():
    # fountain with a weather-worn griffin
    f = Mesh('Fountain', coll='Grounds'); f.fr = lambda q: q; x, y = 38, -4.6; c = H('9b9384'); f.lathe((x, y, -.2), [(0, 2.5), (.32, 2.5), (.34, 2.15), (.9, 2.1), (.95, 2.25), (1.08, 2.22), (1.08, 1.9), (.5, 1.88)], 10, 'stone', c, cap=False); f.poly([(x + cos(pi * i / 5) * 1.93, y + sin(pi * i / 5) * 1.93, .62) for i in range(10)], 'water', H('3c463e')); f.lathe((x, y, 0), [(0, .6), (.7, .42), (1.5, .36), (1.6, .85), (1.78, .95), (1.8, .7), (1.7, .3), (2.2, .42), (2.3, .42)], 10, 'stone', c); s = H('8f8a7c'); b = lambda o, pr, n=9, ax=None, k=1.: f.lathe(add((x, y, 2.3), o), pr, n, 'stone', mul(s, k), ax=ax, wob=.05)
    b((0, .45, .1), [(0, .1), (.12, .3), (.5, .36), (.85, .3), (1.0, .1)], 9, ((1, 0, 0), (0, .5, .86), (0, -.86, .5))); b((0, -.35, .62), [(0, .27), (.35, .2), (.5, .25), (.72, .22), (.85, .06)]); f.stick((x, y - .5, 3.25), (x, y - .86, 3.12), .1, .12, 'stone', s, taper=.3); [f.stick((x + q, y - .4, 2.3), (x + q, y - .32, 3.0), .14, .16, 'stone', s) for q in (-.17, .17)]; [f.stick((x + q, y + .45, 2.3), (x + q, y + .35, 2.65), .2, .3, 'stone', s) for q in (-.22, .22)]
    for q, k in ((-1, 1.), (1, .55)): pts = [(0, 0), (.45, .25), (.95, .95), (1.0, 1.35), (.6, 1.1), (.25, .8), (-.05, .4)]; A = [f.p((x + q * (.2 + u * .75 * k), y + .1 + u * .35, 2.95 + v * k), (u, v), s) for u, v in pts]; B = [f.p((x + q * (.2 + u * .75 * k), y + .2 + u * .35, 2.95 + v * k), (u, v), mul(s, .85)) for u, v in pts]; f.q(A if q > 0 else A[::-1], 'stone'); f.q(B[::-1] if q > 0 else B, 'stone'); [f.q([A[i], B[i], B[(i + 1) % 7], A[(i + 1) % 7]], 'stone') for i in range(7)]
    place(f, 'Griffin Fountain', 'Streets and landmarks', 'Meeting point for the whole market. One wing fell off years ago and is said to be lucky.', x, y, 4.6, (x, y - 3, 0))
    # market stalls
    m = Mesh('Market stalls', coll='Grounds')
    for i, (x, col, g) in enumerate([(7, 'red', 'veg'), (14, 'cloth', 'misc'), (21.5, 'green', 'bread'), (29, 'ochre', 'cloth'), (50, 'blue', 'jars'), (57.5, 'cloth', 'pots'), (66, 'red', 'veg'), (74, 'ochre', 'meat')]):
        y = -8.4 + U(-.5, .5); a = U(-.1, .1); w, d = U(2.6, 3.3), 1.7; P = lambda u, v, z: (x + u * cos(a) - v * sin(a), y + u * sin(a) + v * cos(a), z)
        for u in (0, w):
            for v in (0, d): m.stick(P(u, v, -.1), P(u + U(-.08, .08), v, 2.2 if v else 1.9), .09, .09, 'wood', R.choice(OAK))
        [m.stick(P(-.1, d - .5 + .17 * k, .86), P(w + .1, d - .5 + .17 * k, .86 + U(-.03, .03)), .16, .05, 'wood', mul(R.choice(OAK), U(.7, 1.1))) for k in range(5)]; [m.stick(P(u, d - .1, 0), P(u, d - .1, .85), .1, .1, 'wood', OAK[3]) for u in (.3, w - .3)]
        if i == 1: [m.stick(P(-.2, v, 1.95 + v * .18), P(w + .2, v, 1.95 + v * .18), .1, .04, 'wood', OAK[2]) for v in (0, d)]; awn(m, lambda s, t: P(-.3 + (w * .55) * s, d + .5 - (d + .9) * t, 2.35 - .35 * t), w * .6, col)
        else: awn(m, lambda s, t: P(-.3 + (w + .6) * s, d + .5 - (d + .9) * t, 2.35 - .4 * t), w + .6, col)
        for _ in range(26): u, v, r = U(.05, w - .05), U(d - .5, d + .25), U(.05, .11); m.lathe(P(u, v, .88), [(0, r * .7), (r * .8, r), (r * 1.7, r * .5)], 7, 'cloth', mul(H(R.choice(GOODS[g])), U(.75, 1.15)))
        crate(m, *P(U(.3, w - .5), .4, 0)[:2], 0, .6, fill=GOODS[g] if g in ('veg', 'bread') else None); (R.random() < .7) and sack(m, *P(w + .5, .8, 0)[:2]); (R.random() < .6) and barrel(m, *P(-.6, 1.1, 0)[:2])
    s = Mesh('Street clutter', coll='Grounds')
    for x, y, k in ((1.2, -1, 'b'), (1.9, -.8, 'b'), (6.0, -1, 'c'), (18.2, -.8, 'b'), (26.6, -.8, 'c'), (27.0, -1.4, 's'), (33.4, -.7, 'b'), (49.6, -.8, 'b'), (56.6, -.7, 's'), (56.1, -.9, 's'), (62.6, -.8, 'c'), (79, -1, 'b'), (81, 12, 'b'), (81, 12.7, 'b'), (81, 45.6, 'c'), (-1, 32.6, 'c'), (-.9, 39.8, 'b'), (-1, 46.2, 'b'), (-.8, 25.4, 's'), (-1, 14.4, 'b'), (64.4, 61, 'c'), (52.4, 61, 'b'), (38.6, 61.1, 'b'), (25.8, 61, 'c'), (19.4, 61, 's'), (47, 61.2, 's'), (12.4, 14.2, 'c')): {'b': lambda: barrel(s, x, y), 'c': lambda: crate(s, x, y), 's': lambda: sack(s, x, y)}[k]()
    cart(s, 46.5, -3.2, .12, 'sacks'); cart(s, -4.2, 28, 1.5, 'hay'); cart(Mesh('Shared street cart', coll='Shared street'), 84.4, 30, 1.65); cart(s, 30, 62.4, .05, None, True)
    [heap(s, x, y, r, r * .8, r * .4, 'ground', H(c)) for x, y, r, c in ((58, 61.4, 1.1, '51432f'), (35, 61.3, 1.3, '453a2d'), (22, 61.5, .9, '4c3f2c'), (81.2, 20.8, .8, '3a332c'), (-1.1, 42, .7, '51432f'), (25.6, 30, 1.0, '4a3d2a'))]; [rubble(s, x, y, 1.2, .8, 22, H(c)) for x, y, c in ((35, 61.3, '6a5f52'), (68, -1.1, '8d8677'), (58, 61.4, '7a6a52'), (77, 40, '8a8072'))]
    for x0, x1 in ((44.6, 52), (14, 21)): [s.stick((xx, 60.7, .05), (xx + U(.9, 1.3), 60.7 + U(-.08, .08), .06), .75, .05, 'wood', mul(R.choice(OAK), U(.7, 1))) for xx in np.arange(x0, x1, 1.2)]  # duckboards over the mud
    for x, y in ((3, -3), (24, -3.2), (46, -5.6), (70, -3.4)): s.lathe((x, y, -.2), [(0, .13), (.9, .11), (1.0, .02)], 7, 'stone', H('8d8677'))
    for x0, y0, x1, y1, h in ((13.2, 32.6, 27.6, 33.6, 6.2), (54.6, 31.4, 63, 40.4, 5.2), (26.6, 40.6, 26, 49.4, 5.4)):  # washing slung between the houses
        q = [(x0 + (x1 - x0) * k / 14, y0 + (y1 - y0) * k / 14, h - .7 * sin(pi * k / 14)) for k in range(15)]
        for a, b in zip(q, q[1:]):
            s.stick(a, b, .03, .03, 'cloth', H('9a8a68'))
            if R.random() < .6: hh = U(.6, 1.2); c = H(R.choice(['b0a692', '8a7466', '77808a', 'a39a80', '7d6a5a'])); e = lerp(a, b, .85); s.q([s.p(a, (0, 0), c), s.p((a[0], a[1], a[2] - hh), (0, hh), mul(c, .85)), s.p((e[0] + .05, e[1] + .05, e[2] - hh * U(.85, 1.1)), (.5, hh), mul(c, .85)), s.p(e, (.5, 0), c)], 'cloth')
    w = Mesh('Weeds', coll='Grounds')
    for _ in range(620):
        e = R.random(); t = U(0, 80); q = U(.05, .5); x, y = (t, -q) if e < .2 else (t, 60 + q) if e < .42 else (-q, t * .75) if e < .6 else (80 + q, t * .75) if e < .78 else (U(28, 58), 28.4 + U(-.4, .5)) if e < .9 else (U(10, 60), 48.6 + U(-.6, .6)); tuft(w, x, y, U(.12, .3))
    for _ in range(700): tuft(w, *R.choice(((U(28, 58), U(14, 27)), (U(61, 78), U(33.6, 38.5)))), U(.1, .26))
    pa = Mesh('Puddles', coll='Grounds'); ps = Mesh('Shared street puddles', coll='Shared street')
    for x, y, r in ((12, 62.6, 1.1), (31, 63.0, .8), (55, 62.4, 1.3), (-3.6, 21, 1.0), (-4.6, 41, .8), (84.6, 42, 1.2), (83.8, 18, .8), (18, -5.2, .9), (60, -5.6, 1.1), (22, 19.4, .8), (26.6, 37, 1.0), (41, 48.8, .9), (72, 62.8, 1.0), (57.6, 34, .8)): p = ps if x > 80 else pa; n = 18; ph = U(0, 6); p.q([p.p((x + cos(2 * pi * i / n) * r * (1.1 + .25 * sin(4 * pi * i / n + ph)), y + sin(2 * pi * i / n) * r * (.6 + .12 * sin(6 * pi * i / n + ph)), gz(x, y) + .035), (0, 0), H('4e493d')) for i in range(n)], 'water')
def tile(name, x0, x1, u0, u1, mat, coll):  # a piece of ground; u0..u1 is the stretch its painting covers
    m = Mesh(name, coll=coll); m.hush = 1; st = .5; nx, ny = round((x1 - x0) / st), 154; g = [[m.p((x0 + i * st, -11 + j * st, gz(x0 + i * st, -11 + j * st)), ((x0 + i * st - u0) / (u1 - u0), j / ny), (1, 1, 1)) for j in range(ny + 1)] for i in range(nx + 1)]
    for i in range(nx):
        for j in range(ny): m.q([g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]], mat)
    I, J = sorted({*range(0, nx, 5), nx}), sorted({*range(0, ny, 5), ny})  # coarse inside, but with every point along the rim, so that the blocks next door meet it without gaps
    rim = lambda i, j, i1, j1: [(k, j) for k in (range(i, i1) if j == 0 else (i,))] + [(i1, k) for k in (range(j, j1) if i1 == nx and x1 > 100 else (j,))] + [(k, j1) for k in (range(i1, i, -1) if j1 == ny else (i1,))] + [(i, k) for k in (range(j1, j, -1) if i == 0 and x0 < 0 else (j1,))]
    [m.lq([m.cp(g[a][b]) for a, b in rim(i, j, i1, j1)], mat) for i, i1 in zip(I, I[1:]) for j, j1 in zip(J, J[1:])]
def edge(name, P, coll):  # cut earth along the rim, points running anticlockwise
    b = Mesh(name, coll=coll); b.hush = 1; rows = [[b.p((x, y, gz(x, y) if k == 0 else -.5 * k - .12 * nz(x * 1.4, y * 1.4, k)), (i * .2, k * .2), mul(H(['6a5844', '57483a', '4a4038', '3c342d'][k]), .75 + .5 * nz(x * 2, y * 2, k * 3))) for i, (x, y) in enumerate(P)] for k in range(4)]
    for p, q in zip(rows, rows[1:]): [b.q([q[i], q[i + 1], p[i + 1], p[i]], 'stone') for i in range(len(P) - 1)]
    I = sorted({*range(0, len(P), 5), len(P) - 1}); [b.lq([b.cp(k) for k in (rows[3][i], rows[3][j], rows[0][j], rows[0][i])], 'stone') for i, j in zip(I, I[1:])]
def line(x0, y0, x1, y1): n = round(max(abs(x1 - x0), abs(y1 - y0)) / .5); return [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n + 1)]
# The street between the blocks belongs to both, so each block can be shown with it. The two cut edges only appear when a block stands alone.
def ground():
    tile('Ground', -7.5, 80, -7.5, 87.5, 'ground', 'Grounds'); tile('Ground of the shared street', 80, 87.5, 78, 175.5, 'ground2', 'Shared street')
    edge('Ground edge', line(80, 66, -7.5, 66) + line(-7.5, 66, -7.5, -11)[1:] + line(-7.5, -11, 80, -11)[1:], 'Grounds'); edge('Ground edge south', line(80, -11, 87.5, -11), 'Shared street'); edge('Ground edge north', line(87.5, 66, 80, 66), 'Shared street')
    edge('Ground cut east', line(87.5, -11, 87.5, 66), 'Cut A'); edge('Ground cut west', line(80, 66, 80, -11), 'Cut B')
