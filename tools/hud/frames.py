"""python3 tools/hud/frames.py [out dir] [name,name]: what the three HUD ideas are made of, art/hud/frames/<name>.webp.
a_: washes of ink. b_: stones, wood and moss of the moor. c_: paper, cloth and wax. docs/hud-ideas.md"""
import os
import sys
import math
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy import ndimage as nd
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from paint import Canvas, save, rgb, noise, spline

STONE, WOOD, LEAF, PAPER, GOLD = '#a29a9e', '#94623a', '#6d9a3c', '#dcc494', '#dca338'


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# --- a: ink ---

def wash(w, h, seed, ends=0.10, body=0.16, top='#37335e', low='#171429', strength=0.90, dry=1.0):
    """One pull of a broad brush from left to right: it lands wet and runs dry."""
    y, x = np.mgrid[0:h, 0:w]
    v = y / h * 2 - 1
    u = x / w
    hair = noise((h, w), 1.0, seed, (60, 1.3)) # bristles
    fine = noise((h, w), 0.8, seed + 1, (22, 0.8))
    slow = noise((h, w), 26, seed + 2)
    edge = 1.0 - body + 0.05 * hair + 0.035 * slow
    m = smooth(0.0, 0.07, edge - np.abs(v))
    e = ends * h / w * 6 if w > h * 2 else ends
    left = smooth(0, 1, (u - 0.01 - 0.25 * e * (1 + 0.55 * slow) - 0.10 * e * hair) / (0.30 * e))
    right = smooth(0, 1, (1 - u - 0.10 * e - (0.62 * e) * np.clip(0.5 + 0.42 * hair * dry + 0.12 * fine, 0, 1.4)) / (0.12 * e))
    holes = 1 - dry * smooth(0.9, 1.9, hair + fine * 0.5 + 2.2 * smooth(1 - 2.2 * e, 1.0, u)) * smooth(1 - 3.0 * e, 1 - 0.6 * e, u)
    a = np.clip(m * left * right * holes, 0, 1)
    # pigment gathers along the lower edge and where the brush landed
    tone = np.clip(0.42 - v * 0.34 + 0.10 * hair + 0.10 * slow, 0, 1)[..., None]
    col = rgb(low) + (rgb(top) - rgb(low)) * tone
    pool = smooth(0.0, 0.22, edge - np.abs(v))
    a = a * (strength - 0.10 * pool * (0.5 + 0.5 * np.clip(slow, -1, 1)))
    return Image.fromarray((np.dstack([np.clip(col, 0, 1), a]) * 255 + 0.5).astype('uint8'), 'RGBA')


def a_stroke():
    return wash(1400, 236, 11, 0.09, 0.14)


def a_slip(): # a shorter one, for a line of text
    return wash(560, 88, 31, 0.11, 0.18, strength=0.82)


def a_bar(): # white: takes the colour of what it measures
    im = np.array(wash(420, 40, 23, 0.07, 0.22, '#ffffff', '#c4c4cc', 1.0, 0.7))
    return Image.fromarray(im)


def a_line(): # a gold line under all
    return wash(900, 20, 5, 0.05, 0.3, '#f3c868', '#c98a34', 0.96, 1.4)


def dab(size, seed, col, rough=1.0, strength=0.95):
    y, x = np.mgrid[0:size, 0:size] / size * 2 - 1
    t = np.arctan2(y, x)
    r = np.hypot(x, y)
    n = noise((size, size), size * 0.07, seed)
    hair = noise((size, size), 1.0, seed + 1, (26, 1.1), 24)
    edge = 0.84 + 0.045 * n * rough + 0.03 * np.sin(t * 3 + seed) + 0.018 * hair
    a = smooth(0, 0.055, edge - r) * strength
    c = rgb(col)
    tone = np.clip(0.5 - y * 0.35 - x * 0.2 + 0.13 * hair + 0.12 * n, 0, 1)[..., None]
    out = c * (0.62 + np.array([0.0, 0.0, 0.08])) + (np.clip(c * 1.25 + 0.05, 0, 1) - c * 0.62) * tone
    return Image.fromarray((np.dstack([np.clip(out, 0, 1), a]) * 255 + 0.5).astype('uint8'), 'RGBA')


def a_dab():
    return dab(200, 3, '#2c2850', strength=0.86)


def a_dab_white():
    return dab(256, 8, '#c8c8c8', 1.3)


