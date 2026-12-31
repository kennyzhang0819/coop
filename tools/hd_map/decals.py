"""What lies on the ground: 16 pictures on one sheet of 4 x 4, art3d/hd/decals.webp and _n: python3.13 tools/hd_map/decals.py"""
import numpy as np
from scipy import ndimage as nd

import os

import textures as T
from textures import col, mix, step

M = 512
y, x = (np.mgrid[0:M, 0:M] + 0.5) / M * 2 - 1
rad = np.hypot(x, y)
ang = np.arctan2(y, x)
rng = np.random.default_rng(5)


def noise(lo, hi=90, slope=1.0):
    f = np.fft.fftfreq(M) * M
    k = np.hypot(*np.meshgrid(f, f))
    k[0, 0] = 1
    n = np.fft.ifft2(np.fft.fft2(rng.standard_normal((M, M))) * np.where((k >= lo) & (k <= hi), k ** -(slope + 1), 0)).real
    return np.clip(0.5 + n / n.std() * 0.2, 0, 1)


def soft(d=0.9, w=0.35):
    return step(d, d - w, rad + (noise(2, 20) - 0.5) * 0.5)


def out(c, a, h=None):
    c = np.broadcast_to(np.asarray(c, float), (M, M, 3)) * (1.0 if SMOOTH else 0.92 + 0.16 * noise(5, 40, 0.9)[..., None])
    a = nd.gaussian_filter(a, 1.5 if SMOOTH else 1.2)
    h = np.zeros((M, M)) if h is None else h
    gy, gx = np.gradient(nd.gaussian_filter(h, 0.8))
    l = np.sqrt(gx ** 2 + gy ** 2 + 1)
    return np.dstack([c, a * step(1.0, 0.94, np.maximum(abs(x), abs(y)))]), np.dstack([-gx / l * 0.5 + 0.5, -gy / l * 0.5 + 0.5])


SMOOTH = os.environ.get("SMOOTH") == "1"  # thick, few, unworn


def crack(arms):
    h = np.zeros((M, M))
    for a in range(arms):
        p, t = np.zeros(2), a * 6.283 / arms + rng.random()
        todo = [(p, t, 1.0)]
        while todo:
            p, t, w = todo.pop()
            for s in range(60):
                t += rng.normal() * (0.16 if SMOOTH else 0.28)
                was, p = p, p + np.array([np.cos(t), np.sin(t)]) * 0.022
                w -= 0.017
                if w <= 0.05 or np.abs(p).max() > 0.95:
                    break
                r = (0.034 if SMOOTH else 0.022) * w + 0.004
                d = p - was
                k = np.clip(((x - was[0]) * d[0] + (y - was[1]) * d[1]) / (d @ d), 0, 1)
                h = np.maximum(h, np.clip(1.4 - np.hypot(x - was[0] - k * d[0], y - was[1] - k * d[1]) / r, 0, 1))
                if rng.random() < (0.02 if SMOOTH else 0.05) and w > 0.3:
                    todo.append((p, t + rng.choice([-1, 1]) * rng.uniform(0.5, 1.1), w * 0.7))
    return out(col("#17110f"), h * 0.88, -h * 3)


def stain(c, a, d=0.85):
    return out(col(c), soft(d) * a * (0.65 + 0.5 * noise(4, 60)))


def treads():
    a = np.zeros((M, M))
    for s in (-0.52, 0.52):
        u = np.abs(x - s) / 0.27
        bars = step(0.32, 0.18, np.abs((y * (6 if SMOOTH else 8) + np.abs(x - s) * 3) % 1 - 0.5))
        a = np.maximum(a, step(1.0, 0.85, u) * (0.32 + 0.68 * bars))
    a *= step(1.0, 0.45, abs(y)) * (1.0 if SMOOTH else step(0.28, 0.6, noise(3, 30)))
    return out(col("#2e2420"), a * 0.6, -a * 3)


def scorch():
    rays = step(0.35, 0.8, noise(3, 30) + 0.25 * np.sin(ang * 13 + 3 * noise(2, 9)))
    if SMOOTH:
        return out(col("#2b2527"), step(0.9, 0.35, rad * (1 + 0.16 * np.cos(ang * 9))) * 0.65)
    a = step(0.95, 0.12, rad + rays * 0.35 + (noise(16, 120, 0.5) - 0.5) * 0.5)
    a = a * step(0.05, 0.5, a + (noise(8, 40, 0.9) - 0.5) * 0.5)
    return out(mix(col("#0c0a0b"), col("#3a2c25"), step(0.2, 0.9, rad)), a * 0.9)


def grate():
    ring = step(0.80, 0.79, rad)
    rim = ring * step(0.66, 0.67, rad)
    bars = step(0.36, 0.28, np.abs((x * 7) % 1 - 0.5)) * step(0.68, 0.67, rad)
    h = np.maximum(rim, bars * 0.7)
    c = mix(col("#0b0b0e"), mix(col("#4c515a"), col("#6f4a34"), step(0.5, 0.75, noise(3, 30))), h)
    lit = np.clip(h - nd.gaussian_filter(h, 3), 0, 1)
    dirt = step(0.95, 0.75, rad) * 0.6
    return out(c + lit[..., None] * 0.35, np.maximum(ring, dirt), h * 6)


