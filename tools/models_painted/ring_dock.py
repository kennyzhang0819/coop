"""The Ring Dock: two boughs hold up a hoop that bindweed has wound out of itself, and what flies in this land flies out of it for the first
time. A dragonfly has its place on top: it takes off, goes once through the ring to see that the way is clear, and lands again. The
owner's are the trumpets of the bindweed, which show where the wind comes from."""
from model import Model
from plants_houses_wild import *
import ring_dock_motion

C = V(0, 0.14, 1.66)                                    # the middle of the ring, where it looks, its up
N = norm(V(0, -0.72, 0.69))
X, U = V(1, 0, 0), V(0, 0.69, 0.72)
R = 1.06
VINE, VINE_DARK, VINE_PALE = "#6a5444", "#392c26", "#a48d72"
GREEN = ("#4a7a4e", "#22432f", "#93b377")
TRUMPETS = ((-74, 0.95), (-34, 0.85), (40, 1.0), (112, 0.90), (-130, 0.90))       # degrees from the top, clockwise; how large
PERCH = C + U * (R + 0.165) + N * 0.06 + V(0, -0.10, 0.03)


def at(a, r=R, d=0.0):
    """a from the top, clockwise as one looks at it."""
    return C + (X * math.sin(a) + U * math.cos(a)) * r + N * d


def hoop():
    out = []
    for k, (phase, w, many) in enumerate(((0.0, 0.105, 5), (TAU / 3, 0.090, 5), (2 * TAU / 3, 0.078, 5))):
        path = [at(a, R + 0.085 * math.cos(many * a + phase), 0.085 * math.sin(many * a + phase)) for a in np.linspace(0, TAU, 41)]
        cols = ((VINE, VINE_DARK, VINE_PALE), ("#566c48", "#2c3f2e", "#8fa776"), ("#77604f", "#41332b", "#b49d80"))[k]

        def skin(c, cols=cols):
            s = np.sin(np.arctan2(c.q[:, 2], c.q[:, 1]) * 3 + c.q[:, 0] * 9 + 2 * hand(c.P, 0.2, 4))
            a = mix(tile(c, cols[1]), tile(c, cols[0]), step(-0.65, -0.35, s))
            a = mix(a, tile(c, cols[2]), step(0.45, 0.70, s + 0.3 * c.N[:, 2]) * 0.8)
            return plain(c, a, 0.85, edge=cols[2], edgy=0.4)
        out.append(limb(path, [w] * 41, (6, 41), (26, 320), skin, caps=(False, False)).on("ring").set(name="hoop", dens=0.75))
    # leaves of the bindweed, hearts on the outside
    for i, a in enumerate((-100, -54, 16, 66, 88, 140, -156)):
        a = math.radians(a)
        d = X * math.sin(a) + U * math.cos(a)
        t = X * math.cos(a) - U * math.sin(a)
        o = at(a, R + 0.10, 0.06)
        g = norm(d + t * (0.6 if i % 2 else -0.5))
        out.append(leaf([o, o + g * 0.13 + N * 0.09, o + g * 0.28 + N * 0.07, o + g * 0.40 - N * 0.04], 0.155, N, cup=0.35, keel=0.12, profile=[0.55, 1.0, 0.94, 0.70, 0.40, 0.0], thick=0.022, lo=(5, 5), hi=(46, 54), puff=0.0, veins=5, skin=blade(*GREEN, rim=0.5, lit=1 if i % 2 else -1)).on(f"leaf{i}").set(name="leaf", dens=0.85, through=0.3))
    return out


