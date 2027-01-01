"""The Gardener, commander of the Plants, for the screens, not for the field: a bust to the hips. A tall, calm woman of seventy; she
looks at one as at a seed. Dark skin, white braids with living ivy in them, a robe of layered leaves whose tips turn to the
owner's colour, a sash with seed bags, a wide hat of woven reeds with a sun of beaten brass. In one palm a seedling that shines,
in the other hand her shears. The dormouse of the Bower sleeps on the brim. Words: data/commanders.json."""
import importlib.util
import os

from brush import *
from model import Model
from plants_brush import *
from people_kit import even
from plants_kit import V, chain, follow
from shapes import loft

SKIN, SKIN_DARK, SKIN_LIT, ROSE = "#5a3f33", "#35241f", "#8a6651", "#6e4239"
HAIR, HAIR_DARK, HAIR_LIT = "#97928a", "#4a4442", "#d6d2c6"
MOSS, MOSS_DARK, MOSS_LIT = "#465f38", "#22362a", "#7b9456"
GREENS = ((MOSS, MOSS_DARK, MOSS_LIT), ("#55643a", "#2a3a28", "#8b995c"), ("#3b5a41", "#1d3330", "#6f9163"))
IVY, IVY_DARK, IVY_LIT = "#3f6a42", "#1f3b2e", "#a5bd84"
ROBE, ROBE_DARK, ROBE_LIT = "#3f4a36", "#222b25", "#5f6c4c"
REED, REED_DARK, REED_LIT = "#8d7c58", "#4f4233", "#bfae80"
BRASS, BRASS_DARK, BRASS_LIT = "#85602f", "#452f20", "#c79c55"
LINEN, LINEN_DARK, LINEN_LIT = "#a3957a", "#645a4b", "#d2c8ac"
H = V(0.10, 0, 2.05)          # between the eyes
EYE = V(0.134, 0.092, 0.012)
BALL = 0.066
SHOULDER = V(-0.03, 0.43, 1.42)
ELBOW_L, WRIST_L = V(0.14, 0.70, 0.98), V(0.54, 0.54, 1.16)
ELBOW_R, WRIST_R = V(-0.02, -0.74, 0.84), V(0.28, -0.74, 0.98)
GRIP, UNDER = V(1, 0, 0), V(0, 1, 0)        # her right hand: where its fingers go, and out of the palm
BAR = WRIST_R + GRIP * 0.150 + UNDER * 0.052        # where it holds the shears


def mirror(v):
    return V(v[0], -v[1], v[2])


def flesh(c):
    """Dark skin in three tones, warm where it is thin, with the lines of a calm life."""
    p = c.P - H
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    ay = np.abs(y)
    n = hand(c.P, 0.14, 3)
    a = mix(tile(c, SKIN_DARK), tile(c, SKIN), step(-0.60, -0.15, c.N[:, 2] + 0.4 * n + 0.42))
    a = mix(a, tile(c, SKIN_LIT), step(0.30, 0.52, c.N[:, 2] + 0.25 * n + 0.22 * c.N[:, 0]) * 0.85)
    bone_ = step(1.0, 0.35, np.sqrt(((x - 0.13) / 0.09) ** 2 + ((ay - 0.135) / 0.062) ** 2 + ((z + 0.055) / 0.040) ** 2))
    a = mix(a, tile(c, "#9a735b"), bone_ * 0.65)
    warm = step(1.0, 0.4, np.sqrt(((x - 0.235) / 0.07) ** 2 + (y / 0.060) ** 2 + ((z + 0.080) / 0.045) ** 2))
    a = mix(a, tile(c, "#865645"), warm * 0.5)
    socket = step(1.0, 0.55, np.sqrt(((x - 0.14) / 0.10) ** 2 + ((ay - 0.092) / 0.085) ** 2 + ((z - 0.014) / 0.066) ** 2))
    a = mix(a, tile(c, SKIN_DARK), socket * 0.40)
    mouth = -0.1935 + 0.11 * y + 0.62 * ay ** 2 / 0.066          # its corners go up, his left one more
    up = z - mouth
    full = np.sqrt(np.clip(1 - (ay / 0.052) ** 2, 0, 1)) * step(0.13, 0.15, x)
    upper = step(0.0, 0.003, up) * step(0.016, 0.012, up / np.maximum(full, 0.05) + 0.004 * step(0.010, 0.0, ay)) * step(0.0, 0.1, full)
    lower = step(0.0, -0.003, up) * step(-0.021, -0.017, up / np.maximum(full, 0.05)) * step(0.0, 0.1, full)
    a = mix(a, tile(c, "#4a2a28"), upper * 0.85)
    a = mix(a, mix(tile(c, "#5e3531"), tile(c, "#7b4a42"), step(-0.005, -0.009, up) * step(0.032, 0.022, ay)), lower * 0.85)
    parting = step(0.0050, 0.0024, np.abs(up)) * step(0.076, 0.066, ay) * step(0.10, 0.13, x)
    a = mix(a, tile(c, "#1f1315"), parting * 0.85)
    lines = parting
    front = step(0.05, 0.10, x)
    for k in range(2):          # the forehead
        lines = np.maximum(lines, 0.55 * step(0.0060, 0.0030, np.abs(z - 0.150 - 0.036 * k + 0.5 * y * y)) * step(0.120, 0.095, ay) * front)
    for k in range(2):          # beside the eyes
        r, t = np.hypot(ay - 0.142, z - 0.006), np.arctan2(z - 0.006, ay - 0.142)
        lines = np.maximum(lines, 0.8 * step(0.085, 0.040, np.abs(t - (0.16 - 0.42 * k)) * np.clip(r / 0.05, 0.6, 2)) * step(0.022, 0.030, r) * step(0.085, 0.060, r) * step(0.0, 0.04, x))
    lines = np.maximum(lines, 0.7 * step(0.0080, 0.0035, np.abs(ay - 0.064 - 0.42 * np.clip(-0.085 - z, 0, 1))) * step(-0.080, -0.100, z) * step(-0.195, -0.170, z) * front)
    a = mix(a, tile(c, "#1f1315"), np.clip(lines, 0, 1) * 0.48)
    d = plain(c, a, 0.7, 0.0, 0.0, edge="#8f6d5a", edgy=0.05)
    d["h"] = (-0.005 * lines).astype(np.float32)
    return d


def planes(part, laps=260):
    """Cheeks, brow and jaw as clean planes: the light has three hard tones, and every dent there would be a blot."""
    from scipy.sparse import coo_matrix, diags
    g = part.hi
    F = np.array(g.f)
    a, b = np.r_[F[:, 0], F[:, 1], F[:, 2]], np.r_[F[:, 1], F[:, 2], F[:, 0]]
    A = coo_matrix((np.ones(len(a) * 2), (np.r_[a, b], np.r_[b, a])), (len(g.v), len(g.v))).tocsr()
    A.data[:] = 1
    W = diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A
    p = g.v - H
    y, z = np.abs(p[:, 1]), p[:, 2]
    keep = lambda y0, z0, ry, rz: step(1.0, 1.35, np.sqrt(((y - y0) / ry) ** 2 + ((z - z0) / rz) ** 2))
    k = keep(0.092, 0.016, 0.070, 0.046) * keep(0, -0.050, 0.040, 0.085) * keep(0, -0.190, 0.062, 0.030) * step(-0.36, -0.28, z) * 0.9
    for _ in range(laps):
        g.v = g.v + k[:, None] * (W @ g.v - g.v) * 0.8
    return part