def paint_(shape, c="#c98f2e"):
    worn = 0.9 if SMOOTH else step(0.30, 0.56, noise(4, 60, 0.7))
    return out(col(c), shape * worn * 0.78)


def hazard():
    return paint_(step(0.36, 0.35, abs(y)) * step(0.32, 0.36, (x * 3.5 + y * 3.5) % 1) * step(0.93, 0.92, abs(x)))


def sigil():
    r = (np.abs(rad - 0.82) < 0.05) | (np.abs(rad - 0.62) < 0.02)
    for k in range(8):
        a = (ang - k * np.pi / 4 + np.pi) % (2 * np.pi) - np.pi
        u, v = rad * np.cos(a), rad * np.sin(a)
        r |= (u > 0.16) & (u < 0.56) & (np.abs(v) < 0.075 * (1 - (u - 0.16) / 0.4) + 0.01)
    r |= (rad < 0.15) & (rad > 0.09)
    return paint_(nd.gaussian_filter(r.astype(float), 1.0), "#b9ab8d")


def arrow():
    s = ((np.abs(y) < 0.10) & (x > -0.8) & (x < 0.2)) | ((x >= 0.15) & (x < 0.72) & (np.abs(y) < (0.72 - x) * 0.62))
    return paint_(nd.gaussian_filter(s.astype(float), 1.0), "#b9ab8d")


def dust(c, a):
    w = noise(2, 30)
    return out(col(c), step(1.0, 0.2, rad) * step(0.35, 0.75, w) * a)


def rubble():
    h = np.zeros((M, M))
    c = np.zeros((M, M, 3))
    for i in range(9 if SMOOTH else 30):
        d = rng.random() ** 0.8 * 0.75
        t = rng.random() * 6.283
        px, py, s = np.cos(t) * d, np.sin(t) * d, ((0.13 if SMOOTH else 0.07) + 0.10 * rng.random() ** 2) * (1.15 - d)
        k = np.zeros((M, M))
        o = rng.random() * 6.28
        for j in range(6):
            a = o + j * 1.047 + rng.random() * 0.5
            k = np.maximum(k, ((x - px) * np.cos(a) + (y - py) * np.sin(a)) / s / rng.uniform(0.75, 1))
        dome = np.clip((1 - k) * 2.5, 0, 1) ** 0.7
        top = dome > h
        tone = mix(col("#5d5355"), col("#968a86"), rng.random())
        lit = 0.75 + 0.5 * np.clip(-(x - px) / s * 0.4 - (y - py) / s * 0.4, -0.6, 0.8)
        c = np.where(top[..., None], tone * lit[..., None], c)
        h = np.maximum(h, dome)
    under = np.clip(nd.gaussian_filter(h, 5) * 1.3, 0, 0.75)
    return out(np.where((h > 0.12)[..., None], c, col("#1b1614")), np.maximum(step(0.05, 0.25, h), under), h * 4)


def rust():
    a = step(0.95, 0.1, rad) * step(0.42, 0.68, noise(3, 60))
    return out(mix(col("#5a2f1c"), col("#8f5228"), noise(5, 60)), a * 0.7)


def contact():
    return out(col("#0a0809"), step(1.0, 0.25, rad) * 0.72)


ALL = [lambda: crack(3), lambda: crack(5), lambda: stain("#141012", 0.8), lambda: stain("#2a1d18", 0.75, 0.95),
       treads, scorch, grate, hazard,
       sigil, arrow, lambda: dust("#7f6a59", 0.55), lambda: dust("#77706f", 0.5),
       rubble, rust, contact, lambda: crack(2)]
def sheet(name, all_):
    """16 marks on one sheet. Kinds are places on it, so keep the order: other files ask for a mark by its number."""
    a, b = np.zeros((2048, 2048, 4)), np.full((2048, 2048, 4), 0.5)
    for i, f in enumerate(all_):
        c, n = f()
        q = np.s_[i // 4 * M:(i // 4 + 1) * M, i % 4 * M:(i % 4 + 1) * M]
        a[q], b[q][..., :2] = c, n
    b[..., 3] = 1
    T.put(name, a, 88)
    T.put(name + "_n", b, 85)


if __name__ == "__main__":
    sheet("smooth/decals" if SMOOTH else "decals", ALL)
    if SMOOTH:
        raise SystemExit
    # a soft puff for smoke, mist and gas: four on a sheet
    p = np.zeros((512, 512, 4))
    for i in range(4):
        m = noise(2, 60, 1.3)
        s = step(1.0, 0.1, rad + (noise(2, 24) - 0.5) * 0.7) * (0.35 + 0.9 * m) * step(1.0, 0.8, rad)
        s = np.clip(s, 0, 1)
        lit = np.clip(0.6 - 6 * np.gradient(nd.gaussian_filter(s, 6))[0] * 6, 0.2, 1)
        z = np.dstack([lit, lit, lit, s]).reshape(256, 2, 256, 2, 4).mean((1, 3))
        p[i // 2 * 256:(i // 2 + 1) * 256, i % 2 * 256:(i % 2 + 1) * 256] = z
    T.put("puff", p, 88)
