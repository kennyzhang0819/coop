"""The Gazer: a fly that has grown up to be one thing only, an eye. Lids of bone close over it, a ruff in the owner's colour frames
it, a swollen bag of gas bears it up, and its ribs hang open under it like a basket for whoever wants to come along."""
import math

import gazer_moves
from beasts_brush import Locks, flames, locked, strands, tile
from beasts_flies import both, membrane, wing
from brush import *
from model import Model

EYE, R = np.array((0.47, 0.0, 0.985)), 0.345
LOOK = np.array((0.80, 0.0, 0.60))      # up a little, or from above one sees none of it
RIBS = (0.20, 0.03, -0.14, -0.31)


def fold(P):
    return P * np.where(P[:, 1:2] < 0, (1, -1, 1), (1, 1, 1))


def body():
    from beasts_kit import Clay
    c = Clay(0.0095)
    f = (-1, 0, -0.1)
    c.ball((-0.02, 0, 1.01), (0.33, 0.345, 0.290), k=0.05, bone="body", flow=f, tag="trunk")
    c.ball((0.26, 0, 0.98), (0.19, 0.335, 0.325), k=0.05, bone="body", flow=f, tag="trunk")
    for i, (x, r, z) in enumerate(((-0.38, 0.350, 1.035), (-0.55, 0.425, 1.060), (-0.72, 0.405, 1.045), (-0.88, 0.300, 1.000), (-1.00, 0.160, 0.945))):
        c.ball((x, 0, z), (0.150, r, r * 0.90), k=0.035, bone="bag" if i < 3 else "bag2", flow=f, tag="bag")
    for i, x in enumerate((0.16, 0.0, -0.17)):
        c.tube([(x, 0.18, 0.80), (x + 0.02, 0.30, 0.72)], [0.060, 0.040], k=0.04, bone="body", flow=(0, 0, -1), sides=True, tag="trunk")
    c.ball(EYE, R * 0.93, k=0.02, bone="body", cut=True)
    return c.fire()


def eye_skin(c):
    """White it is not: facets like honey, in them one iris, as all its eyes looked the same way at last."""
    q = (c.P - EYE) / R
    look = norm(LOOK[None])[0]
    s = np.array((0, 1.0, 0))
    w = np.cross(look, s)
    x, y, z = q @ s, q @ w, q @ look
    a = np.arctan2(np.hypot(x, y), z)
    # six-sided facets
    u, v = np.arctan2(x, z) * 7.5, np.arctan2(y, z) * 7.5
    best = np.full(c.n, 9.0)
    second = np.full(c.n, 9.0)
    for ox in (0.0, 0.5):
        gx, gy = np.round(u - ox), np.round((v / 0.866 - ox * 2) / 2) * 2 + ox * 2
        for dx in (-1, 0, 1):
            for dy in (-2, 0, 2):
                d = np.hypot(u - (gx + dx + ox), v - (gy + dy) * 0.866)
                second = np.where(d < best, best, np.minimum(second, d))
                best = np.minimum(best, d)
    line = step(0.13, 0.05, second - best)
    col = mix(tile("#8a3a22", c.n), tile("#c46a2a", c.n), step(1.25, 0.60, a))
    col = mix(col, tile("#4a1a18", c.n), line * step(0.60, 0.66, a))
    col = mix(col, tile("#1a0e12", c.n), step(0.69, 0.66, a))
    col = mix(col, tile("#f2a51e", c.n), step(0.60, 0.575, a))
    ray = 0.5 + 0.5 * np.sin(np.arctan2(y, x) * 18 + 2 * np.sin(np.arctan2(y, x) * 5))
    col = mix(col, tile("#ffe58a", c.n), step(0.47, 0.34, a + 0.05 * ray))
    col = mix(col, tile("#160a0c", c.n), step(1.0, 0.90, np.hypot(x / 0.115, y / 0.300)))
    spark = step(0.085, 0.060, np.hypot(x + 0.17, y + 0.20 * np.sign(w[2] or 1)))
    col = mix(col, np.ones((c.n, 3), np.float32), spark)
    d = paint.plain(c, col, 0.4, 0.0, 0.0, edgy=0.0)
    shine = step(0.62, 0.58, a) * (1 - step(1.0, 0.90, np.hypot(x / 0.115, y / 0.300)))
    d["emit"] = np.maximum(np.maximum(shine * 0.85, 0.16 * (1 - line) * step(0.60, 0.70, a)), spark).astype(np.float32)
    return d


