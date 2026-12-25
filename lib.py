# Mesh building blocks for the city map: walls, beams, roofs, props. Units are metres.
import bpy, math, random
from math import sin, cos, pi, hypot, ceil, floor, sqrt, atan2, exp
import numpy as np
R = random.Random(41)
U = R.uniform
MATS = ['plaster', 'stone', 'brick', 'wood', 'tile', 'thatch', 'leaf', 'cloth', 'iron', 'glass', 'dark', 'glow', 'ground', 'water', 'ground2', 'ground3', 'ground4', 'ground5', 'roof', 'ground6', 'ground7', 'ground8', 'ground9', 'ground10', 'ground11', 'ground12', 'ground13', 'ground14', 'ground15', 'ground16', 'ground17', 'ground18', 'ground19']
SCALE = dict(plaster=3, stone=2.5, brick=1.2, wood=1, tile=1, thatch=1.5, leaf=1, cloth=1, iron=1, glass=1, dark=1, glow=1, ground=1, water=1, ground2=1, ground3=1, ground4=1, ground5=1, roof=1, ground6=1, ground7=1, ground8=1, ground9=1, ground10=1, ground11=1, ground12=1, ground13=1, ground14=1, ground15=1, ground16=1, ground17=1, ground18=1, ground19=1)

def H(h):
    return tuple(((v / 12.92) if v <= .04045 else ((v + .055) / 1.055) ** 2.4) for v in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)))
mul = lambda c, k: (c[0] * k, c[1] * k, c[2] * k)
mix = lambda a, b, t: tuple(x + (y - x) * t for x, y in zip(a, b))
clamp = lambda x, a=0., b=1.: a if x < a else b if x > b else x
def nz(x, y, z=0.):  # smooth cheap noise, 0..1
    return .5 + (sin(x * 1.3 + 2 * sin(y * .9 + z)) + sin(y * 1.7 + 2 * sin(z * 1.1 + x * .7) + 1) + sin(z * 1.5 + 2 * sin(x * 1.2 + y * .4) + 2)) / 6
add = lambda a, b: (a[0] + b[0], a[1] + b[1], a[2] + b[2])
sub = lambda a, b: (a[0] - b[0], a[1] - b[1], a[2] - b[2])
sc = lambda a, k: (a[0] * k, a[1] * k, a[2] * k)
crs = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def nrm(a): l = sqrt(a[0] ** 2 + a[1] ** 2 + a[2] ** 2) or 1; return sc(a, 1 / l)
lerp = lambda a, b, t: add(a, sc(sub(b, a), t))

# the first two blocks are gently bent so that no street or wall is truly straight. Newer blocks bring their own bend: see plan.py
def warp0(p):
    x, y, z = p
    return (x + 1.5 * sin(y * .062 + .5) + .5 * sin(y * .17 + x * .05), y + 1.7 * sin(x * .05 + .8) + .45 * sin(x * .16 + y * .06 + 2), z)
def gz0(x, y):  # ground height
    return .10 * (nz(x * .35, y * .35, 3) - .5) + .05 * (nz(x * 1.3, y * 1.3, 9) - .5) - .10 * exp(-((y - 63.6) / .5) ** 2) - .07 * exp(-((y + 5) / .5) ** 2)

WARP, GZ = [warp0], [gz0]  # what the block being built uses
warp = lambda p: WARP[0](p)
gz = lambda x, y: GZ[0](x, y)

class Mesh:
    """Every mesh is made twice in one go: the full model, and a light one (l...) for the browser's first view.
    Faces are copied to the light one unless they come from a part that has its own simple version, see `light` below."""
    all = []
    def __init__(s, name, xf=None, coll='Buildings'):
        s.name, s.coll, s.v, s.uv, s.c, s.f, s.m = name, coll, [], [], [], [], []; s.xf = xf or (lambda p: p); s.w = WARP[0]; s.hush = 0; s.lv, s.luv, s.lc, s.lf, s.lm, s.li = [], [], [], [], [], {}; Mesh.all.append(s)
    def p(s, p, uv=(0, 0), c=(1, 1, 1)):
        s.v.append(s.w(s.xf(p))); s.uv.append(uv); s.c.append(c); return len(s.v) - 1
    def q(s, f, mat):
        s.f.append(f); s.m.append(MATS.index(mat))
        if not s.hush and s.area(f) > .03: s.lq([s.cp(i) for i in f], mat)
    def area(s, f):
        x = y = z = 0.; o = s.v[f[0]]
        for i, j in zip(f[1:], f[2:]): a, b = sub(s.v[i], o), sub(s.v[j], o); n = crs(a, b); x += n[0]; y += n[1]; z += n[2]
        return .5 * sqrt(x * x + y * y + z * z)
    def cp(s, i):  # reuse a full vertex in the light mesh
        if i not in s.li: s.li[i] = s.lw(s.v[i], s.uv[i], s.c[i])
        return s.li[i]
    def lw(s, p, uv, c): s.lv.append(p); s.luv.append(uv); s.lc.append(c); return len(s.lv) - 1
    def lp(s, p, uv=(0, 0), c=(1, 1, 1)): return s.lw(s.w(s.xf(p)), uv, c)
    def lq(s, f, mat): s.lf.append(f); s.lm.append(MATS.index(mat))
    def poly(s, pts, mat, c, k=None):
        k = k or SCALE[mat]; s.q([s.p(p, (p[0] / k, (p[1] + p[2]) / k), c) for p in pts], mat)
    # a straight-sided stick between two points
    def stick(s, a, b, w, h, mat='wood', c=(1, 1, 1), up=(0, 0, 1), taper=1.):
        d = nrm(sub(b, a)); e = crs(d, up)
        if abs(d[2]) > .95 and up == (0, 0, 1): e = (1, 0, 0)
        e = nrm(e); n = crs(e, d); L = sqrt(sum(t * t for t in sub(b, a))); o = U(0, 5); i = []
        for q, v, k in ((a, 0, 1), (b, L, taper)):
            for m, (x, y) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))): i.append(s.p(add(q, add(sc(e, x * w * k / 2), sc(n, y * h * k / 2))), (o + m * .17, o + v), c))
        for k in range(4): s.q([i[k], i[4 + k], i[4 + (k + 1) % 4], i[(k + 1) % 4]], mat)
        s.q([i[0], i[1], i[2], i[3]], mat); s.q([i[7], i[6], i[5], i[4]], mat)
    # turned or square solid. prof = [(height, radius)...]
    def lathe(s, o, prof, n, mat, c, rot=0., ax=None, cap=True, wob=0., kk=1., col=None):
        ex, ey, ez = ax or ((1, 0, 0), (0, 1, 0), (0, 0, 1)); k = SCALE[mat] * kk; rm = max(r for _, r in prof); L = 0; rows = []; off = U(0, 4); ph = U(0, 9)
        for j, (h, r) in enumerate(prof):
            if j: L += hypot(h - prof[j - 1][0], r - prof[j - 1][1])
            row = []
            for i in range(n + 1):
                t = rot + 2 * pi * (i % n) / n; rr = r * (1 + wob * sin(3 * t + ph + h)); q = add(o, add(add(sc(ex, cos(t) * rr), sc(ey, sin(t) * rr)), sc(ez, h)))
                row.append(s.p(q, (off + i / n * 2 * pi * rm / k, L / k), col(h, t) if col else mul(c, .88 + .24 * nz(q[0] * 3, q[1] * 3, q[2] * 2))))
            rows.append(row)
        for a, b in zip(rows, rows[1:]):
            for i in range(n): s.q([a[i], a[i + 1], b[i + 1], b[i]], mat)
        if cap and prof[-1][1] > .01: s.q(rows[-1][:n], mat)
    def box(s, a, b, mat, c):
        (x0, y0, z0), (x1, y1, z1) = a, b; k = SCALE[mat]; o = U(0, 3)
        for P in (((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)), ((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)), ((x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)), ((x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)), ((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))):
            e = sub(P[1], P[0]); f = sub(P[3], P[0]); l1, l2 = sqrt(sum(t * t for t in e)), sqrt(sum(t * t for t in f))
            s.q([s.p(P[0], (o, o), c), s.p(P[1], (o + l1 / k, o), c), s.p(P[2], (o + l1 / k, o + l2 / k), c), s.p(P[3], (o, o + l2 / k), c)], mat)

