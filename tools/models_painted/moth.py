"""The Brood Moth, painted: wings like a mask whose eyes frown at whoever looks up, edged in the owner's colour; a white ruff as thick
as a lion's round lamps of eyes; under her, shining, her young."""
import math

from beasts_brush import Locks, flames, locked, strands, tile
from brush import *


def wing(hd):
    def dust(fn, eye, r, team_at, dark=1.0, dusk=0.0):
        """From the root: plum, a zigzag, cream round the eye, a broad band of the owner's, a dark hem with pale moons."""
        fore = dusk == 0.0
        in_, out_ = (0.60, 0.915) if fore else (0.62, 0.90)

        def skin(c):
            P = c.P * np.where(c.P[:, 1:2] < 0, (1, -1, 1), (1, 1, 1))
            u, v = hd.wing_uv(fn, P)
            n = c.noise(0.20, 2, 61)
            zig = 0.030 * (np.abs(((u * 5) % 1) - 0.5) * 4 - 1)
            w = v + 0.03 * (n - 0.5) + zig
            plum, slate_, cream = ("#37313a", "#6a6268", "#c3b39c") if fore else ("#2c272e", "#4c464b", "#7a706c")
            a = mix(tile(plum, c.n), tile(slate_, c.n), step(0.14, 0.18, w))
            a = mix(a, tile("#94683c", c.n), step(0.27, 0.29, w))
            a = mix(a, tile(cream, c.n), step(0.325, 0.345, w))
            a = mix(a, tile(slate_, c.n), step(0.30, 0.16, u) * step(0.28, 0.34, w) * 0.85)      # the leading edge darker
            # the owner's band, scalloped toward the body between the veins
            s = v + 0.045 * np.cos(u * math.pi * 12)
            hem = np.maximum(step(0.905, 0.935, u + 0.018 * np.sin(v * 60)), np.maximum(step(out_, out_ + 0.02, v + 0.020 * np.cos(u * math.pi * 12)), step(0.075, 0.045, u)))
            team = step(in_ - 0.012, in_ + 0.012, s) * (1 - hem)
            light = step(0.10, 0.45, np.abs(((u * 6) % 1) - 0.5) * 2)
            a = mix(a, tile((0.44, 0.43, 0.45), c.n) * (1.28 - 0.42 * light + 0.30 * step(in_ + 0.16, in_ + 0.05, s))[:, None], team)
            a = mix(a, tile("#1f1826", c.n), step(0.024, 0.014, np.abs(s - in_ + 0.014)) * (1 - hem))
            a = mix(a, tile("#231d25", c.n), hem)
            moon = step(0.016, 0.010, np.abs(v - out_ - 0.050 + 0.02 * np.cos(u * math.pi * 12))) * step(0.25, 0.45, np.abs(np.cos(u * math.pi * 6))) * step(0.10, 0.14, u) * step(0.90, 0.86, u)
            a = mix(a, tile("#c9b79a", c.n), moon)
            vein = step(0.016, 0.007, np.abs(((u * 6) % 1) - 0.5) / 6 * 1.0) * step(0.97, 0.9, v) * step(0.02, 0.06, u)
            a = a * (1 - 0.38 * vein)[:, None]
            # strokes of scales, along the wing
            st = paint.noise(np.column_stack([u * 3.2, v * 0.5, np.zeros(c.n)]), 0.17, 1, 63)
            a = a * (0.86 + 0.30 * step(0.35, 0.65, st))[:, None]
            d = paint.plain(c, np.clip(a, 0, 1), 0.92, 0.0, 0.0, edgy=0.25, seamy=0.3)
            d["team"] = team * (1 - 0.15 * vein)
            d["h"] += 0.003 * vein
            # the eye: a frown, so that two make a face
            dx, dy = P[:, 0] - eye[0], P[:, 1] - eye[1]
            R = r * 1.22
            e = np.hypot(dx, dy)
            for k, col in ((1.16, "#1a121f"), (0.98, "#f0a020"), (0.66, "#a63a10"), (0.50, "#140d16")):
                d["col"] = mix(d["col"], tile(col, c.n), step(k * R + 0.006, k * R - 0.006, e))
            d["team"] *= 1 - step(1.16 * R + 0.006, 1.16 * R - 0.006, e)
            iris = step(0.99 * R, 0.95 * R, e) * step(0.50 * R, 0.54 * R, e)
            lid = step(-0.012, 0.012, dx - 0.42 * R - 0.50 * dy) * step(1.20 * R, 1.16 * R, e)
            d["col"] = mix(d["col"], tile("#292028", c.n), lid)
            brow = step(0.016, 0.008, np.abs(dx - 0.42 * R - 0.50 * dy)) * step(1.20 * R, 1.16 * R, e)
            d["col"] = mix(d["col"], tile("#8a7a86", c.n), brow * 0.8)
            spark = step(0.20 * R, 0.14 * R, np.hypot(dx - 0.06 * R, dy + 0.20 * R))
            d["col"] = mix(d["col"], tile("#fff4c0", c.n), spark)
            d["emit"] = np.maximum(iris * (1 - lid) * 0.75, spark).astype(np.float32)
            d["emit"][c.q[:, 2] < -0.5] = 0
            return d
        return skin
    return dust


