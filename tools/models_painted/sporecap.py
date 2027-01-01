"""The Sporecap: a beetle that died a while ago, and the mushroom that walks it. The eyes are milk; what sees are the stalks out of its
nape. The cap sits like a hat, and like a hat it has a band: that is its owner's."""
import math

import sporecap_moves
from beasts_brush import furrows, tile
from beasts_flies import both, globe, sheet, spline
from brush import *
from model import Model

EYE = np.array((0.560, 0.120, 0.345))
CX = -0.17      # the cap's middle
CAP = np.array([(0.02, 0.705), (0.20, 0.705), (0.38, 0.690), (0.495, 0.650), (0.535, 0.668), (0.505, 0.725), (0.410, 0.800), (0.318, 0.862), (0.285, 0.960), (0.235, 1.085), (0.165, 1.200), (0.085, 1.290), (0.004, 1.325)])
LEGS = (((0.300, 0.150, 0.270), (0.480, 0.420, 0.400), (0.610, 0.520, 0.0)), ((0.080, 0.180, 0.260), (0.080, 0.500, 0.410), (0.060, 0.640, 0.0)), ((-0.160, 0.180, 0.260), (-0.360, 0.470, 0.400), (-0.500, 0.580, 0.0)))


def fold(P):
    return P * np.where(P[:, 1:2] < 0, (1, -1, 1), (1, 1, 1))


def lean(z):
    return 1.35 * np.clip(z - 0.92, 0, 1) ** 2.0


def crown(a, r, z):
    """A point of the cap: crooked at the brim, and its top leans back."""
    k = np.clip((r - 0.30) / 0.22, 0, 1)
    torn = sum(d * np.exp(-((((a - c + np.pi) % (2 * np.pi)) - np.pi) / w) ** 2) for c, w, d in ((0.75, 0.10, 0.20), (2.35, 0.08, 0.15), (-1.15, 0.13, 0.24), (-2.5, 0.07, 0.13)))
    r = r * (1 + k * (0.050 * np.sin(3 * a + 0.6) + 0.035 * np.sin(5 * a + 2)) - k ** 2 * torn)
    z = z + k * (0.030 * np.sin(3 * a + 1.4) + 0.020 * np.sin(7 * a))
    return np.stack([CX + r * np.cos(a) - lean(z), r * np.sin(a) + 0.25 * lean(z), z], -1)


def body():
    from beasts_kit import Clay
    c = Clay(0.0075)
    f = (-1, 0, 0)
    c.tube([(0.36, 0, 0.300), (0.12, 0, 0.320), (-0.10, 0, 0.315)], [(0.165, 0.120), (0.225, 0.150), (0.200, 0.140)], k=0.03, bone="body", flow=f, tag="trunk")
    c.tube([(-0.12, 0, 0.315), (-0.38, 0, 0.310), (-0.66, 0, 0.290), (-0.86, 0, 0.255)], [(0.200, 0.140), (0.255, 0.170), (0.205, 0.135), (0.060, 0.050)], k=0.025, bone="belly", flow=f, tag="trunk")
    h = dict(bone="head", tag="head", flow=f)
    c.tube([(0.36, 0, 0.300), (0.50, 0, 0.315), (0.64, 0, 0.255)], [(0.130, 0.100), (0.150, 0.105), (0.095, 0.060)], k=0.025, **h)
    c.ball(EYE, (0.058, 0.040, 0.056), k=0.010, bone="head", sides=True, cut=True)
    return c.fire()


T_ = ("#3c2b3c", "#644a60", "#927589", "#cbbfa8")      # the cap: shade, flesh, light, warts


