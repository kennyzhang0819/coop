"""Paints the ground: eight tiles of 6 m as art3d/hd/ground_<name>.webp (colour, height in alpha) and ground_<name>_n.webp
(normal x, normal y, roughness, hollow). python3.13 tools/hd_map/textures.py [name ...]"""
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial import cKDTree

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "art3d", "hd")
N = 1024
METRES = 6.0


def col(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])


def mix(a, b, t):
    if np.ndim(t) == 2 and (np.ndim(a) == 3 or np.ndim(a) == 1):
        t = t[..., None]
    return a + (b - a) * t


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


class Tile:
    def __init__(self, seed):
        self.r = np.random.default_rng(seed)
        self.y, self.x = np.mgrid[0:N, 0:N] / N

    def noise(self, lo, hi=256, slope=1.0):
        """Tiling noise with waves from lo to hi to a tile; mean 0.5, mostly within 0..1."""
        f = np.fft.fftfreq(N) * N
        k = np.hypot(*np.meshgrid(f, f))
        k[0, 0] = 1
        amp = np.where((k >= lo) & (k <= hi), k ** -(slope + 1), 0)
        n = np.fft.ifft2(np.fft.fft2(self.r.standard_normal((N, N))) * amp).real
        return np.clip(0.5 + n / n.std() * 0.2, 0, 1)

    def cells(self, count, warp=0.0, even=0.6, stretch=1.0):
        """Voronoi: which cell, distance to its edge in metres, its points."""
        k = int(round(count ** 0.5))
        g = (np.stack(np.meshgrid(np.arange(k), np.arange(k)), -1).reshape(-1, 2) + 0.5 + (self.r.random((k * k, 2)) - 0.5) * 2 * (1 - even)) / k
        p = np.concatenate([g + [a, b] for a in (-1, 0, 1) for b in (-1, 0, 1)])
        q = np.stack([self.x, self.y], -1)
        if warp:
            q = q + np.stack([self.noise(3, 60, 1.2) - 0.5, self.noise(3, 60, 1.2) - 0.5], -1) * warp
        d, i = cKDTree(p * [1, stretch]).query(q.reshape(-1, 2) * [1, stretch], k=3, workers=-1)
        a, b, c = p[i[:, 0]], p[i[:, 1]], p[i[:, 2]]
        s = q.reshape(-1, 2)

        def edge(o):
            v = o - a
            return ((a + o) / 2 - s) @ np.zeros(2) if False else np.einsum("ij,ij->i", (a + o) / 2 - s, v) / np.maximum(np.linalg.norm(v, axis=1), 1e-6)
        e = np.minimum(edge(b), edge(c))
        return (i[:, 0] % (k * k)).reshape(N, N), e.reshape(N, N) * METRES, (s - a).reshape(N, N, 2) * METRES

    def stones(self, count, small, large, h=None, tone=None, squash=0.75, power=1.7, clear=None):
        """Lays hewn stones, the large first. Gives height in metres and a tone a stone."""
        h = np.zeros((N, N)) if h is None else h
        tone = np.zeros((N, N)) - 1 if tone is None else tone
        sizes = np.sort(small + (large - small) * self.r.random(count) ** power)[::-1]
        for s in sizes:
            cx, cy = self.r.integers(0, N, 2)
            if clear is not None and clear[cy, cx] < self.r.random():
                continue
            px = int(s / METRES * N * 1.25) + 2
            yy, xx = np.mgrid[-px:px + 1, -px:px + 1] / N * METRES / s
            a = self.r.random() * 6.28
            u, v = xx * np.cos(a) + yy * np.sin(a), -xx * np.sin(a) + yy * np.cos(a)
            v = v / self.r.uniform(0.6, 1.0)
            d = np.zeros_like(u)
            k = self.r.integers(5, 8)
            for j in range(k):  # cut by lines, so it has corners
                w = 6.28 * (j + self.r.random() * 0.7) / k
                d = np.maximum(d, (u * np.cos(w) + v * np.sin(w)) / self.r.uniform(0.7, 1.0))
            t = self.r.normal(size=2) * 0.25
            dome = np.clip((1 - d) * 2.4, 0, 1) ** 0.6 * (1 + t[0] * u + t[1] * v) * s * squash * 0.5
            iy, ix = np.ix_((np.arange(-px, px + 1) + cy) % N, (np.arange(-px, px + 1) + cx) % N)
            under = h[iy, ix]
            base = np.median(under) * 0.6
            new = np.where(d < 1, dome + base, -1)
            on = new > under
            h[iy, ix] = np.where(on, new, under)
            tone[iy, ix] = np.where(on, self.r.random(), tone[iy, ix])
        return h, tone


