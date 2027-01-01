"""The Spore House: a smithy under a parasol. The foot of the great mushroom is the furnace, its cap the bellows: it breathes, and
the gills glow. Before it stands an anvil of ironwood with a blade of leaf on it, red hot, and a stag beetle who strikes it; his
wing cases are the owner's, and the ring round the mushroom's neck. It looks along -y."""
from brush import *
from model import Model
from plants_brush import *
from plants_kit import V, chain
from shapes import plate

CREAM, CREAM_DARK, SCALE = "#cdbb98", "#8d7560", "#7c4f38"
BIGCAP, TILT = V(0, 0.52, 1.98), norm(V(0, -0.20, 1))
CAPS = [("cap", BIGCAP, 0.96, 0.60, TILT), ("capl", V(-1.00, 0.34, 1.20), 0.46, 0.32, norm(V(-0.22, -0.20, 1))), ("capr", V(1.06, 0.62, 0.98), 0.38, 0.27, norm(V(0.25, -0.15, 1)))]
MOUTH, LOOK = V(0, -0.12, 0.56), norm(V(0, -1, 0.35))
UP = norm(V(0, 0.35, 1))
ANVIL = V(-0.32, -1.00, 0)
SMITH, BIG, YAW = V(0.44, -0.62, 0.0), 1.18, 207.0
SHOULDER, HAND = V(0.10, 0.16, 0.60), V(0.36, 0.13, 0.52)


def put(v):
    """From the smith's own frame, where he looks along +x, into the model's."""
    y = math.radians(YAW)
    x = np.atleast_2d(np.asarray(v, float)) * BIG
    return np.column_stack([x[:, 0] * math.cos(y) - x[:, 1] * math.sin(y), x[:, 0] * math.sin(y) + x[:, 1] * math.cos(y), x[:, 2]]) + SMITH


def own(P):
    y = math.radians(-YAW)
    x = (P - SMITH) / BIG
    return np.column_stack([x[:, 0] * math.cos(y) - x[:, 1] * math.sin(y), x[:, 0] * math.sin(y) + x[:, 1] * math.cos(y), x[:, 2]])


def way(v):
    return norm(put([v])[0] - SMITH)


def frame_of(up):
    X = norm(np.cross(up, V(0.0, 1, 0)))
    return X, np.cross(up, X)


