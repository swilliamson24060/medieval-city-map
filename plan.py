# The street plan of every block after the first two. Each block is designed on a plain rectangle (x east, y north, metres)
# and then bent into place by its own function, so its streets curve and its corners are not square.
# To add a block: write its bend here, give it a stretch of ground in REGIONS, and list it in build.py.
import numpy as np
from math import *
from lib import warp0, gz0, nz, clamp
S01 = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(clamp((x - a) / (b - a)))

# ---------- Millrace, north-west, leaning east as it climbs. numpy-friendly so the ground painter can use it too
MW, MH = 74., 60.
def mill_xy(x, y, m=np): return x - 8 + 12 * y / 60 + 2.4 * m.sin(y * .08 + 2.2), y + 73.6 + 4.6 * m.cos((x - 14) * .037) + .5 * m.sin(x * .21) + 2.6 * y / 60 * m.sin(x * .07 + 1)
# ---------- Ravenscroft, north-east, leaning west so that the two hold an open place between them
RW, RH = 76., 60.
def raven_xy(x, y, m=np): return x + 108.5 - 14 * y / 60 + 1.8 * m.sin(y * .09 + .3), y + 75 + 4.2 * m.sin(x * .052 - 1.1) + .45 * m.sin(x * .19 + 2) - 2.4 * y / 60 * m.sin(x * .06 + .4)
import math
millrace = lambda p: (*mill_xy(p[0], p[1], math), p[2])
ravens = lambda p: (*raven_xy(p[0], p[1], math), p[2])
# ---------- Lopside Square, the wedge of open ground between them. u is metres east of its own crooked middle line, v runs north
def square_xy(u, v, m=np): a, b = mill_xy(MW, v, m), raven_xy(0., v, m); return u + (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
def square_half(v, m=np): return (raven_xy(0., v, m)[0] - mill_xy(MW, v, m)[0]) / 2  # house front to middle line
lopside = lambda p: (*square_xy(p[0], p[1], math), p[2])

# ---------- the mill stream, in Millrace's own metres, from the north street to the west street
_K = [(49.6, 70), (49.4, 64), (49.2, 57), (47.6, 50), (43.0, 44), (36.0, 40.4), (28.6, 38.6), (21.6, 35.2), (15.0, 30.0), (8.0, 26.4), (0, 25.0), (-5, 24.6), (-11, 24.2)]
def _spline(K, n=9):
    out = []
    for i in range(len(K) - 1):
        a, b, c, d = K[max(i - 1, 0)], K[i], K[i + 1], K[min(i + 2, len(K) - 1)]
        for j in range(n): t = j / n; out.append(tuple(.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in (0, 1)))
    return out + [K[-1]]
STREAM = _spline(_K); HALF = 2.2; WATER, BED = -1.05, -1.9
_A = np.array(STREAM); _D = _A[1:] - _A[:-1]; _L2 = (_D ** 2).sum(1)
def stream_d(x, y):
    q = np.array((x, y)) - _A[:-1]; t = np.clip((q * _D).sum(1) / _L2, 0, 1); return float(np.sqrt(((q - _D * t[:, None]) ** 2).sum(1).min()))
def bank(o):  # the stream's line shifted sideways, + is the south and east bank
    P = STREAM; out = []
    for i, p in enumerate(P): a, b = P[max(i - 1, 0)], P[min(i + 1, len(P) - 1)]; l = hypot(b[0] - a[0], b[1] - a[1]); out.append((p[0] - (b[1] - a[1]) / l * o, p[1] + (b[0] - a[0]) / l * o))
    return out

def gn(X, Y): return .10 * (nz(X * .35, Y * .35, 3) - .5) + .05 * (nz(X * 1.3, Y * 1.3, 9) - .5)  # height in world metres
gz_mill = lambda x, y: gn(*mill_xy(x, y, math))
gz_raven = lambda x, y: gn(*raven_xy(x, y, math))
gz_square = lambda x, y: gn(*square_xy(x, y, math))

# ---------- who owns which ground. Outlines run anticlockwise in world metres, (x, y, height or None)
XA, XB = 70., 101.  # along the old north edge: Millrace up to XA, open place to XB, Ravenscroft beyond
def path(f, a, b, st=.5): n = max(1, round(hypot(b[0] - a[0], b[1] - a[1]) / st)); return [f(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)]
old = lambda x, y: (lambda p: (p[0], p[1], gz0(x, y)))(warp0((x, y, 0)))
ml = lambda x, y: (*mill_xy(x, y, math), None)
rv = lambda x, y: (*raven_xy(x, y, math), None)
def _join(*L):
    out = []
    for l in L:
        for p in l:
            if not out or hypot(p[0] - out[-1][0], p[1] - out[-1][1]) > .02: out.append(p)
    if hypot(out[0][0] - out[-1][0], out[0][1] - out[-1][1]) < .02: out.pop()
    return out
def _seg(a, b): n = max(1, round(hypot(b[0] - a[0], b[1] - a[1]) / .5)); return [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n, a[2] if i == 0 else b[2] if i == n else None) for i in range(n + 1)]
ME, RE = 4.7, 4.7  # width of each block's half of the street round the open place
MILL_E, RAV_W = path(ml, (MW + ME, -1.5), (MW + ME, 67)), path(rv, (-RE, -1.5), (-RE, 67))
S1, S2, S3 = path(old, (-7.5, 66), (XA, 66)), path(old, (XA, 66), (XB, 66)), path(old, (XB, 66), (175.5, 66))
MILL_N, MILL_W = path(ml, (MW + ME, 67), (-7.5, 67)), path(ml, (-7.5, 67), (-7.5, -5))
RAV_E, RAV_N = path(rv, (RW + 7.5, -5), (RW + 7.5, 67)), path(rv, (RW + 7.5, 67), (-RE, 67))
MILL_S, RAV_S = _seg(S1[-1], MILL_E[0]), _seg(S3[0], RAV_W[0])
REGIONS = dict(mill=_join(S1, MILL_S, MILL_E, MILL_N, MILL_W, _seg(MILL_W[-1], S1[0])), plaza=_join(S2, RAV_S, RAV_W, _seg(RAV_W[-1], MILL_E[-1]), MILL_E[::-1], MILL_S[::-1]), raven=_join(S3, _seg(S3[-1], RAV_E[0]), RAV_E, RAV_N, RAV_W[::-1], RAV_S[::-1]))
# ---------- Cutwater, west of Millrace: its east front keeps step with Millrace's west street, its south street narrows as it goes west
EW, EH = 76., 60.
def cut_xy(x, y, m=np): a, b = mill_xy(-12.2, y, m); t = (EW - x) / EW; return a - (EW - x) - 4 * t * y / 60 + 1.8 * t * m.sin(y * .1 + 1), b - 2.75 * (1 - m.cos(pi * t)) * (1 - y / 120) + 1.0 * m.sin(t * 7.5) + .35 * m.sin(t * 15)
# ---------- Kingsbarrow, west of Lantern Court, wrapped round an old burial mound
FW, FH = 76., 60.
def mound_xy(x, y, m=np): t = (FW - x) / FW; return -11.9 + 1.5 * m.sin(y * .062 + .5) + .5 * m.sin(y * .17 - .595) - (FW - x) - 4 * t * y / 60 + 2 * t * m.sin(y * .07 + .4), y + 1.7 * m.sin(.205) + .45 * m.sin(y * .06 + .096) + 2.6 * m.sin(t * 3.6) + .4 * m.sin(t * 14)
cutwater = lambda p: (*cut_xy(p[0], p[1], math), p[2])
kingsbarrow = lambda p: (*mound_xy(p[0], p[1], math), p[2])
gz_cut = lambda x, y: gn(*cut_xy(x, y, math))
# the mound, in the block's own metres: a flat top, and a notch in the south side for the door
MX, MY, MA, MB, MH_ = 38., 30.6, 22.5, 15.6, 5.4
def hill(x, y, m=np):
    r = ((x - MX) / MA) ** 2 + ((y - MY) / MB) ** 2; r = m.sqrt(r) * (1 + .05 * m.sin(3 * m.atan2(y - MY, x - MX) + 1)); r = np.clip((r - .27) / .73, 0, 1) if m is np else clamp((r - .27) / .73); h = MH_ * (1 - r * r * (3 - 2 * r)); return h if m is np else 0. if abs(x - 37) < 1.4 and y < 20.4 else h