def hat():
    """The cap, its band, the two ends of it, the knot."""
    from shapes import loft
    def under(P):
        r = np.hypot(P[:, 0] - CX, P[:, 1])
        return step(0.02, -0.02, P[:, 2] - np.interp(r, (0.0, 0.38, 0.50, 0.56), (0.74, 0.725, 0.672, 0.668)))
    rnd = np.random.default_rng(4)
    WARTS = []
    for rr, n, size in ((0.435, 8, 0.052), (0.375, 4, 0.028), (0.262, 5, 0.046), (0.190, 4, 0.030), (0.100, 2, 0.036)):
        for q in np.linspace(0, 2 * np.pi, n, endpoint=False) + rr * 9:
            zz = np.interp(rr, CAP[4:, 0][::-1], CAP[4:, 1][::-1])
            WARTS.append((*crown(np.array(q + 0.5 * rnd.uniform(-1, 1) / max(n / 6, 1)), np.array(rr), np.array(zz)), size * rnd.uniform(0.8, 1.2)))

    def flesh(t):
        P = t.P
        x, y = P[:, 0] + lean(P[:, 2]) - CX, P[:, 1] - 0.25 * lean(P[:, 2])
        ang, r = np.arctan2(y, x), np.hypot(x, y)
        u = under(P)
        T = lambda col: tile(col, t.n)
        k = 0.02 * np.sin(ang * 9) + 0.012 * np.sin(ang * 23)
        a = mix(T(T_[1]), T(T_[0]), step(0.335, 0.315, r + k) * step(1.13, 1.06, P[:, 2] + k))
        a = mix(a, T(T_[2]), step(0.470, 0.490, r + k))
        a = mix(a, T(T_[2]), step(1.23, 1.26, P[:, 2] + k))
        streak = step(0.75, 0.95, np.sin(ang * 17 + 3 * np.sin(r * 14)))
        a = a * (1 - 0.10 * streak)[:, None]
        for wx, wy, wz, size in WARTS:
            e = np.linalg.norm(P - (wx, wy, wz), axis=1) / (size * (1 + 0.14 * np.sin(ang * 31 + wx * 40)))
            a = mix(a, T(T_[0]), step(1.34, 1.14, e) * 0.6)
            a = mix(a, T(T_[3]), step(1.05, 0.95, e))
        gill = np.abs(np.sin(ang * 30))
        g = mix(T("#5d4a52"), T("#b9a79a"), step(0.35, 0.6, gill))
        a = mix(a, g, u)
        return paint.plain(t, a, 0.9, 0.0, 0.0, edgy=0.35)

    def whole(u, v):
        s = v * (len(CAP) - 1)
        p = spline(np.column_stack([CAP, np.zeros(len(CAP))]), v)
        return crown(2 * np.pi * u, np.maximum(p[..., 0], 0.003), p[..., 1])
    parts = [loft(whole, (22, 14), (170, 140), flesh).set(soft=70, dens=1.5, ghost=True)]

    # its band
    def dyed(t):
        s = t.q[:, 0]
        d = paint.plain(t, tile((0.46, 0.45, 0.47), t.n) * (1.0 + 0.12 * np.sin(s * 40 + t.q[:, 1] * 60))[:, None], 0.95, 0.0, 0.0, edgy=0.4)
        d["team"][:] = 1.0
        return d

    def ribbon(u, v):
        a = math.pi + 2 * np.pi * u
        z = 0.885 + 0.092 * v + 0.010 * np.sin(2 * a)
        r = np.interp(z, (0.85, 0.885, 0.960, 1.03), (0.350, 0.326, 0.299, 0.270)) + 0.014 * np.sin(np.pi * v)
        return crown(a, r, z)
    parts.append(sheet(ribbon, (18, 2), (170, 16), 0.018, dyed).set(ghost=True))

    def tail(side, long):
        def fn(u, v):
            w = 0.034 + 0.030 * v
            r = 0.335 + long * v
            z = np.interp(r, CAP[4:8, 0][::-1], CAP[4:8, 1][::-1]) + 0.034 + 0.040 * (1 - v) ** 3 - 0.9 * np.clip(r - 0.520, 0, 1) ** 1.1 + 0.014 * np.sin(v * 8 + side)
            a = math.pi - side * (0.14 + 0.34 * v)
            p = np.stack([CX + r * np.cos(a), r * np.sin(a), z], -1)
            cut = 0.035 * np.abs((u - 0.5) * 2) * step(0.82, 1.0, v)
            return p + np.array((0, 1.0, 0)) * ((u - 0.5) * 2 * w)[..., None] - np.array((1, 0, 0)) * cut[..., None]
        return sheet(fn, (3, 7), (24, 60), 0.010, dyed).set(ghost=True)
    parts += [tail(1, 0.36), tail(-1, 0.27)]
    return parts + [globe((0.040, 0.062, 0.052), (8, 6), (24, 18), dyed).move(CX - 0.336, 0, 0.930).set(ghost=True)]


