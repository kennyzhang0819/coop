"""The Bloomwood: the hall. A tree as pale as old silver whose roots hold the whole plot; in its breast a heart-shaped door with
the light of a hearth in it; over it five clouds of blossom. The gate looks along -y, toward the camera."""
import model
from model import *
from paint import *
from plants_kit import *
from shapes import *

C, N = V(0, -0.86, 1.36), norm(V(0, -0.90, 0.44))      # the door: its middle, and where it looks
X, U = V(1, 0, 0), norm(np.cross(V(0, -0.90, 0.44), V(1, 0, 0))) * -1
U = U * np.sign(U[2])
HEART = np.array([(0, -0.74), (0.30, -0.42), (0.55, -0.02), (0.58, 0.32), (0.38, 0.55), (0.13, 0.50), (0, 0.34), (-0.13, 0.50), (-0.38, 0.55), (-0.58, 0.32), (-0.55, -0.02), (-0.30, -0.42)])
CROWNS = [("crown0", V(0, 0.72, 3.28), 1.32, 0.80, 130, V(0, 0.45, 2.5)), ("crown1", V(-1.50, 0.22, 2.62), 0.74, 0.46, 60, V(-0.75, 0.15, 2.05)), ("crown2", V(1.52, 0.30, 2.78), 0.78, 0.48, 60, V(0.75, 0.15, 2.05)),
          ("crown3", V(-1.05, 1.52, 2.42), 0.76, 0.46, 50, V(-0.5, 0.9, 1.9)), ("crown4", V(1.02, 1.56, 2.30), 0.74, 0.44, 50, V(0.5, 0.9, 1.9))]
LAMPS = [("L", V(1.02, -1.40, 2.10)), ("R", V(-1.06, -1.34, 1.98))]
SILVER = dict(col="#8b8d72", dark="#2f332a", pale="#d6d6b2")
door = lambda a, b, d=0.0: C + X * a + U * b + N * d


def silver(moss=0.9):
    return bark(moss=moss, rough=0.7, **SILVER)


def trunk():
    l = [Limb([(0, 0.05, 0.0), (0, 0.02, 0.55), (0, 0.05, 1.25), (0.03, 0.14, 1.9), (0, 0.32, 2.45), (0, 0.55, 2.95)], [1.20, 1.02, 0.86, 0.70, 0.58, 0.40], 0.045, 0.8, 0.17)]
    # buttresses that twist up into it, and run out over the plot
    for i in range(8):
        a = math.radians(22.5 + 45 * i)
        d, s = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0)
        w = (0.16, -0.20, 0.12, -0.14)[i % 4]
        far = (2.36, 2.30)[i % 2] if i not in (5, 6) else 2.30
        l.append(Limb([d * 0.62 + s * -0.25 + (0, 0, 1.75), d * 0.88 + (0, 0, 1.05), d * 1.32 + s * w * 0.6 + (0, 0, 0.56), d * 1.80 + s * w + (0, 0, 0.26), d * far + s * w * 0.4 + (0, 0, 0.05)], [0.17, 0.32, 0.27, 0.185, 0.05], 0.036, 2.5 * (-1) ** i, 0.11))
        if i % 2 == 0 or i == 3:
            p = d * 1.45 + s * w * 0.7 + V(0, 0, 0.40)
            l.append(Limb([p, p + d * 0.28 + s * 0.32 + (0, 0, -0.12), p + d * 0.52 + s * 0.62 + (0, 0, -0.35)], [0.17, 0.125, 0.03], 0.022, 3, 0.08))
    # the door's frame: two roots that rise from the threshold and curl in above
    h = [np.array([(0, -0.90), (0.34, -0.52), (0.64, -0.06), (0.70, 0.34), (0.44, 0.68), (0.12, 0.60), (0.03, 0.40)]) * (q, 1) for q in (1, -1)]
    for q, p in zip((1, -1), h):
        l.append(Limb([door(a, b, 0.02 + 0.05 * k / 6) for k, (a, b) in enumerate(p)], [0.12, 0.135, 0.145, 0.140, 0.125, 0.095, 0.04], 0.022, 5 * q, 0.07))
    for n, at, r, hh, _, base in CROWNS:
        l.append(Limb([base * V(0.5, 1, 1) + (0, 0, -0.25), base * 0.45 + at * 0.55 + (0, 0, -0.16), at + (0, 0, -0.10)], [0.34, 0.21, 0.11], 0.026, 3, 0.09))
    for s, at in LAMPS:
        q = 1 if s == "L" else -1
        l.append(Limb([(q * 0.52, -0.40, 1.80), (q * 0.82, -0.98, 2.16), at + (0, 0.06, 0.05), at + (q * 0.10, -0.02, -0.02)], [0.12, 0.075, 0.045, 0.018], 0.012, 4, 0.05))

    def cut(x):
        w = x - C
        p = np.column_stack([w @ X, w @ U])
        o = rounded(HEART, 0.10, 4)
        deep = rim_distance(p, o) * np.where(inside(p, o), 1, -1)
        return np.maximum(0.004 - x[:, 2], np.minimum(deep, w @ N + 0.34))
    return grown(l, 8600, 0.07, 0.0185, silver(), cut=cut).on("trunk").set(name="trunk", dens=0.62, reach=0.10)