def blur(a, metres):
    return nd.gaussian_filter(a, metres / METRES * N, mode="wrap")


def hollow(h):
    """How far a point lies below its surroundings, small and wide: 1 open, 0 deep in."""
    o = np.zeros_like(h)
    for r, k in ((0.015, 1.0), (0.05, 0.9), (0.16, 0.6)):
        o += np.clip((blur(h, r) - h) / r, -0.4, 1.4) * k
    return np.clip(1 - o * 0.75, 0.12, 1.12)


SOFT = 0.85  # what is left of contrast in things under a tenth of a metre: units have twice as much


def save(name, c, h, rough, depth=1.0, paint=1.0):
    """h in metres. Light and shade that a painter would put there go into the colour, nothing smaller than 0.05 m does."""
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2 * N / METRES * depth
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2 * N / METRES * depth
    l = np.sqrt(gx * gx + gy * gy + 1)
    nx, ny = -gx / l, -gy / l
    o = hollow(h)
    edge = np.clip((h - blur(h, 0.02)) / 0.008, 0, 1)
    c = c * (0.35 + 0.65 * np.clip(o, 0, 1))[..., None] ** paint
    c = c * (1 + 0.30 * paint * edge)[..., None]
    c = c * (1 + 0.18 * paint * (-nx * 0.7 - ny * 0.7))[..., None]
    wide = np.dstack([blur(c[..., i], 0.10) for i in range(3)])
    c = wide + (np.dstack([blur(c[..., i], 0.010) for i in range(3)]) - wide) * SOFT
    rough = np.maximum(rough, 0.8)
    lo, hi = np.percentile(h, 0.5), np.percentile(h, 99.5)
    a = np.clip((h - lo) / (hi - lo + 1e-9), 0, 1)
    put(f"ground_{name}", np.dstack([np.clip(c, 0, 1), a]))
    put(f"ground_{name}_n", np.dstack([nx * 0.5 + 0.5, ny * 0.5 + 0.5, np.clip(rough, 0.05, 1), np.clip(o, 0, 1)]))
    print(name, "mean", (c.mean((0, 1)) * 255).astype(int))


def target(name):
    """From now on everything is written to art3d/hd/<name>/."""
    global OUT
    OUT = os.path.join(ROOT, "art3d", "hd", name)


def put(name, a, q=90):
    os.makedirs(OUT, exist_ok=True)
    Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA").save(os.path.join(OUT, name + ".webp"), quality=q, method=4, exact=True)


# --- the eight ---

def dirt():  # packed earth: broad soft tones, worn smooth, here and there a crumbled spot with its stones
    t = Tile(11)
    big, mid, fine = t.noise(2, 6, 1.4), t.noise(5, 22, 1.2), t.noise(50, 400, 0.4)
    crumbled = step(0.60, 0.84, t.noise(2, 10, 0.9))
    clods = t.noise(14, 60, 0.9)
    s, tone = t.stones(260, 0.05, 0.15, squash=0.6, power=2.6, clear=0.06 + 0.8 * crumbled)
    h = big * 0.06 + mid * 0.03 + crumbled * (clods - 0.6) * 0.03 + fine * 0.0015
    c = mix(col("#483d39"), col("#5e4e43"), step(0.25, 0.75, big))
    c = mix(c, col("#6a584a"), step(0.55, 0.8, mid) * 0.3)
    c = mix(c, col("#3d3432"), crumbled * (0.25 + 0.4 * step(0.55, 0.4, clods)))
    on = s > 0
    c = np.where(on[..., None], mix(col("#574e4b"), col("#7d7067"), np.clip(tone, 0, 1)), c)
    save("dirt", c, h + s * 0.6, 0.93 - 0.1 * on)


def gravel():
    t = Tile(12)
    big = t.noise(2, 10)
    s, tone = t.stones(1500, 0.075, 0.26, squash=0.55, power=1.8)
    fine = t.noise(60, 420, 0.3)
    c = mix(col("#443f46"), col("#746c6e"), np.clip(tone, 0, 1) ** 1.3)
    c = mix(c, col("#7d6250"), (np.clip(tone * 7 % 1, 0, 1) > 0.78) * 0.6)
    c = np.where((s > 0.002)[..., None], c, col("#2c2729"))
    c = c * (0.8 + 0.25 * fine + 0.2 * big)[..., None]
    save("gravel", c, s + big * 0.03 + fine * 0.002, 0.9 - 0.08 * tone, 0.9)