def a_ring(): # one turn of a loaded brush, white
    s = 256
    y, x = np.mgrid[0:s, 0:s] / s * 2 - 1
    r, t = np.hypot(x, y), (np.arctan2(y, x) + math.pi * 0.7) % (2 * math.pi) / (2 * math.pi)
    n = noise((s, s), 7, 4)
    w = 0.030 + 0.050 * smooth(0, 0.12, t) * (1 - 0.72 * smooth(0.25, 1.0, t))
    a = smooth(0, 0.03, w - np.abs(r - 0.86 - 0.008 * n)) * (1 - smooth(0.955, 0.97, t) * 0.9)
    return Image.fromarray((np.dstack([np.ones((s, s, 3)) * (0.9 + 0.1 * np.clip(n, -1, 1))[..., None].clip(0, 1), a]) * 255 + 0.5).astype('uint8'), 'RGBA')


def a_map(): # where the map shows: the painting stops before the edge of the sheet
    w, h = 528, 480
    y, x = np.mgrid[0:h, 0:w]
    d = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y)).astype(float)
    side = np.minimum(x, w - 1 - x) < np.minimum(y, h - 1 - y)
    hx, hy = noise((h, w), 1.0, 41, (34, 1.6)), noise((h, w), 1.0, 42, (1.6, 34))
    n = noise((h, w), 16, 43)
    a = smooth(0, 5, d - 9 - 4.2 * np.where(side, hx, hy) - 2.4 * n)
    return Image.fromarray((np.dstack([np.ones((h, w, 3)), a]) * 255 + 0.5).astype('uint8'), 'RGBA')


def a_page(): # nine parts, 40 px at each edge
    w, h = 320, 240
    y, x = np.mgrid[0:h, 0:w]
    dx, dy = np.minimum(x, w - 1 - x).astype(float), np.minimum(y, h - 1 - y).astype(float)
    hx, hy = noise((h, w), 1.0, 61, (30, 1.4)), noise((h, w), 1.0, 62, (1.4, 30))
    a = smooth(0, 4, dx - 12 - 5 * hx) * smooth(0, 4, dy - 9 - 2.0 * hy - 1.5 * noise((h, w), 14, 63))
    tone = np.clip(0.5 - (y / h - 0.5) * 0.6 + 0.10 * hx, 0, 1)[..., None]
    col = rgb('#171429') + (rgb('#332f58') - rgb('#171429')) * tone
    return Image.fromarray((np.dstack([col, a * 0.93]) * 255 + 0.5).clip(0, 255).astype('uint8'), 'RGBA')


def a_glow(): # lies under the map, so that it comes off the land
    w, h = 300, 272
    m = np.zeros((h, w))
    m[18:-18, 18:-18] = 1
    a = nd.gaussian_filter(m, 7) * 0.72
    return Image.fromarray((np.dstack([np.ones((h, w, 3)) * rgb('#171429'), a]) * 255 + 0.5).astype('uint8'), 'RGBA')


# --- b: stones, wood, moss ---

def boulder(c, pts, col=STONE, seed=0, swell=9, ink=1.3, chips=3):
    m = c.wobble(c.round(c.poly(pts), 1.6), 0.5, 5, seed)
    r = np.random.default_rng(seed + 5)
    tint = rgb(col) * (1 + r.uniform(-0.07, 0.05)) + np.array([r.uniform(-.012, .016), 0, r.uniform(-.01, .02)])
    c.form(m, np.clip(tint, 0, 1), swell, 1.0, ink=ink, rough=1.25, shine=0.35, seed=seed)
    p = np.array(pts)
    lo, hi = p.min(0), p.max(0)
    for i in range(chips):
        x, y = lo + (hi - lo) * r.uniform(0.25, 0.75, 2)
        L = r.uniform(3, 7)
        a = r.uniform(-0.5, 0.9)
        cr = c.line([(x, y), (x + math.cos(a) * L, y + math.sin(a) * L)], 1.1, False, 0.3)
        c.lay(np.minimum(cr, m), rgb('#5a5268'), 0.55)


def moss(c, x, y, w, seed=0, hang=5.0):
    """A cushion of turf lying on an edge, with blades that hang over."""
    r = np.random.default_rng(seed + 90)
    n = max(4, int(w / 5))
    top = [(x + w * i / n, y - r.uniform(2.0, 4.2)) for i in range(n + 1)]
    bot = []
    for i in range(n * 2, -1, -1):
        bot.append((x + w * i / (n * 2), y + (r.uniform(hang * 0.5, hang) if i % 2 else r.uniform(0.6, 1.8))))
    c.form(c.poly(top + bot, 0.5), LEAF, 4, 1.1, ink=1.1, rough=1.2, seed=seed, tones=('#27442c', '#47702f', '#b0c860'))


