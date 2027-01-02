"""The Regard on the field: an eye with nobody behind it. Seen from above and from behind most of the time, so its crown leans back like the fan
of a peacock and shows its face to the sky, nine leaves with an eye in each; the lids are a visor of ivory lames that turns on two hinges. What
hangs under it trails after it. Strictly ivory, teal and the light (docs/roster.md): nothing on it is its player's. Moves: regard_moves.py."""
import math

import regard_moves
from blight_brush import *
from model import *

C = V(0.10, 0, 1.28)                                      # the middle of the eye
R, WIDE = 0.56, 1.26                                     # how much broader than high
IVORY, PALE, SHADE, DEEP = "#d5d0c0", "#f1ecdd", "#9a9b92", "#5c6663"
TEAL, DARK, LIGHT, NIGHT = "#0fa89a", "#0b5a58", "#7ffff0", "#0a2226"
UP, LOW = 5, 3                                           # lames of the lids
LEAVES = 9
TILT = math.radians(63)                                  # how far the crown leans back from the upright
BACK = V(-math.sin(TILT), 0, math.cos(TILT))             # its middle leaf
FACE = V(math.cos(TILT), 0, math.sin(TILT))              # where the fan looks
ROOT = C + V(-0.24, 0, 0.10)


def ivory(base=IVORY, pale=PALE, shade=SHADE, seed=0):
    """Old and smooth: broad tones, cool where it turns away, a few cracks. Never white: the sun does that."""
    def f(c):
        n = c.noise(0.42, 2, 12 + seed)
        a = mix(tile(c, base), tile(c, pale), step(0.50, 0.70, n * 0.7 + 0.3 * np.clip(c.N[:, 2], 0, 1)))
        a = mix(a, tile(c, shade), step(0.42, 0.20, n * 0.6 + 0.4 * np.clip(c.N[:, 2] * 0.5 + 0.5, 0, 1)) * 0.9)
        crack = np.abs(noise(c.P, 0.30, 2, 77 + seed) - 0.5)
        a = mix(a, tile(c, DEEP), step(0.008, 0.002, crack) * step(0.5, 0.62, c.noise(0.5, 1, 5)) * 0.8)
        return plain(c, a, 0.75, edge=PALE, edgy=0.5)
    return f


def jade(c):
    """The teal it is framed in, darker below."""
    a = mix(tile(c, DARK), tile(c, TEAL), step(-0.35, 0.25, c.N[:, 2] + 0.5 * (c.noise(0.2, 2, 4) - 0.5)))
    return plain(c, a, 0.4, edge=LIGHT, edgy=0.35)


def shine(c, k, d):
    """Lays the light over a skin by k, and lets it glow."""
    d["col"] = mix(d["col"], tile(c, LIGHT), k)
    d["emit"] = np.maximum(d["emit"], 0.8 * k).astype(np.float32)
    return d


def on_eye(a, f, r):
    return np.stack([r * np.cos(a) * np.cos(f), r * WIDE * np.sin(a), r * np.cos(a) * np.sin(f)], -1) + C


