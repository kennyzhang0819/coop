"""The Milk Den: a comb hangs in a cage of ribs and gives, drop by drop; round the bowl lie those it is for, and think of nothing else.
Bibs and the cloth over the comb are the owner's."""
import math

import milk_den_moves
from beasts_brush import tile
from beasts_flies import both, globe, sheet, spline
from beasts_houses import dyed, ivory, low, ring_of, rock, wood
from brush import *
from scipy.spatial import cKDTree

COMB, R = np.array((0.0, 0.0, 1.62)), np.array((0.56, 0.56, 0.60))
GRUBS = ((12, 1.0), (-48, 0.94), (72, 0.97), (-108, 1.03), (132, 0.95))      # where each lies, how large it is
RIBS = (103, 166, -78, -142)      # none toward the camera
MILK = 0.47


def milk_den(textures=True):
    from beasts_kit import Clay, Facing, horn
    from shapes import limb, loft
    m = Facing("milk_den", "beasts")
    b = m.bone
    b("base", (0, 0, 0))
    b("cage", (0, 0, 0.1), "base")
    b("comb", tuple(COMB + (0, 0, 0.62)), "cage")
    b("cloth", tuple(COMB + (0, 0, 0.55)), "comb")
    b("drop", tuple(COMB - (0, 0, 0.74)), "comb")
    b("milk", (0, 0, MILK), "base")
    b("ring", (0, 0, MILK + 0.012), "milk")
    b("tip", (0, 0, 1.0), "base")
    for i, (a, k) in enumerate(GRUBS):
        t = math.radians(a)
        o = np.array((math.cos(t), math.sin(t), 0))
        b(f"grub{i}", tuple(o * 1.20 + (0, 0, 0.10)), "base")
        b(f"neck{i}", tuple(o * 1.06 + (0, 0, 0.46)), f"grub{i}")
        b(f"head{i}", tuple(o * 0.92 + (0, 0, 0.62)), f"neck{i}")
    c = Clay(0.022)
    for k, (x, y, s, h) in enumerate(((1.06, 0.58, 0.30, 0.16), (0.52, 1.10, 0.26, 0.15), (-0.20, 1.18, 0.30, 0.20), (-0.86, 0.88, 0.32, 0.26), (-1.18, 0.28, 0.30, 0.30), (0.0, 0.0, 1.02, 0.10))):
        c.stone((x, y, h * 0.3), (s, s, h), 90 + k, k=0.03, bone="base", tag="s", sides=y > 0)
    c.fire()
    m.add(both(c.part(800, [rock(5, 0.58)], off=0.004, regions=c.cuts).warp(low)))

    # the bowl: half an egg of something
    DISH = np.array([(0.004, 0.08), (0.34, 0.10), (0.66, 0.26), (0.82, 0.50), (0.86, 0.585), (0.80, 0.600), (0.72, 0.49), (0.45, 0.26), (0.004, 0.20)])

    def dish(u, v):
        q = spline(np.column_stack([DISH, np.zeros(len(DISH))]), v)
        a = 2 * np.pi * u
        chip = 0.045 * np.maximum(0, np.sin(5 * a + 1) * np.sin(11 * a)) * step(0.45, 0.56, q[..., 1])
        r = np.maximum(q[..., 0], 0.003)
        return np.stack([r * np.cos(a), r * np.sin(a), q[..., 1] - chip], -1)

    def shell(t):
        r = np.hypot(t.P[:, 0], t.P[:, 1])
        n = paint.noise(t.P, 0.16, 1, 4)
        a = mix(tile("#6a5a4a", t.n), tile("#9a8a72", t.n), step(0.15, 0.35, t.P[:, 2]))
        a = mix(a, tile("#5a4436", t.n), step(0.62, 0.68, n) * step(0.5, 0.6, r))
        a = mix(a, tile("#c6baa0", t.n), step(0.53, 0.56, t.P[:, 2]))
        return paint.plain(t, a, 0.9, 0.0, 0.0, edgy=0.8)
    m.add(loft(dish, (22, 10), (130, 90), shell).on("base").set(soft=50))

    def cream(t):
        r = np.hypot(t.P[:, 0], t.P[:, 1])
        a = mix(tile("#cfc4ac", t.n), tile("#ded6c2", t.n), step(0.66, 0.60, r + 0.03 * np.sin(np.arctan2(t.P[:, 1], t.P[:, 0]) * 7)))
        d = paint.plain(t, a, 0.4, 0.0, 0.0, edgy=0.0)
        d["emit"][:] = 0.10
        return d
    m.add(sheet(lambda u, v: np.stack([0.735 * v * np.cos(2 * np.pi * u), 0.735 * v * np.sin(2 * np.pi * u), MILK + 0 * u], -1), (18, 2), (90, 30), 0.02, cream).on("milk").set(ghost=True))
    white = lambda t: (lambda d: (d["emit"].__setitem__(slice(None), 0.35), d)[1])(paint.plain(t, tile("#efe9d8", t.n), 0.4, 0.0, 0.0, edgy=0.0))
    m.add(limb(ring_of((0, 0, MILK + 0.012), 0.16, 15), [(0.020, 0.008)] * 15, (4, 14), (10, 60), white, up=(0, 0, 1)).on("ring").set(ghost=True))
    m.add(globe((0.045, 0.045, 0.065), (9, 6), (24, 18), white).move(*(COMB - (0, 0, 0.74))).on("drop").set(ghost=True))

    # the comb
    CELLS = _combs(3)
    tree = cKDTree(CELLS)
    kind = (np.sin((np.arange(len(CELLS)) + 0.5) * 78.233) * 43758.5453) % 1

    def wax(t):
        q = norm((t.P - COMB) / R)
        d, i = tree.query(q, k=2)
        wall = (d[:, 1] - d[:, 0]) / 0.215
        who = kind[i[:, 0]]
        a = mix(tile("#6a4a2c", t.n), tile("#80603c", t.n), step(-0.5, 0.2, q[:, 2]))
        a = mix(a, tile("#a88a5e", t.n), step(0.22, 0.10, wall) * step(-0.3, 0.3, q[:, 2] + 0.4))
        in_ = step(0.24, 0.34, wall)
        full, empty = in_ * (who > 0.86), in_ * (who < 0.14)
        a = mix(a, tile("#8c6a46", t.n), in_ * (1 - (who > 0.86) - (who < 0.14)))
        a = mix(a, tile("#33221a", t.n), empty)
        a = mix(a, tile("#d9a850", t.n), full)
        a = mix(a, tile("#f6dc98", t.n), full * step(0.62, 0.72, wall))
        e = paint.plain(t, a, 0.8, 0.0, 0.0, edgy=0.4)
        e["emit"] = (0.55 * full).astype(np.float32)
        e["h"] += 0.02 * step(0.34, 0.15, wall) - 0.01 * in_
        return e
    m.add(globe(tuple(R), (20, 13), (150, 110), wax).move(*COMB).on("comb").set(ghost=True, dens=1.5))
    teat = lambda t: paint.plain(t, mix(tile("#8a5a48", t.n), tile("#c09078", t.n), step(0.0, 0.3, t.N[:, 2] + 0.4)), 0.8, 0.0, 0.0, edgy=0.3)
    for x, y, l in ((0, 0, 0.20), (0.18, 0.10, 0.12), (-0.10, 0.18, 0.11), (-0.12, -0.16, 0.12)):
        m.add(horn([COMB + (x, y, -0.50), COMB + (x * 1.1, y * 1.1, -0.54 - l * 0.6), COMB + (x * 1.1, y * 1.1, -0.54 - l)], 0.075 if l > 0.15 else 0.050, teat, (7, 5), (22, 24), blunt=3.5).on("comb"))

    # cage
    for j, a in enumerate(RIBS):
        t = math.radians(a)
        o = np.array((math.cos(t), math.sin(t), 0))
        m.add(horn([o * 1.20 + (0, 0, 0.02), o * 1.30 + (0, 0, 0.62), o * 1.16 + (0, 0, 1.40), o * 0.74 + (0, 0, 2.06), o * 0.12 + (0, 0, 2.38)], 0.100, ivory(2.7), (7, 10), (30, 90), flat=0.8, blunt=2.8).on("cage").set(dens=0.8))
    m.add(globe((0.17, 0.17, 0.12), (9, 6), (26, 20), wood("#3a281c", "#6a4a30")).move(0, 0, 2.34).on("cage"), limb([COMB + (0, 0, 0.55), (0, 0, 2.32)], [0.07, 0.06], (6, 3), (18, 20), wood(), up=(1, 0, 0)).on("cage"))

    def cloth(u, v):
        a = 2 * np.pi * u
        tooth = 0.10 * (0.5 + 0.5 * np.cos(a * 7))
        p = np.pi * (0.03 + 0.28 * v) + tooth * step(0.5, 1.0, v)
        q = COMB + np.stack([np.sin(p) * np.cos(a), np.sin(p) * np.sin(a), np.cos(p)], -1) * (R + 0.030)
        return q
    m.add(sheet(cloth, (28, 4), (170, 40), 0.014, dyed()).on("cloth").set(ghost=True))

    # those it is for
    def grub(t):
        s = t.q[:, 0]
        ring = np.abs(np.sin(s * 17))
        a = mix(tile("#a07c60", t.n), tile("#cbb092", t.n), step(0.22, 0.42, ring))
        a = mix(a, tile("#ddcbb0", t.n), step(0.70, 0.85, ring) * step(0.1, 0.4, t.N[:, 2]))
        return paint.plain(t, a, 0.8, 0.0, 0.0, edgy=0.3)
    for i, (a, k_) in enumerate(GRUBS):
        t = math.radians(a)
        o, s = np.array((math.cos(t), math.sin(t), 0)), np.array((-math.sin(t), math.cos(t), 0))
        z = np.array((0, 0, 1.0))
        side = 0.16 * (-1) ** i
        path = np.array([o * 1.10 + s * side * 2.1 + z * 0.10, o * 1.27 + s * side * 1.3 + z * 0.15, o * 1.24 + z * 0.28, o * 1.07 + z * 0.49, o * 0.93 + z * 0.61])
        p = limb(path, [0.055, 0.150 * k_, 0.185 * k_, 0.165 * k_, 0.120 * k_], (9, 9), (34, 70), grub, up=tuple(s), bump=lambda u, v: 0.012 * np.abs(np.sin(v * 15)))
        p.bone = _between(i, o)
        m.add(p.set(ghost=True))
        at = o * 0.84 + z * 0.645
        M = np.stack([-o, -s, z], 1)      # its own front looks at the milk

        def face(t_, at=at, M=M):
            q = (t_.P - at) @ M
            f = q / (0.155, 0.150, 0.135)
            a_ = mix(tile("#7a5240", t_.n), tile("#a5765a", t_.n), step(-0.1, 0.3, f[:, 2]))
            a_ = mix(a_, tile("#c39478", t_.n), step(0.30, 0.22, np.hypot(np.abs(f[:, 1]) - 0.62, f[:, 2] + 0.25)) * (f[:, 0] > 0))
            eye = np.hypot(np.abs(f[:, 1]) - 0.40, (f[:, 2] - 0.28) * 0.9) + 9 * (f[:, 0] < 0)
            a_ = mix(a_, tile("#1c1214", t_.n), step(0.27, 0.21, eye))
            glint = np.hypot(np.abs(f[:, 1]) - 0.34, f[:, 2] - 0.38) + 9 * (f[:, 0] < 0)
            a_ = mix(a_, tile("#fff6e0", t_.n), step(0.10, 0.06, glint))
            a_ = mix(a_, tile("#e8e0cc", t_.n), step(0.30, 0.20, np.hypot(f[:, 1] * 0.8, f[:, 2] + 0.52)) * (f[:, 0] > 0.3))      # a beard of milk
            return paint.plain(t_, a_, 0.6, 0.0, 0.0, edgy=0.0)
        g = globe((0.155, 0.150, 0.135), (13, 9), (50, 36), face).basis(tuple(-o), tuple(-s), (0, 0, 1), tuple(at)).on(f"head{i}").set(ghost=True, dens=1.6)
        m.add(g)
        for d in (1, -1):
            m.add(horn([at + s * 0.05 * d + z * 0.11, at + s * 0.10 * d + z * 0.21 + o * 0.02, at + s * 0.15 * d + z * 0.24 - o * 0.03], 0.016, wood("#4a3028", "#7a5240"), (4, 3), (12, 14), blunt=5.0).on(f"head{i}"))

        def bib(u, v, o=o, s=s, k_=k_):
            w = 0.150 * np.sqrt(np.clip(1 - (0.15 + 0.80 * v) ** 4, 0, 1)) + 0.02
            x = (u - 0.5) * 2
            r = 0.93 + 0.03 * np.sin(v * 3) + 0.10 * v - 0.045 * (1 - x ** 2)
            return o * (r[..., None] + 0.205 * (1 - 0.5 * v)[..., None] * 1.0) * 1.0 + s * (x * w * 1.25)[..., None] + z * (0.70 - 0.05 * x ** 2 - 0.06 - 0.20 * v)[..., None]
        m.add(sheet(bib, (4, 4), (34, 34), 0.012, dyed()).on(f"neck{i}").set(ghost=True))
    milk_den_moves.clips(m)
    m.build(textures)
    return m


def _combs(n):
    """Middles of six-sided cells on a ball: the points of an icosahedron, each side cut in n."""
    g = (1 + 5 ** 0.5) / 2
    V = norm(np.array([(s, t * g, 0) for s in (1, -1) for t in (1, -1)] + [(0, s, t * g) for s in (1, -1) for t in (1, -1)] + [(t * g, 0, s) for s in (1, -1) for t in (1, -1)], float))
    near = lambda a, b: np.linalg.norm(V[a] - V[b]) < 1.1
    P = [norm((V[a] * i + V[b] * j + V[c] * (n - i - j))[None])[0]
         for a in range(12) for b in range(a) for c in range(b) if near(a, b) and near(b, c) and near(a, c) for i in range(n + 1) for j in range(n + 1 - i)]
    return np.unique(np.round(P, 6), axis=0)


def _between(i, o):
    def w(P):
        q = step(1.24, 1.10, P @ o) * step(0.28, 0.44, P[:, 2])
        return {f"grub{i}": 1 - q, f"neck{i}": q}
    return w
