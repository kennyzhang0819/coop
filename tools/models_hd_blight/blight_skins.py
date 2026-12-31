"""What the Blight is made of: rotten hide, growth, old bone, rust, gravestone, wet timber, shrouds. See paint.py for how a skin works."""
import math

import numpy as np

from paint import lay, mix, noise, plain, rgb, step

HIDE, HIDE_DARK, HIDE_PALE = "#75804a", "#3d4a35", "#a8a673"
RAW, BRUISE = "#6b2f2c", "#33253f"


def _tile(c, h):
    return np.tile(rgb(h) if isinstance(h, str) else h, (c.n, 1))


def blobs(P, spots, wobble=0.0, seed=3):
    """1 inside the spots [(place, radius)], 0 a radius further out."""
    best = np.zeros(len(P), np.float32)
    w = (noise(P, 0.09, 3, seed) - 0.5) * wobble if wobble else 0.0
    for at, r in spots:
        d = np.linalg.norm(P - np.asarray(at, np.float32), axis=1) / r + w
        best = np.maximum(best, 1 - d * 0.5)
    return np.clip(best * 2, 0, 1)


def near_line(P, pts):
    """Distance to a broken line."""
    best = np.full(len(P), 1e9, np.float32)
    pts = np.asarray(pts, np.float32)
    for a, b in zip(pts, pts[1:]):
        e = b - a
        s = np.clip((P - a) @ e / max(float(e @ e), 1e-9), 0, 1)
        best = np.minimum(best, np.linalg.norm(P - a - s[:, None] * e, axis=1))
    return best


def hide(base=HIDE, dark=HIDE_DARK, pale=HIDE_PALE, wounds=(), sick=(), seams=(), size=1.0, under=None, team=None, rot=1.0, veins=1.0, rough=0.58, fold=1.0):
    """Skin gone bad: big calm patches of green, paler where it is stretched, veins only round the growth.
    wounds: raw places; sick: where the violet spreads from; seams: lines sewn up; under: (low, high) z between which it darkens downward."""
    def skin(c):
        P = c.P
        big, mid, fine = c.noise(0.34 * size, 3, 1), c.noise(0.11 * size, 3, 2), c.noise(0.022 * size, 2, 4)
        col = mix(_tile(c, dark), _tile(c, base), step(0.2, 0.6, big))
        col = mix(col, _tile(c, pale), step(0.6, 0.9, big * 0.65 + mid * 0.4) * 0.5)
        if under:
            col = mix(col, _tile(c, dark) * 0.9, step(under[1], under[0], P[:, 2]) * 0.6)
        col = col * (0.92 + 0.16 * mid)[:, None]
        d = plain(c, col, rough + 0.22 * (mid - 0.5), 0.0, 0.0, edge="#b9ba84", edgy=0.34, dirt=0.9)
        # leathery creases, and warts in families
        crease = 1 - np.abs(2 * noise(P, 0.075 * size, 2, 7, (1, 1, 0.45)) - 1)
        where = 0.25 + 0.75 * step(0.45, 0.7, noise(P, 0.3 * size, 2, 8))          # calm places between
        d["h"] -= 0.003 * size * step(0.9, 1.0, crease) * where * fold
        if fold < 1:                       # small bodies: grain and stretched skin instead of folds, which close into rings
            d["h"] += 0.0016 * size * (noise(P, 0.011, 2, 33) - 0.5) + 0.0045 * size * (noise(P @ np.array([[0.8, 0.36, 0.48], [-0.6, 0.48, 0.64], [0, -0.8, 0.6]]), 0.045, 3, 34) - 0.5)
        d["h"] += 0.0022 * size * (fine - 0.5)
        wart = step(0.80, 0.92, noise(P, 0.03 * size, 1, 17)) * step(0.55, 0.7, noise(P, 0.3 * size, 2, 19))
        d["h"] += 0.004 * size * wart * fold
        d["col"] = mix(d["col"], _tile(c, pale), wart * 0.35 * fold)
        # dead patches where the hide has gone grey and thin
        dead = step(0.66, 0.72, noise(P, 0.2 * size, 4, 23)) * rot
        d["col"] = mix(d["col"], _tile(c, "#6d6650"), dead * 0.55)
        d["h"] -= 0.0025 * size * dead * fold
        if sick:
            s = blobs(P, sick, 0.6, 5)
            d["col"] = mix(d["col"], _tile(c, BRUISE) * (0.75 + 0.5 * mid)[:, None], step(0.02, 0.6, s) * 0.9)
            v = 1 - np.abs(2 * noise(P, 0.13 * size, 3, 29) - 1)
            vein = step(0.90, 0.985, v) * step(0.0, 0.35, s)
            d["h"] += 0.005 * size * vein * veins
            d["col"] = mix(d["col"], _tile(c, "#6f45a8"), vein * 0.6 * veins)
        if wounds:
            w = blobs(P, wounds, 0.9, 9)
            k = step(0.35, 0.5, w)
            fibre = np.abs(np.sin(c.noise(0.05, 2, 31, (1, 1, 0.3)) * 26))
            meat = mix(_tile(c, "#3c1719"), _tile(c, RAW), fibre)
            d["col"] = mix(d["col"], meat, k)
            d["rough"] = d["rough"] + (0.34 - d["rough"]) * k
            d["h"] -= 0.006 * size * k - 0.002 * fibre * k
            lip = step(0.18, 0.35, w) * (1 - k)
            d["h"] += 0.004 * size * lip
            d["col"] = mix(d["col"], _tile(c, "#8d7a55"), lip * 0.6)
        for line in seams:
            e = near_line(P, line)
            d["h"] -= 0.008 * size * (1 - step(0.0, 0.011 * size, e))
            d["h"] += 0.004 * size * (1 - step(0.012 * size, 0.04 * size, e))
            d["col"] = mix(d["col"], _tile(c, "#4a2324"), (1 - step(0.004 * size, 0.022 * size, e)) * 0.85)
        if team is not None:
            d = team(c, d)
        return d
    return skin


