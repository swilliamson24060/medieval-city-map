# Millrace, the block north of Lantern Court: a mill stream runs through it. Plain plan x 0..74, y 0..60, bent into place by plan.millrace.
from crown import *
import city, plan
from plan import STREAM, bank, stream_d, WATER, BED
W_, H_ = plan.MW, plan.MH
def frames(W, H):  # the same four street fronts as the first blocks, plus R: any spot, turned
    city.FR.update(S=lambda s: lambda p: (s + p[0], p[1], p[2]), E=lambda s: lambda p: (W - p[1], s + p[0], p[2]), N=lambda s: lambda p: (s - p[0], H - p[1], p[2]), W=lambda s: lambda p: (p[1], s - p[0], p[2]), C=lambda s: lambda p: (s[0] + p[0], s[1] + p[1], p[2]), R=lambda s: lambda p: (s[0] + cos(s[2]) * p[0] - sin(s[2]) * p[1], s[1] + sin(s[2]) * p[0] + cos(s[2]) * p[1], p[2]))
def start(W, H, bend, height, seed): frames(W, H); OX[0] = 0.; BLK.update(w=W, h=H); WARP[0] = bend; GZ[0] = height; R.seed(seed)
def Y(name): m = Mesh(name, coll='Grounds'); m.fr = lambda q: q; return m
GOODS.update(toys=['8a4a40', '56687a', 'a58446', '5f6c4e'], hats=['5a4a3e', '6a3f3c', '4f5d6b', '7b6a3a'], seeds=['a8925c', '8a7a44', 'b8a468', '6e6a3c'], iron=['5a5650', '6e665c', '4a4640'], paper=['cfc4a4', 'c0b492', 'd8ceb0'], eel=['4e4a3a', '5e5642', '6e5c40', 'a88a5a'])
EMB.update(spool=[[(-.5, .75), (.5, .75), (.5, .5), (.3, .4), (.3, -.4), (.5, -.5), (.5, -.75), (-.5, -.75), (-.5, -.5), (-.3, -.4), (-.3, .4), (-.5, .5)]], horse=[[(-.7, -.7), (-.55, -.7), (-.4, -.15), (.3, -.15), (.45, -.7), (.6, -.7), (.5, .1), (.75, .55), (.55, .7), (.2, .25), (-.45, .2), (-.75, .35), (-.8, .2), (-.6, .05)]], arrow=[[(-.8, -.1), (.35, -.1), (.35, -.4), (.85, 0), (.35, .4), (.35, .1), (-.8, .1), (-.6, 0)]],
  kettle=[[(-.5, -.6), (.45, -.6), (.6, 0), (.9, .3), (.75, .4), (.45, .15), (.2, .45), (.08, .65), (-.1, .65), (-.2, .45), (-.55, .1)]], quill=[[(-.6, -.75), (-.45, -.75), (-.1, -.2), (.55, .2), (.75, .8), (.1, .55), (-.25, -.05)]], scroll=[[(-.6, .7), (.5, .7), (.6, .5), (.45, .4), (.45, -.55), (.55, -.7), (-.5, -.7), (-.6, -.5), (-.45, -.4), (-.45, .5)]], cock=[[(-.8, .1), (-.65, .6), (-.3, .15), (.15, .1), (.3, .55), (.5, .7), (.55, .5), (.75, .4), (.5, .3), (.45, -.1), (.1, -.45), (.12, -.75), (-.05, -.75), (-.1, -.45), (-.5, -.3)]],
  hat=[[(-.85, -.45), (.85, -.45), (.8, -.25), (.42, -.2), (.3, .65), (-.3, .65), (-.42, -.2), (-.8, -.25)]], sheaf=[[(-.15, -.75), (.15, -.75), (.12, -.1), (.55, .65), (.2, .5), (0, .8), (-.2, .5), (-.55, .65), (-.12, -.1)]], nail=[[(-.35, .75), (.35, .75), (.35, .55), (.1, .55), (.1, -.1), (.35, -.55), (.2, -.75), (-.1, -.2), (-.1, .55), (-.35, .55)]], tub=[[(-.6, .35), (.6, .35), (.42, -.6), (-.42, -.6)], [(-.3, .45), (0, .75), (.3, .45)]], eel=[[(-.85, .2), (-.5, .45), (-.1, .1), (.25, -.15), (.6, .15), (.85, .05), (.6, -.12), (.25, -.45), (-.15, -.15), (-.5, .15)]],
  boat=[[(-.85, .05), (.85, .05), (.55, -.45), (-.55, -.45)], [(-.05, .1), (.06, .1), (.06, .8), (-.05, .8)], [(.1, .2), (.55, .25), (.1, .75)]], knot=[circ(-.28, .1, .42, 10), circ(.28, -.1, .42, 10)], hide=[[(-.3, .75), (.3, .75), (.35, .45), (.75, .6), (.6, .2), (.45, 0), (.7, -.55), (.35, -.45), (0, -.8), (-.35, -.45), (-.7, -.55), (-.45, 0), (-.6, .2), (-.75, .6), (-.35, .45)]])

# ---------- more parts
def stepped(m, w, d, z, pitch, c, mat='stone', n=9, lost=((3, 1, 0), (6, -1, 1))):  # crow steps on both gables
    h = w / 2
    for b, v in enumerate((0, d)):
        for i in range(n):
            for s in (-1, 1):
                if (i, s, b) in lost: continue
                a, e = i * h / n, (i + 1) * h / n + .02; u0, u1 = (a, e) if s < 0 else (w - e, w - a); m.box((u0, v - .3, z + a * pitch - .5), (u1, v + .3, z + e * pitch + .42), mat, mul(c, U(.85, 1.1)))
def goose(m, x, y, a, c='c9c4b6', s=1., z=0.): e = (cos(a), sin(a), 0); m.lathe((x, y, z + .3 * s), [(-.32 * s, .02), (-.2 * s, .13 * s), (.08 * s, .16 * s), (.26 * s, .06 * s)], 7, 'cloth', H(c), ax=((0, 0, 1), (-sin(a), cos(a), 0), e)); m.stick((x + e[0] * .2 * s, y + e[1] * .2 * s, z + .36 * s), (x + e[0] * .3 * s, y + e[1] * .3 * s, z + .72 * s), .07 * s, .07 * s, 'cloth', H(c)); m.stick((x + e[0] * .27 * s, y + e[1] * .27 * s, z + .72 * s), (x + e[0] * .5 * s, y + e[1] * .5 * s, z + .69 * s), .06 * s, .06 * s, 'cloth', H('b07a3c')); [m.stick((x + q * -sin(a), y + q * cos(a), z), (x + q * -sin(a), y + q * cos(a), z + .2 * s), .03, .03, 'wood', H('a8743c')) for q in (-.06, .06)]
def pig(m, x, y, a, s=.55, c='a88676', z=0.): critter(m, x, y, z, s, mul(H(c), U(.75, 1.1)), a)
def boat(m, x, y, a, z, L=4.4, B=.62, c=None, tilt=0.):  # a punt: flat, square-ended
    c = c or R.choice(OAK); ca, sa = cos(a), sin(a); P = lambda u, v, h: (x + ca * u - sa * v, y + sa * u + ca * v, z + h + tilt * v); S = [(-1, .34, .72), (-.72, .05, .95), (0, 0, 1), (.72, .05, .95), (1, .34, .72)]
    for (t0, l0, b0), (t1, l1, b1) in zip(S, S[1:]):
        m.poly([P(t0 * L / 2, -b0 * B, l0), P(t1 * L / 2, -b1 * B, l1), P(t1 * L / 2, b1 * B, l1), P(t0 * L / 2, b0 * B, l0)], 'wood', mul(c, .6))
        for s in (-1, 1): m.poly([P(t0 * L / 2, s * b0 * B, l0), P(t1 * L / 2, s * b1 * B, l1), P(t1 * L / 2, s * (b1 * B + .12), .5), P(t0 * L / 2, s * (b0 * B + .12), .5)], 'wood', mul(c, U(.85, 1.05))); m.stick(P(t0 * L / 2, s * (b0 * B + .12), .5), P(t1 * L / 2, s * (b1 * B + .12), .5), .09, .06, 'wood', mul(c, 1.15))
    [m.stick(P(t * L / 2, -B * 1.05, .4), P(t * L / 2, B * 1.05, .4), .26, .05, 'wood', mul(c, U(.9, 1.2))) for t in (-.55, .1, .6)]
def willow(m, x, y, h, r, cols=None, dens=1.):
    c = H('7a6d5c'); m.lathe((x, y, -.2), [(0, .5), (.6, .36), (h * .45, .3), (h * .62, .16)], 9, 'wood', c, wob=.14, ax=((1, 0, 0), (0, 1, 0), (U(-.12, .12), U(-.12, .12), 1))); pts = []
    for i in range(int(46 * dens)):
        t = 2.4 * i; q = r * U(.25, 1.); top = (x + cos(t) * q, y + sin(t) * q, h * U(.82, 1.04) - .35 * q); (i < 9) and m.stick((x, y, h * .55), top, .12, .12, 'wood', c, taper=.4); L = top[2] - U(.5, 2.2)
        for k in range(int(L / .11)): z = top[2] - k * .11; pts.append(((top[0] + cos(t) * .22 * sin(k * .15) + U(-.13, .13), top[1] + sin(t) * .22 * sin(k * .15) + U(-.13, .13), z), nrm((cos(t) + U(-.5, .5), sin(t) + U(-.5, .5), .35))))
    leaves(m, pts, .17, cols or [H(q) for q in ('6f7a48', '7f8752', '5e6a3e', '8b8c58')])