def crust():  # dried flats, in plates
    t = Tile(13)
    i, e, q = t.cells(100, 0.05, 0.45)
    i2, e2, _ = t.cells(225, 0.03, 0.4)
    k = t.r.random(100)
    big, fine = t.noise(2, 20), t.noise(40, 400, 0.5)
    tilt = np.stack([t.r.normal(size=100), t.r.normal(size=100)], -1)[i]
    worn = step(0.35, 0.65, t.noise(2, 8))
    gap = step(0.0, 0.035, e - 0.006 - 0.012 * fine) * worn + (1 - worn) * step(-0.03, 0.02, e)
    gap2 = step(0.0, 0.015, e2 + 0.004)
    h = gap * 0.045 + gap2 * 0.008 * (k[i] > 0.75) + (tilt * q).sum(-1) * 0.02 + fine * 0.004 + big * 0.02
    c = mix(col("#5f4f46"), col("#806a57"), k[i] * 0.45 + big * 0.55)
    c = mix(c, col("#927e69"), step(0.6, 0.95, big) * 0.4)
    c = mix(col("#2f2523"), c, 0.12 + 0.88 * gap)
    c = c * (0.86 + 0.24 * fine)[..., None]
    save("crust", c, h, 0.92 + 0 * h)


def ash():  # fine dark soot, blown in waves
    t = Tile(14)
    big, fine = t.noise(2, 14), t.noise(60, 450, 0.2)
    w = np.sin((t.y * 30 + t.x * 6 + (t.noise(3, 26, 1.2) - 0.5) * 3.2) * 6.2832) * step(0.2, 0.6, t.noise(6, 40))
    amp = step(0.35, 0.75, t.noise(2, 7))
    clods = t.noise(9, 40, 0.9)
    h = big * 0.05 + clods * 0.014 + (w * 0.5 + 0.5) ** 1.5 * 0.004 * amp + fine * 0.003
    s, tone = t.stones(60, 0.05, 0.12, squash=0.6, power=2)
    c = mix(col("#2f2a30"), col("#544a4d"), step(0.2, 0.8, big))
    c = mix(c, col("#6b5c58"), step(0.55, 0.85, clods) * 0.45)
    c = c * (0.85 + 0.3 * fine)[..., None]
    c = np.where((s > 0)[..., None], col("#6d625f") * (0.7 + 0.5 * tone[..., None]), c)
    save("ash", c, h + s * 0.7, 0.88 + 0.1 * fine)


def rock():  # hewn bedrock
    t = Tile(15)
    h = np.zeros((N, N))
    tone = np.zeros((N, N))
    for n, a in ((36, 0.6), (144, 0.2)):
        i, e, q = t.cells(n, 0.07, 0.35)
        g = t.r.normal(size=(n, 2))[i]
        up = t.r.random(n)[i]
        h += ((g * q).sum(-1) * 0.5 + up * 0.16 + np.clip(e * 2, 0, 0.12)) * a
        tone += up * a
    fine, big = t.noise(30, 400, 0.6), t.noise(2, 10)
    lines = np.sin((t.y * 22 + t.x * 5 + (t.noise(2, 12) - 0.5) * 5) * 6.2832) * 0.5 + 0.5
    h += lines * 0.012 + fine * 0.012
    c = mix(col("#4a434b"), col("#83767a"), np.clip(tone * 1.1, 0, 1))
    c = mix(c, col("#8d7464"), step(0.5, 0.8, big) * 0.55)
    c = mix(c, col("#a3979a"), step(0.75, 1, lines) * 0.2)
    c = c * (0.8 + 0.35 * fine)[..., None]
    save("rock", c, h, 0.86 + 0.1 * fine, 0.8)


