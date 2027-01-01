"""The Mirror Court: a narcissus that has bent over its pool for so long that the one in the water no longer does all that it does. Two young
ones stand beside it and learn. Who wants to be quicker than himself comes here. The owner's are three of the long leaves."""
from model import Model
from plants_kit import chain
from plants_houses_wild import *
import mirror_court_motion

POOL, WATER = V(0, -0.42, 0.0), 0.20
R = 0.85
CREAM, CREAM_DARK, CREAM_TIP = "#ece2c2", "#aaa078", "#fff8e0"
CUP, CUP_DARK, CUP_RIM = "#bd5c30", "#7a3420", "#e59a68"
MAIN = (V(0, 0.40, 1.86), norm(V(0, -0.93, 0.34)), 1.06)
YOUNG = ((V(-1.00, 0.34, 1.22), norm(V(0.42, -0.86, 0.30)), 0.52), (V(1.02, 0.46, 1.00), norm(V(-0.45, -0.84, 0.32)), 0.46))
FEET = (V(0, 0.98, 0.16), V(-0.74, 0.74, 0.14), V(0.80, 0.80, 0.14))
LEAVES = ((-0.42, 0.98, -0.72, -0.06, 1.34, True), (0.40, 1.00, 0.78, -0.02, 1.20, True), (-1.02, 0.56, -0.38, -0.34, 0.74, False), (1.08, 0.62, 0.34, -0.50, 0.80, True), (0.06, 1.18, 0.30, 0.20, 1.10, False))


def frame(n):
    x = norm(np.cross(V(0, 0, 1) if abs(n[2]) < 0.9 else V(0, 1, 0), n))
    return x, np.cross(n, x)


def narcissus(o, n, k, bone, cols=None, flat=1.0, glow=0.0):
    """Six petals in one star and the cup in its middle; n is where it looks."""
    pale, dark, tip, cup, cup_dark, rim = cols or (CREAM, CREAM_DARK, CREAM_TIP, CUP, CUP_DARK, CUP_RIM)
    x, y = frame(n)
    at = lambda a, r, z: o + (x * np.cos(a)[..., None] + y * np.sin(a)[..., None]) * (r * k)[..., None] + n * (z * k * flat)[..., None]
    out = []

    def star(u, v):                                                                     # one piece: six loose petals gape in the coarser meshes of the game
        a = TAU * u
        k6 = a / (TAU / 6)
        off = np.abs(k6 - np.round(k6)) * 2                                             # 0 on a petal's middle, 1 between two
        far = 0.37 + 0.43 * np.clip(1 - off, 0, 1) ** 0.72
        under = (np.round(k6).astype(int) % 2) * 0.05 * np.clip(1 - off, 0, 1)
        return at(a, 0.08 + (far - 0.08) * v, 0.02 + 0.10 * np.sin(np.clip(v, 0, 1) * 2.5) - under * v - 0.045 * off * v + 0.035 * np.exp(-(off / 0.16) ** 2) * v * (1 - v))

    def silk(c):
        w = c.P - o
        q, a = np.hypot(w @ x, w @ y) / k, np.arctan2(w @ y, w @ x)
        k6 = a / (TAU / 6)
        near = np.round(k6)
        off = (k6 - near) * 2
        h = hand(c.P, 0.25, 9)
        col = mix(tile(c, dark), tile(c, pale), step(0.16, 0.42, q + 0.05 * h))
        col = mix(col, tile(c, tip), step(0.50, 0.68, q + 0.05 * h) * 0.75)
        col = col * (0.90 + 0.16 * step(-0.06, 0.06, off))[:, None]
        col = mix(col, tile(c, dark), step(0.80, 0.97, np.abs(off)) * 0.75)
        col = mix(col, tile(c, tip), step(0.020, 0.010, np.abs(off) * q * 0.52) * 0.7)
        vein = np.abs(np.abs(off) * q * 0.52 - 0.075) < 0.006
        col = mix(col, col * 0.88, vein * step(0.7, 0.6, q))
        col = np.where((c.q[:, 2] < 0)[:, None], col * 0.78, col)
        d = plain(c, col, 0.8, edge="#fff8e0", edgy=0.4)
        d["emit"] = np.full(c.n, 0.10, np.float32)
        return d
    out.append(sheet(star, (24, 4), (192, 60), 0.030 * k, silk).on(bone).set(name="star", dens=1.1, through=0.25))

    def bell(u, v):
        a = TAU * u
        r = 0.115 + 0.10 * v + 0.055 * v ** 5
        return at(a, r * (1 + 0.045 * np.sin(12 * a) * v ** 3), 0.05 + 0.30 * v)

    def orange(c):
        w = c.P - o
        h = (w @ n) / (k * flat)
        q = np.hypot(w @ x, w @ y) / k
        a = np.arctan2(w @ y, w @ x)
        c_ = mix(tile(c, cup_dark), tile(c, cup), step(0.08, 0.22, h + 0.02 * np.sin(a * 24)))
        c_ = mix(c_, tile(c, rim), step(0.285, 0.315, h + 0.015 * np.sin(a * 12)))
        d = plain(c, c_, 0.6, edge=rim, edgy=0.4)
        d["emit"] = 0.10 + glow + 0.10 * step(0.30, 0.34, h)
        return d
    out.append(sheet(bell, (16, 4) if k > 0.7 else (12, 3), (120, 40), 0.022 * k, orange).on(bone).set(name="cup", dens=1.1))

    def heart(c):
        d = plain(c, mix(tile(c, "#7a3a1a"), tile(c, AMBER_CORE), step(0.55, 0.25, np.hypot((c.P - o) @ x, (c.P - o) @ y) / (0.14 * k))), 0.5, edgy=0.0)
        d["emit"][:] = 0.55
        return d
    out.append(ball(0.125 * k, 8, 30, heart).scale(1, 1, 0.3 if flat < 1 else 1).move(*(o + n * 0.07 * k * flat)).on(bone).set(name="heart", dens=0.8, alone=True))
    return out