def coat(P):
    """Dark velvet before, behind it a bag in bands: umber, the owner's, and a thin pale one between."""
    q = fold(P)
    x, y, z = q.T
    n = len(P)
    t = lambda c: tile(c, n)
    wob = 0.012 * np.sin(y * 15 + z * 9)
    a = mix(t("#3b3437"), t("#5a4f4c"), step(0.80, 1.10, z + wob))
    a = mix(a, t("#8b7d6c"), step(0.84, 0.74, z + wob) * step(-0.28, -0.20, x))
    bag = step(-0.285, -0.300, x + wob)
    # how far down the bag's side, 0 the ridge, 1 the belly's middle; folds run along it like a pumpkin's
    down = np.arctan2(y, (z - 0.99) * 1.05) / math.pi
    fold_ = np.abs(((down * 9) % 1) - 0.5) * 2
    b = mix(t("#54433a"), t("#7a6350"), step(0.15, 0.7, 1 - fold_))
    hem = 0.395 + 0.06 * np.abs(np.sin((x + 0.30) * 11.5)) - 0.30 * step(-0.78, -1.06, x)
    team = bag * step(hem + 0.008, hem - 0.008, down) * step(-0.335, -0.350, x)
    edge = step(0.040, 0.030, np.abs(down - hem - 0.028))
    b = mix(b, t("#c9b48e"), edge)
    b = mix(b, t("#a8967c"), step(0.66, 0.78, down + wob))
    # pairs of false eyes, smaller and smaller toward the end
    for cx, cd, r in ((-0.48, 0.20, 0.088), (-0.68, 0.19, 0.068), (-0.84, 0.17, 0.048)):
        d = np.hypot(x - cx, (down - cd) * 1.15)
        on = step(r + 0.008, r - 0.004, d)
        team = team * (1 - on)
        b = mix(b, t("#2c2122"), on)
        b = mix(b, t("#e3c98c"), step(r * 0.78, r * 0.66, d))
        b = mix(b, t("#2c2122"), step(r * 0.34, r * 0.22, d))
    a = mix(a, b, bag)
    a = mix(a, t((0.45, 0.44, 0.46)) * (1.16 - 0.30 * step(0.35, 0.95, fold_))[:, None], team)
    return a, team


def lid(upper):
    """Half a shell of bone over the eye, thick at its edge."""
    from shapes import sheet
    look = norm(LOOK[None])[0]
    s = np.array((0, 1.0, 0))
    up = np.cross(look, s)
    up = up if up[2] > 0 else -up

    def fn(u, v):
        az = (u - 0.5) * 2 * 1.42
        # from the lid's edge over the eye to the brow
        el = (0.66 + v * 0.95) if upper else -(0.72 + v * 0.62)
        el = el - (0.30 if upper else -0.22) * np.abs(az / 1.42) ** 2.2 * (1 - v)
        d = np.cos(el)[..., None] * (np.cos(az)[..., None] * look + np.sin(az)[..., None] * s) + np.sin(el)[..., None] * up
        return EYE + d * (R * (1.075 + 0.05 * np.exp(-(v / 0.12) ** 2)))[..., None]
    return sheet(fn, (13, 5), (100, 50), 0.030, None)