def gate():
    out = []

    def hearth(c):
        w = c.P - C
        a, b = w @ X, w @ U
        r = np.hypot(a / 0.60, (b + 0.12) / 0.68)
        n = c.noise(0.16, 3, 11)
        rise = noise(np.column_stack([a, b * 0.35, np.zeros(c.n)]), 0.10, 3, 12)
        k = step(1.05, 0.10, r + 0.35 * (n - 0.5) + 0.3 * (rise - 0.5))
        col = mix(np.tile(rgb("#b8400a"), (c.n, 1)), np.tile(rgb("#ff9d1c"), (c.n, 1)), step(0.08, 0.50, k))
        col = mix(col, np.tile(rgb("#fff0ae"), (c.n, 1)), step(0.50, 0.95, k))
        d = plain(c, col, 0.5, edgy=0.0, dirt=0.0)
        d["emit"][:] = 0.95
        return d
    p = plate([tuple(q * 1.08) for q in HEART], 0.05, corner=0.10, rim=0.02, lo=0.22, hi=0.03, bulge=0.06, skin=hearth, back=False)
    out.append(p.basis(X, U, N, C - N * 0.30).on("heart").set(name="hearth", dens=1.1, alone=True))
    # bars of root across it, as a lattice that grew
    t = lambda *q: [door(a, b, d) for a, b, d in q]
    for path, r in ((t((0.0, -0.80, -0.06), (0.03, -0.30, -0.12), (-0.10, 0.10, -0.12), (-0.34, 0.50, -0.06)), 0.052), (t((0.02, -0.35, -0.12), (0.16, 0.02, -0.12), (0.36, 0.50, -0.06)), 0.044), (t((-0.08, 0.06, -0.12), (0.02, 0.30, -0.10), (0.0, 0.46, -0.05)), 0.034)):
        out.append(limb(path, [r * 1.2, r, r * 0.8, r * 0.9][:len(path)], (6, 7), (30, 80), lambda c: bark(**SILVER)(_ropes(c))).on("trunk").set(name="lattice", alone=True))
    # a threshold of three steps, each a shelf of polished wood
    for k in range(3):
        y, z, w = -1.30 - 0.27 * k, 0.36 - 0.13 * k, 0.50 + 0.10 * k
        o = [(w * math.sin(a), -0.30 * math.cos(a)) for a in np.linspace(-math.pi / 2, math.pi / 2, 9)] + [(w * 0.9, 0.16), (-w * 0.9, 0.16)]
        s = plate(o, 0.13, corner=0.03, rim=0.022, lo=0.24, hi=0.03, skin=rings(), back=False)
        out.append(s.move(0, y, z).on("trunk").set(name="step", dens=0.9))
    return out


def _ropes(c):
    c.q = np.column_stack([np.abs(np.sin(c.q[:, 2] * TAU * 2 + c.q[:, 0] * 9)) ** 0.6, c.q[:, 0], np.zeros(c.n)])
    return c