# ---------- faces of a rectangle: returns P(along, up, out) and the length
def side(r, w):
    u0, v0, u1, v1 = r
    return {'f': (lambda a, z, o=0.: (u0 + a, v0 - o, z), u1 - u0), 'r': (lambda a, z, o=0.: (u1 + o, v0 + a, z), v1 - v0), 'b': (lambda a, z, o=0.: (u1 - a, v1 + o, z), u1 - u0), 'l': (lambda a, z, o=0.: (u0 - o, v1 - a, z), v1 - v0)}[w]

DIRT, DAMP, SOOT = H('4a3d2e'), H('4c4a34'), H('2a2522')
def grime(c, P, a, z, base, top, filth):
    x, y, _ = P(a, z); n = nz(x * .8, y * .8, z * .9); n2 = nz(x * 2.7 + 4, y * 2.7, z * .5)
    c = mul(c, .62 + .5 * n); c = mix(c, DIRT, clamp(exp(-(z - base) / (.35 + .8 * n2)) * .85 * filth)); c = mix(c, DAMP, clamp((n2 - .52) * 2.4) * .5 * filth)
    if top is not None: c = mix(c, SOOT, clamp(exp(-(top - z) / (.25 + 1.1 * n2 * n2)) * .55 * filth))
    return c
def wall(m, P, L, z0, z1, mat, c, base=0., top=None, filth=1.25, step=.5, hi=None, o=0.):
    """hi(a) gives a sloping top, for gables"""
    na = max(1, ceil(L / step)); k = SCALE[mat]; off = U(0, 3); zt = z1 if not hi else max(hi(L * i / 40) for i in range(41)); nh = max(1, ceil((zt - z0) / step)); g = []
    for i in range(na + 1):
        a = L * i / na; t = hi(a) if hi else z1; t = max(t, z0 + .001)
        g.append([m.p(P(a, z0 + (t - z0) * j / nh, o), ((a + off) / k, (z0 + (t - z0) * j / nh) / k), grime(c, P, a, z0 + (t - z0) * j / nh, base, top, filth)) for j in range(nh + 1)])
    for i in range(na):
        for j in range(nh): m.q([g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]], mat)

OAK = [H(h) for h in ('8a7a66', '7a6852', '94866f', '6d5c48')]
def beam(m, P, a0, z0, a1, z1, w=.2, t=.05, c=None, mat='wood', bow=None, lift=0.):
    d = (a1 - a0, z1 - z0); L = hypot(*d) or .01; d = (d[0] / L, d[1] / L); n = (-d[1], d[0]); ns = max(1, int(L / 1.4)); c = c or R.choice(OAK); bow = U(-.012, .012) * L if bow is None else bow; o = U(0, 6); rows = []
    for i in range(ns + 1):
        s = i / ns; b = bow * sin(pi * s); ww = w * U(.9, 1.1) / 2; ca, cz = a0 + (a1 - a0) * s + n[0] * b, z0 + (z1 - z0) * s + n[1] * b; cc = mul(c, U(.8, 1.12)) if cz > .5 else mix(c, DIRT, .5)
        rows.append([m.p(P(ca + n[0] * x * ww, cz + n[1] * x * ww, lift + y), (o + u, o + L * s), cc) for x, y, u in ((-1, -.03, 0), (-1, t, .06), (1, t, .06 + w), (1, -.03, .12 + w))])
    for p, q in zip(rows, rows[1:]):
        for k in range(3): m.q([p[k], q[k], q[k + 1], p[k + 1]], mat)
    m.q(rows[0], mat); m.q(rows[-1][::-1], mat)

PAINT = [H(h) for h in ('5e6b58', '6b4a3c', '4f6068', '7b6a4a', '6a6258', '74503f', '59604a')]
def window(m, P, a, z, w=.75, h=1., st='case', shut=None, stone=False):
    fc = H('a89f8d') if stone else R.choice(OAK); fm = 'stone' if stone else 'wood'; t = .11 if stone else .075; f = .13 if stone else .09
    if st == 'dead': m.poly([P(a - w / 2, z, .02), P(a + w / 2, z, .02), P(a + w / 2, z + h, .02), P(a - w / 2, z + h, .02)], 'dark', (.02, .017, .015))
    else:
        nx, ny = max(2, round(w / .32)), max(2, round(h / .36)); lit = st if isinstance(st, tuple) else None; tn = lit or R.choice([H('4c4f45'), H('45483f'), H('5c5842'), H('3a3c36'), H('524a3a')])
        for i in range(nx):
            for j in range(ny): m.poly([P(a - w / 2 + w * x, z + h * y, .02 + U(0, .012)) for x, y in ((i / nx, j / ny), ((i + 1) / nx, j / ny), ((i + 1) / nx, (j + 1) / ny), (i / nx, (j + 1) / ny))], 'glow' if lit else 'glass', mul(tn, U(.5, 1.3)) if R.random() > .06 else (.01, .01, .01))
        for i in range(1, nx): beam(m, P, a - w / 2 + w * i / nx, z, a - w / 2 + w * i / nx, z + h, .035, .045, H('4c463e'), bow=0)
        for j in range(1, ny): beam(m, P, a - w / 2, z + h * j / ny, a + w / 2, z + h * j / ny, .03, .04, H('4c463e'), bow=0)
    for q in ((-w / 2 - f / 2, z - f / 2, -w / 2 - f / 2, z + h + f / 2), (w / 2 + f / 2, z - f / 2, w / 2 + f / 2, z + h + f / 2), (-w / 2 - f, z + h + f / 2, w / 2 + f, z + h + f / 2)): beam(m, P, a + q[0], q[1], a + q[2], q[3], f, t, fc, fm, 0)
    beam(m, P, a - w / 2 - .16, z - f / 2, a + w / 2 + .16, z - f / 2, f, .16, fc, fm, 0)
    if st == 'board':
        for j in range(R.randint(2, 4)): zz = z + h * (j + .5) / 4 + U(-.05, .1); beam(m, P, a - w / 2 - .14, zz + U(-.12, .12), a + w / 2 + .14, zz + U(-.12, .12), U(.13, .2), .11, lift=.0)
    if shut:
        for s in (-1, 1):
            if R.random() < .14: continue
            c = mul(shut, U(.75, 1.15)); tl = U(-.02, .02) if R.random() < .78 else U(-.16, .16); cx = a + s * (w * .75 + f + .03)
            for k in (-1, 0, 1): beam(m, P, cx + k * w * .163 - tl, z - .04, cx + k * w * .163 + tl, z + h + .02, w * .158, .05, mul(c, U(.8, 1.1)), bow=0, lift=.02)
            for q in (.2, .8): beam(m, P, cx - w * .25, z + h * q, cx + w * .25, z + h * q, .07, .08, mul(c, .7), bow=0, lift=.02)