def bridge(m, half=2.4, w=6.0, rise=.75, run=5.6, c=None, sag=(), parapet=True):  # humped stone bridge, crossing along u
    c = c or H('9a9284'); n = 22; top = lambda u: .02 + rise * cos(pi / 2 * clamp(abs(u) / run)) ** 1.5 + (.2 if abs(u) < run * .8 else .2 * (1 - (abs(u) / run - .8) / .2)); un = lambda u: BED - .2 if abs(u) >= half else -1.55 + (1.25 + rise) * sqrt(1 - (u / half) ** 2); us = [run * (2 * i / n - 1) for i in range(n + 1)]
    g = [[m.p((u, w * (j / 6 - .5), top(u) + .05 * (nz(u * 2, j * 1.4) - .5)), (u / 2.5, w * j / 15), mul(H('8f877a'), .75 + .5 * nz(u * 2.2, j * 1.3))) for j in range(7)] for u in us]; [m.q([a[j], b[j], b[j + 1], a[j + 1]], 'stone') for a, b in zip(g, g[1:]) for j in range(6)]
    ur = sorted({*us, *[half * sin(pi / 2 * (k / 8 - 1)) for k in range(17)]})
    for s in (-1, 1):
        for a, b in zip(ur, ur[1:]):
            if max(abs(a), abs(b)) <= half + 1e-6: lo = lambda u: un(u) if abs(u) < half - 1e-6 else -1.55
            else: lo = lambda u: BED - .2
            m.poly([(a, s * w / 2, lo(a)), (b, s * w / 2, lo(b)), (b, s * w / 2, top(b)), (a, s * w / 2, top(a))][::-s], 'stone', mul(c, U(.88, 1.08)))
            if parapet and not any(abs((a + b) / 2 - q) < .5 and s == e for q, e in sag): m.box((a, s * w / 2 - .2, min(top(a), top(b)) - .1), (b, s * w / 2 + .2, (top(a) + top(b)) / 2 + .95 + U(-.04, .04)), 'stone', mul(c, U(.85, 1.1)))
        th = [pi * i / 10 for i in range(11)]; [beam(m, lambda q, z, o=0.: (q, s * (w / 2 + o), z), half * cos(p), -1.55 + (1.25 + rise) * sin(p), half * cos(q), -1.55 + (1.25 + rise) * sin(q), .36, .1, mul(H('aaa292'), U(.85, 1.1)), 'stone', 0) for p, q in zip(th, th[1:])]
    [m.poly([(half * cos(p), -w / 2, -1.55 + (1.25 + rise) * sin(p)), (half * cos(q), -w / 2, -1.55 + (1.25 + rise) * sin(q)), (half * cos(q), w / 2, -1.55 + (1.25 + rise) * sin(q)), (half * cos(p), w / 2, -1.55 + (1.25 + rise) * sin(p))], 'stone', mul(c, .5)) for p, q in zip(th, th[1:])]

def build(): start(W_, H_, plan.millrace, plan.gz_mill, 903); m_south(); m_east(); m_north(); m_west(); m_stream(); m_inside(); m_streets(); m_ground(); m_corner(); return PLACES

def m_south():
    # ---------------- weavers' hall
    w, d = 14, 12; m = begin('Weavers Hall', 'S', 0, w, d, 0, .6); r = (0, 0, w, d); z = 3.6; c = H('c4b594')
    for s in 'frbl': stonewall(m, *side(r, s), -.35, z, H('a09788'), 2 if s == 'b' else 0)
    P, L = side(r, 'f'); door(m, P, 7, 1.9, 2.5, H('5c4a5a'), stone=True, arch=True); [window(m, P, a, 1.1, 1.2, 1.5, R.choice(['case', 'case', 'board']), H('5c4a5a'), stone=True) for a in (1.8, 4.3, 9.7, 12.2)]; [window(m, side(r, 'l')[0], a, 1.1, 1., 1.4, stone=True) for a in (3, 6, 9)]; jet = 0.
    for k in range(2):  # long rows of glass, for light on the looms
        jet += .32; z1 = z + 2.75; r = (0, -jet, w, d); m.poly([(0, -jet, z + .02), (0, .1, z + .02), (w, .1, z + .02), (w, -jet, z + .02)], 'wood', H('4a3e30')); [m.stick((u, -jet - .07, z - .05), (u, .1, z - .05), .14, .17, 'wood', R.choice(OAK)) for u in np.arange(.15, w, .6)]
        for s in 'frbl':
            P, L = side(r, s); wall(m, P, L, z, z1, 'plaster', c, 0, z1 + .3); oak = R.choice(OAK); n = round(L / 1.35); [beam(m, P, 0, q, L, q, .2, .06, oak) for q in (z + .1, z + .92, z1 - .1)]; [beam(m, P, clamp(L * i / n, .1, L - .1), z, clamp(L * i / n, .1, L - .1), z1, .17, .06, mul(oak, U(.85, 1.1))) for i in range(n + 1)]
            if s != 'r': [window(m, P, L * (i + .5) / n, z + 1.05, 1.0, 1.4, R.choice(['case'] * 9 + ['board', 'dead'])) for i in range(n)]
            [beam(m, P, L * i / n + .1, z + .15, L * (i + 1) / n - .1, z + .88, .12, .05, oak) if i % 2 else beam(m, P, L * (i + 1) / n - .1, z + .15, L * i / n + .1, z + .88, .12, .05, oak) for i in range(n)]
        z = z1
    top = gable(m, r, z, 1.15, 'u', 'brown', .4, .3, .3, .55, holes=(((.78, .55, .7),), ()), shed=((.2, .5, .9), None), miss=.025, wallc=c); [dormer(m, u, r[1] + 1.4, z + 1.45, 2.4, 1.15, 2.6, 'brown', c) for u in (3.6, 7, 10.4)]; chimney(m, 13, 7, z - .3, top + 1.2); chimney(m, 1, 7, z - .3, top + 1)
    P = side(r, 'f')[0]
    for a, cc in ((2.3, '7a3f42'), (4.8, '8f7a3c'), (9.2, '4a5f76'), (11.7, '5c6b48')): m.stick(P(a, 8.6, 0), P(a, 8.9, 1.3), .08, .08, 'wood', OAK[1]); drape(m, P(a, 8.75, .25), P(a, 8.86, 1.2), U(3.4, 4.6), H(cc), 3, 8, .1, .08)
    sign(m, P, 7, 4.4, 'spool', '4c4050', 'c0a878', .7); place(m, 'The Weavers’ Hall', 'Services', 'Guild of weavers and fullers. Looms on two floors, disputes on the third. Bolts of new cloth hang out to be admired, not touched.', 7, 6, top, (7, -1.4, 0))
    m = house('Toymaker', 'S', 14, 6.4, 11, 3, 'b7a878', 'red', 'v', 1.3, shut=H('56687a'), front=shopfront('toys', .2, .63, 2.7, 'cloth', 'blue'), sag=.18); sign(m, side(m.r, 'f')[0], 1.8, 3.3, 'horse', '4f5d6b', 'c8a860'); m.lathe((4.4, -1.0, 0), [(0, .16), (.12, .22), (.5, .2), (.62, .1), (.7, .17), (.86, .15), (.95, .02)], 9, 'wood', H('8a5a40')); place(m, 'Jig & Whistle', 'Shops', 'Toymaker. Tops, puppets and a clockwork knight that has started walking in its sleep.', 3.2, 5, m.top)
    m = house('Fletcher', 'S', 20.4, 6.6, 11, 4, '9ba294', 'slate', 'v', 1.25, g='brick', gc=H('b0a090'), shut=H('59604a'), front=shopfront('misc', .8, .37, 2.8, 'board'), sag=.2, fh=2.35, moss=.6, shed=(None, (.5, .5, .8))); sign(m, side(m.r, 'f')[0], 5.2, 3.3, 'arrow', fc='b8b0a0')
    [m.stick((.3 + .14 * i, -.3, .02), (.25 + .15 * i, -.05, 1.9), .035, .035, 'wood', R.choice(OAK)) for i in range(7)]; m.lathe((2.2, -1.9, .9), [(0, .55), (.1, .55), (.11, .02)], 14, 'cloth', H('b8a468'), ax=((1, 0, 0), (0, .2, 1), (0, -1, .2)), cap=False); [m.stick((2.2 + q, -1.75, 0), (2.2, -1.8, 1.4), .07, .07, 'wood', OAK[1]) for q in (-.5, .5)]; place(m, 'Goose & Arrow', 'Shops', 'Bows, bolts and arrows by the sheaf. The feathers come from the fair outside, and the geese know it.', 3.3, 5, m.top)
    m = house('Heron Steps', 'S', 27, 6, 11, 4, 'b8a684', 'brown', 'v', 1.35, passage=(1.6, 5.1), jet=.22, sag=.16, fh=2.35, shut=H('6a6258')); door(m, side((0, 0, 6, 11), 'f')[0], .82, .75, 1.9); lantern(m, side((0, 0, 1.6, 11), 'r')[0], 1.2, 2.2); place(m, 'Heron Steps', 'Streets and landmarks', 'Covered way from the goose fair down to the water. Slippery in every season.', 3, 5, m.top)
    m = house('Tea house', 'S', 33, 8, 11, 3, 'a8795c', 'slate', 'u', 1.1, shut=H('4f6068'), front=lambda m, P, L: (door(m, P, 4, 1.1, 2.1, H('4f6068')), [window(m, P, a, .95, 1.4, 1.2, mul(H('d09a50'), .4)) for a in (1.6, 6.4)]), sag=.24, moss=.55, chim=[(1, 6, .8), (7, 6, .5)]); P = side(m.r, 'f')[0]; sign(m, P, 5.4, 3.3, 'kettle', '3f4c54', 'b8804c', .62); [lantern(m, side((0, 0, 8, 11), 'f')[0], a, 2.3) for a in (3.1, 4.9)]
    for x in (1.4, 6.6): m.lathe((x, -1.8, 0), [(0, .22), (.06, .06), (.7, .06), (.72, .42), (.77, .42)], 10, 'wood', OAK[1]); [m.lathe((x + cos(q) * .75, -1.8 + sin(q) * .75, 0), [(0, .15), (.42, .17)], 8, 'wood', OAK[2]) for q in (.4, 2.6, 4.5)]
    place(m, 'The Copper Kettle', 'Food and drink', 'Tea, seed cake and quiet corners. Fortunes left in the cup cost nothing and are worth about that.', 4, 5, m.top, (4, -1.2, 0))
    m = house('Tattooist', 'S', 41, 6, 11, 4, '8c8f96', 'shingle', 'v', 1.3, shut=H('5a4a68'), front=homefront(.24, H('5a3a44')), sag=.2, fh=2.35, amt=1.3, moss=.65); sign(m, side(m.r, 'f')[0], 4.6, 3.3, 'quill', '3a3f4c', 'b8564a'); place(m, 'Ink & Needle', 'Services', 'Tattoos, plain or warded. The warded ones itch when it rains, or when something is behind you.', 3, 5, m.top)
    m = house('Papermaker', 'S', 47, 6.8, 11, 3, 'c8bda0', 'red', 'v', 1.2, g='framed', gc=H('b8ac90'), shut=H('7b6a4a'), front=shopfront('paper', .8, .37, 2.9, 'cloth', 'cloth'), sag=.22, holes=(((.4, .5, .6),), ())); sign(m, side(m.r, 'f')[0], 5.3, 3.3, 'scroll', '6a5a46', 'd8cca8'); place(m, 'Rag & Deckle', 'Shops', 'Paper, ledgers and playing cards, made from the ward’s old shirts. Bring rags and get a discount.', 3.4, 5, m.top)
    m = house('Costumier', 'S', 53.8, 6.2, 11, 4, 'a98468', 'brown', 'v', 1.25, shut=H('6a3f4c'), front=shopfront('cloth', .2, .63, 2.6, 'cloth', 'red'), sag=.15, fh=2.35, amt=1.1); sign(m, side(m.r, 'f')[0], 1.8, 3.3, 'mask', '4c3a4c', 'd0b878'); place(m, 'Second Skin', 'Shops', 'Costumes, wigs and false beards for hire. Popular with players, lovers and people leaving town.', 3.1, 5, m.top)
    # ---------------- the corner tavern looking over the open place
    m = house('Weathercock', 'S', 60, 14, 12, 3, 'c6b48a', 'red', 'u', 1.0, gc=H('a39a88'), exR=1, shut=H('4f5f6a'), sag=.3, moss=.45, gh=3.2, fh=2.6, amt=.7, miss=.02, shed=((.35, .45, .9), None), chim=[(1.4, 6, .3), (8, 9, .2)]); P, L = side((0, 0, 14, 12), 'f'); door(m, P, 5.4, 1.5, 2.3, H('4f5f6a'), arch=True); [window(m, P, a, 1.05, 1.25, 1.2, mul(H('d09a50'), .45) if a in (3., 7.8) else 'case', H('4f5f6a'), stone=True) for a in (1.1, 3., 7.8, 10)]; [lantern(m, P, a, 2.4) for a in (4.3, 6.5)]
    Q = side((0, 0, 14, 12), 'r')[0]; door(m, Q, 7, 1.3, 2.2, H('4f5f6a')); [window(m, Q, a, 1.05, 1.2, 1.2, mul(H('d09a50'), .45) if a == 4.4 else 'case', H('4f5f6a'), stone=True) for a in (4.4, 9.6)]; gable(m, (4, m.r[1] - .2, 9, m.r[1] + 6), m.z + .1, 1.2, 'v', 'red', .28, .4, .1, .45, wallc=H('c6b48a'), faces=(1, 0))
    cx, cy, rr = 13.2, .4, 2.1; zt = m.z + 2.6; m.lathe((cx, cy, 0), [(-.3, rr * .95), (3.2, rr * .95), (3.35, rr * 1.1)] + [(q, rr * 1.1) for q in np.arange(4, zt, .7)] + [(zt, rr * 1.1)], 14, 'stone', H('a49b8b'), kk=1, cap=False); T = round_P(cx, cy, rr * 1.08); [window(m, T, a * rr * 1.08, q, .7, 1.2, mul(H('d09a50'), .42) if (i + j) % 3 == 0 else 'case', stone=True) for i, q in enumerate((1.1, 4.3, 7.0, zt - 1.9)) for j, a in enumerate((4.1, 4.9, 5.7, .3))]; tp = cone(m, cx, cy, rr + .55, zt - .05, 5.2, 'slate', 12, (.3, -.2))
    e = (cx + .3, cy - .2, tp + .6); m.stick(e, add(e, (0, 0, 1.5)), .07, .07, 'iron', H('5a5348')); sheet(m, lambda a, z, o=0.: (e[0] + o * .8, e[1] + o * .5 + a, z), 0, e[2] + 1.9, 0, [(x * 1.1, y * 1.1) for x, y in EMB['cock'][0]], .08, 'iron', H('a88a4c')); sign(m, side(m.r, 'f')[0], 8.9, 4.1, 'cock', '4c4a3c', 'c89a48', .75)
    for x, y in ((16.6, 3.4), (16.8, 6.6), (16.4, 10.2)): m.lathe((x, y, 0), [(0, .28), (.05, .07), (.72, .07), (.74, .55), (.8, .55)], 10, 'wood', OAK[1]); [bench(m, x + q, y, pi / 2 + U(-.2, .2), 1.4) for q in (-.95, .95)]; m.lathe((x + .1, y, .82), [(0, .07), (.17, .06)], 7, 'iron', H('7a6f60'))
    place(m, 'The Weathercock', 'Food and drink', 'Corner tavern with the best view of the square. Dark beer, loud politics. The bird on top has pointed at the same roof since the fire.', 8, 6, tp + 2, (5.4, -1.4, 0))