def caps():
    out = []
    for n, at, r, h, up in CAPS:
        X, Y = frame_of(up)
        big = n == "cap"

        def fn(u, v, at=at, r=r, h=h, X=X, Y=Y, up=up):
            """Over the top to the rim, which turns in, and under it to the neck."""
            row = np.array([(0.02, 1.0), (0.20, 0.97), (0.45, 0.80), (0.72, 0.50), (0.94, 0.14), (1.00, -0.08), (0.90, -0.13), (0.55, 0.06), (0.26, 0.12), (0.10, 0.12)])
            q = np.maximum(spline(row, v), (0.02, -9))
            a = TAU * u
            wave_ = 1 + 0.035 * np.sin(5 * a + 1) * smooth((v - 0.25) / 0.3)
            return at + X * (np.cos(a) * q[..., 0] * r * wave_)[..., None] + Y * (np.sin(a) * q[..., 0] * r * wave_)[..., None] + up * (q[..., 1] * h + 0.02 * np.sin(5 * a) * smooth((v - 0.25) / 0.3))[..., None]

        def skin(c, at=at, r=r, h=h, X=X, Y=Y, up=up, big=big):
            w = c.P - at
            x, y, z = w @ X / r, w @ Y / r, w @ up / h
            q, a = np.hypot(x, y), np.arctan2(y, x)
            k = hand(c.P, 0.30, 5)
            below = (c.N @ up) < -0.15
            col = mix(tile(c, CREAM_DARK), tile(c, CREAM), step(0.98, 0.80, q + 0.05 * k))
            col = mix(col, tile(c, "#e2d4b4"), step(0.72, 0.55, q + 0.10 * k))
            # scales: rows of them, larger toward the middle where they close
            row = q * (4.6 if big else 3.6)
            i = np.floor(row)
            many = np.maximum(np.round(4 + i * 3.4), 5)
            f = (a / TAU * many + 0.5 * (i % 2) + 0.18 * np.sin(i * 7 + 2 * a)) % 1.0 - 0.5
            g = row - i - 0.45
            size = 0.44 - 0.055 * i + 0.05 * np.sin(5 * np.floor(a / TAU * many + 0.5 * (i % 2) + 0.5) + 3 * i)
            d = np.hypot(f / size, np.where(g > 0, g * 1.5, g * 2.3)) + 0.25 * k
            scale_ = step(1.0, 0.90, d) * (q < 0.93)
            scale_ = np.maximum(scale_, step(0.24, 0.21, q + 0.05 * k))
            col = mix(col, mix(tile(c, "#52302a"), tile(c, SCALE), step(0.95, 0.65, d + 0.4 * g)), scale_)
            gill = np.abs(np.sin(a * (30 if big else 18)))
            heat = step(0.86, 0.40, q)
            under = mix(tile(c, "#7a4a30"), tile(c, "#e6a552"), step(0.25, 0.55, gill))
            under = mix(under, mix(tile(c, "#f08a1e"), tile(c, "#ffd27a"), step(0.35, 0.6, gill)), heat * 0.8)
            col = np.where(below[:, None], under, col)
            out_ = plain(c, col, 0.8, 0.0, 0.0, edge="#efe3c6", edgy=0.3)
            out_["emit"] = np.where(below, 0.75 * heat * step(0.25, 0.55, gill), 0).astype(np.float32)
            out_["h"] = 0.010 * scale_ * ~below
            return out_
        out.append(loft(fn, (22, 12) if big else (14, 9), (110, 90) if big else (70, 60), skin).on(n).set(name="cap", dens=0.9, soft=70, reach=0.07))
    return out