def velvet(P):
    x, y, z = P[:, 0], np.abs(P[:, 1]), P[:, 2]
    t = lambda c: tile(c, len(P))
    a = t("#575055")
    a = mix(a, t("#b9a98f"), step(-0.05, 0.05, x) * step(0.58, 0.50, x) * step(0.80, 0.92, z))
    back = step(-0.10, -0.15, x)
    ring = np.sin(x * 26 + 1.0)
    a = mix(a, t("#86684a"), back * step(0.0, 0.12, ring))
    a = mix(a, t("#272128"), back * step(-0.55, -0.68, ring))
    a = mix(a, t("#272128"), step(0.72, 0.58, z) * step(-0.1, 0.0, x))
    return mix(a, t("#746b70"), step(0.56, 0.60, x) * step(0.84, 0.92, z))


RUFF = []
for x, L, w, n, off, lift, z0 in ((0.50, 0.24, 0.13, 5, 0.0, 0.75, 0.90), (0.39, 0.34, 0.16, 5, 0.5, 0.42, 0.90), (0.26, 0.38, 0.17, 5, 0.0, 0.22, 0.90)):
    for k in range(n):
        a = (k + off) * 0.47
        RUFF.append(((x, 0.205 * math.sin(a), z0 + 0.20 * math.cos(a)), (-0.9, 0.55 * math.sin(a), lift * math.cos(a) + 0.06), L, w, (0.35, math.sin(a), math.cos(a)), "body"))


def moth(textures=True):
    import moth as hd
    hd.dust, hd.velvet = wing(hd), velvet
    clay = {}
    made, cut = hd.body, hd.sheet

    def body():
        clay["c"] = made()
        return clay["c"]

    def finer(fn, lo, *a, **k):      # the hem of a wing is her outline
        return cut(fn, {(9, 17): (9, 27), (12, 11): (14, 17)}.get(lo, lo), *a, **k)
    fur_ = hd.fur
    hd.fur = lambda col, *a, **k: fur_("#8e6a3c" if col == "#d29a32" else col, *a, **k)
    hd.body, hd.sheet = body, finer
    m = take("moth")
    without(m, "lock")
    c = clay["c"]
    chest = lambda P: step(-0.16, -0.06, P[:, 0]) * step(0.60, 0.52, P[:, 0])
    size = lambda P: 0.10 + 0.05 * chest(P)
    locks = Locks(c, 420, size, lambda P: size(P) * 0.45, lambda P, N: 1 - 0.8 * step(0.70, 0.62, P[:, 2]) * step(-0.08, 0.0, P[:, 0]), 3)
    for p in m.parts[:2]:
        p.skins[0] = locked(lambda t: paint.plain(t, velvet(t.P), 0.9, 0.0, 0.0, edgy=0.4), locks, lambda P, N: 1 - step(0.68, 0.74, P[:, 0]), root=0.68, tip=1.25)
    m.add(flames(RUFF, strands("#b5a890", tip=1.5, root=0.5), "ruff", hook=0.06, lo=(4, 5), side=0.5))
    swell(m, {"head": 1.16, "jaw.L": (1.25, "head"), "jaw.R": (1.25, "head"), "feel.L": (1.10, "head"), "feel.R": (1.10, "head"), "feel2.L": (1.10, "head"), "feel2.R": (1.10, "head"),
              "young": 1.12, "young2": 1.12, "shot": 1.15})
    m.build(textures)
    return m