def plates():  # an iron floor: 4 x 4 plates of 1.5 m, each of its own kind
    t = Tile(16)
    k = 4
    s = METRES / k
    gx, gy = (t.x * k).astype(int), (t.y * k).astype(int)
    u, v = (t.x * k % 1) * s, (t.y * k % 1) * s  # metres within a plate
    kind = np.array([[0, 1, 0, 2], [3, 0, 4, 0], [0, 2, 0, 1], [4, 0, 3, 0]])[gy, gx]
    luck = t.r.random((k, k))[gy, gx]

    def box(x0, y0, x1, y1, soft=0.012):
        d = np.minimum(np.minimum(u - x0, x1 - u), np.minimum(v - y0, y1 - v))
        return np.clip(d / soft, 0, 1)
    h = box(0.018, 0.018, s - 0.018, s - 0.018, 0.02) * 0.03
    grime = t.noise(3, 40)
    fine = t.noise(60, 420, 0.4)
    # cross plates with a boss, ribs, a grate, treads
    inner = box(0.16, 0.16, s - 0.16, s - 0.16, 0.015)
    h += np.where(kind == 0, inner * 0.010, 0)
    r = np.hypot(u - s / 2, v - s / 2)
    lozenge = np.clip((0.46 - (np.abs(u - s / 2) + np.abs(v - s / 2))) / 0.015, 0, 1)
    h += np.where(kind == 1, inner * 0.006 + lozenge * 0.012 - np.clip((0.2 - r) / 0.012, 0, 1) * 0.02 + np.clip((0.13 - r) / 0.012, 0, 1) * 0.02, 0)
    bars = np.clip((0.036 - np.abs((u / 0.115) % 1 - 0.5) * 0.115) / 0.008, 0, 1)
    deep = np.where(kind == 2, inner, 0)
    h = np.where((kind == 2) & (inner > 0), h - inner * 0.07 + bars * inner * 0.065, h)
    a, b = (u + v) / 0.19, (u - v) / 0.19
    tread = np.maximum(step(0.3, 0.42, 0.5 - np.abs(a % 1 - 0.5)) * (np.floor(b) % 2), step(0.3, 0.42, 0.5 - np.abs(b % 1 - 0.5)) * (np.floor(a) % 2))
    h += np.where(kind == 3, inner * tread * 0.007, 0)
    half = np.clip((np.abs(v - s / 2) - 0.012) / 0.012, 0, 1) * np.clip((np.abs(u - s / 3) - 0.012) / 0.012, 0, 1)
    h -= np.where(kind == 4, (1 - half) * 0.02, 0)
    rivets = np.zeros((N, N))
    for px, py in [(0.085, 0.085), (s - 0.085, 0.085), (0.085, s - 0.085), (s - 0.085, s - 0.085), (s / 2, 0.085), (s / 2, s - 0.085), (0.085, s / 2), (s - 0.085, s / 2)]:
        rivets = np.maximum(rivets, np.sqrt(np.clip(1 - ((u - px) ** 2 + (v - py) ** 2) / 0.026 ** 2, 0, 1)))
    h += rivets * 0.014
    dent = step(0.62, 0.85, t.noise(3, 14))
    h -= dent * 0.008
    scr = np.zeros((N, N))
    for j in range(70):  # scratches
        a = t.r.random() * 3.14
        p, q = t.r.random(2)
        dx, dy = (t.x - p + 0.5) % 1 - 0.5, (t.y - q + 0.5) % 1 - 0.5
        along, off = dx * np.cos(a) + dy * np.sin(a), -dx * np.sin(a) + dy * np.cos(a)
        scr = np.maximum(scr, (np.abs(along) < t.r.uniform(0.01, 0.06)) * np.clip(1 - np.abs(off) * N / 1.3, 0, 1) * t.r.uniform(0.3, 0.9))
    c = mix(col("#474d57"), col("#626872"), luck)
    c = np.where((kind == 3)[..., None], c * 0.85, c)
    c = mix(c, col("#63493b"), step(0.55, 0.85, grime + (hollow(h) < 0.8) * 0.18) * 0.42)
    c = mix(c, col("#33302f"), step(0.45, 0.15, grime) * 0.4)
    c = mix(c, col("#8f959c"), scr * 0.5)
    c = mix(c, col("#14141a"), np.where(kind == 2, inner * (1 - bars), 0) * 0.85)
    c = c * (0.86 + 0.25 * fine)[..., None]
    rough = 0.5 + 0.35 * step(0.5, 0.8, grime) - 0.12 * scr + 0.1 * fine
    save("plates", c, h, rough, 1.0, 1.15)