def foot():
    """The furnace, and the two small ones beside it."""
    flesh = lambda col="#c2ae8c", dark="#7d6550": wood(col, dark, "#ddceac", foot=0.6)
    l = [Limb([(0, 0.34, 0.0), (0, 0.32, 0.34), (0, 0.35, 0.80), (0, 0.42, 1.25), (0, 0.50, 2.02)], [0.62, 0.66, 0.52, 0.335, 0.30], 0.020, 0.4, 0.14)]
    for a in (200, 245, 295, 340, 30, 90, 150):
        a = math.radians(a)
        d = V(math.cos(a), math.sin(a), 0)
        o = V(0, 0.34, 0)
        l.append(Limb([o + d * 0.42 + (0, 0, 0.34), o + d * 0.70 + (0, 0, 0.15), o + d * 0.98 + (0, 0, 0.02)], [0.20, 0.14, 0.03], 0.014, 2, 0.08))
    ring = [MOUTH + V(1, 0, 0) * 0.34 * math.sin(a) + UP * 0.34 * math.cos(a) + LOOK * -0.02 for a in np.linspace(0, TAU, 13)]
    l.append(Limb(ring, [0.090] * 13, 0.012, 4, 0.06, n=26))

    def cut(x):
        w = x - MOUTH
        return np.maximum(0.004 - x[:, 2], np.minimum(0.285 - np.hypot(w[:, 0], w @ UP), w @ LOOK + 0.42))

    def skin(c, base=flesh()):
        d = base(c)
        w = c.P - MOUTH
        room = step(0.31, 0.285, np.hypot(w[:, 0], w @ UP)) * step(0.05, -0.03, w @ LOOK) * step(-0.50, -0.46, w @ LOOK)
        deep = step(-0.08, -0.34, w @ LOOK)
        d["col"] = mix(d["col"], mix(tile(c, "#c2481a"), tile(c, "#ffcf6a"), deep), room)
        d["emit"] = np.maximum(d["emit"], room * (0.35 + 0.6 * deep))
        soot = step(0.50, 0.38, np.hypot(w[:, 0], w @ UP - 0.10)) * step(-0.2, 0.0, w @ LOOK) * (1 - room)
        d["col"] = mix(d["col"], tile(c, "#4a3230"), soot * 0.65)
        return d
    out = [grown(l, 2300, 0.04, 0.0145, skin, cut=cut).on(chain(["foot", "neck"], [(0, 0.32, 0.2), (0, 0.38, 0.95), (0, 0.50, 2.0)], 0.25)).set(name="foot", dens=0.8, reach=0.07)]
    for n, at, r, h, up in CAPS[1:]:
        b = V(at[0] * 0.86, at[1] - 0.02, 0)
        out.append(grown([Limb([b, b + (0, 0, 0.22), b * 0.4 + at * 0.6 * (1, 1, 0) + (0, 0, at[2] * 0.6), at + up * 0.06], [r * 0.50, r * 0.40, r * 0.28, r * 0.26], 0.010, 1, 0.07)], 260, 0.02, 0.011, flesh(), cut=lambda x: 0.004 - x[:, 2]).on(f"foot{n[-1]}").set(name="small foot", dens=0.7))

    # the ring round its neck, the owner's: a skirt with a torn hem
    def skirt(u, v):
        a = TAU * u
        r = 0.34 + 0.30 * v ** 1.3
        hem = 0.055 * np.abs(((u * 9) % 1.0) - 0.5) * 2 * smooth((v - 0.6) / 0.4)
        return np.stack([np.cos(a) * r, 0.44 - 0.02 * v + np.sin(a) * r, 1.47 - 0.05 * v - 0.26 * v ** 2 - hem + 0.02 * np.sin(5 * a) * v], -1)

    def cloth(c):
        v = np.clip((1.47 - c.P[:, 2]) / 0.36, 0, 1)
        a = np.arctan2(c.P[:, 1] - 0.44, c.P[:, 0])
        g = 0.40 + 0.16 * step(0.1, 0.5, v) + 0.08 * step(-0.2, 0.3, np.sin(a * 18))
        g = np.where(c.N[:, 2] < -0.3, g * 0.6, g)
        return plain(c, np.repeat(g[:, None], 3, 1).astype(np.float32), 0.85, edge="#c8c8c8", edgy=0.4, team=np.ones(c.n, np.float32))
    out.append(sheet(skirt, (19, 5), (160, 40), 0.022, cloth).on("neck").set(name="skirt", dens=0.9))
    return out


