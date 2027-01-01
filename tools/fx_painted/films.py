"""Draws the painted films of spells and bursts: python3 tools/fx_painted/films.py [name ...] (numpy, scipy, pillow).
Writes art3d/fx/painted/<name>.webp: 8 x 4 pictures of 128. They hold no colours but fields, which view/shaders3d/spell_air.gdshader
cuts into flat tones: red is how light the paint is, green how far inside one is (128 is the edge), blue how hot.
Half a minute for all. Never edit the pictures. See docs/effects.md."""
import os, sys
import numpy as np
from multiprocessing import Pool
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates

OUT = os.path.join(os.path.dirname(__file__), "..", "..", "art3d", "fx", "painted")
N, CELL, F = 256, 128, 32
Y, X = np.mgrid[0:N, 0:N].astype(np.float32)
U = (X + 0.5) / N * 2 - 1; V = 1 - (Y + 0.5) / N * 2   # -1..1, V up
SOFT = 0.16   # the field runs from 0 to 1 over this way, so that an edge can be found between the dots
SUN = np.array([-0.55, 0.62, 0.56]); SUN /= np.linalg.norm(SUN)


def ease(t, k=3.0):
    return 1 - (1 - np.clip(t, 0, 1)) ** k


def step(a, b, t):
    t = np.clip((t - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def wobble(rng, size=18):
    n = [gaussian_filter(rng.standard_normal((N, N)), size, mode="wrap") for _ in range(2)]
    return [(a / a.std()).astype(np.float32) for a in n]


def shreds(rng, t, out=0.0):
    """Noise from 0 to 1 in curled streaks, that drifts outwards: what a cloud is torn along."""
    b = wobble(rng, 26); n1, n2 = wobble(rng, 11); n3 = wobble(rng, 5.5)[0]
    d = 1 - out * t
    y = (Y - N / 2) * d + N / 2 + b[0] * 16 + 20 * t; x = (X - N / 2) * d + N / 2 + b[1] * 16
    take = lambda f: map_coordinates(f, [y, x], order=1, mode="wrap")
    n = take(n1) * 0.75 + take(n3) * 0.35
    return np.clip(0.5 + n * 0.30, 0, 1)


class Canvas:
    """One frame: paint is laid on from the back to the front."""
    def __init__(self, wob=None, much=0.0):
        self.tone = np.zeros((N, N), np.float32); self.deep = np.full((N, N), -1.0, np.float32); self.heat = np.zeros((N, N), np.float32)
        self.u = U + (wob[0] * much if wob else 0); self.v = V + (wob[1] * much if wob else 0)

    def lay(self, deep, tone, heat=0.0):
        """deep: how far inside, in widths of the picture; tone and heat count where it covers."""
        deep = deep - 0.006
        k = np.clip(deep / 0.012 + 0.5, 0, 1)
        self.tone = self.tone * (1 - k) + tone * k
        self.heat = self.heat * (1 - k) + heat * k
        self.deep = np.maximum(self.deep, deep)

    def ball(self, x, y, r, heat=0.0, low=0.12, flat=1.0, top=1.0):
        """A lump lit from the upper left, as one paints a cloud."""
        if r < 0.012: return
        dx = (self.u - x) / r; dy = (self.v - y) / (r * flat)
        d = np.sqrt(dx * dx + dy * dy)
        z = np.sqrt(np.clip(1 - d * d, 0, 1))
        lit = np.clip(dx * SUN[0] + dy * SUN[1] + z * SUN[2], -1, 1)
        self.lay((1 - d) * r, low + (top - low) * np.clip(lit * 0.62 + 0.38, 0, 1), heat)

    def drop(self, x, y, r, ax, ay, long, heat=0.0, low=0.15):
        """A ball with a tail toward (ax, ay)."""
        if r < 0.008: return
        for i in range(9, 0, -1):
            k = i / 9.0
            self.deep_ball(x + ax * long * k, y + ay * long * k, r * (1 - k) ** 1.3, 0.34, heat)
        self.ball(x, y, r, heat, low)

    def deep_ball(self, x, y, r, tone, heat):
        if r < 0.006: return
        d = np.sqrt((self.u - x) ** 2 + (self.v - y) ** 2)
        self.lay(r - d, np.full_like(U, tone), heat)

    def tear(self, n, much, rag=0.10):
        """Eaten along the noise n; much from 0 to 1. Where it is about to go it is dark."""
        gap = (n - (much * 1.25 - 0.12)) * 0.30
        self.tone = self.tone * np.clip(0.55 + gap * 7, 0.25, 1) if much > 0.02 else self.tone
        self.heat = np.clip(self.heat + np.clip(0.06 - gap, 0, 1) * 0 , 0, 1)
        self.deep = np.minimum(self.deep - (1 - n) * rag * 0.5, gap)

    def cut(self, deep):
        """Takes away: deep > 0 is the hole."""
        self.deep = np.minimum(self.deep, -deep)

    def done(self):
        rim = gaussian_filter(self.deep, 1.0)
        img = np.stack([self.tone, rim / SOFT + 0.5, self.heat], -1)
        # paint runs on a little under the edge, so that no dark seam shows
        a = (self.deep > 0).astype(np.float32); w = gaussian_filter(a, 3) + 1e-4
        for c in (0, 2):
            img[..., c] = np.where(self.deep > 0.0, img[..., c], gaussian_filter(img[..., c] * a, 3) / w)
        img = np.clip(img, 0, 1).reshape(CELL, 2, CELL, 2, 3).mean((1, 3))
        return img


def soften(c, size, n):
    """Lumps of a cloud run into each other, or they look like stones."""
    a = (c.deep > 0).astype(np.float32)
    return np.clip(gaussian_filter(c.tone * a, size) / (gaussian_filter(a, size) + 1e-3) + (n - 0.5) * 0.16 + np.clip(0.06 - c.deep, 0, 1) * -2.0, 0, 1)


def hot_core(c, much):
    """White only well inside, so that a rim of orange and red is left."""
    inside = gaussian_filter(np.clip(c.deep, 0, 0.2), 2)
    c.tone = np.where(c.heat > 0.5, np.clip(0.16 + inside * 7.5 * much + (c.tone - 0.5) * 0.45, 0, 1), c.tone)


def blast(t, rng):
    """Fire that opens in lumps, goes out from its rim and is torn away as smoke."""
    w = wobble(rng, 15); c = Canvas(w, 0.022); n = shreds(rng, t, 0.45)
    L = []
    for i in range(22):
        a = i * 2.39996 + rng.uniform(-0.3, 0.3); q = np.sqrt((i + 0.6) / 22)
        L.append((a, q, rng.uniform(0.75, 1.25)))
    for a, q, s in sorted(L, key=lambda l: -l[1]):   # the outer ones lie behind
        far = ease(t * 1.9, 3) * 0.60 * q
        r = 0.27 * s * (0.35 + 0.65 * ease(t * 5, 2)) * (1 - 0.30 * q) * (1 - 0.25 * step(0.5, 1, t))
        hot = 1.45 - t * 1.75 - 0.55 * q + 0.22 * rng.uniform(-1, 1)
        c.ball(np.cos(a) * far, np.sin(a) * far * 0.88 + 0.13 * t * t + 0.02, r, np.clip(hot, 0, 1), low=0.05, top=0.92)
    c.heat = np.clip(c.heat + (n - 0.5) * 0.7 * (t > 0.05), 0, 1)
    c.tone = np.clip(c.tone + (n - 0.5) * 0.30, 0, 1)
    hot_core(c, 0.72 - 0.4 * t)
    c.tear(n, step(0.22, 0.98, t))
    if t < 0.30:    # tongues that run ahead
        for i in range(11):
            a = i * 2 * np.pi / 11 + rng.uniform(-0.25, 0.25); f = ease(t * 4, 2) * rng.uniform(0.62, 0.88)
            r = 0.07 * (1 - step(0.12, 0.30, t))
            c.drop(np.cos(a) * f, np.sin(a) * f, r, -np.cos(a), -np.sin(a), 0.5, 1.0, 0.6)
    return c.done()


def puff(t, rng):
    """A cloud that is torn into curls."""
    c = Canvas(wobble(rng, 16), 0.03); n = shreds(rng, t, 0.3)
    for i in range(10):
        a = i * 2.39996 + rng.uniform(-0.3, 0.3); q = np.sqrt((i + 0.3) / 10)
        f = (0.20 + 0.34 * ease(t, 2)) * q
        r = 0.33 * rng.uniform(0.7, 1.15) * (0.5 + 0.5 * ease(t * 4, 2)) * (1 - 0.2 * t)
        c.ball(np.cos(a) * f * 1.15, np.sin(a) * f * 0.85 + 0.12 * t, r, 0.0, 0.02, 1.0, 0.95)
    c.tone = soften(c, 9, n)
    c.tear(n, step(0.05, 1.0, t))
    return c.done()


def flame(t, rng):
    """Tongues that lick upwards; the last picture runs into the first."""
    c = Canvas(wobble(rng, 22), 0.012)
    L = [(-0.34, 0.20, 0.72, 0), (0.33, 0.21, 0.66, 1), (-0.12, 0.25, 1.10, 2), (0.14, 0.26, 0.98, 3), (0.0, 0.22, 0.74, 4)]
    for k, (scale, tone) in enumerate([(1.0, 0.16), (0.72, 0.5), (0.48, 0.72), (0.26, 1.0)]):    # edge, body, core
        for x, r, tall, n in L:
            ph = 2 * np.pi * (t + n * 0.37)
            h = tall * (0.82 + 0.18 * np.sin(ph)) * (0.45 + 0.55 * scale)
            s = np.clip((c.v + 0.72) / h, -0.4, 1.0)
            sway = 0.13 * np.sin(ph * 1.0 - s * 3.6) * np.clip(s, 0, 1) * tall
            w = r * scale * np.where(s < 0, np.sqrt(np.clip(1 - (s / 0.25) ** 2, 0, 1)), (1 - np.clip(s, 0, 1)) ** 0.75 * (1 + 0.9 * np.clip(s, 0, 1)))
            c.lay(np.minimum(w - np.abs(c.u - x * (0.9 if k == 0 else 0.8) - sway), (1.0 - s) * h), np.full_like(U, tone), 1.0)
    for i in range(4):  # flakes that come off
        q = (t + i * 0.25) % 1.0; x = [-0.25, 0.3, 0.05, -0.05][i]
        c.ball(x + 0.1 * np.sin(q * 6 + i), 0.0 + q * 0.85, 0.055 * (1 - q) * step(0, 0.2, q), 1.0, 0.5)
    return c.done()


def splash(t, rng):
    """Something thick bursts, seen from the game's height: torn arms of very different length, and drops that run ahead of them."""
    c = Canvas(wobble(rng, 13), 0.030); n = shreds(rng, t, 0.3)
    L = []; m = 11
    for i in range(m):
        L.append((2 * np.pi * (i + rng.uniform(-0.42, 0.42)) / m, rng.uniform(0.35, 0.72) if i % 3 else rng.uniform(0.85, 1.12), rng.uniform(0.7, 1.35), rng.uniform(-0.7, 0.7)))
    grow = ease(t * 2.4, 3); thin = 1 - step(0.25, 0.80, t)
    hop = lambda q, v: 0.9 * v * (t * 1.15) * (1 - t * 1.15) * 1.25 * q      # thrown up, it comes down again
    deep = np.full((N, N), -1.0, np.float32)
    def add(x, y, r, k=0.045):
        nonlocal deep
        if r < 0.008: return
        q = r - np.hypot(c.u - x, c.v - y); h = np.clip(0.5 + 0.5 * (deep - q) / k, 0, 1); deep = q * (1 - h) + deep * h + k * h * (1 - h)
    for a, v, s, bend in L:
        gone = step(0.20, 0.72, t) * 0.9
        for k in range(18):
            q = k / 17.0
            if q < gone: continue
            R = 0.84 * v * grow * q; w = a + bend * q * 0.55
            add(np.cos(w) * R, np.sin(w) * R * 0.80 - 0.10 + hop(q, v), (0.19 * (1 - q) ** 0.8 + 0.045 * (q > 0.86)) * s * thin * min(1, t * 9))
        for k, f in enumerate([1.12, 1.27]):
            add(np.cos(a + bend * 0.55) * 0.84 * v * grow * f, np.sin(a + bend * 0.55) * 0.84 * v * grow * f * 0.80 - 0.10 + hop(f, v), (0.055 - 0.018 * k) * s * (1 - step(0.55, 0.98, t)) * ease(t * 5), 0.01)
    gy, gx = np.gradient(gaussian_filter(np.clip(deep, 0, 0.14), 2.2))
    lit = np.clip(0.46 + (gx * 0.55 + gy * 0.66) * 52 + (n - 0.5) * 0.2, 0.05, 0.9)
    lit = np.where((n > 0.80) & (deep > 0.05), 1.0, lit)
    c.lay(deep, lit, 0.0)
    return c.done()


def star(t, rng):
    """A blow: points that shoot out, then it is hollowed from within."""
    c = Canvas(wobble(rng, 20), 0.008)
    a = np.arctan2(c.v, c.u); d = np.hypot(c.u, c.v)
    n = 11; at = (a / (2 * np.pi) * n) % n; i = np.floor(at).astype(int)
    tall = np.array([rng.uniform(0.55, 1.0) if k % 2 == 0 else rng.uniform(0.35, 0.6) for k in range(n)])
    off = np.abs(at - i - 0.5) * 2
    grow = ease(t * 3.2, 3)
    for scale, tone in [(1.0, 0.2), (0.78, 0.6), (0.52, 1.0)]:
        R = (0.20 + 0.76 * tall[i] * (1 - off) ** 1.7) * grow * scale
        c.lay((R - d) * 0.45, np.full_like(U, tone), 1.0)
    c.cut((step(0.22, 1.0, t) * 1.15 - d * (1.0 + 0.25 * off)) * 0.5)
    return c.done()


def swirl(t, rng):
    """Strokes of a brush that wind up and outwards."""
    c = Canvas(wobble(rng, 20), 0.014)
    for n in range(4):
        a0 = n * np.pi / 2 + 0.4; s = [1.0, 0.72, 0.9, 0.62][n]
        for tone, wide in [(0.2, 1.0), (0.6, 0.66), (1.0, 0.32)]:
            for k in range(64):
                q = k / 63.0; age = t * 1.35 - 0.35 * (1 - q)
                if age < 0: continue
                a = a0 + age * 4.2 + q * 0.9; R = (0.12 + 0.72 * ease(age, 2)) * s
                w = 0.085 * np.sin(np.pi * q) ** 0.8 * (1 - step(0.30, 0.80, t)) * (0.4 + 0.6 * ease(t * 4)) * wide * (0.6 + 0.4 * s)
                c.deep_ball(np.cos(a) * R, np.sin(a) * R * 0.86, w, tone, 1.0)
    return c.done()


def ring(t, rng):
    """Dust that rolls out over the ground, from above."""
    c = Canvas(wobble(rng, 13), 0.022); n = shreds(rng, t, 0.5)
    m = 24
    for i in rng.permutation(m * 2):
        k = i % m; a = 2 * np.pi * (k + rng.uniform(-0.35, 0.35)) / m; inner = i >= m
        R = (0.30 + 0.53 * ease(t * 1.3, 3)) * (0.87 if inner else 1.0) * rng.uniform(0.94, 1.04)
        r = 0.13 * rng.uniform(0.7, 1.2) * (0.6 + 0.4 * ease(t * 4)) * (0.8 if inner else 1)
        c.ball(np.cos(a) * R, np.sin(a) * R, r, 0.0, 0.05)
    c.tone = soften(c, 6, n)
    c.tear(n, step(0.08, 1.0, t))
    return c.done()


def splat(t, rng):
    """What lies there afterwards, from above: a pool with arms. It opens in the first fifth and dries up in the last third."""
    c = Canvas(wobble(rng, 15), 0.02)
    g = ease(t * 6, 3); dry = step(0.66, 1.0, t)
    shapes = []
    for i in range(15):
        a = 2 * np.pi * (i + rng.uniform(-0.35, 0.35)) / 15; f = rng.uniform(0.55, 0.9); s = rng.uniform(0.6, 1.2)
        for k in range(7):
            q = k / 6.0; shapes.append((np.cos(a) * f * q, np.sin(a) * f * q, 0.085 * s * (1.2 - 0.75 * q if q < 0.9 else 0.95)))
    shapes.append((0, 0, 0.55)); shapes += [(np.cos(a) * 0.3, np.sin(a) * 0.3, 0.3) for a in rng.uniform(0, 6.28, 5)]
    deep = np.full((N, N), -1.0, np.float32)
    for x, y, r in shapes:
        d = np.hypot(c.u - x * g, c.v - y * g); q = r * g * (1 - 0.9 * dry) - d
        k = 0.05; h = np.clip(0.5 + 0.5 * (deep - q) / k, 0, 1); deep = q * (1 - h) + deep * h + k * h * (1 - h)
    n = wobble(rng, 9)[0]
    gy, gx = np.gradient(gaussian_filter(np.clip(deep, 0, 0.12), 2.5))
    lit = np.clip(0.42 + (gx * 0.55 + gy * 0.62) * 55 + 0.0 * n, 0.05, 0.95)     # a raised rim, lit from the upper left
    lit = np.where((n > 1.55) & (deep > 0.06), 1.0, lit)
    c.lay(deep, lit, 0.0)
    return c.done()


def orb(t, rng):
    """A ball of light that turns; the last picture runs into the first."""
    c = Canvas(None)
    d = np.hypot(U, V); a = np.arctan2(V, U)
    for scale, tone in [(0.74, 0.22), (0.62, 0.6), (0.36, 1.0)]:
        R = scale * (1 + 0.05 * np.sin(5 * a + 2 * np.pi * t) + 0.03 * np.sin(8 * a - 4 * np.pi * t))
        c.lay(R - d, np.full_like(U, tone), 1.0)
    for n in range(3):  # bright bands that run over it
        for k in range(14):
            q = k / 13.0; b = 2 * np.pi * (t + n / 3.0) + q * 1.9; R = 0.66 - 0.28 * q
            c.deep_ball(np.cos(b) * R, np.sin(b) * R, 0.055 * np.sin(np.pi * q), 0.97, 1.0)
    return c.done()


def spurt(t, rng):
    """What leaves a muzzle or a mouth: to the right, from the left edge."""
    c = Canvas(wobble(rng, 15), 0.018); n = shreds(rng, t, 0.2)
    for i in range(20):
        v = (i + 0.5) / 20; a = rng.normal(0, 0.10 + 0.16 * (1 - v)); f = ease(t * 2.2, 2.5) * 1.62 * (1 - v)
        r = (0.085 + 0.15 * np.sin(np.pi * min(1, (1 - v) * 1.1)) * ease(t * 2.5)) * rng.uniform(0.8, 1.15) * (1 - 0.4 * t)
        c.ball(-0.88 + np.cos(a) * f, np.sin(a) * f, r, np.clip(1.5 - 2.3 * t - 0.5 * (1 - v), 0, 1), 0.08)
    c.heat = np.clip(c.heat + (n - 0.5) * 0.5, 0, 1); hot_core(c, 1.0 - 0.6 * t)
    c.tear(n, step(0.18, 0.95, t))
    return c.done()


def cut(t, rng):
    """A blade's way: a crescent that runs from below to above, its belly to the right."""
    c = Canvas(wobble(rng, 22), 0.008)
    a = np.arctan2(c.v, c.u + 0.25); d = np.hypot(c.u + 0.25, c.v)
    sweep = -1.35 + 2.9 * ease(t * 2.0, 2.2); back = (sweep - a) / (2.4 * (1 - 0.3 * t))
    gone = step(0.30, 1.0, t)
    for k, (scale, tone) in enumerate([(1.0, 0.2), (0.72, 0.6), (0.42, 1.0)]):
        w = 0.24 * scale * np.clip(1 - back, 0, 1) ** 0.8 * step(-1.35, -0.45, a) * step(1.45, 0.75, a) * (1 - gone)
        s_ = d - 0.90 + 0.10 * np.clip(back, 0, 1)
        deep = np.where(s_ > 0, w * 0.35 - s_, w + s_)
        c.lay(np.minimum(deep, back * 0.25), np.full_like(U, tone), 1.0)
    return c.done()


def claw(t, rng):
    """Three nails that tear downwards."""
    c = Canvas(wobble(rng, 22), 0.010)
    for i, (x0, long) in enumerate([(-0.42, 0.68), (0.0, 0.92), (0.42, 0.74)]):
        sweep = 1.0 - 2.3 * ease((t - 0.03 * i) * 2.6, 2)
        bend = c.u - x0 - 0.26 * (c.v + 0.2) ** 2 + 0.10
        for scale, tone in [(1.0, 0.2), (0.66, 0.6), (0.36, 1.0)]:
            w = 0.115 * scale * np.clip(1 - (np.abs(c.v) / long) ** 2, 0, 1) * step(sweep - 0.02, sweep + 0.25, c.v) * (1 - step(0.35, 1.0, t))
            c.lay(w - np.abs(bend), np.full_like(U, tone), 1.0)
    return c.done()


def dirt(t, rng):
    """Earth thrown up by something heavy: clods on stalks of dust, seen from the side and above."""
    c = Canvas(wobble(rng, 15), 0.022); n = shreds(rng, t, 0.25)
    L = [(rng.normal(0, 0.34), rng.uniform(0.6, 1.1), rng.uniform(0.7, 1.3)) for _ in range(13)]
    for lean, v, s in sorted(L, key=lambda l: -l[1]):
        for k in range(9):
            q = k / 8.0; age = np.clip(t * 1.25, 0, 1.25) * (0.35 + 0.65 * q)
            x = lean * 1.7 * age * v; y = -0.72 + v * (3.5 * age - 2.7 * age * age)
            r = (0.17 * (1 - 0.55 * q) * s) * (0.5 + 0.5 * ease(t * 5)) * (1 - 0.3 * t)
            if y > -0.86: c.ball(x, y, r, 0.0, 0.02, 0.9)
    c.tone = soften(c, 3, n)
    c.tear(n, step(0.25, 1.0, t))
    for lean, v, s in L:
        age = t * 1.25; x = lean * 2.3 * age * v; y = -0.72 + v * (3.9 * age - 2.9 * age * age)
        if y > -0.8: c.ball(x, y, 0.055 * s * (1 - step(0.7, 1, t)), 0.0, 0.0, 0.7)
    return c.done()


def tear(t, rng):
    """The air is torn from top to bottom: ragged lips of light round a dark that has depth, then it closes to a thread."""
    c = Canvas(wobble(rng, 24), 0.006)
    jag = gaussian_filter(rng.standard_normal((N, 2)), (6.5, 0), mode="wrap"); jag /= jag.std()
    open_ = ease(t * 5, 2.5) * (1 - step(0.45, 0.92, t)); tall = 0.93 * ease(t * 7, 2)
    h = np.clip(1 - (np.abs(c.v) / max(tall, 0.01)) ** 1.6, 0, 1)
    bend = 0.10 * np.sin(c.v * 4.0 + 0.6)
    for scale, tone, thin in [(1.0, 0.22, 0.060), (0.84, 0.62, 0.042), (0.68, 1.0, 0.026)]:    # the lips
        w = (0.23 * open_ * scale + thin) * h + 0.032 * jag[:, :1] * h * open_
        w2 = (0.23 * open_ * scale + thin) * h + 0.032 * jag[:, 1:] * h * open_
        x = c.u - bend
        c.lay(np.where(x > 0, w - x, w2 + x), np.full_like(U, tone), 1.0)
    w = (0.23 * open_ * 0.52) * h + 0.032 * jag[:, :1] * h * open_; w2 = (0.23 * open_ * 0.52) * h + 0.032 * jag[:, 1:] * h * open_
    c.lay(np.where(c.u - bend > 0, w - (c.u - bend), w2 + (c.u - bend)), np.full_like(U, 0.04), 1.0)
    return c.done()


FILMS = [blast, puff, flame, splash, star, swirl, ring, splat, orb, spurt, cut, claw, dirt, tear]


def make(name):
    f = next(g for g in FILMS if g.__name__ == name)
    seed = sum(map(ord, name))
    loop = name in ("flame", "orb")
    sheet = np.zeros((4 * CELL, 8 * CELL, 3), np.float32)
    for i in range(F):
        t = i / F if loop else (i + 0.35) / (F - 1)
        img = f(t, np.random.default_rng(seed))
        sheet[i // 8 * CELL:(i // 8 + 1) * CELL, i % 8 * CELL:(i % 8 + 1) * CELL] = img
    os.makedirs(OUT, exist_ok=True)
    Image.fromarray((sheet * 255 + 0.5).astype(np.uint8)).save(os.path.join(OUT, name + ".webp"), quality=88, method=6)


if __name__ == "__main__":
    names = sys.argv[1:] or [f.__name__ for f in FILMS]
    with Pool(4) as p:
        p.map(make, names, 1)
