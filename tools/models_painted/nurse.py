"""The Nurse Bee: an old queen in ermine who drags her larder behind her, a globe of honey that shines through its skin. What she
gives away runs forward into the drop she holds under her chin."""
import math

import nurse_moves
from beasts_brush import Locks, flames, locked, strands, tile
from beasts_flies import both, globe, membrane, wing
from brush import *
from model import Model

GLOBE, RAD = np.array((-0.79, 0.0, 0.70)), np.array((0.62, 0.53, 0.50))
EYE = np.array((0.700, 0.150, 1.015))
HIPS = ((0.36, 0.20, 0.72), (0.18, 0.23, 0.70), (0.00, 0.19, 0.70))
KNEES = ((0.62, 0.55, 0.86), (0.16, 0.66, 0.84), (-0.24, 0.64, 0.84))
FEET = ((0.86, 0.66, 0.0), (0.20, 0.92, 0.0), (-0.46, 0.90, 0.0))


def fold(P):
    return P * np.where(P[:, 1:2] < 0, (1, -1, 1), (1, 1, 1))


def body():
    from beasts_kit import Clay
    c = Clay(0.0095)
    f = (-1, 0, -0.35)
    c.ball((0.20, 0, 0.84), (0.33, 0.285, 0.285), k=0.05, bone="body", flow=f, tag="chest")
    c.ball((0.38, 0, 0.90), (0.20, 0.215, 0.215), k=0.06, bone="body", flow=f, tag="chest")
    c.tube([(-0.05, 0, 0.84), (-0.20, 0, 0.83), (-0.34, 0, 0.78)], [0.150, 0.095, 0.120], k=0.04, bone="body", flow=f, tag="waist")
    c.ball((0.58, 0, 1.00), (0.165, 0.160, 0.170), k=0.03, bone="head", flow=(-0.2, 0, -1), tag="head")
    c.ball((0.68, 0, 0.90), (0.120, 0.105, 0.100), k=0.03, bone="head", flow=(-0.2, 0, -1), tag="head")
    c.ball((0.62, 0.10, 1.03), (0.085, 0.075, 0.095), k=0.03, bone="head", flow=(-0.2, 0, -1), sides=True, tag="head")
    c.ball(EYE, (0.088, 0.066, 0.112), k=0.012, bone="head", sides=True, cut=True)
    return c.fire()


def honey(c):
    """Lit from within: a dark skin at the edges, a pool of light where the sun has come through, some bubbles."""
    q = (c.P - GLOBE) / RAD
    low = q @ norm(np.array([[-0.15, 0, -1.0]]))[0]
    a = mix(tile("#6e2608", c.n), tile("#b8540c", c.n), step(0.95, 0.30, low + 0.05 * np.sin(q[:, 0] * 9)))
    a = mix(a, tile("#d9801a", c.n), step(0.52, 0.40, np.abs(low + 0.05 * np.sin(np.arctan2(q[:, 1], q[:, 0]) * 9) - 0.12)))
    a = mix(a, tile("#ffb52e", c.n), step(0.27, 0.15, np.abs(low + 0.02 * np.sin(q[:, 1] * 11) - 0.10)))
    a = mix(a, tile("#a8460c", c.n), step(0.62, 0.80, low))
    rnd = np.random.default_rng(4)
    for _ in range(26):
        p = norm(rnd.normal(0, 1, (1, 3)) * (1, 1, 0.5))[0]
        r = rnd.uniform(0.035, 0.085)
        d = np.linalg.norm(q - p, axis=1)
        a = mix(a, tile("#ffe59a", c.n), step(0.022, 0.010, np.abs(d - r)) * step(0.0, 0.3, q[:, 2] * p[2] + 0.5))
    vein = np.abs(np.sin(np.arctan2(q[:, 1], q[:, 2]) * 4 + 0.5 * np.sin(q[:, 0] * 5)))
    a = mix(a, tile("#8a3a10", c.n), step(0.055, 0.020, vein) * 0.55)
    d = paint.plain(c, a, 0.35, 0.0, 0.0, edgy=0.0)
    d["emit"] = (0.10 + 0.42 * step(0.30, 0.12, np.abs(low - 0.10))).astype(np.float32)
    return d


def bony(long, a="#5a4b45", b="#ada08a", t="#e4dac2"):
    def skin(c):
        k = c.q[:, 0] / long
        x = mix(mix(tile(a, c.n), tile(b, c.n), step(0.08, 0.20, k)), tile(t, c.n), step(0.60, 0.70, k))
        return paint.plain(c, x, 0.8, 0.0, 0.0, edgy=0.8)
    return skin