def growth(glow=1.0, deep="#2a1746", body="#6230b4", tip="#a674ea", light="#b06cff"):
    """What breaks out of them: dark at the root, clear at the point, with light deep in it (q.x: 0 root to 1 tip)."""
    def skin(c):
        t = np.clip(c.q[:, 0], 0, 1)
        n = c.noise(0.07, 3, 61)
        col = mix(_tile(c, deep), _tile(c, body), step(0.02, 0.5, t + 0.3 * (n - 0.5)))
        col = mix(col, _tile(c, tip), step(0.7, 1.1, t + 0.35 * (n - 0.5)) * 0.8)
        d = plain(c, col, 0.24 + 0.2 * n, 0.0, 0.0, edge="#e2c8ff", edgy=0.95, dirt=0.25)
        side = np.abs(np.sin(np.arctan2(c.q[:, 2], c.q[:, 1]) * 2.0 + 0.7))        # each facet a tone of its own
        d["col"] = d["col"] * (0.72 + 0.5 * step(0.2, 0.8, side))[:, None]
        e = step(0.5, 0.0, t + 0.4 * (n - 0.5)) * glow
        d["col"] = mix(d["col"], _tile(c, light), e * 0.8)
        d["emit"] = 0.09 * glow + e * 0.5
        return d
    return skin


def ember(core="#f0d2ff", rim="#7a2fe0", heat=1.0, by=None):
    """The light in the wounds."""
    def skin(c):
        k = by(c) if by is not None else c.noise(0.06, 3, 71)
        d = plain(c, mix(_tile(c, rim), _tile(c, core), step(0.45, 0.95, k)), 0.5, 0.0, 0.0, edgy=0.0, dirt=0.0)
        d["emit"][:] = heat * (0.55 + 0.45 * step(0.2, 0.8, k))
        return d
    return skin


def bone(col="#b9a884", tip="#ded2ae", dark="#5d4a35", wear=0.0):
    """Old, stained toward the root (q.x small)."""
    def skin(c):
        n, f = c.noise(0.09, 3, 81), c.noise(0.02, 2, 82, (1, 1, 3))
        t = c.q[:, 0] / max(float(np.percentile(c.q[:, 0], 98)), 1e-6)
        a = mix(_tile(c, dark), _tile(c, col), step(0.0, 0.4, t + 0.5 * (n - 0.4)))
        a = mix(a, _tile(c, tip), step(0.6, 1.0, t) * 0.7) * (0.85 + 0.3 * n)[:, None]
        d = plain(c, a, 0.55, 0.0, wear, edge="#efe6c8", edgy=0.55, dirt=0.8)
        crack = 1 - np.abs(2 * noise(c.P, 0.06, 2, 83, (1, 1, 2.5)) - 1)
        d["h"] -= 0.002 * step(0.93, 1.0, crack) - 0.0012 * (f - 0.5)
        return d
    return skin