def m_east():
    m = house('Hatter', 'E', 12.2, 6.8, 10.5, 4, 'b0a488', 'slate', 'v', 1.25, shut=H('6a4a44'), front=shopfront('hats', .2, .63, 2.7, 'cloth', 'ochre'), sag=.16, fh=2.35); sign(m, side(m.r, 'f')[0], 1.8, 3.3, 'hat', '6a5a46', '3a3434'); place(m, 'Bellwether’s', 'Shops', 'Hats for every trade and most heads. The green one in the window is on hold for somebody with horns.', 3.4, 5, m.top)
    # ---------------- weigh house
    w, d = 14, 13; m = begin('Weigh House', 'E', 19, w, d, 0, .35); r = (0, 0, w, d); c = H('c6b9a8'); z = 13.4; P, L = side(r, 'f'); arched(m, P, L, 5.2, 8.8, 2.5, 4.3, 'brick', c); m.poly([(5, .6, -.2), (9, .6, -.2), (9, .6, 4.2), (5, .6, 4.2)], 'dark', (.035, .028, .02)); wall(m, P, L, 4.3, z, 'brick', c, 0, z)
    for s in 'rbl': wall(m, *side(r, s), -.35, z, 'brick', c, 0, z)
    for s in 'frbl': Q, l = side(r, s); [beam(m, Q, 0, q, l, q, .22, .1, H('b0a592'), 'stone', 0) for q in (4.35, 7.4, 10.4, z)]
    for q in (4.9, 7.9, 10.9): door(m, P, 7, 1.5, 1.9, H('6a5040'), base=q, step=False); [window(m, P, a, q + .15, .95, 1.4, R.choice(['case', 'case', 'board', 'dead']), H('5a5040'), stone=True) for a in (2, 4.4, 9.6, 12)]
    [window(m, P, a, 1.2, 1.0, 1.4, 'case', stone=True) for a in (1.6, 3.6, 10.4, 12.4)]; [window(m, side(r, s)[0], a, q, .9, 1.3, R.choice(['case', 'dead']), stone=True) for s in 'rb' for a in (2.5, 6.5, 10.5) for q in (5.2, 8.2, 11.2)]
    top = gable(m, r, z, 1.15, 'v', 'red', .1, -.2, .26, .45, holes=((), ((.6, .4, .8),)), shed=((.4, .5, 1.), None), miss=.02, wallc=c, wkind='brick'); stepped(m, w, d, z, 1.15, c, 'brick'); hz = z + 4.4; m.stick((7, 1.4, hz), (7, -1.9, hz), .28, .32, 'wood', OAK[1]); m.stick((7, .1, hz - 1.2), (7, -1.3, hz - .1), .16, .16, 'wood', OAK[1]); m.stick((7, -1.7, hz), (7, -1.7, 3.6), .05, .05, 'cloth', H('9a8a68')); [m.stick((7 + q, -1.7, 3.6), (7 + q * 1.9, -1.7, 2.9), .03, .03, 'cloth', H('9a8a68')) for q in (-.2, .2)]; m.box((6.3, -2.2, 2.1), (7.7, -1.2, 2.9), 'cloth', H('8f7d5c'))
    m.stick((10.6, -2.0, -.1), (10.6, -2.0, 3.0), .24, .24, 'wood', OAK[1]); m.stick((9.1, -2.0, 2.75), (12.1, -2.0, 2.9), .14, .2, 'wood', OAK[0])
    for x, z0 in ((9.2, 2.72), (12.0, 2.9)): [m.stick((x, -2, z0), (x + q, -2 + e, .65 + (x > 10) * .15), .025, .025, 'iron', H('4a4540')) for q, e in ((-.4, -.4), (.4, -.4), (.4, .4), (-.4, .4))]; m.box((x - .55, -2.55, .55 + (x > 10) * .15), (x + .55, -1.45, .65 + (x > 10) * .15), 'wood', OAK[2])
    [sack(m, 9.2 + U(-.3, .3), -2 + U(-.2, .2), .65) for _ in range(3)]; m.box((11.8, -2.2, .8), (12.3, -1.8, 1.15), 'iron', H('5a5650')); [crate(m, 1.4 + .8 * i, -1.1) for i in range(3)]; [barrel(m, 3.2, -1.2), barrel(m, 2.6, -1.9)]; sign(m, P, 4.0, 3.9, 'scales', '4a4438', 'c0a868', .72)
    place(m, 'The Weigh House', 'Services', 'Everything sold in the ward is weighed, measured and taxed here. The crown’s own weights are kept in an iron box, with a guard who naps.', 7, 6, top, (7, -3.4, 0))
    m = house('Seed merchant', 'E', 33, 6.8, 10.5, 3, 'bfa468', 'shingle', 'v', 1.25, g='brick', gc=H('b0a090'), shut=H('59604a'), front=shopfront('seeds', .8, .37, 2.9, 'board'), sag=.24, moss=.7, holes=((), ((.5, .5, .7),))); sign(m, side(m.r, 'f')[0], 5.3, 3.3, 'sheaf', fc='c8ac5c'); [sack(m, x, -U(.7, 1.3)) for x in (.4, .9, 1.4, 3.9, 4.4)]; place(m, 'Oat & Bean', 'Shops', 'Seed, feed and flour by the scoop. Has an ongoing war with the mice, and the mice have a general.', 3.4, 5, m.top)
    m = house('Ironmonger', 'E', 39.8, 6.8, 10.5, 4, '8e8a80', 'brown', 'v', 1.3, shut=H('4a4744'), front=shopfront('iron', .2, .63, 2.8, 'cloth', 'cloth'), sag=.18, fh=2.35, shed=((.5, .4, .8), None)); sign(m, side(m.r, 'f')[0], 1.8, 3.3, 'nail', '5a4c3a', '8f8a84'); place(m, 'The Bent Nail', 'Shops', 'Ironmonger. Nails, hinges, chain and caltrops. Sells by weight, straightens for free.', 3.4, 5, m.top)
    # ---------------- foundling house
    c = 'b9b09a'; m = house('Foundling House', 'E', 46.6, 13.4, 11.6, 3, c, 'slate', 'u', 1.05, g='stone', gc=H('a49c8c'), jet=0, exL=0, exR=1, shut=H('5a6b70'), sag=.26, moss=.55, up='stone', gh=3.2, fh=2.7, amt=.6, miss=.025, holes=(((.72, .5, .8),), ()), chim=[(1.2, 6, .6), (12.2, 6, .4)]); P = side((0, 0, 13.4, 11.6), 'f')[0]; door(m, P, 6.7, 1.4, 2.3, H('5a6b70'), stone=True, arch=True); [window(m, P, a, 1.0, .95, 1.4, 'case', H('5a6b70'), stone=True) for a in (1.6, 3.9, 9.5, 11.8)]; gable(m, (4.2, -.25, 9.2, 5), m.z + .05, 1.3, 'v', 'slate', .2, .25, .08, .5, wallc=H(c), wkind='stone', faces=(1, 0))
    t = (6.0, 4.6, 7.4, 6.0); tp = m.top; [m.stick((x, y, tp - .6), (x, y, tp + 1.5), .15, .15, 'wood', OAK[1]) for x in t[::2] for y in t[1::2]]; m.lathe((6.7, 5.3, tp + .5), [(0, .34), (.1, .3), (.44, .2), (.55, .06)], 10, 'iron', H('8a7448')); q = [(t[0] - .25, t[1] - .25, tp + 1.4), (t[2] + .25, t[1] - .25, tp + 1.4), (t[2] + .25, t[3] + .25, tp + 1.4), (t[0] - .25, t[3] + .25, tp + 1.4)]; ap = (6.7, 5.3, tp + 3.2); [slope(m, q[i], q[(i + 1) % 4], ap, ap, 'slate', .03, .4) for i in range(4)]
    m.lathe(P(4.9, .75, .05), [(0, .42), (.3, .42), (.31, .02)], 12, 'wood', H('7a6248'), ax=((1, 0, 0), (0, 0, 1), (0, -1, 0))); [lantern(m, P, a, 2.5) for a in (5.6, 7.8)]; [m.lathe((x, -1.4 - .3 * i, .3), [(-.02, .28), (.02, .28)], 12, 'wood', OAK[1], ax=((1, 0, 0), (0, .3, 1), (0, -1, .3)), cap=False) for i, x in enumerate((9.4, 10.2))]
    place(m, 'The Foundling House', 'Services', 'Orphans raised, fed and mostly caught. The turning hatch by the door asks no questions. They hear everything that happens in the ward.', 6.7, 6, tp + 3, (6.7, -1.4, 0))