def door(m, P, a, w=1., h=2., c=None, stone=False, step=True, base=0., arch=False):
    c = c or R.choice(PAINT); n = max(3, round(w / .2))
    for i in range(n): x = a - w / 2 + w * (i + .5) / n; beam(m, P, x, base, x, base + h - (abs(i + .5 - n / 2) / n * .5 * w if arch else 0), w / n * .93, .045, mul(c, U(.7, 1.1)), bow=0)
    for z in (.35, h - .45): beam(m, P, a - w / 2 + .04, base + z, a + w * .32, base + z, .06, .065, H('3a3633'), 'iron', 0)
    m.lathe(P(a + w * .34, base + h * .5, .07), [(0, .035), (.05, .03)], 6, 'iron', H('4a4540')); fc = H('a39a88') if stone else R.choice(OAK); fm = 'stone' if stone else 'wood'; f = .2 if stone else .14; t = .14 if stone else .1
    for s in (-1, 1): beam(m, P, a + s * (w + f) / 2, base - .05, a + s * (w + f) / 2, base + h, f, t, fc, fm, 0)
    if arch:
        for i in range(6): t0, t1 = pi * i / 6, pi * (i + 1) / 6; rr = (w + f) / 2; beam(m, P, a + cos(t0) * rr, base + h + sin(t0) * rr * .55, a + cos(t1) * rr, base + h + sin(t1) * rr * .55, f, t, fc, fm, 0)
        m.poly([P(a + cos(pi * i / 6) * w / 2, base + h - .02 + sin(pi * i / 6) * w * .3, .03) for i in range(7)], 'wood', mul(c, .7))
    else: beam(m, P, a - w / 2 - f - .06, base + h + f / 2, a + w / 2 + f + .06, base + h + f / 2, f * 1.1, t, fc, fm)
    if step: beam(m, P, a - w / 2 - .2, base + .02, a + w / 2 + .2, base + .02, .2, .42, H('8d8577'), 'stone', 0)

def framed(m, P, L, z0, z1, c, base=0., wins=None, shut=None, rich=1., last=False, blank=False):
    """one storey of timber framing with daub panels"""
    wall(m, P, L, z0, z1, 'plaster', c, base, z1 if last else z1 + .4); n = max(1, round(L / 1.75)); bw = L / n; oak = R.choice(OAK)
    B = lambda *q, w=.17: beam(m, P, *q, w=w, c=mul(oak, U(.8, 1.15)))
    B(0, z0 + .1, L, z0 + .1, w=.2); B(0, z1 - .08, L, z1 - .08, w=.16)
    for i in range(n + 1): x = clamp(i * bw, .09, L - .09) + (U(-.07, .07) if 0 < i < n else 0); B(x, z0 + .1, x + U(-.04, .04), z1 - .08)
    for i in range(n):
        x0, x1 = i * bw + .09, (i + 1) * bw - .09; q = R.random(); zm = z0 + .82
        if not blank and q < (wins if wins is not None else .72) and bw > 1.05:
            r = R.random(); window(m, P, (x0 + x1) / 2, zm + .08, min(.82, bw * .46), min(1.05, z1 - zm - .36), 'board' if r < .11 else 'dead' if r < .17 else 'case', shut if R.random() < .8 else None); B(x0, zm, x1, zm, w=.12)
            if R.random() < .6: s = R.choice((0, 1)); B(x0 if s else x1, z0 + .15, (x0 + x1) / 2, zm - .05, w=.12)
        elif q < .9 or blank:
            k = R.randint(0, 3)
            if k in (0, 2): B(x0, z0 + .15, x1, z1 - .12, w=.14)
            if k in (1, 2): B(x1, z0 + .15, x0, z1 - .12, w=.14)
            if k == 3: B(x0, (z0 + z1) / 2, x1, (z0 + z1) / 2, w=.13)
        if R.random() < .3: patch(m, P, (x0 + x1) / 2 + U(-.25, .25), z0 + (U(.3, .75) if q < .72 else U(.5, 1.6)), U(.22, .62), U(.18, .5), R.choice(['brick', 'brick', 'wood']))
def patch(m, P, a, z, rx, rz, mat='brick', c=None):  # plaster fallen away to the brick or rubble behind
    n = 11; ph = [U(.6, 1.15) for _ in range(n)]; c = c or R.choice([H('b5a593'), H('9c8c7c'), H('c0ad98')]); k = SCALE[mat]
    for s, o, mt, cc in ((1.14, .012, 'plaster', H('8a7c68')), (1, .018, mat, c)): m.q([m.p(P(a + cos(2 * pi * i / n) * rx * ph[i] * s, z + sin(2 * pi * i / n) * rz * ph[i] * s, o), ((a + cos(2 * pi * i / n) * rx * ph[i]) / k, (z + sin(2 * pi * i / n) * rz * ph[i]) / k), cc) for i in range(n)], mt)