def smithy():
    def iron(c):
        up = step(0.6, 0.8, c.N[:, 2])
        n = hand(c.P, 0.16, 4)
        a = mix(tile(c, "#3c3231"), tile(c, "#5a4a44"), step(-0.05, 0.1, n + 0.3 * c.N[:, 2]))
        a = mix(a, tile(c, "#8d7a6a"), up * step(-0.15, 0.05, n))
        return plain(c, a, 0.6, 0.0, 0.0, edge="#b5a38e", edgy=0.7)

    def stump(c):
        top = step(0.7, 0.85, c.N[:, 2])
        r = np.hypot(c.P[:, 0] - ANVIL[0], c.P[:, 1] - ANVIL[1])
        a = mix(tile(c, "#43322a"), tile(c, "#63493a"), step(-0.5, -0.2, np.sin(np.arctan2(c.P[:, 1] - ANVIL[1], c.P[:, 0] - ANVIL[0]) * 9 + 2 * hand(c.P, 0.2, 2))))
        a = mix(a, mix(tile(c, "#8d6f52"), tile(c, "#b3946d"), step(-0.2, 0.2, np.sin(r * 75))), top)
        return plain(c, a, 0.9, 0.0, 0.0, edge=WOOD_PALE, edgy=0.5)
    out = [lathe([(0.0, 0.34), (0.10, 0.285), (0.30, 0.255), (0.33, 0.235), (0.33, 0.0)], 12, 44, stump, axis="z", flute=lambda a, x, r: r * (1 + 0.05 * np.sin(5 * a))).move(*ANVIL).on("anvil").set(name="stump", dens=0.8)]
    top = [(-0.36, -0.03), (-0.20, -0.15), (0.24, -0.15), (0.26, 0.15), (-0.20, 0.15), (-0.36, 0.03)]
    out.append(plate(top, 0.15, corner=0.02, rim=0.016, lo=0.2, hi=0.02, skin=iron, back=False).move(ANVIL[0], ANVIL[1], 0.44).on("anvil").set(name="anvil", dens=1.0))

    def hot(c, info):
        t, s, w = where_on(c, info)
        a = mix(tile(c, "#d8480e"), tile(c, "#ffae38"), step(0.85, 0.55, s))
        a = mix(a, tile(c, AMBER_CORE), step(0.35, 0.18, s) * step(0.15, 0.3, t))
        d = plain(c, a, 0.4, edgy=0.0)
        d["emit"][:] = 0.9
        return d
    o = ANVIL + V(0.10, 0.02, 0.535)
    out.append(leaf([o + (0.16, 0.10, 0), o + (0.02, 0.03, 0.01), o + (-0.22, -0.09, 0.01), o + (-0.48, -0.20, 0.0)], 0.085, (0, 0, 1), cup=0.35, keel=0.2, profile="long", thick=0.030, lo=(5, 6), puff=0, skin=hot).on("blade").set(name="blade", dens=1.2, alone=True))
    # a tub of leaves with finished thorns in it
    b = V(-0.98, -0.66, 0)
    for k in range(6):
        a = TAU * k / 6 + 0.2
        d = V(math.cos(a), math.sin(a), 0)
        p = [b + d * 0.06, b + d * 0.19 + (0, 0, 0.06), b + d * 0.25 + (0, 0, 0.20), b + d * 0.32 + (0, 0, 0.34)]
        out.append(leaf(p, 0.16, [d + (0, 0, 0.1), d, d, d], cup=0.5, keel=0.1, profile="broad", thick=0.022, lo=(4, 5), puff=0, veins=4, skin=blade("#4a7a4e", "#22432f", "#93b377", rim=0.5)).on("tub").set(name="tub", dens=0.7))
    for k, (x, y, h) in enumerate(((0.02, 0.05, 0.74), (-0.10, -0.02, 0.62), (0.11, -0.05, 0.66), (0.0, -0.11, 0.56))):
        out.append(limb([b + (x * 0.5, y * 0.5, 0.05), b + (x, y, h * 0.55), b + (x * 1.9, y * 1.7, h)], [0.055, 0.050, 0.0], (5, 4), (20, 40), spike(base=0.25)).on("tub").set(name="thorn", dens=0.7))
    return out