def rings():
    def skin(c):
        r = np.hypot(c.q[:, 0], (c.q[:, 1] - 0.3) * 1.5)
        g = 0.5 + 0.5 * np.sin(r * 62 + 3 * c.noise(0.2, 2, 8))
        e = step(0.035, 0.028, c.rim)
        col = mix(np.tile(rgb("#6f5230"), (c.n, 1)), np.tile(rgb("#b48d55"), (c.n, 1)), g * 0.55 + 0.4 * c.noise(0.12, 3, 9))
        d = plain(c, mix(col, np.tile(rgb("#dcc08a"), (c.n, 1)), e), 0.55, 0.0, 0.5, edge="#f0dcb0", edgy=0.6)
        d["h"] = 0.003 * g + 0.004 * e
        return d
    return skin


def crowns():
    pale = [leafy("#d88fa0", "#6d2f4a", "#f3c6c8", rim=0.3, rough=0.7), leafy("#e6aab0", "#8a4660", "#f8d6d0", rim=0.3, rough=0.7), leafy("#c06c86", "#5a243e", "#eab0b8", rim=0.3, rough=0.7), leafy("#dd9ca8", "#7a3a55", "#f3c6c8", rim=0.3, rough=0.7),
            leafy("#4f8a58", "#1f4a3c", "#a3c878")]
    out = []
    for k, (n, at, r, h, many, _) in enumerate(CROWNS):
        ps = cushion(at, r, h, many, rim=(26, 17, 17, 16, 16)[k], leaf_=(0.36, 0.30, 0.30, 0.30, 0.30)[k], seed_=k + 11, tilt=((0, -0.16, 1), (-0.22, -0.12, 1), (0.22, -0.10, 1), (-0.15, 0.2, 1), (0.15, 0.2, 1))[k], lo=(20, 8) if k == 0 else (14, 6), skins=pale, under="#7a3a55")
        ps[0].dens = 1.0
        for p in ps:       # the map's sun bleaches what is pale
            p.shade = 0.78
        # the owner's flowers, large
        spots = [((-1.57, 0.52, 0.50), (0.35, 0.80, 0.32), (2.9, 0.75, 0.34)), ((-1.8, 0.45, 0.32),), ((-1.2, 0.45, 0.33),), ((2.3, 0.6, 0.28),), ((0.9, 0.6, 0.28),)][k]
        for a, c, w in spots:
            d = V(math.cos(a) * math.sin(c), math.sin(a) * math.sin(c), math.cos(c))
            o = d + V(0, -0.35, 0.25)
            at2 = at + d * V(r, r, h) * 1.03 + d * 0.02
            ps += blossom(at2, w, o, 7, 1.0, turn=a, lo=(5, 5), open_=0.26, heart=False)
            ps += blossom(at2 + norm(o) * w * 0.10, w * 0.62, o, 5, 1.0, turn=a + 0.4, lo=(3, 5), open_=0.50)
        out += [p.on(n) for p in ps]
    return out


