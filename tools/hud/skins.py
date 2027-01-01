"""python3 tools/hud/skins.py [a,b,c]: other grounds for the HUD, art/hud/frames_<skin>/, each with the names and sizes of frames.py. docs/hud.md
a: dark oak with a worn brass edge. b: dark glass with a hair line of light. c: leather, stitched."""
import os
import sys
import math
import numpy as np
from scipy import ndimage as nd
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from paint import save, rgb, noise
from frames import smooth

STITCH = 20 # px from one stitch to the next; PERIOD below is a whole number of them
PERIOD = 160 # px after which the middle of a frame repeats itself: Brush cuts it there, so that no seam shows


def out(col, a):
    return Image.fromarray((np.dstack([np.clip(col, 0, 1), np.clip(a, 0, 1)]) * 255 + 0.5).astype('uint8'), 'RGBA')


def grain(h, w, cap, size, seed, stretch=(1, 1)):
    """Noise that repeats itself, so that the middle can be cut and laid side by side."""
    (ct, cb), (cl, cr) = cap
    n = noise((PERIOD if ct + cb else h, PERIOD if cl + cr else w), size, seed, stretch)
    return n[np.ix_((np.arange(h) - ct) % n.shape[0], (np.arange(w) - cl) % n.shape[1])]


class Shape:
    """d: how far inside, in px; (nx, ny) points outward; s runs along the edge, in stitches."""
    def __init__(self, w, h, px, py, rad, cap=((0, 0), (0, 0))):
        self.w, self.h, self.cap = w, h, cap
        y, x = np.mgrid[0:h, 0:w] + 0.5
        cx, cy = w / 2, h / 2
        qx, qy = np.abs(x - cx) - (cx - px - rad), np.abs(y - cy) - (cy - py - rad)
        ox, oy = np.maximum(qx, 0), np.maximum(qy, 0)
        r = np.hypot(ox, oy)
        self.d = rad - r - np.minimum(np.maximum(qx, qy), 0)
        corner = (qx > 0) & (qy > 0)
        flat = qx > qy
        self.nx = np.where(corner, ox / (r + 1e-6), flat * 1.0) * np.sign(x - cx)
        self.ny = np.where(corner, oy / (r + 1e-6), ~flat * 1.0) * np.sign(y - cy)
        self.s = np.where(corner, np.arctan2(oy, ox) / (math.pi / 2) * max(1, round(rad * 1.3 / STITCH)), np.where(flat, (y - cap[0][0]) / STITCH, (x - cap[1][0]) / STITCH))
        self.x, self.y = x, y

    def grain(self, size, seed, stretch=(1, 1)):
        return grain(self.h, self.w, self.cap, size, seed, stretch)


class Disc(Shape):
    def __init__(self, size, pad, stitches=18):
        self.w = self.h = size
        self.cap = ((0, 0), (0, 0))
        y, x = np.mgrid[0:size, 0:size] + 0.5
        x, y = x - size / 2, y - size / 2
        r = np.hypot(x, y)
        self.d = size / 2 - pad - r
        self.nx, self.ny = x / (r + 1e-6), y / (r + 1e-6)
        self.s = np.arctan2(y, x) / (2 * math.pi) * stitches
        self.x, self.y = x, y


def over(col, a, c2, a2):
    """c2 with a2 laid on col with a."""
    a2 = a2[..., None] if a2.ndim == 2 else a2
    t = a[..., None] * (1 - a2) + a2
    return (col * a[..., None] * (1 - a2) + c2 * a2) / np.maximum(t, 1e-6), t[..., 0]


def shadow(s, k, depth=2.2, dark=0.5):
    """What lies on the land casts a little of it."""
    return np.zeros((s.h, s.w, 3)) + rgb('#0c0a0c'), dark * smooth(-depth * k, 0.6 * k, s.d)


# --- a: oak and brass ---

def brass(s, k, wide, seed=5):
    """A band along the edge: lit from the upper left, worn down to the wood in places."""
    lit = -(s.nx * 0.45 + s.ny * 0.85)
    across = (s.d / (wide * k)) * 2 - 1 # -1 outside, 1 inside
    bump = np.clip(0.5 - across * lit * 0.55 + lit * 0.20 + 0.10 * s.grain(1.2 * k, seed), 0, 1)[..., None]
    col = np.where(bump < 0.5, rgb('#54381a') + (rgb('#b0803a') - rgb('#54381a')) * bump * 2, rgb('#b0803a') + (rgb('#ffe2a0') - rgb('#b0803a')) * (bump * 2 - 1))
    worn = smooth(1.3, 2.1, s.grain(2.6 * k, seed + 1))
    a = smooth(0, 1.3, s.d) * (1 - smooth(wide * k - 1.3, wide * k, s.d)) * (1 - 0.65 * worn)
    return col, a