# ---------- roofs
TINT = dict(red=['a0603a', '8c5030', 'ac6e42', '7c4a30', '986844', '6e4a34'], slate=['5c6168', '6a6c6e', '50555c', '727068', '5a5a5c'], shingle=['7b7060', '6c604f', '8a8170', '5e5445', '77736a'], brown=['7d5a44', '6c4b39', '8b6850', '5e4538', '80644f'], copper=['5f8878', '6f9684', '4f7466', '7a9a86'], violet=['5d5468', '6b6176', '4f485a', '736a72'])
TINT = {k: [H(x) for x in v] for k, v in TINT.items()}; MOSS = H('5d6336')
def slope(m, A, B, C, D, kind, sag=.12, moss=.4, holes=(), miss=.012, tw=.33, ex=.35, patchy=True, shed=None):
    """tiles laid from eave A-B to ridge D-C; holes = [(s, t, radius_m)]"""
    W = max(sqrt(sum(q * q for q in sub(B, A))), sqrt(sum(q * q for q in sub(C, D)))); LL = sqrt(sum(q * q for q in sub(lerp(D, C, .5), lerp(A, B, .5)))); n = nrm(crs(sub(B, A), sub(lerp(D, C, .5), A))); ph = U(0, 9)
    def S(s, t, o=0.):
        p = lerp(lerp(A, B, s), lerp(D, C, s), t); dip = sag * sin(pi * clamp(s)) * (.35 + .65 * t) + .035 * sin(s * W * 1.1 + ph) * sin(pi * clamp(s)) + .05 * (nz(s * W * .5, t * LL * .5, ph) - .5); return add(p, (n[0] * o, n[1] * o, n[2] * o - dip))
    gs, gt = max(2, ceil(W / 1.2)), max(2, ceil(LL / 1.2)); th = kind == 'thatch'
    if th:
        gs, gt = max(3, ceil(W / .45)), max(3, ceil(LL / .45)); g = []
        for i in range(gs + 1):
            row = [m.p(S(i / gs, -.01, -.02), (i / gs * W / 1.5, 0), H('5a4c38'))]
            for j in range(gt + 1): s, t = i / gs, j / gt; q = S(s, t); k = nz(q[0] * 1.3, q[1] * 1.3, q[2]); cc = mul(mix(H('b09d78'), H('7d705a'), k), .8 + .35 * t); cc = mix(cc, MOSS, clamp((nz(q[0] * .9 + 5, q[1] * .9, 2) - .55) * 3) * moss); row.append(m.p(S(s, t, .30 + .07 * k - (.1 if j == 0 else 0)), (s * W / 1.5, .2 + t * LL / 1.5), cc))
            g.append(row)
        for i in range(gs):
            for j in range(gt + 1): m.q([g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]], 'thatch')
        for e, w in ((g[0], 0), (g[-1], 1)): lo = [m.p(S(w, max(0, (j - 1) / gt), -.03), (0, j * .3), H('5a4c38')) for j in range(gt + 2)]; [m.q([lo[j], e[j], e[j + 1], lo[j + 1]] if w == 0 else [e[j], lo[j], lo[j + 1], e[j + 1]], 'thatch') for j in range(gt + 1)]
        return
    g = [[m.p(S(i / gs, j / gt, -.01), (i / gs * W, j / gt * LL), H('6a5a4a')) for j in range(gt + 1)] for i in range(gs + 1)]
    def open_(s, t): return any(hypot((s - a) * W, (t - b) * LL) < r * (.8 + .4 * nz(s * 40, t * 40)) for a, b, r in holes)
    for i in range(gs):
        for j in range(gt):
            f = [g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]]; gap = any(hypot(((i + .5) / gs - a) * W, ((j + .5) / gt - b) * LL) < r + .5 for a, b, r in holes)
            if gap: f = [m.p(S(x / gs, y / gt, -.01), (0, 0), (.022, .018, .015)) for x, y in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
            m.q(f, 'dark' if gap else 'wood')
    pal = TINT[kind]; rows = max(1, round(LL / ex)); mt = 'wood' if kind == 'shingle' else 'tile'; w0, w1 = sqrt(sum(q * q for q in sub(B, A))), sqrt(sum(q * q for q in sub(C, D))); region = [(U(0, 1), U(.1, .9), U(.6, 1.7), R.choice(pal)) for _ in range(3)] if patchy else []
    for j in range(rows):
        t0, t1 = j / rows, min(1.0, (j + 1.18) / rows); wr = w0 + (w1 - w0) * (t0 + t1) / 2; nt = max(1, round(wr / tw)); of = .5 * (j & 1)
        for i in range(-1 if of else 0, nt):
            a, b = clamp((i + of + .03) / nt), clamp((i + of + .97) / nt)
            if b - a < .15 / nt: continue
            s = (a + b) / 2
            if open_(s, t0): continue
            if R.random() < miss: continue
            c = R.choice(pal)
            for rs, rt, rr, rc in region:
                if hypot((s - rs) * W, (t0 - rt) * LL) < rr: c = mix(c, rc, .8)
            q = S(s, t0); mo = clamp((nz(q[0] * .7 + ph, q[1] * .7, q[2] * .5) - .5) * 3.2 + (.25 if j < 2 else 0)) * moss; c = mix(mul(c, U(.72, 1.2)), MOSS, mo); c = mix(c, SOOT, .25 * clamp((t0 - .75) * 4)); lift = U(0, .022); sl = U(-.012, .012) if R.random() > .025 else U(-.12, .12); dy = 0 if R.random() > .02 else -.35 / rows; o = U(0, 9)
            v = [m.p(S(a, t0 + dy + sl / LL, .0), (o, o), mul(c, .45)), m.p(S(b, t0 + dy - sl / LL, .0), (o + .33, o), mul(c, .45)), m.p(S(a, t0 + dy + sl / LL, .055 + lift), (o, o + .05), c), m.p(S(b, t0 + dy - sl / LL, .055 + lift * .4), (o + .33, o + .05), c), m.p(S(b, t1 + dy, .018), (o + .33, o + .45), mul(c, .8)), m.p(S(a, t1 + dy, .018), (o, o + .45), mul(c, .8))]
            m.q([v[0], v[1], v[3], v[2]], mt); m.q([v[2], v[3], v[4], v[5]], mt)
    for a, b, r in holes:  # bare rafters across the gap
        k = max(2, round(2 * r / .5))
        for i in range(k): s = a + (i / (k - 1) - .5) * 2 * r / W; m.stick(S(s, clamp(b - r * 1.1 / LL), .0), S(s, clamp(b + r * 1.1 / LL), .0), .1, .1, 'wood', R.choice(OAK), n)
    if shed:  # boards nailed over an old leak
        a, b, r = shed
        for i in range(5): t = b + (i - 2) * .24 / LL; m.stick(S(a - r / W + U(-.02, .02), t + U(-.01, .01), .1), S(a + r / W + U(-.02, .02), t + U(-.01, .01), .1), .25, .04, 'wood', mul(R.choice(OAK), U(.8, 1.2)), n)
    return S
def ridge(m, a, b, sag, kind):
    if kind == 'thatch':
        L = sqrt(sum(q * q for q in sub(b, a))); k = max(3, ceil(L / .5)); d = nrm(sub(b, a)); e = nrm(crs(d, (0, 0, 1))); rows = []
        for i in range(k + 1): q = add(lerp(a, b, i / k), (0, 0, .2 - sag * sin(pi * i / k))); rows.append([m.p(add(q, add(sc(e, x), (0, 0, z))), (x, i * .5), mul(H('8e7c5c'), U(.8, 1.1))) for x, z in ((-.5, -.42), (-.28, .1), (0, .24), (.28, .1), (.5, -.42))])
        for p, q in zip(rows, rows[1:]): [m.q([p[j], q[j], q[j + 1], p[j + 1]], 'thatch') for j in range(4)]
        return
    L = sqrt(sum(q * q for q in sub(b, a))); k = max(1, round(L / .42)); d = nrm(sub(b, a)); e = nrm(crs(d, (0, 0, 1)))
    for i in range(k):
        if R.random() < .03: continue
        c = mul(R.choice(TINT[kind]), U(.75, 1.1)); u = []; ti = U(-.02, .02)
        for s, r in ((i / k, .15), ((i + 1.12) / k, .125)): q = add(lerp(a, b, min(s, 1)), (0, 0, .03 - sag * sin(pi * min(s, 1)) + ti)); u.append([m.p(add(q, add(sc(e, x * r), (0, 0, z * r))), (x, s * L), c) for x, z in ((-1.1, -.75), (-.6, .3), (.6, .3), (1.1, -.75))])
        for j in range(3): m.q([u[0][j], u[1][j], u[1][j + 1], u[0][j + 1]], 'wood' if kind == 'shingle' else 'tile')
def gable(m, r, z, pitch, axis, kind, ov=.35, oe=.3, sag=.14, moss=.4, holes=((), ()), shed=(None, None), miss=.012, wallc=None, wkind='framed', faces=(1, 1), win=True, cap=True):
    """gable roof over rectangle r; returns ridge height. axis is the ridge direction"""
    u0, v0, u1, v1 = r; half = (u1 - u0 if axis == 'v' else v1 - v0) / 2; h = half * pitch; ze = z - ov * pitch
    if axis == 'v':
        um = (u0 + u1) / 2; a, b = (um, v0 - oe, z + h), (um, v1 + oe, z + h)
        slope(m, (u0 - ov, v1 + oe, ze), (u0 - ov, v0 - oe, ze), a, b, kind, sag, moss, holes[0], miss, shed=shed[0]); slope(m, (u1 + ov, v0 - oe, ze), (u1 + ov, v1 + oe, ze), b, a, kind, sag, moss, holes[1], miss, shed=shed[1]); ends = (('f', faces[0]), ('b', faces[1]))
    else:
        vm = (v0 + v1) / 2; a, b = (u0 - oe, vm, z + h), (u1 + oe, vm, z + h)
        slope(m, (u0 - oe, v0 - ov, ze), (u1 + oe, v0 - ov, ze), b, a, kind, sag, moss, holes[0], miss, shed=shed[0]); slope(m, (u1 + oe, v1 + ov, ze), (u0 - oe, v1 + ov, ze), a, b, kind, sag, moss, holes[1], miss, shed=shed[1]); ends = (('l', faces[0]), ('r', faces[1]))
    ridge(m, a, b, sag, kind)
    for sd, on in ends:
        P, L = side(r, sd)
        if not on: continue
        top = lambda x: z + min(x, L - x) * pitch - .02
        if wkind == 'framed':
            wall(m, P, L, z, z, 'plaster', wallc, 0, None, .8, hi=top); oak = R.choice(OAK); B = lambda *q, w=.15: beam(m, P, *q, w=w, c=mul(oak, U(.8, 1.15))); B(0, z + .08, L, z + .08, w=.18); q = h * .5; x = q / pitch
            if h > 1.8: B(x, z + q, L - x, z + q)
            B(L / 2, z + (q if win else .1), L / 2, z + h - .15)
            if h > 2: [B(L / 2 + s * L * .17, z + .1, L / 2 + s * L * .17, z + min(q, h * .62)) for s in (-1, 1)]; [B(L / 2 + s * L * .17, z + .15, L / 2 + s * L * .36, z + h * .24, w=.12) for s in (-1, 1)]
        else: wall(m, P, L, z, z, wkind, wallc, 0, None, .8, hi=top)
        if win and h > 2.1: window(m, P, L / 2, z + .42, min(.8, L * .14), min(1., h * .3), R.choice(['case', 'case', 'case', 'board', 'dead']), stone=wkind == 'stone')
        for s in (-1, 1):  # barge boards
            x0, x1 = (0 - ov, L / 2) if s < 0 else (L + ov, L / 2); beam(m, P, x0, z - ov * pitch - .04, x1, z + h - .04, .2, .05, c=mul(R.choice(OAK), .8), lift=oe - .06, bow=-s * sag * .4)
    return z + h
def chimney(m, x, y, z0, z1, w=.8, d=.6, mat='brick', pots=2, c=None):
    lx, ly = U(-.035, .035), U(-.035, .035); c = c or H('b0a090'); L = z1 - z0; n = max(2, ceil(L / .8)); rows = []
    for j in range(n + 3):
        zz = z0 + L * min(j, n) / n + (0 if j <= n else .02 if j == n + 1 else .22); g = .06 if j > n else 0; t = min(j, n) / n; cc = mix(mul(c, U(.85, 1.1)), SOOT, .15 + .55 * clamp((t - .6) * 2.5)); X, Y = x + lx * (zz - z0), y + ly * (zz - z0); row = []; per = 0
        for k, (a, b) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))): row.append(m.p((X + a * (w / 2 + g), Y + b * (d / 2 + g), zz), (per / 1.2, zz / 1.2), cc)); per += (w, d, w, d, 0)[k]
        rows.append(row)
    for p, q in zip(rows, rows[1:]): [m.q([p[k], p[k + 1], q[k + 1], q[k]], mat) for k in range(4)]
    m.q(rows[-1][:4], 'dark'); X, Y, zz = x + lx * L, y + ly * L, z1 + .2
    for i in range(pots):
        if R.random() < .15: continue
        m.lathe((X + (i - (pots - 1) / 2) * .34 * (w > d), Y + (i - (pots - 1) / 2) * .34 * (w <= d), zz), [(0, .13), (.32, .105), (.36, .13), (.42, .12)], 8, 'tile', mix(R.choice(TINT['red']), SOOT, .45), ax=((1, 0, U(-.08, .08)), (0, 1, U(-.08, .08)), (0, 0, 1)))