def m_north():
    # ---------------- laundry beside the stream
    m = house('Laundry', 'N', 62, 8, 9.6, 2, 'b4ad98', 'red', 'u', 1.15, g='brick', gc=H('ac9c8c'), exR=1, jet=0, shut=H('56707a'), sag=.24, moss=.5, gh=3.0, front=lambda m, P, L: (door(m, P, 1.6, 1.0, 2.05, H('56707a')), [window(m, P, a, 1., 1.1, 1.2, 'case', stone=True) for a in (3.8, 6.2)]), chim=[(1.2, 6, .8), (3.2, 6.4, 1.3), (6.8, 6, .6)], miss=.03); sign(m, side(m.r, 'f')[0], 2.9, 3.3, 'tub', '46525a', 'c4c0b0')
    r = m.r; t = (4.2, 3.4, 6.4, 5.6); tz = m.top + .9; [m.stick((x, y, m.top - 1.2), (x, y, tz), .14, .14, 'wood', OAK[1]) for x in t[::2] for y in t[1::2]]; [m.stick((a[0], a[1], m.top - .7 + .3 * k), (b[0], b[1], m.top - .7 + .3 * k), .05, .2, 'wood', mul(R.choice(OAK), U(.7, 1.1))) for k in range(5) for a, b in (((4.2, 3.4), (6.4, 3.4)), ((6.4, 3.4), (6.4, 5.6)), ((6.4, 5.6), (4.2, 5.6)), ((4.2, 5.6), (4.2, 3.4)))]; gable(m, t, tz, .8, 'u', 'shingle', .25, .2, .04, .5, wallc=H('8a7a64'), wkind='wood', win=False)
    for i, z0 in enumerate((3.4, 5.0)): a, b = (8.1, 1.0, z0), (8.1, 9.2, z0); [m.stick((8.0, y, z0), (9.6, y, z0 - .1), .08, .08, 'wood', OAK[1]) for y in (1, 9.2)]; [(m.stick((x, 1, z0 - .02), (x, 9.2, z0 - .05), .03, .03, 'cloth', H('9a8a68')), [drape(m, (x, y, z0 - .03), (x, y + U(.8, 1.3), z0 - .03), U(.8, 1.5), H(R.choice(['c0b8a6', 'b4ac9a', '9aa0a0', 'a89080'])), 2, 3, .06) for y in np.arange(1.3, 8, 1.6)]) for x in (8.8, 9.5)]
    place(m, 'The Suds', 'Services', 'Washing by the basket, back by tomorrow. Whatever they find in the pockets is returned, except the interesting things.', 4, 4, m.top + 1, (1.6, -1.2, 0))
    # ---------------- the watermill
    w, d = 11, 10; m = begin('Watermill', 'N', 45.4, w, d, 0, 1.0); r = (0, 0, w, d); z = 3.6
    for s in 'frbl': stonewall(m, *side(r, s), -2.0 if s == 'l' else -.35, z, H('989082'), 2 if s in 'b' else 0)
    P, L = side(r, 'f'); door(m, P, 7.2, 1.7, 2.3, H('6b4a3c'), stone=True, arch=True); [window(m, P, a, 1.2, .9, 1.1, stone=True) for a in (1.8, 4.2, 9.6)]; j = 0
    for k in range(3): j += .26; z1 = z + 2.45; r = (0, -j, w, d); m.poly([(0, -j, z + .02), (0, .1, z + .02), (w, .1, z + .02), (w, -j, z + .02)], 'wood', H('4a3e30')); [framed(m, *side(r, s), z, z1, mul(H('b3a68a'), U(.94, 1.04)), 0, .7 if s != 'r' else 0, H('6b4a3c') if s == 'f' else None, blank=s == 'r') for s in 'frbl']; z = z1
    top = gable(m, r, z, 1.2, 'v', 'shingle', .3, .4, .42, .8, holes=(((.6, .5, .8),), ()), shed=(None, (.4, .5, 1.1)), miss=.04, wallc=H('b3a68a')); lc = (3.9, -2.3, 7.1, 1.6); [wall(m, *side(lc, s), z + .3, z + 2.6, 'wood', H('8a7a64'), 0, z + 2.6) for s in 'frl']; gable(m, lc, z + 2.6, 1.1, 'v', 'shingle', .2, .2, .04, .7, wallc=H('8a7a64'), wkind='wood', win=False); m.poly([(3.9, -2.3, z + .3), (3.9, 0, z + .3), (7.1, 0, z + .3), (7.1, -2.3, z + .3)], 'wood', H('4a3e30')); m.stick((5.5, -1.6, z + .3), (5.5, -1.6, 3.0), .04, .04, 'cloth', H('9a8a68')); [sack(m, 5.5, -1.6, 2.5), sack(m, 3.6, -.8), sack(m, 3.1, -1.0), sack(m, 3.3, -.8, .5)]
    x, y, hz, rr = -1.45, 5.0, 1.25, 2.55; X = lambda t, q, o: (x + o, y + cos(t) * q, hz + sin(t) * q); wc = H('6a5c48')  # u runs west, so the stream is at negative u
    for o in (-.62, .62):
        for q in (rr, rr * .74): [m.stick(X(2 * pi * i / 20, q, o), X(2 * pi * (i + 1) / 20, q, o), .22, .12, 'wood', mul(wc, U(.8, 1.15)), (1, 0, 0)) for i in range(20)]
        [m.stick(X(pi * i / 4, .1, o), X(pi * i / 4, rr, o), .13, .13, 'wood', wc) for i in range(8)]
    for i in range(20): t = 2 * pi * i / 20 + .1; m.poly([X(t, rr * .72, -.6), X(t, rr * .72, .6), X(t, rr * 1.06, .6), X(t, rr * 1.06, -.6)], 'wood', mul(H('5c5a44') if sin(t) < .2 else wc, U(.75, 1.1)))
    m.stick((x - 1.0, y, hz), (.4, y, hz), .34, .34, 'wood', OAK[1]); m.box((x - 1.35, y - .4, BED), (x - .85, y + .4, hz + .25), 'stone', H('8d8577')); m.stick((x, 1.2, 3.3), (x, y - .7, 3.9), 1.0, .12, 'wood', OAK[2])
    sign(m, side((0, -.26, w, d), 'f')[0], 9.4, 4.0, 'sheaf', fc='b8a468', s=.55); chimney(m, 9.8, 7, z - 1, top - .5); place(m, 'The Crooked Wheel', 'Services', 'Grinds the ward’s flour, day and night. The miller swears the groaning is the axle.', 5.5, 5, top, (7.2, -1.4, 0)); PLACES[-1]['view'] = [234, 30, 40, 4]
    for i, (s, w, n, c, k, g) in enumerate(((34.4, 7, 5, 'a89474', 'red', 'stone'), (27.4, 6.6, 4, '9da08e', 'slate', 'brick'))):
        m = house(f'Wheelside {i + 1}', 'N', s, w, 8.6, n, c, k, 'v', U(1.15, 1.35), g=g, gc=H('a8987c') if g != 'brick' else H('a89888'), jet=.3, shut=R.choice(PAINT), sag=.28, moss=.75, holes=((((.5, .5, .8),), ()), ((), ((.4, .5, .9),)))[i], shed=((None, (.5, .6, .9)), ((.5, .4, .8), None))[i], miss=.045, front=homefront(.25 + .5 * i), wins=.8, fh=2.3, gh=2.6, amt=1.5)
        if not i: place(m, 'Wheelside', 'Lodging', 'Rooms that shake gently with the mill. After a week you cannot sleep anywhere else.', 3.5, 4, m.top, (1.75, -.8, 0))
    # ---------------- tannery
    w, d = 8.4, 9; m = begin('Tannery', 'N', 20.6, w, d, 0, 1.2); r = (0, 0, w, d); z = 3.0; [stonewall(m, *side(r, s), -.35, z, H('8f8676'), 2 if s == 'b' else 0) for s in 'frbl']; P = side(r, 'f')[0]; door(m, P, 2.2, 1.5, 2.2, H('5a4a3a')); [window(m, P, a, 1.1, 1., 1.1, R.choice(['case', 'board']), stone=True) for a in (4.8, 7)]; z1 = z + 2.7
    for s in 'frbl':
        Q, L = side(r, s); m.poly([Q(0, z, -.25), Q(L, z, -.25), Q(L, z1, -.25), Q(0, z1, -.25)], 'dark', (.035, .028, .02)); n = round(L / 2.1); [beam(m, Q, clamp(L * i / n, .1, L - .1), z, clamp(L * i / n, .1, L - .1), z1, .2, .06, OAK[i % 4]) for i in range(n + 1)]; [beam(m, Q, 0, q, L, q, .2, .07, OAK[1]) for q in (z + .1, z1 - .1)]
        [m.stick(Q(.05, z + .3 + .27 * k, .0), Q(L - .05, z + .3 + .27 * k + U(-.02, .02), .0), .05, .2, 'wood', mul(R.choice(OAK), U(.65, 1.05)), (0, 0, 1)) for k in range(9) if R.random() > .08]
    top = gable(m, r, z1, 1.05, 'u', 'brown', .45, .35, .34, .6, holes=((), ((.3, .5, .8),)), shed=((.65, .5, 1.), None), miss=.035, wallc=H('8a7a64'), wkind='wood', win=False); sign(m, side(r, 'f')[0], 3.7, 3.4, 'hide', '4c4238', 'a07c54', .6); chimney(m, 7.6, 6.5, 2.4, top + .6)
    place(m, 'Bark & Brine', 'Services', 'Tannery. Hides in, leather out, and a smell that belongs to the whole street. Buys oak bark, dung, and no excuses.', 4.2, 4, top, (2.2, -1.2, 0))
    # ---------------- the drowned saint, with its leaning tower
    m = begin('Drowned Saint', 'N', 12, 12, 13, 0, .5); c = H('a8a08c'); r = (4.6, .6, 12, 12.6); z = 5.4; [wall(m, *side(r, s), -.4, z, 'stone', c, 0, z, 1.2) for s in 'frbl']; top = gable(m, r, z, 1.35, 'v', 'slate', .15, .15, .34, .7, holes=(((.4, .5, .9),), ()), shed=(None, (.6, .5, 1.)), miss=.03, wallc=c, wkind='stone', win=False)
    def lan(P, a, q, w, h): window(m, P, a, q, w, h, 'case', stone=True); m.poly([P(a + cos(pi * i / 6) * (w / 2 + .08), q + h + .08 + sin(pi * i / 6) * w * .55, .03) for i in range(7)], 'glass', H('5a5040'))
    P = side(r, 'f')[0]; door(m, P, 3.7, 1.5, 2.3, H('56707a'), stone=True, arch=True); lan(P, 3.7, 3.9, 1.5, 2.3); [lan(side(r, s)[0], a, 1.5, .85, 2.2) for s in 'rl' for a in (2.4, 5.6, 8.8)]; [beam(m, side(r, s)[0], 0, 1.02 + .03 * i, 12, 1.02, .1, .03, H('6a6a50'), 'stone', 0) for i, s in enumerate('rl')]
    t = begin('Leaning tower', 'N', 12, 12, 13, 0, .2); g0 = t.xf; t.xf = lambda p: g0((p[0] - .085 * max(p[2], 0), p[1] - .055 * max(p[2], 0), p[2] - .06 * (p[0] - 2.2))); b = (.2, 0, 4.4, 4.2); tz = 13.6
    for s in 'frbl':
        P, L = side(b, s); wall(t, P, L, -.6, tz, 'stone', mul(c, .96), 0, tz, 1.); [beam(t, P, -.05, q, L + .05, q, .26, .12, H('b5ab96'), 'stone', 0) for q in (4.6, 9.4, tz - .1)]; t.poly([P(L / 2 - .65, 10.3, .03), P(L / 2 + .65, 10.3, .03), P(L / 2 + .65, 12.2, .03), P(L / 2, 12.8, .03), P(L / 2 - .65, 12.2, .03)], 'dark', (.03, .026, .022)); [beam(t, P, L / 2 - .65, 10.5 + .4 * i, L / 2 + .65, 10.5 + .4 * i, .2, .1, OAK[i % 4]) for i in range(5) if R.random() > .2]; window(t, P, L / 2, 6.2, .45, 1.2, 'dead', stone=True)
    q = [(b[0] - .3, b[1] - .3, tz), (b[2] + .3, b[1] - .3, tz), (b[2] + .3, b[3] + .3, tz), (b[0] - .3, b[3] + .3, tz)]; ap = (2.3, 2.1, tz + 5.6); [slope(t, q[i], q[(i + 1) % 4], ap, ap, 'copper', .1, .45, miss=.04, holes=((.5, .4, .6),) if i == 1 else ()) for i in range(4)]; t.stick(sub(ap, (0, 0, .3)), add(ap, (.2, 0, 1.7)), .07, .07, 'iron', H('6a5f48')); t.stick(add(ap, (-.4, 0, 1.1)), add(ap, (.6, 0, 1.2)), .07, .07, 'iron', H('6a5f48'))
    [t.stick((x, -3.4, -.1), (x - .4, -.35, 5.4), .28, .28, 'wood', OAK[1]) for x in (1.0, 3.4)]; [t.stick((-2.6, y, -.1), (-.3, y, 6.0), .28, .28, 'wood', OAK[2]) for y in (1., 3.4)]; ivy(t, side(b, 'b')[0], 2, 3, 6)
    place(m, 'The Drowned Saint', 'Services', 'River chapel, and the reason nobody lets rooms next door. The tower leans a little more every spring. Prayers for sailors, swimmers and debtors.', 7.6, 5, top + 1, (8.3, -1.3, 0))

