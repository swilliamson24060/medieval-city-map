# Generates every texture used by the model. Run:  blender -b --python textures.py
import bpy, numpy as np, os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'textures')
rng = np.random.default_rng(11)

def fbm(h, w, beta=2.0, lo=1, sx=1.0, sy=1.0):
    """tileable fractal noise in 0..1; sx/sy stretch it"""
    fy = np.fft.fftfreq(h)[:, None] * h * sy; fx = np.fft.rfftfreq(w)[None] * w * sx
    f = np.sqrt(fx * fx + fy * fy); f[0, 0] = 1
    a = np.where(f < lo, 0, f ** (-beta / 2 - .5)); s = np.fft.rfft2(rng.standard_normal((h, w))) * a; s[0, 0] = 0
    n = np.fft.irfft2(s, (h, w)); n = (n - n.mean()) / n.std(); return np.clip(.5 + n * .2, 0, 1).astype(np.float32)

def cells(h, w, ny, nx, jit=.42, stag=0.0, wx=None, wy=None):
    """tileable jittered cells: distance to nearest, gap to second nearest, id noise"""
    px = rng.random((ny, nx)).astype(np.float32); py = rng.random((ny, nx)).astype(np.float32); idn = rng.random((ny, nx)).astype(np.float32)
    y = (np.arange(h, dtype=np.float32) + .5)[:, None] * ny / h; x = (np.arange(w, dtype=np.float32) + .5)[None] * nx / w
    y = np.broadcast_to(y, (h, w)) + (0 if wy is None else wy); x = np.broadcast_to(x, (h, w)) + (0 if wx is None else wx)
    cy = np.floor(y).astype(np.int32); f1 = np.full((h, w), 9, np.float32); f2 = f1.copy(); ident = np.zeros((h, w), np.float32)
    for dy in (-1, 0, 1):
        ry = cy + dy; off = stag * (ry % 2); cx = np.floor(x - off).astype(np.int32)
        for dx in (-1, 0, 1):
            rx = cx + dx; a, b = ry % ny, rx % nx
            d = np.hypot(rx + off + .5 + (px[a, b] - .5) * 2 * jit - x, ry + .5 + (py[a, b] - .5) * 2 * jit - y); m = d < f1
            f2 = np.where(m, f1, np.minimum(f2, d)); ident = np.where(m, idn[a, b], ident); f1 = np.where(m, d, f1)
    return f1, f2 - f1, ident

S = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
rgb = lambda *c: np.array(c, np.float32)[None, None] / 255
mix = lambda a, b, t: a + (b - a) * t[..., None]
def save(name, c, height=None, k=2.0, q=88):
    def w(n, a, cs):
        h, wd = a.shape[:2]; im = bpy.data.images.new(n, wd, h); im.colorspace_settings.name = cs
        p = np.ones((h, wd, 4), np.float32); p[..., :3] = np.clip(a, 0, 1)[::-1]; im.pixels.foreach_set(p.ravel()); im.filepath_raw = os.path.join(OUT, n + '.jpg'); im.file_format = 'JPEG'; im.save(quality=q)
    w(name, c, 'sRGB')
    if height is not None:
        dx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * k * height.shape[1] / 512; dy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * k * height.shape[1] / 512
        n = np.stack([-dx, dy, np.ones_like(dx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); w(name + '_n', n * .5 + .5, 'Non-Color')

N = 1024
one = lambda: np.ones((N, N), np.float32)
# limewashed plaster (3 m): blotches, hairline cracks, places rubbed to the daub
a, b, c = fbm(N, N, 2.2, 2), fbm(N, N, 1.4, 8), fbm(N, N, .6, 60); _, e, _ = cells(N, N, 5, 5, .48, wx=(a - .5) * 1.6, wy=(b - .5) * 1.2)
crack = (1 - S(e, .0, .018)) * S(fbm(N, N, 2, 2), .45, .62); worn = S(a * .7 + b * .3, .60, .70)
col = mix(rgb(222, 215, 200) * (.86 + .28 * b)[..., None], rgb(176, 152, 120), worn * .75) * (1 - .55 * crack)[..., None] * (.94 + .12 * c)[..., None]
run = S(fbm(N, N, 1.0, 5, 1, 9), .5, .78) * S(fbm(N, N, 2, 2), .3, .6); col = mix(col, rgb(92, 82, 66), run * .5); col = mix(col, rgb(112, 110, 84), S(fbm(N, N, 2.4, 2), .56, .8) * .4)
save('plaster', col, b * .35 + c * .10 - worn * .16 - crack * .3, 2.2)
# rubble stone (2.5 m)
wv = (fbm(N, N, 3.6, 3) - .5); f, e, i = cells(N, N, 11, 7, .34, .5, wx=wv * .9, wy=np.roll(wv, 300, 0) * .7); s = S(e, .03, .2)
b, c, d = fbm(N, N, 1.5, 6), fbm(N, N, .7, 50), fbm(N, N, 2.4, 2)
col = rgb(196, 189, 176) * (.66 + .42 * i + .22 * (b - .5) + .2 * (c - .5))[..., None] * (1 + (np.stack([i * 7 % 1, i * 13 % 1, i * 29 % 1], -1) - .5) * .035)
col = mix(rgb(118, 106, 90) * (.8 + .4 * c)[..., None], col, s); col = mix(col, rgb(104, 108, 70), S(d, .64, .85) * .4)
save('stone', col, s * (.55 + .3 * i) + b * .2 + c * .06, 3.0)
# brick (1.2 m)
y, x = np.mgrid[0:N, 0:N].astype(np.float32) / N; wob = (fbm(N, N, 2, 4) - .5); r = np.floor(y * 16 + wob * .25); fx = (x * 5 + (r % 2) * .5 + np.roll(wob, 99, 1) * .2) % 1; fy = (y * 16 + wob * .25) % 1
bid = ((np.sin(r * 12.99 + np.floor((x * 5 + (r % 2) * .5) % 5) * 78.2) * 43758.5) % 1); s = S(np.minimum(np.minimum(fx, 1 - fx) * 3.2, np.minimum(fy, 1 - fy)), .05, .16) * S(fbm(N, N, 1, 20), .18, .3); c = fbm(N, N, .8, 30)
col = mix(rgb(150, 138, 122), mix(rgb(134, 84, 66), rgb(104, 68, 56), bid) * (.7 + .6 * c)[..., None], s); col = mix(col, rgb(70, 62, 54), S(fbm(N, N, 2, 2), .55, .8) * .5)
save('brick', col, s * .6 + c * .2, 3.0)
# weathered oak, grain along v (1 m)
g = fbm(N, N, 1.1, 6, 1, 14); g2 = fbm(N, N, .5, 40, 1, 30); k = fbm(N, N, 2, 2, 1, 4); sp = S(fbm(N, N, 1.2, 10, 1, 24), .67, .74)
col = mix(rgb(186, 172, 152), rgb(128, 108, 86), S(g, .3, .7)) * (.84 + .3 * g2)[..., None]; col = mix(col, rgb(150, 150, 144), S(k, .5, .75) * .5) * (1 - .6 * sp)[..., None]
save('wood', col, g * .5 + g2 * .25 - sp * .6, 2.4)
# fired clay, also slate and shingle by tint (1 m)
b, c, d = fbm(N, N, 1.8, 3), fbm(N, N, .6, 40), fbm(N, N, 1.2, 14); li = S(d, .68, .74)
col = rgb(206, 200, 194) * (.7 + .4 * b + .2 * (c - .5))[..., None]; col = mix(col, rgb(196, 196, 160), li * .5); col = mix(col, rgb(84, 80, 60), S(fbm(N, N, 2, 3), .6, .8) * .5)
save('tile', col, b * .3 + c * .15 + li * .12, 2.0)
# thatch, straw runs along v (1.5 m)
g = fbm(N, N, .55, 30, 1, 12); g2 = fbm(N, N, 1.4, 5, 1, 3); lay = (y * 5 + (g2 - .5) * .9) % 1
col = mix(rgb(120, 104, 78), rgb(206, 190, 152), S(g, .25, .75)) * (.72 + .3 * lay + .25 * (g2 - .5))[..., None]
save('thatch', col, g * .7 + lay * .5, 3.0)
# foliage (1 m) and coarse cloth (1 m)
f, e, i = cells(N, N, 22, 22, .45); col = rgb(190, 196, 160) * (.45 + .5 * i + .35 * S(e, 0, .3) - .25 * f)[..., None]; save('leaf', col, 1 - f, 2.0)
wv = .5 + .25 * np.sin(x * 2 * np.pi * 128) + .25 * np.sin(y * 2 * np.pi * 128); b = fbm(N, N, 2, 2); col = rgb(214, 208, 196) * (.72 + .1 * wv + .36 * (b - .3))[..., None]; save('cloth', col, wv * .12 + b * .5, 2.0)

# ---------- the ground, one painting for the whole model. metres: x -7.5..87.5, y -11..66
PX = 40; GW, GH = 95 * PX, 77 * PX
X = (np.arange(GW, dtype=np.float32) / PX - 7.5)[None].repeat(GH, 0); Y = (66 - np.arange(GH, dtype=np.float32) / PX)[:, None].repeat(GW, 1)
n1, n2, n3 = fbm(GH, GW, 2.0, 3), fbm(GH, GW, 1.6, 14), fbm(GH, GW, .7, 200); n4 = fbm(GH, GW, 1.8, 7)
sm, sm2 = fbm(GH, GW, 3.6, 8), fbm(GH, GW, 3.6, 5); f, e, i = cells(GH, GW, int(77 / .30), int(95 / .28), .34, .5, wx=(sm - .5) * 3, wy=(sm2 - .5) * 3); st = S(e, .04, .26)
jx, jy = X + (sm - .5) * 4 + (n4 - .5) * 1.2, Y + (sm2 - .5) * 4 + (n1 - .5) * 1.2
box = lambda x0, y0, x1, y1, s=.5: S(jx, x0 - s, x0 + s) * (1 - S(jx, x1 - s, x1 + s)) * S(jy, y0 - s, y0 + s) * (1 - S(jy, y1 - s, y1 + s))
seg = lambda ax, ay, bx, by, wd: 1 - S(np.hypot(jx - (ax + (t := np.clip(((jx - ax) * (bx - ax) + (jy - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0, 1)) * (bx - ax)), jy - (ay + t * (by - ay))), wd * .5, wd)
court = box(0, 0, 80, 60, .1)
# where paving survives
pave = np.clip(.95 * box(-9, -12, 89, 0) + .42 * box(-9, 0, 0, 67) + .5 * box(80, 0, 89, 67) + .3 * box(-9, 60, 89, 67) + .75 * seg(36.5, 0, 38, 17, 2.4) + .6 * seg(38, 17, 38, 28, 3) + .5 * box(0, 15, 26, 21.5) + .45 * seg(27, 27.6, 55, 27.6, 1.8), 0, 1)
pave = S(pave - .62 * S(sm * .5 + n1 * .25 + n2 * .25, .36, .7), .06, .36)
grass = np.clip(box(28, 14, 59, 26.5, 1.2) * .9 + box(60, 33.4, 79, 38.6, .5) + box(56, 41, 66, 49) * .8 + box(10, 36, 13, 49) * .8 + box(27, 40, 55, 41.5) * .5, 0, 1) * S(n2 * .6 + n1 * .4, .26, .5)
paths = np.clip(seg(38, 0, 38, 28, 2.2) + seg(27, 27.6, 57, 27.6, 1.8) + seg(26, 28, 25, 48, 1.8) + seg(56, 14, 56, 48, 1.8) + seg(12, 48.5, 66, 48.5, 1.6) + seg(43, 48, 43, 60, 1.6) + seg(60, 36, 80, 36, .9) + seg(27, 15, 28, 28, 1.6), 0, 1); grass *= 1 - paths * .9
soil = box(41, 12.6, 49, 18, .2) + box(50, 11.8, 54, 18, .2) + box(57, 40, 64.6, 47, .2)
# cart ruts and the lane gutter
rut = np.zeros_like(X); wavy = (sm2 - .5) * .9
for cx, vert in ((-4.4, 1), (-2.2, 1), (83.4, 1), (85.2, 1)):
    for o in (-.62, .62): rut = np.maximum(rut, np.exp(-((X - cx - o + wavy) / .17) ** 2))
for cy, lo, hi in ((-3.6, -9, 89), (-6.4, -9, 89), (62.2, -9, 89), (18.4, -9, 26)):
    for o in (-.62, .62): rut = np.maximum(rut, np.exp(-((Y - cy - o + wavy) / .17) ** 2) * (X > lo) * (X < hi))
rut *= S(n2, .3, .5); gut = np.exp(-((Y - 63.6 + wavy * .3) / .22) ** 2) + np.exp(-((Y + 5 + wavy * .4) / .2) ** 2) * .6
mud = mix(rgb(116, 101, 83), rgb(94, 80, 64), S(n1, .2, .8)) * (.74 + .3 * n2 + .3 * (n3 - .3))[..., None]; mud = mix(mud, rgb(132, 118, 97), S(sm2, .4, .8) * .45)
stone = rgb(172, 164, 150) * (.62 + .42 * i + .2 * (n3 - .5))[..., None]; stone = mix(stone, mud, (.25 + .45 * S(n2, .45, .7)))
c = mix(mud, mix(mud * .72, stone, st), pave); hgt = mix(n2[..., None] * .3 + n3[..., None] * .12, (st * .5 + .12 * n3)[..., None], pave)[..., 0]
gr = mix(rgb(96, 98, 54), rgb(128, 118, 72), S(n1, .4, .65)) * (.55 + .8 * n3)[..., None]; c = mix(c, gr, grass * (.55 + .45 * S(n3, .3, .5))); hgt = hgt * (1 - grass * .6) + grass * n3 * .5
fur = .5 + .5 * np.sin(Y * 2 * np.pi / .9); c = mix(c, rgb(74, 56, 42) * (.7 + .4 * fur + .3 * n3)[..., None], np.clip(soil, 0, 1) * .92); hgt += np.clip(soil, 0, 1) * fur * .5
wet = S(1 - sm2 * .7 - n4 * .3, .54, .74) * (1 - grass) * (1 - .55 * pave); c *= (1 - .3 * wet)[..., None]
c *= (1 - .34 * rut * (1 - .5 * pave) - .45 * np.clip(gut, 0, 1))[..., None]; hgt -= rut * .5 + gut * .5
straw = S(fbm(GH, GW, .45, 260, 1, 4), .66, .72) * np.clip(box(8, 15, 28, 27, 1.5) + .7 * box(-6, 14, 0, 24, 2) + .5 * box(-7, -9, 87, -7, 1) + .4 * box(60, 14, 70, 22), 0, 1) * S(n4, .35, .55); c = mix(c, rgb(186, 164, 108), straw * .8); hgt += straw * .3
soot = box(62.5, 14, 69.5, 21.5, 1.4) * .5 + box(12.8, 49.8, 20, 61.5, 1.2) * .6; c = mix(c, rgb(42, 38, 35), np.clip(soot, 0, 1) * S(n2, .3, .6)); c *= (.9 + .2 * n1)[..., None]
save('ground', c * .98, None, q=86); H2 = hgt[::2, ::2]; save('ground_h', np.repeat(c[:4, :4, :1], 3, -1), None)
save('ground_nrm', np.ones((4, 4, 3), np.float32) * .5, None)
dx = np.gradient(H2, axis=1) * 5; dy = np.gradient(H2, axis=0) * 5; nn = np.stack([-dx, dy, np.ones_like(dx)], -1); nn /= np.linalg.norm(nn, axis=-1, keepdims=True)
im = bpy.data.images.new('ground_n', nn.shape[1], nn.shape[0]); im.colorspace_settings.name = 'Non-Color'; p = np.ones((*nn.shape[:2], 4), np.float32); p[..., :3] = (nn * .5 + .5)[::-1]; im.pixels.foreach_set(p.ravel()); im.filepath_raw = os.path.join(OUT, 'ground_n.jpg'); im.file_format = 'JPEG'; im.save(quality=85)
for j in ('ground_h', 'ground_nrm'): os.remove(os.path.join(OUT, j + '.jpg'))

# ---------- ground of Crown Yard, the block to the east, in its own metres: x -10..87.5. The shared street is copied from the first painting and blended across.
cA, hA = c * .98, hgt; X0 = 88.; GW2 = round(97.5 * PX)
X = (np.arange(GW2, dtype=np.float32) / PX - 10)[None].repeat(GH, 0); Y = (66 - np.arange(GH, dtype=np.float32) / PX)[:, None].repeat(GW2, 1)
n1, n2, n3, n4 = fbm(GH, GW2, 2.0, 3), fbm(GH, GW2, 1.6, 14), fbm(GH, GW2, .7, 200), fbm(GH, GW2, 1.8, 7)
sm, sm2 = fbm(GH, GW2, 3.6, 8), fbm(GH, GW2, 3.6, 5); f, e, i = cells(GH, GW2, int(77 / .30), int(97.5 / .28), .34, .5, wx=(sm - .5) * 3, wy=(sm2 - .5) * 3); st = S(e, .04, .26)
jx, jy = X + (sm - .5) * 4 + (n4 - .5) * 1.2, Y + (sm2 - .5) * 4 + (n1 - .5) * 1.2
pave = np.clip(.95 * box(-12, -12, 89, 0) + .5 * box(-12, 0, 0, 67) + .45 * box(80, 0, 89, 67) + .3 * box(-12, 60, 89, 67) + .7 * seg(40.7, 0, 38, 20, 2.6) + .5 * seg(30, 19, 46, 19, 2.0) + .7 * box(0, -1, 13, 12.5) + .45 * box(-1, 14, 9, 20) + .8 * box(61, 27, 67, 46, .8) + .35 * seg(43.5, 60, 45, 49, 2.2), 0, 1)
pave = S(pave - .62 * S(sm * .5 + n1 * .25 + n2 * .25, .36, .7), .06, .36)
ring = np.hypot(jx - 37.6, jy - 30.6)
grass = np.clip(box(12, 28, 27, 43, 1.4) + box(41, 12, 50, 19, 1) * .7 + box(28, 43, 41, 49) * .8 + box(60, 29, 66, 38) * .5 + (np.hypot(jx - 73.6, jy - 53.4) < 4) * 1. + box(46, 49, 68, 52) * .6, 0, 1) * S(n2 * .6 + n1 * .4, .26, .5)
paths = np.clip(seg(40.7, 0, 38, 20, 2.2) + (1 - S(np.abs(ring - 12.2), .6, 1.6)) + seg(24, 24, 27, 28, 2) + seg(26, 27, 24, 48, 1.7) + seg(12, 49, 45, 49, 1.6) + seg(43.5, 60, 46, 47, 2.4) + seg(19, 28, 19, 32, 1.2) + seg(48, 24, 56, 28, 1.8) + seg(49, 34, 50, 48, 1.8), 0, 1); grass *= 1 - paths * .9
soil = box(28.4, 44, 33.4, 48.6, .2) + box(35.8, 44, 40.6, 48.6, .2)
rut = np.zeros_like(X); wavy = (sm2 - .5) * .9
for cx, vert in ((-4.6, 1), (-2.8, 1), (83.4, 1), (85.2, 1)):
    for o in (-.62, .62): rut = np.maximum(rut, np.exp(-((X - cx - o + wavy) / .17) ** 2))
for cy, lo, hi in ((-3.6, -11, 89), (-6.4, -11, 89), (62.2, -11, 89), (17.4, -11, 24)):
    for o in (-.62, .62): rut = np.maximum(rut, np.exp(-((Y - cy - o + wavy) / .17) ** 2) * (X > lo) * (X < hi))
rut *= S(n2, .3, .5); gut = np.exp(-((Y - 63.6 + wavy * .3) / .22) ** 2) + np.exp(-((Y + 5 + wavy * .4) / .2) ** 2) * .6
mud = mix(rgb(116, 101, 83), rgb(94, 80, 64), S(n1, .2, .8)) * (.74 + .3 * n2 + .3 * (n3 - .3))[..., None]; mud = mix(mud, rgb(132, 118, 97), S(sm2, .4, .8) * .45)
stone = rgb(172, 164, 150) * (.62 + .42 * i + .2 * (n3 - .5))[..., None]; stone = mix(stone, mud, (.25 + .45 * S(n2, .45, .7)))
c = mix(mud, mix(mud * .72, stone, st), pave); hgt = mix(n2[..., None] * .3 + n3[..., None] * .12, (st * .5 + .12 * n3)[..., None], pave)[..., 0]
gr = mix(rgb(96, 98, 54), rgb(128, 118, 72), S(n1, .4, .65)) * (.55 + .8 * n3)[..., None]; c = mix(c, gr, grass * (.55 + .45 * S(n3, .3, .5))); hgt = hgt * (1 - grass * .6) + grass * n3 * .5
fur = .5 + .5 * np.sin(Y * 2 * np.pi / .9); c = mix(c, rgb(74, 56, 42) * (.7 + .4 * fur + .3 * n3)[..., None], np.clip(soil, 0, 1) * .92); hgt += np.clip(soil, 0, 1) * fur * .5
c = mix(c, rgb(176, 168, 150) * (.7 + .4 * n3)[..., None], np.clip(box(51, 14, 66, 27.5, 1.6), 0, 1) * S(n2 * .5 + n4 * .5, .34, .62) * .62)  # stone dust
for k, (col, dx_, dy_, r_) in enumerate((((112, 44, 40), 52.4, 40.6, 2.3), ((46, 66, 100), 55.3, 41.8, 2.2), ((158, 122, 48), 52, 44, 2.0), ((66, 88, 56), 55, 45, 2.0), ((86, 58, 98), 58, 43.2, 2.2), ((118, 72, 50), 58.4, 40.2, 1.8))): c = mix(c, rgb(*col) * (.6 + .6 * n3)[..., None], (1 - S(np.hypot(jx - dx_, jy - dy_), r_ * .6, r_ * 1.25)) * S(n4, .3, .6) * .75)
drain = (1 - S(np.abs(jx - 47 - (sm - .5) * 3 - (jy - 47) * -.2), .12, .5)) * S(jy, 45, 47) * (1 - S(jy, 62, 63.4)); c = mix(c, rgb(104, 46, 44) * (.7 + .4 * n3)[..., None], drain * .7)
wet = S(1 - sm2 * .7 - n4 * .3, .54, .74) * (1 - grass) * (1 - .55 * pave); c *= (1 - .3 * wet)[..., None]
c *= (1 - .34 * rut * (1 - .5 * pave) - .45 * np.clip(gut, 0, 1))[..., None]; hgt -= rut * .5 + gut * .5
straw = S(fbm(GH, GW2, .45, 260, 1, 4), .66, .72) * np.clip(box(7, 15, 26, 28, 1.5) + .7 * box(-6, 14, 0, 21, 2) + .5 * box(-9, -9, 87, -7, 1) + .6 * box(0, 0, 13, 12, .5), 0, 1) * S(n4, .35, .55); c = mix(c, rgb(186, 164, 108), straw * .8); hgt += straw * .3
soot = np.clip(1 - S(np.hypot(jx - 69, jy - 17.5), 3, 6.5), 0, 1) * .6; c = mix(c, rgb(42, 38, 35), soot * S(n2, .3, .6)); c *= (.9 + .2 * n1)[..., None]
c *= .98; w_ = round(9.5 * PX); t = S(X[:, :w_], -2.6, -.5); a0 = round((X0 - 10 + 7.5) * PX)  # columns 78..87.5 of the first painting
c[:, :w_] = mix(cA[:, a0:a0 + w_], c[:, :w_], t); hgt[:, :w_] = hA[:, a0:a0 + w_] * (1 - t) + hgt[:, :w_] * t
save('ground2', c, None, q=86); H2 = hgt[::2, ::2]; dx = np.gradient(H2, axis=1) * 5; dy = np.gradient(H2, axis=0) * 5; nn = np.stack([-dx, dy, np.ones_like(dx)], -1); nn /= np.linalg.norm(nn, axis=-1, keepdims=True); save('ground2_n', nn * .5 + .5, None, q=85)
print('TEXTURES DONE')
