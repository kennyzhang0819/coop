"""The Ore Beetle, painted: dark lacquer with a broad blaze of the owner's colour down his back, coals of ore in his flanks, and a head
that is one great shovel of horn, worn pale at the edge."""
import math

from beasts_brush import strands, tile
from brush import *
from shapes import both, limb, norm, sheet


def horned(c, foot, body, edge, k):
    a = mix(tile(foot, c.n), tile(body, c.n), step(0.30, 0.42, k))
    return mix(a, tile(edge, c.n), step(0.74, 0.80, k))


def ore_beetle(textures=True):
    import ore_beetle as hd
    from beasts_kit import egg, lock
    hd.EYE = np.array((0.262, 0.168, 0.372))
    m = take("ore_beetle")
    fn = hd.shell()
    pits = [(0.62, 0.24, 0.044), (0.66, 0.43, 0.055), (0.62, 0.62, 0.048), (0.50, 0.80, 0.034)]
    at = [fn(np.array([u]), np.array([v]))[0] for u, v, _ in pits]

    def swellings(u, v):
        P = fn(u, v)
        h = 0.010 * np.sin(np.pi * np.clip(v * 1.05, 0, 1)) * step(0.06, 0.16, u) * step(0.50, 0.38, u)      # the blaze stands up
        for p, (_, _, r) in zip(at, pits):
            d = np.linalg.norm(P - p, axis=-1)
            h = h + 0.016 * np.exp(-((d - r * 1.15) / 0.013) ** 2)
        return h

    def lacquer(c):
        P = hd.fold(c.P)
        uu, vv = np.meshgrid(np.linspace(0, 1, 70), np.linspace(0, 1, 70), indexing="ij")
        i = cKDTree(fn(uu, vv).reshape(-1, 3)).query(P)[1]
        u, v = uu.ravel()[i], vv.ravel()[i]
        a = mix(tile("#4b2f2c", c.n), tile("#573a32", c.n), step(0.60, 0.20, v + 0.10 * np.sin(u * 9)))
        a = mix(a, tile("#2b1d20", c.n), np.maximum(step(0.84, 0.93, v), step(0.90, 0.97, u)))
        # blaze: from the shoulder to a point near the tail
        edge = 0.40 * np.clip(1 - np.clip((v - 0.30) / 0.62, 0, 1) ** 1.7, 0, 1) * step(-0.02, 0.10, v) + 0.012 * np.sin(v * 34)
        team = step(0.008, -0.008, u - edge) * step(0.045, 0.060, u)
        tone = 1.0 - 0.22 * step(0.45, 0.62, v) + 0.22 * step(0.10, 0.16, u) * step(0.30, 0.22, u) * step(0.50, 0.40, v)
        line = step(0.022, 0.014, np.abs(u - edge - 0.016)) * step(0.06, 0.10, v) * step(0.95, 0.88, v)
        a = mix(a, tile((0.47, 0.46, 0.48), c.n) * tone[:, None], team)
        a = mix(a, tile("#c29a6a", c.n), line)
        a = mix(a, tile("#1d1416", c.n), step(0.035, 0.022, u))
        d = paint.plain(c, a, 0.8, 0.0, 0.0, edgy=0.8)
        d["team"] = team * (1 - line)
        for p, (_, _, r) in zip(at, pits):
            e = np.linalg.norm(P - p, axis=1)
            ring = step(r * 1.45, r * 1.30, e)
            d["col"] = mix(d["col"], tile("#a0764e", c.n), ring)
            hot = step(r * 1.08, r * 0.98, e)
            d["col"] = mix(d["col"], tile("#4a1608", c.n), hot)
            d["team"] *= 1 - ring
        back = c.q[:, 2] < -0.5
        d["col"][back] = rgb("#2b1d20")
        d["team"][back] = 0
        d["team"] = d["team"].astype(np.float32)
        return d

    def coal(c):
        up = np.clip(0.5 + 0.55 * c.N[:, 2] + 0.25 * c.N[:, 0], 0, 1)
        a = mix(tile("#d8430a", c.n), tile("#ff9a2a", c.n), step(0.45, 0.50, up))
        a = mix(a, tile("#ffe9a0", c.n), step(0.90, 0.94, up))
        d = paint.plain(c, a, 0.5, 0.0, 0.0, edgy=0.0)
        d["emit"][:] = 1.0
        return d

    def chitin(c):
        P = hd.fold(c.P)
        y, z = P[:, 1], P[:, 2]
        ring = np.abs(np.sin(z * 50 + y * 8)) * step(0.24, 0.27, y) * step(0.24, 0.20, z)
        a = mix(tile("#3a2726", c.n), tile("#5d3d33", c.n), step(0.20, 0.26, z))
        a = mix(a, tile("#8d6248", c.n), step(0.265, 0.290, z) * step(0.19, 0.23, y))      # knees
        a = a * (1 - 0.35 * step(0.35, 0.15, ring) * step(0.24, 0.27, y) * step(0.24, 0.20, z))[:, None]
        return paint.plain(c, a, 0.85, 0.0, 0.0, edgy=0.7)

    def scoop(u, v):
        """A fan of horn, hollow as a hand: narrow at the brow, five broad fingers at the edge."""
        a = (u - 0.5) * 2
        half = 0.125 + 0.155 * np.clip(v, 0, 1) ** 1.35
        lobe = np.abs(np.cos(a * math.pi * 2.5)) ** 0.6 * step(0.72, 1.0, v)
        y = -a * half * (1 + 0.03 * lobe)
        x = 0.405 - 0.040 * np.sin(v * math.pi) + 0.160 * v ** 2.1 - 0.105 * np.abs(a) ** 2.2 * (1 - 0.35 * v) + 0.055 * lobe
        z = 0.445 - 0.385 * v ** 0.90 + 0.050 * np.abs(a) ** 2.5 * v + 0.012 * (1 - lobe) * step(0.8, 1, v)
        return np.stack([x, y, z], -1)

    def shovel(c):
        uu, vv = np.meshgrid(np.linspace(0, 1, 90), np.linspace(0, 1, 90), indexing="ij")
        i = cKDTree(scoop(uu, vv).reshape(-1, 3)).query(c.P)[1]
        a_, v = np.abs(uu.ravel()[i] - 0.5) * 2, vv.ravel()[i]
        w = v + 0.10 * (1 - a_ ** 2) - 0.05
        a = mix(tile("#3a2a2b", c.n), tile("#6a5245", c.n), step(0.20, 0.25, w))
        a = mix(a, tile("#9a8064", c.n), step(0.52, 0.56, w))
        a = mix(a, tile("#dccdac", c.n), step(0.80, 0.83, v + 0.02 * np.sin(a_ * 40)))
        cut = step(0.030, 0.012, np.abs(((a_ * 2.5 + 0.5) % 1.0) - 0.0)) * step(0.66, 0.74, v)
        a = a * (1 - 0.45 * cut)[:, None]
        for k in (0.225, 0.54):
            a = a * (1 - 0.35 * step(0.022, 0.008, np.abs(w - k)))[:, None]
        scratch = step(0.014, 0.006, np.abs(a_ - 0.42 - 0.5 * (v - 0.6))) * step(0.56, 0.60, v) * step(0.80, 0.76, v)
        a = a * (1 - 0.4 * scratch)[:, None]
        a = mix(a, tile("#33262a", c.n), (c.q[:, 2] < -0.5).astype(np.float32))
        return paint.plain(c, a, 0.85, 0.0, 0.0, edgy=0.9)

    def eye(c):
        q = (c.P * np.where(c.P[:, 1:2] < 0, (1, -1, 1), (1, 1, 1)) - hd.EYE) / 0.044
        up = q @ norm(np.array([[0.4, 0.55, 0.75]]))[0]
        a = mix(tile("#a32a08", c.n), tile("#ff8a1a", c.n), step(0.42, 0.52, up))
        a = mix(a, tile("#fff0b0", c.n), step(0.93, 0.97, up))
        d = paint.plain(c, a, 0.4, 0.0, 0.0, edgy=0.0)
        d["emit"] = step(0.3, 0.6, up).astype(np.float32)
        return d
    P = m.parts
    case = sheet(fn, (11, 14), (110, 130), 0.022, lacquer, bump=swellings).set(reach=0.045, dens=1.2)
    P[0].skins = P[1].skins = [chitin]
    thorn = lambda c: paint.plain(c, horned(c, "#4b2f2c", "#a98a66", "#dccdaa", c.q[:, 0] / 0.10), 0.8, 0.0, 0.0, edgy=0.6)
    for i in range(28, 36):
        P[i].skins = [thorn]
    for i in list(range(2, 14)) + [44]:
        P[i].skins = [thorn]
    P[36].skins = [lambda c: (lambda d: d)(paint.plain(c, mix(tile("#573a32", c.n), tile("#c29a6a", c.n), step(0.024, 0.014, c.rim)), 0.8, 0.0, 0.0, edgy=0.8))]
    P[37].skins = [lambda c: paint.plain(c, mix(tile("#4b2f2c", c.n), tile("#6e4d3c", c.n), step(0.34, 0.38, c.P[:, 2])), 0.85, 0.0, 0.0, edgy=0.8)]
    for i in (45, 46):
        P[i].skins = [lambda c: paint.plain(c, horned(c, "#4b2f2c", "#b0906a", "#e6dabc", c.q[:, 0] / 0.42), 0.8, 0.0, 0.0, edgy=0.6)]
    gone = [P[i] for i in [14, 15, *range(16, 28), *range(38, 44), 47, 48, 49, 50]]
    m.parts = [p for p in P if not any(p is g for g in gone)]
    m.add(both(case.on("case.L")))
    for p, (_, _, r) in zip(at, pits):
        m.add(both(egg((r * 0.88, r * 0.88, r * 0.84), 10, 24, coal).move(*(p + (0, -0.004, -0.004))).on("case.L").set(dens=1.2, ghost=True)))
    m.add(sheet(scoop, (20, 9), (200, 100), 0.030, shovel, bump=lambda u, v: 0.014 * np.exp(-(np.abs(u - 0.5) / 0.05) ** 4) * step(0.75, 0.55, v) + 0.014 * np.exp(-((v - 0.05) / 0.05) ** 4)).set(reach=0.035, dens=1.2).on("head"))
    m.add(both(egg((0.047, 0.043, 0.047), 10, 26, eye).move(*hd.EYE).on("head").set(dens=2.0, ghost=True)))
    stalk = [(0.27, 0.075, 0.415), (0.31, 0.140, 0.530), (0.41, 0.215, 0.575), (0.49, 0.260, 0.540)]
    m.add(both(limb(stalk, [0.011, 0.009, 0.008, 0.007], (3, 6), (12, 40), lambda c: paint.plain(c, tile("#573a32", c.n), 0.9, edgy=0.3)).on("feel.L").set(dens=0.6)))
    for k, d in enumerate(((1, 0.1, -0.25), (0.75, 0.75, -0.15), (1, 0.45, 0.35))):      # a club of three leaves
        e = norm(np.array([d]))[0]
        q = np.array(stalk[-1])
        m.add(both(lock([q - e * 0.01, q + e * 0.05, q + e * 0.10], 0.040, (0, 0, 1), 0.5, strands("#b0784a", tip=1.5), (4, 4), seed=k, root=0.5).on("feel.L")))
    swell(m, {"head": 1.06, "jaw.L": (1.12, "head"), "jaw.R": (1.12, "head"), "feel.L": (1.06, "head"), "feel.R": (1.06, "head"), "tip": (1.06, "head")})
    m.build(textures)
    return m