def nurse(textures=True):
    from beasts_kit import egg, horn, lock
    from shapes import limb, sheet
    m = Model("nurse", "beasts")
    b = m.bone
    b("body", (0.05, 0, 0.82))
    b("belly", (-0.26, 0, 0.80), "body")
    b("larder", tuple(GLOBE), "belly")
    b("head", (0.46, 0, 0.97), "body")
    b("crop", (0.66, 0, 0.74), "head")
    b("tip", (0.86, 0, 0.84), "head")
    b("jaw.L", (0.76, 0.070, 0.865), "head")
    b("feel.L", (0.68, 0.075, 1.15), "head")
    b("feel2.L", (0.86, 0.185, 1.33), "feel.L")
    b("wing.L", (0.10, 0.17, 1.08), "body")
    b("wing2.L", (-0.18, 0.44, 1.16), "wing.L")
    b("hind.L", (-0.02, 0.16, 1.04), "body")
    for i in range(3):
        b(f"hip{i}.L", HIPS[i], "body")
        b(f"knee{i}.L", KNEES[i], f"hip{i}.L")
        b(f"foot{i}.L", FEET[i], f"knee{i}.L")
    c = body()
    locks = Locks(c, 380, 0.165, 0.070, lambda P, N: step(0.56, 0.48, P[:, 0]) * step(-0.14, -0.06, P[:, 0]), 6)

    def coat(t):
        P = fold(t.P)
        x, y, z = P.T
        n = t.n
        a = mix(tile("#8d8170", n), tile("#c9bda6", n), step(0.72, 0.92, z))      # ermine
        head = step(0.455, 0.475, x + (z - 0.95) * 0.3)
        h = mix(tile("#3a2a26", n), tile("#6a4a38", n), step(0.95, 1.06, z + 0.3 * np.abs(y)))
        h = mix(h, tile("#a8906f", n), step(0.040, 0.028, y) * step(0.60, 0.66, x) * step(1.10, 1.06, z) * step(0.92, 0.96, z))     # a blaze
        h = mix(h, tile("#8d7558", n), step(0.90, 0.86, z) * step(0.62, 0.66, x))
        a = mix(a, h, head)
        a = mix(a, tile("#3a2a26", n), step(-0.06, -0.12, x))
        return paint.plain(t, a, 0.9, 0.0, 0.0, edgy=0.6)
    m.add(both(c.part(1900, [locked(coat, locks, lambda P, N: step(0.56, 0.50, P[:, 0]) * step(-0.14, -0.08, P[:, 0]), root=0.62, tip=1.24)], off=0.003, regions=c.cuts)))

    # the larder and the four shields on it
    m.add(globe(tuple(RAD), (20, 13), (110, 70), honey).move(*GLOBE).on("larder").set(dens=1.1))

    spans = ((0.10, 0.78, 0.98), (0.66, 1.26, 0.92), (1.14, 1.76, 0.80), (1.64, 2.28, 0.62))

    def plate_fn(a0, a1, half, lift):
        def fn(u, v):
            k = (u - 0.5) * 2
            a = a0 + (a1 - a0) * v * (1 - 0.20 * np.abs(k) ** 2.2)
            s = k * half * (0.90 + 0.10 * np.sin(np.pi * v))
            r = 1.025 + lift * v
            return GLOBE + RAD * np.stack([np.cos(a) * np.cos(s * 0.9), np.sin(s), np.sin(a) * np.cos(s)], -1) * r[..., None]
        return fn

    def plated(t):
        v = (t.q[:, 1] - t.q[:, 1].min()) / np.ptp(t.q[:, 1])
        k = np.abs((t.q[:, 0] - t.q[:, 0].min()) / np.ptp(t.q[:, 0]) - 0.5) * 2
        rim = np.maximum(step(0.80, 0.84, v + 0.03 * np.sin(k * 20)), step(0.86, 0.90, k))
        team = (1 - rim) * step(0.0, 0.02, v)
        tone = 0.86 + 0.26 * step(0.50, 0.62, v) - 0.16 * step(0.30, 0.10, v)
        line = step(0.030, 0.012, np.abs(k - 0.42 - 0.10 * v)) * step(0.05, 0.1, v)
        a = tile((0.45, 0.44, 0.46), t.n) * (tone * (1 - 0.35 * line))[:, None]
        a = mix(a, tile("#b8a283", t.n), rim)
        a = mix(a, tile("#e0d2b2", t.n), np.maximum(step(0.93, 0.955, v), step(0.955, 0.97, k)))
        under = (t.q[:, 2] < -0.5).astype(np.float32)
        a = mix(a, tile("#4a3026", t.n), under)
        d = paint.plain(t, a, 0.75, 0.0, 0.0, edgy=0.7)
        d["team"] = (team * (1 - under)).astype(np.float32)
        return d
    for i, (a0, a1, half) in enumerate(spans):
        m.add(sheet(plate_fn(a0, a1, half, 0.075), (11, 4), (110, 46), 0.022, plated).on("larder").set(dens=1.1, ghost=True))
    end = GLOBE + RAD * (-0.90, 0, -0.38)
    m.add(horn([end, end + (-0.10, 0, -0.06), end + (-0.22, 0, -0.05)], 0.055, bony(0.25, "#3a2a26", "#6a4a38", "#b8a283"), (7, 4), (24, 24)).on("larder"))

    # mantle: three rows of ermine
    rows = []
    for j, (x, n, l, w, lift) in enumerate(((0.44, 6, 0.27, 0.16, 0.10), (0.26, 6, 0.30, 0.18, 0.16), (0.08, 5, 0.27, 0.17, 0.05))):
        for k in range(n):
            a = (k + (0.5 if j == 1 else 0.0)) * 0.47
            o = np.array((0.05, math.sin(a), math.cos(a)))
            at = c.onto((np.array((x, 0, 0.86)) + o * 0.33)[None], 0.0, 6)[0]
            if k == 0 and j != 1:
                at[1] = 0
            rows.append((tuple(at), (-0.85, 0.45 * math.sin(a), 0.40 * math.cos(a) - 0.12 + lift), l, w, tuple(o), "body"))
    fur = lambda P: mix(tile("#a5987f", len(P)), tile("#cfc4ac", len(P)), step(0.7, 1.0, P[:, 2]))
    m.add(flames(rows, strands(fur, tip=1.35, root=0.42), "mantle", hook=0.12, lo=(4, 5), side=0.55))

    # head
    def eye(t):
        q = (fold(t.P) - EYE) / (0.092, 0.070, 0.116)
        up = q @ norm(np.array([[0.35, 0.45, 0.82]]))[0]
        a = mix(tile("#2a0d10", t.n), tile("#7a1c16", t.n), step(-0.1, 0.35, up))
        a = mix(a, tile("#c43a1c", t.n), step(0.45, 0.62, up))
        cell = np.abs(np.sin(t.P[:, 2] * 190)) * np.abs(np.sin(t.P[:, 0] * 190))
        a = a * (1 - 0.25 * step(0.25, 0.1, cell))[:, None]
        a = mix(a, tile("#fff0d0", t.n), step(0.915, 0.945, up))
        d = paint.plain(t, a, 0.3, 0.0, 0.0, edgy=0.0)
        d["emit"] = (0.9 * step(0.915, 0.945, up) + 0.12).astype(np.float32)
        return d
    m.add(both(egg((0.092, 0.070, 0.116), 10, 30, eye).move(*EYE).on("head").set(dens=1.8, ghost=True)))
    for y, z, h, w in ((0.0, 1.145, 0.27, 0.045), (0.070, 1.135, 0.23, 0.040), (0.130, 1.100, 0.17, 0.034)):
        p = np.array((0.535, y, z))
        o = np.array((-0.25, y * 2.6, 1.0))
        q = horn([p - o * 0.03, p + o * h * 0.5 + (0.02, y * 0.2, 0), p + o * h], w, bony(h * 1.15), (6, 4), (22, 26), rings=0.002).on("head")
        m.add(q if y == 0 else both(q))
    dark = lambda t: paint.plain(t, mix(tile("#3a2a26", t.n), tile("#7a5a44", t.n), step(0.4, 0.7, np.abs(np.sin(t.q[:, 0] * 34)))), 0.8, 0.0, 0.0, edgy=0.5)
    m.add(both(limb([(0.66, 0.070, 1.13), (0.76, 0.130, 1.27), (0.865, 0.188, 1.335)], [0.022, 0.018, 0.015], (5, 4), (16, 30), dark).on("feel.L"),
               limb([(0.855, 0.180, 1.335), (0.98, 0.250, 1.30), (1.07, 0.290, 1.19)], [0.015, 0.014, 0.012], (5, 4), (16, 30), dark).on("feel2.L"),
               egg((0.034, 0.030, 0.034), 6, 16, lambda t: paint.plain(t, tile("#d8cbb0", t.n), 0.8, edgy=0.2)).move(1.075, 0.292, 1.18).on("feel2.L")))
    m.add(both(horn([(0.74, 0.070, 0.875), (0.84, 0.110, 0.825), (0.885, 0.050, 0.745)], 0.036, bony(0.22), (6, 4), (20, 24)).on("jaw.L")))
    m.add(limb([(0.72, 0, 0.90), (0.80, 0, 0.87), (0.87, 0, 0.835)], [0.036, 0.026, 0.030], (6, 4), (22, 24), dark).on("head"))

    def drop(t):
        k = (t.P[:, 2] - 0.60) / 0.24
        a = mix(tile("#d8700f", t.n), tile("#ffb52e", t.n), step(0.25, 0.45, k))
        o = norm((t.P - (0.66, 0, 0.73)))
        a = mix(a, tile("#fff0b4", t.n), step(0.88, 0.93, o @ norm(np.array([[0.6, 0.35, 0.72]]))[0]))
        d = paint.plain(t, a, 0.3, 0.0, 0.0, edgy=0.0)
        d["emit"][:] = 0.75
        return d
    m.add(globe((0.098, 0.098, 0.118), (10, 8), (40, 30), drop).warp(lambda P: P * np.stack([1 - 0.5 * np.clip(P[:, 2] / 0.118, 0, 1) ** 2] * 2 + [np.ones(len(P))], 1)).move(0.665, 0, 0.730).on("crop").set(dens=1.6))

    # wings, short for so much queen
    skin = membrane("#bdb5a8", "#857a70", "#4a3a34", veins=4)
    m.add(both(wing((0.10, 0.17, 1.08), (-0.62, 0.74, 1.27), (0.05, 0.10, 0.12, 0.10, 0.03), (0.05, 0.12, 0.18, 0.17, 0.05), skin, ("wing.L", "wing2.L"), lo=(6, 9)).set(through=0.4, ghost=True)))
    m.add(both(wing((-0.02, 0.16, 1.04), (-0.50, 0.66, 1.10), (0.03, 0.07, 0.08, 0.07, 0.02), (0.04, 0.09, 0.13, 0.12, 0.03), skin, ("hind.L", "hind.L"), lo=(5, 6)).set(through=0.4, ghost=True)))

    # legs, with baskets of pollen on the hindmost
    def shank(t):
        s = t.q[:, 0]
        a = mix(tile("#2b1f1d", t.n), tile("#4d382f", t.n), step(0.30, 0.55, np.abs(np.sin(s * 13))))
        a = mix(a, tile("#9a8468", t.n), step(0.28, 0.20, np.abs(np.sin(s * 13 + 0.9))) * 0.8)
        return paint.plain(t, a, 0.85, 0.0, 0.0, edgy=0.6)
    for i in range(3):
        h, k, f = (np.array(x) for x in (HIPS[i], KNEES[i], FEET[i]))
        mid = (h + k) / 2 + (0, 0, 0.05)
        m.add(both(limb([h - (k - h) * 0.12, mid, k + (k - h) * 0.03], [0.066, 0.082, 0.050], (7, 5), (24, 34), shank).on(f"hip{i}.L"),
                   limb([k + (0, 0, 0.02), k * 0.62 + f * 0.38 + (f - h) * (0.05, 0.05, 0), k * 0.25 + f * 0.75, f + (0, 0, 0.055)], [0.052, 0.060, 0.034, 0.026], (7, 5), (24, 40), shank).on(f"knee{i}.L")))
        out = norm(((f - h) * (1, 1, 0))[None])[0]
        for s in (-0.5, 0.5):
            way = np.array((out[0] * math.cos(s) - out[1] * math.sin(s), out[0] * math.sin(s) + out[1] * math.cos(s), 0))
            m.add(both(horn([f + (0, 0, 0.060), f + way * 0.055 + (0, 0, 0.055), f + way * 0.110 + (0, 0, 0.008)], 0.024, bony(0.13), (5, 3), (14, 14)).on(f"foot{i}.L")))
    k, f = np.array(KNEES[2]), np.array(FEET[2])
    p = k * 0.52 + f * 0.48 + (-0.02, 0.055, 0.0)
    m.add(both(egg((0.088, 0.066, 0.115), 8, 26, lambda t: paint.plain(t, mix(tile("#a8641a", t.n), tile("#e0a23a", t.n), step(0.3, 0.6, np.sin(t.P[:, 0] * 90) * np.sin(t.P[:, 2] * 90) * 0.5 + 0.5)), 0.95, 0.0, 0.0, edgy=0.2)).move(*p).on("knee2.L")))
    nurse_moves.clips(m)
    m.build(textures)
    return m
