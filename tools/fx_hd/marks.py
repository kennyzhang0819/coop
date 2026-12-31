"""Paints what a fight leaves on the ground: python3 tools/fx_hd/marks.py. Writes art3d/fx/marks.webp (colour, and how much
covers) and marks_n.webp (which way it leans in red and green, embers in blue). 4 x 4 pictures of 256, order in NAMES."""
import os
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, distance_transform_edt

OUT = os.path.join(os.path.dirname(__file__), "..", "..", "art3d", "fx")
C = 256
NAMES = ["crater", "scorch", "scorch2", "cracks", "claws", "blood", "blood2", "goo", "burn", "pocks", "furrow", "leaves", "blast", "slab", "ash", "wet"]
Y, X = np.mgrid[0:C, 0:C].astype(np.float32)
U = (X + 0.5) / C * 2 - 1; V = (Y + 0.5) / C * 2 - 1
R = np.hypot(U, V); A = np.arctan2(V, U)
RNG = np.random.default_rng(4)


def noise(size, rng=RNG):
    n = gaussian_filter(rng.standard_normal((C, C)), size, mode="wrap")
    return n / n.std()


def fbm(size):
    return noise(size) * 0.6 + noise(size / 2) * 0.3 + noise(size / 4) * 0.18


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def rays(n, seed):
    """How far out it reaches in each direction: long and short tongues."""
    rng = np.random.default_rng(seed); k = np.zeros_like(A)
    for i in range(n):
        a = rng.uniform(-np.pi, np.pi); w = rng.uniform(0.04, 0.16); p = rng.uniform(0.2, 1)
        d = np.angle(np.exp(1j * (A - a)))
        k = np.maximum(k, p * np.exp(-(d / w) ** 2))
    return k


def col(*hex_):
    return np.array([[int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)] for h in hex_])


def mix(a, b, t):
    return a * (1 - t[..., None]) + b * t[..., None]


def flat(c):
    return np.broadcast_to(col(c)[0], (C, C, 3)).copy()


def cracks(n, seed, reach=0.92, wide=0.018, branch=0.5):
    """Lines that wander outwards, thinner and thinner, with side ways."""
    rng = np.random.default_rng(seed); d = np.zeros((C, C), np.float32)
    def walk(x, y, a, length, w, depth):
        k = int(length * C / 3)
        for i in range(k):
            a += rng.normal(0, 0.16); x += np.cos(a) * 3 / C * 2 * 0.5; y += np.sin(a) * 3 / C * 2 * 0.5
            ww = max(w * (1 - i / k) ** 0.7, 0.004) * C / 2
            px, py = (x + 1) / 2 * C, (y + 1) / 2 * C; r = int(ww + 2)
            x0, y0 = int(px), int(py)
            if not (r < x0 < C - r - 1 and r < y0 < C - r - 1): return
            s = np.s_[y0 - r:y0 + r + 1, x0 - r:x0 + r + 1]
            d[s] = np.maximum(d[s], np.clip(ww + 0.7 - np.hypot(X[s] - px, Y[s] - py), 0, 1))
            if depth < 2 and rng.uniform() < branch * 3 / C * 6:
                walk(x, y, a + rng.choice([-1, 1]) * rng.uniform(0.5, 1.0), length * (1 - i / k) * 0.6, w * 0.6, depth + 1)
    for i in range(n):
        a = 2 * np.pi * (i + rng.uniform(-0.3, 0.3)) / n
        walk(np.cos(a) * 0.05, np.sin(a) * 0.05, a, reach * rng.uniform(0.6, 1), wide, 0)
    return d