def stone(smooth=None):  # flags of a great old floor, of every size
    t = Tile(17)
    q = 12  # a flag is so many half metres
    who = np.zeros((q, q), int) - 1
    box_ = {}
    n = 0
    for (w, l), want in (((4, 3), 3), ((3, 4), 2), ((3, 3), 3), ((3, 2), 5), ((2, 3), 5), ((2, 2), 9), ((2, 1), 16), ((1, 2), 16), ((1, 1), 200)):
        for _ in range(900):
            if want == 0:
                break
            gx, gy = t.r.integers(0, q, 2)
            cy, cx = np.arange(gy, gy + l) % q, np.arange(gx, gx + w) % q
            if (who[np.ix_(cy, cx)] >= 0).any():
                continue
            who[np.ix_(cy, cx)] = n
            box_[n] = (gx, gy, w, l)
            n += 1
            want -= 1
    fx, fy = t.x * q, t.y * q
    i = who[fy.astype(int), fx.astype(int)]
    bx = np.array([box_[k] for k in range(n)])[i]
    u, v = (fx - bx[..., 0]) % q * 0.5, (fy - bx[..., 1]) % q * 0.5
    wob = (t.noise(10, 80) - 0.5) * 0.022
    e = np.minimum(np.minimum(u, bx[..., 2] * 0.5 - u), np.minimum(v, bx[..., 3] * 0.5 - v)) + wob
    corner = np.minimum(u, bx[..., 2] * 0.5 - u) + np.minimum(v, bx[..., 3] * 0.5 - v)
    e = np.minimum(e, (corner - 0.07) * 0.7)
    k = t.r.random(n)[i]
    _, ce, _ = t.cells(49, 0.12, 0.2)
    crack = np.where((t.r.random(n) > 0.6)[i], 1 - step(0.0, 0.014, ce), 0)
    fine, big = t.noise(40, 420, 0.4), t.noise(2, 14)
    chip = step(0.70, 0.8, t.noise(10, 60)) * step(0.14, 0.03, e)
    tilt = ((t.r.normal(size=n)[i]) * (u - bx[..., 2] * 0.25) + (t.r.normal(size=n)[i]) * (v - bx[..., 3] * 0.25)) * 0.008
    h = step(0.004, 0.04, e) * 0.04 + k * 0.016 + tilt - crack * 0.025 - chip * 0.02 + fine * 0.003
    c = mix(col("#4b4c56"), col("#676670"), k * 0.6 + big * 0.4)
    c = mix(c, col("#6b5d55"), (k * 7 % 1 > 0.72) * 0.6)
    c = mix(c, col("#5a4a42"), step(0.55, 0.9, big) * 0.5)
    c = mix(col("#262429"), c, step(-0.002, 0.03, e) * (1 - crack * 0.75))
    if smooth:
        k3 = np.round(k * 3) / 3
        return smooth("stone", mix(col("#46444f"), mix(col("#5f606d"), col("#7a7884"), k3), step(0.0, 0.05, e - wob)), step(0.0, 0.06, e - wob) * 0.05 + k3 * 0.012)
    c = c * (0.88 + 0.22 * fine)[..., None]
    save("stone", c, h, 0.80 + 0.12 * fine, 1.0, 0.9)


def scrap():  # what a yard leaves behind, trodden in
    t = Tile(18)
    big, fine = t.noise(2, 14), t.noise(50, 420, 0.4)
    h = big * 0.05 + fine * 0.005
    c = mix(col("#2b2526"), col("#4a3a33"), step(0.3, 0.75, big)) * (0.85 + 0.3 * fine)[..., None]
    rough = np.full((N, N), 0.85) - 0.45 * step(0.62, 0.7, t.noise(2, 9))
    tones = [col(q) for q in ("#6d4632", "#55575e", "#7d5a3c", "#3d4047", "#8a5636", "#6a6d74")]
    for j in range(120):
        w, l = t.r.uniform(0.04, 0.085), t.r.uniform(0.14, 0.36)
        ring = t.r.random() < 0.18
        a, (cx, cy) = t.r.random() * 6.28, t.r.integers(0, N, 2)
        px = int(max(w, l) / METRES * N * 1.1) + 3
        yy, xx = np.mgrid[-px:px + 1, -px:px + 1] / N * METRES
        u, v = xx * np.cos(a) + yy * np.sin(a), -xx * np.sin(a) + yy * np.cos(a)
        if ring:
            l = w * 1.6
            d = w * 0.35 - np.abs(np.hypot(u, v) - l * 0.8)
        else:
            d = np.minimum(l - np.abs(u), w - np.abs(v))
        iy, ix = np.ix_((np.arange(-px, px + 1) + cy) % N, (np.arange(-px, px + 1) + cx) % N)
        tilt = t.r.normal() * 0.06
        on = (d > 0) & (fine[iy, ix] * 0.02 < d + 0.012)
        top = np.clip(d / 0.008, 0, 1) * 0.016 + u * tilt + np.median(h[iy, ix])
        on &= top > h[iy, ix] - 0.004
        h[iy, ix] = np.where(on, top, h[iy, ix])
        tone = tones[t.r.integers(len(tones))] * t.r.uniform(0.7, 1.15)
        c[iy, ix] = np.where(on[..., None], tone * (0.8 + 0.4 * fine[iy, ix])[..., None], c[iy, ix])
        rough[iy, ix] = np.where(on, 0.55, rough[iy, ix])
    save("scrap", c, h, rough)


ALL = [dirt, gravel, crust, ash, rock, plates, stone, scrap]
if __name__ == "__main__":
    for f in ALL:
        if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]:
            f()