def pool():
    """Still water, dark as a wood at evening, with a pale rim where the sky lies on it."""
    def wet(c):
        w = c.P - POOL
        x, y = w[:, 0] / R, w[:, 1] / R
        q = np.hypot(x, y)
        h = hand(c.P, 0.5, 6)
        a = mix(tile(c, "#101915"), tile(c, "#25392c"), step(0.35, 0.95, q + 0.12 * h))
        sky = np.exp(-((np.hypot(x - 0.10, y + 0.16) - 0.86) / 0.07) ** 2) * step(-0.1, 0.5, y + 0.5 * x)
        a = mix(a, tile(c, "#b9c2a0"), step(0.35, 0.6, sky) * 0.8)
        line = np.exp(-((np.hypot(x + 0.06, y - 0.05) - 0.66) / 0.018) ** 2) * step(0.1, 0.4, -x - 0.3 * y)
        a = mix(a, tile(c, "#92a283"), step(0.4, 0.7, line) * 0.7)
        return plain(c, a, 0.15, edgy=0.0)
    out = [lathe([(-0.06, 0.0), (0.0, R * 1.03), (0.012, R * 0.96), (0.014, 0.0)], 24, 90, wet, axis="z").move(POOL[0], POOL[1], WATER).on("ground").set(name="water", dens=0.9, alone=True)]
    for i in range(2):
        ring = [V(math.cos(a), math.sin(a), 0) * 0.5 + POOL + V(0, 0, WATER + 0.030 + 0.004 * i) for a in np.linspace(0, TAU, 20, endpoint=False)]
        out.append(strap(ring, [(0, 0, 1)] * 20, 0.040, 0.010, lambda c: plain(c, tile(c, "#a9b594"), 0.3, edgy=0.0), closed=True, lo=20, hi=90).on(f"ripple{i}").set(name="ripple", ghost=True, alone=True))
    return out


def basin():
    """Roots that lie round the water like arms."""
    ring = [POOL + V(math.cos(a) * (R + 0.07), math.sin(a) * (R + 0.07), 0.13 + 0.035 * math.sin(3 * a)) for a in np.linspace(0, TAU, 17)]
    l = [Limb(ring, [0.145 + 0.02 * math.sin(2.3 * i) * (i % 16 > 0) for i in range(17)], 0.022, 1.5, 0.09, n=34), Limb([(-0.9, 0.72, 0.06), (-0.3, 0.98, 0.10), (0.3, 1.0, 0.10), (0.95, 0.78, 0.06)], [0.16, 0.24, 0.24, 0.16], 0.022, 1.5, 0.1)]
    for i, (a, far) in enumerate(((-90, 1.06), (-52, 1.28), (-128, 1.28), (-16, 1.46), (196, 1.46), (20, 1.50), (160, 1.50))):       # from the rim outward, none into the water
        a = math.radians(a)
        d, t = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0) * (-1) ** i * 0.10
        o = POOL + d * (R + 0.06)
        g = far - R - 0.06
        l.append(Limb([o + V(0, 0, 0.13), o + d * g * 0.5 + t + V(0, 0, 0.10), o + d * g + V(0, 0, 0.02)], [0.14, 0.11, 0.02], 0.022, 2.5, 0.09))
    water = lambda x: np.where(x[:, 2] > WATER - 0.05, R - 0.06 - np.hypot(x[:, 0] - POOL[0], x[:, 1] - POOL[1]), -1)
    return rootwork([(62, 0.95, 1.50, 0.14, 0.20, 0.08), (116, 0.95, 1.50, 0.14, 0.20, 0.08), (90, 0.95, 1.46, 0.13, 0.20, 0.08)], tris=2000, more=l, moss=0.12, cut=water)