def fern(c, x, y, s, turn, seed=0, n=5):
    for i in range(n):
        a = math.radians(turn + (i - (n - 1) / 2) * 34)
        L = s * (1.0 - 0.13 * abs(i - (n - 1) / 2))
        mid = (x + math.cos(a) * L * 0.55, y + math.sin(a) * L * 0.55 - s * 0.08)
        end = (x + math.cos(a) * L, y + math.sin(a) * L + s * 0.10)
        q = (-math.sin(a), math.cos(a))
        w = s * 0.16
        c.form(c.blob([(x, y), (mid[0] + q[0] * w, mid[1] + q[1] * w), end, (mid[0] - q[0] * w, mid[1] - q[1] * w)]), LEAF, 4, 1.1, ink=1.1, seed=seed + i, tones=('#1f4030', '#3f7436', '#b4d468'))
        c.stroke([(x, y), mid, end], '#d6ea8c', 0.9, a=0.6)


def flower(c, x, y, s, col='#4f83ea'):
    for i in range(5):
        a = math.radians(i * 72 - 90)
        c.form(c.disc(x + math.cos(a) * s * 0.55, y + math.sin(a) * s * 0.55, s * 0.45), col, 3, 1, ink=0.9)
    c.form(c.disc(x, y, s * 0.32), '#ffd65a', 2, 1, ink=0.7)


def log(c, a, b, w, seed=0, col=WOOD):
    way = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    m = c.wobble(c.line([a, mid, b], w), 0.7, 8, seed)
    c.form(m, col, w * 0.55, 1.15, ink=1.3, grain=1.5, way=-way, seed=seed, rough=0.8)


def b_map(): # the way into the map: posts of wood on dressed stones, grown over. Inner window: 24..552 x 22..502 of 576 x 524
    c = Canvas(576, 524, 5.2, over=2, seed=3)
    W, H = 576 / 5.2, 524 / 5.2
    log(c, (4, 2.8), (W - 4, 3.2), 4.6, 1)
    log(c, (3.0, 4), (3.2, H - 4), 4.8, 2)
    log(c, (W - 3.0, 4), (W - 3.4, H - 5), 4.8, 3)
    x = 1.0
    i = 0
    r = np.random.default_rng(7)
    while x < W - 2:
        w = min(r.uniform(13, 21), W - 1 - x)
        if W - 1 - x - w < 8:
            w = W - 1 - x
        boulder(c, [(x + 1, H - 8 + r.uniform(0, 1)), (x + w * 0.5, H - 8.6 + r.uniform(0, 1)), (x + w - 0.6, H - 7.6), (x + w - 0.2, H - 1.6), (x + w * 0.5, H - 0.8), (x + 0.4, H - 1.5)], seed=10 + i, swell=5, chips=1)
        x += w
        i += 1
    boulder(c, [(0.8, 2), (8, 0.8), (12, 3), (11.4, 9), (7, 11.4), (1, 10)], seed=40, swell=6, chips=1)
    boulder(c, [(W - 11, 1.6), (W - 4, 0.8), (W - 0.8, 4), (W - 1.2, 10.6), (W - 8, 11), (W - 11.6, 7)], seed=41, swell=6, chips=1)
    moss(c, 12, 5.0, 27, 1, 4)
    moss(c, 62, H - 7.4, 21, 2, 3)
    moss(c, 2, 5.2, 9, 3, 3)
    fern(c, W - 6, 7.5, 13, -128, 4, 5)
    flower(c, W - 11.5, 5.6, 3.2)
    c.cut(np.roll(c.box(4.9, 4.9, W - 10.2, H - 13.6, 1.5), 0) * (c.a > 2)) # nothing: the window is open by itself
    return c.done()


