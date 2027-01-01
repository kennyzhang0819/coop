"""What the houses of the Beasts share: warm rock with dry lichen, old ivory, sticks, dyed cloth, embers."""
import math

from beasts_brush import tile
from brush import *


LICHEN = "#665c3e"


def rock(seed=0, moss=0.62, top="#6f6252"):
    """Boulders by how far a side looks up, earth at the foot, lichen on the shoulders: they stand on sand as well as on grass."""
    def s(c):
        T = lambda k: tile(k, c.n)
        n = paint.noise(c.P, 0.45, 2, 11 + seed)
        up = c.N[:, 2] + 0.2 * (n - 0.5)
        a = mix(T("#37302c"), T("#51463e"), step(-0.05, 0.05, up))
        a = mix(a, T(top), step(0.50, 0.60, up))
        a = mix(a, T("#4a3a30"), step(0.22, 0.12, c.P[:, 2] + 0.2 * (n - 0.5)) * 0.7)
        m = step(moss + 0.03, moss + 0.07, paint.noise(c.P, 0.35, 2, 17 + seed)) * step(0.35, 0.50, c.N[:, 2]) * step(0.10, 0.20, c.P[:, 2])
        a = mix(a, T(LICHEN), m)
        return paint.plain(c, a, 0.95, 0.0, 0.0, edgy=0.9)
    return s


def ivory(long, root="#54422f", tip="#d2c6aa"):
    def s(c):
        k = c.q[:, 0] / long + 0.02 * np.sin(c.q[:, 1] * 6)
        a = mix(tile(root, c.n), tile("#8d7c62", c.n), step(0.08, 0.17, k))
        a = mix(a, tile("#b3a488", c.n), step(0.34, 0.43, k))
        a = mix(a, tile(tip, c.n), step(0.69, 0.77, k))
        ring = step(0.85, 0.97, np.abs(np.sin(k * long * 11)))
        return paint.plain(c, a * (1 - 0.13 * ring * step(0.7, 0.5, k))[:, None], 0.85, 0.0, 0.0, edgy=0.7)
    return s


def wood(dark="#43321f", light="#745a3c"):
    def s(c):
        a = mix(tile(dark, c.n), tile(light, c.n), step(-0.15, 0.3, c.N[:, 2] + 0.25 * np.sin(c.q[:, 0] * 16 + c.q[:, 1] * 5)))
        return paint.plain(c, a, 0.95, 0.0, 0.0, edgy=0.7)
    return s


def dyed(stripes=0.0):
    """Cloth in the owner's colour; stripes: cream bands so far apart along it."""
    def s(c):
        v = c.q[:, 1]
        a = tile((0.46, 0.45, 0.47), c.n) * (1 + 0.12 * np.sin(c.q[:, 0] * 14 + v * 7))[:, None]
        k = np.zeros(c.n)
        if stripes:
            k = step(0.30, 0.22, np.abs((v / stripes) % 1 - 0.5))
            a = mix(a, tile("#c9b88f", c.n), k)
        d = paint.plain(c, a, 0.95, 0.0, 0.0, edgy=0.4)
        d["team"] = (1 - k).astype(np.float32)
        return d
    return s


def glow(deep="#8a3210", mid="#d8731c", light="#ffe09a", emit=0.9):
    """Fire in three flat tones, lightest at the root. q = (number, across, along) of a blade."""
    def s(c):
        t = c.q[:, 2]
        k = t + 0.16 * np.abs(c.q[:, 1])
        a = mix(tile(light, c.n), tile(mid, c.n), step(0.28, 0.36, k))
        a = mix(a, tile(deep, c.n), step(0.68, 0.76, k))
        d = paint.plain(c, a, 0.5, 0.0, 0.0, edgy=0.0)
        d["emit"] = (emit * (1 - 0.5 * step(0.6, 0.8, k))).astype(np.float32)
        return d
    return s


def low(v):
    return np.column_stack([v[:, 0], v[:, 1], np.maximum(v[:, 2], 0)])


def ring_of(mid, r, n=15, squeeze=(1, 1, 1), out=(0, 0, 1)):
    """Points of a circle round `mid`, lying across `out`."""
    o = norm(np.array([out], float))[0]
    s = norm(np.cross(o, (0.3, 1, 0.1) if abs(o[1]) < 0.9 else (1, 0, 0.1))[None])[0]
    u = np.cross(o, s)
    return [np.array(mid) + (s * math.cos(a) + u * math.sin(a)) * r * np.array(squeeze) for a in np.linspace(0, 2 * math.pi, n)]