def rust(col="#4c4a4c", red="#7c4426", amount=0.5, holes=(), team=0.0):
    """Iron that has lain in the ground: pitted, brown in fields, bare only on the edges."""
    def skin(c):
        n, m, f = c.noise(0.16, 4, 91), c.noise(0.05, 3, 92), c.noise(0.014, 2, 93)
        k = step(0.62 - 0.3 * amount, 0.80 - 0.3 * amount, n * 0.75 + m * 0.35)
        a = mix(_tile(c, col) * (0.8 + 0.4 * m)[:, None], _tile(c, red) * (0.6 + 0.8 * m)[:, None], k)
        d = plain(c, a, 0.5 + 0.35 * k, 0.55 * (1 - k), 0.5, edge="#b9b0a4", edgy=0.7, dirt=1.0)
        d["h"] -= 0.0025 * step(0.62, 0.8, f) * k
        if c.out is not None:
            r = c.rim
            d["h"] += 0.004 * (1 - step(0.012, 0.018, r))
            behind = c.q[:, 2] < -0.6
            d = lay(d, plain(c, "#241f1e", 0.8, 0.1), behind.astype(np.float32))
        for p in holes:
            e = np.linalg.norm(c.q[:, :2] - np.asarray(p[:2], np.float32), axis=1)
            d["h"] += 0.012 * np.sqrt(np.clip(1 - (e / 0.024) ** 2, 0, 1))
            d["col"] = mix(d["col"], _tile(c, "#8d8378"), (e < 0.024) * 0.6)
        if team:
            d["team"][:] = team
        return d
    return skin


def stone(col="#86867f", carve=None, moss=0.5):
    """A gravestone: carve(q) -> distance to cut lines."""
    def skin(c):
        n, m, f = c.noise(0.2, 4, 101), c.noise(0.06, 3, 102), c.noise(0.015, 2, 103)
        a = _tile(c, col) * (0.72 + 0.42 * n + 0.14 * (f - 0.5))[:, None]
        g = step(0.5, 0.72, m * 0.5 + n * 0.55) * moss
        a = mix(a, _tile(c, "#5f6a48"), g * 0.7)
        d = plain(c, a, 0.9, 0.0, 0.5, edge="#c9c8bd", edgy=0.8, dirt=1.1)
        d["h"] += 0.004 * (m - 0.5) + 0.002 * (f - 0.5)
        if carve is not None:
            k = 1 - step(0.006, 0.014, carve(c.q))
            d["h"] -= 0.012 * k
            d["col"] = mix(d["col"], _tile(c, "#2e2c2a"), k * 0.75)
        return d
    return skin


def timber(col="#5b4330", axis=0):
    """A wet beam: grain along q.x."""
    def skin(c):
        q = np.column_stack([c.q[:, 0] * 0.09, c.q[:, 1], c.q[:, 2] * 0.2])
        g, n = noise(q, 0.012, 3, 111), c.noise(0.2, 3, 112)
        a = _tile(c, col) * (0.55 + 0.55 * g + 0.35 * n)[:, None]
        d = plain(c, a, 0.82, 0.0, 0.0, edge="#a98a62", edgy=0.55, dirt=1.0)
        d["h"] += 0.007 * (g - 0.5) - 0.008 * step(0.72, 0.8, noise(q, 0.03, 2, 113))
        return d
    return skin


def shroud(col="#5a5247", team=0.0, stripe=None, spot=0.17):
    """Cloth that was buried: the owner's dye, washed out toward the hem and stained. team: 0 to 1 or f(c)."""
    def skin(c):
        n, m = c.noise(0.2, 4, 121), c.noise(0.05, 3, 122)
        t = team(c) if callable(team) else np.full(c.n, float(team), np.float32)
        a = mix(_tile(c, col), _tile(c, np.array((0.56, 0.53, 0.52), np.float32)), t) * (0.62 + 0.5 * n + 0.2 * (m - 0.5))[:, None]
        d = plain(c, a, 0.93, 0.0, 0.0, edgy=0.45, dirt=1.4)
        stain = step(0.62, 0.74, noise(c.P, spot, 4, 124))
        d["col"] = mix(d["col"], d["col"] * np.array((0.55, 0.5, 0.45)), stain * 0.8)
        d["team"] = t * (1 - 0.08 * stain)
        weave = noise(c.P, 0.018, 2, 125, (1, 1, 5))
        d["h"] += 0.002 * (weave - 0.5)
        d["col"] *= (0.88 + 0.24 * weave)[:, None]
        if stripe is not None:
            d = stripe(c, d)
        return d
    return skin