def sporecap(textures=True):
    from beasts_kit import horn
    from shapes import limb, loft
    m = Model("sporecap", "beasts")
    b = m.bone
    b("body", (0.05, 0, 0.30))
    b("belly", (-0.14, 0, 0.300), "body")
    b("head", (0.36, 0, 0.300), "body")
    b("jaw.L", (0.620, 0.060, 0.240), "head")
    b("stalk", (0.440, 0, 0.395), "head")
    b("stalk2", (0.640, 0, 0.640), "stalk")
    b("tip", (0.860, 0, 0.700), "stalk2")
    b("horn.L", (0.450, 0.070, 0.385), "head")
    b("stem", (CX, 0, 0.400), "body")
    b("cap", (CX, 0, 0.700), "stem")
    b("tails", (CX - 0.34, 0, 0.890), "cap")
    b("bud", (-0.690, 0, 0.400), "belly")
    b("buds.L", (-0.560, 0.180, 0.385), "belly")
    for i, (h, k, a) in enumerate(LEGS):
        b(f"hip{i}.L", h, "body")
        b(f"knee{i}.L", k, f"hip{i}.L")
        b(f"foot{i}.L", a, f"knee{i}.L")
    c = body()
    line = furrows(c, 0.010)

    def chitin(t):
        x, y, z = fold(t.P).T
        T = lambda col: tile(col, t.n)
        ring = np.abs((((x + 0.10 * y * y * 4) / 0.145) % 1) - 0.5) * 2
        back = step(-0.14, -0.16, x)
        a = mix(T("#2b2726"), T("#4c4340"), step(0.24, 0.33, z + 0.012 * np.sin(x * 30)))
        a = mix(a, T("#171416"), back * step(0.30, 0.16, ring))
        a = mix(a, T("#7d6c5c"), back * step(0.70, 0.84, ring) * step(0.28, 0.32, z))
        # where the threads come through
        w = np.abs(np.sin(x * 21 + 2.6 * np.sin(y * 19 + 1)) * np.sin(y * 23 + 2.2 * np.sin(x * 17)))
        root = step(0.34, 0.10, np.hypot(x - CX, y)) * 0.20 + step(0.22, 0.10, np.hypot(x + 0.66, y)) * 0.12
        a = mix(a, T("#c4b8a4"), step(0.030 + root, 0.012 + root, w) * step(0.27, 0.31, z))
        H = step(0.37, 0.39, x)
        a = mix(a, T("#6f6256"), H * step(0.30, 0.33, z))
        a = mix(a, T("#c4b8a4"), H * step(0.050, 0.030, np.abs(y) + 0.02 * np.sin(x * 60)) * step(0.30, 0.32, z))
        a = a * (1 - 0.35 * line(t.P))[:, None]
        return paint.plain(t, a, 0.8, 0.0, 0.0, edgy=0.8)
    m.add(both(c.part(860, [chitin], off=0.003, regions=c.cuts)))

    def eye(t):
        q = norm(fold(t.P) - EYE)
        up = q @ norm(np.array([[0.4, 0.5, 0.76]]))[0]
        a = mix(tile("#8c8578", t.n), tile("#cfc8b4", t.n), step(-0.1, 0.3, up))
        a = mix(a, tile("#6a6a66", t.n), step(0.22, 0.12, np.abs(np.arccos(np.clip(q @ norm(np.array([[0.75, 0.62, 0.1]]))[0], -1, 1)) - 0.35)) * 0.5)
        return paint.plain(t, a, 0.4, 0.0, 0.0, edgy=0.0)
    m.add(both(globe((0.058, 0.040, 0.056), (9, 6), (36, 24), eye).move(*EYE).on("head").set(dens=1.6, ghost=True)))

    def ivory(long, root="#3a302c"):
        def s(t):
            k = t.q[:, 0] / long
            return paint.plain(t, mix(mix(tile(root, t.n), tile("#96846a", t.n), step(0.06, 0.16, k)), tile("#d2c6ac", t.n), step(0.5, 0.6, k)), 0.8, 0.0, 0.0, edgy=0.6)
        return s
    m.add(both(horn([(0.600, 0.070, 0.245), (0.720, 0.110, 0.205), (0.765, 0.030, 0.165)], 0.034, ivory(0.18), (6, 4), (20, 22)).on("jaw.L")))

    # the stem, with a skirt where the veil tore
    def pale(t):
        fib = np.sin(np.arctan2(t.P[:, 1], t.P[:, 0] - CX) * 14 + t.P[:, 2] * 9)
        a = mix(tile("#93887a", t.n), tile("#bdb29e", t.n), step(-0.3, 0.3, fib))
        a = mix(a, tile("#6c5c60", t.n), step(0.44, 0.39, t.P[:, 2]))
        return paint.plain(t, a, 0.95, 0.0, 0.0, edgy=0.3)
    m.add(limb([(CX + 0.02, 0, 0.365), (CX + 0.01, 0, 0.480), (CX, 0, 0.620), (CX, 0, 0.730)], [0.185, 0.125, 0.105, 0.150], (9, 6), (48, 40), pale, up=(1, 0, 0)).on("stem").set(ghost=True))

    top = hat()
    for q in top:
        m.add(q.on("cap"))
    for q in top[2:4]:
        q.on("tails")

    # what does the thinking: one long stalk and two short ones, each with a bead of light
    def stalk(t):
        s = t.q[:, 0]
        a = mix(tile("#8d7a80", t.n), tile("#c9bba8", t.n), step(0.05, 0.30, s))
        a = a * (1 - 0.20 * step(0.7, 0.9, np.abs(np.sin(s * 55))))[:, None]
        return paint.plain(t, a, 0.9, 0.0, 0.0, edgy=0.3)

    def bead(t):
        up = np.clip(t.N @ norm(np.array([[0.4, 0.0, 0.9]]))[0], -1, 1)
        a = mix(tile("#a8a850", t.n), tile("#e6e69a", t.n), step(-0.3, 0.3, up))
        a = mix(a, tile("#fffbe0", t.n), step(0.70, 0.80, up))
        d = paint.plain(t, a, 0.5, 0.0, 0.0, edgy=0.0)
        d["emit"] = (0.55 + 0.45 * step(0.6, 0.8, up)).astype(np.float32)
        return d
    long_ = np.array([(0.430, 0, 0.380), (0.520, 0, 0.560), (0.660, 0, 0.670), (0.850, 0, 0.690)])
    part = limb(long_, [0.040, 0.030, 0.026, 0.024], (7, 9), (24, 60), stalk, up=(0, 1, 0))
    part.bone = lambda P: (lambda k: {"stalk": 1 - k, "stalk2": k})(step(0.56, 0.70, P[:, 0]))
    m.add(part.set(ghost=True), globe((0.062, 0.056, 0.056), (12, 8), (30, 22), bead).move(0.870, 0, 0.696).on("stalk2").set(ghost=True))
    m.add(both(limb([(0.445, 0.065, 0.380), (0.520, 0.135, 0.490), (0.630, 0.215, 0.530)], [0.028, 0.021, 0.017], (6, 6), (20, 40), stalk).on("horn.L").set(ghost=True),
               globe((0.038, 0.036, 0.036), (9, 6), (24, 16), bead).move(0.645, 0.226, 0.534).on("horn.L").set(ghost=True)))

    # its young, waiting on the rump
    def small(at, r, h, lean, bone, seed):
        at = np.array(at, float)
        out = np.array(lean, float)
        top = at + np.array((0, 0, h)) + out * h
        prof = np.array([(0.02, -0.10), (0.80, -0.16), (1.02, 0.02), (0.86, 0.34), (0.50, 0.60), (0.005, 0.70)]) * r

        def fn(u, v):
            p = spline(np.column_stack([prof, np.zeros(len(prof))]), v)
            a = 2 * np.pi * u
            q = np.maximum(p[..., 0], 0.002)
            return top + np.stack([q * np.cos(a) + out[0] * p[..., 1], q * np.sin(a) + out[1] * p[..., 1], p[..., 1]], -1)

        def skin(t):
            q = (t.P - top) / r
            a = mix(tile(T_[0], t.n), tile(T_[1], t.n), step(0.0, 0.12, q[:, 2]))
            a = mix(a, tile(T_[2], t.n), step(0.52, 0.58, q[:, 2]))
            an = np.arctan2(q[:, 1], q[:, 0])
            dot = np.hypot(((an * 5 / (2 * np.pi) + seed * 0.3) % 1 - 0.5) * 1.5, (q[:, 2] - 0.30) * 2.4)
            a = mix(a, tile(T_[3], t.n), step(0.34, 0.28, dot))
            a = mix(a, tile("#b9a79a", t.n), step(-0.02, -0.06, q[:, 2]))
            return paint.plain(t, a, 0.9, 0.0, 0.0, edgy=0.3)
        return [limb([at - (0, 0, 0.03), (at + top) / 2, top], [r * 0.46, r * 0.36, r * 0.34], (6, 4), (20, 16), pale_small, up=(1, 0, 0)).on(bone).set(ghost=True), loft(fn, (10, 6), (50, 40), skin).on(bone).set(ghost=True, soft=70)]
    pale_small = lambda t: paint.plain(t, tile("#b3a794", t.n), 0.9, 0.0, 0.0, edgy=0.3)
    m.add(*small((-0.770, 0, 0.375), 0.130, 0.120, (-0.35, 0, 0), "bud", 0))
    m.add(both(*small((-0.650, 0.190, 0.355), 0.085, 0.085, (-0.2, 0.45, 0), "buds.L", 1)))

    def shank(t):
        s = t.q[:, 0]
        a = mix(tile("#37302e", t.n), tile("#63574d", t.n), step(0.0, 0.5, t.N[:, 2]))
        a = mix(a, tile("#b0a28c", t.n), step(0.045, 0.030, s))
        return paint.plain(t, a, 0.85, 0.0, 0.0, edgy=0.6)
    for i, (h, k, a) in enumerate(LEGS):
        h, k, a = np.array(h), np.array(k), np.array(a)
        m.add(both(limb([h, h * 0.5 + k * 0.5 + (0, 0, 0.035), k], [0.060, 0.056, 0.036], (6, 5), (22, 28), shank).on(f"hip{i}.L"),
                   limb([k + (0, 0, 0.008), k * 0.5 + a * 0.5 + (0, 0.018, 0.01), a + (0, 0, 0.030)], [0.040, 0.034, 0.016], (6, 5), (22, 36), shank).on(f"knee{i}.L"),
                   horn([a + (0, 0, 0.040), a + (0.02, 0.012, 0.012), a + (0.070, 0.016, -0.018)], 0.019, ivory(0.09), (4, 3), (12, 12)).on(f"foot{i}.L")))
    sporecap_moves.clips(m)
    m.build(textures)
    return m
