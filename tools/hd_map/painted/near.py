"""What the ground shows from near, three pictures shared by all maps: python3.13 tools/hd_map/painted/near.py -> art3d/hd/near/
stones.webp: 4 x 4 cells of 512 dots, 2.4 m each: red what is cut (dark), green its lit lip, blue the wash of its face (half is none), alpha moss.
blades.webp: 5 x 5 cells, 18 tufts and 6 flowers: red how light a blade is, green how much shade lies under it, alpha blades.
soil.webp: 4 m, repeats: red the dabs of a meadow, green those of earth (half is none). Shapes only, no noise."""
import math
import os

import numpy as np
from PIL import Image
from scipy import ndimage as nd

import drawn as D
from drawn import step

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "art3d", "hd", "near")
CELL, WIDE = 512, 2.4


def save(name, a):
    Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA").save(os.path.join(OUT, name + ".webp"), quality=92, method=6, exact=True)


def line(u, v, pts, wide):
    """A cut along points that grows thin at its ends, and its lip on the side away from the sun."""
    d, t = np.full(u.shape, 9.0), np.zeros(u.shape)
    n = len(pts) - 1
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        e = b - a
        k = np.clip(((u - a[0]) * e[0] + (v - a[1]) * e[1]) / (e @ e), 0, 1)
        q = np.hypot(u - a[0] - k * e[0], v - a[1] - k * e[1])
        t = np.where(q < d, (i + k) / n, t)
        d = np.minimum(d, q)
    w = wide * np.sqrt(np.clip(np.sin(np.clip(t * 0.9 + 0.1, 0, 1) * math.pi), 0.02, 1))
    return step(w + 0.004, w - 0.004, d)


def stones():
    sheet = np.zeros((CELL * 4, CELL * 4, 4))
    y, x = (np.mgrid[0:CELL, 0:CELL] + 0.5) / CELL * WIDE - WIDE / 2
    for n in range(16):
        r = np.random.default_rng(n + 40)
        cut, lip, wash, moss = np.zeros_like(x), np.zeros_like(x), np.full_like(x, 0.5), np.zeros_like(x)
        for _ in range(16):  # broad strokes of the brush, one over the other, their ends torn
            a, q = r.uniform(-0.5, 0.5) + 0.6, r.uniform(0.25, 0.62)
            u, v = x - r.uniform(-1.1, 1.1), y - r.uniform(-1.1, 1.1)
            u, v = u * math.cos(a) + v * math.sin(a), -u * math.sin(a) + v * math.cos(a)
            v = v - 0.3 * u * u
            torn = 0.05 * np.sin(v * 46 + r.uniform(0, 6)) + 0.03 * np.sin(v * 97 + r.uniform(0, 6))
            on = step(q + 0.03, q - 0.03, np.abs(u) + torn) * step(0.20, 0.17, np.abs(v) + 0.02 * np.sin(u * 9))
            wash = wash + (0.5 + r.choice((-0.16, -0.10, 0.10, 0.17)) - wash) * on * 0.75
        for _ in range(r.integers(3, 8)):  # flakes: a small facet, its upper edge dark, its lower light
            px, py, s = r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(0.022, 0.060)
            a = np.arctan2(y - py, x - px)
            e = np.hypot(x - px, (y - py) * 1.4) / s * (1 + 0.22 * np.sin(a * 3 + r.uniform(0, 6)) + 0.1 * np.sin(a * 5))
            inside = step(1.05, 0.95, e)
            way = (x - px) * D.SUN[0] + (y - py) * D.SUN[1]
            cut = np.maximum(cut, inside * step(0.1, 0.5, way / s) * 0.75)
            lip = np.maximum(lip, step(1.28, 1.10, e) * step(1.0, 1.08, e) * step(0.0, -0.5, way / s) * 0.8)
            wash = np.where(inside > 0.5, 0.42, wash)
        if 6 <= n <= 9:
            a = r.uniform(0, 6.28)
            p = [np.array([math.cos(a), math.sin(a)]) * r.uniform(0.75, 1.0)]
            for i in range(6):
                a2 = a + math.pi + r.uniform(-0.75, 0.75)
                p.append(p[-1] + np.array([math.cos(a2), math.sin(a2)]) * r.uniform(0.16, 0.34))
            lines = [(np.array(p), 0.017)]
            for i in (2, 4):
                a2 = a + math.pi + r.choice((-1, 1)) * r.uniform(0.7, 1.2)
                b = p[i] + np.array([math.cos(a2), math.sin(a2)]) * r.uniform(0.15, 0.25)
                lines.append((np.array([p[i], b, b + np.array([math.cos(a2 + 0.5), math.sin(a2 + 0.5)]) * 0.14]), 0.010))
            for q, w in lines:
                cut = np.maximum(cut, line(x, y, q, w))
                lip = np.maximum(lip, line(x - D.SUN[0] * -0.020, y - D.SUN[1] * -0.020, q, w * 0.9) * 0.9)
            lip = lip * (1 - cut)
        if n in (10, 11):
            for _ in range(150):  # cushions of moss, thick at one side
                px, py = r.uniform(-1.2, 1.2), 1.15 - abs(r.normal(0, 0.30))
                s = r.uniform(0.05, 0.13) * (0.6 + 0.5 * max(0, py))
                e = np.hypot(x - px, (y - py) * 1.15) / s
                on = step(1.03, 0.97, e)
                moss = np.maximum(moss * (1 - on), on * (0.62 + 0.38 * step(0.2, 0.8, ((x - px) * D.SUN[0] + (y - py) * D.SUN[1]) / s)))
        signs = {12: ("carved", "leaves"), 13: ("wheel", "leaves"), 4: ("wheel", "gear"), 5: ("wheel", "sun"), 14: ("star", ""), 15: ("spiral", "")}
        if n in signs:  # bodies.py, SIGNS
            what, D.EMBLEM = signs[n]
            size = 1.16 if n != 12 else 1
            k = 1.0 if n != 12 else 0.95 / 2.4
            c = D.carving(what, x * k, y * k, size) / k
            l = D.carving(what, (x + D.SUN[0] * 0.030) * k, (y + D.SUN[1] * 0.030) * k, size) / k
            w = 0.026 if n != 12 else 0.046
            lip, cut = np.maximum(lip * 0.5, step(w + 0.006, w - 0.006, l) * 0.9), np.maximum(cut * 0.4, step(w + 0.006, w - 0.006, c))
        i, j = divmod(n, 4)
        sheet[i * CELL:(i + 1) * CELL, j * CELL:(j + 1) * CELL] = np.dstack([cut, lip, wash, moss])
    save("stones", sheet)