def lame(i, upper):
    """One blade of the visor, its edge at the height of the corners; the moves turn it up or down. Each lies under the one before."""
    s = 1 if upper else -1
    r = R + 0.075 - 0.022 * i + (0.010 if upper else 0)
    w = math.radians(34 if upper else 30)

    def fn(u, v):
        a = np.radians(-86 + 172 * u)
        return on_eye(a, s * w * v, r + 0.030 * np.exp(-(v / 0.14) ** 2) - 0.015 * v)
    f = fn if not upper else (lambda u, v: fn(1 - u, v))
    base = ivory(seed=i) if i % 2 == 0 else ivory("#c6c9ba", "#e2e0d0", "#8f9c93", i)

    def skin(c):
        d = base(c)
        q = (c.P - C) / (1, WIDE, 1)
        el = np.degrees(np.arctan2(q[:, 2], q[:, 0])) * s
        out_ = (c.N * q).sum(1) > 0
        d = lay(d, jade(c), step(7.0 if i == 0 else 4.5, 6.0 if i == 0 else 3.8, el) * out_)
        d["col"] = mix(d["col"], d["col"] * 0.72, step(12.5, 8.0, el) * out_ * 0.8)        # the shade under the rim
        d["col"] = np.where(out_[:, None], d["col"], tile(c, NIGHT))
        return d
    out = [sheet(f, (18, 4), (160, 50), 0.030, skin).on(f"{'u' if upper else 'l'}{i}").set(name="lame", dens=1.0, ghost=True)]
    if i == 0:                                           # lashes: few and thick, they point where it looks
        n = 7 if upper else 5
        for k in range(n):
            a = math.radians(-60 + 120 * k / (n - 1))
            p = on_eye(np.array(a), np.array(s * 0.03), r + 0.01)
            o = norm(V(math.cos(a), WIDE * math.sin(a) * 0.95, 0))
            l = (0.30 if upper else 0.17) * (0.85 + 0.35 * abs(math.sin(a)))
            out.append(spur([p, p + o * l * 0.5 + V(0, 0, s * l * 0.16), p + o * l * 0.85 + V(0, 0, s * l * 0.62)], [0.026, 0.020, 0.003], jade, (5, 3), (14, 24)).on(f"{'u' if upper else 'l'}{i}").set(name="lash", dens=0.8))
    return out


def leaf_way(k):
    """(how far round, how long) of a leaf of the crown."""
    a = math.radians(-100 + 200 * k / (LEAVES - 1))
    return a, 0.66 + 0.40 * abs(math.cos(a * 0.86)) ** 1.5 + (0.0 if k % 2 == 0 else -0.10)


def crown():
    out = []
    for k in range(LEAVES):
        a, long = leaf_way(k)
        d = BACK * math.cos(a) + V(0, math.sin(a), 0)
        t = np.cross(FACE, d)
        o = ROOT + d * (0.30 + 0.20 * abs(math.sin(a))) + FACE * (-0.02 if k % 2 else 0.03)
        wide = 0.150 if k % 2 == 0 else 0.125

        def fn(u, v, d=d, t=t, o=o, long=long, wide=wide):
            s = (u - 0.5) * 2
            w = wide * np.interp(v, [0, 0.12, 0.35, 0.62, 0.78, 0.90, 1.0], [0.42, 0.55, 0.78, 1.0, 0.92, 0.50, 0.02])
            rise = -0.42 * np.abs(s) ** 1.3 * w + 0.16 * long * v ** 2              # a keel, and the point bends up
            return o + d * (long * v)[..., None] + t * (s * w)[..., None] + FACE * rise[..., None]
        base = ivory(seed=k) if k % 2 == 0 else ivory("#bcbbaf", "#d8d5c8", "#82887f", k)

        def skin(c, d=d, t=t, o=o, long=long, wide=wide, base=base):
            k_ = base(c)
            y, x = (c.P - o) @ d / long, (c.P - o) @ t
            front = (c.N @ FACE) > -0.15
            k_["col"] = mix(k_["col"], k_["col"] * (0.76, 0.80, 0.82), step(0.004, -0.004, x) * front * 0.9)   # one half in its own shade
            k_["col"] = mix(k_["col"], k_["col"] * (0.45, 0.52, 0.52), step(0.24, 0.02, y))
            k_ = lay(k_, jade(c), step(0.017, 0.011, np.abs(x)) * step(0.58, 0.52, y) * front)
            # the eye in it
            r = np.hypot(x / (wide * 0.66), (y - 0.68) * long / (wide * 1.05))
            k_ = lay(k_, jade(c), step(1.0, 0.92, r) * front)
            k_["col"] = mix(k_["col"], tile(c, NIGHT), step(0.72, 0.64, r) * front)
            k_ = shine(c, step(1.0, 0.75, np.hypot(x / (wide * 0.17), (y - 0.68) * long / (wide * 0.56))) * front, k_)
            k_ = lay(k_, jade(c), step(0.91, 0.945, y))
            k_["col"] = np.where(front[:, None], k_["col"], mix(k_["col"], tile(c, DARK), np.full(c.n, 0.55)))
            return k_
        out.append(sheet(fn, (5, 9), (44, 120), 0.030, skin).on(f"c{k}").set(name="leaf", dens=1.05))
    return out