# ---------- street furniture
def barrel(m, x, y, z=0., s=1., lay=None, c=None):
    c = c or R.choice(OAK); ax = None if lay is None else ((0, 0, 1), (-sin(lay), cos(lay), 0), (cos(lay), sin(lay), 0)); r = .29 * s; h = .82 * s; o = (x, y, z) if lay is None else (x, y, z + r)
    m.lathe(o, [(0, r * .82), (h * .22, r * .97), (h * .5, r * 1.06), (h * .78, r * .97), (h, r * .82), (h - .04, r * .76), (h - .05, .0)], 12, 'wood', mul(c, U(.75, 1.05)), ax=ax, cap=False)
    for t in (.14, .3, .7, .86): m.lathe(o, [(h * t - .02, r * (.93 if t in (.14, .86) else 1.03)), (h * t + .02, r * (.94 if t in (.14, .86) else 1.035))], 12, 'iron', H('5a4a3e'), ax=ax, cap=False)
def crate(m, x, y, z=0., s=.6, a=None, fill=None):
    a = U(0, 1.5) if a is None else a; ca, sa = cos(a), sin(a); P = lambda u, v, w: (x + ca * u - sa * v, y + sa * u + ca * v, z + w); c = R.choice(OAK); h = s * U(.7, 1)
    for k in range(3):
        zz = h * (k + .5) / 3
        for (u0, v0, u1, v1) in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1)): m.stick(P(u0 * s / 2, v0 * s / 2, zz), P(u1 * s / 2, v1 * s / 2, zz), .03, h / 3.3, 'wood', mul(c, U(.7, 1.1)))
    t = h - .02 if not fill else h * .72; m.poly([P(-s / 2, -s / 2, t), P(s / 2, -s / 2, t), P(s / 2, s / 2, t), P(-s / 2, s / 2, t)], 'wood', mul(c, .9 if not fill else .3))
    if fill: [m.lathe(P(U(-.4, .4) * s, U(-.4, .4) * s, t - .02), [(0, .03), (.05, .075), (.1, .06), (.13, .0)], 6, 'cloth', mul(H(R.choice(fill)), U(.7, 1.1)), cap=False) for _ in range(int(16 * s))]