def m_west():
    m = house('Eel pie shop', 'W', 45.8, 6.6, 9, 3, 'a3a78e', 'red', 'v', 1.2, shut=H('4f6068'), front=shopfront('eel', .8, .37, 2.8, 'cloth', 'green'), sag=.24, moss=.6, chim=[(1.0, 5, .9)], miss=.03); sign(m, side(m.r, 'f')[0], 5.2, 3.3, 'eel', '46525a', 'a8a888'); [bench(m, x, -1.5, 0, 1.3) for x in (1.2, 3)]; place(m, 'Slip & Jelly', 'Food and drink', 'Eel pies hot, eel jelly cold, eel tales free. Caught this morning, about forty paces away.', 3.3, 4, m.top)
    m = house('Boatman', 'W', 39.2, 7, 8.6, 2, '8a9490', 'shingle', 'u', 1.2, exR=1, g='stone', gc=H('8f887a'), shut=H('56707a'), front=shopfront('misc', .2, .63, 3.0, 'board'), sag=.34, moss=.85, holes=(((.7, .5, .7),), ()), miss=.04); sign(m, side(m.r, 'f')[0], 1.8, 3.2, 'boat', '4a5a60', 'c0b490'); [m.stick((6.4 + .1 * i, -.35, 0), (6.2 + .12 * i, -.05, 3.2), .06, .06, 'wood', OAK[i % 4]) for i in range(5)]; boat(m, 3.6, -2.2, .1, .28, 3.6, .55, tilt=.35)
    [m.box((x - .1, -2.7, 0), (x + .1, -1.7, .28), 'wood', OAK[1]) for x in (2.6, 4.6)]; place(m, 'Punts & Poles', 'Services', 'Boats for hire by the hour, bait by the cup. Deposit returned if the boat is.', 3.5, 4, m.top)
    m = house('Net maker', 'W', 20.8, 8, 9.6, 3, 'b8a47c', 'brown', 'v', 1.2, exL=1, g='framed', gc=H('a89c80'), shut=H('6a5a3c'), front=lambda m, P, L: (door(m, P, 1.7, 1.3, 2.15), window(m, P, 5.2, .9, 2.2, 1.3)), sag=.26, moss=.6, shed=((.6, .5, .9), None)); sign(m, side(m.r, 'f')[0], 3.2, 3.3, 'knot', '5a4c3a', 'b8a47c')
    P = side(m.r, 'f')[0]; oo = H('8a7a58')  # a net hung to dry
    for i in range(9): m.stick(P(4.0 + .4 * i, 5.0 - .25 * sin(pi * i / 8), .35), P(4.1 + .38 * i, 2.7 - .2 * sin(i), .5), .02, .02, 'cloth', oo)
    for j in range(7): m.stick(P(4.0, 4.9 - .34 * j, .38), P(7.3, 4.9 - .34 * j + U(-.06, .06), .42), .02, .02, 'cloth', oo)
    [m.lathe((x, -.9, 0), [(0, .32), (.12, .36), (.24, .3)], 12, 'cloth', mul(H('a08a5c'), U(.8, 1.1)), cap=False) for x in (3.0, 6.9)]; place(m, 'Knots', 'Shops', 'Rope, nets and rigging, twisted in the long shed behind. Will tie anything to anything.', 4, 4, m.top, (1.7, -1.2, 0))