def blades():
    """The tufts of drawn.sheaves, each with room for its longest, so that a body lies exactly on its picture."""
    n, sheet = 408, np.zeros((408 * 5, 408 * 5, 4))  # square, or it cannot be packed
    ppm = (n / 2 - 2.5) / (0.54 * 1.45)
    kit = D.sheaves(ppm)
    for form in range(6):
        for hand in range(3):
            on, lit, under = kit[2, form, hand]
            m = on.shape[0]
            k = min(m, n)
            a, b = (n - k) // 2, (m - k) // 2
            y0, x0 = (form * 3 + hand) // 5 * n + a, (form * 3 + hand) % 5 * n + a
            sheet[y0:y0 + k, x0:x0 + k] = np.dstack([lit, under, np.zeros_like(on), on])[b:b + k, b:b + k]
    y, x = (np.mgrid[0:n, 0:n] + 0.5) / n * 2 - 1
    for form in range(6):
        r = np.random.default_rng(form)
        a, q = np.arctan2(y * 1.15, x) + r.uniform(0, 6), np.hypot(x, y * 1.15)
        many = (5, 6, 5, 4, 5, 6)[form]
        edge = 0.86 * (0.66 + 0.34 * np.abs(np.cos(a * many / 2)) ** 0.7)
        on = step(edge + 0.01, edge - 0.01, q)
        lit = 0.55 + 0.35 * step(0.15, 0.8, q) - 0.45 * step(0.05, 0.0, np.abs(np.sin(a * many / 2)) * q) * step(0.2, 0.4, q) + 0.12 * (-x * 0.81 + y * 0.58)
        eye = step(0.27, 0.24, q)
        i, j = divmod(18 + form, 5)
        sheet[i * n:(i + 1) * n, j * n:(j + 1) * n] = np.dstack([np.clip(lit, 0, 1) * (1 - eye) + eye * (0.75 - 0.4 * step(0.12, 0.25, q)), np.zeros_like(q), eye, on])
    for _ in range(12):  # colour runs on past the edge of a blade, or its rim would be dark
        gone = sheet[..., 3] < 0.05
        big = nd.maximum_filter(sheet[..., 0], 3)
        sheet[..., 0] = np.where(gone & (sheet[..., 0] == 0), big, sheet[..., 0])
    save("blades", sheet)


def soil():
    n, wide = 1024, 4.0
    out = np.full((n, n, 4), 0.5)
    r = np.random.default_rng(9)

    def dab(k, x, y, a, long, thick, tone, bend):
        q = int((long + 0.05) / wide * n) + 2
        v, u = np.mgrid[-q:q + 1, -q:q + 1] / n * wide
        u, v = u * math.cos(a) + v * math.sin(a), -u * math.sin(a) + v * math.cos(a)
        v = v - bend * u * u / long
        t = np.clip(u / long, -1, 1)
        w = thick * (1 - 0.85 * ((t + 1) / 2) ** 1.6)
        on = step(w + 0.005, w - 0.005, np.abs(v)) * (np.abs(u) < long)
        face = tone + 0.10 * step(0.0, -thick, v) + 0.10 * (t + 1) / 2
        i, j = (np.arange(-q, q + 1) + int(y / wide * n)) % n, (np.arange(-q, q + 1) + int(x / wide * n)) % n
        at = np.ix_(i, j)
        out[at[0], at[1], k] += (face - out[at[0], at[1], k]) * on
    for x, y, a, b, c, d in r.random((5200, 6)):  # short blades in tussocks, tips up
        lump = 0.5 + 0.5 * math.sin(x * 6.283 * 3 + 1.3 * math.sin(y * 6.283 * 2)) * math.sin(y * 6.283 * 3 + 1.1 * math.sin(x * 6.283 * 2))
        if c < 0.25 + 0.75 * lump:
            dab(0, x * wide, y * wide, -math.pi / 2 + (a - 0.5) * 1.5, 0.035 + 0.055 * b, 0.010 + 0.007 * d, 0.26 + 0.34 * d, (c - 0.5) * 0.9)
    for x, y, a, b, c, d in r.random((420, 6)):  # trodden earth: flat strokes, and a few pebbles
        dab(1, x * wide, y * wide, (a - 0.5) * 0.9, 0.10 + 0.20 * b, 0.030 + 0.03 * d, 0.36 + 0.16 * d, (c - 0.5) * 0.5)
    for x, y, a, b, c, d in r.random((90, 6)):
        dab(1, x * wide, y * wide, a * 6.28, 0.018 + 0.03 * b, 0.016 + 0.018 * b, 0.55 + 0.25 * d, 0.0)
    out[..., 2:] = 1.0
    save("soil", out)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    stones()
    blades()
    soil()