def smith():
    def shell(c):
        p = own(c.P)
        n = hand(c.P, 0.14, 3)
        a = mix(tile(c, "#33201d"), tile(c, "#593629"), step(0.0, 0.35, c.N[:, 2] + 0.3 * n))
        a = mix(a, tile(c, "#8a5a3c"), step(0.55, 0.72, c.N[:, 2] + 0.3 * n))
        belly = step(0.05, 0.09, p[:, 0]) * step(0.53, 0.49, p[:, 2])
        rows = step(0.2, 0.5, np.sin(p[:, 2] * 62))
        a = mix(a, mix(tile(c, "#7d5740"), tile(c, "#b08a62"), rows), belly)
        return plain(c, a, 0.5, 0.0, 0.0, edge="#b98a62", edgy=0.5)
    L = lambda path, r, **k: Limb(put(path), [x * BIG for x in r], 0.0, 0, 0.05, **k)
    out = [grown([L([(-0.02, 0, 0.20), (-0.02, 0, 0.36), (0.0, 0, 0.52), (0.03, 0, 0.66)], [0.155, 0.20, 0.185, 0.15])], 380, 0.02, 0.009, shell).on("smith").set(name="smith", dens=1.2),
           grown([L([(0.04, 0, 0.74), (0.11, 0, 0.79), (0.17, 0, 0.78)], [0.11, 0.130, 0.09])], 300, 0.02, 0.008, shell).on("smithhead").set(name="smith head", dens=1.4)]
    horn = spike("#a5653c", "#4a2a22", 0.25)
    for q, s in ((1, "L"), (-1, "R")):
        # antlers: the jaws of a stag beetle, with one branch each
        p = [(0.15, q * 0.07, 0.84), (0.24, q * 0.19, 0.96), (0.27, q * 0.23, 1.12), (0.30, q * 0.10, 1.26)]
        out.append(limb(put(p), [0.050 * BIG, 0.046 * BIG, 0.036 * BIG, 0.004], (6, 6), (24, 50), horn).on(f"jaw.{s}").set(name="antler", dens=1.2))
        out.append(limb(put([(0.265, q * 0.225, 1.06), (0.28, q * 0.14, 1.09), (0.29, q * 0.09, 1.07)]), [0.034 * BIG, 0.022 * BIG, 0.003], (5, 3), (20, 24), horn).on(f"jaw.{s}").set(name="branch", dens=1.0))

        def eye(c, m=put([(0.185, q * 0.100, 0.815)])[0]):
            k = (c.P - m) @ norm(V(-0.35, -0.6, 0.8)) / (0.040 * BIG)
            d = plain(c, mix(mix(tile(c, "#e07a12"), tile(c, "#ffc255"), step(-0.1, 0.2, k)), tile(c, "#fff6cc"), step(0.72, 0.82, k)), 0.3, edgy=0.0)
            d["emit"][:] = 0.8
            return d
        out.append(ball(0.040 * BIG, 7, 24, eye).move(*put([(0.185, q * 0.100, 0.815)])[0]).on("smithhead").set(name="eye", dens=1.6))
        # the wing cases, the owner's
        p = put([(-0.06, q * 0.05, 0.70), (-0.19, q * 0.10, 0.56), (-0.235, q * 0.105, 0.34), (-0.16, q * 0.05, 0.10)])
        o = way((-1, q * 0.55, 0.15))
        out.append(leaf(p, 0.135 * BIG, [way((-0.6, q * 0.5, 0.8)), o, o, way((-1, q * 0.4, -0.3))], cup=0.85, keel=0.0, profile=[0.55, 0.92, 1.0, 0.92, 0.60, 0.10], thick=0.045, lo=(6, 7), puff=0, veins=3, skin=blade(team=1.0, rim=0.6, veins=0.25, lit=q)).on(f"case.{s}").set(name="wing case", dens=1.3))
        # and the wings under them, seen when he flies
        p = put([(-0.10, q * 0.05, 0.64), (-0.20, q * 0.22, 0.66), (-0.30, q * 0.48, 0.66), (-0.36, q * 0.72, 0.60)])
        out.append(leaf(p, 0.14 * BIG, [way((-0.3, 0, 1))] * 4, cup=0.2, keel=0.0, profile="petal", thick=0.012, lo=(4, 5), puff=0, veins=5, skin=blade("#cdbf9a", "#93805e", "#efe6cc", veins=0.5)).on(f"wing.{s}").set(name="wing", dens=0.6, alone=True))
        # legs, and the second pair of arms on his hips
        out.append(limb(put([(0.0, q * 0.10, 0.22), (0.05, q * 0.18, 0.13), (0.02, q * 0.17, 0.03), (0.13, q * 0.19, 0.015)]), [0.065 * BIG, 0.048 * BIG, 0.040 * BIG, 0.018 * BIG], (5, 6), (20, 40), horn).on("legs").set(name="leg", dens=0.8))
        out.append(limb(put([(0.05, q * 0.16, 0.46), (0.06, q * 0.30, 0.40), (0.11, q * 0.19, 0.33)]), [0.045 * BIG, 0.036 * BIG, 0.020 * BIG], (5, 5), (20, 36), horn).on("smith").set(name="second arm", dens=0.8))
    # the arm with the hammer: a walnut on a stick; the other holds the blade
    out.append(limb(put([SHOULDER, (SHOULDER + HAND) * 0.5 + (0.0, 0.05, -0.05), HAND]), [0.060 * BIG, 0.052 * BIG, 0.050 * BIG], (6, 5), (24, 40), horn).on("arm").set(name="arm", dens=0.9))
    out.append(limb(put([SHOULDER * (1, -1, 1), (0.28, -0.20, 0.50), (0.44, -0.10, 0.47)]), [0.058 * BIG, 0.046 * BIG, 0.034 * BIG], (6, 5), (24, 40), horn).on("other").set(name="other arm", dens=0.9))
    top = HAND + V(0.12, -0.03, 0.34)
    out.append(limb(put([HAND - (0.05, 0, 0.14), HAND + (0.03, -0.01, 0.10), top]), [0.026 * BIG, 0.028 * BIG, 0.026 * BIG], (5, 4), (18, 40), spike("#a98a62", "#6a4c38", 0.05)).on("arm").set(name="shaft", dens=0.7))

    def nut(c):
        m = put([top])[0]
        w = (c.P - m) / (0.15 * BIG)
        k = np.sin(9 * np.arctan2(w[:, 2], w @ way((0, 1, 0))) + 6 * hand(c.P, 0.10, 3))
        a = mix(tile(c, "#6d4a33"), tile(c, "#a5794f"), step(-0.3, 0.1, k))
        a = mix(a, tile(c, "#d2ad78"), step(0.1, 0.04, np.abs(w @ way((1, 0, 0)))))
        return plain(c, a, 0.8, 0.0, 0.0, edge="#d9b98a", edgy=0.4)
    out.append(ball(1.0, 10, 40, nut).scale(0.165 * BIG, 0.125 * BIG, 0.125 * BIG).rot("z", YAW).move(*put([top])[0]).on("arm").set(name="hammer", dens=1.2))
    return [p.set(ghost=True) for p in out]


