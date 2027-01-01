"""The Dart Nest: an old snail on a stone. In the shell, where there is room, live those who blow the darts; the snail itself only looks,
and there is nothing it does not see, except what sits on its own eye. The cloth in the pipes and the scarf are the owner's."""
import math

import drill_nest_moves
from beasts_brush import tile
from beasts_flies import both, globe, sheet, spline
from beasts_houses import dyed, ivory, low, ring_of, rock, wood
from brush import *

MID = np.array((-0.16, 0.0, 0.84))      # of the shell
PIPES = ((-0.28, 0.20, 1.40, -0.22, 0.30), (0.02, 0.18, 1.34, 0.16, 0.26), (-0.28, -0.20, 1.40, -0.22, -0.30), (0.02, -0.18, 1.34, 0.16, -0.26), (-0.14, 0.0, 1.52, -0.04, 0.0), (-0.50, 0.0, 1.36, -0.50, 0.0))
FLUT = np.array((0.80, 0.215, 1.655))


def stalk_of(s):
    return np.array([(0.66, 0.085 * s, 0.66), (0.74, 0.13 * s, 0.95), (0.74, 0.19 * s, 1.22), (0.80, 0.215 * s, 1.44)])


def drill_nest(textures=True):
    from beasts_kit import Clay, Facing, horn
    from shapes import limb, loft
    m = Facing("drill_nest", "beasts")
    b = m.bone
    b("base", (0, 0, 0))
    b("foot", (-0.10, 0, 0.26), "base")
    b("neck", (0.40, 0, 0.40), "foot")
    b("head", (0.64, 0, 0.58), "neck")
    b("stalk.L", (0.66, 0.085, 0.66), "head")
    b("stalkb.L", (0.74, 0.16, 1.08), "stalk.L")
    b("eye.L", (0.80, 0.215, 1.47), "stalkb.L")
    b("horn.L", (0.80, 0.07, 0.50), "head")
    b("shell", (-0.10, 0, 0.45), "foot")
    b("pipes", tuple(MID + (0, 0, 0.35)), "shell")
    b("tip", tuple(MID + (0.06, 0, 0.90)), "pipes")
    b("ends", (0.34, 0, 0.66), "neck")
    b("flut", tuple(FLUT), "eye.L")
    b("fl.L", tuple(FLUT + (0, 0.010, 0.02)), "flut")

    c = Clay(0.016)
    c.ball((-0.02, 0, 0.02), (0.84, 0.66, 0.17), k=0.05, bone="base", tag="s")
    for k, (x, y, s, h) in enumerate(((0.62, 0.42, 0.22, 0.19), (0.16, 0.66, 0.24, 0.20), (-0.36, 0.64, 0.22, 0.22), (-0.74, 0.36, 0.22, 0.20))):
        c.stone((x, y, h * 0.3), (s, s, h), 230 + k, k=0.02, bone="base", tag="s", sides=True)
    c.fire()
    m.add(both(c.part(620, [rock(10, 0.60)], off=0.004, regions=c.cuts).warp(low)))

    # the snail
    def slime(t):
        T = lambda k: tile(k, t.n)
        n = paint.noise(t.P, 0.13, 1, 5)
        a = mix(T("#6a5a44"), T("#948062"), step(-0.15, 0.15, t.N[:, 2] + 0.5 * (n - 0.5)))
        a = mix(a, T("#b5a27e"), step(0.55, 0.70, t.N[:, 2] + 0.3 * (n - 0.5)))
        a = mix(a, T("#52432f"), step(0.66, 0.70, n) * step(0.0, 0.2, t.N[:, 2]))
        a = mix(a, T("#c2b08a"), step(0.235, 0.215, t.P[:, 2]) * step(0.17, 0.19, t.P[:, 2]))
        return paint.plain(t, a, 0.6, 0.0, 0.0, edgy=0.2)

    def sole(u, v):
        x = -0.92 + 1.52 * v
        w = np.interp(v, (0, 0.15, 0.45, 0.8, 1), (0.02, 0.15, 0.31, 0.29, 0.17))
        h = np.interp(v, (0, 0.15, 0.45, 0.8, 1), (0.02, 0.07, 0.17, 0.19, 0.13))
        a = 2 * np.pi * u
        return np.stack([x, w * np.cos(a) * (1 + 0.05 * np.sin(x * 22)), 0.17 + np.maximum(h * np.sin(a), -0.02) + 0.06 * v ** 2], -1)
    m.add(loft(sole, (14, 10), (70, 110), slime).on("foot").set(ghost=True, soft=60))
    n_ = limb([(0.22, 0, 0.30), (0.42, 0, 0.38), (0.58, 0, 0.52), (0.72, 0, 0.60)], [0.26, 0.235, 0.215, 0.195], (12, 7), (50, 50), slime, up=(0, 1, 0))
    n_.bone = lambda P: (lambda k: {"neck": 1 - k, "head": k})(step(0.46, 0.62, P[:, 0]))
    m.add(n_.set(ghost=True))

    def mug(t):
        d = slime(t)
        q = t.P - np.array((0.73, 0, 0.58))
        smile = step(0.016, 0.009, np.abs(q[:, 2] + 0.050 - 1.6 * q[:, 1] ** 2)) * step(0.115, 0.10, np.abs(q[:, 1])) * (q[:, 0] > 0.05)
        d["col"] = mix(d["col"], tile("#33271f", t.n), smile).astype(np.float32)
        return d
    m.add(globe((0.205, 0.195, 0.165), (13, 9), (60, 44), mug).move(0.73, 0, 0.58).on("head").set(ghost=True, dens=1.5))
    for s in (1, -1):
        q = "L" if s > 0 else "R"
        p = limb(stalk_of(s), [0.070, 0.052, 0.044, 0.046], (8, 9), (26, 70), slime, up=(1, 0, 0))
        p.bone = (lambda q: lambda P: (lambda k: {f"stalk.{q}": 1 - k, f"stalkb.{q}": k})(step(0.98, 1.16, P[:, 2])))(q)
        m.add(p.set(ghost=True))
        at = np.array((0.80, 0.215 * s, 1.50))

        def eye(t, at=at):
            q = (t.P - at) / 0.145
            look = norm(np.array([[0.94, 0.0, 0.20]]))[0]
            d = np.linalg.norm(q - look * (q @ look)[:, None], axis=1) + 9 * (q @ look < 0)
            a = mix(tile("#d8ceb0", t.n), tile("#b5a888", t.n), step(0.1, -0.5, q[:, 2]))
            a = mix(a, tile("#5f7434", t.n), step(0.68, 0.61, d))
            a = mix(a, tile("#98ab4a", t.n), step(0.52, 0.45, d) * step(0.15, -0.15, q[:, 2]))
            a = mix(a, tile("#17110f", t.n), step(0.37, 0.30, d))
            a = mix(a, tile("#ffffff", t.n), step(0.19, 0.13, np.linalg.norm(q - norm(np.array([[0.80, -0.28, 0.52]]))[0], axis=1)))
            k = paint.plain(t, a, 0.3, 0.0, 0.0, edgy=0.0)
            k["emit"][:] = 0.10
            return k
        m.add(globe((0.145, 0.145, 0.145), (14, 10), (54, 40), eye).move(*at).on(f"eye.{q}").set(ghost=True, dens=2.0))
    m.add(both(limb([(0.84, 0.07, 0.50), (0.93, 0.10, 0.46), (0.97, 0.12, 0.42)], [0.036, 0.028, 0.024], (6, 4), (18, 24), slime).on("horn.L").set(ghost=True)))

    # the shell
    A = np.linspace(0, 3.0 * 2 * math.pi, 56)
    rr = np.exp(-0.11 * A)
    path = MID + np.stack([0.45 * rr * np.cos(A - 0.75), 0.0 * A, 0.45 * rr * np.sin(A - 0.75)], -1)

    def shell(t):
        s_ = t.q[:, 0]
        r = np.hypot(t.P[:, 0] - MID[0], t.P[:, 2] - MID[2])
        side = np.abs(t.P[:, 1])
        T = lambda k: tile(k, t.n)
        lines = np.abs(np.sin(s_ * 19 + 0.5 * np.sin(side * 15)))
        a = mix(T("#4a3226"), T("#7c5638"), step(0.25, 0.50, lines))
        band = step(0.10, 0.08, np.abs(side - 0.22)) * step(0.14, 0.20, r)
        a = mix(a, mix(T("#a88c60"), T("#c9b184"), step(0.3, 0.6, lines)), band)
        a = mix(a, T("#454a2a"), step(0.62, 0.66, paint.noise(t.P, 0.24, 2, 12)) * step(0.45, 0.60, t.N[:, 2]))
        return paint.plain(t, a, 0.75, 0.0, 0.0, edgy=0.7)
    m.add(limb(path, np.stack([0.158 * rr, 0.40 * rr ** 0.9], -1), (12, 46), (48, 280), shell, up=(0, 1, 0), bump=lambda u, v: 0.010 * np.abs(np.sin(v * 60))).on("shell").set(ghost=True, dens=1.1))

    # those who live in it, or what one sees of them
    def cane(t):
        k = t.q[:, 0]
        a = mix(tile("#4e3e2c", t.n), tile("#86704e", t.n), step(-0.2, 0.3, t.N[:, 0] + 0.3))
        a = mix(a, tile("#4a3622", t.n), step(0.020, 0.012, np.abs((k / 0.17) % 1 - 0.5) * 0.17))
        return paint.plain(t, a, 0.9, 0.0, 0.0, edgy=0.6)
    hole = lambda t: paint.plain(t, tile("#140e0c", t.n), 0.9, 0.0, 0.0, edgy=0.0)
    for i, (x, y, z, dx, dy) in enumerate(PIPES):
        d = norm(np.array([[dx, dy, 1.0]]))[0]
        p = np.array((x + 0.04, y, z - 0.43))
        l = 0.52 + 0.05 * (i % 3)
        r = 0.082 if i != 4 else 0.096
        m.add(limb([p, p + d * l * 0.5, p + d * l], [r, r * 0.92, r * 0.95], (9, 4), (30, 50), cane, up=(1, 0, 0)).on("pipes").set(dens=1.1))
        m.add(limb(ring_of(p + d * (l - 0.005), r * 0.98, 11, out=tuple(d)), [0.018] * 11, (4, 10), (12, 44), cane, up=tuple(d)).on("pipes"), _lid(p + d * (l + 0.004), d, r * 0.86, hole))
        q = p + d * (l * 0.66)
        if i % 2:
            continue
        m.add(limb([q - d * 0.045, q, q + d * 0.045], [r * 1.12, r * 1.24, r * 1.12], (9, 3), (30, 20), dyed(), up=(1, 0, 0)).on("pipes").set(ghost=True))

    # a saddle-cloth over the shell, under the pipes
    def crest(a):
        """How far the shell reaches there; a from straight up toward the head."""
        return 0.608 * np.exp(-0.11 * (np.pi / 2 - a + 0.75))

    def cloth(u, v):
        a = (v - 0.5) * 2 * 0.72 + 0.16
        y = (u - 0.5) * 2 * 0.27
        tooth = 0.03 * np.sin(v * 50) * step(0.85, 1.0, np.abs(u - 0.5) * 2)
        r = crest(a) + 0.030 - 0.62 * y ** 2
        return MID + np.stack([np.sin(a) * r, y + tooth, np.cos(a) * r], -1)

    def striped(t):
        d = dyed()(t)
        k = step(0.168, 0.178, np.abs(t.P[:, 1])) * step(0.232, 0.222, np.abs(t.P[:, 1])) * (t.q[:, 2] > -0.5)
        d["col"] = mix(d["col"], tile("#c4b086", t.n), k).astype(np.float32)
        d["team"] = (1 - k).astype(np.float32)
        return d
    m.add(sheet(cloth, (7, 10), (70, 110), 0.016, striped).on("shell").set(ghost=True))

    # the scarf
    m.add(limb(ring_of((0.40, 0, 0.425), 0.262, 17, out=(0.72, 0, 0.55)), [0.045] * 17, (6, 16), (18, 90), dyed(), up=(0.72, 0, 0.55)).on("neck").set(ghost=True))

    def end(u, v):
        w = 0.045 + 0.03 * v
        cut = 0.05 * np.abs((u - 0.5) * 2) * step(0.8, 1, v)
        return np.stack([0.42 + (u - 0.5) * 2 * w, -0.27 - 0.05 * np.sin(v * 2.4), 0.47 - 0.34 * v - cut], -1)
    m.add(sheet(end, (2, 5), (18, 40), 0.012, dyed()).on("ends").set(ghost=True))

    # the visitor
    m.add(limb([FLUT + (0.045, 0, 0.012), FLUT + (0, 0, 0.010), FLUT + (-0.05, 0, 0.012)], [0.010, 0.014, 0.008], (5, 4), (14, 20), lambda t: paint.plain(t, tile("#2a2022", t.n), 0.6, 0.0, 0.0, edgy=0.0)).on("flut"))

    def wing(u, v):
        w = np.where(u < 0.5, 1.0, 0.8)
        a = (u - 0.5) * 2 * 1.15
        r = 0.150 * v * (0.80 + 0.30 * np.abs(np.sin(a * 1.7 + 0.25))) * w
        return FLUT + np.stack([-np.sin(a) * r, 0.008 + np.cos(a) * r, 0.016 + 0.03 * v], -1)

    def scales(t):
        q = t.P - FLUT
        r = np.hypot(q[:, 0], q[:, 1])
        a = mix(tile("#e0a050", t.n), tile("#c46a2c", t.n), step(0.07, 0.10, r))
        a = mix(a, tile("#33201c", t.n), step(0.118, 0.126, r))
        return paint.plain(t, a, 0.8, 0.0, 0.0, edgy=0.0)
    m.add(both(sheet(wing, (7, 3), (40, 24), 0.006, scales).on("fl.L").set(ghost=True, dens=1.6)))
    drill_nest_moves.clips(m)
    m.build(textures)
    return m


def _lid(at, d, r, skin):
    """What is dark inside a pipe."""
    s = norm(np.cross(d, (1, 0, 0))[None])[0]
    u_ = np.cross(d, s)
    return sheet(lambda u, v: at + (s * (np.cos(2 * np.pi * u) * v)[..., None] + u_ * (np.sin(2 * np.pi * u) * v)[..., None]) * r, (9, 2), (30, 10), 0.006, skin).on("pipes")