def splat(seed, n, stretch=1.0, size=0.30):
    """A pool, the arms it threw and the drops beyond."""
    rng = np.random.default_rng(seed); f = np.zeros((C, C), np.float32)
    def dot(x, y, r, s=1.0, a=0.0):
        dx = U - x; dy = V - y; al = (dx * np.cos(a) + dy * np.sin(a)) / s; ac = -dx * np.sin(a) + dy * np.cos(a)
        return np.exp(-(al * al + ac * ac) / (r * r))
    for _ in range(6): f += dot(*rng.normal(0, size * 0.33, 2), size * rng.uniform(0.6, 1))
    for _ in range(n):
        a = rng.uniform(-np.pi, np.pi); d = rng.uniform(0.25, 0.9) ** 0.8; r = rng.uniform(0.015, 0.075) * (1.25 - d)
        f += dot(np.cos(a) * d * 0.95, np.sin(a) * d * 0.95, r, rng.uniform(1, 2.4) * stretch, a)
        if rng.uniform() < 0.45:
            for q in np.linspace(0.2, d, 7): f += 0.55 * dot(np.cos(a) * q, np.sin(a) * q, r * 0.7, 1.6, a)
    return f * (1 + 0.13 * noise(5))


def make():
    out = {}
    n1, n2 = fbm(22), fbm(9)
    # crater: a bowl, a thrown up rim in clods, dark inside, light earth outside
    e = R * (1 + 0.10 * n1) / 0.9; ray = rays(22, 3)
    h = -0.62 * np.exp(-(e / 0.34) ** 4) + 0.42 * np.exp(-((e - 0.50) / 0.105) ** 2) * (1 + 0.45 * noise(6)) + 0.05 * n2 * np.exp(-(e / 0.75) ** 4) + 0.09 * ray * np.exp(-((e - 0.68) / 0.18) ** 2)
    c = mix(flat("6d5a45"), flat("1c1714"), step(0.52, 0.30, e)); c = mix(c, flat("3a2e25"), step(0.55, 0.80, e))
    c *= (0.85 + 0.18 * n2)[..., None]
    a = np.maximum(step(0.70, 0.58, e), step(0.98, 0.5, e) * np.clip(0.25 + ray, 0, 1) * 0.85)
    ember = np.clip(noise(3) - 0.8, 0, 1) * step(0.40, 0.18, e)
    out["crater"] = (c, a, h * 26, ember)
    for name, seed in (("scorch", 5), ("scorch2", 6)):
        ray = rays(26, seed); n1, n2 = fbm(20), fbm(6)
        e = R / (0.42 + 0.50 * ray + 0.10 * n1)
        a = step(1.15, 0.35, e) * np.clip(0.94 + 0.12 * n2, 0, 1)
        c = mix(flat("15110f"), flat("33281f"), step(0.4, 1.0, e)) * (1 + 0.22 * n2)[..., None]
        out[name] = (c, a * 0.92, n2 * 1.1, np.clip(noise(2.5) - 0.9, 0, 1) * step(0.7, 0.2, e))
    d = cracks(9, 7); wide = gaussian_filter(d, 3)
    out["cracks"] = (mix(flat("2c231c"), flat("0d0a09"), d), np.maximum(d, wide * 0.55), -gaussian_filter(d, 1.0) * 9, d * 0.8 * step(0.6, 0.1, R))
    # three gouges with earth heaped at their sides
    g = np.zeros((C, C)); heap = np.zeros((C, C))
    for i, (o, l, w) in enumerate(((-0.36, 0.72, 0.075), (0.02, 0.92, 0.095), (0.40, 0.66, 0.07))):
        x = U; y = V - o - 0.16 * U * U + 0.02 * n1; along = np.abs(x + 0.04 * i) / l
        ww = w * np.clip(1 - along ** 2.2, 0, 1) * (1 + 0.12 * n2) + 1e-4
        g = np.maximum(g, np.clip(1.4 - np.abs(y) / ww, 0, 1) * (along < 1)); heap = np.maximum(heap, np.exp(-((np.abs(y) - ww * 1.45) / (ww * 0.5 + 0.008)) ** 2) * (along < 0.95) * np.clip(0.8 + 0.4 * noise(4), 0, 1.4))
    out["claws"] = (mix(flat("7b664c"), flat("1d1612"), np.clip(g * 1.2, 0, 1)), np.clip(np.maximum(g, heap * 0.85), 0, 1), -g * 15 + heap * 9, g * 0)
    for name, seed, c1, c2 in (("blood", 11, "6e0f0b", "2b0604"), ("blood2", 12, "6e0f0b", "2b0604"), ("goo", 13, "ffffff", "5c5c5c"), ("wet", 14, "ffffff", "8c8c8c")):
        f = splat(seed, 46 if name != "wet" else 12, size=0.30 if name != "wet" else 0.5); a = step(0.36, 0.52, f)
        inner = np.clip((f - 0.4) / 0.8, 0, 1)
        out[name] = (mix(flat(c1), flat(c2), step(0.0, 0.35, inner) * 0.75), a * (0.94 if name != "wet" else 0.8), gaussian_filter(np.minimum(f, 1.1), 1.5) * 17, a * 0)
    # a stripe that a ray burnt: along x
    y = V + 0.05 * n1; k = np.clip(1.05 - np.abs(U) ** 6, 0, 1)
    a = np.exp(-(y / 0.30) ** 2 * (1 + 0.5 * n2)) * k; core = np.exp(-(y / 0.075) ** 2) * k * np.clip(1 + 0.4 * n2, 0, 2)
    out["burn"] = (mix(flat("241a13"), flat("0b0807"), np.clip(core, 0, 1)), np.clip(a * 1.1, 0, 0.92), -core * 7 + 2.5 * np.exp(-((np.abs(y) - 0.14) / 0.05) ** 2) * k, np.clip(core, 0, 1))
    p = np.zeros((C, C)); ph = np.zeros((C, C)); rng = np.random.default_rng(15)
    for _ in range(11):
        x, y = rng.normal(0, 0.36, 2); r = rng.uniform(0.05, 0.12); q = np.hypot(U - x, V - y) / r
        p = np.maximum(p, step(1.9, 0.7, q)); ph += -1.0 * np.exp(-q ** 4) + 0.55 * np.exp(-((q - 1.25) / 0.3) ** 2)
    out["pocks"] = (mix(flat("6a5641"), flat("1b1512"), step(0.3, 0.95, p)), p * 0.95 * step(1, 0.8, R), ph * 9, p * 0)
    y = V + 0.03 * n1; k = np.clip(1 - np.abs(U) ** 4, 0, 1); f = np.exp(-(y / (0.20 * k + 0.01)) ** 4) * k; heap = np.exp(-((np.abs(y) - 0.31 * k) / 0.09) ** 2) * k * np.clip(0.8 + 0.4 * noise(5), 0, 1.5)
    out["furrow"] = (mix(flat("75614a"), flat("2a2019"), f), np.clip(np.maximum(f, heap * 0.9), 0, 1) * 0.95, -f * 15 + heap * 13, f * 0)
    # leaves strewn about: grey, the game colours them
    lc = np.zeros((C, C, 3)); la = np.zeros((C, C)); lh = np.zeros((C, C)); rng = np.random.default_rng(17)
    for _ in range(75):
        a = rng.uniform(-np.pi, np.pi); d = 0.85 * np.sqrt(rng.uniform()); t = rng.uniform(-np.pi, np.pi); l = rng.uniform(0.05, 0.10); dx = U - np.cos(a) * d; dy = V - np.sin(a) * d
        x = (dx * np.cos(t) + dy * np.sin(t)) / l; y = (-dx * np.sin(t) + dy * np.cos(t)) / l
        m = np.clip((0.42 * (1 - x * x) * (1 + 0.4 * x) - np.abs(y)) * l * C / 2, 0, 1) * (np.abs(x) < 1); g_ = rng.uniform(0.5, 1.0) * (0.8 + 0.25 * (y > 0) + 0.2 * (np.abs(y) < 0.06))
        lc = mix(lc, np.broadcast_to(np.array([1, 1, 1.0]), (C, C, 3)) * np.clip(g_, 0, 1)[..., None], m); la = np.maximum(la, m); lh = np.where(m > 0.5, 2 + np.abs(y) * 5, lh)
    out["leaves"] = (lc, la, gaussian_filter(lh, 0.7), la * 0)
    ray = rays(40, 18); e = R + 0.03 * fbm(12); a = np.clip(np.exp(-((e - 0.72) / 0.12) ** 2) * (0.6 + 0.4 * fbm(6)) + ray * step(0.95, 0.4, e) * 0.55, 0, 1) * step(1, 0.86, R)
    out["blast"] = (mix(flat("8a7a66"), flat("b8ab96"), step(0.5, 0.8, e)), a * 0.75, a * 5, a * 0)
    # a slab of ground pressed in and broken
    d = cracks(8, 21, 0.95, 0.03, 0.9); cells = np.zeros((C, C)); q = np.random.default_rng(22)
    lab = np.argmin(np.stack([np.hypot(U - x, V - y) * (1 + 0.0 * i) for i, (x, y) in enumerate(q.normal(0, 0.45, (26, 2)))]), 0); lean = q.normal(0, 1, (26, 2)); hh = q.uniform(-1, 1, 26)
    border = (lab != np.roll(lab, 1, 0)) | (lab != np.roll(lab, 1, 1)); near = np.exp(-(distance_transform_edt(~border) / 1.6) ** 2)
    m = step(0.85, 0.62, R * (1 + 0.12 * fbm(20))); h = (lean[lab, 0] * U + lean[lab, 1] * V) * 5 + hh[lab] * 2.5
    out["slab"] = (mix(flat("55483b"), flat("100c0a"), np.clip(near * 1.1, 0, 1)) * (0.9 + 0.2 * hh[lab])[..., None], np.clip(m * (0.62 + near), 0, 0.96), h * m - near * 9 - 7 * np.exp(-(R / 0.4) ** 2), near * 0)
    n1 = fbm(24); a = step(1.0, 0.25, R * (1 + 0.25 * n1)) * np.clip(0.6 + 0.35 * fbm(7), 0, 1)
    out["ash"] = (flat("8d857c") * (0.9 + 0.12 * fbm(5))[..., None], a * 0.6, fbm(5) * 0.9, a * 0)
    big = np.zeros((C * 4, C * 4, 4)); low = np.zeros((C * 4, C * 4, 3))
    rim = np.clip((1 - np.maximum(np.abs(U), np.abs(V))) / 0.05, 0, 1)
    for i, n in enumerate(NAMES):
        c, a, h, em = out[n]; s = np.s_[i // 4 * C:i // 4 * C + C, i % 4 * C:i % 4 * C + C]
        gx = np.gradient(gaussian_filter(h, 0.8), axis=1); gy = np.gradient(gaussian_filter(h, 0.8), axis=0); l = np.sqrt(1 + gx * gx + gy * gy)
        big[s] = np.concatenate([np.clip(c, 0, 1), np.clip(a * rim, 0, 1)[..., None]], -1)
        low[s] = np.stack([-gx / l * 0.5 + 0.5, -gy / l * 0.5 + 0.5, np.clip(em, 0, 1)], -1)
    Image.fromarray((big * 255 + 0.5).astype(np.uint8)).save(os.path.join(OUT, "marks.webp"), quality=90, alpha_quality=95, method=5, exact=True)
    Image.fromarray((low * 255 + 0.5).astype(np.uint8)).save(os.path.join(OUT, "marks_n.webp"), quality=92, method=5)
    # for looking at
    n = low[..., :2] * 2 - 1; lit = np.clip(0.55 - n[..., 0] * 0.6 - n[..., 1] * 0.6, 0, 1.4)[..., None]
    g = np.array([0.42, 0.34, 0.27]); a = big[..., 3:]
    return Image.fromarray((np.clip((g * (1 - a) + big[..., :3] * a) * (1 - a + a * lit * 1.4) + low[..., 2:] * a * np.array([1, .4, .1]), 0, 1) * 255).astype(np.uint8))


if __name__ == "__main__":
    pic = make()
    if "look" in os.environ:
        pic.save(os.environ["look"])