def stone_button(seed):
    c = Canvas(132, 132, 1.32, over=3, seed=seed)
    r = np.random.default_rng(seed)
    pts = []
    for i in range(10):
        a = i / 10 * 2 * math.pi
        q = 1 / max(abs(math.cos(a)), abs(math.sin(a))) ** 0.62
        pts.append((50 + math.cos(a) * 42.5 * q * r.uniform(0.95, 1.02), 49 + math.sin(a) * 41.5 * q * r.uniform(0.95, 1.02)))
    pts = [(min(95, max(5, x)), min(93, max(5, y))) for x, y in pts]
    m = c.blob(pts)
    c.shadow(m, 0.55, (0, 3.5), 2.0)
    c.form(m, '#8d8790', 11, 1.1, ink=3.0, rough=2.0, shine=0.3, tones=('#35304e', '#5a546c', '#c9c2bc'))
    hollow = nd.shift(nd.binary_erosion(m > 0.5, iterations=int(8.5 * c.k)).astype(float), (0.5 * c.k, 0), order=1)
    hollow = nd.gaussian_filter(hollow, 0.8 * c.k)
    c.lay(hollow, rgb('#3d3752'), 0.86) # worn hollow, so that what lies in it reads
    return c.done()


def b_stone1():
    return stone_button(5)


def b_stone2():
    return stone_button(23)


def b_stone3():
    return stone_button(42)


def b_stone_lit(): # a warm rim: pointed at or switched on; same outline does for all three
    c = Canvas(132, 132, 1.32, over=2, seed=5)
    m = c.round(c.box(4, 4, 92, 90, 30), 2)
    ring = np.clip(m - nd.gaussian_filter(nd.binary_erosion(m > 0.5, iterations=int(5.5 * c.k)).astype(float), 1.2 * c.k), 0, 1)
    c.lay(ring, rgb('#ffcf5e'), 1)
    return c.done()


def b_ring(): # a slice of a log round the one who is selected
    c = Canvas(300, 300, 3.0, over=2, seed=8)
    o = c.wobble(c.disc(50, 50, 47), 1.1, 7)
    c.form(o, '#6b4430', 6, 1.1, ink=1.8, rough=1.6, grain=0.4)
    c.form(c.wobble(c.disc(50, 50, 40.5), 0.7, 7, 3), '#d6a868', 3, 0.7, ink=1.0, rough=0.7)
    c.lay(c.disc(50, 50, 35.6), rgb('#2a2442'), 1)
    for r_ in (38.2,):
        ring = c.disc(50, 50, r_) - c.disc(50, 50, r_ - 0.8)
        c.lay(np.clip(ring, 0, 1), rgb('#8a5a34'), 0.8)
    c.cut(c.disc(50, 50, 35.4) * 0.0)
    moss(c, 14, 84, 30, 5, 5)
    fern(c, 17, 84, 19, -150, 9, 4)
    flower(c, 30, 88, 5)
    return c.done()


def b_plank(): # 3 parts: 60 px at each end stay as they are
    c = Canvas(900, 236, 2.36, over=2, seed=12)
    W = 900 / 2.36
    for i, (y, h) in enumerate(((4, 45), (50, 45))):
        j = 2.5 if i else 0
        pts = [(4 + j, y + 2), (W * 0.3, y), (W * 0.7, y + 1), (W - 5 - j, y + 1.5), (W - 3 - j, y + h * 0.5), (W - 6, y + h - 1), (W * 0.6, y + h), (W * 0.2, y + h - 1), (5 + j, y + h), (3 + j, y + h * 0.4)]
        m = c.wobble(c.poly(pts, 1.2), 0.9, 9, i)
        c.form(m, '#6c4836', 8, 0.75, ink=2.0, grain=0.8, way=0, rough=0.7, seed=i, tones=('#33232f', '#56392f', '#8f6444'), shine=0.1)
    for x in (13, W - 14):
        for y in (26, 73):
            c.form(c.disc(x, y, 4), GOLD, 3, 1.2, ink=1.4)
    return c.done()


def b_tag(): # a small one
    c = Canvas(240, 90, 0.9, over=3, seed=14)
    W = 240 / 0.9
    c.form(c.wobble(c.poly([(6, 8), (W - 8, 5), (W - 4, 50), (W - 9, 94), (8, 92), (4, 50)], 3), 1.2, 10), '#7a5138', 14, 0.8, ink=4.5, grain=1.2, way=0, tones=('#2e2030', '#55382f', '#a67748'), shine=0.15)
    return c.done()


def b_well(): # a dark hollow in the wood, white rim left out: behind small portraits
    c = Canvas(100, 100, 1.0, over=3, seed=15)
    c.form(c.wobble(c.box(6, 6, 88, 88, 20), 1.2, 9), '#3a3050', 9, 0.5, ink=4.0, tones=('#1c1630', '#2a2340', '#4c4266'), shine=0)
    return c.done()