def shell():
    """Its back, closed: three plates with teal between them; what the crown is set in; the hinges."""
    def bowl(u, v):
        a, e = TAU * u, math.pi / 2 * v
        return np.stack([-0.02 - 0.50 * np.cos(e), R * WIDE * 0.95 * np.sin(e) * np.cos(a), R * 0.95 * np.sin(e) * np.sin(a)], -1) + C
    base = ivory(seed=3)

    def skin(c):
        q = c.P - C
        d = base(c)
        a = np.arctan2(q[:, 2], q[:, 1] / WIDE)
        r = np.hypot(q[:, 2], q[:, 1] / WIDE)
        seam = np.minimum(np.abs(((a / TAU * 7 + 0.25) % 1) - 0.5) / 7 * TAU * r, np.abs(r - 0.30))
        d["col"] = mix(d["col"], tile(c, DEEP), step(0.030, 0.010, seam) * 0.6)
        d = lay(d, jade(c), step(0.013, 0.008, seam))
        return lay(d, jade(c), step(0.475, 0.495, r))
    out = [sheet(bowl, (22, 7), (120, 60), 0.03, skin).on("eye").set(name="shell", dens=0.9)]
    for s in (1, -1):
        out.append(lathe([(-0.10, 0.0), (-0.09, 0.115), (0.0, 0.130), (0.035, 0.085), (0.075, 0.070), (0.10, 0.0)], 12, 50, jade, 0.008, "x").rot("z", 90 * s).move(*(C + V(0, s * (R * WIDE + 0.02), 0))).on("eye").set(name="hinge", dens=0.9))
    return out


def look():
    """A dish of rays hung in the dark, and the light in it."""
    def dish(u, v):
        a, r = TAU * u, 0.43 * v + 0.05 * (1 - v)
        return np.stack([0.20 + 0.16 * (1 - v ** 2), r * np.cos(a), r * np.sin(a)], -1) + C

    def rays(c):
        q = c.P - C
        r, a = np.hypot(q[:, 1], q[:, 2]), np.arctan2(q[:, 2], q[:, 1])
        k = np.sin(a * 22 + 1.6 * np.sin(a * 5)) * 0.5 + 0.5
        x = mix(mix(tile(c, TEAL), tile(c, LIGHT), step(0.35, 0.85, k) * 0.75), mix(tile(c, DARK), tile(c, TEAL), step(0.35, 0.7, k)), step(0.20, 0.33, r + 0.04 * (k - 0.5)))
        x = mix(x, tile(c, NIGHT), step(0.385, 0.405, r))
        d = plain(c, x, 0.5, edgy=0.0, dirt=0.0)
        d["emit"] = (0.85 * step(0.40, 0.30, r)).astype(np.float32)
        return d
    out = [sheet(dish, (26, 3), (200, 50), 0.016, rays).on("iris").set(name="iris", dens=1.5)]
    light = lambda c: dict(plain(c, mix(tile(c, LIGHT), tile(c, "#f4fffc"), step(0.075, 0.03, np.hypot(c.P[:, 1], (c.P[:, 2] - C[2]) * 0.35))), 0.4, edgy=0.0, dirt=0.0), emit=np.full(c.n, 1.0, np.float32))
    out.append(ball(1.0, 14, 50, light).scale(0.05, 0.075, 0.235).move(*(C + V(0.375, 0, 0))).on("pupil").set(name="pupil", dens=1.3))

    def hollow(u, v):
        a, e = TAU * u, math.pi / 2 * v
        return np.stack([0.02 - 0.20 * np.cos(e), R * WIDE * 0.95 * np.sin(e) * np.cos(a), R * 0.95 * np.sin(e) * np.sin(a)], -1) + C
    out.append(sheet(lambda u, v: hollow(1 - u, v), (22, 3), (80, 30), 0.02, lambda c: plain(c, mix(tile(c, NIGHT), tile(c, "#10474b"), step(0.75, 0.35, np.linalg.norm(c.P - C, axis=1))), 0.9, edgy=0.05)).on("eye").set(name="hollow", dens=0.5))
    return out