def dress():
    """Between the roots a wreath of the owner's petals, green under them; two long leaves of his hang beside the door."""
    out = []
    for i in range(8):
        a = math.radians(45 * i)
        d = V(math.cos(a), math.sin(a), 0)
        if i == 6:
            continue        # the way in
        for k, off in enumerate((-0.20, 0.20)):
            e = V(math.cos(a + off), math.sin(a + off), 0)
            p = [e * 1.10 + (0, 0, 0.34), e * 1.42 + (0, 0, 0.44), e * 1.78 + (0, 0, 0.36), e * 2.12 + (0, 0, 0.30)]
            out.append(leaf(p, 0.27, [(0, 0, 1), (0, 0, 1), e * 0.3 + V(0, 0, 1), (0, 0, 1)], cup=-0.5, keel=0.1, profile="petal", thick=0.035, lo=(5, 6), hi=(48, 64), veins=6, puff=0.012, torn=(1 - 2 * k, 3 / 5) if i in (1, 4) and k == i % 2 else None, skin=leafy(team=1.0, rim=0.5)).on("trunk").set(name="petal", dens=0.75))
        p = [d * 1.0 + V(0, 0, 0.24), d * 1.45 + V(0, 0, 0.30), d * 1.95 + V(0, 0, 0.20), d * 2.30 + V(0, 0, 0.03)]
        out.append(leaf(p, 0.34, (0, 0, 1), cup=0.4, keel=0.1, profile="broad", thick=0.02, lo=(5, 5), hi=(48, 64), veins=7, puff=0.012, skin=leafy()).on("trunk").set(name="pad", dens=0.7))
    for q, s in ((1, "L"), (-1, "R")):
        top = V(q * 0.86, -0.52, 1.98)
        out.append(leaf([top + (-q * 0.12, 0.16, 0.06), top + (0, -0.06, 0.0), top + (q * 0.10, -0.22, -0.42), top + (q * 0.13, -0.38, -1.06)], 0.235, [(q * 0.2, -0.5, 1), (q * 0.3, -1, 0.5), (q * 0.3, -1, 0.2), (q * 0.3, -1, 0.3)], cup=0.6, keel=0.12, profile="long", thick=0.022,
                        lo=(5, 8), hi=(60, 90), veins=9, puff=0.012, skin=leafy(team=1.0, rim=0.6)).on(f"banner.{s}").set(name="banner", dens=0.9))
    for s, at in LAMPS:
        q = 1 if s == "L" else -1
        c = at + V(q * 0.10, -0.02, -0.40)
        out.append(vine([at + (q * 0.10, -0.02, 0.02), c * 0.5 + (at + V(q * 0.10, -0.02, 0)) * 0.5, c], 0.020, 0.016, lo=(5, 3)).on(f"lamp.{s}"))
        out.append(ball(0.145, 10, 32, sappy()).scale(0.85, 0.85, 1.25).move(*(c - (0, 0, 0.14))).on(f"lamp.{s}").set(name="lamp", dens=1.0))
        for k in range(5):
            e = V(math.cos(k * TAU / 5), math.sin(k * TAU / 5), 0)
            out.append(leaf([c + e * 0.02 + (0, 0, 0.06), c + e * 0.125 + (0, 0, -0.02), c + e * 0.150 + (0, 0, -0.18)], 0.072, [e + (0, 0, 1), e, e], cup=0.7, thick=0.012, lo=(3, 4), hi=(24, 28), veins=4, skin=leafy()).on(f"lamp.{s}"))
    # petals that are always falling
    for i in range(7):
        out.append(leaf([FALL[i] + V(-0.07, 0, 0), FALL[i], FALL[i] + V(0.07, 0, 0.012)], 0.052, (0, 0, 1), cup=0.7, profile="petal", thick=0.004, puff=0, lo=(3, 3), hi=(16, 16), veins=3, skin=leafy("#e58fa4", "#c9708a", "#f6c6cc")).on(f"fall{i}").set(ghost=True, alone=True, name="falling"))
    return out


FALL = [V(-1.55, -0.45, 2.30), V(1.60, -0.42, 2.42), (V(-0.62, -0.75, 2.75)), V(0.75, -0.68, 2.80), V(2.10, 0.55, 2.30), V(-2.05, 0.62, 2.20), V(0.15, -0.72, 2.85)]


def bloomwood(textures=True, build=True):
    m = Model("bloomwood", "plants", size=1024 if model.DRAFT else 2048)
    m.bone("trunk", (0, 0, 0))
    m.bone("heart", C - N * 0.30, "trunk")
    for n, at, r, h, _, base in CROWNS:
        m.bone(n, base, "trunk")
    for s, at in LAMPS:
        m.bone(f"lamp.{s}", at + (0.10 if s == "L" else -0.10, -0.02, 0), "trunk")
        m.bones[f"lamp.{s}"] = (tuple(at + (0.10 if s == "L" else -0.10, -0.02, 0)), "trunk")
    for q, s in ((1, "L"), (-1, "R")):
        m.bones[f"banner.{s}"] = ((q * 0.86, -0.56, 1.98), "trunk")
    for i, p in enumerate(FALL):
        m.bone(f"fall{i}", p, "trunk")
    m.add(trunk(), gate(), crowns(), dress())
    import bloomwood_moves
    bloomwood_moves.clips(m)
    if build:
        m.build(textures)
    return m