def b_page(): # nine parts, 40 px at each edge: a slate in a wooden rim
    c = Canvas(320, 240, 2.4, over=2, seed=16)
    W, H = 320 / 2.4, 240 / 2.4
    c.form(c.wobble(c.box(3, 3, W - 6, H - 6, 6), 0.9, 8), '#7a5138', 4, 1.0, ink=1.3, grain=0.8, tones=('#2e2030', '#55382f', '#a67748'), shine=0.15)
    c.form(c.wobble(c.box(7, 7, W - 14, H - 14, 4), 0.6, 8, 3), '#3a3450', 5, 0.3, ink=1.0, rough=0.5, tones=('#221c36', '#302a46', '#453f5c'), shine=0)
    return c.done()


# --- c: paper, cloth, wax ---

def sheet(w, h, k, seed, col=PAPER, torn=1.0, r=3.0, ink=1.2, border=0.0, over=2, shade=0.4, sides='lrtb'):
    c = Canvas(w, h, k, over=over, seed=seed)
    W, H = w / k, h / k
    g = 3.2
    m = c.box(g, g * 0.7, W - 2 * g, H - 2.1 * g, r)
    m = c.wobble(c.wobble(m, 0.75 * torn, 2.0, 1), 0.9 * torn, 9, 2)
    if shade:
        c.shadow(m, shade, (0.3, 1.5), 1.1)
    c.form(m, col, 3.0, 0.5, ink=ink, rough=0.25, shine=0, tones=('#8a6a58', '#b6966c', '#efdcb0'), flat=-1.1)
    spots = noise(m.shape, 9 * c.k, seed + 4)
    fib = noise(m.shape, 0.7 * c.k, seed + 5, (5, 0.7), 12)
    y, x = np.mgrid[0:c.H, 0:c.W] / c.k
    edge = np.minimum(np.minimum(x, W - x), np.minimum(y, H - y))
    c.lay(m * np.clip(0.30 - 0.05 * edge, 0, 0.3), rgb('#8c5c3c'))
    c.lay(m * np.clip(spots * 0.10 + fib * 0.03, 0, 0.3), rgb('#a87c4c'))
    c.lay(m * np.clip(-spots * 0.14, 0, 0.3), rgb('#f7e9c4'))
    if border:
        b = border
        ring = c.box(g + b, g * 0.7 + b, W - 2 * (g + b), H - 2.1 * g - 2 * b, 2) - c.box(g + b + 0.9, g * 0.7 + b + 0.9, W - 2 * (g + b + 0.9), H - 2.1 * g - 2 * (b + 0.9), 1.6)
        ring = c.wobble(np.clip(ring, 0, 1), 0.35, 2, 5)
        c.lay(ring, rgb('#8a4a32'), 0.8)
    return c


def c_card(): # a unit
    c = sheet(216, 300, 2.16, 21, r=7, border=3.6)
    W, H = 100, 300 / 2.16
    m = c.wobble(c.box(10.5, 9.5, 79, 96, 4), 0.9, 4, 7)
    y = np.mgrid[0:c.H, 0:c.W][0] / c.k
    t = np.clip((y - 9) / 96, 0, 1)[..., None]
    sky = rgb('#8fb0c4') * (1 - t) + rgb('#dfcf9a') * t
    n = noise(m.shape, 3 * c.k, 3, (4, 0.8))[..., None]
    c.lay(m, np.clip(sky * (1 + 0.05 * n), 0, 1), 0.95)
    hill = c.blob([(4, 84), (30, 74), (52, 80), (76, 70), (98, 80), (98, 118), (4, 118)])
    c.lay(np.minimum(hill, m), rgb('#8a9a56'), 0.95)
    hill = c.blob([(4, 96), (36, 88), (70, 93), (98, 86), (98, 118), (4, 118)])
    c.lay(np.minimum(hill, m), rgb('#6c8244'), 0.95)
    return c.done()


def c_ticket1():
    return sheet(132, 132, 1.32, 31, r=9, ink=2.2).done()


def c_ticket2():
    return sheet(132, 132, 1.32, 37, r=9, ink=2.2).done()


def c_page(): # nine parts, 40 px at each edge
    return sheet(320, 240, 2.4, 41, r=2.5).done()


def c_map(): # the sheet the land is drawn on; window 20..548 x 76..556 of 568 x 590
    c = sheet(568, 590, 4.4, 47, r=2, torn=0.8, ink=0.9)
    W, H = 568 / 4.4, 590 / 4.4
    return c.done()