STRANDS = [(0.0, 3, 1.0), (0.30, 3, 0.80), (-0.30, 3, 0.80)]


def joints(s):
    y, n, k = STRANDS[s]
    at = C + V(-0.16, y, -0.46 + 0.10 * abs(y))
    way = norm(V(-0.52, 0.55 * y, -1))
    out = [at]
    for i in range(n):
        out.append(out[-1] + way * 0.315 * k)
    return out


def train():
    """Three chains of ivory plates."""
    out = []
    for s in range(3):
        js = joints(s)
        for i in range(3):
            a, b = js[i], js[i + 1]
            d = norm(b - a)
            long = np.linalg.norm(b - a) * (1.22 if i < 2 else 1.0)
            t = V(0, 1, 0) - d * d[1]
            t = t / np.linalg.norm(t)
            f = np.cross(t, d) * -1
            wide = (0.135, 0.110, 0.085)[i] * STRANDS[s][2]

            def fn(u, v, a=a, d=d, t=t, f=f, long=long, wide=wide):
                q = (u - 0.5) * 2
                w = wide * np.interp(v, [0, 0.25, 0.55, 1.0], [0.45, 1.0, 0.85, 0.03])
                return a + d * (long * v)[..., None] + t * (q * w)[..., None] + f * (-0.45 * np.abs(q) ** 1.3 * w - 0.02 * i)[..., None]
            base = ivory(seed=s * 3 + i)

            def skin(c, a=a, d=d, t=t, long=long, base=base):
                y, x = (c.P - a) @ d / long, (c.P - a) @ t
                k = base(c)
                k["col"] = mix(k["col"], k["col"] * (0.76, 0.80, 0.82), step(0.004, -0.004, x) * 0.9)
                return lay(k, jade(c), np.maximum(step(0.80, 0.85, y), step(0.012, 0.007, np.abs(x)) * step(0.15, 0.2, y)))
            out.append(sheet(fn, (4, 5), (36, 60), 0.030, skin).on(f"t{s}{i}").set(name="plate", dens=0.9))
    return out


def regard(textures=True):
    m = Model("regard", "neutral", size=1024, ground=False)
    b = m.bone
    b("all", tuple(C))
    b("eye", tuple(C), "all")
    b("crown", tuple(ROOT), "all")
    for k in range(LEAVES):
        a, _ = leaf_way(k)
        b(f"c{k}", tuple(ROOT + (BACK * math.cos(a) + V(0, math.sin(a), 0)) * 0.22), "crown")
    b("iris", tuple(C + V(0.02, 0, 0)), "eye")
    b("pupil", tuple(C + V(0.33, 0, 0)), "iris")
    b("tip", tuple(C + V(0.52, 0, 0)), "iris")
    for i in range(UP):
        b(f"u{i}", tuple(C), "eye")
    for i in range(LOW):
        b(f"l{i}", tuple(C), "eye")
    for s in range(3):
        for i in range(3):
            b(f"t{s}{i}", tuple(joints(s)[i]), "all" if i == 0 else f"t{s}{i - 1}")
    m.add(crown(), shell(), look(), train())
    for i in range(UP):
        m.add(lame(i, True))
    for i in range(LOW):
        m.add(lame(i, False))
    m.fan = [(f"c{k}", math.degrees(leaf_way(k)[0])) for k in range(LEAVES)]
    m.face, m.back = FACE, BACK
    m.strands = [[tuple(j) for j in joints(s)] for s in range(3)]
    regard_moves.clips(m)
    m.build(textures)
    return m