def gazer(textures=True):
    from beasts_kit import egg, horn
    from shapes import ball, limb
    m = Model("gazer", "beasts", ground=False)
    b = m.bone
    b("body", (-0.02, 0, 1.00))
    b("eye", tuple(EYE), "body")
    b("lid", tuple(EYE), "body")
    b("lid2", tuple(EYE), "body")
    b("bag", (-0.32, 0, 1.03), "body")
    b("bag2", (-0.80, 0, 1.00), "bag")
    b("trunk", (0.40, 0, 0.690), "body")
    b("trunk2", (0.50, 0, 0.520), "trunk")
    b("tip", (0.585, 0, 0.400), "trunk2")
    b("wing.L", (-0.06, 0.20, 1.235), "body")
    b("wing2.L", (-0.40, 0.84, 1.300), "wing.L")
    for i, x in enumerate(RIBS):
        b(f"rib{i}.L", (x, 0.235, 0.80), "body")
    for i, x in enumerate((0.18, 0.02, -0.15)):
        b(f"leg{i}.L", (x + 0.02, 0.30, 0.72), "body")
        b(f"foot{i}.L", (x + 0.06, 0.52, 0.66), f"leg{i}.L")
    c = body()
    locks = Locks(c, 300, 0.145, 0.060, lambda P, N: step(-0.24, -0.16, P[:, 0]), 4)

    def skin(t):
        a, team = coat(t.P)
        d = paint.plain(t, a, 0.9, 0.0, 0.0, edgy=0.6)
        d["team"] = team.astype(np.float32)
        # seams where the gas presses out
        return d
    m.add(both(c.part(1900, [locked(skin, locks, lambda P, N: step(-0.28, -0.22, P[:, 0]), root=0.72, tip=1.3)], off=0.003, regions=c.cuts)))
    m.add(ball(R, 14, 48, eye_skin).move(*EYE).on("eye").set(dens=1.5, ghost=True))
    bony = lambda long, a="#5a4b45", b_="#ada08a", t_="#dcd0b6": (lambda t: paint.plain(t, mix(mix(tile(a, t.n), tile(b_, t.n), step(0.08, 0.20, t.q[:, 0] / long)), tile(t_, t.n), step(0.62, 0.72, t.q[:, 0] / long)), 0.8, 0.0, 0.0, edgy=0.8))

    def lid_skin(t):
        v = (t.q[:, 1] - t.q[:, 1].min()) / np.ptp(t.q[:, 1])
        u = (t.q[:, 0] - t.q[:, 0].min()) / np.ptp(t.q[:, 0]) - 0.5
        a = mix(tile("#d6c9ae", t.n), tile("#a89a84", t.n), step(0.14, 0.20, v))
        a = mix(a, tile("#6b5b50", t.n), step(0.72, 0.90, v + 0.05 * np.sin(u * 40)))
        k = step(0.012, 0.005, np.abs(u - 0.16 - 0.10 * v - 0.012 * np.sin(v * 30))) * step(0.1, 0.16, v)
        a = mix(a, tile("#4a3a36", t.n), k * 0.8)
        a = mix(a, tile("#4a3a36", t.n), (t.q[:, 2] < -0.5).astype(np.float32))
        return paint.plain(t, a, 0.8, 0.0, 0.0, edgy=0.9)
    for up in (True, False):
        p = lid(up)
        p.skins = [lid_skin]
        m.add(p.on("lid" if up else "lid2").set(dens=1.1, ghost=True))
    # three horns on the brow, a saw of small ones along the bag
    for y, h in ((0.0, 0.22), (0.17, 0.17)):
        look = norm(LOOK[None])[0]
        d = norm(np.array([[-0.10, y * 2.2, 1.0]]))[0]
        at = EYE + d * R * 1.07
        p = horn([at - d * 0.03, at + d * h * 0.5 + (-0.02, 0, 0), at + d * h + (-0.10, 0, 0)], 0.045, bony(h * 1.3), (6, 4), (22, 26), rings=0.002).on("lid")
        m.add(p if y == 0 else both(p))
    for x in (-0.40, -0.58, -0.76, -0.91):
        at = c.onto(np.array([[x, 0, 1.6]]), 0.0, 6)[0] * (1, 0, 1)
        m.add(horn([at - (0, 0, 0.03), at + (-0.02, 0, 0.055), at + (-0.07, 0, 0.100)], 0.032, bony(0.12), (5, 4), (16, 20)).on("bag" if x > -0.85 else "bag2"))
    # the basket
    for i, x in enumerate(RIBS):
        w = 0.39 - 0.03 * i
        path = [(x, 0.20, 0.86), (x + 0.01, w, 0.68), (x + 0.02, w * 0.92, 0.46), (x + 0.03, 0.10, 0.285 + 0.02 * i)]
        m.add(both(horn(path, 0.034 - 0.002 * i, bony(0.80, t_="#cfc3aa"), (6, 7), (24, 50), rings=0.002, flat=0.8, blunt=2.6).on(f"rib{i}.L").set(dens=0.9)))
    # a trunk to spit with
    def hosed(t):
        s = t.q[:, 0]
        a = mix(tile("#4b3d3b", t.n), tile("#7a655a", t.n), step(0.35, 0.65, np.abs(np.sin(s * 42))))
        return paint.plain(t, mix(a, tile("#a5483e", t.n), step(0.325, 0.345, s)), 0.8, 0.0, 0.0, edgy=0.5)
    q = limb([(0.37, 0, 0.74), (0.43, 0, 0.62), (0.50, 0, 0.51), (0.595, 0, 0.395)], [0.060, 0.048, 0.040, 0.052], (8, 8), (30, 60), hosed, up=(0, 1, 0), caps=(False, True), bump=lambda u, v: 0.005 * np.abs(np.sin(v * 24)))
    q.bone = lambda P: (lambda k: {"trunk": 1 - k, "trunk2": k})(step(0.57, 0.48, P[:, 2]))
    m.add(q)
    # legs, folded under, hooks at their ends
    chitin = lambda t: paint.plain(t, mix(tile("#2e2729", t.n), tile("#55473f", t.n), step(0.3, 0.7, np.abs(np.sin(t.q[:, 0] * 30)))), 0.8, 0.0, 0.0, edgy=0.6)
    for i, x in enumerate((0.18, 0.02, -0.15)):
        m.add(both(limb([(x, 0.26, 0.74), (x + 0.03, 0.42, 0.72), (x + 0.06, 0.53, 0.66)], [0.036, 0.030, 0.024], (5, 4), (16, 24), chitin).on(f"leg{i}.L"),
                   limb([(x + 0.06, 0.525, 0.67), (x + 0.02, 0.56, 0.52), (x - 0.03, 0.53, 0.38)], [0.026, 0.020, 0.013], (5, 4), (16, 24), chitin).on(f"foot{i}.L"),
                   horn([(x - 0.03, 0.53, 0.39), (x - 0.03, 0.51, 0.32), (x + 0.03, 0.48, 0.29)], 0.016, bony(0.1), (4, 3), (12, 12)).on(f"foot{i}.L")))
    w = wing((-0.06, 0.20, 1.235), (-0.66, 1.18, 1.34), (0.06, 0.13, 0.16, 0.14, 0.03), (0.06, 0.16, 0.25, 0.23, 0.05), membrane("#b4aca2", "#7d7068", "#3a3034", veins=5, team=0.70), ("wing.L", "wing2.L"), lo=(8, 12))
    m.add(both(w.set(dens=1.1, through=0.4, ghost=True)))
    ruff = []
    for k in range(7):
        a = 0.42 * k
        o = np.array((0.15, math.sin(a), math.cos(a)))
        at = c.onto((np.array((0.27, 0, 0.985)) + o * (0, 0.45, 0.45))[None], 0.0, 5)[0]
        at[1] = 0 if k == 0 else at[1]
        ruff.append((tuple(at), (-0.80, 0.62 * math.sin(a), 0.62 * math.cos(a) + 0.05), 0.36 - 0.02 * k, 0.185, tuple(o), "body"))
    m.add(flames(ruff, strands("#a0a0a0", team=1.0, tip=1.7, root=0.40), "ruff", hook=0.12, lo=(4, 6), side=0.55))
    gazer_moves.clips(m)
    m.build(textures)
    return m