def clip(L): return [p for p in L if p[1] < 66.95 and p[0] > -7.45]
def m_stream():
    w = Y('Mill stream'); wc = H('454f42')
    for a, b in zip(range(len(STREAM) - 1), range(1, len(STREAM))):
        p, q = bank(2.06), bank(-2.06); f = [p[a], p[b], q[b], q[a]]; up = a < 34; z = WATER + (.32 if up else 0)
        def cut(v, o): return (min(max(v[0], -7.42), 200), min(v[1], 66.92))
        f = [cut(v, 0) for v in f]; n = 4; [w.q([w.p((*lerp((*f[0], 0), (*f[3], 0), s)[:2], z), (0, 0), mul(wc, .8 + .4 * nz(a * .6, k))), w.p((*lerp((*f[1], 0), (*f[2], 0), s)[:2], z), (0, 0), mul(wc, .8 + .4 * nz(b * .6, k))), w.p((*lerp((*f[1], 0), (*f[2], 0), s1)[:2], z), (0, 0), mul(wc, .8 + .4 * nz(b * .6, k + 1))), w.p((*lerp((*f[0], 0), (*f[3], 0), s1)[:2], z), (0, 0), mul(wc, .8 + .4 * nz(a * .6, k + 1)))][::-1], 'water') for k, (s, s1) in enumerate(((0, .25), (.25, .5), (.5, .75), (.75, 1)))]
    for e in (0, -1):  # where the model is cut, the water shows its side
        p, q = [min((v for v in bank(o)), key=lambda v: abs(v[1] - 66.9) if e == 0 else abs(v[0] + 7.4)) for o in (2.06, -2.06)]; z = WATER + (.32 if e == 0 else 0); fix = (lambda v: (v[0], 66.96)) if e == 0 else (lambda v: (-7.46, v[1])); [w.q([w.p((*fix(p), BED - .1), (0, 0), mul(wc, .6)), w.p((*fix(q), BED - .1), (0, 0), mul(wc, .6)), w.p((*fix(q), z), (0, 0), wc), w.p((*fix(p), z), (0, 0), wc)][::k], 'dark') for k in (1, -1)]
    p, q = bank(2.06)[34], bank(-2.06)[34]; w.stick((*p, WATER + .18), (*q, WATER + .18), .3, .5, 'wood', OAK[1]); [w.stick((*lerp((*p, 0), (*q, 0), (i + .5) / 9)[:2], BED), (*lerp((*p, 0), (*q, 0), (i + .5) / 9)[:2], WATER + .55), .12, .12, 'wood', OAK[i % 4]) for i in range(9)]; d = (STREAM[36][0] - STREAM[34][0], STREAM[36][1] - STREAM[34][1]); [w.q([w.p((*lerp((*p, 0), (*q, 0), s)[:2], WATER + .3), (0, 0), H('8f978c')), w.p((*lerp((*p, 0), (*q, 0), s + .1)[:2], WATER + .3), (0, 0), H('a0a89c')), w.p((lerp((*p, 0), (*q, 0), s + .1)[0] + d[0] * .4, lerp((*p, 0), (*q, 0), s + .1)[1] + d[1] * .4, WATER + .02), (0, 0), H('8a9288')), w.p((lerp((*p, 0), (*q, 0), s)[0] + d[0] * .4, lerp((*p, 0), (*q, 0), s)[1] + d[1] * .4, WATER + .02), (0, 0), H('9aa296'))], 'water') for s in np.arange(0, .95, .1)]
    s = Y('Stream walls'); c = H('8f8778')
    for sg in (1, -1):
        L = clip(bank(sg * 2.0)); acc = 0
        P = [(*p, 0) for p in L]
        for a, b in zip(P, P[1:]):
            l = hypot(b[0] - a[0], b[1] - a[1]); f = lambda p, z, e: s.p((p[0], p[1], z), ((acc + e) / 2.5, z / 2.5), mix(mul(c, .7 + .5 * nz(p[0] * 1.5, p[1] * 1.5, z * 2)), H('4c5238'), clamp((-.45 - z) * 1.2)))
            for z0, z1 in ((BED - .1, -.9), (-.9, -.4), (-.4, .1)): k = [f(a, z0, 0), f(b, z0, l), f(b, z1, l), f(a, z1, 0)]; s.q(k if sg < 0 else k[::-1], 'stone')
            acc += l
        A, B, L0 = clip(bank(sg * 1.92)), clip(bank(sg * 2.42)), clip(STREAM); n = min(len(A), len(B)); i = 0
        while i < n - 2:
            if R.random() > .06: j = i + 1; s.q([s.p((*A[i], .13), (0, 0), mul(c, 1.05)), s.p((*A[j], .13 + U(-.02, .02)), (.4, 0), mul(c, 1.)), s.p((*B[j], .12), (.4, .2), mul(c, .95)), s.p((*B[i], .12), (0, .2), c)][::-sg], 'stone'); s.q([s.p((*A[i], .13), (0, 0), mul(c, .8)), s.p((*A[j], .13), (.4, 0), mul(c, .8)), s.p((*A[j], -.05), (.4, .1), mul(c, .6)), s.p((*A[i], -.05), (0, .1), mul(c, .6))][::sg], 'stone')
            i += 1
    b = begin('Packhorse bridge', 'R', (49.35, 63.5, 0.), 0, 0, 0, 0); bridge(b, w=6.2, sag=((1.4, 1),)); place(b, 'Packhorse Bridge', 'Streets and landmarks', 'Carries the north street over the race. Low walls, so the packs clear them. So do the drunks.', 0, 0, 3.2, (0, 3, 0)); PLACES[-1].update(view=[196, 30, 34, 1], inner=False)
    b = begin('West bridge', 'R', (-3.7, 24.8, pi / 2), 0, 0, 0, 0); bridge(b, w=6.4, rise=.6, sag=((-1.2, -1), (-.6, -1)))
    f = begin('Penny bridge', 'R', (32.4, 39.5, pi / 2 + .22), 0, 0, 0, 0); bridge(f, 2.3, 2.4, .85, 4.2, H('a39b8c')); place(f, 'The Penny Bridge', 'Streets and landmarks', 'Drop a penny upstream, make a wish, and look away. The children waiting downstream need the money.', 0, 0, 3.0, (-5, 0, 0)); PLACES[-1].update(view=[24, 38, 26, .5])
    b = Y('Boats'); [boat(b, *q) for q in ((5.4, 26.2, .32, WATER - .12), (12.0, 27.6, .5, WATER - .12, 3.8), (25.4, 36.4, .4, WATER - .12, 4.8))]; [b.stick((x, y, BED), (x, y, .7), .16, .16, 'wood', OAK[1]) for x, y in ((3.4, 27.2), (8.8, 28.4), (14.0, 31.4), (24, 38.5))]; b.box((3.0, 28.2, -.1), (9.4, 29.6, .16), 'wood', OAK[2]); [b.stick((3.0, 28.3 + .24 * i, .2), (9.4, 28.3 + .24 * i, .2), .22, .05, 'wood', mul(R.choice(OAK), U(.75, 1.1))) for i in range(6)]
    [goose(b, x, y, a, c_, .8, WATER - .22) for x, y, a, c_ in ((17.6, 31.6, .8, '7a6a50'), (18.6, 32.6, 1.2, 'b8b0a0'), (19.2, 32.0, .4, '7a6a50'), (38.2, 41.6, 3.4, 'c9c4b6'), (39.6, 42, 3.1, 'c9c4b6'))]