def sack(m, x, y, z=0., c=None): m.lathe((x, y, z), [(0, .2), (.12, .27), (.34, .22), (.46, .09), (.54, .12)], 8, 'cloth', c or mul(H('a08d6c'), U(.7, 1.05)), wob=.08, ax=((1, 0, 0), (0, 1, 0), (U(-.25, .25), U(-.25, .25), 1)))
def wheel(m, c, ax, r=.55):
    ex, ey, ez = ax; n = 14; m.lathe(add(c, sc(ez, -.05)), [(0, r * .84), (0, r), (.09, r), (.09, r * .84), (0, r * .84)], n, 'wood', H('6e5e4b'), ax=ax, cap=False); m.lathe(add(c, sc(ez, -.1)), [(0, .09), (.2, .08)], 8, 'wood', H('6e5e4b'), ax=ax)
    for i in range(8): t = pi * i / 4; d = add(sc(ex, cos(t)), sc(ey, sin(t))); m.stick(add(c, sc(d, .06)), add(c, sc(d, r * .88)), .05, .05, 'wood', H('7a6a55'), ez)
def cart(m, x, y, a, load=None, broken=False):
    ca, sa = cos(a), sin(a); tl = .16 if broken else .04; P = lambda u, v, w: (x + ca * u - sa * v, y + sa * u + ca * v, w + u * tl); e = (ca, sa, 0); f = (-sa, ca, 0); up = (0, 0, 1)
    for i in range(7): m.stick(P(-1.2, -.6 + i * .2, .72), P(1.2, -.6 + i * .2, .72), .19, .05, 'wood', mul(R.choice(OAK), U(.7, 1.1)))
    for s in (-1, 1):
        for k in range(2): m.stick(P(-1.25, s * .68, .85 + k * .2), P(1.2 + U(-.3, .1), s * .68, .85 + k * .2 + U(-.03, .03)), .17, .04, 'wood', mul(R.choice(OAK), U(.7, 1.1)), f)
        m.stick(P(1.1, s * .55, .7), P(2.9, s * .5, .5), .08, .08, 'wood', R.choice(OAK), taper=.7)
        if not (broken and s > 0): wheel(m, add(P(-.1, s * .85, .55), (0, 0, .02)), (e, up, sc(f, -1) if s > 0 else f))
    if broken: m.lathe(P(-1.6, 1.3, .12), [(0, .45), (0, .55), (.09, .55), (.09, .45)], 14, 'wood', H('6e5e4b'), ax=((1, 0, .15), (0, 1, .1), (0, 0, 1)), cap=False)
    if load == 'hay': heap(m, *P(0, 0, 0)[:2], 1.05, .75, .75, 'thatch', H('a8956a'), z=.72)
    elif load: [sack(m, *P(U(-.9, .9), U(-.4, .4), .74)) for _ in range(6)]
def heap(m, x, y, rx, ry, h, mat, c, z=0.):
    if mat == 'ground': mat, c = 'tile', mul(c, 2.1)
    n = 14; rows = []
    for j in range(6): t = j / 5; r = cos(t * pi / 2) ** .8; rows.append([m.p((x + cos(2 * pi * i / n) * rx * r * (1 + .16 * sin(i * 2.7 + x)), y + sin(2 * pi * i / n) * ry * r * (1 + .16 * sin(i * 1.9 + y)), z - .05 + h * sin(t * pi / 2) * (1 + .12 * sin(i * 3.1 + j))), (i * .4, t * 1.4), mul(c, U(.7, 1.1))) for i in range(n)])
    for a, b in zip(rows, rows[1:]): [m.q([a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]], mat) for i in range(n)]
def leaves(m, pts, size, cols, mat='leaf'):
    for (x, y, z), n in pts:
        a = nrm(add(crs(n, (U(-1, 1), U(-1, 1), U(-1, 1))), (.01, 0, 0))); b = crs(nrm(n), a); s = size * U(.6, 1.3); c = mul(R.choice(cols), U(.6, 1.25)); o = U(0, 4); k = add((x, y, z), sc(nrm(n), U(0, size * .6)))
        m.q([m.p(add(k, add(sc(a, u * s), sc(b, v * s))), (o + u * .15, o + v * .15), c) for u, v in ((0, -1), (.62, -.1), (0, 1), (-.62, -.1))], mat)
GREEN = [H(h) for h in ('59653a', '4c5a31', '6b7343', '757a48', '475129')]; AUT = [H(h) for h in ('8a6a34', '9a7638', '7a5a2e', '86803f', '6d5a30')]
def tree(m, x, y, h, r, cols=GREEN, bare=.0, dens=1.):
    m.lathe((x, y, -.2), [(0, .34 * r / 2.4), (.5, .24 * r / 2.4), (h * .5, .18 * r / 2.4), (h * .95, .08)], 8, 'wood', H('7a6d5c'), wob=.12, ax=((1, 0, 0), (0, 1, 0), (U(-.08, .08), U(-.08, .08), 1))); pts = []
    for i in range(9):
        t = 2.4 * i + U(-.3, .3); q = r * U(.35, .72) if i else 0; c = (x + cos(t) * q, y + sin(t) * q, h * U(.78, 1.12) + (r * .35 if not i else 0)); m.stick((x, y, h * .5), c, .11, .11, 'wood', H('7a6d5c'), taper=.4)
        if R.random() < bare: continue
        rr = r * U(.4, .56)
        for _ in range(int(230 * dens * rr * rr)): a, b = U(0, 2 * pi), math.acos(U(-.7, 1)); n = (sin(b) * cos(a), sin(b) * sin(a), cos(b)); k = rr * U(.72, 1.08); pts.append((add(c, (n[0] * k, n[1] * k, n[2] * k * .78)), n))
    leaves(m, pts, .21, cols)
def ivy(m, P, a, w, h, dens=26): leaves(m, [(P(a + U(-1, 1) * w / 2 * (1 - .75 * t), t * h, .04), nrm(sub(P(a, 0, 1), P(a, 0, 0)))) for t in [U(0, 1) ** 1.3 for _ in range(int(w * h * dens))]], .2, GREEN)
def tuft(m, x, y, s=.3, cols=None):
    c = R.choice(cols or GREEN + [H('8b8450')])
    for _ in range(4): a = U(0, 6.28); b = (cos(a) * s * U(.4, 1), sin(a) * s * U(.4, 1), s * U(.5, 1.2)); w = (-sin(a) * .05, cos(a) * .05, 0); z = gz(x, y) - .02; m.q([m.p((x - w[0], y - w[1], z), (0, 0), mul(c, 1.1)), m.p((x + w[0], y + w[1], z), (.1, 0), mul(c, 1.1)), m.p((x + b[0], y + b[1], z + b[2]), (.05, .3), mul(c, U(1.3, 1.9)))], 'leaf')