def arms():
    """Roots, and two boughs like hands that hold it from below and behind."""
    l = [Old([(0, 0.34, 0.0), (0, 0.32, 0.36), (0, 0.30, 0.56)], [0.44, 0.34, 0.26], 0.030, 1.0, 0.12)]
    for s in (1, -1):
        e = at(s * math.radians(118), R + 0.02, -0.15)
        f = at(s * math.radians(84), R + 0.04, -0.17)
        l.append(Limb([(0.10 * s, 0.32, 0.38), (0.46 * s, 0.34, 0.60), e * 0.55 + V(0.46 * s, 0.34, 0.60) * 0.45 + V(0.08 * s, 0.06, -0.05), e, f], [0.25, 0.20, 0.155, 0.115, 0.030], 0.022, 2.5 * s, 0.10, n=20))
        h = at(s * math.radians(112), R + 0.02, -0.12)
        l.append(Limb([h, at(s * math.radians(106), R + 0.19, 0.02), at(s * math.radians(98), R + 0.15, 0.17), at(s * math.radians(92), R - 0.01, 0.19)], [0.085, 0.072, 0.050, 0.014], 0.014, 2, 0.07))       # a finger over the hoop
        l.append(Limb([(0.20 * s, 0.24, 0.30), (0.30 * s, -0.10, 0.46), at(s * math.radians(160), R + 0.02, -0.16), at(s * math.radians(150), R + 0.17, 0.02), at(s * math.radians(146), R + 0.03, 0.17)], [0.15, 0.115, 0.085, 0.055, 0.014], 0.016, 2, 0.08, n=18))
    rows = ((-64, 1.36), (-20, 1.42), (18, 1.44), (62, 1.40), (100, 1.36), (140, 1.44), (186, 1.44), (228, 1.38))
    return rootwork([(a, 0.20, r, 0.15, 0.36, 0.15) for a, r in rows], tris=2600, more=l, moss=0.25, bone="arms")


def trumpets():
    """Bindweed in flower: a wide mouth in five corners with a pale star in it."""
    out = []
    for i, (a, k) in enumerate(TRUMPETS):
        a = math.radians(a)
        d = X * math.sin(a) + U * math.cos(a)
        o = at(a, R + 0.02, 0.13)
        n = norm(N * 1.0 + d * 0.45 + V(0, -0.10, 0.05))
        x = norm(np.cross(V(0, 0, 1), n))
        y = np.cross(n, x)
        k = 0.88 * k

        def horn(u, v, o=o, n=n, x=x, y=y, k=k):
            b = TAU * u
            r = k * (0.035 + 0.055 * v + 0.235 * v ** 3.2 * (1 + 0.10 * np.cos(5 * b)))
            z = k * (0.44 * v - 0.055 * v ** 7)
            return o + (x * np.cos(b)[..., None] + y * np.sin(b)[..., None]) * r[..., None] + n * z[..., None]

        def skin(c, o=o, n=n, x=x, y=y, k=k):
            w = c.P - o
            q, b = np.hypot(w @ x, w @ y) / k, np.arctan2(w @ y, w @ x)
            h = (w @ n) / k
            inside = c.q[:, 2] < 0
            g = 0.44 + 0.12 * step(0.1, 0.3, q) + 0.05 * np.sin(5 * b)
            col = np.repeat(g[:, None], 3, 1).astype(np.float32)
            star = step(0.055, 0.030, np.abs(np.angle(np.exp(1j * 5 * b))) / 5 * q + 0.02 * (q > 0.27)) * step(0.33, 0.24, q)
            throat = step(0.13, 0.09, q)
            white = np.maximum(star * 0.85, throat) * inside + (~inside) * step(0.26, 0.12, h)
            col = mix(col, mix(tile(c, "#efe3c4"), tile(c, "#ffd489"), throat * inside), white)
            return plain(c, col, 0.7, edge="#f0e6d0", edgy=0.25, team=(1 - white).astype(np.float32))
        out.append(sheet(horn, (15, 6), (110, 60), 0.018, skin).on(f"horn{i}").set(name="trumpet", dens=1.0, through=0.25))
    return out


BIG = 1.32