def m_inside():
    # ---------------- the ropewalk
    m = Y('Ropewalk'); x0, x1, y0, y1 = 13., 45., 14.6, 18.0; m.fr = lambda q: q
    for x in np.linspace(x0, x1, 11): [m.stick((x, y, -.2), (x + U(-.06, .06), y, 2.5), .2, .2, 'wood', R.choice(OAK)) for y in (y0, y1)]; m.stick((x, y0, 2.45), (x, y1, 2.45), .16, .2, 'wood', R.choice(OAK)); m.stick((x, y0 + .9, .95), (x, y1 - .9, .95), .08, .1, 'wood', OAK[3]); [m.stick((x, y, 0), (x, y, 1.0), .09, .09, 'wood', OAK[3]) for y in (y0 + .9, y1 - .9)]
    [wall(m, lambda a, z, o=0., A=a0: (A + a, y0 - o, z), 3.2, -.2, 1.3, 'wood', mul(R.choice(OAK), .9), 0, None) for a0 in (13, 19.4, 25.8, 35.4)]; [m.stick((x0 + .4, y0 + 1.1 + .24 * k, 1.05), (x1 - .4, y0 + 1.1 + .24 * k, 1.03), .05, .05, 'cloth', mul(H('b09a6a'), U(.8, 1.1))) for k in range(6)]
    gable(m, (x0, y0, x1, y1), 2.6, .85, 'u', 'shingle', .45, .3, .3, .75, holes=(((.3, .5, .7), (.72, .4, .6)), ((.55, .5, .8),)), shed=((.5, .5, 1.), None), miss=.045, wallc=H('8a7a64'), wkind='wood', win=False); wheel(m, (x1 + .5, 16.3, 1.0), ((0, 1, 0), (0, 0, 1), (1, 0, 0)), .85); [m.stick((x1 + .5, 16.3 + q, 0), (x1 + .5, 16.3, 1.05), .1, .1, 'wood', OAK[1]) for q in (-.6, .6)]; [m.lathe((46.6 + .7 * i, 14.8 + .5 * (i % 2), 0), [(0, .36), (.1, .42), (.32, .42), (.4, .3)], 12, 'cloth', mul(H('a08a5c'), U(.8, 1.1)), cap=False) for i in range(3)]
    place(m, 'The Ropewalk', 'Streets and landmarks', 'A hundred feet of shed with one job. Walk backwards from the wheel, and do not let go.', 29, 16.3, 5.0, (29, 21, 0)); PLACES[-1]['view'] = [14, 77, 48, 1]
    # ---------------- tan pits and hides
    p = Y('Tan pits')
    for i in range(4):
        for j in range(2): x, y = 12.4 + 2.3 * i, 42.2 + 2.6 * j; [p.stick(a, b, .22, .3, 'wood', mul(R.choice(OAK), .8)) for a, b in (((x, y, .08), (x + 1.8, y, .08)), ((x + 1.8, y, .08), (x + 1.8, y + 2, .08)), ((x + 1.8, y + 2, .08), (x, y + 2, .08)), ((x, y + 2, .08), (x, y, .08)))]; p.poly([(x, y, .1), (x + 1.8, y, .1), (x + 1.8, y + 2, .1), (x, y + 2, .1)], 'water', mul(H(R.choice(['4a3020', '5a3c26', '6a5a3c', '3a2c22'])), U(.6, 1.)))
    for i, (x, y) in enumerate(((23.0, 41.6), (24.6, 42.8), (23.4, 44.6), (25.4, 45.6), (22.6, 47.2))):
        a = U(-.3, .3); ca, sa = cos(a), sin(a); P = lambda u, z, o=0.: (x + ca * u, y + sa * u + .25 * z * .4 + o, z); [p.stick(P(q, 0), P(q, 2.1), .08, .08, 'wood', OAK[1]) for q in (-.75, .75)]; [p.stick(P(-.8, q), P(.8, q), .07, .07, 'wood', OAK[2]) for q in (.35, 2.0)]; c = mul(H(R.choice(['a08058', '8a6a48', 'b09870'])), U(.85, 1.1)); p.poly([P(u * .8, 1.15 + v * .95, -.03) for u, v in EMB['hide'][0]], 'cloth', c)
    heap(p, 21.2, 40.4, 1.3, 1.0, .8, 'ground', H('5a3a24')); barrel(p, 11.4, 41.2); barrel(p, 11.3, 42.1); [p.stick((11.6, 47.2 + .2 * i, .1 + .02 * i), (13.4, 47.3 + .2 * i, .12), .2, .06, 'wood', R.choice(OAK)) for i in range(5)]
    # ---------------- the long drop, a privy on stilts over the water
    m = begin('Long drop', 'R', (17.0, 29.0, .62), 0, 0, 0, 1.); r = (-2.9, -1.0, 2.9, 1.3); [m.stick((x, y, BED - .1), (x, y, .5), .22, .22, 'wood', OAK[1]) for x in (-2.7, -.9, .9, 2.7) for y in (-.8, 1.1)]; m.box((-3, -1.9, .35), (3, 1.3, .5), 'wood', OAK[2]); [wall(m, *side(r, s), .45, 2.6, 'wood', H('8a7a64'), .4, 2.6) for s in 'frbl']; [door(m, side(r, 'f')[0], .75 + 1.45 * i, .78, 1.65, R.choice(PAINT), base=.52, step=False) for i in range(4)]; slope(m, (-3.2, -1.4, 2.5), (3.2, -1.4, 2.5), (3.2, 1.6, 3.2), (-3.2, 1.6, 3.2), 'shingle', .12, .8, miss=.05, holes=((.7, .5, .4),)); [m.stick((-3.1 + .1 * i, -1.9, .5), (-3.1 + .1 * i, -1.9, 1.4), .08, .08, 'wood', OAK[1]) for i in (0, 61)]; m.stick((-3.1, -1.9, 1.4), (3.0, -1.9, 1.38), .08, .08, 'wood', OAK[1])
    place(m, 'The Long Drop', 'Services', 'Public privy, four doors, one hinge. A farthing a visit. Do not take a boat underneath it.', 0, 0, 3.8, (0, -3.5, 0)); PLACES[-1]['view'] = [14, 34, 24, 1]
    # ---------------- cottages along the bank
    cs = ['b8a684', 'a0a48c', 'b08c6c']; o = (54.2, 40.8, pi + .47)
    for i in range(3):
        a = o[2]; m = house(f'Duckboard Row {i + 1}', 'R', (o[0] + cos(a) * 5.4 * i, o[1] + sin(a) * 5.4 * i, a), 5.4, 7, 2, cs[i], ['thatch', 'red', 'shingle'][i], 'u', 1.15, g=['stone', 'framed', 'brick'][i], gc=[None, H('a89c80'), H('ac9c8c')][i], jet=.0, exL=i == 0, exR=i == 2, shut=PAINT[i + 2], sag=U(.2, .32), moss=.7, miss=.035, front=homefront(.26), chim=[(4.6, 4.2, .3)], fh=2.2, gh=2.5, amt=1.3)
        if i == 1: place(m, 'Duckboard Row', 'Lodging', 'Three cottages and a plank path, a hand’s width above the water most of the year. Boots outside, please.', 2.7, 4, m.top, (1.4, -1, 0)); PLACES[-1]['inner'] = True
    [Mesh.all[-1].stick((.2 + .9 * i, -1.5, .1), (.95 + .9 * i, -1.5 + U(-.08, .08), .12), .9, .06, 'wood', mul(R.choice(OAK), U(.7, 1.1))) for i in range(-12, 6)]
    # ---------------- willows, gardens, washing, stores
    t = Y('Willows'); willow(t, 22.0, 30.6, 8.4, 3.5); willow(t, 39.4, 35.0, 7.6, 3.1); willow(t, 28.8, 43.8, 6.4, 2.6, dens=.8); tree(t, 56.4, 24.6, 5.0, 2.4, AUT, .2, .8); tree(t, 11.8, 21.6, 4.4, 2.0)
    g = Y('Millrace gardens'); fence(g, [(46.4, 20.2), (54.2, 20.2), (54.6, 28.6), (47.0, 27.6)], gap=.1); fence(g, [(14, 22.2), (14, 26.0), (26, 26.4)], gap=.15); fence(g, [(48.8, 12.2), (48.8, 17.4)], gap=.1); V = [H('6b7343'), H('59653a'), H('7d7f4a'), H('6a5a3a')]
    for xa, xb, ys, s in ((46.9, 53.8, np.arange(20.9, 27, .9), .46), (15, 25.4, np.arange(22.2, 25.6, .9), .42)):
        for yy in ys: [tuft(g, xx + U(-.1, .1), yy + U(-.08, .08), s, V) for xx in np.arange(xa, xb, .31) if R.random() > .27]
    l = Y('Millrace washing')
    for xa, ya, xb, yb, h in ((55.5, 46, 60.6, 40.4, 5.0), (55.0, 48.6, 61.6, 47.8, 5.2), (41, 28.4, 45.6, 21.6, 4.4), (10.4, 38.6, 15.4, 48.6, 5.0), (50.0, 12.6, 57.8, 14.4, 5.4)):
        q = [(xa + (xb - xa) * k / 14, ya + (yb - ya) * k / 14, h - .7 * sin(pi * k / 14)) for k in range(15)]
        for a, b in zip(q, q[1:]): l.stick(a, b, .03, .03, 'cloth', H('9a8a68')); (R.random() < .6) and drape(l, a, lerp(a, b, .85), U(.6, 1.2), H(R.choice(['b0a692', '8a7466', '77808a', 'a39a80', 'b8b0a0'])), 2, 3, .08)
    s = Y('Millrace sheds')
    for x, y in ((34.8, 45.6), (57.8, 18.6), (59.4, 31.2)): rr = (x, y, x + 1.9, y + 1.6); [wall(s, *side(rr, k), -.2, 2.0, 'wood', mul(R.choice(OAK), .9), 0, 2.1) for k in 'frbl']; door(s, side(rr, 'f')[0], .8, .75, 1.6, OAK[3], step=False); slope(s, (x - .15, y - .3, 1.95), (x + 2.05, y - .3, 1.95), (x + 2.05, y + 1.8, 2.5), (x - .15, y + 1.8, 2.5), 'shingle', .06, .8, miss=.05)
    [barrel(s, *q) for q in ((41.4, 47.6), (42.1, 47.9), (58.0, 34.6), (12.0, 19.4), (12.6, 19.9), (56.4, 12.6))]; [crate(s, *q) for q in ((40.2, 48.2), (57.2, 16.4), (11.6, 38.4), (30.4, 47.6))]; [sack(s, 39.2 + U(0, 1), 47.4 + U(0, .6)) for _ in range(5)]; heap(s, 58.4, 28.4, 1.3, 1.0, .7, 'ground', H('4f3f2e')); [bench(s, *q) for q in ((30.0, 34.6, .2), (36.6, 36.0, .5))]; cart(s, 57.2, 22.2, 1.5, None, True)
    [goose(s, U(28, 34), U(29, 34), U(0, 6), R.choice(['c9c4b6', 'a89c86']), .75) for _ in range(7)]
    n = Y('Eel traps'); [n.lathe((x, y, .18), [(0, .16), (.5, .2), (.95, .1)], 8, 'thatch', H('8a7448'), ax=((0, 0, 1), (-sin(a), cos(a), 0), (cos(a), sin(a), 0))) for x, y, a in ((10.4, 30.6, .3), (10.6, 31.2, .5), (11.2, 30.4, 1.9), (4.4, 29.0, .2))]