def fence(m, pts, h=.95, gap=.0, wattle=False):
    for a, b in zip(pts, pts[1:]):
        L = hypot(b[0] - a[0], b[1] - a[1]); n = max(1, round(L / 1.6))
        for i in range(n + 1): x, y = a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n; m.stick((x, y, -.2), (x + U(-.12, .12), y + U(-.12, .12), h * U(.9, 1.15)), .1, .1, 'wood', R.choice(OAK))
        for z in (.3, .7): 
            for i in range(n):
                if R.random() > .1: q0, q1 = [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n, z * h + U(-.06, .06)) for k in (i, i + 1)]; m.stick(q0, q1, .035, .09, 'wood', R.choice(OAK))
        for i in range(int(L / .17)):
            if R.random() < .09 + gap: continue
            t = (i + .5) * .17 / L; x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; m.stick((x, y, .04), (x + U(-.05, .05), y + U(-.05, .05), h * U(.82, 1.05)), .1, .03, 'wood', mul(R.choice(OAK), U(.7, 1.15)), nrm((b[1] - a[1], a[0] - b[0], 0)))

# ---------- light versions. They use no random numbers, so adding or changing them never alters the full model
def light(low):
    def deco(full):
        def go(m, *a, **k):
            if m.hush: return full(m, *a, **k)
            m.hush, n0 = 1, len(m.v)
            try: res = full(m, *a, **k)
            finally: m.hush = 0
            low(m, n0, res, *a, **k); return res
        return go
    return deco
def _none(m, n0, res, *a, **k): pass
def _stick(m, n0, res, a, b, w, h, mat='wood', *x, **k):
    if max(w, h) * sqrt(sum(t * t for t in sub(b, a))) < .4: return
    i = [m.cp(n0 + j) for j in range(8)]; [m.lq([i[j], i[4 + j], i[4 + (j + 1) % 4], i[(j + 1) % 4]], mat) for j in range(4)]
def _simp(p, tol):  # drop profile points that hardly change the outline
    if len(p) < 3: return [0, len(p) - 1]
    (x0, y0), (x1, y1) = p[0], p[-1]; L = hypot(x1 - x0, y1 - y0) or 1e-6; d = [abs((x1 - x0) * (y - y0) - (y1 - y0) * (x - x0)) / L for x, y in p]; k = max(range(len(p)), key=d.__getitem__)
    if d[k] < tol: return [0, len(p) - 1]
    return _simp(p[:k + 1], tol) + [k + j for j in _simp(p[k:], tol)[1:]]
def _lathe(m, n0, res, o, prof, n, mat, c, rot=0., ax=None, cap=True, *x, **k):
    rm = max(r for _, r in prof); L = sum(hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(prof, prof[1:]))
    if rm * L * 5 < .55: return
    J = _simp(prof, .05 + .05 * rm); w = min(n, 5 if rm < .5 else 8 if rm < 2 else 12 if rm < 4 else 16); I = [round(i * n / w) for i in range(w + 1)]; g = [[m.cp(n0 + j * (n + 1) + i) for i in I] for j in J]
    for a, b in zip(g, g[1:]): [m.lq([a[i], a[i + 1], b[i + 1], b[i]], mat) for i in range(w)]
    if cap and prof[-1][1] > .15: m.lq(g[-1][:w], mat)
def _box(m, n0, res, a, b, mat, c): [m.lq([m.cp(n0 + k * 4 + j) for j in range(4)], mat) for k in range(5) if m.area([n0 + k * 4 + j for j in range(4)]) > .3]
def _wall(m, n0, res, P, L, z0, z1, mat, c, base=0., top=None, filth=1.25, step=.5, hi=None, o=0.):
    if L < .3: return
    k = SCALE[mat]; off = m.uv[n0][0] * k; na = max(2 if hi else 1, round(L / 2.6)); na += (na & 1) if hi else 0; g = []
    for i in range(na + 1):
        a = L * i / na; t = max(hi(a) if hi else z1, z0 + .001); H_ = t - z0; zs = [z0, z0 + .9, t] if H_ > 1.8 and z0 < .5 else [z0, t]; g.append([m.lp(P(a, z, o), ((a + off) / k, z / k), grime(c, P, a, z + (.45 if j == 0 else 0), base, top, filth * .8)) for j, z in enumerate(zs)])
    for a, b in zip(g, g[1:]): [m.lq([a[j], b[j], b[j + 1], a[j + 1]], mat) for j in range(min(len(a), len(b)) - 1)] if len(a) == len(b) else m.lq([a[0], b[0], *b[:0:-1], *a[:0:-1]], mat)
def _beam(m, n0, res, P, a0, z0, a1, z1, w=.2, t=.05, c=None, mat='wood', bow=None, lift=0.):
    L = hypot(a1 - a0, z1 - z0)
    if w * L < .3: return
    n = (-(z1 - z0) / L * w / 2, (a1 - a0) / L * w / 2); c0, c1 = m.c[n0 + 1], m.c[-2]; m.lq([m.lp(P(a0 - n[0], z0 - n[1], lift + t), (0, 0), c0), m.lp(P(a1 - n[0], z1 - n[1], lift + t), (0, L), c1), m.lp(P(a1 + n[0], z1 + n[1], lift + t), (w, L), c1), m.lp(P(a0 + n[0], z0 + n[1], lift + t), (w, 0), c0)][::-1], mat)
def _quad(m, P, a, z, w, h, o, mat, c): m.lq([m.lp(P(a + x * w / 2, z + y * h, o), (x * w, y * h), c) for x, y in ((-1, 0), (1, 0), (1, 1), (-1, 1))], mat)
def _window(m, n0, res, P, a, z, w=.75, h=1., st='case', shut=None, stone=False):
    lit = isinstance(st, tuple); _quad(m, P, a, z - .08, w + .22, h + .18, .07, 'stone' if stone else 'wood', H('a89f8d') if stone else OAK[1]); _quad(m, P, a, z, w, h, .10, 'glow' if lit else 'glass', mul(st, .9) if lit else (.045, .043, .034) if st != 'dead' else (.012, .01, .01))
    if shut: [_quad(m, P, a + s * (w * .75 + .12), z, w * .46, h, .08, 'wood', mul(shut, .9)) for s in (-1, 1)]
