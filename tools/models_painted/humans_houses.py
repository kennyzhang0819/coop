"""What the houses of the Humans share: footings, walls, windows with fire behind them, roofs of shingles, banners. A house looks at -y,
toward the camera; its plot is 3 by 3, and nothing may reach over its edge."""
import math

from humans_men import *

MORTAR = "#2f2b33"


def flat(c):
    """Two measures along a wall or a roof whichever way it stands: (across, up)."""
    n = np.abs(c.N)
    side = n[:, 0] > n[:, 1]
    top = n[:, 2] > 0.75
    return np.where(top, c.P[:, 0], np.where(side, c.P[:, 1], c.P[:, 0])), np.where(top, c.P[:, 1], c.P[:, 2])


def courses(c, col, h=0.15, w=0.30, tone=0.16, gap=0.07):
    """Cut stone in rows, each stone of its own shade."""
    u, v = flat(c)
    row = np.floor(v / h)
    x = u / w + 0.5 * (row % 2)
    a, b = np.abs((v / h) % 1 - 0.5), np.abs(x % 1 - 0.5)
    joint = np.maximum(a * h, b * w * 0 + (b - 0.5) * w + 0.5 * h) > 0.5 * h - gap * h * 0.55
    one = np.sin(row * 12.9898 + np.floor(x) * 78.233) * 43758.5453
    d = steel(col)(c)
    d["col"] = d["col"] * (1 - tone + 2 * tone * (one - np.floor(one)))[:, None]
    d["col"] = mix(d["col"], np.tile(rgb(MORTAR), (c.n, 1)), 0.75 * joint)
    return d


def stone(col="#77717a", **k):
    return lambda c: courses(c, col, **k)


def boards(col="#6a4630", w=0.11, across=False):
    def f(c):
        u, v = flat(c)
        x = (v if across else u) / w
        d = leather(col)(c)
        one = np.sin(np.floor(x) * 91.7) * 4375.85
        d["col"] = d["col"] * ((0.86 + 0.28 * (one - np.floor(one))) * np.where(np.abs(x % 1 - 0.5) > 0.44, 0.50, 1.0))[:, None]
        return d
    return f


def shingles(col, h=0.13, w=0.15, edge=True):
    """For a sheet: q is (across, down). Rows that lie over each other, with a shadow under each."""
    def f(c):
        u, v = c.q[:, 0], c.q[:, 1]
        row = np.floor(v / h)
        x = u / w + 0.5 * (row % 2)
        one = np.sin(row * 31.7 + np.floor(x) * 17.3) * 9631.1
        d = leather(col)(c)
        deep = (v / h) % 1
        d["col"] = d["col"] * ((0.80 + 0.36 * (one - np.floor(one))) * np.where((deep > 0.84) | (np.abs(x % 1 - 0.5) > 0.45), 0.52, 1.0) * (1.08 - 0.16 * deep))[:, None]
        d["h"] += 0.010 * deep
        under = c.q[:, 2] < -0.5
        d["col"] = d["col"] * np.where(under, 0.5, 1.0)[:, None]
        if edge:
            d = lay(d, gold()(c), ((v > v.max() - 0.045) | (np.abs(u) > np.abs(u).max() - 0.040)).astype(np.float32))
        return d
    return f


def arch(x, z, w, h):
    """Under 0 in a pointed window of this width and height standing on z = 0."""
    x = np.abs(x)
    r = w * 1.02
    return np.where(z > h - w * 0.85, np.hypot(x + r - w / 2, z - (h - w * 0.85)) - r, np.maximum(x - w / 2, -z))


def windows(d, c, spots, w=0.15, h=0.34, glow=EMBER):
    """spots: (centre along the wall, foot, which wall: (0, -1) is the front)."""
    for at, z0, n in spots:
        along = c.P[:, 0] if n[1] else c.P[:, 1]
        k = arch(along - at, c.P[:, 2] - z0, w, h)
        on = (c.N[:, 0] * n[0] + c.N[:, 1] * n[1]) > 0.7
        d = lay(d, gold()(c), ((k < 0.030) & on).astype(np.float32))
        bar = (np.abs(along - at) < 0.010) | (np.abs(c.P[:, 2] - z0 - h * 0.45) < 0.010)
        d = lay(d, light(*glow, by=lambda c: np.clip(-k * 9 + 0.15, 0, 1))(c), ((k < 0) & on & ~bar).astype(np.float32))
    return d