def stems():
    green = lambda c: plain(c, mix(tile(c, "#35513c"), tile(c, "#7c9a5c"), step(-0.3, 0.3, np.sin(np.arctan2(c.q[:, 2], c.q[:, 1]) * 4 + 2 * hand(c.P, 0.4, 2)))), 0.7, edge="#b6c98a", edgy=0.4)
    out = []
    for i, ((o, n, k), f) in enumerate(zip((MAIN, *YOUNG), FEET)):
        b = o - n * 0.10 * k
        top = o[2] + 0.42 * k
        flat = lambda u, z: V(f[0] * (1 - u) + b[0] * u, f[1] * (1 - u) + b[1] * u, z)
        p = [f, flat(-0.10, f[2] + (top - f[2]) * 0.38), flat(-0.06, f[2] + (top - f[2]) * 0.74), flat(0.16, top - 0.05 * k), flat(0.50, top), flat(0.84, top - 0.16 * k), b]
        w = 0.5 + 0.5 * k
        out.append(limb(p, [0.145 * w, 0.120 * w, 0.100 * w, 0.090 * w, 0.085 * w, 0.090 * w, 0.14 * k], (9, 17) if k > 0.7 else (7, 13), (34, 110), green, up=(1, 0, 0)).on(chain([f"stem{i}", f"flower{i}"], [p[0], p[4], p[6]], 0.3)).set(name="stem", dens=0.8))
        # the brown paper it burst out of
        out.append(leaf([p[4] + V(0, 0.10, 0.05) * k, p[4] + V(0, -0.02, 0.15) * k, p[5] + V(0, -0.04, 0.17) * k], 0.12 * k, (0, 0.1, 1), cup=0.7, keel=0.1, profile=[0.4, 1.0, 0.7, 0.0], thick=0.02, lo=(4, 4), hi=(36, 40), puff=0.0, skin=husk()).on(f"flower{i}").set(name="sheath", dens=0.7))
    for i, (x, y, dx, dy, h, mine) in enumerate(LEAVES):
        o = V(x, y, 0.10)
        d = V(dx, dy, 0)
        side = norm(d)
        p = [o, o + d * 0.10 + V(0, 0, h * 0.50), o + d * 0.34 + V(0, 0, h * 0.86), o + d * 0.66 + V(0, 0, h * 0.99), o + d + V(0, 0, h * 0.82)]
        ups = [norm(side * 0.4 + V(0, -1, 0.1)), norm(side * 0.3 + V(0, -1, 0.3)), norm(V(0, -0.9, 0.7)), norm(side * 0.2 + V(0, -0.6, 1)), norm(side * 0.5 + V(0, -0.4, 1))]
        out.append(leaf(p, 0.205, ups, cup=0.4, keel=0.14, profile=[0.7, 0.92, 1.0, 1.0, 0.86, 0.55, 0.05], thick=0.026, lo=(5, 12), hi=(46, 130), puff=0.0, veins=4, skin=blade(team=1.0, lit=1 if x > 0 else -1) if mine else blade("#4f7350", "#2b4a38", "#9ab878")).on(f"leaf{i}").set(name="leaf", dens=0.9, through=0.25))
    return out


def mirror_court(textures=True):
    m = Model("mirror_court", "plants")
    b = m.bone
    b("ground", (0, 0, 0))
    for i, ((o, n, k), f) in enumerate(zip((MAIN, *YOUNG), FEET)):
        b(f"stem{i}", f, "ground")
        b(f"flower{i}", o - n * 0.30 * k + V(0, 0, 0.10 * k), f"stem{i}")
    b("double", POOL + V(0, 0, WATER + 0.02), "ground")
    for i in range(2):
        b(f"ripple{i}", POOL + V(0, 0, WATER + 0.030 + 0.004 * i), "ground")
    for i, (x, y, *_r) in enumerate(LEAVES):
        b(f"leaf{i}", (x, y, 0.10), "ground")
    m.add(basin(), pool(), stems())
    for i, (o, n, k) in enumerate((MAIN, *YOUNG)):
        m.add(narcissus(o, n, k, f"flower{i}"))
    m.add([p.set(ghost=True) for p in narcissus(POOL + V(0, 0, WATER + 0.045), V(0, 0, 1), 0.84, "double", ("#b4b391", "#66745a", "#d6d5b2", "#a85630", "#5f3020", "#cf8c62"), flat=0.16, glow=0.10)])
    mirror_court_motion.clips(m)
    m.build(textures)
    return m
