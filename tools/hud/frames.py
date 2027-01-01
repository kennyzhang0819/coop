"""python3 tools/hud/frames.py [out dir] [name,name]: the washes of ink the HUD is made of, art/hud/frames/<name>.webp. docs/hud.md"""
import os
import sys
import math
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy import ndimage as nd
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from paint import Canvas, save, rgb, noise, spline


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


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
    return wash(1400, 236, 11, 0.09, 0.14, strength=0.95)


def a_slip(): # a shorter one, for a line of text
    return wash(560, 88, 31, 0.11, 0.18, strength=0.92)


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


ALL = [v for k, v in list(globals().items()) if k[:2] == 'a_' and callable(v)]


def one(job):
    f, out = job
    save(f(), '%s/%s.webp' % (out, f.__name__), 90)


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '../../art/hud/frames')
    os.makedirs(out, exist_ok=True)
    only = sys.argv[2].split(',') if len(sys.argv) > 2 else None
    with ProcessPoolExecutor() as p:
        list(p.map(one, [(f, out) for f in ALL if not only or f.__name__ in only]))