def head():
    L = lambda path, r: Limb([H + V(*p) for p in path], r, 0.0, 0, 0.05)
    l = [L([(-0.11, 0, 0.11), (-0.03, 0, 0.125)], [0.222, 0.212]), L([(0.02, 0, 0.02), (0.055, 0, -0.13)], [0.178, 0.132]), L([(0.060, 0, -0.17), (0.130, 0, -0.272)], [0.096, 0.046]),
         L([(0.178, 0, 0.070), (0.214, 0, -0.010), (0.243, 0, -0.074)], [0.024, 0.029, 0.041]), L([(-0.07, 0, -0.12), (-0.11, 0, -0.34), (-0.13, 0, -0.62)], [0.140, 0.112, 0.130]),
         L([(0.168, -0.046, -0.210), (0.198, 0, -0.212), (0.168, 0.046, -0.199)], [0.013, 0.025, 0.013])]
    for q in (1, -1):
        l.append(L([(0.112, q * 0.118, -0.050), (0.030, q * 0.172, -0.020)], [0.062, 0.046]))          # cheekbones, high
        l.append(L([(0.116, q * 0.098, -0.075), (0.102, q * 0.080, -0.165)], [0.055, 0.050]))         # and what is under them, full
        l.append(L([(0.062, q * 0.072, -0.215), (-0.040, q * 0.122, -0.125)], [0.050, 0.058]))         # jaw
        l.append(L([(0.186, q * 0.022, 0.078), (0.168, q * 0.100, 0.098), (0.088, q * 0.176, 0.054)], [0.028, 0.034, 0.024]))
        l.append(L([(0.206, q * 0.032, -0.080), (0.196, q * 0.046, -0.090)], [0.027, 0.021]))
        l.append(L([(0.182, q * 0.038, -0.030), (0.190, q * 0.092, -0.050), (0.138, q * 0.155, -0.020)], [0.010, 0.014, 0.010]))
        l.append(L([(0.164, q * 0.050, -0.188 + 0.0055 * q), (0.200, q * 0.016, -0.172 + 0.0018 * q), (0.197, 0, -0.178)], [0.009, 0.0185, 0.015]))

    def cut(x):
        """Hollows for the eyes, flat below: their rim must lie behind the lid, or the cheek takes its light."""
        p = x - H
        z = p[:, 2] - EYE[2]
        return BALL * 1.05 - np.sqrt((p[:, 0] - EYE[0]) ** 2 + (np.abs(p[:, 1]) - EYE[1]) ** 2 + np.where(z < 0, z / 0.70, z) ** 2)
    out = [grown(l, 8200, 0.018, 0.0054, flesh, cut=cut).on(follow({"head": ((0.05, 0, 2.3), (0.02, 0, 1.80), 0.15), "chest": ((-0.02, 0, 1.52), (-0.02, 0, 1.40), 0.02)}, 0.06)).set(name="face", dens=2.6, reach=0.03)]
    planes(even(out[0], 20))
    for q, s in ((1, "L"), (-1, "R")):
        m = H + EYE * (1, q, 1)
        ahead = norm(V(1, -0.02 * q, -0.02))

        def eye(c, m=m, ahead=ahead):
            k = norm(c.P - m)
            d = np.degrees(np.arccos(np.clip(k @ ahead, -1, 1)))
            a = mix(tile(c, "#85786a"), tile(c, "#d8cdb8"), step(0.35, 0.05, k[:, 2] + 0.15))
            a = mix(a, tile(c, "#1e1412"), step(33, 30, d))
            a = mix(a, mix(tile(c, "#5d3a18"), tile(c, "#c08a34"), step(0.15, -0.25, k[:, 2] - ahead[2])), step(29, 27, d))
            a = mix(a, tile(c, "#100b0b"), step(14.5, 12.5, d))
            shine = np.degrees(np.arccos(np.clip(k @ norm(ahead + V(0, -0.22, 0.24)), -1, 1)))
            a = mix(a, tile(c, "#fffaf0"), step(7.5, 5.5, shine))
            o = plain(c, a, 0.2, edgy=0.0)
            o["emit"] = (0.25 * step(29, 27, d) * step(13, 15, d) + 0.9 * step(7.5, 5.5, shine)).astype(np.float32)
            return o
        out.append(ball(BALL, 20, 96, eye).move(*m).on(f"eye.{s}").set(name="eye", dens=4.0, alone=True))

        def lid(u, v, m=m):
            """Part of a shell over the eye."""
            a = (u - 0.5) * 3.42
            b = 0.14 + 1.50 * v
            r = BALL * 1.10 + 0.003 * np.sin(v * math.pi)
            return m + np.stack([np.cos(a) * np.sin(b), np.sin(a) * np.sin(b), np.cos(b) + 0 * a], -1) * np.asarray(r)[..., None]

        def lash(c):
            d = flesh(c)
            edge = step(0.0125, 0.008, np.abs(c.q[:, 1] - c.q[:, 1].max()))
            d["col"] = mix(d["col"], tile(c, "#140d0e"), edge)
            return d
        out.append(sheet(lid, (13, 6), (70, 40), 0.009, lash).on(f"lid.{s}").set(name="lid", dens=2.4, ghost=True))

        def under(u, v, m=m):
            """The lower one, which does not move."""
            a = (0.5 - u) * 3.42
            b = math.pi - 0.30 - (0.84 + 0.05 * np.cos(a * 1.6)) * v
            r = BALL * (1.125 - 0.24 * (1 - v) ** 1.5) + 0.002 * np.sin(v * math.pi)        # its foot runs into the cheek
            return m + np.stack([np.cos(a) * np.sin(b), np.sin(a) * np.sin(b), np.cos(b) + 0 * a], -1) * np.asarray(r)[..., None]
        out.append(sheet(under, (13, 6), (70, 40), 0.009, flesh).on("head").set(name="lower lid", dens=2.4))
        e = H + V(-0.065, q * 0.188, -0.020)
        p = [e + (0.01, 0, -0.065), e + (-0.01, q * 0.018, -0.02), e + (-0.030, q * 0.030, 0.035), e + (-0.045, q * 0.022, 0.085)]
        out.append(leaf(p, 0.046, norm(V(0.75, q * 0.65, 0.1)), cup=-0.7, keel=-0.1, profile=[0.55, 0.85, 1.0, 0.95, 0.70, 0.15], thick=0.020, lo=(6, 7), puff=0, hi=(50, 60), skin=lambda c, info: flesh(c)).on("head").set(name="ear", dens=1.8))
        out.append(lathe([(-0.030, 0.0), (-0.026, 0.022), (0.0, 0.030), (0.016, 0.020), (0.034, 0.008), (0.040, 0.0)], 8, 30, brass, axis="z").move(*(e + V(0.03, q * 0.012, -0.115))).on(f"hair.{s}").set(name="ear ring", dens=1.0))
    return out


def brass(c):
    n = hand(c.P, 0.035, 5)         # beaten
    up = c.N @ norm(V(0.45, -0.45, 0.75))
    a = mix(tile(c, BRASS_DARK), tile(c, BRASS), step(-0.35, 0.05, up + 0.35 * n))
    a = mix(a, tile(c, BRASS_LIT), step(0.50, 0.68, up + 0.45 * n))
    d = plain(c, a, 0.4, 0.5, 0.0, edge=BRASS_LIT, edgy=0.7)
    d["h"] = (0.003 * n).astype(np.float32)
    return d