def spores():
    return [ball(0.060 + 0.015 * (i % 2), 8, 20, lambda c: plain(c, mix(tile(c, "#9aa86a"), tile(c, "#dbe3a8"), step(0.0, 0.4, c.N[:, 2])), 0.9, edgy=0.0)).move(*at).on(f"spore{i}").set(name="spore", ghost=True, alone=True, dens=0.5) for i, at in enumerate(SPORES)]


SPORES = [BIGCAP + V(0.78 * math.cos(a), 0.78 * math.sin(a), 0.05) for a in (-2.5, -0.6, 0.5, 2.2, -1.5)]


def spore_house(textures=True):
    m = Model("spore_house", "plants", size=1024)
    m.zoom = 0.98
    m.bone("foot", (0, 0.34, 0))
    m.bone("glow", MOUTH + (0, -0.1, 0), "foot")
    m.bone("neck", (0, 0.38, 0.95), "foot")
    m.bone("cap", BIGCAP + (0, 0, 0.05), "neck")
    m.bone("leaf", BIGCAP + (0, 0, 0.3), "cap")
    for n, at, *_ in CAPS[1:]:
        m.bone(f"foot{n[-1]}", (at[0] * 0.86, at[1], 0))
        m.bone(n, at, f"foot{n[-1]}")
    m.bone("anvil", ANVIL)
    m.bone("blade", ANVIL + (0, 0, 0.53), "anvil")
    m.bone("spark", ANVIL + (0.02, 0, 0.60), "anvil")
    m.bone("tub", (-0.98, -0.66, 0))
    at = lambda *v: tuple(put([v])[0])
    m.bone("smithy", SMITH)
    m.bone("legs", SMITH, "smithy")
    m.bone("smith", at(0, 0, 0.20), "smithy")
    m.bone("smithhead", at(0.05, 0, 0.70), "smith")
    m.bone("arm", at(*SHOULDER), "smith")
    m.bone("other", at(*(SHOULDER * (1, -1, 1))), "smith")
    for q, s in ((1, "L"), (-1, "R")):
        m.bones[f"jaw.{s}"] = (at(0.15, q * 0.07, 0.84), "smithhead")
        m.bones[f"case.{s}"] = (at(-0.06, q * 0.05, 0.70), "smith")
        m.bones[f"wing.{s}"] = (at(-0.10, q * 0.05, 0.64), "smith")
    for i, p in enumerate(SPORES):
        m.bone(f"spore{i}", p)
    m.add(foot(), caps(), smithy(), smith(), spores())
    import spore_house_motion
    spore_house_motion.clips(m)
    m.build(textures)
    return m