def oak(s, k, well=False, wide=1.9, strength=0.95, seed=2):
    streak = s.grain(1.3 * k, seed, (7, 0.55))
    slow = 0 if s.cap[1][0] else s.grain(9 * k, seed + 1) # broad clouds would show that it repeats
    lit = -(s.nx * 0.45 + s.ny * 0.85)
    tone = 0.45 + 0.085 * streak + 0.10 * slow
    near = 1 - smooth(wide * k, (wide + (7 if well else 3.2)) * k, s.d)
    tone = tone - near * (0.30 + 0.28 * lit) # the floor lies lower than the edge
    col = rgb('#181614') + (rgb('#47423d') - rgb('#181614')) * np.clip(tone, 0, 1)[..., None]
    c, a = over(*shadow(s, k), col, strength * smooth(0, 1.3, s.d))
    return over(c, a, *brass(s, k, wide, seed + 3))


# --- b: glass ---

def glass(s, k, strength=0.66, soft=5.0, line=0.75, fade=True):
    col = np.zeros((s.h, s.w, 3)) + rgb('#14110f')
    a = strength * smooth(-0.3 * soft * k, soft * k, s.d)
    up = smooth(0.1, 1.0, -s.ny)
    if fade and s.cap[1][0]: # the line of light runs out before the ends
        up = up * smooth(0, 1, s.x / s.cap[1][0]) * smooth(0, 1, (s.w - s.x) / s.cap[1][1])
    t = 0.5 * soft * k
    hair = np.exp(-((s.d - t) / (0.42 * k)) ** 2)
    halo = np.exp(-((s.d - t) / (2.6 * k)) ** 2)
    col, a = over(col, a, np.zeros_like(col) + rgb('#ffcf8a'), halo * up * 0.13)
    return over(col, a, np.zeros_like(col) + rgb('#ffe6bd'), hair * (up * line + 0.10))


# --- c: leather ---

def leather(s, k, base='#55351f', dark='#25150f', seed=7, strength=0.97, inset=3.4, thread='#e2bf8c', long=None):
    fine = s.grain(0.55 * k, seed)
    pore = smooth(0.5, 2.0, s.grain(0.8 * k, seed + 1))
    slow = 0 if s.cap[1][0] else s.grain(10 * k, seed + 2)
    lit = -(s.nx * 0.45 + s.ny * 0.85)
    tone = 0.52 + 0.07 * fine - 0.16 * pore + 0.11 * slow
    tone = tone - 0.5 * (1 - smooth(0, 2.6 * k, s.d)) # burnished edge
    tone = tone + 0.30 * lit * np.exp(-((s.d - 1.5 * k) / (0.8 * k)) ** 2)
    groove = np.exp(-((s.d - inset * k) / (0.75 * k)) ** 2)
    tone = tone - 0.24 * groove
    col = rgb(dark) + (rgb(base) - rgb(dark)) * np.clip(tone, 0, 1.25)[..., None]
    c, a = over(*shadow(s, k), col, strength * smooth(0, 1.3, s.d))
    u = (s.s % 1.0) - 0.5
    step = long or STITCH
    e = np.hypot(np.maximum(np.abs(u) * step - 0.24 * step, 0), (s.d - inset * k)) / (0.48 * k) # a short, round-ended dash
    c, a = over(c, a, np.zeros_like(c) + rgb('#170c08'), 0.55 * (1 - smooth(1.0, 1.9, e)))
    shine = np.clip(0.78 + 0.22 * lit - 0.18 * np.abs(u) * 2, 0, 1)[..., None]
    return over(c, a, rgb(thread) * shine, 1 - smooth(0.75, 1.15, e))


GROUND = {'a': oak, 'b': glass, 'c': leather}


def white(a, tone=1.0):
    return out(np.ones(a.shape + (3,)) * (tone if np.isscalar(tone) else tone[..., None]), a)