gz_mound = lambda x, y: gn(*mound_xy(x, y, math)) + hill(x, y, math)
# the dock: south and north bank from the mill stream in the east to the west street
QS = [(83.95, 25.18), (80.93, 23.91), (79.48, 23.32), (77.28, 22.47), (74.6, 22.0), (66, 22.2), (56, 22.6), (54.4, 18.8), (40, 18.2), (24, 18.6), (17.4, 20), (16.2, 27.0), (8, 27.3), (-9, 27.6)]
QN = [(83.49, 29.4), (80.52, 28.09), (79.12, 27.49), (76.99, 26.62), (74.2, 26.3), (66, 26.8), (56, 27.4), (55, 37.2), (41, 38.4), (26, 38), (17, 36.8), (15.6, 32.8), (8, 32.8), (-9, 33.2)]
QBED = -2.3
def _in(P, x, y):
    c = False
    for (xa, ya), (xb, yb) in zip(P, P[1:] + P[:1]):
        if (ya > y) != (yb > y) and x < (xb - xa) * (y - ya) / (yb - ya) + xa: c = not c
    return c
in_dock = lambda x, y: _in(QS + QN[::-1], x, y)
def dense(L, st=.6): out = [L[0]]; [out.extend((a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(1, n + 1)) for a, b in zip(L, L[1:]) for n in [max(1, round(hypot(b[0] - a[0], b[1] - a[1]) / st))]]; return out
ct = lambda x, y: (*cut_xy(x, y, math), None)
kb = lambda x, y: (*mound_xy(x, y, math), None)
K_E, K_N = path(old, (-7.5, -11), (-7.5, 66)), path(kb, (FW + 3.4, 66), (-7.5, 66)); C_W = path(ct, (-7.5, 67), (-7.5, -4.6)); C_N = path(ct, (EW + 3.6, 67), (-7.5, 67)); M_ = MILL_W[::-1]
REGIONS.update(cut=_join(K_N[::-1], _seg(K_N[0], S1[0]), _seg(MILL_W[-1], S1[0])[::-1], M_, _seg(M_[-1], C_N[0]), C_N, C_W, _seg(C_W[-1], K_N[-1])), mound=_join(path(kb, (-7.5, -10.8), (FW + 3.4, -10.8)), K_E, _seg(S1[0], K_N[0]), K_N, path(kb, (-7.5, 66), (-7.5, -10.8))))
# ---------- Oldgate, across the market street from Lantern Court. Its north front keeps step with the market street
GW, GH = 78., 60.
_front = lambda X, m: 1.7 * m.sin(X * .05 + .8) + .45 * m.sin(X * .16 + 1.34)
def gate_xy(x, y, m=np): t = (60 - y) / 60; return x - .3 + 4 * t + 2.2 * m.sin(3.2 * t), y - 72.6 + (1 - .6 * t) * _front(x, m) + 2.6 * t * m.sin(x * .045 + 2)
# ---------- Minster Garth, across it from Crown Yard
HW, HH = 80., 60.
def garth_xy(x, y, m=np): t = (60 - y) / 60; return x + 87.7 + 7 * t - 2 * m.sin(3 * t), y - 72.6 + (1 - .6 * t) * _front(x + 88, m) - 2.4 * t * m.sin(x * .045 + .6)
WALL = [(-3, 21.4), (12, 23.6), (31, 27), (44, 29.6), (62, 33.2), (79, 38)]  # the old city wall, west to east, in the block's own metres
oldgate = lambda p: (*gate_xy(p[0], p[1], math), p[2])
garth = lambda p: (*garth_xy(p[0], p[1], math), p[2])
gz_gate = lambda x, y: gn(*gate_xy(x, y, math))
gz_garth = lambda x, y: gn(*garth_xy(x, y, math))
gt = lambda x, y: (*gate_xy(x, y, math), None)
mg = lambda x, y: (*garth_xy(x, y, math), None)
N_G, N_M, G_E = path(old, (84, -11), (-7.5, -11)), path(old, (175.5, -11), (84, -11)), path(gt, (83, -7.5), (83, 60.6)); G_W, M_S, M_E = path(gt, (-7.5, 60.6), (-7.5, -7.5)), path(mg, (-2, -7.5), (HW + 7.5, -7.5)), path(mg, (HW + 7.5, -7.5), (HW + 7.5, 60.6))
REGIONS.update(gate=_join(path(gt, (-7.5, -7.5), (83, -7.5)), G_E, _seg(G_E[-1], N_G[0]), N_G, _seg(N_G[-1], G_W[0]), G_W), garth=_join(_seg(G_E[0], M_S[0]), M_S, M_E, _seg(M_E[-1], N_M[0]), N_M, _seg(N_M[-1], G_E[-1]), G_E[::-1]))
# ---------- Kindling, the suburb outside the current wall, south of Oldgate and Minster Garth. x is metres east, y is 0 along the inner lane and runs south below zero
OW, OH = 184., 88.
def _hem(X, m):  # how far the south edge of those two blocks wanders from a straight line
    t = np.clip((X - 86.2) / 7.8, 0, 1) if m is np else clamp((X - 86.2) / 7.8); t = t * t * (3 - 2 * t); a, b = X - 3.2265, X - 96.04
    return (1 - t) * (.325 * _front(a, m) + 2.925 * m.sin(a * .045 + 2)) + t * (.325 * _front(b + 88, m) - 2.7 * m.sin(b * .045 + .6))
def out_xy(x, y, m=np): t = -y / 88; return x + 3 * t * m.sin(t * 3 + .6), -80.1 + y + _hem(x, m) * (1 - .5 * t) + 2 * t * m.sin(x * .035 + 1)
outside = lambda p: (*out_xy(p[0], p[1], math), p[2])
gz_out = lambda x, y: gn(*out_xy(x, y, math))
ROAD = [(40.6, 3), (40.6, -22), (43, -38), (50, -56), (56, -74), (58, -92)]  # out of the gate and away
LANE = [(-8, -21.8), (30, -22), (60, -22.2), (110, -21.6), (190, -22)]  # along the far side of the ditch
DROVE = [(47, -46.2), (62, -48.6), (100, -48.4), (128, -47), (152, -45.4), (190, -45.6)]  # the drovers' lane, east from the road
DA, DB, DC, DD, DBED, DWATER = -9., -11.6, -16.4, -19., -2.7, -1.75  # the ditch: lip, foot, foot, lip; its bed and its water
def ditch(y): return DBED * min(clamp((DA - y) / (DA - DB)), clamp((y - DD) / (DC - DD)))
ou = lambda x, y: (*out_xy(x, y, math), None)
O_N = _join(path(gt, (-7.5, -7.5), (83, -7.5)), _seg(G_E[0], M_S[0]), M_S); O_W, O_E = path(ou, (O_N[0][0], -1.), (O_N[0][0], -86)), path(ou, (O_N[-1][0], -66), (O_N[-1][0], -1.))
O_S = [ou(x, y) for x, y in ((lambda x: (x, -86 - 1.6 * sin(x * .05) + 20 * S01(x, 104, 142) + 1.6 * sin(x * .05) * S01(x, 104, 142)))(O_N[0][0] + (O_N[-1][0] - O_N[0][0]) * i / 376) for i in range(377))]
REGIONS.update(out=_join(O_S, _seg(O_S[-1], O_E[0]), O_E, _seg(O_E[-1], O_N[-1]), O_N[::-1], _seg(O_N[0], O_W[0]), O_W, _seg(O_W[-1], O_S[0])))
# ---------- Scantwall, the south-west corner: west of Oldgate, south of Kingsbarrow. The city wall runs on from Kindling, and gives up on the way
SW_, SH = 84., 58.
def _medge(x, m): t = (80.6 - x) / 76; return 2.6 * m.sin(t * 3.6) + .4 * m.sin(t * 14)  # how the street to the north wanders
def scant_xy(x, y, m=np):
    t = (58 - y) / 60; s = (84 - x) / 84; return -11.4 + 4 * t + 2.2 * m.sin(3.2 * t) - (84 - x) - 2.4 * s * t + 1.5 * s * m.sin(y * .08 + .6), y - 72.0 + (1 - .75 * t) * _medge(x, m) + 1.6 * t * m.sin(x * .06 + .5)
scant = lambda p: (*scant_xy(p[0], p[1], math), p[2])
sw = lambda x, y: (*scant_xy(x, y, math), None)
def out_h(X, Y): x, y = inverse(lambda a, b: out_xy(a, b, math), X, Y, 0., -80.1); return gn(X, Y) + ditch(y)  # the ground of Kindling, wherever you ask
def inverse(f, X, Y, x0, y0, n=14):  # block metres of world points
    x, y = X - x0, Y - y0
    for _ in range(n): a, b = f(x, y); x = x + (X - a); y = y + (Y - b)
    return x, y
unscant = lambda X, Y: inverse(lambda a, b: scant_xy(a, b, math), X, Y, -95.4, -72.)
_e = unscant(*out_xy(O_N[0][0], -5.0, math))
OLDW = [_e, (78, -10.4), (67.5, -8.2), (59.5, -3.4), (51.5, -2.4), (43, -4.4), (33, -8.8), (20, -10.6), (8, -8), (0, .5), (-5, 13), (-6.6, 28), (-5.8, 44), (-9.6, 61)]  # the line of the wall, from the suburb round to the north-west
_DK = [1, 1, .92, .6, .58, .5, .42, .32, .26, .22, .18, .14, .1, .05]; _BK = [0, 0, 0, .1, .45, .6, .4, .45, .8, .7, .62, .55, .5, .45]  # how deep the ditch still is there, and how high the bank left behind
_W0, _W1 = np.array(OLDW[:-1]), np.array(OLDW[1:]); _WD = _W1 - _W0; _WL = np.hypot(*_WD.T)
def wall_d(x, y):  # metres from the line of the wall (minus on the city side), and how far along it, in corners
    x, y = np.asarray(x, float), np.asarray(y, float); best, sg, at = np.full(x.shape, 1e9), np.zeros(x.shape), np.zeros(x.shape)
    for i, ((ax, ay), (dx, dy), L) in enumerate(zip(_W0, _WD, _WL)):
        t = np.clip(((x - ax) * dx + (y - ay) * dy) / L ** 2, 0, 1); d = np.hypot(x - ax - t * dx, y - ay - t * dy); c = d < best - 1e-9; best = np.where(c, d, best); sg = np.where(c, np.sign(dx * (y - ay) - dy * (x - ax)), sg); at = np.where(c, i + t, at)
    return best * sg, at
def _near(x, y):  # wall_d for a single point, quicker
    t = np.clip(((x - _W0[:, 0]) * _WD[:, 0] + (y - _W0[:, 1]) * _WD[:, 1]) / _WL ** 2, 0, 1); ex, ey = x - _W0[:, 0] - t * _WD[:, 0], y - _W0[:, 1] - t * _WD[:, 1]; d = np.hypot(ex, ey); i = int(d.argmin()); return float(d[i] * np.sign(_WD[i, 0] * ey[i] - _WD[i, 1] * ex[i])), i + float(t[i])
SHORTCUT = [(43, -30), (45.6, -15), (47.2, -4), (47.4, 6), (47.2, 18), (49.4, 34), (51.8, 46), (51.8, 60)]  # the road through the breach
def scant_h(x, y):
    d, a = wall_d(x, y) if np.ndim(x) else _near(x, y); I = np.arange(len(OLDW)); k, b = np.interp(a, I, _DK), np.interp(a, I, _BK); q = np.clip(np.minimum((d - 4) / 2.6, (14 - d) / 2.6), 0, 1); soft = q * q * (3 - 2 * q); k = k * np.where(np.asarray(y) < 1, np.clip((np.abs(x - np.interp(y, [p[1] for p in SHORTCUT], [p[0] for p in SHORTCUT])) - 2.4) / 2.6, 0, 1), 1.); return DBED * k * (q * k + soft * (1 - k)) + b * np.exp(-(d / 2.3) ** 2)
def height_scant(X, Y):  # in world metres. Close to the suburb it is the suburb's own ditch
    x, y = unscant(X, Y); t = S01(X, -11., -4.6); h = gn(X, Y) + float(scant_h(x, y)); return h if t == 0 else h + (out_h(X, Y) - h) * t
gz_scant = lambda x, y: height_scant(*scant_xy(x, y, math))
flat = lambda P: [(p[0], p[1], p[2] if p[2] is not None else gn(p[0], p[1])) for p in P]
_k = 50; _S = [sw(*p) for p in _spline([(-17, 57.6), (-18, 40), (-18, 20), (-14.6, 2), (-6, -14), (7, -24), (22, -28), (40, -27.4), (56, -26.4), (72, -29.6), unscant(*O_W[_k][:2])], 26)]
SC_N = flat(K_N and path(kb, (-7.5, -10.8), (FW + 3.4, -10.8)))
REGIONS.update(scant=_join(_S, [(p[0], p[1], out_h(p[0], p[1])) for p in O_W[:_k + 1][::-1]], [(p[0], p[1], out_h(p[0], p[1])) for p in _seg(O_N[0], O_W[0])[::-1]], flat(G_W[::-1]), flat(_seg(N_G[-1], G_W[0])[::-1]), SC_N[::-1], _seg(SC_N[0], _S[0])))
# ---------- Long Quarrel, east of Crown Yard: houses round the rim of the quarry that the city was cut out of
QW, QH = 80., 60.
def quarry_xy(x, y, m=np): u, v = x / 80, y / 60; Y = y - 4.4; return 179.6 + 1.5 * m.sin(Y * .062 + .5) + .5 * m.sin(Y * .17 + 2.5) + x + 2.6 * u * m.sin(y * .055 + .4) + 2. * u * v, Y + 1.5 * m.sin(x * .05 + 2.7) + .4 * m.sin(x * .17) + 3.4 * v * u
quarrel = lambda p: (*quarry_xy(p[0], p[1], math), p[2])
qy = lambda x, y: (*quarry_xy(x, y, math), None)
P1, P2 = -4.4, -8.8  # the shelf half-way down, and the bottom
RIM = [(18.4, 13.6), (30, 12.6), (44, 13.2), (55, 12.4), (64.4, 13.4), (66.4, 17.6), (64.6, 25), (65.6, 34), (63.6, 42.6), (56, 45.8), (46, 45.0), (37, 47.0), (26, 46.2), (18, 44.4), (15.6, 36), (16.8, 27), (15.4, 19)]
SHELF = [(23.6, 19.6), (34, 18.4), (46, 19.4), (57.4, 18.4), (60.4, 21), (63.4, 25.6), (64.4, 34), (62.6, 41.8), (55.6, 44.9), (46.4, 44.1), (43.6, 41.8), (36, 41.4), (27.4, 41), (22.6, 39.4), (22.0, 31), (23.4, 25)]
def _ring(P, n=6): out = _spline(P[-1:] + P + P[:2], n); return out[n:-1 - n]
def closer(P, st=.55):  # points at even steps round a closed outline
    out = []
    for a, b in zip(P, P[1:] + P[:1]): n = max(1, round(hypot(b[0] - a[0], b[1] - a[1]) / st)); out += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
    return out
RIM, SHELF = closer(_ring(RIM)), closer(_ring(SHELF)); _RA, _SA = np.array(RIM), np.array(SHELF)
def ring_d(A, x, y):  # metres inside a closed outline, minus outside. works on whole pictures
    x, y = np.asarray(x, float), np.asarray(y, float); d, c = np.full(x.shape, 1e9), np.zeros(x.shape, bool)
    for (ax, ay), (bx, by) in zip(A, np.roll(A, -1, 0)): dx, dy = bx - ax, by - ay; t = np.clip(((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy), 0, 1); d = np.minimum(d, np.hypot(x - ax - t * dx, y - ay - t * dy)); c ^= ((ay > y) != (by > y)) & (x < dx * (y - ay) / (dy or 1e-9) + ax)
    return np.where(c, d, -d)
def _s(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)
def shelf_z(x, y): return P1 * np.maximum(_s((63 - x) / 33), _s((y - 20.5) / 3))  # the cart road goes down the south side, east to west
def floor_z(x, y): return P2 - (P2 - P1) * (1 - _s((x - 26) / 26)) * _s((y - 35.6) / 1.2) * (x < 53)  # and on down along the north side, west to east
def _rd(A, x, y):  # ring_d for a single point, quicker
    B = np.roll(A, -1, 0); dx, dy = B[:, 0] - A[:, 0], B[:, 1] - A[:, 1]; t = np.clip(((x - A[:, 0]) * dx + (y - A[:, 1]) * dy) / (dx * dx + dy * dy), 0, 1); d = np.hypot(x - A[:, 0] - t * dx, y - A[:, 1] - t * dy).min()
    c = ((A[:, 1] > y) != (B[:, 1] > y)) & (x < dx * (y - A[:, 1]) / np.where(dy == 0, 1e-9, dy) + A[:, 0]); return d if c.sum() % 2 else -d
def pit(x, y): a, b = [(ring_d if np.ndim(x) else _rd)(A, x, y) for A in (_RA, _SA)]; u, v = np.clip(a / .3, 0, 1), np.clip(b / .3, 0, 1); z = shelf_z(x, y) * u; return z + (floor_z(x, y) - z) * v
def unquarrel(X, Y): return inverse(lambda a, b: quarry_xy(a, b, math), X, Y, 180., -4.)
def height_quarry(X, Y): x, y = unquarrel(X, Y); return gn(X, Y) + (float(pit(x, y)) if 14 < x < 68 and 11 < y < 49 else 0.)
gz_quarry = lambda x, y: gn(*quarry_xy(x, y, math)) + (float(pit(x, y)) if 14 < x < 68 and 11 < y < 49 else 0.)
CY_E = path(old, (175.5, -11), (175.5, 66)); _T = _seg(S3[-1], RAV_E[0])
REGIONS.update(quarry=_join(_seg(CY_E[0], qy(2, -7.6)), path(qy, (2, -7.6), (88, -7.6)), path(qy, (88, -7.6), (88, 67.4)), path(qy, (88, 67.4), (18, 67.4)), _seg(qy(18, 67.4), (*_T[-1][:2], None)), flat(_T[::-1]), CY_E[::-1]))
def even(P, st=.5):  # the same line with its points at even steps, both ends kept
    A = np.array([p[:2] for p in P], float); L = np.concatenate(([0], np.cumsum(np.hypot(*np.diff(A, axis=0).T)))); t = np.linspace(0, L[-1], max(2, round(L[-1] / st) + 1)); return list(zip(np.interp(t, L, A[:, 0]).tolist(), np.interp(t, L, A[:, 1]).tolist()))
def along(P, closed=False):  # a street front as a ruler: returns f(metres along, metres to the left) and the full length
    A = np.array(even(list(P) + ([P[0]] if closed else []), .5)); L = np.concatenate(([0], np.cumsum(np.hypot(*np.diff(A, axis=0).T)))); T = np.gradient(A, axis=0)
    if closed: T[0] = T[-1] = A[1] - A[-2]
    T /= np.hypot(*T.T)[:, None]; tot = float(L[-1]); cx, cy, tx, ty = A[:, 0], A[:, 1], T[:, 0], T[:, 1]
    def f(s, o=0.):
        k = s % tot if closed else clamp(s, 0., tot); e = 0. if closed else s - k; x, y, a, b = [float(np.interp(k, L, q)) for q in (cx, cy, tx, ty)]; l = hypot(a, b); a, b = a / l, b / l; return x + a * e - b * o, y + b * e + a * o
    return f, tot
def line_d(P):  # metres from a line (plus on its right-hand side), and how many metres along it. works on whole pictures
    A = np.array([p[:2] for p in P], float); D = A[1:] - A[:-1]; Ls = np.hypot(*D.T); L0 = np.concatenate(([0], np.cumsum(Ls)))
    ok = Ls > 0; A1, D1, L1, L2 = A[:-1][ok], D[ok], Ls[ok], L0[:-1][ok]
    def one(x, y):  # the same for a single point, all pieces of the line at once
        t = np.clip(((x - A1[:, 0]) * D1[:, 0] + (y - A1[:, 1]) * D1[:, 1]) / L1 ** 2, 0, 1); d = np.hypot(x - A1[:, 0] - t * D1[:, 0], y - A1[:, 1] - t * D1[:, 1]); i = int(np.argmax(d <= d.min() + 1e-9))
        return d[i] * (-1. if D1[i, 0] * (y - A1[i, 1]) - D1[i, 1] * (x - A1[i, 0]) > 0 else 1.), L2[i] + t[i] * L1[i]
    def f(x, y):
        if np.ndim(x) == 0 == np.ndim(y): return one(x, y)
        x, y = np.asarray(x, float), np.asarray(y, float); best, sg, at = np.full(x.shape, 1e9), np.zeros(x.shape), np.zeros(x.shape)
        for (ax, ay), (dx, dy), l, l0 in zip(A[:-1], D, Ls, L0): t = np.clip(((x - ax) * dx + (y - ay) * dy) / l ** 2, 0, 1); d = np.hypot(x - ax - t * dx, y - ay - t * dy); c = d < best - 1e-9; best = np.where(c, d, best); sg = np.where(c, np.where(dx * (y - ay) - dy * (x - ax) > 0, -1., 1.), sg); at = np.where(c, l0 + t * l, at)
        return best * sg, at
    return f
# ---------- Ringside, east of Minster Garth and south of Long Quarrel: an oval of houses built into an old arena, and the city wall bending round behind it
LW, LH = 90., 68.
def ring_xy(x, y, m=np): return x + 180 + .6 * m.sin(y * .09 + 1) + .25 * m.sin(y * .21), y - 80 + .6 * m.sin(x * .08 + 2) + .25 * m.sin(x * .19)
ringside = lambda p: (*ring_xy(p[0], p[1], math), p[2])
rg = lambda x, y: (*ring_xy(x, y, math), None)
unring = lambda X, Y: inverse(lambda a, b: ring_xy(a, b, math), X, Y, 180., -80.)
OCX, OCY, OA, OB, ODEEP = 45., 35., 31., 22.5, 9.5  # the oval: middle, half length, half width, and how deep the ring of houses is
OVAL = [(OCX + OA * cos(2 * pi * i / 120), OCY + OB * sin(2 * pi * i / 120)) for i in range(120)]
_r0 = unring(*out_xy(O_N[-1][0], -5., math)); _r1 = unring(*out_xy(O_N[-1][0] + 8, -5., math))
RWALL = even(_spline([_r0, _r1, (24, -4.6), (42, -3.4), (58, .6), (72, 8.6), (83, 21), (89.6, 37), (92, 54), (92.6, 76)], 12), 1.)  # the middle of the city wall, west to north-east
rwall_d = line_d(RWALL[::3] + RWALL[-1:]); _RK = ([0, 40, 58, 72, 86, 100, 116, 140], [1, .97, .9, .6, .78, .95, .85, .9])  # how much of the ditch is left, by metres along the wall
def ring_h(x, y): d, a = rwall_d(x, y); k = np.interp(a, *_RK); q = np.clip(np.minimum((d - 4) / 2.6, (14 - d) / 2.6), 0, 1); f = np.clip((k - .62) / .3, 0, 1); return DBED * k * (q * f + np.exp(-((d - 9) / 3.) ** 2) * q * (1 - f))
def height_ring(X, Y):
    x, y = unring(X, Y); h = gn(X, Y) + float(ring_h(x, y)); t = S01(X, 191., 184.5) if Y < -79 else 0; return h if t == 0 else h + (out_h(X, Y) - h) * t
gz_ring = lambda x, y: height_ring(*ring_xy(x, y, math))
_ek = 74; RN_S = even(_spline([unring(*O_E[_ek][:2]), (22, -28.6), (44, -27.0), (64, -21.4), (83, -10.6), (98, 5), (107, 24), (110.4, 44), (110.6, 60), (109.4, 73)], 14), .5)
_hn = lambda P: [(p[0], p[1], out_h(p[0], p[1])) for p in P]
REGIONS.update(ring=_join(_hn(O_E[_ek:_ek + 1]), [rg(*p) for p in RN_S[1:]], _seg(rg(*RN_S[-1]), qy(88, -7.6)), path(qy, (2, -7.6), (88, -7.6))[::-1], _seg(CY_E[0], qy(2, -7.6))[::-1], _seg(M_E[-1], N_M[0])[::-1], M_E[::-1], _hn(_seg(O_E[-1], O_N[-1])[::-1]), _hn(O_E[_ek:][::-1])))
# ---------- Stray Island, in the river west of Cutwater
IW, IH = 90., 100.
def isle_xy(x, y, m=np): return x - 190 + .5 * m.sin(y * .1 + .5) + .2 * m.sin(y * .23), y + 50 + .5 * m.sin(x * .09 + 1) + .15 * m.sin(x * .21)
strayisle = lambda p: (*isle_xy(p[0], p[1], math), p[2])
il = lambda x, y: (*isle_xy(x, y, math), None)
unisle = lambda X, Y: inverse(lambda a, b: isle_xy(a, b, math), X, Y, -190., 50.)
ISLE = closer(_ring([(58, 94), (50.6, 88), (43, 79), (36, 68), (31.6, 55), (31, 42), (35, 30), (44, 22.4), (55, 21), (63.4, 26), (67.4, 35), (68.4, 48), (67.4, 62), (65.4, 76), (62.6, 88)]), 1.)
_IA = np.array(ISLE); ISLETS = [(17.5, 62.0, 5.6)]  # the hermit's rock
QX = -10.4; _uncut = lambda X, Y: inverse(lambda a, b: cut_xy(a, b, math), X, Y, -94., 73.)
def shore(x, y): return _s((52 - np.asarray(x, float)) / 9) * _s((92 - np.asarray(y, float)) / 6) + (1 - _s((52 - np.asarray(x, float)) / 9)) * _s((27 - np.asarray(y, float)) / 5)  # 0 where the bank is walled, 1 where it is just mud
def isle_h(x, y):  # the island and the river bed round it
    d = (ring_d if np.ndim(x) else _rd)(_IA, x, y); w = shore(x, y); up = .75 * _s((d - 2) / 9) - .4 * w * (1 - _s(d / 4)); h = np.where(d >= 0, up, -.4 * w + (QBED + .4 * w) * _s(-d / (.3 + 5.6 * w)))
    for a, b, r in ISLETS: h = np.maximum(h, QBED + 3.1 * (1 - _s(np.hypot(np.asarray(x) - a, (np.asarray(y) - b) * 1.15) / r)))
    return h
def height_isle(X, Y):
    u, v = _uncut(X, Y)
    if u > QX: return gn(X, Y) + (QBED if in_dock(u, v) or (u < -8.9 and 27.6 < v < 33.2) else 0)  # the quay on the city's side, and the mouth of the dock
    return gn(X, Y) + float(isle_h(*unisle(X, Y)))
gz_isle = lambda x, y: height_isle(*isle_xy(x, y, math))
_s0, _n0 = unisle(*ct(QX, -4.6)[:2]), unisle(*ct(QX, 67)[:2]); RIVER = even(_spline([_n0, (84, 101), (68, 106), (48, 106), (30, 100), (16, 87), (8, 68), (5, 47), (8, 27), (19, 11), (38, 3), (58, 1.6), (75, 6), _s0], 12), .5)  # the far edge of the water
QUAY = path(ct, (QX, 67), (QX, 33.2)) + path(ct, (QX, 33.2), (-7.5, 33.2)); QUAY2 = path(ct, (-7.5, 27.6), (QX, 27.6)) + path(ct, (QX, 27.6), (QX, -4.6))
_wedge = [il(*p) for p in RIVER]
REGIONS.update(isle=_join(C_W[::-1], _seg(C_W[0], ct(QX, 67)), _wedge[1:-1], _seg(ct(QX, -4.6), C_W[-1])), river=_join([(p[0], p[1], None) for p in QUAY[::-1]], _wedge[1:-1], [(p[0], p[1], None) for p in QUAY2[::-1]]))
# ---------- Tumblewater, a hill north of Millrace. The mill stream comes down it in jumps; one road climbs it in three legs, with a row of houses above each
TX0 = -34.
TUM_S = _join(C_N[:67][::-1], _seg(M_[-1], C_N[0])[::-1], MILL_N[::-1], _seg(RAV_W[-1], MILL_E[-1])[::-1])  # its foot: the street it shares with Cutwater, Millrace and the square, west to east
_tx = np.arange(-60., 121., 1.); _ty = np.interp(_tx, [p[0] for p in TUM_S], [p[1] for p in TUM_S]); _tk = np.exp(-(np.arange(-9, 10) / 3.4) ** 2); _ty = np.convolve(np.pad(_ty, 9, 'edge'), _tk / _tk.sum(), 'valid')
def tum_xy(x, y, m=np): k = np.clip(y / 95, 0, 1); return x + TX0 + 1.3 * m.sin(y * .055) + .3 * m.sin(y * .19), y + 142 + (np.interp(x + TX0, _tx, _ty) - 142) * (1 - .8 * k)
tumble = lambda p: (*(float(v) for v in tum_xy(p[0], p[1], math)), p[2])
tm = lambda x, y: (*(float(v) for v in tum_xy(x, y, math)), None)
untum = lambda X, Y: inverse(lambda a, b: tum_xy(a, b, math), X, Y, TX0, 142., 24)
tw0 = lambda x: 12.8 + .9 * np.sin(np.asarray(x) * .055 + .6) + .4 * np.sin(np.asarray(x) * .13 + 2)  # the three retaining walls, by metres east: the road runs along the top of each
tw1 = lambda x: tw0(x) + 15.4 + 5.5 * ((np.asarray(x) - 58) / 55) ** 2 + .5 * np.sin(np.asarray(x) * .09)
tw2 = lambda x: tw1(x) + 15.4 + 4.5 * ((np.asarray(x) - 58) / 55) ** 2 + .5 * np.sin(np.asarray(x) * .08 + 2)
tha = lambda x: 4.4 * np.clip((108 - np.asarray(x)) / 96, 0, 1)  # how high the road is on each leg: up to the west, round, up to the east, round, up to the west
thb = lambda x: 4.4 + 4.2 * np.clip((np.asarray(x) - 12) / 88, 0, 1)
thc = lambda x: 8.6 + 4.0 * np.clip((100 - np.asarray(x)) / 62, 0, 1)
_tj = [untum(*ml(*p)[:2]) for p in ((49.55, 68.5), (49.6, 70))]
TSTREAM = _spline(_tj + [(89.8, 7), (86.6, 13), (82.6, 20), (78.4, 27), (74.6, 34), (71.4, 41), (67.6, 48), (63.4, 56), (59.6, 63.4)], 8); tstream_d = line_d(TSTREAM)
TPOND = (55.4, 70.4, 8.6, 6.2)  # middle, half length, half width
_ax = [float(np.interp(0, [p[1] - float(w(p[0])) for p in TSTREAM], [p[0] for p in TSTREAM])) for w in (tw0, tw1, tw2)]  # where it goes over each wall
TLEV = [WATER + .32, float(tha(_ax[0])) - .75, float(thb(_ax[1])) - .75, float(thc(_ax[2])) - .75, float(thc(55)) - .45]; TBED = [BED] + [v - .8 for v in TLEV[1:4]] + [TLEV[4] - 1.1]
TUM_O = [(122.25, 0), (125.6, 6), (128, 22), (126, 42), (118, 61), (102, 76), (80, 87), (56, 92), (32, 89.4), (11, 80), (-5, 64), (-13, 44), (-13, 22), (-6, 6)]
_to = [tm(*p) for p in even(_spline([untum(*TUM_S[-1][:2])] + TUM_O[1:] + [untum(*TUM_S[0][:2])], 12), .5)]
REGIONS.update(tum=_join(TUM_S, _to[1:-1])); _TA = np.array([untum(*p[:2]) for p in REGIONS['tum']][::2])
def tpond(x, y): u, v = (np.asarray(x) - TPOND[0]) / TPOND[2], (np.asarray(y) - TPOND[1]) / TPOND[3]; return np.hypot(u, v) * (1 + .06 * np.sin(3 * np.arctan2(v, u) + 1))
def tstrip(x, y): return (np.asarray(y) > tw0(x)).astype(int) + (np.asarray(y) > tw1(x)) + (np.asarray(y) > tw2(x))
def tum_h(x, y, wet=True):  # height above the street at its foot
    x, y = np.asarray(x, float), np.asarray(y, float); k = tstrip(x, y); h = np.choose(k, [np.zeros_like(x), tha(x), thb(x), thc(x)]); d = ring_d(_TA, x, y) if np.ndim(x) else _rd(_TA, float(x), float(y))
    h = h + 1.7 * np.exp(-(((x - 27) / 7) ** 2 + ((y - 70) / 6) ** 2)); h = np.minimum(h, np.maximum(.92 * (d - .4), 0))
    if wet: s = np.abs(tstream_d(x, y)[0]); p = tpond(x, y); h = np.where((s < 2.12) & (p > 1) & (y < 66), np.choose(k, TBED[:4]), h); h = np.where(p < 1, TBED[4] + .5 * np.clip((p - .8) / .2, 0, 1), h)
    return h
def height_tum(X, Y):
    x, y = untum(X, Y); h = float(tum_h(x, y)); a, b = inverse(lambda p, q: mill_xy(p, q, math), X, Y, -8., 73.6) if y < 6 and 78 < x < 102 else (0, 0); return gn(X, Y) + (BED if b and 66 < b < 71 and stream_d(a, b) < 2.12 else h)
gz_tum = lambda x, y: height_tum(*tum_xy(x, y, math))
# ---------- Snailsway, between Ravenscroft and Long Quarrel: one lane, coiled up like a shell. x and y are metres from the middle
NX0, NY0 = 219.5, 112.
def snail_xy(x, y, m=np): return x + NX0 + .5 * m.sin(y * .1 + .5), y + NY0 + .5 * m.sin(x * .09 + 1)
snailsway = lambda p: (*snail_xy(p[0], p[1], math), p[2])
sn = lambda x, y: (*snail_xy(x, y, math), None)
unsnail = lambda X, Y: inverse(lambda a, b: snail_xy(a, b, math), X, Y, NX0, NY0)
NA0, NR0, NP, NBAND, NHALF, NEND = math.radians(250), 35.4, 13.7, 6.85, 4.5, 2.15  # where the lane starts (an angle, and metres from the middle), how far in it comes with each turn, how far outside it the houses stand, half their depth, and how many turns there are
def coil(t, o=0.): r = NR0 - NP * t + o + .35 * sin(t * 17) ; a = NA0 + 2 * pi * t; return cos(a) * r, sin(a) * r  # t in turns, o metres outwards from the middle of the lane
def coil_d(x, y):  # the nearest turn of the lane: metres outwards from its middle, and how many turns in. works on whole pictures
    x, y = np.asarray(x, float), np.asarray(y, float); r = np.hypot(x, y); a = np.mod(np.arctan2(y, x) - NA0, 2 * np.pi) / (2 * np.pi); best, at = np.full(x.shape, 1e9), np.zeros(x.shape)
    for k in range(3): t = a + k; d = r - (NR0 - NP * t + .35 * np.sin(t * 17)); c = (np.abs(d) < np.abs(best)) & (t < 2.3); best = np.where(c, d, best); at = np.where(c, t, at)
    return best, at
NTOP = 2.6
def snail_h(x, y): r = np.hypot(np.asarray(x, float), np.asarray(y, float)); return NTOP * _s((45.5 - r) / 36)
def height_snail(X, Y): return gn(X, Y) + float(snail_h(*unsnail(X, Y)))
gz_snail = lambda x, y: height_snail(*snail_xy(x, y, math))
_ne = path(qy, (18, 67.4), (88, 67.4)); _no = even(_spline([unsnail(*_ne[-1][:2]), (55.4, -34), (53.6, -16), (49.6, 0), (46.6, 14), (39.6, 28), (28, 38.6), (12, 45), (-6, 46), (-22, 43), (-34, 38), unsnail(*RAV_E[-1][:2])], 12), .5)
REGIONS.update(snail=_join(_seg(_ne[0], (*RAV_E[0][:2], None))[::-1], _ne, [sn(*p) for p in _no[1:-1]], RAV_E[::-1]))
_idx = lambda P, x, y: min(range(len(P)), key=lambda i: hypot(P[i][0] - x, P[i][1] - y))
# ---------- Tallboys, the notch between Ravenscroft, Tumblewater and Snailsway. This block and the next are laid out straight in world metres
AH, AW = 66., 118.
asis = lambda p: p
_kt = _idx(_to, 93.2, 181.5); T_E = _to[:_kt + 1]; _sl = REGIONS['snail']; _j0, _j1 = _idx(_sl, 199.9, 155.4), _idx(_sl, *RAV_N[0][:2]); A_S = RAV_N[::-1]; A_E = _sl[_j0:_j1 + 1][::-1]  # its shared edges: Tumblewater south to north, Ravenscroft west to east, Snailsway going north-east
_tn = even(_spline([A_E[-1][:2], (205.4, 161), (207, 169), (203.6, 178.6), (196, 187.4), (185, 194.4), (171, 199.6), (155, 202.6), (137, 203.6), (120, 201.6), (106, 196.6), (97, 189.4), T_E[-1][:2]], 12), .5)
REGIONS.update(tall=_join(A_S, A_E, [(*p, None) for p in _tn[1:-1]], T_E[::-1])); _AA = np.array([p[:2] for p in REGIONS['tall']][::2])
height_tall = gn
ALANE = [(98.2, 157.4), (106, 160.2), (116, 162.6), (126, 163.8), (136, 165.6), (146, 167.8), (156, 168.2), (166, 166.4), (176, 164.6), (186, 165.0), (195, 166.6), (203, 167.6)]  # Craning Lane, west to east
A_FS = even([(x, y + 1.3) for x, y, *_ in A_S if 95 < x < 174], .5)  # house fronts on the street shared with Ravenscroft
A_FN = even(_spline([(196.5, 180.2), (188, 187.6), (177, 193.0), (164, 197.0), (150, 199.2), (136, 199.6), (121, 197.6), (108.6, 192.8), (100.6, 185.4)], 12), .5)  # and on the lane round the back, east to west
# ---------- Longstride, the river south of Stray Island and the crooked bridge over it, with houses on
_ki, _kj = _idx(REGIONS['isle'], -172.7, 63.3), _idx(REGIONS['isle'], -103.8007, 66.29008); _kc, _ke = _idx(REGIONS['cut'], -100.948, 66.407), _idx(REGIONS['cut'], -103.867, 64.501); _km = _idx(REGIONS['mound'], -104.284, 64.228); _kn = _idx(REGIONS['scant'], -95.954, -12.451)
_hi = lambda P, H_: [(p[0], p[1], p[2] if p[2] is not None else H_(p[0], p[1])) for p in P]
P_K = REGIONS['mound'][_km:][::-1]; P_S = _hi(REGIONS['scant'][_kn:] + REGIONS['scant'][:1], height_scant)[::-1]; P_I = _hi(REGIONS['isle'][_ki:] , height_isle)  # shared edges: Kingsbarrow south to north, Scantwall west to east, the island's water west to east
_sw = even(_spline([P_I[0][:2], (-179.5, 61.4), (-190, 56), (-199, 46), (-204, 33), (-205, 18), (-202, 2), (-195.6, -10.6), (-186, -20.4), (-174, -27), (-159, -30.6), (-143, -31.4), (-129, -28.8), (-119.4, -23.4), P_S[0][:2]], 12), .5)  # the free edge, round by the west
_q0 = _idx(_sw, -124, -27.4); _f0 = _idx(_sw, -180.4, -23.8)
QL = even(_spline([(-103.8007, 66.29008), (-107.35, 61.9), (-110.2, 57), (-111, 51.6), (-110, 46), (-108.8, 40), (-108, 35), (-108, 30), (-107.8, 24), (-107.4, 18), (-106.4, 12), (-104.6, 6), (-103.6, 0), (-104.4, -5), (-107.4, -9.6), (-112.6, -13.6), (-118.2, -18), (-122, -23), _sw[_q0]], 10), .5)  # the quay on the city's side, north to south
FB = even(_spline([P_I[0][:2], (-171.4, 57), (-169.6, 48), (-168, 38), (-167.4, 28), (-168.6, 16), (-171, 4), (-174, -8), (-177.6, -17), _sw[_f0]], 10), .5)  # where the river bed ends and the far bank begins to rise
REGIONS.update(span=_join(P_S, P_K, [(p[0], p[1], None) for p in REGIONS['cut'][_kc + 1:_ke + 1][::-1]], REGIONS['isle'][:1], P_I[::-1], [(*p, None) for p in _sw[1:-1]]))
_ql_d, _fb_d, _ps_d = line_d(QL[::2] + QL[-1:]), line_d(FB[::2] + FB[-1:]), line_d([p[:2] for p in P_S])
def span_parts(X, Y): return _ql_d(X, Y)[0], _fb_d(X, Y)[0]  # metres out from the quay over the water, and metres up the far bank
def height_span(X, Y):
    q, f = (float(v) for v in span_parts(X, Y)); h = gn(X, Y)
    if q <= 0: t = S01(abs(float(_ps_d(X, Y)[0])), 5., .3) if Y < -5 and X > -116 else 0.; return h + (height_scant(X, Y) - h) * t if t else h
    return h + QBED + (float(_s(f / 8.4)) * (.62 - QBED) + .3 * nz(X * .12, Y * .12, 7) * S01(f, 6, 12) if f > 0 else 0.)
_fo = [(p[0] + (b[1] - a[1]) / l * 5.6 * S01(i, 0, 12) , p[1] - (b[0] - a[0]) / l * 5.6 * S01(i, 0, 12)) for i, p in enumerate(FB) for a, b in [(FB[max(i - 1, 0)], FB[min(i + 1, len(FB) - 1)])] for l in [hypot(b[0] - a[0], b[1] - a[1])]]
_f1 = _idx(_sw, *_fo[-1]); REGIONS.update(reach=_join([(*p, None) for p in FB[:1]], [(p[0], p[1], None) for p in _fo[1:-1]], [(*p, None) for p in _sw[_f1:_q0 + 1]], [(*p, None) for p in QL[:-1][::-1]], [(p[0], p[1], None) for p in P_I[1:_kj - _ki][::-1]]))
BR = [(-94.6, 20.6), (-101, 20.4), (-108, 20.8), (-116, 22.8), (-124, 26.0), (-131, 28.2), (-137.6, 27.4), (-143.4, 24.0), (-150, 22.4), (-158, 23.4), (-166, 26.2), (-174, 29.0), (-182, 30.4), (-190, 30.2), (-198, 28.4)]  # the middle of the road over the bridge, going west
# ---------- Farewell, the suburb outside the queen's gate, east of Long Quarrel. The city wall runs on north from Ringside and gives up behind it. Laid out straight in world metres
_rg_, _qr_, _sn_ = REGIONS['ring'], REGIONS['quarry'], REGIONS['snail']; _c0 = _idx(_qr_, *qy(88, -7.6)[:2]); _c1 = _idx(_qr_, *qy(88, 67.4)[:2]); _s0 = _idx(_sn_, *_qr_[_c1][:2]); _s1 = _idx(_sn_, 274.9, 79.6); _r1 = _idx(_rg_, *_qr_[_c0][:2]); _r0 = _idx(_rg_, 289.8, -36.8)
F_S, F_Q, F_R = _hi(_sn_[_s0:_s1 + 1], height_snail)[::-1], _hi(_qr_[_c0:_c1 + 1], height_quarry)[::-1], _hi(_rg_[_r0:_r1 + 1], height_ring)[::-1]  # shared edges, all running south: Snailsway, Long Quarrel, then Ringside
_fe = even(_spline([F_R[-1][:2], (296, -40.6), (308, -42.4), (322, -39.6), (338, -35.6), (354, -34), (367, -29.4), (376, -20), (380.4, -8), (379, 5), (373, 18), (365, 32), (359, 47), (354.6, 62), (346, 75), (333, 83.4), (317, 87.6), (300, 88.4), (285, 85.6), F_S[0][:2]], 12), .5)
REGIONS.update(fare=_join(F_S, F_Q, F_R, [(*p, None) for p in _fe[1:-1]])); _FA = np.array([p[:2] for p in REGIONS['fare']][::2])
WALL_E = even(_spline([ring_xy(*along(RWALL)[0](s), math) for s in (100, 110, 120, 130, 138.5)] + [(273.9, 0), (275.6, 10), (277.2, 24), (277.2, 38), (275.2, 50), (272.4, 61)], 12), .5)  # the middle of the city wall, south to north
wall_e = line_d(WALL_E[::2] + WALL_E[-1:]); W_E0 = float(wall_e(273.2, -10.42)[1])  # and where on it Ringside stops
_ED = ([0, 16, 38, 60, 84, 93], [.85, .85, .9, .95, .95, 0])
def moat(X, Y):  # the ditch in front of it, here called a moat
    d, a = wall_e(X, Y); k = np.interp(a, *_ED); wd = 14 + .6 * np.exp(-((a - 78) / 9.) ** 2); q = np.clip(np.minimum((d - 4) / 2.6, (wd - d) / 2.6), 0, 1); return DBED * k * q
def height_fare(X, Y): e = S01(X, 330, 344); return gn(X, Y) + float(moat(X, Y)) + (1.7 * exp(-((X - 352) / 8.) ** 2 - ((Y - 45) / 11.) ** 2) * e if e else 0.)
HROAD = [(266, -7.2), (270, -6.2), (274, -5.2), (289, -5.0), (300, -4.4), (312, -1.6), (323, 2.0), (331.5, 4.2)]  # the high road, from the market street through the gate to the fork
EROAD = [(331.5, 4.2), (342, 3.0), (353, -2.6), (365, -9.2), (380, -13.4)]; NROAD = [(331.5, 4.2), (335.4, 15), (336.4, 29), (332.6, 44), (326.4, 58), (322.6, 72), (321.6, 87.6)]  # and on, two ways
SLANE = [(299.4, -4.4), (300.0, 8), (301.4, 20), (302.6, 34), (306.4, 46.4), (315, 54), (327.4, 56)]  # the lane along the moat
def bounds(k, pad=.5): P = np.array([p[:2] for p in REGIONS[k]]); lo, hi = P.min(0) - pad, P.max(0) + pad; return float(lo[0]), float(lo[1]), float(hi[0]), float(hi[1])

def region_mesh(name, key, mat, coll, st, seam=None, lines=(), water=False):
    """ground inside an outline: a fine net for the full model, a coarse one for the light model. Both keep every point of the outline, so that light and full neighbours meet without gaps"""
    from lib import Mesh
    from mathutils.geometry import delaunay_2d_cdt
    from mathutils import Vector
    m = Mesh(name, coll=coll); m.w = lambda p: p; m.hush = 1; P = REGIONS[key]; x0, y0, x1, y1 = bounds(key); uv = lambda x, y: ((x - x0) / (x1 - x0), (y - y0) / (y1 - y0)); A = np.array([p[:2] for p in P])
    def inside(X, Y):
        c = np.zeros(X.shape, bool); a, b = A, np.roll(A, -1, 0)
        for (xa, ya), (xb, yb) in zip(a, b): c ^= ((ya > Y) != (yb > Y)) & (X < (xb - xa) * (Y - ya) / ((yb - ya) or 1e-9) + xa)
        return c
    def net(out, step, put, face, ln):
        gx, gy = np.meshgrid(np.arange(x0, x1, step), np.arange(y0, y1, step)); gx = gx + (np.arange(gx.shape[0]) % 2)[:, None] * step / 2; ok = inside(gx, gy); G = np.stack([gx[ok], gy[ok]], 1); B = np.array([p[:2] for p in out] + [q for l in ln for q in l]); near = np.zeros(len(G), bool)
        for i in range(0, len(B), 200): near |= (((G[:, None] - B[None, i:i + 200]) ** 2).sum(2) < (step * .55) ** 2).any(1)
        G = G[~near]; V = [Vector(p[:2]) for p in out]; n = len(V); E = [(i, (i + 1) % n) for i in range(n)]
        for l in ln: k = len(V); V += [Vector(q) for q in l]; E += [(k + i, k + i + 1) for i in range(len(l) - 1)]
        V += [Vector(q) for q in G]; vo, _, fo, vi, _, _ = delaunay_2d_cdt(V, E, [list(range(n))], 1, 1e-4); ids = [put(v.x, v.y, next((out[j][2] for j in o if j < n), None)) for v, o in zip(vo, vi)]; [face([ids[i] for i in f]) for f in fo]
    H_ = seam or gn; z = lambda x, y, h: h if h is not None else H_(x, y)
    net(P, st, lambda x, y, h: m.p((x, y, z(x, y, h)), uv(x, y)), lambda f: m.q(f, mat), lines)
    net(P, 5., lambda x, y, h: m.lw((x, y, z(x, y, h)), uv(x, y), (1, 1, 1)), lambda f: m.lq(f, mat), [l[::3] + l[-1:] for l in lines])
    return m
def skirt(name, key, coll, H_=gn, deep=1.5):
    from lib import Mesh, mul, H
    b = Mesh(name, coll=coll); b.w = lambda p: p; b.hush = 1; P = REGIONS[key]; P = P + P[:1]; cs = ['6a5844', '57483a', '4a4038', '3c342d']; Z = [p[2] if p[2] is not None else H_(p[0], p[1]) for p in P]
    rows = [[b.p((x, y, z if k == 0 else min(z, 0) * .6 - deep / 3 * k - .12 * nz(x * 1.4, y * 1.4, k)), (i * .2, k * (.2 if deep < 5 else deep / 7.5)), mul(H(cs[k]), .75 + .5 * nz(x * 2, y * 2, k * 3))) for i, ((x, y, _), z) in enumerate(zip(P, Z))] for k in range(4)]
    for p, q in zip(rows, rows[1:]): [b.q([q[i], q[i + 1], p[i + 1], p[i]], 'stone') for i in range(len(P) - 1)]
    I = sorted({*range(0, len(P), 6), len(P) - 1}); [b.lq([b.cp(k) for k in (rows[3][i], rows[3][j], rows[0][j], rows[0][i])], 'stone') for i, j in zip(I, I[1:])]