def m_streets():
    # ---------------- goose fair, where the south street opens out
    m = Y('Goose fair'); c = H('8a7656')
    def hurdle(a, b): m.stick((*a, -.1), (*a, 1.05), .08, .08, 'wood', OAK[1]); [m.stick((*a, z), (*b, z + U(-.04, .04)), .04, .1, 'wood', mul(R.choice(OAK), U(.75, 1.1))) for z in (.25, .5, .75, .98)]; m.lq([m.lp((*a, .1)), m.lp((*b, .1)), m.lp((*b, 1.)), m.lp((*a, 1.))], 'wood') if 0 else None
    X, Yy = [5.2 + 3.1 * i for i in range(8)], (-7.4, -4.6)
    for i, x in enumerate(X): hurdle((x, Yy[0]), (x, Yy[1])); (i < 7) and [hurdle((x, y), (X[i + 1], y)) for y in Yy if not (y == Yy[1] and i in (3,))]
    for i in range(7):
        if i in (0, 1, 4): [goose(m, X[i] + U(.4, 2.7), U(-7.0, -5.0), U(0, 6), R.choice(['c9c4b6', 'c9c4b6', 'a89c86', '8a8274']), .85) for _ in range(9)]
        elif i in (2, 6): [pig(m, X[i] + U(.7, 2.4), U(-6.8, -5.2), U(0, 6), U(.42, .62)) for _ in range(4)]
        elif i == 5: [critter(m, X[i] + U(.6, 2.5), U(-6.8, -5.2), 0, .5, mul(H('b8ae98'), U(.8, 1.05)), U(0, 6)) for _ in range(5)]
        heap(m, X[i] + 1.5, -6.9, .9, .4, .18, 'thatch', H('a8956a'))
    q = (29.2, -6.2); m.box((q[0] - 1.1, q[1] - .8, -.1), (q[0] + 1.1, q[1] + .8, .7), 'wood', H('7a6a55')); m.stick((q[0] - .9, q[1] + .5, .7), (q[0] - .9, q[1] + .5, 3.6), .12, .12, 'wood', OAK[1]); flag(m, (q[0] - .9, q[1] + .5, 3.4), 1.5, '8f7a3c', .45, False); m.box((q[0] + .1, q[1] - .5, .7), (q[0] + .7, q[1] - .1, 1.7), 'wood', H('6a5a46')); cart(m, 33.6, -5.6, .3, 'hay'); cart(m, .6, -5.4, 1.2, None)
    place(m, 'The Goose Fair', 'Streets and landmarks', 'Livestock pens where the street widens. Geese on market days, pigs on the others, and an auctioneer nobody has ever understood.', 16, -6, 2.4, (16, -9.6, 0)); PLACES[-1]['view'] = [8, 32, 34, .5]
    s = Y('Millrace clutter')
    for x, y, q in ((14.0, -.8, 'b'), (20.6, -.9, 'c'), (26.8, -.8, 'b'), (40.8, -.7, 'c'), (46.6, -.9, 's'), (53.6, -.8, 'b'), (59.8, -.9, 'b'), (75.0, 12.4, 'b'), (75, 33.2, 's'), (74.9, 39.6, 'c'), (74.8, 46.4, 'b'), (62.4, 60.9, 'b'), (53.4, 60.6, 'c'), (34.2, 60.9, 'b'), (27.2, 60.9, 'c'), (20.9, 60.8, 'b'), (12.4, 60.9, 's'), (-.9, 45.6, 'b'), (-.9, 39.4, 'c'), (-.9, 32.0, 'b'), (-.8, 21.2, 'b'), (-.8, 12.4, 'c')): {'b': lambda: barrel(s, x, y), 'c': lambda: crate(s, x, y), 's': lambda: sack(s, x, y)}[q]()
    cart(s, 58.4, 63.4, .1, 'sacks'); cart(s, -4.2, 15.6, 1.5, 'hay'); cart(s, 36, 63.8, 3.0, None); [heap(s, x, y, r, r * .8, r * .4, 'ground', H(c_)) for x, y, r, c_ in ((24, 61.2, 1.0, '51432f'), (-1.2, 10.4, .9, '4a3d2a'), (9.8, 50.8, .8, '453a2d'))]; [rubble(s, x, y, 1.1, .8, 22, H('8a8072')) for x, y in ((-1.6, 53.6), (3.0, 61.6), (-1.4, 8))]
    [mstall(s, x, -4.2 + U(-.3, .3), cc, g, b) for x, cc, g, b in ((46, 'ochre', 'toys', 0), (52.4, 'green', 'veg', 0))]
    for x, y in ((3, -2.6), (38, -2.6), (76.6, 26), (76.4, 48), (24, 62.8), (-2.4, 41)): s.lathe((x, y, -.2), [(0, .13), (.9, .11), (1.0, .02)], 7, 'stone', H('8d8677'))
    [s.stick((xx, 60.7, .05), (xx + U(.9, 1.3), 60.7 + U(-.08, .08), .06), .75, .05, 'wood', mul(R.choice(OAK), U(.7, 1))) for xx in np.arange(22, 33, 1.2)]
    w = Y('Millrace weeds'); dry = lambda x, y: stream_d(x, y) > 2.6
    for _ in range(620):
        e = R.random(); t = U(0, 74); q = U(.05, .5); x, y = (t, -q) if e < .22 else (t, 60 + q) if e < .42 else (-q, t * .8) if e < .6 else (74 + q, t * .8) if e < .78 else (U(12, 46), U(13.6, 14.4)); dry(x, y) and tuft(w, x, y, U(.12, .3))
    for _ in range(1500):
        p = R.choice(STREAM[8:-8]); x, y = p[0] + U(-4.4, 4.4), p[1] + U(-4.4, 4.4); (2.5 < stream_d(x, y) < 5 and 9.6 < x < 54 and y < 49) and tuft(w, x, y, U(.12, .36))
    for _ in range(420): x, y = U(26, 56), U(20, 36); dry(x, y) and tuft(w, x, y, U(.1, .26))
    p = Y('Millrace puddles')
    for x, y, r in ((8, -2.6, 1.1), (36, -3, .9), (61, -2.6, 1.0), (30, 63.2, 1.2), (66, 63.4, 1.0), (-3.6, 36, 1.0), (-3.8, 50, .9), (77, 20, 1.0), (76.8, 42, .8), (40, 21.6, .9), (14.4, 39.6, .8)): n = 18; ph = U(0, 6); p.q([p.p((x + cos(2 * pi * i / n) * r * (1.1 + .25 * sin(4 * pi * i / n + ph)), y + sin(2 * pi * i / n) * r * (.6 + .12 * sin(6 * pi * i / n + ph)), gz(x, y) + .035), (0, 0), H('4e493d')) for i in range(n)], 'water')

def m_ground():
    def height(X, Yw):
        x, y = X + 8, Yw - 73.6
        for _ in range(12): a, b = plan.mill_xy(x, y, math); x += X - a; y += Yw - b
        return plan.gn(X, Yw) + (BED if stream_d(x, y) < 2.12 else 0)
    lines = [[plan.mill_xy(*q, math) for q in L] for L in (clip(bank(o))[1:-1] for o in (2.05, 2.2, -2.05, -2.2))]
    plan.region_mesh('Ground of Millrace', 'mill', 'ground3', 'Grounds', .75, height, lines); plan.skirt('Ground edge of Millrace', 'mill', 'Grounds', height, 2.6)

def disc(m, x, y, z, r, n, c, rot=0., mat='stone'): m.poly([(x + cos(rot + 2 * pi * i / n) * r, y + sin(rot + 2 * pi * i / n) * r, z) for i in range(n)], mat, c)  # flat top for a round step
def m_corner():  # Wide Corner: the waymark everybody steers by, where the west street runs into the south one. Built last, so nothing before it changes
    m = Y('Wide Corner'); x, y = -2.3, -7.3; c = H('a39b8a'); T = (H('c4b898'), H('b4a684'), H('cabd9c'), H('ab9d7e'))
    for k, (r, z0, z1) in enumerate(((1.75, -.2, .2), (1.3, .2, .42), (.88, .42, .64))): m.lathe((x, y, z0), [(0, r), (z1 - z0 - .05, r * .99), (z1 - z0, r * .95)], 9, 'stone', mul(c, (.82, .92, 1.)[k]), rot=.3 * k, cap=False); disc(m, x, y, z1, r * .95, 9, mul(c, (.82, .92, 1.)[k]), .3 * k)
    ax = ((1, 0, -.035), (0, 1, .03), (.035, -.03, 1)); m.lathe((x, y, .6), [(0, .5), (.25, .48), (.32, .36), (2.5, .29), (2.56, .4), (2.72, .4), (2.76, .3)], 8, 'stone', c, ax=ax, wob=.015); o = (x + .1, y - .085, 3.34)
    m.lathe(o, [(0, .3), (.05, .1), (.5, .08)], 8, 'iron', H('4a4540'), ax=ax); m.lathe(add(o, (0, 0, .46)), [(0, .1), (.04, .17), (.42, .2)], 6, 'glow', H('d8a858')); m.lathe(add(o, (0, 0, .88)), [(0, .28), (.24, .05), (.4, .02)], 6, 'iron', H('4a4540')); [m.stick(add(o, (cos(a) * .17, sin(a) * .17, .48)), add(o, (cos(a) * .2, sin(a) * .2, .9)), .03, .03, 'iron', H('3a3531')) for a in np.arange(0, 6.2, pi / 3)]
    for k, (a, z, L) in enumerate(((.02, 2.75, 1.75), (pi / 2 + .12, 2.42, 1.6), (-pi / 2 - .2, 2.62, 1.45), (.34, 2.3, 1.35), (pi + .1, 2.2, .75))):  # finger boards; one has snapped
        P = lambda s, q, w=0.: (x + .08 + cos(a) * s - sin(a) * w, y - .07 + sin(a) * s + cos(a) * w, q); d = U(-.07, .05); [m.stick(P(.2, z + q), P(L, z + q + d), .05, .15, 'wood', mul(T[k % 4], U(.9, 1.1))) for q in (-.075, .075)]
        (k < 4) and m.poly([P(L, z - .15 + d, .025), P(L + .27, z + d, .025), P(L, z + .15 + d, .025), P(L, z + .15 + d, -.025), P(L + .27, z + d, -.025), P(L, z - .15 + d, -.025)], 'wood', T[k % 4]); [m.stick(P(.4 + .2 * i, z - .05, -.035), P(.52 + .2 * i, z - .05 + d * .3, -.035), .02, .1, 'wood', H('3a3028')) for i in range(int((L - .5) / .2))]
    [rock(m, (x + cos(a) * 2.1, y + sin(a) * 2.1, .1), U(.35, .5), mul(c, U(.8, 1.05)), flat=.8) for a in (.9, 2.3, 4.0)]; bench(m, x - 1.5, y + 1.7, .75, 1.7); [tuft(m, x + cos(a) * 1.82, y + sin(a) * 1.82, U(.15, .32)) for a in np.arange(0, 6.2, .32)]
    place(m, 'Wide Corner', 'Streets and landmarks', 'Two streets meet here and both forget to be narrow. Half the directions in the city start from this post: “go to Wide Corner, then ask again.”', x, y, 4.7, (x, y - 3, 0)); PLACES[-1].update(view=[24, 24, 27, 2], mark=True)