def frames(skin):
    g = GROUND[skin]
    long_cap = ((0, 0), (150, 330))
    f = {}
    f['a_stroke'] = out(*g(Shape(1440, 236, 26, 11, {'a': 26, 'b': 40, 'c': 34}[skin], long_cap), 2.9))
    f['a_slip'] = out(*g(Shape(600, 88, 8, 6, {'a': 14, 'b': 34, 'c': 20}[skin], ((0, 0), (60, 60))), 2.0))
    f['a_page'] = out(*g(Shape(560, 560, 12, 9, {'a': 14, 'b': 20, 'c': 20}[skin], ((40, 40), (40, 40))), 1.8, **({'strength': 0.86} if skin == 'b' else {})))
    # what an icon lies in
    d = Disc(256, 14, 14)
    if skin == 'a':
        f['a_dab'] = out(*oak(d, 6.4, True, 1.35))
    elif skin == 'b':
        c, a = glass(d, 6.4, 0.62, 1.2, 0.0)
        rim = np.exp(-((d.d - 6) / 3.6) ** 2)
        f['a_dab'] = out(*over(c, a, np.zeros_like(c) + rgb('#ffe2b4'), rim * (0.30 + 0.45 * smooth(-0.2, 1, -d.ny))))
    else:
        f['a_dab'] = out(*leather(d, 6.2, '#4b2d1c', '#1f110c', 17, inset=2.6, long=(114 * 2 * math.pi) / 14 * 0.86))
    # what one buys lies on a plate with cut corners, not in a round well
    q = Shape(256, 256, 24, 24, {'a': 26, 'b': 44, 'c': 40}[skin])
    f['a_plate'] = out(*(oak(q, 6.4, False, 1.35) if skin == 'a' else glass(q, 6.4, 0.62, 1.2, 0.8) if skin == 'b' else leather(q, 6.2, '#6b4426', '#2b180f', 23, inset=2.6, long=22)))
    # one's own colour, under a portrait, and what runs round it
    if skin == 'c':
        d = Shape(400, 400, 20, 20, 80)
        f['a_face_rim'] = out(*[v for v in leather(d, 4.0, seed=31, inset=3.0)])
        im = np.array(f['a_face_rim'])
        im[..., 3] = (im[..., 3] * (1 - smooth(5.6 * 4.0, 5.9 * 4.0, d.d))).astype('uint8')
        f['a_face_rim'] = Image.fromarray(im)
        inner = smooth(4.6 * 4.0, 5.0 * 4.0, d.d)
    else:
        d = Disc(400, 20)
        wide = 2.0 if skin == 'a' else 0.0
        if skin == 'a':
            f['a_face_rim'] = out(*over(np.zeros((400, 400, 3)), np.zeros((400, 400)), *brass(d, 4.0, wide)))
        else:
            rim = np.exp(-((d.d - 4) / 2.6) ** 2) * (0.35 + 0.55 * smooth(-0.3, 1, -d.ny))
            f['a_face_rim'] = out(np.zeros((400, 400, 3)) + rgb('#ffe6bd'), rim)
        inner = smooth(0.4, 2.4, d.d - wide * 0.5)
    shade = np.clip(0.80 + 0.03 * d.grain(20, 51) - 0.30 * (1 - smooth(4, 60, d.d)) - d.y / 400 * (0.25 if skin != 'c' else 0.12), 0.2, 1)
    f['a_face'] = white(inner * (0.96 if skin != 'b' else 0.80), shade)
    # a quiet light behind what is picked
    q = Shape(256, 256, 18, 18, {'a': 34, 'b': 90, 'c': 54}[skin])
    f['a_dab_white'] = white(smooth(0, 3 if skin != 'b' else 34, q.d) * 0.95, 0.8)
    f['a_splash'] = white(smooth(0, 3 if skin != 'b' else 24, Disc(256, 8).d) * 0.95, 0.9)
    # a ring, white
    d = Disc(256, 12, 18)
    if skin == 'a':
        tone = np.clip(0.80 + 0.28 * (1 - d.d / 8.0) * -(d.nx * 0.45 + d.ny * 0.85), 0.45, 1)
        f['a_ring'] = white(smooth(0, 1.5, d.d) * (1 - smooth(14.5, 16, d.d)), tone)
    elif skin == 'b':
        f['a_ring'] = white(smooth(0, 1.5, d.d) * (1 - smooth(8.0, 9.5, d.d)))
    else:
        u = np.abs((d.s % 1.0) - 0.5) * (2 * math.pi * 108 / 18)
        f['a_ring'] = white(1 - smooth(0.85, 1.15, np.hypot(np.maximum(u - 9, 0), d.d - 9) / 7.5))
    # a bar, white: it takes the colour of what it measures
    b = Shape(420, 40, 2, 3, 12 if skin != 'b' else 17)
    f['a_bar'] = white(smooth(0, 1.5, b.d), np.clip(1.0 - 0.22 * b.y / 40, 0, 1))
    return f


if __name__ == '__main__':
    for skin in (sys.argv[1] if len(sys.argv) > 1 else 'a,b,c').split(','):
        to = os.path.join(os.path.dirname(__file__), '../../art/hud/frames_' + skin)
        os.makedirs(to, exist_ok=True)
        for name, im in frames(skin).items():
            save(im, '%s/%s.webp' % (to, name), 92)