def _door(m, n0, res, P, a, w=1., h=2., c=None, stone=False, step=True, base=0., arch=False): _quad(m, P, a, base, w + .3, h + .15, .06, 'stone' if stone else 'wood', H('a39a88') if stone else OAK[1]); _quad(m, P, a, base, w, h, .09, 'wood', mul(m.c[n0 + 1], .9))
def _slope(m, n0, S, A, B, C, D, kind, sag=.12, moss=.4, holes=(), *x, **k):
    W = max(sqrt(sum(q * q for q in sub(B, A))), sqrt(sum(q * q for q in sub(C, D)))); LL = sqrt(sum(q * q for q in sub(lerp(D, C, .5), lerp(A, B, .5)))); th = kind == 'thatch'; gs, gt = 1 if W < 2.2 else max(2, round(W / 2.8)), 1 if LL < 2.4 else max(2, round(LL / 2.6)); full = np.array(m.v[n0:], np.float32); fc = np.array(m.c[n0:], np.float32); g = []
    if th: n = nrm(crs(sub(B, A), sub(lerp(D, C, .5), A))); S = lambda s, t, o=0.: add(lerp(lerp(A, B, s), lerp(D, C, s), t), (n[0] * .33, n[1] * .33, n[2] * .33 - sag * sin(pi * s) * (.35 + .65 * t)))
    else:
        a, b = max(2, ceil(W / 1.2)), max(2, ceil(LL / 1.2)); q = (a + 1) * (b + 1) + (0 if not holes else 0); full, fc = full[q:], fc[q:]; sel = fc.sum(1) > .06; full, fc = full[sel], fc[sel]
    for i in range(gs + 1):
        row = []
        for j in range(gt + 1): p = m.w(m.xf(S(i / gs, j / gt, .06))); d = ((full - np.array(p, np.float32)) ** 2).sum(1) if len(full) else np.zeros(0); near = np.argsort(d)[:70] if len(d) else []; row.append(m.lw(p, (i / gs * W / (1.5 if th else 4), j / gt * LL / (1.5 if th else 4)), tuple(float(v) for v in fc[near].mean(0) * (1. if th else 1.12)) if len(near) else (.2, .15, .12)))
        g.append(row)
    for i in range(gs): [m.lq([g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]], 'thatch' if th else 'roof') for j in range(gt)]
    if not th: [m.lq([m.lp(S(clamp(a_ + x_ * r_ / W), clamp(b_ + y_ * r_ / LL), .12), (0, 0), (.02, .017, .014)) for x_, y_ in ((-.9, -.5), (.1, -1), (.95, -.3), (.7, .8), (-.5, .9))], 'dark') for a_, b_, r_ in holes]
def _chimney(m, n0, res, x, y, z0, z1, w=.8, d=.6, mat='brick', *a, **k):
    n = max(2, ceil((z1 - z0) / .8)); lo, hi = [m.cp(n0 + j) for j in range(5)], [m.cp(n0 + 5 * (n + 2) + j) for j in range(5)]; [m.lq([lo[j], lo[j + 1], hi[j + 1], hi[j]], mat) for j in range(4)]; m.lq(hi[:4], 'dark')
def _crate(m, n0, res, x, y, z=0., s=.6, a=None, fill=None):
    t = [m.v[n0 + 96 + j] for j in range(4)]; c = m.c[n0]; hi = [m.lw(p, (j * .3, .5), c) for j, p in enumerate(t)]; lo = [m.lw((p[0], p[1], z), (j * .3, 0), mul(c, .7)) for j, p in enumerate(t)]; m.lq(hi, 'wood'); [m.lq([lo[j], lo[(j + 1) % 4], hi[(j + 1) % 4], hi[j]], 'wood') for j in range(4)]
def _leaves(m, n0, res, pts, size, cols, mat='leaf'):
    for i in range(0, len(pts), 11):
        q = [m.v[n0 + 4 * i + j] for j in range(4)]; o = [sum(p[k] for p in q) / 4 for k in range(3)]; m.lq([m.lw(tuple(o[k] + (p[k] - o[k]) * 3.1 for k in range(3)), m.uv[n0 + 4 * i + j], m.c[n0 + 4 * i + j]) for j, p in enumerate(q)], mat)
def _fence(m, n0, res, pts, h=.95, *a, **k): [m.lq([m.lp((*p, 0), (0, 0), OAK[3]), m.lp((*q, 0), (0, hypot(q[0] - p[0], q[1] - p[1])), OAK[3]), m.lp((*q, h * .85), (1, hypot(q[0] - p[0], q[1] - p[1])), OAK[1]), m.lp((*p, h * .85), (1, 0), OAK[1])], 'wood') for p, q in zip(pts, pts[1:])]
for _k, _f in dict(stick=_stick, lathe=_lathe, box=_box).items(): setattr(Mesh, _k, light(_f)(getattr(Mesh, _k)))
wall, beam, window, door, slope, ridge, chimney, crate, leaves, tuft, fence, patch, wheel = light(_wall)(wall), light(_beam)(beam), light(_window)(window), light(_door)(door), light(_slope)(slope), light(_none)(ridge), light(_chimney)(chimney), light(_crate)(crate), light(_leaves)(leaves), light(_none)(tuft), light(_fence)(fence), light(_none)(patch), light(_none)(wheel)

# ---------- hand off to Blender
SAT = dict(plaster=.60, tile=.74, cloth=.66, wood=.72, brick=.8, leaf=.8, thatch=.62, stone=.7, roof=.74)
def fade(c, mt, ln, idx):  # sun-bleach and soot: pull every pigment towards a warm grey
    s = np.ones(len(c), np.float32); fm = np.array([SAT.get(k, 1.) for k in MATS], np.float32)[mt]; s[idx] = np.repeat(fm, ln)
    g = (c @ np.array([.3, .59, .11], np.float32))[:, None] * np.array([1.03, 1., .93], np.float32); return np.clip(g + (c - g) * s[:, None], 0, 1)
def to_blender():
    out = []
    for m in Mesh.all:
        if not m.f: continue
        me = bpy.data.meshes.new(m.name); used = sorted(set(m.m)); re = {k: i for i, k in enumerate(used)}
        me.vertices.add(len(m.v)); me.vertices.foreach_set('co', np.array(m.v, np.float32).ravel()); ln = np.array([len(f) for f in m.f], np.int32); idx = np.array([i for f in m.f for i in f], np.int32)
        me.loops.add(len(idx)); me.loops.foreach_set('vertex_index', idx); me.polygons.add(len(ln)); me.polygons.foreach_set('loop_start', np.concatenate(([0], np.cumsum(ln)[:-1])).astype(np.int32)); me.polygons.foreach_set('loop_total', ln)
        for k in used: me.materials.append(bpy.data.materials[MATS[k]])
        me.polygons.foreach_set('material_index', np.array([re[k] for k in m.m], np.int32)); me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.array(m.uv, np.float32)[idx].ravel())
        c = np.ones((len(m.v), 4), np.float32); c[:, :3] = fade(np.array(m.c, np.float32), np.array(m.m, np.int32), ln, idx); a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', c.ravel()); me.update(calc_edges=True); me.validate(); me.set_sharp_from_angle(angle=math.radians(38))
        ob = bpy.data.objects.new(m.name, me); co = bpy.data.collections.get(m.coll) or bpy.data.collections.new(m.coll)
        if co.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(co)
        co.objects.link(ob); out.append(ob)
    return out
def instead(old, new=None):
    """Draw `new` where `old` used to be. The old one is still drawn, on a scrap sheet that is thrown away, so the dice fall the same for everything after it."""
    st = R.getstate(); new and new(); R.setstate(st); q = Mesh('scrap'); old(q); Mesh.all.remove(q)
