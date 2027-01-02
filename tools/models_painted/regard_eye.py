"""One of the small eyes that hover round the Regard (regard.py) and shoot beside it: two cups, a light between them, one leaf for a crown and
one for a tail. Seen from above it is an ivory drop with a teal eye on it."""
import math

from blight_brush import *
from model import *
from regard import DARK, FACE, LIGHT, NIGHT, TEAL, ivory, jade, shine

C = V(0.05, 0, 0.10)                                     # it flies: units3d.gd puts it in the air
R, WIDE = 0.20, 1.18


def cup(s):
    lid, w = math.radians(24), math.radians(140)

    def fn(u, v):
        a = np.radians(-88 + 176 * u)
        f = s * (lid + w * v)
        q = R * (1 + 0.07 * np.exp(-(v / 0.06) ** 2)) * (1 if s > 0 else 0.97)
        return np.stack([q * np.cos(a) * np.cos(f), q * WIDE * np.sin(a), q * np.cos(a) * np.sin(f)], -1) + C
    base = ivory(seed=s + 2)

    def skin(c):
        d = base(c)
        q = (c.P - C) / (1, WIDE, 1)
        el = np.degrees(np.arctan2(q[:, 2] * s, q[:, 0]))
        out_ = (c.N * q).sum(1) > 0
        d = lay(d, jade(c), np.maximum(step(40, 36, el), step(0.014, 0.009, np.abs(q[:, 1])) * (el < 120)) * out_)
        d["col"] = np.where(out_[:, None], d["col"], tile(c, NIGHT))
        return d
    return sheet(fn if s < 0 else (lambda u, v: fn(1 - u, v)), (18, 11), (80, 80), 0.022, skin).on("up" if s > 0 else "low").set(name="cup", dens=1.2, ghost=True)


def leaf(d, long, wide, bone, eye):
    d = norm(d)
    t = V(0, 1, 0)
    f = np.cross(d, t)
    f = f if f[2] > 0 or eye else -f
    o = C + d * R * 0.75

    def fn(u, v):
        q = (u - 0.5) * 2
        w = wide * np.interp(v, [0, 0.3, 0.62, 0.85, 1.0], [0.5, 0.75, 1.0, 0.6, 0.03])
        return o + d * (long * v)[..., None] + t * (q * w)[..., None] + f * (-0.4 * np.abs(q) ** 1.3 * w + 0.15 * long * v ** 2)[..., None]
    base = ivory(seed=6)

    def skin(c):
        y, x = (c.P - o) @ d / long, c.P[:, 1]
        k = base(c)
        k["col"] = mix(k["col"], k["col"] * (0.76, 0.80, 0.82), step(0.004, -0.004, x) * 0.9)
        k = lay(k, jade(c), np.maximum(step(0.90, 0.94, y), step(0.011, 0.007, np.abs(x)) * step(0.5, 0.45, y)))
        if eye:
            r = np.hypot(x / (wide * 0.66), (y - 0.64) * long / (wide * 1.0))
            k = lay(k, jade(c), step(1.0, 0.9, r))
            k["col"] = mix(k["col"], tile(c, NIGHT), step(0.70, 0.60, r))
            k = shine(c, step(0.34, 0.26, r), k)
        return k
    return sheet(fn, (4, 6), (40, 80), 0.024, skin).on(bone).set(name="leaf", dens=1.1)


def regard_eye(textures=True):
    m = Model("regard_eye", "neutral", size=512, ground=False)
    b = m.bone
    b("all", tuple(C))
    b("up", tuple(C), "all")
    b("low", tuple(C), "all")
    b("iris", tuple(C), "all")
    b("tip", tuple(C + V(R + 0.05, 0, 0)), "iris")
    b("crest", tuple(C + V(-0.10, 0, 0.08)), "all")
    b("tail", tuple(C + V(-0.06, 0, -0.14)), "all")
    dark = lambda c: dict(plain(c, mix(tile(c, NIGHT), tile(c, TEAL), step(0.16, 0.08, np.hypot(c.P[:, 1], c.P[:, 2] - C[2]))), 0.5, edgy=0.0), emit=(0.5 * step(0.15, 0.08, np.hypot(c.P[:, 1], c.P[:, 2] - C[2]))).astype(np.float32))
    glow = lambda c: dict(plain(c, tile(c, LIGHT), 0.4, edgy=0.0, dirt=0.0), emit=np.full(c.n, 1.0, np.float32))
    m.add(cup(1), cup(-1), ball(R, 14, 34, dark).scale(0.72, 0.95, 0.86).move(*C).on("iris").set(name="dish", dens=1.0, ghost=True),
          ball(R, 14, 34, glow).scale(0.16, 0.24, 0.56).move(*(C + V(R * 0.66, 0, 0))).on("iris").set(name="light", dens=1.2, ghost=True),
          leaf(V(-0.95, 0, 0.55), 0.46, 0.115, "crest", True), leaf(V(-0.55, 0, -1), 0.50, 0.075, "tail", False))

    def lids(p, k):
        """0 shut, 1 as it looks, 1.5 wide."""
        p.turn("up", y=24 - 36 * k)
        p.turn("low", y=-24 + 30 * k)

    def look(p, yaw=0.0, down=0.0):
        p.turn("all", y=-20 + down)
        p.turn("all", z=yaw)

    def idle(p, t):
        s = t * 5
        yaw = ease(s, (0.6, 0), (0.7, 40), (1.8, 40), (1.9, -35), (3.3, -35), (3.4, 0))
        shut = ease(s, (1.76, 0), (1.84, 1), (1.98, 0)) + ease(s, (4.2, 0), (4.28, 1), (4.42, 0))
        p.move("all", 0, 0, 0.05 * wave(t, 2))
        lids(p, 1 - shut)
        look(p, yaw, 4 * wave(t, 1))
        p.turn("crest", y=5 * wave(t, 2, 0.3))
        p.turn("tail", y=8 * wave(t, 2, 0.25), x=5 * wave(t, 1))

    def walk(p, t):
        p.move("all", 0, 0, 0.035 * wave(t, 1))
        lids(p, 0.85)
        look(p, 0, 12)
        p.turn("crest", y=-12 + 5 * wave(t, 1, 0.2))
        p.turn("tail", y=34 + 7 * wave(t, 1, 0.3))

    def attack(p, t):
        s = t * 0.5
        k = ease(s, (0, 0), (0.05, -1, "out"), (0.09, 1, "in"), (0.5, 0))
        lids(p, 1 + (0.7 * k if k < 0 else 0.5 * k))
        look(p, 0, 12 - 8 * max(0, k))
        p.move("all", -0.09 * max(0, k), 0, 0)
        p.turn("crest", y=14 * k)
        p.turn("tail", y=-12 * k)

    def death(p, t):
        s = t * 1.4
        shut = ease(s, (0.05, 0), (0.35, 1))
        drop = ease(s, (0.30, 0), (0.72, 1, "in"))
        jar = settle(s, 0.72, 1, 4, 6) if s > 0.72 else 0
        lids(p, 1 - shut)
        look(p, 60 * drop, 24 * drop + 8 * jar)
        p.turn("all", x=50 * drop)
        p.move("all", 0, 0, 0.08 * drop + 0.06 * abs(jar))
    m.info["stride"] = 3.0
    m.clip("idle", 5.0, idle, True)
    m.clip("walk", 1.2, walk, True)
    m.clip("attack", 0.5, attack, False, hit=0.09, upper="all")
    m.clip("death", 1.4, death, False)
    m.info["down"] = 0.72
    m.build(textures)
    return m