def footing(r=1.47, h=0.13, col="#6f6972", cut=0.30):
    """A slab with its corners cut off, one step high."""
    def ring_(r_, z):
        k = r_ - cut
        return [(a * p, b * q, z) for p, q in ((1, 1), (-1, 1), (-1, -1), (1, -1)) for a, b in ((r_, k), (k, r_))]
    return block(ring_(r, 0.0) + ring_(r, h * 0.7) + ring_(r - 0.035, h), 0.012, stone(col, h=0.24, w=0.36)).on("root").set(name="footing", dens=0.55)


def gable_roof(x0, x1, y0, y1, eave, ridge, skin, over=0.10, thick=0.055, hollow=0.05):
    """Two slopes whose ridge runs along x, a little hollow; the ridge beam is not included."""
    mid, half_ = (y0 + y1) / 2, (y1 - y0) / 2 + over
    out = []
    for s in (1, -1):
        def fn(u, v, s=s):
            a = u if s < 0 else 1 - u
            return np.stack([x0 - over + (x1 - x0 + 2 * over) * a, mid + s * half_ * v, ridge - (ridge - eave) * v - hollow * np.sin(np.pi * v)], -1)
        out.append(sheet(fn, (4, 5), (80, 60), thick, skin).set(name="slope" if s > 0 else "slope2", soft=45.0))
    return out


def banner(top, w, l, out=(0, -1, 0), sign=True, bow=0.03):
    """A cloth of the owner's hanging down a wall."""
    top, o = V(*top), V(*out)
    side = V(-o[1], o[0], 0) * -1

    def fn(u, v):
        x = (u - 0.5) * w
        tail = 0.16 * w * 2.2 * np.maximum(v - 0.72, 0) / 0.28 * np.abs(u - 0.5) * 2
        P = top[None, None] + side[None, None] * x[..., None] + o[None, None] * (0.02 + bow * np.sin(v * np.pi) + 0.012 * np.cos(u * 11))[..., None]
        P = P + V(0, 0, 1)[None, None] * (-l * v + tail)[..., None]
        return P

    def more(c, d):
        d = lay(d, plain(c, "#2a211f", 0.8), (np.abs(c.q[:, 0]) > w * 0.43).astype(np.float32))
        return emblem(d, c, (0, l * 0.42), w * 0.48, -1) if sign else d
    return sheet(fn, (4, 6), (40, 60), 0.014, cloth(team=1.0, more=more)).set(name="banner", ghost=True)


def pennant(m, top, parent, long=0.80, high=0.24, name="flag", lean=0.9):
    """A pole's flag of two bones that streams to +x. Gives (part, chain)."""
    top = V(*top)
    m.bone(name + "0", top + (0.01, 0, -high), parent)
    m.bone(name + "1", top + (long * 0.48, 0, -high - 0.04), name + "0")

    def fn(u, v):
        h = high * (1 - 0.25 * v)
        cut = 0.28 * long * np.maximum(v - 0.62, 0) / 0.38 * (1 - np.abs(u - 0.5) * 2)
        return np.stack([top[0] + 0.01 + long * v - cut, top[1] + 0.07 * np.sin(v * 7) * v - (u - 0.5) * 2 * lean * h, top[2] - high - 0.07 * v + (u - 0.5) * 1.6 * h], -1)
    t = lambda q: np.clip((q[:, 0] - top[0]) / long, 0, 1)
    f = sheet(lambda u, v: fn(1 - u, v), (5, 7), (40, 70), 0.014, cloth(team=1.0, more=lambda c, d: lay(d, plain(c, "#2a211f", 0.8), (np.abs(c.q[:, 1] - 0.05) < 0.030).astype(np.float32))))
    f.on(lambda q: {name + "0": 1 - smooth((t(q) - 0.36) / 0.3), name + "1": smooth((t(q) - 0.36) / 0.3)}).set(name=name, ghost=True)
    return f, [(name + "0", Vector(top + (long * 0.48, 0, -high - 0.04))), (name + "1", Vector(top + (long, 0, -high - 0.07)))]