def dragonfly():
    """Built looking along -y on its perch."""
    o = PERCH + V(0, 0, 0.10)
    F = lambda *v: o + V(*v)

    def bands(c):
        y = (c.P[:, 1] - o[1]) / BIG
        a = mix(tile(c, "#34432a"), tile(c, "#7f8f4a"), step(-0.2, 0.2, np.sin(y * 34 + 0.6)))
        a = mix(a, tile(c, "#d6c98a"), step(0.5, 0.9, c.N[:, 2]) * 0.25)
        return plain(c, a, 0.35, edge="#dcd39a", edgy=0.5)
    out = [limb([F(0, -0.16, 0.015), F(0, -0.02, 0.04), F(0, 0.13, 0.025), F(0, 0.24, 0.03), F(0, 0.44, 0.10), F(0, 0.64, 0.21)], [0.060, 0.088, 0.062, 0.038, 0.034, 0.042], (8, 12), (30, 90), bands).on("fly").set(name="dragonfly", dens=1.3, ghost=True)]
    for s in (1, -1):
        n = "L" if s > 0 else "R"
        out.append(ball(0.082, 8, 30, lambda c: plain(c, mix(tile(c, "#8a3f22"), tile(c, "#d98a4a"), step(0.1, 0.7, c.N[:, 2])), 0.15, edge="#ffe0a8", edgy=0.5)).scale(0.9, 1, 0.95).move(*F(0.056 * s, -0.215, 0.035)).on("fly").set(name="fly eye", ghost=True))
        for j, (y, back, l) in enumerate(((-0.03, -0.10, 0.72), (0.10, 0.16, 0.66))):
            q = F(0.045 * s, y, 0.085)
            p = [q, q + V(0.24 * l * s, back * 0.2, 0.03), q + V(0.62 * l * s, back * 0.7, 0.045), q + V(l * s, back, 0.03)]

            def wing(c, info):
                t, e, w = where_on(c, info)
                a = mix(tile(c, "#b9bb98"), tile(c, "#e9e6c8"), step(0.15, 0.6, t))
                vein = np.abs(((t * 6 + e * 0.8) % 1) - 0.5) * 2
                a = mix(a, tile(c, "#7f7c58"), np.maximum(step(0.88, 0.96, vein) * 0.5, step(w - 0.016, w - 0.010, e * w) * 0.8))
                a = mix(a, tile(c, "#8a4a2a"), step(0.80, 0.82, t) * step(0.93, 0.91, t) * (c.q[:, 0] * s > 0))
                return plain(c, a, 0.3, edgy=0.0)
            out.append(leaf(p, 0.098, (0, 0, 1), cup=0.1, keel=0.0, profile=[0.35, 0.70, 0.90, 1.0, 0.85, 0.25], thick=0.012, lo=(4, 5), hi=(36, 90), puff=0.0, veins=6, skin=wing).on(f"wing{n}{j}").set(name="wing", ghost=True, dens=1.0, through=0.5))
    return [q.move(*-o).scale(BIG).move(*o) for q in out]


def ring_dock(textures=True):
    m = Model("ring_dock", "plants")
    b = m.bone
    b("ground", (0, 0, 0))
    b("arms", (0, 0.3, 0.0), "ground")
    b("ring", C, "ground")
    b("bud", C, "ring")
    for i, a in enumerate((-100, -54, 16, 66, 88, 140, -156)):
        b(f"leaf{i}", at(math.radians(a), R + 0.10, 0.06), "ring")
    for i, (a, k) in enumerate(TRUMPETS):
        b(f"horn{i}", at(math.radians(a), R + 0.02, 0.13), "ring")
    b("fly", PERCH + V(0, 0, 0.10), "ground")
    for s, n in ((1, "L"), (-1, "R")):
        for j, y in enumerate((-0.03, 0.10)):
            b(f"wing{n}{j}", PERCH + V(0, 0, 0.10) + V(0.045 * s, y, 0.085) * BIG, "fly")
    m.add(arms(), hoop(), trumpets(), dragonfly())
    # what is on its way, seen in `work` alone: a bud full of light that hangs in the ring, and the sepals that let it go
    for i in range(6):
        k = TAU * i / 6
        d = X * math.cos(k) + U * math.sin(k)
        t = X * -math.sin(k) + U * math.cos(k)
        p = [C + d * 0.08 - N * 0.24, C + d * 0.37 + t * 0.05 - N * 0.08, C + d * 0.46 + t * 0.16 + N * 0.18, C + d * 0.40 + t * 0.34 + N * 0.38]
        m.add(leaf(p, 0.215, [-N, norm(d - N * 0.3), d, norm(d + N * 0.2)], cup=0.5, keel=0.1, profile="petal", thick=0.022, lo=(4, 6), hi=(44, 70), puff=0.0, veins=5, skin=blade(*GREEN, rim=0.6) if i % 2 else blade("#c9b58e", "#7c6a4a", "#eadfbe", rim=0.6)).on("bud").set(name="sepal", ghost=True))
    m.add(ball(0.31, 12, 48, amber(by=lambda c: 0.1 + 0.9 * (c.N @ N.astype(np.float32)))).move(*(C + N * 0.10)).on("bud").set(name="bud", ghost=True, alone=True))
    ring_dock_motion.clips(m)
    m.build(textures)
    return m