def c_rose(): # a rose of the winds for the corner of the map, half over the land
    c = Canvas(112, 112, 4.4, over=3, seed=48)
    x, y = 112 / 8.8, 112 / 8.8
    for n, L, col in ((4, 8.5, '#c8402f'), (4, 5.5, '#3a4a78')):
        for i in range(4):
            a = math.radians(i * 90 + (0 if L > 7 else 45) - 90)
            q = a + math.pi / 2
            tip = (x + math.cos(a) * L, y + math.sin(a) * L)
            c.form(c.poly([(x - math.cos(q) * 1.8, y - math.sin(q) * 1.8), tip, (x + math.cos(q) * 1.8, y + math.sin(q) * 1.8)]), col, 2, 1, ink=0.7)
    c.form(c.disc(x, y, 2.2), GOLD, 2, 1, ink=0.7)
    return c.done()


def cloth(w, h, k, seed, tail=True): # hangs from the top; white, takes the owner's colour
    c = Canvas(w, h, k, over=3, seed=seed)
    W, H = w / k, h / k
    low = [(W - 6, H - 5), (W * 0.5, H - 16 if tail else H - 5), (6, H - 5)]
    m = c.wobble(c.poly([(5, -4), (W - 5, -4)] + low, 0.8), 1.0, 9)
    c.shadow(m, 0.45, (0.5, 2.5), 2)
    c.form(m, '#c8c8c8', 11, 0.7, ink=2.0, rough=0.8, grain=0.9, way=90, tones=('#5c5c7c', '#8c8ca4', '#f4f4f4'), shine=0.2, seed=seed)
    return c


def c_pennant():
    return cloth(144, 204, 1.44, 51).done()


def c_pennant_gold(): # its hem, drawn over the dyed cloth
    c = Canvas(144, 204, 1.44, over=3, seed=52)
    H = 204 / 1.44
    c.form(c.wobble(c.line([(7, H - 9), (50, H - 20), (93, H - 9)], 5), 0.6, 9), GOLD, 3, 1.1, ink=1.4)
    c.form(c.disc(50, H - 12, 6), GOLD, 4, 1.1, ink=1.6)
    return c.done()


def c_rod(): # what they hang from
    c = Canvas(700, 48, 1.44, over=3, seed=53)
    W = 700 / 1.44
    log(c, (10, 10), (W - 10, 10), 11, 2)
    for x in (9, W - 9):
        c.form(c.disc(x, 11, 8.5), GOLD, 5, 1.1, ink=1.5)
    return c.done()


def c_mark(): # a bookmark that looks out at the lower edge: white, takes a colour
    c = Canvas(150, 150, 1.5, over=3, seed=55)
    m = c.wobble(c.poly([(8, 106), (8, 14), (16, 6), (84, 6), (92, 14), (92, 106)], 1), 0.8, 7)
    c.shadow(m, 0.4, (0.5, 1), 2)
    c.form(m, '#c8c8c8', 9, 0.6, ink=2.2, rough=0.8, tones=('#5c5c7c', '#8c8ca4', '#f4f4f4'), shine=0.1)
    return c.done()


def c_seal(): # wax, with a number pressed into it
    c = Canvas(96, 96, 0.96, over=3, seed=57)
    r = np.random.default_rng(2)
    pts = [(50 + math.cos(i / 11 * 2 * math.pi) * 43 * r.uniform(0.9, 1.06), 49 + math.sin(i / 11 * 2 * math.pi) * 43 * r.uniform(0.9, 1.06)) for i in range(11)]
    c.form(c.blob(pts), '#b6352e', 12, 1.1, ink=3.4, tones=('#4c1230', '#8a2230', '#ee7a5a'))
    c.lay(c.disc(50, 50, 29), rgb('#8a2230'), 0.55)
    return c.done()


ALL = [v for k, v in list(globals().items()) if k[:2] in ('a_', 'b_', 'c_') and callable(v)]


def one(job):
    f, out = job
    save(f(), '%s/%s.webp' % (out, f.__name__), 90)


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '../../art/hud/frames')
    os.makedirs(out, exist_ok=True)
    only = sys.argv[2].split(',') if len(sys.argv) > 2 else None
    with ProcessPoolExecutor() as p:
        list(p.map(one, [(f, out) for f in ALL if not only or f.__name__ in only]))