def tress(path, w, out_, bone, moss=0.0, name="lock", lo=(7, 8), flat=0.50, base=HAIR, dark=HAIR_DARK, lit=HAIR_LIT, many=7, prof=(0.45, 0.88, 1.0, 0.92, 0.74, 0.46, 0.03)):
    """A lock of hair: flat and round-backed, strands from root to tip. out_ says where its back looks, so it never turns over."""
    path = np.asarray(path, float)
    outs = np.asarray(out_, float)
    outs = np.tile(outs, (len(path), 1)) if outs.ndim == 1 else outs
    prof = np.asarray(prof, float)
    seed = float(np.abs(path).sum() * 37 % TAU)

    def fn(u, v):
        p, e = spline(path, v), 1e-3
        d = norm(spline(path, np.minimum(v + e, 1)) - spline(path, np.maximum(v - e, 0)))
        o = spline(outs, v)
        o = norm(o - d * (o * d).sum(-1, keepdims=True))
        s = np.cross(d, o)
        r = np.maximum(spline(prof, v)[..., 0], 0.02) * w
        a = TAU * u
        ridge = 1 + 0.07 * np.cos(a * many + 1.5 * np.sin(v * 5 + seed))
        return p + s * (np.cos(a) * r * ridge)[..., None] + o * (np.sin(a) * r * flat * ridge)[..., None]

    def skin(c):
        t = np.clip(c.q[:, 0] / max(float(c.q[:, 0].max()), 1e-6), 0, 1)
        a = TAU * c.q[:, 2]
        g = np.cos(a * many + 1.5 * np.sin(t * 5 + seed)) + 0.25 * np.sin(a * 17 + t * 6)
        top = np.sin(a)
        col = mix(tile(c, dark), tile(c, base), step(-0.75, -0.35, g + 0.5 * top))
        col = mix(col, tile(c, lit), step(0.55, 0.85, g + 0.6 * top))
        col = mix(tile(c, dark) * 0.75, col, step(-0.9, -0.3, top + 0.2 * g))
        col = col * (0.60 + 0.40 * step(0.0, 0.25, t))[:, None]
        if moss:
            col = mix(col, mix(tile(c, MOSS), tile(c, MOSS_LIT), step(-0.1, 0.5, g + 0.4 * top)), step(0.55, 0.90, t + 0.1 * g) * moss)
        return plain(c, col, 0.9, 0.0, 0.0, edge=lit, edgy=0.2)
    return loft(fn, lo, (56, 70), skin).on(bone).set(name=name, dens=1.3, soft=75)


def ivy(at, d, n, size, bone, k=0):
    """A leaf of ivy: three points, pale veins."""
    d, n = norm(d), norm(n)
    s = np.cross(d, n)

    def skin(c, info):
        o = c.P - at
        x, y = o @ s / size, o @ d / size
        a = mix(tile(c, IVY_DARK), tile(c, IVY), step(-0.1, 0.2, np.sign(x) * (1 if k % 2 else -1) * 0.3 + hand(c.P, 0.1, k)))
        vein = np.minimum(np.abs(x), np.minimum(np.abs(np.abs(x) - 0.75 * y), np.abs(np.abs(x) - 2.4 * y)))
        a = mix(a, tile(c, IVY_LIT), step(0.045, 0.020, vein) * 0.8)
        t, ss, w = where_on(c, info)
        a = mix(a, tile(c, IVY_LIT), step(0.14, 0.08, (1 - ss) * w / size) * 0.45)
        return plain(c, a, 0.7, edge=IVY_LIT, edgy=0.3)
    p = [at, at + d * size * 0.35 + n * size * 0.10, at + d * size * 0.70 + n * size * 0.08, at + d * size - n * size * 0.05]
    return leaf(p, size * 0.56, n, cup=0.35, keel=0.10, profile=[0.55, 1.0, 0.90, 0.52, 0.60, 0.42, 0.20, 0.0], thick=size * 0.05, lo=(5, 8), puff=0, hi=(40, 50), skin=skin).on(bone).set(name="ivy", dens=1.1)


def braid(path, r, turns, bones, seed=0):
    """Three strands that go over and under each other, ivy wound through them."""
    path = np.asarray(path, float)
    t = np.linspace(0, 1, 2 + int(turns * 7))
    P = spline(path, t)
    d = norm(np.gradient(P, axis=0))
    o = norm(V(1, 0, 0.12) - d * (d @ V(1, 0, 0.12))[:, None])
    s = np.cross(d, o)
    size = r * np.interp(t, [0, 0.08, 0.7, 0.93, 1], [0.9, 1.0, 0.92, 0.62, 0.45])
    way_ = chain(bones, [P[0], P[len(P) // 2], P[-1]])
    out = []
    for k in range(3):
        f = TAU * (t * turns + k / 3)
        Q = P + s * (np.sin(f) * size * 0.62)[:, None] + o * (np.sin(2 * f) * size * 0.40)[:, None]
        out.append(tress(Q, r * 0.60, o, way_, name="braid", lo=(6, len(t) + 4), flat=0.85, many=5, prof=(0.85, 1.0, 1.0, 0.95, 0.9, 0.8, 0.6)))
    out.append(strap([P[-1] + (s[-1] * math.cos(a) + o[-1] * math.sin(a)) * r * 0.62 for a in np.linspace(0, TAU, 12, endpoint=False)], [s[-1] * math.cos(a) + o[-1] * math.sin(a) for a in np.linspace(0, TAU, 12, endpoint=False)], 0.040, 0.014, brass, closed=True, lo=12, hi=50).on(bones[-1]).set(name="ring", dens=1.0))
    for k in range(4):          # the tuft under the ring
        a = TAU * k / 4 + 0.4
        q = s[-1] * math.cos(a) + o[-1] * math.sin(a)
        out.append(tress([P[-1] - d[-1] * 0.02, P[-1] + d[-1] * 0.05 + q * r * 0.45, P[-1] + d[-1] * 0.11 + q * r * 0.25], r * 0.42, q + o[-1] * 0.3, bones[-1], name="tuft", lo=(6, 5), many=4, prof=(0.8, 1.0, 0.7, 0.05)))
    g = TAU * (t * turns * 0.5) + seed
    V_ = P + (s * np.cos(g)[:, None] + o * np.sin(g)[:, None]) * (size * 0.98)[:, None]
    out.append(limb(V_[2:-2], [0.0105] * (len(V_) - 4), (5, len(t)), (14, 150), spike("#7c8a52", "#46562f", 0.0)).on(way_).set(name="vine", dens=0.6))
    rng = np.random.default_rng(seed + 5)
    for j, i in enumerate(range(2, len(t) - 2, 2)):
        n = norm(V_[i] - P[i] + o[i] * r * 0.9)
        out.append(ivy(V_[i], d[i] * rng.uniform(-0.2, 1.0) + s[i] * rng.choice([-1, 1]) * rng.uniform(0.6, 1.0), n + o[i] * 0.6, rng.uniform(0.060, 0.085), bones[0] if i < len(t) // 2 else bones[-1], j))
    return out


def hair():
    out = []

    def combed(c):
        p = c.P - H
        a = np.arctan2(p[:, 2] - 0.10, np.abs(p[:, 1]))
        g = np.sin((np.abs(p[:, 1]) * 0.5 + p[:, 2] * 0.9) * 150 + 9 * hand(c.P, 0.16, 5) + 20 * p[:, 0])
        col = mix(tile(c, HAIR_DARK), tile(c, HAIR), step(-0.7, -0.2, g))
        return plain(c, mix(col, tile(c, HAIR_LIT), step(0.5, 0.85, g + 0.3 * c.N[:, 2])), 0.9, edgy=0.1)
    out.append(ball(1.0, 18, 70, combed).scale(0.258, 0.258, 0.224).move(*(H + V(-0.084, 0, 0.156))).on("head").set(name="scalp", dens=1.1))
    for q, s in ((1, "L"), (-1, "R")):
        # parted in the middle, brushed back over the temples
        for k in range(9):
            f = k / 8
            o = H + V(0.168 - 0.16 * f, q * (0.004 + 0.050 * f), 0.212 + 0.085 * f)
            p = [o, o + (-0.005 + 0.005 * f, q * (0.085 - 0.02 * f), -0.030), o + (-0.075, q * (0.182 - 0.045 * f), -0.110), o + (-0.160 + 0.04 * f, q * (0.214 - 0.06 * f), -0.245)]
            out.append(tress(p, 0.036 + 0.010 * f, [V(0.8, q * 0.3, 0.9), V(0.6, q * 0.8, 0.6), V(0.2, q * 1, 0.2), V(0, q * 1, 0.1)], f"hair.{s}", name="hair", lo=(6, 7), flat=0.62, many=5, prof=(0.6, 0.95, 1.0, 0.95, 0.8, 0.6)))
        for k in range(6):          # brows: fine, white
            f = k / 5
            o = H + V(0.212 - 0.070 * f ** 1.7, q * (0.036 + 0.108 * f), 0.094 + 0.026 * math.sin(0.4 + f * 2.3))
            d = norm(V(-0.10 - 0.5 * f, q, 0.40 - 0.75 * f))
            out.append(tress([o - d * 0.018, o + d * 0.022 + (0.006, 0, 0.004), o + d * 0.058], 0.0120, V(1, q * 0.3, 0.6), f"brow.{s}", name="brow", lo=(5, 4), flat=0.6, many=3))
        # the great braid before the shoulder, a small one behind it
        o = H + V(-0.05, q * 0.205, -0.19)
        out += braid([o + (0, 0, 0.07), o + (0.05, q * 0.045, -0.14), o + (0.19, q * 0.035, -0.42), o + (0.30, q * 0.005, -0.67), o + (0.315, q * -0.020, -0.89)], 0.088, 4.6, [f"braid.{s}", f"braid2.{s}"], 1 if q > 0 else 4)
        o = H + V(-0.15, q * 0.200, -0.16)
        out += braid([o, o + (-0.01, q * 0.10, -0.18), o + (0.03, q * 0.235, -0.38), o + (0.10, q * 0.290, -0.62)], 0.052, 3.4, [f"hair.{s}", f"hair2.{s}"], 7 if q > 0 else 9)
    return out


TIP = math.radians(10)       # the hat sits back


def hat_at(a, r, z):
    p = V(math.cos(a) * r, math.sin(a) * r, z)
    return H + V(-0.055, 0, 0.215) + V(p[0] * math.cos(TIP) - p[2] * math.sin(TIP), p[1], p[0] * math.sin(TIP) + p[2] * math.cos(TIP))


def hat():
    """Woven reeds, a low crown; the sun before it, and the owner's band."""
    row = np.array([(0.015, 0.285), (0.15, 0.280), (0.255, 0.235), (0.300, 0.130), (0.325, 0.045), (0.42, 0.030), (0.62, -0.006), (0.785, -0.068), (0.805, -0.087), (0.775, -0.091), (0.58, -0.042), (0.34, -0.010), (0.27, 0.030), (0.08, 0.050)])

    def fn(u, v):
        a = TAU * u
        q = spline(row, v)
        r = np.maximum(q[..., 0], 0.012) * (1 + 0.018 * np.sin(5 * a + 1) * smooth((v - 0.35) / 0.2))
        z = q[..., 1] + 0.022 * np.sin(3 * a + 0.6) * smooth((v - 0.38) / 0.2)
        return hat_at(a, r, z) if np.isscalar(u) else H + V(-0.055, 0, 0.215) + np.stack([np.cos(a) * r * math.cos(TIP) - z * math.sin(TIP), np.sin(a) * r, np.cos(a) * r * math.sin(TIP) + z * math.cos(TIP)], -1)

    def weave(c):
        w = c.P - (H + V(-0.055, 0, 0.215))
        x, z = w[:, 0] * math.cos(TIP) + w[:, 2] * math.sin(TIP), -w[:, 0] * math.sin(TIP) + w[:, 2] * math.cos(TIP)
        r, a = np.hypot(x, w[:, 1]), np.arctan2(w[:, 1], x)
        s = np.where(r > 0.325, r, 0.325 - 0.9 * (z - 0.04))       # along the surface
        i = np.floor(s / 0.030)
        n = np.where(s > 0.55, 66, np.where(s > 0.2, 44, 22))
        f = a / TAU * n
        over = ((np.floor(f) + i) % 2) == 0
        g = np.where(over, np.abs((s / 0.030) % 1 - 0.5), np.abs(f % 1 - 0.5)) * 2
        col = np.where(over[:, None], tile(c, REED), tile(c, REED) * 0.80)
        col = mix(col, tile(c, REED_LIT), step(0.55, 0.30, g) * np.where(over, 0.75, 0.35))
        col = mix(col, tile(c, REED_DARK), step(0.80, 0.94, g))
        col = col * (1 + 0.14 * hand(c.P, 0.22, 6))[:, None]
        rim = step(0.768, 0.776, r)
        col = mix(col, mix(tile(c, REED_DARK), tile(c, REED_LIT), step(-0.2, 0.3, np.sin(a * 90 + r * 60))), rim)
        below = (c.N[:, 2] < -0.2) * (r > 0.20)
        col = np.where(below[:, None], col * 0.62, col)
        d = plain(c, col, 0.9, edge=REED_LIT, edgy=0.35)
        d["h"] = (-0.006 * g).astype(np.float32)
        return d
    out = [loft(fn, (34, 20), (190, 130), weave).on("hat").set(name="hat", dens=1.1, soft=60)]

    def cloth(c):
        a = np.arctan2(c.P[:, 1], c.P[:, 0] - H[0])
        g = 0.46 + 0.10 * step(-0.2, 0.3, np.sin(a * 11 + c.P[:, 2] * 30)) + 0.06 * step(0.3, 0.6, c.N[:, 2])
        return plain(c, np.repeat(g[:, None], 3, 1).astype(np.float32), 0.85, edge="#d0d0d0", edgy=0.45, team=np.ones(c.n, np.float32))
    ring = [hat_at(TAU * k / 30, 0.328 + 0.003 * math.sin(k * 2.3), 0.078 + 0.005 * math.sin(k * 1.3)) for k in range(30)]
    mid = hat_at(0, 0, 0.078)
    out.append(strap(ring, [norm(p - mid) for p in ring], 0.075, 0.020, cloth, closed=True, lo=34, hi=170).on("hat").set(name="band", dens=1.0))
    for w1, w2, long in ((0.0, 0.10, 0.62), (0.06, 0.20, 0.50)):       # its ends fall from the brim behind her shoulder
        k = [hat_at(math.radians(-118) + w1, r_, z_) for r_, z_ in ((0.34, 0.08), (0.56, 0.030), (0.775, -0.040))]
        p = [*k, k[2] + (-0.01, -0.030, -0.13), k[2] + (0.03, 0.01 + w2 * 0.3, -long * 0.62), k[2] + (-0.01, 0.02 + w2 * 0.6, -long)]
        out.append(leaf(p, 0.040, [(0, 0, 1), (0, 0, 1), (-0.4, -0.8, 0.9), (0.3, -1, 0.1), (0.5, -1, 0), (0.5, -1, 0)], cup=0.25, profile=[0.8, 1.0, 1.0, 1.0, 1.0, 1.0], thick=0.012, lo=(4, 11), puff=0, hi=(30, 120), skin=lambda c, info: cloth(c)).on(chain(["hat", "ribbon"], [p[0], p[2], p[5]])).set(name="ribbon", dens=0.9, ghost=True))
    # the sun
    o = hat_at(0, 0.318, 0.190)
    f = norm(V(math.cos(TIP), 0, math.sin(TIP)) + V(0, 0, 0.30))
    Y = norm(V(0, 0, 1) - f * f[2])
    X = np.cross(Y, f)
    out.append(lathe([(-0.03, 0.0), (-0.03, 0.098), (0.0, 0.102), (0.014, 0.088), (0.005, 0.076), (0.010, 0.066), (0.037, 0.037), (0.043, 0.0)], 24, 90, brass).aim(f, at=tuple(o)).on("hat").set(name="sun", dens=1.6))
    for k in range(12):
        a = TAU * (k + 0.5) / 12
        d = X * math.cos(a) + Y * math.sin(a)
        n = (0.095 if k % 2 else 0.066) * (0.55 if math.sin(a) < -0.5 else 1.0)
        out.append(leaf([o + d * 0.090, o + d * (0.098 + n * 0.5) + f * 0.008, o + d * (0.098 + n) - f * 0.004], 0.025, f, cup=-0.5, keel=0.35, profile=[0.95, 1.0, 0.72, 0.40, 0.03], thick=0.012, lo=(4, 4), puff=0, hi=(24, 30), skin=lambda c, info: brass(c)).on("hat").set(name="ray", dens=1.3))
    return out


def petal(g, dyed=0.55, lit=1):
    """A leaf of her robe: green, and its end the owner's."""
    base = blade(*g, veins=0.5, rim=0.5, lit=lit)
    tip = blade(team=1.0, veins=0.5, rim=0.5, lit=lit)

    def skin(c, info):
        d, e = base(c, info), tip(c, info)
        t, s, w = where_on(c, info)
        k = step(dyed - 0.05, dyed + 0.10, t + 0.16 * (1 - s) * -1 + 0.10 * hand(c.P, 0.12, 7) + 0.05 * np.sin(c.q[:, 0] * 120))
        d["col"] = mix(d["col"], e["col"], k)
        d["team"] = (e["team"] * k).astype(np.float32)
        return d
    return skin


def torso_r(z):
    """Half depth and half width of the robe at a height."""
    zs = [-0.10, 0.30, 0.72, 1.05, 1.34, 1.50, 1.62]
    return np.interp(z, zs, [0.38, 0.33, 0.245, 0.285, 0.235, 0.165, 0.135]), np.interp(z, zs, [0.56, 0.47, 0.345, 0.405, 0.400, 0.235, 0.150])


def robe():
    def fn(u, v):
        z = -0.10 + 1.72 * v
        a = TAU * u
        d, w = torso_r(z)
        return np.stack([-0.03 + np.cos(a) * d, np.sin(a) * w, z + 0 * a], -1)

    def skin(c):
        g = np.sin(np.arctan2(c.P[:, 1] * 0.6, c.P[:, 0]) * 17 + 2 * hand(c.P, 0.3, 4))
        col = mix(tile(c, ROBE_DARK), tile(c, ROBE), step(-0.55, -0.1, g))
        return plain(c, mix(col, tile(c, ROBE_LIT), step(0.6, 0.85, g)), 0.9, edge=ROBE_LIT, edgy=0.3)
    way_ = follow({"chest": ((0, 0, 1.55), (0, 0, 0.90), 0.1), "hips": ((0, 0, 0.55), (0, 0, 0.0), 0.1)}, 0.12)
    out = [loft(fn, (26, 14), (110, 90), skin).on(way_).set(name="robe", dens=0.5)]
    rng = np.random.default_rng(4)
    # the robe's leaves, from below: long ones at the skirt, short ones over the breast
    rows = ((13, 0.60, -0.16, 0.150, 0.66, 0.06), (13, 0.62, 0.14, 0.140, 0.60, 0.03), (13, 1.04, 0.72, 0.100, 0.9, 0.020), (13, 1.20, 0.86, 0.100, 0.72, 0.030), (12, 1.36, 1.02, 0.100, 0.70, 0.040))
    for r, (many, z0, z1, w, dyed, out_) in enumerate(rows):
        for k in range(many):
            a = math.radians(-125 + 250 * (k + 0.5 * (r % 2)) / (many - 0.5))
            zs = [z0, z0 + (z1 - z0) * 0.35, z0 + (z1 - z0) * 0.72, z1 - 0.03 * rng.uniform(-1, 1)]
            p = []
            for z, l_ in zip(zs, (0.002, 0.022, 0.030, 0.020)):
                d, wd = torso_r(z)
                p.append(V(-0.03 + math.cos(a) * (d + l_ + out_), math.sin(a) * (wd + l_ + out_), z))
            n = norm(V(math.cos(a), math.sin(a) * 0.7, 0))
            out.append(leaf(p, w * rng.uniform(0.95, 1.08), [n + (0, 0, 0.3), n, n, n - (0, 0, 0.1)], cup=0.45, keel=0.10, profile="broad", thick=0.016, lo=(6, 7), puff=0, veins=7, hi=(54, 96), skin=petal(GREENS[(k + r) % 3], dyed, 1 if k % 2 else -1)).on("hips" if r < 2 else "chest").set(name="robe leaf", dens=0.95))

    # the sash, the owner's, and what hangs in it
    def sash(c):
        n = hand(c.P, 0.12, 15)
        g = 0.43 + 0.13 * step(-0.15, 0.25, np.sin(c.P[:, 2] * 95 + 5 * c.P[:, 1] + 2.5 * n)) + 0.07 * step(0.3, 0.6, c.N[:, 2])
        return plain(c, np.repeat(g[:, None], 3, 1).astype(np.float32), 0.85, edge="#d0d0d0", edgy=0.4, team=np.ones(c.n, np.float32))

    def belt(u, v):
        a = TAU * u
        z = 0.615 + 0.17 * v + 0.022 * np.sin(a) + 0.008 * np.sin(5 * a)
        d, w = torso_r(z)
        b = 0.045 + 0.020 * np.sin(math.pi * v) + 0.007 * np.sin(v * 19 + 3 * a)
        return np.stack([-0.03 + np.cos(a) * (d + b), np.sin(a) * (w + b), z], -1)
    out.append(loft(belt, (30, 7), (150, 60), sash, caps=(False, False)).on("hips").set(name="sash", dens=1.1))
    for j, (ang, size, tilt) in enumerate(((-34, 0.082, 6), (-8, 0.066, -5), (30, 0.090, -8))):
        a = math.radians(ang)
        d, w = torso_r(0.60)
        o = V(-0.03 + math.cos(a) * (d + 0.125), math.sin(a) * (w + 0.125), 0.50)

        def bag(c, o=o, j=j):
            n = hand(c.P, 0.06, j)
            p = c.P - o
            fold = np.sin(np.arctan2(p[:, 1], p[:, 0]) * 9 + 2 * n) * step(0.02, 0.10, p[:, 2])
            a_ = mix(tile(c, LINEN_DARK), tile(c, LINEN), step(-0.5, -0.1, n + 0.5 * fold + 0.3))
            a_ = mix(a_, tile(c, LINEN_LIT), step(0.35, 0.6, c.N @ norm(V(0.5, -0.5, 0.6)) + 0.3 * n - 0.15))
            mark = np.hypot(p[:, 1], p[:, 2] + 0.01) / size
            a_ = mix(a_, tile(c, (MOSS, "#8a5a34", "#5a6a3a")[j]), step(0.42, 0.36, np.abs(mark - 0.20) * 3.5) * (p[:, 0] > 0))
            return plain(c, a_, 0.9, edge=LINEN_LIT, edgy=0.4)
        k = size / 0.085
        out.append(lathe([(-0.10 * k, 0.0), (-0.095 * k, 0.045 * k), (-0.05 * k, 0.088 * k), (0.01 * k, 0.082 * k), (0.055 * k, 0.046 * k), (0.068 * k, 0.030 * k), (0.085 * k, 0.046 * k), (0.110 * k, 0.062 * k), (0.108 * k, 0.040 * k), (0.085 * k, 0.0)], 12, 50, bag, axis="z").rot("x", tilt).move(*o).on(f"bag{j}").set(name="seed bag", dens=1.2))
        out.append(strap([o + V(math.cos(b) * 0.036 * k, math.sin(b) * 0.036 * k, 0.068 * k) for b in np.linspace(0, TAU, 10, endpoint=False)], [V(math.cos(b), math.sin(b), 0) for b in np.linspace(0, TAU, 10, endpoint=False)], 0.020, 0.010, spike("#6a4a38", "#43302a", 0.0), closed=True, lo=10, hi=40).on(f"bag{j}").set(name="string", dens=0.6))
        out.append(limb([o + (-0.01, 0, 0.07 * k), o + (-0.035, 0, 0.12), o + (-0.075, 0, 0.17)], [0.010, 0.010, 0.010], (5, 3), (14, 20), spike("#6a4a38", "#43302a", 0.0)).on(f"bag{j}").set(name="string", dens=0.5))
    return out


def collar():
    """High, of leaves that stand round her neck."""
    out = []
    for row, (many, r0, z0, r1, z1, w, dyed) in enumerate(((11, 0.185, 1.47, 0.300, 1.845, 0.100, 0.80), (10, 0.215, 1.45, 0.340, 1.72, 0.095, 0.62))):
        for k in range(many):
            a = math.radians(38 + (360 - 76) * (k + 0.5 * row) / (many - 1 + row))
            d = V(math.cos(a), math.sin(a), 0)
            s = 1 - 0.20 * max(0.0, math.cos(a))
            p = [V(-0.05, 0, 0) + d * r0 + (0, 0, z0), V(-0.05, 0, 0) + d * (r0 + 0.030) + (0, 0, z0 + (z1 - z0) * 0.35 * s), V(-0.05, 0, 0) + d * (r0 * 0.4 + r1 * 0.6) + (0, 0, z0 + (z1 - z0) * 0.72 * s), V(-0.05, 0, 0) + d * (r1 + 0.03) + (0, 0, z0 + (z1 - z0) * s)]
            out.append(leaf(p, w, [d, d, d - (0, 0, 0.3), d - (0, 0, 0.8)], cup=0.45, keel=0.10, profile="broad", thick=0.016, lo=(6, 7), puff=0, veins=6, hi=(54, 80), skin=petal(GREENS[(k + row) % 3], dyed, 1 if k % 2 else -1)).on("chest").set(name="collar", dens=0.95))
    return out


def mantle():
    """Leaves laid over her shoulders like shingles, their ends the owner's."""
    out = []
    rng = np.random.default_rng(12)
    for row, (many, w, start, far) in enumerate(((17, 0.150, 0.50, 1.0), (15, 0.145, 0.22, 0.66), (12, 0.125, 0.0, 0.36))):
        for k in range(many):
            a = math.radians(33 + (360 - 66) * (k + 0.5 * (row % 2)) / (many - 0.5))
            s, d = abs(math.sin(a)), V(math.cos(a), math.sin(a), 0)
            f = rng.uniform(0.94, 1.08)

            def on(t, lift=0.0):
                """From the collar down over shoulder, chest or back, 0 to 1."""
                side_ = np.array([(0.19, 1.57), (0.34, 1.590), (0.54, 1.55), (0.675, 1.42), (0.725, 1.20)])
                front = np.array([(0.18, 1.55), (0.23, 1.49), (0.290, 1.38), (0.330, 1.24), (0.350, 1.10)])
                q = (side_ * s ** 1.5 + front * (1 - s ** 1.5))
                r_, z = spline(q, np.array([t]))[0]
                return V(-0.02, 0, 0) + d * (r_ + lift) + V(0, 0, z + lift * 0.6)
            g = GREENS[(k + row) % 3]
            b = start + (far * f - start)
            p = [on(start, 0.012 * row), on(start + (b - start) * 0.35, 0.030 + 0.012 * row), on(start + (b - start) * 0.72, 0.034 + 0.012 * row), on(min(b, 1.05), 0.016 + 0.014 * row)]
            tip = norm(p[3] - p[2])
            o = [norm(np.cross(np.cross(x, d + V(0, 0, 0.4)), x)) for x in (norm(p[1] - p[0]), norm(p[2] - p[0]), norm(p[3] - p[1]), tip)]
            bn = "chest" if s < 0.62 else "arm.L" if math.sin(a) > 0 else "arm.R"
            out.append(leaf(p, w, o, cup=0.55, keel=0.12, profile="broad", thick=0.016, lo=(6, 7), puff=0, veins=6, hi=(56, 84), skin=petal(g, (0.60, 0.74, 0.86)[row], 1 if k % 2 else -1)).on({0: bn, 1: chain(["chest", bn], [p[0], p[1], p[3]]) if bn != "chest" else "chest", 2: "chest"}[row]).set(name="mantle", dens=0.9))
    return out


def palm(wrist, f, n, thumb, curl, size=1.0, bone="hand", skin=flesh, spread=0.10):
    """A hand: f where its fingers point, n out of the palm, thumb: +1 if the thumb is at f x n. curl: degrees a joint, a finger each."""
    f, n = norm(f), norm(n)
    s = norm(np.cross(f, n)) * thumb
    K = size
    l = [Limb([wrist - f * 0.03 * K, wrist + f * 0.06 * K, wrist + f * 0.115 * K], [0.052 * K, 0.060 * K, 0.055 * K], 0.004, 0, 0.04, flat=(n, 0.62)),
         Limb([wrist + f * 0.10 * K + s * 0.055 * K, wrist + f * 0.115 * K - s * 0.055 * K], [0.036 * K, 0.033 * K], 0.003, 0, 0.04, flat=(n, 0.75))]
    for i in range(4):
        o = wrist + (f * (0.125 - 0.012 * abs(i - 1.2)) + s * (0.058 - 0.038 * i)) * K
        way_ = norm(f + s * spread * (1.2 - i))
        pts, rad = [o], [0.0265 * K]
        ang = 0.0
        for j, long in enumerate((0.082, 0.060, 0.045)):
            ang += curl[i] * (0.8 if j == 0 else 1.0)
            d = way_ * math.cos(math.radians(ang)) + n * math.sin(math.radians(ang))
            pts.append(pts[-1] + d * long * (1 - 0.10 * (i == 3) - 0.04 * (i == 0)) * K)
            rad.append((0.0245, 0.0225, 0.0165)[j] * K)
        l.append(Limb(pts, rad, 0.003, 0, 0.035))
        for j in (1, 2):        # knuckles that have worked
            l.append(Limb([pts[j] - way_ * 0.006 * K, pts[j] + way_ * 0.006 * K], [0.0285 * K, 0.0285 * K], 0.002, 0, 0.03))
    t = wrist + (f * 0.045 + s * 0.055) * K
    a = curl[4]
    d1 = norm(s * 0.95 + f * 0.55 + n * 0.25)
    d2 = norm(s * (0.75 - 0.012 * a) + f * 0.85 + n * 0.02 * a)
    d3 = norm(s * (0.45 - 0.016 * a) + f * 0.95 + n * 0.028 * a)
    l.append(Limb([t, t + d1 * 0.065 * K, t + d1 * 0.065 * K + d2 * 0.055 * K, t + d1 * 0.065 * K + d2 * 0.055 * K + d3 * 0.045 * K], [0.036 * K, 0.031 * K, 0.026 * K, 0.018 * K], 0.003, 0, 0.035))
    nails = [(x.p[-1], norm(x.p[-1] - x.p[-3]), x.r[-1]) for x in l if len(x.path) == 4]

    def skin_(c, base=skin):
        """Soil under her nails."""
        d = base(c)
        for at, d_, r in nails:
            w = c.P - at
            out_ = norm(-n - d_ * (-n @ d_))
            t, o = w @ d_, w @ out_
            nail = step(0.25, 0.45, o / r) * step(-1.5, -1.2, t / r) * step(0.95, 0.7, t / r) * step(0.8, 0.6, np.abs(w @ np.cross(d_, out_)) / r)
            d["col"] = mix(d["col"], tile(c, "#a87c68"), nail * 0.9)
            d["col"] = mix(d["col"], tile(c, "#231614"), step(0.35, 0.6, t / r) * step(0.1, 0.3, o / r) * 0.8)
        return d
    return grown(l, 2200, 0.006, 0.0054, skin_).on(bone).set(name="hand", dens=1.7, reach=0.03)


def arms():
    out = []

    def sleeve(c):
        n = hand(c.P, 0.14, 4)
        g = np.sin(c.P @ V(7, 11, 23) + 5 * n)
        col = mix(tile(c, ROBE_DARK), tile(c, ROBE), step(-0.95, -0.6, g + 0.2 * n))
        col = mix(col, tile(c, ROBE_LIT), step(0.50, 0.72, 0.4 * g + 0.8 * c.N[:, 2]))
        return plain(c, col, 0.9, edge=ROBE_LIT, edgy=0.3)
    for s, sh, el, wr in (("L", SHOULDER, ELBOW_L, WRIST_L), ("R", mirror(SHOULDER), ELBOW_R, WRIST_R)):
        q = 1 if s == "L" else -1
        up, lo_ = f"arm.{s}", f"fore.{s}"
        mid = el * 0.45 + wr * 0.55
        body = grown([Limb([sh + (0, -0.06 * q, 0), sh * 0.5 + el * 0.5 + (0, 0.03 * q, 0.01), el], [0.150, 0.125, 0.120], 0.010, 2, 0.09), Limb([el, mid], [0.120, 0.125], 0.012, 2, 0.09)], 1000, 0.03, 0.011, sleeve)
        out.append(body.on(follow({up: (sh, el, 0.1), lo_: (el + (wr - el) * 0.12, mid, 0.1)}, 0.06)).set(name="sleeve", dens=0.8))
        ax = norm(wr - el)
        X = norm(np.cross(ax, V(0, 0, 1)))
        Y = np.cross(ax, X)
        for row, (many, back, on_, w, dyed) in enumerate(((8, 0.16, 0.13, 0.080, 0.45), (7, 0.22, 0.05, 0.085, 0.62))):       # its hem, of leaves
            for k in range(many):
                a = TAU * (k + 0.5 * row) / many
                d = X * math.cos(a) + Y * math.sin(a)
                sag = V(0, 0, -0.030) * (d[2] < 0)
                p = [mid - ax * back + d * 0.122, mid - ax * back * 0.3 + d * (0.140 + 0.010 * row), mid + ax * on_ * 0.55 + d * (0.158 + 0.012 * row), mid + ax * on_ + d * (0.190 + 0.014 * row) + sag]
                out.append(leaf(p, w, [d, d, d - ax * 0.2, d - ax * 0.4], cup=0.55, keel=0.10, profile="broad", thick=0.013, lo=(5, 6), puff=0, veins=5, hi=(44, 64), skin=petal(GREENS[(k + row) % 3], dyed, 1 if k % 2 else -1)).on(lo_).set(name="cuff leaf", dens=0.9))
        out.append(grown([Limb([mid - ax * 0.10, mid * 0.5 + wr * 0.5, wr + ax * 0.01], [0.070, 0.057, 0.045], 0.0, 1.5, 0.05)], 420, 0.01, 0.0075, flesh).on(lo_).set(name="forearm", dens=1.2))
        ring = [wr - ax * 0.035 + (X * math.cos(a) + Y * math.sin(a)) * 0.052 for a in np.linspace(0, TAU, 14, endpoint=False)]
        out.append(strap(ring, [norm(p - (wr - ax * 0.035)) for p in ring], 0.026, 0.012, brass, closed=True, lo=14, hi=60).on(lo_).set(name="bracelet", dens=0.9))
    out.append(palm(WRIST_L, V(0.82, -0.42, 0.20), V(-0.20, -0.02, 1.0), -1, (4, 9, 16, 27, 2), 1.12, "hand.L", flesh, 0.30))
    out.append(palm(WRIST_R, GRIP, UNDER, 1, (64, 76, 72, 56, 34), 1.12, "hand.R"))
    return out


def seedling():
    """What he carries: a clod of earth, two leaves, and between them a light."""
    o = WRIST_L + norm(V(0.82, -0.42, 0.20)) * 0.125 + V(-0.015, 0, 0.055)

    def soil(c):
        n = hand(c.P, 0.05, 3)
        a = mix(tile(c, "#2e211d"), tile(c, "#57402f"), step(-0.15, 0.1, n + 0.4 * c.N[:, 2]))
        a = mix(a, tile(c, "#8a6a4a"), step(0.28, 0.36, n + 0.3 * c.N[:, 2]))
        return plain(c, a, 0.95, edge="#8a6a4a", edgy=0.3)
    out = [grown([Limb([o + (-0.03, 0.03, 0.0), o + (0.04, -0.03, 0.01)], [0.075, 0.070], 0.016, 1, 0.03), Limb([o + (0.0, -0.05, -0.01), o + (0.0, 0.05, 0.015)], [0.055, 0.060], 0.016, 1, 0.03)], 460, 0.02, 0.007, soil).on("seed").set(name="soil", dens=1.1)]
    t = o + V(0.0, 0.0, 0.30)
    out.append(limb([o + (0, 0, 0.04), o + (0.022, 0.01, 0.13), o + (-0.012, 0.0, 0.22), t], [0.020, 0.016, 0.014, 0.013], (8, 16), (24, 90), spike("#9db05e", "#5f7a3c", 0.3)).on("sprout").set(name="stem", dens=1.0))
    for q in (1, -1):
        d = norm(V(0.15, q * 0.9, 0.42))
        p = [t - (0, 0, 0.01), t + d * 0.09 + (0, 0, 0.025), t + d * 0.18 + (0, 0, 0.012), t + d * 0.26 - (0, 0, 0.045)]
        out.append(leaf(p, 0.078, [V(0.55, 0, 1), V(0.55, 0, 1), V(0.6, q * 0.3, 0.9), V(0.6, q * 0.8, 0.7)], cup=0.45, keel=0.12, profile="broad", thick=0.012, lo=(6, 8), puff=0, veins=5, hi=(56, 80), skin=blade("#6f9a4a", "#3c6a3a", "#bcd078", rim=0.6, lit=q)).on(f"sprig.{'L' if q > 0 else 'R'}").set(name="sprig", dens=1.2))

    def bead(c):
        k = norm(c.P - (t + V(0, 0, 0.055))) @ norm(V(0.75, -0.25, 0.55))
        d = plain(c, mix(mix(tile(c, "#f08a1c"), tile(c, "#ffc65e"), step(0.0, 0.3, k)), tile(c, "#fffbe6"), step(0.55, 0.75, k)), 0.3, edgy=0.0)
        d["emit"][:] = 1.0
        return d
    out.append(ball(0.050, 14, 48, bead).scale(1, 1, 1.3).move(*(t + (0, 0, 0.055))).on("bead").set(name="bead", dens=1.3, alone=True))
    for k in range(3):
        a = TAU * k / 3 + TAU / 6
        d = V(math.cos(a), math.sin(a), 0)
        out.append(leaf([t, t + d * 0.045 + (0, 0, 0.02), t + d * 0.055 + (0, 0, 0.065)], 0.028, d + (0, 0, 0.2), cup=0.8, profile="leaf", thick=0.008, lo=(4, 5), puff=0, hi=(20, 28), skin=blade("#6f9a4a", "#3c6a3a", "#bcd078")).on("sprout").set(name="cup", dens=0.9))
    return out


def shears():
    """Forged of one piece, as such shears were: a bow for a spring below, two blades above."""
    o = BAR

    def steel_(c):
        z = c.P[:, 2] - o[2]
        n = hand(c.P, 0.08, 4)
        a = mix(tile(c, "#33312f"), tile(c, "#5c5851"), step(-0.3, 0.1, c.N @ norm(V(0.5, -0.6, 0.5)) + 0.4 * n))
        a = mix(a, tile(c, "#9b9484"), step(0.45, 0.62, c.N @ norm(V(0.5, -0.6, 0.5)) + 0.3 * n))
        return plain(c, a, 0.4, 0.6, 0.0, edge="#e6e0cc", edgy=0.8)

    def edge_(c, info):
        t, s, w = where_on(c, info)
        x = c.q[:, 0] / np.maximum(w, 1e-3)
        a = mix(tile(c, "#3a3835"), tile(c, "#635f58"), step(-0.05, 0.05, x + 0.25 * hand(c.P, 0.12, 2)))
        a = mix(a, tile(c, "#b3ab98"), step(0.55, 0.66, np.abs(x)) * step(0.0, 0.1, x))
        a = mix(a, tile(c, "#5d6a44"), step(0.34, 0.42, hand(c.P, 0.07, 9)) * step(0.5, 0.2, t) * 0.7)       # sap
        return plain(c, a, 0.35, 0.6, 0.0, edge="#f0ead6", edgy=0.8)
    out = []
    for q in (1, -1):
        p = [o + (0, 0, -0.27), o + (0, q * 0.062, -0.225), o + (0, q * 0.066, -0.13), o + (0, q * 0.026, -0.05), o + (0, q * 0.022, 0.09), o + (0, q * 0.030, 0.20)]
        out.append(grown([Limb(p, [0.019, 0.020, 0.018, 0.019, 0.018, 0.022], 0.0, 0, 0.05, n=24)], 300, 0.006, 0.0065, steel_).on("shears").set(name="spring", dens=1.0))
        b = o + V(0, q * 0.030, 0.17)
        out.append(leaf([b, b + (0.004 * q, q * 0.030, 0.17), b + (0.004 * q, q * 0.018, 0.38), b + (0.004 * q, -q * 0.020, 0.62)], 0.068, V(1, -0.25, 0.1), cup=0.12, keel=0.16, profile=[0.42, 0.80, 1.0, 0.95, 0.78, 0.50, 0.04], thick=0.014, lo=(5, 9), puff=0, hi=(40, 110), skin=edge_).on("shears").set(name="blade", dens=1.3))

    def wrap(c):
        g = 0.45 + 0.13 * step(-0.1, 0.3, np.sin((c.P[:, 2] + 0.25 * c.P[:, 1]) * 190))
        return plain(c, np.repeat(g[:, None], 3, 1).astype(np.float32), 0.9, edge="#d0d0d0", edgy=0.4, team=np.ones(c.n, np.float32))
    out.append(lathe([(-0.085, 0.0), (-0.085, 0.036), (-0.04, 0.044), (0.08, 0.044), (0.125, 0.038), (0.125, 0.0)], 10, 40, wrap, axis="z").move(*o).on("shears").set(name="wrapping", dens=0.9))
    return out


def guest():
    """The dormouse of the Bower, asleep on the brim."""
    spec = importlib.util.spec_from_file_location("painted_bower", os.path.join(os.path.dirname(os.path.abspath(__file__)), "bower.py"))
    bower = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bower)
    at, K = hat_at(math.radians(62), 0.545, 0.016), 0.48
    out = []
    for p in bower.mouse():
        b = p.bone if isinstance(p.bone, str) else "tail"
        p.move(*(-bower.MOUSE)).scale(K).rot("z", 70).move(*at)
        p.skins = [(lambda c, f=f: _turned(c, f, at, K, bower.MOUSE)) if f is not None else None for f in p.skins]
        out.append(p.on({"mouse": "guest", "mousehead": "guesthead", "tail": "guesttail"}.get(b, "guesteye" if b.startswith("eye") else "guesthead" if b.startswith("ear") else "guest")).set(ghost=True, dens=p.dens * 1.5))
    return out, at, K, bower


def _turned(c, f, at, k, home):
    """Paints a part of the dormouse where the Bower's script has it."""
    was, n = c.P, c.N
    a = math.radians(-70)
    R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
    c.P, c.N = (was - at) @ R.T / k + home, n @ R.T
    d = f(c)
    c.P, c.N = was, n
    return d


def _small(c, f, back):
    """Paints a part of the head as if it stood where its script thinks."""
    was = c.P
    c.P = back(was)
    d = f(c)
    c.P = was
    return d


def gardener(textures=True):
    m = Model("gardener", "plants", size=2048)
    m.zoom = 0.84       # the three commanders are one set: eyes at 1.72, nothing over 2.3
    b = m.bone
    b("hips", (0, 0, 0))
    b("chest", (0, 0, 0.80), "hips")
    b("head", (-0.02, 0, 1.70), "chest")
    b("hat", H + V(-0.10, 0, 0.20), "head")
    b("ribbon", hat_at(math.radians(-118), 0.775, -0.040), "hat")
    for q, s in ((1, "L"), (-1, "R")):
        R = V(1, q, 1)
        for n, at, up in ((f"eye.{s}", H + EYE * R, "head"), (f"lid.{s}", H + EYE * R, "head"), (f"brow.{s}", H + V(0.18, 0.09, 0.09) * R, "head"), (f"hair.{s}", H + V(-0.10, 0.18, 0.02) * R, "head"),
                          (f"hair2.{s}", H + V(-0.12, 0.36, -0.50) * R, f"hair.{s}"), (f"braid.{s}", H + V(-0.05, 0.205, -0.14) * R, "head"), (f"braid2.{s}", H + V(0.17, 0.24, -0.58) * R, f"braid.{s}")):
            m.bones[n] = (tuple(at), up)
        sh, el, wr = (SHOULDER, ELBOW_L, WRIST_L) if q > 0 else (mirror(SHOULDER), ELBOW_R, WRIST_R)
        m.bones[f"arm.{s}"] = (tuple(sh), "chest")
        m.bones[f"fore.{s}"] = (tuple(el), f"arm.{s}")
        m.bones[f"hand.{s}"] = (tuple(wr), f"fore.{s}")
    o = WRIST_L + norm(V(0.82, -0.42, 0.20)) * 0.125 + V(-0.015, 0, 0.055)
    b("seed", o, "hand.L")
    b("sprout", o + (0, 0, 0.04), "seed")
    b("bead", o + (0, 0, 0.355), "sprout")
    for s in "LR":
        m.bones[f"sprig.{s}"] = (tuple(o + V(0, 0, 0.30)), "sprout")
    b("shears", BAR, "hand.R")
    for j, ang in enumerate((-34, -8, 30)):
        d, w = torso_r(0.60)
        b(f"bag{j}", V(-0.03 + math.cos(math.radians(ang)) * (d + 0.06), math.sin(math.radians(ang)) * (w + 0.06), 0.66), "hips")
    mouse, at, K, bower = guest()
    b("guest", at, "hat")
    b("guesthead", at + V(0, 0, 0.32 * bower.BIG * K), "guest")
    b("guesteye", at + V(0, 0, 0.388 * bower.BIG * K), "guesthead")
    b("guesttail", at + V(0, 0, 0.08 * bower.BIG * K), "guest")
    NECK, BIG = V(-0.05, 0, 1.70), 1.22         # the head larger than life, the hat less so, her eyes where the other two have theirs
    DOWN = V(0, 0, 0.35 * BIG - 0.338)
    CROWN, HAT = V(*m.bones["hat"][0]), 0.82
    grow_ = lambda v: (np.asarray(v, float) - NECK) * BIG + NECK - DOWN
    back = lambda v: (np.asarray(v, float) + DOWN - NECK) / BIG + NECK
    grow_hat = lambda v: grow_((np.asarray(v, float) - CROWN) * HAT + CROWN)
    back_hat = lambda v: (back(v) - CROWN) / HAT + CROWN
    top = []
    for parts, to, fro in (([*head(), *hair()], grow_, back), ([*hat(), *mouse], grow_hat, back_hat)):
        for p in parts:
            p.warp(to)
            if callable(p.bone):        # weights along the path it was built on
                p.bone = lambda v, f=p.bone, fro=fro: f(fro(v))
            p.skins = [(lambda c, f=f, fro=fro: _small(c, f, fro)) if f is not None else None for f in p.skins]
            top.append(p)
    kin, worn = {"head"}, {"hat"}
    for n, (at, up) in list(m.bones.items()):
        if up in kin:
            kin.add(n)
            if up in worn:
                worn.add(n)
            m.bones[n] = (tuple((grow_hat if n in worn else grow_)(at)), up)
    m.add(top, robe(), collar(), mantle(), arms(), seedling(), shears())
    for p in m.parts:       # she hardly moves: all shade each other, and a bake takes minutes, not ten
        p.ghost, p.alone = False, p.name in ("eye", "lid", "bead")
    import gardener_motion
    gardener_motion.clips(m)
    m.build(textures)
    return m
